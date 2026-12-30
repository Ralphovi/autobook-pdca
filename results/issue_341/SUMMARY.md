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

Bring the draft review-file specification in line with recovery, settle the document hint and decision order before the v1 freeze, and correct the recorded build status.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines observable outcomes for the draft contract and supplies the integration prerequisites for review (`brief.md:9`, `brief.md:156`, `docs/design/specs/review-file/v1.md:1000`, `docs/design/specs/recovery/v1.md:702`). |
| C2 Reproduction (red pre-fix) | PASS | Stashing the patch reproduced all three specified stale-text markers in the pre-fix review-file v1 at lines 1085, 3163 and 3246 (`patch.diff:451`, `patch.diff:886`, `patch.diff:965`). |
| C3 Change | PASS | The three changed files are the draft contract and its recovery and architecture counterparts. The patch can ship as a specification correction ahead of #344 (`docs/design/specs/review-file/v1.md:4`, `docs/design/specs/recovery/v1.md:2068`, `docs/design/architecture/05-building-block-view.md:2013`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Decide whether to accept textual red→green for the new contract. All three markers cleared and docs and spelling passed locally. The frozen full gate passed, while the verifier exited 77 because the bundle contains no executable contract test (`gate-logs/C4-ci.log:177`, `gate-logs/C4-verify.log:10`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Qualify the re-review rule so an edited `a` cannot be read as confirming the old entry and discarding the user's destination. Its unqualified confirmation statement still conflicts with stage 1 and C129 (`docs/design/specs/review-file/v1.md:1285`, `docs/design/specs/review-file/v1.md:826`, `docs/design/specs/review-file/v1.md:2955`). |
| T1 Structure | PASS | The recovery table remains the authority for ruling entries out, and the chapter links readers to the draft for the file contract (`docs/design/specs/review-file/v1.md:973`, `docs/design/specs/recovery/v1.md:702`, `docs/design/architecture/05-building-block-view.md:2013`). |
| T2 Shape | PASS | D3 can choose the hint format while the parser ignores it and the existing length and privacy restrictions still apply. The threat-model gate found no security-relevant path touched (`docs/design/specs/review-file/v1.md:2241`, `docs/design/specs/review-file/v1.md:2254`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | This bundle changes Markdown only. The collection gate found no dependency, test module or test-environment file change (`gate-logs/C4-verify.log:10`, `gate-logs/C4-testenv-collect.log:10`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The gate defers their substantive audit to publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | PASS | C117 and C129 distinguish an untouched match confirmation from an edited create, including the claim release. Two focused parser tests and a synthetic split-posting check corroborated that distinction (`docs/design/specs/review-file/v1.md:2946`, `docs/design/specs/review-file/v1.md:2955`, `tests/test_decide.py:1233`, `src/autobook/pipeline/review_parser.py:623`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm the settled recovery behavior, decision precedence and D3 handoff are fit to freeze under #344, since changing what a decision records or when parsing aborts will require a new version (`docs/design/specs/review-file/v1.md:769`, `docs/design/specs/review-file/v1.md:2241`, `docs/design/specs/review-file/v1.md:2358`, `docs/design/specs/recovery/v1.md:2068`). |

- The patched review copy matched the bundle after unstashing and passed `git diff --check`. The two parser tests passed against existing code. A synthetic review with a held search match also confirmed the untouched split, then produced an approved create with the edited posting account and released the search claim when that account was typed over.
- Local `nox -s gate` ran docs and spelling successfully. Formatting, lint, types, test and licence sessions could not install their dependencies. Three direct FX tests also stopped during import because Beancount was absent locally. The frozen gate ran the full suite with 4,676 passes and 15 deselections and completed all eight sessions (`noxfile.py:159`, `gate-logs/C4-ci.log:147`, `gate-logs/C4-ci.log:177`).
- Prior art was checked by all three changed paths on public main and at the bundled base `359bf05a`. The base history located the lost-judgement revision in review-file v1, the recovery drafts in recovery v1, and the #299 implementation in chapter 5. The repository returned zero closed-unmerged PRs. The brief records two earlier #197 attempts that stopped with empty patches. [Review-file history](https://github.com/Ralphovi/autobook/commits/359bf05a77aa992394185a2a509ac3816e6e23ba/docs/design/specs/review-file/v1.md), [recovery history](https://github.com/Ralphovi/autobook/commits/359bf05a77aa992394185a2a509ac3816e6e23ba/docs/design/specs/recovery/v1.md), [chapter 5 history](https://github.com/Ralphovi/autobook/commits/359bf05a77aa992394185a2a509ac3816e6e23ba/docs/design/architecture/05-building-block-view.md), [#197](https://github.com/Ralphovi/autobook/issues/197) and `brief.md:66`.

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 341, iteration 8 (advisory)

`v1` is `docs/design/specs/review-file/v1.md` as patched, read at `$PDCA_TARGET`.

## Finding

- NEEDS-HUMAN [impl] — `docs/design/specs/review-file/v1.md:3573-3575` (question 58): **the as-built note is false for an ordinary matched row, and following it now books the line a second time.** It says that `propose` stores no account on a row it matches, so the row shows `(none)`, "and `a` on it aborts until the user types an account (R11)". That holds only where `held_match` is `null` (a match §7 only offers, or one not shown as the proposal).
  - **Failing case, run against the target code:** a `pending` row with a `search` match that its one `m` line shows, no proposed account, column `(none)`. `a` as written is decoded `confirm` and recorded `approved`. It does not abort. With an expense account typed over `(none)`, the same `a` is an approved `create` beside the matched entry.
  - **Why:** only a create needs an account (`src/autobook/pipeline/review_parser.py:968`). The note also contradicts R11 (`docs/design/specs/review-file/v1.md:2153-2155`, *What only a create checks*: "an `a` that confirms a match (R1) needs none") and the stage 1 table this patch rewrites.
  - **Why it belongs to this diff:** the sentence itself is unchanged, but the patch deleted the paragraph above it, which was about offered matches and gave it its scope. Criterion 5 asks for false as-built sentences to be corrected. The brief calls this paragraph "still true"; that is right only for the offered case.
  - **Fix:** limit the sentence to a row whose match no line shows as its proposal (`held_match` `null`), and say that on any other matched row `a` confirms at `(none)`. The rest of the paragraph can stay for #342.

## Attempts that did not refute the patch

- **The evidence.** The three red markers of the brief, and `rec`'s "text is to be revised", are each in the base and gone after the patch. The docs lint and the link check pass here. The frozen full gate passed (`gate-logs/C4-ci.log`). `C4-verify` exits 77 because the patch has no test, as the brief expects. So the red→green is a text search: it shows that old sentences are gone, not that the new ones are right.
- **The one edit this round asked for** (`docs/design/specs/review-file/v1.md:826-842`, R4, stage 1). The `create` and `confirm` rows agree with `src/autobook/pipeline/review_parser.py:841`, for an account on the row line, on a part of a proposed split, and in a split the user writes. The two decoding tests in `tests/test_decide.py` that cover this pass here.
- **"A saved file decodes the same way every time."** I looked for a way to change the staged account without a new revision, which would turn an untouched `a` into a typed-over one. `classify_row` in `src/autobook/staging.py` raises the revision on any change of `proposed_account` or `proposed_splits`, so the older file exits 3. The claim holds.
- **The decide table.** The new "unreachable" row for `confirm` with Edited `yes` overlaps no other row. A row applied as a confirm, whose file is saved again with an account typed over, is now a `create` with Same `no` and exits 5. G3 and G4 agree with the new decoding, a lost match included (C225, C229).
- **The workaround in R4 step 5 and R13 step 5** is gone, and the set of rows the gate and the account checks judge is that of the code (`kind == "create"`, not `applied`). C250's outcomes still follow.
- **L1's left-out rows** (C255, C256) agree with `outcome` and `replaces_approval` in `src/autobook/pipeline/decide.py`.
- **References.** Every link label used is defined, no case number occurs twice, and every case cited without a row is one that the *Conformance* text lists as withdrawn.

## For information, no action asked

- `docs/design/specs/review-file/v1.md:2955`, C129, third part: `a` with an expense account typed over an ordinary `search` match is an approved create beside the entry that match named. The sign-off of iteration 7 ruled this, so I do not reopen it. No comment above such a row warns of it: R4's comment is for offered matches only. Since every matched row shows `(none)` today, #342 is the place to consider that.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory)

**Attacker-reachable inputs this diff touches: none in running code.** The patch changes three design documents only (`docs/design/architecture/05-building-block-view.md`, `docs/design/specs/recovery/v1.md`, `docs/design/specs/review-file/v1.md`). It does change the rules that later code will follow for two inputs the threat model calls untrusted: the review file as handed back (item 5) and paperless metadata (item 6). I read the new text as a design against *What must hold*.

**No findings.**

What I checked. `v1` is `docs/design/specs/review-file/v1.md`, with line numbers as patched:

- **What the user approves is what is written** (`v1:826-827`, `v1:836-842`). An `a` with an account typed over now decodes to a create to the saved accounts, never to a confirm that drops the typed account. The code already does this (`src/autobook/pipeline/review_parser.py:831-852`). A split the user writes counts as typed over there too (`review_parser.py:523`).
- **A row left out because its gate result changed** (`v1:901-902`, L1 at `v1:936-954`). It gains no approval, and an approval of other postings than the file saves is withdrawn. This matches `src/autobook/pipeline/decide.py:439-455`. Proposal 0005 §7 runs the gate again at apply, so an earlier approval that stays is not booked unchecked. The skipped account check applies only to a row that this file does not approve.
- **Reapproval of an `unverified` create** (`v1:1329` on, C248, C252 to C254). The booked account, its gate results and its searches are what the row shows and what `a` approves. Another account typed over exits 5. The reapproval writes no entry, so it cannot book the line twice, also where the exchange never ran. This agrees with recovery R5.
- **`u` on an entry that may be the row's own** (L4, `v1:955` on; C195, C196, C251). The narrower refusal follows recovery R6. The file rule applies to creates only, and it needs the evidence's `files`. An identity that no longer resolves is still refused, so an old review cannot be used to judge the lost entry as unrelated.
- **Order of the checks** (`v1:769` on). The lock comes before the ledger load, and every refusal comes before anything is recorded. A stale version tuple is still never recorded, whichever exit code wins. `decide --check` goes on while a journal exists, but it records nothing. That the lock, the journal refusal and the version gate are not built is stated in questions 64 and 65, with their issues.
- **The document hint** (R12). These rules stay: no document content, names looked up at writing and not stored, no names in staging, logs, errors or a model backend, and correspondent and tags escaped as echoed text (R11), so they cannot forge a row. The parser reads nothing from the line. The denial of service from an overlong correspondent or tag list stays on record as something the D3 document has to bound. No code writes names there today.
- **Privacy of the examples.** The new conformance cases reuse the document's synthetic accounts and entries. I saw no real memo, IBAN or correspondent.

**Test coverage.** The patch ships no test, as the brief expects for a docs-only change, so C4-verify is `unverifiable` (`gate-logs/C4-verify.log`). The full gate passed (`gate-logs/C4-ci.log`). I ran no code; the comparisons with the code above are by reading.

The choices the brief lists as confirmed at earlier sign-offs (A to F) were taken as settled and not raised again.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] C4 Verification (red→green) — Decide whether to accept textual red→green for the new contract. All three markers cleared and docs and spelling passed locally. The frozen full gate passed, while the verifier exited 77 because the bundle contains no executable contract test (`gate-logs/C4-ci.log:177`, `gate-logs/C4-verify.log:10`).
- [x] C5 Causal adequacy — Qualify the re-review rule so an edited `a` cannot be read as confirming the old entry and discarding the user's destination. Its unqualified confirmation statement still conflicts with stage 1 and C129 (`docs/design/specs/review-file/v1.md:1285`, `docs/design/specs/review-file/v1.md:826`, `docs/design/specs/review-file/v1.md:2955`).
- [x] Validation — fitness-to-purpose — Confirm the settled recovery behavior, decision precedence and D3 handoff are fit to freeze under #344, since changing what a decision records or when parsing aborts will require a new version (`docs/design/specs/review-file/v1.md:769`, `docs/design/specs/review-file/v1.md:2241`, `docs/design/specs/review-file/v1.md:2358`, `docs/design/specs/recovery/v1.md:2068`).
- [x] `docs/design/specs/review-file/v1.md:3573-3575` (question 58): **the as-built note is false for an ordinary matched row, and following it now books the line a second time.** It says that `propose` stores no account on a row it matches, so the row shows `(none)`, "and `a` on it aborts until the user types an account (R11)". That holds only where `held_match` is `null` (a match §7 only offers, or one not shown as the proposal).
- [x] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/architecture/05-building-block-view.md docs/design/specs/recovery/v1.md docs/d
- [x] **Criterion 1 contradicts itself: it freezes L4 text that the revision makes false.** The brief says "What L4 says of … lines the judgement in force covers, does not change." `v1:917-921` says that where another file has ended the judgement, "the `u` would be a new judgement: the file exits 5 … (C195)". That exit 5 exists only because L4 now refuses *every* uncovered line.
- [x] **Criterion 5's list of stale "not built" text is incomplete.** It names `v1:1084-1085`, `v1:2080` and question 58. These say the same outdated thing and are not named:
- [x] **Criteria 1, 2 and 4 add rules the code does not follow, and the brief asks for no "as built" note.** `05:2016` promises that where the code differs from `v1`, "its *Open questions* say so (38 to 43, 58)". After this change that is false for:
- [x] **Criterion 4 does not settle the order it claims to fix.**
- [x] **Withdrawing questions 44 to 49 can lose a known hazard, and leaves R12 against 0002.**
- [x] **The success check is weak for half of the criteria.** The red state is three phrases in `v1`. Deleting the phrases turns the search green, and they touch criteria 1, 3 and 5 only. Criteria 2, 4, 6 and 7 have no red state, C4-verify is expected to be UNVERIFIABLE, and `nox -s gate` does not judge what the rules mean. Give the reviewer a check per criterion, for example the expected outcome of each part of C195 and C196, and the text or case ID that must exist afterwards.
- [x] **This is several decisions in one change, not "one logical fix".** Criterion 1 with 2 and 6 aligns `v1` with `rec` R5 and R6. Criterion 3 withdraws six questions about paperless. Criterion 4 makes a new normative choice on `decide`. Criterion 5 updates build status. Only the first group follows from the stated invariant ("Two specifications that describe one row say the same of it"). The brief says the split was accepted, so the human may keep it, but the Scope line should call it four topics, so that sign-off judges each.
- [x] **The stated urgency does not hold today.** The goal says "a stable specification cannot be edited again", and the invariant cites ADR-0004 for it. `v1` is `status: draft`, `stability: unstable`, and its own text says "While v1 is a draft it may change in place". The brief also puts `status` and `stability` out of scope. The inconsistencies are real, but the reason should read "before `v1` is made stable", with the step that does so named.
- [x] **The tracker record is missing from this review's inputs.** There is no `notes.json` and no `sources/`, only `brief.md` and `dependency-state.json`. So these could not be checked against the thread: that the maintainer decided the free hint form and `apply`'s order ("Rulings this brief carries"), that "Two attempts at #197 stopped on this" and why, and whether a comment sets another constraint. Criteria 3 and 4 rest on those rulings alone. Link or quote them in the brief.
- [x] C1 Spec — Confirm prior-art coverage for all three changed paths before freezing the contract. The brief records #303, #309 and two stopped #197 attempts around L4, and the supplied history contains one synthetic base commit (`brief.md:54`).
- [x] **Medium (nearest level; the scale has no exact entry).** `docs/design/specs/review-file/v1.md:929`: the new L4 accepts `u` on the row's **own** entry when an older review is saved after that entry was edited.
- [x] **Low (specification conflict; the outcome depends on how #38 reads it).** `docs/design/specs/review-file/v1.md:775`: the fixed order lets `decide` load the ledger and the store before it takes the writer lock.
- [x] C3 Change — Confirm prior art by affected path before freezing the contract. Plan records #303, #309 and two stopped #197 attempts, and the path-filtered log of the disposable checkout exposes only its synthetic base commit, so the merged and closed work could not be independently checked (`brief.md:54`, `brief.md:66`).
- [x] T5 Judgment — Confirm prior-art coverage for the three affected paths — the brief records #303, #309 and two stopped #197 attempts, and the target’s path history has one synthetic base commit, leaving merged and closed work unconfirmed (`brief.md:54`, `brief.md:66`).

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
- Follow-up for #342 (add to its brief before it runs): `v1` question 58 (`v1:3573-3575`) is false for an ordinary proposed match: `a` at `(none)` confirms it; it aborts only where `held_match` is `null`.
- Follow-up for #342 (add to its brief before it runs): `v1:1285` says `a` confirms a `search` match; add "unless an account is typed over" (R4, stage 1; C129).
- Follow-up: `apply-in` v1 (`docs/design/specs/apply-in/v1.md:508-511`) says a row left out for its gate result is `pending`; an approved one now stays approved (C256).
