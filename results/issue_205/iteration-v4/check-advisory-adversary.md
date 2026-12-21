# Adversarial review — issue_205 (iteration 4), `docs/design/specs/review-file/v1.md`

Scope: this diff, judged against the iteration-3 human rulings (items 1–5) and the brief's (S3). All `path:line` references point to the patched tree at `$PDCA_TARGET`.

## Attempts that did not refute the fix

- **(P) and interim.** `grep -ciE '#199|i199|#204|i204|#205|i205|next revision|later revision|interim'` on `docs/design/specs/review-file/v1.md` prints 0, and `grep -c interim` prints 0.
- **Gate.** `gate-logs/C4-ci.log` shows `nox -s gate` all green, including `docs` (179 links, 0 broken). C4-verify is UNVERIFIABLE (docs only), as the brief expects.
- **The (K) pins, checked by hand.** I checked all nine pins against the new rows at `docs/design/specs/review-file/v1.md:840-858`, and every one is covered by the kind it pins:
  - reject → `:845`;
  - (e) → `:844`;
  - skip/keep/omitted → `:840`/`:842`;
  - orphaned under `other` → `:854`;
  - `Same = no` → `:851`/`:852`;
  - reapproval → `:846`/`:847`/`:848`;
  - create with `m` → `:853`.
- **Pre-mark condition and the revision carve-out.** This was the iteration-1 finding, and it is fixed. `v1.md:1078-1086` now rules out any new revision, including the one `resolve` gives. E4/U1 (`v1.md:1555-1557`) and C188 (`v1.md:1957`) agree with that.
- **G1 internal consistency.** The iteration-2 finding is fixed. `v1.md:937-940` lists which no-ops G1 lifts, and C47, C170, C171, C172 and C193 each line up with it.

## Findings

- NEEDS-HUMAN [human] — **The binding checkers could not be re-run here (verdict provisional).** The harness scripts are absent from this bundle: `results/issue_199/check-decision-table.py` (T), `check-table-ownership.py --diff` (R), `results/issue_203/check-pinned-cells.py` (K) and `check-0005-anchors.py` (8). `brief.md:200-205` makes their pasted output binding. So the deterministic red→green for (R) and (K) is unconfirmed by this pass. My hand check of the pins and the (P) grep both pass. This is a toolchain/bundle gap, not a refutation, and it is the same gap rounds 1 and 2 flagged.

- NEEDS-HUMAN [impl] — **The new R2-shared-line paragraph is not scoped, and it contradicts R5 and R1 for an `unverified` `search` row.**
  - **What the patch says.** `v1.md:1120-1129` applies to *any* `unverified` row: "`review-file` still writes `-` on every line of the row and no `u`, and a `-` there ends no judgement … `decide` finds that line by the row's `matched_entry`". But R5's matching exception (`v1.md:1205-1211`) covers only a `chosen` or `rebound` match.
  - **Concrete failing case.** Take E4 as written: `3b5d7f` is `search` on T (`v1.md:1545-1548`, `held_match` T `search` at `:1558-1559`), with a judgement covering W as in C192. The user adds an identical copy of T before U1.
  - **What happens.** R3 makes `held_match` `null` (`v1.md:547`, "or where R2 shows its `search` match on one line with an identical entry"). R4's new paragraph then has U1 write `-` on W's line and says that `-` ends nothing. Two other rules disagree:
    - R5 `v1.md:1198-1200` says `review-file` MUST write `u` on W's line;
    - R5 `v1.md:1221-1224` makes the unedited save's `-` on W end W's coverage.
  - **Second conflict.** The "found by `matched_entry`" abort for `u` on the T+copy line contradicts R1 `v1.md:361-363`: the proposed match's line is "never one found from the row's live `matched_entry`".
  - **Why no case catches it.** C191 (`v1.md:1960`) tests only `chosen` rows (X, and T in C192's variant).
  - **Fix.** Scope `v1.md:1120` to `chosen`/`rebound`, or widen R5 and R1 to match, and add a `search` case.

- NEEDS-HUMAN [impl] — **A `u` on the line of an `unverified` create's own entry is legal, and it records the row's own booking as "unrelated" to the row.**
  - **How the line got there.** Ruling 2 now shows the entry `c2d4e6` wrote as a line of kind `m` in its own settlement evidence: `v1.md:1565`, `v1.md:1583`, C187 `v1.md:1956`.
  - **Why nothing stops `u` there.** R5 *Syntax* (`v1.md:1148-1150`) allows `u` on any settlement-evidence line with the row line `?` or `s`. The new aborts cover only the line `held_match` names with `chosen`/`rebound` (`v1.md:1110-1118`) and the R2-shared `matched_entry` line (`v1.md:1120-1129`). A create has `matched_entry` `null`, so neither applies.
  - **Concrete case.** U1 with `u` on `c2d4e6.m5d7f9b1e3a46` and `?` on `c2d4e6` is accepted and records the row's own entry under `unrelated`.
  - **Consequence.** The step-7 closing-balance deferral (0005 §10.3; `AGENTS.md`, "leaving out exactly the entries a recorded 'unrelated' judgement … covers") then leaves out that entry. Yet the entry is in the ledger while its line still counts as not applied, so the account's assertion fails where it should defer.
  - **Fix.** This is the same contradiction that ruling 1 closed for a held match. Mirror that abort for the line of the row's own created entry, and add a case.

- NEEDS-HUMAN [impl] — **C195's outcome answers an input its Setup column does not list.** In C195 (`v1.md:1964`), the setup lists `u`+`?`, `u`+`s`, `u`+`x`, and the later review with `m` cleared plus `u`. The outcome also gives "With `x` alone: accepted, `3b5d7f` `rejected` … `evidence_only`". No such input appears in the setup. Either add "U1 with `x` on `3b5d7f` alone" to the setup or drop the sentence. C195 is ruling 1's new case, so this is in scope.

- NEEDS-HUMAN [human] — **C194's S2 group membership is asserted, not sourced, and G1's S2 reach depends on it.**
  - **The setup's own premise excludes the fee.** C194 (`v1.md:1963`) books `f8a0b2` against `c2d4e6` alone ("the one cash row its review showed for it"). 0005 `:3424-3426` binds a units booking to "the cash rows the review showed for it", and that set does not include the later fee `9a0b1c`.
  - **The link is transitive and runs through an applied row.** C194 still says rejecting `9a0b1c` takes `f8a0b2` with it. That holds only through `9a0b1c` → trade `c2d4e6` (S1 settlement) → `f8a0b2` (S2 pairing), and `c2d4e6` is `applied`, outside the rejection.
  - **0005 defers the rule.** 0005 `:3492` leaves "the undo, repair and `resolve` rules for trade groups" to the S2 specification, and C194 itself says pairing "is §18.2's".
  - **This is probably the only reachable shape.** "Units only against a validated cash side" means a cash row the units were booked against is never unresolved alongside them. So G1's "rows of an S2 trade group" clause (`v1.md:927-930`) may have no other reachable instance.
  - **For the human.** Is this transitive membership intended (ruling 3), or should C194 assert less and leave group membership open?

- NEEDS-HUMAN [human] — **(low; this extends a reading #204 already made) The patch now pre-marks rows that carry settlement evidence.**
  - 0005 §18.1 `:3229-3230` says that while a row has settlement evidence, it "is never pre-marked".
  - The patch extends #204's pre-mark (`v1.md:1020-1023`, which does not exempt such rows) to `unverified` rows on settlement accounts:
    - C193 (`v1.md:1962`) has U3 pre-mark F under `9a0b1c`;
    - C195 (`v1.md:1964`) has a later review pre-mark T under `3b5d7f`, whose evidence includes W.
  - This may be the accepted reading (an `m` the user chose, shown again, is not the pipeline's pre-mark). If so, it deserves a sentence. If not, it is a gap #204 opened that this patch widens. I am not asking for an in-PR fix if the human has already ratified #204's reading.

<!-- pdca:leaf-complete -->
