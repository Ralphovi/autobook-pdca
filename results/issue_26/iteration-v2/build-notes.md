# Build notes — issue 26 / autobook-export-command (iteration 2)

Built on `main` @ `3c76fbe`, in `$PDCA_WORKTREE`. "main `:N`" is the pre-patch
tree; "patched `:N`" is the tree with `patch.diff` applied. Iteration 2 starts from
`iteration-v1/patch.diff` unchanged, plus the changes below.

## Carry-forward: what changed in iteration 2

**Finding (T5):** if a plugin's *callback* raised `RuntimeError`, the command exited
2 with empty stdout but printed a traceback on stderr.

**Cause.** Beancount does not let that exception through. `run_transformations`
catches it and records a `LoadError` whose message is
`traceback.format_exc()`, with every line indented by two spaces
(`beancount/loader.py:716-733` in the instance venv; the `ImportError` branch at
`:690-699` does the same for a plugin that cannot be imported). So the error
reaches `export` as a reader load error, `<load>:0: Error applying plugin "x":
Traceback (most recent call last): …` (`reader._describe`,
`src/autobook/book/reader.py:699-702`). Iteration 1 passed `str(LedgerLoadError)`
straight through (v1 `cli.py:79-80`). The traceback was inside the reader's own
message, so my `except` catch-all never saw it, and my tests covered only plugins
that raise *at import*, which Beancount does let through.

**Fix (patched `src/autobook/cli.py`).**
- `:82-83`: if `reading.errors` is not empty, report them through `_load_errors`
  before calling `.coa()`. Iteration 1 printed `str(exc)` of the `LedgerLoadError`
  instead. The header text is the same as the reader's (`reader.py:197`).
- `:102-124`: `_without_frames` keeps everything before the *first*
  `Traceback (most recent call last):` (the reader's `file:line:` and Beancount's
  words). From the *last* traceback it keeps the lines at that traceback's outer
  indent, which are the exception lines, since frames and source lines are indented
  further. They are joined on one line. A message with no traceback is returned
  unchanged, so ordinary load errors still print exactly as the reader's
  `file:line: message` (criterion (3)).
- `:38`: the marker constant. `:75-77`: the comment now says that only the
  traceback is cut. `cli.py` still does not import `beancount`.
- ch.5 §5.5 Output paragraph (patched
  `docs/design/architecture/05-building-block-view.md:1001-1006`) says the same,
  and the "one exception is…" sentence is reworded so that "exception" no longer
  appears with two meanings.

**Tests added (patched `tests/ledger/test_export.py:245-300`).** Real plugins on
disk, loaded by the real reader and Beancount:
- `raises`: the callback raises `RuntimeError`. This is the reviewer's case.
- `raises-chained`: `raise … from ValueError(...)`. This shows that the earlier
  traceback in the chain is dropped too ("the first fault" must not appear).
- `missing`: a `plugin` directive naming a module that does not exist. This is
  Beancount's `ImportError` branch, which formats a traceback in the same way.

Each test first asserts that the reader's error really contains `Traceback`, so
the fixture includes the fault. Then it asserts: exit `!= 0`, empty stdout, the
exact line `<load>:0: Error applying plugin "…": RuntimeError: the plugin broke`,
and none of `Traceback`, `File "`, the source line or the chained cause. I also
added `exits-0-while-loading` (callback `raise SystemExit(0)`) to the existing
plugin test at `:302-313`. Beancount re-raises `SystemExit` from a callback
(`loader.py:722-723`), and the iteration-1 catch-all already handled it, but no
test covered it.

**Rejected alternatives.**
- *Keep only the last non-blank line.* That is shorter by about 2 lines, but it
  cuts an exception message that spans several lines down to its last line, and it
  breaks the chained case only by luck. The outer-indent rule costs 3 lines
  (`_indent` plus `min`).
- *Fix it in the reader*, i.e. have `_describe` strip frames. Ruled out: the brief
  puts any `reader.py` change out of scope, and other reader callers may want the
  full text.
- *Make Beancount re-raise the plugin's exception* so that the catch-all sees it.
  The installed Beancount has no switch for that (`run_transformations` re-raises
  only `SystemExit`, `loader.py:722-723`). Patching the loader from `cli.py` would
  break the import boundary (`cli.py` must not import `beancount`). It would also
  turn a ledger-content failure (a load error) into the "cannot read the ledger"
  path.

## Changes (whole patch)

| File | Where | What |
|---|---|---|
| `src/autobook/cli.py` (new) | patched `:1-150` | `main(argv) -> int` and the one subcommand `export` |
| `pyproject.toml` | main `:34`, patched `:35-36` | `[project.scripts] autobook = "autobook.cli:main"` |
| `docs/design/architecture/05-building-block-view.md` | main `:26` (new row patched `:27`), main `:37-39`, main `:972-973` (patched `:973-1017`) | package-layout row; drops "has no module yet" and "only the backtest exists"; `### autobook export` with its flags, output and exit codes |
| `docs/design/architecture/09-build-order-and-roadmap.md` | main `:46` | step 2 status: the reader and `autobook export` are built |
| `tests/ledger/test_export.py` (new) | patched `:1-394` | 30 tests (a copy is in the bundle root) |

Peers mirrored: `trial._parser` / `_fail` / `main`
(`src/autobook/pipeline/trial.py:389`, `:411`, `:441`); `reader.read`, `.coa()`,
`.corpus()` (`src/autobook/book/reader.py:200`, `:185`, `:190`);
`coa_to_json` / `corpus_to_json` (`src/autobook/contracts.py:403`, `:350`);
fixtures `tests/ledger/test_reader.py:35-58`; the in-process CLI call
`tests/test_backtest.py:111`.

## Carried over from iteration 1, not changed (please weigh at sign-off)

1. **Plugin prints go to stderr** (patched `cli.py:80`, `redirect_stdout`). Writes
   to fd 1 or `sys.__stdout__` are not redirected. The fd-level `dup2` version
   costs about 10 lines more and was not done. The docs claim only "through
   Python's `sys.stdout`".
2. **Catch-all, including `SystemExit`** (`:87-90`). Its cost: a real Autobook bug
   during the load shows only its type and message.
3. **UTF-8 stdout via `reconfigure`** (`_write`, `:127-…`). The deferred C5
   finding (it mutates an in-process caller's stream) is held for the human, as the
   carry-forward says. I did not touch it.
4. **A write failure can leave partial output** (deferred C3). Documented in ch.5.
   I did not touch it.
- Exit codes: 2 for usage/configuration errors; 2, provisionally, for load errors
  and refusals, chosen without parsing any message (brief Scope › Failure).

## Verification

- `./engine/nox.sh gate` on the worktree: success. That covers fmt, lint,
  `mypy --strict`, tests (495 passed, 1 skipped, 7 deselected), licences, typos and
  docs.
- `ruff format` / `ruff check` (the gate's pinned ruff in `.nox/fmt`) on the
  touched files: unchanged, clean. `git diff --cached --check`: clean.
  `gitleaks stdin` over the patch: no leaks.
- `engine/scripts/run-verify.sh`: **C4 PASS. Without the fix, all 30 tests fail; with
  it, all pass**, with no collection error.
- Before the fix (iteration-1 `cli.py` plus the new tests), the same runner showed
  exactly the 3 new traceback cases failing (`raises`, `raises-chained`,
  `missing`). For example, stderr had
  `…"autobook_test_export_failing": Traceback (most rec…`.
- Not covered, per the brief: the installed executable. That is for the human:
  `uv sync`, then `autobook export --help`.

## Refuting the test

**(a) Genuine red?** Yes, on two levels. (1) The C4 red leg reverts every
production hunk: 30/30 tests fail, with no collection error (the test imports
only `contracts`, `reader` and `trial` at module level). (2) For this
iteration's finding: run against iteration 1's `cli.py`, the three new cases fail
and the rest pass. Mutation: changing `partition` to `rpartition` for `head`
(`cli.py:115`) fails `raises-chained` only. After that the tree was restored, and
`git diff --cached` is byte-identical to `patch.diff`.

**(b) Production path?** Yes. Each test reads `[project.scripts]["autobook"]` from
the real `pyproject.toml`, imports the module and function it names, and calls
it. The reader, Beancount's loader and plugin runner, the contracts and
`trial.main` are all real. The only stand-ins are the broken output *streams* in
the write-failure test.

**(c) Fixture includes the fault?** Yes. Each fixture is a real ledger on disk
with a real plugin module (or a missing one). Each traceback test asserts that the
reader's error contains `Traceback` before running the command, so the test
cannot pass on a fixture that lacks the fault. Other fixtures: a close before the
open, an included `insert_pythonpath`, plugins that raise or exit at import or
while loading, a missing path, a directory, and unknown accounts next to a valid
one. Everything is invented.

## Housekeeping

- I sent the nox gate's output to `/tmp/issue26-gate.log`, which is outside the
  worktree and the bundle. I should not have. It is harmless, and I did not remove
  it.
- The worktree index has the patch staged (`git apply --index` and `git add -A`).
- No external dependency was missing. Nothing was pushed and no PR was opened.
