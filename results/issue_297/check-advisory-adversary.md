# Adversarial review: correlator-pair-staged-transfers

**Verdict: attempted to refute, could not.** No NEEDS-HUMAN finding. The notes below are for information and do not ask for another round.

## The evidence

- **Red and green reproduce, but the red proves little.** I ran `tests/test_correlator.py` in a scratch copy: 80 passed with the patch, 80 failed with `correlator.py` and `staging.py` reverted. All 80 failures are the same `AttributeError` for the missing `TransferRow`, raised in the helper at `tests/test_correlator.py:63`. So "80 of 182 failed" (C4-verify) shows that the API is new, not that each behaviour is tested. The brief allows this. The proof of behaviour comes from the mutations below.
- **The tests do pin the behaviour.** They call the production `correlate_transfers` with a real SQLite store and no mocks. I made about 48 single changes to `src/autobook/pipeline/correlator.py:325-458` and to the reservation write in `src/autobook/staging.py:1158`. The changes covered the window edges, currency, component size, tie-break, ineligible and unmapped rows, several legs, the rounds, the ring, the 64-bit limits and the `DELETE`. The tests caught all but three: one is equivalent code, and the other two are the note below. The findings carried forward from iterations 1 to 3 are now covered.
- **Note, optional: the sign of "represents both movements" is untested.** This is a test gap, and the shipped code is correct. If both comparisons at `src/autobook/pipeline/correlator.py:426-427` use `abs(...)`, all 80 cases still pass. Case: A −100.00 → (B, −100.00), (F, +200.00), and B +100.00 → (A, −100.00), with A listed first. The patch rightly keeps B; the changed version keeps A, whose entry moves B the wrong way. It takes a split leg with the wrong sign to reach this, so I do not think it is worth a rebuild on its own.
- **Not re-run here:** `tests/test_match_existing.py`, because `beancount` is not installed in this sandbox. The frozen C4-verify and C4-ci logs show it green. The patch only removes the obsolete stub test from it.

## The fix

- **Random inputs found no difference.** I wrote a second model from the brief alone, using explicit connected components and direct rounds. I compared it with `src/autobook/pipeline/correlator.py:290-373` on 8,448 random sets of 2 to 7 rows, each in three input orders with a shuffled configuration order. The sets mixed currencies, fees, several legs, zero amounts, and ineligible, unmapped, matched and approved rows. Outcomes, reasons and the holders and accounts of the reservations were always equal. The model shares my reading of the brief, so it cannot show that the brief itself is wrong.
- **Two sides can still both be create-eligible, as the patch documents.** A −105.00 → (B, +105.00) with B +100.00 → (Income, −100.00) gives `create` for both, because the pair test at `src/autobook/pipeline/correlator.py:408` needs each row to post into the other's account and the reservation needs an exact amount. The brief defines a pair this way and leaves the amount-independent screen to #298. `.oss-scanner/threat_model.md` and chapter 5 (*Correlator*) both state the limit, so I do not raise it as a defect. The brief's invariant ("at most one is create-eligible") therefore holds only for the transfers this pass can recognise.
- **Note: the running time grows with the square of the rows.** `src/autobook/pipeline/correlator.py:407` and `:441` scan every line of the other account and currency. I measured 0.7 s for 4,000 rows and 11 s for 16,000 rows in two accounts. Only `pending` and `approved` rows count, and no command calls the pass yet. It could matter for a large first import once #232 calls it.

## The verdict

- I found no unwarranted claim in `check-gates.json` beyond the weak red described above. The T4 row is deferred, not passed.
- The documentation changes agree with the code. The remaining "`match_existing` search only" at `docs/design/architecture/05-building-block-view.md:204` is about narrowing by bookmark and is still true.

<!-- pdca:leaf-complete -->
