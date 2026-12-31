# Adversarial review (advisory): review-file-spec-open-rules, iteration 7

**Result: I tried to refute the evidence, the text and the verdict, and could not. There is no NEEDS-HUMAN finding.**

What I ran: the code from `$PDCA_TARGET`, copied into a scratch environment in this directory. The gate, decide and no-reject test files pass there (463 passed). I also wrote short tests for the outcomes this round adds. I did not re-run the full `nox -s gate`; for that I rely on `gate-logs/C4-ci.log`.

## The evidence

- **Red→green holds, but only as a text search.** "L4 is revised with it", "must be answered before D3" and "does not have the exception yet" are each in the base text of `docs/design/specs/review-file/v1.md` and gone after the patch. So is "is to be revised" in `docs/design/specs/recovery/v1.md:2068`. The docs lint, link check and `typos docs` pass here. This shows that old sentences left, not that the new ones are right, so I checked those separately below.
- **C4-verify proves nothing either way.** It exited 77 because the patch ships no test. The brief expects this. The C4-ci pass tests code the patch does not change, so it is no evidence for the new rules.

## The fix: attempts that failed

- **Gate on creates only** (`docs/design/specs/review-file/v1.md:779-790`, `:2297-2302`). It matches `src/autobook/pipeline/review_parser.py`, `_decision`. When run, an `a` that confirms a `search` match was recorded as a confirm, also after the `open` directive of the account its rule proposes had changed to USD, and an account typed over to a EUR and GBP source was refused with exit 5 (C250, without the stale tuple).
- **A row left out keeps its state** (`docs/design/specs/review-file/v1.md:884-885`, `:931-933`, C255, C256). When run after the `open` directive changed to USD:
  - a pending row stayed `pending`, and the other row of the file was approved;
  - an approved row saved with the same postings was unchanged;
  - an approved split with other postings was withdrawn, with either part as the held one.

  The skipped variant is covered by the existing test in `tests/test_fx_gate.py:2492`. I found no sentence left that says a left-out row becomes `pending`.
- **G3 and G4 against "left out"** (`docs/design/specs/review-file/v1.md:1042-1043`, `:1155-1158`). The code agrees: a left-out row never reaches G3, and a lost match still refuses the file.
- **Order of the checks** (`docs/design/specs/review-file/v1.md:765-797`). The three passages of 0005 cited for the order (§10.4, §10.6, §12) say what R4 claims. I looked for an existing exit 3 case that the parse-first order would turn into exit 5 and found none. C236 still reaches the version gate, since its parse passes.
- **L4 against recovery R6** (`docs/design/specs/review-file/v1.md:945-964`, C195, C196, C251). The file rule applies to the create and not to the match, as in R6's table. The outcomes are those the brief lists. The rule for an identity that no longer resolves goes beyond criterion 1, but sign-off confirmed it (B).
- **Offer `full` on a `pending` row** (`docs/design/specs/review-file/v1.md:1343-1352`, `:3425-3431`, C253). It is limited to rows that are not no-create rows, in both places. Question 67 describes 0005 §12 correctly.
- **Status notes** (`docs/design/specs/review-file/v1.md:3334-3339`, `:3551-3592`). Questions 41, 58 and 62 to 65 match `review_file.py`, `review_parser.py` and `decide.py`. Chapter 5 names the same questions (`docs/design/architecture/05-building-block-view.md:2018`).

## Limits of this check

- C248, C249 and C252 to C254 wait for #38, and the stale-tuple half of C250 waits for #46. I could check these only by reading. The same holds for every accepted `u` (C195), which waits for #127.
- I did not reopen points A to E, which earlier sign-offs confirmed.

<!-- pdca:leaf-complete -->
