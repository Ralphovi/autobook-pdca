# Check gates — issue_195

**Overall (gating): pass**

The Check 5/5/1: 5 correctness · 5 conformance · 1 validation.

## Correctness (5)

| Check | Result | Oracle | Rule | Evidence | Gating |
|---|---|---|---|---|---|
| C1 Spec | none | brief.md | — | — | no |
| C2 Reproduction (red pre-fix) | none | (no gate configured) | — | — | no |
| C3 Change | none | patch.diff | — | — | no |
| C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs) | pass | ./engine/nox.sh gate | C4-ci | nox > * docs: success, took a second | yes |
| C4 fix verified: bundle test red pre-fix, green post-fix (pytest) | unverifiable | ./engine/scripts/run-verify.sh | C4-verify | 0 tests ran with the fix applied (pytest exit 1), so the green leg asserted nothing — the test is skipped, deselected (a | yes |
| C4 test environment imports every test module (pytest --collect-only) | pass | ./engine/scripts/check-testenv-collect.sh | C4-testenv-collect | PASS — the test environment imports every test module | yes |
| C5 Causal adequacy | none | reviewer + human sign-off | — | — | no |

## Conformance (5)

| Check | Result | Oracle | Rule | Evidence | Gating |
|---|---|---|---|---|---|
| T1 Structure | none | (no gate configured) | — | — | no |
| T2 security-relevant change also updates the threat model | unverifiable | ./engine/scripts/check-threat-model-touch.sh | T2-threat-model | security-relevant paths changed without a threat-model update: docs/design/architecture/14-threat-model.md — decide at s | no |
| T3 Runtime | none | (no gate configured) | — | — | no |
| T4 PR body has a user-impact opener + tracker id in both artifacts | deferred | ./scripts/pdca contribcheck | T4-contribution | pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish | yes |
| T5 Judgment | none | reviewer + human sign-off | — | — | no |

## Validation (1)

| Check | Result | Oracle | Rule | Evidence | Gating |
|---|---|---|---|---|---|
| Validation — fitness-to-purpose | none | human at sign-off | — | — | no |
