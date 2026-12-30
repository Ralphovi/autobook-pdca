## Summary

**User impact:** If Autobook is interrupted while it writes to or undoes
something in your ledger, there is no complete rule yet for what happens next.
Built on a guess, it could lose an edit you saved in the meantime, show a payment
as booked when the ledger does not hold it, or release one so that it gets booked
twice.

This PR writes those rules down: what Autobook does by itself on the next run,
and what the `autobook resolve` command does when it needs your decision. It is
documentation only, so nothing changes in how Autobook behaves today.

Reported in [#322](https://github.com/Ralphovi/autobook/issues/322).

## Motivation

The ledger writer and undo are still to be built. Both need these answers first,
or each would have to invent its own rules for the cases where a mistake leaves
a wrong ledger without any error. This completes the recovery specification
started in #321, so it should be merged after that change.

## What to look at

One file: `docs/design/specs/recovery/v1.md`. Please look hardest at three
decisions that go further than proposal 0005, or interpret it:

1. Before `resolve` records a result, it makes sure that every ledger file the
   result depends on is safely on disk, not only the file Autobook writes. If it
   cannot, it records nothing.
2. `resolve` names every copy of the ledger it keeps and says which may hold a
   save that your ledger does not have.
3. After an interrupted undo, a row that was only matched to an existing entry is
   released only if the removal of at least one entry Autobook created is
   confirmed. If the matched entry was edited or lost, the row keeps its hold.

To check the behavior, follow a crash through the recovery tables, then read the
matching examples under *Conformance*.

**Known open points**, to settle before the writer or undo is built on this:

- `resolve --dry-run` without a terminal can print payees and narrations to
  standard output, which a script may log.
- Where a directory above the ledger can be neither opened nor synced by another
  route, `resolve` refuses on every run.
- The report on kept copies can say that the ledger may lack something when it
  does not, for example after an undo where the copy is identical to the file.
- The example for wrapping long text does not force the long text to be printed.
- The older rule that an undo returns all rows of its batch does not yet point to
  the two exceptions added here.

## Root cause

The sections for automatic recovery (R7) and `autobook resolve` (R8) were
placeholders. Proposal 0005 §10.4 to §10.6 gives the basic rules and hands
several points to this specification.

## Fix

- R7: one row for a committed operation and one for each combination of owned
  file, pre-image and journal state, with branches for metadata, check results
  and apply or undo. R7.1 defines the checks, the restore and the commit.
- R8: `--keep-current` for an apply, an undo and a later run, `--reject`,
  `--dry-run`, exit codes and crash points.
- Conformance examples and open questions for both.
- In R1 to R6, references to the former placeholders now point to R7 and R8; no
  rule there changes.

## Verification

All line numbers are in `docs/design/specs/recovery/v1.md`.

- **Claim:** every combination of on-disk state has a defined outcome.
  **Checked:** `:893-999`, the committed row and all 24 combinations.
- **Claim:** checks, restore and commit are defined for apply and undo.
  **Checked:** `:1001-1083`.
- **Claim:** `resolve` never writes a ledger file, and each form has an exit code
  and crash behavior. **Checked:** `:1084-1131` and `:1432-1481`.
- **Claim:** the three decisions above are stated as such.
  **Checked:** `:36-42` and `:1903`, `:1971`, `:2009`.
- **Claim:** recovery messages, and `resolve` on standard error, carry no payee,
  narration, memo, account or amount. **Checked:** `:838-863`.
- **Claim:** requirements are mapped to conformance examples.
  **Checked:** `:1571-1583`.
- **Test:** no executable test applies, since the change is prose and there is no
  implementation yet. The examples are requirements for that code. `nox -s gate`
  passes (3520 tests, no broken links); of it, only the spelling and docs
  sessions read this file.

Fixes #322
