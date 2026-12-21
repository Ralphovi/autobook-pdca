# Result — issue 199 / review-file-spec-decisions-over-time

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: 
- Success criterion: In the patched tree (paths relative to the target root):
  - **(T) The decide table is complete and unambiguous. This check is binding and deterministic.** `python3 -I /home/eddie/development/autobook/autobook-pdca/results/issue_199/check-decision-table.py docs/design/specs/review-file/v1.md` exits 0.
    - The script finds exactly one table with the pinned header (*Design → Table format*).
    - It expands every row and enumerates all 3 360 cells of the axis domains. It fails on any cell matched by no row or by more than one.
    - It fails on any Outcome that does not start with `record`, `no-op`, `exit 5` or `unreachable` (an `unreachable` row must give its reason).
    - It fails on any non-`unreachable` row that names no case, and on any named case that is missing from the spec's *Cases* table.
    - On the folded base it exits 1 ("found 0" tables).
  - **(P) No deferral to #199 remains.** `grep -c "#199\|i199" docs/design/specs/review-file/v1.md` prints `0`; on the folded base it prints `8`. This includes the unused `[i199]` link definition. A reviewer also confirms that no "next revision" or "later revision" deferral is left in *Scope*, R1, R4, R6, *Conformance* or *Open questions*, whatever its wording.
  - **(O) Precedence and the single home for each outcome.** R4 states the precedence order (*Design → Precedence*) once, normatively.
    - No sentence that **this patch adds or amends** in R1–R6 states an outcome for a (row state, decoded decision) pair that the table covers. Where such prose needs one, it points to the table row.
    - Child-1 sentences that this patch does not amend and that already state an outcome (for example R1 `v1.md:344-347`, R3 `:583-592` and `:614-617`, R5 `:718-719`) stay as they are, under (C). The table must **agree** with each of them, and the row covering such a pair cites the child-1 rule. Where a settled decision contradicts one, that sentence is listed under *Permitted amendments* (A6 does this for `:614-617`).
    - The file-level rules (precedence step 4) are not prose outside the table in this sense. They may change a row's step-3 outcome in exactly the two ways step 4 names: turning the whole file into exit 5, or G1's extension of a group rejection to its members (an omitted member included). No other rule may override a cell.
    - **A review finding against R4/R6 must name a table cell that is missing, has two outcomes, or is contradicted by prose outside the table (other than step 4 as above).** Anything else is not a defect of this criterion.
  - **(S) Settled cells.** Every decision under *Design → Settled decisions* (A1–A7, K1–K4, a–f, 5–8) is in the spec with the outcome stated there:
    - a decide-table row, a file-level rule or a `review-file` rule, each with a case in *Cases*;
    - a missing one, or one with a different outcome, fails this criterion.
  - **(F) Stage 1 and the file-level rules.** Stage 1's decoding (*Design → Stage 1*) is stated in R4 as a mapping from marks and record to one decoded decision. The file-level rules (*Design → File-level rules*) are a separate short numbered list or table after the decide table. Each has a case.
  - **(E) Conformance.** E4 (the `unverified` rows and the S2 group) is inline. New cases extend child-1's *Cases* table: C13, C14, C24–C34 and C44–C48 are free, and new numbers start at C116. Each new case maps to R4 or R6.
  - **(5)** No R4/R6 text restates the row format, split lines, statuses in general, the header or the stale-review refusal. Apply-side consequences get one sentence and a pointer to the writer part (#129).
  - **(6)** `nox -s gate` passes, including `nox -s docs`. Links stay links.
  - **(7)** Every fixture is visibly synthetic.
  - **(8)** 0005 is cited by section anchor only. #198's anchor check, `python3 -I /home/eddie/development/autobook/autobook-pdca/results/issue_198/check-0005-anchors.py docs/design/specs/review-file/v1.md <0005 at the folded base>`, exits 0. It reports "11 fragments, 0 unresolved" on the base, and it must still exit 0 with the fragments this patch adds.
  - **(C) Child-1 is preserved.** R1, R2, R3, R5, R6-FX/no-create, *Conventions* and the existing cases C1–C115 are unchanged, except for the amendments listed under *Design → Permitted amendments*, and only those. `build-notes.md` lists each amendment made, with its `v1.md` line on the folded base.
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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): unverifiable — patch ships no test (changed: docs/design/specs/review-file/v1.md)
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

Issue #199 specifies how a saved Autobook review file confirms, replaces, withdraws or rejects earlier decisions, including decisions on unverified rows and S2 groups.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines a falsifiable table partition and settled outcomes for the draft contract that the renderer and parser will share. `brief.md:25`, `brief.md:282` |
| C2 Reproduction (red pre-fix) | PASS | The pinned checker exited 1 on the folded base with zero tables, and the deferral scan found eight matches. `brief.md:88` |
| C3 Change | PASS | The patch confines the new decision rules and synthetic conformance examples to the draft review-file spec. The affected-path prior-art check found only the merged prerequisite. `docs/design/specs/review-file/v1.md:651`, `docs/design/specs/review-file/v1.md:1249` |
| C4 Verification (red→green) | PASS | The pinned checker moved from zero tables to 3,360 cells covered exactly once. The deferral scan fell from eight matches to zero, all 13 anchors resolved, and the frozen CI log records a full pass. `docs/design/specs/review-file/v1.md:757`, `gate-logs/C4-ci.log:126` |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Make the live uniqueness requirement explicit in G2. A pending row’s chosen-match cell can record an ambiguous claim if an identical entry was added after the review was rendered. `docs/design/specs/review-file/v1.md:772`, `docs/design/specs/review-file/v1.md:831`, `docs/design/proposals/draft/0005-beancount-ledger.md:3267` |
| T1 Structure | PASS | The precedence order places file-wide checks before the staging commit, so a group rejection cannot bypass a member’s refusal. `docs/design/specs/review-file/v1.md:662`, `docs/design/specs/review-file/v1.md:822` |
| T2 Shape | PASS | The pinned checker found one 59-row table with a complete partition and resolved case references. The frozen threat-model scan reports no relevant path change. `docs/design/specs/review-file/v1.md:757`, `gate-logs/T2-threat-model.log:10` |
| T3 Runtime | N/A | This draft specification changes documentation only. Runtime implementation is outside this cycle. `brief.md:66` |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution gate deferred its substantive audit to publish. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN [impl] | Make C145’s fresh reapproval reachable without pre-approval. The parser needs `held_match` to accept a manually entered `m`, while the renderer must leave that line unmarked after re-proposal. R4 and R5 still tie the record field to pre-marking. `docs/design/specs/review-file/v1.md:325`, `docs/design/specs/review-file/v1.md:851`, `docs/design/specs/review-file/v1.md:942`, `docs/design/specs/review-file/v1.md:1487` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm at sign-off that the draft gives #32 and #194 a shared contract for when a saved review can change a claim and when an S2 rejection changes an omitted sibling. Both affect what the user authorizes. `docs/design/specs/review-file/v1.md:757`, `docs/design/specs/review-file/v1.md:822` |

### Decision paths

- **C5.** The lookup for `pending / none / no / other / match / no / no` selects the chosen-match outcome at line 772. Render a `full` offer with one eligible candidate, copy that entry identically in the ledger, and then save `m` on its original line. The recorded line still lists one entry and the live copies satisfy the predicate and fingerprint checks. G2 needs to require the exact-one live resolution that §8.2 and §18.1 already define. Add a case that refutes recording any claim in this sequence. `docs/design/specs/review-file/v1.md:772`, `docs/design/specs/review-file/v1.md:831`, `docs/design/proposals/draft/0005-beancount-ledger.md:1468`, `docs/design/proposals/draft/0005-beancount-ledger.md:3267`
- **T5.** C145 expects a `no_chosen_match` review containing a `rebound` `held_match` and two unmarked lines. With `held_match` present, the hand-entered `m` selects the reapproval cell at line 797. With it null, R1 rejects that same input at stage 1. R4 should say when a uniquely shown held line stays in the record without a pre-mark, and R5 should state how the renderer handles that combination. `docs/design/specs/review-file/v1.md:331`, `docs/design/specs/review-file/v1.md:797`, `docs/design/specs/review-file/v1.md:851`, `docs/design/specs/review-file/v1.md:942`, `docs/design/specs/review-file/v1.md:1487`
- **C141 spot check.** The `unverified / none / no / other / keep / no / yes` cell exits 5 at step 3. The other member’s `reject` cell selects group rejection, which only runs at step 4. The table therefore preserves C141’s whole-file refusal. `docs/design/specs/review-file/v1.md:673`, `docs/design/specs/review-file/v1.md:794`, `docs/design/specs/review-file/v1.md:1483`

### Gate evidence and prior art

- The target’s HEAD contains the folded base named in the brief, and the working spec matched `patch.diff`. I used the HEAD blob for the pre-fix checks and the working spec for the post-fix checks. The target stayed untouched. Both pinned validators ran. The anchor count moved from 11 to 13, with zero unresolved in either tree. `brief.md:60`
- The local nox run passed the docs and typo sessions. The sandbox could not install packages for the other sessions. The frozen run completed all eight sessions and recorded 2,141 passing tests. The test-environment gate skipped collection because no relevant paths changed. The pytest red→green gate exited 77 because the patch supplies no runtime test. The pinned documentation checker supplies the reproduced red→green evidence for this cycle. `gate-logs/C4-ci.log:96`, `gate-logs/C4-ci.log:126`, `gate-logs/C4-testenv-collect.log:10`, `gate-logs/C4-verify.log:10`
- I checked changed filenames across all 56 closed PRs returned for Ralphovi/autobook and queried for closed unmerged work, which returned none. Only #201 touched `docs/design/specs/review-file/v1.md`. It added the file and was merged after the brief’s prior-art search. [PR #201](https://github.com/Ralphovi/autobook/pull/201)

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 199, re-plan v4, iteration 6

## Evidence: re-run, could not refute

- **(T):** I ran the pinned checker on the patched `docs/design/specs/review-file/v1.md`. It printed "59 rows, 3360 cells: 0 uncovered, 0 with more than one outcome" and exited 0. On the folded base (`git show HEAD:…`) it printed "found 0" and exited 1. So the red→green is real, and it runs on the production artifact, not on a copy.
- **(P)** `grep -c "#199\|i199"` gives 8 on the base and 0 after the patch. No "next/later revision" wording is left.
- **(8):** the anchor check reports "13 fragments, 0 unresolved", exit 0.
- **C4-ci:** green (`docs: success`). C4-verify exits 77, which is expected for a docs-only patch and is not a refutation.
- **Sign-off fixes 1–9 that I tried to break and could not:**
  - R5 now says "every line but the one it pre-marks" (`v1.md:943`).
  - C141 really does reach stage 3. Its outcome comes from row `v1.md:795`, and step 4 does not replace it (`:677-678`).
  - Row 773 sends `approved`/`search` + `match` to `chosen` (C26).
  - Step 0 is present (`:667-669`, C148).
  - The A6 scope is in place (`:607-612`, with C142 and C147).
  - Withdrawing an orphaned repair is exit 5 (`:765`, C144, OQ 25).
  - The re-propose exception for pre-marking is in place (`:861-869`, C145), and so is the comment on an `unverified` row (`:873-877`, C146).
  - The unreachable rows `:813-817` hold up. In particular I traced every path into `pending`/`rebound` (undo, resolve, withdrawal, the R3 queue) and none reaches it.

## Refutation attempts that landed

- NEEDS-HUMAN [impl] — **Plain `match_existing` rows can decode `a` as a create and abort.**
  - **Where:** `held_match` `search` is described only as "the proposed automatic trade match". See `docs/design/specs/review-file/v1.md:544`, `:852-853` ("with `search` where the row's match is a `search` match, the automatic trade match of R1") and R1's paragraph at `:356`.
  - **Why it matters:** in 0005, `match_source` `search` is every `match_existing` match, including the ordinary bank line matched to a hand-written entry (0005 §8.2, `:1356-1368`; schema `:2513`). Such a row is shown with a candidate line under `no_chosen_match` (`v1.md:183`) and is pre-marked `a`.
  - **Failing case:** an implementer of #32 follows `:544` and records `held_match` `null` for a non-trade `search` match. Stage 1 then decodes the pre-marked `a` as `create` (`:698`). G3 (`:839-845`) turns the file into exit 5. So every saved review that lists an ordinary matched row aborts.
  - **Fix:** say outright that `held_match` gets `search` for every `search` match, trade or not, and fix the appositive at `:544` and `:853`. Without that, *Open question* 12's "a `search` match is not pre-marked, since `a` confirms it" (`:1538`) has no defined meaning for non-trade rows.

- NEEDS-HUMAN [impl] — **G3 refuses more files than sign-off decision 6 asked for.**
  - **What decision 6 asked:** refuse `a` with `held_match` `null` "on a row with a **live** `search` match", so that the create never clears it.
  - **What G3 does:** G3 (`v1.md:839-845`) fires on any `create` while Match is `search`, which also covers two cases where no live match is cleared.
  - **Case (i), skipped or rejected rows (cells `:767`/`:769`):** a skip or rejection has already released the claim.
    - *Setup:* C143's twin-entry setup, but the row was saved `s` first. Every review written after that records `held_match` `null`, because the twin keeps the line shared (R2).
    - *Result:* `a` is exit 5 forever. `a`+`u` aborts at stage 1 (R5: outside R1's case), and `m` is illegal under `no_chosen_match`. Only `x` is left, so the line can never be created through Autobook.
  - **Case (ii), a typed-over create (`Edited` = `yes`, cell `:768`):** the cell itself keeps the `search` match (the withdrawal at `:743`). It also contradicts R3's "This rule refuses no file" (`:631`).
    - *Setup:* C143's first review saved `a` with the account typed over to `Aktiva:Bank:Tagesgeld`.
    - *Result:* exit 5 instead of R3's queue.
  - **Fix:** limit G3 to `pending`/`approved` rows with `Edited` = `no`, and add a case for each.

- NEEDS-HUMAN [impl] — **A `chosen` match is recorded on an ordinary row whose orphan has gone.**
  - **Where:** `Orphaned` = `no` with `Offer` = `orphan` is reachable: the user reverts the edit, so the claimed hash is back in the ledger. For `pending`/`approved` rows with Match `none`/`search` and Decision `match`, cells `docs/design/specs/review-file/v1.md:772-773` record a `chosen` match.
  - **What 0005 says:** "An `m` under a row that is not orphaned aborts the parse" except on trade, FX or multi-currency rows (0005 §8.2, `:1460-1466`).
  - **Failing case:** C45's setup (`approved`, `search` on P; the user edits P; review F has offer `orphan` and shows candidate X). The user then reverts the edit to P and saves F with `m` on X.
    - The table records X as `chosen` and releases P's claim. P is the hand-written entry of this very line, and it is now free for a later line's search.
    - No case covers this cell, and the table cites C1, which is the orphaned case.
  - **Fix:** either exit 5 ("the review's orphan no longer exists; take a new review"), or record the departure from §8.2 as an *Open question*.

- NEEDS-HUMAN [impl] — **The precedence list misses the checks of the handed-back file.** "`decide` MUST take these steps in this order" starts at the writer lock (`docs/design/specs/review-file/v1.md:667-669`). But 0005 §12 runs `decide`'s `lstat`/`fstat`/`fstatfs` refusal (exit 5) **before** the lock, and its re-check under the lock as well.
  - **Failing case:** a group-readable review file handed back while a batch journal exists. The list implies exit 4; 0005 gives exit 5.
  - **Fix:** one pointer clause in step 0, "after [§12]'s checks of the handed-back file". It restates nothing.

- **Minor, no action needed:** cells `:778`, `:779`, `:781` and `:787` list Match `none` with `Orphaned` = `yes` as reachable outcomes. Under `:718-719` ("A row that claims nothing is not [orphaned]") those cells cannot be reached. This is harmless to (T), but an implementer may read them as live.

## Where the reviewer might have rationalised

- (O) and (S) rest on the table "agreeing" with R1 and R3. I found no cell that contradicts an unamended child-1 sentence, except the R3 `:631` conflict that G3 creates through step 4 (above).
- I attempted to refute: overlaps that the `unreachable` rows could hide, the E4 and C141 reachability, the A6 scope, the repair round-trip, the G1 precedence, and the claims behind cells `:805-812`. Apart from the four `[impl]` items above, I could not.
<!-- pdca:leaf-complete -->

### Advisory — security-review

# Advisory security review — issue 199 (review-file spec, R4 / R6-`unverified`)

**Attacker-reachable inputs this diff touches:** one, threat model *Where untrusted input enters* item 5: **the review file as handed back** (its marks, plus the memo text it echoes). OFX memo text reaches this surface only through the echoed row line. The patch is documentation only (`docs/design/specs/review-file/v1.md`). It changes no code, dependency, fixture or log path. So it raises no findings for privacy, model adapter, paperless, money (no amounts change) or the import boundary.

## Findings

No security finding. What I checked, against the threat model's *How we rate severity* and the rubric's *Ledger writes*, *Idempotency*, *Double-booking* and *Abstention erosion* classes:

- **A file's meaning cannot be forged by its text.** The new state that decides how a mark is read is `held_match`. It lives in the review record and is written once by `review-file`, and "none of … `held_match` changes afterwards" (`target/docs/design/specs/review-file/v1.md:588-590`). Stage 1 decodes `a` as `create` or `confirm` from the record, never from file text or live row state (`v1.md:698-700`). The new `m` legality under `no_chosen_match` / `fx_confirmation` is also taken from the record (`v1.md:134-136`, `:326`, `:569`). Both new `#` comment lines (the C146 note and the pause note) are explicitly ignored by the parser (`v1.md:873-882`). Memo text that imitates a line of these comments, or an `m` line, gains nothing new. Escaping echoed text is still #32's and was not changed here. No finding.
- **Double-booking and replays.** Every `create` cell clears the row's match and releases its claim in the same transaction (`v1.md:766-767`). An `applied` row takes only a `no-op` retry (Same `yes`), the orphan repair or exit 5 (`v1.md` decide-table `applied` rows). An old file whose `held_match` is `null` cannot turn a `search` match into a create (G3, `v1.md:839-848`; C129, C143). An `unverified` create with `m` is exit 5 (C133). I found no cell that records a create beside a held match, or a second decision on an `applied` row. No finding.
- **Rows approved without a mark.** The new pre-mark is `m` on a match the user already chose (`chosen`/`rebound`), on `approved`/`unverified` rows only (`v1.md:857-872`). It is never applied to a `search` match, an `applied` row or a re-proposed `unverified` row: `propose` must null the approval, which closes the changed-memo replay (C145). A pre-marked `m` re-records a human decision. It does not pre-mark a model or gate output, so it does not fall under *Abstention erosion*. A matched row writes no ledger entry, so saving a pre-marked file unchanged cannot create an entry the user did not mark. The C146 comment tells the user what clearing the `m` does, so the file does not show something other than what is recorded. No finding.
- **Refusals record nothing.** Precedence step 0 puts the lock, the journal refusal (exit 4) and the version gate (exit 3) ahead of everything else. Nothing is recorded unless steps 0–4 pass for every row (`v1.md` *Precedence*; C148). That matches *What must hold* for refusals. No finding.
- **Withdrawing the applied-orphan repair** restores `applied` from `human_correction` (`v1.md:764`) without a new read-back. This puts back a state that was validated earlier and writes nothing to the ledger. It is also safer than §10.3's literal "returns to `pending`": a `pending` row could be proposed and created again beside the user's edited entry. The spec records the difference as Open question 25. This is not a "reported applied without read-back" finding (High), since no new application is claimed. Settling Open question 25 is a design call already raised to the human through that question, so I am not raising it again here.
- **G1 group rejection** of omitted S2 members leaves their entries "as the user's" (relinquished). That follows 0005 §10.3/§10.4 as written, and undo never removes a relinquished entry. No finding.
- **Synthetic data:** the examples and cases use synthetic names, accounts and hashes. There is no IBAN and no real memo or counterparty. No finding.
- **Tests:** the patch ships no test (`C4-verify` is `unverifiable`, docs-only). For a spec revision, the adversarial cases are written as spec cases: stale-file replays C129/C143, a cleared pre-mark C131/C146, a changed-memo re-proposal C145, a refusal under a journal C148, and a group rejection against an edited member C141. Executable coverage belongs with #32/#194. No finding.

I raise nothing for a human to decide on security grounds.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C5 Causal adequacy — Make the live uniqueness requirement explicit in G2. A pending row’s chosen-match cell can record an ambiguous claim if an identical entry was added after the review was rendered. `docs/design/specs/review-file/v1.md:772`, `docs/design/specs/review-file/v1.md:831`, `docs/design/proposals/draft/0005-beancount-ledger.md:3267`
- [ ] T5 Judgment — Make C145’s fresh reapproval reachable without pre-approval. The parser needs `held_match` to accept a manually entered `m`, while the renderer must leave that line unmarked after re-proposal. R4 and R5 still tie the record field to pre-marking. `docs/design/specs/review-file/v1.md:325`, `docs/design/specs/review-file/v1.md:851`, `docs/design/specs/review-file/v1.md:942`, `docs/design/specs/review-file/v1.md:1487`
- [ ] Validation — fitness-to-purpose — Confirm at sign-off that the draft gives #32 and #194 a shared contract for when a saved review can change a claim and when an S2 rejection changes an omitted sibling. Both affect what the user authorizes. `docs/design/specs/review-file/v1.md:757`, `docs/design/specs/review-file/v1.md:822`
- [ ] **Plain `match_existing` rows can decode `a` as a create and abort.**
- [ ] **G3 refuses more files than sign-off decision 6 asked for.**
- [ ] **A `chosen` match is recorded on an ordinary row whose orphan has gone.**
- [ ] **The precedence list misses the checks of the handed-back file.** "`decide` MUST take these steps in this order" starts at the writer lock (`docs/design/specs/review-file/v1.md:667-669`). But 0005 §12 runs `decide`'s `lstat`/`fstat`/`fstatfs` refusal (exit 5) **before** the lock, and its re-check under the lock as well.
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/specs/review-file/v1.md)
- [ ] **Settled decisions 5 and 7 give one table cell two outcomes, and the outcome depends on something that is not an axis.**
- [ ] **K4 contains a condition that is not an axis.**
- [ ] **K3 and (c) overlap and disagree on `applied` rows.**
- [ ] **Precedence step 4 / G1 lets prose override table cells, which criterion (O) forbids.**
- [ ] **Criteria (O) and (C) cannot both be met, because of child-1 prose that (C) freezes.**
- [ ] **K4/point 5 reverse the tracker's settled point 5 for `unverified` rows without an Open question.**
- [ ] **(c) `match` with `Same = yes` → `no-op` conflicts with §8.2's chosen-match condition.**
- [ ] **Pre-marking with `m` contradicts *Scope*'s "Not defined here" table, which no amendment touches.**
- [ ] size backstop — this slice is behaving oversized: 2 round(s) already spent (threshold 2). Recommend answering `iterate-plan` at sign-off and authoring the split in the re-plan (`pdca split`), rather than `iterate-do`: a slice that is too big yields implementation-shaped findings every round, and splitting authors briefs, which is Plan's beat.
- [ ] C1 Spec — Confirm the affected-path prior-art search before treating #199 as the only remaining work. The brief records rejected #126 rounds and predecessor #198, but the path history returns only the synthetic base and there is no remote or frozen merged/closed PR search to corroborate it (`brief.md:61`, `brief.md:63`).
- [ ] C3 Change — Confirm that #199 may extend the immutable review baseline and change when R5 keeps an unrelated judgement, since these affect both #32 and #194 and the brief otherwise preserves child-1’s contracts (`brief.md:21`, `docs/design/specs/review-file/v1.md:539`, `docs/design/specs/review-file/v1.md:866`).
- [ ] **Settled point 5 adds a withdrawal for `unverified` rows that the tracker and v3 rule out, and gives it no outcome.** The brief says to pre-mark `m` on rows that are "`approved` or `unverified`" and that "Changing it to `-` with the row at `?` is an explicit withdrawal" (brief:80-82). #33 says: "An implicit withdrawal (a row the file omits) applies only to `approved` rows" (sources/issue-33.md:32-33). v3's R6 table gives `?` on an `unverified` row as "No decision is recorded" (v1-draft-iteration-v3.md:565). v3's R4 also defines this same pattern ("the row line is `?` and no candidate line is marked `m`") as an *implicit* withdrawal (v3:455-460). So the brief renames an existing term and extends it to a status where #33 forbids it. It also never says what withdrawing a chosen or rebound match does to an `unverified` row (its claim, its revision, `resolve`). The brief's own rule is that "the source wins" (brief:10), so this has to be resolved one way or the other before Do. The planner should either limit the withdrawal to `approved` rows or add an R6 outcome and a conformance case for the `unverified` version. A related gap: point 5 never says what `review-file` writes on the **row line** of a pre-marked row. v3 R4 has `a` on a chosen or rebound applied row abort (v3:450-451), so `?` versus `a` matters there.
- [ ] **Criterion (P) depends on wording in a bundle that has not been built yet.** dependency-state.json gives #198 as `"state": "PLANNED"`. The target `main` has no `docs/design/specs/` at all (Glob over `$PDCA_TARGET/docs/design/specs/**` finds nothing). The "red on the folded base" half of (P) (brief:22, :27) therefore assumes child-1's builder will use the exact phrase "specified in the next revision". If child-1 words its placeholders differently, (P) is green before this patch even starts, and the brief's only deterministic red→green check becomes vacuous. The fix is to pin the placeholder string in #198's brief, or to restate (P) as "R4 and R6-`unverified` contain no placeholder, whatever its wording".
- [ ] **Point 6's first case may contradict 0005 §8.2 and §18.1 as written.** The case is "an orphan rebound with `m`, plus another row of the same account with `m` on its candidate, in one file → exit 0, both recorded" (brief:95). 0005 says "An `m` under a row that is not orphaned aborts the parse — except" trade-screen, §7 FX and multi-currency rows (0005-beancount-ledger.md:1339-1346). It also says that while the account is paused, "no other row of that account can be matched there" (0005:3237-3238). The case never says which of those exceptions the second row falls under. Without that, a conformant parser could correctly exit 5. The case should name the row kind, for example a multi-currency-source line or a trade-screen-queued row. Separately, point 6 requires a `#` comment naming the pause (brief:92), but no conformance case covers it, although the brief says each settled point "needs its conformance case" (brief:76). Criterion (4) as worded will not catch a missing case for it.
- [ ] **The verify citation does not resolve in the target repo.** The Falsifiability and Test-file lines cite `engine/scripts/run-verify.sh:149`, `:156` and `:159` (brief:20, :48). No `run-verify*` exists anywhere under `$PDCA_TARGET` (Ralphovi/autobook). It is presumably in the PDCA harness repo. The brief should name that repo and its commit, or drop the line pins. As written, a reviewer cannot check them against the stated `Repo + branch target`.
- [ ] **The basis for points 5–8 is not in the bundle.** The brief says points 5–8 were settled when "the human rejected v3 to Plan on 2026-12-10" (brief:59), and it closes #199 and refs #126 (brief:61). However, `sources/` contains only #32, #33, 0005, AGENTS.md and the v3 draft. There is no #199 or #126 thread, and no `notes.json` in the inputs. That leaves the binding "Settled points" without a tracker record to check them against. Point 7 does check out against 0005 §8.2 (:1326-1337) and §18.1 (:3235-3236), and point 5's quotes check out against 0005:1338-1339 and :1344-1345. Points 6's "provisional rebind keeps the pause" and 8's F1/F2 vector cannot be traced to a human comment. The human should confirm at sign-off that these are the decisions they made.
- [ ] **The pre-marking is narrower than the §8.2 quote it relies on.** The brief limits pre-marking `m` to `approved`/`unverified` rows (brief:80). The quoted 0005 text says "The candidate line stays in the review file regenerated from it" without naming a status (0005:1338-1339), and §8.2 has the `m` on an already-applied rebound row act as a no-op (0005:1356-1359). If an applied chosen or rebound row is re-reviewed without its `m`, v3 R4 treats it as "change nothing" (v3:449), which is safe. The brief should either say that applied rows are deliberately excluded, or record this as the source-vs-brief open question its own rule calls for (brief:10).
- [ ] C3 Change — Confirm the affected path was checked against merged history and closed or rejected work so prior decisions carry forward. The path history in the supplied target contains only synthetic base `0d14f3f`, and the brief names rejected #126 revisions without a file-path query result (`brief.md:61`, `docs/design/specs/review-file/v1.md:7`).
- [ ] C1 Spec — Confirm merged and rejected work by affected path before sign-off. The exact-path PR search found only draft #201, and the remote path history could not be retrieved. `docs/design/specs/review-file/v1.md:648`
- [ ] C3 Change — Settle the scope of A6. It requires queuing an edited destination for every status except `unverified`, while settled decision (c) requires exit 5 for an orphaned approval. The patch also excludes applied and rebound rows. `docs/design/specs/review-file/v1.md:622`, `docs/design/specs/review-file/v1.md:766`
- [ ] `docs/design/specs/review-file/v1.md:751`: a cell differs from settled decision (c).
- [ ] `docs/design/specs/review-file/v1.md:622-631`: the R3 amendment goes beyond A6, against criterion (C).
- [ ] **Medium (by analogy to the pre-marking-erosion entry; the scale has no exact entry for this)** — `docs/design/specs/review-file/v1.md:833-840` (*Pre-marking*), together with the decide-table row at `:782` and case C130 at `:1427`. **Input:** the review file the user saves, plus a memo change that re-proposes the row. A converter or the counterparty controls the memo. **What goes wrong:** the spec makes `review-file` pre-mark `m` on the match line of every `unverified` row whose match is `chosen` or `rebound`. If that file is saved unchanged, stage 2 records "a reapproval" (`:782`), and C130 confirms this ("E4 saved as written … records the reapproval of `5e6f70`"). After that, `resolve` can validate the entry and mark the row `applied`. Proposal 0005 §18.1 (`docs/design/proposals/draft/0005-beancount-ledger.md:3093-3096`) says that an `unverified` row whose memo changed has its old approval *invalidated*, and that it "needs a **fresh**, staging-only reapproval", because the new memo may point to a different entry. 0005 §12 (`:2637`) and AGENTS.md *Review interface rules* allow a pre-mark only on "rows that passed the gates". An `unverified` row by definition did not pass the read-back. With this pre-mark, the "fresh" reapproval happens by default: a user who saves the file to decide other rows reapproves this match without ever acting on it. The row line also shows `?`, which normally means "not approved". **Concrete case (synthetic):** E4's `5e6f70` (`ZETA MARKT`, rebound to `5e6f70.m8d2f4b6a0c13`) becomes `unverified`. The next statement export changes its memo to `ZETA MARKT IMBISS 2026-09-04`, so the row is re-proposed and its approval invalidated. The next review pre-marks `m` on `.m8d2f4b6a0c13` again (`held_match` `rebound`). The user saves it unchanged after marking an unrelated row `a`. A reapproval is recorded, and `resolve` validates the original match, even though the memo now names the other candidate `.m1e3a5c7b9d24`. Brief point 5 asked for this pre-mark, and the spec cites §8.2's "the candidate line stays in the review file regenerated from it" (Open question 12, `:1477-1483`). So this is a scope decision, not a builder slip. A human should decide whether a pre-filled `m` on an `unverified` row (or at least on one re-proposed after a memo change) counts as the "fresh" reapproval 0005 requires. If it does not, the fix is to pre-mark only `approved` rows, or to skip the pre-mark when the row's revision changed after its last approval. A test for this would be a C130 variant in which the row was re-proposed before the review was written. Today the spec has no case for that.

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass (stub oracles).
- Unproven / needs manual run: anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: iterated-to-Plan
- Iteration delta (if iterating): Six builds (three at opus/max) and one re-plan did not converge: open items 18→18→18→27→32→32, patch 45→70 KB. The v4 re-plan's shape works — the two-stage model, the decide-table format, check-decision-table.py (59 rows, 3360 cells, exact partition) and the precedence order are sound; keep them as the base, do not rebuild them. What fails each round is cell *semantics* vs 0005: every pass surfaces a fresh handful of wrong outcomes. The slice is too big — split it in Plan (`autobook-pdca split 199`), e.g.: (a) pending/approved rows + claims: G2 must require exact-one live resolution at decide time (§8.2/§18.1); a `chosen` match when the orphan has gone (reverted edit) must exit 5 or be an Open question. (b) creates on proposed matches: `held_match: search` applies to EVERY match_existing/search match, not only trade matches (v1.md appositive at :150/:544/:853) — else ordinary matched rows abort; limit G3 to pending/approved with Edited=no (skipped/rejected and typed-over creates must not be exit 5; R3 "refuses no file"). (c) unverified rows, pre-marking and reapproval: make C145's fresh reapproval reachable (held_match vs unmarked line after re-propose), E4. Also: precedence step 0 must come after 0005 §12's handed-back-file checks (lstat/fstat/fstatfs → exit 5), not start at the writer lock.
- By / date: Eduard Ralph / 2026-12-10

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 8 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
