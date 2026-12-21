Review of #243, which suspends mined-rule pre-marking after a correction and requires re-acceptance to meet both held-out bars with current staging disagreements included.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm prior art by every affected path before publishing the stack — the brief records seven path searches and a separate closed-work keyword search, and the disposable target has only the folded base commit (`brief.md:114`). |
| C2 Reproduction (red pre-fix) | PASS | With production changes stashed and all tests retained, 45 of 656 failed. The 3/4 case fails because mining emits no stale re-offer after the correction (`tests/test_rule_staleness.py:496`). |
| C3 Change | PASS | The patch stays within correction accounting, the library suspension, and re-acceptance. The `propose` connection remains tracked by #232 (`src/autobook/pipeline/rule_staleness.py:16`). |
| C4 Verification (red→green) | PASS | All 656 tests passed after restoring the patch. The frozen CI and image collection logs show 2,888 passing tests and 2,900 collected tests, respectively (`gate-logs/C4-ci.log:112`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | PASS | The same transaction records the correction and advances its count. The tests show 3/4 stays suspended and 9/10 lifts, so unchanged corpus evidence alone cannot clear the suspension (`src/autobook/pipeline/decide.py:598`, `tests/test_rule_staleness.py:487`, `tests/test_rule_staleness.py:524`). |
| T1 Structure | NEEDS-HUMAN | Confirm the recorded decision to review the 128.6 KB patch as one stacked change — correction counting and re-acceptance need joint verification across the #248 → #249 → #243 merge order (`brief.md:60`, `brief.md:140`). |
| T2 Shape | NEEDS-HUMAN | Decide whether to refresh the scanner threat model at sign-off — corrected staging evidence now reaches the private candidate file, and the scanner document still describes v3 and says accepted candidates are never re-offered (`.oss-scanner/threat_model.md:51`, `.oss-scanner/threat_model.md:376`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | The migration and refusal tests show that older stores upgrade with acceptance records and remain byte-identical on a `decide` refusal, including under `--check` (`tests/test_rule_staleness.py:766`, `tests/test_rule_staleness.py:785`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution gate runs its substantive audit at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Keep user-assigned rule labels out of the unmeasurable-rule notice and return the specified EDITED reason for a changed flag prefix — both contracts failed independent CLI checks (`src/autobook/pipeline/trial.py:1429`, `src/autobook/pipeline/rule_candidates.py:429`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm that one correction should suspend pre-marking and that counting a staged correction again after corpus export may delay restoration — #232 will bring that behavior into normal `propose` runs (`docs/design/architecture/05-building-block-view.md:1634`, `docs/design/architecture/05-building-block-view.md:1647`). |

### Builder follow-up

- The rules loader accepts user-assigned IDs on `created-by = "mined"` entries (`src/autobook/pipeline/rules.py:371`). After renaming a synthetic mined rule to `example-local-label`, `trial mine` printed that label on stderr. Preserve the unmeasurable-rule notice with a safe reference for a user-assigned ID. The architecture threat model promises only a generated ID in that notice (`docs/design/architecture/14-threat-model.md:77`).
- Editing only the stale flag prefix returned exit 5 and left both files byte-identical. The refusal was “its columns do not parse” because the line regex requires the literal prefix before the measured-column check can run. B3(i) calls for EDITED on a hand-edited flag, and the existing test edits its counters or removes the flag (`src/autobook/pipeline/rule_candidates.py:103`, `src/autobook/pipeline/rule_candidates.py:451`, `tests/test_rule_staleness.py:620`, `brief.md:20`).

### Evidence limits

- The stashed and restored runs used the disposable target derived from `40cbe9c` and reproduced the frozen 45-red / 656-green result (`gate-logs/C4-verify.log:1580`). Local documentation, spelling and collection checks completed. The full local run passed 2,785 tests, skipped the Fava module because its dependency was absent, and hit 100 socket permission errors in the unchanged Paperless tests (`tests/ledger/test_fava.py:43`, `tests/test_paperless.py:115`). The frozen CI log covers the pinned lint, type, licence and full host checks, and the frozen collection log covers the actual test image (`gate-logs/C4-ci.log:142`, `gate-logs/C4-testenv-collect.log:10`).
- A local Ruff 0.15.0 check only reported unchanged source. The frozen gate used the repository's pinned Ruff 0.14.2 and passed both formatting and lint (`noxfile.py:45`, `gate-logs/C4-ci.log:13`).
- Local history by all 15 changed paths returned only the synthetic folded-base commit. The brief identifies the three rejected attempts and the two prerequisite PRs. The artifact bundle cannot independently establish whether other merged or closed work touched those paths (`brief.md:110`, `brief.md:115`).

<!-- pdca:leaf-complete -->
