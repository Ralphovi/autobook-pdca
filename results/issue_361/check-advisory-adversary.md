# Adversarial review: issue 361, rules read under the staging lock

**Result: attempted to refute the evidence, the fix and the verdict; could not.** There are no NEEDS-HUMAN findings. I re-ran everything in a private virtualenv, on scratch copies of the target.

## Evidence

- **The red→green proof reproduces.** `tests/test_propose_classify.py` gives 153 passed with the fix. With `src/` reverted it gives 10 failed, 143 passed. The ten are the new cases at `tests/test_propose_classify.py:1471` and `:1496`, the same ten as in `gate-logs/C4-verify.log`.
- **The test drives the production path.** It calls `cli.main(["propose", …])`, and the wrapper at `tests/test_propose_classify.py:1439` delegates to the real `Store.transaction`. It changes the file only after `BEGIN IMMEDIATE` has succeeded.
- **The new tests are not passing for the wrong reason.** I broke the fix in these ways, and each was caught:
  - The reload at `src/autobook/cli.py:564` moved to just before the transaction, so without the lock: 10 failed. This is the false fix the brief warns of.
  - The reload moved to after `_read_ledger`: the 4 `no-ledger` cases failed (success criterion 5).
  - New rules with the early `classifier_version`, and early rules with the new version (`src/autobook/pipeline/disposition.py:311`): 2 failed each.
  - `InputError` no longer caught at `src/autobook/cli.py:517`: 8 failed.
  - The `[knn]` settings left out of the reloaded version: 2 existing tests failed.
- **Criterion 4 is covered by existing tests.** See `tests/test_propose_classify.py:1409` (older store not upgraded) and `:1428` (no store made). Both pass with and without the fix, as the brief says they should.

## Attempts to break the fix

Each of these four probes passes with the fix and fails without it.

- **A real second process.** One connection held `BEGIN IMMEDIATE` with an unaccepted rule in the file, and a separate `autobook propose` process waited on the lock. The rule was then taken back and the lock released. The row was not staged by the vanished rule (`src/autobook/cli.py:564`).
- **The rules file deleted under the lock.** It is treated as "no rules", and the stored version equals that of a later run (`src/autobook/pipeline/disposition.py:314`).
- **Rows pending from an earlier call, when a rule vanishes under the lock.** Old and new rows are both decided by the reloaded content, with one `classifier_version` across the store.
- **A kNN row with `[knn]` set.** The stored row, version included, equals that of a later run.

By reading, I also looked for a consumer of the early rules and found none. `_admit` rebinds `inputs` at `src/autobook/cli.py:564`, before the `claims_before`, `passed_over` and `disposition_rows` calls are built from it.

## Notes, no action required

- `tests/test_propose_classify.py:1471`: no test pins the Plan decision that the normaliser profiles are not read again. Replacing the reload with a full `load_inputs` leaves all 153 tests green. The code is right and this is not a success criterion, so it does not justify another round.
- `src/autobook/cli.py:560`: the comment says `rules accept` holds the lock until its records are committed or the block is taken back, without the full-disk exception. Chapter 5 (`docs/design/architecture/05-building-block-view.md:1663`), chapter 14 and the scanner threat model all state that exception, so the documented claim is not too broad.

## Limits of this review

- I did not re-run the full `nox -s gate`. For that I rely on `gate-logs/C4-ci.log` (4991 passed, 15 deselected).
- The full-disk gap, an editor's save and a killed `rules accept` are out of scope in the brief, and I did not count them against the fix.

<!-- pdca:leaf-complete -->
