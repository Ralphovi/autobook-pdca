## Summary

**User impact:** As the review-file specification is written, you cannot turn
down a suggested currency-exchange match on a line that was already matched to
that entry. If you approve the line as a new booking, the whole review file is
refused, and none of your other decisions in it are recorded either.

This PR changes the specification so that you can decline the suggestion, and so
that the review file tells you what that does. No code changes.

Reported in [#293](https://github.com/Ralphovi/autobook/issues/293).

## Motivation

This happens when an entry changes after a line was matched to it, for example
when you add a currency exchange to it. Proposal 0005 says you may then decline
the match and book the line as new. The specification said the opposite in one
rule and left the conflict open. It should be settled before `decide` implements
it (#299) and before the text is frozen (#197).

## What to look at

The change is in `docs/design/specs/review-file/v1.md`. Start with the exception
under rule **G3**, then *An offered match* (the comment shown in the file), then
cases C230 to C239.

To try it on paper: a line is matched to an entry. You add a currency exchange to
that entry, write a new review and mark the line `a` (approve) without picking
the offered entry. Before, the file was refused. Now the line is approved as a
new booking.

Points worth a maintainer's eye:

- On such a line `a` books the payment a second time, on purpose, where on an
  ordinary matched line `a` confirms the match. The row is never pre-marked, and
  the comment above it says so.
- The exception does not apply where the entry is unchanged and has gone back to
  being an ordinary match since the review was written.
- An older review, saved after you changed the entry back, may replace a newer
  decision. The booking it asks for is queued, not written.

Known gaps, not fixed here, for a follow-up before #299:

- An older review can still book a line beside an **unchanged** entry if it
  types a different account, or if you have since confirmed the entry, or
  skipped or rejected the line. Open question 57 names these three and says the
  list is not complete. The first is the usual route today, because a matched
  row shows no account.
- A further route of the same kind is not listed there: withdrawing a new
  booking or a confirmation with `?`, then saving the older review.
- The comment can understate one case. It says that typing one of your own
  accounts "at most queues the row", but an account that does not allow the
  line's currency, or that the currency-exchange check excludes, refuses the
  whole file.

## Root cause

G3 refuses a new booking over a match that the review did not show as the
proposal. A match that the review shows only as an offer is not shown as the
proposal either, so the rule also caught a user who had seen it and declined it.

## Fix

- G3 gets one exception, with three conditions: a candidate line of the row
  holds the matched entry; every such line is marked as only offered; and each of
  those entries that is unchanged since the review is still one that is only
  offered when `decide` runs. Nothing is read from the review file.
- The outcome is the ordinary one: approved, with the old match cleared and its
  claim released.
- R4 and R12 require a comment above such a row.
- The passages, table case lists, open questions (12, 41, 57, 58) and
  conformance ranges that depend on this are brought in line, and one line of
  `docs/design/architecture/05-building-block-view.md` lists question 58.

## Verification

All paths are `docs/design/specs/review-file/v1.md` unless named.

- **Claim:** declining a shown offer is accepted, as proposal 0005 says.
  **Checked:** the exception under G3 (`:1056-1108`) against
  `docs/design/proposals/draft/0005-beancount-ledger.md:1309-1312`; cases C230,
  C231 and C239 (`:2822-2831`).
- **Claim:** a match the user was not shown is still protected. **Checked:**
  C232, C233 and C235. C127, C129, C168 and C225 are unchanged.
- **Claim:** an older review with the account unchanged does not book beside an
  unchanged entry, on a pending or approved row that still has its proposed
  match. **Checked:** *An older review* (`:1110-1147`), C236 and C238.
- **Claim:** the text says that the code lags. **Checked:** open question 58;
  `src/autobook/pipeline/decide.py:303-305` has G3 without the exception, and
  `decide` refuses every decision on a candidate line today (`:711-718`).
- **Test:** none. The change is specification text, and the new cases can only be
  run once #299 builds them.
- `nox -s gate` passes (4179 tests, 15 deselected).

Fixes #293
