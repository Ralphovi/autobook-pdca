# docs(review-file): render `unverified` rows: pre-mark, `held_match` and fresh reapproval

> Plan artifact, replanned (iteration 4) on the sign-off's iterate-plan. Replan against PR
> #216 (0005: the ledger leads): no orphaned claims, no rebinding, `match_source` is
> `search | chosen` only. Do reads ONLY this file.
>
> Line references are written as follows:
> - `0005:` means `docs/design/proposals/draft/0005-beancount-ledger.md` on `origin/main` at
>   `12f1bee`, which carries #216.
> - `v1.md:` means `docs/design/specs/review-file/v1.md` on that same commit. #215 (this
>   bundle's prerequisite) moves those lines on BASE, so Do re-takes them there.
> - **The anchor is authoritative, not the number.** Every line citation sits beside a rule
>   ID, heading or quoted sentence (R4 *Pre-marking on a re-review*, E4, C13, §10.3 *The file
>   must be the current review*, …). Where a number and its anchor disagree on BASE, Do
>   follows the anchor and records the BASE line in `build-notes.md`. The `0005:` lines were
>   re-checked on 2026-12-21: `results/issue_211/sources/0005-beancount-ledger.md` is
>   byte-identical to `origin/main@12f1bee`.
>
> Do reads this file. The harness paths under *Input material* are background that Do MAY
> open from the harness root. They are not needed: the resolutions and (S) below are binding
> and sufficient on their own.

- **Slug:** review-file-unverified-rendering-and-premark
- **Kind:** enhancement (design proposal content), documentation only
- **Defect / goal:** #210 is merged (`d7d05f5`), so the decide side for `unverified` rows is complete. But the spec still leaves it to this issue to say what `review-file` writes and records on an `unverified` row's lines beyond the row line. Three places defer to it:
  - R4's pre-mark sentence: "whether it pre-marks an `unverified` row comes with #211" (`v1.md:1082-1083`);
  - E4's note (`v1.md:1550`);
  - C13's parenthetical (`v1.md:1742`).

  As a result:
  - C145's fresh reapproval cannot be reached for a row whose offer admits `m` only on the held line (`5e6f70`, `no_chosen_match`);
  - the spec gives #32's renderer and #194's decoder nothing to implement for such a row.

  **Goal.** Specify *Pre-marking an `unverified` row*, covering:
  - the `?` row line;
  - the not-re-proposed condition;
  - `held_match` recorded without a pre-mark;
  - the `#` comment;
  - G2's re-assertion accepting `unverified`;
  - the R5 sentence on `-`/`u`;
  - the R2 shared-line paragraph;
  - the `u`-abort on the held line;
  - E4's U2.

  Do all of this **with the six v4 findings resolved as below**, so that a reapproval after a re-proposal is always a fresh act of the user, never a saved default (`0005:1712-1745`, `0005:3445-3450`).
  - **Not new: the `m` pre-mark itself.** It extends R4's *Pre-marking on a re-review* (`v1.md:1072-1083`), which pre-marks `m` on an `approved` row's chosen match. That rule cites 0005 §12, whose `0005:3018` gives only the default (passed rows `a`, "everything else is `?`"). 0005 has no rule that pre-marks an `m` on an `unverified` row, so extending the pre-mark to `unverified` rows is a design choice. It is listed under *Left to judgement*.
  - **After #215, the only match sources are `search` and `chosen`.** No claim is orphaned and nothing is rebound. Every rule below is written for `chosen` alone.
- **Resolutions of the v4 findings (binding for Do).** The splitter proposed them in `results/issue_205/split-proposal.md`, and the split was accepted with them unedited, so they stand as ratified. The iteration-3 sign-off re-affirmed resolutions 1, 2, 4, 5 and 6 and narrowed resolution 3 to `chosen`.
  1. **Settlement evidence (`0005:3578-3579`).** "While there are any [settlement-evidence entries], the row is never pre-marked."
     - The pre-mark condition gains the clause: the row's settlement evidence set is empty. The settlement screen, run for this review, holds no entry for it. This is R3's *Empty is not none*: no set recorded is not an empty set.
     - A row with evidence is rendered on the unmarked path: `held_match` recorded, `-` on every line, no `u`. Every reapproval of it is a typed `m`.
     - A case shows a not-re-proposed row **with** evidence left unmarked.
  2. **C191/C192, an unchanged save.** R5 says in one sentence that, under an `unverified` row whose match line `held_match` names, an unchanged save that carries **no row decision** makes no judgement move and records nothing. A `-` written by `review-file` ends no judgement (the row keeps its state until `resolve`, `0005:1743-1745`). The sentence is limited to unrelated judgements. A typed `m`, an unchanged pre-marked `m` and an `x` keep the outcome the table gives them, which was the iteration-2 finding. C191 and C192 expect "nothing recorded".
  3. **The R2 shared-line paragraph.** Scope it to `chosen` matches. A `search` row is decided by R1/R5 as on any row. Add a case for a `search` `unverified` row whose match shares a line with an identical entry, and carry it through a second render and an unchanged save after a valid `u` (iteration-3 T5).
  4. **`u` on an `unverified` create's own entry.** Mirror the held-match abort. `u` on the line of the entry the row itself wrote aborts. The abort is at stage 2, under the writer lock, identified by the row's `applied_entry` or own write. Add a case. Which stage-2 check this is must appear in R4 *Order of the checks* and *Live checks*, whose lists read as exhaustive (iteration-1 finding).
  5. **C195's `x`-alone input.** List it in the setup, after the case is re-set per resolution 1.
  6. **S2 membership through an `applied` row (C194; `0005:3836` defers the S2 `resolve` rules).**
     - Leave it open. Add an Open question saying that whether G1's reach runs through an `applied` row of an S2 group waits on §18.2's proposal.
     - Add no case asserting transitive membership.
     - G1's text is unchanged.
- **Success criterion:** In the patched tree (BASE plus this patch):
  - **Precondition.**
    - BASE is `$PDCA_VERIFY_BASE`, the wave's folded branch that carries #215's accepted patch on `main` (which already carries #210 and #216). `origin/main` alone is **not** this BASE.
    - On BASE, all of these hold:
      - (T) exits 0;
      - (K) exits 0;
      - `check-table-ownership.py --diff BASE BASE --own Status=unverified` exits 0;
      - #215's (P) command prints at most 3, and its (P2) command prints 0;
      - `grep -c '#211' v1.md` is positive.
    - If any of these fails, including when #215 is not accepted, Do stops, reports and produces no patch.
  - **(T)** `python3 -I results/issue_199/check-decision-table.py <v1.md>` exits 0.
  - **(K)** `python3 -I results/issue_203/check-pinned-cells.py --pins-from results/issue_211/brief.md <v1.md>` exits 0 with `11 pins, 0 failing`.
    - These are #205's nine pins restated for #215's tree. Cells with `rebound` or `Orphaned=yes` are `unreachable` there, so each pin is narrowed to the live cells.
    - The pin about `Orphaned=yes` is replaced by #215's removal pins, which this patch must keep green.
    - The 11 pins:
      - `pin: Status=unverified; Match=none,search,chosen; Orphaned=no; Offer=other; Edited=yes; Decision=reject => record`
      - `pin: Status=unverified; Match=none,search,chosen; Orphaned=no; Offer=other; Edited=yes; Decision=create,confirm,match,skip,keep => exit 5`
      - `pin: Status=unverified; Match=none,search,chosen; Orphaned=no; Offer=other; Edited=no; Decision=skip,keep,omitted => no-op`
      - `pin: Status=unverified; Match=none,search,chosen; Orphaned=no; Offer=other; Edited=no; Decision=reject => record`
      - `pin: Status=unverified; Match=search,chosen; Orphaned=no; Offer=other; Decision=confirm,match; Same=no; Edited=no => exit 5`
      - `pin: Status=unverified; Match=search,chosen; Orphaned=no; Offer=other; Decision=confirm,match; Same=yes; Edited=no => record`
      - `pin: Status=unverified; Match=none; Orphaned=no; Offer=other; Decision=match; Same=no; Edited=no => exit 5`
      - `pin: Status=unverified; Match=none; Orphaned=no; Offer=other; Decision=create; Same=yes; Edited=no => record`
      - `pin: Match=rebound,repaired => unreachable`
      - `pin: Orphaned=yes => unreachable`
      - `pin: Offer=orphan => unreachable`
  - **(R) No outcome changes (mechanical freeze).** Both of these exit 0:
    - `python3 -I results/issue_199/check-table-ownership.py --diff BASE <v1.md> --own Status=unverified`
    - the same command with `--own Status=pending`

    In `--diff` mode the script requires every cell that is **not** owned to keep its *Outcome* (`results/issue_199/check-table-ownership.py:15`, `:121`). So the `unverified` run freezes every cell of every other status, and the `pending` run freezes every `unverified` cell, including #215's `unreachable` ones. Together they freeze every cell's *Outcome*.

    Only the *Cases* column may gain case IDs. `build-notes.md` lists each row touched.
  - **(S) Settled rules**, each with a case:
    - **The pre-mark condition.** These clauses are **added to** every exclusion that already stops a pre-mark, and replace none of them:
      - R4's own exclusions: a `search` match, and an `applied` row (`v1.md:1081-1082`);
      - 0005's never-pre-mark rules: `0005:1206-1208`, `:1239-1240`, `:1275`, `:1312-1313`, `:1354-1355`, `:1416-1417`, `:3037-3038`, `:3414-3419`, `:3496-3497`, `:3517-3518`, `:3521`, `:3866-3867`.

      R4 says so in one sentence. An `m` is pre-marked on an `unverified` row only where both of these hold:
      - the row has not been re-proposed since its last approval, meaning it has the same revision as the review record holding the approval (`0005:1712-1721`, `0005:3445-3450`);
      - its settlement evidence set is empty (resolution 1).

      The orphaned-claim clause of earlier iterations is gone, because 0005 has no orphaned claim.
    - The `#` comment above a pre-marked row says that clearing the `m` records nothing.
    - **Without a pre-mark:**
      - `held_match` names the match line with `chosen`;
      - `-` is written on every line, with no `u`;
      - a hand-typed `m` there decodes as a `match` with `Same = yes`, i.e. C145's fresh reapproval (on `5e6f70`, `no_chosen_match`);
      - R5 states what the renderer writes on that line.

      The render rule (R4), the record contract (R3, `held_match`) and the decode rule (R1, where `m` is legal) must agree. An unchanged save and a typed `m` on U1's held line must each decode one way only (iteration-1 C5).
    - **G2** accepts a re-asserted `match` on a row still `approved` **or `unverified`**.
    - **`u` aborts:**
      - on the held line (stage 2);
      - on the R2 shared line for `chosen` (resolution 3);
      - on the create's own entry (resolution 4).
    - **E4's U2:**
      - U2 is written after U1 is saved with `m` typed on M's and X's lines;
      - a re-proposed variant leaves its row unmarked;
      - a variant with settlement evidence leaves its row unmarked.
    - The cases #210 left: C45's and C177's `5e6f70` halves, and C46's U2 half. Add a case that tells an illegal `a` on `5e6f70` from its legal typed `m` (iteration-2 T5).
    - Finding 6 is settled per resolution 6.
  - **(P)** Both of these hold:
    - `grep -ciE '#199|i199|#204|i204|#205|i205|#211|i211|next revision|later revision|interim' docs/design/specs/review-file/v1.md` prints `0`. That is #210's (P) command with `#211|i211` added. No deferral to this issue survives, and its link definition goes.
    - #215's (P) command still prints at most 3, so this patch reintroduces no orphan, rebind, repair or pause text:

      ```
      grep -iE 'orphan|rebound|rebind|repair|paus' <v1.md> | grep -vE '^\| Status \| Match \| Orphaned \|' | grep -vE '^\|[^|]*\|[^|]*\|[^|]*\|[^|]*\|[^|]*\|[^|]*\|[^|]*\| unreachable' | wc -l
      ```
    - #215's (P2) command still prints `0`:

      ```
      awk -F'|' '/^\|/ && $9 ~ /^ *unreachable/ && tolower($9) ~ /orphan|rebound|rebind|repair|paus/' <v1.md> | wc -l
      ```
  - **(D) The new cases exist (mechanical).** This command prints at least `6`:

    ```
    grep -cE '^\| C(18[7-9]|19[0-9]|21[0-9]) \|' <v1.md>
    ```

    It prints `0` on BASE: no case in this patch's reserve exists there. The v4 patch added 9. `build-notes.md` maps each new case ID to the (S) bullet or resolution it covers. These must each have their own case:
    - the not-re-proposed row with settlement evidence left unmarked (resolution 1);
    - the `search` shared-line row (resolution 3);
    - `u` on the create's own entry (resolution 4);
    - the `5e6f70` illegal `a` against the legal typed `m` (iteration-2 T5);
    - C191/C192 as an unchanged save (resolution 2);
    - C195's `x`-alone input (resolution 5).
  - **(O)** No sentence this patch adds states an outcome the table covers. Rules are cited by rule ID. No file-level override is added.
  - **(C) Unchanged:**
    - These stay as they are on BASE:
      - R1, R3, R6 and *Conventions*, except the R3 `held_match` sentence that (S) requires;
      - G1 and G3;
      - every table *Outcome*;
      - every BASE case, except where (S) re-sets a v4-derived case.
    - The prose that changes is limited to:
      - R4 *Pre-marking an `unverified` row* and its *Order of the checks* / *Live checks* entries (resolution 4);
      - G2's re-assertion sentence;
      - the R5 sentences on `-`/`u` under an `unverified` row, and resolution 2's sentence;
      - the R2 shared-line paragraph;
      - the removal of the #211 deferral sentences;
      - E4's U2 block;
      - *Conformance*'s case-range sentence;
      - the Open questions: v4's question 33, the "own entry outside the settlement screen" item, and resolution 6's question.
    - `build-notes.md` lists each changed sentence with its BASE line.
  - **(6)** `nox -s gate` passes, including `nox -s docs`.
  - **(7)** Every fixture is visibly synthetic.
  - **(8)** `python3 -I results/issue_198/check-0005-anchors.py <v1.md> <0005>` exits 0.
- **Falsifiability:**
  - **Red on BASE:**
    - the (P) deferral grep prints 4 (dry-run 2026-12-21 on `main`; #215 leaves the #211 deferrals in place);
    - `5e6f70`'s reapproval has no specified rendering, so U1 with `m` typed on M's line has no decoding. Under `no_chosen_match`, `m` is legal only on the line `held_match` names, and BASE records none for it.
    - (D) prints 0 on BASE.
  - **Green-only:** (T), (K), (R), (8) and `nox -s docs`.
    - The 8 live-cell pins of (K) pass on `main` today (dry-run 2026-12-21).
    - The 3 removal pins fail on `main` and pass only once #215 has landed. That is the precondition's job.
  - **Left to judgement:** the core deliverable, against `0005:1712-1745`, `:3018`, `:3445-3450`, `:3578-3579` and `:3836`:
    - the pre-mark condition;
    - extending the `m` pre-mark to `unverified` rows (no 0005 rule grants it; see *Defect / goal*);
    - the six resolutions;
    - the `u`-aborts.

    The mechanical red→greens are (P) (4 → 0) and (D) (0 → at least 6). Neither can tell whether a rule says the right thing. That part has no gate: the 12 never-pre-mark rules are cited in the spec by section link, not by line, so no grep can test that R4 adds to them. The reviewer and the human at sign-off carry it.
  - C4-verify is UNVERIFIABLE (docs-only patch).
- **Invariant to restore:**
  - A reapproval after a re-proposal, or over settlement evidence, is always a fresh typed act of the user, never a pre-filled default.
  - No decision on an `unverified` row reaches the write batch (`0005:1724-1735`).
  - No table outcome changes.
- **Repo + branch target:** Ralphovi/autobook @ main (built on the wave's folded branch that carries #215's accepted result)
- **Depends on:** 215
- **Ordering note:**
  - **Wave 1, after #215 (wave 0).** Both edit only `v1.md`, and #211 is written for the tree without orphan and rebind (the iteration-3 sign-off asked to add "Depends on #216 and #215"). #216 is merged on `main`. #210 is merged (`d7d05f5`), so it is no longer a scheduling prerequisite.
  - **#238** shares no file.
  - **Closing:** closes #211; `Refs #205`, `Refs #199`, `Refs #126`.
  - **Human follow-up, not Do's:** #32's renderer and #194's `decide` are implemented on `main`. Bringing the code up to these rules is a follow-up implementation issue.
- **Reproduction:** On BASE, `grep -n '#211\|i211' docs/design/specs/review-file/v1.md` shows the rendering deferrals (on `main`: `v1.md:1083`, `:1550`, `:1742`, `:2362`). E4 has no U2. No case decodes `m` on `5e6f70`'s held line.
- **Scope (one logical fix) / out of scope:**
  - **In scope:** `v1.md` only:
    - R4 *Pre-marking an `unverified` row*, with its *Order of the checks* and *Live checks* entries;
    - G2's re-assertion sentence;
    - the R5 sentences on `-`/`u` under an `unverified` row, and resolution 2's sentence;
    - the R2 shared-line paragraph, scoped to `chosen`. It is new with this patch: resolution 3 sets the reach of the new text, not of an existing rule;
    - E4's U2 and its variants;
    - cases **C187–C199, then C210–C219** (C220 onwards is #215's reserve). None of these is on BASE: #210 added C170–C186, and C200–C209 are on BASE already as #204's (the highest ID on `main` is C209; C187–C199 and C210–C219 have 0 occurrences, checked 2026-12-21). So they are written new from v4's child-2 hunks, as re-set by the resolutions and stripped of `rebound` and orphan. No accepted case is edited except for (S)'s additions to C45, C46 and C177;
    - the Open questions listed under (C);
    - *Conformance*'s case ranges;
    - removal of the #211 deferrals and this issue's link.
  - **Out of scope:**
    - every table *Outcome*;
    - G1's text;
    - K4 and (e) semantics;
    - `resolve` (0005 §10.4);
    - the §18.2 S2 rules themselves;
    - anything #215 removes, including re-introducing it;
    - 0005 §12 *A split the user writes*;
    - #129, #197;
    - 0005, 0004 and the checker scripts;
    - code or tests in the target;
    - tracker edits.
- **External dependencies:** `nox` `autobook-checkout`
- **Test file:** none in the target (docs only; C4-verify UNVERIFIABLE). The binding checks are the harness scripts (T), (K), (R), (P) and (8). `results/issue_211/run-checks.sh` runs the earlier set. Its (K) line still points at `results/issue_205/brief.md`, so Do runs (K) with `--pins-from results/issue_211/brief.md` as written above. Do pastes every output into `build-notes.md`.
- **Input material:**
  - the hunks of `results/issue_205/iteration-v4/patch.diff` that the split proposal assigns to child-2 (#211). Re-check them against 0005 on `main` and the six resolutions, and never paste them;
  - `iteration-v4/check-review.md` and `iteration-v4/check-advisory-*.md` for the findings' full text;
  - `results/issue_211/iteration-v1`…`v3` `check-review.md` for the implementation findings already raised. Do not reintroduce them.
- **Citations expected:**
  - §10.3 *The file must be the current review* and the `unverified` batch exclusion: `0005:1712-1745`;
  - §12 default `?` only: `0005:3018`;
  - §18.1 fresh reapproval: `0005:3445-3450`;
  - never pre-marked with evidence: `0005:3578-3579`;
  - §18.2 S2 `resolve` rules deferred: `0005:3836`;
  - the never-pre-mark rules listed under (S);
  - BASE R4 *Pre-marking on a re-review* (`v1.md:1072-1083` on `main`, moved by #215), the rule the `unverified` pre-mark extends.
- **Surfaces:** data
- **Difficulty:** high. Every v4 contradiction sat here, and it touches R2, R3 (`held_match`), R4, R5, *Conformance* and *Open questions*.
- **Disposition hint:** new-feature

- **Replan response (iteration 3 → 4, the sign-off's iterate-plan):**
  1. **The orphaned-claim clause is dropped.** It is gone from the pre-mark condition and from R4's exclusion list.
  2. **`chosen/rebound` becomes `chosen` throughout:** `held_match`, resolution 3's R2 scope, and the shared-line `u`-abort.
  3. **Every 0005 citation is re-taken on `main` (`12f1bee`, which carries #216).** Old → new:
     - `1640-1676` → `1712-1745`;
     - `2637` → `3018`;
     - `3093-3098` → `3445-3450`;
     - `3229-3230` → `3578-3579`;
     - `3492` → `3836`;
     - `1215` → `1275`;
     - `1252-1253` → `1312-1313`;
     - `3062-3067` → `3414-3419`;
     - `3144-3145` → `3496-3497`;
     - `3172` → `3521`.

     Never-pre-mark rules that the earlier list missed are added: `previous_split` (`:1416-1417`, new with #216), `:1206-1208`, `:1239-1240`, `:1354-1355`, `:3037-3038`, `:3517-3518` and `:3866-3867`.
  4. **`Depends on: 215`.** #215 is briefed in this batch as wave 0. #216 is merged, so it needs no scheduling field. The (K) pins are restated for #215's tree.

  The iteration-1 and iteration-2 implementation findings are folded into (S) and the resolutions where they constrain the rules:
  - R3 *Empty is not none*;
  - render/decode agreement;
  - R5's sentence limited to judgements;
  - the stage-2 check listed in *Order of the checks*;
  - the `5e6f70` `a`-vs-`m` case;
  - C194's second render.

Plan-review response (one pass, 2026-12-21, findings in `plan-advisory-plan-reviewer.md`):
- **#215 not yet accepted (1):** the brief stands. `Depends on: 215` puts this bundle in wave 1, built on the folded branch that carries #215's accepted result (`$PDCA_VERIFY_BASE`). The Precondition makes Do stop with no patch if that base lacks #215. **For the human:** this bundle still holds `stack-base` = `pdca-integration/main-r746277a58d04` and `stack-base-tip` = `3e494e1`, which is a stale integration merge from an earlier run (`pdca-integrate: issue_32`). The reviewer reviewed that tree, and it is not BASE. Confirm that the driver takes this run's wave base and not those files.
- **Line citations (2):** partly fixed. Re-checked on `origin/main@12f1bee`: the `0005:` lines cited (`1712`, `3018`, `3445`, `3578-3579`, `3836`) hold, and the bundled `sources/0005` is byte-identical to it. The reviewer's offsets come from `3e494e1`. The header now makes the anchor next to each number authoritative.
- **Input material outside the target (3):** fixed. Those paths are harness files and exist (`results/issue_205/split-proposal.md`, `iteration-v4/patch.diff`, `check-review.md`, `check-advisory-*.md`). The header now says they are optional background. The resolutions and (S) are binding on their own, so "never paste them" does not depend on reading them.
- **Scope and the pre-mark extension (4):** the brief stands, and the decision goes to the human. This bundle is a split child at depth 3 (`split-lineage.json`), so `split --accept` refuses it without the human's `--force`. The pre-mark is what #211 is for: the deferral sentences name it. **Cheaper cut, if the human rejects extending the `m` pre-mark at sign-off:** route it `iterate-plan` to an "unmarked path only" brief. Every `unverified` row is rendered without a pre-mark: `held_match` recorded, `-` on every line, and a typed `m` as the fresh reapproval. That drops the pre-mark condition, the `#` comment and resolution 1's evidence clause. Resolutions 2–6, G2, the `u`-aborts and E4's U2 stand unchanged, and the invariant still holds. The rest of (S) does **not** depend on the pre-mark.
- **(P) line numbers (5):** the brief stands. On `origin/main@12f1bee` the deferral grep prints 4, at `v1.md:1083`, `:1550`, `:1742` and `:2362`, as cited. All four are `#211`/`i211`, and `#199`/`#204`/`#205` have 0 hits. So 0 is reachable inside the stated scope. `:1081`/`:1548`/… is the stale `3e494e1` tree.
- **Mechanical coverage (6):** partly fixed. **(D)** now requires at least 6 new case rows in the reserve, each mapped to its (S) item, red 0 → green. #215's **(P2)** is carried as a guard. A grep for the 12 never-pre-mark citations is not added, because the spec cites 0005 by section link and not by line. That stays with judgement.
- **Case reservations (7):** the brief stands. It already says that C200–C209 are #204's, **on BASE**. Checked: the highest ID on `main` is C209, and C187–C199 and C210–C219 have 0 occurrences. The wording now says so explicitly.
