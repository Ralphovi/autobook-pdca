# Build notes: issue 215, review-file-drop-orphan-and-rebind (attempt 4)

One file changes: `docs/design/specs/review-file/v1.md` (446 lines added, 753 removed). "BASE" is `origin/main`
at `3e75efa`. `v1.md` is the same there as at the brief's `12f1bee`, so the brief's `v1.md` line numbers hold.
0005 changed between the two, so its line numbers moved. 0005 citations below are on `3e75efa`:

- `0005:1424-1430`: a queued row saved unchanged never blocks the rest of the file
- `0005:1478-1486`: a hard hold is never released by an edit or a lost identity
- `0005:1516-1535`: *A matched entry that changes* (the brief says 1496-1515)
- `0005:1537-1568`: *Choosing between candidates*
- `0005:1796-1807`: §10.3 step 2, `apply` returns an `applied` row whose entry is missing to `pending`
- `0005:2693-2694`: `match_source` is `search | chosen`

**No test file ships.** The brief names none. The patch changes only a specification, so no test of the target can go
red or green on it, and C4-verify will say UNVERIFIABLE. The binding red→green is the harness checkers; their output
is at the end. A test written for this would only test itself.

I started from iteration 3's patch, which was not rejected as a whole. To do that I read `iteration-v3/` (patch, notes,
review and adversary findings), because the carry-forward shortens the findings and its line numbers refer to that tree.

## For the human to decide at sign-off

1. **Accept the checkers' output (C4).** The reviewer has said in every round that it does not have the named checkers.
   They are in the harness (`results/issue_199`, `issue_203`, `issue_198`), not in its bundle, and no change to the patch
   can fix that. The output is at the end, and *How to validate by hand* repeats it.
2. **Which `search` matches are written `?`** (the reviewer's C3 in round 3). `v1.md:1017` covers every row whose `search`
   match the review does not show as its proposal: the entry was edited or deleted, an identical copy shares its line,
   or §7 only offers it. An `a` there would be a create, which G3 or the table refuses, so the unchanged file would record
   nothing; `0005:1429` says a queued row saved unchanged never blocks the file. The cost: on an `approved` row the
   unchanged file withdraws the approval. The match and its claim stay. On BASE an edited entry already gave `?`, through
   the removed offer; for the other two BASE only pointed to 0005 §12.
3. **What a review shows for a `chosen` match whose entry was edited** (`v1.md:972`). 0005 does not say what `review-file`
   writes between the user's edit and the next `apply`. My reading: no mark, and the unchanged file withdraws the match,
   so the row is `pending`, which is where `0005:1516-1535` puts it anyway.
4. **`apply --from` with a stale match.** R4 gives `apply --from` the same two stages as `decide`, so G2 refuses the whole
   file (exit 5). `0005:1520-1522` says `apply` drops that one row and carries on. BASE had the same refusal, so I left it;
   C221 speaks of `decide` only.
5. **C220's exit 0** (the reviewer's T5). It is the live half of BASE C184: `x` on one `unverified` row whose matched entry
   can no longer be located. G1 reads the accounts that entry posted to as the reach of the hold. The recovery
   specification owns that reach. The rule is BASE's; the case says it is revised if that specification decides otherwise.
6. **New cases.** The brief asks for a new case only where a live table row loses its last one. None did (checked by script). C220 to C225
   and the extra steps in older cases answer the three carry-forwards.
7. **The `applied` rows' Outcome text** (BASE 864, 865) says more than the minimum: it names who returns the row to
   `pending`. The outcome kinds are unchanged.
8. **Already on BASE, left alone.** For a `search` match on a line §7 offers, R1 (`v1.md:362`) calls `a` "§7's create over the
   candidates shown", while G3 refuses that `a` on a `pending` or `approved` row. Settling it would change a live rule.
9. **Prior art by path (C1).** I did not search closed or rejected PRs; the brief's list stands.
10. **Before publish (from the brief).** File the follow-up for the second comment's item, or use `Refs #215`. File the code
    follow-up: `src/autobook/pipeline/` still implements the removed states.
11. **If C4-ci is red with `No space left on device`,** the cause is this machine's `/tmp`, not the patch (see *Gate* below).

## What this attempt changed

| Finding of round 3 | Fix (patched `v1.md` line) |
|---|---|
| C5: R4 said "Saved unchanged, such a row" for two opposite outcomes | *Pre-marking on a re-review* (:951) is now three cases of which exactly one holds, each with its own saved-file outcome: **Pre-marked** (:957, kept and approved again), **Held** (:967, kept and approved again), **Not shown** (:972, withdrawn). *A match held, not marked* (:988) names its rows instead of "such a row" |
| An `applied` row whose matched entry was edited had no case | C14 (:1599): the applied file again. C152 (:1717), restored under its own ID: `?`, left out, `x`, and a review written after the edits. The table's `applied` rows (:805, :806) and a new paragraph in R4's intro (:688) say that `apply`, not `decide`, returns such a row to `pending` |
| Question 12 gave a false reason, and the identical-copy half of the `search` rule had no case | Question 12 (:1780) limits "never withdraws" to `chosen` matches and gives the real reason for the `?` and its cost; question 31 (:1913) likewise. C127 (:1704) now says that F4's row line is `?` and what F4 saved as written does, on a `pending` and on an `approved` row |
| C4: were the named checkers run? | Yes, all of them, on BASE and on the patched file. See decision 1 |

I also checked every step of all withdrawn cases against the finished text, because each round had found a step that still
holds. That and the rereading gave:

- C134's third step and C136's identical-copy step are back: both still hold.
- C122 (:1700) now has every mark an older file can carry after the edit (`x`, `s`, `a`, `m`, `?`). C180 (:1728), C222 (:1736) and
  C225 (:1739) each gained a step.
- The `search` rule (:1017) covers `applied` rows too: an `a` there is another decision, so the unchanged file would exit 5 (C150).
- G2 (:891) cites the cases for an identical copy, and says it does not judge an `applied` row even where the entry is gone.
- The `unverified` + `reject` outcome (:798) says "its claim", not "every claim": only a rebind gave a row a second one.

## Behaviour that changes for the same input

No live cell of the decide table changes its outcome (103 change their wording). But a file about a row whose matched entry
was edited used to meet a removed cell, and now meets a live one. These follow from 0005's change; I list them because an
implementer will notice them.

| After the user edited the matched entry | BASE | Now |
|---|---|---|
| `approved`, `chosen`: an older file with `a`, `s`, or `m` on another candidate | exit 5 (C121) | recorded (C122) |
| `approved`, `chosen`: an older file with `?`, or without the row | row unchanged (C123) | withdrawn, `pending` (C122, C222) |
| `applied`: a review written after the edit, with `m` on the edited entry, or `x` | repaired, or `rejected` (C153, C154) | exit 5 until `apply` has returned the row to `pending` (C152) |
| `pending`, `search`: a review written after the edit, with `m` on the edited entry | matched again (C147) | exit 5 (C225); the next `propose` searches again |
| `unverified`, `chosen`: `m` on another candidate, in a review written after the edit | matched to it (C181) | exit 5 (C180) |
| A confirm saved again with its destination typed over | exit 5 (C133) | queued with the edit, as when the entry is unchanged (C144) |
| `u` on the settlement evidence of a row whose match was edited | exit 5 (C145, C148) | accepted, R5 as for any row |

## What changed, by BASE line

| BASE `v1.md` | Change |
|---|---|
| 48-49 | *Scope*: the pre-marking row points to R4 |
| 93-94, 101-142 | *Orphaned row* and the offer `orphan` removed; offer items renumbered 1-5, with their "item N" references (also BASE 573) |
| 164-167, 172, 195-196 | R1: the `orphan` row and paragraph removed |
| 229-232 | The content-hash sentence now speaks of any candidate line (`0005:1540-1543`) |
| 314-325, 348-351 | `m`: no orphaned row; an accepted `m` is always `chosen`; the C207 citation is now C206, C223 and C224 |
| 421-422 | R2: the orphaned-row sentence removed; nothing else in that section |
| 505, 549-551, 579, 597-641 | R3: `orphan`, `orphaned_claim` and `rebound` removed, including from both JSON examples |
| 659-664, 678-680 | *A destination typed over*: rebind and orphan exclusions removed |
| 710-711, 721-724, 739, 746-749 | R4 intro, check order and stage 1: pause, K1, L2 and L3 removed, the paragraph on edited entries added. K2 keeps its name, because live Outcomes cite it |
| 771-779 | Legend: the three "kept only so the checked table keeps its format" items |
| 806-810 | Pause paragraph removed |
| 814-889 | Decide table: 76 rows become 32 (29 live, then 3 `unreachable` rows for all 2856 dead cells) |
| 904-928 | L2 and L3 removed |
| 932-999 | G1: citations; the unlocatable-entry text no longer speaks of orphans or rebinds |
| 1000-1057 | G2: the repair-withdrawal and rebind-restore rules removed |
| 1058-1070 | G3: C225 cited; nothing else |
| 1072-1127 | Pre-marking and held matches are `chosen` only, rewritten as described above; the `search` rule added |
| 1129-1139 | *The pause in a review* removed |
| 1152-1155, 1216 | R5 |
| 1270-1272 | R6: a rejected row only |
| 1327-1330 | *Conformance* ranges plus the withdrawn-ID sentences |
| 1334-1367 | E1: row `4b7a10` removed. The second block's two orphaned rows are now two EUR lines of the multi-currency source, so C2 still has a ledger to run on, with the same expected result |
| 1650-1678, 1691-1700 | E6: F2, F3, F8 and F9 removed. F1, F7 and F10 keep their names |

## Withdrawn cases (49), ID and BASE line

C12 1741, C15 1744, C29 1758, C30 1759, C31 1760, C61 1790, C118 1847, C121 1850, C123 1852, C130 1859, C131 1860,
C133 1862, C135 1864, C137 1866, C138 1867, C139 1868, C140 1869, C145 1874, C146 1875, C147 1876, C148 1877, C153 1882,
C154 1883, C155 1884, C156 1885, C157 1886, C158 1887, C159 1888, C160 1889, C161 1890, C162 1891, C163 1892, C164 1893,
C165 1894, C166 1895, C167 1896, C169 1898, C178 1907, C181 1910, C182 1911, C183 1912, C184 1913, C185 1914, C186 1915,
C201 1917, C202 1918, C203 1919, C207 1923, C208 1924.

Each needs a removed state, in its setup (the row `4b7a10`, or one of the removed reviews F2, F3, F8, F9 and C181's G) or in
its result (an orphaned claim, a rebind, a repair or the pause). Steps of theirs that still give the same result have a live
case: C30 and C207 in C223 and C224, C31 in C224, C118 and C131 in C225, C121 and C133 in C221, C130 in C126 and C221, C155 in C14 and C152,
C184 in C220, C185 in C177, and the `a` of C186 in C180.

## Reworded cases (16), ID and BASE line

| Case | BASE | What changed |
|---|---|---|
| C1 | 1730 | dropped the `4b7a10` rebind outcome |
| C3 | 1732 | row `4b7a10` becomes `8c01d2` |
| C4 | 1733 | same, with the added line adjusted to that row |
| C14 | 1743 | the last step edits Q as well as P, and says why nothing changes |
| C27 | 1756 | E1's two conversion rows only |
| C28 | 1757 | dropped the rebind and pause outcomes |
| C63 | 1792 | first ID taken from `8c01d2` |
| C65 | 1794 | row `4b7a10` becomes `8c01d2` |
| C107 | 1836 | dropped "holds no orphaned claim" |
| C122 | 1851 | setup spelled out instead of "as C121"; the `x` result is the same; `s`, `a`, `m` and `?` added |
| C134 | 1863 | "orphaned in the last" replaced by what is true now: P's identity no longer resolves |
| C136 | 1865 | the identical-copy step runs on a `chosen` match on Q instead of a rebind on R; the rebind steps dropped; E2's part unchanged |
| C152 | 1881 | same results for F1; the steps with a review written after the edits added |
| C179 | 1908 | same exit 5, now given as G2: T's identity no longer resolves |
| C180 | 1909 | same results, now given as G2 and the table; `m` on Y added |
| C200 | 1916 | same exit codes, now G2; dropped the last step (a rebind); added the deletion of Q and its copy |

C2 (1731) has unchanged text but runs on the rewritten E1 second block. C127 (1856) mentioned no removed state; it is extended,
as the table above says.

**New cases:** C220 (:1734) G1 with an entry that can no longer be located; C221 (:1735) a confirm or match of an entry edited or
deleted since the review; C222 (:1736) a review written after a `chosen` match's entry was edited or deleted; C223 (:1737) and C224
(:1738) the pre-marked line under `no_chosen_match` and `fx_confirmation`; C225 (:1739) a review written after a `search` match's
entry was edited or deleted.

## Open questions

No renumbering: every old number maps to itself. Each removed question leaves a one-line "Withdrawn" item, because Markdown
numbers a list from its first item only; without them, 27, 29, 31 and 32 rendered as 24 to 27. The table's `(question 34)`
reference stays byte-identical, which (R) depends on.

- **Removed (BASE line):** 24 (2083), 25 (2090), 26 (2096), 28 (2125), 30 (2151). Under *Left open*: "An orphaned row accepts
  only `m` or `x`" (2309) and "The `match_source` a withdrawn rebind leaves" (2328).
- **Reworded (BASE line):** 1 (1931), 12 (1966), 14 (2007), 19 (2028), 23 (2060), 29 (2146), 31 (2191), 32 (2212), 35 (2240),
  36 (2259) and *A conflict between sources* (2299).
  - 23 quoted 0005 text on orphans that no longer exists. It now quotes `0005:1550-1554` and `0005:3032-3034`. The decision
    (per candidate) is unchanged.
  - 29 rested on the orphan repair. It now rests on `0005:1564-1566` and `0005:3721-3722`.
  - 32 keeps only its live exception (C149).

## Ruled out

- **Keeping dead rows next to their old live neighbours:** 47 rows would stay where 3 cover the same cells.
- **Renaming the axis values or dropping the `Orphaned` column:** the checker pins the header and the axes.
- **Holding a `search` match beside an identical copy, as a `chosen` one is held, so that the approval survives:** it needs a
  second held form in R3 and new decoding and G2 rules for a live state. The brief freezes those.
- **Letting G3 accept the `a` instead of writing `?`:** it would change what a live cell does, and could create over a match
  the user never saw as proposed.
- **A new state, offer or comment line for a changed matched entry:** returning the row to `pending` is `apply`'s and
  `propose`'s job (brief, *Invariant*).
- **A new ID for C152:** the ID was withdrawn only in this unmerged patch, never on `main`, so nothing is reused.

## Refuting the checks

- **(a) Genuine red?** Yes for the removal. On BASE, which is the fix reverted, (K) fails the three removal pins (658, 808 and
  1090 wrong cells), (P) prints 319 and (P2) prints 5; after the patch they print 0 failing, 3 and 0. **No for this round's
  prose and case fixes:** I ran the checkers on iteration 3's tree too, and it passes them all. Nothing mechanical can go red
  for those; they need reading.
- **(b) Production path?** Yes, for what they cover: the checkers read the delivered `v1.md` itself, not a copy or a model of it.
- **(c) Fixture includes the fault?** Yes. All 3360 cells are evaluated, the 2856 removed-state cells included.

## Other checks

- **(R), which live cells changed** (with the checker's own table reader; BASE row line to cells): 504 live, 103 changed:
  816: 24, 852: 12, 855: 1, 864: 24, 865: 18, 869: 24, the counts the brief predicts. No live cell changed its outcome kind.
- **(P), surviving lines:** `v1.md:749`, `:750` and `:751`, the first lines of the legend items **Match**, **Orphaned** and **Offer**.
- **Case steps against the table:** I looked up 37 steps of the new and changed cases in the patched table; all give the stated
  outcome kind.
- **Case IDs:** 49 withdrawn, exactly those *Conformance* lists; no duplicate, no citation of a missing case, no reference to a
  missing question.
- **Frozen text:** #211's three sentences are unchanged. R2 differs only by the removed sentence, and G3 only by one added
  citation (C225). E2, E3 and E5 and R6's rules for multi-currency rows are unchanged.
- **Review rubric (`AGENTS.md`):** the diff touches one class, *failure granularity*: a stale match in `apply --from` refuses the
  whole file, as on BASE (decision 4). Examples and cases use synthetic names only.
- **Commit hooks:** `gitleaks stdin` finds nothing and `git diff --check` is clean. `patch.diff` applies to `origin/main` and
  reproduces the checked file byte for byte. I did not run the hooks through a real commit.
- **Gate:** `engine/nox.sh gate` exits 0 on the final text: all 8 sessions, 3192 tests passed (15 `live_paperless` deselected).
  The run before it, on the same text, failed with 585 `No space left on device` errors and no other error: the shared `/tmp` of
  this machine had used 99% of its 1,048,576 inodes, and one test run needs about 12,500. I deleted nothing there. The run that
  passed kept its temporary files in the worktree (`TMPDIR`). The gate was allowed to reach pypi.org and files.pythonhosted.org.

## How to validate by hand

From the harness root, with `F` the patched `v1.md`, `B` the BASE copy (`git -C ../autobook show origin/main:docs/design/specs/review-file/v1.md`)
and `O5` the target's `0005-beancount-ledger.md`, run the six commands below. Expected on the patched file: exit 0; `9 pins, 0 failing`;
exactly `103 problems`; `3`; `0`; `14 fragments, 0 unresolved`. (R) exits 1 whenever it reports problems, so exit 1 is right there.

Then read, since no checker judges prose: the decide table (:778-811), *Pre-marking on a re-review* to *A `search` match not shown as
the proposal* (:951-1036), the cases C14, C122, C127, C152, C180 and C220 to C225, and question 12 (:1780).

## Commands and output

Run from the harness root. `-B` keeps Python from writing bytecode into the read-only harness. Lines are cut at 190 characters.

### BASE

```
(T) $ python3 -I -B results/issue_199/check-decision-table.py $F
76 rows, 3360 cells: 0 uncovered, 0 with more than one outcome
[exit 0]
(K) $ python3 -I -B results/issue_203/check-pinned-cells.py --pins-from results/issue_215/brief.md $F
FAIL `pin: Match=rebound,repaired => unreachable`  (1344 cells, 658 wrong)
        {'Status': 'applied', 'Match': 'rebound', 'Orphaned': 'no', 'Offer': 'orphan', 'Decision': 'confirm', 'Same': 'no', 'Edited': 'no'} -> line 867: 'exit 5: stage 1 aborts a and s under
        {'Status': 'applied', 'Match': 'rebound', 'Orphaned': 'no', 'Offer': 'orphan', 'Decision': 'confirm', 'Same': 'no', 'Edited': 'yes'} -> line 867: 'exit 5: stage 1 aborts a and s unde
        {'Status': 'applied', 'Match': 'rebound', 'Orphaned': 'no', 'Offer': 'orphan', 'Decision': 'confirm', 'Same': 'yes', 'Edited': 'no'} -> line 867: 'exit 5: stage 1 aborts a and s unde
        {'Status': 'applied', 'Match': 'rebound', 'Orphaned': 'no', 'Offer': 'orphan', 'Decision': 'confirm', 'Same': 'yes', 'Edited': 'yes'} -> line 867: 'exit 5: stage 1 aborts a and s und
        {'Status': 'applied', 'Match': 'rebound', 'Orphaned': 'no', 'Offer': 'orphan', 'Decision': 'create', 'Same': 'no', 'Edited': 'no'} -> line 867: 'exit 5: stage 1 aborts a and s under 
FAIL `pin: Orphaned=yes => unreachable`  (1680 cells, 808 wrong)
        {'Status': 'applied', 'Match': 'chosen', 'Orphaned': 'yes', 'Offer': 'orphan', 'Decision': 'confirm', 'Same': 'no', 'Edited': 'no'} -> line 867: 'exit 5: stage 1 aborts a and s under
        {'Status': 'applied', 'Match': 'chosen', 'Orphaned': 'yes', 'Offer': 'orphan', 'Decision': 'confirm', 'Same': 'no', 'Edited': 'yes'} -> line 867: 'exit 5: stage 1 aborts a and s unde
        {'Status': 'applied', 'Match': 'chosen', 'Orphaned': 'yes', 'Offer': 'orphan', 'Decision': 'confirm', 'Same': 'yes', 'Edited': 'no'} -> line 867: 'exit 5: stage 1 aborts a and s unde
        {'Status': 'applied', 'Match': 'chosen', 'Orphaned': 'yes', 'Offer': 'orphan', 'Decision': 'confirm', 'Same': 'yes', 'Edited': 'yes'} -> line 867: 'exit 5: stage 1 aborts a and s und
        {'Status': 'applied', 'Match': 'chosen', 'Orphaned': 'yes', 'Offer': 'orphan', 'Decision': 'create', 'Same': 'no', 'Edited': 'no'} -> line 867: 'exit 5: stage 1 aborts a and s under 
FAIL `pin: Offer=orphan => unreachable`  (1680 cells, 1090 wrong)
        {'Status': 'applied', 'Match': 'chosen', 'Orphaned': 'no', 'Offer': 'orphan', 'Decision': 'confirm', 'Same': 'no', 'Edited': 'no'} -> line 867: 'exit 5: stage 1 aborts a and s under 
        {'Status': 'applied', 'Match': 'chosen', 'Orphaned': 'no', 'Offer': 'orphan', 'Decision': 'confirm', 'Same': 'no', 'Edited': 'yes'} -> line 867: 'exit 5: stage 1 aborts a and s under
        {'Status': 'applied', 'Match': 'chosen', 'Orphaned': 'no', 'Offer': 'orphan', 'Decision': 'confirm', 'Same': 'yes', 'Edited': 'no'} -> line 867: 'exit 5: stage 1 aborts a and s under
        {'Status': 'applied', 'Match': 'chosen', 'Orphaned': 'no', 'Offer': 'orphan', 'Decision': 'confirm', 'Same': 'yes', 'Edited': 'yes'} -> line 867: 'exit 5: stage 1 aborts a and s unde
        {'Status': 'applied', 'Match': 'chosen', 'Orphaned': 'no', 'Offer': 'orphan', 'Decision': 'create', 'Same': 'no', 'Edited': 'no'} -> line 867: 'exit 5: stage 1 aborts a and s under t
ok   `pin: Status=approved; Match=none,search,chosen; Orphaned=no; Offer=other; Decision=keep,omitted => record`  (24 cells, 0 wrong)
ok   `pin: Status=unverified; Match=none,search,chosen; Orphaned=no; Offer=other; Decision=reject => record`  (12 cells, 0 wrong)
ok   `pin: Status=unverified; Match=chosen; Orphaned=no; Offer=other; Decision=match; Same=yes; Edited=no => record`  (1 cells, 0 wrong)
ok   `pin: Status=applied; Match=none,search,chosen; Orphaned=no; Offer=other; Decision=keep,omitted => no-op`  (24 cells, 0 wrong)
ok   `pin: Status=applied; Match=none,search,chosen; Orphaned=no; Offer=other; Decision=create,confirm,match; Same=yes => no-op`  (18 cells, 0 wrong)
ok   `pin: Status=applied; Match=none,search,chosen; Orphaned=no; Offer=other; Decision=skip,reject => exit 5`  (24 cells, 0 wrong)
9 pins, 3 failing
[exit 1]
(R) $ python3 -I -B results/issue_199/check-table-ownership.py --diff $B $F --own Match=rebound,repaired --own Orphaned=yes --own Offer=orphan
diff: 3360 cells, 2856 owned (0 changed), 0 problems
[exit 0]
(P) $ grep -iE 'orphan|rebound|rebind|repair|paus' $F | grep -vE '^\| Status \| Match \| Orphaned \|' | grep -vE '^\|[^|]*\|[^|]*\|[^|]*\|[^|]*\|[^|]*\|[^|]*\|[^|]*\| unreachable' | wc -l
319
[exit 0]
(P2) $ awk -F'|' '/^\|/ && $9 ~ /^ *unreachable/ && tolower($9) ~ /orphan|rebound|rebind|repair|paus/' $F | wc -l
5
[exit 0]
(A) $ python3 -I -B results/issue_198/check-0005-anchors.py $F $O5
14 fragments, 0 unresolved
[exit 0]
```

### Patched

```
(T) $ python3 -I -B results/issue_199/check-decision-table.py $F
32 rows, 3360 cells: 0 uncovered, 0 with more than one outcome
[exit 0]
(K) $ python3 -I -B results/issue_203/check-pinned-cells.py --pins-from results/issue_215/brief.md $F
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
(R) $ python3 -I -B results/issue_199/check-table-ownership.py --diff $B $F --own Match=rebound,repaired --own Orphaned=yes --own Offer=orphan
diff: 3360 cells, 2856 owned (2856 changed), 103 problems
  cell outside this child changed (base line 816 -> line 781): Status=approved, Match=none, Orphaned=no, Offer=other, Decision=keep, Same=yes, Edited=yes
      was: record the withdrawal ([§10.3][s103]): pending, no approval; a chosen match cleared and released, restoring no orphan; a rebound match replaced by the matched_entry that human_cor
      now: record the withdrawal ([§10.3][s103]): pending, no approval; a chosen match cleared and released; a search match and its claim kept
… 73 more lines
[exit 1]
(P) $ grep -iE 'orphan|rebound|rebind|repair|paus' $F | grep -vE '^\| Status \| Match \| Orphaned \|' | grep -vE '^\|[^|]*\|[^|]*\|[^|]*\|[^|]*\|[^|]*\|[^|]*\|[^|]*\| unreachable' | wc -l
3
[exit 0]
(P2) $ awk -F'|' '/^\|/ && $9 ~ /^ *unreachable/ && tolower($9) ~ /orphan|rebound|rebind|repair|paus/' $F | wc -l
0
[exit 0]
(A) $ python3 -I -B results/issue_198/check-0005-anchors.py $F $O5
14 fragments, 0 unresolved
[exit 0]
```
