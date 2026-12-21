- **Slug:** review-file-spec-decisions-over-time
- **Kind:** enhancement (design proposal), documentation only
- **Defect / goal:** After child-1, `docs/design/specs/review-file/v1.md` leaves R4 (replacement and withdrawal) and R6's `unverified` part as "specified in the next revision" placeholders. Without them, neither #32 nor #194 knows what happens across reviews:
  - what a re-review pre-marks;
  - when an omitted or changed `m` withdraws a claim;
  - how `applied` and orphaned rows are decided, including the rebind and the applied repair;
  - what `decide` does in an account paused by an orphaned claim;
  - how `m`/`s`/`x`/`a` act on `unverified` rows and their S2 groups.

  These were the findings that kept v1–v3 of #126 from converging. **Goal:** fill R4 and R6-`unverified` normatively, add E4 and their cases, and leave no "specified in the next revision" placeholder in the spec. Start from v3's R4, R6 and E4 text in `sources/v1-draft-iteration-v3.md`, corrected by settled points 5–8 below. The spec stays `status: draft`. It references, and never restates, what 0005 §12/§10.3 and AGENTS.md define. Where a source and this brief conflict, the source wins and the spec records it as an open question.

  **Tracker and decision record.** #199 is a child of #126, filed by `split --accept`. It has no comments (checked 2026-12-11), and #126's thread holds only the body and the triage comment. Points 5–8 are the human's Plan decisions of 2026-12-11, decision (d) in the parent brief. That brief is now in this bundle as `sources/parent-brief-126.md` (*Settled at Plan* 5–8), and no tracker comment holds them. At plan review, points 5 and 6 were narrowed to agree with the sources (see their *revised* notes). The human confirms at sign-off that 5–8, as narrowed, are the decisions they made.
- **Success criterion:** In the patched tree:
  - **(3)** R4 and R6's `unverified` part are normative subsections. Each states at least one observable input → outcome: accepted and what is recorded, or exit 5 / exit 3 with nothing recorded.
  - **(4)** Conformance adds E4 inline and extends child-1's case table. Every case named under *Design* below maps to R4 or R6. A case named there and missing from the table fails this criterion.
  - **(P)** `grep -n "specified in the next revision" docs/design/specs/review-file/v1.md` finds nothing. #198's criterion (3) pins that exact placeholder string ("specified in the next revision (#199)"), so the grep is red on the folded base. The grep is backed by a reviewer check that does not depend on wording: R4 and R6-`unverified` hold no placeholder or deferral to a later revision, whatever its phrasing. If #198 lands with other wording, the grep alone does not establish red, and the reviewer check is binding.
  - **(5)** No R4/R6 text restates the row format, split lines, statuses in general, the header or the stale-review refusal. Apply-side consequences, such as queueing in a paused account, get one sentence and a pointer to the writer part.
  - **(6)** `nox -s gate` passes, including `nox -s docs`. Links stay links.
  - **(7)** Every fixture is visibly synthetic.
  - **(8)** 0005 is cited by section anchor only.
  - child-1's R1, R2, R3, R5, R6-FX, Conventions and cases are unchanged, except where a point below explicitly amends them. Any such amendment is listed in `build-notes.md`.
- **Falsifiability:** C4-verify cannot give red→green. The patch is `docs/*` only, so the harness's `engine/scripts/run-verify.sh:149` (repo autobook-pdca @ `6e6e302`, not the target) exits UNVERIFIABLE (77, `:156`/`:159`) into §6. The deterministic checks are:
  - C4-ci's `nox -s docs`;
  - the grep of criterion (P), which is red on the folded base (child-1 applied) and green after the patch;
  - criterion (8)'s line-number grep and #198's anchor check (`python3 -I results/issue_198/check-0005-anchors.py docs/design/specs/review-file/v1.md docs/design/proposals/draft/0005-beancount-ledger.md`, run from the target root; the script is in autobook-pdca), which must exit 0 on the folded tree.

  `v1.md` is already tracked on the folded base, so the untracked-file harness gap that affects child-1 does not apply here. The human judges at sign-off, with the reviewers' help, whether R4 and R6-`unverified` are settled implementably.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Reproduction:** On the folded base (child-1 applied), `grep -n "specified in the next revision" docs/design/specs/review-file/v1.md` matches the R4 and R6-`unverified` placeholders.
- **Scope (one logical fix) / out of scope:**
  - `docs/design/specs/review-file/v1.md` only:
    - R4: replacement, implicit withdrawal, a withdrawn `m`, a claim taken again, `applied` rows, and orphaned rows (rebind, applied repair, paused account);
    - re-review pre-marking;
    - R6's `unverified` part;
    - E4;
    - case-table rows;
    - the Open questions entry for v3's question 16, which closes;
    - a `docs/design/specs/README.md` row edit only if the status text changes.

  Out of scope:
  - child-1's sections, except an explicit amendment that a point below requires;
  - the writer part (`apply-in`, the batch journal, apply's queueing; #129);
  - framing, encoding, row-ID form and escaping (#32, #194, #196);
  - everything 0005 §12, §10.3 and AGENTS.md define;
  - any code;
  - any edit to 0005 or 0004;
  - `stable` (#197);
  - editing tracker issues.
- **External dependencies:** none
- **Test file:** none. This is a docs-only patch: C4-verify reports UNVERIFIABLE to §6 (`engine/scripts/run-verify.sh:149`, `:156`). C4-ci's docs checks and the greps of criteria (P) and (8) are the deterministic checks.
- **Difficulty:** medium
- **Surfaces:** data
- **Citations expected:** In the spec, section anchors only. In `build-notes.md`, `path:line` pinned as `67232fc:path:line` for sources, and on the folded base for `v1.md`. Sources at `67232fc`, all in `docs/design/proposals/draft/0005-beancount-ledger.md` unless named otherwise:
  - 0005 §8.2, claims, orphans and rebind: `:1237-1372` (regenerated file `:1338-1339`; same choice seen again `:1343-1346`);
  - §10.3, stale refusal and `decide` semantics: `:1515-1556`;
  - §12, pre-marking: `:2518`;
  - §18.1 *One decision per row*: `:3235-3242`;
  - §18.1, the list to settle: `:3268-3281`;
  - AGENTS.md *Review interface rules* `:585`;
  - `sources/v1-draft-iteration-v3.md`: R4, R6, E4 and open question 16.
- **Prior-art check (triage cycles):** v1–v3 of #126 each drafted R4 and R6-`unverified`. The human rejected v3 to Plan on 2026-12-10, and points 5–8 below settle what those rounds left open. No other PR touches the review-file spec.
- **Disposition hint:** new-feature
- **Ordering note:** Builds on #198 (child-1), because it fills the placeholders in the `v1.md` that #198 creates. #32's brief now depends on this bundle, and #197 (stabilisation) names it; both were re-pointed at Plan after `split --accept`. Closing: `Closes #199`, `Refs #126`.
- **Depends on:** 198

## Design

### Kept from v3 (keep these, with their conformance cases)

- Orphaned `a`/`s`/`u` → abort.
- `x` → `a` re-checks the claim under the writer lock.
- A listed `applied` row: its recorded decision is a no-op; anything else aborts, except the orphan repair (point 7).
- `unverified`:
  - `a` reapproves;
  - `x` is a group-aware rejection with a new revision;
  - `s` is a no-op.

### Settled points (binding; each needs its conformance case)

The numbers match the parent brief's *Settled at Plan* list.

5. **Re-review pre-marking (v3 open question 16; R4).** Where a review lists a row that is `approved` or `unverified` and has a recorded **chosen or rebound** match (`match_source` `chosen` / `rebound`), `review-file` writes `m` on that match's candidate line. This follows 0005 §8.2: "the candidate line stays in the review file regenerated from it"; "the same choice seen again is a no-op or that row's approval".
   - **The row line of a pre-marked row is `?`**, never `a`. A chosen match's decision is the `m`, not `a`, and v3's R4 already makes `a` on a chosen or rebound match abort for an applied row (`v3:450-451`).
   - Saving the line unchanged is "the same choice seen again": on an `approved` row it is that row's approval, and on an `unverified` row it re-records the chosen match (v3 R6, `m`).
   - **Removing the `m`** (the line back to `-`, the row at `?`) depends on the row's status. The sources decide this, not a new term (revised at plan review):
     - **`approved` row.** This is v3's **implicit withdrawal** (`v3:455-460`: the row line is `?` and no candidate line is marked `m`). Call it that, not an "explicit" one. R4's withdrawal outcome applies.
     - **`unverified` row.** #33 says implicit withdrawal "applies only to `approved` rows" (`sources/issue-33.md:32-33`), and v3's R6 table gives `?` on an `unverified` row as "No decision is recorded" (`v3:565`). So removing the pre-marked `m` records **nothing**: match, claim, revision and status are kept. An `unverified` row's match is undone only by `x` (the group-aware rejection) or by `autobook resolve`.
   - An automatic match (`search`) is unaffected.
   - **`applied` rows are deliberately not pre-marked.** A listed `applied` row is decided by the applied-row rule, where `?` changes nothing (`v3:449`), or, if orphaned, by point 7. 0005 §8.2's "stays in the review file regenerated from it" names no status (`0005:1338-1339`), and its no-op for an applied rebound row seen again (`0005:1356-1359`) still holds if a user writes the `m` by hand. The spec records the exclusion as an Open question ("source names no status; v1 pre-marks only `approved`/`unverified`").

   **Cases:**
   - decide F1 with `m`, regenerate F2, decide F2 unchanged → the match is kept and the row stays `approved`;
   - the same for a rebound orphan → no orphaned claim is restored, and the pause is unchanged;
   - F2 with the `m` removed on an `approved` row → implicit withdrawal as R4 says;
   - F2 with the `m` removed on an `unverified` row with a chosen match → exit 0, and the row is byte-identical in staging (no decision recorded);
   - a pre-marked row's row line in the regenerated file is `?`.
6. **Account paused by an orphaned claim (R4).** While matching is paused in a source account, "a row that would match is queued, whatever its saved decision" (0005 §18.1). A rebind that `decide` records is provisional and keeps the pause until apply validates it (§10.3).
   - **`decide` records** the decisions of that account's other rows as for any row; it does not abort. Apply queues them while the pause holds. State this in one sentence and point to the writer part.
   - Every orphaned row of the account is decided under the orphan rules, so two orphans can both be rebound in one file.
   - `review-file` writes a `#` comment above such a row naming the pause.

   **Which rows may carry `m` here (revised at plan review).** 0005 §8.2 aborts an `m` under a row that is not orphaned, except under:
   - a trade-screen-queued row;
   - a §7 FX row;
   - a line of a multi-currency source account (`0005:1339-1346`).

   The pause does not widen that set. §18.1's "no other row of that account can be matched there" (`0005:3237-3238`) is an **apply-time** effect ("queued, whatever its saved decision"), not a parse rule. So the paused account in the first case is a **multi-currency source account** (§7), where every line may carry `m`. A plain non-orphaned row of a single-currency paused account with `m` still aborts per §8.2.

   **Cases:**
   - on a paused multi-currency source account (for example `Aktiva:Bank:Waehrungskonto`), an orphan rebound with `m`, plus another line of the same account with `m` on its candidate, in one file → exit 0, both recorded, and the second row's apply-side queueing is pointed to the writer part;
   - an orphan rebound with `m`, plus another row of the same account decided `a` (create) in one file → exit 0, both recorded;
   - two orphans of one account, both rebound in one file → exit 0;
   - **pause comment (a `review-file` case, #32's to test):** for a source account paused by an orphaned claim, `review-file` writes the `#` comment naming the pause above each listed row of that account other than the orphan itself.
7. **Applied-orphan repair (R4).** The repair must be operative (0005 §18.1: "except §8.2's orphan repair"). An `applied` row whose matched hand-written entry was edited afterwards has an orphaned claim. The review shows it with the offer `orphan`, which takes precedence over the applied-row rule.
   - `m` on a candidate rebinds it:
     - `matched_entry` becomes the chosen entry's canonical identity;
     - the old value goes to `human_correction`;
     - `match_source` becomes `rebound`;
     - `applied_entry` is cleared;
     - the status becomes `approved`;
     - nothing is written to the ledger.
   - `x` releases the claim and rejects the row.

   **Cases:**
   - an applied match whose entry narration was edited → `m` → the rebind is recorded with `applied_entry` cleared;
   - the same with `x` → `rejected`, the claim is released, and the ledger is byte-identical.
8. **S2 group-rejection vector (R6 `unverified`).** An S2 trade group has an unresolved units sibling. File F1 marks `x` on one `unverified` leg and omits the sibling. A second current review, F2, marks the sibling `a`. Expected:
   - F1 → exit 0; every group member becomes `rejected` with a new revision, and its claim is released;
   - F2 → exit 3;
   - the ledger is byte-identical throughout.
10. **Closing.** `Closes #199`, `Refs #126`. Stabilisation is #197.

Plan-review response (revision, 2026-12-11):
- (1) Addressed. Point 5 now uses v3's term, *implicit withdrawal*, and limits it to `approved` rows, as #33 says.
  - Removing a pre-marked `m` on an `unverified` row records nothing (v3 R6 `?`).
  - The pre-marked row line is `?`.
  - Each of these has a case.
- (2) Addressed. #198's criterion (3) pins the placeholder string. (P) also gains a reviewer check that does not depend on wording.
- (3) Addressed. Point 6's first case is pinned to a multi-currency source account, the only kind where §8.2 lets a non-orphaned row carry `m`. The pause is apply-time and does not widen that set. An `a` variant and a pause-comment case are added.
- (4) Addressed. The `run-verify.sh` pins name the harness repo, autobook-pdca @ `6e6e302`. They are re-verified there: `:149` classifies, `:156`/`:159` exit 77.
- (5) Addressed. The decision record is now in the bundle (`sources/parent-brief-126.md`). Neither #199 nor #126 has a tracker comment holding the decisions. The human confirms points 5–8, as narrowed, at sign-off.
- (6) Addressed. Applied rows are deliberately not pre-marked, and the spec records this as an Open question against 0005 §8.2's status-less wording.

## Iteration 1 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 1): rebuilding for the implementation-level findings — C4 Verification (red→green) — Accept or reject docs-level evidence for this draft. The corrected placeholder check went red→green and docs, spelling, and anchors passed locally, but the frozen CI run does not exercise R4/R6 behavior and the verifier reports no test (`gate-logs/C4-ci.log:112`, `gate-logs/C4-ci.log:134`, `gate-logs/C4-verify.log:10`).; C5 Causal adequacy — Make replay of an applied rebound deterministic in a regenerated review. C119 shows that a rebound can have `no_chosen_match`. After apply, R4 stops pre-marking and R1 would reject a hand-marked `m` under that offer, although R4 and §8.2 require the recorded decision to be a no-op (`docs/design/specs/review-file/v1.md:326`, `docs/design/specs/review-file/v1.md:698`, `docs/design/specs/review-file/v1.md:1409`, `docs/design/specs/review-file/v1.md:1559`, `docs/design/proposals/draft/0005-beancount-ledger.md:1473`).; T5 Judgment — Specify and cover the outcome of `a` with a destination edit that changes searches on an `unverified` create. R3 says to clear the approval and queue the edited row, while R6 says to record a reapproval and keep it `unverified` until `resolve`. The ordinary unchanged-destination case does not settle which rule protects the existing write (`docs/design/specs/review-file/v1.md:609`, `docs/design/specs/review-file/v1.md:919`, `docs/design/specs/review-file/v1.md:1334`).; **Withdrawing an applied-orphan repair makes an `applied` row `pending` without `autobook undo`, and no case covers it.** Rows involved:; **An account typed over on `a` of an `unverified` create has no stated outcome, and the existing rules contradict each other.** `v1.md:919` says `a` "records the approval (R3) of what the row holds". E4's `11aa22` (`v1.md:1190`) has no candidates, so its offer is `no_chosen_match`. Under that offer, R3's *A destination typed over* (`v1.md:597-624`) applies:; **`held_match` mixes two meanings, so the "proposed automatic match" rules can read it as a chosen match.** `v1.md:682-689` says "The entry that `a` confirms, and the line R1 calls the proposed match's, come from the `held_match`". `v1.md:359-361` says the same. Neither limits this to `match_source` `search`, yet `held_match` also holds pre-marked `chosen`/`rebound` lines (`v1.md:536` table, `v1.md:737-741`). Two failing cases on the literal reading:; **An applied match whose entry was edited, re-decided from the file it was applied with, can give either outcome.** *Applied rows* (`v1.md:696-701`) makes "`m` on the line of the recorded `matched_entry`" a no-op. R1 (`v1.md:340-342`) unconditionally aborts an `m` whose entry fails the chosen-match conditions under the lock. Failing case: after C32 (`v1.md:1322`), the user edits the hand-written entry `8c01d2` is matched to, and the driver retries `apply --from` with E1's first file, which still carries `m` on `8c01d2.m5e0b77c4a912`. One rule gives exit 0, the other exit 5. Neither rule says which wins, and no case pins it. (The repair path, C133, needs a *new* review with the offer `orphan`, so it does not settle this.); **A row with a pre-marked `m` hides existing "unrelated" judgements, and a later `u` silently drops them (low severity).** The R5 amendment (`v1.md:866-869`) has `review-file` write `-` under a pre-marked row, even on lines that a judgement in force covers. Failing case: a pre-marked row whose settlement evidence F1 and F2 a judgement covers. The user removes the `m` and marks `u` on F1 only. The row now has judgement lines, so `v1.md:872-875` replaces the judgement, and F2's coverage ends although the user never saw it shown as covered. The risk is low: an entry no longer covered defers the assertion again, so this errs toward a deferred assertion, not a wrong one. Add a case, or extend Open question 30 (`v1.md:1578-1581`).. Deferred, not addressed here: 8 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v1/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 2 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 2): rebuilding for the implementation-level findings — C4 Verification (red→green) — Decide whether documentation-level verification suffices for this draft. Restoring the patch cleared both placeholders and local docs, spelling, and anchor checks passed. The frozen full gate passed, while the behavioral verifier exited 77 because the patch supplies no test (`gate-logs/C4-ci.log:112`, `gate-logs/C4-ci.log:126`, `gate-logs/C4-verify.log:10`).; C5 Causal adequacy — Specify what withdrawal restores after two provisional repairs of the same applied orphan. The second rebind runs on an `approved` row and keeps the immediately prior match, leaving the original applied snapshot used by C147 without a preservation rule (`docs/design/specs/review-file/v1.md:767`, `docs/design/specs/review-file/v1.md:806`, `docs/design/specs/review-file/v1.md:1499`).; T5 Judgment — Give an applied match replay one result when a regenerated review has `fx_confirmation` and the recorded entry has `fx_offered: false`. Conventions requires exit 5 without a pre-mark, while R1 and R4 accept the recorded `m` as a no-op (`docs/design/specs/review-file/v1.md:128`, `docs/design/specs/review-file/v1.md:319`, `docs/design/specs/review-file/v1.md:721`, `docs/design/specs/review-file/v1.md:1496`).; **An implicit withdrawal of a "create over an automatic trade match" has no defined effect on the claim, and the literal rule can double-claim an entry.**; **The new `m` exception for an `applied` row reads the row's state at parse time, which *Conventions* forbids, and no clause names the exception.**; **On an `unverified` rebound row, saving the pre-marked `m` unchanged has two conflicting outcomes, and no case covers it.**; **C144's premise is never established: no rule says a review written after apply lists a non-orphaned `applied` row.**. Deferred, not addressed here: 7 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v2/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 3 — carry-forward (from the previous attempt)
- Sign-off rationale: Rejected after 3 rounds without converging (18 → 18 → 14 open items; patch 45 → 56 → 65 KB). Nearly every finding is a precedence conflict: two or three prose rules (R1, R4 sub-sections, R6, Conventions) all apply to one case and nothing says which wins. Each rebuild added rules/exceptions, which created new overlaps. Re-plan to solve the rules, not to add more prose: make the core of R4/R6-unverified a normative decision table over (row status × claim state orphaned/rebound × recorded offer × mark m/a/x/?/-/u × file current/replay × account paused), each cell with exactly one outcome (recorded X / exit 5 / exit 3), plus an explicit precedence order for any prose that remains. Done = the table covers every cell; a reviewer finding must name a cell that is missing or has two outcomes. The table must settle this round's open cases: old-file create vs replay of an automatic match (C156/C139); replay of the original orphan file after an unverified rebind; a chosen match orphaned at decide with m moved to another candidate (and x); parser-vs-decide ownership of the R6 aborts (must not contradict Conventions); x beside a typed-over account on an unverified row; the pre-mark exception in a paused account. Consider splitting along the table (e.g. replacement/withdrawal/pre-mark · applied+orphaned+pause · unverified+S2) only if the cells partition cleanly; the rows are shared, so the table comes first. Fix criterion (P): the exact-case grep misses the capitalised base placeholder — make it case-insensitive or drop it.
- Sign-off session carry-forward (captured live, before §9 flattened it):
  Rejected after 3 rounds without converging (18 → 18 → 14 open items; patch 45 → 56 → 65 KB). Nearly every finding is a precedence conflict: two or three prose rules (R1, R4 sub-sections, R6, Conventions) all apply to one case and nothing says which wins. Each rebuild added rules/exceptions, which created new overlaps.
  Re-plan to solve the rules, not to add more prose: make the core of R4/R6-unverified a normative decision table over (row status × claim state orphaned/rebound × recorded offer × mark m/a/x/?/-/u × file current/replay × account paused), each cell with exactly one outcome (recorded X / exit 5 / exit 3), plus an explicit precedence order for any prose that remains. Done = the table covers every cell; a reviewer finding must name a cell that is missing or has two outcomes.
  The table must settle this round's open cases: old-file create vs replay of an automatic match (C156/C139); replay of the original orphan file after an unverified rebind; a chosen match orphaned at decide with m moved to another candidate (and x); parser-vs-decide ownership of the R6 aborts (must not contradict Conventions); x beside a typed-over account on an unverified row; the pre-mark exception in a paused account.
  Consider splitting along the table (e.g. replacement/withdrawal/pre-mark · applied+orphaned+pause · unverified+S2) only if the cells partition cleanly; the rows are shared, so the table comes first. Fix criterion (P): the exact-case grep misses the capitalised base placeholder — make it case-insensitive or drop it.
- Full previous attempt preserved in `iteration-v3/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).
