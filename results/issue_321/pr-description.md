## Summary
**User impact:** nothing changes for users yet. The part of Autobook that writes approved rows into your ledger, and the undo for it, are not built. If such a run is interrupted, or you then edit or delete what it wrote, Autobook needs firm rules for what it may safely do next. Without them it could book a payment a second time.

This PR writes down the first half of those rules as a draft specification, "Recovery" v1, and lists it in the specification index. Documentation only.

Reported in [#321](https://github.com/Ralphovi/autobook/issues/321).

## Motivation
The ledger and the staging database are two stores with no shared transaction. Proposal 0005 §10.4 names what a recovery specification must settle, with the writer. The writer (#38) and undo (#39) would otherwise have to invent which rows a crash or an edit may release.

## What to look at
The new file is `docs/design/specs/recovery/v1.md`. It covers what is recorded before the ledger is changed (R1, R2), what a later check ignores as the batch's own writing (R3), which rows are decided together (R4), approving a row again (R5) and which other bookings wait while an entry is edited or lost (R6). What happens during automatic recovery and `autobook resolve` (R7, R8) is left to #322.

For a first pass, read *Motivation*, *Scope* and then *Open questions*. These choices affect what a user would experience:

- **A lost match holds widely.** If you delete one hand-written entry that an unconfirmed row was matched to, every match to a hand-written entry waits until you decide that row, unless Autobook can rule that entry out, for example because a confirmed row of the same account already accounts for it (open question 6).
- **A row's own entry does not tie it to another row's lost one.** This applies to entries Autobook created and can still recognise (open question 14).
- **One known limit remains.** If you flip the sign of a posting in an entry, approve the match again and then delete the entry, a new booking for that movement may not be held (open question 16).

## Root cause
Proposal 0005 §10.4 lists these points as still to be specified (`docs/design/proposals/draft/0005-beancount-ledger.md:2409-2416`). No document answered them.

## Fix
- New `docs/design/specs/recovery/v1.md`, status `draft`: requirements R1 to R6, conformance examples and open questions. R7 and R8 are one-sentence placeholders, and where they later differ from proposal 0005, the proposal governs.
- One row for it in `docs/design/specs/README.md`.

No code, and no change to proposal 0005 or to the other specifications. Two differences with them remain for now:

- **apply-in W23** holds less than R6. It governs the checks of `apply`, and recovery of an apply, until #38 widens it. The examples that need the wider rule (FP2, FP3 and R6's *Observable*) are marked as pending. The widening also has to count an entry as another row's own only while one entry carries that row's ID.
- **review-file G1** refuses some files that R4 now accepts, including cases in C172 and C220. R4 takes its place for those, and the review-file text is still to be revised.

## Verification
Paths are in `docs/design/specs/recovery/v1.md` unless given in full.

- **Claim:** the journal and the evidence have their fields.
  **Checked:** `:91-415` (R1, R2).
- **Claim:** retries, rows decided together and reapproval are defined.
  **Checked:** `:417-646` (R3 to R5).
- **Claim:** what a hard hold covers is defined for an entry that is edited, lost, found again or never written.
  **Checked:** `:648-825` (R6).
- **Claim:** the requirements have worked examples, and what is pending or not covered is stated.
  **Checked:** `:850-993` (*Conformance*) and `:995` onwards (*Open questions*). One gap to close with #38: no example yet tests a create of the same sign against a match that was approved again on another account and then deleted.
- **Claim:** the specification is listed in the index.
  **Checked:** `docs/design/specs/README.md:23`.
- **Claim:** the repository checks pass.
  **Checked:** `nox -s gate` passed on base `57a9443feb308e7a5d73c5fc960ada214d25fade` with both files known to git, including the documentation link check.
- **Test:** none. The change is documentation only, and there is no code to run the examples against yet.

Fixes #321
