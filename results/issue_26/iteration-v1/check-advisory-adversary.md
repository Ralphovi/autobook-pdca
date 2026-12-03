# Adversarial review: issue 26 / autobook-export-command

**Verdict: I could not refute the fix.** I re-ran the red→green proof, ran five mutants of `cli.py` against the new tests, and ran the command as a real subprocess on edge cases. Nothing broke the brief's success criterion or its invariant. I found nothing that needs a human or a rebuild. Two minor points are recorded below, neither of them blocking.

## The evidence

- **Green leg.** I re-ran it at `$PDCA_TARGET` with the instance venv (beancount 3.2.3, Python 3.14), using `PYTHONPATH=src pytest tests/ledger/test_export.py`. All 26 passed, which matches `gate-logs/C4-verify.log`.
- **Red leg.** I adjudicated it from `gate-logs/C4-verify.log`. All 26 tests fail with `KeyError: 'scripts'` at `tests/ledger/test_export.py:64`. That is the in-test `[project.scripts]` lookup, so it is a genuine assertion-time red and not a collection error. The module imports only `autobook.contracts`, `autobook.book.reader` and `autobook.pipeline.trial` at top level, as the Falsifiability section requires.
- **Production path.** `tests/ledger/test_export.py:62-72` reads `autobook = "autobook.cli:main"` from `pyproject.toml` and calls it. I also ran `sys.exit(autobook.cli.main())` as a subprocess, which approximates the console-script wrapper with `argv=None`. Exit codes and streams matched the in-process results.
- **All 26 tests fail on one lookup.** That is a weak red on its own, so I tested whether the tests can tell a wrong implementation from a right one. Each mutant was killed:

  | Mutant | Change | Result |
  |---|---|---|
  | 1 | Dropped the unknown-source check (`src/autobook/cli.py:86`) | 4 failed |
  | 2 | Dropped the stdout redirect (`src/autobook/cli.py:76`) | 1 failed |
  | 3 | Dropped the UTF-8 `reconfigure` (`src/autobook/cli.py:100`) | 1 failed |
  | 4 | Narrowed `except (Exception, SystemExit)` to `except Exception` (`src/autobook/cli.py:81`) | 1 failed |
  | 5 | Replaced the reader's message with a fixed string (`src/autobook/cli.py:79-80`) | 6 failed |

  The tests are not tautological. They compare the exact text against `contracts.coa_to_json` / `corpus_to_json` of an independent `reader.read`, not only the parsed objects (`tests/ledger/test_export.py:98-101`).

## Attacks on the fix that failed

- **Failed writes** (`src/autobook/cli.py:96-109`). A closed pipe (`| true`), stdout closed at start (`>&-`) and `/dev/full` each exit 2, print one `error: cannot write to standard output: …` line, and show no "Exception ignored" or traceback at interpreter exit.
- **C locale.** With `LC_ALL=C`, "MÜNCHEN" still comes out as UTF-8 bytes.
- **Source accounts.** A repeated `--source-account` is de-duplicated and exits 0. An empty, root-only or wrong-root source account exits 2, with the argument checked against the ledger's open accounts (`src/autobook/cli.py:85-90`).
- **Order of output.** Both contracts are built before any write (`src/autobook/cli.py:78`, `:91-93`). `Reading.coa()` and `.corpus()` refuse under the same condition (`src/autobook/book/reader.py:185-193`), so no input can produce one contract and then fail on the other.
- **Import boundary.** `tests/test_import_boundary.py:47` uses `SRC.rglob("*.py")`, so it covers `src/autobook/cli.py`. The gate log shows lint, types, typos, docs and the test session all green.
- **Stale docs.** A grep of `docs/`, `README.md` and `src/` for "no module yet", "only the backtest exists" and similar claims finds nothing left over.

## Minor notes (not blocking, no NEEDS-HUMAN)

- **Plugin output only moves if it goes through `sys.stdout`** (`src/autobook/cli.py:76`). A plugin that writes to `sys.__stdout__` or straight to file descriptor 1 still reaches standard output, before the contract. I confirmed this with a synthetic plugin. Both the docstring and `docs/design/architecture/05-building-block-view.md:999` limit the promise to "through Python's `sys.stdout`", so the documentation is accurate. Closing this fully would need a file-descriptor-level redirect. That is a design choice, not a defect in this diff.
- **"One document per line" holds only when splitting on `\n`** (`docs/design/architecture/05-building-block-view.md:996`). `contracts.corpus_to_json` uses `ensure_ascii=False` (`src/autobook/contracts.py:351`), so a memo containing U+2028 is written unescaped. I confirmed it: `str.split("\n")` gives 2 documents and `str.splitlines()` gives 3. Splitting on newlines, or reading the file as a whole as `trial backtest` does, is unaffected. Fixing this would change `contracts.py`, which the brief rules out of scope.

## The reviewer's verdict

- `check-gates.json` reports `overall: pass` with C4-ci, C4-verify and C4-testenv-collect green. I found no claim there that the logs or my reruns contradict. Gate T4 is deferred to publish, and it says so.
- One gap remains, and the brief already assigns it to the human at sign-off: the installed `autobook` executable (`uv sync`, then `autobook export --help`). My subprocess run stands in for the wrapper but does not prove the installed script exists, so this report does not settle it.

<!-- pdca:leaf-complete -->
