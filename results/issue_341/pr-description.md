## Summary
**User impact:** The written rules for the review file are wrong or silent in
places that reach the user. They would refuse a "this entry is unrelated" mark on
entries that cannot be the one in question, and in one case would accept a file
while dropping the account the user typed. Nothing behaves differently today,
since this changes documents only. But once the rules are declared stable they
cannot be edited.

This PR settles those rules in the draft review-file specification and brings the
two documents that describe the same things into line.

Reported in [#341](https://github.com/Ralphovi/autobook/issues/341).

## Motivation
The review-file specification is about to be made stable. It has to agree with
the recovery specification and hold no undecided or untrue rule before then.

## What to look at
All changes are in the review-file specification, apart from a short note in the
recovery specification and the matching paragraphs of the architecture chapter.
These are the decisions to judge:

- **Marking entries as unrelated** after an interrupted booking: refused only
  where a line could show the row's own entry.
- **A row from an interrupted booking** is shown as it was booked, even if it has
  been proposed again since. It is always listed, and shows neither the method
  nor the queue reason. Listing it always departs from proposal 0005.
- **The document hint** has no fixed form yet. The privacy rules and the warning
  about its length stay.
- **Several faults in one file:** the order of the checks now decides the exit
  code. A file with both a parse error and an outdated version exits 5.
- **Typing over an account** on a proposed match now means "create this", not
  "confirm the match". The code already does this.
- Two smaller rulings: an unrelated mark is also refused on a line whose entry has
  left the ledger since the review was written; and a row left out because an
  account's currencies changed keeps its earlier state, except that an approval
  of different postings is withdrawn.

To check it, read the conformance cases C129, C195, C196 and C248 to C256.

## Root cause
The rule for unrelated marks was written before the recovery specification, and
some choices (the form of the hint, the order of the checks) had never been made.
Parts of the text also still described as missing things that have since been
built.

## Fix
- L4 refers to the recovery specification's table (R6) for which entries can be a
  row's own, without copying it.
- R4 defines the stored destination of an `unverified` create and what a review
  shows for it.
- R4 fixes the order of `decide`'s checks in seven steps. The FX-leg gate and the
  account checks are part of the parse and judge creates only.
- R4, stage 1, decodes `a` with an account typed over as a create.
- R12 leaves the form of the document hint open; questions 44 to 49 are
  withdrawn.
- "Not built" statements are corrected. Questions 62 to 65 record where the code
  is still behind, and 66 and 67 record choices made here.

## Verification
Paths are relative to `docs/design/`; line numbers are those of this change.

- **Claim:** L4 follows recovery R6 and C195 and C196 show the outcomes.
  **Checked:** `specs/review-file/v1.md:955` (L4), `:2980-2981` (cases);
  `specs/recovery/v1.md:2068` (the note; no recovery rule changes).
- **Claim:** the stored destination is defined and covered.
  **Checked:** `specs/review-file/v1.md:1329` and `:1361`; C248 at `:3022`.
- **Claim:** the order of the checks is fixed and has cases.
  **Checked:** `specs/review-file/v1.md:769`; C249 and C250 at `:3023-3024`.
- **Claim:** a typed account is not dropped.
  **Checked:** `specs/review-file/v1.md:816` and `:836`; C129 at `:2955`; it
  matches `_decoded` in `src/autobook/pipeline/review_parser.py:831`.
- **Claim:** the document hint's form is free and its limits stay.
  **Checked:** `specs/review-file/v1.md:2236`.
- **Claim:** differences from the code are recorded.
  **Checked:** `specs/review-file/v1.md:3589-3610`;
  `architecture/05-building-block-view.md:2018`.
- **Test:** none, as no code changes. The new rules were checked by reading. The
  repository gate (`nox -s gate`) passes.

## Known leftovers
Follow-up work, not changed here:

- Question 58 says `a` aborts on any matched row shown as `(none)`
  (`specs/review-file/v1.md:3573-3575`). For an ordinary proposed match, `a`
  confirms it instead. To be corrected with #342.
- The sentence that `a` confirms a `search` match (`:1285`) does not repeat the
  typed-account exception. Also for #342.
- The `apply-in` specification still says that a row left out by the gate is
  `pending` (`specs/apply-in/v1.md:508-511`). An approved one now stays approved.

Fixes #341
