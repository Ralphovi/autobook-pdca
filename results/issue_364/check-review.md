Review issue #364, which queues possible counterparts of held FX legs during `autobook propose` so they stay out of automatic booking.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief turns proposal 0005’s double-booking rule into observable outcomes, with a five-day window, mixed-sign splits, and a later arrival that must revise the earlier proposal. `docs/design/proposals/draft/0005-beancount-ledger.md:1261`, `brief.md:7` |
| C2 Reproduction (red pre-fix) | PASS | With the production change stashed and the regression tests retained, the £85 receipt was proposed as income beside the held €100 debit. Seventeen of the 302 tests failed. `tests/test_fx_gate.py:3175`, `review-red.log:521` |
| C3 Change | PASS | The new disposition applies to eligible pending proposals and keeps the proposed account visible with the established queue reason. `src/autobook/pipeline/disposition.py:1503`, `tests/test_fx_gate.py:3175`, `tests/test_fx_gate.py:3331` |
| C4 Verification (red→green) | PASS | All 302 FX tests passed after restoring the patch. Frozen CI records 5,019 passing tests and the container gate collected 5,031 tests. `review-green.log:6`, `gate-logs/C4-ci.log:154`, `gate-logs/C4-testenv-collect.log:41` |
| C5 Causal adequacy | PASS | A held leg’s net direction catches the true candidate in a mixed-sign split, and applying the hold after pairing keeps one-way same-currency counterparts queued even when the affected reservation is dropped. `tests/test_fx_gate.py:3248`, `tests/test_fx_gate.py:3390`, `src/autobook/pipeline/disposition.py:1531` |
| T1 Structure | PASS | Proposal disposition is where the held-leg evidence and the completed pairing are both available, so the booking decision can be made in the same staging transaction. `src/autobook/pipeline/disposition.py:502`, `src/autobook/pipeline/disposition.py:570`, `src/autobook/pipeline/disposition.py:1531` |
| T2 Shape | PASS | The transfer integrity threat and scanner model both document the new hold, including its effect on the risk of a second create. The frozen path check passed and I confirmed the touched files locally. `docs/design/architecture/14-threat-model.md:90`, `.oss-scanner/threat_model.md:710`, `gate-logs/T2-threat-model.log:10` |
| T3 Runtime | PASS | A statement arriving later gives the pending receipt a new revision, and the next proposal run releases it once the rule leads elsewhere. `tests/test_fx_gate.py:3283`, `src/autobook/cli.py:588` |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution gate deferred its substantive audit to the required publish rerun. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN | Confirm merged and closed or rejected work for the affected paths — the brief records a path-based search and cites #128 and #335, and the disposable target supplies only one synthetic commit for corroboration. `brief.md:29` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether showing “counterpart not bookable” on every eligible receipt in the five-day window gives reviewers enough information to handle unrelated receipts alongside the manual transfer. I observed the £85 receipt marked `?` with its proposed account and that reason. `tests/test_fx_gate.py:3181`, `docs/design/architecture/05-building-block-view.md:1017` |

### Gate and review evidence

- The direct red and green runs used Python 3.13 with cached project dependencies. I restored the production change and compared the target diff byte-for-byte with `patch.diff`. The failing assertions and test counts agreed with the frozen verification run. `gate-logs/C4-verify.log:16`, `gate-logs/C4-verify.log:539`
- The local Ruff format and lint checks, mypy, typos, documentation checks, and 52 licence-checker unit tests passed. The frozen nox gate also inspected 14 installed runtime distributions and reported zero licence problems. `gate-logs/C4-ci.log:165`, `gate-logs/C4-ci.log:184`
- The broader local test run passed 4,898 tests. All 118 unsuccessful results came from the sandbox denying socket creation in the Paperless tests. These tests passed in the frozen CI run. `tests/test_paperless.py:116`, `tests/test_paperless.py:788`, `review-suite.log:4442`, `gate-logs/C4-ci.log:103`
- Local pytest collection found 5,031 tests and skipped the optional Fava module. Docker access was denied in the review sandbox. The frozen container log records its image build and collection over the whole suite. `tests/ledger/test_fava.py:43`, `gate-logs/C4-testenv-collect.log:10`
- In a second synthetic proposal I observed that a held ledger candidate on its own left the £85 receipt eligible to create. The row with the candidate waited for confirmation. `src/autobook/pipeline/disposition.py:537`, `src/autobook/pipeline/disposition.py:1413`

<!-- pdca:leaf-complete -->
