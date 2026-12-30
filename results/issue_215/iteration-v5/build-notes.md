# Build notes: issue 215, review-file-drop-orphan-and-rebind (attempt 5)

One file changes: `docs/design/specs/review-file/v1.md` (447 lines added, 753 removed). "BASE" is `origin/main` at
`3e75efa`. `v1.md` is the same there as at the brief's `12f1bee`, so the brief's `v1.md` line numbers hold. 0005 changed
between the two commits, so its line numbers moved. 0005 citations below are on `3e75efa`:

- `0005:1429`: a queued row saved unchanged never blocks the rest of the file
- `0005:1478-1486`: a hard hold is never released by an edit or a lost identity
- `0005:1516-1535`: *A matched entry that changes* (the brief says 1496-1515)
- `0005:1537-1568`: *Choosing between candidates* (the brief says 1517-1549)
- `0005:1799-1806`: §10.3 step 2, `apply` returns an `applied` row whose entry is missing to `pending`
- `0005:2349-2351`: an `unverified` row keeps its claim until `resolve` or a rejection
- `0005:2693-2694`: `match_source` is `search | chosen` (the brief says 2673-2674)

**No test file ships.** The brief names none. The patch changes only a specification, so no test of the target can go
red or green on it, and C4-verify will say UNVERIFIABLE. The binding red→green is the harness checkers; their output is
at the end.

## Why attempt 4 failed, and what is different now

**The failing gate was the machine, not the patch.** `iteration-v4/gate-logs/C4-ci.log` has 148 lines with `No space left
on device`: `pip` could not write its files under `/tmp` (first at lines 36, 53 and 70), and the docs tests could not create their
folders there (line 111 on). `types`, `test`, `licences` and `docs` failed that way; `fmt`, `lint` and `typos` passed. `/tmp` now
has 635 GB and 120 million inodes free. I applied attempt 4's patch unchanged and ran the same gate: it passed. So there
was nothing in the text to fix for it.

**Nobody has reviewed attempt 4's text.** The same full disk stopped the reviewer (no verdict) and both advisory leaves
(never started). So I did not take that text as approved. I reviewed all of it against 0005, and changed three places:

| Patched `v1.md` | Change | Why |
|---|---|---|
| R4's introduction, `:688-693` | adds "and §10.4 leaves an `unverified` row to `autobook resolve`" | It said that `apply` and `propose` deal with a changed matched entry, and cited C180, whose row is `unverified`. Read literally, that let `apply` release such a row's hard hold (the C5 point of round 1). `0005:2349-2351` gives it to `resolve` |
| C223, `:1738` | "no trade screen queues the row any more" moves from the outcome to the input | As an outcome it decided that `review-file` runs the trade screens again when it writes a review. 0005 names only the proposal, `apply`, the read-back and recovery (`0005:3502`, `:3603`). As a premise, the case tests only R1's rule for the pre-marked line |
| C224, `:1739` | the same: the two-currency candidate as the row's only ground for `m` is now a premise | same reason |

The rest is attempt 4's text. It answers rounds 1 to 3 (see *How the earlier findings are answered*).

## For the human to decide at sign-off

1. **Accept the checkers' output (C4).** The reviewer has said in each of its three rounds that it does not have the named checkers.
   They are in the harness (`results/issue_199`, `issue_203`, `issue_198`), not in its bundle, and no change to the patch
   can fix that. The output is at the end, and *How to validate by hand* repeats it.
2. **Which `search` matches are written `?`** (the reviewer's C3 in round 3). `v1.md:1018` covers every row whose `search`
   match the review does not show as its proposal: the entry was edited or deleted, an identical copy shares its line,
   or §7 only offers it. An `a` there would be a create, which G3 or the table refuses, so the unchanged file would record
   nothing. The cost: on an `approved` row the unchanged file withdraws the approval. The match and its claim stay. On
   BASE an edited entry already gave `?`, through the removed offer; for the other two BASE only pointed to 0005 §12. A
   narrower rule is possible: limit it to a match whose entry was edited or deleted, and drop C127's steps for F4 saved as
   written. An unchanged file is then refused where an identical copy was added.
3. **What a review shows for a `chosen` match whose entry was edited** (`v1.md:973`). 0005 does not say what `review-file`
   writes between the user's edit and the next `apply`. My reading: no mark, and the unchanged file withdraws the match,
   so the row is `pending`, which is where `0005:1516-1535` puts it anyway.
4. **`apply --from` with a stale match.** R4 gives `apply --from` the same two stages as `decide`, so G2 refuses the whole
   file (exit 5). `0005:1520-1522` says `apply` drops that one row and carries on. BASE had the same refusal, so I left it;
   C221 speaks of `decide` only.
5. **C220's exit 0** (the reviewer's T5). It is the live half of BASE C184: `x` on one `unverified` row whose matched entry
   can no longer be located. G1 reads the accounts that entry posted to as the reach of the hold. The recovery
   specification owns that reach. The rule is BASE's; the case says it is revised if that specification decides otherwise.
6. **New cases.** The brief asks for a new case only where a live table row loses its last one. None did (checked by script).
   C220 to C225 and the extra steps in older cases answer the findings of rounds 1 to 3.
7. **The `applied` rows' Outcome text** (BASE 864, 865) says more than the minimum: it names who returns the row to
   `pending`. The outcome kinds are unchanged.
8. **Already on BASE, left alone:**
   - For a `search` match on a line §7 offers, R1 (`v1.md:363`) calls `a` "§7's create over the candidates shown", while G3
     refuses that `a` on a `pending` or `approved` row. Settling it would change a live rule.
   - `0005:1546` shows `(choose a match)` in the account column of a row the user matches by hand. The spec's examples show
     `(none)` or the proposed account, on BASE too, and so does the code (`src/autobook/pipeline/review_file.py:85`). The
     brief asks for a removal, not a new placeholder.
9. **Prior art by path (C1).** I did not search closed or rejected PRs; the brief's list stands.
10. **Before publish (from the brief).** File the follow-up for the second comment's item, or use `Refs #215`. File the code
    follow-up: `src/autobook/pipeline/` still implements the removed states, and `decide.py:514` and
    `tests/test_decide.py:1281` cite the withdrawn C207.

## How the earlier findings are answered

| Round | Finding | Where (patched `v1.md`) |
|---|---|---|
| 1 | An edited match read as releasing an `unverified` row's hard hold | the `unreachable` reason (:811), and now R4's introduction (:688) |
| 1 | Pre-marking did not cover an `approved` `chosen` row whose entry was edited or deleted | *Not shown* (:973), C222 |
| 1 | G2 accepted a held match whose entry no longer exists | "at least one entry and at most the held `count`" (:892), C200 |
| 1 | The stale-match refusal had no case | C221 |
| 1 | Open questions rendered with other numbers than their references | one-line "Withdrawn" items; checked with a CommonMark renderer: all 40 numbered items render as written |
| 2 | An unchanged review could refuse the file for a `search` match whose entry was edited | the `search` rule (:1018), C225 |
| 2 | `m` on the pre-marked line under `no_chosen_match` and `fx_confirmation` had no case | C223, C224 |
| 2 | C180 withdrawn although its results hold | C180 is back |
| 3 | "Saved unchanged, such a row" had two opposite outcomes | *Pre-marking* is three cases, exactly one of which holds (:958, :968, :973), each with its own outcome |
| 3 | An `applied` row whose entry was edited had no case | C14, C152 |
| 3 | Question 12 gave a false reason; the identical-copy half of the `search` rule had no case | question 12 (:1781), question 31 (:1914), C127 |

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
| 48 | *Scope*: the pre-marking row points to R4 |
| 93-94, 101-137 | *Orphaned row* and the offer `orphan` removed; offer items renumbered 1-5, with their "item N" references (also BASE 573) |
| 164-168, 172, 195-197 | R1: the `orphan` row and paragraph removed |
| 229-232 | The content-hash sentence now speaks of any candidate line (`0005:1540-1543`) |
| 314-326, 349-350 | `m`: no orphaned row; an accepted `m` is always `chosen`; the C207 citation is now C206, C223 and C224 |
| 421-422 | R2: the orphaned-row sentence removed; nothing else in that section |
| 505, 549-551, 579, 597-642 | R3: `orphan`, `orphaned_claim` and `rebound` removed, including from both JSON examples |
| 659, 678-687 | *A destination typed over*: rebind and orphan exclusions removed |
| 710-711, 722, 739, 744-748, 766 | R4 intro, check order and stage 1: pause, K1, L2 and L3 removed, the paragraph on edited entries added. K2 keeps its name, because live Outcomes cite it |
| 771-779 | Legend: the three "kept only so the checked table keeps its format" items |
| 806-811 | Pause paragraph removed |
| 814-889 | Decide table: 76 rows become 32 (29 for the live cells, then 3 `unreachable` rows for all 2856 dead cells) |
| 890-892, 904-928 | *Live checks* is now *Live check*; L2 and L3 removed |
| 950, 973-990 | G1: citations; the unlocatable-entry text no longer speaks of orphans or rebinds |
| 1002-1057 | G2: the repair-withdrawal and rebind-restore rules removed |
| 1064-1066 | G3: C225 cited; nothing else |
| 1073-1127 | Pre-marking and held matches are `chosen` only, in three exclusive cases; the `search` rule added |
| 1129-1139 | *The pause in a review* removed |
| 1153-1155, 1216 | R5: the orphaned row and `rebound` removed |
| 1270-1271 | R6: a rejected row only |
| 1324-1330 | *Conformance* ranges plus the withdrawn-ID sentences |
| 1334-1368 | E1: row `4b7a10` removed. The second block's two orphaned rows are now two EUR lines of the multi-currency source, so C2 still has a ledger to run on, with the same expected result |
| 1650-1679, 1691-1701 | E6: F2, F3, F8 and F9 removed. F1, F7 and F10 keep their names |

## Withdrawn cases (49), ID and BASE line

C12 1741, C15 1744, C29 1758, C30 1759, C31 1760, C61 1790, C118 1847, C121 1850, C123 1852, C130 1859, C131 1860,
C133 1862, C135 1864, C137 1866, C138 1867, C139 1868, C140 1869, C145 1874, C146 1875, C147 1876, C148 1877, C153 1882,
C154 1883, C155 1884, C156 1885, C157 1886, C158 1887, C159 1888, C160 1889, C161 1890, C162 1891, C163 1892, C164 1893,
C165 1894, C166 1895, C167 1896, C169 1898, C178 1907, C181 1910, C182 1911, C183 1912, C184 1913, C185 1914, C186 1915,
C201 1917, C202 1918, C203 1919, C207 1923, C208 1924.

Each needs a removed state, in its setup (the row `4b7a10`, or one of the removed reviews F2, F3, F8, F9 and C181's G) or in
its result (an orphaned claim, a rebind, a repair or the pause). I went through every step of all 49. The steps that still
give the same result have a live case:

- C15 and the `u` of C118: C102. The `a` and the unchanged file of C118, and the `m` of C131: C225
- C30 and C207: C223 and C224. C31: C224
- the repeated files of C121 and C133: C221. C130: C126 and C221
- the `a` of C146: C90. The confirm in C147: C143
- C155: C14 and C152. C183 and the `a` of C186: C180. C184: C220. C185: C177

The other steps either cannot be set up any more or have a different result now; *Behaviour that changes for the same
input* lists the kinds.

## Reworded cases (17), ID and BASE line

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
| C127 | 1856 | mentioned no removed state; same result for `a`; F4's row line and F4 saved as written added |
| C134 | 1863 | "orphaned in the last" replaced by what is true now: P's identity no longer resolves |
| C136 | 1865 | the identical-copy step runs on a `chosen` match on Q instead of a rebind on R; the rebind steps dropped; E2's part unchanged |
| C152 | 1881 | same results for F1; the steps with a review written after the edits added |
| C179 | 1908 | same exit 5, now given as G2: T's identity no longer resolves |
| C180 | 1909 | same results, now given as G2 and the table; `m` on Y added |
| C200 | 1916 | same exit codes, now G2; dropped the last step (a rebind); added the deletion of Q and its copy |

C2 (1731) has unchanged text but runs on the rewritten E1 second block.

**New cases:** C220 (:1735) G1 with an entry that can no longer be located; C221 (:1736) a confirm or match of an entry edited
or deleted since the review; C222 (:1737) a review written after a `chosen` match's entry was edited or deleted; C223 (:1738)
and C224 (:1739) the pre-marked line under `no_chosen_match` and `fx_confirmation`; C225 (:1740) a review written after a
`search` match's entry was edited or deleted.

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

- **Submitting attempt 4 unchanged, since its text did not cause the failure:** it had no review, and mine found the three
  places above.
- **Keeping dead rows next to their old live neighbours:** 47 rows would stay where 3 cover the same cells.
- **Renaming the axis values or dropping the `Orphaned` column:** the checker pins the header and the axes.
- **Holding a `search` match beside an identical copy, as a `chosen` one is held, so that the approval survives:** it needs a
  second held form in R3 and new decoding and G2 rules for a live state. The brief freezes those.
- **Letting G3 accept the `a` instead of writing `?`:** it would change what a live cell does, and could create over a match
  the user never saw as proposed.
- **A new state, offer or comment line for a changed matched entry:** returning the row to `pending` is `apply`'s and
  `propose`'s job (brief, *Invariant*).
- **A new ID for C152:** attempt 3 had withdrawn the ID only in its own unmerged patch, never on `main`, so nothing is reused.

## Refuting the checks

- **(a) Genuine red?** Yes for the removal. On BASE, which is the fix reverted, (K) fails the three removal pins (658, 808 and
  1090 wrong cells), (P) prints 319 and (P2) prints 5; after the patch they print 0 failing, 3 and 0. **No for this round's
  three wording fixes:** attempt 4's tree passes every checker too. Nothing mechanical can go red for those; they need reading.
- **(b) Production path?** Yes, for what they cover: the checkers read the delivered `v1.md` itself, not a copy or a model of it.
- **(c) Fixture includes the fault?** Yes. All 3360 cells are evaluated, the 2856 removed-state cells included.

## Other checks

- **(R), which live cells changed** (BASE row line to cells): 816: 24, 852: 12, 855: 1, 864: 24, 865: 18, 869: 24. That is 103,
  the counts the brief predicts. No live cell changed its outcome kind, and no live row lost a case that still exists.
- **(P), surviving lines:** `v1.md:750`, `:751` and `:752`, the first lines of the legend items **Match**, **Orphaned** and **Offer**.
- **Case steps against the table:** I looked up 73 steps of the changed and new cases in the patched table, with G1, G2 and G3
  applied by hand; none disagrees with its case. The states were read off the case texts, so this checks that text and table agree,
  not that either is right.
- **Case IDs:** 49 withdrawn, exactly those *Conformance* lists; no duplicate and no citation of a missing case.
- **Quotations:** all quotations marked as 0005's are in 0005 as it stands on `main`.
- **Frozen text:** #211's three sentences are unchanged. R2 differs only by the removed sentence, and G3 only by one added
  citation (C225). E2, E3, E4 and E5 and R6's rules for multi-currency rows are unchanged.
- **Review rubric (`AGENTS.md`):** the diff touches one class, *failure granularity*: a stale match in `apply --from` refuses the
  whole file, as on BASE (decision 4). Examples and cases use synthetic names only.
- **Commit hooks:** `gitleaks stdin`, with the hook's own options, finds nothing; `git diff --check` and `typos` are clean.
  `patch.diff` applies to `origin/main` and reproduces the checked file byte for byte. I did not run the hooks through a real commit.
- **Gate:** `engine/nox.sh gate` exits 0 on the final text (sha256 `c5df321a5d9f…`, the same before and after the run): all 8
  sessions, 3192 tests passed, 15 deselected. It was allowed to reach pypi.org and files.pythonhosted.org.

## Worth adding to the harness

A full `/tmp` makes every gate fail and looks like a bad patch; it cost round 4. A check before the wave would show it:

```toml
[[doctor.checks]]
group = "autobook gate toolchain"
id    = "tmp-space"
cmd   = 'test "$(df --output=iavail /tmp | tail -1)" -ge 50000 && test "$(df --output=avail -k /tmp | tail -1)" -ge 2097152'
hint  = "free space or inodes on /tmp: the gate's pip and test runs write there, and when it is full every gate fails"
level = "WARN"
```

I ran the command here (exit 0). The two limits are my estimate, not measured.

## How to validate by hand

From the harness root, with `F` the patched `v1.md`, `B` the BASE copy (`git -C ../autobook show origin/main:docs/design/specs/review-file/v1.md`)
and `O5` the target's `0005-beancount-ledger.md`, run the six commands below. Expected on the patched file: exit 0; `9 pins, 0 failing`;
exactly `103 problems`; `3`; `0`; `14 fragments, 0 unresolved`. (R) exits 1 whenever it reports problems, so exit 1 is right there.

Then read, since no checker judges prose: R4's introduction (:688), the decide table (:779-812), *Pre-marking on a re-review* to
*A `search` match not shown as the proposal* (:952-1037), the cases C14, C122, C127, C152, C180 and C220 to C225, and question 12 (:1781).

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
(P2) $ awk -F'|' '/^\|/ && $9 ~ /^ *unreachable/ && tolower($9) ~ /orphan|rebound|rebind|repair|paus/' $F | wc -l
5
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
  cell outside this child changed (base line 816 -> line 782): Status=approved, Match=none, Orphaned=no, Offer=other, Decision=keep, Same=yes, Edited=yes
      was: record the withdrawal ([§10.3][s103]): pending, no approval; a chosen match cleared and released, restoring no orphan; a rebound match replaced by the matched_entry that human_cor
      now: record the withdrawal ([§10.3][s103]): pending, no approval; a chosen match cleared and released; a search match and its claim kept
  [72 lines of the same list cut here]
  … and 78 more
[exit 1]
(P) $ grep -iE 'orphan|rebound|rebind|repair|paus' $F | grep -vE '^\| Status \| Match \| Orphaned \|' | grep -vE '^\|[^|]*\|[^|]*\|[^|]*\|[^|]*\|[^|]*\|[^|]*\|[^|]*\| unreachable' | wc -l
3
(P2) $ awk -F'|' '/^\|/ && $9 ~ /^ *unreachable/ && tolower($9) ~ /orphan|rebound|rebind|repair|paus/' $F | wc -l
0
(A) $ python3 -I -B results/issue_198/check-0005-anchors.py $F $O5
14 fragments, 0 unresolved
[exit 0]
```
