# Adversarial review: issue 309 / own-entry-dash-keeps-judgement

**Result: I could not refute the rule or the outcomes of C213 and C214.** One point needs a human. The patch departs from the letter of the brief, because the base has changed since the brief was written.

`V` is the patched `docs/design/specs/review-file/v1.md` at `$PDCA_TARGET`. `B` is the same file at the target's `HEAD`. The evidence below is a reading of the text plus text comparisons, because no executable test exists for this patch.

## For the human

- NEEDS-HUMAN [human] — `docs/design/specs/review-file/v1.md:859`, `:2836` (C213): success criteria 4, 6 and 7(c) are not met as written, and the brief was not updated.
  - **Criterion 4** asks for `x` on `3b5d7f`, the outcome `rejected`, then a review with the offer `evidence_only` and a visible `u`. The base has withdrawn both `x` on a row line (`v1.md:1735`) and `evidence_only` (`v1.md:159`), so C213 uses `s` instead.
  - **Criterion 6** asks for C213 on the `unverified` / `reject` row. That row no longer exists, so C213 is on the `skip` row (`:859`).
  - **Check (c)** should print nothing. I ran it, and it prints that one `skip` row. Only its case list differs.
  - **What is lost:** the brief wanted a later review to show the kept judgement as a `u`. With `s`, the difference shows only in the row's `unrelated` in the review record. The substitution looks forced and correct to me. Please accept the weaker demonstration, or amend the brief.

## Notes, no action needed

- `docs/design/specs/review-file/v1.md:2836` (C213, `autobook-id` variant): the failing case from iteration 1 is closed, since the other line's proposal ID now sorts after `3b5d7f`'s.
  - The case cites §11.2 for the search and then gives the order "by post date and then proposal ID". §11.2 does not state that order (`docs/design/proposals/draft/0005-beancount-ledger.md:2876-2884`). It comes from `src/autobook/pipeline/correlator.py:158` and `:169`.
  - Today's `propose` leaves trade lines out of that search (`src/autobook/pipeline/disposition.py`, `to_search`), so the code cannot confirm the order for these two rows. This affects only how the variant is set up, not the rule or its outcome.
- `gate-logs/C4-verify.log`: exit 77 is expected for a docs-only patch and is not evidence either way. The green `C4-ci` row shows that formatting, typos and docs checks pass. It does not show that the rule is right.
- Check (b) was not run. Its scripts, under `results/issue_199/`, are not in my inputs. In their place I compared the decision-table rows of `B` and `V` without their case column, and they are identical. So no outcome cell changed, but the ownership script itself is unconfirmed here.

## What I tried to refute, and could not

- **Red on the base.** The base has `decide` find these lines by the own entry "as L4 does". L4 defines that entry as one present in the ledger (`v1.md:894-898`). After the loss no line is picked out, and the ordinary replacement rule ends the coverage. The defect is real on the base text. Check (a) gives 0 on `B` and 2 on `V`.
- **L4 changed by accident.** The brief's L4 check prints nothing, so no word of L4 was removed.
- **Too much protected.** A `-` on a line without the own entry still ends coverage after the loss (`v1.md:1504`). C195's U7 and the second half of C214 keep their outcomes.
- **A `search` match wrongly protected.** The identity is taken from `matched_entry` only where `match_source` is `chosen`, so C192's row before the reapproval is not reached.
- **A stale review misusing the rule.** `resolve` gives a rejected row a new revision, so an older file exits 3 (C48) before R5 applies.
- **C214 refused by L4.** After the deletion L4 aborts `u` on every line except those the judgement covers entirely. The fee's line is covered, so the file is accepted as the case says.
- **The C213 variant defeated by the settlement-screen exemption.** 0005 leaves an Autobook-created trade entry out of settlement evidence only if it still has its `applied_hash` and its `autobook-id` resolves to one entry (`0005-beancount-ledger.md:3698-3707`). When C192's judgement is made, the copy carries the same ID, so T is evidence and `u` is legal on its line.
- **Other cases changed.** Comparing all case rows of `B` and `V` shows only C213 and C214 added.

<!-- pdca:leaf-complete -->
