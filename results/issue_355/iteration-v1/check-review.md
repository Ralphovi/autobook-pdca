Review of issue #355, which adds an opening-balance check to `autobook propose` so the first comparable statement is rejected whole when it disagrees with the ledger.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines when comparison is due, which prior ledger entries can adjust it, and what a refusal leaves in staging. `brief.md:9–23`, `docs/design/proposals/draft/0005-beancount-ledger.md:854`. |
| C2 Reproduction (red pre-fix) | PASS | With production changes stashed, the CLI mismatch test failed because a statement implying a €1,000 opening was admitted over an empty account. `tests/test_opening_balance.py:138`, `gate-logs/C4-verify.log:28207`. |
| C3 Change | PASS | The change stays within first-statement admission and its reader contract, so the existing staging transaction still owns the admission decision. `src/autobook/cli.py:556`, `src/autobook/pipeline/admission.py:447`. |
| C4 Verification (red→green) | PASS | Independent bundle rerun reproduced 488 failures before the fix and 1,009 passes after it. The frozen full suite passed 4,928 tests, and both local and container collection found 4,940 tests. `gate-logs/C4-verify.log:29417`, `gate-logs/C4-ci.log:153`, `gate-logs/C4-testenv-collect.log:41`. |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Make the adjustment respect payments reclaimed by earlier pending lines outside the coverage run. The CLI admitted a €983 closing balance that should fail and rejected the correct €968 closing balance while the earlier line kept the payment. `src/autobook/pipeline/admission.py:1479`, `src/autobook/pipeline/disposition.py:795`. |
| T1 Structure | PASS | The ledger package still owns exact account-and-currency arithmetic, and the typed answer carries fractional-cent failure across the boundary. `src/autobook/book/reader.py:1325`, `src/autobook/book/reader.py:1361`, `src/autobook/contracts.py:649`. |
| T2 Shape | PASS | The approved stderr exception is documented, and CLI tests confirmed that staging and JSON carry the fixed reason without the account or amounts. `.oss-scanner/threat_model.md:216`, `tests/test_opening_balance.py:84`, `gate-logs/T2-threat-model.log:10`. |
| T3 Runtime | PASS | The CLI tests confirmed no staging on a failed periodless first call and successful re-handover of a rejected file after correction. `tests/test_opening_balance.py:382`, `tests/test_opening_balance.py:413`. |
| T4 Contribution | N/A | Contribution artifacts are drafted after Check. The substantive gate reruns at publish. `gate-logs/T4-contribution.log:10`. |
| T5 Judgment | PASS | The prior-art check traced affected paths through merged history and checked closed work. The original chain decision and the later bookmark contract leave the opening comparison for this issue. `brief.md:36`, `docs/design/proposals/draft/0005-beancount-ledger.md:871`. |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm the rollout can accept the `existing` version 5 compatibility break and that the approved stderr detail fits the intended driver setup. Consumers must upgrade together, and drivers that retain stderr will retain balances. `src/autobook/contracts.py:122`, `docs/design/architecture/05-building-block-view.md:134`, `brief.md:70`. |

### C5 reproduction

On a synthetic ledger, book €1,000 on December 1 and a −€15 payment on December 31. Through `autobook propose`, admit January 3–4 with a −€2 line on January 4 and no closing balance. Then admit January 1 with a −€15 line and no closing balance. Confirm that January 1 matches the December payment. In separate runs from that state, submit January 5 with a −€15 line. The €968 close should pass (€985 ledger opening less €17 in the covered run), but it exits 7. The €983 close exits 0 and stages the January 5 line without a match. The existing test exercises the opposite ordering, where the pending line outside the run is later. `tests/test_opening_balance.py:365`.

### Gate and prior-art evidence

- Local format, lint, type, licence, spelling, and docs checks passed. The local full run passed 4,810 tests. All 118 remaining selected tests hit the sandbox’s loopback socket restriction in the Paperless module. The sandbox also denied Docker access. The frozen host log supplies the full-suite result, and the frozen container log supplies in-image collection. `tests/test_paperless.py:116`, `gate-logs/C4-ci.log:153`, `gate-logs/C4-testenv-collect.log:10`.
- Reviewed history by all 22 changed paths at the target base and confirmed the chain and bookmark predecessors. GitHub returned zero closed unmerged PRs. Open PR #376 shares two files with the patch and changes separate review-file instructions. [Admission core #160](https://github.com/Ralphovi/autobook/issues/160), [Balance chain #161](https://github.com/Ralphovi/autobook/issues/161), [Bookmark contract #238](https://github.com/Ralphovi/autobook/issues/238), [Review-file PR #376](https://github.com/Ralphovi/autobook/pull/376).

<!-- pdca:leaf-complete -->
