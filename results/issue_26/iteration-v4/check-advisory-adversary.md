# Adversarial review: issue 26, `autobook export` (iteration 4)

**Evidence re-run.** I ran the green leg myself. `tests/ledger/test_export.py` passes 42 of 42 against `$PDCA_TARGET/src` on Python 3.14 and on Python 3.12 (`requires-python >=3.11`; I had no 3.11 interpreter). The red leg in `gate-logs/C4-verify.log` is a real in-test failure: every test fails with `KeyError: 'scripts'` inside `autobook()` (`tests/ledger/test_export.py:87`), with 0 collection errors. The tests reach the production path, because they resolve `[project.scripts]` and call `autobook.cli:main`. They do not test a copy of it.

**Mutation check of the human's four sign-off items.** I applied each mutation to a scratch copy of `cli.py`:
- Removing the after-redirect `_flush_c_stdio()` (`cli.py:195`): the C-stdio subprocess test fails.
- Removing the before-redirect flush (`cli.py:181`): the "printed before" test fails.
- Removing the `location` keep (`cli.py:156`): both syntax-error tests fail.
- Reverting `_write` to `reconfigure`: the UTF-8 and trickle tests fail.

So items 1, 3 and 4 are each pinned by a test. Item 2 is not; see the second finding.

**Refutation attempts that failed.** I ran these through `_without_frames`, both directly and in Beancount's `"\n  "`-reindented form:
- exception notes
- an implicit `During handling` chain
- `RecursionError`
- a nested `ExceptionGroup` holding a raised `SyntaxError`
- a multi-line message with indented lines
- a `SyntaxError` with `lineno=None`
- a `SyntaxError` as a `__cause__`
- a message that quotes a remote traceback

None of them leaked a stack frame or lost an exception line. I also checked a `--ledger` that is a directory, an empty or partial `--source-account`, and argparse errors. Each gives exit 2 with empty stdout. I could not refute any of these.

## Findings

- NEEDS-HUMAN [human] — **Plugin output to fd 1 still reaches stdout after the JSON if it is written late or held in a buffer the plugin owns, and the command exits 0.** `src/autobook/cli.py:196` points descriptor 1 back at the real stdout when the load ends. The fix flushes only `sys.__stdout__` and C stdio. It cannot flush a buffer the plugin holds itself, or output written at process exit. Two cases reproduced with the installed-command shape, run as `python -c 'sys.exit(main())' … --contract corpus > corpus.json`:
  - **Own writer:** a plugin with a module-level `out = open(1, "w", closefd=False)` calls `out.write("held in the plugin's buffer\n")` inside `run()`. The command exits 0. `corpus.json` holds the JSON line and then `held in the plugin's buffer`. `trial backtest --corpus corpus.json` then exits 2 with "not a valid `corpus` contract".
  - **Exit-time write:** a plugin calls `atexit.register(os.write, 1, b"said at exit\n")` inside `run()`. Same result: exit 0 and a trailing line on stdout.

  This contradicts the claim in the docstring (`src/autobook/cli.py:8-9`) and in ch.5 (`docs/design/architecture/05-building-block-view.md:999-1001`) that whatever plugins write to stdout while the ledger loads goes to stderr. It also breaks the brief's invariant that stdout carries exactly the serialised contracts. Rust and C++ extensions have their own stdout buffers and would land in the same place.

  One fix closes the whole class, including the C-stdio case the human named. Leave descriptor 1 pointing at stderr for the rest of the process, and write the contracts to the `os.dup(1)` taken before the load. The human said "keep the rest of the design as it is", so whether to make that change, or to accept and document the gap (plugins are arbitrary code), is the human's call.

- NEEDS-HUMAN [impl] — **No test pins the line anchor the human asked for in item 2.** At `src/autobook/cli.py:47-51`, I removed the anchor (both the `\A` and the `^` alternative), leaving the `.*?` prefix and the `(?=[ |]*File ")` lookahead. All 42 tests still pass. Removing the lookahead as well also leaves the `inside-a-line` and `starting-a-line` cases passing (`tests/ledger/test_export.py:594-598`). They are protected by the `\n` that must follow the header, not by the anchor. Only `a-line-of-its-own` catches the change, and only because the lookahead is gone.

  The current code handles this input correctly, but no test would notice if it stopped: a plugin-returned load error with the message `"memo: Traceback (most recent call last):\n  File \"a\", line 1, in b\nTail"`. The current code shows it whole. Without the anchor it is cut after `memo:`. Add that case to the `mentions` parametrisation, so the anchor fails red if it is removed.

- **Minor, no action needed.** `_without_frames` re-indents exception notes and chain separators by two spaces (for example `  note line A`, `  During handling…`), while Python prints them at column 0. This is cosmetic only, and every line is kept.

**Verdict.** The red→green evidence holds, and three of the four sign-off fixes are each pinned by a test. The `C4-verify`, `C4-ci` and `C4-testenv-collect` gates pass. The reviewer's case is sound on the evidence, with two gaps: the stdout-cleanliness claim is broader than the fix delivers (first finding), and item 2 has no test that pins it (second finding).
<!-- pdca:leaf-complete -->
