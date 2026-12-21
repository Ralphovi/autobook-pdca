# Result — issue 204 / review-file-applied-rows-repair-and-premark

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: After #203, the decide table's `applied` cells and every Match `repaired`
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
- Success criterion: In the patched tree (#203's accepted tree plus this patch):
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
- Repo + branch target: Ralphovi/autobook @ main (built on the base that folds
  #203's accepted result, `$PDCA_VERIFY_BASE`)
- Scope (one logical fix) / out of scope: 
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

Review #204’s specification for applied-row retries, orphan repairs, and preserving recorded matches on re-review.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Decide whether an explicit `x` from a review written before any orphan may release a later orphaned repair. The brief limits L3 to orphan offers but also requires a review to have shown the orphan it decides (`brief.md:196`, `brief.md:329`, `docs/design/specs/review-file/v1.md:864`). Confirm the path-based prior-art record, which the single-commit checkout cannot substantiate (`brief.md:388`). |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, independent table expansion found 1,120 owned interim cells and 9 of 19 pin spans failing. The pre-fix table therefore refused required retries and repairs (`brief.md:296`, `docs/design/specs/review-file/v1.md:842`). |
| C3 Change | PASS | The patch touches only the review-file spec. All 2,240 cells outside the assigned axes retain their exact outcome text, preserving #203’s outcomes and #205’s reserved work (`brief.md:344`, `docs/design/specs/review-file/v1.md:837`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Confirm the binding (T), (R), (K) and (8) checker results. Their scripts and captured outputs are absent from this bundle. The independent re-run found zero owned interim cells, zero failed pins and all 13 proposal anchors, and the frozen general CI run passed (`brief.md:366`, `gate-logs/C4-ci.log:127`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Preserve the latest match when a re-review is saved unchanged. In F7, the generated `m` on Q can silently replace a later choice of R and release its claim (`docs/design/specs/review-file/v1.md:1495`, `docs/design/specs/review-file/v1.md:815`, `docs/design/specs/review-file/v1.md:898`). |
| T1 Structure | PASS | The complete 3,360-cell matrix has a single outcome per cell. The owned outcomes retain the existing axes and resolve against the same stage-2 table (`docs/design/specs/review-file/v1.md:752`, `docs/design/specs/review-file/v1.md:802`). |
| T2 Shape | PASS | The held and shown-orphan records give the two stages stable inputs, and the sole changed path is the spec, consistent with the threat-model path scan (`docs/design/specs/review-file/v1.md:597`, `docs/design/specs/review-file/v1.md:633`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | This is a specification change. The conformance cases describe behavior for the future review-file and writer implementations (`docs/design/specs/review-file/v1.md:1181`). |
| T4 Contribution | N/A | The PR description and commit message are drafted after Check. The contribution audit runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Cover a new equal-fingerprint copy with a different canonical identity. C200 exercises copies that increase the held identity’s count, so it misses extra entries on the same R2 line that pass G2’s identity cap (`docs/design/specs/review-file/v1.md:406`, `docs/design/specs/review-file/v1.md:915`, `docs/design/specs/review-file/v1.md:1702`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm A9’s decide-only exception to proposal 0005. An unchanged review can preserve a recorded match while an identical copy remains, with apply deferring a match whose identity still resolves to multiple entries (`docs/design/specs/review-file/v1.md:1955`, `docs/design/proposals/draft/0005-beancount-ledger.md:1469`). |

## Findings

- **C5.** Write F7 while Q is the recorded match. Save F1 with `m` on R, then save F7 as written, with Q still eligible and unclaimed. E6 keeps both files current. Stage 1 supplies Q, the chosen cell records it even at Same `no`, and the ordinary G2 checks accept it. C205 protects the equivalent held review, and F7 needs coverage for the same invariant. `docs/design/specs/review-file/v1.md:1488`, `docs/design/specs/review-file/v1.md:1526`, `docs/design/specs/review-file/v1.md:731`, `docs/design/specs/review-file/v1.md:815`, `docs/design/specs/review-file/v1.md:1707`.
- **T5.** R2 groups a tagged entry and a hand-written copy by review fingerprint even when their identities differ. With those two entries shown, add a third with the same fingerprint and a different identity. The held count is 2, the held identity still resolves once, and the live R2 group has 3 entries. The stated G2 comparison accepts that count despite the promise to refuse a further copy. Use the reviewed fingerprint’s group to check new copies and cover this variant alongside C200. `docs/design/specs/review-file/v1.md:411`, `docs/design/specs/review-file/v1.md:603`, `docs/design/specs/review-file/v1.md:915`, `docs/design/specs/review-file/v1.md:1702`.
- **C1.** After C153, take C156’s ordinary review while Q′ is eligible, then edit Q′ as in C159. Clear the generated `m`, mark `x`, and save that earlier review. The live state is `approved` / `repaired` / orphaned, with offer `other`. The table records the rejection and releases the orphaned claim, and L3 applies only under offer `orphan`. The brief gives L3 that same scope. Sign-off must settle whether this explicit rejection is permitted under the broader shown-orphan invariant. `brief.md:196`, `brief.md:329`, `docs/design/specs/review-file/v1.md:864`, `docs/design/specs/review-file/v1.md:883`, `docs/design/specs/review-file/v1.md:1688`, `docs/design/specs/review-file/v1.md:1691`.

## Verification evidence

- The target’s base and patched blobs matched the diff. The base met the #203 precondition with 1,568 interim cells. After stash pop the independent checker found 3,360 unique cells, zero changed frozen outcomes, zero owned interim cells, zero failed pin spans, all 13 referenced proposal section anchors and no obsolete #199 or #204 references. The patched file passed `git diff --check` and the reverse-apply check. The tool expanded the tables and brief pins directly because the four binding harness scripts were unavailable. `patch.diff:2`, `brief.md:295`, `docs/design/specs/review-file/v1.md:802`.
- Local docs and spelling passed. The full local `nox -s gate` hit unavailable pip distributions for format, lint, types, tests and the distribution licence check. The frozen run completed all eight sessions and shows 2,141 tests passed, one skipped and 15 deselected. The separate pytest verification wrapper exited 77 because the bundle is docs-only, and the test-environment collection wrapper found no applicable changes. `review-local-gate.log:6`, `review-local-gate.log:77`, `gate-logs/C4-ci.log:96`, `gate-logs/C4-ci.log:127`, `gate-logs/C4-verify.log:10`, `gate-logs/C4-testenv-collect.log:10`.
- The brief records path-specific triage for merged #201, draft #207, and the rejected #199 and #204 attempts. A path log across all supplied refs returned only the synthetic base commit. The brief is the available evidence for the earlier merged and rejected work. `brief.md:388`.
- The written cases cover the eleven binding outcomes. C32 covers unchanged, omitted, `x` and `u`. C200 and C201 cover orphaning after a held review and retaining a repaired match with a shown copy. C202 and C203 cover stale and fresh rebind and reject. C158 covers restored and missing Q, C34 covers keeping and then ending coverage, and C160 shows a fresh orphan left at `?` while another decision records. C204 now gives a valid withdrawal instruction for `no_create`, and C205 checks the held replay against later decisions. These were traced through the specification. `docs/design/specs/review-file/v1.md:1569`, `docs/design/specs/review-file/v1.md:1571`, `docs/design/specs/review-file/v1.md:1690`, `docs/design/specs/review-file/v1.md:1692`, `docs/design/specs/review-file/v1.md:1702`.

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — issue #204 v5 (docs only: `docs/design/specs/review-file/v1.md`)

Scope: the patch to `v1.md` only. The C4 gate is green (`gate-logs/C4-ci.log`: `nox -s gate`, docs included). C4-verify is UNVERIFIABLE because the patch is docs only, as the brief expects. The harness checkers for (T), (R), (K) and (8) do not appear in `check-gates.json`, so I approximated (T)'s coverage and (K)'s pins with my own scratch parser over the patched table (`v1.md:802-864`). The `applied`/`repaired` cells have **no gaps and no overlaps**, and **every brief pin holds**. `grep -c "#199\|i199\|#204\|i204"` prints `0` (P). Both carry-forward findings from round 3 are addressed: G2's "still holds" condition (`v1.md:908-914`, C205 at `v1.md:1707`), and C204's comment, which no longer names `x` under `no_create` (`v1.md:968-971`, `v1.md:1706`).

## Findings

- NEEDS-HUMAN [impl] — **The held `count` counts the wrong thing, so G2 accepts an identical copy the review never showed.** `v1.md:603-604` defines `count` as "the number of entries the line R2 shows it on stands for". G2 (`v1.md:915-919`) then lets the held identity "resolve to at most as many entries as the record's `count`". R2 groups entries by **fingerprint**, not identity. Entries with equal fingerprints and *different* identities share a line (`v1.md:411-415`; C18 at `v1.md:1555`: one line, number 2, two identities with `count` 1 each).
  - **Concrete failing case:** an `approved` row has a `chosen` match on a hand-written entry H. An Autobook-created entry A then appears with H's fingerprint but its own `autobook-id`. The next review shows H and A on one line, so the match is held with `count` 2, although H's identity resolves to one entry. The user then adds an exact copy of H. H's identity now resolves to 2, which is ≤ `count` 2, so the unchanged save is accepted at `decide`. This contradicts the brief's A9/G2 ("the identical copies the review showed … and no more. A further copy … refuses") and `v1.md:917-919` itself.
  - **Related gap:** the held form has no fingerprint, yet G2 "checks the fingerprint" (`v1.md:917`) and stage 1 takes everything "from the record alone, never from a line" (`v1.md:607-608`). The spec never says where G2 gets the shown fingerprint.
  - **Fix:** define `count` as the `count` of the held identity's element in that line's `entries` (R3 already records that per identity/fingerprint pair, `v1.md:580-581`). State that G2 takes the fingerprint from that same element. Add a C200 variant with A and H.
- NEEDS-HUMAN [human] — **Decision 2's no-op also accepts a review that showed an *earlier* orphan.** The brief says "under a review that showed **the current** orphan (Offer `orphan`) → `no-op`". The cell at `v1.md:855` keys only on Offer `orphan`, and L3 deliberately skips non-recording cells (`v1.md:893-895`). So C159 (`v1.md:1691`) accepts F8, which recorded `orphaned_claim` Q, against the current orphan on Q′. Its stated reason, "F8 shows the row orphaned", is not true of *this* orphan.
  - C156's later review also predates the current orphan, but under Offer `other` it gets exit 5 (`v1.md:856`). Two stale reviews therefore get opposite outcomes.
  - The no-op records nothing and drops no claim, so nothing unsafe is accepted. The human should still decide one of two things: confirm this reading of "showed the current orphan", or extend L3's `orphaned_claim` comparison to this cell. In either case the C159 wording should match the decision.
- **(No tag, considered and not refuted.)** The old held review that silently reversed a newer choice (the round-3 C5 finding) is closed. I tried these paths:
  - `x` then a re-chosen Q: G2 accepts, which is correct because it is the same choice.
  - A `chosen`→`search` flip, as in C168: G2 refuses on `match_source`.
  - `pending`/`rejected` after withdrawal: the table records, and G2 refuses (C205).
  - The held row applied in the meantime: the `applied`/`Same = yes` no-op at `v1.md:804` records nothing.
  
  None of them reverses a later decision.
- **(No tag, considered and not refuted.)** L3 (`v1.md:883-895`, C202/C203) compares identity only. In an ABA sequence (Q edited to Q′, reverted, then edited to Q*), F8 still passes L3, because the claim orphaned now is again the one on Q. The `x` releases the same claim, and an `m` is still held to the predicate and fingerprint by G2. This matches the brief's A10 as written, so I am not raising it.
- **(Not a refutation.)** The red→green for (R) and (K) is asserted in the brief and in `build-notes.md`, which I was not given. Neither appears as a row in `check-gates.json`. My own approximate parse agrees that the patched table is complete and satisfies the pins. Treat the binding (T)/(R)/(K)/(8) outputs as something the reviewer must confirm in `build-notes.md`, not as gate evidence.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory): issue 204, review-file applied rows, orphan repair and pre-marking

**Attacker-reachable inputs this diff touches:** the review file as handed back (threat model, *Where untrusted input enters* item 5), with the memo and payee text it echoes (item 1), and the ledger's other writers (item 4), through identical copies and edited entries that drive the held-match, orphan and L3 rules. The patch only changes the spec (`docs/design/specs/review-file/v1.md`); it ships no code. Every finding is therefore against the design. The threat model's *Known gaps* allows that: "a finding against a designed-only one is a finding against the design".

## Findings

- NEEDS-HUMAN [impl] — **Low on the threat model's scale. If it is read as a pick between several candidates, the nearest class is High.** Where: `docs/design/specs/review-file/v1.md:325-336` (R1 lets `m` stand on the `held_match` line under `no_chosen_match` and `fx_confirmation`), together with `:815` (decide-table cell `pending … match` → record the chosen match) and `:908-913` (the G2 guard "only where the row still holds it", which covers the *held* form only).
  - **Who controls the input:** the review file as handed back, here a stale but still current review. A decision does not give a row a new revision (`:1527`), so the exit-3 refusal does not catch it.
  - **What goes wrong:** The spec says a pre-marked `m` under `no_chosen_match` or `fx_confirmation` (on a line whose `fx_offered` is `false`) is legal because it is "the same choice seen again". Nothing checks that the row still holds that choice when `decide` runs. Take a row whose recorded `chosen` match is on Q and whose offer is now `no_chosen_match`, for example because a second entry R now passes the match predicate (§8.2 "Ambiguous or absent → queue. Never guess", C88):
    1. `review-file` writes F with `m` pre-marked on Q's line.
    2. The user withdraws the match through another file, or through F saved with the `m` cleared. The row becomes `pending` and Q is released.
    3. F is later saved unchanged.
    4. Stage 1 accepts the `m` (its line is the one `held_match` names), and the cell at `:815` records a **new** chosen match on Q, under an offer that refuses `m` on every other line.
  - **Contrast with the held form:** for a held match the patch closes exactly this path ("a held match keeps a recorded match and never chooses one", C205). The visible pre-mark is left open. C34 accepts a re-choice after withdrawal, but under `no_create`, where `m` is offered anyway. No case covers `no_chosen_match` or `fx_confirmation`.
  - **Impact:** no unapproved ledger write. The `m` is visible in the saved file, so it is the user's intent, and G2 still re-checks Q: one entry, the predicate, the fingerprint and no other claim. The cost is the ambiguity and multi-currency exemption being reached by a choice that is no longer "seen again".
  - **Suggested fix:** extend G2's "only where the row is `approved` and still holds the match the review held" condition to a pre-marked `m` that is legal only through the `held_match` exemption. Otherwise exit 5. Add a case next to C205: F7-like file, `m` cleared via another file, then F saved unchanged under `no_chosen_match` → exit 5. If the maintainers mean to accept the re-choice, the spec should say so and give the reason next to question 12.

## Checked, no finding

- **Display vs. record, held match (`:740-748`, `:408-436` in the diff).** A row left at `?`, or omitted, decodes to `match`. G2 accepts it only on an `approved` row that still holds that entry with that `match_source` (C205). So it never records a decision the user did not already record, and a further copy or an edit refuses the file (C200). The `#` comments are free text that the parser takes nothing from. A memo shaped like "`#   match kept, not marked`" can steer nothing, because the held state comes from the review record (`entry`, `count`), never from a line.
- **Exactly-one rule at `decide` (question 31; `:921-925`).** The departure applies at `decide` only. `apply`, the read-back, recovery and `resolve` still require exactly one entry, and §18.1 queues the row. A match creates no entry, so this cannot double-book. It is a deliberate departure, already raised for a 0005 amendment, so it is not a new finding.
- **Orphan repair and L3 (`:847`, `:863`, the L3 bullet).** The record's `orphaned_claim` must equal the row's live `matched_entry`. A review written before a later orphan therefore cannot rebind or reject it (C202, C203). Reject of an applied row leaves the ledger byte-identical and relinquishes the row, which is consistent with *What must hold* on undo.
- **Withdrawal of a repair (`:854`).** It restores `applied` from `human_correction`. The claim is live only where the former entry resolves and passes under the writer lock, and nothing is written to the ledger. This is maintainer decision 7 (question 30), so it is settled.
- **Pre-marking `m` on a multi-currency account (question 12).** The spec reads §7 and §12 as pre-marking `a`. A re-written `m` proposes nothing the user did not decide, and the spec states this as an interpretation for a 0005 amendment. LLM, ambiguity-flag and `a` pre-marking (the Medium classes) are unchanged: no `a` is added on a re-review.
- **Privacy.** The new examples (F7, F10, E6) use synthetic merchants ("ZETA MARKT"), synthetic hashes and generic account names. There is no IBAN, real memo, document content or credential, and no model or remote path is touched.
- **Money.** The examples are display strings only. No rules-file amount and no arithmetic is introduced.
- **Gates.** `C4-ci` (`nox -s gate`) passed. `C4-verify` is unverifiable because the patch ships no test, which is expected for a docs-only change. The spec's own case table (C24–C34, C150–C169, C200–C205) is the test plan, and its one gap is the finding above.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Decide whether an explicit `x` from a review written before any orphan may release a later orphaned repair. The brief limits L3 to orphan offers but also requires a review to have shown the orphan it decides (`brief.md:196`, `brief.md:329`, `docs/design/specs/review-file/v1.md:864`). Confirm the path-based prior-art record, which the single-commit checkout cannot substantiate (`brief.md:388`).
- [ ] C4 Verification (red→green) — Confirm the binding (T), (R), (K) and (8) checker results. Their scripts and captured outputs are absent from this bundle. The independent re-run found zero owned interim cells, zero failed pins and all 13 proposal anchors, and the frozen general CI run passed (`brief.md:366`, `gate-logs/C4-ci.log:127`).
- [ ] C5 Causal adequacy — Preserve the latest match when a re-review is saved unchanged. In F7, the generated `m` on Q can silently replace a later choice of R and release its claim (`docs/design/specs/review-file/v1.md:1495`, `docs/design/specs/review-file/v1.md:815`, `docs/design/specs/review-file/v1.md:898`).
- [ ] T5 Judgment — Cover a new equal-fingerprint copy with a different canonical identity. C200 exercises copies that increase the held identity’s count, so it misses extra entries on the same R2 line that pass G2’s identity cap (`docs/design/specs/review-file/v1.md:406`, `docs/design/specs/review-file/v1.md:915`, `docs/design/specs/review-file/v1.md:1702`).
- [ ] Validation — fitness-to-purpose — Confirm A9’s decide-only exception to proposal 0005. An unchanged review can preserve a recorded match while an identical copy remains, with apply deferring a match whose identity still resolves to multiple entries (`docs/design/specs/review-file/v1.md:1955`, `docs/design/proposals/draft/0005-beancount-ledger.md:1469`).
- [ ] **The held `count` counts the wrong thing, so G2 accepts an identical copy the review never showed.** `v1.md:603-604` defines `count` as "the number of entries the line R2 shows it on stands for". G2 (`v1.md:915-919`) then lets the held identity "resolve to at most as many entries as the record's `count`". R2 groups entries by **fingerprint**, not identity. Entries with equal fingerprints and *different* identities share a line (`v1.md:411-415`; C18 at `v1.md:1555`: one line, number 2, two identities with `count` 1 each).
- [ ] **Decision 2's no-op also accepts a review that showed an *earlier* orphan.** The brief says "under a review that showed **the current** orphan (Offer `orphan`) → `no-op`". The cell at `v1.md:855` keys only on Offer `orphan`, and L3 deliberately skips non-recording cells (`v1.md:893-895`). So C159 (`v1.md:1691`) accepts F8, which recorded `orphaned_claim` Q, against the current orphan on Q′. Its stated reason, "F8 shows the row orphaned", is not true of *this* orphan.
- [ ] **Low on the threat model's scale. If it is read as a pick between several candidates, the nearest class is High.** Where: `docs/design/specs/review-file/v1.md:325-336` (R1 lets `m` stand on the `held_match` line under `no_chosen_match` and `fx_confirmation`), together with `:815` (decide-table cell `pending … match` → record the chosen match) and `:908-913` (the G2 guard "only where the row still holds it", which covers the *held* form only).
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/specs/review-file/v1.md)
- [x] **Decision 1 / A9 conflicts with 0005, and 0005 is out of scope.** The brief lets G2 accept a held match whose identity "may resolve to the entry plus the identical copies the review showed on that line" (brief, Decision 1 › G2). 0005 says the opposite in two places, both outside this patch's reach:
- [x] **The held record is self-contradictory about which line it names.** The brief says the record names no line: "`held_match` names no line (A1 widened again)". Two other rules in the brief need a line:
- [x] **A9 silently changes #203 outcomes that the brief says are frozen, and (R) cannot see it.** The brief claims "Every cell outside `applied`/`repaired` keeps #203's outcome" and "#203's cells are frozen". That holds for the table rows, but A9 changes which row a held `approved` `chosen`/`rebound` row reaches. Example: a held row whose claim is orphaned after the review, saved with `?`.
- [x] **`applied`, `Same = yes`, under the offer `orphan` is decided against #203's analogue and is not pinned.** S2 says "`Same = yes` → `no-op` (§8.2's retry, also while orphaned)". Every K3 retry pin fixes `Offer=other`, so `Status=applied; Orphaned=yes; Offer=orphan; Decision=match; Same=yes` is covered by no pin. #203 decides the `approved` twin of that cell as exit 5, because "the marked entry is the row's own orphaned entry, edited since the review" (`v1.md:763`). 0005 §8.2 says "nothing else is accepted for an orphaned row" (`:1442-1443`). Either pin the applied cell and justify the no-op against `:763`, or align it with exit 5. As written, the S2 wording and the #203 precedent disagree, and (K) cannot tell which one is right.
- [x] **Most of what this iteration changes has no red→green.** The brief's own dry-run says that on the v3 table (K) fails on one pin only, decision 2 under the offer `orphan`. Decisions 1 and 3, C5 (*Changes* item 6) and T5/C34 (item 7) are all "left to judgement" (brief, Falsifiability). In practice, the criterion for whether v4 fixed the v3 rejection is one table cell plus reviewer reading. That gap matters because decision 1 and L3 are what v3 was rejected for. Consider extra pins that (K) can express, for example the `approved` `chosen`/`rebound` `match`/`Same=yes` cells that held decoding now relies on. Also consider a binding list of case IDs with expected exits, which a reviewer can tick off mechanically.
- [x] **Changes item 6 (C5) adds behaviour beyond the five decisions and reaches the writer.** "If Q resolves and passes again … the claim is live, and the pause clears unless another claim or a provisional rebind causes it." Clearing the pause is the writer's or apply's concern. The brief's own scope limits that to "one sentence and a pointer to #129", and the base says the pause "is not a column … `apply` queues what it bars (… [#129])" (`v1.md:735-738`). This is a second semantic change, a live-state-dependent restore, inside a cell that (R) only checks as `record`. The brief should either confine it to the `decide` record and leave pause clearing to #129, or list it as an amendment in (A).
- [x] **A citation range is off, and it feeds the (A)/(C) line lists in `build-notes.md`.** The brief cites "the decide table `:740-796`", but the table ends at `v1.md:792`. Lines `:794-796` are the *Live checks* preamble. Minor, but Do is told to list every amendment "with its lines on the base tree", so the brief should give `:740-792`.
- [x] C3 Change — Decide whether to authorize the C138 fixture rewrite and the R5 rule that keeps existing unrelated judgements when marks are suppressed. The brief protects existing cases and authorizes suppressing the printed `u`. The R5 addition also changes what a saved `-` can withdraw (`brief.md:100`, `brief.md:125`, `docs/design/specs/review-file/v1.md:1520`, `docs/design/specs/review-file/v1.md:960`).
- [x] T5 Judgment — Confirm the rejected rounds were checked for this exact file. The path search confirmed merged PR #201, while the brief refers to #203 for the rejected v4–v6 evidence (`brief.md:190`). [Merged PR #201](https://github.com/Ralphovi/autobook/pull/201)
- [x] `docs/design/specs/review-file/v1.md:803`: an `approved`/`repaired` row whose claim on the repair's entry is orphaned, decided `keep`/`omitted`, gives **exit 5 for the whole file**. This hits the rubric's *Failure granularity* class (a per-row problem halts the batch). **Concrete failing case:** after C153, the user edits Q′ into Q″. `review-file` writes a fresh F9 (the row gets offer `orphan` and `held_match` `null`, so nothing is pre-marked). The user marks `a` on unrelated rows and leaves `c9e2d5` at `?`. The whole file is refused, and so is every other current review that lists the row, until the user marks `m` or `x` on it. This conflicts with 0005 §8.2 (`0005-beancount-ledger.md:1483-1484`: "Leaving the row at `?` keeps the orphan, and matching in that account stays paused"). It also departs from the table's own per-row rule for the same orphan-keeping situation, `v1.md:756`: an `approved` `chosen`/`rebound` row that is orphaned gets `no-op` with a report. Brief pin "v5 decision 7, orphaned" requires this outcome, and Q30 (`v1.md:1758`ff) acknowledges it. A human should confirm that whole-file refusal is meant, and that a per-row no-op plus report (as at :756) was considered and rejected.
- [x] `v1.md:810` (and `:795` for `rebound`) against `v1.md:772`: a stale `orphan` review is handled in opposite ways. Row :772 refuses a different `m` under a rebound row that is orphaned again, because "the offer `orphan` does not record which orphaned claim the review showed" (shown by C140, `v1.md:1522`, last step). Rows :810 and :795 *record* the same kind of input. **Concrete case:** after C153, the user edits Q′ into Q″. F8, written before the repair and showing the orphan on Q with lines Q′ and R, is still current. F8 saved with `m` on `c9e2d5.m8a1d6c3f5e20` (R) reaches :810 and records a re-rebind to R, although F8 never showed that Q′ had been edited. No case shows this. C160 (`:1542`) and C169 use fresh reviews only. Q30 mentions the hazard in general terms ("a review of an earlier orphan that is still current can rebind, or reject, such a row too"). The point-7 pin forces the :795 outcome. Still, the reason :772 refuses applies equally to :810, which is not pinned. A human should decide whether :810 should refuse as :772 does, or whether the asymmetry should be shown by a case.
- [x] C32 (`v1.md:1419`): a re-review saved **unchanged** withdraws a recorded `chosen` match (`pending`, Q released) when R2 merges Q with an identical copy. That breaks the brief's own *Invariant to restore* ("A re-review of a decided row, saved unchanged, never withdraws or changes what was decided"). The brief's (S2) also says "nothing pre-marked where no line stands for that entry alone (R2)". The builder followed (S2), so the brief contradicts itself. A human should choose between this withdrawal and some other outcome, such as a refusal or a no-op with a report like :756.
- [x] **The prerequisite isn't met, and the target tree doesn't have what the brief builds on.** `dependency-state.json` lists `"203": {"exists": true, "state": "PLANNED"}`. #203 is planned, not accepted. But the brief targets "Ralphovi/autobook @ main (built on the base that folds #203's accepted result)" and says "BASE ... `git show HEAD:…` before your change". On the target as it stands, `docs/design/specs/review-file/v1.md` has no decide table, no `interim` cells, no `held_match` (grep finds 0 hits for each) and no A1/A2/A3/A7 to widen. R4 is still a stub: `v1.md:639` "Specified in the next revision (#199)". If Do starts before #203's accepted tree is the base, the (R) red→green is meaningless: `check-table-ownership.py` has no owned cells to find interim. The brief's `HEAD:` fallback would also take a BASE that lacks #203. Hold this bundle until #203 is ACCEPTED, and make `$PDCA_VERIFY_BASE` (not `HEAD`) mandatory.
- [x] **I couldn't check the defect against the tracker thread.** My inputs had no `notes.json` and no `sources/`, only `brief.md` and `dependency-state.json`. The problem statement rests on the parent brief `results/issue_199/brief.md` and its v5/v6 sign-offs. Those are in the harness, not in this bundle. The brief makes the parent binding ("Where this brief and the parent differ, this brief wins"). Nobody at this stage can confirm that the #204 issue thread actually asks for the pause comment and the Open question 24/25 additions. A human should confirm the #204 thread before sign-off.
- [x] **(P) `grep -c "#199\|i199"` = 0 pulls in a deferral the brief doesn't assign.** On the target, `v1.md:1300-1311` (Left open: "The proposed automatic trade match is not in the review record") ends with "Both halves go to the next revision ([#199][i199]), with R4: the record must say which line was the proposed match, and the revision must say what a changed answer means when the file is read again". That question is about re-reading a decided row, which is this child's subject. The brief's In-scope list (Open questions 12, 24, 25 and the interim question) doesn't name it, and neither does #205's. If #203 doesn't re-point it, Do has to change it to reach (P)=0, which is an unplanned decision about `reviews.baselines`. Otherwise (P) fails. Assign it explicitly to #203, #204 or #205. The same check applies to `v1.md:42`, `:360`, `:639`, `:747`, `:810` and `:1196`: confirm that #203 re-points each one.
- [x] **Three changes are bundled as one.** The brief carries (1) deciding the `applied`/`repaired` cells (K3 and the Point 7 repair), (2) the pre-marking rule that closes Open question 12, with amendments A1, A2, A3 and A7 reaching *Conventions*, R3 `fx_offered`, *Fields* and *Scope*, and (3) Point 6/(f), the pause comment. The pause comment is a separate `review-file` output rule, and the brief itself says it "changes no stage 1 or stage 2 outcome". So (R) can't check it, and a reviewer has to judge it alone. The brief already rates difficulty as high. Point 6 could move to #205 or to its own child, which would shrink what Do has to get right.
- [x] **The scope list doesn't match the success criterion.** (S2) Point 6 requires that "the parent brief's exit-0 cases on `Aktiva:Bank:Waehrungskonto` each name the row kind that makes the second `m` legal". Those cases are edits to existing cases, presumably #203's or the parent's. But the In-scope case list is only "C150–C169, C24–C34 and C14", and Out-of-scope says "any cell outside (R)". If those cases fall outside that range, Do either breaks the scope or fails the criterion. List their case numbers.
- [x] **Some criteria can't be checked from this brief.** "(O), (6), (7), (8), (C): as in #203" points to gates defined only in #203's brief, which isn't in this bundle. Under "Left to judgement", every owned cell's outcome is checked by hand against 0005 §8.2 and §18.1. The only mechanical check is (R), and it only proves that the owned cells are no longer `interim` and that other cells didn't change. It doesn't prove they're right. Paste the (O) through (C) definitions in, and add at least one case per K3 branch with an expected exit code (accepted / exit 5), so a reviewer can check cells against cases rather than against prose.
- [x] **The withdrawal rule may conflict with the current Open question 12.** `v1.md:1190-1193` says that a withdrawn rebind "for a rebound orphan restores the orphaned claim and pauses matching in the account again". The brief's withdrawal rule makes `keep`/`omitted` on an orphaned `approved`/`repaired` row exit 5 instead. That reverses what the spec currently says. The brief records it as "v5 decision 7" plus a new Open question 25, but it doesn't say the closed Open question 12's text is being contradicted. The rewrite of Open question 12 should state the reversal and cite v5 decision 7, so the reviewer doesn't treat it as drift.
- [x] C1 Spec — Decide whether an unchanged review may withdraw a chosen match when identical entries prevent pre-marking. C32 withdraws the approval and releases the claim, which conflicts with the brief’s unchanged-review invariant (`docs/design/specs/review-file/v1.md:754`, `docs/design/specs/review-file/v1.md:1426`).
- [x] C3 Change — Confirm prior art by the changed spec’s file path before sign-off. The target exposes one synthetic base commit, and the brief names rejected parent rounds without a check of merged and closed work by path (`docs/design/specs/review-file/v1.md:750`).
- [x] C5 Causal adequacy — Decide whether an earlier review may authorize changes to a different orphan. After F8 repairs Q to Q′ and Q′ is edited again, F8 can reject the new orphan or rebind it to R even though it only showed the orphan on Q (`docs/design/specs/review-file/v1.md:810`, `docs/design/specs/review-file/v1.md:811`, `docs/design/specs/review-file/v1.md:1781`).
- [x] An R5 amendment falls outside the brief's permitted list. The brief's (C) says R5 is unchanged except by (A). A3 permits only "no `u` under a pre-marked row, and `-` on every other line" (`v1.md:950-952` here). The patch also changes R5's replacement semantics (`v1.md:964-970`): under a review whose `held_match` is `chosen`/`rebound`, a `-` no longer ends coverage, even after the user clears the `m`. The user must then wait for a review that does not pre-mark the row (C34). The change is defensible, because without it pre-marking would silently erase judgements, and it answers iteration 1's finding. But it is a behavioural change to R5 that (A) does not list, and (R)/(K) cannot see it. The human should accept it as an amendment or move it to #205/a follow-up.
- [x] Iteration 1's finding on `v1.md:785` cannot be fixed under the brief's own gate. The carry-forward asked Do to drop "…and an `applied` row is never booked again" from the now `unverified`-only row (still present at `v1.md:785`). I applied exactly that edit to a scratch copy and re-ran (R): **128 problems** ("cell outside this child changed", `unverified` cells). The binding checker compares outcome text, so Do correctly left the clause. This is not a builder defect. Route it to #205, which owns those cells, or let the human waive (R) for a wording-only change.
- [x] Low (no ledger change; a decision is lost without any visible sign). `v1.md:1426` (C32) and `v1.md:1606-1608` (question 12). **Input:** another ledger writer (threat model item 4). For example, the user's editor or Fava saves an identical copy of an entry the user already chose as a match. **What goes wrong:** R2 then shows the entry and its copy on one line, so `review-file` writes no `m` and `held_match` `null`. The user saves the re-review **unchanged**, and the row's approved chosen match is silently withdrawn: `pending`, match cleared, claim released. The brief's invariant to restore says that "a re-review of a decided row, saved unchanged, never withdraws or changes what was decided". The file gives no sign that saving it as written drops a recorded decision. Unlike the pause, no comment marks the row. Nothing reaches the ledger: the duplicated entry makes the next search ambiguous, so the row is queued (`?`), not pre-marked `a`. That keeps this Low. **Shows it:** C32 as written. E6, F1 saved with `m` on `c9e2d5.m2c8f4a6e1b97` and recorded; add a byte-identical copy of Q to the ledger; write a review; save it unchanged. Result: `c9e2d5` is `pending` with Q released. The behaviour is disclosed and follows the brief's point 5 rule ("nothing pre-marked where no line stands for that entry alone (R2)"). The human should decide whether that is acceptable, or whether `review-file` should add a `#` comment above such a row (as it does for the pause) or refuse the unchanged save, as question 28 does for orphans. Changing this moves a settled rule, so it is not an `[impl]` fix.
- [x] C1 Spec — Decide whether `x` from a review written before the current orphan may release a newly orphaned `approved`/`repaired` claim. The brief requires the review to have shown the orphan, but scopes L3 to offer `orphan`. Offer `other` still releases the claim (`brief.md:192`, `brief.md:323`, `docs/design/specs/review-file/v1.md:862`, `docs/design/specs/review-file/v1.md:881`).
- [x] C3 Change — Authorize G3’s widening explicitly: it preserves the stale-create refusal when an older review pre-marked a match that a later save changed to `search`, and criterion (C) reserves G3 changes to the listed amendments (`brief.md:258`, `docs/design/specs/review-file/v1.md:924`, `docs/design/specs/review-file/v1.md:1685`). Confirm the path-scoped prior-art record at sign-off (`brief.md:388`).
- [x] **Omitting a held row brings back a decision that another file has since reversed.** The decoding is at `docs/design/specs/review-file/v1.md:728` and `:740-748`, and is restated at `:967`. Stage 1 decodes "the file does not list the row" as `match` on the held entry, whatever the row's state is under the lock. E6 keeps several reviews current at once (C25, C141).
- [x] **The held-match comment says `x` "withdraws" the match, but `x` rejects the row.** The comment's content is set at `v1.md:956-966`, with F10's comment line in E6. C32 (`v1.md:1554`) states the outcome of `x`: `rejected`, no approval. A withdrawal under §10.3 and `:804` returns the row to `pending`, so the two differ.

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
- Iteration delta (if iterating): Rejected at v5 (5th attempt): the remaining problems are design questions the brief leaves open or contradicts, so another rebuild cannot settle them. Solve them in Plan: - Stale-review rule (C1): the brief both requires that a review has shown the orphan it acts on and scopes L3 to offer `orphan` only. Decide whether an `x` (or `m`) in a review written before the current orphan may release or rebind it under offer `other`, and state one rule that covers every offer. - Decision 2 (Low): pick one reading of "a review that showed the current orphan". Either the no-op also accepts an earlier-orphan review, or L3's `orphaned_claim` comparison extends to that cell. Make C156 and C159 consistent with that reading. - A9 vs proposal 0005 (exactly one entry): decide whether `decide` may keep a match whose identity resolves to the entry plus identical copies. If yes, route the 0005 amendment explicitly; if no, define the outcome instead (refuse, or no-op with a report). - Binding implementation points for the next Do: (1) an unchanged older review (F7, `m` on Q) must not replace a newer choice (R); extend G2's "row still holds what the review held" guard to generated `m` marks. (2) Held `count` = the held identity's element count, not the R2 line's; say where G2 gets the fingerprint; add a C200 variant with a different-identity same-fingerprint entry. (3) Pre-marked `m` that is legal only through the held_match exemption (no_chosen_match / fx_confirmation) → exit 5 if the row no longer holds that match; add a case next to C205. - Consider splitting (the plan review flagged three changes in one, and the patch is 82 KB in one file): applied/repaired cells · pre-marking with identical copies · pause comment.
- By / date: Eduard Ralph / 2026-12-13

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 7 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
