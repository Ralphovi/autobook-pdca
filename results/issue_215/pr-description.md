## Summary
**User impact:** Anyone building or reviewing Autobook's review step from its
specification is told to handle situations that can no longer happen, such as a
match that has lost its entry and must be re-attached. Following it would give
users extra choices and blocked accounts that the current design has dropped.

This PR brings the review-file specification in line with proposal 0005: when
you edit a matched entry in your ledger, the transaction is simply searched
again. It changes one document and no code.

Reported in [#215](https://github.com/Ralphovi/autobook/issues/215). This PR
only refers to the issue and does not close it: the second item raised there
(letting you edit the parts of a split in the review file) is not covered.

## Motivation
Proposal 0005 now treats the ledger as the leading record. The specification
has to follow before more rules are written on top of it (#211 is waiting on
this), or those rules would be expressed in terms of states that do not exist.

## What to look at
The change is mostly removal: one document, 515 lines added and 767 removed.
The parts that need judgement rather than a mechanical check are:

- what happens when a review is saved again after the matched entry was edited;
- what happens when you copied an entry Autobook created and changed the copy;
- which conformance cases were withdrawn, and which were reworded.

To see the difference in behaviour, follow cases C221 to C226 in
`docs/design/specs/review-file/v1.md`.

## Root cause
The specification was written against an earlier proposal 0005 that kept claims
on entries after they changed, with rebinding and repair to recover them. The
proposal dropped those states (§8.2, *A matched entry that changes*), and the
specification had not yet followed.

## Fix
- Removes the `orphan` offer, `(orphaned match)`, `orphaned_claim`, `rebound`,
  the rebind and repair decisions, the two live checks and the pause that
  served them, and five open questions plus two items under *Left open*.
- Keeps the decide table's columns. Every combination with a removed value is
  now `unreachable`, and the table shrinks from 76 rows to 32.
- Withdraws 49 conformance cases, rewords others, and adds C220 to C226.
  Withdrawn IDs are listed under *Conformance* and are not reused.
- States what re-review does when more than one line shows the recorded match:
  nothing is pre-marked, and saving unchanged withdraws the match.
- No longer requires rejecting a lone row whose matched entry disappeared. That
  is left to the recovery specification.

**Behaviour that differs for the same saved file.** A file about an edited
match used to land on rules that are now gone, and lands on the ordinary ones
instead. For example, an older file with `a` on an `approved` chosen match was
refused and is now recorded (C122). An `applied` row whose entry was edited is
no longer repaired: a changed decision exits 5 until `apply` has returned the
row to `pending` (C152).

**Known open points**
- A `search` match whose entry gained a second currency becomes an FX offer,
  and `a` then refuses the whole file although 0005 allows it. Recorded under
  *Left open*; not decided here.
- G1 still has a lost entry hold at least the `unverified` rows of the accounts
  it posted to (second half of C220). The recovery specification may need to
  revisit that.
- R3 says `fx_offered` affects only `fx_confirmation`, while R1 and R4 also use
  it to withhold a `search` proposal. That wording still needs aligning.
- The code under `src/autobook/` still implements the removed states, and
  architecture chapter 5 still quotes `(orphaned match)`.

## Verification
All `v1.md` lines are `docs/design/specs/review-file/v1.md` with this change.

- **Claim:** the specification uses no state that proposal 0005 lacks.
  - **Checked:** a search for `orphan|rebound|rebind|repair|paus` matches 329
    lines before and 3 after. Those 3 (`v1.md:753-755`) say why the values stay
    in the table. `0005-beancount-ledger.md:1496` is the rule followed.
- **Claim:** every removed combination is unreachable.
  - **Checked:** `v1.md:782` onwards. All 3360 combinations have exactly one
    outcome, and the 2856 that use a removed value are `unreachable`.
- **Claim:** no reachable combination changes its kind of outcome.
  - **Checked:** of the 504 reachable combinations, 103 have reworded outcome
    text of the same kind; the other 401 keep their text.
- **Claim:** links into proposal 0005 still resolve.
  - **Checked:** all 14 link fragments resolve.
- **Claim:** the changed-copy rule matches what the renderer already does.
  - **Checked:** `v1.md:962-1006` and C226 (`v1.md:1769`). A temporary test,
    not included here, confirmed that no `m` is written when two lines show the
    entry. The ledger check that would refuse the file is not built yet.
- **Test:** none added, as this changes only a specification. `nox -s gate`
  passed (3192 tests). The table and search checks above were run with scripts
  that are not part of this repository.

Refs #215
