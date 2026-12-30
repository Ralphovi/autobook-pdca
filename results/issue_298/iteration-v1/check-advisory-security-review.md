**Attacker-reachable inputs touched:** line amount, date and currency (from the OFX file) and the ledger's `autobook-id`s and entries (its other writers), reaching `screen_creates`; proposed destinations (rules or model), reaching it as `TransferRow.postings`. No memo, name, IBAN, document or credential is read. Nothing calls the new functions yet, so no booking can change today; I judged them as the guard they will be against a transfer booked twice (High on the threat model's scale).

## Findings

- NEEDS-HUMAN [impl] — **Threat model left stale (documentation; no severity on the scale, no exploit).** `.oss-scanner/threat_model.md:399` still lists the amount-independent screen as "Designed only" and says that until then "a transfer whose first side was booked with another amount is not caught". Lines 88 and 366 also name only the search and the pairing as built. The file's own introduction requires each change that lands code to update it, and gate T2 flags the same omission. What goes wrong: a later reviewer treats a defect in the screen as a gap in unbuilt design. Fix: move the screen to "Built" and state its limits: nothing calls it yet (#232); an edit that moves the entry out of the window, or a removed `autobook-id`, releases the hold (#302, #38); the entry of an account's own line is not a finding there, by design; the run at apply and the projection of the batch's other rows are still not built (#38). Shown by: `patch.diff` touches `src/autobook/pipeline/correlator.py` and `src/autobook/staging.py`, but not this file.

No security defect found in the code.

## What I checked

- **Hiding a possible first side** (`src/autobook/pipeline/correlator.py:602`). An entry is left out only if its origin is the searched account itself, or an `applied` claim matches on account, currency, ID and current fingerprint with an ID count of 1. Pending, approved, wrong-currency, wrong-account, edited, NULL-hash and copied cases all stay visible, and each has a test (`tests/test_transfer_screen.py:505`).
- **Unknown or forged `autobook-id`.** An ID that staging does not hold is a finding, so it fails closed (`src/autobook/pipeline/correlator.py:614`, tested at `tests/test_transfer_screen.py:385`). The origin check runs before the count check, so a copy of an entry created from the searched account's own line is not reported there. That follows the brief's origin rule, and needs a user to hand-edit a copied entry into a transfer; not raised.
- **Hard hold.** An `unverified` claim, by ID or hash, or as the creating row, wins over a validated claim and is marked (`src/autobook/pipeline/correlator.py:616`, tested at `tests/test_transfer_screen.py:553`). Its release by an edit or a removed ID is already deferred to #302 and #38, so not raised.
- **Missing evidence.** A window the contract does not answer raises an error, never an empty result (`src/autobook/pipeline/correlator.py:568`). Account, currency, sign and dates must all be equal (tested at `tests/test_transfer_screen.py:624`).
- **Hostile amounts and dates.** Cents stay integers, with no float. Dates at either end of the calendar are cut by the existing `_window`. Zero net movements ask for no window.
- **Disclosure.** Queue reasons and the new error are fixed text. The findings hold an ID, a fingerprint, a count and the hold mark.
- **Writes and SQL.** The new staging read is a constant `SELECT` with no interpolated input (`src/autobook/staging.py:868`). The screen writes nothing, and the pairing's reservations stay as they were.
- **Resource use.** Windows are deduplicated before the reader is asked, and claim lookups use sets, so the cost added here grows with the rows and occurrences.
- **Test coverage.** The tests cover the adverse cases, not only the friendly path, and use synthetic data.

I did not run the tests myself: `beancount` is not installed in this sandbox. I relied on the frozen logs, where C4-verify is red without the fix (48 of 48 failed) and green with it, and C4-ci passes (3519 passed).

<!-- pdca:leaf-complete -->
