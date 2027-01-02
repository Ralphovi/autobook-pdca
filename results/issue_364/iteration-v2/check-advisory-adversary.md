# Adversarial review: issue 364

**Attempted to refute the evidence, the fix and the verdict; could not.** No NEEDS-HUMAN findings. I ran everything in scratch copies with a fresh environment, not from the gate logs alone.

## Evidence

- **Red→green reproduced.** `tests/test_fx_gate.py` gives 299 passed with the patch. With `src/autobook/pipeline/disposition.py` put back to the base it gives 14 failed and 285 passed. These are the same 14 tests as in `gate-logs/C4-verify.log`. They fail on assertions, not on imports or setup. They run the real `autobook propose` and read staging with SQL, so nothing is mocked away.
- **The guards are honest about being guards.** The tests for cases 5, 7, 8 and the first half of 9 pass on both legs, as the brief says. They are not evidence for the fix. The one exception is the split of case 5 (`test_of_a_held_split_only_a_held_parts_account_is_held_at_any_amount`), which also goes red because it asserts that G's line is held.

## Fix

- **The iteration-1 defect is gone.** The old hold released the same-currency line that a held row was reserving. At `src/autobook/pipeline/disposition.py:1522-1526` the hold now comes after the pairing has settled, so that line stays "pending transfer". The one-way shapes (ruled to income, and no rule) are tested, and the held variants are red before the fix.
- **Differential fuzz found no collateral change.** I ran 400 random worlds through `propose` on both versions, with four sources, mixed currencies, deciding rules and guesses, splits and random configuration order. I compared them with a separately written model of the brief's rule.
  - 2103 rows were newly told "counterpart not bookable". All of them were opposite-signed, within ±5 days, and in an account that an *FX leg* or *two currencies* leg names.
  - None of the other 5753 rows changed disposition, reason, proposal or legs. No such line was left as `create`.
  - The only reservations dropped were those of newly held rows (244).
  - Not covered by the fuzz: kept edits, approved rows and ledger entries. I probed the last two by hand, and read the code for kept edits.
- **Skipping the held line does not release the other side.** The gate tells the user to mark such a line `s` and book it by hand. I tried this for a guess and for a source with two currencies. The next `propose` reopens the skipped row, and the other side stays queued.
- **Signs of a split cannot mislead the rule.** `_other_sides` (`src/autobook/pipeline/disposition.py:1399`) compares the line with the row's sign, not the leg's. A rule split whose remainder would be negative is queued as `split-mismatch` and has no leg, so I found no rule that reaches the difference.
- **Other probes that held:** a second `propose` raises no revision; A's account taken out of the configuration still holds G's line; an approved line of G keeps its reservation when the held line arrives later; `a` on a newly held line is still accepted, so the user is not locked out.

## Observations, no action asked

- `src/autobook/pipeline/disposition.py:1525`: for a row without a proposal, the new reason replaces any engine reason, not only "no-match". For example `rules-disagree: x, y` and `account-not-open: gone` become "counterpart not bookable", and the rule IDs are no longer shown while the hold lasts. The brief decides this ("includes a row without a proposal, as a reservation already tells one today"), and a reservation does the same. Only "no-match" is tested.
- `src/autobook/pipeline/disposition.py:572`: the hold does not end when the user has booked the line by hand. With an entry of -100.00 EUR / 85.00 GBP in the ledger, A's line stays `out_of_scope`, and an unrelated +2000.00 GBP line of G in the window stays queued. This follows criterion 3 and errs on the safe side, and the user can still approve the line. Releasing it belongs to the review of `out_of_scope` rows (#375), which the brief puts out of scope.

## Verdict

- I found no unwarranted claim in `check-gates.json`. I did not re-run the full `nox -s gate`; for C4-ci I rely on its frozen log.

<!-- pdca:leaf-complete -->
