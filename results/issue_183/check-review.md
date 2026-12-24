Review of issue #183, which adds an opt-in SEPA profile that preserves merchant text such as `ARABIC+` in exports with separated fields and strips IBAN-shaped values from glued `IBAN+` or `DEBT+` fields.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The account mapping gives the user control over field boundaries, with measurable criteria for merchant preservation, wrapped redaction and legacy routing. `brief.md:14` `docs/design/architecture/05-building-block-view.md:702` |
| C2 Reproduction (red pre-fix) | PASS | I reproduced `ARA` for `SVWZ+ARABIC+ KAFFEE` and 117 missing-profile failures with the production hunks stashed. The two legacy controls passed. `tests/test_normaliser.py:361` `tests/test_normaliser.py:367` `gate-logs/C4-verify.log:7319` |
| C3 Change | PASS | The opt-in profile loads through the existing account configuration and lets users select the format per export. The verified patch scope is profile data, architecture guidance and normaliser tests. `src/autobook/pipeline/normaliser.py:120` `src/autobook/pipeline/profiles/sepa.toml:6` `tests/test_normaliser.py:379` |
| C4 Verification (red→green) | PASS | The independent run went from 117 failures to 473 passes. Frozen logs show 3,144 full-suite passes, successful CI sessions and 3,156 container-collected tests. `gate-logs/C4-verify.log:7321` `gate-logs/C4-ci.log:116` `gate-logs/C4-ci.log:146` `gate-logs/C4-testenv-collect.log:41` |
| C5 Causal adequacy | PASS | The account selects the field boundary that prevents the tag-suffix misread. Reintroducing legacy boundaries or weakening the IBAN-shaped field rule made the corresponding behavior tests fail. `src/autobook/pipeline/profiles/sepa-separated.toml:24` `src/autobook/pipeline/profiles/sepa-separated.toml:47` `tests/test_normaliser.py:395` `tests/test_normaliser.py:497` |
| T1 Structure | PASS | The existing TOML profile mechanism carries the format distinction and shares the default cleanup rules, keeping the per-account behavior within the normaliser's established configuration boundary. `src/autobook/pipeline/normaliser.py:128` `src/autobook/pipeline/profiles/sepa-separated.toml:15` |
| T2 Shape | PASS | Synthetic tests exercise tag boundaries, wrapped values, and the role of the next field, including privacy-sensitive drops. The configured threat-model path scan passed and the independent patch secret scan found no leaks. `tests/test_normaliser.py:453` `tests/test_normaliser.py:506` `gate-logs/T2-threat-model.log:10` |
| T3 Runtime | PASS | The patched loader preserved tokens and profile routing for 12 legacy account/memo pairs, and the opt-in account retained `ARABIC+ KAFFEE`. The package addition changed the global version as designed. `src/autobook/pipeline/normaliser.py:105` `src/autobook/pipeline/normaliser.py:350` |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution gate runs the substantive audit at publish. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN | Confirm whether the prior-art search covers all affected paths, including the architecture chapter and normaliser tests — the brief records merged and closed work for `profiles/` and `normaliser.py`, while the supplied target contains a single snapshot commit. `brief.md:36` `docs/design/architecture/05-building-block-view.md:691` `tests/test_normaliser.py:367` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm the intended exports separate their fields and accept the documented wrong-mapping limits after a backtest with the new global version — synthetic cases establish rule behavior while sign-off depends on the user's actual exports and classification results. `docs/design/architecture/05-building-block-view.md:702` `docs/design/architecture/05-building-block-view.md:722` `docs/design/architecture/05-building-block-view.md:783` |

### Verification details

- The red leg ran with the production hunks stashed and the added tests present. Stash pop restored the patch, and a reverse apply check confirmed that the supplied diff matched the restored tree.
- The legacy-pattern substitution failed all 45 suffix-preservation cases. Removing the IBAN-shaped field rule failed all 14 targeted redaction cases. Limiting it to one unbroken alphanumeric run failed 10 of those 14, including adjacent fields and whitespace after the plus. `tests/test_normaliser.py:393` `tests/test_normaliser.py:477`
- The local Nox run passed spelling and documentation. Dependency installation was unavailable for formatting, lint, type, test and licence sessions. Docker socket access was denied. The corresponding frozen logs record successful host sessions and collection. Those host results support C4. `gate-logs/C4-ci.log:146` `gate-logs/C4-testenv-collect.log:41`

### Fitness-to-purpose sign-off

Inspect representative original memos locally for the accounts that would opt in. Check that the exporter places a separator before tags, and compare the retained merchant text and redacted fields with the synthetic behavior exercised at Check. Use the existing `sepa` mapping for accounts whose exports glue tags or whose format is unknown. Then run the rolling-origin backtest with the installed patched build, the intended account mapping, the local corpus and chart of accounts, and the existing thresholds. Review coverage and precision against the prior report and record whether they are acceptable for the new version. `docs/design/architecture/05-building-block-view.md:702` `docs/design/architecture/05-building-block-view.md:783` `src/autobook/pipeline/trial.py:881`

```bash
autobook trial backtest --corpus "$CORPUS_JSON" --coa "$COA_JSON" \
  --normaliser-dir "$NORMALISER_DIR" --out "$REPORT_JSON" \
  --max-distance "$MAX_DISTANCE" --min-margin "$MIN_MARGIN"
```

<!-- pdca:leaf-complete -->
