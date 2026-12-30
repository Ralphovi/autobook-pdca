## Summary

**User impact:** if you have already booked a bank line by hand, its row stays
pending on every run. The review file does not show you the entry Autobook
found, and you have no way to confirm that it is the same payment.

This change lists, under each pending row, the ledger entries that match it or
hold it back, and lets you decide on them there: confirm the match, choose
another entry where the row allows that, or book a new one anyway. What you
were shown is recorded with your decision.

Reported in [#299](https://github.com/Ralphovi/autobook/issues/299). This is
part of that issue, which stays open: settlement evidence, trade matches, the
judgement `u` and out-of-scope rows are still to come.

**Merge order:** this overlaps with #333, since both change how a line with a
blank description is written. Merge #333 first.

## What to look at

To try it on test data: book a payment in the ledger by hand, run
`autobook propose` on a statement that holds it, then `autobook review-file`.
The entry stands under the row. Save the file with `a` and run
`autobook decide`.

Changes in behaviour you might notice:

- `review-file` now reads the configuration and loads the ledger, plugins
  included, when a row is pending. It takes `--config`.
- If you type one of your own accounts over a row, it is approved only after
  another `propose` and review, because the ledger was not yet searched there.
- Writing the review keeps the staging store locked while the ledger loads.

The judgement calls worth a look are what each comment in the file promises
against what `decide` accepts, and which entries an approval is bound to.

Known limits:

- Saving `s` on a pending row whose chosen match has since been lost skips the
  row but leaves the old match recorded in staging. This is to be fixed before
  anything writes to the ledger (#38).
- A few hundred equal payments beside as many equal entries make the review
  file larger than `decide` reads, and `review-file` then refuses the whole
  queue.
- No test yet pins that the new claim check in `decide` is per source account,
  or that liability accounts are searched as destinations.

## Root cause

`review-file` built its rows from staging alone, which holds no candidate
entries, so it wrote no candidate lines. `decide` refused any decision on such
a line.

## Fix

- `review-file` loads the ledger and finds each pending row's entries
  (`correlator.find_shown`): exact matches in the source and destination
  accounts, and what the transfer screen finds. They are written as candidate
  lines, with comments, and recorded in the review.
- `decide` records `m`, a confirming `a`, and a create over shown candidates.
  For a match it checks the loaded ledger: the entry is there as shown, still
  fits the line, and no other row claims it. A create is bound to the set
  shown and is not searched again.
- While a row's recorded match resolves to no entry, no file can approve it.
- The threat model and the architecture chapters are updated.

## Verification

Paths and lines are on `main` with this change applied.

- **Claim:** pending rows get their candidate entries, and a run with no
  pending row reads neither configuration nor ledger.
  **Checked:** `src/autobook/cli.py:634`,
  `src/autobook/pipeline/correlator.py:909`,
  `src/autobook/pipeline/review_file.py:1396`.
- **Claim:** `a` confirms a hand-booked entry, and `m` chooses one of several
  on a multi-currency source.
  **Checked:** `tests/test_review_candidates.py:428`,
  `tests/test_review_candidates.py:806`.
- **Claim:** a match is recorded only if the entry is still as shown and no
  other row claims it.
  **Checked:** `src/autobook/pipeline/decide.py:335`,
  `src/autobook/pipeline/decide.py:283`,
  `src/autobook/pipeline/correlator.py:823`.
- **Claim:** a create is bound to the entries shown, including one another row
  claims.
  **Checked:** `tests/test_review_candidates.py:790`,
  `tests/test_review_candidates.py:958`.
- **Test:** `tests/test_review_candidates.py`, on synthetic data. Without the
  change 154 of its 162 tests fail; with it all pass. The other eight guard
  behaviour that already held.
- **Full gate:** `nox -s gate` passes.

Some existing tests changed: those that run `review-file` with pending rows now
supply a configuration and ledger. Several gate and typed-over tests now start
from a review without recorded searches (`before_searches` in
`tests/test_propose_classify.py`), so they no longer cover newly written
reviews for that path.

Refs #299
