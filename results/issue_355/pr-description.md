## Summary

**User impact:** If your books lack a payment made before the first bank statement you import, or hold one twice, Autobook accepts the statement anyway and proposes its lines on top of books that disagree with the bank. Every later balance is then off by that amount, and you find out only after the lines have been booked.

`autobook propose` now compares the balance a first statement opens with against your ledger, and rejects the whole statement if they differ, so you can correct the ledger and hand the file over again.

Reported in [#355](https://github.com/Ralphovi/autobook/issues/355).

## Motivation

Admission is the last point where a wrong starting balance can still be fixed before anything is built on it. Proposal 0005 §5, *Opening against the ledger*, already requires the comparison; it was not built yet.

## What to look at

- **Try it:** start with an empty ledger account and hand `autobook propose` a statement that opens at 1,000.00. It exits 7, stages nothing, and prints both balances and the difference. Book the opening balance and run it again: the statement is admitted.
- **New refusals:** a user whose opening balance is not booked is now refused.
- **Departure from the wording of the issue and of 0005:** they put the amounts in the rejection reason. The recorded reason is fixed text ("opening balance does not match the ledger"), also in `--json`. The account, day and balances are on standard error only. This is also an exception to the rule that standard error never names an account or amount; whoever keeps that output keeps the balances. The threat model, chapter 5 and 0005 are updated to say so.
- **Contract change:** the `existing` contract goes from version 4 to 5, and version 4 is no longer accepted.
- **Main file:** `src/autobook/pipeline/admission.py`, functions `_opening` and `_booked_later`.

## Root cause

A first statement has no predecessor to chain from, so admission recorded its balance check as not possible and let it through. Nothing compared the balance it opens with against the ledger.

## Fix

- **Which statement is judged:** one with a dated closing balance, where no admitted statement of the source already states a usable balance in that currency, the account has no valid bookmark, and every day through the balance's date is covered. A first statement without a balance is therefore judged when a later one completes the run.
- **Comparison:** the closing balance less all lines of the run, against the ledger's balance at the end of the day before the run starts, in exact cents, for that account and currency only. A ledger balance that is not whole cents rejects the statement with its own reason.
- **One adjustment:** an entry dated before the period that is the only match for a later bank line is taken out of the ledger's balance. Decisions saved in review are respected: a line booked as its own entry takes nothing out, and neither does a pending edit that passes the entry over.
- **Supporting changes:** the `existing` contract carries balance queries and results; skipped rows return to pending before admission; the design documents and threat model are updated.

Known limits:

- An equal payment recurring across the start of the period can refuse a correct statement: if only the earlier one is in the ledger, it is taken for the later one. The message then says the bank booked it later, which is a guess. Booking the later payment gets the statement admitted.
- A line that fits two earlier entries adjusts nothing, even if you chose one of them in review.
- Once a later month with a balance is admitted, an older statement is no longer compared, including one that was refused before.
- A payment the bank booked before the period but you dated inside it is not adjusted for.

## Verification

- **Claim:** a mismatching first statement is rejected and stages nothing.
  **Checked:** `src/autobook/pipeline/admission.py:464-466` (runs after every other rule, before anything is staged) and `:1382-1451`.
  **Test:** `tests/test_opening_balance.py:176`; `:195` covers the matching ledger.
- **Claim:** payments entered before the period and decisions saved in review are counted correctly.
  **Checked:** `src/autobook/pipeline/admission.py:1454-1518`, `src/autobook/pipeline/disposition.py:370`.
  **Test:** `tests/test_opening_balance.py:411`, `:889`, `:918`, `:945`.
- **Claim:** a later closing balance is judged over the whole run, and a corrected ledger lets the rejected file in.
  **Test:** `tests/test_opening_balance.py:568`, `:1063`, `:1081`.
- **Claim:** a balance that cannot be given in cents fails closed.
  **Checked:** `src/autobook/book/reader.py` (same exact summing as bookmarks).
  **Test:** `tests/test_opening_balance.py:1107`.
- **Red, then green:** `tests/test_opening_balance.py` has 79 cases. With the source changes reverted, 67 fail; with them, all pass.
- **Gate:** `nox -s gate` passes.
- **Existing tests:** ledgers gained the opening entries their statements imply; no statement lost its balance.

Fixes #355
