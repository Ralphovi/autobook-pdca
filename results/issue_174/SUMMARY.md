# Result — issue 174 / balance-chain-test-hashseed-flake

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: `tests/test_balance_chain.py::test_every_admitted_statement_whose_recheck_fails_is_named` fails or passes depending on `PYTHONHASHSEED`. Its final hold assertion (`tests/test_balance_chain.py:320-322` on `origin/main` @ `1092d7f`) sorts both lists of holds with `key=str`. Each hold is a `(kind, raiser checksum, set of statement checksums)` tuple: `holds()` at `:97-102` and `conflict()` at `:105-106`. Both expected holds share `kind` and raiser, so the sort order comes down to the `str()` of the sets. The set built from the DB row in `holds()` and the set literal built in `conflict()` can hold the same members in different iteration orders, and that order depends on the hash seed. On some seeds the two sorted lists come out in different orders, and the `==` fails even though the holds are equal. Reproduced on the host venv at `1092d7f`: over seeds 0–199 the test fails at exactly 29, 52, 58, 80, 87, 96, 121, 128, 142, 148, 159, 184 and 198 (13 of 200). The pytest diff at seed 29 shows index 0 with identical kind and raiser and the same two-member sets in a different pairing. No other test in the file fails on any of those 200 seeds. Production records the holds correctly; the comparison is what is wrong. This flake made #31's first C4-ci attempt fail (recorded at that bundle's sign-off).
- Success criterion: With the patch applied, `tests/test_balance_chain.py` passes in full on the host venv at every `PYTHONHASHSEED` from 0 to 199, including the 13 seeds that fail on `1092d7f`. The rewritten assertion in `test_every_admitted_statement_whose_recheck_fails_is_named` is no weaker than the current one. It still fails if the actual holds lack either expected `conflict(filler, JAN, early_march)` / `conflict(filler, JAN, april)`, contain an extra or duplicated hold, or name a different set of statements in either hold.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: Make the final hold comparison in `test_every_admitted_statement_whose_recheck_fails_is_named` (`tests/test_balance_chain.py:320-322`) independent of order and hash seed, keeping it sensitive to count and content as the success criterion requires. The issue suggests comparing frozensets or sorted tuples; that is a hint, not a requirement. If Do changes the shared `holds()`/`conflict()` helpers instead of the one assertion, every other `holds(world)` assertion in the file must still pass unchanged across seeds 0–199. Those sites are not all the same shape. Most of `:143`–`:578` are exact-list `==` comparisons that rely on the DB's `ORDER BY kind, hold_id` order. Two are different. `:226` is a membership test (`assert conflict(rest, JAN, LATER_ASOF) in holds(world)`), so if the helpers change, both sides must change the same way. `:583` projects the set away (`[(kind, raiser) for kind, raiser, _ in holds(world)]`). / out of scope: any change under `src/`, since hold recording is correct; the order of the other tests' hold lists; adding pytest-randomly or pinning `PYTHONHASHSEED` in `noxfile.py`/`pyproject.toml`/CI, which would hide the class rather than remove it; other test files.

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: likely-fix
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): unverifiable — no behavioral production change to revert (test-only or docs-only patch)
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — no security-relevant path touched
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review of #174 — eliminate the hash-seed flake in the balance-chain test without weakening its check for the exact holds.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines a falsifiable 0–199 seed sweep and requires the same hold contents and counts without changing admission behavior (`brief.md:9`–`brief.md:18`, `tests/test_balance_chain.py:300`). |
| C2 Reproduction (red pre-fix) | PASS | The stashed base failed at the original assertion on exactly the 13 specified seeds, including seed 29, and passed at seed 0 (`tests/test_balance_chain.py:320`, pre-fix). |
| C3 Change | PASS | The only changed file is the existing regression test. The surrounding rejection, staging and recorded-balance assertions stay intact (`tests/test_balance_chain.py:313`, `tests/test_balance_chain.py:327`, `tests/test_balance_chain.py:330`). |
| C4 Verification (red→green) | PASS | After restoring the patch, all 56 tests passed at each of the 200 seeds, including seed 29. The direct rerun supplies the evidence the test-only gate cannot produce (`tests/test_balance_chain.py:327`, `gate-logs/C4-verify.log:10`). |
| C5 Causal adequacy | PASS | The comparison no longer depends on set iteration or display order and still compares every hold with its full statement membership and multiplicity. There is no capability probe or runtime guard (`tests/test_balance_chain.py:324`–`tests/test_balance_chain.py:329`). |
| T1 Structure | PASS | The change stays local to the flaky assertion, so shared hold helpers and tests that rely on the DB's ordering keep their original contract (`tests/test_balance_chain.py:97`–`tests/test_balance_chain.py:106`, `tests/test_balance_chain.py:324`). |
| T2 Shape | PASS | No persisted data or security boundary changes, and the test still uses only synthetic statements. The threat-model gate found no security-relevant path touched (`tests/test_balance_chain.py:5`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | No production path, dependency or CI hash-seed setting changes. The test still exercises the same admission scenario (`tests/test_balance_chain.py:306`–`tests/test_balance_chain.py:330`). |
| T4 Contribution | N/A | Contribution artifacts are absent by design at Check. The substantive T4 audit runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | PASS | Reversing the returned holds passed, while dropping either hold, adding an extra hold, duplicating one or naming the wrong statement each failed at the changed assertion (`tests/test_balance_chain.py:327`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether the deterministic, exact hold check is sufficient to close #174 as a test-only fix. The evidence addresses the false CI failures without asking for a change to admission policy (`brief.md:17`, `tests/test_balance_chain.py:327`). |

The independent Python 3.14.4 rerun found base failures at seeds 29, 52, 58, 80, 87, 96, 121, 128, 142, 148, 159, 184 and 198. The patch passed 200 full-file runs of 56 tests each. The sensitivity checks changed only the values returned to the test in memory. The target patch was restored unchanged.

The frozen CI log records 1,524 passing tests and success for all eight sessions (`gate-logs/C4-ci.log:85`, `gate-logs/C4-ci.log:115`–`gate-logs/C4-ci.log:123`). Locally, types, licences, spelling and docs passed. The pinned Ruff version was unavailable offline, but formatting and lint passed on the changed file with the locally available Ruff. The local broad pytest rerun passed 1,424 tests. Its 100 unsuccessful cases were all in `tests/test_paperless.py`, where the sandbox denied socket creation. This is a host limitation, not a balance-chain failure.

Local Docker socket access was denied. The frozen Docker log records a book-image build followed by successful collection of 1,544 tests, not execution of those tests (`gate-logs/C4-testenv-collect.log:10`, `gate-logs/C4-testenv-collect.log:41`). Docker was exercised for the required collection gate and was not needed for the binding seed sweep (`brief.md:19`).

Prior art checked by affected filename. Only #166 and #167 touched `tests/test_balance_chain.py` in the open and closed PR file lists checked around its introduction. The #166 change introduced the faulty sort, and the #167 change did not replace it. The hash-seed issue search returned #174, with no prior fix found. [PR #166 files](https://github.com/Ralphovi/autobook/pull/166/files), [PR #167 files](https://github.com/Ralphovi/autobook/pull/167/files), [issue #174](https://github.com/Ralphovi/autobook/issues/174).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 174 / balance-chain-test-hashseed-flake

**Verdict: I tried to refute the fix and could not.** I re-ran the red→green myself. The `C4-verify` gate could not produce it (it exited 77 by design for a test-only patch). I used the target worktree's `src/` on `PYTHONPATH`, the brief's named autobook-pdca `.venv` as the interpreter, `-p no:cacheprovider`, `PYTHONDONTWRITEBYTECODE=1`, and ran from scratch copies of `tests/` in my sandbox.

## Attempts

- **The red is real and is the brief's red.** `tests/test_balance_chain.py` taken from `HEAD` (pre-fix base `1092d7f`), swept over `PYTHONHASHSEED` 0–199, fails at exactly `29 52 58 80 87 96 121 128 142 148 159 184 198`. That is the brief's 13-seed list, character for character. The patched file (`tests/test_balance_chain.py:321-329`) passes the whole module on all 200 seeds, 0 failures. Red→green is confirmed for the success criterion's first clause.
- **The test exercises production.** The assertion still compares `holds(world)` (`tests/test_balance_chain.py:97-102`, read from the `correction_holds` table that the real `propose` path wrote) against hand-built `conflict()` tuples (`:105-106`). Nothing is mocked and the code under test is not re-implemented. Only the comparison changed, and the helpers are untouched. So the brief's caveats about the shape of `:226` (membership) and `:590` (set projected away) do not apply.
- **Is it weaker? No (tried 8 mutations).** `canonical()` at `tests/test_balance_chain.py:324-325` maps each set to `sorted(named)`. That map is injective on sets, so no content is lost, and it keeps the outer list length, so a duplicate still counts. I rewrote the expected side as each of these: dropped the `april` hold; swapped `april`→`rest_of_march`; duplicated the `april` hold; added an extra `rest_of_march` hold; changed the raiser; changed the kind; shrank a hold's set to `{april}`; grew it to `{april, JAN, early_march}`. Each one failed at seeds 0, 1, 2, 29 and 52, and the failure was the `AssertionError` on `:327`, not a collection or syntax error. That covers every condition in the success criterion's "no weaker" clause.
- **Can it still depend on the seed?** After `canonical()`, everything compared is a `str` or a list of `str`. The sort key is the natural tuple/list ordering on hex checksums, which is total and has no hash involved. The other sites that compare holds containing sets (`:226` and the exact-list `==` sites) use set equality, which does not depend on order. On the post-patch tree, `grep key=str tests/` finds nothing, so the class has no remaining instance in the file. The 200-seed full-module sweep backs this up.
- **Could the reviewer have been fooled by `C4-ci`?** No, and the brief already says so: `gate-logs/C4-ci.log` is green, but `nox -s gate` runs with a random seed, so it is not evidence either way. The evidence that binds is the sweep above, and I reproduced it independently.
- **Rubric surfaces.** The change is test-only. It touches no money, ledger-write, admission, idempotency, boundary, privacy or licence surface, and it adds no fixture drawn from real data. Nothing applies.
- **Pre-existing, not introduced (no action).** `holds()` at `tests/test_balance_chain.py:99` turns the DB's comma list into a `set`, so a production bug that wrote the same checksum twice into `balance_checksums` would be invisible. The old assertion had the same blind spot, so the patch is no weaker here. It is outside this diff's scope.
- NEEDS-HUMAN [human] — The `C4-verify` row in `check-gates.json` (`gate-logs/C4-verify.log`, exit 77, "no behavioral production change to revert") is the expected §6 item for a test-only patch. My independent re-run above matches the evidence the brief requires (13 red seeds pre-fix, 0 post-fix, mutation checks red). The human can clear it as the brief prescribes: re-run `PYTHONHASHSEED=29 … -k test_every_admitted_statement_whose_recheck_fails_is_named tests/test_balance_chain.py` on both trees. I found no defect.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory) — issue 174 / balance-chain-test-hashseed-flake

Attacker-reachable inputs touched: **none.** This is a test-only patch: one assertion in `tests/test_balance_chain.py`, no change under `src/`.

**Verdict: no attacker-reachable input touched, no finding.**

- I read the rubric at `$PDCA_TARGET/.oss-scanner/threat_model.md` ("Where untrusted input enters", which covers statement files, the review file, memo text, paperless documents and metadata, model output and config). None of these reaches the changed lines. The change replaces the `sorted(..., key=str)` comparison with a local `canonical()` helper at `tests/test_balance_chain.py:321-329`. That helper sorts `(kind, raiser, sorted(named))` tuples. Its only inputs are the test's own synthetic statements (built by `st(...)`/`line(...)`) and rows the test itself reads back from `correction_holds` through `holds()` at `tests/test_balance_chain.py:97-102`.
- Privacy and fixtures: the patch adds no fixture and no data. The checksums it compares come from synthetic in-test statements, so no real memo, IBAN, document or correspondent name appears.
- "What must hold" properties: hold recording is the production behaviour under test, and the patch doesn't touch it. It also doesn't weaken the test's protection of it. `sorted()` keeps duplicates and the list length, so a missing, extra or duplicated hold still fails the `==`. Turning each set into a sorted list still catches a hold that names a different set of statements (for example `rest_of_march` in place of `april`). The test's guard on the statement-admission/hold path is as strict as before, and now gives the same verdict on every hash seed.
- Shared helpers: `holds()`/`conflict()` at `tests/test_balance_chain.py:97-106` are unchanged. The other call sites (the membership test at `:226` and the projection at `:583`) are unaffected.
- Gates: `T2-threat-model` reports "no security-relevant path touched", which matches what I found. `C4-verify` is UNVERIFIABLE (exit 77) by design for a test-only patch, as the brief says. That is a harness property, not a security finding, so I don't raise it here.

Nothing to raise. No NEEDS-HUMAN items.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] Validation — fitness-to-purpose — Decide whether the deterministic, exact hold check is sufficient to close #174 as a test-only fix. The evidence addresses the false CI failures without asking for a change to admission policy (`brief.md:17`, `tests/test_balance_chain.py:327`).
- [x] The `C4-verify` row in `check-gates.json` (`gate-logs/C4-verify.log`, exit 77, "no behavioral production change to revert") is the expected §6 item for a test-only patch. My independent re-run above matches the evidence the brief requires (13 red seeds pre-fix, 0 post-fix, mutation checks red). The human can clear it as the brief prescribes: re-run `PYTHONHASHSEED=29 … -k test_every_admitted_statement_whose_recheck_fails_is_named tests/test_balance_chain.py` on both trees. I found no defect.
- [x] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — no behavioral production change to revert (test-only or docs-only patch)
- [x] The Scope field says the other `holds(world)` assertions are "the exact-list comparisons at `:143`–`:583`". Two of them are not exact-list comparisons. `:226` is a membership test (`assert conflict(rest, JAN, LATER_ASOF) in holds(world)`). `:583` projects away the set (`[(kind, raiser) for kind, raiser, _ in holds(world)]`). This only matters if Do changes the helpers, for example making `holds()`/`conflict()` return `frozenset` or a sorted tuple. `:226` then still needs both sides changed the same way. The brief should list these two sites by name so Do and the reviewer don't assume every site is a list `==`.
- [x] The Falsifiability gate shape relies on `engine/scripts/run-verify.sh` exiting 77 (#165). That script is not in the target checkout. Glob for `engine/scripts/run-verify.sh` under `$PDCA_TARGET` finds nothing, and only `noxfile.py` exists. It presumably belongs to the PDCA harness, not autobook. The brief should say so. Otherwise a reviewer reading "`engine/scripts/run-verify.sh` puts `tests/test_balance_chain.py` in TESTS" may look for it in the patch's repository and conclude the claim cannot be checked. The human-verification path the brief prescribes (re-run `PYTHONHASHSEED=29` on both trees, plus the mutation check recorded in `build-notes.md`) still holds either way.
- [x] I could not independently confirm the 13-seed RED list because Bash was unavailable here. The brief says it was "verified at Plan", and the mechanism is sound. The human should treat the seed list as reported by the planner, not re-confirmed by this reviewer.

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass (stub oracles).
- Unproven / needs manual run: anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: merged-wider
- Iteration delta (if iterating):
- By / date: Eduard Ralph / 2026-12-09

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 3 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
