# Adversarial review: issue 176, iteration 2

**Result:** I could not refute the production fix. I found one gap in its tests: the per-month filter that this diff adds to the linkage backtest can be removed and every test stays green.

## Finding

- NEEDS-HUMAN [impl] — **No test fails when `linkage` stops limiting each month to its own bills.** `src/autobook/pipeline/trial.py:779` passes `forms_in_range(month_rows, survey.forms, config=config)` to the matcher. I replaced it with plain `survey.forms`, and all 241 tests in the three test files still passed.
  - **The filter changes results.** Take a January row of 4290.17 with bill 1 (`created` 2025-01-05), and an April row that widens the read. Bill 2 is a copy with the same checksum and total, `created` 2025-04-05. With the filter, January's row pairs, as it did before this patch. Without it, the two copies conflict and the row is `ambiguous`. Over 250 random corpora, removing the filter changed 31 reports.
  - **What is uncovered.** `tests/test_bill_matcher.py:728` tests `forms_in_range` alone, not that `linkage` calls it. The documents in `tests/test_linkage.py` have no copy of a bill dated outside its month's range. So nothing pins the sentence at `docs/design/architecture/05-building-block-view.md:1956` ("each month sees the bills its own read would ask for").
  - **Fix.** Add the case above to `tests/test_linkage.py` and assert that January's row is `paired`.

## Attempted and not refuted

- **Red→green evidence.** I re-ran the patched tests on a scratch copy: 241 passed. I did not re-run the red side as a whole. `gate-logs/C4-verify.log` shows 17 of 241 failing without the fix, with no collection errors. The live-client tests use the real `PaperlessClient` over HTTP (`tests/test_paperless.py`), not a copy of its logic.
- **A skip missing from the report (carried over from iteration 1).** With only `trial.py` put back to one read per month, both cases of `tests/test_linkage.py:343` fail. They catch that defect itself, not just the missing `SkipReason`.
- **The change from monthly reads to one read.** Old and new `linkage` gave identical reports on 250 random corpora with copies, credit notes and unusable totals, leaving out the new `malformed_metadata` key.
- **`NaN` and the infinities (carried over from iteration 1).** Removing `parse_constant=_not_json` (`src/autobook/pipeline/paperless.py:566`) fails exactly the three tests for them.
- **Swallowed batch errors (A3).** Removing the status check in `_original_checksum` fails 11 tests. A closed connection, a non-HTTP answer, a body that breaks off and a timeout all still raise `PaperlessUnreachableError`.
- **The test-only checks (B1, B2).** The brief's mutation in `_invoices` now fails the (12d) test. `assert_mixed_pairs_are_stable` requires a pair, and (12d), (12e) and (12f) each have one.
- **Threat-model citations (carried over from iteration 1).** `.oss-scanner/threat_model.md:939-941` now points at the right lines in `paperless.py` and `trial.py`.

## Noted, no action asked

- A checksum that is a non-empty placeholder (`" "`, `"n/a"`) still counts as usable. Two different bills that share one, and agree on total, date and correspondent, are merged and can link. The base does the same and the brief does not list this case, so it is not a defect of this diff.

<!-- pdca:leaf-complete -->
