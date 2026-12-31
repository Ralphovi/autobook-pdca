# Result — issue 343 / review-file-case-audit

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: 
- Success criterion: A test keeps the cases and the tests together, and the audit behind it has been made:
  1. `tests/test_review_file_cases.py` reads the case IDs from *Conformance* in `v1` and compares them with a list kept in `tests/`. The list gives every case its **parts**, each with a short label, and for each part either the tests that cover it, by name, or one of criterion 3's reasons. The test fails for a case that is not in the list, for a listed case that `v1` does not have, for a case without a part, for a named test that does not exist, and for a reason that criterion 3 does not allow or that lacks what it asks for. The comparison is a function that takes the text of `v1`, the list and the tests' names. **Each of the five failures has its own permanent test** on small synthetic input.
  2. **By part.** Many cases hold several files or outcomes. A test of one part does not cover the case: the list itself names every part, so that a reader sees what is claimed. An ID in a test is no evidence until the test has been read against the case: in `tests/test_review_no_reject.py` (`:119`, `:176`, `:398`, `:465`) C1 to C4 are labels of its own, and C207 is withdrawn. `build-notes.md` gives the `path:line` of the test for every part, and says for every corrected or doubtful case how it was judged.
  3. **Allowed reasons.** Any other uncovered part gets a test in this change.
     - `unbuilt`, with the issue that builds it. For a part that needs `apply`, `resolve`, the journal or the writer lock, or a row that is back after `resolve --reject`: #38. The judgement `u`: #127. The version gate: #46. The document hint: #41. The previous split (C352 to C357, which `v1` itself says "is not built yet"): no issue exists, so the entry says "no issue", `build-notes.md` drafts one, and §6 gets it.
     - An `unverified` or `approved` row is **not** by itself a reason. Where a status set by hand in staging, or the renderer called directly, reaches the outcome, the part gets a test, as `tests/test_review_no_reject.py:365` (C190) and `:441` (C244) do.
     - Another feature that turns out to be missing is `unbuilt` only where `v1` or chapter 5 says that it is not built. Else it is a `defect`.
     - `defect`, with one sentence (criterion 4). The test accepts it, so a defect that is found does not make the gate red. The entry names the issue, or "to file" until the human has filed it.
     - `untested`, only under criterion 6.
  4. **A case that the code contradicts.** Where `0005` settles it and only the case is wrong, against its own requirement in R1 to R13 too, the case is corrected here, and `build-notes.md` cites the passage. In every other situation the change does not decide it: the code is wrong; 0005 is silent; or the requirement says the same wrong thing as the case, so that correcting the case alone would make `v1` contradict itself. Then the part is listed as `defect` with one sentence, `build-notes.md` drafts an issue for it, and §6 gets it as NEEDS-HUMAN. No code is changed to make a case pass.
  5. `nox -s gate` passes.
  6. **A limit on the size.** All 232 cases are read and listed. If more than 60 parts need a new test, this change writes those where a wrong result would book, approve, release or withdraw something, up to 60, and lists the rest as `untested`. `build-notes.md` counts them and drafts one issue for them, and §6 gets it. #344 does not start while an `untested` or a `defect` is in the list.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: 

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: new-feature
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

Audit the review-file v1 conformance cases against collected tests and record the reason for each uncovered outcome before the specification is frozen.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The draft makes conformance depend on the stated outcome of each case, and the brief defines the permitted exceptions and the decision point before #344 (`docs/design/specs/review-file/v1.md:2435`, `brief.md:9`, `brief.md:19`). |
| C2 Reproduction (red pre-fix) | PASS | The stashed base had 260 cases and 19 valid case IDs cited in tests. Running the new audit entry point there exited 4 because the file was absent, reproducing the missing check (`docs/design/specs/review-file/v1.md:2437`, `tests/test_review_file_cases.py:308`). |
| C3 Change | PASS | The nine changed paths are all tests. The audit and synthetic examples are within the requested scope for documenting coverage before freeze (`tests/review_file_cases.py:1`, `tests/test_review_file_examples.py:128`, `brief.md:27`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Accept the audit replay for this test-only change — 917 focused tests passed after restore and all five injected faults went red. The production-revert gate exited 77 as planned. Frozen CI and image collection passed (`tests/test_review_file_cases.py:308`, `gate-logs/C4-verify.log:10`, `gate-logs/C4-ci.log:152`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Keep known contradictions visible until resolved — replacing C191's recorded defect with `Untested` returned zero mismatches, dropping the explanation and issue obligation while the combined count stayed at 382 (`tests/review_file_cases.py:753`, `tests/test_review_file_cases.py:301`). |
| T1 Structure | PASS | The case inventory can be read by outcome, and citations are resolved against pytest collection. The comparison can be exercised independently with small inputs (`tests/review_file_cases.py:3`, `tests/test_review_file_cases.py:232`, `tests/test_review_file_cases.py:273`). |
| T2 Shape | PASS | The patch stays on synthetic review fixtures and audit data, consistent with the threat-model gate's path check. The refusal helpers verify staging and ledger preservation (`tests/test_review_candidates.py:218`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | Production runtime is outside the scope of this test-only patch. The focused replay exercised rendering and decision recording on synthetic ledgers (`tests/test_review_file_examples.py:298`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution gate runs its substantive audit at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Correct the coverage claims before relying on them for conformance — C87 checks the line count without checking kind, C115 credits an unasserted `fx_offered` value, and C54 cites an out-of-scope fixture for a rule-excluded row (`tests/review_file_cases.py:445`, `tests/review_file_cases.py:538`, `tests/review_file_cases.py:361`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether to accept the inventory as the record for this round, file the remaining work, and hold #344 — 340 parts are `untested`, 42 defect parts are marked `to file`, and the previous-split work still needs a tracker (`tests/test_review_file_cases.py:218`, `tests/review_file_cases.py:89`, `tests/review_file_cases.py:1574`, `brief.md:19`). |

### Evidence and sampled findings

- I stashed the patch in the disposable target, ran the audit entry point, restored the patch, and checked that it matched `patch.diff`. On Python 3.13 with cached runtime packages, the eight affected test modules passed. In a separate replay against 1,769 collected test names, the intact comparison returned `[]`. Removing a case or its only part, adding an unknown case, naming an uncollected test, and supplying a disallowed reason each produced its expected diagnostic. `typos` and the docs checks passed locally. The fresh local `nox` run was blocked by package installation and Docker denied access to its socket. The frozen logs show 4,882 passing CI tests, successful lint, types and licence sessions, and 4,894 tests collected in the built image (`tests/test_review_file_cases.py:370`, `gate-logs/C4-ci.log:152`, `gate-logs/C4-ci.log:183`, `gate-logs/C4-testenv-collect.log:41`).
- **C5.** With the real inventory and collected names, changing only C191's “the review after it: `-` on F's line” from `Defect` to `Untested` passed validation. Explicitly protect the distinction for known defects so an unresolved contradiction keeps its reason and tracker status (`tests/review_file_cases.py:751`, `tests/test_review_file_cases.py:252`, `tests/test_review_file_cases.py:301`).
- **T5.** C87 requires two `m` lines. The cited test asserts two candidate lines and `no_chosen_match`. C115 requires `fx_offered` to be false under `full`, where the flag does not affect whether the `m` is accepted. Its cited test asserts the offer and the resulting chosen match. The same flag is recorded as `untested` for C107. C54's test stages `disposition="out_of_scope"`, while the case requires the rule-excluded row. Assert the missing outcomes or record the affected parts as uncovered (`docs/design/specs/review-file/v1.md:2955`, `docs/design/specs/review-file/v1.md:2984`, `docs/design/specs/review-file/v1.md:3012`, `tests/test_review_candidates.py:786`, `tests/test_review_candidates.py:2150`, `tests/test_review_no_reject.py:318`, `tests/review_file_cases.py:515`).
- **Prior art.** I queried merged `main` history by each of the nine affected paths. The returned history includes the original renderer and `decide` work. The closed-unmerged PR search returned zero, and searches for a closed conformance audit found no earlier equivalent. The brief records the rejected attempts on these audit paths (`brief.md:44`, `brief.md:49`, `brief.md:54`). [Renderer PR](https://github.com/Ralphovi/autobook/pull/213), [decide PR](https://github.com/Ralphovi/autobook/pull/225).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Advisory review — adversary — NOT COMPLETED

<!-- pdca:leaf-status human-empty -->

Failure class: **substantive — needs a human.** The leaf ran but did not yield a usable verdict; do not assume an infra blip. See `check-advisory-adversary.error.log` in this bundle for the captured error.

- NEEDS-HUMAN — advisory leaf 'adversary' did not produce findings (leaf failed: Command '['systemd-run', '--user', '--scope', '--quiet', '--collect', '--property', 'MemoryMax=6G', '--property', 'MemorySwapMax=0', '--property', 'ManagedOOMMemoryPressure=kill', '--', 'claude', '-p', '--agent', 'adversary', '--permission-mode', 'auto', '--disallowedTools', 'mcp__*', '--allowedTools', 'Read,Bash,Grep,Glob', '--model', 'opus', '--effort', 'high', '--setting-sources', 'project', '--output-format', 'stream-json', '--verbose']' died with <Signals.SIGKILL: 9>.); re-run it or adjudicate by hand.

### Advisory — security-review

**Attacker-reachable inputs this diff touches: none (no attacker-reachable input touched).** All nine files are under `tests/`. Nothing under `src/`, `docs/`, the configuration or the dependencies changes, so no statement, memo, ledger, review-file, paperless or model input reaches new or changed production code.

## Findings

No findings.

## What I checked

The tests feed invented input to the review-file parser, which the threat model lists as untrusted input 5. I read them for what a test-only change can still break.

- **Weaker refusal checks: none found.** The hunks I read keep or tighten the assertions.
  - `World.refused` now also requires the ledger to be byte-identical, and still checks that no secret is quoted (`tests/test_decide.py:197`).
  - The abort and abuse tests compare the whole message with fixed text and a line number, instead of searching for a fragment. A refusal that quoted a memo or account would now fail there.
  - `Books.refused` and `Books.accepted` also compare the ledger bytes (`tests/test_review_candidates.py:208`).
- **Hostile input is covered beyond the friendly path.** New abuse cases cover a lower-case ID, a five-character ID, a longer ending of a row's ID and a five-digit posting number. A destination holding U+202E is shown not to be pre-marked `a` (`tests/test_review_file_examples.py:1261`).
- **Personal data in fixtures: none found.** The added names, accounts and IDs I read are invented (`ACCT-0002`, `Zeta Markt`, `SHOP ONE`). A search of the patch found no IBAN-like string, e-mail address or credential. It holds no raw bidi or control character; U+202E appears only as an escape.
- **Money: no float.** The one conversion in the new tests is `Decimal(cents) / 100`.
- **Process start.** `collected_names` starts this Python interpreter with a fixed argument list, no shell, a timeout and `--collect-only` (`tests/test_review_file_cases.py:235`). It is test code and takes no untrusted value. It deselects the live paperless tests.
- **User data.** The new fixtures point `HOME`, `XDG_DATA_HOME` and `XDG_CONFIG_HOME` at a temporary directory (`tests/test_review_file_examples.py:103`), so the tests do not open the user's own staging store.

## Limits

- The list records contradictions between `v1` and the code as `Defect`, for example a trade line shown as `(none)` that accepts a typed account (`tests/review_file_cases.py:114`). That behaviour predates this patch, and brief criterion 4 already sends each one to the human, so I do not raise or rate them here.
- 382 parts are on record as `untested` or `defect` (`tests/test_review_file_cases.py:220`). I did not judge whether each named test covers its part; that belongs to the reviewer's sample.
- I did not re-run the suite. The frozen log shows 4882 passed and 15 deselected (`gate-logs/C4-ci.log:152`).

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C4 Verification (red→green) — Accept the audit replay for this test-only change — 917 focused tests passed after restore and all five injected faults went red. The production-revert gate exited 77 as planned. Frozen CI and image collection passed (`tests/test_review_file_cases.py:308`, `gate-logs/C4-verify.log:10`, `gate-logs/C4-ci.log:152`, `gate-logs/C4-testenv-collect.log:41`).
- [ ] C5 Causal adequacy — Keep known contradictions visible until resolved — replacing C191's recorded defect with `Untested` returned zero mismatches, dropping the explanation and issue obligation while the combined count stayed at 382 (`tests/review_file_cases.py:753`, `tests/test_review_file_cases.py:301`).
- [ ] T5 Judgment — Correct the coverage claims before relying on them for conformance — C87 checks the line count without checking kind, C115 credits an unasserted `fx_offered` value, and C54 cites an out-of-scope fixture for a rule-excluded row (`tests/review_file_cases.py:445`, `tests/review_file_cases.py:538`, `tests/review_file_cases.py:361`).
- [ ] Validation — fitness-to-purpose — Decide whether to accept the inventory as the record for this round, file the remaining work, and hold #344 — 340 parts are `untested`, 42 defect parts are marked `to file`, and the previous-split work still needs a tracker (`tests/test_review_file_cases.py:218`, `tests/review_file_cases.py:89`, `tests/review_file_cases.py:1574`, `brief.md:19`).
- [ ] leaf produced no usable verdict (needs a human) — advisory leaf 'adversary' did not produce findings (leaf failed: Command '['systemd-run', '--user', '--scope', '--quiet', '--collect', '--property', 'MemoryMax=6G', '--property', 'MemorySwapMax=0', '--property', 'ManagedOOMMemoryPressure=kill', '--', 'claude', '-p', '--agent', 'adversary', '--permission-mode', 'auto', '--disallowedTools', 'mcp__*', '--allowedTools', 'Read,Bash,Grep,Glob', '--model', 'opus', '--effort', 'high', '--setting-sources', 'project', '--output-format', 'stream-json', '--verbose']' died with <Signals.SIGKILL: 9>.); re-run it or adjudicate by hand.
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — no behavioral production change to revert (test-only or docs-only patch)
- [ ] **Criteria 1, 3 and 4 contradict each other on `defect`.** Criterion 1 makes the test fail for "a reason that is not one of criterion 3's". Criterion 4 requires a part to be "listed as `defect`", which criterion 3 does not name. Taken literally, the first real defect found makes the gate red (criterion 5), and code may not be changed to fix it. Fix: make `defect` an explicit allowed kind, and say what the test requires of it (a sentence, and an issue reference or a placeholder until the drafted issue is filed).
- [ ] **The allowed reasons leave out a block that `v1` itself says is unbuilt.** *Conformance* (tip, line 2243) says: "C352 to C357 are of the previous split (R10), which is not built yet." None of criterion 3's reasons (#38, #127, #46, #41) covers this. "Any other uncovered part gets a test in this change" then asks for tests of missing behaviour, with `src/` out of scope. Calling it a `defect` would misreport planned work. Fix: add the reason with its issue, or state that a named prerequisite builds it. Also say what Do does when it meets another unbuilt feature.
- [ ] **The baseline of 24 cases named by ID is wrong, and it shows a trap for the audit.** The `git grep` counts any `C<n>` string. In `tests/test_review_no_reject.py` (tip, lines 119, 176, 398, 465), `C1` to `C4` label something else. Its `C4` is "without `x`, a `pending` row takes what it took before", but `v1`'s C4 is a file with an unknown candidate ID, exit 5 (tip, line 2698). `C207` (`tests/test_decide.py:1292`, tip) is withdrawn and has no case row. That leaves 19 real case IDs, not 24. Fix: correct the number, and tell Do that an ID in a test is no evidence of coverage until the test is read against the case.
- [ ] **The reason "the writer and `unverified` rows (#38)" is too broad and can excuse cases that are testable today.** At the tip, tests already cover such rows by setting the status by hand: `tests/test_review_no_reject.py:365` (C190, "with the status set by hand until a run can leave it (#38)") and `:441` (C244). As worded, a whole `unverified` case could be listed as uncovered and still pass the test. Fix: limit the reason to parts that need `apply`, `resolve` or a run that leaves the row `unverified`, and require a test wherever a hand-set status reaches the outcome.
- [ ] **The gate cannot verify the main claim, that the cases are covered.** The test checks only that IDs match, that named tests exist and that reasons are allowed. An entry that maps a case to an unrelated existing test passes, and so does a many-part case whose missing parts are not listed. The per-part judgement of criterion 2 lives only in `build-notes.md`, one line per case, although the brief says "Many cases hold several files or outcomes". Fix: have the list itself name each part and the test for it, and give Check a concrete procedure, such as reading a stated sample of cases against the cited `path:line`.
- [ ] **One of the four failure conditions has no red run.** Criterion 1 promises a failure for a missing case, an unknown listed case, a test that does not exist and a reason that is not allowed. *Falsifiability* shows three runs: an entry removed, a case row added, a test that does not exist. The first two both exercise the missing-case check, so neither the unknown listed case nor the bad reason is shown red. Fix: add those two runs, preferably as permanent negative tests on synthetic input rather than one-off runs in `build-notes.md`.
- [ ] **The stated target and the measured base differ, and the dependencies do not visibly close the gap.** The brief targets `main`, but there the same commands give 216 cases and 6 IDs, not 232 and 24. `b78e296` is not an ancestor of `main`. Two of the four prior-art files, `tests/test_review_candidates.py` and `tests/test_review_no_reject.py`, do not exist on `main`. The code and cases measured come from integrated bundles such as 294, 299, 303 and 309, while `Depends on` names only 341 and 342, both `PLANNED` in `dependency-state.json`. Fix: confirm that 341 and 342 bring in that stack, or declare the missing prerequisites, and require Do to recount on its actual base.
- [ ] **The scope is several changes of unbounded size, not one logical fix.** "The list, its test, the missing tests, and wrong cases" combines a traceability check, tests for every remaining testable part of 232 multi-part cases, and edits to a normative specification. By the brief's own count, about 208 cases are not named in any test, and no estimate says how many need new tests. Fix: split off at least the bulk test writing (for example by R1 to R6 and R7 to R13), or set a size limit and a rule for what happens beyond it. If the list lands first, it needs an interim reason for cases not yet audited.
- [ ] **Criterion 4 does not cover a case that is wrong because its rule is wrong.** It lets Do correct a case where `0005` settles it, but the scope excludes "new rules". If a requirement R1 to R13 says the same wrong thing as the case, correcting the case alone leaves `v1` contradicting itself just before the freeze. The criterion also does not say what to do when a case contradicts its own requirement while the code follows one of them. Fix: say whether the matching requirement text may be corrected too, or send both situations to NEEDS-HUMAN.
- [ ] C3 Change — Confirm how the 60-part limit applies to this cut. Sixty new test functions are the sole citations for 62 listed parts, while approval and withdrawal scenarios are still deferred. The decision determines the scope of the follow-up before #344. `brief.md:19`, `tests/review_file_cases.py:756`, `tests/review_file_cases.py:764`
- [ ] C1 Spec — Confirm prior art by affected path in merged and closed or rejected work. The supplied snapshot has one base commit and no remote, so it supports the recount but cannot substantiate the brief’s prior-art conclusion (`brief.md:32`).
- [ ] **Two approval guards have no test, and the list leaves both `untested`** (no live defect, so not rated; if either regressed, the result would be in the threat model's Critical or High class, a booking other than what the review showed). The 60-part limit of criterion 6 is used up (59 parts are covered only by the new file), so this is a choice of order or limit, not a missed step. Decide whether these go first in the `untested` follow-up issue, or are swapped in now.
- [ ] C1 Spec — Confirm prior art by affected path before accepting the scope — the brief identifies earlier case tests, while the supplied one-commit history cannot establish what merged or was rejected (`brief.md:32`).

## 7. Proven / not proven
- Proven by which oracle: gates overall = unverifiable; passed: C4-ci (./engine/nox.sh gate), C4-testenv-collect (./engine/scripts/check-testenv-collect.sh).
- Unproven / needs manual run: C4-verify (unverifiable), T4-contribution (deferred); and anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: iterated-to-Do
- Iteration delta (if iterating): Sign-off (human): fix the two implementation findings of round 4. The approach, the list and the rest of the patch stand; start from the previous attempt and do not redo them. 1. T5, wrong coverage claims in `tests/review_file_cases.py`. All three were checked against v1 and the cited tests, and hold: - C54 ("`m` on a rule-excluded row") cites `test_a_copy_hides_the_m_that_gives_the_entry_of_a_no_create_row_up`, which stages `disposition="out_of_scope"`. The case needs a rule-excluded row. - C87 ("two candidate lines of kind `m`") cites `test_an_ambiguous_line_takes_no_m`, which asserts only that there are two lines and the offer `no_chosen_match`. The kind is never asserted. - C115 ("`m` under `full`, `fx_offered` false") cites `test_m_confirms_the_entry_of_a_row_the_fx_gate_holds`, which never asserts `fx_offered`. C107 lists the same flag as `untested`. For each: assert the missing outcome in a test that drives the case's own state, or split the part and list what is not covered as `untested`. Correct `OPEN_PARTS` to match. Look through the other covered parts for the same two faults: a cited test with another kind of row than the case, and an outcome named in the label that the test does not assert. 2. C5, a known contradiction can be relabelled unseen. Changing C191's "the review after it: `-` on F's line" from `Defect` to `Untested` gives no mismatch, because `OPEN_PARTS` counts both kinds together (382). Make the comparison in `tests/test_review_file_cases.py` fail when a recorded `defect` becomes `untested`, so that its sentence and its issue cannot be dropped silently, and give that failure a permanent test on small synthetic input. No change under `src/`. The other §6 items were not decided in this round.
- By / date: Eduard Ralph / 2026-12-26

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 9 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
