Attacker-reachable inputs this diff touches: the OFX statement's closing balance, dates, line amounts and bank IDs (bank, payer or converter), now used in a new admission check and printed on standard error. It also reads the loaded ledger (trusted, but it may be wrong), and the user's review decisions reach the check through staging.

## Findings

- NEEDS-HUMAN [human] — **High** (threat model, High list: "a statement is admitted whose opening balance disagrees with the ledger", `.oss-scanner/threat_model.md:1439`), `src/autobook/pipeline/admission.py:1479-1506` (the docstring accepts it at `:1494-1495`). **The adjustment ignores a decision the user has already made, so the check gives the opposite answer.** No attacker is needed: two payments of the same amount within five days are enough.
  - **What goes wrong:** a staged line is searched again as if nobody had decided it. If the user has said that the line is *not* the earlier entry, by typing another account and approving, the entry is still taken out of the ledger's balance. The threat model trusts the user's review decisions.
  - **Reproduced** through `propose`, `review-file` and `decide`, with synthetic data:
    1. The ledger holds +1000.00 on 2025-12-01 and -15.00 to `Expenses:Food` on 2025-12-30, so it has 985.00 at year end.
    2. January is admitted without a closing balance, with a -15.00 line on 3 January. The line is matched to the 30 December entry.
    3. In the review file the user sets that row to `a` with account `Expenses:Books`. Staging then holds `approved`, `approved_account=Expenses:Books`, `matched_entry=NULL`: a separate payment.
    4. February (one line of -20.00) closing at **950.00** is right (985 - 15 - 20) and is **rejected**. February closing at **965.00** is 15.00 off and is **admitted**.
  - **Consequence:** the user cannot get the right file admitted without making a correct ledger wrong. The wrong one becomes the anchor, so the ledger is not compared again. Nothing is booked without approval, which limits the harm.
  - **Why a human:** the brief and proposal 0005 §5 say only "a line whose only `match_existing` candidate", so the code follows their letter. Decide whether a line approved with no `matched_entry` should adjust nothing. If so, the change is small, and the reproducer above is the missing test: `tests/test_opening_balance.py:393` covers only a match the user *approved*.

## Checked, no finding

- **Values on standard error:** only the ledger account, day, currency and amounts appear (`admission.py:1458`, `:1472`). No memo, name, bank ID or path does. The stored reason and `--json` keep the fixed text (`src/autobook/cli.py:798-803`), and the new tests assert it. The human has confirmed this exception, and the threat model records it.
- **Money:** `Decimal` under the exact context in the reader, integer cents in the pipeline, and integer formatting in `_money`. A balance that is not whole cents, not finite or too large rejects the statement.
- **Crashes from a statement file:** by reading, a zero line, an amount of -(2**63), a period starting on the first calendar day and an unusual currency spelling are each handled or refused earlier. The zero line is also tested.
- **Atomicity:** `return_skipped()` now runs before admission (`cli.py:565`), but in the same transaction. A gate refusal or a ledger that cannot be searched still rolls it back.
- **Resource use:** each judged file asks the ledger again, and a rejected file can be judged twice. Over a ledger of 20,000 entries, with 60 lines per file and every file rejected, `propose` took 1.0 s for 1 file, 2.0 s for 12 and 7.7 s for 72. Growth is about linear and in proportion to the input.
- **Claims of older rows:** pending, approved, skipped and same-call rows outside the run keep their entry. Tests cover the hostile direction (wrong balance rejected) as well as the friendly one.

Evidence: `tests/test_opening_balance.py` passes here (40 tests) in a scratch environment. The reproducer and the timings ran against `$PDCA_TARGET` from the scratch directory (`test_probe.py`). I did not re-run the full gate; its logged result is a pass.

<!-- pdca:leaf-complete -->
