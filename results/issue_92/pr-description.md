## Summary
**User impact:** Anyone reading the design documents is told that the "rules first, mined from history" proposal is still an undecided draft, although the report it was waiting for is in and the decision is to proceed.

This PR marks proposal 0004 as accepted and updates the links and status statements to match. The proposal's text is accepted unedited.

Reported in [#92](https://github.com/Ralphovi/autobook/issues/92).

## Motivation
Contributors need to know which designs are settled and which can still change. Proposal 0004 was to be accepted once R1, rule mining in the backtest, had reported:

- #178 (PR #187) implemented R1.
- #181 (PR #188) records the report on real history and the decision to **proceed**. This acceptance rests on that report.

**Merge order:** this change builds on #181, so merge PR #188 first. Once accepted, the proposal file is frozen, so it must already contain the R1 result.

## What to look at
- The proposal moves from the draft folder to the accepted folder, and only its status line changes.
- The proposals index now lists it under *Accepted*.
- The README, the roadmap and proposal 0005 no longer describe it as a draft or its acceptance as pending. The remaining edits only point links at the new location.

To try it, open the proposals index and follow the 0004 link, then follow the roadmap's *R1 result* link.

Accepted does not mean implemented: the remaining graduation criteria (#179, #42) are still open. Note also that the process this follows, ADR-0004, is itself still marked *Proposed*; this PR does not change that.

## Root cause
The condition for accepting 0004 is met once #181 lands, but the file's location, its status and the documents referring to it still say draft. ADR-0004 requires the move to `accepted/` and the status change to happen in the same change (`docs/design/adr/0004-proposal-and-spec-process.md:37-38`), after which the file is frozen (`:44`).

## Fix
- Rename `docs/design/proposals/draft/0004-rules-first-mined-from-history.md` to `docs/design/proposals/accepted/`, changing `status: draft` to `status: accepted`.
- Move its row in the proposals index from *Draft* to *Accepted*, and put the note about its acceptance in the past tense.
- Update the status wording in the root README, in the *Documents* item of proposal 0005 (re-wrapped) and in order 3 of the roadmap.
- Retarget the links to the old path, including the absolute URL in the enhancement issue template and the link in the threat model.

## Verification
Paths and line numbers are as of this change.

- **Claim:** The proposal is accepted and its body is untouched.
  **Checked:** `docs/design/proposals/accepted/0004-rules-first-mined-from-history.md:4` reads `status: accepted`; the rename diff has no other changed line.
- **Claim:** The frozen text includes the result and the decision.
  **Checked:** same file, `:236` (`## R1 result`) and `:281` (**Decision: proceed.**).
- **Claim:** The index and status statements agree.
  **Checked:** `docs/design/proposals/README.md:25-29` and `:55-56`; `README.md:26-27`; `docs/design/proposals/draft/0005-beancount-ledger.md:3676-3677`; `docs/design/architecture/09-build-order-and-roadmap.md:46`.
- **Claim:** No link to the old path remains.
  **Checked:** `git grep -n -E "draft/0004-rules-first-mined-from-history|\]\(0004-rules-first-mined-from-history"` finds nothing (12 lines before the change). The link checkers do not check `#` anchors, so the roadmap's `#r1-result` target was checked against the heading by hand.
- **Claim:** The immutability rule allows this change.
  **Checked:** the script from `.github/workflows/docs-immutability.yml`, run locally against `main`, passes.
- **Test:** no new test, as this changes only documentation and an issue template. `nox -s gate` passes with the rename tracked by git: 1830 tests passed, 1 skipped, 15 deselected, and the docs check found 0 broken links among 155.

Fixes #92
