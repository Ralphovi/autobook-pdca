# Adversarial review: issue 341, iteration 8 (advisory)

`v1` is `docs/design/specs/review-file/v1.md` as patched, read at `$PDCA_TARGET`.

## Finding

- NEEDS-HUMAN [impl] — `docs/design/specs/review-file/v1.md:3573-3575` (question 58): **the as-built note is false for an ordinary matched row, and following it now books the line a second time.** It says that `propose` stores no account on a row it matches, so the row shows `(none)`, "and `a` on it aborts until the user types an account (R11)". That holds only where `held_match` is `null` (a match §7 only offers, or one not shown as the proposal).
  - **Failing case, run against the target code:** a `pending` row with a `search` match that its one `m` line shows, no proposed account, column `(none)`. `a` as written is decoded `confirm` and recorded `approved`. It does not abort. With an expense account typed over `(none)`, the same `a` is an approved `create` beside the matched entry.
  - **Why:** only a create needs an account (`src/autobook/pipeline/review_parser.py:968`). The note also contradicts R11 (`docs/design/specs/review-file/v1.md:2153-2155`, *What only a create checks*: "an `a` that confirms a match (R1) needs none") and the stage 1 table this patch rewrites.
  - **Why it belongs to this diff:** the sentence itself is unchanged, but the patch deleted the paragraph above it, which was about offered matches and gave it its scope. Criterion 5 asks for false as-built sentences to be corrected. The brief calls this paragraph "still true"; that is right only for the offered case.
  - **Fix:** limit the sentence to a row whose match no line shows as its proposal (`held_match` `null`), and say that on any other matched row `a` confirms at `(none)`. The rest of the paragraph can stay for #342.

## Attempts that did not refute the patch

- **The evidence.** The three red markers of the brief, and `rec`'s "text is to be revised", are each in the base and gone after the patch. The docs lint and the link check pass here. The frozen full gate passed (`gate-logs/C4-ci.log`). `C4-verify` exits 77 because the patch has no test, as the brief expects. So the red→green is a text search: it shows that old sentences are gone, not that the new ones are right.
- **The one edit this round asked for** (`docs/design/specs/review-file/v1.md:826-842`, R4, stage 1). The `create` and `confirm` rows agree with `src/autobook/pipeline/review_parser.py:841`, for an account on the row line, on a part of a proposed split, and in a split the user writes. The two decoding tests in `tests/test_decide.py` that cover this pass here.
- **"A saved file decodes the same way every time."** I looked for a way to change the staged account without a new revision, which would turn an untouched `a` into a typed-over one. `classify_row` in `src/autobook/staging.py` raises the revision on any change of `proposed_account` or `proposed_splits`, so the older file exits 3. The claim holds.
- **The decide table.** The new "unreachable" row for `confirm` with Edited `yes` overlaps no other row. A row applied as a confirm, whose file is saved again with an account typed over, is now a `create` with Same `no` and exits 5. G3 and G4 agree with the new decoding, a lost match included (C225, C229).
- **The workaround in R4 step 5 and R13 step 5** is gone, and the set of rows the gate and the account checks judge is that of the code (`kind == "create"`, not `applied`). C250's outcomes still follow.
- **L1's left-out rows** (C255, C256) agree with `outcome` and `replaces_approval` in `src/autobook/pipeline/decide.py`.
- **References.** Every link label used is defined, no case number occurs twice, and every case cited without a row is one that the *Conformance* text lists as withdrawn.

## For information, no action asked

- `docs/design/specs/review-file/v1.md:2955`, C129, third part: `a` with an expense account typed over an ordinary `search` match is an approved create beside the entry that match named. The sign-off of iteration 7 ruled this, so I do not reopen it. No comment above such a row warns of it: R4's comment is for offered matches only. Since every matched row shows `(none)` today, #342 is the place to consider that.

<!-- pdca:leaf-complete -->
