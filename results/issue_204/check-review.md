Review #204’s specification for applied-row retries, orphan repairs, and preserving recorded matches on re-review.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines retry, repair, and stale-review outcomes against the folded #203 base and reserves unverified rows for #205. `brief.md:41`, `brief.md:359`, `brief.md:393` |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, the folded base left 1,120 owned cells interim and failed 11 of 22 pins, including the promised applied-row repair. `docs/design/specs/review-file/v1.md:854` |
| C3 Change | PASS | The patch modifies only the draft spec. Across 3,360 expanded cells, it changes no outcome text outside the applied and repaired cells and leaves the unverified interim clause intact. `docs/design/specs/review-file/v1.md:844` |
| C4 Verification (red→green) | PASS | After restoring the patch, all 22 pins and the ownership check passed in the independent table reconstruction. Docs, anchors, and spelling passed locally. The frozen CI log records the full gate green, and the pytest verification log records a docs-only skip. `docs/design/specs/review-file/v1.md:809`, `gate-logs/C4-ci.log:127`, `gate-logs/C4-verify.log:10` |
| C5 Causal adequacy | NEEDS-HUMAN | Decide whether A12 must identify the specific repair being withdrawn — a review of a repair of Q can clear a later repair of R when both chose Q′, restoring an orphan the review never showed. `docs/design/specs/review-file/v1.md:861`, `docs/design/specs/review-file/v1.md:950` |
| T1 Structure | PASS | Decoding uses the saved review alone, and state checks run under the writer lock before the single staging transaction. A refused file records no partial decisions. `docs/design/specs/review-file/v1.md:719`, `docs/design/specs/review-file/v1.md:728` |
| T2 Shape | PASS | The held record binds duplicate tolerance to the selected identity and its fingerprint, so another identity on the same display line cannot make an unreviewed copy acceptable. The threat-model scan reports no security-relevant path touched. `docs/design/specs/review-file/v1.md:602`, `docs/design/specs/review-file/v1.md:955`, `gate-logs/T2-threat-model.log:10` |
| T3 Runtime | N/A | This round changes a draft specification. The test-environment gate found no dependency, test module, or test-environment change to collect. `docs/design/specs/review-file/v1.md:1223`, `gate-logs/C4-testenv-collect.log:10` |
| T4 Contribution | N/A | Contribution artifacts are drafted after Check and the substantive audit reruns at publish. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN | Confirm the affected-path prior-art record before sign-off — the brief records merged #201, accepted draft #207, and rejected #199 and #204 rounds, while the supplied checkout has a single folded snapshot commit. `brief.md:450` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm whether restoring the prior applied state and keeping a reviewed duplicate match through decide serve the workflow, since either can leave the account paused and the duplicate still queues at apply. `docs/design/specs/review-file/v1.md:861`, `docs/design/specs/review-file/v1.md:1025`, `docs/design/specs/review-file/v1.md:2028` |

### Verification evidence

- The target’s snapshot identifies folded commit `c1788b82e19e`. I stashed the patch, expanded the base table and checked the interim precondition, then popped the stash and reproduced the exact supplied diff. The patched table covers 3,360 combinations without overlaps or gaps, has zero owned interim cells, and satisfies all 22 pins. The #199/#204 reference scan, question 12 and interim-scope checks, and all 13 proposal 0005 section anchors passed.
- The supplied bundle lacks the original instance-scoped table, ownership, pins, and anchor scripts and the v5 patch. These results come from independent checks on the supplied folded base and restored patch. The v5-only red count is recorded in the brief. `brief.md:85`, `brief.md:419`
- The local full `nox -s gate` rerun could not install Ruff, mypy, pytest, or the build dependency hatchling. Docs and typos ran successfully, including six docs-check tests and 178 relative links with zero broken. The frozen full CI log records 2,141 tests passed, one skipped, 15 deselected, and eight successful sessions. `gate-logs/C4-ci.log:95`, `gate-logs/C4-ci.log:113`, `gate-logs/C4-ci.log:127`

### A12 counterexample

Apply C153 to repair the orphan on Q with Q′. Keep the later review from C156, which pre-marks Q′. Withdraw that repair with F8 as in C158. Use F8 to repair the restored orphan on Q with R, then apply that repair. Edit R so that it becomes orphaned, and use a fresh review to repair R with the unchanged Q′. This follows the same applied-rebound transition as C169. The older C156 review still names Q′ with source `rebound`. Clearing its `m` or omitting the row selects the withdrawal cell and passes A12’s second condition even though the review’s approval is empty. The result restores orphaned R. C208 exercises the approval-record condition and an older file with a null `held_match`. The two-repair sequence exercises the other condition. The brief prescribes that condition and calls for human confirmation of A12. `docs/design/specs/review-file/v1.md:854`, `docs/design/specs/review-file/v1.md:861`, `docs/design/specs/review-file/v1.md:950`, `docs/design/specs/review-file/v1.md:1741`, `docs/design/specs/review-file/v1.md:1752`, `docs/design/specs/review-file/v1.md:1761`, `brief.md:479`

### Scenario checklist

The following outcomes follow from the written rules and cases.

1. C32 accepts an unchanged or omitted held match and queues it at apply while the duplicate exists. `x` rejects and `u` exits 5. `docs/design/specs/review-file/v1.md:1620`
2. C200 rejects an unchanged or omitted held match after it becomes orphaned. `docs/design/specs/review-file/v1.md:1753`
3. C201 keeps the repair with its reviewed copy on an unchanged save. `docs/design/specs/review-file/v1.md:1754`
4. C202 and C203 reject stale F8 recording decisions and allow fresh recording decisions for the shown orphan. `docs/design/specs/review-file/v1.md:1755`, `docs/design/specs/review-file/v1.md:1756`
5. C203 rejects `x` from both the pre-repair and post-repair files whose offer is `other`. `docs/design/specs/review-file/v1.md:873`, `docs/design/specs/review-file/v1.md:1756`
6. C159 treats F8’s earlier orphan as a no-op with a report and accounts for both kinds of offer-`other` review. `docs/design/specs/review-file/v1.md:862`, `docs/design/specs/review-file/v1.md:1742`
7. C206 refuses to re-choose Q after R has replaced it and accepts undisturbed retries. `docs/design/specs/review-file/v1.md:1759`
8. C207 refuses the stale pre-marked `m` after rejection under both offer exemptions. `docs/design/specs/review-file/v1.md:1760`
9. C209 accepts the two different identities at one copy each and refuses an extra copy of the held identity. `docs/design/specs/review-file/v1.md:1606`, `docs/design/specs/review-file/v1.md:1762`
10. C158 and C160 name the A12 condition authorizing each withdrawal. C34 preserves earlier unrelated coverage through pre-marking and ends it on a later review that displays it. `docs/design/specs/review-file/v1.md:1622`, `docs/design/specs/review-file/v1.md:1741`, `docs/design/specs/review-file/v1.md:1743`
11. Question 31 routes the 0005 amendment to #208, and the reference definition resolves. `docs/design/specs/review-file/v1.md:2028`, `docs/design/specs/review-file/v1.md:2135`
12. C208 derives both refusals for G, permits F8 while F8 holds the approval, and refuses F8 after the later review assumes it. The two-repair case above remains exposed. `docs/design/specs/review-file/v1.md:1761`
13. L3 governs recording an orphan decision on applied and approved/repaired rows, and A12 governs withdrawal on the approved/repaired subset. Question 32 retains the frozen #203 exceptions. `docs/design/specs/review-file/v1.md:892`, `docs/design/specs/review-file/v1.md:945`, `docs/design/specs/review-file/v1.md:2049`

<!-- pdca:leaf-complete -->
