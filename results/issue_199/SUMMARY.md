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
- C2 Reproduction (red pre-fix): none — N/A — close disposition (no patch to verify)
- C3 Change: none — patch.diff
- C4 Verification (red→green): none — N/A — close disposition (no patch to verify)
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — N/A — close disposition (no patch to verify)
- T2 Shape: none — N/A — close disposition (no patch to verify)
- T3 Runtime: none — N/A — close disposition (no patch to verify)
- T4 Contribution: none — N/A — close disposition (no patch to verify)
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

# Advisory review — SKIPPED (close disposition)

The reviewer leaf was skipped: this bundle's Plan concluded a close / no-fix disposition (split), so there is no patch to review.

- NEEDS-HUMAN — Confirm the close disposition 'split' (no patch was built). Override to a fix path (iterate-to-Do) if the close is wrong.


## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] Confirm the close disposition 'split' (no patch was built). Override to a fix path (iterate-to-Do) if the close is wrong.
- [x] C1 Spec — Confirm the affected-path prior-art search before treating #199 as the only remaining work. The brief records rejected #126 rounds and predecessor #198, but the path history returns only the synthetic base and there is no remote or frozen merged/closed PR search to corroborate it (`brief.md:61`, `brief.md:63`).
- [x] C3 Change — Confirm that #199 may extend the immutable review baseline and change when R5 keeps an unrelated judgement, since these affect both #32 and #194 and the brief otherwise preserves child-1’s contracts (`brief.md:21`, `docs/design/specs/review-file/v1.md:539`, `docs/design/specs/review-file/v1.md:866`).
- [x] **Settled point 5 adds a withdrawal for `unverified` rows that the tracker and v3 rule out, and gives it no outcome.** The brief says to pre-mark `m` on rows that are "`approved` or `unverified`" and that "Changing it to `-` with the row at `?` is an explicit withdrawal" (brief:80-82). #33 says: "An implicit withdrawal (a row the file omits) applies only to `approved` rows" (sources/issue-33.md:32-33). v3's R6 table gives `?` on an `unverified` row as "No decision is recorded" (v1-draft-iteration-v3.md:565). v3's R4 also defines this same pattern ("the row line is `?` and no candidate line is marked `m`") as an *implicit* withdrawal (v3:455-460). So the brief renames an existing term and extends it to a status where #33 forbids it. It also never says what withdrawing a chosen or rebound match does to an `unverified` row (its claim, its revision, `resolve`). The brief's own rule is that "the source wins" (brief:10), so this has to be resolved one way or the other before Do. The planner should either limit the withdrawal to `approved` rows or add an R6 outcome and a conformance case for the `unverified` version. A related gap: point 5 never says what `review-file` writes on the **row line** of a pre-marked row. v3 R4 has `a` on a chosen or rebound applied row abort (v3:450-451), so `?` versus `a` matters there.
- [x] **Criterion (P) depends on wording in a bundle that has not been built yet.** dependency-state.json gives #198 as `"state": "PLANNED"`. The target `main` has no `docs/design/specs/` at all (Glob over `$PDCA_TARGET/docs/design/specs/**` finds nothing). The "red on the folded base" half of (P) (brief:22, :27) therefore assumes child-1's builder will use the exact phrase "specified in the next revision". If child-1 words its placeholders differently, (P) is green before this patch even starts, and the brief's only deterministic red→green check becomes vacuous. The fix is to pin the placeholder string in #198's brief, or to restate (P) as "R4 and R6-`unverified` contain no placeholder, whatever its wording".
- [x] **Point 6's first case may contradict 0005 §8.2 and §18.1 as written.** The case is "an orphan rebound with `m`, plus another row of the same account with `m` on its candidate, in one file → exit 0, both recorded" (brief:95). 0005 says "An `m` under a row that is not orphaned aborts the parse — except" trade-screen, §7 FX and multi-currency rows (0005-beancount-ledger.md:1339-1346). It also says that while the account is paused, "no other row of that account can be matched there" (0005:3237-3238). The case never says which of those exceptions the second row falls under. Without that, a conformant parser could correctly exit 5. The case should name the row kind, for example a multi-currency-source line or a trade-screen-queued row. Separately, point 6 requires a `#` comment naming the pause (brief:92), but no conformance case covers it, although the brief says each settled point "needs its conformance case" (brief:76). Criterion (4) as worded will not catch a missing case for it.
- [x] **The verify citation does not resolve in the target repo.** The Falsifiability and Test-file lines cite `engine/scripts/run-verify.sh:149`, `:156` and `:159` (brief:20, :48). No `run-verify*` exists anywhere under `$PDCA_TARGET` (Ralphovi/autobook). It is presumably in the PDCA harness repo. The brief should name that repo and its commit, or drop the line pins. As written, a reviewer cannot check them against the stated `Repo + branch target`.
- [x] **The basis for points 5–8 is not in the bundle.** The brief says points 5–8 were settled when "the human rejected v3 to Plan on 2026-12-10" (brief:59), and it closes #199 and refs #126 (brief:61). However, `sources/` contains only #32, #33, 0005, AGENTS.md and the v3 draft. There is no #199 or #126 thread, and no `notes.json` in the inputs. That leaves the binding "Settled points" without a tracker record to check them against. Point 7 does check out against 0005 §8.2 (:1326-1337) and §18.1 (:3235-3236), and point 5's quotes check out against 0005:1338-1339 and :1344-1345. Points 6's "provisional rebind keeps the pause" and 8's F1/F2 vector cannot be traced to a human comment. The human should confirm at sign-off that these are the decisions they made.
- [x] **The pre-marking is narrower than the §8.2 quote it relies on.** The brief limits pre-marking `m` to `approved`/`unverified` rows (brief:80). The quoted 0005 text says "The candidate line stays in the review file regenerated from it" without naming a status (0005:1338-1339), and §8.2 has the `m` on an already-applied rebound row act as a no-op (0005:1356-1359). If an applied chosen or rebound row is re-reviewed without its `m`, v3 R4 treats it as "change nothing" (v3:449), which is safe. The brief should either say that applied rows are deliberately excluded, or record this as the source-vs-brief open question its own rule calls for (brief:10).
- [x] C3 Change — Confirm the affected path was checked against merged history and closed or rejected work so prior decisions carry forward. The path history in the supplied target contains only synthetic base `0d14f3f`, and the brief names rejected #126 revisions without a file-path query result (`brief.md:61`, `docs/design/specs/review-file/v1.md:7`).
- [x] C1 Spec — Confirm merged and rejected work by affected path before sign-off. The exact-path PR search found only draft #201, and the remote path history could not be retrieved. `docs/design/specs/review-file/v1.md:648`
- [x] C3 Change — Settle the scope of A6. It requires queuing an edited destination for every status except `unverified`, while settled decision (c) requires exit 5 for an orphaned approval. The patch also excludes applied and rebound rows. `docs/design/specs/review-file/v1.md:622`, `docs/design/specs/review-file/v1.md:766`
- [x] `docs/design/specs/review-file/v1.md:751`: a cell differs from settled decision (c).
- [x] `docs/design/specs/review-file/v1.md:622-631`: the R3 amendment goes beyond A6, against criterion (C).
- [x] **Medium (by analogy to the pre-marking-erosion entry; the scale has no exact entry for this)** — `docs/design/specs/review-file/v1.md:833-840` (*Pre-marking*), together with the decide-table row at `:782` and case C130 at `:1427`. **Input:** the review file the user saves, plus a memo change that re-proposes the row. A converter or the counterparty controls the memo. **What goes wrong:** the spec makes `review-file` pre-mark `m` on the match line of every `unverified` row whose match is `chosen` or `rebound`. If that file is saved unchanged, stage 2 records "a reapproval" (`:782`), and C130 confirms this ("E4 saved as written … records the reapproval of `5e6f70`"). After that, `resolve` can validate the entry and mark the row `applied`. Proposal 0005 §18.1 (`docs/design/proposals/draft/0005-beancount-ledger.md:3093-3096`) says that an `unverified` row whose memo changed has its old approval *invalidated*, and that it "needs a **fresh**, staging-only reapproval", because the new memo may point to a different entry. 0005 §12 (`:2637`) and AGENTS.md *Review interface rules* allow a pre-mark only on "rows that passed the gates". An `unverified` row by definition did not pass the read-back. With this pre-mark, the "fresh" reapproval happens by default: a user who saves the file to decide other rows reapproves this match without ever acting on it. The row line also shows `?`, which normally means "not approved". **Concrete case (synthetic):** E4's `5e6f70` (`ZETA MARKT`, rebound to `5e6f70.m8d2f4b6a0c13`) becomes `unverified`. The next statement export changes its memo to `ZETA MARKT IMBISS 2026-09-04`, so the row is re-proposed and its approval invalidated. The next review pre-marks `m` on `.m8d2f4b6a0c13` again (`held_match` `rebound`). The user saves it unchanged after marking an unrelated row `a`. A reapproval is recorded, and `resolve` validates the original match, even though the memo now names the other candidate `.m1e3a5c7b9d24`. Brief point 5 asked for this pre-mark, and the spec cites §8.2's "the candidate line stays in the review file regenerated from it" (Open question 12, `:1477-1483`). So this is a scope decision, not a builder slip. A human should decide whether a pre-filled `m` on an `unverified` row (or at least on one re-proposed after a memo change) counts as the "fresh" reapproval 0005 requires. If it does not, the fix is to pre-mark only `approved` rows, or to skip the pre-mark when the row's revision changed after its last approval. A test for this would be a C130 variant in which the row was re-proposed before the review was written. Today the spec has no case for that.
- [x] **Settled decisions 5 and 7 give one table cell two outcomes, and the outcome depends on something that is not an axis.**
- [x] **K4 contains a condition that is not an axis.**
- [x] **K3 and (c) overlap and disagree on `applied` rows.**
- [x] **Precedence step 4 / G1 lets prose override table cells, which criterion (O) forbids.**
- [x] **Criteria (O) and (C) cannot both be met, because of child-1 prose that (C) freezes.**
- [x] **K4/point 5 reverse the tracker's settled point 5 for `unverified` rows without an Open question.**
- [x] **(c) `match` with `Same = yes` → `no-op` conflicts with §8.2's chosen-match condition.**
- [x] **Pre-marking with `m` contradicts *Scope*'s "Not defined here" table, which no amendment touches.**

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass (stub oracles).
- Unproven / needs manual run: anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: merged-wider
- Iteration delta (if iterating):
- By / date: Eduard Ralph / 2026-12-10

## 10. Act candidates (hints for the next Act review)
- (empty is the common case)
