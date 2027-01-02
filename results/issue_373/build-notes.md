# Build notes: issue 373 / match-needs-a-usable-source-account (iteration 2)

Base of the diff: the worktree's HEAD `8bb0bca`, which is `main` plus the integration
commits for 289, 355, 361, 364 and 370. It is not `7d10819`, so the brief's line numbers
have moved. Line numbers below are in the patched tree.

## What changed since iteration 1

Only `.oss-scanner/threat_model.md`. Code, chapter 5 and tests are those of iteration 1,
whose gates passed. The carry-forward asked for the threat model (T2 and the security
review's documentation finding); the findings held for a human are not touched.

- *Correlation pass* (`:410-415`): `propose` does not match a line whose source account is
  not configured, not open on the line's date, or does not declare its currency, and such a
  line claims nothing.
- *Classification cascade*, the holds (`:703-707`): names all four, and says that the last
  two are checked on every run. Only the first two were named before.
- The same, the search before classifying (`:731-738`): a row that its source account holds
  is never matched, and an earlier match of the search is dropped.
- The same, *Limits* (from `:754`): a new limit, described under *For sign-off*.

No trust boundary, input or must-hold property moves. `check-threat-model-touch.sh` exits 0
now (77 before).

## The fix

- `src/autobook/pipeline/disposition.py:481-489`: `_run_search` builds `matchable`, the rows
  for which `_hold` (`:1789`) returns None, and hands it to `_search`.
- `disposition.py:975`: `_search` matches only those rows. Before, it matched every row of a
  configured source. The others go through the existing loop that searches each by itself and
  matches nothing (`:1005-1011`), which is the peer the brief names. So they never claim an
  entry, also during the search (case 3).
- `disposition.py:173`: `CLASSIFIER_VERSION` 5 -> 6. It is already 5 on this base because of
  an integrated bundle. Published straight onto `main` without that bundle, this hunk
  would conflict.
- Docstrings: `disposition.py:24-26`, `:225-230`, `:936-938`.
- `src/autobook/pipeline/review_file.py:162`: a code comment that lists what the next
  `propose` does not match. No output text changes.
- `docs/design/architecture/05-building-block-view.md`: *Correlator* (`:937-940`), *The
  order* step 1 (from `:1635`), *Holds* (from `:1705`), *A kept edit* (from `:1747`).
- `tests/test_propose_classify.py:1232-1341`: the new tests.

## Why this shape

- One predicate, `_hold`, decides both "held" and "not matched", so the two cannot drift.
- Rejected: clearing the stored match in `_results` for a held row. The claim is made during
  the search, so the later line of case 3 would still be refused the entry.
- Rejected: passing `coa` into `correlator.match_existing`. Admission calls that function
  too, and the check at admission is out of scope.

## Refuting the test

Run with `engine/scripts/run-verify.sh`, `PDCA_BUNDLE` set to the Do output directory and
`PDCA_DEPS_STAMP` to a copy in `$TMPDIR` (the instance venv is read-only to me).

- (a) Genuine red? Yes. With the production hunks reverted, 5 of 159 fail: cases 1, 2, 3, 6
  and 7. With the patch, 159 pass. Case 4 is a guard and passes both ways. Case 5 is the last
  assertion of the test of cases 1 and 2.
- (b) Production path? Yes. Every step is `autobook.cli.main` (`propose`, `review-file`,
  `decide`) against a real Beancount load and a real staging store.
- (c) Fault in the fixture? Yes. The ledger really closes the account, drops the currency
  from its `open`, or opens it later, and holds the fitting entry.

## Gate

`nox -s gate` on the final tree: success (fmt, lint, types, 5083 tests passed and 15
deselected, licences, typos, docs). Run through `engine/nox.sh` with `PDCA_WORKTREE` unset
and `AUTOBOOK_REPO` pointing at the worktree, since the wrapper would otherwise mark the
sandbox's placeholder files as added. A first run failed in `types`, `test` and `licences`
only because the sandbox blocked PyPI. The repo's pre-commit hooks (a secret and
machine-local-file guard) were not run.

## For sign-off

- **New limit: a create beside the entry, if the ledger is put back without a `propose`.**
  Run with a temporary test, not shipped: case 1, then the ledger is put back, then
  `review-file` and `decide` with `a`, without `propose` in between. `decide` exits 0 and the
  row is `approved` as a create, though the entry fits. Before the fix that row was a match.
  The review lists the entry under the row and warns that creating books it again; nothing
  refuses the `a`. The threat model already said the same of an entry booked by hand after
  `propose` (not run again here).
  Apply is to search again (#38). It is now in the threat model's limits.
- **The review's advice for a held row** (held for the human, not changed): while the account
  stays closed, the comment says to run `propose` again, which cannot match the row until the
  ledger is corrected. The brief puts the review's comments out of scope.
- **Admission's opening balance** (held for the human, not changed): `claims_before`
  (`disposition.py:356`) runs the same search, so an older held row no longer holds an entry
  there. Chapter 5 (*Opening against the ledger*) already says a row that `propose` queues
  holds nothing there. The reviewer showed that this can change which statement is admitted.
- **Out of scope by the brief:** a held row without a proposal can still show the pairing's
  reason instead of the hold's.
