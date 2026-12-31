Attacker-reachable inputs this diff touches: **OFX line date, amount and currency** (threat model, *Where untrusted input enters*, item 1: bank or converter, possibly plain wrong) and the **proposed destination postings** of a row (derived from memo text through rules, later kNN or the LLM: items 1, 7 and 8). Both reach `correlate_transfers`. No memo, payee, IBAN or document data does. Nothing calls the pass yet, so no finding here can reach a ledger today.

## Findings

- NEEDS-HUMAN [human] — **A queued transfer side does not protect its possible second side, so that line stays create-eligible.** Potentially High on the threat model's scale ("a transfer from both statements"), but not reachable today: no command calls the pass and no writer exists. `src/autobook/pipeline/correlator.py:357` settles only the rows the pairing has not queued, so a row queued "ambiguous transfer" reserves nothing. Input: ordinary statement lines plus one wrong proposal (accident, or a memo that steers a rule). I ran `a1` and `a2` = A −1.00 → B, `b` = B +1.00 → A, `b2` = B +1.00 → an account that is not a source, all on one day. Result: `a1`, `a2` and `b` are queued, and `b2` is `create`. `b2` may be the second side of `a1` or `a2`, so approving it could book a transfer as income, and resolving the queued side by hand could then book it again. The brief asks for this ("A queued row holds none"), so it is not a builder defect. It is less careful than two neighbouring cases, though: an ineligible row's expected line is queued (`correlator.py:351-355`), and so is a line only a ring reserves. Decide whether to accept it and leave the case to apply's duplicate screen (#38, proposal 0005 §10.3 step 3), or to queue such lines too. If accepted, the limits listed in `.oss-scanner/threat_model.md:398-402` should name it; they do not now.

No implementation defect found.

## What I checked

- **Double-booking.** I fuzzed 4,000 synthetic batches of 2 to 5 rows over three accounts, with equal and fee amounts, one-way and reciprocal proposals, dates 0, 3 or 6 days apart, and ineligible rows. No reciprocal pair, and no row with the line it exactly reserves, came back as two creates. No ineligible row was decided. One random reordering of each batch gave the same result.
- **Hostile dates.** The first and last calendar day no longer raise in this pass (`correlator.py:374`), and `tests/test_correlator.py` covers both ends together with an unrelated row.
- **Resource use.** Many same-day, same-amount lines cost quadratic time: 8,000 rows took about 3 s in the ambiguous case and 2 s in the one-sided case. A 2,000-row reservation chain took 0.2 s. I do not rate this as a finding at those sizes.
- **Money.** The pass uses integer cents only, and nets split postings per account before comparing.
- **Privacy and injection.** Queue reasons are fixed text. The `ValueError` names no account. The SQL is parameterised.
- **Crash safety.** `replace_reservations` (`src/autobook/staging.py:1154`) deletes and inserts in the caller's transaction, and a test proves the rollback. It relies on the caller to open that transaction, as its docstring says.
- **Test coverage of the harmful cases.** The unequal-amount pair with an ineligible or unmapped side is now tested, as are rings, chains and ambiguous groups.

## Noted, not raised against this diff

- A one-sided proposal with a fee (A −1.05 → B +1.05, and B +1.00 proposed elsewhere) leaves both rows as `create`. I confirmed it, but the threat model at `:398-402` already records it as a limit.
- `match_existing` still raises `OverflowError` for a line dated `0001-01-01` (`correlator.py:218`, confirmed by a direct call). That code predates this patch and nothing calls it yet. It is the same fault this patch fixes for the pairing, so it deserves its own issue before #232 connects the search.

<!-- pdca:leaf-complete -->
