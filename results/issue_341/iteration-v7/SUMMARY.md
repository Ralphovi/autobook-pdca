# Result — issue 341 / review-file-spec-open-rules

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: 
- Success criterion: In `v1`, in one change:
  1. **L4 follows recovery R6.** Where an `unverified` row's own entry can no longer be located, `u` aborts only on a line that holds at least one **possible entry** in the sense of `rec` R6, *What rules an entry out*. L4 refers to that table and does not copy it. As that table says, the file rule applies to a create only, and a check that does not hold the evidence's `files` does not apply it. What L4 says of an own entry that is still located does not change, nor that `u` passes on a line the judgement in force covers.
     - **The covered-lines paragraph changes with it** (`v1:917-921`), and so does R5's sentence on it (`v1:1449-1452`). Where another file has ended the judgement, the `u` is a new judgement, and L4 judges it like any other: exit 5 on a line with a possible entry, else accepted.
     - C195 (a create) and C196 (a match) are revised to match, each part of them. They may come out differently: the file rule rules entries out for the create and not for the match. Each says in which file its entries stand, since the outcome depends on it. Expected:
       - C195, `u` on D's line: exit 5. D is in the owned file, which has changed.
       - C195, `u` on Z's line, Z in a file that the evidence's `files` lists and that is unchanged: accepted, a judgement on Z. "U6 again", after U7 has ended the judgement: accepted as a new judgement.
       - C195, the same two with Z in a changed file: exit 5, nothing recorded.
       - C196: exit 5 for all three files, as today, wherever Z stands. The row is a match, so the file rule does not apply.
     - Question 52 says what is decided and no longer that "L4 is revised with it".
  2. **Stored destination.** R4 says that a review shows an `unverified` create with its booked destination and the gate results of the booked postings, also where `propose` has proposed the row again, and that this is the "stored destination" *Same* compares with. A case covers a row proposed again with another account: shown as booked; `a` on it as shown is the reapproval; another account typed over exits 5 (C175 already has this for a row not proposed again).
  3. **The document hint's form is free.** R12 keeps where the line stands, that it is reserved until D3 ([#41]), what it MUST NOT show, that names are looked up at writing and not stored, that correspondent and tags are echoed text (R11), and the privacy rules. R12 no longer says that the hint "has the form 0002 §7 gives it": it says that `0002` §7's line, `weak` included, is an example that does not bind v1. The form itself, with the example, `weak`, tags, missing parts, the count of candidates, its length and what happens without paperless, is left to a document that comes with D3. R12 says that the parser reads nothing from the line. **Question 48's hazard stays on record in R12**: a line over R7's limit makes `review-file` refuse the whole review, so the document that comes with D3 has to bound the hint's length. Questions 44 to 49 are withdrawn, their numbers not reused, and no sentence still says they "must be answered before D3".
  4. **The order of `decide`'s checks** is fixed in R4, *Order of the checks*, as v1's choice, following the order `0005` §10.3 gives `apply`:
     1. the hand-back check (exit 5);
     2. the writer lock;
     3. the refusal while a batch journal exists (exit 4);
     4. the second check of the file (exit 5);
     5. the parse in R13's order (exit 3 or 5). Of the current-review refusals it holds those that R13 lists: the header, a review that is not recorded, a row that is not in it or was proposed again;
     6. the version gate (exit 3). It alone compares the review's version tuple, a review without one included. So a file with a parse error and a stale tuple exits 5;
     7. stage 2.
     - Loading the configuration, the ledger and the store (exit 2) comes after step 1 and before the step that needs it. R4 says that v1 fixes no more about its place.
     - The item under *Left open* goes, and R13 no longer gives its order as "as built" only.
     - Two cases, one for each pair this ruling newly decides: a journal exists and the file changed since its first check: exit 4 (testable from #38 on); a parse error and a stale tuple: exit 5 (from #46 on). Each names its issue.
  5. **What #299 built is no longer called missing.** Every sentence of `v1` that `grep -nE "[Aa]s built|[Tt]oday|not built|\byet\b"` finds is read against the code of the base. One that is false is corrected; one that is still true stays. `build-notes.md` lists the corrected ones with the `path:line` of the code. False at `b78e296`, at least in part:
     - `v1:1084-1085` ("does not have the exception yet"): `_only_offered`, `src/autobook/pipeline/decide.py:311`.
     - `v1:2080` ("is not written yet"): `src/autobook/pipeline/review_file.py:124`.
     - `v1:1853` ("no review shows that entry yet"), `v1:2064-2065` ("the method and the queue reason only") and `v1:2251-2254` ("no candidate line, FX gate result"): `_with_entries` and `_comments` in `review_file.py`.
     - Question 41 in the same way; question 43 where it says that `review-file` reads no chart of accounts. Their numbers stay, for what is still behind.
     - Question 58 keeps only what is still behind. Its pointer to question 49 goes. Its paragraph on the first gap of question 57 is still true and stays: #342 removes it with the gap.
     - **New differences are recorded.** Where the code does not follow what criteria 1, 2 and 4 write, a note under *What the code does today* says so with the issue that builds it: every `u` is refused (`decide.py:1013`; #127); the command lists `pending` rows only, so no `unverified` create is shown, booked or not (#38); no writer lock and no journal refusal (#38); no version gate, whose marker stands before the parse (`decide.py:1005`; #46).
  6. `rec`'s note on this specification (`rec:2068-2074`) is changed to say that L4 and R4 have been revised. No rule of `rec` changes.
  7. Where `docs/design/architecture/05-building-block-view.md` describes one of these points (`:2017`, which names the open questions by number, and *What `decide` does not do yet*), it agrees. New cases take unused numbers, and no number is reused.
  8. `nox -s gate` passes.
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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): unverifiable — patch ships no test (changed: docs/design/architecture/05-building-block-view.md docs/design/specs/recovery/v1.md docs/d
- C4 test environment imports every test module (pytest --collect-only): pass — the patch changes no dependency, test module or testenv/ file — nothing to check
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

Review the Autobook review-file v1 draft before #344 freezes its recovery rules, `decide` check order, and document-hint contract.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines observable outcomes for the create and match holds, booked-destination reapproval, and competing `decide` errors while v1 can still change (`brief.md:9`, `brief.md:21`, `docs/design/specs/review-file/v1.md:2340`). |
| C2 Reproduction (red pre-fix) | PASS | Stashing the three changed paths exposed all three stale phrases at base lines 1085, 3163 and 3246 of `docs/design/specs/review-file/v1.md`, reproducing the brief’s textual defect (`brief.md:42`). |
| C3 Change | PASS | All three changed files are in the authorized documentation scope. The draft stays unstable, and the recovery edit is confined to the cross-specification note (`brief.md:49`, `docs/design/specs/review-file/v1.md:4`, `docs/design/specs/recovery/v1.md:2068`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Decide whether textual red→green suffices before freeze. All three phrases cleared and docs and spelling passed locally. The frozen full gate passed, the executable bundle verifier exited 77, and the sandbox could not install dependencies for a full rerun (`gate-logs/C4-ci.log:177`, `gate-logs/C4-verify.log:10`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Reconcile stage 1’s decoding of `a` on a held `search` match with a typed-over destination. The table still calls it `confirm`, which can retain the match instead of processing the saved create and its FX checks (`docs/design/specs/review-file/v1.md:820`, `docs/design/specs/review-file/v1.md:2297`, `src/autobook/pipeline/review_parser.py:840`). |
| T1 Structure | PASS | The cross-references keep R6 as the authority for possible entries, and all nine added conformance IDs, C248–C256, are unused in the base (`docs/design/specs/review-file/v1.md:955`, `docs/design/specs/review-file/v1.md:3004`, `docs/design/specs/recovery/v1.md:702`). |
| T2 Shape | PASS | The patch touches no security-gated paths and preserves the document hint’s parser neutrality and privacy restrictions, including the requirement to bound the line length for D3 (`gate-logs/T2-threat-model.log:10`, `docs/design/specs/review-file/v1.md:2217`). |
| T3 Runtime | N/A | This is a specification change. The diff contains no runtime code, dependency changes, or test-environment inputs (`gate-logs/C4-testenv-collect.log:10`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check, and the substantive contribution audit runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm merged and closed or rejected work for all three changed paths before freezing their rules. The brief records #303, #309 and two stopped #197 attempts, and each path’s local Git history contains only the synthetic base commit (`brief.md:54`, `brief.md:66`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether the recovery behavior, check precedence and D3 handoff meet the project’s needs for a stable v1 contract, given that several conformance outcomes depend on future implementation (#38, #41 and #46) (`docs/design/specs/review-file/v1.md:765`, `docs/design/specs/review-file/v1.md:2217`, `docs/design/specs/review-file/v1.md:3004`). |

### Review evidence

- L4 distinguishes C195’s unchanged and changed files and gives all three C196 hand-backs exit 5. The covered-line retry follows the same rule once the earlier judgement ends. C251 retains the agreed refusal for a line whose recorded identity has disappeared (`docs/design/specs/recovery/v1.md:702`, `docs/design/specs/review-file/v1.md:971`, `docs/design/specs/review-file/v1.md:2962`, `docs/design/specs/review-file/v1.md:3007`).
- The booked-posting cases distinguish the rendered destination, gate result, searches and `shown`, including when the exchange never ran. C256 distinguishes an unchanged approval, a skipped row, and withdrawal of approval for different postings. The code normally makes that distinction at `decide.py:439` (`docs/design/specs/review-file/v1.md:1311`, `docs/design/specs/review-file/v1.md:3004`, `docs/design/specs/review-file/v1.md:3012`, `src/autobook/pipeline/decide.py:439`).
- For C5, F1 supplies a held `search` match without needing to manufacture a new review. Its typed-over `a` in C250 reaches the gate because R13 adds an explicit typed-over alternative. Stage 1 still calls the same mark `confirm`, so the exception leaves two rules for the final decision. I exercised the current decoder with that distinction. It returned `confirm` for the untouched account and `create` for the typed-over one. The gate checks `kind == "create"` after decoding. Specify the typed-over case in stage 1 so the gate and stage 2 use the same decision (`docs/design/specs/review-file/v1.md:820`, `docs/design/specs/review-file/v1.md:2720`, `docs/design/specs/review-file/v1.md:3006`, `src/autobook/pipeline/review_parser.py:840`, `src/autobook/pipeline/review_parser.py:968`).
- Both named tools, `nox` and `typos`, ran. The full local `nox -s gate` could not resolve PyPI to install dependencies. A separate collection run reached test discovery and hit missing Beancount and scikit-learn, and the focused CLI FX tests stopped at the Beancount import. The 22 focused renderer and import-boundary tests passed. The frozen CI log records 4,676 tests passed, while the test-environment gate took its unchanged-input path and did no collection (`gate-logs/C4-ci.log:147`, `gate-logs/C4-testenv-collect.log:10`).
- I checked Git history by path for `docs/design/architecture/05-building-block-view.md`, `docs/design/specs/recovery/v1.md` and `docs/design/specs/review-file/v1.md`. Each returned the same parentless synthetic base commit. The sandbox has no remote or closed-work records to corroborate the brief’s prior-art report. The supplied tree contains the withdrawn G1 and recovery R6 prerequisites, and the original applied diff was restored byte for byte after the red check (`docs/design/specs/review-file/v1.md:982`, `docs/design/specs/recovery/v1.md:625`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review (advisory): review-file-spec-open-rules, iteration 7

**Result: I tried to refute the evidence, the text and the verdict, and could not. There is no NEEDS-HUMAN finding.**

What I ran: the code from `$PDCA_TARGET`, copied into a scratch environment in this directory. The gate, decide and no-reject test files pass there (463 passed). I also wrote short tests for the outcomes this round adds. I did not re-run the full `nox -s gate`; for that I rely on `gate-logs/C4-ci.log`.

## The evidence

- **Red→green holds, but only as a text search.** "L4 is revised with it", "must be answered before D3" and "does not have the exception yet" are each in the base text of `docs/design/specs/review-file/v1.md` and gone after the patch. So is "is to be revised" in `docs/design/specs/recovery/v1.md:2068`. The docs lint, link check and `typos docs` pass here. This shows that old sentences left, not that the new ones are right, so I checked those separately below.
- **C4-verify proves nothing either way.** It exited 77 because the patch ships no test. The brief expects this. The C4-ci pass tests code the patch does not change, so it is no evidence for the new rules.

## The fix: attempts that failed

- **Gate on creates only** (`docs/design/specs/review-file/v1.md:779-790`, `:2297-2302`). It matches `src/autobook/pipeline/review_parser.py`, `_decision`. When run, an `a` that confirms a `search` match was recorded as a confirm, also after the `open` directive of the account its rule proposes had changed to USD, and an account typed over to a EUR and GBP source was refused with exit 5 (C250, without the stale tuple).
- **A row left out keeps its state** (`docs/design/specs/review-file/v1.md:884-885`, `:931-933`, C255, C256). When run after the `open` directive changed to USD:
  - a pending row stayed `pending`, and the other row of the file was approved;
  - an approved row saved with the same postings was unchanged;
  - an approved split with other postings was withdrawn, with either part as the held one.

  The skipped variant is covered by the existing test in `tests/test_fx_gate.py:2492`. I found no sentence left that says a left-out row becomes `pending`.
- **G3 and G4 against "left out"** (`docs/design/specs/review-file/v1.md:1042-1043`, `:1155-1158`). The code agrees: a left-out row never reaches G3, and a lost match still refuses the file.
- **Order of the checks** (`docs/design/specs/review-file/v1.md:765-797`). The three passages of 0005 cited for the order (§10.4, §10.6, §12) say what R4 claims. I looked for an existing exit 3 case that the parse-first order would turn into exit 5 and found none. C236 still reaches the version gate, since its parse passes.
- **L4 against recovery R6** (`docs/design/specs/review-file/v1.md:945-964`, C195, C196, C251). The file rule applies to the create and not to the match, as in R6's table. The outcomes are those the brief lists. The rule for an identity that no longer resolves goes beyond criterion 1, but sign-off confirmed it (B).
- **Offer `full` on a `pending` row** (`docs/design/specs/review-file/v1.md:1343-1352`, `:3425-3431`, C253). It is limited to rows that are not no-create rows, in both places. Question 67 describes 0005 §12 correctly.
- **Status notes** (`docs/design/specs/review-file/v1.md:3334-3339`, `:3551-3592`). Questions 41, 58 and 62 to 65 match `review_file.py`, `review_parser.py` and `decide.py`. Chapter 5 names the same questions (`docs/design/architecture/05-building-block-view.md:2018`).

## Limits of this check

- C248, C249 and C252 to C254 wait for #38, and the stale-tuple half of C250 waits for #46. I could check these only by reading. The same holds for every accepted `u` (C195), which waits for #127.
- I did not reopen points A to E, which earlier sign-offs confirmed.

<!-- pdca:leaf-complete -->

### Advisory — security-review

**Attacker-reachable inputs this diff touches:** none in running code. The patch changes three documents and no code. As contract text, it changes rules for four inputs the threat model calls untrusted: the review file as handed back (item 5), the ledger's other writers (item 4), counterparty memo text through a later proposal (item 1), and paperless metadata in the document hint (item 6). I reviewed it as a design change on those paths.

## Findings

No security finding. Nothing here needs a human decision on security grounds.

## What was checked

All `v1` references are to `docs/design/specs/review-file/v1.md`. Checks were made by reading. No test was run, since the patch has none to run and none of its new rules is built.

- **Edited ledger, `u` on a possible own entry (`v1:945-964`, L4).** The case is a user or editor who removes an `autobook-id` or edits a matched entry, after which a `u` could hide the row's own entry from the closing-balance check. L4 now accepts `u` in more cases than before, but only where recovery R6 rules the entry out (`docs/design/specs/recovery/v1.md:702-740`).
  - The file rule is limited to creates. An entry in a file unchanged since step 1 cannot be one the batch had yet to write.
  - A check without the evidence's `files` counts more entries as possible, not fewer.
  - A line whose identity no longer resolves is refused, so an older review is no way round it (C251). C195 and C196 cover the hostile direction as well as the friendly one.
- **Memo change that re-proposes an `unverified` create (`v1:1311-1366`).** The review shows the booked account, and its gate results and searches follow the booked postings. Another account typed over exits 5. This closes the "approve one account, validate another" case and agrees with recovery R5 (`docs/design/specs/recovery/v1.md:579-600`). An `a` there writes no entry, so leaving out the "books it again" comment hides no second booking. The candidate line stays visible (C253).
- **Order of `decide`'s checks (`v1:765-818`).** Every refusal still comes before anything is recorded, and the version gate still precedes recording, so a review from before a version change is not booked. The ledger is read only under the writer lock. The journal refusal precedes the parse, as 0005 §10.4 requires. `--check` passes a journal but records nothing.
- **Row left out because its gate result changed (`v1:922-935`, C255, C256).** The text matches `src/autobook/pipeline/decide.py:439-453`: nothing is recorded, except that an approval of other postings than the file saves is withdrawn. A row that stays approved is not booked on that alone, since `apply` runs the gate again (question 27).
- **Gate limited to an `a` that creates (R13, step 5; chapter 5).** This matches `src/autobook/pipeline/review_parser.py:968-977`. An `a` that confirms a match writes no entry, so no ungated posting can reach the ledger this way.
- **Document hint (R12, *The document hint*).** The privacy rules remain: no document content; names looked up at writing and not stored; none in staging, logs, errors or a model backend. Correspondent and tags are still echoed text under R11, so they cannot forge a row. The parser reads nothing from the line. An over-long correspondent or tag list could block a whole review; that hazard is recorded as something the D3 document must bound, and the command writes no hint before D3.
- **Test data in the new cases (C248 to C256).** The accounts, amounts and names are synthetic placeholders. I saw no IBAN, credential or real memo.

## Note, not a finding

- `.oss-scanner/threat_model.md:795` still says `decide` runs the FX-leg gate on "every row marked `a` that is not `applied`". This patch corrects the same sentence in chapter 5 to creates only, as the code does. The threat-model line predates the patch and the difference has no security effect; it can be aligned when that file is next edited.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C4 Verification (red→green) — Decide whether textual red→green suffices before freeze. All three phrases cleared and docs and spelling passed locally. The frozen full gate passed, the executable bundle verifier exited 77, and the sandbox could not install dependencies for a full rerun (`gate-logs/C4-ci.log:177`, `gate-logs/C4-verify.log:10`).
- [ ] C5 Causal adequacy — Reconcile stage 1’s decoding of `a` on a held `search` match with a typed-over destination. The table still calls it `confirm`, which can retain the match instead of processing the saved create and its FX checks (`docs/design/specs/review-file/v1.md:820`, `docs/design/specs/review-file/v1.md:2297`, `src/autobook/pipeline/review_parser.py:840`).
- [ ] T5 Judgment — Confirm merged and closed or rejected work for all three changed paths before freezing their rules. The brief records #303, #309 and two stopped #197 attempts, and each path’s local Git history contains only the synthetic base commit (`brief.md:54`, `brief.md:66`).
- [ ] Validation — fitness-to-purpose — Decide whether the recovery behavior, check precedence and D3 handoff meet the project’s needs for a stable v1 contract, given that several conformance outcomes depend on future implementation (#38, #41 and #46) (`docs/design/specs/review-file/v1.md:765`, `docs/design/specs/review-file/v1.md:2217`, `docs/design/specs/review-file/v1.md:3004`).
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/architecture/05-building-block-view.md docs/design/specs/recovery/v1.md docs/d
- [ ] **Criterion 1 contradicts itself: it freezes L4 text that the revision makes false.** The brief says "What L4 says of … lines the judgement in force covers, does not change." `v1:917-921` says that where another file has ended the judgement, "the `u` would be a new judgement: the file exits 5 … (C195)". That exit 5 exists only because L4 now refuses *every* uncovered line.
- [ ] **Criterion 5's list of stale "not built" text is incomplete.** It names `v1:1084-1085`, `v1:2080` and question 58. These say the same outdated thing and are not named:
- [ ] **Criteria 1, 2 and 4 add rules the code does not follow, and the brief asks for no "as built" note.** `05:2016` promises that where the code differs from `v1`, "its *Open questions* say so (38 to 43, 58)". After this change that is false for:
- [ ] **Criterion 4 does not settle the order it claims to fix.**
- [ ] **Withdrawing questions 44 to 49 can lose a known hazard, and leaves R12 against 0002.**
- [ ] **The success check is weak for half of the criteria.** The red state is three phrases in `v1`. Deleting the phrases turns the search green, and they touch criteria 1, 3 and 5 only. Criteria 2, 4, 6 and 7 have no red state, C4-verify is expected to be UNVERIFIABLE, and `nox -s gate` does not judge what the rules mean. Give the reviewer a check per criterion, for example the expected outcome of each part of C195 and C196, and the text or case ID that must exist afterwards.
- [ ] **This is several decisions in one change, not "one logical fix".** Criterion 1 with 2 and 6 aligns `v1` with `rec` R5 and R6. Criterion 3 withdraws six questions about paperless. Criterion 4 makes a new normative choice on `decide`. Criterion 5 updates build status. Only the first group follows from the stated invariant ("Two specifications that describe one row say the same of it"). The brief says the split was accepted, so the human may keep it, but the Scope line should call it four topics, so that sign-off judges each.
- [ ] **The stated urgency does not hold today.** The goal says "a stable specification cannot be edited again", and the invariant cites ADR-0004 for it. `v1` is `status: draft`, `stability: unstable`, and its own text says "While v1 is a draft it may change in place". The brief also puts `status` and `stability` out of scope. The inconsistencies are real, but the reason should read "before `v1` is made stable", with the step that does so named.
- [ ] **The tracker record is missing from this review's inputs.** There is no `notes.json` and no `sources/`, only `brief.md` and `dependency-state.json`. So these could not be checked against the thread: that the maintainer decided the free hint form and `apply`'s order ("Rulings this brief carries"), that "Two attempts at #197 stopped on this" and why, and whether a comment sets another constraint. Criteria 3 and 4 rest on those rulings alone. Link or quote them in the brief.
- [ ] C1 Spec — Confirm prior-art coverage for all three changed paths before freezing the contract. The brief records #303, #309 and two stopped #197 attempts around L4, and the supplied history contains one synthetic base commit (`brief.md:54`).
- [ ] **Medium (nearest level; the scale has no exact entry).** `docs/design/specs/review-file/v1.md:929`: the new L4 accepts `u` on the row's **own** entry when an older review is saved after that entry was edited.
- [ ] **Low (specification conflict; the outcome depends on how #38 reads it).** `docs/design/specs/review-file/v1.md:775`: the fixed order lets `decide` load the ledger and the store before it takes the writer lock.
- [ ] C3 Change — Confirm prior art by affected path before freezing the contract. Plan records #303, #309 and two stopped #197 attempts, and the path-filtered log of the disposable checkout exposes only its synthetic base commit, so the merged and closed work could not be independently checked (`brief.md:54`, `brief.md:66`).
- [ ] T5 Judgment — Confirm prior-art coverage for the three affected paths — the brief records #303, #309 and two stopped #197 attempts, and the target’s path history has one synthetic base commit, leaving merged and closed work unconfirmed (`brief.md:54`, `brief.md:66`).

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
- Iteration delta (if iterating): Rejected only for the one text defect below. Keep the rest of the patch as it is: make this targeted edit to iteration 7's text, do not rewrite other rules or add others. Docs only, no code. Line numbers are in v1 as patched by iteration 7. 1. An `a` with the account typed over, on a row whose `held_match` is `search`, must decode to `create`, not `confirm` (R4, stage 1, v1:820-821). Today stage 1 makes it a `confirm`. Where the edit changes no search (an expense account typed over, for example), the decide table (v1:888) then confirms the match and drops the account the user typed. The code creates to the typed account (review_parser.py, `_decoded`, :830-845), and chapter 5 says the same (05-building-block-view.md:2072-2074). - Correct the `create` and `confirm` rows of the stage 1 table: `a` with an account typed over is a `create` to that account, never a confirm of the proposed match. An `a` on the untouched row stays a `confirm`. An account typed over on a destination posting of a proposed split counts as typed over too, if the code treats it so: check it and follow the code. - Stage 1 says that it "reads the file and the review record its header names, and nothing else". Check that this is still true once it has to know whether the account was typed over, and correct the sentence if it is not. - Remove the workaround "or comes with an account typed over (R3)" from R4, step 5 (v1:785-787) and R13, step 5 (v1:2297-2302): "decoded `create`" now covers it. The set of rows the FX-leg gate and the account checks judge does not change, and C250 keeps its outcomes. - Make every other sentence and table row that relies on the old decoding agree (R3, the decide table with Edited `yes`, L1, G3, G4). Outcomes other than the one corrected here do not change: where the edit changes a search, the row is still queued with the edit and its `search` match and claim are kept. - Cover it in conformance: F1 with `a` on `b8d1c4` and its account typed over to `Ausgaben:Haushalt`: accepted, an approved create to that account, the `search` match cleared and its claim released. C129 has this only for F4, where `held_match` is `null`. Use an unused number or extend C129. Confirmed at the earlier sign-offs. Keep these as written; do not reopen or change them: - A. Where a file has a parse error and a stale version tuple, the parse error wins (parse before version gate). The place of the loading failures (exit 2) stays open as R4 has it. - B. L4 also refuses `u` on a line whose entry no longer resolves in the loaded ledger (C251, question 52), although this goes beyond criterion 1. - C. Question 66 as written: an `unverified` create is always listed and never a no-create row, `s` on it is a no-op, `a` exits 5 only where the gate excludes a booked posting or a check bars it, and the review shows neither method nor queue reason. The departure from 0005 §7 is accepted. - D. The FX-leg gate stays in the parse (step 5), before the checks of the accounts a create books to, and the seven steps keep their order. - E. C253's outcome (`no_chosen_match`), its reason limited to `unverified` creates. - F. The rulings of the iteration 6 sign-off, as iteration 7 wrote them: the gate judges creates only; `full` for a `pending` row that is not a no-create row; a row left out for a changed gate result stays as it was, but an approval of other postings than the file saves is withdrawn (C256); question 67.
- By / date: Eduard Ralph / 2026-12-26

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 9 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
