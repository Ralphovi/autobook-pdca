**Attacker-reachable inputs this diff touches:** statement-line date, amount and currency (from the OFX file: bank, converter, or anyone who pays the user), and the proposed destination postings (steered indirectly by counterparty memo text through classification). Both reach `correlate_transfers` (`src/autobook/pipeline/correlator.py:290`) and, from there, `transfers_pending`. No memo, name, IBAN, document or credential enters the new code. No command calls the pass yet, and it writes nothing to a ledger.

## Findings

**No finding on the threat model's severity scale, and nothing needs human adjudication from this lens.** One observation, outside the scale and not worth a rebuild on its own:

- **Observation (unrated: the scale has no resource-exhaustion entry)**: `src/autobook/pipeline/correlator.py:403-414` and `:436-444`. Input: many lines within one ±5-day window in two of the user's accounts, each proposed into the other account. The bank or converter controls the lines; a payer controls only incoming ones. `partners` keeps every possible counterpart of every row, although only "none, one or more than one" is used. `_expected` also builds one ID set per row. Time and memory therefore grow with the square of the group.
  - **Reproducer:** n rows A −1.00 → B and n rows B +1.00 → A, all on one date. 4,000 rows took 0.9 s and about 0.6 GB peak; 8,000 rows took 3.5 s and about 1.3 GB peak.
  - **Why it is not raised:** it needs thousands of mutually proposed own-account transfers within days. The outcome is a slow or failed run, not a wrong booking. 4,000 rows made of one transfer every 11 days took 0.6 s.
  - **If this code is touched again:** `partners` can stop at two counterparts per row, but `_expected` would still be quadratic for equal amounts.

## What was checked

I ran the patched module on synthetic rows in the scratch directory. The probe covered 60,000 random groups of 2 to 6 rows with fees, splits, two currencies, and ineligible, unmapped and matched rows. It found no violation of the properties marked (probe).

- **Double booking:**
  - Two rows that post into each other's accounts, with opposite signs, one currency and dates within the window, are never both `create` (probe).
  - No `create` row is a line that a stored reservation expects (probe).
  - Ineligible, unmapped and matched rows are never kept or queued (probe).
- **Input order:** shuffling the rows changes neither the results nor the reservations (probe).
- **Hostile payment:** a payer who sends B 0.01, with a memo that gets it proposed as coming from A, inside the window of a real A→B transfer, turns all three rows into "ambiguous transfer". This fails safe: it costs a manual step, books nothing, and is the behaviour the brief specifies.
- **Malformed extremes:**
  - Dates at either end of the calendar are cut at `correlator.py:376-381`.
  - Amounts outside 64-bit cents are not reserved (`:346`).
  - Each has a test showing that an unrelated row is still decided, so one line cannot halt the batch.
- **Money:** integer cents throughout, with no float. Legs are summed in Python per account, and the currency is part of every lookup.
- **Text leakage:** queue reasons are four fixed strings (`:45-48`), and the `ValueError` at `:328` names no account.
- **Staging write:** the SQL at `src/autobook/staging.py:1154` is parameterised. The delete and insert run in the caller's `BEGIN IMMEDIATE` transaction, and the rollback is tested.
- **Test coverage of hostile and accidental cases:** present for the fee-bearing ineligible side, two destination accounts, ambiguous groups, rings, extreme dates and extreme amounts. The C4-verify log shows 80 tests red without the fix and green with it.

## Known limits, not raised

- **Two staged sides that both stay `create`:** confirmed with A −105.00 → B +105.00, and B +100.00 → an unrelated account. The patch neither introduces nor hides this. The threat model text states it and points to #298 and to apply's second check (#38), and nothing can be booked before #38. It would be a High (a transfer booked from both statements) if apply shipped without those screens.
- **A row that posts back into its own source account** comes back as `create`. That means only that the pairing does not object. The rule engine and the review parser are where such a row is refused, and apply repeats the check by design.

<!-- pdca:leaf-complete -->
