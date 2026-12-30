## Summary
**User impact:** the design document for the ledger could be read as letting a
user confirm the wrong entry. When one of several similar ledger entries involves
a currency exchange and needs confirming, the loose reading also lets the user
pick any of the others listed beside it. What the tool does today does not
change: the parser already refuses that choice.

This change states in proposal 0005 that only the entry which needs the
confirmation can be chosen for that reason.

Reported in [#206](https://github.com/Ralphovi/autobook/issues/206).

## Motivation
Choosing between entries that look alike is something the proposal forbids
everywhere else. Its text should not leave room for an implementation to allow
it just because an unrelated entry stands next to them.

## What to look at
One documentation file, in two places: the rule itself and a short pointer to it.
The question to check is which entries a user may choose when a match has to be
confirmed:

- Only one entry qualifies on its own (say a two-currency entry next to a plain
  one): only the qualifying entry can be chosen.
- Several qualify on their own: each of them can be chosen.
- The statement row itself needs confirming: any listed entry can be chosen.

This builds on the change for #208 to the same paragraph, which is already merged.

## Root cause
Proposal 0005 §7 words the confirmation per candidate, while §8.2 and the
*Status* paragraph of §12 word it per row. The phrase "holds the row back" could
also cover the FX-leg gate's verdict on a candidate's own postings, which would
open every candidate line.

## Fix
- §8.2 names a second ground that belongs to the candidate: the gate would hold
  back its own postings, even where it moves a single currency.
- Where a candidate is offered only on its own ground, `m` is accepted on its
  line alone. A new `m` on a sibling without one aborts (exit 5).
- Where the row has its own ground, `m` is accepted on any candidate line.
  "Holds the row back" is defined there as the verdict on the row's proposed
  postings.
- §12 refers to §8.2 and does not restate the rule.

## Verification
Paths are relative to `docs/design/` unless they start with `src/`; line numbers
are those with this change applied. `0005` is
`proposals/draft/0005-beancount-ledger.md`.

- **Claim:** a candidate's own ground opens that line only.
  **Checked:** `0005:1557-1565`, including the exit 5 case and the same choice
  seen again.
- **Claim:** a row's own ground still opens every candidate line.
  **Checked:** `0005:1565-1569`.
- **Claim:** both gate verdicts agree with §7.
  **Checked:** `0005:1313-1325`.
- **Claim:** §12 no longer reads per row. **Checked:** `0005:3073-3076`.
- **Claim:** the specification and the code already behave this way.
  **Checked:** `specs/review-file/v1.md:2278` (C104) and `:2287` (C113);
  `src/autobook/pipeline/review_parser.py:776-780` and
  `src/autobook/pipeline/review_file.py:354-363`.
- **Test:** none added, as only proposal prose changes. `nox -s gate` passes.

Open question 23 of the review-file specification still says that this reading is
not what 0005 states. It is left for #197.

Fixes #206
