Issue #289 moves the private-directory instructions and the default ACL caveat ahead of the copyable review-file command in CLI help and architecture §6.1.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines a visible privacy failure and two independently testable conditions for readers who copy the first command they see (`brief.md:7`). |
| C2 Reproduction (red pre-fix) | PASS | With the production changes stashed, each new assertion failed at its own check against emitted CLI help and the ten existing tests passed (`tests/test_review_loop.py:173`, `tests/test_review_loop.py:178`). |
| C3 Change | PASS | Both user entry points meet the agreed prerequisites before the first redirection, including entry into the fallback directory in §6.1 (`src/autobook/cli.py:152`, `docs/design/architecture/06-runtime-view.md:67`, `docs/design/architecture/06-runtime-view.md:77`). |
| C4 Verification (red→green) | PASS | The independent rerun went from two expected failures to all 12 review-loop tests passing, matching the frozen red→green gate (`gate-logs/C4-verify.log:43`). |
| C5 Causal adequacy | PASS | Addressing the instructions where the reader first acts prevents reliance on a later warning after a potentially exposed file has been written (`src/autobook/cli.py:152`, `src/autobook/cli.py:159`). |
| T1 Structure | PASS | The help presents the copyable command on its own line, and §6.1 orders setup, redirection and the pre-edit check as a usable procedure (`src/autobook/cli.py:159`, `docs/design/architecture/06-runtime-view.md:83`, `docs/design/architecture/06-runtime-view.md:89`). |
| T2 Shape | PASS | The revised guidance fits the documented responsibility for where review files are kept, and the threat-model gate reported no covered path touched (`.oss-scanner/threat_model.md:1348`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | Running the copied command produced an accepted `0600` file in the ordinary case, and the kernel-inherited ACL cases were refused until the documented remedies were applied (`tests/test_review_loop.py:199`, `tests/test_review_loop.py:229`). |
| T4 Contribution | N/A | The PR description is drafted after Check and the substantive contribution audit runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm earlier merged, closed and rejected work for the three affected paths — the brief records a file-by-file search and identifies #236 and PR #284, and the single-commit target cannot corroborate that history (`brief.md:19`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether a reader copying the first command can identify a suitable private directory and understand when `0600` is conditional — the directory is what protects counterparty names if inherited permissions are broader than expected (`src/autobook/cli.py:152`, `docs/design/architecture/06-runtime-view.md:56`). |

### Verification evidence

I ran the actual CLI and verified that its rendered help places mode `0700` and the ACL qualification before the single copyable redirection. I read §6.1 and checked the same sequence, including the fallback `cd` and the pre-edit check. The disposable target matched the supplied patch again after the stash was restored (`src/autobook/cli.py:152`, `docs/design/architecture/06-runtime-view.md:67`).

Independent formatting, lint, type, licence, spelling and documentation checks passed. The Python 3.13 full-suite rerun passed 4,776 tests and hit sandbox-denied loopback sockets in 118 Paperless cases. The frozen Python 3.14 nox run passed 4,894 tests and all eight sessions (`tests/test_paperless.py:116`, `tests/test_paperless.py:781`, `gate-logs/C4-ci.log:152`, `gate-logs/C4-ci.log:182`).

Docker socket access was denied in the review sandbox. Local collection in a runtime-only environment with pytest collected 4,906 tests, matching the frozen container run (`gate-logs/C4-testenv-collect.log:41`).

<!-- pdca:leaf-complete -->
