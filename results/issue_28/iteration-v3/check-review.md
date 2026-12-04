Issue #28 adds batch-wide matching of Paperless bills and credit notes to bank rows as evidence for review and downstream rules.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm prior-art coverage for the changed paths before sign-off. The brief records a history search by matcher and test path and a closed-PR sweep. The supplied one-commit checkout has no remote or PR metadata to corroborate it. `brief.md:85` |
| C2 Reproduction (red pre-fix) | PASS | With the matcher stashed, the stub raised `NotImplementedError` and all 55 matcher cases failed inside their test bodies because the feature API was absent. `tests/test_bill_matcher.py:80`, `gate-logs/C4-verify.log:2221` |
| C3 Change | PASS | A row can receive document evidence without changing its amount, date, account or postings. The reviewed diff uses #27's reader and keeps the matcher independent of staging and ledger code. `src/autobook/pipeline/bill_matcher.py:30`, `src/autobook/pipeline/bill_matcher.py:180`, `tests/test_bill_matcher.py:450` |
| C4 Verification (red→green) | PASS | Independently observed 55 matcher failures before the fix and 55 passes after restoration. The frozen logs show all 60 bundle tests green, 737 CI tests passed and 757 Docker test-environment tests collected. `gate-logs/C4-verify.log:12`, `gate-logs/C4-ci.log:71`, `gate-logs/C4-testenv-collect.log:41` |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Preserve ambiguity when a document is observed under two checksums — both stable reads had two candidates, but replaying the change hid both alternate copies and produced a strong link. `src/autobook/pipeline/bill_matcher.py:247`, `src/autobook/pipeline/bill_matcher.py:298`, `tests/test_bill_matcher.py:643` |
| T1 Structure | PASS | The pure matcher and the reader entry point can be exercised independently, and both use the same batch-wide pairing rules. The skeleton now treats the matcher as implemented. `src/autobook/pipeline/bill_matcher.py:306`, `src/autobook/pipeline/bill_matcher.py:384`, `tests/test_skeleton.py:25` |
| T2 Shape | FAIL | Correct the documented retyping direction. With bills read first, a bill changed to a credit note appeared in both queries in the replay. A credit note changed to a bill appeared in neither. `docs/design/architecture/05-building-block-view.md:495`, `src/autobook/pipeline/bill_matcher.py:369` |
| T3 Runtime | PASS | The exercised batch entry point made two reads with the configured date bounds, skipped reads for an empty batch and propagated reader errors. The evidence for these matcher behaviors comes from the recording fake required by the brief. `tests/test_bill_matcher.py:495`, `tests/test_bill_matcher.py:541`, `tests/test_bill_matcher.py:560`, `tests/test_bill_matcher.py:701` |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution gate runs the substantive audit at publish. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN | Decide whether to make the extra `conflicts` count part of #29's public input — the brief requires skip and duplicate counts, and consumers could come to depend on the added field and how it is counted. `brief.md:64`, `src/autobook/pipeline/bill_matcher.py:199` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Approve the exact-match and confirmed-correspondent policy for downstream use — #29 will use the matcher to measure linkage, and later consumers must distinguish evidence eligible for rules or `autobook-doc` from weak hints. `docs/design/architecture/05-building-block-view.md:467`, `docs/design/architecture/05-building-block-view.md:481` |

### Reproduced conflict

I used the existing two-read fake with a EUR 42.90 outflow and compatible same-window bills. Document 3 had a EUR 99.99 total. It appeared as a bill with checksum A in the first read and as a credit note with checksum B in the second. Documents 4 and 5 were EUR 42.90 bills with checksums A and B respectively, and document 7 was a EUR 42.90 bill with a separate checksum.

| Reader state | Candidates for the outflow | Observed result |
|--------------|----------------------------|-----------------|
| Stable before the change | 5 and 7 | `("ambiguous", None, 2)` |
| Stable after the change | 4 and 7 | `("ambiguous", None, 2)` |
| Bill read before the change, credit-note read after it | 7 | `("linked", 7, 1)` |

The combined reads made document 3 the lowest ID for both checksums at once. That removed both alternate copies, even though document 3 never fit the row. The public matcher already accepts an ID observed with two checksums, and the live reader obtains the checksum of the current original version. The replay exercised the matcher with synthetic responses. `src/autobook/pipeline/bill_matcher.py:247`, `src/autobook/pipeline/paperless.py:522`, `tests/test_bill_matcher.py:576`, `tests/test_bill_matcher.py:799`

### Gate and host evidence

- The target includes #27's reader and fake. After the stash was popped, the reverse-apply check confirmed the supplied patch was restored. The matcher, import-boundary and contract suites passed 243 tests. The docs checks, spelling check and 52 licence-checker tests also passed locally. `src/autobook/pipeline/paperless.py:172`, `tests/fakes/paperless.py:55`, `noxfile.py:96`
- The local skeleton smoke test was blocked by missing scikit-learn, and local `nox -s gate` could not install its pinned tool and test dependencies. Loopback sockets and the Docker socket were denied in the review sandbox. The frozen CI log records format, lint, types, host tests, licences, spelling and docs passing. The frozen Docker log records successful collection only. The replay of an edit between the two reads used synthetic responses. `tests/test_skeleton.py:70`, `tests/test_paperless.py:115`, `gate-logs/C4-ci.log:101`, `gate-logs/C4-testenv-collect.log:10`
- The threat-model touch check agrees with the frozen log. The diff marks the matcher built, limits weak matches to review hints and documents the known duplicate-link risk deferred to staging. `.oss-scanner/threat_model.md:61`, `.oss-scanner/threat_model.md:248`, `gate-logs/T2-threat-model.log:10`

<!-- pdca:leaf-complete -->
