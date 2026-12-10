Review of #174 — eliminate the hash-seed flake in the balance-chain test without weakening its check for the exact holds.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines a falsifiable 0–199 seed sweep and requires the same hold contents and counts without changing admission behavior (`brief.md:9`–`brief.md:18`, `tests/test_balance_chain.py:300`). |
| C2 Reproduction (red pre-fix) | PASS | The stashed base failed at the original assertion on exactly the 13 specified seeds, including seed 29, and passed at seed 0 (`tests/test_balance_chain.py:320`, pre-fix). |
| C3 Change | PASS | The only changed file is the existing regression test. The surrounding rejection, staging and recorded-balance assertions stay intact (`tests/test_balance_chain.py:313`, `tests/test_balance_chain.py:327`, `tests/test_balance_chain.py:330`). |
| C4 Verification (red→green) | PASS | After restoring the patch, all 56 tests passed at each of the 200 seeds, including seed 29. The direct rerun supplies the evidence the test-only gate cannot produce (`tests/test_balance_chain.py:327`, `gate-logs/C4-verify.log:10`). |
| C5 Causal adequacy | PASS | The comparison no longer depends on set iteration or display order and still compares every hold with its full statement membership and multiplicity. There is no capability probe or runtime guard (`tests/test_balance_chain.py:324`–`tests/test_balance_chain.py:329`). |
| T1 Structure | PASS | The change stays local to the flaky assertion, so shared hold helpers and tests that rely on the DB's ordering keep their original contract (`tests/test_balance_chain.py:97`–`tests/test_balance_chain.py:106`, `tests/test_balance_chain.py:324`). |
| T2 Shape | PASS | No persisted data or security boundary changes, and the test still uses only synthetic statements. The threat-model gate found no security-relevant path touched (`tests/test_balance_chain.py:5`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | No production path, dependency or CI hash-seed setting changes. The test still exercises the same admission scenario (`tests/test_balance_chain.py:306`–`tests/test_balance_chain.py:330`). |
| T4 Contribution | N/A | Contribution artifacts are absent by design at Check. The substantive T4 audit runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | PASS | Reversing the returned holds passed, while dropping either hold, adding an extra hold, duplicating one or naming the wrong statement each failed at the changed assertion (`tests/test_balance_chain.py:327`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether the deterministic, exact hold check is sufficient to close #174 as a test-only fix. The evidence addresses the false CI failures without asking for a change to admission policy (`brief.md:17`, `tests/test_balance_chain.py:327`). |

The independent Python 3.14.4 rerun found base failures at seeds 29, 52, 58, 80, 87, 96, 121, 128, 142, 148, 159, 184 and 198. The patch passed 200 full-file runs of 56 tests each. The sensitivity checks changed only the values returned to the test in memory. The target patch was restored unchanged.

The frozen CI log records 1,524 passing tests and success for all eight sessions (`gate-logs/C4-ci.log:85`, `gate-logs/C4-ci.log:115`–`gate-logs/C4-ci.log:123`). Locally, types, licences, spelling and docs passed. The pinned Ruff version was unavailable offline, but formatting and lint passed on the changed file with the locally available Ruff. The local broad pytest rerun passed 1,424 tests. Its 100 unsuccessful cases were all in `tests/test_paperless.py`, where the sandbox denied socket creation. This is a host limitation, not a balance-chain failure.

Local Docker socket access was denied. The frozen Docker log records a book-image build followed by successful collection of 1,544 tests, not execution of those tests (`gate-logs/C4-testenv-collect.log:10`, `gate-logs/C4-testenv-collect.log:41`). Docker was exercised for the required collection gate and was not needed for the binding seed sweep (`brief.md:19`).

Prior art checked by affected filename. Only #166 and #167 touched `tests/test_balance_chain.py` in the open and closed PR file lists checked around its introduction. The #166 change introduced the faulty sort, and the #167 change did not replace it. The hash-seed issue search returned #174, with no prior fix found. [PR #166 files](https://github.com/Ralphovi/autobook/pull/166/files), [PR #167 files](https://github.com/Ralphovi/autobook/pull/167/files), [issue #174](https://github.com/Ralphovi/autobook/issues/174).

<!-- pdca:leaf-complete -->
