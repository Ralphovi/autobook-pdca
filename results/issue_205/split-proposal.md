<!-- pdca:split-proposal v1 -->
# Split proposal — issue 205

<!-- Each child is a COMPLETE brief, not a sketch. A filled Slug alone makes `state.state`
     classify the materialised file as PLANNED, so `pdca flow` skips Plan and sends it
     straight to Do — a child missing `Repo + branch target` then builds successfully and
     has nowhere to publish. Fill every field. -->

<!-- Delimiters are HTML comments, not headings, DELIBERATELY: each child body is a full
     draft brief and may contain arbitrary headings and fenced code blocks, so anything
     that could also appear inside a child cannot be its boundary. `pdca split --accept`
     parses these markers; keep them exactly as written. -->

## Why this slice is oversized

This split comes from #205's **own** scope, not from size inherited from #199. Its
`Depends on: 203, 204` and the sibling ordering fields do not drive it. The human ruled
on it at the v4 sign-off (`iteration-v4/SUMMARY.md` §9, Eduard Ralph, 2026-12-13): split in
Plan, at depth 2, with `--force`. The brief's *Re-plan v5* section records the decision and
the boundary. This proposal turns that boundary into two complete child briefs and adds no
new seam.

The evidence matches the ruling:

- Four Do/Check rounds (`iteration-v1` to `iteration-v4`) ran, and the size backstop
  tripped.
- The **decide side** has been mechanically green since v4: (T) 0, (R) 0 problems,
  (K) 9/9, (8) 0 unresolved, (P) 0 (`checker-outputs.txt`).
- Each round's new contradictions all came from one place: pre-marking and fresh
  reapproval of `unverified` rows, where they meet R5's judgement lines and R2's
  shared lines. The six v4 findings are all there.

Those are two outcomes, each shippable alone:

1. **What `decide` does with a decoded decision on an `unverified` row.** This covers the
   table cells, G1 and E4. A PR here removes every `interim` cell from the spec, and
   #32/#194 can implement the decide side.
2. **What `review-file` writes and records for an `unverified` row.** This covers the
   pre-mark, `held_match` without a pre-mark, the `-`/`u` rules, C145's fresh reapproval
   and the six v4 findings. Its PR closes the rendering half and changes no table outcome.

**The boundary test:**

- A case belongs to child-1 only if its input decodes the same whatever child-2
  decides. Those inputs are `a`, `s`, `x`, `?`, omitted rows, typed-over accounts, and
  `m` typed on a row whose offer admits `m` on any line (`1c3e5a`, offer `full`; `d3f1a8`;
  orphaned rows under offer `orphan`).
- An `m` whose decoding needs `held_match` for an `unverified` row is child-2's
  (`5e6f70` under `no_chosen_match`).

**How the v4 patch divides** (`iteration-v4/patch.diff` line numbers; input to re-check
against 0005, never to paste):

| v4 hunk (patch.diff lines) | Goes to |
|---|---|
| 5–15 (R6 intro deferral), 16–25 (precedence names G1), 27–47 (*Edited* widened; interim note removed) | child-1 |
| 49–77 (every `Status=unverified` table row) | child-1. The keep/omitted row cites §10.3 only and does not cite question 33, which is child-2's |
| 83–102 (G1) | child-1, **without** the C193/C194 references and the last sentence about a pre-marked `m` (G1's "a `create`, `confirm` or `match` … exits 5" already covers it) |
| 106–117 (G2 accepts `unverified`) | child-2 |
| 118–127 (`:999` deferral) | child-1 **re-points** it to child-2's issue; child-2 removes it |
| 128–135, 141–194 (*Pre-marking an `unverified` row*, the R2 shared-line paragraph), 199–212 (R5) | child-2 |
| 213–237 (R6 paragraph; *Conformance* case ranges) | child-1, with case ranges C44–C48 and C170–C186 |
| 238–326 (E4) | child-1 keeps U1 only, with row lines and the candidate lines its cases mark. U2 and the settlement-screen self-entry lines are child-2's |
| 330–371 (C13, C44–C48, C170–C186) | child-1. C45's `5e6f70` half, C46's U2 half and C177's `5e6f70` half go to child-2. C175 and C180, which used U2, are re-set on U1 with `m` typed on X |
| 372–380 (C187–C195) | child-2 |
| 388–403 (question 33), 426–439 (left-open: own entry outside the settlement screen) | child-2 |
| 404–412 (question 34), 420–425 (interim question removed), 447 and 455 (links) | child-1 |

**The ruling the human must confirm before `--accept`:** child-2 carries the six v4
findings, which the v4 §9 says must be resolved **in the brief, before Do**. The
materialised child-2 is PLANNED and goes straight to Do. So child-2's body below gives a
**proposed resolution for each**, grounded in 0005, and each one is marked *(to ratify)*.

- If the human disagrees with a resolution, they edit that bullet in this file before
  accepting.
- If they would rather settle the findings in an interactive Plan session, they can blank
  child-2's Slug after accepting.

I have checked resolutions 1 and 6 against 0005 text (`0005:3229-3230` and
`0005:1654-1656`/`:3492`). Resolutions 2–5 rest on v4's own text and the v4 review.

**Not proposed: a third child for finding 6.** Finding 6 (C194's S2 group reach) is
strictly a G1 question. Following the human's conditional, child-1 ships G1 with no S2
case, and finding 6 goes to child-2 as a case or an Open question that leaves G1's text
alone. Spending a third cycle on one case would be its own kind of oversizing. If the
human prefers child-1 to close it, the change is one bullet: move resolution 6 into
child-1's (S3).

## Wave sketch

The waves are **strictly serial: child-1, then child-2**, one child per wave.

- **child-1** (wave 1) builds on `stack-base-tip` (956a92c, which folds #203's and #204's
  accepted patches). That is the BASE the human ruled on at the v3 sign-off.
- **child-2** (wave 2) `Depends on: child-1`. It renders and decodes against child-1's
  table and G1. Its C145 reapproval resolves to child-1's `match`/`Same=yes` reapproval
  cell, and it removes the deferral sentences child-1 points at it. It cannot start
  before child-1's accepted result is folded.

Both edit only `docs/design/specs/review-file/v1.md`, so they could never share a wave in
any case. The dependency already keeps them apart. If a human ever drops child-2's
`Depends on`, they **must** add `Conflicts with: child-1` in its place.

**Cost of the order.** If child-1 merges alone, `main` has a complete decide side for
`unverified` rows. The spec also carries a few deferral sentences, all pointing at
child-2's issue, about what a review shows under an `unverified` row. Until child-2 lands,
nothing pre-marks an `unverified` row. That is the safe default (every reapproval is a
fresh typed act), and the spec stays `status: draft`.

**Shared contract (both children):**

- **Binding input.**
  - #205's brief: its sections are binding as amended by *Re-plan v5*, and the child's
    own brief wins where they differ.
  - The parent design `results/issue_199/brief.md`: *Two stages*, *Precedence*, *Table
    format*, *Settled decisions*, *File-level rules* and *Permitted amendments*, with its
    v5/v6 carry-forwards.
  - The v3 rulings, which still stand:
    - K4 create + `m` stays exit 5;
    - BASE = `stack-base-tip`, and the 112 `Match=repaired` cells are not a stop;
    - the widened *Edited* is ratified;
    - the G1 cascade without a visible group note is accepted.
- **Case numbering.** child-1 owns C13 (rewritten), C44–C48 and C170–C186. child-2 owns
  C187–C199 and C210 onwards. C200–C209 stay #204's.
- **Open questions.** They are appended in child order, so the numbers given here are
  relative.
- **Closing.** Each child closes its own issue, with `Refs #205`, `Refs #199` and
  `Refs #126`.
- **Human follow-up (not Do's).** Re-point #32's `[blocked-by: 205]` and #197's
  dependency to child-2's issue.

<!-- pdca:child child-1 -->
# docs(review-file): decide every `unverified` cell, G1 group rejection and E4

- **Slug:** review-file-unverified-decide-and-g1
- **Kind:** enhancement (design proposal content), documentation only
- **Defect / goal:** On #204's accepted tree, every `Status=unverified` cell of R4's decide
  table is interim. R6's `unverified` part, E4 and the S2 group rejection are deferrals to
  #205. #32 and #194 cannot tell what `a`, `m`, `s` or `x` does to an `unverified` row or
  its group.
  - **Goal:** decide every `unverified` cell (every decision on one is staging-only, never
    part of the write batch; 0005 §10.3). Also specify G1, the group-aware rejection, as
    the step-4 file-level rule; write R6's `unverified` paragraph; and add E4 with **one**
    review, U1.
  - What `review-file` writes and records on an `unverified` row's lines beyond the row
    line is **child-2's**. This child re-points the existing deferral of it to child-2's
    issue and does not settle it.
- **Success criterion:** In the patched tree (BASE plus this patch):
  - **Precondition, checked before any edit.**
    - BASE is `$PDCA_VERIFY_BASE` where the driver sets it, otherwise `stack-base-tip`
      (`956a92c`, `pdca-integrate: issue_204`). There is no fallback to `HEAD` or `main`.
    - `python3 -I results/issue_199/check-table-ownership.py --interim BASE --own Status=unverified`
      must report only the 112 `Status=unverified, Match=repaired` cells. Those are not a
      stop (v3 ruling).
    - Any other problem stops Do, which writes it in `build-notes.md` and produces no
      patch.
  - **(T)** `python3 -I results/issue_199/check-decision-table.py <target>/docs/design/specs/review-file/v1.md`
    exits 0.
  - **(R)** `python3 -I results/issue_199/check-table-ownership.py --diff BASE <target>/docs/design/specs/review-file/v1.md --own Status=unverified`
    exits 0, and `grep -c interim` on the table rows prints 0.
  - **(K)** From the harness root,
    `python3 -I results/issue_203/check-pinned-cells.py --pins-from results/issue_205/brief.md <target>/docs/design/specs/review-file/v1.md`
    exits 0. These are the nine pins of #205's brief, unchanged, and all nine are this
    child's.
  - **(S3) Settled cells and rules**, each with a case on an input that decodes without
    child-2. They follow #205's (S3) minus its pre-mark items:
    - **K4:**
      - a reapproval with `Same = yes` on a row that is not orphaned (it stays
        `unverified`);
      - orphaned under `Offer = other` with `confirm`/`match` → exit 5;
      - `reject` → G1;
      - `skip` → `no-op`;
      - `keep`/`omitted` → `no-op`, with the match kept (§10.3). This row cites §10.3
        only;
      - a create with `m` → exit 5. R4 states the §18.1-over-§10.3 reading and opens an
        Open question naming the "record and wait" alternative (v4's question 34);
      - `match`/`confirm` with `Same = no` on a row holding a match → exit 5;
      - the orphan rebind mirrors #204's repair, but the row stays `unverified`.
    - **(e), `Edited = yes`:** `reject` records; everything else is exit 5, including an
      expense-to-expense edit with `s`. The *Edited* column definition is widened for
      `unverified` rows, as ratified at v3.
    - **G1:**
      - The rejection reaches every unresolved row that `resolve` decides with it, an
        omitted one included. The S2 group is stated in §10.3's own words
        (`0005:1654-1656`). This child adds **no** S2 case (see child-2, finding 6).
      - G1 is the step-4 override that (O) exempts, and both the precedence sentence and
        G1 say so.
      - A `create`/`confirm`/`match` on a group member in the same file → exit 5. G1
        never lifts an `exit 5`.
      - Cases:
        - F1: exit 0, every member `rejected` with a new revision and its claim
          released;
        - F2: exit 3.
        - The ledger stays byte-identical in both.
    - **E4, U1 only:**
      - The reachable setup is the failed checks of `resolve --keep-current`
        (`0005:2213`, v5 decision 2).
      - U1 is given as written: every row line `?` and every line shown `-`.
      - The block shows row lines and the candidate lines this child's cases mark. A
        sentence says that what else a review shows under an `unverified` row is
        child-2's.
      - The C141 analogue: one member `reject`, another `keep` with `Edited = yes` →
        exit 5, with no staging change.
  - **(A) Amendments:**
    - A6's pointer: on an `unverified` row, R4 decides;
    - C13 is rewritten as a real case;
    - the interim Open question is removed;
    - the carried-over clause "and an `applied` row is never booked again" is dropped
      (found on BASE by its text).
    - `build-notes.md` lists each amendment.
  - **(P)**
    `grep -ciE '#199|i199|#204|i204|#205|i205|next revision|later revision|interim' docs/design/specs/review-file/v1.md`
    prints `0`.
    - References to **child-2's issue** may appear in only three places:
      - R4's pre-mark deferral sentence (BASE `:999`, "whether it pre-marks an
        `unverified` row …"), re-pointed;
      - C13's parenthetical "what else it shows …";
      - E4's note on the block.
    - Plus its link definition.
    - `build-notes.md` lists each with its line. If BASE has any other deferral to #205,
      Do stops and reports it.
  - **(O)** No sentence this patch adds states an outcome the table covers. Every
    unamended #198, #203 or #204 rule is cited by rule ID, never by issue number. The only
    override is the step-4 file-level rule G1.
  - **(C) Unchanged:**
    - R1, R2, R3, R5, R6-FX/no-create, *Conventions*, G2, G3, every BASE case except C13,
      and every table row outside (R).
    - The R4 prose changes only in the G1 statement, the precedence sentence naming G1,
      the *Edited* definition, the *Table format* interim note and the re-pointed `:999`
      deferral.
    - `build-notes.md` lists each changed sentence with its BASE line.
  - **(6)** `nox -s gate` passes, including `nox -s docs`.
  - **(7)** Every fixture is visibly synthetic.
  - **(8)** `python3 -I results/issue_198/check-0005-anchors.py <target>/docs/design/specs/review-file/v1.md <target>/docs/design/proposals/draft/0005-beancount-ledger.md`
    exits 0.
  - **(5)** R6-`unverified` is at most one introductory paragraph that points to the rows.
- **Falsifiability:**
  - **Red on BASE:**
    - (R) `--diff BASE BASE --own Status=unverified` exits 1 with "owned cell still
      interim" (448 problems, `checker-outputs.txt`);
    - (K) fails five of nine pins;
    - the (P) grep is positive.
  - **Green-only:** (T), (8) and `nox -s docs`.
  - **Left to judgement:** the owned cells the pins do not name, G1 and E4, against 0005
    §10.3, §10.4, §18.1 and §18.2.
  - C4-verify is UNVERIFIABLE (docs only).
- **Invariant to restore:** Every decision on an `unverified` row is staging-only and is
  never part of the write batch. An `x` rejects its group's unresolved rows together,
  never one alone. Every cell outside `unverified` keeps its outcome.
- **Repo + branch target:** Ralphovi/autobook @ main (built on `stack-base-tip` 956a92c,
  which folds #203's and #204's accepted patches)
- **Reproduction:** On #204's accepted tree:
  - `python3 -I results/issue_199/check-table-ownership.py --diff v1.md v1.md --own Status=unverified`
    exits 1 (owned cells still interim);
  - R6-`unverified` and E4 are deferrals to #205.
- **Scope (one logical fix) / out of scope:**
  - **In scope** (`v1.md` only):
    - the `Status=unverified` table rows;
    - the *Edited* definition;
    - G1 and the precedence sentence;
    - R6's `unverified` paragraph;
    - E4 (U1);
    - A6's pointer;
    - C13, C44–C48 and C170–C186;
    - the next free Open question (create + `m`);
    - removal of the interim question, the `:775` clause and every `interim`;
    - re-pointing the rendering deferrals to child-2's issue;
    - the `[s182]` link if G1 cites §18.2;
    - a `docs/design/specs/README.md` row only if the status text changes.
  - **Out of scope:**
    - Everything child-2 owns:
      - the pre-mark of an `unverified` row;
      - `held_match` for one;
      - G2's re-assertion for `unverified`;
      - R5's `-`/`u` sentence;
      - the R2 shared-line paragraph;
      - U2;
      - C187 onwards;
      - question 33;
      - the "own entry outside the settlement screen" item;
      - any S2 group case.
    - Also out:
      - any cell outside (R);
      - `resolve`'s semantics (0005 §10.4);
      - #129, #197;
      - 0005, 0004 and the checker scripts;
      - code or tests in the target;
      - tracker edits.
- **External dependencies:** `nox`, `autobook-checkout`
- **Test file:** none in the target (docs only; C4-verify UNVERIFIABLE). The binding
  checks are in the harness:
  - `results/issue_199/check-decision-table.py` (T);
  - `results/issue_199/check-table-ownership.py --diff` (R);
  - `results/issue_203/check-pinned-cells.py --pins-from results/issue_205/brief.md` (K).
  - Do pastes all three outputs and the (P) grep into `build-notes.md`. Do never edits a
    pin or a script.
- **Input material:** `results/issue_205/iteration-v4/patch.diff`, the hunks this split
  proposal's table assigns to child-1, re-checked against 0005, never pasted;
  `results/issue_205/checker-outputs.txt`.
- **Citations expected:** 0005 §10.3 `:1640-1676`; §10.4 `:2213`, `:2237-2240`; §18.1
  `:3093-3098`; §18.2 (S2 groups).
- **Surfaces:** data
- **Difficulty:** high. One file, but it reaches R4, R6, *Conformance* (E4) and *Open
  questions*.
- **Disposition hint:** new-feature
<!-- pdca:end child-1 -->

<!-- pdca:child child-2 -->
# docs(review-file): render `unverified` rows: pre-mark, `held_match` and fresh reapproval

- **Slug:** review-file-unverified-rendering-and-premark
- **Kind:** enhancement (design proposal content), documentation only
- **Defect / goal:** After child-1, the decide side for `unverified` rows is complete. But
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
    (0005 §10.3, §18.1 `:3093-3098`, §12 `:2637`).
- **Resolutions of the v4 findings (binding for Do; proposed by the splitter, *to ratify*
  by the human before `--accept`):**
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
     judgement (§10.3: the row keeps its state until `resolve`). The cases keep
     "nothing recorded". If the human prefers that the move is mandatory, the cases
     must expect it instead, and the human edits this bullet.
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
     - G1's text (child-1's) is unchanged.
- **Success criterion:** In the patched tree (child-1's accepted tree plus this patch):
  - **Precondition.** BASE is `$PDCA_VERIFY_BASE` where the driver sets it, otherwise the
    folded tree that carries child-1's accepted patch. On BASE, (T), (K) and
    `check-table-ownership.py --diff BASE BASE --own Status=unverified` all exit 0.
    Otherwise Do stops and reports.
  - **(T)** `check-decision-table.py` exits 0, and **(K)** the nine pins of
    `results/issue_205/brief.md` still exit 0.
  - **(R) No outcome changes (mechanical freeze).** Both
    `python3 -I results/issue_199/check-table-ownership.py --diff BASE <target>/docs/design/specs/review-file/v1.md --own Status=unverified`
    and the same command with `--own Status=pending` exit 0. The owned sets are disjoint,
    so together they freeze every cell's *Outcome* (dry-run 2026-12-14: on `956a92c`
    against itself both exit 0; against BASE + `iteration-v4/patch.diff` the `pending`
    run exits 1 with 448 changed cells). Only the *Cases* column may gain case IDs;
    `build-notes.md` lists each row touched.
  - **(S) Settled rules**, each with a case:
    - **The pre-mark condition.** An `m` is pre-marked only where all of these hold:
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
    - The cases that child-1 left: C45's and C177's `5e6f70` halves, and C46's U2 half.
    - Finding 6 is settled per resolution 6.
  - **(P)** The (P) grep of child-1, **extended with child-2's own issue number and
    `i<that number>`**, prints `0`. No deferral to this issue survives, and its link
    definition goes.
  - **(O)** No sentence this patch adds states an outcome the table covers. Rules are
    cited by rule ID. No file-level override is added.
  - **(C) Unchanged:**
    - R1, R3, R6, *Conventions*, G1, G3, every table *Outcome*, and every BASE case
      (except where (S) re-sets a v4-derived case).
    - The prose that changes is limited to: R4 *Pre-marking an `unverified` row*, G2's
      re-assertion sentence, the R5 sentences on `-`/`u` under an `unverified` row and
      resolution 2's sentence, the R2 shared-line paragraph, the removal
      of child-1's deferral sentences, E4's U2 block, and the Open questions (v4's
      question 33, the "own entry outside the settlement screen" item, and resolution 6's
      question).
    - `build-notes.md` lists each changed sentence with its BASE line.
  - **(6)** `nox -s gate` passes, including `nox -s docs`. **(7)** Every fixture is
    visibly synthetic. **(8)** `check-0005-anchors.py` exits 0.
- **Falsifiability:**
  - **Red on BASE:**
    - the (P) grep for child-2's issue number is positive (child-1's re-pointed
      deferrals);
    - `5e6f70`'s reapproval has no specified rendering, so U1 with `m` typed on M's line
      has no decoding: under `no_chosen_match` `m` is legal only on the line `held_match`
      names, and BASE records none for it.
  - **Green-only:** (T), (K), (R), (8) and `nox -s docs`.
  - **Left to judgement:** the pre-mark condition, the six resolutions and the `u`-aborts,
    against 0005 §10.3, §10.4, §12, §18.1 and §18.2.
  - C4-verify is UNVERIFIABLE.
- **Invariant to restore:** A reapproval after a re-proposal, or over settlement
  evidence, is always a fresh typed act of the user, never a pre-filled default. No
  decision on an `unverified` row reaches the write batch. No table outcome changes.
- **Repo + branch target:** Ralphovi/autobook @ main (built on the base that folds
  child-1's accepted result)
- **Reproduction:** On child-1's accepted tree, `grep -n '<child-2 issue>' docs/design/specs/review-file/v1.md`
  shows the rendering deferrals. E4 has no U2. No case decodes `m` on `5e6f70`'s held line.
- **Scope (one logical fix) / out of scope:**
  - **In scope:** `v1.md` only:
    - R4 *Pre-marking an `unverified` row*;
    - G2's re-assertion sentence;
    - the R5 sentences on `-`/`u` under an `unverified` row and resolution 2's sentence;
    - the R2 shared-line paragraph (scoped);
    - E4's U2 and its variants;
    - cases C187–C199, then C210 onwards;
    - Open questions as listed under (C);
    - removal of child-1's deferrals and this issue's link.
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
  checks are the same harness scripts as child-1: (T), (R) and (K). Do pastes their
  outputs and the (P) grep into `build-notes.md`.
- **Input material:** the hunks of `results/issue_205/iteration-v4/patch.diff` that this
  split proposal's table assigns to child-2, re-checked against 0005 and the six
  resolutions, never pasted; `iteration-v4/check-review.md` and
  `iteration-v4/check-advisory-*.md` for the findings' full text.
- **Citations expected:**
  - 0005 §10.3 `:1640-1676`;
  - §12 `:2637`;
  - §18.1 `:3093-3098` (fresh reapproval) and `:3229-3230` (never pre-marked with
    evidence);
  - §18.2 `:3492` (S2 `resolve` rules deferred).
- **Surfaces:** data
- **Difficulty:** high. Every v4 contradiction sat here, and it touches R2, R4, R5,
  *Conformance* and *Open questions*.
- **Disposition hint:** new-feature
- **Depends on:** child-1
<!-- pdca:end child-2 -->
