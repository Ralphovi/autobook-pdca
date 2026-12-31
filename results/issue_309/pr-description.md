## Summary
**User impact:** You can tell Autobook that a ledger entry has nothing to do
with a bank line. Under the review-file rules as written, saving a review
without changing anything could silently take that back, if the line's own
entry had been deleted or edited in the meantime. When the entry came back, the
judgement was gone.

This PR changes the specification so that the untouched mark on the own entry's
line ends nothing, whether or not the entry can still be found. It changes no
code: Autobook does not record these judgements from a review file yet.

Reported in [#309](https://github.com/Ralphovi/autobook/issues/309).

**Merge after #339** (issue #303). One of the new examples relies on the way
that PR leaves to reject a bank line.

## Motivation
The specification already promises that this mark ends no judgement. The
promise should not depend on what happens to the ledger between writing a review
and saving it, because the user has no way to see that saving an untouched file
would withdraw something.

## What to look at
One file, the review-file specification: the paragraphs under *Under an
`unverified` row* in rule R5, and two new examples, C213 and C214.

To follow the problem: take example C212, delete the entry and its copy, and
save the last review as written.

Please check this choice in particular: a `u` mark that you clear yourself on
the own entry's line now also withdraws nothing, even after the entry is lost.
The stored review does not record marks, so this file cannot be told apart from
an untouched one. You can withdraw the judgement once the bank line is no longer
unverified.

## Root cause
R5 promised that such a `-` ends no coverage, but identified these lines by
looking up the row's own entry as L4 does, which needs the entry in the loaded
ledger. When the lookup failed, the ordinary replacement rule applied to the
line and ended the coverage.

## Fix
- R5 now compares the own entry's identity held in staging with the entries
  recorded in the review that the file names. No ledger lookup is involved.
- R5 states what follows for a cleared `u`, and limits its existing remark
  about a cleared `u` to lines that do not hold the own entry.
- C213 covers the loss of the entry (deleted, edited, or its `autobook-id`
  removed). C214 covers the same loss in a file that also records a `u`.
- The case lists name the new cases. L4 is unchanged.

A review file cannot reject a bank line, so C213 reaches its rejected row
through `autobook resolve --reject`, which is specified but not built yet.

## Verification
All paths are in `docs/design/specs/review-file/v1.md`.

- **Claim:** an untouched `-` on the own entry's line ends no coverage after the
  entry is lost.
  **Checked:** lines 1494-1503 (the rule), against the ordinary replacement
  rule at 1458-1462; example C213 at line 2841.
- **Claim:** no other line gains protection.
  **Checked:** lines 1505-1517; C214 (line 2842), where clearing the `u` on
  another entry still ends its coverage, as C195 does.
- **Claim:** when `u` is refused does not change.
  **Checked:** L4 (lines 894-924) is word for word unchanged.
- **Claim:** no outcome in the decision table changes.
  **Checked:** the table rows keep their conditions and outcomes; line 857 only
  gains the two case IDs.
- **Test:** none, as this is specification text only. The rule was traced by
  hand through the examples. `nox -s gate` passes.

Known limits: no example covers the rule for an entry that the row itself
creates. The rule also applies only while the row is unverified.

Fixes #309
