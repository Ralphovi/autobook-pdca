Attacker-reachable inputs this diff touches: **the review file as handed back** (threat model, input 5) and **saves by the ledger's other writers** (input 4, here the user's own edits to an entry, an `open` or the configuration). The patch changes the specification only, so each finding is about the design. No memo text, OFX field, model output or paperless data reaches the new rule. It reads the review record and staging, never the file.

## Findings

- NEEDS-HUMAN [impl] — **High** (outcome: a line booked twice). `docs/design/specs/review-file/v1.md:1071-1073`, with R12's list at `:1894` and case C231 at `:2716`. **The file never tells the user that `a` on this row creates a second booking.**
  - **Input, and who controls it:** the row mark, typed by the user. No attacker is needed.
  - **What goes wrong:** G3's exception rests on "the review has shown the user the match the create gives up, on a line its record marks as one §7 only offers". That mark, `fx_offered`, is only in staging. On an ordinary matched row with one candidate, `a` **confirms** the match and books nothing (E6, `b8d1c4`). On this row the same `a` **creates** a booking beside the entry. The visible difference is `?` instead of the pre-marked `a`. Until now G3 stopped a mistaken `a` with exit 5; the exception removes that stop. `apply` does not catch it either, because the create is bound to exactly the entry shown.
  - **Why the existing warning does not help:** the code writes "already in the ledger: typing an account and marking it a would book it twice" above a matched row (`src/autobook/pipeline/review_file.py:95-97`). That comment is interim until #299 shows the candidate line (`review_file.py:527`; `docs/design/architecture/05-building-block-view.md:1832-1833`), and R12 does not list it. #299 also builds this exception, so the warning can go in the same change that makes the `a` legal.
  - **Input that shows it:** C231. H is unchanged, and adding GBP to the configuration turns the row from `a` to `?`. The file shows `Q7M2XB ? … -200,00 EUR Ausgaben:Sonstiges` above `Q7M2XB.m… - … -200,00 EUR Aktiva:Bank:Tagesgeld`. There are no posting lines, and C231 expects no comment. A user who types `a` to accept the match again, as in earlier reviews, gets a second −200,00 EUR booking. A configuration change can do this to many rows at once.
  - **Fix:** have R12 require an annotation above a row whose recorded `search` match is shown only as a §7 offer. It should say that `m` on the line below confirms the entry and `a` books the line again. Expect it in C230, C231 and C238, and correct the sentence at `:1071`.

- NEEDS-HUMAN [human] — **High** outcome (a line booked twice), unlikely in practice. `docs/design/specs/review-file/v1.md:1104-1112`, C238 at `:2723`, question 57 at `:3214`. **An older review can turn a confirmed match into a second booking, and nothing refuses it.**
  - **Input, and who controls it:** an older review file, saved again by the user or handed back by the driver (`apply --from`).
  - **What goes wrong:** after an `open` directive is changed and changed back, the entry's fingerprint and the version tuple are both unchanged. The older file's `a` therefore replaces the later confirm, and `apply` can book beside H. The text states this openly and accepts it. For an entry Autobook created, question 57 says that step 7 does not report the duplicate either.
  - **Input that shows it:** C238 as written.
  - **Decision needed:** accept this for v1, or adopt one of the two checks question 57 describes. The second (at `decide`, does §7 still only offer the unchanged entry?) refuses C238 and still accepts C234. It departs from the brief's criterion 1, under which the review record and staging alone decide, so the builder cannot choose it.

- NEEDS-HUMAN [human] — **High** outcome (a review from before a version change is booked), only if the build order allows it. `docs/design/specs/review-file/v1.md:3233-3239` (question 58), C236 at `:2721`. **The exception is safe for a configuration change only once the version gate exists.**
  - **What goes wrong:** question 58 says that without #46, `decide` accepts C236's older review and `apply` can book beside the entry. It does not require #46 to land first. If #299 and the writer (#38) are built before #46, C231's review replaces the confirm and the line is booked twice.
  - **Input that shows it:** C236, run on a build without the version gate.
  - **Decision needed:** make #46 a prerequisite of the first release in which `apply` writes, or of #299's exception. Today nothing can reach this: `decide` refuses every file that holds a candidate line, and the writer is a stub.

## Checked, no finding

- **A forged offer:** `fx_offered`, `held_match` and the identities come from the review record, so editing, moving or deleting candidate lines or comments cannot trigger the exception.
- **"Every line is offered" when no line holds the identity:** the first condition closes this. C235 tests it with G4 out of the way, with and without another offered entry.
- **Copies of an `autobook-id`:** C233 covers identical copies, differing copies, a copy that is not offered, and a copy of kind `e`. C237 covers an unrelated entry that is not offered.
- **A deleted or edited entry:** G4 still refuses the `a` (C232, C234). For an undone edit, the no-double-booking argument holds, because 0005 §18.1's review fingerprint covers the postings.
- **Rows the FX-leg gate bars, no-create offers and typed-over accounts:** the exception lifts G3 only. L1, C107 and R6 still apply.
- **The offer `full`:** C239 covers it, and refuses `a` with `u`.
- **Saving unchanged:** the row stays `?`, so an untouched file creates nothing (C230).
- **Money, privacy, model and paperless surfaces:** not touched. The case data looks synthetic.

## Evidence limits

This review is by reading only. The patch ships no executable test, and `gate-logs/C4-verify.log` ends with exit 77, as the brief expects. The cases above cannot run until #299, #46 and the writer exist.

<!-- pdca:leaf-complete -->
