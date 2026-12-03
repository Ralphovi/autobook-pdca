# Adversarial review — issue 26 / autobook-export-command (iteration 7)

Scope: this round's two fixes, the closed-stderr `sys.stdout` redirect and `BaseExceptionGroup` holding `SystemExit` or `KeyboardInterrupt`, plus a fresh check of the red→green evidence. Every probe ran against `$PDCA_TARGET` with the instance venv (Python 3.14, Beancount 3.2.3), from scratch copies in this sandbox.

**Verdict: I tried to refute the fix in the ways listed below and could not. There are no NEEDS-HUMAN findings.**

## Evidence: tried to refute it, could not

- **Green re-run.** `tests/ledger/test_export.py` gives 58 passed. That matches `gate-logs/C4-verify.log`.
- **The gate's red leg is weaker than it looks.** The gate's red comes from reverting the whole patch to `main`. With no `[project.scripts]` on `main`, every test fails, so that red alone does not show that this round's tests catch this round's defects. I closed the gap with mutants of `src/autobook/cli.py`. Each mutant turned the targeted tests red and left the rest green:
  - **M1:** `_sys_stdout_aside` always uses `redirect_stdout(sys.stderr)`, which is the round-6 behaviour (`cli.py:148-150`). It fails `test_with_standard_error_closed_…[exported]` (`tests/ledger/test_export.py:412`) and `test_with_no_sys_stderr_…` (`:448`).
  - **M2:** `_interrupted` with no group branch (`cli.py:167-168`). It fails both `…exit_or_interrupt_in_a_group…[*-interrupt]` cases (`:712`) and `test_an_interrupted_load_prints_no_contract[in-a-group]` (`:859`).
  - **M3:** `main` catches only `KeyboardInterrupt` (`cli.py:361`). The same 3 tests fail.
  - **M4:** the os.devnull stream is never closed (`cli.py:153-157`). It fails `:448`, through the `stream.closed` assertion.
  - **M5:** `except (Exception, SystemExit)` in place of `except BaseException` (`cli.py:114`). It fails both `…in_a_group…[*-exit]` cases and `…ends_the_load…[cancelled-on-import]`.
- **The tests use the production path, not a copy of it.**
  - Every test finds the entry point through `[project.scripts]` (`test_export.py:97-107`).
  - The plugins go through Beancount's real loader. None of them is a monkeypatched `reader.read`.
  - The closed-stderr case really closes descriptor 2 before `exec`, in a child process (`:56`, `:434-445`).
  - The Ctrl-C case sends a real SIGINT to a child process (`:874-893`).
- **The group test is not a tautology.** It compares the grouped exit code with the ungrouped one (`:727`), checks that the alone code is non-zero (`:728`), and checks the message text and that no frame is shown (`:729`, `assert_reported`).

## The fix: tried to break it, could not

- **Frames leaking or the real error being lost** (`_without_frames`, `cli.py:193-236`). I fuzzed it with:
  - chained causes and context;
  - nested `ExceptionGroup`s holding an OSError;
  - `BaseExceptionGroup([SystemExit(3), ValueError])`;
  - a 1100-deep recursion, which prints `[Previous line repeated]`;
  - a `RecursionError`;
  - a `SyntaxError` from `compile` and one from an import;
  - a note whose text looks like a frame.

  No stack frame survived, and the last exception line was always kept. The one frame-like line in the output was the note's own text, which should be kept. The pure function gives the same results under CPython 3.12 and 3.13.
- **Grouped exit and interrupt.**
  - `BaseExceptionGroup` holding `SystemExit` returns 2, like `SystemExit` on its own.
  - A group holding `KeyboardInterrupt`, nested or not, returns 130 with only `error: interrupted`.
  - With stderr closed, both return the same code and print nothing (`_fail` swallows the write, `cli.py:94`).
- **Closed stderr: a plugin that writes to `sys.stdout` / `print`.** It returns 0 and standard output holds only the corpus (checked with a real `2>&-`).
- **Not a refutation, noted for completeness: closed stderr and a plugin that writes to `sys.stderr`** (`cli.py:139-157`). A plugin that calls `sys.stderr.write(...)` exits 2 with no output and no message when started with `2>&-`, and exits 0 with stderr open; I reproduced both. This does not come from the patch. Python sets `sys.stderr` to None, and plain `beancount.loader.load_file` on the same ledger with `2>&-` also returns the `Error applying plugin` load error. So `export` faithfully reports a ledger that does not load in that environment. Extending `_sys_stdout_aside` to `redirect_stderr` would be scope creep, not a defect fix. I'm not raising it.

## Claims in check-gates.json

- **`C4-ci` "pass" covers Python 3.14 only** (`gate-logs/C4-ci.log:32`, `test-3.14`). The tests depend on CPython's traceback layout: the expected strings in `test_export.py:702-704` and `:743-763`. I confirmed that `_without_frames` gives identical output on 3.12, 3.13 and 3.14, but 3.11 (the floor in `requires-python`) was not run by the gate or by me. The CI `test-matrix`, a required check, covers it. This is a coverage note, not a refutation, and I'm not tagging it.
- **`C4-verify` "58 of 58 failed" is true but not discriminating** (see the evidence section). The mutants above give the discriminating evidence, so the gate's PASS stands.

I attempted to refute the evidence, the round-6 fixes (closed stderr with `sys.stdout`, `BaseExceptionGroup` with exit or interrupt), frame stripping and exit-code parity; could not.

<!-- pdca:leaf-complete -->
