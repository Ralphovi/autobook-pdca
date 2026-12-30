# Build notes: issue 215, review-file-drop-orphan-and-rebind (iteration 3)

One file changes: `docs/design/specs/review-file/v1.md`. "BASE" is `origin/main` at `3e75efa`.
`v1.md` is the same there as at the brief's `12f1bee`, so the brief's `v1.md` line numbers hold.
0005 changed between the two, so its line numbers moved. 0005 citations below are on `3e75efa`:

- `0005:1478-1484`: a hard hold is never released by an edit or a lost identity
- `0005:1516-1535`: *A matched entry that changes* (the brief says 1496-1515)
- `0005:1537-1568`: *Choosing between candidates*
- `0005:2693-2694`: `match_source` is `search | chosen`

No test file ships (the brief says none; docs only).

I started from iteration 2's patch, which was not rejected as a whole. To do that I read `iteration-v2/`
(its patch and build notes, and the adversary's three findings), because the carry-forward's line numbers refer to that tree.

## What this iteration changed

| Finding | Fix (patched `v1.md` line) |
|---|---|
| A review saved unchanged could refuse the whole file where a `search` match's entry was edited first | New R4 paragraph at :999. A `pending` or `approved` row with a `search` match and `held_match` `null` gets `?`, never `a`. New case C225 (:1713), also in G3 (:931) and question 12 |
| R1's "`m` is legal on the pre-marked line" lost its cases, and C206 does not test it | New cases C223 (`no_chosen_match`, :1711) and C224 (`fx_confirmation`, `fx_offered` `false`, :1712), cited at :317 |
| C180 was withdrawn although its results hold | Restored under its own ID (:1702) and removed from the withdrawn list |
| C4: were the named checkers run? | Yes, all of them, on BASE and on the patched file. Output is at the end. The reviewer does not see these notes and may raise it again |

- **C180 keeps its ID.** The adversary suggested a new one. The ID was never withdrawn on `main`, only in this unmerged
  patch, so nothing is reused.
- **C122 is restored too.** It had the same fault: rejecting an `approved` row after its entry was edited still gives the same result.
  The other 50 withdrawn cases stay withdrawn: their setup or a result needs a removed state. C121 and C133 also had steps
  that still give the same result, but other steps of theirs now come out differently. C221 covers the steps that still hold.
- **R1's exception stays.** It can be reached without a rebind. A row that is no trade line but has a trade entry
  among its candidates is queued by the trade screens (`0005:3542-3563`, "candidate is a trade"), so its offer is `full` and
  `m` is legal on any candidate. Once the user removes that entry, the offer is `no_chosen_match` while the row still
  holds its chosen match. If a two-currency entry takes its place, the offer is `fx_confirmation`. Removing the exception would make the
  unedited review abort.

## For the human to decide at sign-off

1. **The new `?` rule covers every `null` `held_match` on a `search` row**, not only an edited or deleted entry. That includes
   an identical copy (C127) and a line §7 offers. In all of them G3 refuses an `a`, and 0005 pre-marks only rows that
   "passed the gates". It changes what `review-file` writes, not what `decide` does with any mark.
   On BASE the edited or deleted case was already `?`, through the removed offer.
2. **`apply --from` with a stale match: the spec and 0005 may disagree.** R4 says `apply --from` uses the same two stages as
   `decide`, so G2 refuses the whole file (exit 5). `0005:1520-1522` says apply drops that one row and
   carries on. BASE had the same refusal. It is a design decision, so I left it. C221 therefore speaks of `decide` only.
3. **The pre-marking rule for a changed `chosen` entry (iteration 2) is my reading.** 0005 does not say what `review-file` writes
   between the user's edit and the next `apply`. The rule adds no state.
4. **C220 to C225 go beyond the brief's condition for new cases** (a live table row that lost its last case; none did).
   C221 to C225 answer the two carry-forwards. C220 keeps the only test of G1 on an entry that can no longer be located.
5. **Cases I reworded by dropping a step** that needed a removed state: C1, C14, C27, C28, C134, C136, C200.
6. **The `applied` + `keep`/`omitted` row (BASE 864) says more than the minimum:** "or when its matched entry changes",
   from 0005 §18.1, *One decision per row*. The outcome kind stays `no-op`.
7. **Before publish (from the brief):** file the follow-up for the second comment's item, or use `Refs #215`;
   and file the code follow-up (`src/autobook/pipeline/` still implements orphan, rebind and repair).

## What changed, by BASE line

| BASE `v1.md` | Change |
|---|---|
| 93-94, 101-142 | *Orphaned row* and offer `orphan` removed; offer items renumbered 1-5, with their "item N" references (also BASE 573) |
| 164-167, 172, 195-196 | R1: the `orphan` row and paragraph removed |
| 229-232 | The content-hash sentence now speaks of any candidate line (`0005:1540-1543`) |
| 314-325, 348-351 | `m`: no orphaned row; an accepted `m` is always `chosen`; the C207 citation is now C206, C223 and C224 |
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
| 1072-1127 | Pre-marking and held matches are `chosen` only; the entry that no line shows any more (iteration 2) |
| 1129-1139 | *The pause in a review* removed |
| 1152-1155, 1216 | R5 |
| 1270-1272 | R6: a rejected row only |
| 1327-1330 | Conformance ranges plus the withdrawn-ID sentences |
| 1334-1367 | E1: row `4b7a10` removed. The second block's two orphaned rows are now two EUR lines of the multi-currency source, so C2 still has a ledger to run on (same expected result) |
| 1650-1678, 1691-1700 | E6: F2, F3, F8 and F9 removed. F1, F7 and F10 keep their names |
| 48-49, 314-325, 976-990 | Iteration 3: the *Scope* row on pre-marking points to R4; R1 and G3 cite the new cases; R4 gains *A `search` match not shown as the proposal* |

## Withdrawn cases (50), ID and BASE line

C12 1741, C15 1744, C29 1758, C30 1759, C31 1760, C61 1790, C118 1847, C121 1850, C123 1852, C130 1859, C131 1860, C133 1862, C135 1864, C137 1866, C138 1867, C139 1868, C140 1869,
C145 1874, C146 1875, C147 1876, C148 1877, C152 1881, C153 1882, C154 1883, C155 1884, C156 1885,
C157 1886, C158 1887, C159 1888, C160 1889, C161 1890, C162 1891, C163 1892, C164 1893, C165 1894,
C166 1895, C167 1896, C169 1898, C178 1907, C181 1910, C182 1911, C183 1912, C184 1913,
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
| C122 | 1851 | setup spelled out instead of "as C121"; same result (iteration 3) |
| C134 | 1863 | dropped the third leg (edit of P) |
| C136 | 1865 | only the E2 leg remains |
| C179 | 1908 | same exit 5, now given as G2: T's identity no longer resolves |
| C180 | 1909 | same five results, now given as G2 and the table; explanation reworded (iteration 3) |
| C200 | 1916 | same exit codes, now G2; dropped the last leg (rebind); added the deletion of Q and its copy (iteration 2) |

C2 (BASE 1731) has unchanged text but runs on the rewritten E1 second block.

## Open questions

No renumbering. Each removed question leaves a one-line "Withdrawn" item, because Markdown numbers a list
from its first item only: without them, 27, 29, 31 and 32 rendered as 24 to 27. The table's `(question 34)` reference stays byte-identical, which (R) depends on. Every number maps to itself.

- **Removed (BASE line):** 24 (2083), 25 (2090), 26 (2096), 28 (2125), 30 (2151). Under *Left open*:
  "An orphaned row accepts only `m` or `x`" (2309) and "The `match_source` a withdrawn rebind leaves" (2328).
- **Reworded:** 1, 12, 14, 19, 23, 29, 31, 32, 35, 36, and *A conflict between sources*.
  - 23 quoted 0005 orphan text that no longer exists. It now quotes `0005:1550-1554` and `0005:3032-3034`.
    The decision (per candidate) is unchanged.
  - 29 rested on the orphan repair. It now rests on `0005:1564-1566` and `0005:3721-3722`.
  - 32 keeps only its live exception (C149).

## Ruled out

- **Keeping dead rows next to their old live neighbours:** 47 rows would stay where 3 cover the same cells.
- **Renaming the axis values or dropping the `Orphaned` column:** the checker pins the header and axes.
- **Letting G3 accept the `a` instead of writing `?`:** it would change live cells' effect and could create over a match the user never saw as proposed.
- **A new state, offer or comment line for a changed matched entry:** returning the row to `pending` is apply's and propose's job (brief, *Invariant*).

## Refuting the checks

- **(a) Genuine red?** Yes. On BASE, which is the fix reverted, (K) fails the three removal pins (658, 808 and 1090 wrong
  cells), (P) prints 319 and (P2) prints 5. All pass after the patch. (T), (A), the six live-cell pins and the gate are green-only, as the brief says.
- **(b) Production path?** Yes, for what they cover: the checkers read the delivered `v1.md` itself. They do not judge the prose
  or the cases, so nothing mechanical goes red without this iteration's three fixes. Those are judgement.
- **(c) Fixture includes the fault?** Yes. All 3360 cells are evaluated, the removed-state cells included.

## Other checks

- **(R), which live cells changed** (with the checker's own cell expansion, BASE row line to cells):
  504 live; 103 changed; 816: 24, 852: 12, 855: 1, 864: 24, 865: 18, 869: 24; outcome kind changed: 0.
  These are the six pinned rows with the counts the brief predicts. (R) exits 1 whenever it reports problems; 103 is the required count.
- **(P), surviving lines:** patched 744, 745 and 746, the legend items **Match**, **Orphaned** and **Offer**.
- **Case IDs** (ad-hoc script): 50 withdrawn, exactly those listed in *Conformance*; no duplicate; no citation of a missing case; no reference to a missing question.
- **Gate:** `engine/nox.sh gate` exits 0 (3192 passed, 15 `live_paperless` deselected). One line of G3 was rewrapped afterwards;
  `docs` and `typos` were run again and pass. The run was allowed pypi.org and files.pythonhosted.org.
- **Commit hooks:** `gitleaks stdin` on the file finds nothing, and `git diff --check` is clean. I did not run the hooks through a real commit.

## Commands and output

Run with `python3 -I -B` from the worktree with absolute paths to the harness scripts (`-B` writes no bytecode into the
read-only harness). Paths are shortened here, and (K)'s failure lines are cut at 210 characters. `base.md` is `v1.md` at `origin/main`. The script, with `$f` the file checked:

```
f=$1
p(){ grep -iE 'orphan|rebound|rebind|repair|paus' $f | grep -vE '^\| Status \| Match \| Orphaned \|' | grep -vE '^\|[^|]*\|[^|]*\|[^|]*\|[^|]*\|[^|]*\|[^|]*\|[^|]*\| unreachable'; }
echo "(T)"; python3 -I -B results/issue_199/check-decision-table.py $f; echo "[exit $?]"
echo "(K)"; python3 -I -B results/issue_203/check-pinned-cells.py --pins-from results/issue_215/brief.md $f | cut -c1-210; echo "[exit ${PIPESTATUS[0]}]"
echo "(R)"; python3 -I -B results/issue_199/check-table-ownership.py --diff base.md $f --own Match=rebound,repaired --own Orphaned=yes --own Offer=orphan > r.out; echo "[exit $?]"; head -1 r.out
echo "(P)"; p | wc -l; echo "(P2)"; awk -F'|' '/^\|/ && $9 ~ /^ *unreachable/ && tolower($9) ~ /orphan|rebound|rebind|repair|paus/' $f | wc -l
echo "(A)"; python3 -I -B results/issue_198/check-0005-anchors.py $f docs/design/proposals/draft/0005-beancount-ledger.md; echo "[exit $?]"
```

### base

```
(T)
76 rows, 3360 cells: 0 uncovered, 0 with more than one outcome
[exit 0]
(K)
FAIL `pin: Match=rebound,repaired => unreachable`  (1344 cells, 658 wrong)
        {'Status': 'applied', 'Match': 'rebound', 'Orphaned': 'no', 'Offer': 'orphan', 'Decision': 'confirm', 'Same': 'no', 'Edited': 'no'} -> line 867: 'exit 5: stage 1 aborts a and s under the offer orphan (K
        {'Status': 'applied', 'Match': 'rebound', 'Orphaned': 'no', 'Offer': 'orphan', 'Decision': 'confirm', 'Same': 'no', 'Edited': 'yes'} -> line 867: 'exit 5: stage 1 aborts a and s under the offer orphan (
        {'Status': 'applied', 'Match': 'rebound', 'Orphaned': 'no', 'Offer': 'orphan', 'Decision': 'confirm', 'Same': 'yes', 'Edited': 'no'} -> line 867: 'exit 5: stage 1 aborts a and s under the offer orphan (
        {'Status': 'applied', 'Match': 'rebound', 'Orphaned': 'no', 'Offer': 'orphan', 'Decision': 'confirm', 'Same': 'yes', 'Edited': 'yes'} -> line 867: 'exit 5: stage 1 aborts a and s under the offer orphan 
        {'Status': 'applied', 'Match': 'rebound', 'Orphaned': 'no', 'Offer': 'orphan', 'Decision': 'create', 'Same': 'no', 'Edited': 'no'} -> line 867: 'exit 5: stage 1 aborts a and s under the offer orphan (K1
FAIL `pin: Orphaned=yes => unreachable`  (1680 cells, 808 wrong)
        {'Status': 'applied', 'Match': 'chosen', 'Orphaned': 'yes', 'Offer': 'orphan', 'Decision': 'confirm', 'Same': 'no', 'Edited': 'no'} -> line 867: 'exit 5: stage 1 aborts a and s under the offer orphan (K
        {'Status': 'applied', 'Match': 'chosen', 'Orphaned': 'yes', 'Offer': 'orphan', 'Decision': 'confirm', 'Same': 'no', 'Edited': 'yes'} -> line 867: 'exit 5: stage 1 aborts a and s under the offer orphan (
        {'Status': 'applied', 'Match': 'chosen', 'Orphaned': 'yes', 'Offer': 'orphan', 'Decision': 'confirm', 'Same': 'yes', 'Edited': 'no'} -> line 867: 'exit 5: stage 1 aborts a and s under the offer orphan (
        {'Status': 'applied', 'Match': 'chosen', 'Orphaned': 'yes', 'Offer': 'orphan', 'Decision': 'confirm', 'Same': 'yes', 'Edited': 'yes'} -> line 867: 'exit 5: stage 1 aborts a and s under the offer orphan 
        {'Status': 'applied', 'Match': 'chosen', 'Orphaned': 'yes', 'Offer': 'orphan', 'Decision': 'create', 'Same': 'no', 'Edited': 'no'} -> line 867: 'exit 5: stage 1 aborts a and s under the offer orphan (K1
FAIL `pin: Offer=orphan => unreachable`  (1680 cells, 1090 wrong)
        {'Status': 'applied', 'Match': 'chosen', 'Orphaned': 'no', 'Offer': 'orphan', 'Decision': 'confirm', 'Same': 'no', 'Edited': 'no'} -> line 867: 'exit 5: stage 1 aborts a and s under the offer orphan (K1
        {'Status': 'applied', 'Match': 'chosen', 'Orphaned': 'no', 'Offer': 'orphan', 'Decision': 'confirm', 'Same': 'no', 'Edited': 'yes'} -> line 867: 'exit 5: stage 1 aborts a and s under the offer orphan (K
        {'Status': 'applied', 'Match': 'chosen', 'Orphaned': 'no', 'Offer': 'orphan', 'Decision': 'confirm', 'Same': 'yes', 'Edited': 'no'} -> line 867: 'exit 5: stage 1 aborts a and s under the offer orphan (K
        {'Status': 'applied', 'Match': 'chosen', 'Orphaned': 'no', 'Offer': 'orphan', 'Decision': 'confirm', 'Same': 'yes', 'Edited': 'yes'} -> line 867: 'exit 5: stage 1 aborts a and s under the offer orphan (
        {'Status': 'applied', 'Match': 'chosen', 'Orphaned': 'no', 'Offer': 'orphan', 'Decision': 'create', 'Same': 'no', 'Edited': 'no'} -> line 867: 'exit 5: stage 1 aborts a and s under the offer orphan (K1;
ok   `pin: Status=approved; Match=none,search,chosen; Orphaned=no; Offer=other; Decision=keep,omitted => record`  (24 cells, 0 wrong)
ok   `pin: Status=unverified; Match=none,search,chosen; Orphaned=no; Offer=other; Decision=reject => record`  (12 cells, 0 wrong)
ok   `pin: Status=unverified; Match=chosen; Orphaned=no; Offer=other; Decision=match; Same=yes; Edited=no => record`  (1 cells, 0 wrong)
ok   `pin: Status=applied; Match=none,search,chosen; Orphaned=no; Offer=other; Decision=keep,omitted => no-op`  (24 cells, 0 wrong)
ok   `pin: Status=applied; Match=none,search,chosen; Orphaned=no; Offer=other; Decision=create,confirm,match; Same=yes => no-op`  (18 cells, 0 wrong)
ok   `pin: Status=applied; Match=none,search,chosen; Orphaned=no; Offer=other; Decision=skip,reject => exit 5`  (24 cells, 0 wrong)
9 pins, 3 failing
[exit 1]
(R)
[exit 0]
diff: 3360 cells, 2856 owned (0 changed), 0 problems
(P)
319
(P2)
5
(A)
14 fragments, 0 unresolved
[exit 0]
```

### patched

```
(T)
32 rows, 3360 cells: 0 uncovered, 0 with more than one outcome
[exit 0]
(K)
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
(R)
[exit 1]
diff: 3360 cells, 2856 owned (2856 changed), 103 problems
(P)
3
(P2)
0
(A)
14 fragments, 0 unresolved
[exit 0]
```

(R) on the patched file, the start and end of its output (the script itself lists only the first 25 cells):

```
diff: 3360 cells, 2856 owned (2856 changed), 103 problems
  cell outside this child changed (base line 816 -> line 776): Status=approved, Match=none, Orphaned=no, Offer=other, Decision=keep, Same=yes, Edited=yes
      was: record the withdrawal ([§10.3][s103]): pending, no approval; a chosen match cleared and released, restoring no orphan; a rebound match replaced by the matched_entry that human_correction keeps, which restores the orphan
      now: record the withdrawal ([§10.3][s103]): pending, no approval; a chosen match cleared and released; a search match and its claim kept
  cell outside this child changed (base line 816 -> line 776): Status=approved, Match=none, Orphaned=no, Offer=other, Decision=keep, Same=yes, Edited=no
      was: record the withdrawal ([§10.3][s103]): pending, no approval; a chosen match cleared and released, restoring no orphan; a rebound match replaced by the matched_entry that human_correction keeps, which restores the orphan
      now: record the withdrawal ([§10.3][s103]): pending, no approval; a chosen match cleared and released; a search match and its claim kept
…
  … and 78 more
```
