# docs(review-file): render `unverified` rows: pre-mark, `held_match` and fresh reapproval

- **Slug:** review-file-unverified-rendering-and-premark
- **Kind:** enhancement (design proposal content), documentation only
- **Defect / goal:** After #210, the decide side for `unverified` rows is complete. But
  the spec still defers to this issue what `review-file` writes and records on an
  `unverified` row's lines beyond the row line. The deferrals are R4's pre-mark sentence,
  C13's parenthetical and E4's note. So:
  - C145's fresh reapproval is unreachable for a row whose offer admits `m` only on the
    held line (`5e6f70`, `no_chosen_match`);
  - #32 cannot render such a row;
  - #194 cannot decode its `m`.
  - **Goal:** specify *Pre-marking an `unverified` row*:
    - the `?` row line;
    - the not-re-proposed condition;
    - `held_match` recorded without a pre-mark;
    - the `#` comment;
    - G2's re-assertion accepting `unverified`;
    - the R5 sentence on `-`/`u`;
    - the R2 shared-line paragraph;
    - the `u`-abort on the held line;
    - E4's U2.
  - Do all of this **with the six v4 findings resolved as below**, so that a reapproval
    after a re-proposal is always a fresh act of the user, never a saved default
    (0005 §10.3, §18.1 `:3093-3098`).
  - The `m` pre-mark itself is not new here. It extends #204's R4 *Pre-marking on a
    re-review* (BASE `956a92c` `v1.md:988-1004`, which pre-marks `m` on an `approved`
    `chosen`/`rebound` row's match line). That rule cites 0005 §12, whose `:2637` gives
    only the default (passed rows `a`, "everything else is `?`"). 0005 has no rule that
    pre-marks an `m` on an `unverified` row. So extending the pre-mark to `unverified`
    rows is a design choice, and it is listed under *Left to judgement*.
- **Resolutions of the v4 findings (binding for Do).** The splitter proposed them in
  `results/issue_205/split-proposal.md`, and that file asks the human to edit any
  resolution they disagree with before `--accept`. The split was accepted with them
  unedited, so they stand as ratified. A change now is an `iterate-plan`.
  1. **Settlement evidence (`0005:3229-3230`).** "While there are any [settlement-evidence
     entries], the row is never pre-marked."
     - The pre-mark condition gains a second clause: the row's settlement evidence set
       is empty.
     - A row with evidence is rendered on the unmarked path: `held_match` recorded, `-`
       on every line, no `u`. Every reapproval of it is a typed `m`.
     - v4's C193 and C195 setups no longer pre-mark. A case shows a not-re-proposed row
       **with** evidence left unmarked.
  2. **C191/C192, an unchanged save.** R5 states in one sentence that, under an
     `unverified` row whose match line `held_match` names, an unchanged save makes no
     judgement move and records nothing: a `-` written by `review-file` ends no
     judgement (§10.3: the row keeps its state until `resolve`). C191 and C192 expect
     "nothing recorded" for an unchanged save. No case expects a judgement move.
  3. **The R2 shared-line paragraph.** Scope it to `chosen`/`rebound` matches. A `search`
     row is decided by R1/R5 as on any row. Add a case for a `search` `unverified` row
     whose match shares a line with an identical entry.
  4. **`u` on an `unverified` create's own entry.** Mirror the held-match abort: `u` on the
     line of the entry the row itself wrote aborts (stage 2, under the writer lock, by the
     row's `applied_entry`/own write). Add a case.
  5. **C195's `x`-alone input.** List it in the setup (after the case is re-set per
     resolution 1).
  6. **S2 membership through an `applied` row (C194; `0005:3492` defers the S2 `resolve`
     rules).**
     - Leave it open. Add an Open question saying that whether G1's reach runs through
       an `applied` row of an S2 group waits on §18.2's proposal.
     - Add no case asserting transitive membership.
     - G1's text (#210's) is unchanged.
- **Success criterion:** In the patched tree (#210's accepted tree plus this patch):
  - **Precondition.** BASE is `$PDCA_VERIFY_BASE` where the driver sets it, otherwise the
    folded tree that carries #210's accepted patch. The driver exports that branch as
    `$PDCA_VERIFY_BASE` for this wave-2 bundle. `956a92c` is **not** this BASE: it is
    #210's BASE and has no #210 text. On BASE, (T), (K) and
    `check-table-ownership.py --diff BASE BASE --own Status=unverified` all exit 0, and
    `grep -c '#211' v1.md` is positive (#210's re-pointed deferrals). Otherwise, including
    when #210 is not yet accepted, Do stops and reports and produces no patch.
  - **(T)** `check-decision-table.py` exits 0, and **(K)** the nine pins of
    `results/issue_205/brief.md` still exit 0.
  - **(R) No outcome changes (mechanical freeze).** Both
    `python3 -I results/issue_199/check-table-ownership.py --diff BASE <target>/docs/design/specs/review-file/v1.md --own Status=unverified`
    and the same command with `--own Status=pending` exit 0.
    - Why two runs cover every cell: in `--diff` mode the script requires every cell that
      is **not** owned to keep its *Outcome* from BASE to PATCHED
      (`results/issue_199/check-table-ownership.py:15`, `:121`). So the
      `Status=unverified` run freezes every cell of every other status (`pending`,
      `approved`, `applied`, `rejected`, …). The `Status=pending` run freezes every
      `unverified` cell. Between them, every cell's *Outcome* is frozen.
    - Dry-run 2026-12-14 on `956a92c` against itself: the `pending` run exits 0 (3360
      cells, 560 owned, 0 problems). The `unverified` run exits 1 with 448 "owned cell
      still interim" problems, because `956a92c` predates #210. On #210's accepted tree,
      the precondition requires it to exit 0.
    - Only the *Cases* column may gain case IDs; `build-notes.md` lists each row
      touched.
  - **(S) Settled rules**, each with a case:
    - **The pre-mark condition.** These three clauses are **added to** every exclusion that
      already stops a pre-mark. They replace none of them. Those exclusions are R4's own
      exclusions (orphaned claim, a `search` match, an `applied` row; BASE `:994-998`) and
      0005's never-pre-mark rules: a trade rule with `auto: false` (`0005:3062-3064`),
      "trade rule conflicts" (`:3065-3067`), "possible FX leg" (`:1215`), a
      multi-currency source account (`:1252-1253`) and trade-screen ambiguity (`:3144-3145`,
      `:3172`). R4 says so in one sentence. An `m` is pre-marked only where all of these
      hold:
      - the row has not been re-proposed since its last approval (same revision as the
        review record holding the approval; §10.3, §18.1, §7, §10.4);
      - its claim is not orphaned;
      - its settlement evidence set is empty (resolution 1).
    - The `#` comment above a pre-marked row says that clearing the `m` records nothing.
    - **Without a pre-mark:**
      - `held_match` names the match line with `chosen`/`rebound`;
      - `-` is written on every line, with no `u`;
      - a hand-typed `m` there decodes as a `match` with `Same = yes`, i.e. C145's fresh
        reapproval (on `5e6f70`, `no_chosen_match`);
      - R5 states what the renderer writes on that line.
    - **G2** accepts a re-asserted `match` on a row still `approved` **or `unverified`**.
    - **`u` aborts:**
      - on the held line (stage 2);
      - on the R2 shared line for `chosen`/`rebound` (resolution 3);
      - on the create's own entry (resolution 4).
    - **E4's U2:**
      - U2 is written after U1 is saved with `m` typed on M's and X's lines;
      - a re-proposed variant leaves its row unmarked;
      - a variant with settlement evidence leaves its row unmarked.
    - The cases that #210 left: C45's and C177's `5e6f70` halves, and C46's U2 half.
    - Finding 6 is settled per resolution 6.
  - **(P)**
    `grep -ciE '#199|i199|#204|i204|#205|i205|#211|i211|next revision|later revision|interim' docs/design/specs/review-file/v1.md`
    prints `0`. That is #210's (P) command with `#211|i211` added. No deferral to this
    issue survives, and its link definition goes.
  - **(O)** No sentence this patch adds states an outcome the table covers. Rules are
    cited by rule ID. No file-level override is added.
  - **(C) Unchanged:**
    - R1, R3, R6, *Conventions*, G1, G3, every table *Outcome*, and every BASE case
      (except where (S) re-sets a v4-derived case).
    - The prose that changes is limited to: R4 *Pre-marking an `unverified` row*, G2's
      re-assertion sentence, the R5 sentences on `-`/`u` under an `unverified` row and
      resolution 2's sentence, the R2 shared-line paragraph, the removal
      of #210's deferral sentences, E4's U2 block, and the Open questions (v4's
      question 33, the "own entry outside the settlement screen" item, and resolution 6's
      question).
    - `build-notes.md` lists each changed sentence with its BASE line.
  - **(6)** `nox -s gate` passes, including `nox -s docs`. **(7)** Every fixture is
    visibly synthetic. **(8)** `check-0005-anchors.py` exits 0.
- **Falsifiability:**
  - **Red on BASE:**
    - the (P) grep for `#211` is positive (#210's re-pointed
      deferrals);
    - `5e6f70`'s reapproval has no specified rendering, so U1 with `m` typed on M's line
      has no decoding: under `no_chosen_match` `m` is legal only on the line `held_match`
      names, and BASE records none for it.
  - **Green-only:** (T), (K), (R), (8) and `nox -s docs`.
  - **Left to judgement:** the pre-mark condition, the extension of the `m` pre-mark to
    `unverified` rows (no 0005 rule grants it; see *Defect / goal*), the six resolutions
    and the `u`-aborts, against 0005 §10.3, §10.4, §12, §18.1 and §18.2. This is the core
    deliverable. The only mechanical red→green is (P). The reviewer and the human at
    sign-off carry the rest.
  - C4-verify is UNVERIFIABLE.
- **Invariant to restore:** A reapproval after a re-proposal, or over settlement
  evidence, is always a fresh typed act of the user, never a pre-filled default. No
  decision on an `unverified` row reaches the write batch. No table outcome changes.
- **Repo + branch target:** Ralphovi/autobook @ main (built on the base that folds
  #210's accepted result)
- **Reproduction:** On #210's accepted tree, `grep -n '#211\|i211' docs/design/specs/review-file/v1.md`
  shows the rendering deferrals. E4 has no U2. No case decodes `m` on `5e6f70`'s held line.
- **Scope (one logical fix) / out of scope:**
  - **In scope:** `v1.md` only:
    - R4 *Pre-marking an `unverified` row*;
    - G2's re-assertion sentence;
    - the R5 sentences on `-`/`u` under an `unverified` row and resolution 2's sentence;
    - the R2 shared-line paragraph (scoped). It is new with this patch: the split
      proposal gives v4's hunk to child-2, and #210 lists it as out of scope. Resolution 3
      sets the reach of new text, not of an existing rule;
    - E4's U2 and its variants;
    - cases C187–C199, then C210 onwards. None of these is on BASE: `956a92c` has no
      C170–C199, #210 adds C170–C186, and C200–C209 are #204's. So C187–C199 are written
      new from v4's child-2 hunks, as re-set by the resolutions. No accepted case of
      #210's is edited;
    - Open questions as listed under (C);
    - removal of #210's deferrals and this issue's link.
  - **Out of scope:**
    - every table *Outcome*;
    - G1's text;
    - K4 and (e) semantics;
    - `resolve` (0005 §10.4);
    - the §18.2 S2 rules themselves;
    - #129, #197;
    - 0005, 0004 and the checker scripts;
    - code or tests in the target;
    - tracker edits.
- **External dependencies:** `nox`, `autobook-checkout`
- **Test file:** none in the target (docs only; C4-verify UNVERIFIABLE). The binding
  checks are the same harness scripts as #210: (T), (R) and (K). Do pastes their
  outputs and the (P) grep into `build-notes.md`.
- **Input material:** the hunks of `results/issue_205/iteration-v4/patch.diff` that this
  split proposal's table assigns to child-2 (#211), re-checked against 0005 and the six
  resolutions, never pasted; `iteration-v4/check-review.md` and
  `iteration-v4/check-advisory-*.md` for the findings' full text.
- **Citations expected:**
  - 0005 §10.3 `:1640-1676`;
  - BASE R4 *Pre-marking on a re-review* (`v1.md:988-1004` at `956a92c`), the rule the
    `unverified` pre-mark extends;
  - §12 `:2637` (default `?` only);
  - the never-pre-mark rules `:1215`, `:1252-1253`, `:3062-3067`, `:3144-3145`, `:3172`;
  - §18.1 `:3093-3098` (fresh reapproval) and `:3229-3230` (never pre-marked with
    evidence);
  - §18.2 `:3492` (S2 `resolve` rules deferred).
- **Surfaces:** data
- **Difficulty:** high. Every v4 contradiction sat here, and it touches R2, R4, R5,
  *Conformance* and *Open questions*.
- **Disposition hint:** new-feature
- **Depends on:** 210
- **Ordering note:** Wave 2 of #205's split; builds on #210's accepted result (both edit only `v1.md`). Closing: closes #211; `Refs #205`, `Refs #199`, `Refs #126`. Human follow-up, not Do's: re-point #32's and #197's dependency to #211.

- **Plan-review response:**
  - (1) Prerequisite: stands. This is wave 2 (`Depends on: 210`), so the driver builds it
    on the folded branch that carries #210, and the reviewer read `main`. The
    precondition now says what happens if #210 is not accepted, and that `956a92c` is not
    this BASE.
  - (2) Ratification: revised. The resolutions were ratified by accepting the split
    unedited. Resolution 2 no longer leaves an alternative open, so C191/C192 have a
    defined expected result.
  - (3) (P): revised. The literal command is now in the brief.
  - (4) (R) coverage: revised. The brief now states the `--own` semantics
    (`check-table-ownership.py:15`, `:121`). The wrong "both exit 0 on `956a92c`" dry-run
    claim is corrected.
  - (5) Pre-mark exclusions: revised. The clauses are additive, and 0005's
    never-pre-mark rules are cited.
  - (6) §12 citation: revised. The pre-mark is traced to #204's R4 rule, and its
    extension to `unverified` rows is listed under judgement.
  - (7) Scope: revised to say that C187–C199 and the R2 paragraph are new with this
    patch. No #210 text is edited, so there is nothing to split out.

## Iteration 1 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 1): rebuilding for the implementation-level findings — C4 Verification (red→green) — Confirm the brief’s nine-pins check (K) on the folded base and patched spec — its script or definition and result were absent from the bundle. The independent deferral check went 4→0, all 3,360 outcomes matched, and the frozen pytest verification reports that the docs patch ships no test (`brief.md:71`, `gate-logs/C4-verify.log:10`, `gate-logs/C4-ci.log:114`).; C5 Causal adequacy — Make the render and decode rules agree on which mark U2 writes and whether a typed `m` on U1’s unmarked held line is legal. The current text can suppress U2’s approval or cause #194 to refuse U1’s fresh reapproval (`docs/design/specs/review-file/v1.md:330`, `docs/design/specs/review-file/v1.md:550`, `docs/design/specs/review-file/v1.md:1160`, `docs/design/specs/review-file/v1.md:1272`, `docs/design/specs/review-file/v1.md:1665`).; v1.md:1142-1144 contradicts R3 *Empty is not none* (v1.md:687-693). The new pre-mark clause needs "its settlement evidence set is empty: the settlement screen, run for this review, holds no entry for it".; v1.md:1160-1164 adds a MUST that cannot always be met: "Unless the row's claim is orphaned or R2 shows the recorded entry on one line with an identical one … it MUST still record the line of the match in `held_match`". It assumes some line of kind `m` stands for the recorded entry alone.; v1.md:1272-1277 and v1.md:1307-1311 disagree with the base replacement rule (v1.md:1287-1297) for the shared-line case, where `held_match` is `null`.; v1.md:1191-1194 adds a stage-2 refusal ("`decide` judges it under the writer lock … as L2 judges a `u` on an orphaned row"). It is not in R4 *Order of the checks*, whose list of stage-2 checks reads as exhaustive (v1.md:719-722: "the decide table, the live checks L1, L2 and L3, and the file-level rules G1, G2 and G3"). Nor is it in *Live checks* (v1.md:889-926).. Deferred, not addressed here: 9 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v1/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 2 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 2): rebuilding for the implementation-level findings — C4 Verification (red→green) — Obtain the nine-pin check (K) for the folded base and patched spec before relying on all brief invariants. The deferral count went 4→0, all 3,360 table outcomes matched, and the frozen pytest gate reports that this docs bundle ships no test (`brief.md:71`, `gate-logs/C4-verify.log:10`).; C5 Causal adequacy — Limit R5's no-recording guarantee to unrelated judgements and saves carrying no row decision. Its blanket no-`u` sentence also covers a typed `m`, an unchanged pre-marked `m`, and `x` alone, suppressing the reapproval or rejection the table requires (`docs/design/specs/review-file/v1.md:1324`, `docs/design/specs/review-file/v1.md:850`, `docs/design/specs/review-file/v1.md:853`).; T5 Judgment — Complete the requested example coverage so decoder implementers can distinguish illegal `a` on `5e6f70` from its legal typed `m` and see C46's no-op cases with U2's pre-mark still present (`brief.md:117`, `docs/design/specs/review-file/v1.md:1905`, `docs/design/specs/review-file/v1.md:2036`, `docs/design/specs/review-file/v1.md:2056`).; **L4 is defined on inputs that cannot identify the row's own write.**. Deferred, not addressed here: 11 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v2/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 3 — carry-forward (from the previous attempt)
- Sign-off rationale: Replan against PR #216 (0005: the ledger leads, closes #214). #216 removes orphaned claims, rebinding (match_source = rebound) and released_entry; a matched entry the user edits sends its row back to pending, so it is never unverified. Revise the brief: (1) drop 'its claim is not orphaned' from the pre-mark condition and the orphaned-claim exclusion from R4's list; (2) replace chosen/rebound with chosen everywhere (held_match, resolution 3's R2 shared-line scope, the u-abort on the shared line); (3) re-take every 0005 line citation (1640-1676, 2637, 3093-3098, 3229-3230, 3492, 3062-3067, 1215, 1252-1253, 3144-3145, 3172) against the 0005 that carries #216 — the text is unchanged but has moved about 380-420 lines; (4) add Depends on #216 and #215 (spec drops orphan/rebind), or fold #215's v1.md cleanup into scope. Resolutions 1, 2, 4, 5 and 6 stand: #216 does not change unverified, resolve, settlement evidence or fresh reapproval.
- Full previous attempt preserved in `iteration-v3/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).
