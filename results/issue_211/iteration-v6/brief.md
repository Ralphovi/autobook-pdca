# docs(review-file): render `unverified` rows: pre-mark, `held_match` and fresh reapproval

> Plan artifact, replanned (iteration 5) on 2026-12-24. #215 merged (PR #291), so this
> brief no longer depends on it and is built on `origin/main`. The design (the six resolutions,
> the pre-mark condition, the invariant) is the one the iteration-4 brief carried
> (`iteration-v4/brief.md`). What changed is the tree it lands on. Do reads ONLY this file.
>
> Line references are written as follows:
> - `0005:` means `docs/design/proposals/draft/0005-beancount-ledger.md` on `origin/main` at
>   `3e067b0`.
> - `v1.md:` means `docs/design/specs/review-file/v1.md` on that same commit.
> - **The anchor is authoritative, not the number.** Every line citation sits beside a rule
>   ID, heading or quoted sentence. Where a number and its anchor disagree on BASE, Do follows
>   the anchor and records the BASE line in `build-notes.md`. Every `0005:` line was mapped
>   from `12f1bee` to `3e067b0` on 2026-12-24: each range moved by +20 lines with its text
>   unchanged.
>
> The harness paths under *Input material* are background that Do MAY open from the harness
> root. They are not needed: the resolutions and (S) below are binding and sufficient on their
> own.

- **Slug:** review-file-unverified-rendering-and-premark
- **Kind:** enhancement (design proposal content), documentation only
- **Defect / goal:** The decide side for `unverified` rows is complete (#210), and #291 has removed orphaned claims, rebinding, L2, L3 and the pause. But the spec still leaves it to this issue to say what `review-file` writes and records on an `unverified` row's lines beyond the row line. Three places defer to it, plus the link definition:
  - R4 *Pre-marking on a re-review*: "whether it pre-marks an `unverified` row comes with #211" (`v1.md:1030-1032`);
  - E4's note: "What else a review shows under an `unverified` row is #211's" (`v1.md:2003-2004`);
  - C13's parenthetical: "what else it shows for an `unverified` row is #211's" (`v1.md:2192`);
  - the link `[i211]` (`v1.md:2803`).

  As a result:
  - there is no specified rendering for an `unverified` row whose offer admits `m` only on the line `held_match` names (offer `no_chosen_match`), so its fresh reapproval, a typed `m` on that line, cannot be reached;
  - the spec gives #32's renderer and #194's decoder nothing to implement for such a row.

  **Goal.** Specify *Pre-marking an `unverified` row*, covering:
  - the `?` row line;
  - the not-re-proposed condition;
  - `held_match` recorded without a pre-mark;
  - the `#` comment, placed in R12's order;
  - G2's re-assertion accepting `unverified`;
  - the R5 sentence on `-`/`u`;
  - the R2 shared-line rule for `unverified` rows;
  - the `u`-abort on the held line;
  - E4's U2.

  Do all of this **with the six v4 findings resolved as below**, so that a reapproval after a re-proposal is always a fresh act of the user, never a saved default (`0005:1732-1765`, `0005:3465-3470`).
  - **Not new: the `m` pre-mark itself.** It extends R4's *Pre-marking on a re-review* (`v1.md:984-1034`), which pre-marks `m` on an `approved` row's `chosen` match. That rule cites 0005 §12, whose `0005:3038` gives only the default (passed rows `a`, "everything else is `?`"). 0005 has no rule that pre-marks an `m` on an `unverified` row, so extending the pre-mark to `unverified` rows is a design choice. It is listed under *Left to judgement*.
  - **The only match sources are `search` and `chosen`.** No claim is orphaned and nothing is rebound. Every rule below is written for `chosen` alone.
- **What #291 changed under this brief (binding for Do):**
  1. **R4 *Pre-marking on a re-review* has three branches** for an `approved` `chosen` row (`v1.md:984-1028`): *Pre-marked* (exactly one line of kind `m` shows the recorded entry and stands for it alone), *Held* (exactly one line shows it and stands for an identical entry as well) and the case where no line or more than one line shows it. The `unverified` rule MUST use the same three branches and say, for each, what `review-file` writes, what it records in `held_match`, and what an unchanged save and a save without the row decode to. The decodings MUST agree with the decide table: on an `unverified` row, `keep` and `omitted` with `Edited=no` are `no-op` (pinned in (K)), so the row stays `unverified`. That differs from an `approved` row, where they withdraw the match. The text MUST say so where the two differ.
  2. **Only L1 is left among the live checks** (`v1.md:838-845`, *Live check*), and *Order of the checks* names "the live check L1" (`v1.md:727-729`). Resolution 4's stage-2 check is a new live check: it gets its own ID, MUST NOT reuse L2 or L3 (withdrawn by #291), and MUST be named in *Order of the checks* and defined beside L1 under *Live check*.
  3. **C145 is withdrawn** (`v1.md:1772-1773`, the withdrawn list) and its ID is not reused. Earlier briefs called the fresh reapproval "C145's". Here it is a new case in this brief's reserve (see (D)).
  4. **R12 *Annotation lines* fixes the comments above a row line** (`v1.md:1589-1606`, the numbered list) and gives their wordings (`v1.md:1620-1631`). The new `#` comment above a pre-marked `unverified` row MUST take a place in that list and a row in that wording table. Any other R12 text stays.
  5. **C220 is on BASE** (G1 on an `unverified` row whose entry is lost; its first file has no required outcome, `v1.md:1777-1778`). It is out of scope: neither its text nor G1 changes.
- **Resolutions of the v4 findings (binding for Do).** The splitter proposed them in `results/issue_205/split-proposal.md`, and the split was accepted with them unedited, so they stand as ratified. The iteration-3 sign-off re-affirmed resolutions 1, 2, 4, 5 and 6 and narrowed resolution 3 to `chosen`.
  1. **Settlement evidence (`0005:3598-3599`).** "While there are any [settlement-evidence entries], the row is never pre-marked."
     - The pre-mark condition gains the clause: the row's settlement evidence set is empty. The settlement screen, run for this review, holds no entry for it. This is R3's *Empty is not none* (`v1.md:690`): no set recorded is not an empty set.
     - A row with evidence is rendered on the unmarked path: `held_match` recorded, `-` on every line, no `u`. Every reapproval of it is a typed `m`.
     - A case shows a not-re-proposed row **with** evidence left unmarked.
  2. **C191/C192, an unchanged save.** R5 says in one sentence that, under an `unverified` row whose match line `held_match` names, an unchanged save that carries **no row decision** makes no judgement move and records nothing. A `-` written by `review-file` ends no judgement (the row keeps its state until `resolve`, `0005:1763-1765`). The sentence is limited to unrelated judgements. A typed `m`, an unchanged pre-marked `m` and an `x` keep the outcome the table gives them. C191 and C192 expect "nothing recorded".
  3. **The R2 shared-line rule.** Scope it to `chosen` matches. It MUST extend R4's *A match held, not marked* (`v1.md:1036`) to `unverified` rows, or state how the two differ; it MUST NOT add a second, parallel held-match rule. A `search` row is decided by R1/R5 as on any row. Add a case for a `search` `unverified` row whose match shares a line with an identical entry, and carry it through a second render and an unchanged save after a valid `u`.
  4. **`u` on an `unverified` create's own entry.** Mirror the held-match abort. `u` on the line of the entry the row itself wrote aborts. The abort is at stage 2, under the writer lock, identified by the row's `applied_entry` or own write. It is the new live check of *What #291 changed*, item 2. Add a case.
  5. **C195's `x`-alone input.** List it in the setup, after the case is re-set per resolution 1.
  6. **S2 membership through an `applied` row (C194; `0005:3856` defers the S2 `resolve` rules).**
     - Leave it open. Add an Open question saying that whether G1's reach runs through an `applied` row of an S2 group waits on §18.2's proposal.
     - Add no case asserting transitive membership.
     - G1's text is unchanged.
- **Success criterion:** In the patched tree (BASE plus this patch):
  - **Precondition.**
    - BASE is `origin/main` (`3e067b0` or later). It carries #210, #216, #215 (PR #291) and #196 (PR #290).
    - On BASE, all of these hold (checked on `3e067b0`, 2026-12-24):
      - (T) exits 0;
      - (K) exits 0 with `11 pins, 0 failing`;
      - `check-table-ownership.py --diff BASE BASE --own Status=unverified` exits 0;
      - #215's (P) command prints at most 3 (it prints 3), and its (P2) command prints 0;
      - the (P) deferral grep below prints 4.
    - If any of these fails, Do stops, reports and produces no patch.
  - **(T)** `python3 -I results/issue_199/check-decision-table.py <v1.md>` exits 0.
  - **(K)** `python3 -I results/issue_203/check-pinned-cells.py --pins-from results/issue_211/brief.md <v1.md>` exits 0 with `11 pins, 0 failing`. The pins:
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

    In `--diff` mode the script requires every cell that is **not** owned to keep its *Outcome* (`results/issue_199/check-table-ownership.py:15`, `:121`). So the `unverified` run freezes every cell of every other status, and the `pending` run freezes every `unverified` cell. Together they freeze every cell's *Outcome*. Only the *Cases* column may gain case IDs. `build-notes.md` lists each row touched.
  - **(S) Settled rules**, each with a case:
    - **The pre-mark condition.** These clauses are **added to** every exclusion that already stops a pre-mark, and replace none of them:
      - R4's own exclusions: a `search` match, and an `applied` row (`v1.md:1030-1031`);
      - 0005's never-pre-mark rules: `0005:1226-1228`, `:1259-1260`, `:1295`, `:1332-1333`, `:1374-1375`, `:1436-1437`, `:3057-3058`, `:3434-3439`, `:3516-3517`, `:3537-3538`, `:3541`, `:3886-3887`.

      R4 says so in one sentence. An `m` is pre-marked on an `unverified` row only where all of these hold:
      - R4's *Pre-marked* branch holds for the row (*What #291 changed*, item 1);
      - the row has not been re-proposed since its last approval, meaning it has the same revision as the review record holding the approval (`0005:1732-1741`, `0005:3465-3470`);
      - its settlement evidence set is empty (resolution 1).
    - The `#` comment above a pre-marked row says that clearing the `m` records nothing. It has a place in R12's list and a row in R12's wording table.
    - **Without a pre-mark:**
      - `held_match` names the match line with `chosen`;
      - `-` is written on every line, with no `u`;
      - a hand-typed `m` there decodes as a `match` with `Same = yes`: the fresh reapproval, shown on the E4 row `5e6f70` (offer `no_chosen_match`), which this patch adds;
      - R5 states what the renderer writes on that line.

      The render rule (R4), the record contract (R3, `held_match`) and the decode rule (R1, where `m` is legal) must agree. An unchanged save and a typed `m` on U1's held line must each decode one way only.
    - **G2** accepts a re-asserted `match` on a row still `approved` **or `unverified`**.
    - **`u` aborts:**
      - on the held line (stage 2);
      - on the R2 shared line for `chosen` (resolution 3);
      - on the create's own entry (resolution 4).
    - **E4's U2:**
      - U2 is written after U1 is saved with `m` typed on M's and X's lines;
      - a re-proposed variant leaves its row unmarked;
      - a variant with settlement evidence leaves its row unmarked.
    - The cases #210 left: C45's and C177's `5e6f70` halves, and C46's U2 half. Add a case that tells an illegal `a` on `5e6f70` from its legal typed `m`.
    - Finding 6 is settled per resolution 6.
  - **(P)** All of these hold:
    - `grep -ciE '#199|i199|#204|i204|#205|i205|#211|i211|next revision|later revision|interim' docs/design/specs/review-file/v1.md` prints `0` (it prints 4 on BASE). No deferral to this issue survives, and its link definition goes.
    - #215's (P) command still prints at most 3, so this patch reintroduces no orphan, rebind, repair or pause text:

      ```
      grep -iE 'orphan|rebound|rebind|repair|paus' <v1.md> | grep -vE '^\| Status \| Match \| Orphaned \|' | grep -vE '^\|[^|]*\|[^|]*\|[^|]*\|[^|]*\|[^|]*\|[^|]*\|[^|]*\| unreachable' | wc -l
      ```
    - #215's (P2) command still prints `0`:

      ```
      awk -F'|' '/^\|/ && $9 ~ /^ *unreachable/ && tolower($9) ~ /orphan|rebound|rebind|repair|paus/' <v1.md> | wc -l
      ```
    - No withdrawn case ID comes back: none of C145 to C148, C178, C181 to C186 (or any other ID the *Conformance* withdrawn lists name) has a table row.
  - **(D) The new cases exist (mechanical).** This command prints at least `6`:

    ```
    grep -cE '^\| C(18[7-9]|19[0-9]|21[0-9]) \|' <v1.md>
    ```

    It prints `0` on BASE. `build-notes.md` maps each new case ID to the (S) bullet or resolution it covers. These must each have their own case:
    - the not-re-proposed row with settlement evidence left unmarked (resolution 1);
    - the `search` shared-line row (resolution 3);
    - `u` on the create's own entry (resolution 4);
    - the fresh reapproval: a typed `m` on `5e6f70`'s held line, decoded `match` with `Same = yes`;
    - the `5e6f70` illegal `a` against the legal typed `m`;
    - C191/C192 as an unchanged save (resolution 2);
    - C195's `x`-alone input (resolution 5).
  - **(O)** No sentence this patch adds states an outcome the table covers. Rules are cited by rule ID. No file-level override is added.
  - **(C) Unchanged:**
    - These stay as they are on BASE:
      - R1, R3, R6 and *Conventions*, except the R3 `held_match` sentence that (S) requires;
      - R7 to R11 and R13; R12 except the new comment's list entry and wording row;
      - G1 and G3, and L1;
      - every table *Outcome*;
      - every BASE case, C13 and C220 to C226 included, except where (S) re-sets a v4-derived case or adds to C45, C46 and C177.
    - The prose that changes is limited to:
      - R4 *Pre-marking an `unverified` row* (new, beside *Pre-marking on a re-review*), the new live check under *Live check*, and its entry in *Order of the checks* (resolution 4);
      - G2's re-assertion sentence;
      - the R5 sentences on `-`/`u` under an `unverified` row, and resolution 2's sentence;
      - the R2 shared-line rule for `unverified` rows, as an extension of *A match held, not marked*;
      - R12's list entry and wording row for the new comment;
      - the removal of the #211 deferral sentences and of the `[i211]` link;
      - E4's U2 block;
      - *Conformance*'s case-range sentence;
      - the Open questions: v4's question 33, the "own entry outside the settlement screen" item, and resolution 6's question.
    - `build-notes.md` lists each changed sentence with its BASE line.
  - **(6)** `nox -s gate` passes, including `nox -s docs`.
  - **(7)** Every fixture is visibly synthetic.
  - **(8)** `python3 -I results/issue_198/check-0005-anchors.py <v1.md> <0005>` exits 0.
- **Falsifiability:**
  - **Red on BASE:**
    - the (P) deferral grep prints 4 (`3e067b0`, 2026-12-24: `v1.md:1032`, `:2004`, `:2192`, `:2803`);
    - `5e6f70` does not exist on BASE, so U1 with `m` typed on its held line has no decoding. Under `no_chosen_match`, `m` is legal only on the line `held_match` names, and BASE records none for it;
    - (D) prints 0 on BASE.
  - **Green-only:** (T), (K), (R), (8) and `nox -s docs`. All of (T), (K) and (8) pass on BASE (`3e067b0`, 2026-12-24).
  - **Left to judgement:** the core deliverable, against `0005:1732-1765`, `:3038`, `:3465-3470`, `:3598-3599` and `:3856`:
    - the pre-mark condition and its fit with R4's three branches;
    - extending the `m` pre-mark to `unverified` rows (no 0005 rule grants it; see *Defect / goal*);
    - the six resolutions;
    - the `u`-aborts and the new live check.

    The mechanical red→greens are (P) (4 → 0) and (D) (0 → at least 6). Neither can tell whether a rule says the right thing. That part has no gate: the 12 never-pre-mark rules are cited in the spec by section link, not by line, so no grep can test that R4 adds to them. The reviewer and the human at sign-off carry it.
  - C4-verify is UNVERIFIABLE (docs-only patch).
- **Invariant to restore:**
  - A reapproval after a re-proposal, or over settlement evidence, is always a fresh typed act of the user, never a pre-filled default.
  - No decision on an `unverified` row reaches the write batch (`0005:1744-1755`).
  - No table outcome changes.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Ordering note:**
  - **No scheduling prerequisite.** #215 merged (PR #291), #210 and #216 are merged, so this bundle runs in the first wave on `origin/main`. The bundle's `stack-base` files are from an earlier run; the flow clears them for a bundle it does not stack.
  - **This batch:** #238, #169, #206 and #208 share no file with it. #206 and #208 edit 0005 only; this patch cites 0005 by section link, so their added sentences move no anchor it relies on.
  - **#197** (make the spec stable) must come after this one. That is #197's brief to declare.
  - **#292, #293, #294** (follow-ups from #291) also edit `v1.md`. They are not briefed. If they join a batch with this bundle, they must be declared `Conflicts with` it.
  - **Closing:** closes #211; `Refs #205`, `Refs #199`, `Refs #126` (all three closed as split).
  - **Human follow-up, not Do's:** #32's renderer and #194's `decide` are implemented on `main`. Bringing the code up to these rules is a follow-up implementation issue.
- **Reproduction:** On BASE, `grep -n '#211\|i211' docs/design/specs/review-file/v1.md` shows the deferrals at `:1032`, `:2004`, `:2192` and the link at `:2803`. E4 (`v1.md:1969`) has no U2 and no row `5e6f70`. No case decodes `m` on an `unverified` row's held line.
- **Scope (one logical fix) / out of scope:**
  - **In scope:** `v1.md` only:
    - R4 *Pre-marking an `unverified` row*, the new live check and its *Order of the checks* entry;
    - G2's re-assertion sentence;
    - the R5 sentences on `-`/`u` under an `unverified` row, and resolution 2's sentence;
    - the R2 shared-line rule for `unverified` rows, scoped to `chosen`, extending *A match held, not marked*;
    - R12's list entry and wording row for the new comment;
    - E4's U2 and its variants, with the row `5e6f70`;
    - cases **C187–C199, then C210–C219**. None of them is on BASE (checked 2026-12-24). C200–C209 are #204's, C220–C226 #291's and C300–C346 #290's, all on BASE. The new cases are written from v4's child-2 hunks, as re-set by the resolutions and stripped of `rebound`, orphan, repair and pause. No accepted case is edited except for (S)'s additions to C45, C46 and C177;
    - the Open questions listed under (C). New questions take number 33 (unused on BASE) and then 51 onwards; no existing question is renumbered;
    - *Conformance*'s case ranges;
    - removal of the #211 deferrals and of the `[i211]` link.
  - **Out of scope:**
    - every table *Outcome*;
    - G1's text, C220 and the recovery specification;
    - K4 and (e) semantics;
    - `resolve` (0005 §10.4);
    - the §18.2 S2 rules themselves;
    - anything #291 removed, including re-introducing it;
    - the base grammar (R7 to R13) beyond R12's new entry;
    - 0005 §12 *A split the user writes* (#294);
    - the C222 and FX-confirmation follow-ups (#292, #293);
    - #129, #197;
    - 0005, 0004 and the checker scripts;
    - code or tests in the target;
    - tracker edits.
- **External dependencies:** `nox` `autobook-checkout`
- **Test file:** none in the target (docs only; C4-verify UNVERIFIABLE). The binding checks are the harness scripts (T), (K), (R), (P) and (8). `results/issue_211/run-checks.sh` runs an earlier set: its (K) line still points at `results/issue_205/brief.md`, so Do runs (K) with `--pins-from results/issue_211/brief.md` as written above. Do pastes every output into `build-notes.md`.
- **Input material:**
  - the hunks of `results/issue_205/iteration-v4/patch.diff` that the split proposal assigns to child-2 (#211). Re-check them against `origin/main` and the six resolutions, and never paste them: they predate #291 and #290;
  - `results/issue_205/iteration-v4/check-review.md` and `check-advisory-*.md` for the findings' full text;
  - `results/issue_211/iteration-v1`…`v3` `check-review.md` for the implementation findings already raised. Do not reintroduce them.
- **Citations expected:**
  - §10.3 *The file must be the current review* and the `unverified` batch exclusion: `0005:1732-1765`;
  - §12 default `?` only: `0005:3038`;
  - §18.1 fresh reapproval: `0005:3465-3470`;
  - never pre-marked with evidence: `0005:3598-3599`;
  - §18.2 S2 `resolve` rules deferred: `0005:3856`;
  - the never-pre-mark rules listed under (S);
  - BASE R4 *Pre-marking on a re-review* (`v1.md:984-1034`), the rule the `unverified` pre-mark extends, and *A match held, not marked* (`v1.md:1036`).
- **Surfaces:** data
- **Difficulty:** high. It touches R2, R3 (`held_match`), R4 (including *Order of the checks* and *Live check*), R5, R12, *Conformance* and *Open questions*.
- **Disposition hint:** new-feature

- **Replan response (iteration 4 → 5, 2026-12-24):**
  1. **`Depends on: 215` is dropped.** #215 merged as PR #291. BASE is `origin/main`, and the precondition no longer names a folded wave branch.
  2. **R4's three branches.** #291 rewrote *Pre-marking on a re-review*; the `unverified` rule now has to use its *Pre-marked* / *Held* / none-or-several structure (*What #291 changed*, item 1).
  3. **Live checks.** L2 and L3 are gone; resolution 4's check becomes a new live check beside L1, with an ID that reuses neither.
  4. **C145 withdrawn.** The fresh reapproval is a new case in the reserve, and (P) gains a guard against a withdrawn ID coming back.
  5. **R12.** #290 added *Annotation lines*; the new `#` comment takes a place there.
  6. **Citations.** Every `0005:` line is +20 (text unchanged); every `v1.md:` line is re-taken on `3e067b0`.
  7. **Open questions.** #290 added questions 37 to 50; new questions take 33 and then 51 onwards.

  Resolutions 1 to 6, the pre-mark condition, the invariant and the success-criterion structure are unchanged from iteration 4. The iteration-4 plan review's "cheaper cut" still applies if the human rejects extending the `m` pre-mark at sign-off: route it `iterate-plan` to an "unmarked path only" brief.

## Iteration 5 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 3): rebuilding for the implementation-level findings — C4 Verification (red→green) — Confirm the named acceptance checkers on the harness — the independent rerun got the expected red→green counts, all 11 pins, unchanged outcomes and valid anchors, but the canonical (T), (K), (R) and (8) runs have no scripts or captured output in the bundle (`docs/design/specs/review-file/v1.md:807`, `brief.md:226`).; **A saved default can approve a candidate set the user never approved** (`v1.md:1055-1091`, the pre-mark conditions).; **C196 requires a row's own write to be its own settlement evidence, which 0005 rules out** (`v1.md:2478`; also question 51, `v1.md:2909-2917`).; **The settlement-evidence case does not test the rule, and its setup suggests the wrong reading** (`v1.md:2150-2154`, U3; C193, `v1.md:2475`).. Deferred, not addressed here: 5 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v5/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 6 — carry-forward (from the previous attempt)
- Sign-off rationale: Re-brief as the "unmarked path only" (the brief's "cheaper cut"): `review-file` never pre-marks an `m` on an `unverified` row. Why rejected: the pre-mark keeps producing gaps. It ignores a correction hold and a changed trade recognition (0005:2340-2342), so an unchanged save reapproves an invalidated match. Its "never pre-marked" exclusions are not listed, so FX rows are ambiguous. A stale pre-marked file can replace a newer typed approval. It also needs "no settlement screen" to count as an empty evidence set, against resolution 1. It reaches few rows, and question 33 says dropping it loses nothing. Change next: - Drop the pre-mark, its conditions, its `#` comment (R12 list entry and wording row) and the cases and case parts that exist only for it (see build-notes.md, "Decisions to confirm", item 1). Restate resolution 1, (S), (C), (D) and E4's U2 to match; (D)'s required cases must still make sense without a pre-mark. - Keep the typed path: row line `?`, `-` on every candidate line, `held_match` naming the `chosen` line, a typed `m` there as the fresh reapproval, G2 accepting `unverified`, the R5 sentences, the shared-line rule and L4. - Fix L4 for a create's own entry whose `autobook-id` the user removed: the `applied_entry` branch cannot help (0005:2700-2701), and the hold must survive a removed ID (0005:1482-1486). State the outcome where the entry can no longer be identified, or refuse `u` there, and add a case. Already verified at sign-off on 3e067b0 plus this patch: (T), (K), (R) both runs, (P), (P2), (D) and (8) pass. No unmerged PR among the last 300 closed touches v1.md.
- Sign-off session carry-forward (captured live, before §9 flattened it):
  Re-brief as the "unmarked path only" (the brief's "cheaper cut"): `review-file` never pre-marks an `m` on an `unverified` row.

  Why rejected: the pre-mark keeps producing gaps. It ignores a correction hold and a changed trade recognition (0005:2340-2342), so an unchanged save reapproves an invalidated match. Its "never pre-marked" exclusions are not listed, so FX rows are ambiguous. A stale pre-marked file can replace a newer typed approval. It also needs "no settlement screen" to count as an empty evidence set, against resolution 1. It reaches few rows, and question 33 says dropping it loses nothing.

  Change next:
  - Drop the pre-mark, its conditions, its `#` comment (R12 list entry and wording row) and the cases and case parts that exist only for it (see build-notes.md, "Decisions to confirm", item 1). Restate resolution 1, (S), (C), (D) and E4's U2 to match; (D)'s required cases must still make sense without a pre-mark.
  - Keep the typed path: row line `?`, `-` on every candidate line, `held_match` naming the `chosen` line, a typed `m` there as the fresh reapproval, G2 accepting `unverified`, the R5 sentences, the shared-line rule and L4.
  - Fix L4 for a create's own entry whose `autobook-id` the user removed: the `applied_entry` branch cannot help (0005:2700-2701), and the hold must survive a removed ID (0005:1482-1486). State the outcome where the entry can no longer be identified, or refuse `u` there, and add a case.

  Already verified at sign-off on 3e067b0 plus this patch: (T), (K), (R) both runs, (P), (P2), (D) and (8) pass. No unmerged PR among the last 300 closed touches v1.md.
- Full previous attempt preserved in `iteration-v6/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).
