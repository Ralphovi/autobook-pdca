# Check gates — issue_169

**Overall (gating): unverifiable** (1 gating row unverifiable: C4-verify; 1 gating row deferred: T4-contribution)

The Check 5/5/1: 5 correctness · 5 conformance · 1 validation.

## Correctness (5)

| Check | Result | Oracle | Rule | Evidence | Gating |
|---|---|---|---|---|---|
| C1 Spec | none | brief.md | — | — | no |
| C2 Reproduction (red pre-fix) | none | (no gate configured) | — | — | no |
| C3 Change | none | patch.diff | — | — | no |
| C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs) | pass | ./engine/nox.sh gate | C4-ci | nox > * docs: success, took 2 seconds | yes |
| C4 fix verified: bundle test red pre-fix, green post-fix (pytest) | unverifiable | ./engine/scripts/run-verify.sh | C4-verify | patch ships no test (changed: docs/design/architecture/06-runtime-view.md docs/design/architecture/diagrams/booking-run- | yes |
| C4 test environment imports every test module (pytest --collect-only) | pass | ./engine/scripts/check-testenv-collect.sh | C4-testenv-collect | the patch changes no dependency, test module or testenv/ file — nothing to check | yes |
| C5 Causal adequacy | none | reviewer + human sign-off | — | — | no |

## Conformance (5)

| Check | Result | Oracle | Rule | Evidence | Gating |
|---|---|---|---|---|---|
| T1 Structure | none | (no gate configured) | — | — | no |
| T2 security-relevant change also updates the threat model | pass | ./engine/scripts/check-threat-model-touch.sh | T2-threat-model | no security-relevant path touched | no |
| T3 Runtime | none | (no gate configured) | — | — | no |
| T4 PR body has a user-impact opener + tracker id in both artifacts | deferred | ./scripts/pdca contribcheck | T4-contribution | pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish | yes |
| T5 Judgment | none | reviewer + human sign-off | — | — | no |

## Validation (1)

| Check | Result | Oracle | Rule | Evidence | Gating |
|---|---|---|---|---|---|
| Validation — fitness-to-purpose | none | human at sign-off | — | — | no |
