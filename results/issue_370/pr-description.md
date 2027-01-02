## Summary
**User impact:** If you change an account's currencies or a source's configuration after `autobook propose`, the next review can be wrong. It may still ask you to confirm an entry although nothing is left to confirm. Or it may show no currency warning where one is now due, and then silently leave your approval out.

`review-file` now runs the currency check again on the ledger and configuration it has just loaded, and the warning, the offered marks and the saved review record all follow that one result.

Reported in [#370](https://github.com/Ralphovi/autobook/issues/370). It also settles the item of #350 about `review-file` showing a stale FX-leg gate result.

## Motivation
A review is where you decide what gets booked, often after fixing an account in the ledger because of what `propose` said. The file you then get should describe your books as they are now, and what it offers should be what `decide` will accept.

## What to look at
- **The main change:** what a review shows now comes from a fresh check, not from what `propose` saved. Without any change in between, a review should read as before.
- **One case now needs another step.** If only one existing entry matches a line and it no longer needs confirming, the review offers no way to decide the row. It tells you to run `autobook propose`, which then matches the entry. Before, you could confirm it directly.
- **One exception to judge:** an account you typed that is not open keeps the old result until something about it changes. This is what makes `propose` save more than before.
- **Older versions:** that extra data is saved without a schema version bump. An older Autobook on the same store may stop with exit 2, or show a warning that does not apply, until it runs `propose` again.

To try it: book two -10.00 EUR entries by hand, stage one -10.00 EUR line that a rule with `auto = false` sends to an account whose `open` names no currency, and run `autobook propose`. Then add `EUR` to that `open` and run `autobook review-file`. Before this change the currency warning is still there. After it, the warning is gone.

## Root cause
`review-file` took the gate's legs from the stored proposal and derived the comment, the offer, the mark and the recorded result from them. `decide` runs the gate again on its own load of the ledger, so the two could disagree after any change of the chart or configuration.

## Fix
- `_held_now` runs the gate for each listed row, and its result replaces the stored legs before anything is rendered or recorded. A row whose destination was discarded is judged on the accounts and currencies of its stored legs. The result is not written back; the `queued:` line remains the reason of the last `propose`.
- A kept edit into an account that is not open is the one row where `propose` and `decide` judge differently. `propose` now records those accounts in `proposals.fx_gate`, marked `not_open`. While nothing differs, the stored legs stand; after any change, the whole current result is shown.
- Only held legs count towards a row's revision, so recording the extra entries does not invalidate a saved review.
- The sentence "a leaves the row as it is until `autobook propose` has run again" is gone.
- The architecture chapter on building blocks and the scanner threat model describe the rule.

Known limits:
- A row that an earlier version queued this way has no record until the next `propose`. A part closed only since, or a closed account given another currency since, is not noticed. An unchanged `a` approves nothing there.
- An unchanged `a` on an unchanged kept edit into a closed account of another currency is still left out with exit 0, as before, and running `propose` again does not change that while the account stays closed.
- A row staged before the gate existed has no saved result, so its review shows the current one even without a change.

## Verification
Line numbers are with this change applied.

- **Claim:** the comment, offer, mark and record use one result, computed from the loaded ledger and configuration.
  - **Checked:** `src/autobook/pipeline/review_file.py:1361-1407`, applied at `:1473`.
  - **Test:** `tests/test_review_candidates.py:2241` (gate no longer holds), `:2270` (gate now holds), `:2416` (row without a proposal).
- **Claim:** an unchanged `a` into a newly excluded account or split part exits 5, as `decide` judges the same legs.
  - **Checked:** `src/autobook/pipeline/review_parser.py:944-957`.
  - **Test:** `tests/test_review_candidates.py:2307`, `:2351`, `:2376`.
- **Claim:** with one entry that no longer needs confirming, the comment names the way out.
  - **Checked:** `src/autobook/pipeline/review_file.py:773-781`.
  - **Test:** `tests/test_review_candidates.py:2643`, `:2668` (source no longer configured).
- **Claim:** a kept edit into an account that is not open is reviewed as before until something changes.
  - **Checked:** `src/autobook/pipeline/disposition.py:822-831`, `src/autobook/staging.py:577`.
  - **Test:** `tests/test_review_candidates.py:2489`, `:2527`, `:2558` (rows from an earlier version).
- **Claim:** a `propose` that holds the same legs keeps a saved review valid.
  - **Checked:** `src/autobook/staging.py:652`, `:1573`.
  - **Test:** `tests/test_review_candidates.py:2579`.
- **Red to green:** with the source changes reverted, 38 of the 333 tests in the three changed test modules fail; with them, all pass. `nox -s gate` passes (5077 tests). The `live_paperless` tests were not run.

Fixes #370
