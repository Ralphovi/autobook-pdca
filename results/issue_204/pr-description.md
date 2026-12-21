## Summary
**User impact:** under the draft specification, saving a review file again after its rows were booked is mostly refused, even when you changed nothing. If a ledger entry that a booked line was matched to is later edited, there is no way to match it again. And saving a later review unchanged can withdraw a match you had chosen.

This PR writes the missing rules into the draft review-file specification. It is documentation only: no program behaviour changes, but the code that will write and read review files is to be built from it.

Reported in [#204](https://github.com/Ralphovi/autobook/issues/204).

This builds on #207, which adds the decision table completed here, so #207 should merge first.

## Motivation
The review file is where you decide what gets booked, and the same file, or a newer one, can be read more than once. The code that writes it and the code that reads it back need one shared answer for rows that were already decided. Without it, each would have to invent one, and a mismatch could drop or replace a choice you made.

## What to look at
One file, `docs/design/specs/review-file/v1.md`. Start with section R4 and the worked example E6.

- Saving the same file again for a booked row changes nothing.
- A booked row whose matched entry was edited can be matched to another entry, or rejected, from a review that shows the problem. The ledger is not rewritten.
- A later review writes a match you chose back as marked, so saving it unchanged keeps it. If an identical entry prevents the mark, the match is kept and a comment says why.
- Many out-of-date files are refused as a whole, so that they do not replace a newer choice.

Choices worth your opinion:

- **Undoing a repair** (clearing the mark that re-matched a booked row) returns the row to booked. It does not return it to undecided, which could lead to booking the line twice. See open question 30.
- **Identical copies.** `decide` accepts a kept match when the only extra entries are identical copies the review showed. This departs from the ledger proposal (0005), which asks for exactly one entry. Booking still requires exactly one, so the row waits while a copy exists. #208 is to amend 0005 or reverse this. See open question 31.

Known gaps, which the text does not yet name. None of them writes to the ledger:

- A review written **before** a repair, saved with `x`, can reject the repaired row. Saved with `m` on the repair's entry and then with `?`, it can withdraw the repair, although it never showed it.
- After a newer review has seen a repair again, the file that recorded the repair can no longer undo it, but an older review that showed it marked still can.
- If a repair is undone and later made again to the same entry, an old review of the first repair can undo the second.

A per-row decision counter would be one way to close these in a follow-up.

## Root cause
R4 (*Replacement and withdrawal*) left every booked (`applied`) row and every repaired row with a placeholder outcome, mostly refusing the file. What a re-review writes for an already recorded match was still an open question.

## Fix
- **Decide table:** all cells for `applied` rows and repaired rows are decided, including the retry, the repair and its withdrawal.
- **Re-review:** `review-file` pre-marks a chosen or re-matched entry on an approved row, holds it where an identical entry prevents the mark, and comments on accounts where matching is paused.
- **Stale files:** a new live check (L3) and additions to the claim check (G2) refuse decisions about an edited entry the review did not show, choosing again a match the row no longer holds, and undoing a repair from a review that predates it (subject to the gaps above).
- **Review record:** `held_match` can now record a chosen or re-matched entry, and a new `orphaned_claim` member records which edited entry the review showed.
- **Conformance:** cases C14 and C138 are updated, new cases and E6 review files are added, and open questions are updated. Rows that are `unverified` stay with #205.

## Verification
Line numbers are in `docs/design/specs/review-file/v1.md` on this branch.

- **Claim:** every combination of row state and decision still has exactly one outcome.
  **Checked:** the decide table (R4, stage 2). A one-off script (not part of this repository) found 63 table rows covering 3,360 combinations, with no gap and no overlap.
- **Claim:** `applied` and repaired rows have no placeholder left, and no other outcome changed.
  **Checked:** lines 848-873, compared cell by cell with #207's table by a second one-off script.
- **Claim:** the rules outside the table are stated and have cases.
  **Checked:** L3 at lines 892-912 and G2 from line 916; pre-marking, held matches and the pause at lines 988-1055; the review record at lines 551-552 and 598-640; cases C24 to C34, C150 to C169 and C200 to C209.
- **Claim:** the departures and exceptions are recorded.
  **Checked:** open questions 29 to 32, from line 1983. The known gaps above are not among them.
- **Claim:** references to the ledger proposal resolve.
  **Checked:** all 13 section anchors resolve against 0005.
- **Test:** none, because this changes a draft specification only and there is no implementation to exercise yet. `nox -s gate`, including the docs lint, passed. To review by hand, follow E6 through the table.

Fixes #204
