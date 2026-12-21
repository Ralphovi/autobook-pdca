## Summary
**User impact:** if you save a review file a second time, or change your mind in a later review, the draft specification does not say what happens to what you decided before. That includes whether an `a` you left in place confirms an existing ledger entry or creates a new one.

This PR writes those rules into the draft review-file specification. It is documentation only: no program behaviour changes, but the code that will write and read review files is to be built from it.

Reported in [#203](https://github.com/Ralphovi/autobook/issues/203).

## Motivation
The review file is where the user decides what gets booked. The code that writes it (#32) and the code that reads it back (#194) need one shared answer for every repeat or changed decision. Otherwise each has to invent it, and a mismatch could book an entry twice or drop a match the user chose.

## What to look at
One file, `docs/design/specs/review-file/v1.md`. Start with section R4 and the worked example E6, which follows three bank lines through several saved files.

- A saved file is always read the same way. What it then does depends on the row's current state.
- Anything refused refuses the whole file, and nothing from it is recorded.
- Rows that are `unverified`, `applied` or `repaired` only have interim rules. #204 (`applied`, `repaired`) and #205 (`unverified`) will decide them.

Choices and gaps worth your opinion:

- **A withdrawal that does not withdraw.** If you leave `?` on an approved row whose chosen or rebound match has since been edited, the row stays approved and `decide` says so. The ledger proposal (0005) asks both to withdraw the row and to keep the claim on that entry. See open question 28.
- **Two saves can do what one save refuses.** `a` is refused where it would replace a match the review did not show as proposed. Saving `s` or `x` first and then `a` is accepted, and `apply` searches the ledger again before booking.
- **Not settled by this text:**
  - L1 does not say that an unchanged `a` on a possible currency-exchange leg is still refused, as §7 of the ledger proposal requires (case C107's row).
  - `s` says it clears a chosen match, while `x` keeps the recorded match, which case C147 relies on. No open question explains the difference.
  - A `chosen` row whose claim moved after a review showed it orphaned can still be rebound from that older review.

## Root cause
R4 (*Replacement and withdrawal*) was a placeholder. The review record also did not say which candidate line was the proposed match, so the meaning of `a` could change between two readings of one file.

## Fix
- **R4, stage 1:** decodes each listed row from the file and its review record only.
- **R4, stage 2:** one decide table over the row's live state, including rows the file omits. Two live ledger checks and two file-wide checks (claims on entries, and a create over an unshown match) can still refuse the file.
- **Review record:** a new `held_match` member names the proposed match's line, for every search match shown on a line of its own.
- **Related rules:** R1, R3, R5 and *Conventions* are adjusted to agree with R4.
- **Conformance:** example E6, cases C13, C14 and C116 to C149, and updated open questions.

## Verification
Line numbers are in `docs/design/specs/review-file/v1.md` on this branch.

- **Claim:** a saved file decodes the same way every time.
  **Checked:** `held_match` at lines 359-367, 498, 543 and 588-590; stage 1 at 673-690; cases C116 and C117.
- **Claim:** every combination of row state and decision has exactly one outcome.
  **Checked:** the table starting at line 740. A one-off script (not part of this repository) found 51 table rows covering 3,360 combinations, with no gap and no overlap. 1,568 of them are interim.
- **Claim:** interim outcomes apply to `unverified`, `applied` and `repaired` rows and to no others.
  **Checked:** the same table, with a second one-off script; listed under open questions from line 1682.
- **Claim:** the checks that are not in the table are stated and have cases.
  **Checked:** lines 794-846; cases from line 1339.
- **Claim:** references to the ledger proposal resolve.
  **Checked:** all 13 section anchors resolve against 0005.
- **Test:** none, because this changes a draft specification only and there is no implementation to exercise yet. `nox -s gate`, including the docs lint, passed. To review by hand, follow E6 through the table.

Fixes #203
