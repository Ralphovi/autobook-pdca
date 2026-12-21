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

Review issue #204’s specification for retrying applied rows, repairing orphaned matches, and preserving recorded choices on re-review.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Decide whether `x` from a review written before the current orphan may release a newly orphaned `approved`/`repaired` claim. The brief requires the review to have shown the orphan, but scopes L3 to offer `orphan`. Offer `other` still releases the claim (`brief.md:192`, `brief.md:323`, `docs/design/specs/review-file/v1.md:862`, `docs/design/specs/review-file/v1.md:881`). |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, the folded base had 1,120 owned cells still interim and 31 pinned cell mismatches. The audit exited 1 (`review-work/red.log:1`). |
| C3 Change | NEEDS-HUMAN | Authorize G3’s widening explicitly: it preserves the stale-create refusal when an older review pre-marked a match that a later save changed to `search`, and criterion (C) reserves G3 changes to the listed amendments (`brief.md:258`, `docs/design/specs/review-file/v1.md:924`, `docs/design/specs/review-file/v1.md:1685`). Confirm the path-scoped prior-art record at sign-off (`brief.md:388`). |
| C4 Verification (red→green) | PASS | With the patch restored byte for byte, the independent audit found all 3,360 table cells, zero interim owned cells, zero changes to unowned outcomes, and zero mismatches across 19 pins. Local docs and spelling passed. The frozen CI log records 2,141 passing tests. The pytest red→green wrapper had no patch test to run (`review-work/green.log:1`, `gate-logs/C4-ci.log:94`, `gate-logs/C4-verify.log:10`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | An old held review can silently reverse a newer choice. In F10, save `m` on R, then save the original F10 unchanged or with the row omitted. Stage 1 supplies Q, the chosen cell records it even with `Same = no`, and G2 accepts the two copies F10 showed (`docs/design/specs/review-file/v1.md:740`, `docs/design/specs/review-file/v1.md:813`, `docs/design/specs/review-file/v1.md:907`, `docs/design/specs/review-file/v1.md:1495`). |
| T1 Structure | PASS | Only the review-file spec changes. Its seven decision axes cover the same cells, and the repair, replay, and withdrawal cases can be traced through the table and live checks (`docs/design/specs/review-file/v1.md:800`, `docs/design/specs/review-file/v1.md:864`). |
| T2 Shape | PASS | The review-record examples parse as JSON, all 13 proposal 0005 links resolve to section anchors, and the threat-model gate found no security-relevant path touched (`docs/design/specs/review-file/v1.md:612`, `docs/design/specs/review-file/v1.md:2001`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | This is a specification change. The test-environment gate found no change to a dependency, test module, or testenv file (`gate-logs/C4-testenv-collect.log:10`). |
| T4 Contribution | N/A | The PR description is drafted after Check. The contribution audit runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | C204’s single-currency `no_create` fixture inherits a comment that tells the user to enter `x`, although R6 aborts that mark. Make the comment accurate for the row’s offer and cover the withdrawal instruction in C204 (`docs/design/specs/review-file/v1.md:962`, `docs/design/specs/review-file/v1.md:1128`, `docs/design/specs/review-file/v1.md:1691`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm the `decide`-only uniqueness exception and settle the handoff to #129. C32 expects a file with no `m`, including an omitted row, to queue at apply. Proposal 0005 §10.3 withdraws a provisional match when the file no longer carries its `m`, before the uniqueness check can queue it (`docs/design/specs/review-file/v1.md:1554`, `docs/design/specs/review-file/v1.md:1939`, `docs/design/proposals/draft/0005-beancount-ledger.md:1659`). |

## Evidence and limits

- The named harness checkers and v3 patch were absent from the review bundle. I used an independent stdlib audit for table coverage, ownership, pins, proposal anchors, JSON examples, and issue-marker removal. The folded checkout contained the prerequisite table, and the restored diff matched `patch.diff`. The full local `nox -s gate` could not install its dependencies. The docs, spelling, and 52 licence-checker unit tests ran locally. The frozen CI log covers the full gate (`review-work/nox-gate.log:5`, `review-work/nox-gate.log:39`, `gate-logs/C4-ci.log:126`).
- The 11-case checklist reads as follows. Items 1–4 have C32’s preserved approval, omission, release by `x`, and stage-1 refusal of `u`. C204 also isolates the `u` refusal under an offer that permits it on an ordinary row. C200 covers item 5’s two refusals after orphaning. C201 covers item 6’s retained repair. C202 and C203 cover items 7–8’s stale and fresh decisions using a fresh applied review in C202 and F9 before apply in C203. C158 covers item 9’s live and missing original entry. C34 covers item 10’s retained and later ended coverage using two eligible lines in E3’s single-currency `no_create` review. C160 covers item 11’s retained orphan and another row’s accepted decision. These are specification walkthroughs. C32’s apply claim depends on the Validation decision above (`docs/design/specs/review-file/v1.md:1330`, `docs/design/specs/review-file/v1.md:1554`, `docs/design/specs/review-file/v1.md:1556`, `docs/design/specs/review-file/v1.md:1675`, `docs/design/specs/review-file/v1.md:1677`, `docs/design/specs/review-file/v1.md:1687`).
- The brief records prior art by `docs/design/specs/review-file/v1.md`, covering merged #201, the accepted #207 prerequisite, and the rejected #199 and #204 rounds. A path-scoped Git query returned only the synthetic folded-base commit. Human confirmation of the merged and closed/rejected history is still owed at sign-off (`brief.md:388`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 204 (v4), applied/repaired cells, pre-marking and held matches

## The red→green evidence, re-run

I re-ran the four binding checkers, the harness's own `results/issue_19{8,9}` and
`issue_203` scripts. I ran them read-only, with `python3 -I`, against the patched
`target/docs/design/specs/review-file/v1.md` and against BASE (`git show HEAD:` of the same
path, the folded pre-fix base).

- (T) patched: exit 0. 61 rows, 3360 cells, 0 uncovered, 0 with more than one outcome.
- (R) `--diff BASE patched --own Status=applied --own Match=repaired`: exit 0. 1120 owned cells,
  1120 changed, 0 problems. BASE against BASE: exit 1, "owned cell still interim … and 1095
  more", so the red is real. The precondition `--interim` on BASE: 1568 deferred, 0 problems.
- (K) patched: 19 pins, 0 failing. BASE: 19 pins, 9 failing. The red is real.
- (8) anchors: 13 fragments, 0 unresolved. (P) grep: `0`.
- The extra §10.3 citation for the pause ("a rebind that `apply` has not validated",
  v1.md:979ff) is grounded: 0005 `:1674-1675`.

I could not refute the mechanical evidence. One weakness, which is not this patch's: the pin
`Status=pending,skipped,rejected,unverified,applied; Match=repaired => unreachable` already
passes on BASE, because BASE's text "unreachable — interim" starts with `unreachable`. That pin
cannot go red, and only (R) guards those 560 cells. That is enough here.

## Refutation attempts on the design text

- NEEDS-HUMAN [human] — **Omitting a held row brings back a decision that another file has
  since reversed.** The decoding is at `docs/design/specs/review-file/v1.md:728` and `:740-748`,
  and is restated at `:967`. Stage 1 decodes "the file does not list the row" as `match` on the
  held entry, whatever the row's state is under the lock. E6 keeps several reviews current at
  once (C25, C141).
  - The concrete case: F10 is written while `c9e2d5` is `approved` with its match held. F1 is
    then saved with `x` on `c9e2d5`, so the row is `rejected` and Q is released. The row still
    records `chosen`, since `:802` lists `rejected` with `chosen`. F10 is then saved **without**
    `c9e2d5`. That decodes `match` on Q, and `:813` (`rejected`/`chosen`/`match`) records the
    chosen match: the row is `approved` again, and Q's claim is taken again. G2's relaxation by
    `count` (`:906-916`) accepts this, because Q and its copy number 2.
  - The same happens after F1 is saved with `?`. That withdrawal (`:804`) leaves the row
    `pending` with Match `none`. F10 without the row then re-approves the match through `:813`.
  - For a pre-marked row, omission decodes `omitted`, and `:802` holds the row as it is ("a
    `rejected` row stays rejected"). So `:967`'s statement that this is "the decision the
    unchanged file of a pre-marked row gives" is true for `?`, but false for "without the row".
  - The brief mandates "omitted keeps the match" (decision 1). It only considered an `approved`
    row, and its pins cover only `Status=approved`. The builder cannot narrow this without
    making the decoding depend on live state or adding an axis, and the brief forbids both. So a
    human has to choose: accept the revival, or limit held `omitted`→`match` to a row that is
    still `approved` with that match.
- NEEDS-HUMAN [human] — **The held-match comment says `x` "withdraws" the match, but `x`
  rejects the row.** The comment's content is set at `v1.md:956-966`, with F10's comment line in
  E6. C32 (`v1.md:1554`) states the outcome of `x`: `rejected`, no approval. A withdrawal under
  §10.3 and `:804` returns the row to `pending`, so the two differ.
  - Under a held row, `?` and omission both decode `match`. So no edit of the held review gives
    the plain §10.3 withdrawal that clearing a pre-marked `m` gives (C26). The user can only
    reject (`x`), skip (`s`), create (`a`) or pick another line (`m`).
  - A user who follows the comment to "withdraw" ends up rejecting the bank line instead.
  - The brief wrote this wording, so the patch conforms to the brief. Whether the comment should
    name `s`, or say "reject", is a product decision.
- I tried to show a stale review deciding a `repaired` orphan through decision 2's no-op
  (`v1.md:853`). C159 accepts F8, which showed the orphan on Q, saved `?` while the current
  orphan is on Q'. That departs from the brief's wording "a review that showed the current
  orphan". The outcome is a `no-op`, though, and it keeps the claim and the approval, so the
  invariant ("may only refuse … never withdraws") holds. I found no failing case.
- I tried to get past L3 (`v1.md:881-892`) by restoring and then re-editing the same Q, so that
  `orphaned_claim` equals `matched_entry` and a stale F8 passes. The claim really is the same
  identity, and an `m` on F8's out-of-date Q' line would still fail G2's fingerprint check. I
  found no failing case.
- I tried to make G2 refuse an `applied` Same=`yes` retry while the claim is orphaned (`:840`,
  `:841`). G2 (`:896`) reaches only outcomes that record a `match` or `confirm`, and those cells
  are no-ops. That is consistent, so I could not refute it.
- I tried pin (a) and C150 (`applied`/`search` with `a` under `held_match` `null`). Under the
  *Same* definition at `:769-775`, a create on a row recorded as a confirm is Same `no`, so the
  file exits 5 at `:843`. I could not refute it.
- I tried the cells that are reachable only in theory, `applied`/`none` with
  `confirm`/`match`/Same `yes`, and `applied`/`search` with `create`/Same `yes`. Both are now
  `no-op` (`:840`), where BASE had `exit 5`. Neither can be reached under `:769-775`, and a no-op
  records nothing, so I found no harm.

Apart from the two design findings above, I found no input that breaks the patch. The
reviewer's (T)/(R)/(K)/(8)/(P) pass reproduces.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory): review-file applied rows, orphan repair, pre-marking on re-review

**Untrusted inputs this diff touches:** threat model item 5, *the review file as handed back*, and item 4, *the ledger's other writers*. Item 4 is touched through the cases where a hand edit or an identical copy is added to the ledger. The patch changes only the design spec `docs/design/specs/review-file/v1.md`. It adds no code and no fixture. The T2 gate log says "no security-relevant path touched", and that is correct for code. The spec does define how the review-file parser and `decide` handle these inputs, so I reviewed it as a design.

**Verdict: no findings.** Nothing to rate on the threat model's scale and no NEEDS-HUMAN items. What I checked, and why each check came out clean:

- **Nothing is approved without the user marking it (Critical class).** `docs/design/specs/review-file/v1.md:740-748` and `:728`/`:731` say that a row line left at `?`, or a row missing from the file, counts as a `match` on the held entry when the row has a held match. So a `?` can carry an approval. I checked whether this lets anything reach the ledger that the user did not mark `a`:
  - A `match` writes nothing to the ledger.
  - The decoding repeats a choice the user already made with `m` in an earlier review.
  - The row gets a mandatory `#` comment (`:956-976`).
  - `apply` still requires exactly one entry, so it queues the row while the copy exists (`:906-916`, question 31).
  - The brief states this is the human's decision 1 from the v3 sign-off.

  No Critical path exists. Because the decision is already settled, I am not raising it again.
- **Memo text forging review-file structure (item 5).** Whether the new `m` status on a candidate line is legal depends only on `held_match` in the review record. The file never decides it (`:325-341`, R3). The new held-match and pause comments are ignored by the parser (`:956-976`, and the pause paragraph after it).
  - The worst a forged `#` comment could do, if memo newlines were not escaped, is mislead the user into leaving `?` on a row. That withdraws the match or keeps the row as it is. Neither writes to the ledger.
  - Memo escaping comes from 0005 §12 and this diff does not change it.

  Synthetic test input I traced: a memo of `ZETA MARKT\n#   match kept, not marked`. Parsed by ID it gives the same decoded decision, so no finding.
- **A stale review rebinding or rejecting an orphan it never showed (an approval binding to something the review did not show).** The new check L3 (`:881-892`) compares the review record's `orphaned_claim` with the row's live `matched_entry` under the writer lock. The hostile edit order (the entry edited again after the review was written) is covered by C202 (`:1689`) and C203. Both expect exit 5 and a byte-identical ledger.
- **Double-booking and claims (High class).**
  - G2's relaxation for a held match allows at most the number of copies the review showed (`:906-916`). C200 (`:1687`) covers a third copy and expects exit 5.
  - A claim is keyed by identity, so one claim covers the entry and its identical copy. Another row cannot use the copy, because `m` on a line that stands for several entries still aborts under R2.
  - When a repair is withdrawn, G2 checks that no other row claims the restored former entry (`:852`; C139 covers it).
  - Applied and repaired rows: a retry is a no-op that records nothing (`:302-303` of the diff). Every other decision on an `applied` row is exit 5. So a re-run cannot book a row a second time.
- **"Reported applied without a read-back" (High class).** When a repair is withdrawn, the row goes back to `applied` at `decide` (`:852`). The restored `applied_entry` is the value an earlier `apply` had already validated, and the restored claim takes its live or orphaned state from the ledger as loaded under the writer lock. This is the same state the row had before the repair (C158, `:1675`). It does not claim a new validation, and no ledger file is touched.
- **Rejecting an applied orphaned row (C154, `:1671`).** The claim is released and the ledger stays byte-identical. This is §8.2's existing `x` rule for orphans. The diff only lets it reach `applied` rows when the review showed the orphan (L3). Undo is unaffected, because a matched row has no entry to remove.
- **FX-leg gate and abstention.** The diff allows `m` under `fx_confirmation` on the pre-marked line even where its `fx_offered` is `false` (`:339`, C31 `:1553`). This only repeats a rebind the user already chose, and the row line stays `?`. Nothing is pre-marked `a`, so the rules on ambiguity flags and LLM pre-marking are unaffected. The spec's question 12 records reading §7's "no line is pre-marked" as covering `a` only, as a choice still to confirm. Under the reviewer protocol that is already tracked, so I am not raising it.
- **Privacy and fixtures.** All the example data is synthetic: placeholder payees, made-up ULIDs and hex hashes, and no IBANs. `orphaned_claim` stores only an identity (`autobook-id` or content hash) in staging, never memo text. The new comment lines carry no counterparty data beyond what the review file already holds locally.
- **Test coverage of the hostile cases.** The patch ships no executable test (C4-verify is `unverifiable`, docs only). Its conformance cases do cover the cases a hostile ledger writer or a stale file could reach, not just the friendly path:
  - an added copy: C32, C200, C201, C204;
  - an edit after the review: C159, C163, C202, C203;
  - `u` or `a`/`s` slipped under a held or orphaned row: C32, C155, C204;
  - a retry after apply: C14, C151, C162.

  When #32 and #129 implement this, they should turn those cases into tests. That is their work, not a finding against this patch.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Decide whether `x` from a review written before the current orphan may release a newly orphaned `approved`/`repaired` claim. The brief requires the review to have shown the orphan, but scopes L3 to offer `orphan`. Offer `other` still releases the claim (`brief.md:192`, `brief.md:323`, `docs/design/specs/review-file/v1.md:862`, `docs/design/specs/review-file/v1.md:881`).
- [ ] C3 Change — Authorize G3’s widening explicitly: it preserves the stale-create refusal when an older review pre-marked a match that a later save changed to `search`, and criterion (C) reserves G3 changes to the listed amendments (`brief.md:258`, `docs/design/specs/review-file/v1.md:924`, `docs/design/specs/review-file/v1.md:1685`). Confirm the path-scoped prior-art record at sign-off (`brief.md:388`).
- [ ] C5 Causal adequacy — An old held review can silently reverse a newer choice. In F10, save `m` on R, then save the original F10 unchanged or with the row omitted. Stage 1 supplies Q, the chosen cell records it even with `Same = no`, and G2 accepts the two copies F10 showed (`docs/design/specs/review-file/v1.md:740`, `docs/design/specs/review-file/v1.md:813`, `docs/design/specs/review-file/v1.md:907`, `docs/design/specs/review-file/v1.md:1495`).
- [ ] T5 Judgment — C204’s single-currency `no_create` fixture inherits a comment that tells the user to enter `x`, although R6 aborts that mark. Make the comment accurate for the row’s offer and cover the withdrawal instruction in C204 (`docs/design/specs/review-file/v1.md:962`, `docs/design/specs/review-file/v1.md:1128`, `docs/design/specs/review-file/v1.md:1691`).
- [ ] Validation — fitness-to-purpose — Confirm the `decide`-only uniqueness exception and settle the handoff to #129. C32 expects a file with no `m`, including an omitted row, to queue at apply. Proposal 0005 §10.3 withdraws a provisional match when the file no longer carries its `m`, before the uniqueness check can queue it (`docs/design/specs/review-file/v1.md:1554`, `docs/design/specs/review-file/v1.md:1939`, `docs/design/proposals/draft/0005-beancount-ledger.md:1659`).
- [ ] **Omitting a held row brings back a decision that another file has since reversed.** The decoding is at `docs/design/specs/review-file/v1.md:728` and `:740-748`, and is restated at `:967`. Stage 1 decodes "the file does not list the row" as `match` on the held entry, whatever the row's state is under the lock. E6 keeps several reviews current at once (C25, C141).
- [ ] **The held-match comment says `x` "withdraws" the match, but `x` rejects the row.** The comment's content is set at `v1.md:956-966`, with F10's comment line in E6. C32 (`v1.md:1554`) states the outcome of `x`: `rejected`, no approval. A withdrawal under §10.3 and `:804` returns the row to `pending`, so the two differ.
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/specs/review-file/v1.md)
- [ ] **Decision 1 / A9 conflicts with 0005, and 0005 is out of scope.** The brief lets G2 accept a held match whose identity "may resolve to the entry plus the identical copies the review showed on that line" (brief, Decision 1 › G2). 0005 says the opposite in two places, both outside this patch's reach:
- [ ] **The held record is self-contradictory about which line it names.** The brief says the record names no line: "`held_match` names no line (A1 widened again)". Two other rules in the brief need a line:
- [ ] **A9 silently changes #203 outcomes that the brief says are frozen, and (R) cannot see it.** The brief claims "Every cell outside `applied`/`repaired` keeps #203's outcome" and "#203's cells are frozen". That holds for the table rows, but A9 changes which row a held `approved` `chosen`/`rebound` row reaches. Example: a held row whose claim is orphaned after the review, saved with `?`.
- [ ] **`applied`, `Same = yes`, under the offer `orphan` is decided against #203's analogue and is not pinned.** S2 says "`Same = yes` → `no-op` (§8.2's retry, also while orphaned)". Every K3 retry pin fixes `Offer=other`, so `Status=applied; Orphaned=yes; Offer=orphan; Decision=match; Same=yes` is covered by no pin. #203 decides the `approved` twin of that cell as exit 5, because "the marked entry is the row's own orphaned entry, edited since the review" (`v1.md:763`). 0005 §8.2 says "nothing else is accepted for an orphaned row" (`:1442-1443`). Either pin the applied cell and justify the no-op against `:763`, or align it with exit 5. As written, the S2 wording and the #203 precedent disagree, and (K) cannot tell which one is right.
- [ ] **Most of what this iteration changes has no red→green.** The brief's own dry-run says that on the v3 table (K) fails on one pin only, decision 2 under the offer `orphan`. Decisions 1 and 3, C5 (*Changes* item 6) and T5/C34 (item 7) are all "left to judgement" (brief, Falsifiability). In practice, the criterion for whether v4 fixed the v3 rejection is one table cell plus reviewer reading. That gap matters because decision 1 and L3 are what v3 was rejected for. Consider extra pins that (K) can express, for example the `approved` `chosen`/`rebound` `match`/`Same=yes` cells that held decoding now relies on. Also consider a binding list of case IDs with expected exits, which a reviewer can tick off mechanically.
- [ ] **Changes item 6 (C5) adds behaviour beyond the five decisions and reaches the writer.** "If Q resolves and passes again … the claim is live, and the pause clears unless another claim or a provisional rebind causes it." Clearing the pause is the writer's or apply's concern. The brief's own scope limits that to "one sentence and a pointer to #129", and the base says the pause "is not a column … `apply` queues what it bars (… [#129])" (`v1.md:735-738`). This is a second semantic change, a live-state-dependent restore, inside a cell that (R) only checks as `record`. The brief should either confine it to the `decide` record and leave pause clearing to #129, or list it as an amendment in (A).
- [ ] **A citation range is off, and it feeds the (A)/(C) line lists in `build-notes.md`.** The brief cites "the decide table `:740-796`", but the table ends at `v1.md:792`. Lines `:794-796` are the *Live checks* preamble. Minor, but Do is told to list every amendment "with its lines on the base tree", so the brief should give `:740-792`.
- [ ] C3 Change — Decide whether to authorize the C138 fixture rewrite and the R5 rule that keeps existing unrelated judgements when marks are suppressed. The brief protects existing cases and authorizes suppressing the printed `u`. The R5 addition also changes what a saved `-` can withdraw (`brief.md:100`, `brief.md:125`, `docs/design/specs/review-file/v1.md:1520`, `docs/design/specs/review-file/v1.md:960`).
- [ ] T5 Judgment — Confirm the rejected rounds were checked for this exact file. The path search confirmed merged PR #201, while the brief refers to #203 for the rejected v4–v6 evidence (`brief.md:190`). [Merged PR #201](https://github.com/Ralphovi/autobook/pull/201)
- [ ] `docs/design/specs/review-file/v1.md:803`: an `approved`/`repaired` row whose claim on the repair's entry is orphaned, decided `keep`/`omitted`, gives **exit 5 for the whole file**. This hits the rubric's *Failure granularity* class (a per-row problem halts the batch). **Concrete failing case:** after C153, the user edits Q′ into Q″. `review-file` writes a fresh F9 (the row gets offer `orphan` and `held_match` `null`, so nothing is pre-marked). The user marks `a` on unrelated rows and leaves `c9e2d5` at `?`. The whole file is refused, and so is every other current review that lists the row, until the user marks `m` or `x` on it. This conflicts with 0005 §8.2 (`0005-beancount-ledger.md:1483-1484`: "Leaving the row at `?` keeps the orphan, and matching in that account stays paused"). It also departs from the table's own per-row rule for the same orphan-keeping situation, `v1.md:756`: an `approved` `chosen`/`rebound` row that is orphaned gets `no-op` with a report. Brief pin "v5 decision 7, orphaned" requires this outcome, and Q30 (`v1.md:1758`ff) acknowledges it. A human should confirm that whole-file refusal is meant, and that a per-row no-op plus report (as at :756) was considered and rejected.
- [ ] `v1.md:810` (and `:795` for `rebound`) against `v1.md:772`: a stale `orphan` review is handled in opposite ways. Row :772 refuses a different `m` under a rebound row that is orphaned again, because "the offer `orphan` does not record which orphaned claim the review showed" (shown by C140, `v1.md:1522`, last step). Rows :810 and :795 *record* the same kind of input. **Concrete case:** after C153, the user edits Q′ into Q″. F8, written before the repair and showing the orphan on Q with lines Q′ and R, is still current. F8 saved with `m` on `c9e2d5.m8a1d6c3f5e20` (R) reaches :810 and records a re-rebind to R, although F8 never showed that Q′ had been edited. No case shows this. C160 (`:1542`) and C169 use fresh reviews only. Q30 mentions the hazard in general terms ("a review of an earlier orphan that is still current can rebind, or reject, such a row too"). The point-7 pin forces the :795 outcome. Still, the reason :772 refuses applies equally to :810, which is not pinned. A human should decide whether :810 should refuse as :772 does, or whether the asymmetry should be shown by a case.
- [ ] C32 (`v1.md:1419`): a re-review saved **unchanged** withdraws a recorded `chosen` match (`pending`, Q released) when R2 merges Q with an identical copy. That breaks the brief's own *Invariant to restore* ("A re-review of a decided row, saved unchanged, never withdraws or changes what was decided"). The brief's (S2) also says "nothing pre-marked where no line stands for that entry alone (R2)". The builder followed (S2), so the brief contradicts itself. A human should choose between this withdrawal and some other outcome, such as a refusal or a no-op with a report like :756.
- [ ] **The prerequisite isn't met, and the target tree doesn't have what the brief builds on.** `dependency-state.json` lists `"203": {"exists": true, "state": "PLANNED"}`. #203 is planned, not accepted. But the brief targets "Ralphovi/autobook @ main (built on the base that folds #203's accepted result)" and says "BASE ... `git show HEAD:…` before your change". On the target as it stands, `docs/design/specs/review-file/v1.md` has no decide table, no `interim` cells, no `held_match` (grep finds 0 hits for each) and no A1/A2/A3/A7 to widen. R4 is still a stub: `v1.md:639` "Specified in the next revision (#199)". If Do starts before #203's accepted tree is the base, the (R) red→green is meaningless: `check-table-ownership.py` has no owned cells to find interim. The brief's `HEAD:` fallback would also take a BASE that lacks #203. Hold this bundle until #203 is ACCEPTED, and make `$PDCA_VERIFY_BASE` (not `HEAD`) mandatory.
- [ ] **I couldn't check the defect against the tracker thread.** My inputs had no `notes.json` and no `sources/`, only `brief.md` and `dependency-state.json`. The problem statement rests on the parent brief `results/issue_199/brief.md` and its v5/v6 sign-offs. Those are in the harness, not in this bundle. The brief makes the parent binding ("Where this brief and the parent differ, this brief wins"). Nobody at this stage can confirm that the #204 issue thread actually asks for the pause comment and the Open question 24/25 additions. A human should confirm the #204 thread before sign-off.
- [ ] **(P) `grep -c "#199\|i199"` = 0 pulls in a deferral the brief doesn't assign.** On the target, `v1.md:1300-1311` (Left open: "The proposed automatic trade match is not in the review record") ends with "Both halves go to the next revision ([#199][i199]), with R4: the record must say which line was the proposed match, and the revision must say what a changed answer means when the file is read again". That question is about re-reading a decided row, which is this child's subject. The brief's In-scope list (Open questions 12, 24, 25 and the interim question) doesn't name it, and neither does #205's. If #203 doesn't re-point it, Do has to change it to reach (P)=0, which is an unplanned decision about `reviews.baselines`. Otherwise (P) fails. Assign it explicitly to #203, #204 or #205. The same check applies to `v1.md:42`, `:360`, `:639`, `:747`, `:810` and `:1196`: confirm that #203 re-points each one.
- [ ] **Three changes are bundled as one.** The brief carries (1) deciding the `applied`/`repaired` cells (K3 and the Point 7 repair), (2) the pre-marking rule that closes Open question 12, with amendments A1, A2, A3 and A7 reaching *Conventions*, R3 `fx_offered`, *Fields* and *Scope*, and (3) Point 6/(f), the pause comment. The pause comment is a separate `review-file` output rule, and the brief itself says it "changes no stage 1 or stage 2 outcome". So (R) can't check it, and a reviewer has to judge it alone. The brief already rates difficulty as high. Point 6 could move to #205 or to its own child, which would shrink what Do has to get right.
- [ ] **The scope list doesn't match the success criterion.** (S2) Point 6 requires that "the parent brief's exit-0 cases on `Aktiva:Bank:Waehrungskonto` each name the row kind that makes the second `m` legal". Those cases are edits to existing cases, presumably #203's or the parent's. But the In-scope case list is only "C150–C169, C24–C34 and C14", and Out-of-scope says "any cell outside (R)". If those cases fall outside that range, Do either breaks the scope or fails the criterion. List their case numbers.
- [ ] **Some criteria can't be checked from this brief.** "(O), (6), (7), (8), (C): as in #203" points to gates defined only in #203's brief, which isn't in this bundle. Under "Left to judgement", every owned cell's outcome is checked by hand against 0005 §8.2 and §18.1. The only mechanical check is (R), and it only proves that the owned cells are no longer `interim` and that other cells didn't change. It doesn't prove they're right. Paste the (O) through (C) definitions in, and add at least one case per K3 branch with an expected exit code (accepted / exit 5), so a reviewer can check cells against cases rather than against prose.
- [ ] **The withdrawal rule may conflict with the current Open question 12.** `v1.md:1190-1193` says that a withdrawn rebind "for a rebound orphan restores the orphaned claim and pauses matching in the account again". The brief's withdrawal rule makes `keep`/`omitted` on an orphaned `approved`/`repaired` row exit 5 instead. That reverses what the spec currently says. The brief records it as "v5 decision 7" plus a new Open question 25, but it doesn't say the closed Open question 12's text is being contradicted. The rewrite of Open question 12 should state the reversal and cite v5 decision 7, so the reviewer doesn't treat it as drift.
- [ ] C1 Spec — Decide whether an unchanged review may withdraw a chosen match when identical entries prevent pre-marking. C32 withdraws the approval and releases the claim, which conflicts with the brief’s unchanged-review invariant (`docs/design/specs/review-file/v1.md:754`, `docs/design/specs/review-file/v1.md:1426`).
- [ ] C3 Change — Confirm prior art by the changed spec’s file path before sign-off. The target exposes one synthetic base commit, and the brief names rejected parent rounds without a check of merged and closed work by path (`docs/design/specs/review-file/v1.md:750`).
- [ ] C5 Causal adequacy — Decide whether an earlier review may authorize changes to a different orphan. After F8 repairs Q to Q′ and Q′ is edited again, F8 can reject the new orphan or rebind it to R even though it only showed the orphan on Q (`docs/design/specs/review-file/v1.md:810`, `docs/design/specs/review-file/v1.md:811`, `docs/design/specs/review-file/v1.md:1781`).
- [ ] An R5 amendment falls outside the brief's permitted list. The brief's (C) says R5 is unchanged except by (A). A3 permits only "no `u` under a pre-marked row, and `-` on every other line" (`v1.md:950-952` here). The patch also changes R5's replacement semantics (`v1.md:964-970`): under a review whose `held_match` is `chosen`/`rebound`, a `-` no longer ends coverage, even after the user clears the `m`. The user must then wait for a review that does not pre-mark the row (C34). The change is defensible, because without it pre-marking would silently erase judgements, and it answers iteration 1's finding. But it is a behavioural change to R5 that (A) does not list, and (R)/(K) cannot see it. The human should accept it as an amendment or move it to #205/a follow-up.
- [ ] Iteration 1's finding on `v1.md:785` cannot be fixed under the brief's own gate. The carry-forward asked Do to drop "…and an `applied` row is never booked again" from the now `unverified`-only row (still present at `v1.md:785`). I applied exactly that edit to a scratch copy and re-ran (R): **128 problems** ("cell outside this child changed", `unverified` cells). The binding checker compares outcome text, so Do correctly left the clause. This is not a builder defect. Route it to #205, which owns those cells, or let the human waive (R) for a wording-only change.
- [ ] Low (no ledger change; a decision is lost without any visible sign). `v1.md:1426` (C32) and `v1.md:1606-1608` (question 12). **Input:** another ledger writer (threat model item 4). For example, the user's editor or Fava saves an identical copy of an entry the user already chose as a match. **What goes wrong:** R2 then shows the entry and its copy on one line, so `review-file` writes no `m` and `held_match` `null`. The user saves the re-review **unchanged**, and the row's approved chosen match is silently withdrawn: `pending`, match cleared, claim released. The brief's invariant to restore says that "a re-review of a decided row, saved unchanged, never withdraws or changes what was decided". The file gives no sign that saving it as written drops a recorded decision. Unlike the pause, no comment marks the row. Nothing reaches the ledger: the duplicated entry makes the next search ambiguous, so the row is queued (`?`), not pre-marked `a`. That keeps this Low. **Shows it:** C32 as written. E6, F1 saved with `m` on `c9e2d5.m2c8f4a6e1b97` and recorded; add a byte-identical copy of Q to the ledger; write a review; save it unchanged. Result: `c9e2d5` is `pending` with Q released. The behaviour is disclosed and follows the brief's point 5 rule ("nothing pre-marked where no line stands for that entry alone (R2)"). The human should decide whether that is acceptable, or whether `review-file` should add a `#` comment above such a row (as it does for the pause) or refuse the unchanged save, as question 28 does for orphans. Changing this moves a settled rule, so it is not an `[impl]` fix.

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
- Iteration delta (if iterating): Auto-iterate (round 3): rebuilding for the implementation-level findings — C5 Causal adequacy — An old held review can silently reverse a newer choice. In F10, save `m` on R, then save the original F10 unchanged or with the row omitted. Stage 1 supplies Q, the chosen cell records it even with `Same = no`, and G2 accepts the two copies F10 showed (`docs/design/specs/review-file/v1.md:740`, `docs/design/specs/review-file/v1.md:813`, `docs/design/specs/review-file/v1.md:907`, `docs/design/specs/review-file/v1.md:1495`).; T5 Judgment — C204’s single-currency `no_create` fixture inherits a comment that tells the user to enter `x`, although R6 aborts that mark. Make the comment accurate for the row’s offer and cover the withdrawal instruction in C204 (`docs/design/specs/review-file/v1.md:962`, `docs/design/specs/review-file/v1.md:1128`, `docs/design/specs/review-file/v1.md:1691`).. Deferred, not addressed here: 11 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-13

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 7 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
