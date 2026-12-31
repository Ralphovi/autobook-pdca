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

Review #341 updates the draft review-file contract before #344 freezes it, covering lost-entry judgements, booked destinations, document hints, and `decide` check precedence.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines observable exits, which account reapproval covers, and what sign-off must settle before freeze. The base has both required anchors, withdrawn G1 and recovery R6 (`brief.md:10`, `docs/design/specs/review-file/v1.md:978`, `docs/design/specs/recovery/v1.md:625`). |
| C2 Reproduction (red pre-fix) | PASS | Stashing the patch reproduced all three stale claims on the base, including the open L4 revision and the obsolete D3 prerequisite (`patch.diff:317`, `patch.diff:708`, `patch.diff:787`). |
| C3 Change | PASS | The applied diff matches the bundle byte for byte and stays within the three draft-specification and architecture files. Recovery's normative rules and both specifications' draft status are intact (`docs/design/specs/recovery/v1.md:2068`, `docs/design/specs/review-file/v1.md:4`, `docs/design/architecture/05-building-block-view.md:2018`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Decide whether to accept textual red→green before freeze. The three markers cleared after stash pop and local docs and spelling passed. The frozen full gate passed, while the verifier exited 77 because the contract cases are prose (`gate-logs/C4-ci.log:177`, `gate-logs/C4-verify.log:10`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Preserve match confirmation and no-create handling when moving the FX gate. R13 covers every `a`, including a match confirmation, and R4's pending-row offer can override no-create handling when another leg is excluded (`docs/design/specs/review-file/v1.md:2292`, `docs/design/specs/review-file/v1.md:818`, `docs/design/specs/review-file/v1.md:1344`). |
| T1 Structure | PASS | Review-file R4 uses recovery R6 as the authority for possible entries, so readers and future implementations share one exclusion table (`docs/design/specs/review-file/v1.md:952`, `docs/design/specs/recovery/v1.md:702`). |
| T2 Shape | PASS | The D3 handoff retains the line-length safeguard and privacy requirements, and gives the parser no data to consume from the hint. The path scan found no security-relevant path touched (`docs/design/specs/review-file/v1.md:2222`, `docs/design/specs/review-file/v1.md:2232`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | This patch specifies future behaviour in prose. The test-environment gate found no dependency, test-module or testenv changes (`gate-logs/C4-testenv-collect.log:10`). |
| T4 Contribution | N/A | The contribution gate ran and found the PR description absent by design. The substantive artifact audit runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm prior-art coverage for all three changed paths before freeze. The brief records #303, #309 and two rejected #197 attempts, while the supplied path history contains one synthetic base commit and cannot corroborate the merged or closed-work search (`brief.md:54`, `brief.md:66`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether the resulting contract is ready for #344 to freeze. The ruling governs which judgements users can record, what reapproval binds them to, and which failure they see when checks overlap (`brief.md:43`, `brief.md:75`, `docs/design/specs/review-file/v1.md:764`). |

### FX gate findings

- Scope R13's saved-posting gate to decoded creates, including create reapprovals. R4 decodes an unchanged `a` on an ordinary search match as `confirm`, and R11 allows that confirmation without a destination. Running a saved-posting check on the confirmation can make its outcome depend on a proposed destination the user never approved. The current parser enters the FX gate only for a decoded create. Keep that distinction while placing the gate before the create account checks. (`docs/design/specs/review-file/v1.md:818`, `docs/design/specs/review-file/v1.md:2129`, `docs/design/specs/review-file/v1.md:2292`, `src/autobook/pipeline/review_parser.py:968`.)
- Scope the pending-row `full` statement to the case where the gate only queues for unknown destination currency. A split can carry both that result and an excluded leg. I ran the target's FX gate directly on synthetic EUR postings. The unknown-only split queued for unknown currency, and adding a GBP-only destination produced both results and dispositioned the deciding rule's row `out_of_scope`. If that row has a match candidate, Offer item 1 requires a no-create offer. Applying the new `full` sentence there would expose `a` on a row R6 bars from creation. (`docs/design/specs/review-file/v1.md:120`, `docs/design/specs/review-file/v1.md:1342`, `docs/design/specs/review-file/v1.md:3001`, `src/autobook/staging.py:1670`, `tests/test_fx_gate.py:662`.)

### Other verification evidence

- C195 and C196 distinguish a lost create from a lost match. An unchanged listed file rules out Z for the create, including the renewed U6 judgement, and changing the file restores the refusal. The same file changes do not clear Z for the match. C251 retains the separately approved refusal for a line with an unresolved identity. (`docs/design/specs/review-file/v1.md:2954`, `docs/design/specs/review-file/v1.md:2955`, `docs/design/specs/review-file/v1.md:2999`.)
- C248 and C252 distinguish the booked destination from a later proposal even if the exchange never ran. R12 and C329–C330 leave the hint format to D3 and keep the parser independent of it. C249, C250 and C255 cover the journal precedence, parse precedence, and continuing with another approval after excluding an untouched row. Questions 62–65 and the architecture record the remaining implementation gaps. (`docs/design/specs/review-file/v1.md:1306`, `docs/design/specs/review-file/v1.md:2212`, `docs/design/specs/review-file/v1.md:2996`, `docs/design/specs/review-file/v1.md:3003`, `docs/design/specs/review-file/v1.md:3551`, `docs/design/architecture/05-building-block-view.md:2180`.)
- The local full gate reached all eight sessions. Dependency installation for formatting, lint, types, tests and licence verification failed on PyPI DNS in this sandbox. The frozen run completed all eight sessions, including 4,676 existing tests. The two declared tools, `nox` and `typos`, were exercised locally, and `nox -s typos docs` passed with 274 relative links and zero broken. (`brief.md:50`, `gate-logs/C4-ci.log:147`, `gate-logs/C4-ci.log:173`, `gate-logs/C4-ci.log:177`.)

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: review-file-spec-open-rules (iteration 6)

Two findings, both in text that iteration 6 wrote or extended. Everything else I attacked held (last section). Paths are relative to `$PDCA_TARGET`; `v1` is `docs/design/specs/review-file/v1.md`.

## Findings

- NEEDS-HUMAN [impl] — `docs/design/specs/review-file/v1.md:2292-2294`: **R13 step 5 now runs the FX-leg gate on an `a` that confirms a match, which books nothing.** The new text says "on a row marked `a` that is not already `applied`, the FX-leg gate on the saved postings". An `a` over a `search` match is a `confirm`, not a `create` (stage 1, `v1:804-820`).
  - Failing case: a `pending` row matched (`search`) to an ordinary hand-written entry, with `Aktiva:Bank:Sparbuch` (EUR alone) in its account column. After the review, that account's `open` is changed to USD alone, and the review is saved with `a`, nothing typed over.
  - By R13 the gate's result has changed, so L1 leaves the row out. By the decide table (`v1:885`) the confirm is recorded, and that row has no "L1 leaves it out" outcome for a `pending` or `approved` row. The file has two outcomes.
  - L1 ("a created row marked `a`", `v1:915-916`), R11 ("Where `a` records a create") and 0005 §12 (a row decided as a match is checked by its match predicate) all limit these checks to creates.
  - The code does too: `src/autobook/pipeline/review_parser.py:968` runs the gate only where `kind == "create"`. I ran this case through the parser: `kind` `confirm`, `gate_changed` `False`, approval recorded.
  - Fix: say "on a row whose `a` is decoded `create`" in R13, and "of a create" for the gate in R4 step 5 (`v1:780-784`). Chapter 5 (`docs/design/architecture/05-building-block-view.md:2092`) has the same loose "every row marked `a`", but this patch did not write that.

- NEEDS-HUMAN [impl] — `docs/design/specs/review-file/v1.md:927-929` and `:3570-3572` (question 65): **the code does something else with a row L1 leaves out, and no open question says so.** The difference is older than this patch. But the patch rewrites L1, adds C255 as the case for "leaves out", and criterion 5 asks for a note wherever the code does not follow the text of criterion 4.
  - v1 says the table's `create` rows govern: the row becomes `pending`, with no approval, and its match is cleared (`v1:881-882`, question 27 at `v1:3227-3232`).
  - The code leaves the row as it was (`src/autobook/pipeline/decide.py:439-441`). An `approved` row whose file saves the same postings stays `approved`, and a `skipped` one stays `skipped`. Tests pin both (`tests/test_fx_gate.py`, `test_an_approved_row_whose_result_changed_says_how_to_withdraw_it` and `test_a_skipped_row_whose_result_changed_is_not_sent_to_a_new_review`).
  - I ran it: C255's file saved once before the `open` change and again after it. v1 gives `pending`; the code reports "left as it was, still approved".
  - C255 cannot show this, because its row starts `pending`, where both readings agree.
  - Fix: one sentence in question 65 (or 27) that records the difference. If the maintainer prefers the code's behaviour, the table has to change before #344 freezes v1; that choice is not the builder's.

## Attempted to refute; could not

- **Red→green.** The three stale phrases of the brief's *Falsifiability* are in `v1` at the base and gone now. This is a text search only. `gate-logs/C4-verify.log` ends `unverifiable` (exit 77) because the patch ships no test, as the brief expects. `gate-logs/C4-ci.log` shows the full gate passing; I did not re-run it.
- **C255 against production code.** An equivalent world (EUR-only account changed to USD after the review, `a` on both rows) gave: file accepted, the changed row left `pending` and reported, the other row `approved`. As written.
- **C250, account typed over to a two-currency source.** `decide` refuses in the parse with exit 5, at the row's line. The stale-tuple half cannot be run, since no version gate exists (#46).
- **Gate before the currency check (sign-off item 1).** R4 step 5, *Stage 2 judges*, *Live checks*, L1 and R13 agree with each other and with `_decision` and `_gate`, apart from the confirm case above. Question 65 no longer calls the code behind on this.
- **C253's reason (sign-off item 2).** It is limited to `unverified` creates in R4, C253 and question 63. The `pending` row keeps `full`, as `src/autobook/pipeline/review_file.py` gives it (`fx_ground`).
- **Order of the checks and `--check`.** The citations of 0005 §10.4, §10.6 and §12 say what R4 claims, and the recovery specification also limits the journal refusal to a `decide` that would record a decision.
- **Withdrawn questions 44 to 49.** No reference to them is left, and the remaining references to question 58 still point at text that is there.

For the runs I used a throwaway test in my scratch directory, the target's own test helpers and source, and the Python environment of the harness's worktree, since the system Python has no `beancount`.

<!-- pdca:leaf-complete -->

### Advisory — security-review

Attacker-reachable inputs this diff touches: none in code. The patch changes three Markdown files. The contract it edits does describe two untrusted surfaces: the saved review file, and (from D3 on) the correspondent and tags of a paperless document.

**Verdict: no finding.** No attacker-reachable input is touched, because no parser, renderer, store, ledger or network path changes. The specification text was still read as the contract that later code will follow.

What I checked:

- **L4 no longer refuses every `u`** (`docs/design/specs/review-file/v1.md:941-959`). The risk is that a user marks the row's own entry as unrelated and so hides it from the closing-balance check. The exits still cover the uncertain cases. A changed file, a match row, and a check that does not hold the evidence's `files` all still count the entry as possible (`docs/design/specs/recovery/v1.md:708-732`). A review line whose entry has since left the ledger also exits 5 (C251, `v1.md:2999`). C195 and C196 cover both the changed-file and the unchanged-file case. As built, `decide` refuses every `u` (`src/autobook/pipeline/decide.py:1009-1016`), so nothing is loosened today.
- **Stored destination of an `unverified` create** (`v1.md:1306-1362`). The review shows the booked postings and the gate result for those same postings. An account typed over exits 5 (C248). A reapproval writes no ledger entry. A changed memo or a new rule proposal therefore cannot get one account approved while another is booked.
- **Order of `decide`'s checks** (`v1.md:764-797`). Any check that ends `decide` records nothing. The ledger is read only under the writer lock, and the second check of the file is also under it. Parsing before the version gate changes only which exit code is reported; a stale review is still not recorded. `--check` passes an existing journal but records nothing.
- **FX-leg gate inside the parse** (`v1.md:2287-2303`). A row left out by a changed gate result stays `pending` without an approval (C255), so skipping the currency check on it approves nothing. The code already works in this order (`src/autobook/pipeline/review_parser.py:968-977`).
- **Document hint** (`v1.md:2212-2240`). The bans on document content, on storing names, and on names reaching staging, a log, an error message or a model stay binding. Correspondent and tags remain echoed text under R11, and the parser reads nothing from the line. One overlong correspondent or tag list could block the whole review. That hazard stays on record, with a requirement that the D3 document bound the length. No hint is written before D3.
- **Test coverage.** The patch ships no executable test, as the brief expects for a docs-only change. `gate-logs/C4-verify.log` reports it as unverifiable (exit 77). The refusal cases are written as conformance cases (C195, C196, C248 to C255), not only the accepting ones.

I did not run a reproducer: there is no changed code to run. These conclusions come from reading the text against the target source.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C4 Verification (red→green) — Decide whether to accept textual red→green before freeze. The three markers cleared after stash pop and local docs and spelling passed. The frozen full gate passed, while the verifier exited 77 because the contract cases are prose (`gate-logs/C4-ci.log:177`, `gate-logs/C4-verify.log:10`).
- [ ] C5 Causal adequacy — Preserve match confirmation and no-create handling when moving the FX gate. R13 covers every `a`, including a match confirmation, and R4's pending-row offer can override no-create handling when another leg is excluded (`docs/design/specs/review-file/v1.md:2292`, `docs/design/specs/review-file/v1.md:818`, `docs/design/specs/review-file/v1.md:1344`).
- [ ] T5 Judgment — Confirm prior-art coverage for all three changed paths before freeze. The brief records #303, #309 and two rejected #197 attempts, while the supplied path history contains one synthetic base commit and cannot corroborate the merged or closed-work search (`brief.md:54`, `brief.md:66`).
- [ ] Validation — fitness-to-purpose — Decide whether the resulting contract is ready for #344 to freeze. The ruling governs which judgements users can record, what reapproval binds them to, and which failure they see when checks overlap (`brief.md:43`, `brief.md:75`, `docs/design/specs/review-file/v1.md:764`).
- [ ] `docs/design/specs/review-file/v1.md:2292-2294`: **R13 step 5 now runs the FX-leg gate on an `a` that confirms a match, which books nothing.** The new text says "on a row marked `a` that is not already `applied`, the FX-leg gate on the saved postings". An `a` over a `search` match is a `confirm`, not a `create` (stage 1, `v1:804-820`).
- [ ] `docs/design/specs/review-file/v1.md:927-929` and `:3570-3572` (question 65): **the code does something else with a row L1 leaves out, and no open question says so.** The difference is older than this patch. But the patch rewrites L1, adds C255 as the case for "leaves out", and criterion 5 asks for a note wherever the code does not follow the text of criterion 4.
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
- Iteration delta (if iterating): Rejected only for the text defects below. Keep the rest of the patch as it is: make these targeted edits to iteration 6's text, do not rewrite the rules or add others. Docs only, no code. Line numbers are in v1 as patched by iteration 6. 1. The FX-leg gate runs on creates only (R13 step 5, v1:2291-2294; R4 step 5, v1:779-787). "On a row marked `a` that is not already `applied`" also covers an `a` that stage 1 decodes as `confirm`, which books nothing; the decide table (v1:885) records that confirm, so the file has two outcomes. Limit the gate on the saved postings, and the checks of the accounts a create books to, to a row whose `a` is decoded `create` (reapprovals of an `unverified` create included), as review_parser.py:968 does. Chapter 5 (05-building-block-view.md:2090-2091, "every row marked `a`") gets the same limit. 2. The offer `full` of a `pending` row (R4, *The offer of an `unverified` create*, v1:1344-1345; repeated in C253, v1:3001). The sentence must not reach a no-create row: a split decided by a rule can have "destination currency unknown" on one part and an excluded FX leg on another, and is then `out_of_scope` (tests/test_fx_gate.py, test_an_fx_leg_beside_an_unknown_currency_puts_the_row_out_of_scope), so item 1 of *Offer* gives it a no-create offer. Limit the sentence, in both places, to a `pending` row that is not a no-create row. Do not change the *Offer* definition. 3. A row L1 leaves out because its gate result changed: change the text to what the code does (decide.py:439-453; chapter 5, *FX-leg gate* table, "leaves the row as it was"). Nothing is recorded for the row: an `approved` row stays approved, a `skipped` one skipped, a `pending` one pending, each with its match. The one exception: where the row is `approved` with other postings than the file saves, that approval is withdrawn (`pending`, no approval). - Correct the `create` rows of the decide table with Edited `no` (v1:881-882), L1's sentence on what the first two results record (v1:924-932), and question 27 (v1:3224-3232), and any other sentence that says a left-out row becomes `pending`. - Only "leaves it out" changes. A row that L1 QUEUES (the trade line's clearing destination, C142) is still recorded `pending` with no approval and its match cleared. G4 still overrides: where the row's match is lost, exit 5. - Cover it in conformance: an `approved` row whose file saves the same postings stays approved; a `skipped` row stays skipped; an `approved` row whose file saves other postings is withdrawn. The tests in tests/test_fx_gate.py (test_an_approved_row_whose_result_changed_says_how_to_withdraw_it, test_a_skipped_row_whose_result_changed_is_not_sent_to_a_new_review) show the first two. C255 stays as it is. 4. Record in *Open questions* of v1, in one or two sentences, that 0005 §12 (0005:3106-3110) reads differently from v1 on a `pending` row with "destination currency unknown": 0005 does not treat that result as the row's own ground for `m`, v1 does and gives `full`. v1's reading is confirmed. Do not edit 0005. Confirmed at the earlier sign-offs. Keep these as written; do not reopen or change them: - A. Where a file has a parse error and a stale version tuple, the parse error wins (parse before version gate). The place of the loading failures (exit 2) stays open as R4 has it. - B. L4 also refuses `u` on a line whose entry no longer resolves in the loaded ledger (C251, question 52), although this goes beyond criterion 1. - C. Question 66 as written: an `unverified` create is always listed and never a no-create row, `s` on it is a no-op, `a` exits 5 only where the gate excludes a booked posting or a check bars it, and the review shows neither method nor queue reason. The departure from 0005 §7 is accepted. - D. The FX-leg gate stays in the parse (step 5), before the checks of the accounts a create books to, and the seven steps keep their order. - E. C253's outcome (`no_chosen_match`), its reason limited to `unverified` creates.
- By / date: Eduard Ralph / 2026-12-26

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 9 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
