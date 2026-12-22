Review issue #171’s OFX refusal scan for linear work and correct card issuer attribution across top-level bodies.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The exact holds, hash-call ceiling, and top-level sign-on boundary give observable criteria for the two defects. `brief.md:8`, `brief.md:10` |
| C2 Reproduction (red pre-fix) | PASS | With the parser change stashed, CPython 3.13 reproduced the wrong issuer hold, missing balance-conflict hold, and 1,001,000 balance hashes. `tests/test_admission.py:2783`, `tests/test_ofx.py:1940` |
| C3 Change | PASS | The production edits stay within the OFX reader, where the hold entries originate, and the admission tests use synthetic statements. `src/autobook/pipeline/statement_source.py:1165`, `tests/test_admission.py:2765` |
| C4 Verification (red→green) | PASS | The planned regressions ran without skips on genuine CPython 3.13.17. The two-file rerun went from 7 failed of 661 to 661 passed after restoring the parser change. `tests/test_admission.py:2783`, `tests/test_ofx.py:1940`, `gate-logs/C4-verify.log:186` |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Preserve readable issuer evidence through depth pruning and account for issuer comparison in the linear-work bound. The second-body admission check missed a balance-conflict hold, and the issuer comparison can still do work proportional to account count times common-prefix length. `src/autobook/pipeline/statement_source.py:946`, `src/autobook/pipeline/statement_source.py:1393`, `src/autobook/pipeline/admission.py:445` |
| T1 Structure | PASS | Callers retain the same frozen `Scanned` value contract and receive distinct hold entries in encounter order. `src/autobook/pipeline/statement_source.py:413`, `src/autobook/pipeline/statement_source.py:1181`, `src/autobook/pipeline/statement_source.py:1210` |
| T2 Shape | PASS | The required threat-model update is present and covers both issuer provenance and the source of the balance-hashing cost. `.oss-scanner/threat_model.md:137`, `.oss-scanner/threat_model.md:171`, `gate-logs/T2-threat-model.log:10` |
| T3 Runtime | FAIL | Comparing issuer text for every account in a shared entry makes the scan’s work proportional to account count times common-prefix length. `src/autobook/pipeline/statement_source.py:1204`, `src/autobook/pipeline/statement_source.py:1393` |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution gate runs its substantive audit at publish. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN | Confirm prior art by affected path in merged history and closed or rejected work. The brief records searches for the production paths, and the single-commit snapshot leaves the changed tests and threat model unverified. `brief.md:21` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide at sign-off whether refused statements provide enough evidence to hold the correct card account across malformed-body boundaries. An unscoped correction hold leaves the admitted balance conflict unrecorded. `brief.md:26`, `src/autobook/pipeline/admission.py:441` |

### Implementation findings

- **Depth pruning can discard a readable issuer in a later body.** The same malformed body produced both issuer-specific holds in position one. After an empty top-level OFX body, it produced only a correction hold whose card identity had null issuer fields. Both calls refused the file. The parser marks later-body sign-on levels idle, so pruning can discard `SONRS` before its direct `FI` is read. The issuer needs to survive that pruning while the account, balance, and marker recovery covered by the existing deep-body cases is preserved. `src/autobook/pipeline/statement_source.py:935`, `src/autobook/pipeline/statement_source.py:946`, `src/autobook/pipeline/statement_source.py:975`, `tests/test_ofx.py:1855`
- **Issuer equality still repeats across accounts.** Instrumenting only issuer-text equality during the scan counted 3 comparisons with 3 accounts and 7 with 7 accounts in two bodies sharing the same statement data. Each comparison can traverse the same issuer prefix, even though the sign-on specifies each issuer once. Establish issuer equivalence outside the account loop to keep that path proportional to input size. `src/autobook/pipeline/statement_source.py:1202`, `src/autobook/pipeline/statement_source.py:1205`, `src/autobook/pipeline/statement_source.py:1393`

### Gate evidence

The target matched the bundle, and the patch was restored after the rerun. The independent hash count was 2,000 at 1,000 accounts and balances and 4,000 at 2,000. Docs, typos, and 19 import-boundary tests passed locally. Local collection found 2,934 tests with the optional Fava module skipped. Docker access was unavailable in the reviewer sandbox. The frozen container log records 2,934 collected, and the full nox log records 2,922 tests passed and success for the format, lint, type, licence, spelling, and docs sessions. `gate-logs/C4-testenv-collect.log:41`, `gate-logs/C4-ci.log:113`, `gate-logs/C4-ci.log:143`

<!-- pdca:leaf-complete -->
