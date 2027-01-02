# Adversarial review: issue 355, iteration 2

**Verdict: the red→green evidence stands. I found no input that breaks the patch under the literal text of the brief.** One case needs a human ruling on the rule itself, and three required behaviours have no test.

All probes ran in a scratch copy of the target (Python 3.14, beancount 3.2.3), through `autobook propose`.

## Findings

- NEEDS-HUMAN [human] — `src/autobook/pipeline/admission.py:1428`: **a line dated after the balance's date never adjusts the ledger, even when Autobook has already matched it to the early entry.** A correct statement is refused and a wrong one admitted.
  - Setup: the ledger holds +1000.00 on 2025-12-01 and one -15.00 dated 2025-12-30. A statement of 3 to 10 January without a balance, holding the -15.00 line of 3 January, is admitted first. Then comes 1 to 2 January with a -4.00 line.
  - The bank had 1000.00 at the end of the year, so the true closing balance is 996.00. The patch refuses 996.00 and admits 981.00.
  - Cause: only lines from `coverage_start` through the balance's date are searched, although the 3 January line lies in the same unbroken run.
  - Why a human: 0005 §5 says "a line of the statement", which supports the code. Criterion 6 says "both statements' lines", which can be read the other way. Searching the whole run instead turned my probe green, and the four related test files (524 tests) still passed, so nothing pins either reading. The case needs an older, short statement handed over after a later one without a balance, so accepting it as a known limit is reasonable.

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/admission.py:1407`: **no test shows that the exemption is per currency**, which criterion 4 ("in that currency") and the invariant ("once per account and currency") require. I changed the test to "any admitted statement states an anchoring balance, in whatever currency", and all 524 tests of `test_opening_balance.py`, `test_admission.py`, `test_balance_chain.py` and `test_match_existing.py` still passed.
  - The patch itself is right. With `Assets:Multi`, an EUR January closing at 985.00 over a ledger of 1000.00 EUR is admitted. A USD January closing at 500.00 over no USD postings is then rejected. The mutant admits it. That pair is the missing test.

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/admission.py:1436`: **the source and currency filter on `earlier`, new in this round, is untested.** Dropping either half leaves the same 524 tests green, and each half prevents a correct statement from being refused. Both cases below are admitted by the patch and refused by the matching mutant (ledger 985.00, opening 1000.00):
  - Source: ledger 1000.00 and an early -15.00 in `Assets:Checking`; a card statement of 28 to 30 December with a pending -15.00 on the 29th; then the Checking January closing at 985.00.
  - Currency: the same in `Assets:Multi`, where the older pending -15.00 is in USD and January is in EUR.

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/admission.py:889-891`: **the order "chain first, then ledger" is untested**, though the comment there and `docs/design/architecture/05-building-block-view.md:678-679` promise that a statement failing an earlier rule keeps its reason and holds. Swapping the two calls leaves the 524 tests green.
  - Case: over an empty ledger, admit the suite's `AFTER` (975.00 dated 20 February), then hand over 11 to 28 February closing at 900.00. The patch says "does not reconcile with an admitted statement" and records one row in `correction_holds`. With the calls swapped, the reason is the ledger mismatch and **no hold is recorded**.

## Attempted and not refuted

- **Red→green.** With `src` at the pre-fix base, 30 of the 40 tests in `tests/test_opening_balance.py` fail; with the fix all 40 pass. They drive the real command line, apart from one contract test. The gate's "496 of 1017 failed" overstates the proof, because much of it comes from the changed request signature and contract version. The 30 are the evidence that counts.
- **The four findings of round 1.** Each now has a test that fails when I put the defect back: older pending lines outside the run, the "dated before `coverage_start`" condition, the zero-amount guard, and the claims of approved rows.
- **Other mutations that were caught:** the bookmark exemption, the covered-days condition, the start of the run, a line's own claim, taking an entry out once, queued candidates, the periodless first statement only, and returning skipped rows before admission.
- **Existing tests.** The changes to `test_admission.py`, `test_balance_chain.py` and `test_staging.py` add opening entries to the ledgers. I saw no loosened assertion and no balance removed from a statement.
- **Two early entries of the same amount for two lines** are refused even when the statement is right. That follows the settled rule "a line with several such candidates adjusts nothing", so it is not a finding.
- **Not re-run:** the full `nox -s gate`. I relied on `gate-logs/C4-ci.log` (4936 passed).

<!-- pdca:leaf-complete -->
