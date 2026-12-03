# Build notes — issue 26 / autobook-export-command (iteration 7)

Built on `main` @ `3c76fbe`, in `$PDCA_WORKTREE`. "main `:N`" means the pre-patch tree;
"patched `:N`" means the tree with `patch.diff` applied. `patch.diff` is the whole change
against `main`, five files, and applies cleanly to a pristine `git archive 3c76fbe`.

This iteration starts from `iteration-v6/patch.diff`, applied unchanged. As the round-6
sign-off asks, it fixes the two open items in `src/autobook/cli.py`, each with a test that
fails on v6's code. The CLI surface, the round-3/4/5/6 fixes, the T5 traceback rule and
the plan-advisory items are unchanged. Changes from v6: `cli.py` +47/−8 lines, the test
file +113/−4 (51 cases become 58), and ch.5 §5.5 one sentence. `pyproject.toml` and ch.9
are the same as in v6.

One change goes past the literal ask: `_export` now catches `BaseException` rather than
`(Exception, SystemExit, BaseExceptionGroup)` (§3). It is listed on its own so the human
can veto it; the veto costs one line and one test row.

## Reproduced on v6 first

Scratch ledger, as the fixture builds it. The command was run through the console-script
lookup and Beancount 3.2.3 (`.venv`, Python 3.14.4).

- **Item 1.** The plugin's `run()` calls `sys.stdout.write('plugin progress\n')` and then
  `sys.stdout.flush()`. With stderr open: exit 0, the corpus on stdout, the notice on
  stderr. With descriptor 2 closed at exec (a Python launcher runs `os.close(2)` and then
  `os.execv`): **exit 2, 0 bytes on stdout, no message.** This matches the adversary's
  report.
- **Item 2.** A plugin raises `BaseExceptionGroup('the plugin broke', [X])`, with X =
  `SystemExit(0)` or `KeyboardInterrupt()`, at import or in `run()`. All four
  combinations gave **exit 1** with a full `Exception Group Traceback` (frames in
  `cli.py`, `reader.py`, `loader.py`).

## 1. Closed stderr and a plugin writing through `sys.stdout` (§6 C5 / adversary)

**Cause.** v6 `cli.py:107` ran the load under `contextlib.redirect_stdout(sys.stderr)`.
When Python starts with descriptor 2 closed, it sets `sys.stderr` to None, so `sys.stdout`
was None for the whole load. A plugin's `sys.stdout.write` then raised `AttributeError`.
At import that escapes Beancount, which catches only `ImportError`
(`beancount/loader.py:688-691`). In `run()`, Beancount turns it into a load error
(`:719-721`). Either way the export failed with exit 2. The diff caused this: without the
redirect, `sys.stdout` would have been the descriptor-1 stream. Item 1 is a fault of the
redirect alone. The descriptor work (`_stdout_kept`, `_descriptor_1_aside`) was already
right.

**Fix (the human's remedy).**
- New `_sys_stdout_aside()`, patched `cli.py:138-157`, used at `:107` in place of the bare
  `redirect_stdout`.
  - If `sys.stderr` is not None, it redirects to it, exactly as before (`:148-150`).
  - Otherwise it opens `os.devnull` as a text stream, redirects `sys.stdout` to it, and
    closes it when the load ends (`:151-157`). It is one `with`, so the stream is closed
    and `sys.stdout` restored on every exit, an exception included.
- The stream uses `encoding="utf-8", errors="backslashreplace"` (`:154`). That is the
  error handler Python gives `sys.stderr`, so whatever a plugin can write through
  `sys.stdout` with stderr open, it can write with stderr closed (see the test).
- In the `2>&-` case the stream lands at descriptor 2, the lowest free one, until the load
  ends. A plugin's `os.write(2, …)` then goes to the null device rather than failing with
  EBADF; nothing else changes. Python opens it close-on-exec, so a program a plugin starts
  still finds descriptor 2 closed, as before.
- Docs: ch.5 §5.5 already said that what plugins write "through `sys.stdout`" goes to the
  null device when stderr is closed (patched `05-building-block-view.md:1001-1006`). The
  fix makes that true; no wording changed for item 1.

**Tests.**
- **The human's test.** `test_with_standard_error_closed_what_a_plugin_writes_stays_off_standard_output`
  (patched `tests/ledger/test_export.py:407-445`). The closed-stderr subprocess test's
  plugin now also calls `sys.stdout.write(...)` and `sys.stdout.flush()`, at import and in
  `run()` (`:418-431`), next to the existing `os.write(1, …)`.
  - `exported` asserts exit 0 and that stdout is exactly the JSON corpus line of the same
    ledger without the plugin.
  - `usage-error` still asserts exit 2 and empty stdout. It cannot go red on v6: with
    stderr closed it exits 2 there too, for the wrong reason, and nothing observable tells
    the two apart. `exported` is the binding case.
- **Added:** `test_with_no_sys_stderr_a_plugin_writes_to_the_null_device_while_loading`
  (`:448-476`). This in-process test sets `sys.stderr` to None, which is what Python makes
  of a closed stderr; the file already models a closed stdout as `sys.stdout = None`
  (`:945`). The plugin keeps the `sys.stdout` it wrote to. The test asserts:
  - the export exits 0 and prints the corpus;
  - the plugin's stream was on `os.devnull`;
  - the stream is closed after the command returns. This is the human's "closed
    afterwards", which no subprocess run can observe.
  - The plugin also writes `'\udcff'`, a byte Python decoded to a lone surrogate.
    `sys.stderr` takes it, while a strict UTF-8 stream raises, so this pins the error
    handler.

## 2. `BaseExceptionGroup` holding `SystemExit` or `KeyboardInterrupt` (§6 T5)

**Cause.** A group holding anything that is not an `Exception` is a `BaseExceptionGroup`,
not an `ExceptionGroup`. Beancount passes it on from an import (`loader.py:691` catches
only `ImportError`) and from `run()` (`:721` catches only `Exception`; the `SystemExit`
check at `:723` is dead code). v6 `_export` caught `(Exception, SystemExit)` and `main`
caught `KeyboardInterrupt`, so the group escaped `main` and Python printed it.

**Fix.**
- New `_interrupted(exc)`, patched `cli.py:160-169`. It is true for a `KeyboardInterrupt`,
  and for a group with one in it at any depth (`exc.subgroup(KeyboardInterrupt) is not
  None`). Trio-style task groups nest, so depth matters.
- `_export` (`:114-116`) re-raises any interrupt, alone or grouped, with a bare `raise`.
  `main` (`:361-364`) reports both through the single handler that already reported a
  plain Ctrl-C: `error: interrupted`, exit 130. A group without Ctrl-C in it is re-raised
  there; none reaches `main`, because `_export` catches every group.
- A group with a `SystemExit` in it (and no Ctrl-C) goes the way of a plain `SystemExit`:
  `cannot read the ledger: <the group, without frames>`, exit 2. The existing
  `_without_frames` keeps the group's header and its sub-exceptions, as it already did for
  an `ExceptionGroup` (`BaseExceptionGroup: the plugin broke (1 sub-exception)` /
  `| SystemExit: 0`).
- **Why re-raise rather than answer inside `_export`.** "Like their ungrouped forms" then
  means one code path, not two that could drift. The order on stderr is the same as for a
  plain Ctrl-C too: `_stdout_kept`'s `finally` flushes before `main` reports.
- A group holding both Ctrl-C and another failure counts as an interrupt (130): the user
  pressed Ctrl-C, and the shell should be told so. No test pins this mix, and it is a
  judgment call. Requiring every leaf to be a Ctrl-C (`exc.split(KeyboardInterrupt)[1] is
  None`) would report it as a failure instead.
- Docs: ch.5 §5.5 now says Ctrl-C ends the run with a one-line message "also when a plugin
  passes it on inside an exception group" (patched `05-building-block-view.md:1012-1013`).
  `main`'s docstring points at `_interrupted` (`cli.py:354`).

**Tests.**
- **`test_a_plugins_exit_or_interrupt_in_a_group_ends_the_run_as_it_does_alone`**
  (`:696-729`), with the helper `ledger_with_a_plugin_raising` (`:681-693`). It is
  in-process and parametrized over {`SystemExit(0)`, `KeyboardInterrupt()`} × {on import,
  while loading}. Each case:
  - runs the ungrouped form, then `BaseExceptionGroup('the plugin broke', [X])`, each in a
    ledger of its own;
  - asserts the same exit code as the ungrouped run, non-zero;
  - asserts empty stdout, no `Traceback`, no stack frame, and the expected message.

  The code is compared, not pinned. 2 for a plugin exit is the provisional ledger-failure
  code, which the brief keeps out of tests ("assert only `!= 0`"), so the human's "same
  exit code as the ungrouped case" is asserted literally. 130 is pinned by the next test.
- **`test_an_interrupted_load_prints_no_contract`** (`:846-893`), now parametrized
  `alone` / `in-a-group`.
  - It sends a real SIGINT to a real process (`CONSOLE_SCRIPT`) while the plugin sleeps.
  - In `in-a-group`, the plugin catches the `KeyboardInterrupt` and passes it on in a group
    inside another group, as nested task groups do.
  - It asserts exit 130, empty stdout, and stderr exactly `error: interrupted\n`.
  - On v6 it exits 1 with the traceback. The nesting kills the "direct children only"
    mutation below.

## 3. Addition, for the human's review: `except BaseException` in `_export`

**Why.** Catching every `BaseExceptionGroup` (needed for item 2) created an asymmetry. A
group with a non-`Exception` in it, such as `asyncio.CancelledError` (a `BaseException`
since 3.8), `GeneratorExit` or a custom `BaseException`, was reported cleanly with exit 2.
The same exception raised alone still escaped with frames and exit 1, the round-6 T5
defect in its ungrouped form. Catching `BaseException` (patched `cli.py:114`) and
re-raising interrupts (`:115-116`, which item 2 needs anyway) gives one rule: Ctrl-C, alone
or grouped, gives 130; anything else that ends the load gives `cannot read the ledger: …`
and 2, without frames.

**Test.** A new row `cancelled-on-import` in
`test_a_plugin_that_ends_the_load_prints_no_contract` (`:623-630`, id `:658`). The plugin
raises `asyncio.CancelledError('the plugin was cancelled')` at import, and the test
expects `cannot read the ledger: asyncio.exceptions.CancelledError: the plugin was
cancelled`.

**Cost of the veto.** Put back `except (Exception, SystemExit, BaseExceptionGroup)` (1
line) and drop the row (9 lines). A bare `CancelledError` then exits 1 with frames, as on
v6 (the `narrow-catch-groups-only` mutation below).

ruff's selected rules do not include BLE, and nothing else flags `except BaseException`.
mypy strict passes.

## Rejected alternatives (with cost)

- **Answer the grouped Ctrl-C inside `_export`** (`return _fail("interrupted",
  _EXIT_INTERRUPTED)`). That was my first version. It is +1 line, but it gives `_export` a
  7th `return`, and ruff's PLR0911 (max 6) fails the lint gate. It would also mean two
  places reporting an interrupt. Answering it needs either a `# noqa: PLR0911` or a split
  of `_export`, which reworks the round-5/6 code the human asked to keep.
- **`raise KeyboardInterrupt from exc` in `_export`, `main` unchanged.** This is 2 lines
  fewer than the chosen form (no change to `main`'s `except`). It was rejected because it
  makes up an interrupt that never happened, and `main` would then see a different
  exception from the one raised. The chosen form passes the real exception on, and
  `main`'s handler says what it accepts.
- **`except*`.** A `return` inside an `except*` block is a SyntaxError, so the exit code
  cannot be returned from there.
- **A text stream on descriptor 1 instead of opening `os.devnull`.**
  `open(1, "w", closefd=False)` would reach the null device through the `dup2` in
  `_descriptor_1_aside`, with no extra open. It only works if descriptor 1 was open at
  start. With `>&- 2>&-`, descriptor 1 is closed and the write fails with EBADF. The
  human's remedy works in every case, at the cost of one `open`.
- **Also pointing `sys.stderr` at the null device while it is None.** This is one more
  line in `_sys_stdout_aside`: `contextlib.redirect_stderr(devnull)`. Not done, because
  the diff does not cause this failure. A plugin that calls `sys.stderr.write` under
  `2>&-` fails the same way under `bean-check`, since Python itself sets `sys.stderr` to
  None. Our redirect only ever replaced `sys.stdout`. (`print(..., file=sys.stderr)` is
  fine: with `file=None`, `print` falls back to `sys.stdout`, now the null stream.) If the
  human wants the closed-stderr run to tolerate that too, it is that one line.

## What a test cannot reach (stated, not claimed)

- **`/dev/null` cannot be opened** in `_sys_stdout_aside` (`:154`). The `OSError` would
  end the run before anything is written. It is reported as `cannot read the ledger: …`
  with exit 2 (it is inside the `try`), and with stderr closed nobody sees it. Not
  reachable on a working system; `_descriptor_1_aside` already makes the same assumption.
- **A plugin that keeps `sys.stdout` and writes to it after the load**, with stderr
  closed. The null stream is closed by then, so the write raises `ValueError` in the
  plugin's own code (in an exit handler, Python ignores it). Nothing reaches stdout, and
  the exit code does not change. With stderr open, the same stream is `sys.stderr` and the
  write works. No contract is affected.
- **Python 3.11** is not installed here (3.12, 3.13 and 3.14 are). `BaseExceptionGroup`,
  `.subgroup`, `asyncio.CancelledError` as a `BaseException`, and parenthesised context
  managers all exist on 3.11. mypy with `python_version = "3.11"` passes, and CI's 3.11
  leg runs the tests.

## Verification

All test runs went through the project's runner, `engine/scripts/run-verify.sh`, with
`PDCA_BUNDLE` and `PDCA_WORKTREE` set.

- **C4 on the final `patch.diff`: PASS.** Red without the fix, 58 of 58 failed (each with
  `KeyError: 'scripts'` inside the test); green with it, 58 passed. There were no
  collection errors on either leg.
- **This iteration's tests against v6's `cli.py`** (extracted from
  `iteration-v6/patch.diff`): exactly the 8 new cases fail; the 50 others pass.
  - `exported` (closed stderr): `returncode=2`, stdout `b''`, stderr `b''`.
  - The in-process null-device test: `export(...)` returned 2.
  - The four grouped cases: the `BaseExceptionGroup` escaped `export()`.
  - `in-a-group` (real SIGINT): exit 1 with the `Exception Group Traceback`.
  - `cancelled-on-import`: the `CancelledError` escaped.
- **Mutations of the final code**, one at a time through the runner's green leg, with
  `cli.py` restored from the index after each. All 11 were killed:

  | Mutation | Killed by |
  |---|---|
  | `redirect_stdout(sys.stderr)` again (v6) | closed-stderr `exported`; null-device test |
  | null stream not closed | null-device test (`stream.closed`) |
  | `errors="strict"` on the null stream | null-device test (the surrogate) |
  | `io.StringIO()` instead of `os.devnull` | null-device test (`stream.name`) |
  | Ctrl-C looked for in direct children only | `interrupted[in-a-group]` (nested) |
  | any non-`Exception` group counted as Ctrl-C | grouped `exit` ×2 (130 ≠ 2) |
  | `_export` catches `(Exception, SystemExit)` | grouped `exit` ×2; `cancelled-on-import` |
  | `_export` catches `(Exception, SystemExit, BaseExceptionGroup)` | `cancelled-on-import` |
  | interrupts not re-raised in `_export` | grouped `interrupt` ×2; `interrupted[alone]`, `[in-a-group]` |
  | `_interrupted` false for a plain Ctrl-C | grouped `interrupt` ×2; `interrupted[alone]` |
  | `main` catches `KeyboardInterrupt` only | grouped `interrupt` ×2; `interrupted[in-a-group]` |

- **`engine/nox.sh gate`** on the final tree: all eight sessions succeeded. That is fmt,
  lint, mypy strict, test-3.14 (523 passed, 1 skipped, 7 deselected; 516 in v6, plus 7
  new cases), licences, typos and docs.
- **The target's commit hooks.** `pre-commit run --files <the 5 files>` passed
  (forbid-machine-local-files skipped, both gitleaks hooks passed). `git diff --cached
  --check` is clean, and ruff 0.14.2 (the gate's pin) leaves both Python files unchanged.
- **Clean apply.** `patch.diff` applies to a pristine `git archive 3c76fbe` (with git's
  repository discovery fenced off) and reproduces all five files byte for byte. The
  worktree index equals `patch.diff`.
- **The installed console script.** `.nox/test-3-14/bin/autobook` is generated from
  `[project.scripts]` and imports the worktree's `cli.py`. It was driven with real shell
  redirections:
  - `export … --contract corpus > corpus.json 2>&-`, with a plugin that calls
    `sys.stdout.write`, `flush` and `os.write(1, …)`. The plugin recorded that `sys.stderr`
    was None. Exit 0; the file is one JSON line, byte-identical to the stderr-open run; and
    `python -m autobook.pipeline.trial backtest --corpus corpus.json …` exits 0 on it.
  - The same run with an unknown `--source-account`: exit 2, 0 bytes on stdout.
  - A grouped `SystemExit(0)` in `run()`: exit 2,
    `error: cannot read the ledger: BaseExceptionGroup: the plugin broke (1 sub-exception)`
    plus the sub-exception lines, and no frames. A plain `SystemExit(0)`: exit 2,
    `…: SystemExit: 0`.
  - A grouped `KeyboardInterrupt()`: exit 130, `error: interrupted`. The plain form gives
    the same.
  - A real SIGINT while the plugin sleeps and then passes Ctrl-C on in a nested group:
    exit 130, stdout `b''`, stderr `b'error: interrupted\n'`.
  - A bare `asyncio.CancelledError`: exit 2, a one-line message.
  - `export --help`: exit 0. A missing ledger: `error: <abs path> is not a file`, exit 2.

## Refuting the test

**(a) Genuine red? Yes.**
- C4's red leg reverts every production hunk, and all 58 tests fail inside the test, with
  no collection error.
- Against v6's production code, exactly the 8 new cases fail, each for the reported
  defect (see Verification).
- All 11 mutations of the fix are killed by the tests that bind that part.

**(b) Production path? Yes.**
- The subprocess tests (closed stderr; SIGINT in a group) run the `[project.scripts]` →
  `importlib` lookup in a real child process. There, Python's own startup sets
  `sys.stderr` to None, and a real SIGINT raises the real `KeyboardInterrupt` that the
  plugin wraps.
- The in-process tests call the same entry function. The grouped exceptions are raised by
  real plugin modules through the real Beancount loader and `reader.read`.
- There is no mock and no copy of production code. The one stand-in is `sys.stderr = None`
  in the null-device test, which is the value Python itself sets. The subprocess test
  covers the real case.

**(c) Fixture includes the fault? Yes.**
- The child's descriptor 2 is really closed at exec, and `child.stderr == b""` checks it.
- The plugin really writes through `sys.stdout`, at import and while loading.
- The groups really contain `SystemExit` or `KeyboardInterrupt`, nested in the SIGINT
  case, and are raised both at import and while loading.
- All ledgers, memos and plugins are invented (`BEISPIELMARKT`, renamed roots).

## Changes (whole patch)

| File | Where | What |
|---|---|---|
| `src/autobook/cli.py` (new) | patched `:1-364` | `main(argv) -> int` and the one subcommand `export`. New in iteration 7: `:107`, `:114-124`, `:138-157` (`_sys_stdout_aside`), `:160-169` (`_interrupted`), `:354`, `:361-364` |
| `tests/ledger/test_export.py` (new) | patched `:1-991` | 58 test cases. New or changed in iteration 7: `:415-431`, `:448-476`, `:623-630`, `:658`, `:681-729`, `:846-859`, `:869`. Copies are at the bundle root and under `tests/ledger/` |
| `pyproject.toml` | main `:34`, patched `:35-36` | `[project.scripts] autobook = "autobook.cli:main"` (unchanged from v6) |
| `docs/design/architecture/05-building-block-view.md` | main `:26`, `:37-39`, `:972-973` | package row; §5.5 `autobook export`. Iteration 7: patched `:1012-1013`, Ctrl-C passed on in an exception group |
| `docs/design/architecture/09-build-order-and-roadmap.md` | main `:46` | step 2 status (unchanged from v6) |

Peers mirrored (as in v6):
- `trial._parser` / `_fail` / `main` (main `src/autobook/pipeline/trial.py:389`,
  `:411-413`, `:441`).
- `reader.read`, `.coa()`, `.corpus()` (main `src/autobook/book/reader.py:200`, `:185`,
  `:190`); the path check `_absolute` at `:691-696`.
- `coa_to_json` / `corpus_to_json` (main `src/autobook/contracts.py:403`, `:350`).
- Fixtures: main `tests/ledger/test_reader.py:35-58`. The in-process call: main
  `tests/test_backtest.py:111-125`.

## Housekeeping

- Scratch files are in `$PDCA_WORKTREE/.scratch/r7/`: the repro ledgers and plugins, v6's
  `cli.py` and test extracts, the mutation driver and its scratch bundles, logs, and the
  pristine tree. The repository's `info/exclude` lists `.scratch/`, so none of it is in the
  diff or the index. I left it for the harness and ran no `rm` on harness roots.
- The worktree index holds the full patch, staged, and equals `patch.diff`.
- No external dependency was missing. Docker is needed only by `C4-testenv-collect`, as
  the brief records, and the test module's imports are unchanged from v6 (the new plugins
  import only `asyncio`, at run time). Nothing was pushed and no PR was opened.
- `deferred-findings.json` is empty. The round-6 §6 plan-advisory items (the exit-code
  mapping, load-error exit 2, installed-entry-point coverage) are untouched, as the
  sign-off asks.
