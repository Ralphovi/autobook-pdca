# Adversarial review: #203 v7 (`docs/design/specs/review-file/v1.md`, docs only)

Line numbers are for the patched tree at `$PDCA_TARGET`.

## Evidence

- **C4-verify is UNVERIFIABLE, as the brief expects.** `gate-logs/C4-verify.log` exits 77 because the patch ships no test. That is the expected result for a docs-only patch, not a refutation. `gate-logs/C4-ci.log` shows `nox -s gate` green, `docs` included.
- **I re-derived the binding checks myself.** The harness scripts for (T), (I) and (K) are not in this bundle, so I wrote my own parser, kept in the sandbox. It covers `v1.md:740-792`:
  - **(T):** 3 360 cells, with no gaps and no overlaps.
  - **(K):** all 11 `pin:` spans in `brief.md` pass.
  - **(I):** every row with Status `unverified`/`applied` or Match `repaired` says "interim", and no other row does. Each applied interim row cites C14, and each unverified one cites C13.
  - **(P):** `#199|i199` occurs 0 times, `#204|i204` 17 times and `#205|i205` 8 times.
  - **(8):** the new anchors `s93` and `s104` resolve to the 0005 headings at 0005:1530 and 0005:2076.
  
  None of this could be made to fail.
- NEEDS-HUMAN [human] — Because my green result comes from a reimplementation and not from `results/issue_199/check-decision-table.py`, `check-table-ownership.py` or `results/issue_203/check-pinned-cells.py`, the red→green on the binding scripts is still unverified. The brief already plans for this ("The human re-runs them from the harness root at sign-off"). Re-run (T), (I), (K) and (8) from the harness root before accepting.

## Attacks on the fix

- NEEDS-HUMAN [impl] — **`s` and `x` apply §10.3's clearing of an `m`-recorded match differently, and C147 depends on the difference.**
  - Row `v1.md:765` (`s` on `approved`) says "on an approved row a `chosen` match cleared ([§10.3])". That reads 0005:1665-1667 ("a match an earlier `decide` recorded from an `m` that this file no longer carries: the recorded match is cleared and the row is decided by this file alone") as applying to a file that marks the row `s`.
  - Row `v1.md:768` (`x` on `pending`/`approved`/`skipped`, any match) says only "no approval, the claim released". It keeps `matched_entry`, although an `x` file carries the `m` no more than an `s` file does.
  - C147 (`v1.md:1457`) depends on the `x` reading. Concrete case: F2 `m` on P' (a rebind), recorded; then F2 `x` on `b8d1c4`; then F2 with that `m` again. The spec says "`approved` again, still `rebound`", through row 756 with Same `yes`.
  - If `x` cleared the rebind the way §10.3 clears a withdrawn one (restoring P from `human_correction`, 0005:1671-1672), `matched_entry` would be P. The `m` on P' would then have Same `no`, and row 757 would give exit 5.
  - No Open question records that `s` and `x` are read differently. The fix is to choose one reading for both rows, adjust C147 or C141 to match, and give the reason in the row text or an Open question.
- **The iteration-6 items hold up under attack:**
  - **G3/C129:** `v1.md:833-845`, the Edited definition at `:717-721`, R3 at `:629-633` and C129 at `:1439` agree. A destination typed over to another open expense account is Edited `no` and is not refused.
  - **Row 762:** `rebound`, Orphaned `yes`, Offer `orphan`, Same `no` now exits 5. C140's last variant and OQ 26 match.
  - **OQ 28:** the consequence sentence at `:1638-1645` now matches 0005:1648 and 1675.
  - **Stage 2 judges omitted rows:** `:664-665` and `:692-695` say so.
- **I traced every new case against the one table row it lands in and found no disagreement:** C117-C149, plus C13 and C14.
  - The iteration-4 contradiction between row 747 and C142 is gone: row 747 now carries "Where L1 queues the row or leaves it out, the same but `pending`".
  - The `applied` retry cells (`:779-781`) match 0005:1475-1478 and 1706-1715.
  - K1 (`:686-690`) matches 0005:1442-1443.
- **The precedence paragraph adds no order that 0005 doesn't fix.** `:657-671` orders only the handed-back-file check before the lock, which follows 0005:1631, and says no order is fixed under the lock.

## Unwarranted claims

- **I found none that is new to this round.** The remaining soft spots are already disclosed as Open questions, or were settled by the 2026-12-13 Plan decisions and the v5/v6 sign-offs, so I am not raising them again:
  - the `match_source` a withdrawn rebind leaves (`:1699-1707`);
  - the literal reading of "a different candidate under a rebound row" (OQ 26);
  - G3 being exempt for any typed-over `a` (v6 sign-off item 1).

## Summary

I tried to refute the partition, the pins, interim ownership, the deferral pointers, the anchors, the iteration-6 fixes, each case's mapping to its table row, and the precedence statement. I could not refute any of them. The one implementation finding is the `s`/`x` inconsistency in rows 765 and 768, which C147 depends on.

<!-- pdca:leaf-complete -->
