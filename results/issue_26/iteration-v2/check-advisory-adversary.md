# Adversarial review — issue 26 / autobook-export-command

I tried to refute the evidence, the fix and the verdict. One concrete case breaks the fix. It is small, in the area iteration 1 was sent back for. Everything else held.

## Refutations that landed

- NEEDS-HUMAN [impl] — **A plugin that raises an `ExceptionGroup` still prints stack frames and loses the real error.** The code is `src/autobook/cli.py:107-120` (`_without_frames`), which reads Beancount's `format_exc().replace("\n", "\n  ")` text. For an exception group, Python starts the traceback with `  + Exception Group Traceback (most recent call last):`, and each line after it is prefixed with `|`. The plain marker string matches inside that header. The "outer indent" filter then keeps the `|   File "…/beancount/loader.py", line 719, in run_transformations` lines, the source lines, and the `ExceptionGroup: eg (1 sub-exception)` line. It drops the sub-exception (`ValueError: inner secret`), which is the error that actually happened.
  - **How I reproduced it.** The plugin was `def run(e,o): raise ExceptionGroup('eg',[ValueError('inner secret')])`. It ran against the patched tree with the instance venv (Beancount 3.2.3, Python 3.14). Stderr was `<load>:0: Error applying plugin "abprobe_group":   + Exception Group |   File "/…/beancount/loader.py", line 719, … | ExceptionGroup: eg (1 sub-exception) +-+---…`.
  - **What it contradicts.** The new ch.5 text at `docs/design/architecture/05-building-block-view.md:1001-1004` says "only the error the traceback ends with is shown, not its stack frames". The cli.py module docstring (`src/autobook/cli.py:6-10`) says the same.
  - **Why the tests miss it.** The tests' `"Traceback" not in err` check (`tests/ledger/test_export.py:216`, `:297`) still passes, because the word "Traceback" is cut off with the marker. Only the plugin-traceback test (`:298`) checks for `File "`, and it has no exception-group case.
  - **Second case, same heuristic.** A message whose later lines are indented is cut to its first line. `raise RuntimeError('first\n    indented second')` is reported as `RuntimeError: first`, because `_indent(line) == outer` drops the continuation.
  - **Fix.** Handle the `Exception Group Traceback` form, or keep everything after the last `File`/source-line pair rather than filtering by indent. Add an `ExceptionGroup` case to the parametrize at `tests/ledger/test_export.py:247-274`. The exit code and the empty standard output are already right (exit 2, stdout `''`), so this is about stderr only.

## Attempts that did not land

- **Evidence (C4-verify).** The red leg in `gate-logs/C4-verify.log` is real: all 30 tests fail inside the test function with `KeyError: 'scripts'` at `tests/ledger/test_export.py:64`. None of them are collection errors. The test module imports only `contracts`, `reader` and `trial` at module level, all of which exist on main. It resolves `autobook.cli:main` through `pyproject.toml` `[project.scripts]`, so it runs the production function, not a copy. I re-ran the green leg on `$PDCA_TARGET`: 30 passed.
  - The red is uniform: every test fails at the entry-point lookup, so no red leg checks behaviour separately. The brief chose this, under Falsifiability, and the green assertions are specific (exact text equality with `coa_to_json` / `corpus_to_json`, `!= 0` / `== 2`, empty stdout), so I don't count it as a refutation.
- **Stdout invariant.** I ran the command as a real process, outside pytest, in five setups. Each one matched the brief's Scope › Failure section:
  - standard output closed (`>&-`): exit 2 with a message;
  - writing to `/dev/full`: exit 2 with ENOSPC;
  - C locale: the output is still UTF-8;
  - piped into `head -c 5`: exit 0, because the output fits in the pipe buffer;
  - `export --help`: exit 0.
- **Other exit paths.** All of these exit 2 with empty standard output and no traceback:
  - a plugin `SyntaxError` on import;
  - an `ImportError` inside the plugin module;
  - an `OSError` raised in the plugin;
  - a `SystemExit(0)` (tested).

  A plugin `KeyboardInterrupt` propagates, which is right for Ctrl-C. A plugin that writes to file descriptor 1 directly (`os.write(1, …)`, `sys.__stdout__`) bypasses `redirect_stdout` at `src/autobook/cli.py:80`. The doc scopes the redirect to "Python's `sys.stdout`" (`05-building-block-view.md:999-1000`), so the limit is documented, not missed.
- **Source accounts.** I looked for a mapping error between `--source-account` and the coa check at `src/autobook/cli.py:74` and `:91-96`. I tried a duplicate flag, an empty value, a bare root, a non-renamed root, and a trailing or doubled `:`. Each one either dedups or reaches the `opens no account` exit 2. The reader is called once (`:81`), and nothing is written before both contracts are built (`:84`, `:97-99`).
- **Boundaries and rubric.** `src/autobook/cli.py` does not import `beancount`, and `tests/test_import_boundary.py:47` checks every file under `src/`, so it covers the new module. No ledger file is written. The fixtures are invented (`BEISPIELMARKT`). The patch adds no dependency, and no money arithmetic is added. No rubric class is violated.
- **Reviewer verdict.** No claim in `check-gates.json` is unwarranted beyond the item above. The C4-ci, C4-verify and C4-testenv-collect logs are green and match the stated results. The installed console script (`uv sync` then `autobook export --help`) is still left to the human at sign-off, as the brief says.
<!-- pdca:leaf-complete -->
