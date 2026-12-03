# Build notes — issue 26 / autobook-export-command (iteration 6)

Built on `main` @ `3c76fbe`, in `$PDCA_WORKTREE`. "main `:N`" means the pre-patch
tree. "patched `:N`" means the tree with `patch.diff` applied. `patch.diff` is the
whole change against `main` (five files).

This iteration starts from `iteration-v5/patch.diff`, applied unchanged. As the
round-5 sign-off asks, it fixes the two open items in `src/autobook/cli.py`, each with
a test that fails before the fix. The CLI surface, the round-3/4 fixes, the T5
traceback rule and the rest of the design are unchanged. Changes from v5: `cli.py`
+61/−19 patch lines, the test file +69/−4, ch.5 +8/−6. pyproject.toml and ch.9 are
byte-identical to v5. Anything not listed below is as `iteration-v5/build-notes.md`
describes it.

One addition goes beyond the two items: `_fail` now works when standard error is closed
(§1b). Item 1's own test needs it, and without it a usage error exits 1 instead of the
pinned 2. It is listed separately so the human can veto it.

## Reproduced on v5 first

I ran a scratch ledger with a plugin that calls `os.write(1, …)` at import and in
`run()`. A Python launcher closed descriptor 2 and exec'd the interpreter, so it started
the way `2>&-` starts it, with `sys.stderr` set to None.

- **Success path (`--contract corpus`).** Stdout was `NOISE at import`, then `NOISE while
  loading`, then the JSON. Exit 0. This is adversary #1.
- **Usage error (unknown `--source-account`).** Exit **1**, and the 36 bytes of plugin
  noise were on stdout. Two things go wrong. The leak breaks "nothing at all" on failure.
  Then `_fail` raises `AttributeError` on `sys.stderr` being None, so the pinned 2 becomes
  1.
- **stdin and stderr both closed.** Exit 1. `os.dup(1)` took descriptor 0, then
  `os.dup2(2, 1)` raised EBADF.
- **A plugin that runs `open(__file__ + '.absent')` at import.** stderr was only
  `error: [Errno 2] No such file or directory: '…absent'`, exit 2. This is adversary #2.

A shell-script wrapper does **not** reproduce the closed-stderr case on this machine:
bash, running a script with descriptor 2 closed, hands its children descriptor 2 open on
`/dev/null`. So the test closes descriptor 2 itself in a Python launcher. It does not rely
on a shell.

## 1. Closed stderr leaked plugin output into the contracts (§6 C5 / adversary #1)

**Cause.** v5 `_stdout_kept` (v5 `cli.py:197`, `:202`) took `os.dup(1)`, which returns the
lowest free descriptor. With descriptor 2 closed, that is 2, so the "kept" copy *was*
descriptor 2. `os.dup2(2, 1)` then pointed descriptor 1 back at the real stdout, and
nothing was set aside.

**Fix (the human's remedy, exactly).** Patched `src/autobook/cli.py:220-250`:
- The copy is `fcntl.fcntl(1, fcntl.F_DUPFD_CLOEXEC, 3)` (`:226`): at descriptor 3 or
  higher, close-on-exec like `os.dup`'s, so a program a plugin starts does not inherit
  it. `import fcntl` is at `:19`. The project is Linux-only (`pyproject.toml`
  classifiers, CI `ubuntu-latest`), and mypy with `python_version = "3.11"` accepts the
  constant. I checked that it exists on 3.12, 3.13 and 3.14.
- New `_descriptor_1_aside()` (`:240-250`) asks whether descriptor 2 is open with
  `fcntl(2, F_GETFD)`, which raises EBADF if it is closed.
  - If it is open, it calls `os.dup2(2, 1)`, as before.
  - If it is closed, it opens `os.devnull` write-only, calls `dup2` onto 1, and closes the
    temporary descriptor. The temporary lands at the lowest free descriptor, usually 2,
    so 2 is left closed as it was found.
- Docstrings say so: the module (`:10`), `_stdout_kept` (`:210-212`, `:215-216`) and
  `main` (`:318-319`). So does ch.5 §5.5 (patched `05-building-block-view.md:1001-1008`).

I first wrote an "open *for writing*" check (`F_GETFL` access mode), to cover a
read-only descriptor 2. I replaced it with the literal "is it open" check, for three
reasons. The human's remedy says "if descriptor 2 is not open". A read-only stderr does
not exist in practice. And no test exercised that branch. Either way nothing reaches the
real stdout: with a read-only descriptor 2, a plugin's write to descriptor 1 gets EBADF.

**Test.** `test_with_standard_error_closed_what_a_plugin_writes_stays_off_standard_output`
(patched `tests/ledger/test_export.py:407-440`) is a subprocess test.
- `STDERR_CLOSED` (`:54-56`) is a three-line Python launcher. It runs `os.close(2)` and
  then `os.execv`s the console-script command the other subprocess tests use (`command()`,
  which reads `[project.scripts]`). stdin is `/dev/null`, so the case is exactly the
  reported one (only 2 closed).
- The plugin calls `os.write(1, …)` at import and while loading.
- **`exported`**: exit 0, stdout is exactly the corpus line of the same ledger without the
  plugin (`quiet_corpus`). This is the human's requested check, "stdout holds only the
  JSON".
- **`usage-error`**: an unknown `--source-account`. Exit 2 and empty stdout.
- Both assert `child.stderr == b""`. That also checks the fixture: if descriptor 2 were
  still open, the plugin's text or the error would show up there.

## 1b. `_fail` with standard error closed (addition, for the human's review)

**Why it is here.** In the environments item 1 is about (cron, supervisors started with
`2>&-`), Python sets `sys.stderr` to None. v5's `_fail` then raised `AttributeError`, so
every failure exited **1**. The brief pins 2 for usage errors (criterion (5)), and a driver
branches on these codes (proposal 0005 §4.3). Item 1's `usage-error` case would fail
without this change, so the stdout fix alone does not make the closed-stderr run correct.

**Fix.** Patched `cli.py:91-96`: `_fail(message, code=_EXIT_USAGE)` writes inside
`contextlib.suppress(AttributeError, OSError, ValueError)`, the same triple `_write`
already uses for a closed or `None` stdout (`:294`). The exit code is returned whatever
happens.

The Ctrl-C path now goes through it too: `return _fail("interrupted",
_EXIT_INTERRUPTED)` (`:325`) instead of a bare `sys.stderr.write`. The output with stderr
open is unchanged (`error: interrupted\n`, 130), and the interrupt test still passes on it.
argparse already copes with a None stderr (its `_print_message` catches `AttributeError`),
so missing arguments still raise `SystemExit(2)`.

**Cost of leaving it out:** 0 lines, but a usage error under `2>&-` exits 1 and item 1's
`usage-error` case stays red. The `fail-not-tolerant` mutation below shows the case
catches exactly this.

## 2. A plugin's OSError was reported as a ledger-path error (§6 adversary #2)

**Cause.** v5 `cli.py:107` caught every `OSError` from `reader.read` and printed
`str(exc)` bare. That catch was meant for the reader's own `FileNotFoundError("<path>
is not a file")` (main `src/autobook/book/reader.py:691-696`, raised at `:695`). But it
also caught any `OSError` a plugin raises at import. Beancount 3.2.3 turns only
`ImportError` into a load error (`beancount/loader.py:688-691`); an `OSError` raised while
a plugin *runs* becomes a load error (`:721`), so that one was never affected.

**Fix.** Patched `cli.py:112-121`, `:135-148`:
- `OSError` is gone from the bare tuple, which now holds only the reader's own refusal and
  load-error classes (`:112`). Every `OSError` reaches the general branch and is reported
  as `cannot read the ledger: <Type>: <message>`, without stack frames, through the
  existing `_without_frames` (`:120-121`).
- One exception is made there (`:115-116`): `_not_a_file(exc)` (`:135-148`) is true only
  for a `FileNotFoundError` whose traceback ends in `reader._absolute`, the frame of the
  path check itself (`raised.tb_frame.f_code is reader._absolute.__code__`). That keeps
  the bare `error: <abs path> is not a file` for the reader's own case, as the human asked.
  Exit 2 in both branches (`_fail`).

**Why by raise site.** The two cases share a class, and a plugin can give a
`FileNotFoundError` any wording, even the reader's. The brief rules out the other
discriminators: "Do must not parse refusal messages" and "must not add an exception
subclass to `reader.py`", and `reader.py` changes are out of scope. The raise site is the
one exact fact left. The cost is a reference to the reader's private `_absolute`, which
`_not_a_file`'s docstring names. Ruff has no `SLF` rule selected, and mypy checks the
attribute, so a rename fails type-checking, not silently.

**Tests.**
- Three rows added to `test_a_plugin_that_ends_the_load_prints_no_contract` (patched
  `test_export.py:587-607`, ids `:614-616`):
  - `opens-a-missing-file-on-import`: `open(__file__ + '.absent')`, the human's case.
    Asserts the `cannot read the ledger: FileNotFoundError: [Errno 2] …` prefix and the
    plugin's path.
  - `raises-not-a-file-on-import`: `FileNotFoundError('rules.txt is not a file')`, with no
    errno and the reader's wording. It pins that the decision is not made by class,
    errno or message.
  - `raises-oserror-on-import`: a `PermissionError`. It pins that every other `OSError`
    goes the same way.
- `test_a_ledger_path_that_is_not_a_file_is_a_usage_error` (`:787-796`) now asserts the
  exact `("", "error: <path> is not a file\n")`. v5 checked substrings, which a
  `cannot read the ledger:` prefix would still have satisfied. It is green on v5 and
  green now. It pins the "keep the bare report" half; the `path-check-prefixed` mutation
  shows it binds.

## Rejected alternatives (with cost)

- **Pre-check `--ledger` in the CLI** (`if not ledger.is_file(): return
  _fail(f"{os.path.abspath(ledger)} is not a file")`, and drop `OSError` from the
  tuple). This is about 3 lines against the 16 I wrote (`_not_a_file` 14, plus the
  2-line branch), so it is cheaper. It was rejected because it re-implements the reader's
  rule and wording in a second place, which can drift (a reader that later accepts a FIFO
  main file, or rewords the message). It also stops using the reader's own
  `FileNotFoundError`, which the human named ("FileNotFoundError from the path check,
  reader.py:694-695"); that exception would then only appear in a race and get the
  prefixed report.
- **`errno is None` as the test** (1 line). A plugin's `FileNotFoundError("…")` has no
  errno either, so it would be reported bare again. The `by-errno` mutation is caught by
  `raises-not-a-file-on-import`.
- **Any frame of the reader in the traceback**, rather than the innermost one. With a
  deleted working directory, `os.path.abspath` inside `_absolute` raises a bare
  `[Errno 2]`, which would then also be reported as the path check. The innermost-frame
  rule sends that case through `cannot read the ledger:`, which says more.
- **Also pointing a closed descriptor 2 at `/dev/null`.** That would protect plugin
  writes to descriptor 2 from a later `open()` landing there. It is not a stdout leak and
  not what was asked, so I left it out (0 lines).

## What a test cannot reach (stated, not claimed)

- **`/dev/null` cannot be opened while stderr is closed.** `os.open` in
  `_descriptor_1_aside` would raise, the run would end before anything is written (exit
  1, empty stdout), and there would be no stderr to show the traceback on. This is not
  reachable on a normal system; I did not add a branch for it.
- **The process is out of descriptors** at the copy (`F_DUPFD` fails with EMFILE or
  EINVAL). That is the same `except OSError → kept = None` as v5's `os.dup`. Python cannot
  import anything with a limit that low, so it is not reachable either.
- **A plugin that closes descriptors ≥ 3, or `dup2`s onto 1 itself.** This is code
  running as the user, out of the threat model (security review, round 5). It is unchanged
  from v5.
- **Python 3.11** is not installed here (3.12, 3.13 and 3.14 are). CI's 3.11 leg runs the
  tests. `fcntl.F_DUPFD_CLOEXEC`, `F_GETFD` and the traceback attributes are older than
  3.11, and mypy strict with `python_version = "3.11"` passes.

## Verification

- **C4, `engine/scripts/run-verify.sh`** (the project's runner, with `PDCA_BUNDLE` and
  `PDCA_WORKTREE` set) on the final `patch.diff`: **PASS**. It was red without the fix
  (51 of 51 failed) and green with it (51 passed). There were 0 import or collection
  errors on both legs.
  - Every in-process red is `KeyError: 'scripts'` inside the test.
  - The two closed-stderr cases are red because the child exits 1. Its `KeyError`
    traceback goes to the closed stderr.
- **This iteration's tests against v5's `cli.py`** (extracted from
  `iteration-v5/patch.diff`, run through the same runner): exactly the 5 new cases failed
  and the other 46 passed.
  - `exported`: stdout was `written at import\nwritten while loading\n{…}`.
  - `usage-error`: `returncode=1`, with the noise on stdout.
  - The three OSError rows: the bare `error: …` with no prefix.
- **Mutations of the final code**, one at a time, through the runner's green leg (scratch
  bundles; `src/autobook/cli.py` was restored from the index after each). Every mutation
  was killed, by exactly the tests named:

  | Mutation | Tests that failed |
  |---|---|
  | `os.dup(1)` instead of `F_DUPFD_CLOEXEC, 3` | closed-stderr `exported`, `usage-error` |
  | no devnull branch (`os.dup2(2, 1)` always) | closed-stderr `exported`, `usage-error` |
  | `_fail` without the suppress | closed-stderr `usage-error` |
  | path check prefixed too (`if False:`) | not-a-file `[.]`, `[absent.beancount]` |
  | `_not_a_file` by class only | `opens-a-missing-file-…`, `raises-not-a-file-…` |
  | `_not_a_file` by `errno is None` | `raises-not-a-file-on-import` |
  | `OSError` put back in the bare tuple | all three OSError rows |

- **`engine/nox.sh gate`** on the final tree: all eight sessions succeeded (fmt, lint,
  mypy strict on 50 files, test-3.14 with 516 passed / 1 skipped / 7 deselected, licences,
  typos, docs).
- **The target's commit hooks.** `pre-commit run --files <the 5 files>` passed:
  forbid-machine-local-files skipped (no match), gitleaks, and gitleaks on staged blobs.
  `git diff --cached --check` is clean. Ruff 0.14.2 (the gate's pin) leaves both Python
  files unchanged.
- **Clean apply.** `patch.diff` applies to a pristine `git archive 3c76fbe` (with git's
  repository discovery fenced off) and reproduces all five worktree files byte for byte.
  The worktree index equals `patch.diff`.
- **The installed console script**, `.nox/test-3-14/bin/autobook`, generated from
  `[project.scripts]` (an editable install of the worktree), driven with real shell
  redirections:
  - `export … --contract corpus > corpus.json 2>&-` with the noisy plugin: exit 0, and
    the file is the JSON only. `python -m autobook.pipeline.trial backtest --corpus
    corpus.json …` exits 0 on it.
  - The same run with an unknown `--source-account`: exit 2, 0 bytes on stdout.
  - `<&- 2>&-`: exit 0, byte-identical to the run above.
  - With stderr open, the plugin text goes to stderr and the JSON to stdout.
  - Plugin `OSError`: `error: cannot read the ledger: FileNotFoundError: [Errno 2] No such
    file or directory: '…absent'`, exit 2, empty stdout.
  - Missing ledger: `error: <abs path> is not a file`, exit 2.
  - `export --help`: exit 0.

## Refuting the test

**(a) Genuine red? Yes.**
- C4's red leg reverts every production hunk. All 51 tests fail inside the test, with no
  collection error.
- Against v5's production code, exactly the 5 new cases fail, each for the reported
  defect (see Verification).
- Seven mutations of the fix are each killed by the tests that bind that part.

**(b) Production path? Yes.**
- The closed-stderr test runs the console-script lookup (`[project.scripts]` →
  `importlib`) in a real child process whose descriptor 2 really is closed at exec.
  Python's own startup, not a simulation, sets `sys.stderr` to None there.
- The OSError rows go through the real Beancount loader importing a real plugin module.
- The not-a-file test goes through the reader's real `_absolute`.
- There is no mock and no copy of production code.

**(c) Fixture includes the fault? Yes.**
- The child's descriptor 2 is closed, which is what made v5 hand descriptor 2 to the
  copy. `child.stderr == b""` checks it in both cases.
- stdin is open, so the case is exactly the reported one.
- The plugin really writes to descriptor 1, at import and during the load.
- The OSError plugins really raise at import, which is the path Beancount does not catch.
- All ledgers, memos and plugins are invented (`BEISPIELMARKT`, renamed roots,
  `rules.txt`).

## Changes (whole patch)

| File | Where | What |
|---|---|---|
| `src/autobook/cli.py` (new) | patched `:1-325` | `main(argv) -> int` and the one subcommand `export`. New in iteration 6: `:10-11`, `:19`, `:91-96`, `:112-121`, `:135-148`, `:210-216`, `:223-232`, `:240-250`, `:318-319`, `:325` |
| `tests/ledger/test_export.py` (new) | patched `:1-882` | 51 test cases. New or changed in iteration 6: `:5-7`, `:54-56`, `:407-440`, `:587-607`, `:614-616`, `:795-796`. Copies are at the bundle root and under `tests/ledger/` |
| `pyproject.toml` | main `:34`, patched `:35-36` | `[project.scripts] autobook = "autobook.cli:main"` (unchanged from v5) |
| `docs/design/architecture/05-building-block-view.md` | main `:26`, `:37-39`, `:972-973` | package row; §5.5 `autobook export`. Iteration 6: Output (patched `:1001-1008`): stdout set aside to the null device when stderr is closed; with stderr closed, only the exit code |
| `docs/design/architecture/09-build-order-and-roadmap.md` | main `:46` | step 2 status (unchanged from v5) |

Peers mirrored (as in v5):
- `trial._parser` / `_fail` / `main` (main `src/autobook/pipeline/trial.py:389`,
  `:411-413`, `:441`). `_fail` keeps its shape (message in, code out, `sys.stderr`, no
  `print`), plus an optional code and the suppress.
- `reader.read`, `.coa()`, `.corpus()` (main `src/autobook/book/reader.py:200`, `:185`,
  `:190`); the path check `_absolute` at `:691-696`.
- `coa_to_json` / `corpus_to_json` (main `src/autobook/contracts.py:403`, `:350`).
- Fixtures: main `tests/ledger/test_reader.py:35-58`. The in-process call: main
  `tests/test_backtest.py:111-125`.

## Housekeeping

- Scratch files (repro ledger and plugins, the v5 `cli.py` extract, the mutation driver,
  scratch bundles, logs, the pristine tree) are in `$PDCA_WORKTREE/.scratch/`. The
  repository's `info/exclude` lists it, so it is not in the diff or the index. I left it
  for the harness. No `rm` was run.
- The worktree index holds the full patch, staged, and equals `patch.diff`.
- No external dependency was missing. Docker is needed only by `C4-testenv-collect`, as
  the brief records. Nothing was pushed, and no PR was opened.
- `deferred-findings.json` is empty (`{"items": []}`), and no deferred item was touched.
  The T5 traceback rule, the partial-output-on-failed-write exception and the CLI surface
  are unchanged, as the round-5 sign-off asks.
