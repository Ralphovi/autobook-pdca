Review `autobook propose` classifying pending statement rows with rules and optional kNN, and rejecting approvals from stale saved reviews when a proposal changes.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines observable staging, refusal, and stale-review outcomes and bounds the change to classification before the matching work in #232 (`brief.md:9`, `brief.md:29`). |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, the rule test reached staging and found `(None, None)` for method and rule ID, reproducing the missing proposal (`tests/test_propose_classify.py:375`, `gate-logs/C4-verify.log:29`). |
| C3 Change | PASS | Eligible pending rows are classified against the same ledger load used for admission, with decided rows and human-selected matches protected (`src/autobook/cli.py:502`, `src/autobook/staging.py:829`, `tests/test_propose_classify.py:903`). |
| C4 Verification (red→green) | PASS | The independent run reproduced 140 failures of 215 before the fix and all 215 passing with the patch restored. Frozen CI and image collection both passed (`gate-logs/C4-verify.log:4400`, `gate-logs/C4-ci.log:159`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | PASS | The change fills the previously missing proposals, and end-to-end tests show that an older review cannot approve a changed account, split, rule ID, queue reason, or first proposal (`src/autobook/staging.py:1264`, `tests/test_propose_classify.py:818`, `tests/test_propose_classify.py:887`). |
| T1 Structure | PASS | The pipeline consumes the reader's contracts, and the staging write preserves decision columns, keeping classification within the existing ledger and approval boundaries (`src/autobook/pipeline/disposition.py:138`, `src/autobook/staging.py:1245`). |
| T2 Shape | PASS | The threat model records the approval fields, the confidence exception, and the input-refusal boundary. The local diff check confirmed the paths named by the gate (`.oss-scanner/threat_model.md:593`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | A forced staging write failure rolled admission back, invalid inputs left legacy stores untouched, and the closed-stderr subprocess produced the complete report (`tests/test_propose_classify.py:874`, `tests/test_propose_classify.py:1323`, `tests/test_propose_classify.py:1406`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The gate deferred the audit to its required rerun at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm prior art by affected file path before sign-off — the supplied target has one synthetic base commit, and the brief's no-open-PR note leaves merged and closed or rejected work unverified (`brief.md:41`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether to accept the interim approval workflow before #232 supplies ledger matching and transfer pairing — an already-booked line appeared as an open `create`, and its approval survived another `propose` run (`.oss-scanner/threat_model.md:612`). |

### Evidence and sign-off context

- The target matched the supplied patch and passed a reverse-apply check after stash restoration. Local Python 3.13 collection found 3,671 tests with the optional Fava module skipped. Docker socket access was denied locally. The frozen Docker-image log shows the image build and 3,671 tests collected (`gate-logs/C4-testenv-collect.log:10`, `gate-logs/C4-testenv-collect.log:41`).
- The broader local run passed 3,538 tests. The one failure and 117 setup errors were in Paperless tests denied loopback sockets. Two targeted controls reproduced both forms of denial on the base (`tests/test_paperless.py:116`, `tests/test_paperless.py:788`). Frozen CI passed 3,659 tests (`gate-logs/C4-ci.log:129`).
- Locally, the repository's docs, spelling, and licence checks passed. The locally available Ruff was newer than the CI pin and reported diagnostics on existing code. The pinned formatting and lint checks and the type check passed in frozen CI (`gate-logs/C4-ci.log:12`, `gate-logs/C4-ci.log:18`, `gate-logs/C4-ci.log:24`).
- I queried local Git history for all 13 affected paths. It returned only the synthetic base commit, with no configured remote. The artifact bundle carries no affected-path evidence for closed or rejected work.
- In a synthetic ledger I booked the same dated payment in advance, ran `propose`, saw `? Expenses:Food` in `review-file`, and marked it `a`. `decide` returned 0. Another `propose` after changing the rule target preserved the approved row, and the ledger bytes stayed identical. The publish description should disclose the interim risk for existing bookings and both sides of own-account transfers, as the brief requires (`brief.md:90`).

<!-- pdca:leaf-complete -->
