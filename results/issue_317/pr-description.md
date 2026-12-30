## Summary

**User impact:** When you correct the account Autobook proposes and the
correction cannot be approved right away, the next review shows the old proposal
again. You type the same account in every review, and the line can never be
approved with it.

With this change, the next `autobook propose` proposes the line with the account
or split you typed, checks it like any other proposal, and tells you what could
make approving it a second booking.

Reported in [#317](https://github.com/Ralphovi/autobook/issues/317).

**Merge order:** this builds on #324, #325, #327 and #329. They have to merge
first.

## Motivation

The design (proposal 0005 §7, *A user's edit survives*) says the next review is
proposed with the account you typed. Only the first half existed: `decide` kept
the edit, and nothing read it again. This is rare today, but #299 would make it
the ordinary case for every transfer you correct.

## What to look at

**To try it:** propose a statement, type another account over one line, and keep
it pending. One way is to remove the currency from the source account's `open`
directive just while you run `decide`. Run `propose` again: the review shows your
account, and `a` approves it.

**Please check this behaviour change.** If exactly one ledger entry fits the line
but does not move the account you typed, it is no longer taken as the match. The
line is queued with your account and a warning. Proposal 0005 §8.2 says an
unambiguous match creates nothing, with no exception. #323 adds the exception to
the text; until it merges, `main` differs from the design in this one case.

**Known limits**

- A second booking is still possible if you approve in spite of the warning.
  Until #299 shows the candidate entries, the warning is the only protection,
  and the future apply step has to search again (#38).
- A line **without** a kept correction is told less: a reason from the ledger
  search can still hide "pending transfer" there, as before.
- A matching entry that the currency check holds back blocks `a` until #299.
  Until then, skip or reject the line, or change the ledger.
- If another line has taken the matching entry, you cannot confirm that match
  before #299, so the warning stays. You can still approve the line.
- Confirming another line's match clears the warning for a hand-written entry.
  For an entry Autobook wrote, "transfer amounts disagree" stays until that match
  is applied, as for any line.
- When a corrected line is matched to an entry, it no longer records which rule
  proposed it. A trade rule that matches it ends the correction for good, even if
  you remove that rule later. In both cases the rule stays suspended, but its
  re-acceptance numbers miss this correction.
- A proposed split cannot be turned back into a single account.
- In one known case another line's correction changes an uncorrected line: the
  currency check refuses two entries of one amount and a corrected line sits
  between the two statement lines. The later line then says "ambiguous match",
  and `a` is not refused.
- `propose` reruns the transfer pairing, and rewrites its reservations, once for
  each corrected line that needs a warning computed this way. One measurement
  with 1,000 lines and 200 corrections took about 1.0 s instead of 0.1 s.

## Root cause

`decide` stored the typed destination in `human_correction`, but `propose`
classified every pending row afresh and never read it. The ledger search, the
pairing and the screen also each report one reason per row, so one known risk
could hide another once such a row became approvable.

## Fix

- **Propose** (`pipeline/disposition.py`): the saved account or split replaces the
  classifier's result; only the trade rules are still asked. The holds, currency
  check, search, pairing and screen then apply. `method` and `rule_id` are not
  rewritten.
- **Warnings** (same file): ledger and transfer facts are collected for every
  corrected row and joined. Telling adds no match or reservation.
- **Record** (`pipeline/decide.py`): `proposed` stays what the classifier
  proposed, a new `kept_edit` member carries the edit through later decisions,
  and only a destination you type over counts against a rule.
- **Review and index** (`pipeline/review_file.py`, `staging.py`): a corrected row
  has no `rule` or `knn` comment, and kNN learns from the saved record.
- `CLASSIFIER_VERSION` goes from 3 to 4. No schema change. The architecture
  chapters, threat model and docstrings are updated.

## Verification

Line numbers are those of this branch. Tests named `T` are in
`tests/test_propose_typed_over.py`.

| Claim | Code | Test |
| --- | --- | --- |
| A kept edit is proposed again, approved unchanged and counted once; an older review is refused | `src/autobook/pipeline/disposition.py:678`, `src/autobook/pipeline/decide.py:705` | `T:306` |
| It stays when the rule changes or is removed | `src/autobook/pipeline/disposition.py:416` | `T:349` |
| An entry is the match only if it moves every typed account, net | `src/autobook/pipeline/disposition.py:395` | `T:456`, `T:479` |
| No warning hides another, and `a` still approves | `src/autobook/pipeline/disposition.py:890`, `:1251` | `T:1602`, `T:1787` |
| A line is told when an earlier line has the entry | `src/autobook/pipeline/disposition.py:890` | `T:2172` |
| `proposed` survives later decisions; an edit typed back stays over | `src/autobook/pipeline/decide.py:423`, `:439` | `T:822` onwards |
| A corrected row names no rule and is never pre-marked | `src/autobook/pipeline/review_file.py:780`, `src/autobook/staging.py:607` | `T:306` |

- **Red to green:** all 235 cases of the new test file fail without the source
  change and pass with it.
- **Full gate:** `nox -s gate` passes (4,396 tests; 15 live Paperless tests
  deselected).
- All test data is synthetic. Decisions no review can show before #299 (a
  confirmed match, a rebind) are recorded through `decide.record`.

Fixes #317
