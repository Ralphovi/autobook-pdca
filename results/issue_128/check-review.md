Review issue #128’s FX-leg gate for proposals, ledger matches, and saved review decisions.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm that same-currency counterpart protection belongs in this slice and that cross-currency counterpart screening, apply-time enforcement, and candidate confirmation can ship later — that determines when #128 is complete. `brief.md:40`, `docs/design/proposals/draft/0005-beancount-ledger.md:1251` |
| C2 Reproduction (red pre-fix) | PASS | With the production patch stashed, a deciding EUR-to-GBP rule queued the line, and `decide` returned 0 for a typed-over FX leg that should refuse the file. `tests/test_fx_gate.py:281`, `tests/test_fx_gate.py:1901` |
| C3 Change | NEEDS-HUMAN | Decide whether to ship the stricter treatment of accounts whose `open` names no currency — an existing entry can lose its automatic match, and a saved account edit can stay pending while the next review shows the original proposal. `src/autobook/pipeline/disposition.py:311`, `src/autobook/pipeline/decide.py:617`, `brief.md:125` |
| C4 Verification (red→green) | PASS | Re-ran the 1,599 bundle tests with 346 failures on the base and all 1,599 passing after restoration. The frozen logs substantiate the full nox gate and collection of 4,173 tests in the test image. `gate-logs/C4-verify.log:11247`, `gate-logs/C4-ci.log:166`, `gate-logs/C4-testenv-collect.log:41` |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Keep a hand-booked FX line out of scope when an unrelated same-amount transfer is approved — the patched CLI labeled the exact conversion `pending transfer` and suppressed its “check before booking” count. `src/autobook/pipeline/disposition.py:828`, `src/autobook/pipeline/disposition.py:508`, `src/autobook/staging.py:1553` |
| T1 Structure | PASS | Proposal and review decisions share an exact net-movement check, and the additive schema preserves saved reviews in the one-currency compatibility test. `src/autobook/pipeline/fx_gate.py:113`, `src/autobook/staging.py:294`, `tests/test_fx_gate.py:2645` |
| T2 Shape | PASS | The threat model covers changed approvals and possible duplicate bookings, and the frozen scanner confirms it was updated alongside the affected pipeline and staging paths. `.oss-scanner/threat_model.md:631`, `.oss-scanner/threat_model.md:742`, `gate-logs/T2-threat-model.log:10` |
| T3 Runtime | PASS | The matching retry drops at least one candidate row per retry. A fresh decision-module import loaded none of Beancount, NumPy, or scikit-learn, and all 19 import-boundary tests passed. `src/autobook/pipeline/disposition.py:623`, `tests/test_import_boundary.py:46` |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The gate deferred the audit to its required publish run. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN | Confirm the prior-art search covered all affected paths in merged history and closed or rejected work — the brief records five paths, and the available target has one synthetic commit and no remote. `brief.md:56` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether operators can work with an aggregate count until #299 — the review file gives them no row-level way to identify or confirm the excluded lines. `src/autobook/staging.py:1536`, `src/autobook/cli.py:510`, `brief.md:123` |

### Reproduced finding

Stage an A debit of EUR 10 that a deciding rule points at GBP source G and an unrelated B credit of EUR 10, with a rule pointing the credit at A. Approve B’s credit in the review, record A’s exact EUR-to-GBP conversion in the synthetic ledger, and run `propose` again. The CLI leaves B’s approval in place and changes A’s disposition to `queue` with `pending transfer` and `match_held=1`. Standard error is empty. Success criterion 7 calls for A to stay `out_of_scope` after the search finds the hand-booked entry. The existing two-line test supplies a second eligible debit, so it leaves the exact conversion alone without exercising this fallback. `brief.md:23`, `tests/test_fx_gate.py:1528`. The independent CLI reproduction is in `review_probe.py`.

### Verification details

- The independent comparison used pytest on Python 3.13 with cached runtime packages. The patch was restored and passed the reverse-apply and whitespace checks. All six in-memory mutations covering the five carry-forward test requirements failed their targeted tests.
- Re-ran nox docs and spelling, the import-boundary tests, the licence checker’s unit tests, and host collection. The host collected 4,173 tests with the optional Fava module skipped. Docker socket access was unavailable. The frozen test-image log records the image build and collection, and the frozen nox log records all eight successful sessions, including 4,161 passing tests. The available Ruff 0.15.0 reported formatting and lint differences that were also present on the base. The frozen gate used the repository’s pinned Ruff 0.14.2 and passed both checks. `gate-logs/C4-testenv-collect.log:10`, `gate-logs/C4-ci.log:15`, `gate-logs/C4-ci.log:136`, `gate-logs/C4-ci.log:166`

<!-- pdca:leaf-complete -->
