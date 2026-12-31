## Summary

**User impact:** A bank line you skip in a review never comes back. You cannot
book it through Autobook later, and if you book it by hand, Autobook does not
notice.

With this PR, the next `autobook propose` brings skipped lines back to the
review and looks for an entry you may have written for them in the meantime.

Reported in [#279](https://github.com/Ralphovi/autobook/issues/279).

## Motivation

`s` means "not now". The bank still shows the line, so it has to end up in the
ledger: either Autobook proposes it again, or you book it yourself and Autobook
recognises it. A statement can only be completed once every one of its lines is
dealt with.

This is one step of three. Confirming a proposed match in the review comes with
#299, and completing statements with #274.

## What to look at

- A skipped line comes back shown as `?`. An account or split you typed over it
  when skipping it comes back too.
- A line you booked by hand is listed with a comment that it is already in the
  ledger. Until #299, do not type an account over such a line and approve it:
  that would book it a second time.
- A review file saved before the line came back is refused while it still holds
  that line. Delete the line and the rest of the file is accepted, for instance
  to withdraw an approval made in the same review.
- Rejected lines are left as they are (#303).

To try it: run `autobook propose` on a statement, run `autobook review-file`,
mark a line `s` and run `autobook decide`. Add a ledger entry for that line by
hand, then run `propose` and `review-file` again.

The main code change is `Store.return_skipped` in `src/autobook/staging.py` and
its single call in `src/autobook/cli.py`.

## Root cause

`propose` only searches and classifies `pending` rows. A skipped row has the
status `skipped`, and nothing read such a row again.

## Fix

- Before the existing step, in the same transaction, `propose` makes every
  `skipped` row `pending` with a higher revision and clears its old match. The
  same search, FX-leg gate, classification, transfer pairing and duplicate
  screen then apply to it; that logic is not changed.
- A typed account or split stays on the row and is only proposed, never
  approved.
- No schema change.
- The building block view, the roadmap, the threat model and docstrings are
  updated.
- Three existing tests expected `propose` to leave a skipped row alone. They now
  expect it to return.

Two points for review:

- This changes which rows the ledger search covers and which entries are
  claimed. A returned line and a pending one compete for an entry in the usual
  order (post date, then proposal ID).
- Nothing records that a row was skipped. It shows as `?` because every row does
  today; #46 has to decide whether a returned row may ever be pre-marked.

## Verification

- **Claim:** every skipped row, and no other decided row, returns with a new
  revision.
  **Checked:** `src/autobook/staging.py:1401-1424`,
  `src/autobook/cli.py:547-548`.
  **Test:** `tests/test_propose_again.py`,
  `test_the_status_decides_which_rows_return`.
- **Claim:** a review written before the line returned cannot approve it.
  **Checked:** `src/autobook/pipeline/review_parser.py:366`.
  **Test:**
  `test_a_skipped_row_comes_back_and_the_review_it_was_skipped_in_is_stale`.
- **Claim:** a line booked by hand is proposed as that entry's match, and two
  lines never claim one entry.
  **Test:** `test_a_skipped_line_booked_by_hand_is_proposed_as_a_match`,
  `test_of_two_skipped_lines_that_fit_one_entry_exactly_one_gets_it`.
- **Claim:** a possible FX leg and a trade line are not matched automatically.
  **Test:** `test_a_skipped_possible_fx_leg_is_never_matched`,
  `test_a_skipped_trade_line_is_not_searched`.
- **Claim:** a typed account or split comes back with the row.
  **Test:** `test_the_typed_account_comes_back_with_the_row`,
  `test_a_typed_split_comes_back_with_the_row`.
- **Red and green:** the new tests in `tests/test_propose_again.py` and the three
  changed ones fail without the production change and pass with it.
  `nox -s gate` passes.

Fixes #279
