# Adversarial review: issue 294, review-spec-user-splits (iteration 3)

**Result: I could not refute the core of the change.** Every new case that the parser can run today gives the outcome the specification states. What is left is one small wording defect and one fitness question.

Paths are on the target. `v1.md` is `docs/design/specs/review-file/v1.md`, and `0005` is `docs/design/proposals/draft/0005-beancount-ledger.md`.

## Findings

- NEEDS-HUMAN [impl] — `docs/design/specs/review-file/v1.md:1937-1945`: two statements in the list of display conditions are inaccurate. Severity is low, and neither changes which rows get the offer.
  1. `:1941-1945` cites C235 as an example of a deleted matched entry whose match is "lost", so that G4 refuses every approval. C235 (`:2917`) moves the entry's **date**. It says "G4 does not reach the row, since G's `autobook-id` still resolves", and G3 is what refuses the `a`. G3 does not reach an `a` whose destination is typed over (`:1047-1052`). So "no file approves the row, whatever amounts the user types (G4)" is not shown by C235. Fix: cite C225 alone for the lost match, and give C235 as a separate example that rests on "0005 bars the split on a match".
  2. `:1937` bars a candidate that "a search for **one of the parts** would find". The patch itself says at `:1981` that a search looks for the **sum** of the parts in an account. Failing case: C357's split (500,00 and 286,60 EUR to one loan account) with a hand-written loan entry of 786,60 EUR. The search for the sum finds it, and no search for a single part does. Fix: "a search in the account of one of the parts".

- NEEDS-HUMAN [human] — `docs/design/specs/review-file/v1.md:1969`, `:1982`, C354 and C355 (`:2975-2976`): the abort does not protect the case the offer was made for. 0005 motivates it with a loan instalment whose interest and principal change every period (`0005:1432`). Where the instalment itself is constant, last period's parts still sum to this period's amount. Then nothing aborts, and `a` books last period's interest and principal (C355; I ran it and the row is approved). The only warning is `?` and the bare word `previous_split`. If the user does correct both parts, the loan search changes, so `a` only queues the row and a second review is needed (C354, second variant; also run). The patch follows 0005 §12 and R3 here, so this is no builder error. Decide whether v1 accepts it, or whether the fixed comment (R12, `:2090`) should say that the amounts come from an earlier entry. Open questions 59 and 60 (`:3522-3537`) do not mention it.

## What I tried and could not break

- **Red on the base.** `previous_split` occurs 0 times in the base `v1.md`. The brief's second check, `grep -c "C347"` printing 0, no longer holds: the base already has a C347. The patch rightly starts at C348.
- **C348 to C351** (`v1.md:2969-2972`), run through `decide` on the target source. All exit 5 with staging unchanged, at the stated line: `.0` for a changed amount, currency or account; `.1` for the zero part; the row line for the one-cent miss, the closed account and the USD-only account.
- **C353** (`:2974`): exit 5 at the row line at `?`, `s`, `x` and `a`.
- **C354, C355 and C357** (`:2975-2976`, `:2978`): each `decide` outcome matches, including the two that stay `pending` because the loan sum changed. I did not run the follow-up review in C354.
- **How the split cases were set up.** The renderer refuses parts that do not balance, so I rendered a balanced split and then changed staging and the file to the stale amounts. This exercises the production parser and `decide`, not the unbuilt rendering.
- **Earlier findings.** The conditions now cover fewer than two parts, a held or lost match, and `match_held` (`:1940-1952`). The fresh approval depends on the net search, not on each amount (`:1978-1986`).
- **Gates.** `C4-verify` is unverifiable only because the patch ships no test, as the brief expects. The frozen `C4-ci` log shows every session passing. I did not re-run the full nox gate.

## Not covered by a run

- **C352 and C356** (`:2973`, `:2977`) describe what `review-file` writes for an offer nothing builds yet, so I checked them by reading only. Most of C356 asserts that the offer is absent, which today's code meets trivially. It proves nothing until the offer exists.

## Minor notes, no action needed

- `v1.md:1974` says the user has "two ways out". A third works: leave both parts alone and add a balancing `.3`. I ran it and the row is approved.
- C352 (`:2973`) lists `shown.exact` only. R3 wants a member for each screen that applies, and C235 lists `shown.transfer` as well. C89 has the same gap, so this follows precedent.

<!-- pdca:leaf-complete -->
