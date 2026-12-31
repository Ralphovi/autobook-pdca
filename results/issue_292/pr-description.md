## Summary

**User impact:** As the review-file specification is written, if you edit or
delete a ledger entry that a bank line was matched to, a review file can still
approve that line against a different entry, or as a new booking. You are never
made to look at it afresh, so the ledger could end up with the wrong match or
the same payment twice.

This PR changes the specification so that such a file is refused until the old
match has been given up and the line reviewed again. No code changes.

Reported in [#292](https://github.com/Ralphovi/autobook/issues/292).

## Motivation

Proposal 0005 and `AGENTS.md` both say that a changed matched entry is searched
again, never silently swapped for another. The review-file specification
accepted the swap. It should be right before `decide` implements it (#299) and
before the text is frozen (#197).

## What to look at

All changes are in `docs/design/specs/review-file/v1.md`. Start with the new
rule **G4** in R4, then cases C222 and C122 (their outcomes change) and the new
cases C227 to C229.

To try it on paper: a line is approved against entry Q, you edit Q, then you
save a new review picking the edited entry. Before, that was accepted. Now the
file is refused, you give up the old match, and you choose again from a fresh
review.

Choices worth a maintainer's eye (open question 56 records them):

- `decide` itself may reset the line. After giving up a match you had chosen
  with `?`, by leaving the row out or by typing over the account, a new review
  is enough; the separate new search (`propose`) that 0005 names is not
  required.
- Creating a new entry over a lost match is now refused. It was accepted
  before for a match you had chosen.
- After you give the match up, the old review is refused as a whole, including
  its other rows, for as long as it lists that row. Running the same
  `apply --from` again is affected too.
- Rejecting such a line cannot be undone by saving the old review again.
- Where the match was only proposed, skipping the line leads to a review that
  may offer nothing but creating a new entry, possibly beside your edited one.

Known gaps, not fixed here:

- Matching a line, then rejecting it, then skipping it leaves the chosen match
  recorded on the skipped row. If that entry is edited afterwards and the line
  comes back, every approval is refused until it is skipped again and searched
  again. G4 and question 56 do not mention this route. Skip on a rejected row
  should clear the match, before #299 and #197.
- One state that no decision in the table produces (a pending row with a lost
  chosen match, where neither skip nor create is offered) has no way out
  through a file. Question 56 says so.

## Root cause (the problem)

The decide table chose an outcome from the row's status and marks without
asking whether the recorded match still resolves. A match on another entry, or
a create, therefore replaced or cleared a lost match and recorded an approval.

## Fix (the change)

- G4 is checked by `decide` under the writer lock and overrides the table, as
  G1 does. An outcome that would record an approval over a lost match exits 5.
- Outcomes that book nothing stay accepted. Where they clear the match or
  release its claim, and always for skip and reject, the row gets a new
  revision in the same transaction.
- A held match and a match that still resolves behave as before.
- The table cells, the passages that repeated the old rule, the case lists and
  open questions 12 and 56 are brought in line.

## Verification

All paths are `docs/design/specs/review-file/v1.md` unless named.

- **Claim:** while a match is lost, no file approves the row.
  **Checked:** G4 at `:1038-1114` and the table cells at `:826-838`, against
  `docs/design/proposals/draft/0005-beancount-ledger.md:1516-1531`. C122
  (`:2568`) and C222 (`:2620`) now exit 5 where they accepted the replacement.
- **Claim:** a review written before the match was given up cannot approve the
  row afterwards. **Checked:** C227 (`:2625`) and C228 (`:2626`), including a
  repeated `apply --from`. The route under *Known gaps* starts while the entry
  still resolves and ends with approvals refused, not accepted.
- **Claim:** a proposed match is protected too, including a create that G3
  would allow. **Checked:** C229 (`:2627`).
- **Test:** none. The change is specification text, and the behaviour can only
  be tested once #299 builds G4. The old accepting sentences in C122 and C222
  are gone and C227 to C229 are new.
- `nox -s gate` passes (4179 tests, 15 deselected), with no spelling errors
  and no broken relative links.

Fixes #292
