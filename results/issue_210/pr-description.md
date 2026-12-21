## Summary
**User impact:** when Autobook cannot confirm that a booking run finished correctly, it marks the affected rows `unverified`. Under the draft specification you could then only leave them as they were: saving a review file that approved, re-matched or rejected one of them was refused.

This PR writes the missing rules into the draft review-file specification, including what rejecting one of several linked rows does to the others. It is documentation only: no program behaviour changes, but the code that will write and read review files is to be built from it.

Reported in [#210](https://github.com/Ralphovi/autobook/issues/210).

This is stacked on #207 and #209 and carries their commits under its own. They merge first: #207, then #209, then this one.

## Motivation
An `unverified` row is one where something already went wrong, so the answer to each mark you can put on it has to be settled before anything is built. Without it, the code that writes the review file and the code that reads it back cannot tell what approving, matching, skipping or rejecting such a row, or its linked rows, should do.

## What to look at
One file, `docs/design/specs/review-file/v1.md`. Start with the new worked example E4, then rule G1 in section R4.

- Leaving or skipping an `unverified` row changes nothing. You can approve it again as it stands, but not turn it into a different decision.
- If the matched entry was edited, you can point the row at another entry or reject it.
- If you type over an account on such a row, rejecting is the only mark accepted, and the edit is not applied.
- Rejecting one row also rejects the rows that have to be resolved with it, including rows you did not mark or that the file does not list. `decide` reports them. Where it cannot tell which rows belong together, it refuses the whole file.
- None of these decisions writes to the ledger.

Choices worth your opinion:

- **Matching a row that was approved as a new entry** is refused. The ledger proposal (0005) says such a mark "waits"; this draft records nothing instead. See open question 34.
- **Entries that can no longer be found** (deleted, or changed so they cannot be identified) hold only the rows whose source account is one the entry posted to, not every `unverified` row. The proposal leaves this to the recovery specification, which may widen it. See open question 36.
- **What recovery must keep.** The rules assume it retains each row's claim and the accounts of its entries. See open question 35.

Known gaps, which the text does not yet name. None of them writes to the ledger, and this area is expected to be reworked:

- The reach of an entry that can no longer be found ignores the account a transfer searches on its receiving side. Rejecting a row can therefore succeed where the file arguably should be refused.
- Where only one of two rows holds the other, the text does not say what happens if the file rejects both.
- On a row with an ordinary (not hand-chosen) match, choosing that match again is recorded even from a review that showed a since-vanished broken match. Rows in other states refuse this.

## Root cause
R4 (*Replacement and withdrawal*) gave every `unverified` row a placeholder outcome: no change for leaving or skipping it, refusal of the file for everything else. R6 and the examples deferred the rest.

## Fix
- **Decide table:** every placeholder for `unverified` rows is replaced with a final outcome: reapproval, rebind of an edited match, rejection, no change or refusal.
- **G1, a new file-level rule:** `x` takes the linked `unverified` rows with it, or refuses the file where the link is one-way, runs through an edited or missing entry, or crosses batches. It is the only rule that overrides a table outcome.
- **Edited:** on an `unverified` row, any typed-over account counts as an edit.
- **R6 and conformance:** the `unverified` paragraph, example E4, cases C44 to C48 and C170 to C186, a rewritten C13, and open questions 34 to 36.
- **Left to #211:** what else a review file shows under an `unverified` row, and whether it pre-marks one.

## Verification
Line numbers are in `docs/design/specs/review-file/v1.md` on this branch. The table checks used one-off scripts that are not part of this repository.

- **Claim:** every combination of row state and decision still has exactly one outcome.
  **Checked:** the decide table (R4, stage 2): 76 table rows covering 3,360 combinations, with no gap and no overlap.
- **Claim:** `unverified` rows have no placeholder left, and no other outcome changed.
  **Checked:** lines 842-858, compared cell by cell with #209's table: 448 combinations changed, all for `unverified` rows.
- **Claim:** linked rows are rejected together or the file is refused.
  **Checked:** G1 at lines 927-994; cases C47, C48 (lines 1771-1772), C170 to C172 (lines 1894-1896) and C184 (line 1908).
- **Claim:** the new rules are shown on a synthetic example.
  **Checked:** E4 at lines 1510-1562; R6 at lines 1256-1260; C13 at line 1737.
- **Claim:** the choices made where the proposal is silent or reads otherwise are recorded.
  **Checked:** open questions 34 to 36, from line 2225. The known gaps above are not among them.
- **Claim:** references to the ledger proposal resolve.
  **Checked:** all 14 section anchors resolve against 0005.
- **Test:** none, because this changes a draft specification only and there is no implementation to exercise yet. `nox -s gate`, including the docs lint, passed. To review by hand, follow E4 through the table and G1.

Refs #205, #199, #126.

Fixes #210
