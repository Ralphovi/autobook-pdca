# Result — issue 204 / review-file-applied-rows-repair-and-premark

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: After #203, the decide table's `applied` cells and every Match `repaired`
  cell are interim. `exit 5 — interim` refuses even §8.2's retry of an applied row and
  §8.2's applied-orphan repair. Open question 12 (pre-marking on a re-review) is still
  deferred, so a re-review of an `approved` row with a chosen or rebound match is written
  without its `m`. Saved unchanged, that review withdraws the match. v5 closed this, but
  left these holes:
  - a stale review's `x` could still release a later orphan on a `repaired` row that the
    review never showed (offer `other`);
  - an older review saved unchanged can silently replace a newer choice, because its
    pre-marked `m` re-chooses the old match (F7, `m` on Q, after R was recorded);
  - the held record's `count` counts the R2 line rather than the held identity, so G2
    accepts an identical copy the review never showed;
  - a pre-marked `m` that is legal only because of `held_match` (`no_chosen_match` /
    `fx_confirmation`) is still accepted after the row stopped holding that match;
  - A9's relaxation of 0005 had no route back into 0005;
  - C159 gives a reason that is false for an earlier orphan;
  - (found by the v6 plan review) a review written while the row was still `applied`,
    which pre-marks nothing, saved unchanged after a later file repaired the row,
    decodes to `keep` and withdraws a repair it never showed. That restores the
    pre-repair state and its orphaned claim.
  - **Goal:** decide every `applied` and `repaired` cell, and specify the `review-file`
    side of re-reviewing decided rows: pre-marking `approved` rows, holding a recorded
    match that R2 keeps from being marked, and the pause comment. On the rows this
    bundle owns, a review never decides an orphan it did not show, never withdraws a
    repair it did not show, and never re-chooses a match the row no longer holds.
- Success criterion: In the patched tree (#203's accepted tree plus this patch):
  - **(T)** `python3 -I results/issue_199/check-decision-table.py <target>/docs/design/specs/review-file/v1.md`
    exits 0, run from the harness root.
  - **(R) Ownership.** From the harness root, with `BASE` = `v1.md` at the commit this
    patch is built on:
    `python3 -I results/issue_199/check-table-ownership.py --diff BASE <target>/docs/design/specs/review-file/v1.md --own Status=applied --own Match=repaired`
    exits 0. No cell outside `applied`/`repaired` changes its outcome, and no owned cell
    is still interim.
    - `BASE` is `v1.md` at `$PDCA_VERIFY_BASE`: the folded tree that carries #203's
      accepted patch. #203 is published as draft PR #207, still open and unmerged on
      2026-12-13. That day the folded branch is `pdca-integration/main-r746277a58d04`
      at `c1788b8`. There is no fallback to `HEAD` or `main`, because `main` has no decide
      table.
    - **Precondition, checked before any edit:** `$PDCA_VERIFY_BASE` is set, and on BASE
      `check-table-ownership.py --interim BASE --own Status=unverified,applied --own Match=repaired`
      exits 0 (#203's (I)). If either check fails, #203 is not folded in: Do stops, writes
      that in `build-notes.md`, and produces no patch.
  - **(K) Pinned cells.** From the harness root,
    `python3 -I results/issue_203/check-pinned-cells.py --pins-from results/issue_204/brief.md <target>/docs/design/specs/review-file/v1.md`
    exits 0. The script is #203's. It reads every backticked pin span in this file. Each
    pin names cells and the outcome kind they must start with. An axis a pin leaves out
    means every value of that axis. The pins:
    - K3 retry (create): `pin: Status=applied; Match=none; Offer=other; Decision=create; Same=yes; Edited=no => no-op`
    - K3 retry (confirm): `pin: Status=applied; Match=search; Offer=other; Decision=confirm; Same=yes; Edited=no => no-op`
    - K3 retry (match): `pin: Status=applied; Match=search,chosen,rebound; Offer=other; Decision=match; Same=yes; Edited=no => no-op`
    - K3 retry under the offer `orphan`: `pin: Status=applied; Match=search,chosen,rebound; Offer=orphan; Decision=match; Same=yes; Edited=no => no-op`
    - K3 withdrawal: `pin: Status=applied; Match=none,search,chosen,rebound; Decision=keep,omitted; Edited=no => no-op`
    - (a): `pin: Status=applied; Match=search; Orphaned=no; Offer=other; Decision=create; Same=no; Edited=no => exit 5`
    - K3, `reject` outside the repair: `pin: Status=applied; Match=search,chosen,rebound; Offer=other; Decision=reject; Edited=no => exit 5`
    - K3, a different entry: `pin: Status=applied; Match=search,chosen,rebound; Orphaned=no; Offer=other; Decision=confirm,match; Same=no; Edited=no => exit 5`
    - point 7, rebind: `pin: Status=applied; Match=search,chosen,rebound; Orphaned=yes; Offer=orphan; Decision=match; Same=no; Edited=no => record`
    - point 7, reject: `pin: Status=applied; Match=search,chosen,rebound; Orphaned=yes; Offer=orphan; Decision=reject; Edited=no => record`
    - v5 decision 7, not orphaned: `pin: Status=approved; Match=repaired; Orphaned=no; Decision=keep,omitted; Edited=no => record`
    - decision 2 / reading (a), the review showed an orphan: `pin: Status=approved; Match=repaired; Orphaned=yes; Offer=orphan; Decision=keep,omitted; Edited=no => no-op`
    - decision 2, the review predates the orphan: `pin: Status=approved; Match=repaired; Orphaned=yes; Offer=other; Decision=keep,omitted; Edited=no => exit 5`
    - the repair seen again: `pin: Status=approved; Match=repaired; Orphaned=no; Decision=match; Same=yes; Edited=no => record`
    - #203's cells that held decoding relies on (frozen): `pin: Status=approved; Match=chosen; Orphaned=no; Offer=other; Decision=match; Edited=no => record`
      and `pin: Status=approved; Match=rebound; Orphaned=no; Decision=match; Same=yes; Edited=no => record`
    - a held row orphaned after the review (A9's reroute): `pin: Status=approved; Match=chosen,rebound; Orphaned=yes; Offer=other; Decision=match => exit 5`
      and `pin: Status=approved; Match=repaired; Orphaned=yes; Offer=other; Decision=match => exit 5`
    - other `repaired`: `pin: Status=pending,skipped,rejected,unverified,applied; Match=repaired => unreachable`
    - **decision A, a stale `x` on a repaired row (new, v6):** `pin: Status=approved; Match=repaired; Orphaned=yes; Offer=other; Decision=reject => exit 5`
    - decision A, `x` where the review showed an orphan (L3 still applies): `pin: Status=approved; Match=repaired; Orphaned=yes; Offer=orphan; Decision=reject => record`
    - decision A, `x` on a repaired row that is not orphaned: `pin: Status=approved; Match=repaired; Orphaned=no; Decision=reject => record`
    - Dry-run, re-run on this brief as revised after the v6 plan review (2026-12-13).
      The revision added, dropped and reworded no pin, so the baseline below is the gate
      as it stands. On the v5 table: 22 pins, 1 failing, exit 1. The failing pin is
      decision A's stale `x` (v5 `v1.md:864` records it). On BASE: 22 pins, 11 failing,
      exit 1 (owned cells interim). Any later edit to a pin span here changes the gate,
      and must re-run and restate this dry-run.
  - **(S2) Settled cells and rules owned here**, each with a case. They follow the parent
    brief's *Settled decisions*, as amended by its v5/v6 sign-offs, then this brief. Where
    the two differ, this brief wins.
    - **K3** (as in v5):
      - `Same = yes` → `no-op` (§8.2's retry, also while orphaned, under either offer).
        This differs on purpose from #203's `approved` twin (BASE `:763`, exit 5). On an
        `applied` row the no-op records nothing, checks no claim and keeps the orphan. The
        table cell cites `:763` and gives this reason;
      - `keep`/`omitted` → `no-op`;
      - the repair where `Orphaned = yes` and `Offer = orphan` (point 7, subject to L3);
      - anything else → exit 5, including `reject` under `Offer = other`. K3 owns every
        `applied` cell.
    - **(a):** on an `applied`/`search` row, a file whose `held_match` is `null` decodes
      `a` to `create`, which is exit 5. Only a decoded `confirm` is the replay `no-op`.
    - **Point 7, the applied-orphan repair** (as in v5): `match` → the rebind record;
      `reject` → `rejected`, with the claim released and the ledger byte-identical. A
      re-rebind before apply keeps `human_correction` whole.
    - **Decision A, one stale-review rule for every offer (v6).** On the rows this bundle
      owns (`applied`, and `approved` with Match `repaired`), a review decides an orphan
      only if it showed that orphan. A no-op decides nothing. The rule does not reach
      #203's frozen cells: BASE `:769` (below) is the named exception. On an `applied` row,
      or an `approved` row with Match `repaired`, whose claim is orphaned under the writer
      lock, a decoded decision whose cell **records** (`match` or `reject`) is accepted
      only where both of these hold:
      - the review record holds the offer `orphan`;
      - its `orphaned_claim` is the row's current claim (L3).

      Under the offer `other` the review predates the orphan, so nothing it says can change
      such a row:
      - for `applied`, K3 already refuses every recording decision. Its no-ops stay
        no-ops: `keep`/`omitted`, and the `Same = yes` retry, change nothing;
      - for `repaired`, the table already refuses `match`, `create`, `confirm`, `skip`,
        `keep` and `omitted`, and **now also `reject`**: split v5's row `:864`.

      State L3 and the table's reasons as this one rule, and state its scope with it.
      L3 itself stays scoped to the offer `orphan`, because under `other` the table cells
      refuse first. #203's `pending`/`approved` `search`/`chosen`/`rebound` orphaned
      `reject` cell (BASE `:769`, "record `rejected` … the orphaned claim released", any
      offer) lets an offer-`other` review decide an orphan it never showed. It is outside
      (R) and stays as it is. Neither the restated L3, the table's reasons nor any
      sentence this patch adds may state the rule without its scope. A new Open question
      names `:769` as the known exception and follow-up. It does not change the cell.
    - **Decision 2, reading (a) (v6).** On an `approved`/`repaired` row whose claim is
      orphaned, `keep`/`omitted` under the offer `orphan` is `no-op` with a report,
      **whichever orphan of the row the review showed**. Such a review recorded
      `held_match` `null` and pre-marked nothing, so its `?` (or omitting the row) means
      "leave it", never a withdrawal. The no-op records nothing, so L3 does not judge it,
      exactly as L3 skips the `applied` `Same = yes` no-op. Under the offer `other` the
      review was written before the orphan. It may have pre-marked the repair's `m` (a
      review written after the repair), so that its `?` is a cleared `m`, a withdrawal.
      Or it may predate the repair and have pre-marked nothing (a review written while
      the row was `applied`), so that its `?` withdraws a repair it never showed. Either
      way it would drop the orphaned claim, so it exits 5 (unchanged). The cell's reason
      text, C156, C159 and question 30 must state this reading. None may say or imply
      that an offer-`orphan` review showed *this* orphan, or that every offer-`other`
      review pre-marked the repair.
    - **Withdrawing a repair** (`keep`/`omitted` on `approved`/`repaired`), as in v5:
      - **not orphaned:** restore the pre-repair `applied` state, with the restored
        claim's state taken from the live ledger under the lock, **subject to A12**
        (below);
      - **orphaned:** follow decision 2 above.
    - **Other `repaired` cells:** every non-`approved` `repaired` cell is
      `unreachable — <reason>`.
    - **Point 5, pre-marking `approved` rows** (as in v5): `m` on the recorded chosen or
      rebound match's line, `?` on the row line, the line recorded in `held_match`
      `chosen`/`rebound`. Where R2 leaves no line for that entry alone, the match is held
      (decision 1). No pre-marking of `search` matches or `applied` rows. Saved unchanged,
      the row decodes to `match`/`Same = yes`. With the `m` removed, it decodes to `keep`.
    - **Decision 1, a recorded match held, not marked (R2)**: as in v5, with two changes.
      - **`count` is the held identity's own count.** Take it from the element of that
        R2 line's `entries` whose identity is the row's `matched_entry`. It is not the
        number on the line. The R2 line can hold several identities with one fingerprint
        (C18: number 2, two identities, `count` 1 each).
      - **The held form records the fingerprint**, so G2 has it:
        `{"line": null, "match_source": "chosen" | "rebound", "entry": …, "fingerprint": …, "count": …}`.
        `fingerprint` is the review fingerprint of that same element. G2 checks the
        entry's fingerprint against this member, because a held record names no line to
        take it from.
      - Everything else in v5's decision 1 stays: stage 1 decoding of `?`/omitted to
        `match` on the held entry, the `#` comment, no `u`, and A9's decide-only bound.
    - **Decision i, A9 against 0005 (v6).** A9 stays a relaxation at `decide` only. Under
      it, a held match's identity may resolve to the entry plus the identical copies of
      **that identity** that the review showed (the held `count`). Apply, the read-back,
      recovery and `autobook resolve` keep 0005's "exactly one entry", so §18.1 queues
      the row at apply while a copy exists. The 0005 amendment is **routed to #208**
      (filed 2026-12-13). Open question 31 cites `[#208][i208]` as the issue that amends
      §8.2/§18.1, and `v1.md` gains the `[i208]` link definition. 0005 itself stays out of
      scope.
    - **A11, the guard against re-choosing (v6; sign-off points 1 and 3).** Extend G2's
      "the row still holds what the review held" guard from held matches to every
      `match` decoded from an `m` on the line `held_match` names with `chosen` or
      `rebound`. That is the line `review-file` pre-marked, whether the `m` was left as
      written or typed again.
      - G2 accepts such a `match` only where the row is still `approved` and holds that
        match: the entry of that line as `matched_entry`, with the recorded
        `match_source`. Otherwise the file exits 5.
      - This covers an older review saved unchanged after a newer decision (F7, `m` on Q,
        after a later file recorded R). It also covers an `m` that is legal only through
        the `held_match` exemption under `no_chosen_match`/`fx_confirmation` (R1), once
        the row no longer holds that match. A fresh review shows the row as it is.
      - A11 is a file-level refusal and changes no table cell. It turns some outcomes of
        #203's frozen `match` cells into exit 5 where the file is stale. That is intended,
        in the same way as A9's reroute, and the prose says so.
      - An `m` on any **other** line is not affected.
      - Like all of G2, A11 judges only outcomes that **record** a `match`. A no-op
        records nothing, so A11 does not reach it. In particular, after the row is applied,
        an `applied` `Same = yes` retry from a review that pre-marked the row stays K3's
        no-op (C14, C151).
    - **A12, the guard against a stale withdrawal (v6 plan review).** This is A11's twin
      for the withdrawal of a repair. On an `approved` row whose Match is `repaired` and
      whose claim is not orphaned, a decoded `keep`/`omitted` records the withdrawal only
      where the review showed the decision the row holds. One of these must be true:
      - the review's record holds the row's approval (R3, *What `decide` stores*: at
        most one record does). It is the file that recorded the repair, or last saw it
        again, saved once more (C158's F8, C160's F9);
      - its `held_match` names, with `rebound`, the line whose entry is the row's
        `matched_entry`. It is a later review that pre-marked this repair, saved with the
        `m` cleared or without the row (C158's later review).

      Otherwise the file exits 5 with nothing recorded. That review was written before
      this repair, or before a later file saw it again, and a review written now shows
      it. A12 is a refusal on the file, not a table cell: the pinned cell for v5
      decision 7, not orphaned, still records the withdrawal. State A12 once, as a
      sentence of G2 next to A11, because G2 already checks the claim that a withdrawn
      rebind restores. The orphaned `keep`/`omitted` cells need no A12: decision 2
      decides them.
    - **Point 6 / (f), the pause:** as in v5. A `#` comment naming the pause goes above
      each listed row of the whole source account, except the rows whose own claim causes
      it. The pause changes no stage 1 or stage 2 outcome. Apply's queueing gets one
      sentence and a pointer to #129.
  - **(A) Amendments.** Only these, each listed in `build-notes.md` with its lines on the
    base tree:
    - **A1 widened:** `held_match` `match_source` `"chosen"` | `"rebound"`, the held form
      (now with `fingerprint`, and `count` per identity), and `orphaned_claim` under the
      offer `orphan`. All of these go in the JSON example, the member table and "None of …
      changes afterwards".
    - **A2's pre-mark part**, **A3**, **A7** and **A8**: as in v5.
    - **A9:** the stage 1 decode of a held row, the `create` row's "`null` or held", and
      G2's held bound, which is now the held identity's count with the recorded
      fingerprint. Open question 31 cites #208.
    - **A10:** live check L3, stated as decision A's single rule.
    - **A11:** G2's guard against re-choosing (above).
    - **A12:** G2's guard against a stale withdrawal of a repair (above).
    - **C14** rewritten from the interim case into a real case.
  - **(P)**
    - `grep -c "#199\|i199\|#204\|i204" docs/design/specs/review-file/v1.md` prints `0`.
    - The interim Open question no longer lists `applied`/`repaired` cells.
    - Open question 12 is closed.
  - **(O)** No sentence this patch adds or amends states an outcome the table covers,
    except to cite it. The table agrees with every unamended #198 or #203 rule. The only
    overrides allowed are the file-level rules of precedence step 4. L3, A11 and A12
    only refuse. Every sentence stating L3, decision A or A12 names the rows it covers
    (`applied`, and `approved` with Match `repaired`). None of them is stated as a rule
    of the whole table: BASE `:769` is the named exception.
  - **(6)** `nox -s gate` passes, including `nox -s docs`. Links stay links.
  - **(7)** Every fixture is visibly synthetic.
  - **(8)**
    `python3 -I results/issue_198/check-0005-anchors.py <target>/docs/design/specs/review-file/v1.md <target>/docs/design/proposals/draft/0005-beancount-ledger.md`
    exits 0. 0005 is cited by section anchor only.
  - **(C)** The following are unchanged except by (A): R1, R2, R3, R5, R6, *Conventions*,
    every case on BASE except C14 and C138, #203's table rows outside (R), the stage 1
    decoding table, and the file-level rules G2/G3. (R) checks the table rows
    mechanically. No R4 text restates the row format, split lines, the header or the
    stale-review refusal.
- Repo + branch target: Ralphovi/autobook @ main (built on the base that folds
  #203's accepted result, `$PDCA_VERIFY_BASE`)
- Scope (one logical fix) / out of scope: 
  - **In scope:** `v1.md` only:
    - the `applied` and `repaired` table rows;
    - the R4 pre-marking and held-match rules, L3, G2's held bound, A11 and A12, and the
      pause comment;
    - amendments A1, A2 (pre-mark part), A3, A7, A8, A9, A10, A11 and A12;
    - cases C150–C169, C24–C34, C14, C138 (fixture only) and C200–C209 (reserved for
      #204; #205 uses C170–C199 and C210 onwards);
    - Open question 12 (close), questions 29–31 and the decision A follow-up question,
      the interim question's update, and the `[i208]` link.
  - **Out of scope:**
    - any cell outside (R), including #203's any-offer orphaned `reject` cell (`:769`),
      its `:762` stale-rebound cell and its `:744` withdrawal by a pre-approval review
      (all Open questions, follow-ups);
    - `unverified` rows, pre-marking or holding them, and the BASE `:775` clause (#205);
    - the writer part's queueing beyond one sentence and a pointer to #129;
    - 0005 (amended under #208), 0004, and the checker scripts;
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
| C1 Spec | PASS | The brief defines retry, repair, and stale-review outcomes against the folded #203 base and reserves unverified rows for #205. `brief.md:41`, `brief.md:359`, `brief.md:393` |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, the folded base left 1,120 owned cells interim and failed 11 of 22 pins, including the promised applied-row repair. `docs/design/specs/review-file/v1.md:854` |
| C3 Change | PASS | The patch modifies only the draft spec. Across 3,360 expanded cells, it changes no outcome text outside the applied and repaired cells and leaves the unverified interim clause intact. `docs/design/specs/review-file/v1.md:844` |
| C4 Verification (red→green) | PASS | After restoring the patch, all 22 pins and the ownership check passed in the independent table reconstruction. Docs, anchors, and spelling passed locally. The frozen CI log records the full gate green, and the pytest verification log records a docs-only skip. `docs/design/specs/review-file/v1.md:809`, `gate-logs/C4-ci.log:127`, `gate-logs/C4-verify.log:10` |
| C5 Causal adequacy | NEEDS-HUMAN | Decide whether A12 must identify the specific repair being withdrawn — a review of a repair of Q can clear a later repair of R when both chose Q′, restoring an orphan the review never showed. `docs/design/specs/review-file/v1.md:861`, `docs/design/specs/review-file/v1.md:950` |
| T1 Structure | PASS | Decoding uses the saved review alone, and state checks run under the writer lock before the single staging transaction. A refused file records no partial decisions. `docs/design/specs/review-file/v1.md:719`, `docs/design/specs/review-file/v1.md:728` |
| T2 Shape | PASS | The held record binds duplicate tolerance to the selected identity and its fingerprint, so another identity on the same display line cannot make an unreviewed copy acceptable. The threat-model scan reports no security-relevant path touched. `docs/design/specs/review-file/v1.md:602`, `docs/design/specs/review-file/v1.md:955`, `gate-logs/T2-threat-model.log:10` |
| T3 Runtime | N/A | This round changes a draft specification. The test-environment gate found no dependency, test module, or test-environment change to collect. `docs/design/specs/review-file/v1.md:1223`, `gate-logs/C4-testenv-collect.log:10` |
| T4 Contribution | N/A | Contribution artifacts are drafted after Check and the substantive audit reruns at publish. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN | Confirm the affected-path prior-art record before sign-off — the brief records merged #201, accepted draft #207, and rejected #199 and #204 rounds, while the supplied checkout has a single folded snapshot commit. `brief.md:450` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm whether restoring the prior applied state and keeping a reviewed duplicate match through decide serve the workflow, since either can leave the account paused and the duplicate still queues at apply. `docs/design/specs/review-file/v1.md:861`, `docs/design/specs/review-file/v1.md:1025`, `docs/design/specs/review-file/v1.md:2028` |

### Verification evidence

- The target’s snapshot identifies folded commit `c1788b82e19e`. I stashed the patch, expanded the base table and checked the interim precondition, then popped the stash and reproduced the exact supplied diff. The patched table covers 3,360 combinations without overlaps or gaps, has zero owned interim cells, and satisfies all 22 pins. The #199/#204 reference scan, question 12 and interim-scope checks, and all 13 proposal 0005 section anchors passed.
- The supplied bundle lacks the original instance-scoped table, ownership, pins, and anchor scripts and the v5 patch. These results come from independent checks on the supplied folded base and restored patch. The v5-only red count is recorded in the brief. `brief.md:85`, `brief.md:419`
- The local full `nox -s gate` rerun could not install Ruff, mypy, pytest, or the build dependency hatchling. Docs and typos ran successfully, including six docs-check tests and 178 relative links with zero broken. The frozen full CI log records 2,141 tests passed, one skipped, 15 deselected, and eight successful sessions. `gate-logs/C4-ci.log:95`, `gate-logs/C4-ci.log:113`, `gate-logs/C4-ci.log:127`

### A12 counterexample

Apply C153 to repair the orphan on Q with Q′. Keep the later review from C156, which pre-marks Q′. Withdraw that repair with F8 as in C158. Use F8 to repair the restored orphan on Q with R, then apply that repair. Edit R so that it becomes orphaned, and use a fresh review to repair R with the unchanged Q′. This follows the same applied-rebound transition as C169. The older C156 review still names Q′ with source `rebound`. Clearing its `m` or omitting the row selects the withdrawal cell and passes A12’s second condition even though the review’s approval is empty. The result restores orphaned R. C208 exercises the approval-record condition and an older file with a null `held_match`. The two-repair sequence exercises the other condition. The brief prescribes that condition and calls for human confirmation of A12. `docs/design/specs/review-file/v1.md:854`, `docs/design/specs/review-file/v1.md:861`, `docs/design/specs/review-file/v1.md:950`, `docs/design/specs/review-file/v1.md:1741`, `docs/design/specs/review-file/v1.md:1752`, `docs/design/specs/review-file/v1.md:1761`, `brief.md:479`

### Scenario checklist

The following outcomes follow from the written rules and cases.

1. C32 accepts an unchanged or omitted held match and queues it at apply while the duplicate exists. `x` rejects and `u` exits 5. `docs/design/specs/review-file/v1.md:1620`
2. C200 rejects an unchanged or omitted held match after it becomes orphaned. `docs/design/specs/review-file/v1.md:1753`
3. C201 keeps the repair with its reviewed copy on an unchanged save. `docs/design/specs/review-file/v1.md:1754`
4. C202 and C203 reject stale F8 recording decisions and allow fresh recording decisions for the shown orphan. `docs/design/specs/review-file/v1.md:1755`, `docs/design/specs/review-file/v1.md:1756`
5. C203 rejects `x` from both the pre-repair and post-repair files whose offer is `other`. `docs/design/specs/review-file/v1.md:873`, `docs/design/specs/review-file/v1.md:1756`
6. C159 treats F8’s earlier orphan as a no-op with a report and accounts for both kinds of offer-`other` review. `docs/design/specs/review-file/v1.md:862`, `docs/design/specs/review-file/v1.md:1742`
7. C206 refuses to re-choose Q after R has replaced it and accepts undisturbed retries. `docs/design/specs/review-file/v1.md:1759`
8. C207 refuses the stale pre-marked `m` after rejection under both offer exemptions. `docs/design/specs/review-file/v1.md:1760`
9. C209 accepts the two different identities at one copy each and refuses an extra copy of the held identity. `docs/design/specs/review-file/v1.md:1606`, `docs/design/specs/review-file/v1.md:1762`
10. C158 and C160 name the A12 condition authorizing each withdrawal. C34 preserves earlier unrelated coverage through pre-marking and ends it on a later review that displays it. `docs/design/specs/review-file/v1.md:1622`, `docs/design/specs/review-file/v1.md:1741`, `docs/design/specs/review-file/v1.md:1743`
11. Question 31 routes the 0005 amendment to #208, and the reference definition resolves. `docs/design/specs/review-file/v1.md:2028`, `docs/design/specs/review-file/v1.md:2135`
12. C208 derives both refusals for G, permits F8 while F8 holds the approval, and refuses F8 after the later review assumes it. The two-repair case above remains exposed. `docs/design/specs/review-file/v1.md:1761`
13. L3 governs recording an orphan decision on applied and approved/repaired rows, and A12 governs withdrawal on the approved/repaired subset. Question 32 retains the frozen #203 exceptions. `docs/design/specs/review-file/v1.md:892`, `docs/design/specs/review-file/v1.md:945`, `docs/design/specs/review-file/v1.md:2049`

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — issue #204 v6 (review-file: applied rows, applied-orphan repair, pre-marking)

Scope: `docs/design/specs/review-file/v1.md` only (docs, C4-verify UNVERIFIABLE by design).
Lines cited are in `$PDCA_TARGET/docs/design/specs/review-file/v1.md` (the patched tree).

## The evidence: re-run, reproduces

- Re-ran the binding checks from the harness (read-only), against BASE = `HEAD` (`c1788b8`, the folded tree) and the patched tree:
  - (T): 63 rows, 3360 cells, 0 uncovered, 0 with more than one outcome. Exit 0.
  - (R) `--diff BASE patched`: 1120 owned cells, 0 problems. Exit 0.
  - #203's precondition (I) on BASE: 0 problems. Exit 0.
  - (K) on BASE: 22 pins, 11 failing (the red).
  - (K) on the v5 table, rebuilt in this sandbox from `iteration-v5/patch.diff`: 22 pins, 1 failing. The one failure is decision A's stale `x` pin, at v5 `:864`.
  - (K) on the patched tree: 22 pins, 0 failing (the green).
  - (8): 13 fragments, 0 unresolved.
  - (P): `grep -c` prints `0`.
  - `nox -s docs` is green in `gate-logs/C4-ci.log`, and it ran rather than being skipped.
  - So the red→green is real and runs on the real file. No mirror or copy is involved.
- One caveat on the evidence, which is not a refutation. (K) and (R) only check table cells. A11, A12, the per-identity `count`, the held `fingerprint` and the decision 2 reason text are not on any table axis, so no gate turned red→green for them. The brief says these are left to judgement (checklist items 7–13). My checks of them are below.

## Refutation attempts that landed (design-level, pinned, so not builder-fixable)

- NEEDS-HUMAN [human] — **A review written before the repair can still decide a repaired row that is not orphaned, and can then withdraw that repair.** This goes past the brief's stated goal that a review "never withdraws a repair it did not show". The case, built on C208's G (`v1.md:1761`; G is C33's second review, `v1.md:1621`):
  - G is written while `c9e2d5` is `applied`. It lists Q and R, both `-`, with `held_match` `null`.
  - Q is edited. F8 repairs the row to R (`m` on R; C202 shows a repair to R is reachable).
  - G is then saved with `m` on R. Under G's view of the row this was refused when G was written (`applied`, Same `no`, exit 5, `v1.md:852`). Now the row is `approved`/`repaired` on R, so it decodes `match` with Same `yes`. Cell `v1.md:864` ("the same rebind seen again") records it.
    - A11 does not apply, because G's `held_match` is `null`.
    - So the approval moves into G's review record, bound to G's pre-orphan `shown`.
  - G is then saved with `?`. A12's first branch ("the review's record holds the row's approval", `v1.md:945-950`) now accepts the withdrawal. A review that never showed the repair, nor the orphan it repaired, has withdrawn that repair in two steps.
  - Likewise, G saved with `x` reaches cell `v1.md:871` (`approved`/`repaired`, Orphaned `no`, any offer → record `rejected`). That `x` was refused when G was written (K3, `v1.md:853`). The same bytes are now accepted and reject an applied-then-repaired row without `autobook undo`. This matters if a driver resubmits the file after the earlier exit 5. A decision does not bump the revision, so §10.3's exit 3 does not catch it.
  - The ledger is not put at risk: apply checks G's stale `shown` and queues. But this is the same kind of "stale review decides what it did not show" that decision A and A12 were written to close, and question 32 (`v1.md:2047-2059`) does not name it as an exception.
  - Both cells are pinned with any offer: "the repair seen again" and "decision A, `x` on a repaired row that is not orphaned". Do may not edit pins, so sign-off has to choose one of two things:
    - accept these cells and name them in question 32 beside C122 and C149; or
    - add a file-level guard like A12 for recording decisions on a non-orphaned `repaired` row from a review whose `held_match` is not the repair's `rebound` line.

- NEEDS-HUMAN [human] — **A12's two branches treat a review that a later "seen again" has superseded in different ways.** At `v1.md:945-955`, branch (i) (the record holds the approval) loses as soon as a later file sees the repair again. C208's last step relies on this (`v1.md:1761`: F8 with `?` → exit 5). Branch (ii) (`held_match` names the repair's line with `rebound`) has no such limit. The case:
  - after C153, C156's later review L is written, pre-marking Q′;
  - a second later review M is saved as written, so the approval moves to M;
  - L is then saved with its `m` cleared. Branch (ii) accepts it and the repair is withdrawn.

  The refusal reason G2 gives, "before a later file saw it again" (`v1.md:953-955`), therefore applies to F8 but not to L, although both had seen the very same repair. Branch (ii) also has an ABA case. If the repair to Q′ is withdrawn and then made again to Q′, L's cleared `m` withdraws the second repair, which L never showed. Neither case harms the ledger. But the brief asks sign-off to "confirm A12", and A12 is either too strict for F8 or too loose for L. Sign-off should pick one rule.

## Attempted to refute, could not

- **Decision A** (`v1.md:873`, L3 at `v1.md:892-912`). Every recording cell for an orphaned `repaired` or `applied` row under the offer `other` exits 5: `:852`, `:853`, `:863`, `:867`, `:873`. The no-op at `:849` records nothing. L3 and question 30/32 are scoped to `applied` and `approved`/`repaired` rows, and question 32 names C122 (BASE `:769`) and C149 (BASE `:744`) as the exceptions.
- **Decision 2, reading (a)** (`v1.md:862-863`, C159 at `v1.md:1742`). The text no longer claims that F8 showed this orphan. The offer-`other` reason covers both a review that pre-marked the repair and one that predates it.
- **Held `count`/`fingerprint`** (`v1.md:598-612`, G2 at `v1.md:955-961`, C209 at `v1.md:1762`). C209 tells the two designs apart: after the copy of A, A's identity resolves to 2 entries. v5's line-level `count` 2 would accept that; the per-identity `count` 1 refuses it. Removing B and adding a copy of A is refused too. The JSON example with identity equal to fingerprint follows BASE's convention (`base :510-511`).
- **A11** (`v1.md:927-944`, R1 at `v1.md:326-329`). I tried these cases:
  - F7 after a newer choice of R (C206) → refused;
  - the `no_chosen_match` and `fx_confirmation` exemption after an `x` (C207) → refused;
  - a held review after the row went `rejected`, `pending` (C205) or `applied` (Same `yes` → no-op; Same `no` → `:852` exit 5) → refused;
  - a stale pre-marked `m` on a since-repaired row → Same `no`, `:865` exit 5.

  I could not get a re-choice through. The only remaining hole is ABA (the row returns to the same match and `match_source`), which re-asserts an identical state.
- **#208 routing:** question 31 cites `[#208][i208]` (`v1.md:2046`) and the link is defined at `v1.md:2135`.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory): issue 204, review-file applied rows, repair and pre-marking

**Untrusted inputs this diff touches:** none in code. The patch changes only the design spec `docs/design/specs/review-file/v1.md`. It does describe how one of the threat model's untrusted inputs is handled: input 5, *the review file as handed back* (`.oss-scanner/threat_model.md:503-505`). The review file is still a stub (designed only, `threat_model.md:401`), so I reviewed the patch as design text against that entry. The threat model's *Known gaps* entry (`threat_model.md:801-803`) says to treat a finding against a design-only part as a finding against the design. Gate T2 also reports "no security-relevant path touched" (`gate-logs/T2-threat-model.log`).

## What I checked

- **The structure has to come from the parser, not from echoed text (input 5).** The patch adds two kinds of `#` comment line: the held-match comment and the pause comment. For both it says "Its wording is free, and the parser takes nothing from it" (patch hunk at R4, *A match held, not marked* and *The pause in a review*). The state that decides anything comes from the review record and never from the file text. That covers `held_match` (including the new `fingerprint` and per-identity `count`), `orphaned_claim` and `fx_offered`: "The parser takes it from the review record, never from the file" (C103 hunk). Memo text therefore cannot forge a held match, an orphaned claim or an FX exemption by imitating these comments. **No finding.**
- **A review file showing something other than what is written** (in scope per `threat_model.md:820-821`). Each of the new rules only refuses (exit 5) or leaves things as they are (no-op): A11 (a pre-marked `m` re-asserts only the match the row still holds), A12 (a stale withdrawal of a repair), decision A (a stale `x` on a `repaired` orphan), and the held `count` taken per identity with the recorded `fingerprint` (C209). None of them widens what an unchanged or stale file can record. They close the stale-review paths the brief lists: F7 re-choosing a match (C206), an `m` after the row stopped holding the match (C207), a withdrawal by a pre-repair review (C208), and an unshown identical copy (C209). **No finding.**
- **Stale `x` on an `approved`/`repaired` row that is not orphaned.** Here `reject` records `rejected` from any review, including one written before the repair, and A12 covers only `keep`/`omitted`. This is a deliberate user edit, which the threat model counts as trusted intent (`threat_model.md:519`). It releases a claim and leaves the ledger byte-identical. The brief pins it explicitly and the human signed it off (decision A, the third pin). **Not raised.**
- **Known exceptions.** BASE `:769` (an offer-`other` orphaned `reject`) and `:744` are #203's frozen cells, outside this patch's scope, and named as follow-ups in an Open question. Per the protocol, that deferral is settled. **Not raised.**
- **Privacy and fixtures.** The new and changed cases (C27, C31, C32, C167, C201, C204, C209) use synthetic row and line IDs, synthetic account names and round amounts. There is no IBAN, credential or real memo. **No finding.**
- **Money and ledger writes.** No float amount, no new write path and no new directive. Point 7's `reject` keeps the ledger byte-identical. **No finding.**
- **Tests.** The patch is documentation only (C4-verify is UNVERIFIABLE by design). The behaviour lives in the spec's cases and pins, which the brief binds to checkers in the harness. When the parser is built, these cases, especially C206 to C209, become its abuse-case tests. That is not a defect of this patch.

**Result: no security finding.**
<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] C5 Causal adequacy — Decide whether A12 must identify the specific repair being withdrawn — a review of a repair of Q can clear a later repair of R when both chose Q′, restoring an orphan the review never showed. `docs/design/specs/review-file/v1.md:861`, `docs/design/specs/review-file/v1.md:950`
- [x] T5 Judgment — Confirm the affected-path prior-art record before sign-off — the brief records merged #201, accepted draft #207, and rejected #199 and #204 rounds, while the supplied checkout has a single folded snapshot commit. `brief.md:450`
- [x] Validation — fitness-to-purpose — Confirm whether restoring the prior applied state and keeping a reviewed duplicate match through decide serve the workflow, since either can leave the account paused and the duplicate still queues at apply. `docs/design/specs/review-file/v1.md:861`, `docs/design/specs/review-file/v1.md:1025`, `docs/design/specs/review-file/v1.md:2028`
- [x] **A review written before the repair can still decide a repaired row that is not orphaned, and can then withdraw that repair.** This goes past the brief's stated goal that a review "never withdraws a repair it did not show". The case, built on C208's G (`v1.md:1761`; G is C33's second review, `v1.md:1621`):
- [x] **A12's two branches treat a review that a later "seen again" has superseded in different ways.** At `v1.md:945-955`, branch (i) (the record holds the approval) loses as soon as a later file sees the repair again. C208's last step relies on this (`v1.md:1761`: F8 with `?` → exit 5). Branch (ii) (`held_match` names the repair's line with `rebound`) has no such limit. The case:
- [x] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/specs/review-file/v1.md)
- [x] **A review written before the repair, saved unchanged, still withdraws the repair. This breaks the brief's own invariant, and the brief's reason for the offer-`other` cell is false in the same way as the C159 reason it fixes.**
- [x] **The invariant "A review decides an orphan only if it showed that orphan" (l.291) is unscoped, and a frozen cell contradicts it.**
- [x] **The C209 / C200-variant fixture mixes two examples.**
- [x] **The binding gate (K) reads its pins from this brief, so the planner's revision pass edits the gate.**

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
- By / date: Eduard Ralph / 2026-12-13

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 4 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
- issue_204 (accepted with known gaps, ledger-safe): file a follow-up to replace A11/A12 with a per-row decision counter; until then name in question 32 the A12 repeated-repair (ABA) case, the two-step takeover via "seen again" (`m` then `?`/`x` from a pre-repair review), and the inconsistent supersession between A12's two branches.
