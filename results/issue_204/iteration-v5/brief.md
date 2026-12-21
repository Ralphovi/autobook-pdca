# docs(review-file): applied rows, the applied-orphan repair and pre-marking on re-review

Re-plan v4 (2026-12-13), after the v3 sign-off answered `iterate-plan`. It folds in the
human's five decisions from that sign-off and the two rebuild items. It also folds in the
Plan-session confirmation of the same day: decision 1 is carried by stage 1 decoding, as
the same choice seen again, plus one G2 amendment, and `omitted` keeps a held match too.
**Start from the v3 patch**
(`results/issue_204/iteration-v3/patch.diff`, harness). Keep everything in it that this
brief does not change, and change exactly what *Changes from v3* lists. v3 passed (T),
(R), (K), (8), (P) and `nox -s gate`. The rejection was about design, not the build.

- **Slug:** review-file-applied-rows-repair-and-premark
- **Kind:** enhancement (design proposal content), documentation only
- **Defect:** After #203, the decide table's `applied` cells and every Match `repaired`
  cell are interim. `exit 5 — interim` refuses even §8.2's retry of an applied row and
  §8.2's applied-orphan repair. Open question 12 (pre-marking on a re-review) is still
  deferred, so a re-review of an `approved` row with a chosen or rebound match is written
  without its `m`. Saved unchanged, that review withdraws the match. v3 closed most of
  this, but it left three holes:
  - an identical copy (R2) still made an unchanged save withdraw a recorded match;
  - an orphaned repair left at `?` refused the whole file;
  - a stale review could rebind or reject a later orphan it never showed.
  - **Goal:** decide every `applied` and `repaired` cell, and specify the `review-file`
    side of re-reviewing decided rows: pre-marking `approved` rows, holding a recorded
    match that R2 keeps from being marked, and the pause comment.
- **Success criterion:** In the patched tree (#203's accepted tree plus this patch):
  - **(T)** `python3 -I results/issue_199/check-decision-table.py <target>/docs/design/specs/review-file/v1.md`
    exits 0, run from the harness root.
  - **(R) Ownership.** From the harness root, with `BASE` = `v1.md` at the commit this
    patch is built on:
    `python3 -I results/issue_199/check-table-ownership.py --diff BASE <target>/docs/design/specs/review-file/v1.md --own Status=applied --own Match=repaired`
    exits 0. No cell outside `applied`/`repaired` changes its outcome, and no owned cell
    is still interim.
    - `BASE` is `v1.md` at `$PDCA_VERIFY_BASE`, the folded tree that carries #203's
      accepted patch (#203 is accepted and published as draft PR #207; on 2026-12-13 the
      folded branch is `pdca-integration/main-r746277a58d04`). There is no fallback to
      `HEAD` or `main`: `main` has no decide table.
    - **Precondition, checked before any edit:** `$PDCA_VERIFY_BASE` is set, and on BASE
      `check-table-ownership.py --interim BASE --own Status=unverified,applied --own Match=repaired`
      exits 0 (#203's (I)). If either fails, #203 is not folded in. Do stops, writes
      that in `build-notes.md`, and produces no patch. (Verified on the folded branch,
      2026-12-13: exit 0, "1568 deferred to later children, 0 problems".)
  - **(K) Pinned cells.** From the harness root,
    `python3 -I results/issue_203/check-pinned-cells.py --pins-from results/issue_204/brief.md <target>/docs/design/specs/review-file/v1.md`
    exits 0. The script is #203's. It reads every backticked pin span in this file.
    Each pin names cells (an axis a pin leaves out means every value) and the outcome
    kind they must start with. The pins:
    - K3 retry (create): `pin: Status=applied; Match=none; Offer=other; Decision=create; Same=yes; Edited=no => no-op`
    - K3 retry (confirm): `pin: Status=applied; Match=search; Offer=other; Decision=confirm; Same=yes; Edited=no => no-op`
    - K3 retry (match): `pin: Status=applied; Match=search,chosen,rebound; Offer=other; Decision=match; Same=yes; Edited=no => no-op`
    - K3 retry under the offer `orphan` (the retry after a repair, and the same choice seen again while orphaned; plan review, finding 4): `pin: Status=applied; Match=search,chosen,rebound; Offer=orphan; Decision=match; Same=yes; Edited=no => no-op`
    - K3 withdrawal: `pin: Status=applied; Match=none,search,chosen,rebound; Decision=keep,omitted; Edited=no => no-op`
    - (a): `pin: Status=applied; Match=search; Orphaned=no; Offer=other; Decision=create; Same=no; Edited=no => exit 5`
    - K3, `reject` outside the repair: `pin: Status=applied; Match=search,chosen,rebound; Offer=other; Decision=reject; Edited=no => exit 5`
    - K3, a different entry: `pin: Status=applied; Match=search,chosen,rebound; Orphaned=no; Offer=other; Decision=confirm,match; Same=no; Edited=no => exit 5`
    - point 7, rebind: `pin: Status=applied; Match=search,chosen,rebound; Orphaned=yes; Offer=orphan; Decision=match; Same=no; Edited=no => record`
    - point 7, reject: `pin: Status=applied; Match=search,chosen,rebound; Orphaned=yes; Offer=orphan; Decision=reject; Edited=no => record`
    - v5 decision 7, not orphaned: `pin: Status=approved; Match=repaired; Orphaned=no; Decision=keep,omitted; Edited=no => record`
    - **decision 2, the review showed the orphan:** `pin: Status=approved; Match=repaired; Orphaned=yes; Offer=orphan; Decision=keep,omitted; Edited=no => no-op`
    - **decision 2, the review predates the orphan:** `pin: Status=approved; Match=repaired; Orphaned=yes; Offer=other; Decision=keep,omitted; Edited=no => exit 5`
    - the repair seen again (decision 1 relies on it): `pin: Status=approved; Match=repaired; Orphaned=no; Decision=match; Same=yes; Edited=no => record`
    - #203's cells that held decoding relies on (frozen; pinned so a held row's unchanged save is checked, not read): `pin: Status=approved; Match=chosen; Orphaned=no; Offer=other; Decision=match; Edited=no => record`
      and `pin: Status=approved; Match=rebound; Orphaned=no; Decision=match; Same=yes; Edited=no => record`
    - a held row orphaned after the review (A9's reroute, intended): `pin: Status=approved; Match=chosen,rebound; Orphaned=yes; Offer=other; Decision=match => exit 5`
      and `pin: Status=approved; Match=repaired; Orphaned=yes; Offer=other; Decision=match => exit 5`
    - other `repaired`: `pin: Status=pending,skipped,rejected,unverified,applied; Match=repaired => unreachable`
    - Dry-run on 2026-12-13: on BASE, (K) exits 1. On the v3 table it exits 1 only on the
      decision 2 pin under the offer `orphan` (v3 has `exit 5` there). That is the cell this
      re-plan changes. The pins added in the plan-review revision pass (2026-12-13) all hold
      on the v3 table and on BASE's #203 cells: they guard what v4 must not break. The pin for the point 7 rebind stays `record` at table level.
      Decision 3's stale-review refusal is a live check (L3, below), not a cell.
  - **(S2) Settled cells and rules owned here**, each with a case. They follow the parent
    brief's *Settled decisions* as amended by its v5/v6 sign-offs, then this brief's
    *Changes from v3*. Where they differ, this brief wins.
    - **K3:**
      - `Same = yes` → `no-op` (§8.2's retry, also while orphaned, under either offer).
        This differs on purpose from #203's `approved` twin (BASE `:763`, exit 5). There,
        `Same = yes` records an approval that G2 must check, and the entry was edited
        since the review. On an `applied` row the no-op records nothing, checks no claim and
        keeps the orphan (§8.2: "Leaving the row at `?` keeps the orphan"), so nothing
        unchecked is accepted. The table cell cites `:763` and gives this reason;
      - `keep`/`omitted` → `no-op`;
      - the repair where `Orphaned = yes` and `Offer = orphan` (point 7, subject to L3);
      - anything else → exit 5, including `reject` under `Offer = other`. K3 owns every
        `applied` cell.
    - **(a):** on an `applied`/`search` row, a file whose `held_match` is `null` decodes
      `a` to `create`, which is exit 5. Only a decoded `confirm` is the replay `no-op`.
    - **Point 7, the applied-orphan repair:**
      - `match` → the rebind record (`human_correction` keeps the old `matched_entry`,
        `match_source` and `applied_entry`; `match_source` becomes `rebound`;
        `applied_entry` is cleared; the status becomes `approved`; nothing is written to the
        ledger);
      - `reject` → `rejected`, with the claim released and the ledger byte-identical;
      - a re-rebind before apply keeps `human_correction` whole.
    - **Withdrawing a repair** (`keep`/`omitted` on `approved`/`repaired`):
      - **not orphaned** → restore the pre-repair `applied` state. The restored claim's
        state comes from the live ledger under the lock (*Changes from v3*, item 6);
      - **orphaned, under a review that showed the current orphan** (Offer `orphan`) →
        `no-op` with a report: the orphan is kept, and matching in the account stays
        paused (0005 §8.2: "Leaving the row at `?` keeps the orphan"; the same as #203's
        `approved` `chosen`/`rebound` orphaned `keep` cell);
      - **orphaned, under a review that predates the orphan** (Offer `other`) → exit 5,
        as in v3;
      - the Open question on §10.3's "returns to `pending`" stays (v3's question 30). Its
        text follows this split.
      - The Open question 12 rewrite says how this relates to its #203 text, as v3 does:
        "restores the orphaned claim" still holds for Match `rebound`, and Match
        `repaired` narrows it, citing v5 decision 7 and §8.2.
    - **Other `repaired` cells:** every non-`approved` `repaired` cell is
      `unreachable — <reason>`. The `approved`/`repaired` cells are decided.
    - **Point 5, pre-marking `approved` rows** (a `review-file` rule):
      - `m` on the recorded chosen or rebound match's line, `?` on the row line, and the
        line recorded in `held_match` `chosen`/`rebound`;
      - where R2 leaves no line that stands for that entry alone, the match is **held, not
        marked** (decision 1, below), and never silently dropped;
      - no pre-marking of `search` matches or `applied` rows, with its Open question (v3:
        29);
      - saved unchanged, it decodes to #203's `match`/`Same = yes` row; with the `m`
        removed, to `keep`;
      - cases as in the parent brief's point 5 for `approved` rows.
    - **Decision 1, a recorded match held, not marked (R2).** This applies to an
      `approved` row whose recorded `chosen`, `rebound` or `repaired` match R2 shows on one
      line with an identical entry:
      - The review record says the match is **held, not marked**. The held form of
        `held_match` (A1 widened again) is exactly
        `{"line": null, "match_source": "chosen" | "rebound", "entry": <the row's recorded
        matched_entry identity>, "count": <how many entries the line R2 showed it on stands
        for>}`. A `repaired` row is `rebound` here, like every repair. It names no line, so no
        rule keyed on "the line `held_match` names" (A2's `m`, `create`'s `a` and `u`, A3)
        applies to a held row. Stage 1 takes the held entry and the count from this record
        alone, and never from a line. `review-file` writes **no** `m`, `?` on the row line,
        no `u` on any of its lines, and a `#` comment above the row. The comment says the
        recorded match is kept and why it is not marked (an identical entry shares its
        line), and that `x` or removing the copy and taking a fresh review withdraws it.
        As with every `#` comment, the parser takes nothing from it.
      - **Stage 1:** on such a row, the row line `?` with no `m`, **and the row omitted
        from the file**, both decode to `match` on the held entry. This is the decision
        the unchanged pre-marked file would give: the same choice seen again. So it meets
        `Same = yes`, and the table's existing cells decide it: #203's `approved`
        `chosen`/`rebound` same-choice cells, and this child's `approved`/`repaired`
        `match`/`Same = yes` cell. The approval and the claim are kept, and nothing is
        withdrawn.
      - `u` on any line of a held row aborts in stage 1, as `u` beside `m` does. A `-`
        there ends no coverage (as under a pre-marked row). `x`, `a`, `s` and `m` on a
        line are decided as on any row. `a` on a held row's row line decodes to `create`,
        because the held form names no `search` line (the stage 1 table's `create` row
        reads "`held_match` is `null` or held").
      - **A9 reroutes a held row orphaned after the review, on purpose** (plan review,
        finding 3). Under #203 a held row's `?` or omission decoded `keep`/`omitted`; under
        A9 it decodes `match`. Where the claim is orphaned after the review (`Orphaned =
        yes`, `Offer = other`), that moves the row from #203's no-op (BASE `:746`) or the
        `repaired` keep cell to exit 5 (BASE `:760`, and its `repaired` analogue). This is
        the outcome the unchanged pre-marked file gets, and the invariant allows a refusal
        where the live state has changed since the review. A fresh review shows the orphan
        (offer `orphan`) and resolves it. The prose says so, and the cases below pin it.
        Where the claim is not orphaned, an omitted held row moves from the withdrawal
        (`:744`) to the approval (`:753`/`:756`/`:758`). That is decision 1 itself.
      - **G2** (amendment A9): for a match decoded from a held record, the entry's
        identity may resolve to the entry plus the identical copies the review showed (the
        held record's `count`), and no more. It still checks the fingerprint and
        that no other row claims the entry. A further copy, or an edit, refuses as G2 does
        today.
      - **A9 diverges from 0005, on purpose, and `v1.md` says so** (plan review, finding 1).
        0005 §8.2 (`:1466-1472`) requires a chosen match's identity to "resolve to exactly
        one entry … at `decide`, at apply, in the read-back, in recovery and in `autobook
        resolve`". §18.1 (`:3262-3264`) says an identical second entry "makes the choice
        ambiguous and queues the row". A9 relaxes only the `decide` leg, for a held row.
        That is the human's confirmed decision 1: never withdraw a match because of R2, and
        never refuse the whole file for a copy the review already showed. A9 changes
        nothing at apply, in the read-back, in recovery or in `resolve`. There 0005's rule
        still holds, so the held row stays `approved` and §18.1 **queues it at apply**
        while the copy exists. The rule text states this, and C32's case says the row is
        queued at apply. The patch adds an Open question to `v1.md` naming the divergence
        from §8.2's "at `decide`", citing §8.2 and §18.1 by anchor, as a follow-up against
        0005. 0005 itself stays out of scope.
      - The table gains **no** axis and no axis value. A new decoded decision, Offer or
        Same value would break (T) and (R), and #203's cells are frozen.
      - **Cases**, which rewrite C32: E6 after F1's `m` on Q, plus an identical copy of Q.
        - What the review writes and records: no `m`, the `#` comment, `held_match` with
          no line.
        - Saved unchanged → accepted, `c9e2d5` stays `approved` with Q and its claim
          (queued at apply while the copy exists, per §18.1).
        - Saved without the row → the same.
        - Saved with `x` → `rejected`, the claim released.
        - Saved with `u` on Q's line → exit 5.
        - Plus **a held row orphaned after the review**: after the held review is
          written, Q is edited. Saved unchanged → exit 5 (`:760`), and omitted → exit 5.
          A fresh review shows the orphan.
        - Plus **the `repaired` + identical-copy-of-Q′ case**: after C153, a copy of Q′
          is added, and the next review is saved unchanged. The repair is kept: still
          `approved`/`repaired`, and no orphaned claim on Q is restored.
    - **Decision 3, a stale orphan (live check L3, amendment A10).**
      - Whenever a row's offer is `orphan`, the review record also holds **the identity
        of the orphaned claim the review showed** (A1/R3 member). It is written with the
        review and never changes afterwards.
      - **L3:** on an `applied` row or an `approved`/`repaired` row whose claim is
        orphaned under the lock (`Orphaned = yes`), under the offer `orphan`, a decoded
        `match` or `reject` is accepted only where that recorded identity is the row's
        current claim. Otherwise the file exits 5. Fresh reviews still resolve the row,
        and stale ones cannot. L3 judges only the cells that **record** (the repair, its
        re-rebind, and `reject`). It does not judge the `applied` `Same = yes` no-op, which
        records nothing.
      - L3 sits with L1/L2 (stage 2, per row, needs live state), and the owned cells'
        outcomes cite it. It does not reach #203's `pending`/`approved` `rebound` cell
        (`:762` on BASE), which stays as it is (a §10 follow-up).
      - **Cases:**
        - After C153 and C162 (applied), Q′ is edited to Q″. F8, which showed the orphan
          on Q, saved with `m` on R → exit 5; again with `x` → exit 5. A review written
          after the edit, saved with `m` on R → the repair (C169's path), and with `x` →
          `rejected`.
        - The same pair on the `approved`/`repaired` row before apply: C153, then Q′
          edited, then F8 versus F9.
    - **Point 6 / (f), the pause:** as in v3.
      - A `#` comment naming the pause goes above each listed row of the **whole source
        account**, every currency (§8.2 "that whole source account"). The rows whose own
        claim causes the pause get none.
      - The pause changes no stage 1 or stage 2 outcome.
      - Apply's queueing gets one sentence and a pointer to #129.
      - Cases (i)–(iv) stay in C150–C169, and C167 keeps its GBP row.
  - **(A) Amendments.** Only these, each listed in `build-notes.md` with its lines on
    the base tree:
    - **A1 widened:** `held_match` `match_source` is `"chosen"` | `"rebound"`, plus the
      held, not marked form with no line (decision 1). The record also gains the shown
      orphaned claim's identity under the offer `orphan` (decision 3). Both go in the JSON
      example, the member table and "None of … changes afterwards".
    - **A2's pre-mark part:** `m` is legal on the `held_match` line under
      `no_chosen_match`/`fx_confirmation`, mirrored in *Conventions*' `fx_confirmation`
      item, R3's `fx_offered` paragraph and the *Fields* status-column note. Also E6's
      and Open question 12's reading of §7's "no line is pre-marked" as `a` only (as in
      v3).
    - **A3:** no `u` under a pre-marked or held row, and `-` on every **other** line (v5
      decision 1).
    - **A7:** the *Scope* "Not defined here" pre-marking row.
    - **A8 (decision 4), authorized:**
      - C138's fixture rewrite: its later review pre-marks the `m` on R, which the user
        clears. The outcome stays exit 5.
      - R5's rule that a `-` under a review whose `held_match` is `chosen`/`rebound`
        (or held) ends no coverage, even after the user clears the `m`.
    - **A9:** the stage 1 decode of `?`/omitted on a held row, and the `create` row's
      "`null` or held" (decision 1). These are amendments to #203's stage 1 decoding
      table and G2, together with the Open question on A9's divergence from 0005 §8.2.
    - **A10:** live check L3 (decision 3).
    - **C14** rewritten from the interim case into a real case.
  - **(P)**
    - `grep -c "#199\|i199\|#204\|i204" docs/design/specs/review-file/v1.md` prints `0`.
      The `[i204]` link definition goes once nothing cites it.
    - The interim Open question no longer lists `applied`/`repaired` cells.
    - Open question 12 is closed.
  - **(O)** No sentence this patch adds or amends states an outcome the table covers,
    except to cite it. The table agrees with every unamended #198 or #203 rule. The only
    overrides allowed are the file-level rules of precedence step 4. L3 is a live check
    that only refuses, like L2.
  - **(6)** `nox -s gate` passes, including `nox -s docs`. Links stay links.
  - **(7)** Every fixture is visibly synthetic.
  - **(8)**
    `python3 -I results/issue_198/check-0005-anchors.py <target>/docs/design/specs/review-file/v1.md <target>/docs/design/proposals/draft/0005-beancount-ledger.md`
    exits 0. 0005 is cited by section anchor only.
  - **(C)** R1, R2, R3, R5, R6, *Conventions*, every case on BASE except C14 and C138,
    #203's table rows outside (R), the stage 1 decoding table and the file-level rules G2/G3
    are unchanged except by (A). (R) checks the table rows mechanically. No R4 text
    restates the row format, split lines, the header or the stale-review refusal.
- **Changes from v3** (the rebuild does exactly these on top of the v3 patch):
  1. **Decision 1, the held match.** Add the held, not marked rule, A1's held form, A9
     and the `#` comment. Rewrite C32 so its unchanged save keeps the match. Add the
     `repaired` + Q′-copy case. Rewrite Open question 12's R2 sentence, and every other v3
     sentence that says an unchanged save withdraws under R2 (v3 `v1.md:870-873`,
     `:1605-1612`).
  2. **Decision 2:** split v3's `approved`/`repaired`/`Orphaned = yes`/`keep,omitted`
     row (v3 `:803`) by Offer: `orphan` → `no-op` and report, `other` → exit 5. Rewrite
     C159/C160 to match: F9 saved as written is accepted, the orphan is kept, and the
     rest of the file is processed. Update v3's question 30 to match.
  3. **Decision 3:** add the shown-orphan identity to the record (A1) and live check L3
     (A10). The owned `record` cells for point 7 and the re-rebind (v3 `:795-796`,
     `:810`) cite L3. Add its cases. Rewrite v3's question 30 sentence "a review of an
     earlier orphan that is still current can rebind, or reject, such a row too" to say
     L3 refuses it.
  4. **Decision 4:** list A8 (C138's rewrite, R5's `-` rule) in `build-notes.md` as
     authorized amendments.
  5. **Decision 5:** do **not** touch the `unverified` row's "an `applied` row is never
     booked again" clause (BASE `:775`). (R) forbids it, and #205 drops it. Remove v3's
     explanation of why it was kept (v3 `:1832-1838`) if nothing else needs it.
  6. **C5, the restored claim's state.** The withdrawal of a repair (v3 `:802`) restores
     the claim on the original entry Q in the state the live ledger gives under the lock.
     If Q resolves and passes again (the user restored it), the restored claim is live.
     Otherwise it is orphaned again, as now. This is all `decide` records. Whether matching
     in the account is then paused follows from §8.2 ("resumes once no orphaned claim is
     left") and is apply's and the writer's (#129). `v1.md` adds no sentence on the pause
     clearing, only the existing pointer (plan review, finding 6). Extend C158 with that sequence: restore Q while Q′
     is eligible, then clear the repair's `m`. Keep its existing missing-Q variant.
  7. **T5, C34's fixture.** Give C34 a fixture that allows both marks, such as E3's
     first, single-currency `no_create` review, keeping the no-create offer, with
     separate candidate lines for `m` and `u`. Show that clearing the pre-marked `m`
     keeps the earlier coverage, then that an unmarked review with an eligible line can
     end it.
- **Falsifiability:**
  - **Deterministic red → green:** on BASE, (R) with BASE as both arguments exits 1
    (every owned cell interim; 1,099 lines in the v3 adversary's re-run), and (K) exits 1.
    On the v3 table, (K) still exits 1 on the decision 2 pin under the offer `orphan`.
    The patch must turn both to 0.
  - **Green-only:** (T), (8), (P) and `nox -s docs`.
  - **Left to judgement**, because no axis carries them: decision 1's decoding and
    comment, L3, the C5 restore and the C34 fixture. The table cells these rely on are
    pinned above. The scenarios are bound to this **checklist**. Do lists each item in
    `build-notes.md` with the case ID that carries it, and the reviewer ticks each against
    that case's stated exit:
    1. held row (C32), saved unchanged → exit 0, `approved` with Q, queued at apply;
    2. held row, omitted → exit 0, the same;
    3. held row, `x` → exit 0, `rejected`, the claim released;
    4. held row, `u` on Q's line → exit 5 (stage 1);
    5. held row orphaned after the review, saved unchanged or omitted → exit 5;
    6. `repaired` + a Q′ copy, saved unchanged → exit 0, still `repaired`, no Q claim
       restored;
    7. L3 on `applied`: F8 (stale) with `m` on R → exit 5, and with `x` → exit 5; F9
       (fresh) with `m` on R → the repair, and with `x` → `rejected`;
    8. L3 on `approved`/`repaired`: the same pair before apply;
    9. C158: Q restored while Q′ eligible, the repair's `m` cleared → exit 0, `applied`,
       the claim on Q live; its missing-Q variant → exit 0, the claim orphaned;
    10. C34: clearing the pre-marked `m` keeps coverage; an unmarked review with an
        eligible line ends it;
    11. F9 saved as written (decision 2, offer `orphan`) → exit 0, the orphan kept, the rest
        of the file processed.
  - C4-verify is UNVERIFIABLE (docs only).
- **Invariant to restore:** An `applied` row's decision changes only through
  `autobook undo` or §8.2's orphan repair (0005 §18.1, *One decision per row*). A
  re-review of a decided row, saved unchanged, never withdraws or changes what was
  decided, **including where R2 keeps the recorded match from being marked**. It may
  only refuse, and only where the row's live state has changed since the review (0005
  §8.2, "the candidate line stays in the review file regenerated from it"; §18.1). A
  review decides an orphan only if it showed that orphan. Every cell outside
  `applied`/`repaired` keeps #203's outcome.
- **Repo + branch target:** Ralphovi/autobook @ main (built on the base that folds
  #203's accepted result, `$PDCA_VERIFY_BASE`)
- **Depends on:** 203
- **Ordering note:**
  - Second of three serial children of #199. It edits #203's table, and #205 depends
    on it.
  - #203 is accepted and published as draft PR #207, not yet merged. The flow builds
    this child on the folded integration branch.
  - Closing: closes its own issue; `Refs #199`.
- **Surfaces:** data
- **Difficulty:** high. One file, but the change reaches R1, R2/R3 (`held_match`, the
  shown-orphan identity, `fx_offered`), R4 (stage 1 decoding, the table, L3, G2), R5,
  *Conventions*, *Scope*, *Conformance* and *Open questions*.
- **Scope:**
  - **In scope:** `v1.md` only:
    - the `applied` and `repaired` table rows;
    - the R4 pre-marking and held-match rules, and the pause comment;
    - amendments A1 (widened), A2 (pre-mark part), A3, A7, A8, A9 and A10;
    - cases C150–C169, C24–C34, C14, C138 (fixture only) and new rows **C200–C209** if
      extending a row is not enough (reserved for #204; #205 uses C170–C199 and C210
      onwards);
    - Open question 12 (close), the applied-row pre-marking and repair-withdrawal
      questions (v3: 29, 30), and the interim question's update.
  - **Out of scope:**
    - any cell outside (R), #203's `:762` stale-rebound cell included (follow-up);
    - `unverified` rows, pre-marking or holding them, and the BASE `:775` clause (#205);
    - the writer part's queueing beyond one sentence and a pointer to #129;
    - 0005, 0004 and the checker scripts;
    - code or tests in the target.
- **Repro instruction:** On the folded base (`git -C <target> show pdca-integration/main-r746277a58d04:docs/design/specs/review-file/v1.md`):
  - `check-table-ownership.py --diff v1.md v1.md --own Status=applied --own Match=repaired`
    exits 1 ("owned cell still interim");
  - `check-pinned-cells.py --pins-from results/issue_204/brief.md v1.md` exits 1;
  - Open question 12 defers pre-marking to this issue, and `held_match` is `null` under R2
    (BASE `:543`), so an unchanged re-review withdraws.
- **External dependencies:** none (python3 and nox; all four checkers are stdlib-only)
- **Test file:** none in the target (docs only; C4-verify UNVERIFIABLE).
  - Binding: `results/issue_199/check-decision-table.py` (T),
    `results/issue_199/check-table-ownership.py --diff` (R) and
    `results/issue_203/check-pinned-cells.py --pins-from results/issue_204/brief.md` (K),
    in the harness. (8) is `results/issue_198/check-0005-anchors.py`.
  - Do pastes all four outputs into `build-notes.md`. Do never edits a pin or a script.
    A pin Do believes wrong against 0005 is reported there and left failing for the
    human.
- **Binding input (parent design):** the parent brief `results/issue_199/brief.md` (harness), sections *Two stages*, *Precedence*, *Table format*, *Settled decisions*, *File-level rules*, *Permitted amendments*, as amended by its v5/v6 sign-off carry-forwards. Where this brief and the parent differ, **this brief wins**. The v3 patch `results/issue_204/iteration-v3/patch.diff` is the starting point. Its review findings are in `results/issue_204/iteration-v3/SUMMARY.md` §5–§6, and this brief settles them.
- **Citations expected:** 0005 (`docs/design/proposals/draft/0005-beancount-ledger.md`) lines on `main`:
  - §8.2: `:1420-1427` (orphaned claim, the pause for the whole source account),
    `:1441-1484` (rebind; the candidate line stays; the same choice seen again; a
    different one on an applied row needs `autobook undo`; `:1483-1484` leaving the row
    at `?` keeps the orphan);
  - §10.3: `:1663-1676`;
  - §12: pre-marking `:2637`;
  - §18.1: `:3354-3362`;
  - staging: `:2495-2524`.
  - BASE `v1.md`: R3 `held_match` `:543`, stage 1 decode table `:677-684`, K1
    `:686-690`, the decide table `:740-792`, L2 `:807-810`, G2 `:814-832`.
  - Line numbers on the v3 patched tree are given in *Changes from v3*.
- **Prior-art check (triage cycles):** by path, `docs/design/specs/review-file/v1.md`.
  Merged: PR #201 (#198). Accepted, unmerged: draft PR #207 (#203), the base. Rejected:
  #199's v4–v6 attempts, and this bundle's v1–v3 (`iteration-v1..v3/`). v3 is rejected
  only on decisions 1–3 above. Do not re-attempt v3's R2 withdrawal, its whole-file
  refusal for an orphaned repair left at `?` under the offer `orphan`, or its acceptance
  of stale-orphan `m`/`x`.
- **Disposition hint:** new-feature

Plan-session record (2026-12-13, re-plan v4): the human confirmed decision 1's mapping.
Stage 1 decodes `?` on a held row as the same choice seen again, which is `record`, the
approval kept; it is not a literal `no-op`, which no decoded decision can express. G2
accepts the copies the review showed. The human also confirmed that `omitted` on a held
row keeps the match too, and that #205's brief takes the BASE `:775` clause and the
C200–C209 reservation.

Plan-review response (2026-12-13, revision pass): all seven findings are addressed in the brief.
(1) A9's `decide`-only relaxation of 0005 §8.2/§18.1 is now stated. Apply, read-back and recovery keep 0005's rule, so the held row queues at apply. The divergence goes into `v1.md` as an Open question against 0005. **The human should confirm this at sign-off.**
(2) The held form of `held_match` is now spelled out (`line: null`, `entry`, `count`), and so is how `a` decodes on a held row.
(3) The reroute of a held row orphaned after the review, from no-op to exit 5, is declared intended, with a case and two pins.
(4) The `applied`/`Same = yes`/offer `orphan` no-op stays: it is human-confirmed K3. It is now pinned and justified against BASE `:763`, and L3 is scoped to the cells that record.
(5) Four more pins and an 11-item binding case checklist were added. The dry-run on the v3 table still fails only the decision 2 pin.
(6) C5 is confined to the `decide` record, and pause clearing is left to #129.
(7) The table range is now `:740-792`.

## Iteration 4 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 3): rebuilding for the implementation-level findings — C5 Causal adequacy — An old held review can silently reverse a newer choice. In F10, save `m` on R, then save the original F10 unchanged or with the row omitted. Stage 1 supplies Q, the chosen cell records it even with `Same = no`, and G2 accepts the two copies F10 showed (`docs/design/specs/review-file/v1.md:740`, `docs/design/specs/review-file/v1.md:813`, `docs/design/specs/review-file/v1.md:907`, `docs/design/specs/review-file/v1.md:1495`).; T5 Judgment — C204’s single-currency `no_create` fixture inherits a comment that tells the user to enter `x`, although R6 aborts that mark. Make the comment accurate for the row’s offer and cover the withdrawal instruction in C204 (`docs/design/specs/review-file/v1.md:962`, `docs/design/specs/review-file/v1.md:1128`, `docs/design/specs/review-file/v1.md:1691`).. Deferred, not addressed here: 11 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v4/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 5 — carry-forward (from the previous attempt)
- Sign-off rationale: Rejected at v5 (5th attempt): the remaining problems are design questions the brief leaves open or contradicts, so another rebuild cannot settle them. Solve them in Plan: - Stale-review rule (C1): the brief both requires that a review has shown the orphan it acts on and scopes L3 to offer `orphan` only. Decide whether an `x` (or `m`) in a review written before the current orphan may release or rebind it under offer `other`, and state one rule that covers every offer. - Decision 2 (Low): pick one reading of "a review that showed the current orphan". Either the no-op also accepts an earlier-orphan review, or L3's `orphaned_claim` comparison extends to that cell. Make C156 and C159 consistent with that reading. - A9 vs proposal 0005 (exactly one entry): decide whether `decide` may keep a match whose identity resolves to the entry plus identical copies. If yes, route the 0005 amendment explicitly; if no, define the outcome instead (refuse, or no-op with a report). - Binding implementation points for the next Do: (1) an unchanged older review (F7, `m` on Q) must not replace a newer choice (R); extend G2's "row still holds what the review held" guard to generated `m` marks. (2) Held `count` = the held identity's element count, not the R2 line's; say where G2 gets the fingerprint; add a C200 variant with a different-identity same-fingerprint entry. (3) Pre-marked `m` that is legal only through the held_match exemption (no_chosen_match / fx_confirmation) → exit 5 if the row no longer holds that match; add a case next to C205. - Consider splitting (the plan review flagged three changes in one, and the patch is 82 KB in one file): applied/repaired cells · pre-marking with identical copies · pause comment.
- Sign-off session carry-forward (captured live, before §9 flattened it):
  Rejected at v5 (5th attempt): the remaining problems are design questions the brief leaves open or contradicts, so another rebuild cannot settle them. Solve them in Plan:
  - Stale-review rule (C1): the brief both requires that a review has shown the orphan it acts on and scopes L3 to offer `orphan` only. Decide whether an `x` (or `m`) in a review written before the current orphan may release or rebind it under offer `other`, and state one rule that covers every offer.
  - Decision 2 (Low): pick one reading of "a review that showed the current orphan". Either the no-op also accepts an earlier-orphan review, or L3's `orphaned_claim` comparison extends to that cell. Make C156 and C159 consistent with that reading.
  - A9 vs proposal 0005 (exactly one entry): decide whether `decide` may keep a match whose identity resolves to the entry plus identical copies. If yes, route the 0005 amendment explicitly; if no, define the outcome instead (refuse, or no-op with a report).
  - Binding implementation points for the next Do: (1) an unchanged older review (F7, `m` on Q) must not replace a newer choice (R); extend G2's "row still holds what the review held" guard to generated `m` marks. (2) Held `count` = the held identity's element count, not the R2 line's; say where G2 gets the fingerprint; add a C200 variant with a different-identity same-fingerprint entry. (3) Pre-marked `m` that is legal only through the held_match exemption (no_chosen_match / fx_confirmation) → exit 5 if the row no longer holds that match; add a case next to C205.
  - Consider splitting (the plan review flagged three changes in one, and the patch is 82 KB in one file): applied/repaired cells · pre-marking with identical copies · pause comment.
- Full previous attempt preserved in `iteration-v5/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).
