## Summary
**User impact:** When you import several statement files at once and one of them
is rejected, Autobook could fail to warn you that its closing balance disagrees
with one of the others, so booking for that account was not put on hold. It
could also hold the account over the wrong balance. Importing the same files one
after another gave a different result. Separately, a damaged file containing
several statements did not stop an account without statement periods from
starting its balance history in the same import.

This change checks rejected files against everything the import ends up
accepting, and treats a damaged multi-statement file as belonging to no known
account.

Reported in [#172](https://github.com/Ralphovi/autobook/issues/172).

## Motivation
A hold is how Autobook stops booking an account until a person has looked at
conflicting bank data. Whether that happens should depend on the data, not on
how the files were grouped into imports or the order they were judged in.

## What to look at
- The new final pass over rejected files (`_scan_rejected` in
  `src/autobook/pipeline/admission.py`).
- To reproduce: with one statement already imported, import a second, rejected
  statement (for example one with a line dated before its period) together with
  the statement it conflicts with. Before this change no hold was recorded;
  importing the two one after the other recorded one.

Behaviour changes worth a decision:
- Which files are accepted does not change, but which holds are recorded can.
- A rejected file keeps its original rejection reason, even where importing it
  later would give a different one. A "does not reconcile" message may then name
  no statement.
- A damaged multi-statement file now blocks the first import of an account
  without statement periods, where before it did not.

This was verified on top of the #171 change
(32f442a42ec67d07f366422c2300f5138467ad7b, PR #265), which touches the same
parser and threat model. Merge that one first.

## Root cause
A rejected file was compared, at the moment it was judged, only with what had
been admitted so far. Two of those comparisons pick the *nearest* admitted
balance, so a later admission in the same call can change the answer, not just
add to it. Also, a multi-statement file was refused for holding several
statements before anything asked whether it was well formed, and a `CURRENCY`
naming no currency was only noticed in the first statement.

## Fix
- After the retry and the all-or-none step, every finally rejected file gets the
  same-date and covered-days scans, and is judged again (reading only) for the
  pair-rule holds.
- The covered-days scan and the pair-rule holds are no longer written while
  judging, so no stale hold is left behind. The same-date scan still runs there,
  because it decides the "conflicting balance" rejection.
- `Refused` carries a `malformed` flag; such a file is attributed to no source.
  The refusal text is unchanged.
- The parser checks `CURRENCY` for a currency code in every statement.
- Proposal 0005 (draft) and the threat model now describe the nearest-balance
  comparison and the above.

## Verification
- **Claim:** a rejected file's holds are the same whether its companions arrive
  in the same call or an earlier one.
  **Checked:** `src/autobook/pipeline/admission.py:227` and `:337-383`;
  `tests/test_balance_chain.py:441` compares both groupings for a later
  admission, a nearer balance, a retry and a same-day balance.
- **Claim:** a reconciliation rejection names only statements it is held
  against.
  **Checked:** `admission.py:1266` hands the failing pairs to the final pass;
  `tests/test_balance_chain.py:496`.
- **Claim:** a multi-statement file with a malformed statement, first or later,
  is attributed to no source; a well-formed one still is.
  **Checked:** `admission.py:396-400`,
  `src/autobook/pipeline/statement_source.py:975`, `:1212`, `:1648`;
  `tests/test_balance_chain.py:805` and `:825`.
- **Claim:** a currency a statement only observes covers no day and adds nothing
  to the sum.
  **Checked:** `tests/test_balance_chain.py:602` (existing behaviour, now
  covered).
- **Claim:** 0005 matches the code's comparison.
  **Checked:** `docs/design/proposals/draft/0005-beancount-ledger.md` section 5
  against `_View.contradicting` (`admission.py:710`).
- **Test:** `tests/test_balance_chain.py`: with the production changes reverted,
  9 of 74 tests fail; with them, all pass. The full gate (format, lint, types,
  tests, spelling, docs) passes.
- **Not directly tested:** that a file accepted and then withdrawn by the
  all-or-none step raises no hold for another rejected file.

Fixes #172
