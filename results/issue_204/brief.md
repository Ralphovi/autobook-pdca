# docs(review-file): applied rows, the applied-orphan repair and pre-marking on re-review

Re-plan v6 (2026-12-13), after the v5 sign-off answered `iterate-plan`. That sign-off
named three design questions and three implementation points. In this Plan session the
human settled all three questions (A, a and i below), chose **not to split**, and approved
the 0005 follow-up issue **#208**. v5 passed every binding check: on the folded base, (T)
exits 0, (R) reports 0 problems and (K) has 19 pins with 0 failing (re-run 2026-12-13). The
rejection was about design, not the build. So:

**Start from the v5 patch** (`results/issue_204/iteration-v5/patch.diff`, harness). Keep
everything in it that this brief does not change, and change exactly what *Changes from v5*
lists. Do not rebuild the file from scratch.

- **Slug:** review-file-applied-rows-repair-and-premark
- **Kind:** enhancement (design proposal content), documentation only
- **Defect:** After #203, the decide table's `applied` cells and every Match `repaired`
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
- **Success criterion:** In the patched tree (#203's accepted tree plus this patch):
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
- **Changes from v5** (the rebuild does exactly these on top of the v5 patch; line numbers
  are on the v5 patched `v1.md`):
  1. **Decision A.** Split row `:864` (`approved` | `repaired` | any | any | `reject`):
     - `Orphaned = no` → record `rejected` (as now);
     - `Orphaned = yes`, `Offer = orphan` → record `rejected`, subject to L3 (as now);
     - `Orphaned = yes`, `Offer = other` → exit 5: the review predates the orphan and
       did not show it, and a review that shows the orphan decides the row.

     Restate L3 (`:883-894`) and question 30 as decision A's one rule, scoped as above.
     Add the Open question on #203's any-offer orphaned `reject` cell (BASE `:769`,
     follow-up, no cell change). Extend C203 with the `repaired` row orphaned after a
     pre-repair review that offered `other`, saved with `x` → exit 5. C208 is A12's.
  2. **Decision 2, reading (a).** Reword the cell at `:855`, the C159 outcome
     (`:1691`, "F8 shows the row orphaned"), C156 if it relies on that reason, and
     question 30. They must say that the no-op accepts any offer-`orphan` review, because
     that review pre-marked nothing and the no-op records nothing. Reword the offer-`other`
     cell's reason (`:856`) to cover both a review that pre-marked the repair and one that
     predates it (decision 2 above). No outcome changes.
  3. **`count` and `fingerprint` of the held form.** Change R3's held-form definition
     (`:597-611`) and its JSON (`:613-630`), the G2 sentence (`:914-920`) and R4's *A
     match held* paragraph. The JSON example's F10 `c9e2d5` keeps `count` 2, because Q
     and its copy share one identity. Add **C209** on **E2**, row `c5d6e7`. It starts
     from C136's E2 variant (`v1.md:1446` on BASE): the ledger lacks the hand-written
     copy, `c5d6e7` is saved with `m` on `c5d6e7.m6a3f9e2d8c14` and recorded. That gives
     a chosen match on the entry Autobook created (A, `matched_entry` its `autobook-id`).
     - The user then books the hand-written entry B of E2 as written again: the same
       fingerprint as A, a different identity. A review written then shows A and B on
       one line with the number 2, two elements with `count` 1 each, as in C18. So R2
       keeps A from being marked, and the review holds the match: entry A, A's
       fingerprint, `count` 1.
     - That review saved as written → accepted, `c5d6e7` keeps its chosen match on A.
     - The user then adds an identical copy of A, with its `autobook-id`. The same
       review saved as written → exit 5 (G2): A's identity resolves to 2 entries, more
       than its `count` 1. v5's line-level `count` 2 would have accepted it.
     - Do states what the held-match comment names under the offer `no_create_multi`,
       following R6, as C204 does for `no_create`.
  4. **A11.** Extend G2's held guard (`:908-913`) to `m` on the `held_match` line, as
     above, and mirror it in R4's *Pre-marking on a re-review* (`:946-962`) and in R1's
     `held_match` exemption (`:325-336`).
     - Add **C206**: F7 saved with `m` on R and recorded (a chosen match on R, Q
       released); then F7 saved as written, with the pre-marked `m` on Q → exit 5 (G2).
       Separately, F7 saved as written twice with no other decision in between → accepted
       both times.
     - Add **C207**, next to C205: a row under `no_chosen_match` or `fx_confirmation`
       whose review pre-marked its chosen match. A later file withdraws or rejects the row,
       and is recorded. Then the first review saved as written → exit 5 (G2).
  5. **A12.** Add A12 to G2 next to A11 (`:908-913`), and point to it from the
     `approved`/`repaired` not-orphaned `keep`/`omitted` cell's reason (`:854`). The
     cell's outcome is unchanged.
     - Add **C208** on E6. G is C33's second review, written while `c9e2d5` is `applied`
       and before Q is edited: both lines `-`, `held_match` `null`. Then the user edits
       Q, and C153 (F8 with `m` on Q′) is recorded.
     - G saved as written, and G without `c9e2d5` → exit 5 each time (A12): G showed
       neither the repair nor the orphan, and its record does not hold the approval.
     - For contrast, F8 with `?` → accepted, the repair withdrawn (C158).
     - Then, after C153 again, C156's later review saved as written moves the approval
       to that review. F8 with `?` then exits 5 (A12): a later file has seen the repair
       again since F8.
     - Check C158 and C160 against A12. Their withdrawals stay accepted, and each case
       names which part of A12 accepts it.
  6. **#208.** Open question 31 names `[#208][i208]` as the issue that amends 0005
     §8.2/§18.1, and the `[i208]` link definition is added. Keep question 31's statement
     of the divergence.
  7. Keep everything else in v5. In particular, do not touch the `unverified` row's
     "an `applied` row is never booked again" clause (#205 owns it), and keep C200–C205
     except where items 1–4 extend them.
- **Falsifiability:**
  - **Deterministic red → green:** on BASE, (R) with BASE as both arguments exits 1
    (every owned cell interim), and (K) exits 1 (22 pins, 11 failing). **On the v5
    table, (K) exits 1 on decision A's pin alone** (22 pins, 1 failing), the only design
    change that a cell carries. Both were re-run on the revised brief. The patch must turn
    both checks to 0.
  - **Green-only:** (T), (8), (P) and `nox -s docs`.
  - **Left to judgement**, because no table axis carries them: A11, A12, the held
    `count` and `fingerprint`, decision 2's reason text, the scope of decision A, and the
    #208 citation. The scenarios are bound
    to this **checklist**. Do lists each item in `build-notes.md` with the case ID that
    carries it. The reviewer ticks each against that case's stated exit:
    1. C32: a held row saved unchanged → exit 0, `approved` with Q, queued at apply.
       Omitted → the same. `x` → `rejected`. `u` on Q's line → exit 5;
    2. a held row orphaned after the review, saved unchanged or omitted → exit 5 (C200);
    3. `repaired` with a copy of Q′, saved unchanged → exit 0, still `repaired` (C201);
    4. L3 (C202, C203): F8 (stale) with `m` on R → exit 5, with `x` → exit 5. F9 (fresh)
       with `m` on R → the repair, with `x` → `rejected`;
    5. **decision A:** a pre-repair review with offer `other`, the repair's claim orphaned
       since, saved with `x` → exit 5 (item 1's case);
    6. **decision 2 (a):** C159, F8 with `?` or omitting the row → exit 0, no-op and
       report, and the reason does not claim that F8 showed this orphan. The offer-`other`
       reason does not claim that every such review pre-marked the repair;
    7. **A11, sign-off point 1:** C206 → exit 5 after the newer choice; unchanged and
       undisturbed → accepted;
    8. **A11, sign-off point 3:** C207 → exit 5;
    9. **`count`, sign-off point 2:** C209 (E2, `c5d6e7`) → exit 5 with the extra copy
       of A, accepted without it;
    10. C158 (restore of Q) and C34 (coverage), as in v5. C158 and C160 name which part
        of A12 accepts their withdrawals;
    11. Open question 31 cites #208, and `[i208]` resolves;
    12. **A12, v6 plan review:** C208. G, a review written while the row was `applied`,
        saved as written or without the row after C153 → exit 5. F8 with `?` → withdrawn.
        After a later review re-approves the repair, F8 with `?` → exit 5;
    13. **decision A's scope:** L3, decision A and A12 are each stated for `applied`
        and `approved`/`repaired` rows only, and the new Open question names BASE `:769`
        as the exception.
  - C4-verify is UNVERIFIABLE (docs only).
- **Invariant to restore:** An `applied` row's decision changes only through
  `autobook undo` or §8.2's orphan repair (0005 §18.1, *One decision per row*). On the
  rows this bundle owns, `applied` rows and `approved` rows whose Match is `repaired`,
  and on `approved` rows that `review-file` pre-marks or holds, a review saved unchanged
  never withdraws or changes a decision it did not show. That holds also where the
  review was written before that decision (A11, A12), and where R2 keeps the recorded
  match from being marked. It may only refuse, and only where the row's state in
  staging, or the ledger's, has changed since the review (0005 §8.2, "the candidate line
  stays in the review file regenerated from it"; §18.1).
  - On those rows, a review decides an orphan only if it showed that orphan, withdraws a
    repair only if it showed that repair (A12), and a no-op decides nothing.
  - A review re-asserts only the match the row still holds. It never re-chooses one that
    a later decision replaced.
  - Every cell outside `applied`/`repaired` keeps #203's outcome, including the frozen
    cells where this invariant does not hold. One is BASE `:769`: an offer-`other`
    `reject` that decides an orphan it never showed. Another is BASE `:744`: a review
    written while a row was `pending`, saved with `?` after a later file approved the
    row, withdraws that approval. Both are named in the decision A follow-up Open
    question, and neither is changed here.
- **Repo + branch target:** Ralphovi/autobook @ main (built on the base that folds
  #203's accepted result, `$PDCA_VERIFY_BASE`)
- **Depends on:** 203
- **Ordering note:**
  - Second of three serial children of #199. It edits #203's table, and #205 depends on
    it.
  - #203 is published as draft PR #207, still open and unmerged. The flow builds this
    child on the folded integration branch.
  - #208 (the 0005 amendment) lands after #205 and before #197, like #206. It does not
    gate this bundle.
  - Closing: closes its own issue; `Refs #199`, `Refs #208`.
- **Surfaces:** data
- **Difficulty:** high. One file, but the change reaches R1, R2/R3 (`held_match` and its
  held form, `orphaned_claim`, `fx_offered`), R4 (stage 1 decoding, the table, L3, G2),
  R5, *Conventions*, *Scope*, *Conformance* and *Open questions*.
- **Scope:**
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
- **Repro instruction:** On the folded base (`git -C <target> show pdca-integration/main-r746277a58d04:docs/design/specs/review-file/v1.md`):
  - `check-table-ownership.py --diff v1.md v1.md --own Status=applied --own Match=repaired`
    exits 1 ("owned cell still interim");
  - `check-pinned-cells.py --pins-from results/issue_204/brief.md v1.md` exits 1.
  - On the v5 patched tree (BASE plus `iteration-v5/patch.diff`), the same (K) command
    exits 1 on decision A's pin alone. On that tree, the stale-review, `count` and
    re-choosing holes are reproduced by reading `:864`, `:603-604` with `:914-920`, and
    `:908-913`.
- **External dependencies:** none (python3 and nox; all four checkers are stdlib-only)
- **Test file:** none in the target (docs only; C4-verify UNVERIFIABLE).
  - Binding: `results/issue_199/check-decision-table.py` (T),
    `results/issue_199/check-table-ownership.py --diff` (R) and
    `results/issue_203/check-pinned-cells.py --pins-from results/issue_204/brief.md` (K),
    in the harness. (8) is `results/issue_198/check-0005-anchors.py`.
  - Do pastes all four outputs into `build-notes.md`. Do never edits a pin or a script. A
    pin Do believes is wrong against 0005 is reported in `build-notes.md` and left failing
    for the human.
- **Binding input (parent design):** the parent brief `results/issue_199/brief.md`
  (harness): sections *Two stages*, *Precedence*, *Table format*, *Settled decisions*,
  *File-level rules* and *Permitted amendments*, as amended by its v5/v6 sign-off
  carry-forwards. Where this brief and the parent differ, **this brief wins**. The starting
  point is the v5 patch, `results/issue_204/iteration-v5/patch.diff`. Its review findings
  are in `results/issue_204/iteration-v5/SUMMARY.md` §5–§6, and this brief settles the
  open ones.
- **Citations expected:** 0005 (`docs/design/proposals/draft/0005-beancount-ledger.md`)
  lines on `main`:
  - §8.2: `:1420-1427` (orphaned claim; the pause covers the whole source account) and
    `:1441-1484`. That range covers the two ways to resolve an orphan, and the chosen
    match's "resolve to exactly one entry … at `decide`, at apply, in the read-back, in
    recovery and in `autobook resolve`" at `:1466-1472`. Leaving the row at `?` keeps the
    orphan at `:1483-1484`;
  - §10.3: `:1663-1676`;
  - §12: pre-marking `:2637`;
  - §18.1: `:3260-3264` (an identical second entry queues the row) and `:3354-3362`;
  - staging: `:2495-2524`.
  - BASE `v1.md`: R3 `held_match` `:543`, the stage 1 decode table `:677-684`, K1
    `:686-690`, the decide table `:740-792`, L2 `:807-810`, G2 `:814-832`.
  - The v5 patched tree: see *Changes from v5*.
  - Tracker: #208 (the 0005 amendment), #129 (the writer part).
- **Prior-art check (triage cycles):** by path, `docs/design/specs/review-file/v1.md`.
  - Merged: PR #201 (#198).
  - Accepted, unmerged: draft PR #207 (#203), the base.
  - Open follow-ups against 0005: #206 (`m` on an FX confirmation) and #208 (held match).
  - Rejected: #199's v4–v6 attempts, and this bundle's v1–v5 (`iteration-v1..v5/`). v5 is
    rejected only on the items in *Changes from v5*. Do not re-attempt:
    - v5's `x` on a stale `repaired` orphan;
    - v5's line-level `count`;
    - an unguarded pre-marked `m`;
    - an unrouted A9;
    - a withdrawal of a repair from a review that did not show it.
- **Disposition hint:** new-feature

Plan-session record (2026-12-13, re-plan v6): the human chose **no split** and took the
planner's recommendations on all three design questions:
- **A**, one stale-review rule for every offer: a recording decision needs a review that
  showed this orphan. A stale `x` on a `repaired` orphan exits 5. #203's any-offer
  `reject` cell is left as a follow-up question.
- **a**, decision 2's no-op accepts any offer-`orphan` review, because it pre-marked
  nothing and records nothing.
- **i**, keep A9 at `decide` only, and route the 0005 amendment through a tracker issue.
  The human approved filing it: **#208**.

The sign-off's three implementation points are A11 (points 1 and 3) and the per-identity
`count` with a recorded `fingerprint` (point 2).

Plan-review response (v6 plan review, revision pass, 2026-12-13). Every finding was acted on
in the brief. The pin set is unchanged.
- Finding 1 (stale withdrawal of a repair) — confirmed. A decision does not bump a
  row's revision, so the exit 3 refusal of §10.3 does not catch it. Closed by **A12**, a
  file-level refusal. A `held_match` key alone would have broken C158 and C160, where F8
  and F9 withdraw the repair they recorded. So A12 also accepts the review whose record
  holds the row's approval. Decision 2's offer-`other` reason is reworded to cover a
  review that predates the repair. This is the planner's design choice, made on a
  revision pass without the human. **Sign-off should confirm A12**, or else narrow the
  invariant instead.
- Finding 2 (unscoped invariant) — the invariant, decision A, (O) and the restated L3
  are scoped to `applied` and `approved`/`repaired` rows. BASE `:769` (and `:744`) are
  named as the known exceptions in the follow-up Open question.
- Finding 3 (mixed fixture) — C209 now sits on E2's `c5d6e7`. It builds from C136's
  E2 variant (`v1.md:1446`), and C18 gives the line with one fingerprint and two
  identities. It no longer mentions `c9e2d5`.
- Finding 4 (the gate reads this brief) — (K) was re-run on the revised brief: v5
  table 22 pins, 1 failing; BASE 22 pins, 11 failing. The restated dry-run says so.
