Review issue #243, which suspends mined rules after a review correction and requires correction-inclusive evidence before restoring automatic pre-marking.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm prior-art coverage for the changed paths — the brief records seven path searches and a keyword search of closed work, and the supplied history contains one synthetic commit (`brief.md:114`). |
| C2 Reproduction (red pre-fix) | PASS | With the production patch stashed, 62 tests failed during execution, including the case where re-mining returned no offer after the accepted rule was corrected (`tests/test_rule_staleness.py:540`, `gate-logs/C4-verify.log:2225`). |
| C3 Change | PASS | The fitted scope covers correction counting, suspension, remeasurement, re-acceptance, and the v4 migration. The `classify` behavior is exercised here and #232 owns the `propose` integration (`tests/test_rule_staleness.py:509`, `src/autobook/pipeline/rule_staleness.py:16`). |
| C4 Verification (red→green) | PASS | Restoring the patch yielded 673 bundle passes. The frozen full gate shows 2,905 passes and the frozen Docker gate collected 2,917 tests (`gate-logs/C4-verify.log:21`, `gate-logs/C4-ci.log:113`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | PASS | The rerun confirmed that 3/4 leaves pre-marking suspended, 9/10 restores it, and reducing either prior bar cannot clear it (`tests/test_rule_staleness.py:531`, `tests/test_rule_staleness.py:568`, `tests/test_rule_staleness.py:635`). |
| T1 Structure | PASS | A saved correction and its count commit together, so a failed decision cannot advance the baseline evidence independently of the review (`src/autobook/cli.py:564`, `src/autobook/pipeline/decide.py:604`). |
| T2 Shape | PASS | Both threat models cover the new staging-memo output, and the rerun confirmed the memo stayed within a single candidate-file comment (`.oss-scanner/threat_model.md:605`, `docs/design/architecture/14-threat-model.md:76`, `tests/test_rule_staleness.py:724`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | The compatibility tests exercised read-only mining on v2/v3, refusal that preserves the older store, and upgrade committed with acceptance (`tests/test_rule_staleness.py:1060`, `tests/test_rule_staleness.py:1079`, `tests/test_rule_staleness.py:1105`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution gate runs the substantive audit at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Give users the rejection reason for a `stale:0:C` recovery offer after they remove a corrected rule left by an interrupted append — after marking the offer `x`, I observed zero candidate rows and empty stderr on re-mining at identical scores (`brief.md:164`, `src/autobook/pipeline/rule_staleness.py:91`, `src/autobook/pipeline/trial.py:1308`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm that one saved correction should suspend automatic pre-marking and that correction-inclusive re-approval fits the review workflow — this is the policy #232 will put into production (`src/autobook/pipeline/rule_staleness.py:6`, `src/autobook/pipeline/rule_staleness.py:16`). |

The local `nox -s gate` rerun passed formatting, lint, types, licences, spelling, and docs. Its test session passed 2,805 tests and hit socket permission errors in 100 Paperless tests (`tests/test_paperless.py:115`, `.review-nox.log:3808`). Host collection found 2,920 tests. Docker socket access was denied locally, so the container verdict comes from the frozen build and collection log (`gate-logs/C4-testenv-collect.log:10`).

<!-- pdca:leaf-complete -->
