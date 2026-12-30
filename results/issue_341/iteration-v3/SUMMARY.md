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

Review Autobook’s draft review-file contract before #344 freezes it, covering lost-entry judgements, booked destinations, document hints, `decide` check order, and implementation-status notes.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm the precedence of R13 refusals over a stale tuple and the permitted placement of load failures — these choices determine which diagnostic the user receives when several checks would fail (`brief.md:64`, `docs/design/specs/review-file/v1.md:764`). |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, all three specified stale phrases appeared in the base and were independently reproduced (`patch.diff:225`, `patch.diff:521`, `patch.diff:605`). |
| C3 Change | PASS | The patch stays within the three draft-specification and architecture paths named in the brief, with draft metadata and the reserved case and question IDs preserved (`patch.diff:1`, `patch.diff:50`, `patch.diff:73`, `docs/design/specs/review-file/v1.md:3295`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Decide whether to accept the textual red→green before freeze — the three stale phrases cleared and docs and spelling passed locally, the frozen full gate passed, and the bundle verifier exited 77 because the docs-only patch supplies no executable contract test (`gate-logs/C4-ci.log:177`, `gate-logs/C4-verify.log:10`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Make the no-create rule distinguish an excluded booked leg from a booked leg queued for unknown currency — treating every held leg as excluded would make R6 reject the reapproval C248 requires (`docs/design/specs/review-file/v1.md:1309`, `docs/design/specs/review-file/v1.md:1634`, `docs/design/specs/review-file/v1.md:2950`, `src/autobook/pipeline/fx_gate.py:161`). |
| T1 Structure | PASS | The recovery spec keeps R6 as the authority for ruling entries out, and the architecture links to the review spec for the contract and its shipped gaps (`docs/design/specs/recovery/v1.md:702`, `docs/design/specs/review-file/v1.md:933`, `docs/design/architecture/05-building-block-view.md:2012`). |
| T2 Shape | PASS | D3 can choose the hint’s form within R7’s line limit, the existing privacy constraints and the parser’s ignore rule. The threat-model scan reports no security-relevant path touched (`docs/design/specs/review-file/v1.md:2173`, `docs/design/specs/review-file/v1.md:2186`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | This is a draft contract change with no executable runtime change. Test-environment collection found no changed dependency, test module or test-environment file (`gate-logs/C4-testenv-collect.log:10`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check and the substantive audit runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm prior-art coverage for the three affected paths — the brief records #303, #309 and two stopped #197 attempts, and the target’s path history has one synthetic base commit, leaving merged and closed work unconfirmed (`brief.md:54`, `brief.md:66`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether to freeze the revised contract — in particular, C251 refuses a mark on a stale line even when it showed another entry, and question 66 removes the original method and queue explanation from unverified-create reviews (`docs/design/specs/review-file/v1.md:2953`, `docs/design/specs/review-file/v1.md:3340`). |

### Evidence from the reruns

- Restored the patch with `git stash pop` after the red scan. The restored target passes `git diff --check` and the reverse-apply check. The withdrawn G1 and recovery R6 prerequisites are present in the supplied base. The local docs and spelling sessions passed, with six docs-check tests and 273 relative links checked.
- The full local `nox -s gate` could not install dependencies because the sandbox could not resolve PyPI. The frozen run completed all eight sessions and recorded 4,676 passing tests. That result covers the existing suite. C248–C252 are conformance examples for later implementation (`gate-logs/C4-ci.log:147`, `gate-logs/C4-ci.log:177`, `docs/design/specs/review-file/v1.md:2950`).
- I ran the existing FX gate directly with the postings from the new cases. An expense posting produced no held leg. A destination that allowed any currency produced `destination currency unknown` and queued the row with `excludes=False`. The USD-only destination and the destination configured as a two-currency source both returned `excludes=True`. This isolates the C5 ambiguity without requiring the future reapproval workflow (`src/autobook/pipeline/fx_gate.py:96`, `src/autobook/pipeline/fx_gate.py:161`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: review-file-spec-open-rules (iteration 3)

Line numbers are on the patched target. `v1` is `docs/design/specs/review-file/v1.md`.

## Findings

- NEEDS-HUMAN [impl] — `docs/design/specs/review-file/v1.md:2950` (C248, last variant): **"Where the exchange never ran: all as in the first" is false for the candidate lines and `shown`.** `0b1c2d` and `2d4f6a` are creates of one batch (E4, `v1:2508-2514`). In the first variant the only candidate under `0b1c2d` is the entry `2d4f6a` wrote (U1, line `0b1c2d.m6e8a0c2e4b57`, `v1:2544`). If that batch's exchange never ran, no loaded file holds `2d4f6a`'s entry either, so the review shows no candidate line, and `shown.exact` for `Aktiva:Bank:Haushaltskonto` is `"entries": []`. The outcome also says that the reapproval is "over that `shown`", so a test built from this text asserts the wrong record. Fix: limit "as in the first" to the account column, the comments, `gate_results` and the exit codes, and say that the line of `2d4f6a`'s entry is gone and its list is empty.

- NEEDS-HUMAN [impl] — `docs/design/specs/review-file/v1.md:1296-1313` against `v1:211-213`: **the new offer rule leaves open whether some `unverified` creates are listed at all.** The patch makes such a row a no-create row wherever the gate now holds its booked postings back. But R1 still says that a no-create row is shown only on a multi-currency source, with a match candidate, or with evidence that defers an assertion, and 0005 §7 says the same. Failing case: C252's second variant without `2d4f6a`. `0b1c2d`, booked to `Aktiva:Bank:Tagesgeld`, has no candidate, and the account becomes a EUR and GBP source. By R1 the row is not in the review. By "`review-file` MUST show such a row as its booked postings make it" it is. C252 (`v1:2954`) cannot tell the two readings apart, because `2d4f6a`'s entry gives the row a match candidate. Fix: say which rule wins (probably that an `unverified` row is listed whatever its offer), and put a row without a candidate in C252.

- NEEDS-HUMAN [human] — `docs/design/specs/review-file/v1.md:1309-1313` and question 66 (`v1:3340`): **the offer rule departs from 0005 §7, and the question that asks for confirmation does not say so.** Under §7 "Only a **rule that decides the row** ... can put a row out of scope through its postings"; a kNN, LLM or propose-only result is queued as "possible FX leg" and keeps an offer that allows `s`. The patch gives an `unverified` create a no-create offer "whatever method once proposed them". `a` is refused either way, but `s` is not the same: on a single-currency source `no_create` makes `s` abort the whole file (R6), while 0005 §10.3 and the decide table make `s` on an `unverified` row a no-op (C13, C46). So a kNN-proposed create that was booked and is later held back by the gate turns a harmless `s` into exit 5 for every row of the file. The brief asked only for the destination and the gate results. Please confirm the choice, or have the offer follow §7. Question 66 should name the departure either way.

## Attempted and not refuted

- **Red to green.** The three markers named in the brief ("L4 is revised with it", "must be answered before D3", "does not have the exception yet") are each in the base `v1` and absent after the patch; `rec`'s "is to be revised" likewise. I searched with line breaks joined. This shows only that the text changed, not that the new rules are right. C4-verify's exit 77 is the outcome the brief expects for a docs-only patch.
- **Gate.** I did not re-run `nox -s gate`. `gate-logs/C4-ci.log` shows all sessions passing. I re-ran `docs_links.py` alone: 273 links, 0 broken.
- **L4 against recovery R6.** C195 and C196 give the outcomes the brief lists, and L4 refers to R6's table without copying it. The added rule for an identity that no longer resolves (C251) closes the hole found in iteration 1.
- **Order of the checks.** The seven steps match the brief. C249 and C250 follow from them and from R13, and step 6 now separates exit 5 from exit 3, as iteration 2 asked.
- **"As built" statements.** Questions 41, 43, 58 and 62 to 65, and R12's list of comments the command writes, agree with `src/autobook/pipeline/decide.py:311`, `:385`, `:1005-1015`, `src/autobook/pipeline/review_file.py:804`, `:1098`, `:1399`, `src/autobook/staging.py:1649` and `src/autobook/cli.py:674-735`.
- **Numbering.** C248 to C252 and questions 62 to 66 were unused in the base `v1`; questions 44 to 49 are withdrawn and not reused.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory)

**Attacker-reachable inputs this diff touches:** none in running code, since the patch changes `docs/` only. It does change the contract for four untrusted inputs of the threat model: the review file as handed back (5), ledger edits by other writers (4), paperless metadata (6) and, through a changed memo that makes `propose` propose a row again, OFX text (1). I reviewed the rules as they would be built.

**Result: no finding.** No NEEDS-HUMAN item from this lens.

This is a reading of the text. No reproducer was run, because the changed rules have no implementation yet (`docs/design/specs/review-file/v1.md`, questions 62 to 65). C4-verify is unverifiable for the same reason.

## What I checked

- **`u` hiding a row's own lost entry, which could lead to a double booking** (`docs/design/specs/review-file/v1.md:923-942`). The user, or a stale review file, controls the `u`; a ledger edit makes the own entry unlocatable.
  - The narrower L4 takes its exclusions from recovery R6 (`docs/design/specs/recovery/v1.md:702-732`). A file unchanged since step 1 cannot hold an entry the operation had yet to write, so the file rule is sound for a create. It is barred for a match, where a plugin can change what unchanged text loads as.
  - Without the evidence's `files`, the rule is not applied, so L4 refuses more and not less.
  - An identity in an older review that no longer resolves counts as possible. C251 covers it with `u` on D's, F's and Z's old lines.
  - A judgement ended by another file does not carry over: the `u` is judged as new (C195).
- **Approving one account while another is booked** (`docs/design/specs/review-file/v1.md:1288-1321`). A counterparty's changed memo can cause a new proposal.
  - The account column, the gate results, the offer, the searches and `shown` all follow the booked postings, and never the ledger's edited entry. This agrees with recovery R5 (`docs/design/specs/recovery/v1.md:582-598`).
  - Another account typed over exits 5. C248 and C252 cover both directions and the hostile case, not only the friendly one.
  - Leaving out the method and queue reason hides that the classifier now disagrees. Question 66 records that cost. The reapproval writes no entry, so it is not a finding.
- **Order of `decide`'s checks** (`docs/design/specs/review-file/v1.md:764-785`).
  - The hand-back check stays before the lock, so a FIFO or a refused file cannot hold it. The second check stays before the parse, so a file swapped in between is refused before its content is used, within the limits 0005 §12 states.
  - The version gate now follows the parse but still precedes every recording, so a stale review cannot be recorded. The ledger is read under the lock only.
  - Every failure records nothing. C249 and C250 cover the two newly decided pairs.
- **Document hint** (`docs/design/specs/review-file/v1.md:2167-2196`). A document's author or a model controls the correspondent and tags.
  - Leaving the form free drops no protection. The ban on document content, the ban on storing names or sending them to a log or model, and the R11 escaping that stops a forged row all remain. The parser reads nothing from the line.
  - The denial of service by an overlong tag or correspondent stays on record as an obligation on the D3 document. The command writes no hint today, so nothing is exposed now.
  - Marking a weak match is likewise left to that document, as the brief decides.
- **Data in the examples.** The new cases use synthetic names, accounts and amounts. I saw no IBAN, credential or real memo.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Confirm the precedence of R13 refusals over a stale tuple and the permitted placement of load failures — these choices determine which diagnostic the user receives when several checks would fail (`brief.md:64`, `docs/design/specs/review-file/v1.md:764`).
- [ ] C4 Verification (red→green) — Decide whether to accept the textual red→green before freeze — the three stale phrases cleared and docs and spelling passed locally, the frozen full gate passed, and the bundle verifier exited 77 because the docs-only patch supplies no executable contract test (`gate-logs/C4-ci.log:177`, `gate-logs/C4-verify.log:10`).
- [ ] C5 Causal adequacy — Make the no-create rule distinguish an excluded booked leg from a booked leg queued for unknown currency — treating every held leg as excluded would make R6 reject the reapproval C248 requires (`docs/design/specs/review-file/v1.md:1309`, `docs/design/specs/review-file/v1.md:1634`, `docs/design/specs/review-file/v1.md:2950`, `src/autobook/pipeline/fx_gate.py:161`).
- [ ] T5 Judgment — Confirm prior-art coverage for the three affected paths — the brief records #303, #309 and two stopped #197 attempts, and the target’s path history has one synthetic base commit, leaving merged and closed work unconfirmed (`brief.md:54`, `brief.md:66`).
- [ ] Validation — fitness-to-purpose — Decide whether to freeze the revised contract — in particular, C251 refuses a mark on a stale line even when it showed another entry, and question 66 removes the original method and queue explanation from unverified-create reviews (`docs/design/specs/review-file/v1.md:2953`, `docs/design/specs/review-file/v1.md:3340`).
- [ ] `docs/design/specs/review-file/v1.md:2950` (C248, last variant): **"Where the exchange never ran: all as in the first" is false for the candidate lines and `shown`.** `0b1c2d` and `2d4f6a` are creates of one batch (E4, `v1:2508-2514`). In the first variant the only candidate under `0b1c2d` is the entry `2d4f6a` wrote (U1, line `0b1c2d.m6e8a0c2e4b57`, `v1:2544`). If that batch's exchange never ran, no loaded file holds `2d4f6a`'s entry either, so the review shows no candidate line, and `shown.exact` for `Aktiva:Bank:Haushaltskonto` is `"entries": []`. The outcome also says that the reapproval is "over that `shown`", so a test built from this text asserts the wrong record. Fix: limit "as in the first" to the account column, the comments, `gate_results` and the exit codes, and say that the line of `2d4f6a`'s entry is gone and its list is empty.
- [ ] `docs/design/specs/review-file/v1.md:1296-1313` against `v1:211-213`: **the new offer rule leaves open whether some `unverified` creates are listed at all.** The patch makes such a row a no-create row wherever the gate now holds its booked postings back. But R1 still says that a no-create row is shown only on a multi-currency source, with a match candidate, or with evidence that defers an assertion, and 0005 §7 says the same. Failing case: C252's second variant without `2d4f6a`. `0b1c2d`, booked to `Aktiva:Bank:Tagesgeld`, has no candidate, and the account becomes a EUR and GBP source. By R1 the row is not in the review. By "`review-file` MUST show such a row as its booked postings make it" it is. C252 (`v1:2954`) cannot tell the two readings apart, because `2d4f6a`'s entry gives the row a match candidate. Fix: say which rule wins (probably that an `unverified` row is listed whatever its offer), and put a row without a candidate in C252.
- [ ] `docs/design/specs/review-file/v1.md:1309-1313` and question 66 (`v1:3340`): **the offer rule departs from 0005 §7, and the question that asks for confirmation does not say so.** Under §7 "Only a **rule that decides the row** ... can put a row out of scope through its postings"; a kNN, LLM or propose-only result is queued as "possible FX leg" and keeps an offer that allows `s`. The patch gives an `unverified` create a no-create offer "whatever method once proposed them". `a` is refused either way, but `s` is not the same: on a single-currency source `no_create` makes `s` abort the whole file (R6), while 0005 §10.3 and the decide table make `s` on an `unverified` row a no-op (C13, C46). So a kNN-proposed create that was booked and is later held back by the gate turns a harmless `s` into exit 5 for every row of the file. The brief asked only for the destination and the gate results. Please confirm the choice, or have the offer follow §7. Question 66 should name the departure either way.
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
- [ ] `docs/design/specs/review-file/v1.md:908-935`: **L4 refuses more than the confirmed criterion says; please confirm the addition.** Criterion 1 has `u` abort "only on a line that holds at least one possible entry in the sense of `rec` R6". L4 now also counts a line whose identity resolves to no entry in the loaded ledger, and says that R6's table rules nothing out for it. For example, the user deletes the hand-written Z after U4 is written and D's `autobook-id` is gone: `u` on Z's line exits 5, although R6 lists no such entry. I think the addition is sound. It closes the stale-review hole found in iteration 1, it only ever refuses, and a new review clears it. It is still a contract choice beyond the ruling, recorded only in question 52, and it freezes with #344.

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
- Iteration delta (if iterating): Auto-iterate (round 3): rebuilding for the implementation-level findings — C4 Verification (red→green) — Decide whether to accept the textual red→green before freeze — the three stale phrases cleared and docs and spelling passed locally, the frozen full gate passed, and the bundle verifier exited 77 because the docs-only patch supplies no executable contract test (`gate-logs/C4-ci.log:177`, `gate-logs/C4-verify.log:10`).; C5 Causal adequacy — Make the no-create rule distinguish an excluded booked leg from a booked leg queued for unknown currency — treating every held leg as excluded would make R6 reject the reapproval C248 requires (`docs/design/specs/review-file/v1.md:1309`, `docs/design/specs/review-file/v1.md:1634`, `docs/design/specs/review-file/v1.md:2950`, `src/autobook/pipeline/fx_gate.py:161`).; `docs/design/specs/review-file/v1.md:2950` (C248, last variant): **"Where the exchange never ran: all as in the first" is false for the candidate lines and `shown`.** `0b1c2d` and `2d4f6a` are creates of one batch (E4, `v1:2508-2514`). In the first variant the only candidate under `0b1c2d` is the entry `2d4f6a` wrote (U1, line `0b1c2d.m6e8a0c2e4b57`, `v1:2544`). If that batch's exchange never ran, no loaded file holds `2d4f6a`'s entry either, so the review shows no candidate line, and `shown.exact` for `Aktiva:Bank:Haushaltskonto` is `"entries": []`. The outcome also says that the reapproval is "over that `shown`", so a test built from this text asserts the wrong record. Fix: limit "as in the first" to the account column, the comments, `gate_results` and the exit codes, and say that the line of `2d4f6a`'s entry is gone and its list is empty.; `docs/design/specs/review-file/v1.md:1296-1313` against `v1:211-213`: **the new offer rule leaves open whether some `unverified` creates are listed at all.** The patch makes such a row a no-create row wherever the gate now holds its booked postings back. But R1 still says that a no-create row is shown only on a multi-currency source, with a match candidate, or with evidence that defers an assertion, and 0005 §7 says the same. Failing case: C252's second variant without `2d4f6a`. `0b1c2d`, booked to `Aktiva:Bank:Tagesgeld`, has no candidate, and the account becomes a EUR and GBP source. By R1 the row is not in the review. By "`review-file` MUST show such a row as its booked postings make it" it is. C252 (`v1:2954`) cannot tell the two readings apart, because `2d4f6a`'s entry gives the row a match candidate. Fix: say which rule wins (probably that an `unverified` row is listed whatever its offer), and put a row without a candidate in C252.. Deferred, not addressed here: 12 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-26

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 9 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
