# Adversarial review — #203 decide table (docs-only)

**Evidence re-run.** I could not reach the harness scripts (T)/(I)/(K): they are not in the target, and I was told not to look in other checkouts. So I wrote my own parsers in this sandbox's `work/` and ran them against the patched `target/docs/design/specs/review-file/v1.md`. Results:

- **Partition:** the table at `v1.md:730-781` has 50 rows that cover all 3 360 cells once each, with 0 overlaps and 0 gaps.
- **Pins:** all 11 backticked `pin:` spans from `brief.md` hold. 0 failures.
- **Interim ownership:** a cell's Outcome says `interim` exactly when its Status is `unverified`/`applied` or its Match is `repaired`.
- **`#199` references:** `grep -c "#199\|i199"` now prints 0. The `#204` count is 17 and the `#205` count is 8.
- **Anchor:** the new `s93` link points at `0005:1530` (`#### 9.3 Version gate`).
- **Docs gate:** `gate-logs/C4-ci.log` shows `docs_links: … 0 broken`.

The red side is trivially true, because `main` has no table. C4-verify UNVERIFIABLE is expected for a patch that only touches `docs/`. I could not refute the deterministic evidence.

## Findings

- NEEDS-HUMAN [impl] — The table row at `docs/design/specs/review-file/v1.md:737` contradicts its own cited case C142 (`v1.md:1428`). The row is `pending`/`approved`, `none`/`search`/`chosen`, Orphaned `no`, Offer `other`, `create`, Edited `no`, and its outcome is "record the create: `approved` … the approval". It lists C142 as a case that shows this. C142's second variant (C22's trade-line `a`, with the clearing account closed after the review and the fixed destination left untouched) expects "accepted, and that row is queued, **not approved**". That follows 0005 §18.1 (`0005:3104-3107`, "that row alone is queued") and §7 (`0005:1194-1197`, a changed gate result "is left out and reported").
  - **Concrete failing case:** a #194 parser that follows the table records `approved` plus the approval for C22's row. C142 requires `pending` with no approval. Both cannot be satisfied.
  - L1 (`v1.md:786-793`) makes this worse. It sits under "Where one fails, the file exits 5" (`v1.md:784`) but brings in two outcomes that are not exit 5 (queue the row; leave it out and report it). These override a table cell. The R4 preamble ("`decide` gives each row … the outcome of the one table row", `v1.md:687-689`) and brief (O) ("The only things that turn a table outcome into exit 5 are G2, G3 and the (L) checks") do not allow for that.
  - **Fix:** say in the table or in L1 that the §18.1 stale-clearing queue and the §7 changed-gate leave-out replace a `record the create` outcome with "row stays `pending`, no approval". Or narrow `v1.md:737`'s outcome, and remove C142 from its Cases column.
- NEEDS-HUMAN [human] — The table row at `v1.md:751` (`pending`/`approved`, Match includes `rebound`, Orphaned `yes`, Offer `orphan`, `match`, Same `no` → "record the rebind") goes against 0005's wording. 0005 §8.2 says, with no condition, "A different candidate under a rebound row aborts the parse" (`0005:1479`).
  - The patch keeps this choice in Open question 26 (`v1.md:1578-1582`), filed under "Choices no source fixes, **chosen for v1, to confirm**" (`v1.md:1439`).
  - The brief's Goal says "Where 0005 states an outcome, the spec follows it; where 0005 is silent, the spec says so in an Open question **instead of choosing**." Here 0005 does state an outcome, though it conflicts with §8.2's general "`m` on exactly one candidate line rebinds the row". The spec picked the reading that records. C140's last variant (`v1.md:1426`, a rebind to Q') depends on it.
  - A side effect: the second rebind overwrites `human_correction` with R, so Q's identity is lost from staging. A later withdrawal (`v1.md:734`) then restores R and not Q. Whether that is acceptable is a scope/0005-reading question for the maintainer. The literal alternative is to make this sub-cell `exit 5` and cite `0005:1479`.

## Refutation attempts that did not land

- **The G3 two-save bypass** (`s`/`x`, then `a`, `v1.md:738`, C128). The brief allows it on purpose (human decision 6), and `apply`'s §10.3 step-3 re-search covers it (`0005:1746-1750`).
- **The `x`-then-`a`/`confirm` route around the `v1.md:749` rebound exit 5** (C138 vs C147). It is consistent with Open question 25: `x` releases the claim, so a cleared rebind on a `rejected` row has no orphan to restore.
- **G2 "restores" making an orphan-restoring withdrawal refuse a file** (C139). The brief requires this ("releases, takes **or restores** all count").
- **K1 rows written as `exit 5` rather than `unreachable`** (`v1.md:762-763`, `:775-776`). Stage 1 has already aborted these, so stage 2 never reaches them. The outcome (exit 5, nothing recorded) is the same, so I am not raising it as a finding.
- **The E6 fixture arithmetic** (±5-day windows for P/Q/R, e4a2b6, S; candidate-line IDs). Consistent. Every name and ID is synthetic.
- **Applied create retry with the entry deleted.** It lands on the `no-op — interim` cell (`v1.md:768`), so nothing is re-created. That is consistent with §10.3 step 2 (`0005:1708-1712`).
- **Rubric surfaces** (money, ledger writes, boundary, privacy, licence). The patch only edits a spec, and no code path is touched. The double-booking items that do apply here (a currency-qualified claim in G2, and apply's single-candidate re-check left in place in G2's last sentence) are handled.

<!-- pdca:leaf-complete -->
