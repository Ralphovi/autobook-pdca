# Advisory security review — issue_203 (R4 decide table, `docs/design/specs/review-file/v1.md`)

**Attacker-reachable inputs this diff touches:** *Where untrusted input enters* item 5 (the review file as handed back), only in its design. The patch is docs-only. It specifies how `decide` decodes the saved file's marks (stage 1) and what each decoded decision does to staging (stage 2, the decide table, G2–G4). That is where a mis-designed rule would let a booking through without approval, or claim one posting twice. No code, no OFX or model or paperless path, and no fixture data is touched.

## Finding

- NEEDS-HUMAN [impl] — **High-class design gap, contained by apply's own check (no ledger harm as specified)**: the withdrawal of a rebind restores a claim without G2. `docs/design/specs/review-file/v1.md:746` (approved / `rebound` / not orphaned / `keep`,`omitted` → "record the withdrawal") together with `:728` ("A `rebound` match gives way to the `matched_entry` … that `human_correction` keeps, which restores the orphaned claim"). G2 (`:793-806`) checks only rows "on which the table records a `confirm` or a `match`". Its file-level accounting covers only "a claim the file releases is free, and one it takes is taken". A claim *restored* by a withdrawal is neither checked nor counted as taken. **Input:** the user's saved file. No attacker is needed, only a natural sequence of edits.
  - **Reproducer** (E6, synthetic):
    1. C135 leaves `c9e2d5` `approved`, `rebound` on R, with `human_correction` Q/`chosen`.
    2. The user reverts the edit of Q, so Q's identity resolves again.
    3. A review that lists `d3f1a8` but not `c9e2d5` is saved with `m` on Q under `d3f1a8`. G2 passes because no row's `matched_entry` is Q.
    4. F3 is then saved with `?` on `c9e2d5`. Line `:746` applies and `matched_entry` Q comes back.
    5. Staging now has two rows claiming Q for `Aktiva:Bank:Waehrungskonto`/EUR.
  - **Same result in one file:** a file that omits `c9e2d5` (a withdrawal) while it marks `m` on Q under `d3f1a8`. G2 does not count the restore as a take.
  - **Same result from C147's path:** F2 `m` → `x`, which releases P's claim. Then F2 `m` again re-approves the rebind and keeps `human_correction` P. Another row then takes P, and F2 with `?` restores P.
  - **Impact:** this is the rubric's *Double-booking* class ("one posting matched twice"). It does not reach the ledger, because 0005 requires a chosen match to be "unclaimed by another row" at apply and in the read-back (`0005-beancount-ledger.md:1488`, `:1745`), and the pause (`:1674`) queues the rows meanwhile. It is still a staging state 0005's claim model forbids, and every later command has to resolve it.
  - **Test gap:** C139 (`:1406`) covers only the friendly withdrawal, where nobody has taken the restored entry.
  - **Fix:** make G2 count a claim restored by a withdrawal as taken. A file whose restore collides with another row's claim, live or taken in the same file, exits 5. Add a case for both the two-file and the one-file sequence.
  - **For the human:** 0005 `:1671` says only that clearing "restores the orphaned claim". It does not say what happens if that entry is claimed since. The builder should record that the exit-5 choice goes beyond 0005, as an Open question if needed.

## Checked, no finding

- **Partition:** I enumerated it with a stdlib script in this sandbox (`enum.py`) over the seven axes. 46 table rows cover all 3,360 cells exactly once, with no gap and no overlap. So no decoded decision reaches `decide` without a defined outcome.
- **Stage 1 decode:** `create` versus `confirm` is fixed by the recorded `held_match` (`:689-690`), never by live state. A saved file cannot turn into a create over a live match on a re-read. G3 (`:808-814`) refuses the pending/approved create over a `search` match the review did not show as proposed. Its exemption for skipped and rejected rows is the brief's settled v5 decision 6, so I do not raise it.
- **The confirm double-match:** G2 now requires the confirm's search, re-run under the lock, to find its entry as the only candidate (`:799-802`, C124). This closes iteration 1's "picks between several candidates" finding.
- **Orphaned rows:** stage 1 aborts `a`, `s` and `u` under the offer `orphan`. An orphaned row takes only `x`, or `m` under a review that showed the orphan (`:681`, `:766`). The orphan-gone case exits 5. No path drops an orphaned claim through a create or a skip.
- **Version gate:** iteration 1's over-settled order is gone. `:669-674` leaves the gate's place open, as the new Open question does. The gate still runs before anything is recorded, so "a review generated before a version change is booked" is not reachable.
- **Interim rows:** `unverified`, `applied` and `repaired` accept only `?` or omission, and exit 5 otherwise. This is conservative, records nothing and writes nothing. Whether `apply --from` runs the table is deferred to #204 in an Open question, so per the protocol it is settled.
- **Privacy:** all E6 data is visibly synthetic: payees such as MUSTERMARKT and Zeta Markt, made-up hex IDs and ULIDs, and no IBAN. The new `held_match` record field holds a line ID only, with no memo or document text.
- **Gates:** C4-ci passes (`gate-logs/C4-ci.log`, docs session included). C4-verify is UNVERIFIABLE because the patch is docs-only, as the brief expects. T2 reports that no security-relevant path was touched, which is correct for a spec-only change.

<!-- pdca:leaf-complete -->
