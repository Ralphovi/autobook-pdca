# Adversarial review: issue 294, review-spec-user-splits (round 4)

One finding for the human. It is a real dead end for the user, and the text does not name it. I tried to refute the rest and could not.

## Findings

- NEEDS-HUMAN [human] — `docs/design/specs/review-file/v1.md:1979-1983`: a row shown with a previous split **cannot be booked to a single account**, and the specification does not say so.
  - **Failing case:** an earlier instalment "DARLEHEN 4711" was booked as interest plus principal. A later line has the same source account and narration, but is only a fee or an extra repayment that belongs to one account. On a row that meets the conditions of `:1928-1963`, the offer replaces whatever single account the row would otherwise show.
  - **What I ran**, against the real parser with `a` on the row:
    - an account typed over `(split)`, with the posting lines kept or deleted: exit 5, "this account column cannot be edited" (`src/autobook/pipeline/review_parser.py:508`);
    - one part for the full amount: exit 5, "a split needs two parts or more" (`review_parser.py:578`);
    - two parts to the same account, 999,99 and 0,01 EUR: accepted (exit 0). It is the only way through the file, and it books an artificial split.
  - Deleting the lines leaves the row undecided, and by the display rule the next review shows the same offer again. The "two ways out" therefore cover a wrong amount, not a wrong shape.
  - The patch does what the brief asks ("Typing over `(split)` stays refused (C325)"), so this is not a builder slip. **Decide:** either accept the limit and state it at `:1979` and in question 60 (`:3539`), or let an account be typed over `(split)` for this one method. The second choice needs a parser change.

- Note, no action needed for sign-off: the "As built" sentence at `docs/design/specs/review-file/v1.md:1909-1910` names two blockers, the missing search and the renderer. There is a third. The staging table itself refuses the method: `CHECK (method IN ('rule', 'knn', 'llm'))` (`src/autobook/staging.py:188`). An insert with `previous_split` failed with an `IntegrityError` when I tried it. The follow-up issue for building the offer should include that schema change.

## Attempted to refute, could not

- **Red on the base.** At `HEAD`, `v1.md` has 0 hits for `previous_split` and 0 for `C348`. The new cases start at C348, not C347 as the brief says, because the base already uses C347 (`v1.md:2974`).
- **C348 to C351** (`v1.md:2975-2978`). I ran all seven variants through `autobook decide`. Each exits 5, records nothing and names the line the case states.
- **C353, C354, C355 and C357** (`v1.md:2980-2982`, `:2984`). I ran them against a recorded review with empty `exact` and `transfer` searches in both accounts. All outcomes match:
  - the unbalanced split aborts at the row line at `?`, `a`, `s` and `x`;
  - changing only the interest part is approved at once;
  - changing the sum of the loan parts leaves the row `pending` with the edit kept;
  - moving an amount between two loan parts is approved.
- **Limits of these runs.** The renderer refuses unbalanced parts, so I set the amounts in the file text after rendering. I also stored the method as `rule`. I did not run C354's follow-up review. C352 and C356 say what `review-file` writes for an offer nobody has built, so I could only check them by reading.
- **Earlier rounds' findings.** The conditions now exclude a held match and a one-part split (`v1.md:1942-1957`). The match bullet agrees with C225 and C235 (`:2913`, `:2923`), and the reason about `m` is now limited to offers that allow it (`:1938-1941`).
- **The verdict in `check-gates.json`.** C4-ci passes in the frozen log (4179 tests, docs and typos). I re-ran the docs lint and the link check: both are clean. C4-verify is unverifiable only because the patch ships no test, as the brief expected. C4-ci is no evidence for the new cases, since no test in the patch covers them.

<!-- pdca:leaf-complete -->
