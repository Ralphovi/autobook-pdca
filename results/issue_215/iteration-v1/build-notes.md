# Build notes: issue 215, review-file-drop-orphan-and-rebind

One file changes: `docs/design/specs/review-file/v1.md`. "BASE" is `origin/main` at `3e75efa`.
`v1.md` is the same there as at the brief's `12f1bee`, so the brief's `v1.md` line numbers hold.
0005 did change between the two, so its line numbers moved. All 0005 citations below are on `3e75efa`:

- `0005:1516-1535`, *A matched entry that changes* (the brief says 1496-1515)
- `0005:1537-1568`, *Choosing between candidates*
- `0005:2693-2694`, `match_source` is `search | chosen`
- `0005:3032-3034`, §12, where `m` is legal
- `0005:3721-3722`, an applied row's decision changes through undo, or when its matched entry changes

No test file ships (the brief says none; docs only). Command output is at the end.

## For the human to decide at sign-off

1. **C220 is new, and the brief's condition for adding one is narrower than my reason.**
   The brief allows C220+ when a live decide-table row loses its last case. No row did. But C184 was
   the only case for G1's live rule on an entry that "can no longer be located", and C184 is
   rebind-based. C220 keeps its two `x` legs, set up by C180's edit of X instead. Questions 35 and 36
   now cite it. If you would rather not add it, G1 and questions 35 and 36 need their citations removed.
2. **A coverage gap I did not fill.** R1 and R3 still let `m` be pre-marked under `no_chosen_match` or
   `fx_confirmation` (on the line `held_match` names with `chosen`). Every case that exercised this was
   rebind-based (C30, C31, C207), so no case exercises it now.
3. **A behaviour the spec no longer describes.** *Pre-marking* says `review-file` MUST write `m` on the
   line of the recorded `chosen` match. If the user edits that entry and `review-file` runs before apply
   or propose has returned the row to `pending`, there is no such line. BASE covered this with the orphan
   state. The brief puts it with apply and propose (`0005:1520-1527`), so I added no rule. 0005 does not
   say what `review-file` writes in that window.
4. **Cases I withdrew although some legs would still give the same result:** C121 (first leg), C122 and
   C180. Each existed to test the orphaned claim, and C121's other legs now give different results. What
   still covers an edited matched entry at `decide`: C179 (the T' leg), C200 and C220.
5. **Cases I reworded by dropping a leg** that needed a removed state: C1, C14, C27, C28, C134, C136,
   C200. The remaining legs keep their expected results. C14's dropped leg (the first file again after an
   edit of P) would still be a table `no-op`, but `apply --from` now returns that row to `pending`
   (`0005:1796-1806`), so I did not keep it half-stated.
6. **Line 864 says more than the minimum.** Its new Outcome adds "or when its matched entry changes",
   following `0005:3721-3722`. Without it, "only through `autobook undo`" would contradict 0005. The
   outcome kind stays `no-op`.
7. **Before publish (from the brief):** file the follow-up for the second comment's item, or use `Refs #215`;
   and file the code follow-up (`src/autobook/pipeline/` still implements orphan, rebind and repair).

## What changed, by BASE line

| BASE `v1.md` | Change |
|---|---|
| 93-94, 101-142 | *Orphaned row* and offer `orphan` removed; offer items renumbered 1-5, with their "item N" references (also BASE 573) |
| 164-167, 172, 195-196 | R1: the `orphan` row and paragraph removed |
| 229-232 | The content-hash sentence now speaks of any candidate line (`0005:1540-1543`) |
| 314-325, 348-351 | `m`: no orphaned row; an accepted `m` is always `chosen`; the C207 citation is now C206 |
| 421-422 | R2: the orphaned-row sentence removed |
| 505, 549-551, 579, 597-641 | R3: `orphan`, `orphaned_claim` and `rebound` removed, including from both JSON examples |
| 659-664, 678-680 | *A destination typed over*: rebind and orphan exclusions removed |
| 710-711, 721-724, 739, 746-749 | R4 intro, check order and stage 1: pause, K1, L2 and L3 removed. K2 keeps its name, because live Outcomes cite it |
| 771-779 | Legend: the three "kept only so the checked table keeps its format" items |
| 806-810 | Pause paragraph removed |
| 814-889 | Decide table: 76 rows become 32 (29 live, then 3 `unreachable` rows covering all 2856 dead cells, the fewest boxes possible) |
| 904-928 | L2 and L3 removed |
| 949-990 | G1: citations; the unlocatable-entry text no longer speaks of orphans or rebinds |
| 1001-1069 | G2: the repair-withdrawal and rebind-restore rules removed |
| 1072-1127 | Pre-marking and held matches are `chosen` only |
| 1129-1139 | *The pause in a review* removed |
| 1152-1155, 1216 | R5 |
| 1270-1272 | R6: a rejected row only |
| 1327-1330 | Conformance ranges plus the withdrawn-ID sentences |
| 1334-1367 | E1: row `4b7a10` removed. The second block's two orphaned rows are now two EUR lines of the multi-currency source, so C2 still has a ledger to run on (same expected result) |
| 1650-1678, 1691-1700 | E6: F2, F3, F8 and F9 removed. F1, F7 and F10 keep their names |

## Withdrawn cases (52), ID and BASE line

C12 1741, C15 1744, C29 1758, C30 1759, C31 1760, C61 1790, C118 1847, C121 1850, C122 1851,
C123 1852, C130 1859, C131 1860, C133 1862, C135 1864, C137 1866, C138 1867, C139 1868, C140 1869,
C145 1874, C146 1875, C147 1876, C148 1877, C152 1881, C153 1882, C154 1883, C155 1884, C156 1885,
C157 1886, C158 1887, C159 1888, C160 1889, C161 1890, C162 1891, C163 1892, C164 1893, C165 1894,
C166 1895, C167 1896, C169 1898, C178 1907, C180 1909, C181 1910, C182 1911, C183 1912, C184 1913,
C185 1914, C186 1915, C201 1917, C202 1918, C203 1919, C207 1923, C208 1924.

## Reworded cases, ID and BASE line

| Case | Line | What changed |
|---|---|---|
| C1 | 1730 | dropped the `4b7a10` rebind outcome |
| C3 | 1732 | row `4b7a10` becomes `8c01d2` |
| C4 | 1733 | same, with the added line adjusted to that row |
| C14 | 1743 | dropped the retry after an edit of P |
| C27 | 1756 | E1's two conversion rows only |
| C28 | 1757 | dropped the rebind and pause outcomes |
| C63 | 1792 | first ID taken from `8c01d2` |
| C65 | 1794 | row `4b7a10` becomes `8c01d2` |
| C107 | 1836 | dropped "holds no orphaned claim" |
| C134 | 1863 | dropped the third leg (edit of P) |
| C136 | 1865 | only the E2 leg remains |
| C179 | 1908 | same exit 5, now given as G2: T's identity no longer resolves |
| C200 | 1916 | same exit codes, now G2; dropped the last leg (rebind) |

C2 (BASE 1731) has unchanged text but runs on the rewritten E1 second block.

## Open questions

No renumbering: the list already had a gap at 33, so the spec does not require consecutive numbers.
The table's `(question 34)` reference stays byte-identical, which (R) depends on. Every number maps to itself.

- **Removed (BASE line):** 24 (2083), 25 (2090), 26 (2096), 28 (2125), 30 (2151). Under *Left open*:
  "An orphaned row accepts only `m` or `x`" (2309) and "The `match_source` a withdrawn rebind leaves" (2328).
- **Reworded:** 1, 12, 14, 19, 23, 29, 32, 35, 36, and *A conflict between sources*.
  - 23 quoted 0005 orphan text that no longer exists. It now quotes `0005:1550-1554` and `0005:3032-3034`.
    The decision (per candidate) is unchanged.
  - 29 rested on the orphan repair. It now rests on `0005:1564-1566` and `0005:3721-3722`.
  - 32 keeps only its live exception (C149).

## Ruled out

- **Keeping dead rows next to their old live neighbours** (only rewording Outcomes): 47 rows would stay
  where 3 cover the same cells.
- **Renaming the axis values or dropping the `Orphaned` column:** the checker pins the header and axes.
- **Renumbering cases or questions:** IDs are cited from tests and other issues.
- **Writing new rules for an edited matched entry:** that is apply's and propose's job (brief, *Invariant*).

## Refuting the checks

- **(a) Genuine red?** Yes. On BASE, which is the fix reverted, (K) fails the three removal pins
  (658, 808 and 1090 wrong cells), (P) prints 319 and (P2) prints 5. All pass after the patch.
  (T), (A), the six live-cell pins and the gate are green-only, as the brief says.
- **(b) Production path?** Yes. The checkers read the delivered `v1.md` itself, not a copy or a model of it.
  They check the table, anchors and words. They do not check whether the prose and cases are right:
  that is judgement, and I checked separately that no prose cites a withdrawn case or removed question.
- **(c) Fixture includes the fault?** Yes. All 3360 cells are evaluated, the removed-state cells included.

## (R): which live cells changed

103, exactly the six pinned rows (BASE line: cells): 816: 24, 852: 12, 855: 1, 864: 24, 865: 18,
869: 24. The other 401 of 504 live cells have unchanged Outcome text, and no live cell's outcome kind
changed. (R) exits 1 whenever it reports problems; 103 is the required count.

## (P): surviving lines

The three legend items, at patched lines 744, 745 and 746 (**Match**, **Orphaned**, **Offer**). Each is one
physical line, so no wrapped continuation matches.

## Gate and formatting

`./engine/nox.sh gate` exit 0: fmt, lint, mypy, `pytest` (3192 passed, 15 `live_paperless` deselected),
licences, typos, docs. After the gate I changed one sentence in R5 and re-ran `typos docs` (both pass)
and all the harness checks. `git diff --check` is clean. The target's pre-commit hooks are a secret guard
only; I did not run them.

## Commands and output

The harness checks ran from the harness root with `python3 -I`. I added `-B` so Python writes no bytecode
into the read-only harness. BASE is read with `git show` through process substitution.
`W` is the worktree, `P=docs/design/specs/review-file/v1.md`.


### BASE (precondition; the fix reverted)

```
$ python3 -I -B results/issue_199/check-decision-table.py base
76 rows, 3360 cells: 0 uncovered, 0 with more than one outcome
[exit 0]
$ python3 -I -B results/issue_203/check-pinned-cells.py --pins-from results/issue_215/brief.md base
FAIL `pin: Match=rebound,repaired => unreachable`  (1344 cells, 658 wrong)
        {'Status': 'applied', 'Match': 'rebound', 'Orphaned': 'no', 'Offer': 'orphan', 'Decision': 'confirm', 'Same': 'no', 'Edited': 'no'} -> line 867: 'exit 5: stage 1 aborts a and s under the offer orphan (K1; [§8.2][s82])'
        {'Status': 'applied', 'Match': 'rebound', 'Orphaned': 'no', 'Offer': 'orphan', 'Decision': 'confirm', 'Same': 'no', 'Edited': 'yes'} -> line 867: 'exit 5: stage 1 aborts a and s under the offer orphan (K1; [§8.2][s82])'
        {'Status': 'applied', 'Match': 'rebound', 'Orphaned': 'no', 'Offer': 'orphan', 'Decision': 'confirm', 'Same': 'yes', 'Edited': 'no'} -> line 867: 'exit 5: stage 1 aborts a and s under the offer orphan (K1; [§8.2][s82])'
        {'Status': 'applied', 'Match': 'rebound', 'Orphaned': 'no', 'Offer': 'orphan', 'Decision': 'confirm', 'Same': 'yes', 'Edited': 'yes'} -> line 867: 'exit 5: stage 1 aborts a and s under the offer orphan (K1; [§8.2][s82])'
        {'Status': 'applied', 'Match': 'rebound', 'Orphaned': 'no', 'Offer': 'orphan', 'Decision': 'create', 'Same': 'no', 'Edited': 'no'} -> line 867: 'exit 5: stage 1 aborts a and s under the offer orphan (K1; [§8.2][s82])'
FAIL `pin: Orphaned=yes => unreachable`  (1680 cells, 808 wrong)
        {'Status': 'applied', 'Match': 'chosen', 'Orphaned': 'yes', 'Offer': 'orphan', 'Decision': 'confirm', 'Same': 'no', 'Edited': 'no'} -> line 867: 'exit 5: stage 1 aborts a and s under the offer orphan (K1; [§8.2][s82])'
        {'Status': 'applied', 'Match': 'chosen', 'Orphaned': 'yes', 'Offer': 'orphan', 'Decision': 'confirm', 'Same': 'no', 'Edited': 'yes'} -> line 867: 'exit 5: stage 1 aborts a and s under the offer orphan (K1; [§8.2][s82])'
        {'Status': 'applied', 'Match': 'chosen', 'Orphaned': 'yes', 'Offer': 'orphan', 'Decision': 'confirm', 'Same': 'yes', 'Edited': 'no'} -> line 867: 'exit 5: stage 1 aborts a and s under the offer orphan (K1; [§8.2][s82])'
        {'Status': 'applied', 'Match': 'chosen', 'Orphaned': 'yes', 'Offer': 'orphan', 'Decision': 'confirm', 'Same': 'yes', 'Edited': 'yes'} -> line 867: 'exit 5: stage 1 aborts a and s under the offer orphan (K1; [§8.2][s82])'
        {'Status': 'applied', 'Match': 'chosen', 'Orphaned': 'yes', 'Offer': 'orphan', 'Decision': 'create', 'Same': 'no', 'Edited': 'no'} -> line 867: 'exit 5: stage 1 aborts a and s under the offer orphan (K1; [§8.2][s82])'
FAIL `pin: Offer=orphan => unreachable`  (1680 cells, 1090 wrong)
        {'Status': 'applied', 'Match': 'chosen', 'Orphaned': 'no', 'Offer': 'orphan', 'Decision': 'confirm', 'Same': 'no', 'Edited': 'no'} -> line 867: 'exit 5: stage 1 aborts a and s under the offer orphan (K1; [§8.2][s82])'
        {'Status': 'applied', 'Match': 'chosen', 'Orphaned': 'no', 'Offer': 'orphan', 'Decision': 'confirm', 'Same': 'no', 'Edited': 'yes'} -> line 867: 'exit 5: stage 1 aborts a and s under the offer orphan (K1; [§8.2][s82])'
        {'Status': 'applied', 'Match': 'chosen', 'Orphaned': 'no', 'Offer': 'orphan', 'Decision': 'confirm', 'Same': 'yes', 'Edited': 'no'} -> line 867: 'exit 5: stage 1 aborts a and s under the offer orphan (K1; [§8.2][s82])'
        {'Status': 'applied', 'Match': 'chosen', 'Orphaned': 'no', 'Offer': 'orphan', 'Decision': 'confirm', 'Same': 'yes', 'Edited': 'yes'} -> line 867: 'exit 5: stage 1 aborts a and s under the offer orphan (K1; [§8.2][s82])'
        {'Status': 'applied', 'Match': 'chosen', 'Orphaned': 'no', 'Offer': 'orphan', 'Decision': 'create', 'Same': 'no', 'Edited': 'no'} -> line 867: 'exit 5: stage 1 aborts a and s under the offer orphan (K1; [§8.2][s82])'
ok   `pin: Status=approved; Match=none,search,chosen; Orphaned=no; Offer=other; Decision=keep,omitted => record`  (24 cells, 0 wrong)
ok   `pin: Status=unverified; Match=none,search,chosen; Orphaned=no; Offer=other; Decision=reject => record`  (12 cells, 0 wrong)
ok   `pin: Status=unverified; Match=chosen; Orphaned=no; Offer=other; Decision=match; Same=yes; Edited=no => record`  (1 cells, 0 wrong)
ok   `pin: Status=applied; Match=none,search,chosen; Orphaned=no; Offer=other; Decision=keep,omitted => no-op`  (24 cells, 0 wrong)
ok   `pin: Status=applied; Match=none,search,chosen; Orphaned=no; Offer=other; Decision=create,confirm,match; Same=yes => no-op`  (18 cells, 0 wrong)
ok   `pin: Status=applied; Match=none,search,chosen; Orphaned=no; Offer=other; Decision=skip,reject => exit 5`  (24 cells, 0 wrong)
9 pins, 3 failing
[exit 1]
$ python3 -I -B results/issue_199/check-table-ownership.py --diff base base --own Match=rebound,repaired --own Orphaned=yes --own Offer=orphan
diff: 3360 cells, 2856 owned (0 changed), 0 problems
[exit 0]
$ grep -iE 'orphan|rebound|rebind|repair|paus' base | grep -vE '^\| Status \| Match \| Orphaned \|' | grep -vE '^\|[^|]*\|[^|]*\|[^|]*\|[^|]*\|[^|]*\|[^|]*\|[^|]*\| unreachable' | wc -l
319
$ awk -F'|' '/^\|/ && $9 ~ /^ *unreachable/ && tolower($9) ~ /orphan|rebound|rebind|repair|paus/' base | wc -l
5
$ python3 -I -B results/issue_198/check-0005-anchors.py base <0005 on main>
14 fragments, 0 unresolved
[exit 0]
```

### Patched

```
$ python3 -I -B results/issue_199/check-decision-table.py patched
32 rows, 3360 cells: 0 uncovered, 0 with more than one outcome
[exit 0]
$ python3 -I -B results/issue_203/check-pinned-cells.py --pins-from results/issue_215/brief.md patched
ok   `pin: Match=rebound,repaired => unreachable`  (1344 cells, 0 wrong)
ok   `pin: Orphaned=yes => unreachable`  (1680 cells, 0 wrong)
ok   `pin: Offer=orphan => unreachable`  (1680 cells, 0 wrong)
ok   `pin: Status=approved; Match=none,search,chosen; Orphaned=no; Offer=other; Decision=keep,omitted => record`  (24 cells, 0 wrong)
ok   `pin: Status=unverified; Match=none,search,chosen; Orphaned=no; Offer=other; Decision=reject => record`  (12 cells, 0 wrong)
ok   `pin: Status=unverified; Match=chosen; Orphaned=no; Offer=other; Decision=match; Same=yes; Edited=no => record`  (1 cells, 0 wrong)
ok   `pin: Status=applied; Match=none,search,chosen; Orphaned=no; Offer=other; Decision=keep,omitted => no-op`  (24 cells, 0 wrong)
ok   `pin: Status=applied; Match=none,search,chosen; Orphaned=no; Offer=other; Decision=create,confirm,match; Same=yes => no-op`  (18 cells, 0 wrong)
ok   `pin: Status=applied; Match=none,search,chosen; Orphaned=no; Offer=other; Decision=skip,reject => exit 5`  (24 cells, 0 wrong)
9 pins, 0 failing
[exit 0]
$ python3 -I -B results/issue_199/check-table-ownership.py --diff base patched --own Match=rebound,repaired --own Orphaned=yes --own Offer=orphan
diff: 3360 cells, 2856 owned (2856 changed), 103 problems
  cell outside this child changed (base line 816 -> line 776): Status=approved, Match=none, Orphaned=no, Offer=other, Decision=keep, Same=yes, Edited=yes
      was: record the withdrawal ([§10.3][s103]): pending, no approval; a chosen match cleared and released, restoring no orphan; a rebound match replaced by the matched_entry that human_correction keeps, which restores the orphaned claim (g2 counts it); a search match and its claim kept
      now: record the withdrawal ([§10.3][s103]): pending, no approval; a chosen match cleared and released; a search match and its claim kept
  cell outside this child changed (base line 816 -> line 776): Status=approved, Match=none, Orphaned=no, Offer=other, Decision=keep, Same=yes, Edited=no
      was: record the withdrawal ([§10.3][s103]): pending, no approval; a chosen match cleared and released, restoring no orphan; a rebound match replaced by the matched_entry that human_correction keeps, which restores the orphaned claim (g2 counts it); a search match and its claim kept
      now: record the withdrawal ([§10.3][s103]): pending, no approval; a chosen match cleared and released; a search match and its claim kept
  cell outside this child changed (base line 816 -> line 776): Status=approved, Match=none, Orphaned=no, Offer=other, Decision=keep, Same=no, Edited=yes
      was: record the withdrawal ([§10.3][s103]): pending, no approval; a chosen match cleared and released, restoring no orphan; a rebound match replaced by the matched_entry that human_correction keeps, which restores the orphaned claim (g2 counts it); a search match and its claim kept
      now: record the withdrawal ([§10.3][s103]): pending, no approval; a chosen match cleared and released; a search match and its claim kept
  cell outside this child changed (base line 816 -> line 776): Status=approved, Match=none, Orphaned=no, Offer=other, Decision=keep, Same=no, Edited=no
      was: record the withdrawal ([§10.3][s103]): pending, no approval; a chosen match cleared and released, restoring no orphan; a rebound match replaced by the matched_entry that human_correction keeps, which restores the orphaned claim (g2 counts it); a search match and its claim kept
      now: record the withdrawal ([§10.3][s103]): pending, no approval; a chosen match cleared and released; a search match and its claim kept
  cell outside this child changed (base line 816 -> line 776): Status=approved, Match=none, Orphaned=no, Offer=other, Decision=omitted, Same=yes, Edited=yes
      was: record the withdrawal ([§10.3][s103]): pending, no approval; a chosen match cleared and released, restoring no orphan; a rebound match replaced by the matched_entry that human_correction keeps, which restores the orphaned claim (g2 counts it); a search match and its claim kept
      now: record the withdrawal ([§10.3][s103]): pending, no approval; a chosen match cleared and released; a search match and its claim kept
  cell outside this child changed (base line 816 -> line 776): Status=approved, Match=none, Orphaned=no, Offer=other, Decision=omitted, Same=yes, Edited=no
      was: record the withdrawal ([§10.3][s103]): pending, no approval; a chosen match cleared and released, restoring no orphan; a rebound match replaced by the matched_entry that human_correction keeps, which restores the orphaned claim (g2 counts it); a search match and its claim kept
      now: record the withdrawal ([§10.3][s103]): pending, no approval; a chosen match cleared and released; a search match and its claim kept
  cell outside this child changed (base line 816 -> line 776): Status=approved, Match=none, Orphaned=no, Offer=other, Decision=omitted, Same=no, Edited=yes
      was: record the withdrawal ([§10.3][s103]): pending, no approval; a chosen match cleared and released, restoring no orphan; a rebound match replaced by the matched_entry that human_correction keeps, which restores the orphaned claim (g2 counts it); a search match and its claim kept
      now: record the withdrawal ([§10.3][s103]): pending, no approval; a chosen match cleared and released; a search match and its claim kept
  cell outside this child changed (base line 816 -> line 776): Status=approved, Match=none, Orphaned=no, Offer=other, Decision=omitted, Same=no, Edited=no
      was: record the withdrawal ([§10.3][s103]): pending, no approval; a chosen match cleared and released, restoring no orphan; a rebound match replaced by the matched_entry that human_correction keeps, which restores the orphaned claim (g2 counts it); a search match and its claim kept
      now: record the withdrawal ([§10.3][s103]): pending, no approval; a chosen match cleared and released; a search match and its claim kept
  cell outside this child changed (base line 816 -> line 776): Status=approved, Match=search, Orphaned=no, Offer=other, Decision=keep, Same=yes, Edited=yes
      was: record the withdrawal ([§10.3][s103]): pending, no approval; a chosen match cleared and released, restoring no orphan; a rebound match replaced by the matched_entry that human_correction keeps, which restores the orphaned claim (g2 counts it); a search match and its claim kept
      now: record the withdrawal ([§10.3][s103]): pending, no approval; a chosen match cleared and released; a search match and its claim kept
  cell outside this child changed (base line 816 -> line 776): Status=approved, Match=search, Orphaned=no, Offer=other, Decision=keep, Same=yes, Edited=no
      was: record the withdrawal ([§10.3][s103]): pending, no approval; a chosen match cleared and released, restoring no orphan; a rebound match replaced by the matched_entry that human_correction keeps, which restores the orphaned claim (g2 counts it); a search match and its claim kept
      now: record the withdrawal ([§10.3][s103]): pending, no approval; a chosen match cleared and released; a search match and its claim kept
  cell outside this child changed (base line 816 -> line 776): Status=approved, Match=search, Orphaned=no, Offer=other, Decision=keep, Same=no, Edited=yes
      was: record the withdrawal ([§10.3][s103]): pending, no approval; a chosen match cleared and released, restoring no orphan; a rebound match replaced by the matched_entry that human_correction keeps, which restores the orphaned claim (g2 counts it); a search match and its claim kept
      now: record the withdrawal ([§10.3][s103]): pending, no approval; a chosen match cleared and released; a search match and its claim kept
  cell outside this child changed (base line 816 -> line 776): Status=approved, Match=search, Orphaned=no, Offer=other, Decision=keep, Same=no, Edited=no
      was: record the withdrawal ([§10.3][s103]): pending, no approval; a chosen match cleared and released, restoring no orphan; a rebound match replaced by the matched_entry that human_correction keeps, which restores the orphaned claim (g2 counts it); a search match and its claim kept
      now: record the withdrawal ([§10.3][s103]): pending, no approval; a chosen match cleared and released; a search match and its claim kept
  cell outside this child changed (base line 816 -> line 776): Status=approved, Match=search, Orphaned=no, Offer=other, Decision=omitted, Same=yes, Edited=yes
      was: record the withdrawal ([§10.3][s103]): pending, no approval; a chosen match cleared and released, restoring no orphan; a rebound match replaced by the matched_entry that human_correction keeps, which restores the orphaned claim (g2 counts it); a search match and its claim kept
      now: record the withdrawal ([§10.3][s103]): pending, no approval; a chosen match cleared and released; a search match and its claim kept
  cell outside this child changed (base line 816 -> line 776): Status=approved, Match=search, Orphaned=no, Offer=other, Decision=omitted, Same=yes, Edited=no
      was: record the withdrawal ([§10.3][s103]): pending, no approval; a chosen match cleared and released, restoring no orphan; a rebound match replaced by the matched_entry that human_correction keeps, which restores the orphaned claim (g2 counts it); a search match and its claim kept
      now: record the withdrawal ([§10.3][s103]): pending, no approval; a chosen match cleared and released; a search match and its claim kept
  cell outside this child changed (base line 816 -> line 776): Status=approved, Match=search, Orphaned=no, Offer=other, Decision=omitted, Same=no, Edited=yes
      was: record the withdrawal ([§10.3][s103]): pending, no approval; a chosen match cleared and released, restoring no orphan; a rebound match replaced by the matched_entry that human_correction keeps, which restores the orphaned claim (g2 counts it); a search match and its claim kept
      now: record the withdrawal ([§10.3][s103]): pending, no approval; a chosen match cleared and released; a search match and its claim kept
  cell outside this child changed (base line 816 -> line 776): Status=approved, Match=search, Orphaned=no, Offer=other, Decision=omitted, Same=no, Edited=no
      was: record the withdrawal ([§10.3][s103]): pending, no approval; a chosen match cleared and released, restoring no orphan; a rebound match replaced by the matched_entry that human_correction keeps, which restores the orphaned claim (g2 counts it); a search match and its claim kept
      now: record the withdrawal ([§10.3][s103]): pending, no approval; a chosen match cleared and released; a search match and its claim kept
  cell outside this child changed (base line 816 -> line 776): Status=approved, Match=chosen, Orphaned=no, Offer=other, Decision=keep, Same=yes, Edited=yes
      was: record the withdrawal ([§10.3][s103]): pending, no approval; a chosen match cleared and released, restoring no orphan; a rebound match replaced by the matched_entry that human_correction keeps, which restores the orphaned claim (g2 counts it); a search match and its claim kept
      now: record the withdrawal ([§10.3][s103]): pending, no approval; a chosen match cleared and released; a search match and its claim kept
  cell outside this child changed (base line 816 -> line 776): Status=approved, Match=chosen, Orphaned=no, Offer=other, Decision=keep, Same=yes, Edited=no
      was: record the withdrawal ([§10.3][s103]): pending, no approval; a chosen match cleared and released, restoring no orphan; a rebound match replaced by the matched_entry that human_correction keeps, which restores the orphaned claim (g2 counts it); a search match and its claim kept
      now: record the withdrawal ([§10.3][s103]): pending, no approval; a chosen match cleared and released; a search match and its claim kept
  cell outside this child changed (base line 816 -> line 776): Status=approved, Match=chosen, Orphaned=no, Offer=other, Decision=keep, Same=no, Edited=yes
      was: record the withdrawal ([§10.3][s103]): pending, no approval; a chosen match cleared and released, restoring no orphan; a rebound match replaced by the matched_entry that human_correction keeps, which restores the orphaned claim (g2 counts it); a search match and its claim kept
      now: record the withdrawal ([§10.3][s103]): pending, no approval; a chosen match cleared and released; a search match and its claim kept
  cell outside this child changed (base line 816 -> line 776): Status=approved, Match=chosen, Orphaned=no, Offer=other, Decision=keep, Same=no, Edited=no
      was: record the withdrawal ([§10.3][s103]): pending, no approval; a chosen match cleared and released, restoring no orphan; a rebound match replaced by the matched_entry that human_correction keeps, which restores the orphaned claim (g2 counts it); a search match and its claim kept
      now: record the withdrawal ([§10.3][s103]): pending, no approval; a chosen match cleared and released; a search match and its claim kept
  cell outside this child changed (base line 816 -> line 776): Status=approved, Match=chosen, Orphaned=no, Offer=other, Decision=omitted, Same=yes, Edited=yes
      was: record the withdrawal ([§10.3][s103]): pending, no approval; a chosen match cleared and released, restoring no orphan; a rebound match replaced by the matched_entry that human_correction keeps, which restores the orphaned claim (g2 counts it); a search match and its claim kept
      now: record the withdrawal ([§10.3][s103]): pending, no approval; a chosen match cleared and released; a search match and its claim kept
  cell outside this child changed (base line 816 -> line 776): Status=approved, Match=chosen, Orphaned=no, Offer=other, Decision=omitted, Same=yes, Edited=no
      was: record the withdrawal ([§10.3][s103]): pending, no approval; a chosen match cleared and released, restoring no orphan; a rebound match replaced by the matched_entry that human_correction keeps, which restores the orphaned claim (g2 counts it); a search match and its claim kept
      now: record the withdrawal ([§10.3][s103]): pending, no approval; a chosen match cleared and released; a search match and its claim kept
  cell outside this child changed (base line 816 -> line 776): Status=approved, Match=chosen, Orphaned=no, Offer=other, Decision=omitted, Same=no, Edited=yes
      was: record the withdrawal ([§10.3][s103]): pending, no approval; a chosen match cleared and released, restoring no orphan; a rebound match replaced by the matched_entry that human_correction keeps, which restores the orphaned claim (g2 counts it); a search match and its claim kept
      now: record the withdrawal ([§10.3][s103]): pending, no approval; a chosen match cleared and released; a search match and its claim kept
  cell outside this child changed (base line 816 -> line 776): Status=approved, Match=chosen, Orphaned=no, Offer=other, Decision=omitted, Same=no, Edited=no
      was: record the withdrawal ([§10.3][s103]): pending, no approval; a chosen match cleared and released, restoring no orphan; a rebound match replaced by the matched_entry that human_correction keeps, which restores the orphaned claim (g2 counts it); a search match and its claim kept
      now: record the withdrawal ([§10.3][s103]): pending, no approval; a chosen match cleared and released; a search match and its claim kept
  cell outside this child changed (base line 852 -> line 793): Status=unverified, Match=none, Orphaned=no, Offer=other, Decision=reject, Same=yes, Edited=yes
      was: record rejected: a new revision, no approval, every claim of the row released: the claim it held when resolve left it unverified, which staging keeps with the row among the batch journal's check inputs ([§10.4][s104]), and the claim on its matched_entry where a rebind recorded since has moved it (c181); the entry left as the user's; nothing is written to the ledger ([§10.3][s103]; g1)
      now: record rejected: a new revision, no approval, every claim of the row released, the one it held when resolve left it unverified included, which staging keeps with the row among the batch journal's check inputs ([§10.4][s104]); the entry left as the user's; nothing is written to the ledger ([§10.3][s103]; g1)
  … and 78 more
[exit 1]
$ grep -iE 'orphan|rebound|rebind|repair|paus' patched | grep -vE '^\| Status \| Match \| Orphaned \|' | grep -vE '^\|[^|]*\|[^|]*\|[^|]*\|[^|]*\|[^|]*\|[^|]*\|[^|]*\| unreachable' | wc -l
3
$ awk -F'|' '/^\|/ && $9 ~ /^ *unreachable/ && tolower($9) ~ /orphan|rebound|rebind|repair|paus/' patched | wc -l
0
$ python3 -I -B results/issue_198/check-0005-anchors.py patched <0005 on main>
14 fragments, 0 unresolved
[exit 0]
```
