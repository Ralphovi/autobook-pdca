# Adversarial review — issue_210 (review-file: `unverified` cells, G1, E4)

Target: `$PDCA_TARGET` (working tree = BASE `956a92c` + patch; `git diff HEAD` equals `patch.diff`).
Docs-only patch; C4-verify is UNVERIFIABLE by design.

## Refutation attempts that landed

- NEEDS-HUMAN [impl] — **G1's group is undefined for a one-way hold, and C172 avoids exactly that case.** G1 (`docs/design/specs/review-file/v1.md:927-931`) takes along "rows that hold each other". E4 (`v1.md:1475`) defines the pair only as symmetric. A hard hold (0005 `:1390-1393`) is directional: it queues every create whose screen the held entry enters. **Failing case:** after U1, the user edits only `2d4f6a`'s written entry to −64,50 EUR. `0b1c2d`'s entry (−64,30 EUR, 2026-09-01) is still inside `2d4f6a`'s exact screen (−64,30 EUR, 2026-09-02, ±5 days), so `2d4f6a` is still held, but `0b1c2d` no longer is. The spec gives no outcome for U1 with `x` on `0b1c2d`, or with `x` on `2d4f6a`, under G1. The same gap exists for a transitive chain (A holds B, B holds C) and for two `unverified` rows from different batches. `resolve BATCH` (0005 `:2234-2236`) only ever decides rows of one batch together. C172 (`v1.md:1838`) edits **both** amounts, so neither row is held, and never hits these cases. One implementation could reject both rows and another could reject one, and both would pass every case. Fix: state the relation (either direction or mutual? transitive closure? same batch?) and add the one-sided C172 variant, or record it as an Open question if 0005 §10.4 does not settle it.
- NEEDS-HUMAN [human] — **No staging state records the "claim the rebind kept", but three cells depend on it.** The `unverified` rebind (`v1.md:856`, C181 `v1.md:1847`) keeps the claim on X' alongside the claim on Y. Reject (`v1.md:847`) releases "on a `rebound` row the claim its rebind kept as well", and the reapproval (`v1.md:850`) leaves "a claim a rebind kept and the pause" untouched. The only place that former entry is stored is `human_correction`. An ordinary rebind stores it there too, but **releases** that claim (`v1.md:828`). The claim comes back only on withdrawal (`v1.md:811`; 0005 `:1407-1416` looks claims up through `matched_entry` and proposal ID only). **Failing case:** `c9e2d5` after C135 then C162 (rebound to R, `human_correction` = Q, applied) is then made `unverified` by a failing `resolve --keep-current`. That row has the same Match, `match_source` and `human_correction` as `1c3e5a` after C181, yet it keeps no claim on Q. To implement `:856` as written, `decide` would have to treat `human_correction` on an `unverified` `rebound` row as a live claim. For `c9e2d5` that would bring back the orphaned claim on Q, and the pause of `Aktiva:Bank:Waehrungskonto` with it, which 0005 never imposes. Telling the two rows apart needs a recorded fact: a staging field, or a rule in the recovery specification. That is a design or scope decision, not a wording fix.
- NEEDS-HUMAN [human] — **Numbering collides with #211's reserved slots.** The new Open question is numbered 33 (`v1.md:2164`, cited at `v1.md:853`), but the brief lists "question 33" among #211's out-of-scope items and calls this question "v4's question 34". The *Conformance* intro also now says "the numbers C187 to C199 are not used" (`v1.md:1274`), while the brief assigns "C187 onwards" to #211. That gives #211 two normative sentences to reverse, and a cross-reference (`:853`) that breaks if #211 inserts its own question 33. The brief contradicts itself here ("the next free Open question" against "question 33" being #211's). A human should choose the numbering with #211 before this is accepted.

## Evidence I could not re-run

- NEEDS-HUMAN [human] — **Toolchain unavailable, verdict provisional (not a refutation).** The harness checkers named in the brief are missing from this sandbox: `results/issue_199/check-decision-table.py` (T), `check-table-ownership.py --diff` (R), `results/issue_203/check-pinned-cells.py` with #205's pins (K), and `results/issue_198/check-0005-anchors.py` (8). So I cannot confirm the nine pinned outcomes (`v1.md:842-860`). What I did instead:
  - An independent partition check of the `Status=unverified` block (`v1.md:842-860`) over Match{none,search,chosen,rebound} × Orphaned × Offer × Decision{keep,omitted,create,confirm,match,skip,reject} × Same × Edited. That is 448 cells, matching the brief's "448 problems" on BASE, and each falls in **exactly one** row: no gap and no overlap.
  - The (P) grep on `v1.md` prints `0`, and `grep -c interim` prints `0`.
  - `#211` appears only at `v1.md:1027`, `:1489`, `:1679` and its link definition `:2240`.
  - The diff touches only `v1.md`. No table row outside the `unverified` block changed.
  - The `[s182]` anchor matches 0005's heading `#### 18.2 S2: the units side`.
  - `gate-logs/C4-ci.log` shows `nox -s gate` (docs included) green.

## Attempted and could not refute

- The iteration-2 finding on C13's `m` sub-case is fixed. F6 now shows `d3f1a8.m8a1d6c3f5e20` (R) under the row (`v1.md:1679`), and `d3f1a8` is on the multi-currency `Aktiva:Bank:Waehrungskonto`, so its offer is `full`. Stage 1 therefore accepts the `m`, and the exit 5 can only come from the table cell at `v1.md:853`, which is the right reason.
- The C182 replay with a second copy of Y (`v1.md:1848`) now forces G2 to run: Same=`yes`, Orphaned=`no`, cell `v1.md:850`, exit 5 from G2. A replay path that skips G2 would fail this case.
- The C47 peer that the review does not list (`v1.md:1713`), and G1's live re-evaluation under the writer lock (`v1.md:932-934`, C172), are both covered.
- G1 never lifting an `exit 5` (C171, `v1.md:1837`), the contradiction with `a` (C170), and the revision bump that makes a stale V exit 3 (C48, `v1.md:1714`) all match 0005 §10.3 (`0005:1648-1660`).
- The E4 setup matches `0005:2226-2229`: an unbalanced hand-written entry is a load error the first load did not report, and when the batch assertions fail, every row becomes `unverified`.
- The invariant holds: every `unverified` cell's outcome is `record` (staging-only), `no-op`, `exit 5` or `unreachable`, and none adds the row to the write batch.

<!-- pdca:leaf-complete -->
