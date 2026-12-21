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

Issue #199 specifies how a saved review file replaces or withdraws earlier decisions, including orphan repairs and `unverified` S2 groups.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm merged and rejected work by affected path before sign-off. The exact-path PR search found only draft #201, and the remote path history could not be retrieved. `docs/design/specs/review-file/v1.md:648` |
| C2 Reproduction (red pre-fix) | PASS | The pinned checker exited 1 on the target's folded base with zero decide tables, and the base still had eight #199 references. `docs/design/specs/review-file/v1.md:744` |
| C3 Change | NEEDS-HUMAN | Settle the scope of A6. It requires queuing an edited destination for every status except `unverified`, while settled decision (c) requires exit 5 for an orphaned approval. The patch also excludes applied and rebound rows. `docs/design/specs/review-file/v1.md:622`, `docs/design/specs/review-file/v1.md:766` |
| C4 Verification (red→green) | PASS | The pinned checker moved from exit 1 to 0 with all 3,360 cells covered once, and #199 references went from eight to zero. Docs, typos and anchors passed on the patched target. `docs/design/specs/review-file/v1.md:744` |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Make the applied-row refusal authoritative for `a` plus the proposed match's `u`. R1 still mandates a create and claim release for marks that the applied-row cell refuses. `docs/design/specs/review-file/v1.md:360`, `docs/design/specs/review-file/v1.md:794` |
| T1 Structure | FAIL | The precedence rule says later steps never change earlier outcomes, but G1 replaces the omitted S2 sibling's table no-op with a rejection. A reader needs one precedence rule to derive the sibling's revision and claim release. `docs/design/specs/review-file/v1.md:659`, `docs/design/specs/review-file/v1.md:776`, `docs/design/specs/review-file/v1.md:807` |
| T2 Shape | PASS | The change is confined to the draft spec and adds synthetic conformance data. The frozen threat-model check found no security-relevant path touched. `docs/design/specs/review-file/v1.md:4`, `docs/design/specs/review-file/v1.md:1209`, `gate-logs/T2-threat-model.log:10` |
| T3 Runtime | N/A | This round delivers a design specification for the future renderer and parser. The conformance cases describe staging and ledger outcomes for that implementation. `docs/design/specs/review-file/v1.md:1019` |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The gate deferred the audit to its required publish rerun. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN [impl] | Cover destination edits that leave searches unchanged. An expense-to-expense edit with `s` on an `unverified` create reaches no-op today, where settled decision (e) requires exit 5. `docs/design/specs/review-file/v1.md:718`, `docs/design/specs/review-file/v1.md:778`, `docs/design/specs/review-file/v1.md:1429` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm the draft choices for applied re-review, withdrawal of an applied-orphan repair, clearing a pre-marked `m` on an `unverified` row, and replay after a fingerprint change. They determine which earlier decisions the renderer and parser preserve. `docs/design/specs/review-file/v1.md:1566`, `docs/design/specs/review-file/v1.md:766` |

## Cell traces

- **C5.** `applied / search / no / other / create / no / no` uniquely resolves to exit 5. Stage 1 decodes an automatic-match file saved with `a` and the proposed line's `u` as `create`. That file can be prepared from the same current review after its original confirmation was applied. R1's unconditional instruction would clear the applied claim, defeating the applied-row protection. `docs/design/specs/review-file/v1.md:356`, `docs/design/specs/review-file/v1.md:688`, `docs/design/specs/review-file/v1.md:794`
- **T1.** `unverified / none / no / other / omitted / no / no` uniquely resolves to no-op before G1. C135 then requires the omitted units sibling to be rejected and assigned a new revision. G1 is the intended exception. The opening precedence sentence needs to allow that exception so C135 and the normative rules agree. `docs/design/specs/review-file/v1.md:659`, `docs/design/specs/review-file/v1.md:776`, `docs/design/specs/review-file/v1.md:807`, `docs/design/specs/review-file/v1.md:1432`
- **T5.** In E4, change `0b1c2d` from `Ausgaben:Lebensmittel` to another valid expense account and mark it `s`. The edit changes no search, so the published axis sends it to `unverified / none / no / other / skip / no / no`, which is a no-op. With `Edited = yes`, the same decision reaches the expected exit 5. C132 exercises an edit that adds a search and leaves this distinction untested. `docs/design/specs/review-file/v1.md:718`, `docs/design/specs/review-file/v1.md:778`, `docs/design/specs/review-file/v1.md:781`, `docs/design/specs/review-file/v1.md:1233`, `docs/design/specs/review-file/v1.md:1429`

## Verification evidence

- The target's tracked diff matched `patch.diff` byte for byte. I used the disposable target's base commit and patched file as the two checker inputs. The patched table had 57 rows, zero uncovered cells and zero overlapping cells. All 97 existing Child-1 case rows were preserved verbatim. Anchor checks resolved all 11 base and all 13 patched fragments. The local docs run passed six checks and found zero broken relative links. The docs session generated an ignored Python bytecode cache in the disposable target.
- The frozen full CI log records successful formatting, lint, types, test, licence, typo and docs sessions, with 2,141 tests passed, one GnuCash import skip and 15 deselections. The generic pytest red→green wrapper exited 77 because the patch ships no test. The test-environment collection wrapper found no changed dependency, test module or test-environment file. These logs cover their reported checks. The independent documentation red→green came from the pinned table checker. `gate-logs/C4-ci.log:94`, `gate-logs/C4-ci.log:126`, `gate-logs/C4-verify.log:10`, `gate-logs/C4-testenv-collect.log:10`
- The prior-art search used the full affected path across PR states and returned draft #201 alone, with zero results in the closed search. Its diff adds the file, and fetching that file on `main` returned 404. The local path log contains only the synthetic folded-base commit, and the remote commit-history endpoint was inaccessible. Those checks leave merged path history open for confirmation. [Draft PR #201](https://github.com/Ralphovi/autobook/pull/201)

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 199, review-file R4/R6 decide table

The evidence holds up. I re-ran it on the target (`$PDCA_TARGET`, base `2fc4ad5`, with the patch applied):

- **(T)** `check-decision-table.py` exits 1 on the base `v1.md`, with "found 0" tables. On the patched file it exits 0: "57 rows, 3360 cells: 0 uncovered, 0 with more than one outcome".
- **(P)** `grep -c "#199\|i199"` gives 8 on the base and 0 on the patched file. No "next revision" or "later revision" wording is left.
- **(8)** The anchor check exits 0, with "13 fragments, 0 unresolved".
- **C4-ci** `nox -s gate` passed, and the `docs` session ran rather than being skipped (`gate-logs/C4-ci.log:125,134`).
- **C4-verify** reports 77 UNVERIFIABLE. The brief expects this for a docs-only patch, so it is not a refutation.

Note that (T) proves only that the table is a partition. It cannot catch a cell whose outcome is wrong, or prose outside the table that contradicts the table. The findings below are of those two kinds.

- NEEDS-HUMAN [human] — `docs/design/specs/review-file/v1.md:751`: a cell differs from settled decision (c).
  - Settled decision (c) covers "an `approved` row with a `chosen` or `rebound` match whose claim is orphaned at `decide`", and gives `keep` / `omitted` → `no-op`, because "No withdrawal drops an orphaned claim". In staging, `repaired` is a `match_source = rebound` row (brief, *Domains*).
  - The table gives `approved` / `repaired` / Orphaned **any** / `keep`, `omitted` → "record the end of the repair". Row `:750` gives the opposite outcome for plain `rebound` with Orphaned `yes`.
  - Failing case: after C123, the user edits the entry of `4b7a10.m71d2e05c9a4b`, as C126 does. The next review, decided with `4b7a10` saved `?` or omitted, restores the pre-repair `applied` state. The claim on the edited rebound entry is then simply dropped.
  - That claim is orphaned, and `0005:1421` says such a claim "is **not** dropped". After the old orphan is resolved, the edited entry is free for another row of the account. That is the two-payments-one-entry hazard §8.2 exists to prevent.
  - The brief's point 7 states the withdrawal without any orphan qualifier, so two settled decisions conflict on this cell. A human must say which one wins: an exception for orphaned `repaired` rows (no-op or exit 5), or a recorded exception to (c).
- NEEDS-HUMAN [impl] — `docs/design/specs/review-file/v1.md:659-661` against `:666-667` and `:811-812`: the precedence paragraph contradicts itself.
  - Line 660 says "A later step never changes the outcome of an earlier one". But step 4 (G1) "replaces their own outcome in the table", and step 4 can also turn recorded step-3 outcomes into exit 5.
  - C135 is a direct counterexample: `f8a0b2` is omitted, so its step-3 outcome is `no-op` (`:776`), and step 4 changes it to `rejected`.
  - This also leaves one cell with two outcomes. Take E4 with `x` on `c2d4e6`, and `?` (or `s`) on its group member `f8a0b2`, with `f8a0b2`'s account typed over.
  - Step 3 gives `f8a0b2` exit 5 (`:780` / `:781`, settled decision e). `:673` says nothing is recorded unless every row passes steps 1–4. But G1 (`:811-812`) says the group rejection replaces the member's outcome, which would give exit 0 with `rejected`.
  - Under (O), this is prose outside the table contradicting a cell. Fix: rephrase `:660` so that only step 4's two named overrides may change a step-3 outcome, and say whether G1 replaces a member's step-3 exit 5. No case covers the second point yet.
- NEEDS-HUMAN [human] — `docs/design/specs/review-file/v1.md:622-631`: the R3 amendment goes beyond A6, against criterion (C).
  - A6 allows only limiting R3's *A destination typed over* to rows that are not `unverified`. It adds: "For every other status the table agrees with this rule and cites it."
  - The patch also excludes `applied` rows, rows holding a rebind and rows whose claim is orphaned. It does this because the table does not agree with R3 there. For example, `pending` / `search` / Orphaned `yes` / `other` / `create` / Edited `yes` is exit 5 at `:766`, where the unamended R3 says "This rule refuses no file".
  - The table's outcome follows (c) and K3. So the brief contradicts itself: A6 asks the table to agree with R3 for these rows, while (c) and K3 give them a different outcome. The builder resolved this silently by widening a permitted amendment.
  - A human should either accept the wider A6 and have `build-notes` record it as such, or decide otherwise. A minor knock-on: `:755` still applies "R3's *A destination typed over*" to `skipped` / `rejected` rows with Match `rebound`, which the amended R3 (`:623`) now hands to R4.
- Things I tried to refute and could not:
  - (a): `applied` `search` with a `held_match` `null` file gives exit 5 (`:794`).
  - (b): replay after a rebind gives `:761` / `:783`.
  - K3: `reject` on an `applied` row orphaned under offer `other` gives exit 5 (`:795`).
  - K4: an `unverified` create with `m` gives exit 5 (`:784`).
  - (e): the `unverified` rows with Edited `yes` (`:779-781`).
  - The `unreachable` rows `:800-802`, which stage 1's `a` / `s` abort makes sound.
  - The `unverified` + `repaired` → unreachable row (`:798`). By the definition at `:701-707`, a repaired row turned `unverified` by a failed `resolve` (`0005:2226-2228`) is classified as `rebound`, so it is covered.
  - Whether any new case is missing from *Cases*: C13, C14, C24–C34, C44–C48 and C116–C139 are all present.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Advisory security review — issue 199 (review-file spec: R4 decide table, R6 `unverified`)

**Attacker-reachable inputs this diff touches:** the patch changes only design text (`docs/design/specs/review-file/v1.md`), so no code runs differently. The *designed* behaviour it specifies does touch two inputs from the threat model's *Where untrusted input enters*: **item 5, the review file as handed back** (marks the user edits, next to echoed memo text), and indirectly **item 1, OFX memo text**, because a memo change re-proposes a row (0005 §18.1). Because the writer and parser are designed only, I judged each finding against the design (*Known gaps*, "Little is built yet").

## Findings

- NEEDS-HUMAN [human] — **Medium (by analogy to the pre-marking-erosion entry; the scale has no exact entry for this)** — `docs/design/specs/review-file/v1.md:833-840` (*Pre-marking*), together with the decide-table row at `:782` and case C130 at `:1427`. **Input:** the review file the user saves, plus a memo change that re-proposes the row. A converter or the counterparty controls the memo. **What goes wrong:** the spec makes `review-file` pre-mark `m` on the match line of every `unverified` row whose match is `chosen` or `rebound`. If that file is saved unchanged, stage 2 records "a reapproval" (`:782`), and C130 confirms this ("E4 saved as written … records the reapproval of `5e6f70`"). After that, `resolve` can validate the entry and mark the row `applied`. Proposal 0005 §18.1 (`docs/design/proposals/draft/0005-beancount-ledger.md:3093-3096`) says that an `unverified` row whose memo changed has its old approval *invalidated*, and that it "needs a **fresh**, staging-only reapproval", because the new memo may point to a different entry. 0005 §12 (`:2637`) and AGENTS.md *Review interface rules* allow a pre-mark only on "rows that passed the gates". An `unverified` row by definition did not pass the read-back. With this pre-mark, the "fresh" reapproval happens by default: a user who saves the file to decide other rows reapproves this match without ever acting on it. The row line also shows `?`, which normally means "not approved". **Concrete case (synthetic):** E4's `5e6f70` (`ZETA MARKT`, rebound to `5e6f70.m8d2f4b6a0c13`) becomes `unverified`. The next statement export changes its memo to `ZETA MARKT IMBISS 2026-09-04`, so the row is re-proposed and its approval invalidated. The next review pre-marks `m` on `.m8d2f4b6a0c13` again (`held_match` `rebound`). The user saves it unchanged after marking an unrelated row `a`. A reapproval is recorded, and `resolve` validates the original match, even though the memo now names the other candidate `.m1e3a5c7b9d24`. Brief point 5 asked for this pre-mark, and the spec cites §8.2's "the candidate line stays in the review file regenerated from it" (Open question 12, `:1477-1483`). So this is a scope decision, not a builder slip. A human should decide whether a pre-filled `m` on an `unverified` row (or at least on one re-proposed after a memo change) counts as the "fresh" reapproval 0005 requires. If it does not, the fix is to pre-mark only `approved` rows, or to skip the pre-mark when the row's revision changed after its last approval. A test for this would be a C130 variant in which the row was re-proposed before the review was written. Today the spec has no case for that.

## Checked, no finding

- **Echoed memo text cannot change what a mark means.** Stage 1 takes `held_match`, `fx_offered` and the offer from the review record, never from the file (`v1.md:570`, `:544`, and the *Fields* status row at `:241`). `held_match` is written once and never changes (`:587-589` in R3). Whether `a` is a create or a confirm is fixed by the record, not by live state (`:693-694`). So a memo with a newline that looks like a row cannot turn a create into a confirm, and cannot make `m` legal on a non-pre-marked line. A confirm binds to the `held_match` line's entry, never to the live `matched_entry` (decide table, `confirm` row). This closes the old open item "proposed automatic trade match is not in the review record", which could read a create where a match was meant.
- **No path from the review file to the ledger without approval.** Every outcome added by the table is staging-only. A rebind or repair says "Nothing is written to the ledger". The rejection of an `applied` orphan leaves the ledger unchanged (C124). G1's group rejection leaves entries as the user's. An `applied` row takes no other decision except through undo or the orphan repair (`exit 5` rows). Applied rows are not pre-marked (Open question 24).
- **Claims and double-booking.** G2 re-checks the match predicate, any claim by another row for the source account and currency, and the review fingerprint under the writer lock for every `confirm` or `match`, with the file's own releases counted (`v1.md` G2). Two `m` on one entry in one account and currency still abort at stage 1. A pre-mark is written only where one line stands for the match's entry alone (R2). An entry edited since then changes identity and fingerprint (0005 `:3148-3155`), so it is not pre-marked and fails G2. An orphaned claim takes only `x`, or `m` on another candidate under `orphan` (exit-5 rows), so withdrawing a rebind never silently drops the pause.
- **Atomicity of failure.** Nothing is recorded unless every row passes precedence steps 1-4, and the whole file is then one staging transaction (`v1.md:673-674`). No per-row partial recording was added.
- **Privacy and fixtures.** The added examples (E4, C116-C139) use only synthetic names (`MUSTERMARKT`, `Zeta Markt`, `MUSTER ETF`) and no IBANs, tokens or real memos. The patch adds no dependency and touches nothing that goes to a model or paperless.
- **Gates.** `C4-ci` passes. `T2-threat-model` reports "no security-relevant path touched", which fits a design-text change for a component the threat model lists as designed only. `C4-verify` is "unverifiable" because the patch ships no test. That is expected for a specification patch, and I don't count it as a security finding.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Confirm merged and rejected work by affected path before sign-off. The exact-path PR search found only draft #201, and the remote path history could not be retrieved. `docs/design/specs/review-file/v1.md:648`
- [ ] C3 Change — Settle the scope of A6. It requires queuing an edited destination for every status except `unverified`, while settled decision (c) requires exit 5 for an orphaned approval. The patch also excludes applied and rebound rows. `docs/design/specs/review-file/v1.md:622`, `docs/design/specs/review-file/v1.md:766`
- [ ] C5 Causal adequacy — Make the applied-row refusal authoritative for `a` plus the proposed match's `u`. R1 still mandates a create and claim release for marks that the applied-row cell refuses. `docs/design/specs/review-file/v1.md:360`, `docs/design/specs/review-file/v1.md:794`
- [ ] T5 Judgment — Cover destination edits that leave searches unchanged. An expense-to-expense edit with `s` on an `unverified` create reaches no-op today, where settled decision (e) requires exit 5. `docs/design/specs/review-file/v1.md:718`, `docs/design/specs/review-file/v1.md:778`, `docs/design/specs/review-file/v1.md:1429`
- [ ] Validation — fitness-to-purpose — Confirm the draft choices for applied re-review, withdrawal of an applied-orphan repair, clearing a pre-marked `m` on an `unverified` row, and replay after a fingerprint change. They determine which earlier decisions the renderer and parser preserve. `docs/design/specs/review-file/v1.md:1566`, `docs/design/specs/review-file/v1.md:766`
- [ ] `docs/design/specs/review-file/v1.md:751`: a cell differs from settled decision (c).
- [ ] `docs/design/specs/review-file/v1.md:659-661` against `:666-667` and `:811-812`: the precedence paragraph contradicts itself.
- [ ] `docs/design/specs/review-file/v1.md:622-631`: the R3 amendment goes beyond A6, against criterion (C).
- [ ] **Medium (by analogy to the pre-marking-erosion entry; the scale has no exact entry for this)** — `docs/design/specs/review-file/v1.md:833-840` (*Pre-marking*), together with the decide-table row at `:782` and case C130 at `:1427`. **Input:** the review file the user saves, plus a memo change that re-proposes the row. A converter or the counterparty controls the memo. **What goes wrong:** the spec makes `review-file` pre-mark `m` on the match line of every `unverified` row whose match is `chosen` or `rebound`. If that file is saved unchanged, stage 2 records "a reapproval" (`:782`), and C130 confirms this ("E4 saved as written … records the reapproval of `5e6f70`"). After that, `resolve` can validate the entry and mark the row `applied`. Proposal 0005 §18.1 (`docs/design/proposals/draft/0005-beancount-ledger.md:3093-3096`) says that an `unverified` row whose memo changed has its old approval *invalidated*, and that it "needs a **fresh**, staging-only reapproval", because the new memo may point to a different entry. 0005 §12 (`:2637`) and AGENTS.md *Review interface rules* allow a pre-mark only on "rows that passed the gates". An `unverified` row by definition did not pass the read-back. With this pre-mark, the "fresh" reapproval happens by default: a user who saves the file to decide other rows reapproves this match without ever acting on it. The row line also shows `?`, which normally means "not approved". **Concrete case (synthetic):** E4's `5e6f70` (`ZETA MARKT`, rebound to `5e6f70.m8d2f4b6a0c13`) becomes `unverified`. The next statement export changes its memo to `ZETA MARKT IMBISS 2026-09-04`, so the row is re-proposed and its approval invalidated. The next review pre-marks `m` on `.m8d2f4b6a0c13` again (`held_match` `rebound`). The user saves it unchanged after marking an unrelated row `a`. A reapproval is recorded, and `resolve` validates the original match, even though the memo now names the other candidate `.m1e3a5c7b9d24`. Brief point 5 asked for this pre-mark, and the spec cites §8.2's "the candidate line stays in the review file regenerated from it" (Open question 12, `:1477-1483`). So this is a scope decision, not a builder slip. A human should decide whether a pre-filled `m` on an `unverified` row (or at least on one re-proposed after a memo change) counts as the "fresh" reapproval 0005 requires. If it does not, the fix is to pre-mark only `approved` rows, or to skip the pre-mark when the row's revision changed after its last approval. A test for this would be a C130 variant in which the row was re-proposed before the review was written. Today the spec has no case for that.
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/specs/review-file/v1.md)
- [ ] **Settled decisions 5 and 7 give one table cell two outcomes, and the outcome depends on something that is not an axis.**
- [ ] **K4 contains a condition that is not an axis.**
- [ ] **K3 and (c) overlap and disagree on `applied` rows.**
- [ ] **Precedence step 4 / G1 lets prose override table cells, which criterion (O) forbids.**
- [ ] **Criteria (O) and (C) cannot both be met, because of child-1 prose that (C) freezes.**
- [ ] **K4/point 5 reverse the tracker's settled point 5 for `unverified` rows without an Open question.**
- [ ] **(c) `match` with `Same = yes` → `no-op` conflicts with §8.2's chosen-match condition.**
- [ ] **Pre-marking with `m` contradicts *Scope*'s "Not defined here" table, which no amendment touches.**
- [ ] C1 Spec — Confirm the affected-path prior-art search before treating #199 as the only remaining work. The brief records rejected #126 rounds and predecessor #198, but the path history returns only the synthetic base and there is no remote or frozen merged/closed PR search to corroborate it (`brief.md:61`, `brief.md:63`).
- [ ] C3 Change — Confirm that #199 may extend the immutable review baseline and change when R5 keeps an unrelated judgement, since these affect both #32 and #194 and the brief otherwise preserves child-1’s contracts (`brief.md:21`, `docs/design/specs/review-file/v1.md:539`, `docs/design/specs/review-file/v1.md:866`).
- [ ] **Settled point 5 adds a withdrawal for `unverified` rows that the tracker and v3 rule out, and gives it no outcome.** The brief says to pre-mark `m` on rows that are "`approved` or `unverified`" and that "Changing it to `-` with the row at `?` is an explicit withdrawal" (brief:80-82). #33 says: "An implicit withdrawal (a row the file omits) applies only to `approved` rows" (sources/issue-33.md:32-33). v3's R6 table gives `?` on an `unverified` row as "No decision is recorded" (v1-draft-iteration-v3.md:565). v3's R4 also defines this same pattern ("the row line is `?` and no candidate line is marked `m`") as an *implicit* withdrawal (v3:455-460). So the brief renames an existing term and extends it to a status where #33 forbids it. It also never says what withdrawing a chosen or rebound match does to an `unverified` row (its claim, its revision, `resolve`). The brief's own rule is that "the source wins" (brief:10), so this has to be resolved one way or the other before Do. The planner should either limit the withdrawal to `approved` rows or add an R6 outcome and a conformance case for the `unverified` version. A related gap: point 5 never says what `review-file` writes on the **row line** of a pre-marked row. v3 R4 has `a` on a chosen or rebound applied row abort (v3:450-451), so `?` versus `a` matters there.
- [ ] **Criterion (P) depends on wording in a bundle that has not been built yet.** dependency-state.json gives #198 as `"state": "PLANNED"`. The target `main` has no `docs/design/specs/` at all (Glob over `$PDCA_TARGET/docs/design/specs/**` finds nothing). The "red on the folded base" half of (P) (brief:22, :27) therefore assumes child-1's builder will use the exact phrase "specified in the next revision". If child-1 words its placeholders differently, (P) is green before this patch even starts, and the brief's only deterministic red→green check becomes vacuous. The fix is to pin the placeholder string in #198's brief, or to restate (P) as "R4 and R6-`unverified` contain no placeholder, whatever its wording".
- [ ] **Point 6's first case may contradict 0005 §8.2 and §18.1 as written.** The case is "an orphan rebound with `m`, plus another row of the same account with `m` on its candidate, in one file → exit 0, both recorded" (brief:95). 0005 says "An `m` under a row that is not orphaned aborts the parse — except" trade-screen, §7 FX and multi-currency rows (0005-beancount-ledger.md:1339-1346). It also says that while the account is paused, "no other row of that account can be matched there" (0005:3237-3238). The case never says which of those exceptions the second row falls under. Without that, a conformant parser could correctly exit 5. The case should name the row kind, for example a multi-currency-source line or a trade-screen-queued row. Separately, point 6 requires a `#` comment naming the pause (brief:92), but no conformance case covers it, although the brief says each settled point "needs its conformance case" (brief:76). Criterion (4) as worded will not catch a missing case for it.
- [ ] **The verify citation does not resolve in the target repo.** The Falsifiability and Test-file lines cite `engine/scripts/run-verify.sh:149`, `:156` and `:159` (brief:20, :48). No `run-verify*` exists anywhere under `$PDCA_TARGET` (Ralphovi/autobook). It is presumably in the PDCA harness repo. The brief should name that repo and its commit, or drop the line pins. As written, a reviewer cannot check them against the stated `Repo + branch target`.
- [ ] **The basis for points 5–8 is not in the bundle.** The brief says points 5–8 were settled when "the human rejected v3 to Plan on 2026-12-10" (brief:59), and it closes #199 and refs #126 (brief:61). However, `sources/` contains only #32, #33, 0005, AGENTS.md and the v3 draft. There is no #199 or #126 thread, and no `notes.json` in the inputs. That leaves the binding "Settled points" without a tracker record to check them against. Point 7 does check out against 0005 §8.2 (:1326-1337) and §18.1 (:3235-3236), and point 5's quotes check out against 0005:1338-1339 and :1344-1345. Points 6's "provisional rebind keeps the pause" and 8's F1/F2 vector cannot be traced to a human comment. The human should confirm at sign-off that these are the decisions they made.
- [ ] **The pre-marking is narrower than the §8.2 quote it relies on.** The brief limits pre-marking `m` to `approved`/`unverified` rows (brief:80). The quoted 0005 text says "The candidate line stays in the review file regenerated from it" without naming a status (0005:1338-1339), and §8.2 has the `m` on an already-applied rebound row act as a no-op (0005:1356-1359). If an applied chosen or rebound row is re-reviewed without its `m`, v3 R4 treats it as "change nothing" (v3:449), which is safe. The brief should either say that applied rows are deliberately excluded, or record this as the source-vs-brief open question its own rule calls for (brief:10).
- [ ] C3 Change — Confirm the affected path was checked against merged history and closed or rejected work so prior decisions carry forward. The path history in the supplied target contains only synthetic base `0d14f3f`, and the brief names rejected #126 revisions without a file-path query result (`brief.md:61`, `docs/design/specs/review-file/v1.md:7`).

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass (stub oracles).
- Unproven / needs manual run: anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: iterated-to-Do
- Iteration delta (if iterating): Auto-iterate (round 3): rebuilding for the implementation-level findings — C5 Causal adequacy — Make the applied-row refusal authoritative for `a` plus the proposed match's `u`. R1 still mandates a create and claim release for marks that the applied-row cell refuses. `docs/design/specs/review-file/v1.md:360`, `docs/design/specs/review-file/v1.md:794`; T5 Judgment — Cover destination edits that leave searches unchanged. An expense-to-expense edit with `s` on an `unverified` create reaches no-op today, where settled decision (e) requires exit 5. `docs/design/specs/review-file/v1.md:718`, `docs/design/specs/review-file/v1.md:778`, `docs/design/specs/review-file/v1.md:1429`; `docs/design/specs/review-file/v1.md:659-661` against `:666-667` and `:811-812`: the precedence paragraph contradicts itself.. Deferred, not addressed here: 13 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-10

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 8 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
