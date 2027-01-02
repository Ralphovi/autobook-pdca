# Adversarial review: issue 370

One regression found, with a concrete failing case. The red→green evidence holds.

## Findings

- NEEDS-HUMAN [impl] — **A `propose` that changes nothing the review shows now makes `decide` refuse the whole file (exit 3); before the fix it exited 0.** `src/autobook/pipeline/disposition.py:726` puts the new `passed_over` legs into `proposals.fx_gate`. `classify_row` raises `revision` on any difference in that text (`src/autobook/staging.py:1537`), and `src/autobook/pipeline/review_parser.py:382` then refuses the file as stale. Reproduced in two ways on a pending row with a kept edit into a closed `Assets:Deposit`; the `review-file` output was saved with `a` and `Expenses:Food`:
  - *Currency changed while the account is closed.* Its `open` names EUR at `propose` and at `review-file`, then GBP, then `propose` runs again. Disposition, queue reason and held legs are the same, and a new review would show the same row. The revision still goes from 2 to 3, and `decide` says "the row was proposed again since this review; nothing was recorded". On the pre-fix source the revision stays 2 and `decide` exits 0 with the edit kept.
  - *First `propose` after the upgrade.* The stored value is `[]` from the old code and the ledger is unchanged. The result is the same: revision 2 to 3, exit 3. This breaks the contract in the `classify_row` docstring (`src/autobook/staging.py:1515`): "a row first gated after an upgrade, with nothing held, stays as it was".

  Every other decision in that file is lost with it. The patch itself says these legs "hold nothing and change no reason" (`docs/design/architecture/05-building-block-view.md:1923`), so they should not count for the revision: compare the held legs only. No test covers the revision here.

- NEEDS-HUMAN [human] — **Is the `passed_over` exception wanted?** The brief's invariant is that the comment, the offer and the record are the result in force. `src/autobook/pipeline/review_file.py:1383` leaves out a leg that the gate does hold now, if the last `propose` passed over it. For a kept edit into a closed GBP account the review shows no `FX gate:` comment and offers `no_chosen_match`. An unchanged `a` then exits 0 with "the FX-leg gate's result is not the one the review showed; review it again after `autobook propose`", and following that advice changes nothing while the account stays closed. `tests/test_review_candidates.py:2473` pins this. It is today's behaviour, and case 6 ("byte for byte") asks for it. But it costs a new marker in the stored format and a change to what `propose` writes, while the brief's scope is which result `review-file` uses. The alternative is to judge every proposed account, which gives the comment and exit 5, and to accept that one difference from case 6. That would also remove the cause of the first finding.

- Minor, no action required: dropping `not row.fx_legs` from the condition at `src/autobook/pipeline/review_file.py:778`, or the `gates=` update at `:1459`, leaves `test_review_candidates`, `test_review_file`, `test_fx_gate` and `test_staging` green (662 tests). I found no wrong outcome from either line as written.

## Attempted, could not refute

- **Red→green.** Re-run on a scratch copy with Python 3.14: 28 tests of `test_review_candidates.py` and `test_staging.py` fail on the pre-fix source, the same number as in `gate-logs/C4-verify.log`, and both files pass with the fix. The tests go through the real `propose`, `review-file` and `decide` commands. One test of `test_review_file_cases.py` failed in my copy only, because the copy lacked modules its collection step needs; the gate log shows that file green.
- **The findings of rounds 1 and 2.** An account closed and FX-ineligible since `propose`, the kept split with one part already closed, and case 8 with an unconfigured source all behave as asked. Mutating the new filter's conditions, or the `configured` condition, now fails tests.
- **Other states tried.** One entry booked since `propose` with the gate now holding the row; case 8 with a second entry added and with the entry deleted; a kept edit whose one entry does and does not move the typed account; a discarded destination closed since; a row with a NULL `fx_gate`; a kept edit on an unconfigured source. None gave a wrong offer or accepted an excluded leg, apart from the `passed_over` behaviour above.

<!-- pdca:leaf-complete -->
