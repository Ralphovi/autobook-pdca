# Adversarial review — issue 177, bind the staging store to the owned file

**Result: the fix is not refuted.** One finding needs a human decision; the rest is notes.

## Finding

- NEEDS-HUMAN [human] — `src/autobook/cli.py:442`, `src/autobook/staging.py:694`: **a mistyped or stale `[ledger] owned` is bound silently, and correcting it locks the user out of the store.** Reproduced through `autobook.cli.main`: `autobook.beancount` exists, the configuration says `owned = "autobok.beancount"`. The first `propose` exits 0 with nothing on standard error and records `…/a/autobok.beancount`. With the spelling corrected, the next `propose` exits 2. The refusal (`src/autobook/staging.py:299`) covers another ledger and a file that was "moved or renamed"; this user did neither. The only way on is to restore the typo, or abandon the pending rows. It is likelier than it looks: until this patch `src/autobook/config.py` described `owned` as "recorded; nothing uses it yet", so existing values were never exercised. The brief accepts the parts of this (the file need not exist, the first `propose` decides, no rebind command), so it is not a builder error. But the limits at `docs/design/architecture/05-building-block-view.md:2196` list only a *moved* file. Decide whether that is acceptable until #38, or whether to add a note on standard error when binding to a file that does not exist, a line in the refusal and the limits, or a rebind command.

## Notes, no decision needed

- `src/autobook/pipeline/decide.py:587`: the refusal says the store must be "at version 4, which `autobook review-file` upgrades it to". `review-file` now upgrades to version 5. The advice still works; only the number is out of date. The docstring at `src/autobook/staging.py:1141` ("upgraded the store to version 4 first") has the same slip.
- `src/autobook/cli.py:442`: no test pins that the check runs *before* the ledger load and admission. Moving `bind_owned_file` after `admit_statements` left `test_store_binding.py`, `test_staging.py` and `test_decide.py` green (211 passed). The shipped order is right: with a mismatch plus a changed `periodless` setting, or plus a ledger that does not load, the call gives the owned-file refusal with exit 2.
- `src/autobook/staging.py:1249`: replacing the rule with `realpath` of the whole path also leaves those 211 tests green. The brief asks for that case to stay unpinned (#110), so this is not a gap.
- `gate-logs/C4-verify.log`: "38 of 708 failed" overstates the behavioural red. 13 of the 38 are in the four existing test files and fail on the version number or on dropping a table the old code never made. The other 25, in `tests/test_store_binding.py`, carry the proof.

## Attempted and could not refute

- **Red to green.** Re-run in scratch copies on Python 3.13. With `cli.py`, `config.py` and `staging.py` reverted, `tests/test_store_binding.py` gives 25 failed, 7 passed; with the fix, 32 passed. The core cases fail for the stated reason (`propose` and `decide` exit 0 instead of 2), and the tests run the production entry point. The six affected modules pass with the fix (815 passed). I did not re-run the full nox gate; its log shows a pass.
- **The previous round's defect.** An owned path the file-system encoding cannot write now exits 2 without a traceback in `propose`, `decide` and `decide --check`. `decide` on an unbound store in that locale still works.
- **Mutations the tests catch.** `abspath` for `realpath`, `decide` binding the store, plain UTF-8 encoding for `os.fsencode`, and removing the `UnicodeEncodeError` handler each fail tests.
- **Odd owned paths.** A symlink loop, a 300-character component, 3,000 nested directories, a trailing slash, `/`, `.` and `..`, and a NUL in `main` or `owned` gave no traceback.
- **Races, by reading only.** The version and the record are both read inside `BEGIN IMMEDIATE`, so two first calls cannot both bind, and an upgrade between open and check is seen.

<!-- pdca:leaf-complete -->
