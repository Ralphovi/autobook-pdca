# Adversarial review — issue 177

**Result: the core fix was not refuted.** One narrow regression was found. The checks below were re-run on copies of the target, on Python 3.14.

## Findings

- NEEDS-HUMAN [impl] — `src/autobook/staging.py:1243`, reached from `src/autobook/cli.py:442`: **`propose` ends in a raw traceback (exit 1) when the owned path cannot be encoded in the file-system encoding.** Before the patch the same call succeeded.
  - Failing case: `owned = "Łedger/autobook.beancount"` (or `"Łautobook.beancount"`) with `LC_ALL=C PYTHONUTF8=0 PYTHONCOERCECLOCALE=0`.
  - Pre-fix, both give exit 0 and `file 1: admitted`. Post-fix, both give exit 1 and `UnicodeEncodeError: 'ascii' codec can't encode character '\u0141'`, raised in `os.path.realpath` or `os.fsencode`.
  - Cause: `_propose` catches `StoreError`, `ConfigError`, `_Refused`, `GateRefused` and `sqlite3.Error` (`src/autobook/cli.py:412-421`), but not `UnicodeEncodeError`.
  - By reading only, not run: `decide` would reach its `ValueError` handler (`src/autobook/cli.py:544`) and wrongly say that "staging holds a row or a review that cannot be read".
  - Severity is **low**. Nothing is committed, and it needs a non-UTF-8 file-system encoding; plain `LC_ALL=C` and `POSIX` work, because Python then uses UTF-8 mode. It is the same class as the NUL case the patch already turns into a clean exit 2 (`src/autobook/config.py:140`), and an unencodable `main` already exits 2.
  - Possible fix: raise a `StoreError` or `ConfigError` with fixed text and no path, plus one test.

## Attempted and not refuted

- **Red→green evidence.** Reproduced. `tests/test_store_binding.py` gives 21 failed and 7 passed with `src` reverted. With the fix, it and six related test modules give 871 passed. The tests go through `autobook.cli.main`, so they exercise the production path.
- **The "34 of 704 failed" figure** (`gate-logs/C4-verify.log`) overstates the proof. 13 of the 34 are in the four edited test modules, whose edits only follow the schema number and the new table. The 21 in the new module are the real evidence, and they are enough.
- **Test strength.** Seven of eight mutations of the fix were caught:
  - `abspath` instead of `realpath`, and no parent resolution;
  - no check in `decide`, and `decide` binding the store;
  - no bind in `propose`, binding only when a file is admitted, and committing the bind early.
  - The survivor resolves the whole path, so it follows a final link (`src/autobook/staging.py:1243`). The brief leaves that case unpinned on purpose (#110), so it is not a finding.
- **Odd owned paths** (`src/autobook/staging.py:1238-1243`). A symlink loop, a parent that is a file, a 5000-character component, `..`, `.`, `/`, a trailing slash, a leading `//` and a configuration reached through a symlinked directory gave no traceback.
- **A parent directory that does not exist at bind time.** If it is later created as a symlink to a directory, the store refuses its own ledger with exit 2 (reproduced). This follows from the brief's rule of resolving the parent, and it fails closed with a message, so it is recorded here only.
- **Atomicity** (`src/autobook/cli.py:439-444`, `src/autobook/staging.py:690-697`). The check and the insert run inside the call's `BEGIN IMMEDIATE` transaction, so two first runs cannot both bind.
- **The flaky `C4-ci` row.** Attempt 1 failed in `tests/test_review_file_privacy.py:183`, because a `socketserver` traceback from a local HTTP server landed in the captured standard error. The diff touches no server code; `tests/test_paperless.py` is the only test module that uses one. The failing module passed in my run. This looks like existing cross-test leakage, not an effect of the patch.

## Not checked

- The full `nox -s gate` was not re-run. For lint, types, docs and the rest of the suite I relied on `gate-logs/C4-ci.log`.
- By mistake I created an empty scratch directory, `venv-scratch`, inside the target, and moved it out again. `git status` there then listed only the patch's own files.

<!-- pdca:leaf-complete -->
