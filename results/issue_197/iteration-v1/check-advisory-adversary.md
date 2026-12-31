# Adversarial review: issue 197 / review-file-spec-stable

**Result.** `patch.diff` is empty (0 bytes), so there is no fix to refute and no red→green proof. Nothing the issue asks for has been delivered. I tried to refute the decision to stop and could not: the brief's own stop condition still holds on the target (`b78e296`). `build-notes.md` is withheld, so I infer the stop from the empty patch. All `path:line` below are on that target, not on the brief's `57a9443`.

## For the human

- NEEDS-HUMAN [human] — **Rule L4 still waits for a revision, so the specification cannot be frozen.** `docs/design/specs/review-file/v1.md:3246` still says "and L4 is revised with it", one of the two sentences on which criterion 1 makes Do stop. The other ("Until the recovery specification does, G1 goes by this") is gone. The recovery specification has since landed and says the same from its side: `docs/design/specs/recovery/v1.md:2068-2074` says L4 "refuses `u` on entries that R6 rules out" and "Its text is to be revised". It also asks for a change of R4: an `unverified` create is shown with its booked destination, and that is R4's "stored destination" (`recovery/v1.md:593-598`). `review-file/v1.md:818` uses the term without that definition. These are rule changes, which this slice may not make. File the follow-up issue (brief, *Open questions*, 1) and add it to `Depends on`. Another Do round before that would stop again.
- NEEDS-HUMAN [human] — **The other rulings the brief wants before Do are not in the text either.** Questions 38, 39 and 40 end "is not decided" (`review-file/v1.md:3168-3188`), 44 to 49 "must be answered before D3" (`:3163`, `:3210-3225`), and the order of `decide`'s checks is open "until 0005 fixes an order" (`:3476`). In question 40 `review-file` writes a file that `decide` refuses unchanged, and so in question 39 for an account named `(split)`; a freeze would keep both. See the brief's *Open questions*, 5 and 6.
- NEEDS-HUMAN [human] — **The brief does not cover questions 56, 57 and 59 to 61, and two of them need a ruling.** They were not in its list at Plan.
  - Question 57 leaves known gaps in G3 "for a follow-up before #299" (`:3332`, `:3398`), but #299 is already in the base. Its own example: an older review saved with `a` and a typed-over account becomes an approved create, and `apply` can book the line beside the existing entry (`:3344-3353`). That is a double-booking route.
  - Question 61 leaves open how the file holds the bar on creating a line after `resolve --reject`, and says #38 "has to settle this first" (`:3430-3449`).
  - Questions 56, 59 and 60 only stand "to confirm" (`:3259`, `:3407`).

  Criterion 3's classes need these added, or the next round has no instruction for them.

## What the green gates do not show

- **`check-gates.json` is no evidence for this change.** C4-ci passed on the unchanged base. C4-testenv-collect and T2 passed with "no patch.diff, nothing to check". C4-verify's exit 77 is not the exit 77 the brief expects for a docs-only patch: `gate-logs/C4-verify.log` gives "bundle has no patch.diff" as the reason.
- **The base is still red by the brief's own checks.** `review-file/v1.md:4` is `status: draft`, `:6` is `stability: unstable`, and `:14` is the DRAFT banner. `grep -c "to confirm"` prints 11, five of them headings of lists to confirm after the first at `:2930`. `docs/design/specs/README.md:20`, `docs/design/README.md:24` and `docs/design/architecture/09-build-order-and-roadmap.md:48` still say draft.

## For the next round (not defects of this empty diff)

- **Some "as built" text is already false, so it must be corrected, not only reworded.** `review-file/v1.md:1084-1085` says `decide` "does not have the exception yet", but it does (`src/autobook/pipeline/decide.py:311-333`, used at `:495`). `:2080` says the offered match's comment "is not written yet", but the renderer writes it (`src/autobook/pipeline/review_file.py:673-675`). Question 58 (`:3377-3383`) repeats both.
- **The brief's counts are out of date.** *Conformance* now has 232 case rows, not 216, and there are 15 links into the 0005 draft, not 14 (`:3479-3493`). C220, which criterion 1 tells Do to check, is withdrawn (`:2233-2236`). C195 and C196 still state the old L4 (`:2828-2829`).

## Attempted and not refuted

- That Do stopped without cause: the sentence at `:3246` is there, and the recovery specification confirms it is still pending.
- That a partial patch should have been delivered: the brief says Do stops and reports, and asks for everything "in one change". A specification marked stable cannot be edited again.

<!-- pdca:leaf-complete -->
