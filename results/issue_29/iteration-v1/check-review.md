Review issue #29’s read-only linkage backtest and CLI for measuring how many rolling-origin kNN abstentions gain a bill pair.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | D2 has a falsifiable synthetic target for bill reuse, historical association agreement, and report privacy. The decision on real data is reserved for sign-off. `brief.md:10`, `docs/design/proposals/draft/0002-document-driven-booking-via-paperless.md:562` |
| C2 Reproduction (red pre-fix) | PASS | Stashing both production changes while keeping the new test module made all 27 tests fail in their bodies. The reverted CLI rejected `linkage` as an invalid choice. `tests/test_linkage.py:207`, `tests/test_linkage.py:529`, `gate-logs/C4-verify.log:3215` |
| C3 Change | PASS | The matcher change supports installations without a credit-note type, which the CLI must accept. The reader and existing backtest tests are untouched, and the change fits the agreed scope. `src/autobook/pipeline/bill_matcher.py:208`, `tests/test_linkage.py:437` |
| C4 Verification (red→green) | PASS | Restoring the patch passed 396 focused tests, including all 27 linkage and 21 unchanged backtest tests. Frozen CI passed 735 tests and Docker collected 755. `gate-logs/C4-ci.log:71`, `gate-logs/C4-testenv-collect.log:41` |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Make failure leave the report destination intact. With a 64-byte file-size limit, `linkage` returned 2 and replaced an existing valid report with truncated JSON. `src/autobook/pipeline/trial.py:837` |
| T1 Structure | PASS | Shared month and history logic keeps linkage and the existing backtest on the same calendar boundaries, including empty months. `src/autobook/pipeline/trial.py:188`, `tests/test_linkage.py:277`, `tests/test_linkage.py:307` |
| T2 Shape | NEEDS-HUMAN | Decide whether the threat model needs to cover the first CLI caller and the local aggregate report. The scanner flagged the matcher and the model still says the matcher and client have no callers. `.oss-scanner/threat_model.md:32`, `.oss-scanner/threat_model.md:61`, `gate-logs/T2-threat-model.log:10` |
| T3 Runtime | PASS | The exercised matching path consumes a shared bill in the earlier month, views associations only after their month ends, and exposes aggregate data. The live-transport evidence available here is the frozen CI run. `tests/test_linkage.py:246`, `tests/test_linkage.py:289`, `tests/test_linkage.py:333`, `gate-logs/C4-ci.log:62` |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution gate runs its substantive audit at publish. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN [impl] | Finish local input checks before credential work. A query-bearing URL reaches the lookup entry point, and a missing output parent reaches both lookup and client construction. The unreachable test bypasses real URL validation. `src/autobook/pipeline/trial.py:792`, `src/autobook/pipeline/trial.py:839`, `tests/test_linkage.py:471` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide after the attended D0 checks and real single-currency run whether the observed residual share justifies advancing proposal 0002. The synthetic tests exercise kNN abstentions as a proxy and do not exercise the operator’s paperless-ngx permissions or Secret Service. `docs/design/architecture/09-build-order-and-roadmap.md:47`, `docs/design/proposals/draft/0002-document-driven-booking-via-paperless.md:569` |

### Evidence and sign-off

- Local nox formatting, lint, types, licences, spelling, and docs passed. The full local test leg passed 635 tests. Loopback socket creation raised `PermissionError` in one test and 99 test setups. Docker daemon access was denied locally. The frozen logs show the full host suite and Docker collection passed in the gate environment, with one host GnuCash test skipped. `gate-logs/C4-ci.log:43`, `gate-logs/C4-ci.log:69`, `gate-logs/C4-testenv-collect.log:10`, `tests/test_paperless.py:115`
- For C5, I used the planted corpus and fake reader, seeded `--out` with valid JSON, and applied a process file-size limit only for the report write. For T5, the real URL validator refused before launching `secret-tool`, and a separate missing-directory probe with credential and client spies recorded both calls before the output error. Both probes returned a value-free error and exit 2. A valid URL can exercise the unreachable case while the injected exception text still carries a private path and query for the redaction assertion. `src/autobook/pipeline/paperless.py:355`, `src/autobook/pipeline/paperless.py:370`, `tests/test_linkage.py:464`
- Prior art was checked by affected path against merged PR #52 and the comparison from its commit to `main`. The comparison names all three architecture docs among the net changes and none of the three changed Python paths. The original trial path is in #52, and the matcher is in the open #28 prerequisite. The closed-unmerged PR search and closed linkage-backtest issue search returned no matches. [Backtest PR #52](https://github.com/Ralphovi/autobook/pull/52), [comparison to main](https://github.com/Ralphovi/autobook/compare/66b0732...main), [reader PR #147](https://github.com/Ralphovi/autobook/pull/147), [matcher PR #148](https://github.com/Ralphovi/autobook/pull/148)
- For fitness-to-purpose, run the following command attended with the real corpus export, a configured Secret Service entry, and the intended read-only Paperless user. Repeat `--bill-type` as needed and supply `--credit-note-type` where configured. Check the visibility probe against the D0 permissions expectation. Use `residual.paired / residual.abstained` together with the four-way split to judge whether the historic matches offer enough usable evidence to advance D2. `docs/design/architecture/06-runtime-view.md:453`, `docs/design/proposals/draft/0002-document-driven-booking-via-paperless.md:562`

```sh
python -m autobook.pipeline.trial linkage \
  --corpus "$CORPUS_JSON" --out "$REPORT_JSON" \
  --max-distance "$MAX_DISTANCE" --min-margin "$MIN_MARGIN" \
  --currency "$CURRENCY" --before-days "$BEFORE_DAYS" --after-days "$AFTER_DAYS" \
  --paperless-url "$PAPERLESS_URL" --bill-type "$BILL_TYPE" --total-field "$TOTAL_FIELD"
```

<!-- pdca:leaf-complete -->
