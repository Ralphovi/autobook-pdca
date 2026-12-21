## Summary
**User impact:** when Autobook matches a bank statement line against entries already in your ledger, it has no way to tell that an entry is really part of a securities trade, so it could not stop a plain cash line from being matched to it. Nothing changes on screen yet, because the matching step that will use this is not built.

This change makes the ledger reader mark such entries, and lets it list everything that moved a settlement account within a date range.

Reported in [#240](https://github.com/Ralphovi/autobook/issues/240).

**Depends on #244** (commit 4975366c17ff783b1522c11dd0a8fe978ab7e9c4), which adds the `existing` contract this extends. Please merge that first.

## Motivation
Someone who already keeps trades in their ledger, by hand or from another tool, needs statement matching to leave those entries alone. Checking for conflicts also needs the full picture of a settlement account, not only the entries whose amount matches a line.

## What to look at
The main question is which entries count as trade-related. An entry does if any of these holds:

- it moves money on a clearing account;
- it moves three or more amounts, one of them on a settlement account;
- something in it is held at cost;
- it involves a commodity your ledger declares as a security;
- it has a price involving a currency the request does not list as known.

Three choices are worth checking:

- **Zero amounts are ignored by every rule.** A `0.00` memo line records no movement. The design text (proposal 0005 §18.1) speaks of postings of any kind, so this is a deliberately narrower reading.
- **A settlement window's account is not required to be in the list of settlement accounts.** If a caller leaves it out, the three-amounts rule does not fire for that account. Requiring it would be a reasonable follow-up.
- **This is a breaking contract change.** Version 1 is refused, and the four new request inputs have no default.

To try it, run `pytest tests/ledger/test_existing_evidence.py`. It builds small invented ledgers and reads them through the public reader.

## Root cause
This is new behaviour rather than a regression. The `existing` contract carried no trade classification and no amount-independent view of settlement accounts, and the pipeline may not import `beancount`, so only the reader can supply them.

## Fix
- `existing` moves to version 2: every candidate gets a `trade_evidence` boolean, and there is a new `settlement` section with one result per requested window.
- The request gains `clearing_accounts`, `settlement_accounts`, `known_currencies` and `settlement_windows`.
- The reader computes both from the same load. Securities are detected by the existing `_securities`.
- Settlement entries have the same shape as candidates and follow the same claim-key rule.
- If a plugin adds a posting with an unbooked cost to an entry that moves an account in a settlement window, the request is now refused rather than answered without that entry.
- The architecture page and threat model describe the new section, and the existing tests pass the new inputs.

## Verification
Line numbers are for this change applied on top of #244.

| Claim | Where to check | Test in `tests/ledger/test_existing_evidence.py` |
|---|---|---|
| Each of the five rules flags on its own | `src/autobook/book/reader.py:874-913` | lines 114-197 |
| Plain cash entries and zero postings are not flagged | `src/autobook/book/reader.py:892-913` | lines 204-257 |
| A window lists every movement, including ones that net to zero, and skips padding entries | `src/autobook/book/reader.py:932-943` | line 263 |
| Version 2 round-trips; version 1, non-boolean flags and wrong shapes are refused | `src/autobook/contracts.py:110,498,547,1131` | lines 355-493 |
| Securities come from the ledger's own declarations (`isin:`, `ofx-secid:`, `security: TRUE`) | `src/autobook/book/reader.py:240,673` | line 509 |

- With `reader.py` and `contracts.py` reverted, all 148 tests in `test_existing.py` and `test_existing_evidence.py` fail; with the change, all pass. Those failures come from the missing new fields, so the rules were also broken one at a time to confirm that a test catches each.
- `nox -s gate` passes (2540 tests, 15 deselected).

Fixes #240
