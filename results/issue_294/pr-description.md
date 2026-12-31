## Summary
**User impact:** When a payment comes back that you once split over several
accounts, such as a loan instalment, the design says the earlier split can be
offered as a starting point. The review-file specification did not say how that
looks or what happens if you leave it as it is. Nothing changes in the running
tool yet: no command shows this offer today.

This PR specifies that behaviour in the review-file specification and adds the
missing test cases for splits you type yourself. It is documentation only.

Reported in [#294](https://github.com/Ralphovi/autobook/issues/294).

## Motivation
The specification is what the feature will be built from, and it is due to be
frozen. Without this text, whoever builds the offer would have to decide alone
whether old amounts can be approved by accident and when a whole review file is
refused.

## What to look at
The change is one file, `docs/design/specs/review-file/v1.md`. Start with the
passage headed *The previous split as a starting point*, then open questions 59
and 60.

In short:

- The earlier accounts and amounts are shown unchanged, never scaled, and never
  pre-approved.
- If the amounts do not add up to the new payment and you leave them so, the
  whole file is refused, including your decisions on other rows. You either
  correct the split or delete that row's lines.
- The offer is withheld wherever correcting it could not work.

Two choices need your confirmation: the offer is shown on fewer rows than the
proposal strictly requires (question 59), and the refusal also applies when the
row is marked skip or reject (question 60).

Known limits of the specified behaviour, worth settling before it is built:

- A row shown with an earlier split cannot be booked to a single account, and
  deleting its lines only brings the same offer back at the next review.
- If the old amounts still add up (same instalment, different interest share),
  approving the row books the old shares. The `?` mark and the word
  `previous_split` are the only warnings.
- Anyone who sends a payment with a matching description can produce a row that
  blocks the file until it is corrected or deleted.
- Correcting the loan share of an instalment usually takes two reviews.

## Root cause
Proposal 0005 §12 describes both user-written splits and the earlier split as a
starting point, but the specification covered only the first. Three refusals
that the proposal names also had no case: a changed source posting, a part of
zero, and parts that miss the amount by one cent.

## Fix
- R10 defines what is written for a previous split, when it is shown, what
  saving it as written does, and how a correction is approved.
- R10's rule that compares numbers with staging or the review record no longer
  reads as covering the amounts of parts the user writes.
- The sentence saying a queued row never blocks the file now names this one
  exception.
- R12 adds the method comment `previous_split`, with no amount or text from the
  earlier entry.
- New cases C348 to C357, with C331 and the case ranges updated. C352 to C357
  concern the offer, which is not built yet.

Building it later also needs the staging table to accept the new method name
(`src/autobook/staging.py` restricts it to `rule`, `knn` and `llm`).

## Verification
Line numbers are in `docs/design/specs/review-file/v1.md` as changed by this PR.

- **Claim:** the previous split is defined, and no command shows it yet.
  **Checked:** `:1904-1992`, against proposal 0005 §12.
- **Claim:** the one blocking queued row is stated where the opposite is said.
  **Checked:** `:1352-1354`.
- **Claim:** the comment has a fixed form.
  **Checked:** `:2096-2098` (R12).
- **Claim:** the three uncovered refusals, and a closed account or wrong
  currency on a written part, exit 5 and record nothing.
  **Checked:** C348 to C351 (`:2975-2978`), run through `decide`; each was
  refused at the line the case names.
- **Claim:** the outcomes for an unbalanced, corrected, deleted or unchanged
  offer match what the parser does.
  **Checked:** C353 to C355 and C357 (`:2980-2982`, `:2984`), run against the
  existing parser with hand-made input, since nothing produces these rows yet.
- **Not verified by a run:** when the offer is shown or withheld and what is
  written for it (C352, C356; `:2979`, `:2983`). No code does this yet.
- **Test:** none added, as this changes documentation only. The parser is
  unchanged, so the runs above do not fail without this change. Without it, the
  specification has no mention of `previous_split` and no cases C348 to C357.
- **Gate:** `nox -s gate` passed, including the link check and typos.

Fixes #294
