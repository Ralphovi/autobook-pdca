Review of #171 to make the refused OFX hold scan scale linearly and attribute each card’s holds to the issuer of its own top-level OFX body.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | Both regressions have measurable outcomes and a defined body boundary, so an issuer mix-up and excessive scan work can be identified independently. `tests/test_admission.py:2783`, `tests/test_ofx.py:1872` |
| C2 Reproduction (red pre-fix) | PASS | Stashing the production change reproduced the wrong-issuer correction hold and missing balance-conflict hold, plus 1,001,000 balance hashes against the 8,000 limit on Python 3.13.17. `tests/test_admission.py:2783`, `tests/test_ofx.py:1872` |
| C3 Change | PASS | The patch stays within parsing and regression tests, preserving the frozen scan value contract used by admission and leaving malformed-file source attribution to #172. `src/autobook/pipeline/statement_source.py:413`, `src/autobook/pipeline/admission.py:328` |
| C4 Verification (red→green) | PASS | The independent Python 3.13.17 run moved from six expected failures to 657 passes with no skips, and the frozen C4 logs establish the pinned CI gate and container collection results. `tests/test_ofx.py:1869`, `gate-logs/C4-ci.log:143`, `gate-logs/C4-testenv-collect.log:41` |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Preserve actual nesting after depth pruning — the retained root can qualify a nested OFX for sign-on collection, so a refused card can be held under an issuer outside its body. `src/autobook/pipeline/statement_source.py:913`, `src/autobook/pipeline/statement_source.py:965`, `src/autobook/pipeline/admission.py:441` |
| T1 Structure | PASS | The scan still supplies identities, correction markers and balances through the same admission boundary, so refusal and hold recording continue through the existing transaction. `src/autobook/pipeline/statement_source.py:413`, `src/autobook/pipeline/admission.py:426` |
| T2 Shape | NEEDS-HUMAN | Decide the required threat-model update at sign-off — the as-built model describes issuer provenance and bounded malformed-file costs, both material to admission under the store lock. `.oss-scanner/threat_model.md:137`, `.oss-scanner/threat_model.md:164`, `gate-logs/T2-threat-model.log:10` |
| T3 Runtime | PASS | The declared Python 3.13 dependency was exercised and the fixed run used 2,000 hashes while retaining all 1,000 accounts and 1,000 balances per entry. `tests/test_ofx.py:1847` |
| T4 Contribution | N/A | The PR description is drafted after Check and the substantive contribution audit reruns at publish. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN | Confirm prior-art coverage for the changed paths — the brief records the production-path search of merged and closed work, and the disposable checkout only exposes the synthetic base commit. `brief.md:21`, `src/autobook/pipeline/statement_source.py:1142` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Sign off on issuer-specific correction and balance-conflict holds for refused files with multiple bodies — a hold can pause booking for the affected card source. `src/autobook/pipeline/admission.py:441`, `tests/test_admission.py:2783` |

The isolated parser-state check observed no issuer for a nested sign-on while its enclosing element was retained. With that enclosing element still logically open and omitted from the retained stack, the same nested sign-on populated issuer slot 0. The current nested-OFX test covers an enclosing element that stays on the stack. `src/autobook/pipeline/statement_source.py:1110`, `tests/test_ofx.py:1787`

Local nox passed spelling, docs and the 52 licence-checker tests. The remaining nox sessions required dependencies absent from the review environment’s cache. Host collection found 2,930 tests with the expected Fava module skip. The frozen logs show all eight pinned nox sessions passing, 2,918 non-live tests passing and 2,930 tests collected inside the container. `gate-logs/C4-ci.log:113`, `gate-logs/C4-ci.log:143`, `gate-logs/C4-testenv-collect.log:41`

<!-- pdca:leaf-complete -->
