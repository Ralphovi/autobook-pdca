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

Review Autobook’s draft review-file v1 before #344 freezes it, covering recovery judgements, booked destinations, document hints, `decide` check order, and implementation-status notes.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief and carried-forward rulings give specific outcomes for the draft contract and define the scope of the freeze review (`brief.md:10`, `brief.md:95`). |
| C2 Reproduction (red pre-fix) | PASS | The stashed base reproduced all three stale claims and contained both required prerequisite rules (`brief.md:42`, `docs/design/specs/recovery/v1.md:702`). |
| C3 Change | PASS | The three changed documents stay within the agreed specification and architecture scope, with draft metadata intact (`docs/design/specs/review-file/v1.md:4`, `docs/design/specs/recovery/v1.md:2068`, `docs/design/architecture/05-building-block-view.md:2018`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Decide whether the textual red→green is sufficient before freeze. All three stale markers cleared and local docs and spelling passed. Local package installation blocked the full rerun, the frozen full gate passed, and the bundle verifier exited 77 because the docs-only patch supplies no executable contract test (`gate-logs/C4-ci.log:177`, `gate-logs/C4-verify.log:10`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Reconcile the FX-leg gate’s placement with §7 before freeze. The two orders can give different exits for a stale review and can turn one excluded, unedited row into a whole-file refusal (`docs/design/specs/review-file/v1.md:782`, `docs/design/specs/review-file/v1.md:797`, `docs/design/proposals/draft/0005-beancount-ledger.md:1265`). |
| T1 Structure | PASS | The documentation checks passed, and the new conformance cases and open questions use unused IDs with their rules and follow-up issues identified (`docs/design/specs/review-file/v1.md:2985`, `docs/design/specs/review-file/v1.md:3539`, `gate-logs/C4-ci.log:163`). |
| T2 Shape | PASS | The path scan found no security-relevant path touched, and the revised hint preserves the privacy limits and parser isolation regardless of D3’s chosen format (`gate-logs/T2-threat-model.log:10`, `docs/design/specs/review-file/v1.md:2213`, `docs/design/specs/review-file/v1.md:2223`). |
| T3 Runtime | N/A | This change touches documentation only. Runtime work remains tracked under #38, #46 and #127, and the test-environment gate found no dependency, test-module or test-environment change to collect (`docs/design/specs/review-file/v1.md:3539`, `gate-logs/C4-testenv-collect.log:10`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check and the substantive audit re-runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm the affected-path history and closed or rejected work before publishing. The brief records #303, #309 and two stopped #197 attempts, and the supplied one-commit target has no remote or historical refs to verify that search (`brief.md:54`, `brief.md:66`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether the revised review-file contract is ready for #344’s stable freeze once FX precedence is unambiguous. Implementers need one outcome for the same saved review (`brief.md:43`, `docs/design/specs/review-file/v1.md:764`). |

### FX-leg precedence

- **Typed-over account and stale tuple.** In C250’s stale F1, mark an ordinary row `a` and change its destination to another source account that is open for EUR and GBP. The account allows EUR, so the ordinary account checks can pass. Proposal 0005 §7 makes this FX exclusion a parse refusal with exit 5. R4 puts the FX-leg gate in stage 2, so the stale tuple ends the command first with exit 3. C250’s malformed-row and closed-account fixtures do not distinguish these readings. Keep parse before version, and specify which FX refusals the parse owns (`docs/design/specs/review-file/v1.md:779`, `docs/design/specs/review-file/v1.md:797`, `docs/design/specs/review-file/v1.md:2987`, `docs/design/proposals/draft/0005-beancount-ledger.md:1269`).
- **Untouched account and current tuple.** Write a review with an ordinary EUR create proposed to an unimported account open for EUR, then replace that account’s declared currency with USD before saving `a` with the account untouched. With a current tuple, §7 requires the FX-leg gate to leave out the row before the account-currency check can refuse the file. R4 and R13 put the currency check in the parse and defer the gate. Preserve the row-level outcome when reconciling the two checks and cover the ordering in conformance. The existing parser already skips its create-currency checks when the gate result changed on an untouched row (`docs/design/proposals/draft/0005-beancount-ledger.md:1274`, `docs/design/specs/review-file/v1.md:2120`, `docs/design/specs/review-file/v1.md:2278`, `src/autobook/pipeline/review_parser.py:967`).

### Review evidence

- Stashing the patch exposed the three stale phrases at base lines 1085, 3163 and 3246 of `docs/design/specs/review-file/v1.md`. After restoring the patch, all three were absent, the working diff matched `patch.diff` byte for byte, and `git diff --check` passed.
- R6 gives the decisive create-versus-match distinction in C195 and C196. For the create, an unchanged file in the recorded set rules Z out, so the new `u` can pass. For the match, the file test cannot rule Z out. The recovery note preserves the previously approved stale-line exception. The booked-destination rule agrees with recovery R5 and C248 checks the displayed account, reapproval and refusal of an edit (`docs/design/specs/recovery/v1.md:590`, `docs/design/specs/recovery/v1.md:708`, `docs/design/specs/recovery/v1.md:2068`, `docs/design/specs/review-file/v1.md:2943`, `docs/design/specs/review-file/v1.md:2985`).
- The draft defers hint form and length to D3 and withdraws questions 44–49. The four implementation-status notes distinguish the proposed contract from the running command. C249 distinguishes `--check` from a decision that would write staging. C253 includes both candidates, gives `no_chosen_match`, and bars misleading duplicate-booking advice. R10 now makes the `match_held` candidate conditional on still finding the entry (`docs/design/specs/review-file/v1.md:1955`, `docs/design/specs/review-file/v1.md:2203`, `docs/design/specs/review-file/v1.md:2986`, `docs/design/specs/review-file/v1.md:2990`, `docs/design/specs/review-file/v1.md:3332`, `docs/design/specs/review-file/v1.md:3539`).
- The independent `nox -s docs typos` run passed, including six docs-check tests and 274 relative links. The frozen full gate shows 4,676 tests passed with 15 deselected and all eight sessions succeeded. The local dependency failures were package availability on the review host. The frozen test-environment and threat-model logs report the results of their path predicates, which agree with the three Markdown paths in the working diff (`gate-logs/C4-ci.log:147`, `gate-logs/C4-ci.log:160`, `gate-logs/C4-testenv-collect.log:10`, `gate-logs/T2-threat-model.log:10`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 341, iteration 5

Paths are in `$PDCA_TARGET`. `v1` is `docs/design/specs/review-file/v1.md`; `0005` is
`docs/design/proposals/draft/0005-beancount-ledger.md`. The settled points A, B and C and the
order of the seven steps are not reopened. Two findings, both by reading. Neither was executed.

## Findings

- NEEDS-HUMAN [human] — `v1:2990` (C253) with `v1:3549-3554` (question 63): **the reason given for C253's offer also reaches `pending` rows, and there it leaves a row that takes neither `a` nor `m`.** C253 says that with "destination currency unknown" "the gate excludes no posting, so the row is no §7 FX confirmation on its own ground". That is argued from the general *Offer* definition (`v1:138-144`), not from `unverified`. Question 63 then lists the code's `full` as behind, "as on a `pending` row today", and says #38 builds what is missing.
  - *Failing case:* a `pending` row whose rule names an asset account with no currency in its `open`, and one hand-written entry of the right amount to an expense account. `propose` drops the match because the gate holds the row's own leg (`src/autobook/pipeline/disposition.py:374-382`, `:842-846`) and stages the row `match_held` (`:641`). `decide` refuses every `a` on it (`v1:1955-1957`; `src/autobook/pipeline/review_parser.py:969`). Today `m` works, because the offer is `full` (`src/autobook/pipeline/review_file.py:1359`). Under C253's reasoning the offer is `no_chosen_match`, so `m` aborts too, and only `s` or `?` is left. `0005:1314-1318` says such a match "becomes a chosen match that needs `m`".
  - *The text also disagrees with itself:* C238 (`v1:2975`) uses the definition's phrase, "the FX-leg gate would hold back", for exactly this result.
  - *Decision needed:* C253's outcome was ruled at sign-off and can stay. Whether the reason covers `pending` rows was not. If it does not, limit it to `unverified` creates in C253 and question 63.

- NEEDS-HUMAN [human] — `v1:796-801` (R4, stage 2) with `v1:3560-3562` (question 65): **R4 puts the FX-leg gate after the version gate, but 0005 §7 makes one of its refusals part of the parse, and v1 does not say that it departs from it.** `0005:1269-1270`: an account typed over that the gate would put out of scope "aborts the parse (exit 5), like an account whose currency is not allowed". `0005:1278-1280` repeats it for any row with a typed-over posting.
  - *Failing case:* a file with a stale version tuple and `a` on a row whose account the user typed over to a EUR and GBP source account. By R4 it exits 3. Read with 0005 §7 and v1's own "parse before version gate", it exits 5. The check 0005 likens it to, a currency the account does not allow, is in v1's step 5 and does exit 5 (`v1:781-786`). So two edits that 0005 treats alike get different codes.
  - *Consequence:* question 65 records the code as behind for refusing inside the parse, although that is what 0005 §7 describes. This is the kind of two-code conflict that sign-off item 3 was meant to remove, and no case covers it (C250 covers a closed account only).
  - *Decision needed:* either move the refusal of a typed-over account into step 5, or keep stage 2 and record it as v1's own choice against §7.

## The evidence

- There is no executable red→green. `gate-logs/C4-verify.log` exits 77 because the patch ships no test, which the brief expects. The pass in `gate-logs/C4-ci.log` shows that code, links and spelling are unharmed; it says nothing about whether the new rules are right.
- What I re-ran: the target's diff has the same changed lines as `patch.diff`. The three red markers are each found once in the base `v1` and not at all in the patched one. `lint_docs.py`, `docs_links.py` and `adr_index.py` pass. I did not re-run `nox -s gate` or the test suite (`beancount` is not installed for the system Python), so for those I rely on the frozen log.

## Attempted and not refuted

- **Sign-off item 1 (sources of the order):** 0005 §10.4, §10.6 and §12 say what `v1:764-771` cites them for.
- **Item 2 (`--check` with a journal):** `v1:777-779` and C249 agree with 0005 §10.4 ("a `decide` that would record a decision").
- **Item 3, as worded:** `a` to a closed ordinary account now has one exit code, 5, in R4, R13, L1 and C250.
- **Item 4 (comments):** `_other_side` and `_booked_beside` do ignore the row's status (`src/autobook/pipeline/review_file.py:752`, `:783`), and question 63 records it.
- **Item 6 (`match_held`):** the qualified sentence at `v1:1955-1962` holds, and chapter 5 agrees.
- **L4 against recovery R6:** C195, C196 and C251 follow from R6's table for a create, a match and an entry that no longer resolves. L4 refers to the table and does not copy it.
- **C248, C252 and C254:** account column, gate result, offer, `shown` and exit codes agree with E4 and with `src/autobook/pipeline/fx_gate.py`.
- **Document hint:** no example of the full form and no live question 44 to 49 is left, and the length hazard is on record in R12.
- **Questions 41, 43, 58, 62, 64 and 65:** what they say the code does today matches the code. The objection above to question 65 is about which side is behind, not about what the code does.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory)

**Attacker-reachable inputs this diff touches: none in code.** The patch changes three documents only. As contract text for code still to be built (#38, #41, #46, #127), it touches the rules for the handed-back review file (threat model, input 5), other writers of the ledger (input 4) and paperless correspondents and tags (input 6).

**No finding.** I read the contract as an implementer would build it, and checked:

- **`u` on an `unverified` row (L4), `docs/design/specs/review-file/v1.md:932-955`.** The narrowed refusal could let a user judge the row's own lost entry "unrelated".
  - The new text takes possible entries from the recovery specification's table (`docs/design/specs/recovery/v1.md:625`, R6). The file rule applies to a create only, and is not applied where the evidence's `files` is not held, so a missing input refuses more, not less.
  - A line whose identity no longer resolves also refuses (C251). That closes the case of an old review that shows the entry as it was before the edit.
  - R6 says that a `u` never releases a hold, so a wrong judgement does not by itself permit a second booking.
- **Reapproval of an `unverified` create, `v1.md:1301-1352`.** The account column, gate results, searches, `shown` and *Same* all follow the booked postings, so what is shown is what `a` approves. A later proposal, which memo text can influence, cannot change the approved account. An account typed over exits 5 (C248). The reapproval writes no ledger entry.
- **Order of `decide`'s checks, `v1.md:764-797`.** The writer lock comes before the ledger load and the parse. The file is checked again under the lock. The version gate still runs before anything is recorded, so parsing first changes only the exit code. `decide --check` goes on past a journal but records nothing, which agrees with 0005 §10.4 ("a `decide` that would record a decision").
- **Document hint, `v1.md:2203-2232`.** These rules remain: no document content, names not stored, correspondent and tags treated as echoed text (R11), and nothing personal in staging, logs, errors or a model backend. The parser reads nothing from the line. The denial of service through an overlong correspondent or tag list stays on record, and the D3 document has to bound the length. No code writes names there today.
- **Personal data.** A search of the patch for IBAN-like strings and long digit runs found none. The new cases use the specification's synthetic examples.

**Test coverage.** The patch ships no executable test, so C4-verify is unverifiable, as the brief expects. The hostile or faulty paths in the new rules have conformance cases (C195, C196, C248 to C254). I checked these by reading and ran no reproducer. The code differences are recorded as open questions 62 to 65; today `decide` refuses every `u` (`src/autobook/pipeline/decide.py:1009-1016`).

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C4 Verification (red→green) — Decide whether the textual red→green is sufficient before freeze. All three stale markers cleared and local docs and spelling passed. Local package installation blocked the full rerun, the frozen full gate passed, and the bundle verifier exited 77 because the docs-only patch supplies no executable contract test (`gate-logs/C4-ci.log:177`, `gate-logs/C4-verify.log:10`).
- [ ] C5 Causal adequacy — Reconcile the FX-leg gate’s placement with §7 before freeze. The two orders can give different exits for a stale review and can turn one excluded, unedited row into a whole-file refusal (`docs/design/specs/review-file/v1.md:782`, `docs/design/specs/review-file/v1.md:797`, `docs/design/proposals/draft/0005-beancount-ledger.md:1265`).
- [ ] T5 Judgment — Confirm the affected-path history and closed or rejected work before publishing. The brief records #303, #309 and two stopped #197 attempts, and the supplied one-commit target has no remote or historical refs to verify that search (`brief.md:54`, `brief.md:66`).
- [ ] Validation — fitness-to-purpose — Decide whether the revised review-file contract is ready for #344’s stable freeze once FX precedence is unambiguous. Implementers need one outcome for the same saved review (`brief.md:43`, `docs/design/specs/review-file/v1.md:764`).
- [ ] `v1:2990` (C253) with `v1:3549-3554` (question 63): **the reason given for C253's offer also reaches `pending` rows, and there it leaves a row that takes neither `a` nor `m`.** C253 says that with "destination currency unknown" "the gate excludes no posting, so the row is no §7 FX confirmation on its own ground". That is argued from the general *Offer* definition (`v1:138-144`), not from `unverified`. Question 63 then lists the code's `full` as behind, "as on a `pending` row today", and says #38 builds what is missing.
- [ ] `v1:796-801` (R4, stage 2) with `v1:3560-3562` (question 65): **R4 puts the FX-leg gate after the version gate, but 0005 §7 makes one of its refusals part of the parse, and v1 does not say that it departs from it.** `0005:1269-1270`: an account typed over that the gate would put out of scope "aborts the parse (exit 5), like an account whose currency is not allowed". `0005:1278-1280` repeats it for any row with a typed-over posting.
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
- Iteration delta (if iterating): Rejected only for the two text defects below. Keep the rest of the patch as it is: make these targeted edits to iteration 5's text, do not rewrite the rules or add new ones. Line numbers are in v1 as patched by iteration 5. 1. The FX-leg gate belongs to the parse, not to stage 2 (R4, Order of the checks, v1:779-803; question 65, v1:3558-3562). 0005 §7 (0005:1269-1280) says that an account typed over that the gate would put out of scope "aborts the parse (exit 5)", and that for a row with no posting typed over the gate is decided before §12's currency check, so that a changed gate result leaves the row out and does not abort the file. R4 puts the gate after the version gate, and R4 with R13 puts the currency check before it. - Move the FX-leg gate on the saved postings into step 5, before the checks of the accounts a create books to. The seven steps keep their order. - A row with no posting typed over whose gate result has changed is left out and reported (L1), and the currency check does not refuse the file for it. - Make "Stage 2 judges ...", Live checks, L1 and R13 (step 5 and the paragraph after the list) agree. - Question 65: remove the sentence that calls the code behind for refusing inside the parse. The code already does this (review_parser.py, `_decision` and `_gate`). The missing version gate stays recorded. - Cover both in conformance: a stale version tuple with `a` on a row whose account was typed over to a source account open for EUR and GBP: exit 5; and a current tuple with `a` on an untouched EUR row whose destination's `open` was changed to USD alone after the review: the row is left out and reported, the file is not refused. 2. C253's reason must not reach `pending` rows (v1:2990; question 63, v1:3549-3554). The outcome of C253 stays (`no_chosen_match`). Limit the reason, that "destination currency unknown" is no ground of the row's own, to `unverified` creates, in C253 and wherever the text states it. A `pending` row with that result and a match candidate keeps the offer `full`, as the code gives it (review_file.py:1359; tests/test_fx_gate.py, case `only-the-proposal`); otherwise a `match_held` row would take neither `a` nor `m`. Question 63 must not call the `pending` behaviour a gap: only the `unverified` create is behind (#38). Do not change what the Offer definition gives a `pending` row. Confirmed at the earlier sign-off. Keep these as written; do not reopen or change them: - A. Where a file has a parse error and a stale version tuple, the parse error wins (parse before version gate). The place of the loading failures (exit 2) stays open as R4 has it. - B. L4 also refuses `u` on a line whose entry no longer resolves in the loaded ledger (C251, question 52), although this goes beyond criterion 1. - C. Question 66 as written: an `unverified` create is always listed and never a no-create row, `s` on it is a no-op, `a` exits 5 only where the gate excludes a booked posting or a check bars it, and the review shows neither method nor queue reason. The departure from 0005 §7 is accepted.
- By / date: Eduard Ralph / 2026-12-26

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 9 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
