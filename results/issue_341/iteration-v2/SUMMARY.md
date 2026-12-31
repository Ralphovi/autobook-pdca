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

Review the Autobook v1 review-file draft before #344 freezes it, covering recovery, reapproval, document hints, `decide` check order, and implementation-status notes.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief gives distinct acceptance outcomes for creates and matches, names both check-order collisions, and keeps the contract in draft for sign-off (`brief.md:10`, `docs/design/specs/review-file/v1.md:4`). |
| C2 Reproduction (red pre-fix) | PASS | Stashing the patch reproduced all three obsolete statements on the base, including the pending L4 revision, mandatory D3 answers, and supposedly missing G3 exception. The base also had the required withdrawn G1 and recovery R6 anchors (`brief.md:42`). |
| C3 Change | NEEDS-HUMAN | Confirm prior art by affected path before freezing the contract. Plan records #303, #309 and two stopped #197 attempts, and the path-filtered log of the disposable checkout exposes only its synthetic base commit, so the merged and closed work could not be independently checked (`brief.md:54`, `brief.md:66`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Decide whether the text comparison is sufficient for sign-off. All three red markers cleared and local docs and spelling passed. The full local run stopped at the pinned Ruff install, the frozen full gate passed, and the bundle verifier exited 77 because the patch supplies documentation only (`gate-logs/C4-ci.log:177`, `gate-logs/C4-verify.log:10`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Qualify the promised exit when parsing fails alongside a stale tuple. An invalid or missing header already ends step 5 with exit 3, while the statement under step 6 currently promises exit 5 for a parse error generally (`docs/design/specs/review-file/v1.md:770`, `docs/design/specs/review-file/v1.md:2209`). |
| T1 Structure | PASS | The edits fit the draft review contract, the recovery cross-reference, and the living architecture chapter. The documentation checks confirmed all 273 relative links resolve (`docs/design/specs/recovery/v1.md:2068`, `docs/design/architecture/05-building-block-view.md:2017`, `gate-logs/C4-ci.log:173`). |
| T2 Shape | PASS | D3 can choose the hint format while the privacy limits and whole-review line-length safeguard still constrain it. The path scan found no security-relevant file changes (`docs/design/specs/review-file/v1.md:2154`, `docs/design/specs/review-file/v1.md:2162`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | Only design documents changed. The collection gate found no dependency, test module, or test-environment change to exercise (`gate-logs/C4-testenv-collect.log:10`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check and the substantive contribution audit runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | PASS | The cases discriminate unchanged files for creates and matches, a fresh judgement after withdrawal, and booked versus proposed FX results in both directions. The precedence fixtures each isolate one collision (`docs/design/specs/review-file/v1.md:2882`, `docs/design/specs/review-file/v1.md:2883`, `docs/design/specs/review-file/v1.md:2924`, `docs/design/specs/review-file/v1.md:2925`, `docs/design/specs/review-file/v1.md:2926`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Ratify the proposed v1 contract before #344, especially the conservative refusal for vanished identities in older reviews, tuple comparison after parsing, and the latitude left for load failures to surface (`docs/design/specs/review-file/v1.md:930`, `docs/design/specs/review-file/v1.md:763`, `docs/design/specs/review-file/v1.md:775`, `brief.md:64`). |

## Evidence

- The stash run found the three brief markers at base lines 1085, 3163 and 3246. The same search found zero after the stash was popped. The restored tree passed `git diff --check` and the reverse-apply check against `patch.diff`.
- Local `nox -s typos docs` passed, including six docs-check unit tests. The frozen full run also reports 4,676 existing tests passed and 15 deselected (`gate-logs/C4-ci.log:147`).
- Recovery R6 rules unchanged files out for a create only. The C195 sequence applies that distinction to Z after U7 ends its judgement. C196 leaves all three refusals in force for a match, and C251 exercises older reviews whose candidate identities no longer resolve (`docs/design/specs/recovery/v1.md:702`, `docs/design/specs/review-file/v1.md:2882`, `docs/design/specs/review-file/v1.md:2883`, `docs/design/specs/review-file/v1.md:2927`).
- The booked-posting rule agrees with recovery R5 and takes the batch's rendered evidence even if the exchange never ran. The writer-lock requirement also covers the ledger read (`docs/design/specs/recovery/v1.md:584`, `docs/design/specs/review-file/v1.md:1281`, `docs/design/specs/review-file/v1.md:775`).
- The source confirms the G3 exception, rendered candidate and FX information, and ledger-backed review generation. It also confirms the pending-only queue, the version-gate marker before parsing, and refusal of `u` today (`src/autobook/pipeline/decide.py:311`, `src/autobook/pipeline/review_file.py:837`, `src/autobook/pipeline/review_file.py:1348`, `src/autobook/cli.py:641`, `src/autobook/staging.py:1658`, `src/autobook/pipeline/decide.py:1005`, `src/autobook/pipeline/decide.py:1011`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 341, review-file-spec-open-rules (iteration 2)

**Refuted in part.** The red→green search holds, and I could not break the L4 outcomes or the order of the checks. The new *stored destination* rule is incomplete: it fixes the account and the gate results, but leaves other parts of the row to the new proposal. In one case that contradicts what the rule itself promises.

## Findings

- NEEDS-HUMAN [impl] — `docs/design/specs/review-file/v1.md:1281-1297`: **an `unverified` create whose new proposal is `out_of_scope` cannot be reapproved, although R4 now says that `a` on it as shown is the reapproval.** Failing case: E4's `0b1c2d`, booked to `Ausgaben:Lebensmittel`. A later statement changes the memo, and an `auto` rule now proposes an account that the FX-leg gate excludes, such as one opened for USD only. The row's disposition becomes `out_of_scope`, so it is a no-create row (`:92-101`). The *Offer* definition gives such a row a no-create offer first (`:117`), and R6 then makes the parser abort on `a` "whatever the account column says" (`:1602-1613`). No text exempts an `unverified` row. `docs/design/specs/recovery/v1.md:594-598` expects this row to pass by reapproval, since the booked destination governs. Fix: say that the offer and the no-create status of an `unverified` create follow the booked postings, and add the case. C248 (`:2924`) covers only new proposals that the gate queues or passes.

- NEEDS-HUMAN [impl] — `docs/design/specs/review-file/v1.md:1289-1293`: **nothing says which postings the destination searches use, so the approval can be bound to searches in an account the review does not show.** C248's first variant (`:2924`) proposes the row again to `Aktiva:Bank:Tagesgeld`, one of the user's own accounts. R2 searches a transfer's destination account and R3 records the result in `shown`, but neither says "booked" for this row. An implementation that searches the proposed postings, as `_transfer_row` does today (`src/autobook/pipeline/review_file.py:1152-1169`), shows candidates from Tagesgeld under a row that reads `Ausgaben:Lebensmittel`. In the reverse variant it misses the search in Tagesgeld, where the row is booked. The reapproval stores that `shown` as evidence (`docs/design/specs/recovery/v1.md:537-570`). C248 passes either way, because it says nothing of the candidate lines or `shown`. Fix: state that the searches run on the booked postings, and have C248 check `shown`.

- NEEDS-HUMAN [impl] — `docs/design/specs/review-file/v1.md:2924`: **C248 says the new proposal's result "destination currency unknown" is not shown, but R12 still requires it in the `queued:` comment.** The gate's verdict for an unknown currency is a queue reason with exactly that text (`src/autobook/pipeline/fx_gate.py:174`), and R12 writes `queued: <reason>` above the row wherever it applies (`:2103`). The new rule redirects only the `FX gate:` comment and `reviews.gate_results`. The method comment (`:2097`) has the same fault: `rule <ID>` or `knn: Aktiva:Bank:Tagesgeld .81` would stand above a row that shows `Ausgaben:Lebensmittel`, naming what proposed a different account. Fix: say in R4 or R12 what the method and queue-reason comments hold for an `unverified` create, and put it in C248's outcome.

- NEEDS-HUMAN [human] — `docs/design/specs/review-file/v1.md:908-935`: **L4 refuses more than the confirmed criterion says; please confirm the addition.** Criterion 1 has `u` abort "only on a line that holds at least one possible entry in the sense of `rec` R6". L4 now also counts a line whose identity resolves to no entry in the loaded ledger, and says that R6's table rules nothing out for it. For example, the user deletes the hand-written Z after U4 is written and D's `autobook-id` is gone: `u` on Z's line exits 5, although R6 lists no such entry. I think the addition is sound. It closes the stale-review hole found in iteration 1, it only ever refuses, and a new review clears it. It is still a contract choice beyond the ruling, recorded only in question 52, and it freezes with #344.

## Attempted and not refuted

- **Red→green evidence.** The three marker phrases of the brief each occur once in the base `v1` and not at all in the patched one. I compared them across line breaks. `gate-logs/C4-ci.log` ends with every session passing. I did not re-run `nox`. `gate-logs/C4-verify.log` exits 77 because the patch has no test, as the brief expects. So nothing executable backs this change, and the green gate says nothing about whether the rules are right.
- **C195, C196 and C251 against `rec` R6.** The outcomes match the brief's list: the file rule applies to the create and not to the match, and the "U6 again" outcomes follow from it.
- **Order of the checks.** The seven steps agree with 0005 §10.3 and §10.6 (lock before the parse and before the ledger is read, exit 4), and with R13. C249 and C250 follow from them.
- **"As built" notes 62 to 65.** They agree with `src/autobook/pipeline/decide.py:1005-1018` and `src/autobook/cli.py:671-738`: every `u` refused, no writer lock, no journal refusal, and the gate marker before the parse.
- **Document hint.** Questions 44 to 49 are withdrawn, and no other document under `docs/` still refers to them. The hazard of question 48 is kept in R12.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory)

**Attacker-reachable inputs this diff touches:** none in running code (three design documents only). The rules it changes govern four untrusted inputs of the threat model: the review file as handed back (item 5), edits by the ledger's other writers (item 4), paperless correspondents and tags (item 6), and, through the changed-memo re-proposal, OFX memo text (item 1). I reviewed the text as the design later code will follow.

**No findings.** Nothing here needs a human decision on security grounds.

What I checked (all by reading; no test exists or could run for these rules yet):

- **`u` on a row's own entry, L4** (`docs/design/specs/review-file/v1.md:917-935`). Input: a review file older or newer than a user's ledger edit. L4 is narrower than before, so I looked for a way to record the row's own write as "unrelated".
  - The file rule applies to creates only, and not where the evidence's `files` is missing. This matches recovery R6 (`docs/design/specs/recovery/v1.md`, *What rules an entry out*).
  - An older review whose line names an identity that no longer resolves is refused (C251, `:2927`). This closes the hole the previous round reported.
  - A `u` replayed from an older review (C195, "U6 again", `:2882`) is accepted only where the unchanged file rules the entry out. It creates nothing and, by R5 and recovery R6, releases no hold and keeps the entry as duplicate evidence.
  - One residual case is not raised: another row's `autobook-id` put on the lost entry. Recovery already records it as its open question 7, and this patch only refers to that table.
- **Approving one account while another is booked** (`:1281`, C248 at `:2924`). Input: a later statement with a changed memo, which makes `propose` name another account. The row and its gate results come from the evidence's booked postings, not from the new proposal or the edited ledger entry. Another account typed over it exits 5. A reapproval writes nothing to the ledger.
- **Order of `decide`'s checks** (`:758-775`). The lock comes before the ledger read and the parse, as the threat model requires. The journal refusal, second file check, parse and version gate all come before anything is recorded, so a stale review is still never recorded. A file with both a parse error and a stale tuple changes only its exit code (5, not 3). C249 and C250 cover the two new pairs. That today's code has no lock, journal refusal or version gate is recorded as questions 64 and 65 (`:3461`, `:3464`), and matches `src/autobook/cli.py` and `src/autobook/pipeline/decide.py`.
- **Document hint** (`:2148-2166`). Input: correspondent and tags, set by a document's author or a model. Freeing the form keeps the protections: no document content, names not stored, correspondent and tags escaped as echoed text (R11), and nothing on the line read by the parser. A forged row in a tag therefore stays inside a comment. The denial-of-service hazard, one long tag list blocking the whole review, stays on record with a duty on D3's document to bound the length. How a weak match is marked is on the list that document has to settle.
- **Examples and cases.** The new ones use synthetic names, accounts and amounts. I saw no real memo, IBAN, document or credential.

**Test coverage.** The patch ships no test, as the brief expects. The hostile paths above are written as conformance cases (C195, C196, C248 to C251), which the issues that build the behaviour (#38, #46, #127) can turn into tests.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C3 Change — Confirm prior art by affected path before freezing the contract. Plan records #303, #309 and two stopped #197 attempts, and the path-filtered log of the disposable checkout exposes only its synthetic base commit, so the merged and closed work could not be independently checked (`brief.md:54`, `brief.md:66`).
- [ ] C4 Verification (red→green) — Decide whether the text comparison is sufficient for sign-off. All three red markers cleared and local docs and spelling passed. The full local run stopped at the pinned Ruff install, the frozen full gate passed, and the bundle verifier exited 77 because the patch supplies documentation only (`gate-logs/C4-ci.log:177`, `gate-logs/C4-verify.log:10`).
- [ ] C5 Causal adequacy — Qualify the promised exit when parsing fails alongside a stale tuple. An invalid or missing header already ends step 5 with exit 3, while the statement under step 6 currently promises exit 5 for a parse error generally (`docs/design/specs/review-file/v1.md:770`, `docs/design/specs/review-file/v1.md:2209`).
- [ ] Validation — fitness-to-purpose — Ratify the proposed v1 contract before #344, especially the conservative refusal for vanished identities in older reviews, tuple comparison after parsing, and the latitude left for load failures to surface (`docs/design/specs/review-file/v1.md:930`, `docs/design/specs/review-file/v1.md:763`, `docs/design/specs/review-file/v1.md:775`, `brief.md:64`).
- [ ] `docs/design/specs/review-file/v1.md:1281-1297`: **an `unverified` create whose new proposal is `out_of_scope` cannot be reapproved, although R4 now says that `a` on it as shown is the reapproval.** Failing case: E4's `0b1c2d`, booked to `Ausgaben:Lebensmittel`. A later statement changes the memo, and an `auto` rule now proposes an account that the FX-leg gate excludes, such as one opened for USD only. The row's disposition becomes `out_of_scope`, so it is a no-create row (`:92-101`). The *Offer* definition gives such a row a no-create offer first (`:117`), and R6 then makes the parser abort on `a` "whatever the account column says" (`:1602-1613`). No text exempts an `unverified` row. `docs/design/specs/recovery/v1.md:594-598` expects this row to pass by reapproval, since the booked destination governs. Fix: say that the offer and the no-create status of an `unverified` create follow the booked postings, and add the case. C248 (`:2924`) covers only new proposals that the gate queues or passes.
- [ ] `docs/design/specs/review-file/v1.md:1289-1293`: **nothing says which postings the destination searches use, so the approval can be bound to searches in an account the review does not show.** C248's first variant (`:2924`) proposes the row again to `Aktiva:Bank:Tagesgeld`, one of the user's own accounts. R2 searches a transfer's destination account and R3 records the result in `shown`, but neither says "booked" for this row. An implementation that searches the proposed postings, as `_transfer_row` does today (`src/autobook/pipeline/review_file.py:1152-1169`), shows candidates from Tagesgeld under a row that reads `Ausgaben:Lebensmittel`. In the reverse variant it misses the search in Tagesgeld, where the row is booked. The reapproval stores that `shown` as evidence (`docs/design/specs/recovery/v1.md:537-570`). C248 passes either way, because it says nothing of the candidate lines or `shown`. Fix: state that the searches run on the booked postings, and have C248 check `shown`.
- [ ] `docs/design/specs/review-file/v1.md:2924`: **C248 says the new proposal's result "destination currency unknown" is not shown, but R12 still requires it in the `queued:` comment.** The gate's verdict for an unknown currency is a queue reason with exactly that text (`src/autobook/pipeline/fx_gate.py:174`), and R12 writes `queued: <reason>` above the row wherever it applies (`:2103`). The new rule redirects only the `FX gate:` comment and `reviews.gate_results`. The method comment (`:2097`) has the same fault: `rule <ID>` or `knn: Aktiva:Bank:Tagesgeld .81` would stand above a row that shows `Ausgaben:Lebensmittel`, naming what proposed a different account. Fix: say in R4 or R12 what the method and queue-reason comments hold for an `unverified` create, and put it in C248's outcome.
- [ ] `docs/design/specs/review-file/v1.md:908-935`: **L4 refuses more than the confirmed criterion says; please confirm the addition.** Criterion 1 has `u` abort "only on a line that holds at least one possible entry in the sense of `rec` R6". L4 now also counts a line whose identity resolves to no entry in the loaded ledger, and says that R6's table rules nothing out for it. For example, the user deletes the hand-written Z after U4 is written and D's `autobook-id` is gone: `u` on Z's line exits 5, although R6 lists no such entry. I think the addition is sound. It closes the stale-review hole found in iteration 1, it only ever refuses, and a new review clears it. It is still a contract choice beyond the ruling, recorded only in question 52, and it freezes with #344.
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
- Iteration delta (if iterating): Auto-iterate (round 2): rebuilding for the implementation-level findings — C4 Verification (red→green) — Decide whether the text comparison is sufficient for sign-off. All three red markers cleared and local docs and spelling passed. The full local run stopped at the pinned Ruff install, the frozen full gate passed, and the bundle verifier exited 77 because the patch supplies documentation only (`gate-logs/C4-ci.log:177`, `gate-logs/C4-verify.log:10`).; C5 Causal adequacy — Qualify the promised exit when parsing fails alongside a stale tuple. An invalid or missing header already ends step 5 with exit 3, while the statement under step 6 currently promises exit 5 for a parse error generally (`docs/design/specs/review-file/v1.md:770`, `docs/design/specs/review-file/v1.md:2209`).; `docs/design/specs/review-file/v1.md:1281-1297`: **an `unverified` create whose new proposal is `out_of_scope` cannot be reapproved, although R4 now says that `a` on it as shown is the reapproval.** Failing case: E4's `0b1c2d`, booked to `Ausgaben:Lebensmittel`. A later statement changes the memo, and an `auto` rule now proposes an account that the FX-leg gate excludes, such as one opened for USD only. The row's disposition becomes `out_of_scope`, so it is a no-create row (`:92-101`). The *Offer* definition gives such a row a no-create offer first (`:117`), and R6 then makes the parser abort on `a` "whatever the account column says" (`:1602-1613`). No text exempts an `unverified` row. `docs/design/specs/recovery/v1.md:594-598` expects this row to pass by reapproval, since the booked destination governs. Fix: say that the offer and the no-create status of an `unverified` create follow the booked postings, and add the case. C248 (`:2924`) covers only new proposals that the gate queues or passes.; `docs/design/specs/review-file/v1.md:1289-1293`: **nothing says which postings the destination searches use, so the approval can be bound to searches in an account the review does not show.** C248's first variant (`:2924`) proposes the row again to `Aktiva:Bank:Tagesgeld`, one of the user's own accounts. R2 searches a transfer's destination account and R3 records the result in `shown`, but neither says "booked" for this row. An implementation that searches the proposed postings, as `_transfer_row` does today (`src/autobook/pipeline/review_file.py:1152-1169`), shows candidates from Tagesgeld under a row that reads `Ausgaben:Lebensmittel`. In the reverse variant it misses the search in Tagesgeld, where the row is booked. The reapproval stores that `shown` as evidence (`docs/design/specs/recovery/v1.md:537-570`). C248 passes either way, because it says nothing of the candidate lines or `shown`. Fix: state that the searches run on the booked postings, and have C248 check `shown`.; `docs/design/specs/review-file/v1.md:2924`: **C248 says the new proposal's result "destination currency unknown" is not shown, but R12 still requires it in the `queued:` comment.** The gate's verdict for an unknown currency is a queue reason with exactly that text (`src/autobook/pipeline/fx_gate.py:174`), and R12 writes `queued: <reason>` above the row wherever it applies (`:2103`). The new rule redirects only the `FX gate:` comment and `reviews.gate_results`. The method comment (`:2097`) has the same fault: `rule <ID>` or `knn: Aktiva:Bank:Tagesgeld .81` would stand above a row that shows `Ausgaben:Lebensmittel`, naming what proposed a different account. Fix: say in R4 or R12 what the method and queue-reason comments hold for an `unverified` create, and put it in C248's outcome.. Deferred, not addressed here: 11 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-26

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 9 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
