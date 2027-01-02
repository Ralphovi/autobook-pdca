# Adversarial review — issue 355, round 4

I ran everything on a scratch copy of the target. The unmodified patch passes `test_opening_balance.py`, `test_admission.py`, `test_balance_chain.py` and `test_match_existing.py` (549 tests). The cases below go through `autobook propose`, `review-file` and `decide`.

## Refutations

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/admission.py:1470-1478`: **a line that the user has already decided to book as its own entry still takes the early entry out of the ledger's balance. A wrong balance is then admitted and the right one refused.** `_booked_later` searches every staged row from `store.proposals(...)` and never looks at its decision.
  - Setup: the ledger holds +1000.00 on 2025-12-01 and -15.00 dated 2025-12-30, so 985.00 at the end of the year. January has no closing balance and one line of -15.00 on 3 January. In the review the user types `Expenses:Other` over the proposed match and approves it. Staging then has `status=approved`, `approved_account=Expenses:Other`, `matched_entry=NULL`. The 30 December payment is therefore a different one and belongs in the balance.
  - February (-20.00) closing at **950.00** (985 - 15 - 20) is **rejected** ("1000.00 EUR without the entries that the bank booked later"). February closing at **965.00** is **admitted**, although the ledger will be 15.00 away from the bank once the January line is booked. That is the harm the issue is about, and it breaks the brief's invariant.
  - The result is the same if the line is approved as a create first and the December entry is added to the ledger later.
  - It is also the same for a row that is still `pending` with a kept edit (`Assets:Purse` typed over). `propose` passes the entry over for such a row (`passed_over`, `src/autobook/pipeline/disposition.py:431`, `:892`), and `claims_before` respects that for lines before the run, but `_booked_later` does not for lines from `first` on.
  - Fix direction: leave out staged rows whose saved decision creates an entry (`Store.claims` describes how to recognise them, `src/autobook/staging.py:1073-1084`) and rows whose kept edit passes the candidate over. Test both closing balances.

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/admission.py:1481`: **the guard `line.key not in known` is untested.** With it deleted, all 549 tests above still pass, but behaviour changes. An overlapping line is then searched a second time under a `new:` ID, for which its own approved claim hides one of two candidates, so the other is taken out.
  - Case: ledger +1000.00 and -15.00 on 2025-12-30. A statement of 1 to 5 January without a balance has a -15.00 line on 3 January, and its match is approved. A second -15.00 dated 2025-12-31 is then added to the ledger. The whole of January, repeating that line, must close at 955.00, since two candidates adjust nothing.
  - The patch refuses 970.00 and admits 955.00. The mutant admits 970.00. This case would pin the guard.

- NEEDS-HUMAN [human] — `src/autobook/pipeline/admission.py:1448-1455` (the adjustment is always applied): **a right first statement over a right ledger is refused when an equal payment recurs within five days across the period start.** The ledger has 1000.00 and -15.00 on 30 December, which the bank also booked in December. The bank books another -15.00 on 3 January, which the user has not entered yet. January closing at 970.00 is correct, and the unadjusted balances agree exactly (985.00 = 985.00), yet it is rejected with "difference -15.00".
  - The code follows criterion 5 and proposal 0005 as written, and `test_an_entry_dated_before_the_period_is_taken_out` requires this refusal. So it is a question about the rule, not a slip. The message asks the user to correct a ledger that is already right.
  - To decide: keep the strict rule and document the way out (entering the January payment gives the line two candidates, so nothing is adjusted), or also accept a statement that agrees without the adjustment. The second option would admit some statements that are really off by that amount.

## Attempted and not refuted

- **Red to green.** Reproduced: see the last section. The tests drive the real `propose` command and mock nothing.
- **Mutations that the tests catch:** the currency filter on staged rows (`:1477`), the coverage guard, `min(day, row.period_end)`, `entry.entry.date < first` against `<=`, the `(claim_key, content_hash)` key, the start of the summed days, `anchored()` against any stated balance, and `<= query.through` in the reader.
- **Earlier rounds' findings.** By reading and by the tests now present, older rows outside the run, several-currency rows, priced entries and lines after the balance's date are handled.
- **Privacy.** I found no amount or account in the stored reason or in `--json`; the values appear only on standard error, as the brief allows.

## The evidence

- `tests/test_opening_balance.py:176`: with `src/` put back to the base commit, 53 of the 65 tests in this file fail. 52 are assertion failures, by their messages of a statement admitted where a rejection is expected. The other is the contract test, which lacks `BalanceQuery`. The 12 that pass are guards, such as the matching ledger, the bookmark and case 11.
- The `check-gates.json` figure "519 of 1042 failed" overstates the proof. The other 466 failures are in five existing test files, and nearly all are `TypeError: ExistingRequest.__init__() got an unexpected keyword argument 'balance_queries'`: updated fixtures meeting the old constructor, not the defect. The verdict still stands on the 53.

<!-- pdca:leaf-complete -->
