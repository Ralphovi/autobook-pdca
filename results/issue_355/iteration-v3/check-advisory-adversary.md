# Adversarial review: issue 355, opening against the ledger

Two concrete cases break the rule. I reproduced both through `autobook propose` (and `decide`) on a scratch copy of the target. The red→green evidence itself holds.

## Findings

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/admission.py:1433`: **a wrong first balance is admitted, and the right one refused, when the line that books the early entry is already staged but dated after the judged balance.** `_opening` searches only `view.lines(start, through)`, so an admitted line of the same unbroken run that lies after the closing balance's date never takes its entry out of the ledger's balance.
  - Setup: the ledger holds +1000.00 on 2025-12-01 and -15.00 on 2025-12-30. A statement of 3 to 5 January without a closing balance, with a -15.00 line on the 3rd, is admitted. `propose` stages that line as `match_existing` on the December entry.
  - Next comes the statement of 1 to 2 January with a -4.00 line on the 2nd. The bank books the 15.00 only on the 3rd, so the right closing balance is **996.00**.
  - 996.00 is **rejected** ("the ledger has 985.00 EUR, the statement opens with 1000.00 EUR"). The ledger is right, so the user has nothing to correct, and handing the file over again cannot help.
  - **981.00**, wrong by 15.00, is **admitted**. It becomes the anchor, so the ledger is not compared again: a statement of 6 to 31 January closing at 965.00 is then admitted too.
  - One statement of 1 to 5 January with the same two lines, closing at 981.00, is judged correctly. Only the split breaks it.
  - Criterion 5 says "a line whose only `match_existing` candidate is dated before `coverage_start`", and criterion 6 runs the check "with both statements' lines". Neither limits the adjustment to lines up to the balance's date. That limit belongs to the derived opening, which `view.total` already sums separately.
  - Searching the staged lines after `through` as well, for the adjustment only, fixes both directions. With that change the 511 tests of `test_opening_balance.py`, `test_admission.py`, `test_balance_chain.py` and `test_staging.py` still pass, so no test covers this today. Please add both the 996.00 and the 981.00 case.

- NEEDS-HUMAN [human] — `src/autobook/pipeline/admission.py:1503-1504` (also `docs/design/architecture/05-building-block-view.md:696-697`): **the check overrides a user who has already said that the entry is not the line's.** An approved row with a typed account still has the early entry taken out for it.
  - Setup: the same ledger. January, with a -15.00 line on the 3rd and no closing balance, is admitted. In the review file the user types `Expenses:Rent` on that row and approves it. Staging then has it `approved` with `matched_entry` NULL, so the December entry is another payment, and the bank's balance on 31 December is 985.00.
  - February (-20.00) closing at the right **950.00** is **rejected**. **965.00**, wrong by 15.00, is **admitted** and becomes the anchor.
  - The patch documents this choice, and it follows the letter of 0005 (`0005-beancount-ledger.md:865`) and of the brief ("search each line that is already staged under its own proposal ID"). Neither text discusses a row the user has decided otherwise. The decision: should an approved row that is matched to nothing still adjust the balance? Leaving such rows out of the adjustment would be a small change.

## The evidence

- I re-ran it. With the fix, `test_opening_balance.py`, `test_admission.py`, `test_balance_chain.py` and `test_match_existing.py` pass (532). With `src/` reverted, 36 of the 48 tests in `test_opening_balance.py` fail; 35 of them go through `autobook propose`.
- The "502 of 1025 failed" in `check-gates.json` overstates the proof. Most of those failures lie outside `test_opening_balance.py`, in modules that now pass the new required `balance_queries` argument (`tests/test_transfer_screen.py:123`, for example), which the old contract refuses. The behavioural proof is the 36 above.

## Attempted and not refuted

- Mutants that a test catches: the uncovered-day guard, the start of the run, the bookmark exemption, the anchoring rule, the zero-line guard, the "not whole cents" rejection, ignoring or keeping all claims, a line's own proposal ID, currencies held in staging, sources with several currencies, taking an entry out once, and judging only the first periodless statement.
- Mutants that survive without a behaviour I could show to differ: `<=` for `<` in the `earlier` filter, dropping its date condition, either half of the entry key, and the `unverified` set (no row can have that status before #38). I do not raise these.
- By reading, I found no fault in the exact cents arithmetic, the order after the chain rules, the retry and the rescan of rejected files, or the move of `return_skipped()` before admission inside the one transaction.
- Not re-run: the full `nox` gate, for which I rely on `gate-logs/C4-ci.log`.

<!-- pdca:leaf-complete -->
