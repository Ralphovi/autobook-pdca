Review of #320, which makes `autobook propose` find existing ledger bookings, pair staged transfers, and screen remaining creates for duplicate transfers.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines observable staging and review outcomes for the duplicate-booking defect, including the folded prerequisite base, unchanged user decisions, and rollback on a refused read (`brief.md:9`, `brief.md:24`, `brief.md:25`). |
| C2 Reproduction (red pre-fix) | PASS | With the fix stashed and both test files retained, 41 of 189 tests failed on the folded base, including the hand-booked line that remained a create (`tests/test_propose_correlate.py:252`, `gate-logs/C4-verify.log:1288`). |
| C3 Change | PASS | The patch stays within proposal-time disposition, staging and review output, using one ledger load and leaving the ledger reader, writer and review-file specification outside the diff (`src/autobook/cli.py:524`, `src/autobook/pipeline/correlator.py:1`). |
| C4 Verification (red→green) | PASS | The independent Python 3.13 run reproduced 41 failures before the fix and all 189 passing after restoration. The frozen Python 3.14 nox gate and container collection also passed (`gate-logs/C4-verify.log:1290`, `gate-logs/C4-ci.log:162`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | PASS | Source-account claims let both sides find one ledger entry, and the staged pairing protects a saved approval even when the pending side would otherwise be kept. The patch addresses both duplicate paths directly (`src/autobook/pipeline/correlator.py:196`, `src/autobook/pipeline/disposition.py:447`, `tests/test_propose_correlate.py:675`). |
| T1 Structure | PASS | The CLI owns the stage transaction and hands the pipeline a contract callback across the ledger boundary, so admission and disposition can roll back together (`src/autobook/cli.py:524`, `src/autobook/pipeline/disposition.py:174`). |
| T2 Shape | PASS | The threat model covers the activated duplicate-booking controls and the interim review warning. The warning names no entry, and the path-touch gate recorded the update (`.oss-scanner/threat_model.md:365`, `src/autobook/pipeline/review_file.py:91`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | CLI tests exercised search and screen refusals, verified zero staging changes and redacted stderr, and confirmed that an unexpected error propagates with rollback (`tests/test_propose_correlate.py:853`, `tests/test_propose_correlate.py:870`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution gate deferred its substantive audit to publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Add a CLI regression for a booked entry visible only in an unimported destination account — disabling destination screening left all 189 bundle tests green and let the probe propose a second create (`src/autobook/pipeline/disposition.py:512`, `tests/test_propose_correlate.py:569`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Sign off on the per-account match and transfer protections for this release — the review warning is the only protection against a typed-over approval of an existing match until candidate confirmation and apply rechecking land. Confirm prerequisite merge order before landing (`src/autobook/pipeline/correlator.py:196`, `docs/design/architecture/05-building-block-view.md:1680`, `brief.md:28`). |

### Probe evidence

- With synthetic statements, I staged a 105.00 debit from B as applied and booked it into an unimported asset account. I then proposed a 98.00 debit from A whose rule targets that asset account. The patch queued it as `transfer amounts disagree` and retained its destination. With only destination screening disabled in memory, the same probe returned `create` and the 189 shipped tests still passed. The target source was restored and matched the supplied patch.
- A separate two-statement probe matched both sides of a hand-written transfer to the same entry, produced two source-account claims and left no reservation. The shipped match test also exercised `review-file` through the CLI and found the warning immediately above the `?` row. A further CLI probe typed over the warned match and marked it `a`. `decide` recorded the approval and the ledger bytes stayed the same.

### Gate evidence and host limits

- Host collection found 3,808 tests, matching the frozen container collection. The 486 related correlator, review, decision and import-boundary tests passed. The local docs and spelling checks passed, and the cached Ruff version passed on all seven changed Python files. The frozen gate is the evidence for the pinned formatting and lint versions, type and licence checks, and Docker collection.
- The broad local non-live run passed 3,675 tests and skipped Fava, which was absent locally. The sandbox denied loopback sockets to the remaining Paperless cases. The frozen nox gate exercised the full non-live suite and passed all 3,796 selected tests (`gate-logs/C4-ci.log:132`). The sandbox also denied access to the Docker socket. The brief declares no external dependency for the proposal change (`brief.md:33`).

### Prior art and ordering

- I checked changed file paths against merged PRs for the correlator, staging, CLI, review renderer and accompanying docs, then searched for closed unmerged work by path and by proposal behavior. The merged work supplied the primitives. The searches surfaced no abandoned equivalent. The new CLI correlation test is absent from the bundled base. [Review renderer #213](https://github.com/Ralphovi/autobook/pull/213), [existing search #311](https://github.com/Ralphovi/autobook/pull/311), [transfer pairing #312](https://github.com/Ralphovi/autobook/pull/312), [booked-transfer screen #314](https://github.com/Ralphovi/autobook/pull/314)
- The supplied base contains both prerequisite changes. Their upstream PRs were still open drafts at review, so the verified result applies to the folded base. [Bookmark and calendar handling #324](https://github.com/Ralphovi/autobook/pull/324), [proposal classification #325](https://github.com/Ralphovi/autobook/pull/325)

<!-- pdca:leaf-complete -->
