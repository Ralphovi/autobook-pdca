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

Review the audit that ties every review-file v1 conformance case to tests for each outcome or to a recorded reason for the gap.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm prior art by affected path before accepting the scope — the brief identifies earlier case tests, while the supplied one-commit history cannot establish what merged or was rejected (`brief.md:32`). |
| C2 Reproduction (red pre-fix) | PASS | The stashed base had 260 conformance cases and no audit entry point to catch a missing case or broken citation (`docs/design/specs/review-file/v1.md:2435`, `tests/test_review_file_cases.py:132`). |
| C3 Change | PASS | The six changed files are under `tests/`, and the restored audit accounts for all 260 IDs on the supplied integration base. This keeps the change within the test-audit scope (`brief.md:24`, `brief.md:27`, `tests/test_review_file_cases.py:132`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Accept the focused replay and frozen gates for this test-only change — 457 tests passed locally and all five audit faults went red, while the production-revert gate exited 77 as planned (`tests/test_review_file_cases.py:179`, `gate-logs/C4-verify.log:10`, `gate-logs/C4-ci.log:152`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Require an `unbuilt` exemption to match the part that needs the missing feature — I exempted C117’s working confirmation under #38 and the audit reported zero mismatches (`tests/test_review_file_cases.py:85`, `tests/review_file_cases.py:463`, `tests/test_review_file_examples.py:259`). |
| T1 Structure | PASS | The integration audit and its five failure checks run through pytest, and the frozen image collected the full suite (`tests/test_review_file_cases.py:132`, `tests/test_review_file_cases.py:179`, `tests/test_review_file_cases.py:298`, `gate-logs/C4-testenv-collect.log:41`). |
| T2 Shape | PASS | The scope is synthetic test data and assertions, with no change to ledger operations, dependencies or security-sensitive paths (`tests/test_review_file_examples.py:8`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | The coverage check uses a bounded collection subprocess in the test suite, and the focused replay completed in 16 seconds (`tests/test_review_file_cases.py:65`, `gate-logs/C4-ci.log:152`). |
| T4 Contribution | N/A | The PR description is drafted after Check. The contribution gate runs again at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Repair claims that leave a required outcome untested or unnamed — C225 cites a different refusal, C187 never has an earlier approval to preserve, and C331’s generic citation allows the fixed reason to change (`tests/review_file_cases.py:838`, `tests/review_file_cases.py:646`, `tests/review_file_cases.py:1191`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide how to track the 226 `untested` and 32 `defect` parts, and assign an issue to the previous split — #344 waits on the 258 open parts (`brief.md:12`, `brief.md:19`, `tests/test_review_file_cases.py:51`, `docs/design/specs/review-file/v1.md:2463`). |

## Findings for the next implementation pass

- **C5.** The #38 allowlist admits any part of C117. I replaced only the as-written confirmation's test with `Unbuilt("#38")` and kept the real test names and the open-part count. The comparison returned `[]`. The confirmation runs through `decide` today. The C117 exemption is owed only to the separate `apply --from` part. Bind the exemption to the part and add a regression check for this substitution. `tests/test_review_file_cases.py:40`, `tests/test_review_file_cases.py:85`, `tests/review_file_cases.py:463`, `docs/design/specs/review-file/v1.md:3014`.
- **T5, C225.** The pending `m` refusal cites the two-candidate ambiguity scenario. C225 calls for `m` on the single edited entry while the row still holds the old search match. The new C225 test only saves `a` and the file as written. My direct saves with `m` after the edit returned exit 5 with “`m` is not offered on this line” for both pending and approved states. Cite a test of that scenario or record the pending part as untested. `docs/design/specs/review-file/v1.md:3067`, `tests/review_file_cases.py:838`, `tests/test_review_candidates.py:775`, `tests/test_review_file_examples.py:519`.
- **T5, C187.** Omitting `5e6f70` must preserve the approvals already held in U1. The cited test renders one row at a time and compares the state against that starting point. I ran the same setup and confirmed it starts with no earlier approval. It can catch a lost match or claim, but it cannot catch deletion of those existing approvals. Name the approval-preservation outcome and test it with the prior approvals seeded, or mark that part untested. `docs/design/specs/review-file/v1.md:3040`, `tests/review_file_cases.py:646`, `tests/test_review_file_examples.py:591`.
- **T5, C331.** The generic form-error part claims a fixed diagnostic reason. Its citation for duplicate rows and posting lines checks the line-number prefix, and the shared helper excludes four fixture strings. The check would still pass if the reason for a duplicate changed. Record the fixed diagnostic separately for those scenarios and assert it or mark the gap. `docs/design/specs/review-file/v1.md:3130`, `tests/review_file_cases.py:1191`, `tests/test_decide.py:62`, `tests/test_decide.py:197`, `tests/test_decide.py:585`, `tests/test_decide.py:642`.
- **T5, C366 and C376.** Name the recovery after `propose` in C366 and the separate G5 outcome with the other match still present in C376. Both assertions already exist, but the list labels only the C366 refusal and groups the surviving and deleted match branches under C376's G4 label. The distinction matters because the human uses the list to see which recovery and rule-priority outcomes are covered. `docs/design/specs/review-file/v1.md:3164`, `docs/design/specs/review-file/v1.md:3174`, `tests/review_file_cases.py:1415`, `tests/review_file_cases.py:1487`, `tests/test_review_refusals.py:612`, `tests/test_review_refusals.py:765`.

## Evidence and sign-off

- I stashed the patch and checked the base, then popped it and verified that `patch.diff` reverse-applies cleanly. The base has both prerequisite test modules and 260 cases, 28 more than the brief's reference tip. The restored list has 650 labeled parts, with 316 citing tests, 76 unbuilt, 226 untested and 32 recorded defects. I ran the comparison on the restored list and injected a missing case, an extra case, a partless case, a missing test and an invalid reason. Each fault produced its corresponding diagnostic. `brief.md:24`, `tests/test_review_file_cases.py:105`.
- The local nox replay ran spelling and docs successfully. Pinned nox dependencies were unavailable offline, so I also ran pytest directly on Python 3.13 with cached runtime dependencies. That run passed 4,742 tests, skipped the Fava module and hit 118 Paperless socket failures in the sandbox. Access to the Docker daemon was denied. The frozen nox gate ran format, lint, types, 4,863 tests, licences, spelling and docs successfully. The frozen image collected 4,875 tests. The production-revert check reported that there was no production behavior to revert, as the brief anticipated. `tests/test_paperless.py:116`, `tests/test_paperless.py:788`, `brief.md:20`, `gate-logs/C4-ci.log:182`, `gate-logs/C4-testenv-collect.log:41`, `gate-logs/C4-verify.log:10`.
- The path-based history query covered all six changed paths, the spec and the earlier review-file tests named in the brief. It returned only synthetic base `4416bb6`. The scratch target has no remote or closed-work records. Sign-off needs the merged-history and closed or rejected work check for those paths. `brief.md:32`.
- All 32 defect entries say `to file`. The synthetic probes reproduced an unverified chosen match being pre-marked `m` and a subsequent attempt to reassert it being refused as no longer held. Sign-off needs to settle how these disagreements with v1 are tracked before freeze. The 20 `no issue` entries refer to the unbuilt previous split, including its refusal counted under C331. `tests/review_file_cases.py:79`, `tests/review_file_cases.py:81`, `tests/review_file_cases.py:1210`, `tests/review_file_cases.py:1319`, `docs/design/specs/review-file/v1.md:2463`.

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: review-file-case-audit (iteration 3)

I ran the patched tree in a scratch copy: 4860 passed, 1 skipped (Fava not installed). To test a coverage claim I changed the production code so that it breaks the case, ran the whole non-live suite, and then ran a probe of the case against the unchanged code. Every probe below passes on the unchanged code and fails on its mutant. So the code is right and the list is wrong.

## Refuted

- NEEDS-HUMAN [impl] — `tests/review_file_cases.py:585` (C152) and `:200` (C14, "`s` on an applied row: exit 5"): the coverage claimed for `applied` rows that hold a **match** does not exist. C152 is about a confirm and a chosen match, both applied, whose entries were edited (`docs/design/specs/review-file/v1.md:3033`). It has no create. The list relabels three of its parts "a create applied" and cites `tests/test_decide.py:1052`, whose only row is a create with no match. The real outcomes (the file without the two matched rows changes nothing; `s` on the matched row exits 5) are therefore neither tested nor listed as `untested`.
  - Mutant 1, at `src/autobook/pipeline/decide.py:582`: `?` or a missing row *withdraws* an applied row that has a match. The whole suite stays green.
  - Mutant 2, same function: `s` *skips* an applied row that has a match. The whole suite stays green.
  - Both are a wrong release or withdrawal, which criterion 6 puts first. C14's `s` is on the matched row `c9e2d5` too. Name the parts as the case has them, and test them with a matched row.
- NEEDS-HUMAN [impl] — `tests/review_file_cases.py:1104` (C309, "malformed IDs: exit 5") cites the abuse cases, but two of the case's malformed IDs are in none of them: `KHPV4Y` as `khpv4y` and as `HPV4Y` (`v1.md:3108`). The cited test uses `../etc` (`tests/test_decide.py:1402`). Making `_proposal` (`src/autobook/pipeline/review_parser.py:376`) look up `row_id.upper()`, or accept a five-character ending, leaves the whole suite green. Either change decides a row from an ID the specification refuses. Split the part, then test those two or mark them `untested`.
- NEEDS-HUMAN [impl] — `tests/review_file_cases.py:1309` (C348, "`.0` with another account: exit 5") names a test of another code state. C348 is C318's split, one the *user writes* on a plain row (`v1.md:3146`). The cited abort (`tests/test_decide.py:611`) edits `.0` of a split a *rule proposed*. Limiting the check at `src/autobook/pipeline/review_parser.py:564` to rows with a proposed split makes `decide` accept C348's file, and the whole suite stays green. The amount part (`:1308`) has the same wrong citation, although "a changed source posting" (`tests/test_decide.py:1567`) does cover it.
- NEEDS-HUMAN [impl] — outcomes are still missing from the list, against criterion 2 ("the list itself names every part"). This is the defect class returned for C335 last round. A reader cannot see that these are unclaimed, and `OPEN_PARTS` does not count them:
  - `tests/review_file_cases.py:1242` (C339): the one-part split rewritten as two parts is "accepted: a create of the split the user wrote" (`v1.md:3138`). It is not listed. A mutant that refuses every such rewrite survives the whole suite. This outcome approves a booking.
  - `:858` (C226): what the second review writes and records (A alone, marked `m`, `held_match` `chosen`, `v1.md:3068`) is not listed. Only the saves of that review are.
  - `:1241` (C338): the second file, E7 saved as written and accepted (`v1.md:3137`), is not in the one label.
  - `:1213` (C332): six files with six different outcomes, one of them exit 3, stand behind the single label "which of two faults is reported" (`v1.md:3131`).

## Weaker, for information

- `tests/review_file_cases.py:926` and `:937` (C231, "an expense typed over: queued" and "the part typed over: queued") cite only `tests/test_review_candidates.py:1853`, which runs these files through `decide --check`, so nothing recorded is asserted. A mutant that drops the `search` match on such an edit passes the cited test. `test_c364_an_edit_that_changes_a_search_is_kept_and_creates_nothing` catches it, so the behaviour is guarded and only the citation is short.
- `BUILT_BY` (`tests/test_review_file_cases.py:40`) allows a reason per case, not per part. Relabelling C229's ordinary "`s`: skipped, then `m` exit 3" as `Unbuilt("#127")`, with `OPEN_PARTS` lowered by one, gives no failure. That needs a deliberate edit of the constant, and the brief leaves the truth of a label to the reviewer.

## Attempted, could not refute

- **The comparison and its permanent tests.** The five failures of criterion 1 each go red on their own input, and a cited name that pytest does not collect is rejected.
- **`untested` hiding a contradiction (last round's finding).** I probed parts of about 30 cases now marked `untested`, among them C14, C119, C128, C132, C134, C143, C144, C199, C209, C304, C315 to C318, C325, C332, C335, C336, C338, C339, C341, C344 and C345. The unchanged code does what the case says in every one. I did not probe the rest of the 226.
- **The gates.** `C4-verify` exit 77 is what the brief predicts for a change to tests only, not a fault. `gate-logs/C4-ci.log:152` (4863 passed) fits my run. My first run failed `test_every_case_of_the_specification_is_tested_or_on_record_why_not` only because I had set a relative `PYTHONPATH`; with an absolute one it passes.
- **Scope.** The patch changes nothing under `src/`.

<!-- pdca:leaf-complete -->

### Advisory — security-review

Attacker-reachable inputs this diff touches: **none** (no attacker-reachable input touched).

The patch adds or changes six files, all under `tests/`. Nothing under `src/`, `docs/`, the configuration or the dependencies changes, so no path from a statement file, memo, saved review file, paperless metadata, model answer or rule pack behaves differently.

## Findings

No finding.

## What was checked

- **Personal data in a fixture (High in the threat model).** I read the new tests and searched the whole patch for IBAN-shaped strings, URLs and tokens. The names (`SHOP ONE`, `GROCER ONE`, `Zeta Markt`), accounts and bank IDs (`ACCT-0002`, `111000`) are invented. I found no real-looking memo, IBAN, credential or correspondent.
- **Hidden characters in the patch.** There is no raw bidirectional or zero-width character. The U+202E in `tests/test_review_file_examples.py:943` is written as an escape.
- **Money through a float.** `tests/test_review_file_examples.py:720` formats cents with `Decimal`. All other new amounts are integer cents or literal text.
- **Program start.** `tests/test_review_file_cases.py:68` runs pytest's collection with `sys.executable`, an argument list, no shell and a timeout. No external data reaches the command. It is test code, so the rule that Autobook starts only `secret-tool` does not apply. The `live_paperless` tests stay deselected.
- **Isolation from the user's data.** The new tests' fixtures point `HOME`, `XDG_DATA_HOME` and `XDG_CONFIG_HOME` at a temporary directory (`tests/test_review_file_examples.py:99`), so they do not open the user's staging store or ledger.
- **Changed test helpers.** All three got stricter. `tests/test_decide.py:197` and `tests/test_review_candidates.py:216` now also require a refusal to leave the ledger byte-identical. `tests/test_review_refusals.py:327` compares the whole message, so a refusal that quotes the staged account fails.
- **Unfriendly paths in the new tests.** They cover choices and confirms repeated after the entry was edited or deleted, a stale review undoing a later decision, creates over a lost match, exchanged split accounts, and an account name that escaping changes.

## Notes, not findings

- **Untested double-booking guards.** The list marks 226 parts `untested` and 32 `defect`; `tests/test_review_file_cases.py:53` pins the total at 258. This is disclosed and is the brief's own limit. If the human picks which to write first, C67 and C68 (`tests/review_file_cases.py:330`, `:333`) are good candidates. They guard an `a` saved with a wrong or extra `u` over an automatic trade match: C67 wrong would create a second booking, C68 wrong would confirm a match against the user's mark. By reading, the present code refuses both (`src/autobook/pipeline/review_parser.py:843`).
- **Recorded defects.** `tests/review_file_cases.py:89` and `:101` describe behaviour that exists without this patch. The patch does not make it worse, so I do not rate it here.

## Limits

I did not run the tests: the system Python here has no `beancount`. The conclusions come from reading the patch and the target source, plus the frozen gate logs. `gate-logs/C4-ci.log` shows the gate passing, and `gate-logs/T2-threat-model.log` reports no security-relevant path touched. No finding depends on a run.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Confirm prior art by affected path before accepting the scope — the brief identifies earlier case tests, while the supplied one-commit history cannot establish what merged or was rejected (`brief.md:32`).
- [ ] C4 Verification (red→green) — Accept the focused replay and frozen gates for this test-only change — 457 tests passed locally and all five audit faults went red, while the production-revert gate exited 77 as planned (`tests/test_review_file_cases.py:179`, `gate-logs/C4-verify.log:10`, `gate-logs/C4-ci.log:152`, `gate-logs/C4-testenv-collect.log:41`).
- [ ] C5 Causal adequacy — Require an `unbuilt` exemption to match the part that needs the missing feature — I exempted C117’s working confirmation under #38 and the audit reported zero mismatches (`tests/test_review_file_cases.py:85`, `tests/review_file_cases.py:463`, `tests/test_review_file_examples.py:259`).
- [ ] T5 Judgment — Repair claims that leave a required outcome untested or unnamed — C225 cites a different refusal, C187 never has an earlier approval to preserve, and C331’s generic citation allows the fixed reason to change (`tests/review_file_cases.py:838`, `tests/review_file_cases.py:646`, `tests/review_file_cases.py:1191`).
- [ ] Validation — fitness-to-purpose — Decide how to track the 226 `untested` and 32 `defect` parts, and assign an issue to the previous split — #344 waits on the 258 open parts (`brief.md:12`, `brief.md:19`, `tests/test_review_file_cases.py:51`, `docs/design/specs/review-file/v1.md:2463`).
- [ ] `tests/review_file_cases.py:585` (C152) and `:200` (C14, "`s` on an applied row: exit 5"): the coverage claimed for `applied` rows that hold a **match** does not exist. C152 is about a confirm and a chosen match, both applied, whose entries were edited (`docs/design/specs/review-file/v1.md:3033`). It has no create. The list relabels three of its parts "a create applied" and cites `tests/test_decide.py:1052`, whose only row is a create with no match. The real outcomes (the file without the two matched rows changes nothing; `s` on the matched row exits 5) are therefore neither tested nor listed as `untested`.
- [ ] `tests/review_file_cases.py:1104` (C309, "malformed IDs: exit 5") cites the abuse cases, but two of the case's malformed IDs are in none of them: `KHPV4Y` as `khpv4y` and as `HPV4Y` (`v1.md:3108`). The cited test uses `../etc` (`tests/test_decide.py:1402`). Making `_proposal` (`src/autobook/pipeline/review_parser.py:376`) look up `row_id.upper()`, or accept a five-character ending, leaves the whole suite green. Either change decides a row from an ID the specification refuses. Split the part, then test those two or mark them `untested`.
- [ ] `tests/review_file_cases.py:1309` (C348, "`.0` with another account: exit 5") names a test of another code state. C348 is C318's split, one the *user writes* on a plain row (`v1.md:3146`). The cited abort (`tests/test_decide.py:611`) edits `.0` of a split a *rule proposed*. Limiting the check at `src/autobook/pipeline/review_parser.py:564` to rows with a proposed split makes `decide` accept C348's file, and the whole suite stays green. The amount part (`:1308`) has the same wrong citation, although "a changed source posting" (`tests/test_decide.py:1567`) does cover it.
- [ ] outcomes are still missing from the list, against criterion 2 ("the list itself names every part"). This is the defect class returned for C335 last round. A reader cannot see that these are unclaimed, and `OPEN_PARTS` does not count them:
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
- Iteration delta (if iterating): Auto-iterate (round 3): rebuilding for the implementation-level findings — C4 Verification (red→green) — Accept the focused replay and frozen gates for this test-only change — 457 tests passed locally and all five audit faults went red, while the production-revert gate exited 77 as planned (`tests/test_review_file_cases.py:179`, `gate-logs/C4-verify.log:10`, `gate-logs/C4-ci.log:152`, `gate-logs/C4-testenv-collect.log:41`).; C5 Causal adequacy — Require an `unbuilt` exemption to match the part that needs the missing feature — I exempted C117’s working confirmation under #38 and the audit reported zero mismatches (`tests/test_review_file_cases.py:85`, `tests/review_file_cases.py:463`, `tests/test_review_file_examples.py:259`).; T5 Judgment — Repair claims that leave a required outcome untested or unnamed — C225 cites a different refusal, C187 never has an earlier approval to preserve, and C331’s generic citation allows the fixed reason to change (`tests/review_file_cases.py:838`, `tests/review_file_cases.py:646`, `tests/review_file_cases.py:1191`).; `tests/review_file_cases.py:585` (C152) and `:200` (C14, "`s` on an applied row: exit 5"): the coverage claimed for `applied` rows that hold a **match** does not exist. C152 is about a confirm and a chosen match, both applied, whose entries were edited (`docs/design/specs/review-file/v1.md:3033`). It has no create. The list relabels three of its parts "a create applied" and cites `tests/test_decide.py:1052`, whose only row is a create with no match. The real outcomes (the file without the two matched rows changes nothing; `s` on the matched row exits 5) are therefore neither tested nor listed as `untested`.; `tests/review_file_cases.py:1104` (C309, "malformed IDs: exit 5") cites the abuse cases, but two of the case's malformed IDs are in none of them: `KHPV4Y` as `khpv4y` and as `HPV4Y` (`v1.md:3108`). The cited test uses `../etc` (`tests/test_decide.py:1402`). Making `_proposal` (`src/autobook/pipeline/review_parser.py:376`) look up `row_id.upper()`, or accept a five-character ending, leaves the whole suite green. Either change decides a row from an ID the specification refuses. Split the part, then test those two or mark them `untested`.; `tests/review_file_cases.py:1309` (C348, "`.0` with another account: exit 5") names a test of another code state. C348 is C318's split, one the *user writes* on a plain row (`v1.md:3146`). The cited abort (`tests/test_decide.py:611`) edits `.0` of a split a *rule proposed*. Limiting the check at `src/autobook/pipeline/review_parser.py:564` to rows with a proposed split makes `decide` accept C348's file, and the whole suite stays green. The amount part (`:1308`) has the same wrong citation, although "a changed source posting" (`tests/test_decide.py:1567`) does cover it.; outcomes are still missing from the list, against criterion 2 ("the list itself names every part"). This is the defect class returned for C335 last round. A reader cannot see that these are unclaimed, and `OPEN_PARTS` does not count them:. Deferred, not addressed here: 10 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-26

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 9 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
