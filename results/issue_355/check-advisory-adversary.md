# Adversarial review: issue 355, iteration 5

Verdict: **I could not refute the fix.** I found one documentation defect and one overstated figure in the gate evidence. I ran everything on scratch copies of `$PDCA_TARGET`, with beancount 3.x in a throwaway virtualenv.

## Findings

- NEEDS-HUMAN [impl] — `docs/design/architecture/05-building-block-view.md:3205-3210`: **the description of `propose` still gives the old order.** It says `propose` "admits each `FILE` …, makes the `skipped` rows `pending` again, and then, for the pending rows, searches the ledger". The patch reversed this: `store.return_skipped()` now runs at `src/autobook/cli.py:566`, before `admission.admit_statements` at `:580`. The patch corrected the same statement at `05-building-block-view.md:1604` ("Before admission") but not here, so the chapter contradicts itself. The order matters. With `return_skipped()` removed from its new place, 4 tests fail, among them the `skipped` case of `test_an_entry_of_an_older_line_outside_the_run_stays_in_the_balance`. Fix: name the return of the skipped rows before the admission of the files.

- `check-gates.json`, row C4-verify: **"red without the fix (539 of 1062 failed)" overstates the behavioural evidence.** In `gate-logs/C4-verify.log`, about 458 of the errors are `TypeError: ExistingRequest.__init__() got an unexpected keyword argument 'balance_queries'`. Those are existing contract tests that build the new request, and they would be red for any body behind the new field. The real proof is `tests/test_opening_balance.py`. I reproduced it: 67 of 79 fail with `src/` reverted, nearly all by admitting a statement that must be rejected, and 79 of 79 pass with the fix. The verdict stands on those 67. Nothing to change.

## Attempted, could not refute

- **This round's defect** (`src/autobook/pipeline/admission.py:1450-1520`). I re-ran the human's reproduction through `autobook propose` and `decide`: 965.00 is rejected and 950.00 is admitted. A pending row with a kept edit gives the same result. So does a source with several currencies, marked `s` with another account typed, which the suite does not cover.
- **Disagreement with `propose`.** I fuzzed 1,200 random worlds through the CLI, in one single-currency account. They had early and in-period entries, older lines outside the run, and approved, skipped and typed-over rows. The amount the check takes out always equalled the early entries that `propose` itself then matched to lines of the run. It was non-zero in 234 of them. Priced entries, trade rules and ledger edits after a decision were not in the fuzz.
- **Tests that would pass without the fix.** I made 21 single mutations of the new code. 18 are caught, including the `line.key not in known` guard, each half of `Store.ids_creating`, `passed_over`, the trade-line exception and the `< first` bound. The three survivors change no result as far as I can trace:
  - `unverified` replaced by an empty set (`:1509`): the reason changes, the candidate does not.
  - `row.period_end` instead of `min(day, row.period_end)` (`:1410`): the sum and the coverage test stop at the balance's date anyway.
  - `<= first` in `disposition.claims_before`: those rows are searched under their own IDs anyway.
- **Other inputs.** These all behave as the brief says:
  - Both months in one call, handed over in reverse order.
  - One early transfer between two of the user's accounts, with both first statements in one call.
  - A rejected statement, which leaves the existing rows' status, match and approved account unchanged.
- **Regressions.** The suite without `tests/live` gave 4,980 passed and 1 failed. The failure came from my relative `PYTHONPATH`, and that module passes (33 of 33) with an absolute one.

I did not raise the three points the human left undecided: two candidates where the user chose one, the strict adjustment when the unadjusted balances already agree, and the exemption once a later month with a balance is admitted.

<!-- pdca:leaf-complete -->
