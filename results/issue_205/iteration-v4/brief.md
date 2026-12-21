# docs(review-file): unverified rows, S2 group rejection and reapproval

- **Slug:** review-file-unverified-rows-and-s2-groups
- **Kind:** enhancement (design proposal content), documentation only
- **Defect:** After #203 and #204, every `unverified` cell of the decide table is
  interim. R6's `unverified` part is still a deferral (`v1.md:747` on `main`), and so are
  E4 and the S2 group rejection (`:810`). #32 and #194 cannot tell what `a`, `m`, `s` or
  `x` does to an `unverified` row or its S2 group.
  - **Goal:** decide every `unverified` cell (every decision on one is staging-only), the
    group-aware rejection, E4, and pre-marking with a fresh reapproval for `unverified`
    rows.
- **Success criterion:** In the patched tree (#204's accepted tree plus this patch):
  - **(T)** The #203 command for `check-decision-table.py` exits 0.
  - **(R) Ownership.**
    `python3 -I results/issue_199/check-table-ownership.py --diff BASE <target>/docs/design/specs/review-file/v1.md --own Status=unverified`
    exits 0. After this, `grep -c interim` on the table rows prints 0.
    - `BASE` is `v1.md` at `$PDCA_VERIFY_BASE`, the folded tree that carries #203's and
      #204's accepted patches. There is no fallback to `HEAD` or `main`: `main` has no
      decide table.
    - **Precondition, checked before any edit:** `$PDCA_VERIFY_BASE` is set, and on BASE
      `check-table-ownership.py --interim BASE --own Status=unverified` exits 0 (only the
      `unverified` cells are still interim, so #203 and #204 are both folded in). If
      either fails, Do stops, writes that in `build-notes.md`, and produces no patch.
  - **(K) Pinned cells.** From the harness root,
    `python3 -I results/issue_203/check-pinned-cells.py --pins-from results/issue_205/brief.md <target>/docs/design/specs/review-file/v1.md`
    exits 0. The script is #203's. It checks that every cell a pin names is covered by a
    row whose Outcome starts with the pinned kind; an axis a pin leaves out means every
    value. The pins are:
    - (e) `reject`: `pin: Status=unverified; Match=none,search,chosen,rebound; Edited=yes; Decision=reject => record`
    - (e) everything else: `pin: Status=unverified; Match=none,search,chosen,rebound; Offer=other; Edited=yes; Decision=create,confirm,match,skip,keep => exit 5`
    - K4 `skip`/`keep`/`omitted`: `pin: Status=unverified; Match=none,search,chosen,rebound; Offer=other; Edited=no; Decision=skip,keep,omitted => no-op`
    - K4 `reject` (G1's step-3 outcome): `pin: Status=unverified; Match=none,search,chosen,rebound; Edited=no; Decision=reject => record`
    - K4 orphaned under `Offer = other`: `pin: Status=unverified; Match=search,chosen,rebound; Orphaned=yes; Offer=other; Decision=confirm,match; Edited=no => exit 5`
    - K4 a different entry: `pin: Status=unverified; Match=search,chosen,rebound; Orphaned=no; Offer=other; Decision=confirm,match; Same=no; Edited=no => exit 5`
    - K4 reapproval (match): `pin: Status=unverified; Match=search,chosen,rebound; Orphaned=no; Offer=other; Decision=confirm,match; Same=yes; Edited=no => record`
    - K4 a create with `m`: `pin: Status=unverified; Match=none; Orphaned=no; Offer=other; Decision=match; Same=no; Edited=no => exit 5`
    - K4 reapproval (create): `pin: Status=unverified; Match=none; Orphaned=no; Offer=other; Decision=create; Same=yes; Edited=no => record`
    - Dry-run on 2026-12-13 against the rejected v6 table: all nine pass. They guard the
      settled K4/(e) cells against regression, and do not judge the rest.
  - **(S3) Settled cells and rules owned here**, each with a case. They follow the parent
    brief's *Settled decisions* as amended by the v5/v6 sign-offs.
    - **K4 in full:**
      - a reapproval with `Same = yes` on a row that is not orphaned (it stays
        `unverified`);
      - orphaned under `Offer = other`: `confirm`/`match` → exit 5;
      - `reject` → G1;
      - `skip` → `no-op`;
      - `keep`/`omitted` → `no-op`, the match kept (§10.3), with Open question 26;
      - a create with `m` → exit 5. The source is §18.1 (`0005:3097-3098`): "A row is
        never both matched and created: an `m` on an `unverified` create waits until its
        write is verifiably gone". `decide` cannot hold a decision while it waits, so the
        file is refused. **Contested reading (plan review), for the human at sign-off:**
        §10.3 (`0005:1648-1659`) says in general that any decision on an `unverified` row,
        `m` included, is recorded staging-only and the row stays `unverified` until
        `resolve` passes. That reading would record the `m` and let it wait. This brief
        keeps exit 5 because §18.1's sentence is specific to a create while §10.3's is
        general. Recording the `m` would set `matched_entry` on a row whose own entry is
        written, which makes it "both matched and created" in staging. No record member
        holds a deferred `m`, and (S3) adds none. R4 states this reading, cites §10.3 and
        §18.1 by anchor, and opens an Open question naming the alternative. The pin stays
        binding. If the human prefers the "record and wait" reading, the answer is
        `iterate-plan`, not a Do edit. The check that a write is gone is the undo of a created row
        (§10.4, `0005:2237-2240`), and a row that passes it "returns to `pending`". The
        user waits for that, and the `m` is then decided on a `pending` row (parent K4).
        R4 states this reading and cites both lines;
      - `match`/`confirm` with `Same = no` on a row holding a match → exit 5;
      - the orphan rebind mirrors #204's repair record but keeps the row `unverified`.
    - **(e), `Edited = yes`:** `reject` records; everything else is exit 5, including an
      expense-to-expense destination edit with `s` (v4 carry-forward).
    - **Point 8 + G1:**
      - the group-aware rejection extends to every unresolved member, an omitted member
        included;
      - G1 is the step-4 override that (O) exempts, and R4 says so where it states G1;
      - a `create`/`confirm`/`match` on a member in the same file → exit 5;
      - cases F1 (exit 0, every member `rejected` with a new revision and its claim
        released) and F2 (exit 3), with the ledger byte-identical throughout.
    - **E4, inline:**
      - a reachable setup for `unverified`, modelled on the failed checks of
        `resolve --keep-current` (`0005:2213`), not on apply read-back (v5 decision 2);
      - its C141 analogue starts past a successful parse: one member `reject`, another
        `keep` with `Edited = yes` → exit 5, no staging change.
    - **Pre-marking `unverified` rows (v5 decision 8, v6 T5):**
      - extend #204's pre-mark only to rows **not re-proposed** since their last
        approval (no memo or revision change); otherwise leave the line unmarked, so the
        reapproval is fresh (0005 §18.1 `:3093-3098`, §12 `:2637`);
      - a variant that is re-proposed before the review;
      - a `#` comment on each pre-marked `unverified` row saying that clearing the `m`
        records nothing;
      - **make C145's fresh reapproval reachable:** R4 states when the held line stays in
        `held_match` without a pre-mark, so that a hand-entered `m` decodes to the
        reapproval, and R5 states what the renderer writes there.
  - **(A) Amendments:**
    - A6's pointer: on an `unverified` row, R4 decides;
    - C13 rewritten from the interim case into a real case;
    - the interim Open question removed.
    - List each in `build-notes.md`.
  - **(P)**
    - `grep -ciE '#199|i199|#204|i204|#205|i205|next revision|later revision|interim' docs/design/specs/review-file/v1.md`
      prints `0`. On `main` it prints 8: seven deferrals (`v1.md:42, 360, 639, 747, 810,
      1196, 1308`) and the `[i199]` link definition (`:1333`). `interim` occurs nowhere on
      `main`.
    - The deferrals to this issue, as they stand on #203's folded base
      (`pdca-integration/main-r746277a58d04`, checked 2026-12-13), are: `:41-42` (R6's
      `unverified` half), `:726` (*Table format*'s "interim" note), `:955-956` (R6's
      `unverified` paragraph), `:1019-1021` (E4 and R6's cases), `:1696-1697` (the
      interim Open question) and the `[i205]` definition (`:1732`). #204 shifts these
      lines and removes their #204 halves, so Do finds them on BASE by their text and
      lists their BASE lines in `build-notes.md`. The R4 items (`main` `:357-360`,
      `:639`, `:1196`, `:1300-1311`) were settled by #203 and #204, so none reaches this
      child. If BASE has any other
      deferral to #205, Do stops and reports it in `build-notes.md` instead of settling
      unscoped R4 work.
    - The `[i205]` link definition goes once nothing cites it.
  - **(O)** No sentence this patch adds or amends states an outcome the table covers. The
    table agrees with every unamended #198, #203 or #204 rule and cites it **by rule ID**
    (R4, K1–K4, G1–G3, L1–L3, A-numbers), never by issue number, so (O) and (P) cannot
    conflict. The only
    overrides allowed are the file-level rules of precedence step 4 (G1 is one).
  - **(6)** `nox -s gate` passes, including `nox -s docs`. Links stay links.
  - **(7)** Every fixture is visibly synthetic.
  - **(8)**
    `python3 -I results/issue_198/check-0005-anchors.py <target>/docs/design/specs/review-file/v1.md <target>/docs/design/proposals/draft/0005-beancount-ledger.md`
    exits 0. 0005 is cited by section anchor only.
  - **(5)** No R6 text restates the row format, statuses in general, the header or the
    stale-review refusal. R6-`unverified` is at most one introductory paragraph that points
    to the rows.
  - **(C)** R1, R2, R3, R5, R6-FX/no-create, *Conventions*, every case on BASE except
    C13, the table rows outside (R) and the file-level rules G2/G3 are unchanged, with
    two named exceptions: (A), and the R4/R5 prose that (S3)'s pre-mark item needs:
    - R4's pre-marking rule (#204's text) gains the `unverified` extension, its `#`
      comment, the not-re-proposed condition, and the sentence that keeps the held line
      in `held_match` without a pre-mark (C145's reachability);
    - R4's statement of G1 says G1 is the step-4 override;
    - R5 gains one sentence on what the renderer writes on that held, unmarked line.
    (R) checks the table rows mechanically. The prose exceptions are a reviewer check:
    `build-notes.md` lists each R4/R5 sentence changed, with its BASE line, and nothing
    else in R4/R5 changes.
- **Falsifiability:**
  - **Observed red (dry-run, 2026-12-13, on #203's folded base):** #204's (R) freezes
    every `unverified` cell, so these cells on #204's tree equal #203's. (K) exits 1 with
    5 of 9 pins failing. (R) with `--own Status=unverified` reports "owned cell still
    interim" (536 cells). Do re-observes both on BASE.
  - **Deterministic red → green:** (R) run on #204's accepted tree as both BASE and
    PATCHED exits 1, because the `unverified` cells are interim. `grep -c interim` on
    `v1.md` is positive there, so (P)'s grep is positive too, and (K) exits 1 (the
    interim `unverified` rows are `exit 5 — interim` where K4 needs `record`). The patch
    must take all of them to green.
  - **Green-only:** (T), (8) and `nox -s docs`.
  - **Left to judgement:** each owned cell the pins do not name, plus G1, E4 and the
    pre-mark rule, against 0005 §10.3, §10.4, §18.1 and §18.2.
  - C4-verify is UNVERIFIABLE (docs only).
- **Invariant to restore:** Every decision on an `unverified` row is staging-only and is
  never part of the write batch. An `x` rejects its S2 group's unresolved rows together,
  never one alone. A reapproval after a re-proposal is always a fresh act of the user,
  never a pre-filled default (0005 §10.3, §18.1, §18.2). Every cell outside `unverified`
  keeps its outcome.
- **Repo + branch target:** Ralphovi/autobook @ main (built on the base that folds
  #203's and #204's accepted results)
- **Depends on:** 203, 204
- **Ordering note:**
  - Last of three serial children of #199. Its pre-mark extension builds on #204's
    pre-mark, and its orphan rebind mirrors #204's repair.
  - Closing: closes its own issue; `Refs #199`, `Refs #126`. The harness closes #199 at
    cleanup once all children are closed.
  - Human follow-up, not Do's: re-point #32's and #197's dependency from #199 to this
    issue.
- **Surfaces:** data
- **Difficulty:** high. One file, but the change reaches R4, R5, R6, *Conformance* (E4)
  and *Open questions*.
- **Scope:**
  - **In scope:** `v1.md` only:
    - the `unverified` table rows;
    - G1 in the file-level rules;
    - R6's `unverified` paragraph;
    - E4;
    - the `unverified` pre-mark extension, its comment and C145's reachability, which
      includes the R4 and R5 prose sentences listed under (C);
    - A6's pointer;
    - cases C170–C199 and C210 onwards, C44–C48 and C13. C200–C209 are reserved for
      #204 (its re-plan v4, 2026-12-13);
    - the `unverified` `keep`/`omitted` row's carried-over clause "and an `applied`
      row is never booked again" (`:775` on #203's folded base; found on BASE by its text). It was written for the
      old combined `unverified`, `applied` row. Drop it when the `unverified` cells are
      rewritten (routed here by #204's v3 sign-off, decision 5);
    - Open question 26, and the removal of the interim question;
    - a `docs/design/specs/README.md` row edit, only if the status text changes.
  - **Out of scope:**
    - any cell outside (R);
    - `resolve`'s own semantics (0005 §10.4);
    - the writer part (#129);
    - `stable` (#197);
    - 0005, 0004 and the checker scripts;
    - code or tests in the target;
    - editing tracker issues.
- **Repro instruction:** On #204's accepted tree:
  - `check-table-ownership.py --diff v1.md v1.md --own Status=unverified` exits 1;
  - R6-`unverified` and E4 are deferrals to this issue.
- **External dependencies:** none (python3 and nox; both checkers are stdlib-only)
- **Test file:** none in the target (docs only; C4-verify UNVERIFIABLE).
  - Binding: `results/issue_199/check-decision-table.py` (T),
    `results/issue_199/check-table-ownership.py --diff` (R) and
    `results/issue_203/check-pinned-cells.py --pins-from results/issue_205/brief.md` (K),
    in the harness.
  - Do pastes all three outputs and the (P) grep into `build-notes.md`. Do never edits a
    pin or a script. A pin Do believes wrong against 0005 is reported there and left
    failing for the human.
- **Binding input (parent design):** the parent brief `results/issue_199/brief.md` (autobook-pdca harness), sections *Two stages*, *Precedence*, *Table format*, *Settled decisions*, *File-level rules*, *Permitted amendments*, as amended by its v5/v6 sign-off carry-forwards at the end. Where this brief and the parent differ, **this brief wins** (it carries the v6 sign-off's corrections and the split's ownership). The v6 table (`results/issue_199/iteration-v6/patch.diff`) is input to re-check cell by cell against 0005, never to paste. Case numbering across the split: #203 C116–C149 plus interim C13/C14; #204 C150–C169, C24–C34, rewrites C14; #205 C170 onwards, C44–C48, rewrites C13. After every child `grep -c "#199\|i199"` on `v1.md` is 0: a remaining deferral points at the sibling issue that owns it.
- **Citations expected:** 0005 lines on `main`:
  - §10.3: `:1640-1676` (the `unverified` staging-only decisions, the group-aware `x`,
    implicit withdrawal for `approved` rows only);
  - §10.4: `:2213` (`resolve --keep-current`) and `:2237-2240` (undo of a created row:
    how a write becomes verifiably gone);
  - §12: `:2637`;
  - §18.1: `:3093-3098` (fresh reapproval; `:3097-3098` is the "waits" sentence K4's
    create-with-`m` cell rests on);
  - §18.2: S2 groups.
  - The parent's v3 input material: `results/issue_199/sources/v1-draft-iteration-v3.md`
    (R6, E4).
- **Prior-art check (triage cycles):** As in #203. The v6 open items on pre-marking an
  `unverified` row (security advisory "medium", T5 C145) are this child's to close.
- **Disposition hint:** new-feature

Plan-review response (revision pass, 2026-12-13, on `plan-advisory-plan-reviewer.md`):
- (1) Tracker record: the brief stands. #205 has no comments, and its body is this brief as `split --accept` filed it. #199 has none either (`gh issue view`, 2026-12-13). The parent's binding inputs are harness files by design: Do runs in the harness, and they are named by path.
- (2) Base and dependency: fixed. `Depends on: 203, 204` now names #203 explicitly, not only through #204. BASE is defined inline as `$PDCA_VERIFY_BASE`, with no fallback, and a precondition that only `unverified` cells are interim on it. On `main` the red cannot be observed, by design. It is observed on the folded base, which the precondition guarantees.
- (3) (P) pulling in R4 work: fixed. (P) now names the three deferrals that reach this child (`:41-42` R6 half, `:747`, `:809-811`). The R4 items are settled by #203 (A5 map) and #204, and Do stops rather than settle any other deferral it finds.
- (4) K4 citation: fixed. The cell now rests on §18.1 `0005:3097-3098` ("waits until its write is verifiably gone"), with §10.4 `:2237-2240` as the check that makes it verifiable, and states why "waits" is a refusal at `decide`.
- (5) Judgement-heavy criterion: fixed in part. (P) is now one grep that includes "next revision" (it prints 8 on `main`). New (K) pins nine K4/(e) cells. G1, E4 and the pre-mark rule are rules, not cells, and stay with the reviewer.
- (6) R4/R5 prose outside the gates: fixed. (C) and *Scope* now list the R4/R5 sentences this child may change, and `build-notes.md` must list each one. Splitting the pre-mark/C145 work out is not possible without `--force` (depth 2), and it rests on the same `unverified` cells. NEEDS-HUMAN only if the human wants that split.
- (7) Kind vs Disposition hint: the brief stands. They are different fields. *Kind* describes the change. *Disposition hint* is the triage flag that routes Do: `new-feature` is not a close flag, so the bundle takes the full Do+Check band (template `brief.md.tpl:89`). All three children and #32 use the same pair.

Plan-review response (second revision pass, 2026-12-13, on the current `plan-advisory-plan-reviewer.md`):
- (1) #204 not yet accepted: the brief stands. `Depends on: 203, 204` puts this bundle in a later wave, and the precondition stops Do with no patch if #204 is not folded in. The red is now observed on #203's folded base, whose `unverified` cells #204's (R) freezes: (K) exits 1 (5/9) and (R) exits 1. BASE-only line numbers are now given on #203's base, and Do re-locates them by text.
- (2) K4 create with `m`: the pin stands, and the contested reading is now explicit in the brief (§18.1 specific vs §10.3 general). The spec opens an Open question on it. **NEEDS-HUMAN at sign-off:** confirm exit 5, or answer `iterate-plan` for "record and wait".
- (3) Tracker record: the brief stands, as in the first pass's response (1).
- (4) (P): fixed. `:1333` is named as the `[i199]` definition. (O) now cites by rule ID, never by issue number.
- (5) The two-part scope stands. The split would need `--force` at depth 2, and that is the human's call. It remains NEEDS-HUMAN at sign-off.

## Iteration 1 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 1): rebuilding for the implementation-level findings — C4 Verification (red→green) — Obtain the exact binding checker runs for downstream sign-off. The independent re-run passed all nine pins and found zero interim cells, but the named harness checkers and their outputs were absent (`brief.md:200`, `docs/design/specs/review-file/v1.md:840`).; C5 Causal adequacy — Require fresh consent after a gate-result re-proposal as well as a memo-driven one. The renderer trusts a surviving approval, and §7 can re-propose a row with a new revision without a memo change (`docs/design/specs/review-file/v1.md:1069`, `docs/design/specs/review-file/v1.md:1080`, `docs/design/proposals/draft/0005-beancount-ledger.md:1153`).; T5 Judgment — Make the conformance evidence reachable. C173 leaves `m` beside `x` and aborts in stage 1, and E4 puts an S2 units row in the same interrupted batch as the cash rows whose validation is a prerequisite (`docs/design/specs/review-file/v1.md:1874`, `docs/design/specs/review-file/v1.md:1489`, `docs/design/proposals/draft/0005-beancount-ledger.md:3424`).; **The pre-mark condition contradicts the brief, and the unedited E4 reapproves.** The brief's (S3) says: extend the pre-mark "only to rows **not re-proposed** since their last approval (**no memo or revision change**)". The patch carves revisions out instead, at `target/docs/design/specs/review-file/v1.md:1082-1084`: "The new revision that `resolve` gives a row it leaves `unverified` is no re-proposal". 0005 §10.4 increments the revision of every row it leaves `unverified` "so no old review can book it" (`0005:2229`). So on the brief's literal condition, no row coming straight out of a failed `resolve` is pre-marked. Only a row reapproved since that `resolve` would be.; **E4's group fixture contradicts itself.**; **The new R5 sentence conflicts with C188.** `v1.md:1173-1174` says that on an unverified row left unmarked, "the row is otherwise written as a pre-marked one". R4 (`v1.md:1074-1075`) makes the "clearing this m records nothing" comment part of writing a pre-marked `unverified` row. C188 (`v1.md:1889`) expects "no comment on clearing an `m`". Narrow the R5 sentence to the candidate-line marks (no `u`, `-` everywhere) so it cannot be read as requiring that comment.. Deferred, not addressed here: 11 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v1/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 2 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 2): rebuilding for the implementation-level findings — C4 Verification (red→green) — Obtain the four binding checker results for sign-off. The scripts and their output were absent from the review bundle. Independent checks went from 4/9 to 9/9 pins with zero interim outcomes, and the CI log records a full gate pass (`brief.md:13`, `brief.md:24`, `brief.md:122`, `docs/design/specs/review-file/v1.md:840`, `gate-logs/C4-ci.log:126`).; C5 Causal adequacy — Preserve existing `unrelated` judgments when saving a fresh unmarked review. R5 forces `-` on a row with a recorded match line, then treats the same `-` as withdrawal when the row was neither pre-marked nor recorded in the line-less held form (`docs/design/specs/review-file/v1.md:1090`, `docs/design/specs/review-file/v1.md:1178`, `docs/design/specs/review-file/v1.md:1188`).; T5 Judgment — Exercise G1 with an unresolved member absent from the review record. C47 deletes a line that U1 recorded, and E4 contains cash-side rows only, leaving the S2 group path unexercised (`docs/design/specs/review-file/v1.md:927`, `docs/design/specs/review-file/v1.md:1517`, `docs/design/specs/review-file/v1.md:1774`).; **A judged-unrelated `u` blocks the fresh reapproval that C145/C45 make reachable.** `v1.md:1178-1179` adds: "On an `unverified` row whose match line R4 records in `held_match` but leaves unmarked, that line carries `-` too, like every other line of the row." That only forces `-` on the held line. The base R5 rule at `v1.md:1170-1173` still writes `u` on any other candidate line that an unrelated judgement covers, and its `u`-suppression (`v1.md:1173-1177`) covers only rows R4 *pre-marks* or whose match it *holds* (the held form). An unverified row that is not pre-marked is neither.; **G1 contradicts itself on a member's `record`.**. Deferred, not addressed here: 9 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v2/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 3 — carry-forward (from the previous attempt)
- Sign-off rationale: Human rulings (binding for this rebuild; they supersede the brief where they conflict): - (C) exceptions ratified: G2's re-assertion check accepting `approved` or `unverified`, and the widened *Edited* definition, are allowed. - K4: `m` on an `unverified` create stays exit 5; the "record and wait" reading is rejected. - G1 cascade without a visible group note on unmarked rows: accepted as is; group visibility is out of scope. - Precondition: BASE = stack-base-tip 956a92c is accepted; the 112 `unverified x Match=repaired` cells that #204 made `unreachable` are not a stop condition. Fix exactly these, change nothing else in v1.md: 1. Abort `u` on the line `held_match` names for a `chosen`/`rebound` `unverified` row (mirror R1's rule for `search`); add a case. 2. E4/U1: show the row's own created entries as settlement evidence where 0005 §18.1 (`0005:3215-3222`) requires it; fix C187 and narrow the new Open question to non-settlement screens. 3. C194: give it a reachable setup (the units booking needs its identified cash side validated first, `0005:3424`). 4. C191: make the duplicate-match case keep Q33's coverage until `resolve` (or state the exception explicitly). 5. Conformance index: list C192-C194.
- Sign-off session carry-forward (captured live, before §9 flattened it):
  Human rulings (binding for this rebuild; they supersede the brief where they conflict):
  - (C) exceptions ratified: G2's re-assertion check accepting `approved` or `unverified`, and the widened *Edited* definition, are allowed.
  - K4: `m` on an `unverified` create stays exit 5; the "record and wait" reading is rejected.
  - G1 cascade without a visible group note on unmarked rows: accepted as is; group visibility is out of scope.
  - Precondition: BASE = stack-base-tip 956a92c is accepted; the 112 `unverified x Match=repaired` cells that #204 made `unreachable` are not a stop condition.
  Fix exactly these, change nothing else in v1.md:
  1. Abort `u` on the line `held_match` names for a `chosen`/`rebound` `unverified` row (mirror R1's rule for `search`); add a case.
  2. E4/U1: show the row's own created entries as settlement evidence where 0005 §18.1 (`0005:3215-3222`) requires it; fix C187 and narrow the new Open question to non-settlement screens.
  3. C194: give it a reachable setup (the units booking needs its identified cash side validated first, `0005:3424`).
  4. C191: make the duplicate-match case keep Q33's coverage until `resolve` (or state the exception explicitly).
  5. Conformance index: list C192-C194.
- Full previous attempt preserved in `iteration-v3/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 4 — carry-forward (from the previous attempt)
- Sign-off rationale: Slice too big: 3 rounds spent (size backstop tripped), and each round fixes its list but turns up new contradictions, all where pre-marking/fresh reapproval of `unverified` rows meets R5's judgement lines. Split it in Plan (`autobook-pdca split 205`, --force at depth 2): - Child A: decide the `unverified` cells, G1 group rejection, and E4. Mechanically green as of v4: (T) 0, (R) 0 problems, (K) 9/9, (8) 0 unresolved, (P) 0 (see checker-outputs.txt). Keep the v3 rulings: K4 create+`m` stays exit 5; BASE = stack-base-tip 956a92c (112 repaired cells are not a stop); G2/(C) exceptions ratified; G1 cascade accepted. - Child B: pre-marking `unverified` rows + C145 fresh reapproval + the R4/R5 rendering prose. Its brief must resolve the v4 findings up front: 1. 0005 §18.1 :3229 says a row with settlement evidence "is never pre-marked", but C193/C195 pre-mark such rows, and a saved default `m` can swap in new evidence without fresh consent. 2. C191/C192: an unchanged save still triggers R5's mandatory judgement move, but both cases expect nothing recorded. 3. The R2-shared-line paragraph covers any `unverified` row but contradicts R5/R1 for `search` rows. Scope it to chosen/rebound or widen R5/R1, and add a `search` case. 4. `u` on the line of an `unverified` create's own entry is legal and records the row's own booking as unrelated. Mirror the held-match abort and add a case. 5. C195's outcome covers an `x`-alone input its setup never lists. 6. C194's S2 group membership runs transitively through an `applied` row while 0005 :3492 defers S2 group rules. Decide whether to assert it or leave it open.
- Sign-off session carry-forward (captured live, before §9 flattened it):
  Slice too big: 3 rounds spent (size backstop tripped), and each round fixes its list but turns up new contradictions, all where pre-marking/fresh reapproval of `unverified` rows meets R5's judgement lines. Split it in Plan (`autobook-pdca split 205`, --force at depth 2):
  - Child A: decide the `unverified` cells, G1 group rejection, and E4. Mechanically green as of v4: (T) 0, (R) 0 problems, (K) 9/9, (8) 0 unresolved, (P) 0 (see checker-outputs.txt). Keep the v3 rulings: K4 create+`m` stays exit 5; BASE = stack-base-tip 956a92c (112 repaired cells are not a stop); G2/(C) exceptions ratified; G1 cascade accepted.
  - Child B: pre-marking `unverified` rows + C145 fresh reapproval + the R4/R5 rendering prose. Its brief must resolve the v4 findings up front:
    1. 0005 §18.1 :3229 says a row with settlement evidence "is never pre-marked", but C193/C195 pre-mark such rows, and a saved default `m` can swap in new evidence without fresh consent.
    2. C191/C192: an unchanged save still triggers R5's mandatory judgement move, but both cases expect nothing recorded.
    3. The R2-shared-line paragraph covers any `unverified` row but contradicts R5/R1 for `search` rows. Scope it to chosen/rebound or widen R5/R1, and add a `search` case.
    4. `u` on the line of an `unverified` create's own entry is legal and records the row's own booking as unrelated. Mirror the held-match abort and add a case.
    5. C195's outcome covers an `x`-alone input its setup never lists.
    6. C194's S2 group membership runs transitively through an `applied` row while 0005 :3492 defers S2 group rules. Decide whether to assert it or leave it open.
- Full previous attempt preserved in `iteration-v4/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).
