Review issue #29’s read-only linkage backtest and CLI for measuring how many rolling-origin kNN abstentions gain a bill.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm prior art by all affected paths before sign-off. The brief records path history for `trial.py` and `test_linkage.py` and a repository-wide closed-PR check. The supplied target has one synthetic commit and no remote or PR refs, so merged and closed/rejected work cannot be independently checked by path. `brief.md:91` |
| C2 Reproduction (red pre-fix) | PASS | With tracked production changes stashed and the added tests retained, all 33 linkage cases ran and failed with zero setup or collection errors. The required-flag case checks the linkage-specific argparse refusal. `tests/test_linkage.py:570`, `gate-logs/C4-verify.log:4130` |
| C3 Change | NEEDS-HUMAN | Decide whether to extend atomic replacement to the existing `backtest` CLI. Both versions returned 0 for a symlinked `--out`, but the patched version replaced the link and left its destination stale. `src/autobook/pipeline/trial.py:800`, `src/autobook/pipeline/trial.py:880`, `brief.md:28` |
| C4 Verification (red→green) | PASS | Restoring the patch passed all 33 linkage and 21 unchanged backtest tests. The frozen CI log records 741 passes and the Docker log records 761 collected tests. `gate-logs/C4-verify.log:10`, `gate-logs/C4-ci.log:71`, `gate-logs/C4-testenv-collect.log:41` |
| C5 Causal adequacy | PASS | The planted cases distinguish a later-month pair, same-month association leakage, and future association leakage from the intended month-by-month result. The all-month association numbers are labelled as an upper bound. `tests/test_linkage.py:248`, `tests/test_linkage.py:291`, `src/autobook/pipeline/trial.py:583`, `src/autobook/pipeline/trial.py:646` |
| T1 Structure | PASS | The synthetic fixture exercises the public report and CLI while keeping the new names out of collection and fixture setup. The planted assertions independently check the full report. `tests/test_linkage.py:72`, `tests/test_linkage.py:183`, `tests/test_linkage.py:209` |
| T2 Shape | PASS | The threat model covers the new CLI caller, read-only client and aggregate output. The synthetic privacy test checks the serialized report for input identifiers and values, and the unchanged import-boundary tests passed. `target/.oss-scanner/threat_model.md:76`, `tests/test_linkage.py:335`, `gate-logs/T2-threat-model.log:10` |
| T3 Runtime | PASS | The synthetic CLI wrote the expected JSON and preserved an existing linkage report when a 64-byte file limit forced a partial write. The test also checks that no temporary report remains. `tests/test_linkage.py:425`, `tests/test_linkage.py:445` |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution gate runs its substantive audit at publish. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN [impl] | Reject a deterministically unusable output path before credential handling. With a filename one byte beyond the filesystem limit and a writable parent, linkage called both credential lookup and client construction before returning 2. `src/autobook/pipeline/trial.py:779`, `src/autobook/pipeline/trial.py:827`, `tests/test_linkage.py:635` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether the real corpus shows enough residual benefit to proceed with proposal 0002. The CLI evidence uses a fake reader and stubbed Secret Service lookup, so the real paperless-ngx visibility and the live `secret-tool` path remain for the attended run. `tests/test_linkage.py:400`, `docs/design/architecture/09-build-order-and-roadmap.md:47` |

### Verification details

- The supplied target matched the patch, and the patch was restored after the reruns. The linkage, backtest, matcher and import-boundary tests passed together (99 tests). Ruff formatting and lint, mypy, spelling, the documentation checks and the runtime licence scanner passed locally.
- The sandbox denied AF_INET sockets in 100 existing paperless cases during the broader host rerun, leaving 641 passes. It also denied Docker daemon access. The frozen CI log shows the paperless module passed in the full host suite, and the Docker log shows successful collection in the built image. The Docker gate exercised imports. `tests/test_paperless.py:115`, `gate-logs/C4-ci.log:62`, `gate-logs/C4-ci.log:71`, `gate-logs/C4-testenv-collect.log:10`, `gate-logs/C4-testenv-collect.log:41`
- The `backtest` output probe used an empty valid corpus and `report.json` symlinked to a file containing `{}`. Before the patch the symlink remained and its target held the report. With the patch the symlink became a regular file and its original target retained `{}`. The overlong-filename probe used the synthetic corpus and fake reader, observed `lookup` and `client` in that order, then exit 2 with no report. `src/autobook/pipeline/trial.py:800`, `src/autobook/pipeline/trial.py:827`, `tests/test_linkage.py:400`

### Attended validation

From the installed checkout, set the shell variables below to the single-currency corpus export, explicit thresholds and window, and the intended paperless-ngx configuration. Use the Secret Service entry for `service=autobook` and that base URL without a trailing slash. Add `--credit-note-type "$CREDIT_NOTE_TYPE"` when configured. `src/autobook/pipeline/paperless.py:373`, `docs/design/architecture/06-runtime-view.md:455`

```bash
python -m autobook.pipeline.trial linkage \
  --corpus "$CORPUS" --out "$REPORT" \
  --max-distance "$MAX_DISTANCE" --min-margin "$MIN_MARGIN" \
  --currency "$CURRENCY" --before-days "$BEFORE_DAYS" --after-days "$AFTER_DAYS" \
  --paperless-url "$PAPERLESS_URL" --bill-type "$BILL_TYPE" --total-field "$TOTAL_FIELD"
```

Check that the report contains only the expected aggregates, review skip counts and the visibility probe against the intended account access, then assess `residual.paired / residual.abstained` when there are abstentions. Use the earlier-month agreement split when deciding whether the measured share justifies proceeding. `docs/design/architecture/05-building-block-view.md:904`, `docs/design/proposals/draft/0002-document-driven-booking-via-paperless.md:562`

<!-- pdca:leaf-complete -->
