# Security review (advisory): correlator-pair-staged-transfers

Attacker-reachable inputs this diff touches: **statement post dates, amounts and currencies** (driver, converter, bank), and **proposed postings**, which counterparty memo text can steer through the classifier. They reach `correlate_transfers` only through staged rows its caller supplies. No command calls it yet (#232), so nothing below is live today.

## Findings

- NEEDS-HUMAN [human] — **Low (nearest label; the scale does not name a crash), `src/autobook/pipeline/correlator.py:344-345`.** One line dated within five days of the end of the calendar makes the whole pairing pass raise.
  - **Input:** the post date of a statement line, controlled by the driver or converter. `9999-12-31` is a common "no date" placeholder.
  - **What goes wrong:** `row.post_date + _WINDOW` raises `OverflowError: date value out of range` for a row that posts into another of the user's accounts. It fails closed: the transaction rolls back and nothing is booked. But the row stays `pending`, so once #232 calls the pass, every later run fails on it, for all accounts.
  - **Shown by:** `TransferRow("a", "Assets:A", date(9999, 12, 30), -100, "EUR", "pending", ((("Assets", "B"), 100),))` raises. A synthetic statement for 9999-12-01 to 9999-12-31 with a line on 9999-12-30 is admitted by `autobook propose` (exit 0) and staged `pending`. The low end (`0001-01-03`) also raises when called directly, but the statement I tried was rejected because the ledger account was not open.
  - **Why a human:** the search that runs first has the same overflow already (`correlator.py:216`, not touched here), so clamping only the new site does not unblock a run. Decide whether admission should bound dates or both sites should clamp, and whether that belongs here, in #232 or in its own issue.

## Note for #232 (not a defect in this diff)

- `create` from this pass is not leave to book. With A −105.00 proposed as +105.00 to B, and B +98.00 proposed to income, the two are not reciprocal and the amounts differ, so both come back `create`. This follows the brief and proposal 0005 §7, which leave the case to the amount-independent screen (#298) and apply's checks (#38). `.oss-scanner/threat_model.md:398-400` states the gap only for a first side already *booked* with another amount; two staged sides have it too. Booking both would be **High**, so #232 should not pre-mark on this result alone before #298 lands.

## Checked, no finding

- **A transfer booked from both statements (High).** 30,000 random row sets (2 to 6 rows, fees, two currencies, unmapped, ineligible, matched and approved rows) ran against an in-memory stand-in for the store. No reciprocal pair had both sides kept, no kept side failed to represent both movements, no reserved line was kept, and no result changed with the input order. The same check reported 665 violations on a scratch copy with the side choice removed, so it can fail.
- **Rows that must not be decided.** Ineligible, unmapped and `match_existing` rows never came back `create` and never held a reservation.
- **Memo-steered postings.** A wrong proposal into another of the user's accounts can only queue extra rows, through a reservation or an ambiguous group. It cannot release a line that a kept row reserves.
- **Reservations.** `Store.replace_reservations` (`src/autobook/staging.py:1154`) uses bound parameters and runs in the caller's transaction, and a test covers rollback. It writes `transfers_pending` only.
- **Money and privacy.** Amounts stay integer cents, with no float. Queue reasons and the `ValueError` are fixed text, with no memo, account or amount.
- **Resource use.** Matching is quadratic in the unapplied rows of an account and currency: 8,000 fully reciprocal rows took about 3 s. That needs thousands of unapplied transfer rows, so I do not raise it.
- **Tests.** `tests/test_correlator.py` covers the hostile shapes (rings, chains, ambiguous groups, ineligible sides, currency mismatch), not only the friendly path. The date limit above is the one gap I found.
- **Not run:** the target's full test suite. I relied on the frozen `C4-verify` log (45 of 147 red without the fix, green with it).

<!-- pdca:leaf-complete -->
