Issue #246 adds `autobook rules accept` to apply human decisions on mined candidates and recover consistently when a rules-file append or its staging transaction fails.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | A7 and A8 define when to preserve an editor save, when a retry may record a rule already on disk, and when an existing acceptance must refuse replay. `brief.md:57` `brief.md:118` |
| C2 Reproduction (red pre-fix) | PASS | With the production patch stashed and the bundle tests retained, 241 of 696 tests failed, including the missing accept command and the staging schema check. `tests/test_rules_accept.py:1830` `gate-logs/C4-verify.log:10905` |
| C3 Change | PASS | The patch confines adoption to the explicit candidate hand-back and applies prior decisions when mining again, preserving the approval boundary and the existing scoring criteria. `src/autobook/cli.py:573` `src/autobook/pipeline/trial.py:1238` |
| C4 Verification (red→green) | PASS | After restoring the patch, all 696 bundle tests passed locally. The frozen logs show all eight CI sessions passing and 2,867 tests collected in the test image. `gate-logs/C4-verify.log:10907` `gate-logs/C4-ci.log:141` `gate-logs/C4-testenv-collect.log:41` |
| C5 Causal adequacy | NEEDS-HUMAN | Decide whether moving signal registration to the CLI entry point can remove the writer's main-thread guard, which silently skips recovery handlers for worker-thread calls. `src/autobook/pipeline/rule_accept.py:382` `src/autobook/pipeline/rule_accept.py:513` |
| T1 Structure | PASS | The writer shares the rules loader's private-file and TOML validation, and commits schema upgrades with the decisions, so existing staging stores and ordinary rules loading use the same checks. `src/autobook/pipeline/rules.py:277` `src/autobook/staging.py:531` |
| T2 Shape | PASS | The threat model documents which editor saves and kills require manual recovery and when a concurrent run can make an append necessary to preserve. The touch check also passed. `docs/design/architecture/14-threat-model.md:80` `docs/design/architecture/14-threat-model.md:155` `gate-logs/T2-threat-model.log:10` |
| T3 Runtime | FAIL | After real `SQLITE_FULL`, a concurrent run recorded a rule left by an earlier crash. The failed run said to retry unchanged, which exited 5 as already accepted. Marking only unrecorded lines `a` succeeded. `src/autobook/pipeline/rule_accept.py:459` `src/autobook/pipeline/rule_accept.py:480` `src/autobook/pipeline/rule_accept.py:282` |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The gate runs its substantive audit at publish. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN [impl] | Add a mixed replay regression for a recovered rule that was already on disk when the failing run began. The current two-run test records a rule from the fresh append and misses this retry refusal. `tests/test_rules_accept.py:1830` `tests/test_rules_accept.py:1848` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm the documented editor and kill recovery windows and manual repairs fit the intended rules-file workflow, since some users must repair the file before acceptance can resume. `docs/design/architecture/14-threat-model.md:158` `docs/design/architecture/14-threat-model.md:169` |

### Evidence notes

- The two carry-forward tests detect their intended regressions. Forcing unloadable files to be treated as containing part of an unknown-length write failed all eight save cases. Substituting the old retry message failed the real `SQLITE_FULL` case in which the other run records one freshly appended rule. `tests/test_rules_accept.py:2160` `tests/test_rules_accept.py:1887`
- In the additional mixed replay test, the failed run safely removed its own append. Its diagnostic only considers concurrent acceptances of rules in that append, so it missed the acceptance that made unchanged replay impossible. A retry limited to the remaining unrecorded `a` lines exited 0. `src/autobook/pipeline/rule_accept.py:451` `review-replay.log:1`
- The brief records path-based research over merged and closed work. Queries against the repository corroborated the rules and pattern precedents and the hand-back and `trial mine` prerequisites. The closed PR listing returned 72 entries, all merged. `brief.md:225`
- Local collection found 2,870 tests. Type checking, spelling, docs checks and the runtime licence check passed. The sandbox denied the Docker socket and the loopback sockets used by the local Paperless tests. The pinned Ruff run and full test results are in the frozen CI log, and the image collection is in its own log. `gate-logs/C4-ci.log:13` `gate-logs/C4-ci.log:111` `gate-logs/C4-testenv-collect.log:41`

<!-- pdca:leaf-complete -->
