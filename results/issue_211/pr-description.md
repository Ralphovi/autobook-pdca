## Summary

**User impact:** When a run is interrupted and a transaction is left unverified,
the review file rules do not say how you approve your earlier match again, and in
some cases you cannot. They also let you mark the very entry you chose, or the
one Autobook wrote, as "unrelated" to that transaction.

This PR specifies that a review never fills in that approval for you: you type it
yourself. It also refuses a file that marks the transaction's own entry as
unrelated. It changes the draft specification only, not the program.

Reported in [#211](https://github.com/Ralphovi/autobook/issues/211).

## Motivation

After an interrupted run, an unverified transaction may need a fresh approval
before it can be settled. That approval should be a deliberate act, never
something a file saved unchanged carries along. Anyone implementing the review
file needs one stated behaviour for these transactions.

The issue title asks for a pre-filled approval. That was dropped on purpose: an
unverified transaction loses nothing when the mark is absent, while a pre-filled
one could renew an approval that should no longer hold.

## What to look at

One file changes: `docs/design/specs/review-file/v1.md`. A good first pass is the
worked example E4, using its new `5e6f70` transaction:

1. The first review shows `?` and `-` everywhere. Typing `m` on the line of the
   chosen entry approves it again.
2. A later review again shows no `m`. Saving it unchanged keeps the approval.
3. Typing `m` on the other candidate is refused.

Two trade-offs are worth a reviewer's opinion:

- The file does not show which line holds the earlier match. A wrong choice is
  refused, but you have to remember the right one.
- While that line is known, an earlier "unrelated" mark on another entry is
  neither shown nor removable until the transaction is rejected or resolved.

## Root cause

An `m` under the offer `no_chosen_match` is legal only on the line `held_match`
names with `chosen` (R1), and no rule named such a line for an `unverified` row.
R5 also allowed `u` on the row's own entry, with no check against it.

## Fix

- **R4, rendering and record:** an `unverified` row gets `?` and no `m`.
  `held_match` names a `chosen` match's line when exactly one line shows that
  entry alone; it is `null` when the line is shared, or when no line or several
  show it.
- **G2:** accepts the typed `m` on a row that is `approved` or `unverified`.
- **L4, new live check:** refuses `u` on the row's own entry. If that entry can no
  longer be located, it refuses `u` on every line the judgement does not already
  cover.
- **R5:** says where `review-file` writes `-` under such a row, and when that
  `-` leaves an earlier judgement in place.
- R1, R2, R3 and *Conventions* are aligned. E4, cases C187 to C199 and C210 to
  C212, and open questions 33 and 51 to 55 are added.
- No outcome in the decision table changes; only its *Cases* column gains IDs.

Choices to confirm, where proposal 0005 says nothing: L4 also covers an edited
hand-written match, and it leaves `search` matches alone (questions 52 and 53).

Known gaps, to close before the specification is made stable:

- R5 and L4 do not say whether a `-` on the own-entry line ends a judgement once
  that entry is lost. A file saved unchanged should not end it, and a case is
  needed.
- L4 can still accept `u` on the own entry after it is edited, or after its
  `autobook-id` or an edit is restored.

The code does not follow these rules yet:
`src/autobook/pipeline/review_file.py:374` treats `unverified` rows like
`approved` ones.

## Verification

All lines are in `docs/design/specs/review-file/v1.md` unless noted.

- **Claim:** a review never writes `m` on an `unverified` row.
  **Checked:** rule at `:1066`; cases C187 and C188 (`:2471-2472`).
- **Claim:** the typed `m` is a legal reapproval, and nothing reaches the ledger.
  **Checked:** G2 at `:965`; C189, C197 and C210 (`:2473`, `:2481`, `:2489`).
- **Claim:** `u` on the row's own entry is refused.
  **Checked:** L4 at `:856`; C193 to C196 (`:2477-2480`).
- **Claim:** no decision-table outcome changes.
  **Checked:** table inputs and outcomes compared before and after; only *Cases*
  differs.
- **Test:** none applies, since this changes specification text only. `nox -s
  gate` passes, including the docs build and spelling. These checks do not test
  whether the rules are right; that is what review is for.

Fixes #211
