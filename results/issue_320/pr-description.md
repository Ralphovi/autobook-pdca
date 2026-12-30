## Summary
**User impact:** Autobook could suggest booking a bank line that you had already entered in your books by hand, and could suggest booking a transfer between your own accounts twice, once from each bank statement. Approving those suggestions would count the money twice.

With this change, `autobook propose` looks in the ledger before it suggests anything, and holds back the second side of a transfer. Some cases are still not caught; they are listed under *Known limits*.

Reported in [#320](https://github.com/Ralphovi/autobook/issues/320).

This builds on #318 and #319, which need to merge first.

## Motivation
Each real movement of money should be booked at most once. The pieces that find an existing entry, pair transfers and check for an already booked transfer were written but never run, so the user had to spot every duplicate by eye.

## What to look at
What you see after running `autobook propose`:

- A line already in the ledger gets no new booking. The review file marks it `?` and comments that it is already in the ledger.
- A line that fits more than one entry is queued as ambiguous, with its suggestion still shown.
- Of the two sides of a transfer, one is suggested and the other waits.
- A transfer that looks booked at a different amount is queued.

To try it: enter a payment in the ledger by hand, run `autobook propose` on the statement that contains it, then `autobook review-file`.

Please weigh these choices:

- A match is provisional. Nothing can show or confirm the matched entry yet (#299), and typing an account over such a row and marking it `a` is still accepted. The comment is the only warning, so writing to the ledger will have to search again (#38).
- A line you have approved counts as booked. A real second transfer of the same amount within five days of it can therefore be held until you mark it `a`.
- A line with no match goes on to be classified, not queued. `AGENTS.md` still says an absent match is queued; this PR does not edit that sentence.

### Known limits
The second side of a transfer can still be suggested as a new booking when:

- the first side matched a ledger entry that the second side's search does not find (booked as an expense, or dated more than five days from the second line);
- the ledger may already hold the transfer, but the first side is queued as an ambiguous match and its own suggestion does not point at the second account;
- the first side was approved to an expense account and has since been applied. This cannot happen yet, as nothing writes to the ledger.

The design document and threat model describe the first and third cases, **not the ambiguous one**. All need fixing or an explicit decision before anything writes to the ledger (#38).

Search time also grows faster than linearly with the number of pending lines that match.

## Root cause
`propose` classified each pending row alone and kept only the account list and history from the ledger load. The existing-entry search, transfer pairing and booked-transfer screen had no caller.

## Fix
- `disposition_rows` now searches, classifies, pairs, then screens, in the same transaction and on the same ledger load. Lines matched by a trade rule are not searched.
- Earlier unconfirmed search matches are found again from scratch, so a result does not depend on the previous run. A new, earlier-dated line can therefore take such a match.
- Approved rows are never written. Their reservations stand, and pending rows that would book the same movement are held.
- Staging stores `matched_entry` and `match_source`; changing either raises the row's revision, so an older review file is refused.
- A ledger that cannot be searched ends the run with exit 2, a fixed message without personal data, and nothing recorded.
- The review file gains one fixed comment for matched rows. It is interim until #299 and is not in the review-file specification.
- `CLASSIFIER_VERSION` goes from 1 to 2. A test in `tests/test_propose_classify.py` changes because a search match with no ledger entry behind it is now dropped.
- The design chapters, threat model and docstrings are updated.

## Verification
- **Claim:** The search runs before classification, without trade lines, and finds its own earlier matches again.
  - **Checked:** `src/autobook/pipeline/disposition.py:174-365`.
- **Claim:** One transfer is not suggested from both sides where both are open, or where one is approved.
  - **Checked:** `src/autobook/pipeline/disposition.py:367-497`; tests at `tests/test_propose_correlate.py:470` and `:901`.
- **Claim:** Creates that remain are screened against transfers already booked.
  - **Checked:** `src/autobook/pipeline/disposition.py:499-536`.
- **Claim:** A ledger that cannot be searched records nothing and quotes nothing from the ledger.
  - **Checked:** `src/autobook/cli.py:109`, `:352-358`; test at `tests/test_propose_correlate.py:1288`.
- **Claim:** A changed match raises the revision.
  - **Checked:** `src/autobook/staging.py:1270-1300`.
- **Claim:** A matched row says so in the review file.
  - **Checked:** `src/autobook/pipeline/review_file.py:91`, `:515`.
- **Test:** `tests/test_propose_correlate.py` runs the real command on synthetic statements and reads staging back. With the production code reverted, 83 of the 247 tests in it and `tests/test_propose_classify.py` fail; with the fix all 247 pass.
- **Gate:** `nox -s gate` passed.

Fixes #320
