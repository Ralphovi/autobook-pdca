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

Review the draft review-file v1 contract before #344 freezes it, covering lost-entry judgements, booked destinations, document hints, `decide` check order, and build status.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm prior-art coverage for all three changed paths before freezing the contract. The brief records #303, #309 and two stopped #197 attempts around L4, and the supplied history contains one synthetic base commit (`brief.md:54`). |
| C2 Reproduction (red pre-fix) | PASS | Stashing the patch reproduced all three prescribed stale statements in the base, including the claim that the G3 exception was missing even though the base implements it (`src/autobook/pipeline/decide.py:311`). |
| C3 Change | PASS | The patch stays within the three authorized draft documents and updates the recovery and architecture references that future implementations will read (`docs/design/specs/recovery/v1.md:2068`, `docs/design/architecture/05-building-block-view.md:2017`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Accept or reject source inspection as verification of the new contract. All three red markers cleared and local docs and spelling passed. The frozen full gate passed, while the bundle verifier exited 77 because the patch supplies documentation only (`gate-logs/C4-ci.log:177`, `gate-logs/C4-verify.log:10`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Fix R4’s loading and reapproval rules before freeze. A ledger read must follow the writer lock, and the recorded rendered destination must govern even if recovery finds the exchange never ran (`docs/design/specs/review-file/v1.md:775`, `docs/design/specs/review-file/v1.md:1275`, `docs/design/specs/recovery/v1.md:678`, `AGENTS.md:198`). |
| T1 Structure | PASS | L4 delegates candidate exclusion to recovery R6, keeping a single governing table for create-only file exclusion and unavailable `files` evidence (`docs/design/specs/review-file/v1.md:925`, `docs/design/specs/recovery/v1.md:702`). |
| T2 Shape | PASS | D3 can choose the hint format while the privacy, size and ignored-comment requirements give it clear bounds. The changed paths leave the threat-model scan clear (`docs/design/specs/review-file/v1.md:2130`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | This slice changes the draft contract. The writer lock, journal refusal, version gate and `u` handling are tracked implementation work (`docs/design/specs/review-file/v1.md:3439`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution gate runs the substantive audit at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Make C248 distinguish the booked posting gate results from the new proposal’s results. Its current outcome would let a review display the right account with results computed for the wrong postings (`docs/design/specs/review-file/v1.md:2912`, `docs/design/specs/recovery/v1.md:579`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm that the freeze should adopt recovery’s lost-entry and reapproval rules, leave the hint format to D3, and give the parse its own exit code before version comparison. Confirm the freedom to place exit-2 loading failures within the existing lock prerequisite (`docs/design/specs/review-file/v1.md:758`, `docs/design/specs/review-file/v1.md:915`, `docs/design/specs/review-file/v1.md:1275`, `docs/design/specs/review-file/v1.md:2135`). |

### Contract findings

- Specify that the ledger loads after the writer lock. R4 puts loading anywhere between the hand-back check and the consuming step, which would allow a ledger snapshot to predate a concurrent writer’s update. Proposal 0005 §10.6 already requires taking the lock before the first ledger read. Also qualify R4’s statement that a parse error plus a stale tuple gives exit 5. R13 can return exit 3 during parsing for a re-proposed row, so the first failure must keep the parse’s own exit code (`docs/design/specs/review-file/v1.md:767`, `docs/design/specs/review-file/v1.md:2197`, `docs/design/proposals/draft/0005-beancount-ledger.md:2532`).
- Define the booked destination as the postings in the recovery evidence. Recovery R6 explicitly includes an `unverified` create whose exchange never ran. R4 currently assumes that its entry was written, obscuring which destination and gate inputs the reviewer should see in that case (`docs/design/specs/review-file/v1.md:1275`, `docs/design/specs/recovery/v1.md:360`, `docs/design/specs/recovery/v1.md:678`).
- C195 distinguishes changed and unchanged files for a create, including the replay after U7 clears the judgement. C196 keeps all three refusals in both file variants for a match. C249 and C250 exercise the two new precedence outcomes. C248 covers the three destination outcomes but needs an explicit gate comparison to catch a renderer that mixes the booked destination with the new proposal’s results (`docs/design/specs/review-file/v1.md:2870`, `docs/design/specs/review-file/v1.md:2912`).

### Verification and prior art

- The base contains withdrawn G1 and recovery R6, and the supplied patch reverse-applies cleanly after the stash/pop. I found all three defect markers stashed and none restored. Local `nox -s docs typos` passed, including six docs-check tests and 271 relative links. The local full `nox -s gate` could not install dependencies for the formatter, linter, type, test or licence sessions. The frozen run completed all eight sessions and reported 4,676 tests passed with 15 deselected. The separate collection wrapper exited successfully on its changed-path check because no dependency, test module or test environment file changed (`gate-logs/C4-ci.log:147`, `gate-logs/C4-ci.log:177`, `gate-logs/C4-testenv-collect.log:10`).
- I queried local merged history with all three changed file paths. It returned only the synthetic base and there are no remotes in the supplied copy. The brief’s L4 history is recorded, but the bundle provides no independently checkable history of merged or closed/rejected work for the recovery and architecture paths (`brief.md:54`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: review-file-spec-open-rules

All paths are in `$PDCA_TARGET`; `v1` is `docs/design/specs/review-file/v1.md`.

## Refuted

- NEEDS-HUMAN [impl] — `docs/design/specs/review-file/v1.md:929-930`: **L4 now accepts `u` on the row's own entry when the review is older than the edit that lost it.** L4 says a line holds a possible entry "where the loaded ledger holds one with an identity in the line's `entries`". The line of the lost entry holds only the old identity, which by definition no longer resolves. So it holds no possible entry, and neither bullet of L4 (`:913`, `:915`) reaches it.
  - **Case 1, a match:** U3 is written, the user edits F's narration, and U3 is saved with `u` on F's own line, `9a0b1c.m3c5e7a9b1d24`. Before this patch it exits 5 ("on every line"). Now it is accepted: F is in `shown.settlement` and the offer is `full` (C193 says only L4 stops this file).
  - **Case 2, a create:** U4 is written, the user removes D's `autobook-id`, and U4 is saved with `u` on D's line. The outcome is the same.
  - **Why it matters:** the file records the row's own entry as unrelated to the row. If the user then undoes the edit, identity and fingerprint match again and the judgement covers the own entry. R5 makes `-` on that line end no coverage (`:1528-1538`), so the user cannot clear it while the row is `unverified`. It also contradicts L4's own reason ("does not guess", `:917`) and question 52 (`:3284`).
  - **Why the cases miss it:** C196 (`:2871`) saves the old U3 with `u` on Z's line only, and C195 (`:2870`) tests D's line only in a review written after the removal.
  - **Suggested fix:** also refuse `u` on a line whose recorded `entries` hold the own entry's identity, whether or not the ledger still holds it. R5 already uses that test for `-` (`:1528-1536`). Add the two stale-review files to C195 and C196. Criterion 1 of the brief says `u` aborts "only" on a line with a possible entry, so sign-off should know that this clause goes slightly past its wording.

- NEEDS-HUMAN [impl] — `docs/design/specs/review-file/v1.md:873-874`: **the decide table does not list the new case C248.** The *Cases* column holds "the cases that show it". C248 (`:2912`) shows two rows: `unverified` with an edit gives exit 5 (`:873`, which lists C174, C175, C243), and `unverified` `create` with Same `yes` is a reapproval (`:874`, which lists C13, C45, C46, C179). Add C248 to both.

## Note, no action asked

- `docs/design/specs/review-file/v1.md:3374` and `:3427-3428` still leave gaps open "for a follow-up before #299", although the brief treats #299 as built. The text is older than this patch, and the brief keeps question 57 and this paragraph for #342.

## Attempted, could not refute

- **Evidence:** the three strings the brief names ("L4 is revised with it", "must be answered before D3", "does not have the exception yet") are in the base and gone after the patch. I re-ran `docs/tools/lint_docs.py` and `docs_links.py`: both pass. I did not re-run `nox -s gate`; its log (`gate-logs/C4-ci.log`) shows success. That gate checks form and links, not whether the rules agree, so it says nothing about the first finding. C4-verify is unverifiable (exit 77), as the brief expects for a docs-only patch.
- **C195 and C196 as written:** the outcomes agree with the table in recovery R6 (`docs/design/specs/recovery/v1.md:702-732`), the file rule for a create only included.
- **Stored destination:** R4 (`v1:1275-1285`), R11 (`v1:2030-2036`) and recovery R5 agree, and C248 has its three parts.
- **Order of the checks:** the seven steps (`v1:758-775`) agree with R13, C236, C249 and C250. The *Left open* item is gone.
- **Document hint:** no form is left as a rule, the length hazard is on record (`v1:2142-2146`), questions 44 to 49 are withdrawn, and nothing in `docs/`, `src/` or `tests/` still points to them.
- **Notes on the code:** questions 41, 43, 58 and 62 to 65 agree with `src/autobook/pipeline/decide.py`, `src/autobook/pipeline/review_file.py` and `src/autobook/cli.py` where I checked them, and chapter 5 names the same questions.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory): issue_341, review-file-spec-open-rules

**Untrusted inputs touched:** the review file as handed back (threat model, *Where untrusted input enters*, item 5), entries the user edits in the ledger between review and `decide`, and paperless metadata echoed in the document hint. The patch changes specification text only. No code path changes today, and `decide` still refuses every `u` (`src/autobook/pipeline/decide.py:1013`). The findings are about rules that #127, #38 and D3 will build, and that #344 then freezes. I checked them by reading; there is nothing to run.

`v1` is `docs/design/specs/review-file/v1.md`, `0005` is `docs/design/proposals/draft/0005-beancount-ledger.md`.

## Findings

- NEEDS-HUMAN [human] — **Medium (nearest level; the scale has no exact entry).** `docs/design/specs/review-file/v1.md:929`: the new L4 accepts `u` on the row's **own** entry when an older review is saved after that entry was edited.
  - **Input and who controls it:** the review file and the ledger, both the user's. No attacker is needed.
  - **What goes wrong:** the patch adds "A line holds a possible entry where the loaded ledger holds one with an identity in the line's `entries`". Once the own entry is edited, its old identity resolves to nothing. The line that showed it then holds no possible entry, so `u` on it no longer aborts. L4's first bullet does not catch it either, since that needs the entry to be located. The base refused this ("on every line"), so it is a regression.
  - **Concrete input (match):** E4, U3 is written; the user edits F's narration; U3 is saved with `u` on `9a0b1c.m3c5e7a9b1d24`, F's own line. Base: exit 5. Patch: accepted, with F's identity and fingerprint recorded as unrelated.
  - **Concrete input (create):** U4 is written; the user removes D's `autobook-id`; U4 is saved with `u` on `7d9f1b.e9d1f3b5e7a68`. Same result.
  - **Consequence:** if the user restores the old text or ID, the entry is located again and the judgement covers it. The closing-balance check then no longer counts the row's own entry as a candidate (0005:2050-2056). It subtracts the line as unbooked although the entry is in the ledger. The assertion can then fail a sound batch, or pass over an offsetting error, where it should be deferred. R5 also makes a `-` on that line end no coverage while the row is `unverified` (`v1:1530`), so the user cannot clear the judgement in that state. The hard hold itself stays, so I see no double booking.
  - **Not covered by a case:** C196 tests `u` in U3 on Z's line only, and C195 tests D's line only in a review written after the removal.
  - **Possible fix:** also abort on a line whose recorded `entries` hold the own entry's identity, whether or not it can still be located. R5 already uses that test for `-` (`v1:1530-1536`). Add the two inputs above as cases. A line that shows an entry the ledger no longer holds could be refused in the same way.
  - **Why human:** the brief says `u` aborts *only* on a line with a possible entry, so the fix needs that wording relaxed.

- NEEDS-HUMAN [human] — **Low (specification conflict; the outcome depends on how #38 reads it).** `docs/design/specs/review-file/v1.md:775`: the fixed order lets `decide` load the ledger and the store before it takes the writer lock.
  - **Input and who controls it:** the ledger and staging, changed by a second Autobook run at the wrong moment. No attacker is needed.
  - **What goes wrong:** the text puts loading "after step 1 and before the step that needs it, and v1 fixes no more about its place". The lock is step 2, and the first step that needs the ledger is later, so loading between steps 1 and 2 conforms. The threat model's *What must hold* (*One writer lock*) and 0005 §10.6 (0005:2532-2536) require the lock **before** the ledger is read. Stage 2's rules say "under the writer lock, in the loaded ledger", which does not say when it was loaded.
  - **Concrete input:** `decide` passes step 1 and loads the ledger and claims. Another run then takes the lock, writes an entry or a claim and releases it. `decide` takes the lock and judges G2 and L4 against the old load, so it can record a match on an entry that is now claimed or changed. `apply` checks again before it writes, which is why this is Low.
  - **Possible fix:** one sentence saying that the configuration may load before step 2 (it may be needed to find the lock), but the ledger and the store are read only once the lock is held.
  - **Why human:** the brief asked for this wording.

## Checked, no finding

- **File rule for creates** (`v1:925-930`, recovery R6). An entry read from a file unchanged since step 1 cannot be the entry the operation had yet to write. So accepting `u` on Z in an unchanged `hand.bean` (C195) is sound. The rule stays off for matches (C196) and wherever the evidence's `files` is not held.
- **Identical copies on one line.** Copies share an identity, and one possible copy is enough to refuse the line. An own entry that lost its ID cannot pass behind an unchanged twin.
- **Stored destination** (`v1:1275`, C248). `a` approves the booked postings that the review shows, and another account typed over exits 5. A new proposal cannot be shown while the booked account is validated. This agrees with recovery R5.
- **Order of the checks, exit codes** (`v1:762-777`, C249, C250). Every refusal records nothing. The journal refusal comes before the parse, as 0005 §10.4 asks. The version gate still comes before any decision is recorded, so a stale review is never accepted; only its exit code can differ.
- **Document hint** (`v1:2121-2160`). Still required: no document content, names looked up at writing and not stored, correspondent and tags as echoed text (R11), and nothing in logs, error messages or model requests. The parser reads nothing from the line. The hazard of an overlong line that blocks the whole review stays on record, and the D3 document has to bound it. C329 still checks for leaks.
- **Build-status notes** (questions 58 and 62 to 65). They state the missing lock, journal refusal, version gate and `u` support as not built. I found none that claims a protection the code lacks.
- **Privacy.** The new example data is synthetic.
<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Confirm prior-art coverage for all three changed paths before freezing the contract. The brief records #303, #309 and two stopped #197 attempts around L4, and the supplied history contains one synthetic base commit (`brief.md:54`).
- [ ] C4 Verification (red→green) — Accept or reject source inspection as verification of the new contract. All three red markers cleared and local docs and spelling passed. The frozen full gate passed, while the bundle verifier exited 77 because the patch supplies documentation only (`gate-logs/C4-ci.log:177`, `gate-logs/C4-verify.log:10`).
- [ ] C5 Causal adequacy — Fix R4’s loading and reapproval rules before freeze. A ledger read must follow the writer lock, and the recorded rendered destination must govern even if recovery finds the exchange never ran (`docs/design/specs/review-file/v1.md:775`, `docs/design/specs/review-file/v1.md:1275`, `docs/design/specs/recovery/v1.md:678`, `AGENTS.md:198`).
- [ ] T5 Judgment — Make C248 distinguish the booked posting gate results from the new proposal’s results. Its current outcome would let a review display the right account with results computed for the wrong postings (`docs/design/specs/review-file/v1.md:2912`, `docs/design/specs/recovery/v1.md:579`).
- [ ] Validation — fitness-to-purpose — Confirm that the freeze should adopt recovery’s lost-entry and reapproval rules, leave the hint format to D3, and give the parse its own exit code before version comparison. Confirm the freedom to place exit-2 loading failures within the existing lock prerequisite (`docs/design/specs/review-file/v1.md:758`, `docs/design/specs/review-file/v1.md:915`, `docs/design/specs/review-file/v1.md:1275`, `docs/design/specs/review-file/v1.md:2135`).
- [ ] `docs/design/specs/review-file/v1.md:929-930`: **L4 now accepts `u` on the row's own entry when the review is older than the edit that lost it.** L4 says a line holds a possible entry "where the loaded ledger holds one with an identity in the line's `entries`". The line of the lost entry holds only the old identity, which by definition no longer resolves. So it holds no possible entry, and neither bullet of L4 (`:913`, `:915`) reaches it.
- [ ] `docs/design/specs/review-file/v1.md:873-874`: **the decide table does not list the new case C248.** The *Cases* column holds "the cases that show it". C248 (`:2912`) shows two rows: `unverified` with an edit gives exit 5 (`:873`, which lists C174, C175, C243), and `unverified` `create` with Same `yes` is a reapproval (`:874`, which lists C13, C45, C46, C179). Add C248 to both.
- [ ] **Medium (nearest level; the scale has no exact entry).** `docs/design/specs/review-file/v1.md:929`: the new L4 accepts `u` on the row's **own** entry when an older review is saved after that entry was edited.
- [ ] **Low (specification conflict; the outcome depends on how #38 reads it).** `docs/design/specs/review-file/v1.md:775`: the fixed order lets `decide` load the ledger and the store before it takes the writer lock.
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
- Iteration delta (if iterating): Auto-iterate (round 1): rebuilding for the implementation-level findings — C4 Verification (red→green) — Accept or reject source inspection as verification of the new contract. All three red markers cleared and local docs and spelling passed. The frozen full gate passed, while the bundle verifier exited 77 because the patch supplies documentation only (`gate-logs/C4-ci.log:177`, `gate-logs/C4-verify.log:10`).; C5 Causal adequacy — Fix R4’s loading and reapproval rules before freeze. A ledger read must follow the writer lock, and the recorded rendered destination must govern even if recovery finds the exchange never ran (`docs/design/specs/review-file/v1.md:775`, `docs/design/specs/review-file/v1.md:1275`, `docs/design/specs/recovery/v1.md:678`, `AGENTS.md:198`).; T5 Judgment — Make C248 distinguish the booked posting gate results from the new proposal’s results. Its current outcome would let a review display the right account with results computed for the wrong postings (`docs/design/specs/review-file/v1.md:2912`, `docs/design/specs/recovery/v1.md:579`).; `docs/design/specs/review-file/v1.md:929-930`: **L4 now accepts `u` on the row's own entry when the review is older than the edit that lost it.** L4 says a line holds a possible entry "where the loaded ledger holds one with an identity in the line's `entries`". The line of the lost entry holds only the old identity, which by definition no longer resolves. So it holds no possible entry, and neither bullet of L4 (`:913`, `:915`) reaches it.; `docs/design/specs/review-file/v1.md:873-874`: **the decide table does not list the new case C248.** The *Cases* column holds "the cases that show it". C248 (`:2912`) shows two rows: `unverified` with an edit gives exit 5 (`:873`, which lists C174, C175, C243), and `unverified` `create` with Same `yes` is a reapproval (`:874`, which lists C13, C45, C46, C179). Add C248 to both.. Deferred, not addressed here: 12 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-26

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 9 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
