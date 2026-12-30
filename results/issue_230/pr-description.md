## Summary

**User impact:** When a line is held for review because it might be one side of a currency exchange, the design did not say whether you may divide it over several accounts yourself. The program already accepts that, but nothing promised it or tested it.

This PR settles it: **you may.** It writes the rule into the design documents and adds tests for it. Program behaviour does not change.

**This is the opposite of what the issue title asks for.** The issue asks to reject such splits. The maintainer decided on 2026-12-26 to allow them on a row that was only queued: the suggested account may be wrong, you can already type over it, and the same currency check runs on the accounts you save. Rows that the program holds back entirely still take no split.

Reported in [#230](https://github.com/Ralphovi/autobook/issues/230). Builds on the currency check from #128, which needs to be on `main` first.

## Motivation

Without a stated rule, the parser's behaviour was an accident that a later change could reverse unnoticed, and the review-file specification had to leave it as an open question (50).

## What to look at

- The new definition of "FX-gated row" in proposal 0005, section 12. It is the core of the change. Please check that it says no more than the decision above.
- Test case C342 in the review-file specification, which lists what happens to such a split: approved, kept but not yet approved, or the file refused.
- The new tests in `tests/test_fx_gate.py`, under "a split the user writes on a row the gate queued".

To try it: have a rule that only proposes point at an account that holds two currencies, so that the row is queued as "possible FX leg". Write two expense parts under the row, mark it `a` and run `autobook decide`.

Known limits, none of them changed here:

- A row that is FX-gated only because of a matching ledger entry can still get a split approved today when **several** entries fit, because no review shows those entries yet (#299). Architecture chapter 5 now says so.
- Once #299 shows searched entries, a split that drops a search will need a second review before it is approved. #317, which is to propose the row again, needs to cover splits as well as a single typed account.
- The specification's new wording about keeping an edit does not exclude `unverified` rows, where `decide` still refuses an edited `a` and records nothing from the file. That wording needs a follow-up.

## Root cause

Proposal 0005 section 12 barred a user-written split on "an FX-gated row" without defining the term. It could mean only rows the gate holds back, or also rows it queues; the parser goes by the offer the review showed, which allows the split on a queued row.

## Fix

Documents and tests only, nothing under `src/`:

- **Proposal 0005 §12:** defines the term. An FX-gated row is an `out_of_scope` row with create barred, or one that takes `m` only because of a candidate's own ground. A row the gate only queued is not one.
- **Review-file specification:** R10 states the rule and notes that `decide` refuses every `a` on a `match_held` row. C342 becomes normative for the queued row. Question 50 is withdrawn.
- **Same specification, so it does not contradict itself:** R3, *Edited*, L1, G3 and question 27 now cover the case where a typed-over account leaves the destination currency unknown and the row stays pending with the edit kept.
- **Architecture chapter 5:** removes question 50 from the undecided list, states the rule, and records the gap before #299.

## Verification

Paths and lines are on this branch.

- **Claim:** one rule, defined once and followed by the other documents.
  **Checked:** `docs/design/proposals/draft/0005-beancount-ledger.md:3045-3057`; `docs/design/specs/review-file/v1.md:1593-1605`, `:2561` (C342), `:2917` (question 50); `docs/design/architecture/05-building-block-view.md:1894-1896`, `:1941-1945`.
- **Claim:** the gate checks the parts of a written split.
  **Checked:** `src/autobook/pipeline/review_parser.py:962`; a waiting ledger entry still bars `a` at `:959`.
- **Claim:** a split on a queued row is accepted, and approved only where the saved parts allow it.
  **Test:** `tests/test_fx_gate.py:2173` (approved), `:2189` (file refused), `:2206` and `:2223` (kept, not approved).
- **Claim:** FX-gated rows still take no split, and the neighbouring cases behave as described.
  **Test:** `tests/test_fx_gate.py:2242` (refused), `:2260`, `:2270`, `:2282`.
- **These tests do not fail without this PR**, since it changes no behaviour. Instead, each guarded behaviour was broken in `src/` one at a time, and a new test failed each time.
- **Limit:** the cases that show a candidate stop at the parser, because `decide` records no file with a candidate line before #299.
- `nox -s gate` passes (4174 tests), with no broken relative links.

Fixes #230
