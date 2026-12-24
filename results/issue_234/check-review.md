Review of #234, which makes the first lookup’s `ENOENT`, `ENOTDIR` and `ENAMETOOLONG` usage errors for `autobook decide` and `autobook rules accept`.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines the three first-lookup errors, both CLI outcomes, the staging invariant and the second-step refusal cases in executable terms (`brief.md:8`, `tests/test_review_file_privacy.py:526`, `tests/test_review_file_privacy.py:604`, `tests/test_review_file_privacy.py:617`). |
| C2 Reproduction (red pre-fix) | PASS | The base returned 5 for real `ENOTDIR` and `ENAMETOOLONG` in both commands, including `decide --check`. The six failures were exit-code mismatches (`tests/test_review_file_privacy.py:612`, `tests/test_review_file_privacy.py:631`, `gate-logs/C4-verify.log:172`). |
| C3 Change | PASS | The patch stays within #234’s CLI error contract, regression coverage and corresponding architecture and threat-model text (`src/autobook/cli.py:510`, `src/autobook/cli.py:588`, `docs/design/architecture/05-building-block-view.md:1477`, `.oss-scanner/threat_model.md:599`). |
| C4 Verification (red→green) | PASS | Independent pytest rerun moved from 6 failed and 65 passed to 71 passed. The frozen logs show all eight Nox sessions succeeded and 3,190 tests collected in the test image (`tests/test_review_file_privacy.py:604`, `gate-logs/C4-verify.log:180`, `gate-logs/C4-ci.log:147`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | PASS | The first lookup is the source of the usage result. Both runs passed the descriptor-close `EIO` guard and the second-step refusal guards for `ENOENT` and `ENOTDIR` (`src/autobook/pipeline/handback.py:116`, `src/autobook/pipeline/handback.py:147`, `tests/test_review_file_privacy.py:510`, `tests/test_review_file_privacy.py:636`). |
| T1 Structure | PASS | Both command paths use the shared hand-back check, so they apply the same usage and refusal boundary (`src/autobook/pipeline/handback.py:109`, `src/autobook/cli.py:507`, `src/autobook/cli.py:581`). |
| T2 Shape | PASS | The threat model’s narrow exception matches the code and the exit-5 tests for initial lookup faults such as `EACCES`, `EIO` and `ELOOP` (`.oss-scanner/threat_model.md:599`, `src/autobook/pipeline/handback.py:119`, `tests/test_review_file_privacy.py:375`). |
| T3 Runtime | PASS | Both usage paths return before reading candidate or review bytes. The tests observed byte-identical staging, command-specific diagnostics and no rules file creation (`src/autobook/cli.py:510`, `src/autobook/cli.py:588`, `tests/test_review_file_privacy.py:612`, `tests/test_review_file_privacy.py:631`). |
| T4 Contribution | N/A | The PR description is drafted after Check. The contribution gate deferred its audit to the mandatory publish rerun (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm prior-art coverage for the five changed paths before sign-off — the brief records three path checks and a repo-wide closed-unmerged PR check. The single-commit target has no upstream history or PR records to verify merged and rejected work independently (`brief.md:26`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm that drivers should treat these three first-lookup errors as usage errors — the exit code controls whether they prompt for a corrected path or report a hand-back refusal (`src/autobook/cli.py:510`, `src/autobook/cli.py:588`). |

The red run used an archive of the disposable target’s base with only the test hunks applied. The green run used the patched target with the byte-identical test file. Both ran with CPython 3.13 and the real file system.

The broader host suite passed 3,057 tests and skipped the optional Fava module. The sandbox denied AF_INET socket creation in all 118 Paperless failures or setup errors. The frozen Nox run passed the Paperless suite (`tests/test_paperless.py:116`, `tests/test_paperless.py:788`, `gate-logs/C4-ci.log:89`, `gate-logs/C4-ci.log:117`).

The host collected 3,190 tests. Docker socket access was denied locally, so the container verdict relies on the frozen image-build and collection log (`gate-logs/C4-testenv-collect.log:10`, `gate-logs/C4-testenv-collect.log:41`). Docs validation, spelling, licence-check unit tests and Ruff checks on the changed Python files passed locally. The frozen Nox run covers the pinned tools, full formatting and lint, type checks, the licence scan and the Python 3.14 suite (`gate-logs/C4-ci.log:147`).

<!-- pdca:leaf-complete -->
