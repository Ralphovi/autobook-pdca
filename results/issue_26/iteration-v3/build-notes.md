# Build notes — issue 26 / autobook-export-command (iteration 3)

Built on `main` @ `3c76fbe`, in `$PDCA_WORKTREE`. "main `:N`" means the pre-patch
tree. "patched `:N`" means the tree with `patch.diff` applied. Iteration 3 starts
from `iteration-v2/patch.diff` unchanged and adds the changes below. Everything
not listed here is as described in `iteration-v2/build-notes.md`.

## Carry-forward: what changed in iteration 3

### Finding 1 (C5): plugin writes to file descriptor 1 reached the contract stream

**Cause.** Iteration 2 used only `contextlib.redirect_stdout(sys.stderr)`
(v2 `cli.py:80`). That swaps the Python object `sys.stdout` and nothing else. A
plugin that calls `os.write(1, …)` or `sys.__stdout__.write(…)`, or that is C code
writing to stdout, writes to descriptor 1. That is the installed command's
standard output, so a notice landed in front of the JSON.

**Fix.** `_stdout_to_stderr()` (patched `src/autobook/cli.py:155-176`) wraps
`reader.read` (patched `:86-87`) and does four things:
- It flushes `sys.stdout` and `sys.__stdout__` first, so that output written
  before the load still goes to stdout.
- It `os.dup`s descriptor 1, then `os.dup2(2, 1)` points it at stderr.
- It also keeps the `redirect_stdout` swap, which in-process callers whose
  `sys.stdout` is not descriptor 1 still need.
- In `finally`, it flushes `sys.__stdout__` while descriptor 1 still points at
  stderr, so buffered plugin text cannot follow later into the contracts. Then it
  restores descriptor 1 and closes the duplicate.

If descriptor 1 is already closed, `os.dup` fails and no swap is done (`:163-166`):
nothing written there reaches anyone. `_flush` (`:179-184`) ignores `None` and
closed or broken streams. Only the load is redirected. `.coa()` and `.corpus()`
run no plugin code, and `_write` is unchanged.

**Test.** `test_what_a_plugin_writes_to_descriptor_1_stays_off_standard_output`
(patched `tests/ledger/test_export.py:210-238`) uses `capfd`, which captures at
the descriptor level. A real plugin on disk does three writes:
- `os.write(1, …)` at import,
- `os.write(1, …)` in its callback,
- `sys.__stdout__.write(…)` without flushing.

The test asserts that stdout is *exactly* the `coa` document plus a newline, and
that all three notices are on stderr. The expected `coa` comes from the same ledger
without the plugin directive, in a sibling directory. A second load of the plugin
ledger would run the plugin again, outside the command; my first draft did that,
and the notice leaked to the terminal.

Process-level check: I ran `python -c "…autobook.cli.main…" export … --contract coa`
as a real process against such a plugin. It exited 0, the stdout file held only
the JSON line, and all four notices (including a `print`) were on stderr.

### Finding 2 (T5): an `ExceptionGroup` kept its frames and lost its sub-exception

**Cause.** As the finding says, v2 `_without_frames` (v2 `cli.py:102-124`) looked
for the plain marker. That marker is a substring of
`+ Exception Group Traceback (most recent call last):`. It then kept the lines at
the "outer indent". In a group, those are the `|`-margined frame lines and not the
sub-exceptions.

**Fix.** I replaced the "keep only the last exception" rule with "drop the frames,
keep every exception line", based on how Python's traceback format is laid out
(patched `cli.py:41-44`, `:114-152`):
- `_TRACEBACK` matches both header forms: plain, and `+ Exception Group …`.
- After each header (the first one and any nested one), the first line sets the
  frame indent. Every line indented at least that far is skipped: the
  `File "…", line …` line, its source line, the `~^^^` markers, and
  `[Previous line repeated …]`. The first line indented less (the exception line)
  ends the skip. A group's `|` margin counts as indent (`line.lstrip(" |")`), so
  this works the same at every nesting depth.
- Headers and blank lines are dropped. Everything else is kept in order: message
  lines and notes, the chain lines ("The above exception was the direct cause…" /
  "During handling…"), and the group separators (`+-+---- 1 ----`) with the
  sub-exceptions.
- The first kept line goes after the reader's `file:line:` and Beancount's words,
  so a single-exception error is still one line:
  `<load>:0: Error applying plugin "x": RuntimeError: …`. The other lines are
  dedented and indented by 2.

Example output (Python 3.14):
```
<load>:0: Error applying plugin "x": ExceptionGroup: broke (2 sub-exceptions)
  +-+---------------- 1 ----------------
    | ValueError: first
    +---------------- 2 ----------------
    | KeyError: 'second'
    +------------------------------------
```

**Behaviour change from v2, on purpose:** a chained cause is now shown. For
`raise RuntimeError(…) from ValueError(…)` the output reads
`ValueError: the first fault` / `The above exception was the direct cause…` /
`RuntimeError: the plugin broke`, in Python's order. v2 dropped the cause, and its
test asserted that "the first fault" did not appear. I changed that expectation
for two reasons. It is the same mistake the finding names for groups ("loses the
real error"): the cause is often the error that actually happened. And one rule,
"no frames, every exception", is easier to state and check than "the last chain
link, but the whole group tree". ch.5 says so (patched
`05-building-block-view.md:999-1005`).

**The catch-all path** (plugin raises *at import* or exits; patched `cli.py:93-97`)
now formats the exception with `traceback.format_exception(exc)` and passes it
through the same `_without_frames`. v2 printed `f"{type}: {exc}"`. For an
`ExceptionGroup` raised at import, that printed only `eg (1 sub-exception)` and
lost the sub-exception, which is the same defect on the other path. Output for
the existing cases is unchanged (`cannot read the ledger: SystemExit: 0`,
`…: RuntimeError: the plugin broke`).

**Tests** (patched `tests/ledger/test_export.py`):
- `…_is_reported_without_frames` (`:279-362`) now takes a list of expected lines.
  The first must be a whole stderr line `<load>:0: …`. The rest must follow it in
  order. No line may contain `Traceback` or `File "`, and none may start with
  `raise `, `fail()`, `~` or `^`.
  - New case `raises-group`: a group of a plain `ValueError` and a `KeyError` that
    was *raised* in a helper, so the sub-exception has its own nested
    `| Traceback` with frames. That exercises the nested-header path.
  - `raises-chained` now expects the cause line, the chain line and the final
    exception.
- `…_ends_the_load_prints_no_contract` (`:365-407`) now takes the expected reasons
  per case. New case `raises-group-on-import` covers the catch-all path.
- `assert_reported` (`:244-250`) also asserts `'File "' not in err` for every
  failure test.

**Python versions.** CI runs 3.11–3.14 (`.github/workflows/ci.yml:72`). I ran the
function on Beancount-shaped text (`format_exc().replace("\n", "\n  ")`) for a
group with a raised sub-exception, a chain, and a `RecursionError`, under 3.12.15,
3.13.17 and 3.14.4 (uv-managed and system interpreters). The output was identical,
with no frames left. 3.11 is not installed here. Its group and caret format is the
one 3.12 kept, but **I have not run it on 3.11**; CI's 3.11 leg will.

**Rejected alternatives.**
- *Capture the exception object rather than parse text*, for example a
  `sys.monitoring` `EXCEPTION_HANDLED` hook (3.12+ only, so not on 3.11) or
  patching Beancount's `run_transformations`. Patching Beancount breaks the
  import boundary (`tests/test_import_boundary.py`), and both are more fragile
  than the documented, stable traceback layout.
- *Strip frames in `reader._describe`* (main `src/autobook/book/reader.py:699-702`).
  The brief puts `reader.py` out of scope.
- *Keep v2's "last exception only" rule and special-case groups.* That needs
  separate logic for the `|` margin and the separators to find the "last
  exception" inside a group tree, about +10 lines on top of v2's rule. It also
  still drops chained causes. The frame-skip rule handles plain, chained, nested
  and grouped tracebacks in one 20-line loop (`cli.py:128-152`).

### Rejected for finding 1

- *Run the load in a subprocess and capture its stdout.* The cost is about 25–40
  lines (a child entry point, pickling the `Reading` or re-serialising the
  contracts across the boundary, and passing errors and exit codes back). It also
  doubles start-up and moves the reader into another process, which the issue
  does not ask for. `dup2` costs about 22 lines (`:155-184`).
- *Redirect fd 1 for the whole command and write the contracts to the saved
  descriptor.* `_write` would then bypass `sys.stdout`, which the in-process
  tests and callers rely on (`capsys`). Scoping the redirect to the load gives
  the same result.

## Changes (whole patch)

| File | Where | What |
|---|---|---|
| `src/autobook/cli.py` (new) | patched `:1-210` | `main(argv) -> int` and the one subcommand `export`. New in iteration 3: `:41-44`, `:81-97`, `:114-184` |
| `pyproject.toml` | main `:34`, patched `:35-36` | `[project.scripts] autobook = "autobook.cli:main"` (unchanged from v2) |
| `docs/design/architecture/05-building-block-view.md` | main `:26`, `:37-39`, `:972-973` | package row; §5.5 `autobook export`. Iteration 3 rewords the Output paragraph, patched `:996-1006` |
| `docs/design/architecture/09-build-order-and-roadmap.md` | main `:46` | step 2 status (unchanged from v2) |
| `tests/ledger/test_export.py` (new) | patched `:1-475` | 33 tests. Copies are at the bundle root and under `tests/ledger/` |

Peers mirrored (as in v2): `trial._parser` / `_fail` / `main`
(`src/autobook/pipeline/trial.py:389`, `:411`, `:441`); `reader.read`, `.coa()`,
`.corpus()` (`src/autobook/book/reader.py:200`, `:185`, `:190`);
`coa_to_json` / `corpus_to_json` (`src/autobook/contracts.py:403`, `:350`);
fixtures `tests/ledger/test_reader.py:35-58`; the in-process call
`tests/test_backtest.py:111`.

## Still carried over, not changed (deferred to the human)

- **UTF-8 via `reconfigure`** (`_write`, patched `:187-200`). This is the deferred
  C5 finding: it mutates an in-process caller's stream. It is held in
  `deferred-findings.json`, so I did not touch it.
- **A write failure can leave partial output** (deferred C1/C3). It is documented
  in ch.5. I did not touch it.
- **Catch-all including `SystemExit`** (`:93-97`). A `BaseExceptionGroup` that
  wraps a non-`Exception` (for example `KeyboardInterrupt`) is still not caught.
  That is deliberate: interrupting the process should still interrupt it.
- **C-level stdio buffers**: text a C extension leaves in libc's `stdout` buffer
  without flushing is outside Python's reach. If it is flushed after the restore,
  it could still reach stdout. No plugin in scope does this.
- Exit codes are unchanged: 2 for usage and configuration errors; 2,
  provisionally, for load errors and refusals, chosen without parsing any message.

## Verification

- `engine/scripts/run-verify.sh`: **C4 PASS. Red without the fix: 33 of 33 failed**,
  0 collection errors (the test imports only `contracts`, `reader` and `trial` at
  module level). Green with it.
- `engine/nox.sh gate` on the worktree: success (fmt, lint, `mypy --strict`, tests
  498 passed / 1 skipped / 7 deselected, licences, typos, docs).
- `pre-commit run --files <touched>` (the target's hooks: forbid-machine-local
  files, gitleaks ×2): passed. `gitleaks stdin` over `patch.diff`: no leaks.
  `git diff --cached --check`: clean. Ruff (the gate's pinned version) left both
  files unchanged.
- Not covered, per the brief: the installed executable. For the human: `uv sync`,
  then `autobook export --help`. The process-level `python -c` run above is the
  closest I came.

## Refuting the test

**(a) Genuine red?** Yes, on three levels.
1. C4's red leg reverts every production hunk, and all 33 tests fail as real
   failures (`KeyError: 'scripts'` inside the test), not collection errors.
2. For this iteration's findings, I swapped in iteration 2's `cli.py` (extracted
   from `iteration-v2/patch.diff`) and ran the same tests. Exactly four failed:
   - `…descriptor_1…`
   - `raises-chained` (its expectation changed on purpose)
   - `raises-group`
   - `raises-group-on-import`

   The other 29 passed.
3. Mutations, each reverted afterwards:
   - Dropping the `finally` flush of `sys.__stdout__` (`:174`) fails the
     descriptor test (the buffered notice leaks).
   - Dropping `os.dup2(2, 1)` (`:169`) fails it too.
   - Changing `indent >= frames` to `>` (`:139`) fails 8 traceback tests.

   After all of this, `git diff` is empty and the staged tree is byte-identical
   to `patch.diff` (checked with `cmp`).

**(b) Production path?** Yes. Every test reads `[project.scripts]["autobook"]`
from the real `pyproject.toml`, imports what it names, and calls it. The reader,
Beancount's loader and plugin runner (which writes the real traceback text),
`traceback.format_exception`, the contracts and `trial.main` are all real. The
descriptor test uses `capfd`, so the real `dup2` runs on real descriptors. The
only stand-ins are the broken output streams in the write-failure test, which is
unchanged from v2.

**(c) Fixture includes the fault?** Yes.
- Each traceback test first asserts that the reader's error really contains
  `Traceback`.
- The `raises-group` plugin really raises an `ExceptionGroup` from inside a
  Beancount callback, with a sub-exception that has its own nested traceback.
- The import-time group really propagates through `reader.read`.
- The descriptor test's plugin really writes to descriptor 1 and leaves text in
  `sys.__stdout__`'s buffer. Without the fix, that text lands in captured stdout
  (the red run above).

All ledgers, memos and plugin texts are invented.

## Housekeeping

- Scratch probes are in `$PDCA_WORKTREE/.scratch/`. That directory is
  listed in the worktree's `info/exclude`, so it is not in the diff or the index.
  I did not remove it; the harness reclaims the worktree.
- The worktree index holds the full patch, staged.
- No external dependency was missing. Nothing was pushed and no PR was opened.
