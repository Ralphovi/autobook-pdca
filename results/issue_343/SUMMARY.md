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

Audit every review-file v1 conformance case by outcome before the specification is frozen.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines what counts as coverage and which gaps must stay open. The integration base has both prerequisites and 260 conformance cases, consistent with the brief’s instruction to recount (`brief.md:9`, `brief.md:19`, `brief.md:24`, `docs/design/specs/review-file/v1.md:2915`). |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, the base had 260 cases and 24 case-like IDs in the tests. The audit command exited 4 because the audit file was absent (`brief.md:26`, `tests/test_review_file_cases.py:428`). |
| C3 Change | PASS | The diff stays within the test audit and synthetic coverage. Of the listed parts, 57 cite exclusively new test functions (`tests/review_file_cases.py:1`, `tests/test_review_file_examples.py:1`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Accept the test-audit replay for this round — all 33 restored audit checks passed, the frozen nox gate and image collection passed, and the behavioral revert gate exited 77 as planned. The review sandbox blocked Paperless sockets and Docker access (`tests/test_review_file_cases.py:428`, `gate-logs/C4-ci.log:152`, `gate-logs/C4-testenv-collect.log:42`, `gate-logs/C4-verify.log:10`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Make the audit collect the full gate selection when the parent pytest run has its own options — an inherited `-k` produced 343 false missing-coverage reports, and an inherited `--basetemp` made the collection self-test exit 4 (`tests/test_review_file_cases.py:332`, `tests/test_review_file_cases.py:347`, `tests/test_review_file_cases.py:683`). |
| T1 Structure | PASS | The data and comparison can be reviewed independently, and synthetic inputs exercise each required rejection so a failure identifies the broken audit rule (`tests/review_file_cases.py:1`, `tests/test_review_file_cases.py:384`, `tests/test_review_file_cases.py:532`). |
| T2 Shape | PASS | The nine changed files are tests using invented data and the existing ledger boundary, consistent with the threat-model gate’s result (`tests/test_review_file_examples.py:8`, `tests/test_review_file_examples.py:145`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | The test-only subprocess collects the suite once and has a timeout. The ordinary 33-check audit replay finished in 2.41 seconds (`tests/test_review_file_cases.py:332`, `tests/test_review_file_cases.py:428`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution gate runs its substantive audit at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Correct the C54, C96 and C222 coverage claims before relying on them for conformance — the cited tests leave the specified FX candidate, two-part split or candidate kind unexercised (`tests/review_file_cases.py:372`, `tests/review_file_cases.py:490`, `tests/review_file_cases.py:905`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide at sign-off how to track the eight recorded contradictions, the 335 untested parts and the previous-split work without an issue — the brief keeps #344 waiting while a part is `untested` or `defect` (`brief.md:12`, `brief.md:17`, `brief.md:19`, `tests/test_review_file_cases.py:231`, `tests/test_review_file_cases.py:320`, `tests/review_file_cases.py:1577`). |

## Findings

- **C5.** I set `PYTEST_ADDOPTS='-k test_a_case_without_a_part_fails'` and ran pytest with an explicit `-k test_every_case_of_the_specification_is_tested_or_on_record_why_not`. The outer run selected the audit and its child selected a single unrelated test. Clearing the environment option restored green. The inner invocation also inherited the parent’s `--basetemp`, which pytest rejected when the collection self-test ran from a child of that directory. The five required mismatch probes and the C191 `Defect` → `Untested` probe all failed as expected under ordinary collection (`tests/test_review_file_cases.py:335`, `tests/test_review_file_cases.py:416`, `tests/test_review_file_cases.py:659`).
- **T5, C54.** The citation exercises an Autobook-created EUR expense on a rule-excluded row. E5 requires a hand-written EUR/GBP transfer. The renderer and `decide` accepted that FX shape in my probe. When I made `decide` refuse `fx_offered` candidates under `no_create` in memory, the probe caught the refusal and the cited test stayed green (`docs/design/specs/review-file/v1.md:2758`, `docs/design/specs/review-file/v1.md:2775`, `tests/test_review_no_reject.py:290`, `tests/test_review_no_reject.py:319`, `tests/test_review_no_reject.py:381`).
- **T5, C96.** The test verifies both edits and the absence of approval on a three-part split. The specification requires a split consisting of the two exchanged destinations. I ran that two-part shape and observed both edits kept and no approval (`docs/design/specs/review-file/v1.md:2993`, `tests/test_review_candidates.py:1206`, `tests/test_review_file_examples.py:1335`).
- **T5, C222.** The written review requires two candidate lines of kind `m`. The list records the marks and offer. The line kinds need their own coverage. Rendering R as kind `e` in memory left all three cited variants green, including the refusal when `m` is placed on Q′ (`docs/design/specs/review-file/v1.md:3064`, `tests/review_file_cases.py:905`, `tests/test_review_file_examples.py:658`, `tests/test_review_file_examples.py:669`).

## Replay and prior art

- With the patch restored, the comparison found zero mismatches across 834 parts. The focused run passed 921 tests. The offline nox replay passed formatting, lint, types, licences, spelling and docs. Its suite hit the option inheritance issue above and the sandbox’s socket restriction. A Python 3.14 replay with clean pytest options and `tests/test_paperless.py` excluded passed 4,708 tests. Standalone collection with the runtime dependencies collected 4,898 tests, matching the frozen image count. Frozen nox exercised `nox`, `typos` and all 4,886 selected tests successfully (`tests/test_review_file_cases.py:428`, `gate-logs/C4-ci.log:152`, `gate-logs/C4-ci.log:166`, `gate-logs/C4-testenv-collect.log:41`).
- I sampled every tenth case in v1 order and the single-part cases with compound outcomes. The patch changes no conformance text, so there were no case corrections to check against proposal 0005.
- I compared all nine affected paths against the changed-file lists of 106 closed PRs. The eight matches were merged work on `tests/test_decide.py` and `tests/test_review_file.py`. Closed issue searches by exact path found the earlier parser work. The closed-unmerged search returned no matches, and the three audit paths had no earlier closed PR hits. [Parser issue #194](https://github.com/Ralphovi/autobook/issues/194), [review-file PR #213](https://github.com/Ralphovi/autobook/pull/213), [decide PR #225](https://github.com/Ralphovi/autobook/pull/225), [privacy PR #241](https://github.com/Ralphovi/autobook/pull/241), [PR #244](https://github.com/Ralphovi/autobook/pull/244), [PR #247](https://github.com/Ralphovi/autobook/pull/247), [PR #248](https://github.com/Ralphovi/autobook/pull/248), [PR #249](https://github.com/Ralphovi/autobook/pull/249), [PR #251](https://github.com/Ralphovi/autobook/pull/251).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — review-file-case-audit (round 5)

**Attempted to refute the evidence, the round-4 repairs and the coverage claims; could not.**
There is no NEEDS-HUMAN finding. The two notes at the end are observations, not work items.

## What I ran

The runs used a scratch copy with its own venv (Python 3.14, dependencies from PyPI).

- **Suite.** `pytest tests`: 4886 passed, 15 skipped (the live paperless tests). This matches
  the 4886 selected in `gate-logs/C4-ci.log`. C4-verify exits 77 because the patch changes
  only tests; the brief expects that. `git diff` shows no change under `src/` or `docs/`, so
  no case of `v1` was edited.
- **Red→green of the audit.** Turning C191's "`-` on F's line" from `Defect` into `Untested`
  now fails, though the count stays 377 (`tests/test_review_file_cases.py:384`). A cited test
  that does not exist fails too. This closes round 4's C5 finding.
- **Round 4's three wrong claims.** Two of the repaired tests go red when I break the outcome
  they are cited for; the third I only read:
  - C115 and C107: recording `fx_offered` as always true fails
    `test_m_confirms_the_entry_of_a_row_the_fx_gate_holds`
    (`tests/test_review_candidates.py:2178`).
  - C54: removing the no-create offer, or refusing `m` under it, fails the rule-excluded test
    (`tests/test_review_no_reject.py:388`, `:391`).
  - C87: the kinds are now asserted
    (`tests/test_review_candidates.py:790`).
- **Mutation sweep.** 778 single-condition mutants of `review_parser.py`, `decide.py` and
  `review_file.py`, run against the seven review, decide and FX-gate test modules: 576 died,
  202 survived. I read the survivors against the list and found none that breaks a part
  claimed as covered. They are equivalent mutants; parts already marked `untested` or
  `defect` (for example C102, C336 without `.0`, C342 on a trade line, C345, and C228's
  `pending` skip); or orphan, rebind, kept-edit, correction-count and input-validation code
  that no covered part claims. Limit: this shows that the behaviour is tested somewhere in
  those modules, not that the *cited* test does it.
- **Citations.** I read most of the cited tests against their cases, looking for the two
  faults named at sign-off: another kind of row, or an outcome named but not asserted. I found
  no further instance. This was not a check of all 343 covered parts.
- **Hidden defects among the `untested` parts.** I wrote about 80 throwaway probes, over parts
  of C120 to C136, C174, C175, C198, C206, C225, C228, C232, C235, C301 to C305, C315 to C320,
  C330 to C345 and C351. None showed the code contradicting a case. The C120 probe failed in
  its own setup, so C120 is not checked.

## Notes (no action asked)

- `tests/review_file_cases.py:97`, `tests/test_review_file_cases.py:231`: the record of
  contradictions uses the same `Defect` objects as the list. Rewriting the constant itself, for
  example `PRE_MARK = Defect("Wrong.", "#1")`, therefore changes both sides and gives no
  mismatch. `test_a_defect_keeps_the_sentence_and_the_issue_on_record`
  (`tests/test_review_file_cases.py:635`) covers only a part that departs from the constant.
  Relabelling the constant as `Untested()` or `Unbuilt("#38")` does fail, as does an empty
  sentence or issue, so what sign-off asked for holds. One place to enter the filed issue
  number is also a reasonable design.
- `tests/test_review_file_cases.py:384`: deleting a *covered* part from a case with several
  parts gives no mismatch; I removed C32's "the offer is `full`" and the comparison returned
  `[]`. Parts that are `untested`, `defect` or `unbuilt` cannot vanish this way. Criterion 1
  does not ask for this check, and only a reader can judge whether a case's parts are complete.

<!-- pdca:leaf-complete -->

### Advisory — security-review

**Attacker-reachable inputs this diff touches: none.** Every changed file is under `tests/`. Nothing under `src/`, `docs/`, the noxfile or the dependencies changes, so no path from an OFX file, a handed-back review file, the ledger, paperless or a model behaves differently.

## Findings

No finding on the threat model's scale, and nothing for a human to adjudicate from this lens.

## What was checked

- **Weakened guards.** I read every removed or replaced assertion in the six edited test files. None loosens a check on hostile input.
  - The parser's abuse cases now compare the whole message (line number and fixed reason) instead of searching for a fragment, so a refusal that also quoted memo or account text would fail (`tests/test_decide.py:1536`, `tests/test_decide.py:703`).
  - `refused` and `accepted` now also assert that the ledger is byte-identical (`tests/test_decide.py:199`, `tests/test_review_candidates.py:208`).
  - The malformed IDs `khpv4y`, `HPV4Y` and `.10000`, and the unknown `8KHPV4Y`, are new cases.
- **Fixture privacy.** The added memos, names, accounts and IDs are invented. I found no IBAN, credential, URL or home path in the added lines. The one shop name in the new golden rows, `REWE SAGT DANKE`, is the file's existing default (`tests/test_review_file.py:68`).
- **Money.** No float is added to a monetary fixture. One new assertion checks that the review record holds none (`tests/test_review_file.py:1107`).
- **New process start.** `collected_names` runs pytest with `sys.executable`, a fixed argument list, no shell and a timeout (`tests/test_review_file_cases.py`). It is test code and takes no outside input, so the rule on programs Autobook starts does not apply.
- **Attacker-facing parts listed as `untested`.** The list openly leaves some hostile-input parts uncovered, as criterion 6 of the brief allows. I probed some of them against the unchanged parser with synthetic rows, calling the parser directly. All were refused with a line number and a fixed reason:
  - amounts `-42.90`, `+42,90`, `42,90`, `-42,9`, `-42,900` (C317, `tests/review_file_cases.py:1332`) at `a`, `?` and `s`;
  - split parts `030,00`, `+30,00`, `30.00` (C318, `tests/review_file_cases.py:1342`);
  - a Cyrillic letter in the account at `a`, `?` and `s`, and a Greek one at `?` and `s` (C320, `tests/review_file_cases.py:1354`);
  - NUL and U+202E in a description (C300, `tests/review_file_cases.py:1244`).

  So these are missing regression tests, not hidden defects. The other `untested` parts were not probed.
- **Recorded defects.** The 42 `defect` parts describe behaviour that exists before this patch. The patch neither causes nor worsens it, so none is raised here. The comparison now fails if one is relabelled `untested`.

## Limits

`beancount` is not installed on this review host, so tests that load a ledger could not run here. For those I rely on the frozen gate log, which shows 4886 tests passed (`gate-logs/C4-ci.log`). No finding depends on this.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] C4 Verification (red→green) — Accept the test-audit replay for this round — all 33 restored audit checks passed, the frozen nox gate and image collection passed, and the behavioral revert gate exited 77 as planned. The review sandbox blocked Paperless sockets and Docker access (`tests/test_review_file_cases.py:428`, `gate-logs/C4-ci.log:152`, `gate-logs/C4-testenv-collect.log:42`, `gate-logs/C4-verify.log:10`).
- [x] C5 Causal adequacy — Make the audit collect the full gate selection when the parent pytest run has its own options — an inherited `-k` produced 343 false missing-coverage reports, and an inherited `--basetemp` made the collection self-test exit 4 (`tests/test_review_file_cases.py:332`, `tests/test_review_file_cases.py:347`, `tests/test_review_file_cases.py:683`).
- [x] T5 Judgment — Correct the C54, C96 and C222 coverage claims before relying on them for conformance — the cited tests leave the specified FX candidate, two-part split or candidate kind unexercised (`tests/review_file_cases.py:372`, `tests/review_file_cases.py:490`, `tests/review_file_cases.py:905`).
- [x] Validation — fitness-to-purpose — Decide at sign-off how to track the eight recorded contradictions, the 335 untested parts and the previous-split work without an issue — the brief keeps #344 waiting while a part is `untested` or `defect` (`brief.md:12`, `brief.md:17`, `brief.md:19`, `tests/test_review_file_cases.py:231`, `tests/test_review_file_cases.py:320`, `tests/review_file_cases.py:1577`).
- [x] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — no behavioral production change to revert (test-only or docs-only patch)
- [x] **Criteria 1, 3 and 4 contradict each other on `defect`.** Criterion 1 makes the test fail for "a reason that is not one of criterion 3's". Criterion 4 requires a part to be "listed as `defect`", which criterion 3 does not name. Taken literally, the first real defect found makes the gate red (criterion 5), and code may not be changed to fix it. Fix: make `defect` an explicit allowed kind, and say what the test requires of it (a sentence, and an issue reference or a placeholder until the drafted issue is filed).
- [x] **The allowed reasons leave out a block that `v1` itself says is unbuilt.** *Conformance* (tip, line 2243) says: "C352 to C357 are of the previous split (R10), which is not built yet." None of criterion 3's reasons (#38, #127, #46, #41) covers this. "Any other uncovered part gets a test in this change" then asks for tests of missing behaviour, with `src/` out of scope. Calling it a `defect` would misreport planned work. Fix: add the reason with its issue, or state that a named prerequisite builds it. Also say what Do does when it meets another unbuilt feature.
- [x] **The baseline of 24 cases named by ID is wrong, and it shows a trap for the audit.** The `git grep` counts any `C<n>` string. In `tests/test_review_no_reject.py` (tip, lines 119, 176, 398, 465), `C1` to `C4` label something else. Its `C4` is "without `x`, a `pending` row takes what it took before", but `v1`'s C4 is a file with an unknown candidate ID, exit 5 (tip, line 2698). `C207` (`tests/test_decide.py:1292`, tip) is withdrawn and has no case row. That leaves 19 real case IDs, not 24. Fix: correct the number, and tell Do that an ID in a test is no evidence of coverage until the test is read against the case.
- [x] **The reason "the writer and `unverified` rows (#38)" is too broad and can excuse cases that are testable today.** At the tip, tests already cover such rows by setting the status by hand: `tests/test_review_no_reject.py:365` (C190, "with the status set by hand until a run can leave it (#38)") and `:441` (C244). As worded, a whole `unverified` case could be listed as uncovered and still pass the test. Fix: limit the reason to parts that need `apply`, `resolve` or a run that leaves the row `unverified`, and require a test wherever a hand-set status reaches the outcome.
- [x] **The gate cannot verify the main claim, that the cases are covered.** The test checks only that IDs match, that named tests exist and that reasons are allowed. An entry that maps a case to an unrelated existing test passes, and so does a many-part case whose missing parts are not listed. The per-part judgement of criterion 2 lives only in `build-notes.md`, one line per case, although the brief says "Many cases hold several files or outcomes". Fix: have the list itself name each part and the test for it, and give Check a concrete procedure, such as reading a stated sample of cases against the cited `path:line`.
- [x] **One of the four failure conditions has no red run.** Criterion 1 promises a failure for a missing case, an unknown listed case, a test that does not exist and a reason that is not allowed. *Falsifiability* shows three runs: an entry removed, a case row added, a test that does not exist. The first two both exercise the missing-case check, so neither the unknown listed case nor the bad reason is shown red. Fix: add those two runs, preferably as permanent negative tests on synthetic input rather than one-off runs in `build-notes.md`.
- [x] **The stated target and the measured base differ, and the dependencies do not visibly close the gap.** The brief targets `main`, but there the same commands give 216 cases and 6 IDs, not 232 and 24. `b78e296` is not an ancestor of `main`. Two of the four prior-art files, `tests/test_review_candidates.py` and `tests/test_review_no_reject.py`, do not exist on `main`. The code and cases measured come from integrated bundles such as 294, 299, 303 and 309, while `Depends on` names only 341 and 342, both `PLANNED` in `dependency-state.json`. Fix: confirm that 341 and 342 bring in that stack, or declare the missing prerequisites, and require Do to recount on its actual base.
- [x] **The scope is several changes of unbounded size, not one logical fix.** "The list, its test, the missing tests, and wrong cases" combines a traceability check, tests for every remaining testable part of 232 multi-part cases, and edits to a normative specification. By the brief's own count, about 208 cases are not named in any test, and no estimate says how many need new tests. Fix: split off at least the bulk test writing (for example by R1 to R6 and R7 to R13), or set a size limit and a rule for what happens beyond it. If the list lands first, it needs an interim reason for cases not yet audited.
- [x] **Criterion 4 does not cover a case that is wrong because its rule is wrong.** It lets Do correct a case where `0005` settles it, but the scope excludes "new rules". If a requirement R1 to R13 says the same wrong thing as the case, correcting the case alone leaves `v1` contradicting itself just before the freeze. The criterion also does not say what to do when a case contradicts its own requirement while the code follows one of them. Fix: say whether the matching requirement text may be corrected too, or send both situations to NEEDS-HUMAN.
- [x] C3 Change — Confirm how the 60-part limit applies to this cut. Sixty new test functions are the sole citations for 62 listed parts, while approval and withdrawal scenarios are still deferred. The decision determines the scope of the follow-up before #344. `brief.md:19`, `tests/review_file_cases.py:756`, `tests/review_file_cases.py:764`
- [x] C1 Spec — Confirm prior art by affected path in merged and closed or rejected work. The supplied snapshot has one base commit and no remote, so it supports the recount but cannot substantiate the brief’s prior-art conclusion (`brief.md:32`).
- [x] **Two approval guards have no test, and the list leaves both `untested`** (no live defect, so not rated; if either regressed, the result would be in the threat model's Critical or High class, a booking other than what the review showed). The 60-part limit of criterion 6 is used up (59 parts are covered only by the new file), so this is a choice of order or limit, not a missed step. Decide whether these go first in the `untested` follow-up issue, or are swapped in now.
- [x] C1 Spec — Confirm prior art by affected path before accepting the scope — the brief identifies earlier case tests, while the supplied one-commit history cannot establish what merged or was rejected (`brief.md:32`).

## 7. Proven / not proven
- Proven by which oracle: gates overall = unverifiable; passed: C4-ci (./engine/nox.sh gate), C4-testenv-collect (./engine/scripts/check-testenv-collect.sh).
- Unproven / needs manual run: C4-verify (unverifiable), T4-contribution (deferred); and anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: merged-wider
- Iteration delta (if iterating):
- By / date: Eduard Ralph / 2026-12-26

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 9 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
- Follow-up (#343, T5), add to draft H: C54 needs a EUR/GBP candidate, C96 a two-part split, C222 the kind `m` of both candidate lines; the list overstates these three until then.
- Follow-up (#343, C5): `collected_names` in `tests/test_review_file_cases.py` inherits `PYTEST_ADDOPTS` and `--basetemp`; isolate it from the parent run.
- Follow-up (#343), add to draft H's priority list, first: the untested approval guards of C85, C92 and C322.
- To file (#343): drafts A to I of `build-notes.md`, E first among the contradictions, and draft J (an expense account typed over a held multi-currency line can be approved after the next `propose`).
