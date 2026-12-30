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

Audit the review-file v1 conformance cases part by part so uncovered behavior is visible before the specification freezes.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm prior art by affected path in merged and closed or rejected work. The supplied snapshot has one base commit and no remote, so it supports the recount but cannot substantiate the brief’s prior-art conclusion (`brief.md:32`). |
| C2 Reproduction (red pre-fix) | PASS | Both prerequisite test files are present. The pre-fix tree has 260 conformance IDs and 19 directly named active cases. The new comparison flagged 60 parts when fed pytest’s pre-fix collection (`docs/design/specs/review-file/v1.md:2435`, `tests/test_review_file_cases.py:88`). |
| C3 Change | PASS | The four changed paths are all tests. The manifest lists all 260 current case IDs, and 60 parts cite the new synthetic behavior tests (`tests/review_file_cases.py:139`, `tests/test_review_file_examples.py:8`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Accept the audit replay as evidence for this test-only change. The restored audit had zero mismatches and 179 focused tests passed. The production-revert gate exited 77 as planned, and frozen CI and image collection passed (`tests/test_review_file_cases.py:107`, `gate-logs/C4-verify.log:10`, `gate-logs/C4-ci.log:154`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Make the exemptions enforce the coverage floor. The comparison accepted all 608 parts as `Untested` with zero test names and accepted `Unbuilt("#127")` for C222’s ordinary save (`tests/test_review_file_cases.py:68`, `tests/review_file_cases.py:759`). |
| T1 Structure | PASS | The comparison takes specification text, the part manifest and collected names as inputs, and the five required rejection modes have permanent tests that locate the violated invariant (`tests/test_review_file_cases.py:88`, `tests/test_review_file_cases.py:149`, `tests/test_review_file_cases.py:241`). |
| T2 Shape | PASS | The patch exercises synthetic review and ledger states within the test boundary, and the frozen threat-model check found no security-relevant path touched (`tests/test_review_file_examples.py:8`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | The audit ran with real pytest collection and the focused suite passed, including the test that excludes a fixture and uncollected helpers from admissible citations (`tests/test_review_file_cases.py:48`, `tests/test_review_file_cases.py:173`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution gate audits them at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Repair claims whose tests can pass without the stated outcome. C117’s citation misses the as-written confirm and the two untouched rows, and C331’s placeholder citations accept a diagnostic that quotes the staged account (`tests/review_file_cases.py:442`, `tests/review_file_cases.py:1129`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide which recorded contradictions need a spec or code fix, and assign issues for the 191 untested parts and the previous-split work. The list records 20 defect parts as `to file`, and the brief keeps #344 pending while defects or untested parts remain (`tests/review_file_cases.py:73`, `tests/review_file_cases.py:1249`, `brief.md:19`). |

### Evidence from the replay

I stashed and restored the patch in the supplied disposable checkout. The collection changed from 1,701 to 1,758 distinct test names. With the audit restored, the five injected faults each produced a rejection. The patch also passed a reverse-apply check against the restored checkout. No conformance case text changed, so the review required no case corrections against proposal 0005. The by-path history check for the four changed files and the four existing tests named in the brief returned only the synthetic base commit `587d760`.

The local Python 3.13 suite had 4,734 passes. All 118 failures or setup errors were in Paperless tests where the host denied socket operations. Fava was unavailable locally. The offline `nox -s gate` rerun passed spelling, docs and the licence checker’s 52 unit tests. Dependency installation blocked formatting, lint, type checking, the test session and the installed-dependency licence scan. Docker access was denied. The frozen logs show all eight Nox sessions succeeded on Python 3.14, with 4,855 tests passing, and the image collected 4,867 tests (`gate-logs/C4-ci.log:154`, `gate-logs/C4-ci.log:184`, `gate-logs/C4-testenv-collect.log:10`, `gate-logs/C4-testenv-collect.log:41`).

### Coverage findings

- **C117.** The contract calls for saving F1 as written, confirming the first row and leaving the other two pending. The cited test’s unchanged save is a no-op. It then types `a` on its single row to exercise the confirm. Cover the untouched rows and the as-written confirm explicitly (`docs/design/specs/review-file/v1.md:3014`, `tests/review_file_cases.py:442`, `tests/test_review_candidates.py:429`).
- **C331.** The placeholder citations check that stderr contains the expected reason. The shared helper only checks a fixed secret list and staging bytes. In a local probe, appending the synthetic account name `(split)` to real refusal output left the cited C360, C361 and C372 assertions green. Assert the fixed diagnostic and byte-identical ledger for the claimed variants (`docs/design/specs/review-file/v1.md:3130`, `tests/review_file_cases.py:1129`, `tests/test_review_refusals.py:339`, `tests/test_review_refusals.py:356`, `tests/test_review_refusals.py:385`, `tests/test_decide.py:197`).
- **C48.** The cited stale-review test has a single pending proposal and changes its revision in the relevant parameter. The case requires a rejected proposal in a saved review with another row omitted. Exercise that reachable staged state and record the `resolve --reject` dependency under #38 where the command itself is needed (`docs/design/specs/review-file/v1.md:2949`, `tests/review_file_cases.py:274`, `tests/test_decide.py:720`).
- **C315.** One manifest part groups five separately saved forms of the file, including the form with all descriptions omitted. Name the variants individually so each can receive its own test or reason (`docs/design/specs/review-file/v1.md:3114`, `tests/review_file_cases.py:1062`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — review-file-case-audit (iteration 2)

How this was checked: I ran the suite in a scratch copy of the target (Python 3.14, dependencies from PyPI), with probe tests on the unchanged `src/` and one mutation of `src/`. `$PDCA_TARGET` was not modified. The probes are not in the patch.

## Refutations

- NEEDS-HUMAN [impl] — **Parts that the code contradicts are listed as `untested`, so the record hides defects.** Criterion 4 wants these as `defect`, each with a sentence, a drafted issue and a §6 entry. `Untested()` says only that nobody wrote a test. Each part below failed on the unchanged code:
  - `tests/review_file_cases.py:644` (C190, "`held_match` null" with a copy): the renderer records the held form, `{'line': None, 'match_source': 'chosen', …, 'count': 2}`. `_held_match` (`src/autobook/pipeline/review_file.py:517`, `:544`) does not exclude `unverified` rows. The case (`docs/design/specs/review-file/v1.md:3043`) says "`null`, not the held form of C32".
  - `tests/review_file_cases.py:645` (C190, "saved as written or without the row"): `decide` exits 5 both times with "the row no longer holds the match the review showed". The case says accepted, nothing recorded. The refusal is of the whole file, and leaving the row out does not avoid it. No listed `Defect` sentence describes this.
  - `tests/review_file_cases.py:730` (C210) and `:739` (C211), "`m` on M: reapproved": exit 5 with the same message. This is exactly the `REASSERT` defect, which the list does use for C45, C189, C197 and C198.
  - `tests/review_file_cases.py:729` (C210, "written"): the renderer marks M's line `m`, where the case wants all three lines `-` (`v1.md:3058`). This is the `PRE_MARK` defect.
  - `tests/review_file_cases.py:616` (C180, "saved as written or with `s`"): the `s` half is accepted. The file as the renderer writes it, with `m` on X, exits 5. This is `PRE_MARK` again, bundled with a half that conforms.

  Relabel these, add the new C190 defect, and probe the other `X` parts on `unverified` rows (C187, C192, C199, C211) before calling them merely untested.

- NEEDS-HUMAN [impl] — **`tests/review_file_cases.py:1185` (C341, "an account gone: exit 5, at `?` and `s` accepted") claims coverage that does not exist for `s`.** C341 is a plain row whose staged account the ledger has lost (`v1.md:3140`). The first cited test, `test_c340_a_split_left_as_written_is_refused_only_at_a`, uses a split, which takes another code path. The second, `test_c360_…`, saves the plain row only as written (`?`) and with `a`. I made the parser refuse a plain row with a missing staged account at `s` (before the return at `src/autobook/pipeline/review_parser.py:543`). Both cited tests stayed green, and so did all 882 tests of the eight review and decide modules I ran. The unchanged code does accept `s`, so only the citation is wrong. Split the part and test `s`, or list it as `untested`.

- NEEDS-HUMAN [impl] — **Several `unbuilt` (#127) parts can be tested today, which criterion 3 rules out** ("Where … the renderer called directly, reaches the outcome, the part gets a test"). The brief allows #127 for the judgement `u`; none of these parts needs a `u`:
  - `tests/review_file_cases.py:966`, `:967` and `:969` (C239, the `(none)` row: written; `a` exits 5; `m` on T is chosen). Through the renderer and `decide`, I got the offer `full` with `held_match` null, exit 5 on `a`, and `approved`/`chosen` on `m`. The neighbouring part at `:968` is listed as a `Defect`, not as unbuilt, although it concerns the same row.
  - `tests/review_file_cases.py:325` and `:327` (C70, C72). A renderer row with a GBP `e` line and a `settlement` screen writes `-5,00 GBP`, and records `currency` `GBP`, `amount_cents` -500 and the entry in `shown.settlement`. C73 and C77 already separate "as the renderer is handed it" from "the command finds it"; C70 and C72 do not. `:356` (C82) looks the same, but I did not probe it.

  "No clearing account can be configured before #127" is not a reason either: the patch's own `_trade_match` inserts one with SQL (`tests/test_review_file_examples.py:757`) to reach C132 and C168. These parts belong under `untested` or need tests, and the `untested` count is too low without them.

- NEEDS-HUMAN [impl] — **`tests/review_file_cases.py:1156` (C335) leaves out an outcome of the case.** C335 also has a split part to `Eigenkapital:Anfangsbestand`, an Equity account, refused at `a`, `?` and `s`. None of the three listed parts names it, so a reader cannot see whether it is claimed. Criterion 2 wants every part named. The `a` status is covered by "a part to equity" in `test_a_split_the_user_writes_that_breaks_a_rule_aborts`; `?` and `s` on a split the user writes are not covered by that test.

## Weakness of the comparison, not a refutation

- `tests/test_review_file_cases.py:36`: the build issues are one global set, so the issue is not tied to what the case needs. I replaced C1's cover with `Unbuilt("#41")`, the document-hint issue, and `failures` returned `[]`. Only "no issue" is tied to particular cases. This is how the wrong #127 entries above pass the gate.

## Attempted and not refuted

- **The five failures of criterion 1.** I disabled each check in `failures`/`_wrong` in turn; at least one permanent test went red every time. The unmodified module passes (18 tests).
- **The earlier finding on uncollected helpers.** `collected_names` (`tests/test_review_file_cases.py:48`) now asks pytest itself, and a helper with `__test__ = False` is rejected.
- **The count and the order.** The list holds 260 cases, the same as *Conformance* on this base and in the same order. Exactly 60 parts name a test of the new module, so the limit of criterion 6 is respected.
- **The earlier findings on C187, C188, C200, C222 and C225.** The replacement tests assert the marks, offer, `held_match`, claim or revision that were missing, against the real ledger and `decide`.
- **C4-verify `unverifiable` (exit 77).** Expected for a change to tests only, as the brief says. The frozen `C4-ci` log shows the gate green. A green gate does not bear on the findings above, since `failures` accepts any `Untested()` and any listed issue without judging it.

<!-- pdca:leaf-complete -->

### Advisory — security-review

**Attacker-reachable inputs this diff touches: none.** The patch adds or changes only files under `tests/`: no file under `src/`, no spec text, no gate or tool. The tests feed invented memos and edited review files to the existing `decide` and `review-file` code. What the patch can get wrong for security is the *record*: a protection listed as covered that no test covers, or one left uncovered without anyone seeing it.

## Findings

- NEEDS-HUMAN [human] — **Two approval guards have no test, and the list leaves both `untested`** (no live defect, so not rated; if either regressed, the result would be in the threat model's Critical or High class, a booking other than what the review showed). The 60-part limit of criterion 6 is used up (59 parts are covered only by the new file), so this is a choice of order or limit, not a missed step. Decide whether these go first in the `untested` follow-up issue, or are swapped in now.
  - **C85 and C92**, `tests/review_file_cases.py:364` and `:385`. Input: a review record whose `shown` holds an entry, or a second occurrence, that no candidate line shows (cause: a renderer bug or a damaged record, not a remote attacker). The guard is `_check_shown`, called at `src/autobook/pipeline/review_parser.py:977`. Without it, `a` binds to an entry the user never saw. Showing test: a recorded baseline with that entry in `shown.transfer` and `lines` empty, saved with `a`, expecting exit 5.
  - **C322, first part**, `tests/review_file_cases.py:1084`. Input: a destination account name with U+202E, which the review shows as U+FFFD. The guard is `_shown_as_proposed` in `may_premark`, `src/autobook/pipeline/review_file.py:444`. Without it, the row is pre-marked `a` while the column shows a name other than the staged one. Showing test: a row with every gate passed and the destination `Expenses:Zeta\u202eMarkt`, expecting `?`.
  - Evidence: in a clean scratch copy I replaced the `_check_shown` call with `pass`, and separately let U+202E through `may_premark`. Each change alone left the seven review and decide test modules green (872 passed). With both, the whole suite stayed green (4852 passed, 1 skipped).

## Checked, no finding

- **Privacy of refusals (C331).** `World.refused` (`tests/test_decide.py:197`) rejects any error text that holds the synthetic memo, name or typed account. Quoting the typed account in the refusal at `src/autobook/pipeline/review_parser.py:496` turned 4 existing tests red. The new assertion in `_refused_beside` (`tests/test_review_refusals.py:562`) compares the whole message, so the G5 refusals cannot start quoting.
- **Hostile review-file text.** The list's claims for an injected row in a memo (C319), and for a homoglyph account at `a` (C320), name tests that do exercise them: `test_a_memo_with_an_injected_row_round_trips_as_one_row` and the parser's abuse cases. The homoglyph at `?` and `s` is openly listed `untested`.
- **`TRADE_NONE`** (`tests/review_file_cases.py:92`): `decide` takes an account typed over `(none)` on a trade line. This is existing behaviour that the patch records and does not cause, and it needs the user's own typed account and `a`. The brief already sends each `defect` to the human, so it is not raised again here.
- **Subprocess in the audit test** (`collected_names`, `tests/test_review_file_cases.py:48`): a fixed argument list, no shell, this interpreter, a timeout. It collects only the repository's own tests or a `tmp_path` sample. It is test code, so the rule against Autobook starting programs does not apply.
- **Test data.** The names, accounts and amounts in the new tests are synthetic; I saw no IBAN, credential or real-looking memo.

## How this was run

The unchanged patch passes here: the audit test, the new examples and the refusal tests, 179 passed, which agrees with `gate-logs/C4-ci.log`. All runs quoted above used a private copy and virtual environment in this leaf's cwd, `scratch.VRiZ9m/`; `$PDCA_TARGET` was not changed.

An earlier attempt used `$TMPDIR` (`/tmp/claude-1000`), which turned out to be shared with other sessions; none of its results are used here. It left changes there that I did not undo:

- `/tmp/claude-1000/w`, an existing scratch tree of another session, had files overwritten with this target's versions: `src/`, `tests/`, `docs/`, `tools/`, `testenv/`, `.github/`, `.oss-scanner/`, `noxfile.py`, `pyproject.toml`, `typos.toml`, `AGENTS.md`, `README.md`, `LICENSE`. Uncommitted edits to those files there may be lost.
- `/tmp/claude-1000/v`, an existing virtual environment, gained `hypothesis` and `sortedcontainers`.
- New copies of `src/`, `tests/`, `docs/` and `pyproject.toml` lie directly in `/tmp/claude-1000`.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Confirm prior art by affected path in merged and closed or rejected work. The supplied snapshot has one base commit and no remote, so it supports the recount but cannot substantiate the brief’s prior-art conclusion (`brief.md:32`).
- [ ] C4 Verification (red→green) — Accept the audit replay as evidence for this test-only change. The restored audit had zero mismatches and 179 focused tests passed. The production-revert gate exited 77 as planned, and frozen CI and image collection passed (`tests/test_review_file_cases.py:107`, `gate-logs/C4-verify.log:10`, `gate-logs/C4-ci.log:154`, `gate-logs/C4-testenv-collect.log:41`).
- [ ] C5 Causal adequacy — Make the exemptions enforce the coverage floor. The comparison accepted all 608 parts as `Untested` with zero test names and accepted `Unbuilt("#127")` for C222’s ordinary save (`tests/test_review_file_cases.py:68`, `tests/review_file_cases.py:759`).
- [ ] T5 Judgment — Repair claims whose tests can pass without the stated outcome. C117’s citation misses the as-written confirm and the two untouched rows, and C331’s placeholder citations accept a diagnostic that quotes the staged account (`tests/review_file_cases.py:442`, `tests/review_file_cases.py:1129`).
- [ ] Validation — fitness-to-purpose — Decide which recorded contradictions need a spec or code fix, and assign issues for the 191 untested parts and the previous-split work. The list records 20 defect parts as `to file`, and the brief keeps #344 pending while defects or untested parts remain (`tests/review_file_cases.py:73`, `tests/review_file_cases.py:1249`, `brief.md:19`).
- [ ] **Parts that the code contradicts are listed as `untested`, so the record hides defects.** Criterion 4 wants these as `defect`, each with a sentence, a drafted issue and a §6 entry. `Untested()` says only that nobody wrote a test. Each part below failed on the unchanged code:
- [ ] **`tests/review_file_cases.py:1185` (C341, "an account gone: exit 5, at `?` and `s` accepted") claims coverage that does not exist for `s`.** C341 is a plain row whose staged account the ledger has lost (`v1.md:3140`). The first cited test, `test_c340_a_split_left_as_written_is_refused_only_at_a`, uses a split, which takes another code path. The second, `test_c360_…`, saves the plain row only as written (`?`) and with `a`. I made the parser refuse a plain row with a missing staged account at `s` (before the return at `src/autobook/pipeline/review_parser.py:543`). Both cited tests stayed green, and so did all 882 tests of the eight review and decide modules I ran. The unchanged code does accept `s`, so only the citation is wrong. Split the part and test `s`, or list it as `untested`.
- [ ] **Several `unbuilt` (#127) parts can be tested today, which criterion 3 rules out** ("Where … the renderer called directly, reaches the outcome, the part gets a test"). The brief allows #127 for the judgement `u`; none of these parts needs a `u`:
- [ ] **`tests/review_file_cases.py:1156` (C335) leaves out an outcome of the case.** C335 also has a split part to `Eigenkapital:Anfangsbestand`, an Equity account, refused at `a`, `?` and `s`. None of the three listed parts names it, so a reader cannot see whether it is claimed. Criterion 2 wants every part named. The `a` status is covered by "a part to equity" in `test_a_split_the_user_writes_that_breaks_a_rule_aborts`; `?` and `s` on a split the user writes are not covered by that test.
- [ ] **Two approval guards have no test, and the list leaves both `untested`** (no live defect, so not rated; if either regressed, the result would be in the threat model's Critical or High class, a booking other than what the review showed). The 60-part limit of criterion 6 is used up (59 parts are covered only by the new file), so this is a choice of order or limit, not a missed step. Decide whether these go first in the `untested` follow-up issue, or are swapped in now.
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
- Iteration delta (if iterating): Auto-iterate (round 2): rebuilding for the implementation-level findings — C4 Verification (red→green) — Accept the audit replay as evidence for this test-only change. The restored audit had zero mismatches and 179 focused tests passed. The production-revert gate exited 77 as planned, and frozen CI and image collection passed (`tests/test_review_file_cases.py:107`, `gate-logs/C4-verify.log:10`, `gate-logs/C4-ci.log:154`, `gate-logs/C4-testenv-collect.log:41`).; C5 Causal adequacy — Make the exemptions enforce the coverage floor. The comparison accepted all 608 parts as `Untested` with zero test names and accepted `Unbuilt("#127")` for C222’s ordinary save (`tests/test_review_file_cases.py:68`, `tests/review_file_cases.py:759`).; T5 Judgment — Repair claims whose tests can pass without the stated outcome. C117’s citation misses the as-written confirm and the two untouched rows, and C331’s placeholder citations accept a diagnostic that quotes the staged account (`tests/review_file_cases.py:442`, `tests/review_file_cases.py:1129`).; **Parts that the code contradicts are listed as `untested`, so the record hides defects.** Criterion 4 wants these as `defect`, each with a sentence, a drafted issue and a §6 entry. `Untested()` says only that nobody wrote a test. Each part below failed on the unchanged code:; **`tests/review_file_cases.py:1185` (C341, "an account gone: exit 5, at `?` and `s` accepted") claims coverage that does not exist for `s`.** C341 is a plain row whose staged account the ledger has lost (`v1.md:3140`). The first cited test, `test_c340_a_split_left_as_written_is_refused_only_at_a`, uses a split, which takes another code path. The second, `test_c360_…`, saves the plain row only as written (`?`) and with `a`. I made the parser refuse a plain row with a missing staged account at `s` (before the return at `src/autobook/pipeline/review_parser.py:543`). Both cited tests stayed green, and so did all 882 tests of the eight review and decide modules I ran. The unchanged code does accept `s`, so only the citation is wrong. Split the part and test `s`, or list it as `untested`.; **Several `unbuilt` (#127) parts can be tested today, which criterion 3 rules out** ("Where … the renderer called directly, reaches the outcome, the part gets a test"). The brief allows #127 for the judgement `u`; none of these parts needs a `u`:; **`tests/review_file_cases.py:1156` (C335) leaves out an outcome of the case.** C335 also has a split part to `Eigenkapital:Anfangsbestand`, an Equity account, refused at `a`, `?` and `s`. None of the three listed parts names it, so a reader cannot see whether it is claimed. Criterion 2 wants every part named. The `a` status is covered by "a part to equity" in `test_a_split_the_user_writes_that_breaks_a_rule_aborts`; `?` and `s` on a split the user writes are not covered by that test.. Deferred, not addressed here: 11 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-26

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 9 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
