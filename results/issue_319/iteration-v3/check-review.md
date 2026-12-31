`autobook propose` should classify pending OFX rows after admission using rules and optional kNN, and invalidate reviews when a proposal changes.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines the behavior an operator can check in staging and in the saved review, including the boundary of this rollout (`brief.md:9`, `brief.md:27`, `brief.md:32`). |
| C2 Reproduction (red pre-fix) | PASS | With the fix stashed, statement admission succeeded and the matching row still had no method or rule ID. The bundle ran and 81 of 157 tests failed (`tests/test_propose_classify.py:346`, `gate-logs/C4-verify.log:2087`). |
| C3 Change | PASS | Repeat runs refresh eligible pending rows, keep decisions and chosen or rebound matches intact, and refuse invalid inputs before opening or upgrading staging (`src/autobook/cli.py:461`, `src/autobook/staging.py:829`, `tests/test_propose_classify.py:687`, `tests/test_propose_classify.py:996`). |
| C4 Verification (red→green) | PASS | All 157 bundle tests passed after restoring the patch. Frozen CI reports 3,601 tests passed and the container log records 3,613 collected (`gate-logs/C4-verify.log:14`, `gate-logs/C4-ci.log:128`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | PASS | Refreshing a row now invalidates an approval of the old account, split, rule ID, queue reason or first proposal. Each refusal left staging intact in the rerun (`tests/test_propose_classify.py:649`, `tests/test_propose_classify.py:671`). |
| T1 Structure | PASS | Admission and classification share one ledger load and transaction. The classifier uses ledger contracts, and the staging write stays at the caller boundary (`src/autobook/cli.py:502`, `src/autobook/pipeline/disposition.py:138`). |
| T2 Shape | PASS | The threat model covers staging and revision rules, including the confidence exception. The import boundary and redacted patch scan passed (`.oss-scanner/threat_model.md:593`, `gate-logs/T2-threat-model.log:10`, `tests/test_import_boundary.py:33`). |
| T3 Runtime | PASS | A simulated failure on the second classification write rolled back the first write and the new admission. With stderr closed, the CLI still emitted the complete report on stdout (`src/autobook/staging.py:702`, `tests/test_propose_classify.py:1068`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution gate runs the substantive audit at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Decide whether to ship before #232 supplies matching and transfer screening. I confirmed that an already-booked line and both transfer legs could be approved and stayed approved after rerunning `propose`. Confirm merged and closed or rejected prior art by affected path, since the bundle has only the base snapshot (`.oss-scanner/threat_model.md:612`, `brief.md:41`, `brief.md:90`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether the suggested accounts, visible holds and stale-review refusals fit the operator’s attended review workflow. The CLI rerun verified those behaviors on synthetic statements and a synthetic ledger (`tests/test_propose_classify.py:649`, `tests/test_propose_classify.py:1024`). |

I stashed the production changes while keeping the tests in place and reran the three bundle modules with Python 3.13 and the cached Beancount and scikit-learn distributions. The red assertion at `tests/test_propose_classify.py:346` compared `(None, None)` with `("rule", "grocer")`. The patch was restored and matched the supplied diff. The docs validators, import-boundary tests, licence checker tests, spelling check, and Ruff 0.15.0 on changed Python files passed. Frozen CI records Ruff 0.14.2, mypy, and the installed dependency licence check (`gate-logs/C4-ci.log:13`, `gate-logs/C4-ci.log:26`, `gate-logs/C4-ci.log:138`). Docker access was denied in the review sandbox. The frozen container log records the image build and collection (`gate-logs/C4-testenv-collect.log:10`).

The synthetic handover produced three `create` proposals, all displayed as `?`. Saving `a` on them and running `decide` succeeded, and a repeat `propose` kept them approved with the ledger byte-identical. The brief calls for this interim risk to be stated in the PR body (`brief.md:90`).

I checked local history for all 13 affected paths. The target contains one synthetic base commit and no remotes. The brief records a caller search and an open-PR check. The artifacts provide no merged-history or closed/rejected search by file path (`brief.md:41`).

The broader local suite passed 3,480 tests. The sandbox denied loopback binds on all 118 unsuccessful Paperless cases, and Fava was unavailable locally. Frozen CI exercised both modules successfully (`tests/test_paperless.py:237`, `tests/test_paperless.py:789`, `tests/ledger/test_fava.py:43`, `gate-logs/C4-ci.log:54`, `gate-logs/C4-ci.log:95`, `gate-logs/C4-ci.log:128`).

<!-- pdca:leaf-complete -->
