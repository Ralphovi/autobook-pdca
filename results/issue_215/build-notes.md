# Build notes: issue 215, review-file-drop-orphan-and-rebind (attempt 6)

The three edits from your round-5 sign-off are in. Every outcome in the decide table is the same as in attempt 5. The six
checks print the numbers you named, and the gate passes.

One file changes: `docs/design/specs/review-file/v1.md` (515 lines added, 767 removed against BASE; 175 and 121 against
attempt 5). BASE is `origin/main` at `3e75efa`, where `v1.md` is the same as at the brief's `12f1bee`. Line numbers are in the
patched file unless marked BASE. `0005:` lines are on `3e75efa`.

**No test file ships.** The brief names none, and the patch changes only a specification, so C4-verify will say UNVERIFIABLE.

## The three edits

**1. A changed copy that keeps its `autobook-id`**

- R4 (`:962-1006`) now counts how many of the row's lines show the recorded identity, so exactly one case holds:

  | Lines that show it | What `review-file` does | Saved unchanged |
  |---|---|---|
  | one, standing for that entry alone | writes `m` (as before) | kept and approved again only where G2 accepts it, else exit 5 |
  | one, shared with an identical entry | holds the match (as before) | the same |
  | none, or more than one | writes no `m`, `held_match` `null` | the match is withdrawn |

  "More than one" is the new part. It is what the code does (`src/autobook/pipeline/review_file.py:383`).
- C226 (`:1769`), from C136's E2 variant, covers both ways a copy can be changed: another narration (two lines are shown), and a
  date outside the match window (one line is shown, and G2 refuses the unchanged file).
- Five other places had to say the same or they would contradict R4: R1 (`:356`), R3's `held_match` cell (`:542`), G2's list of
  refusals (`:908`), *A match held, not marked* (`:1014`) and question 12 (`:1836`).

**2. C220 no longer requires the rejection**

- C220's first file has no required outcome (`:1763`). Whether `x` rejects `1c3e5a` alone or the file exits 5 is left to the
  recovery specification. *Conformance* says so too (`:1258`).
- G1 (`:868-890`) says that this specification does not fix the footprint of a lost entry. The words "and only those rows" are
  gone. Questions 35 and 36 (`:1989`, `:2003`) follow.

**3. `a` on a `search` match that §7 now only offers**

- A new item under *Left open* (`:2069`) says what happens today (G3 refuses the whole file), that 0005 allows this `a`
  (`0005:1309-1312`), and that the decision is open. R1 (`:365`) and G3 (`:954`) point to it.
- No outcome changed. I added no case, because a case would make today's refusal a test requirement.

## For you to decide

1. **One citation left the decide table.** The row for `x` on an `unverified` row (`:802`) no longer cites C220, because C220 no
   longer shows a rejection. The row's outcome is unchanged, and C13, C47, C173 and C176 still cover it. This is the table's only
   difference from attempt 5.
2. **C220's second file still requires exit 5.** There the batch holds another row of an account the lost entry posted to. I took
   your edit to mean the lone row only. Refusing records nothing, so the recovery specification can still loosen it. To leave this
   open as well, drop the "at least" sentence in G1 (`:880-882`) and C220's second half; then no rule says what that `x` does.
3. **A `search` match shown on two lines gets `null` too.** R3's cell covers both sources, and the code writes `null` for both (I ran it,
   see *Other checks*). The unchanged file then returns an `approved` row to `pending`; the match and its claim stay.
4. **The pre-mark looks only at the row's own lines.** Where the changed copy is on none of them, the unchanged file exits 5 and
   takes the user's other decisions with it. Question 12 records this as a choice of v1. Writing no `m` there would avoid it, but it
   changes what `review-file` writes, which you did not ask for. It would take one more condition in R4 and one new input for the
   renderer: its `Entry.count` (`review_file.py:113`) covers one line, while the reader already counts an `autobook-id` over the
   whole ledger (`src/autobook/book/reader.py:258`).
5. **Accept the checkers' output (C4).** The reviewer does not have the four scripts in its bundle and has raised that in earlier
   rounds. The output is at the end.

## Before you publish

- File the follow-up for edit 3 (G3 against §7's decline) and link it in the new item (`:2069`).
- File the follow-up for #215's second comment, or use `Refs #215`.
- File the code follow-up. `src/autobook/pipeline/` still implements the removed states, and `decide.py:514` and
  `tests/test_decide.py:1281` cite C207, which this patch withdraws.

## Refuting the checks

- **(a) Genuine red?** For the removal, yes. On BASE, (K) fails the three removal pins (658, 808 and 1090 wrong cells), (P) prints 319
  and (P2) prints 5. After the patch they print 0 failing, 3 and 0. **For this round's three edits, no:** attempt 5's text passes all
  six checks as well. No check can go red for them, so they need reading.
- **(b) Production path?** Yes, for what they cover. The checkers read the delivered `v1.md` itself. For edit 1 I also ran the shipped
  renderer (next section).
- **(c) Fixture includes the fault?** Yes. All 3360 cells are evaluated, the 2856 removed ones included. The renderer probe holds both
  the entry and its changed copy.

## Other checks

- **Edit 1 against the shipped code.** A scratch test, not shipped, passed C226's rows to `write_review_file` through the project's own
  runner (`engine/nox.sh test-3.14 -- <file>`); 4 passed:

  | Lines under the row | What the code wrote |
  |---|---|
  | the entry and its changed copy, `chosen` | `?`, `-`, `-`, `held_match` `null`, offer `no_create_multi` |
  | the same, `search` | the same |
  | the entry alone, `chosen` | `?`, `m`, `held_match` names the line |
  | the entry with an identical one, `chosen` | `?`, `-`, held form, `count` 1 |
  | the same, plus the changed copy | `?`, `-`, `-`, `held_match` `null` |

  G2's side of C226 cannot be run yet: the ledger checks are not built (`decide.py:25-28`).
- **Edit 3 against the shipped code.** By reading only: `decide.py:266-268` refuses that create, as the new item says. An existing test
  covers the review's side (`tests/test_review_file.py`, `test_a_search_match_on_a_line_section_7_offers_stays_for_m`).
- **Gate:** `engine/nox.sh gate` exits 0 on the final text (sha256 `7efb36ee8f5a…`): 8 sessions, 3192 tests passed, 15 deselected.
  It could reach pypi.org and files.pythonhosted.org.
- **(R), which live cells differ from BASE** (BASE row to cells): 816: 24, 852: 12, 855: 1, 864: 24, 865: 18, 869: 24. That is 103, as the
  brief predicts; none changed its outcome kind. Against attempt 5: 0 cells.
- **(P), surviving lines:** `:753`, `:754` and `:755`, the first lines of the legend items **Match**, **Orphaned** and **Offer**.
- **Case IDs:** *Conformance* lists exactly the 49 withdrawn ones. No duplicate, and no citation of a missing case.
- **C220, C226 and the new open item** agree with the decide table and G1 to G3, step by step (12 steps, looked up by script, the G rules
  applied by hand).
- **Rendering:** all 40 numbered items render with the number written. The one new quotation of 0005 is in 0005 word for word.
- **#211's three sentences** are unchanged, and so are E2 to E5. C226 is in this issue's own range.
- **Review rubric (`AGENTS.md`):** the diff touches one class, *failure granularity*: a copied identity refuses the whole file (decision 4).
  Names and amounts in the cases are synthetic.
- **Commit hooks:** `gitleaks stdin` with the hook's options, `typos` and `git diff --check` are clean. `patch.diff` applied to BASE gives
  the checked file byte for byte. I made no commit, so the hooks have not run in a real one.
- My scratch files are in the worktree under `build/pdca-215/`, which git ignores. None of them is in the patch.

## Ruled out

- **Holding the match where two lines show it:** G2 would refuse the held match anyway, since the identity resolves to more entries than
  its `count`.
- **"May reject or exit 5" for C220's first file:** that is still a rule about the footprint.
- **Dropping C220's first file:** its second file builds on it, and an implementer would no longer find the open point where the case is.
- **Letting G3 accept the `a`:** you froze the live outcomes.
- **A numbered question for edit 3:** the numbered list holds choices v1 made; this one is not made. Number 33 looks free but is reserved
  for #211.

## Withdrawn cases (49), ID and BASE line

C12 1741, C15 1744, C29 1758, C30 1759, C31 1760, C61 1790, C118 1847, C121 1850, C123 1852, C130 1859, C131 1860,
C133 1862, C135 1864, C137 1866, C138 1867, C139 1868, C140 1869, C145 1874, C146 1875, C147 1876, C148 1877, C153 1882,
C154 1883, C155 1884, C156 1885, C157 1886, C158 1887, C159 1888, C160 1889, C161 1890, C162 1891, C163 1892, C164 1893,
C165 1894, C166 1895, C167 1896, C169 1898, C178 1907, C181 1910, C182 1911, C183 1912, C184 1913, C185 1914, C186 1915,
C201 1917, C202 1918, C203 1919, C207 1923, C208 1924.

Each needs a removed state in its setup or in its result. The steps that still give the same result have a live case:

- C15 and the `u` of C118: C102. The `a` and the unchanged file of C118, and the `m` of C131: C225
- C30 and C207: C223 and C224. C31: C224
- the repeated files of C121 and C133: C221. C130: C126 and C221
- the `a` of C146: C90. The confirm in C147: C143
- C155: C14 and C152. C183 and the `a` of C186: C180. C185: C177
- C184: C220. Its lone rejection no longer has a required outcome (edit 2); C220's second file covers the refusal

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

C2 (BASE 1731) has unchanged text but runs on the rewritten second block of E1.

**New cases:** C220 (`:1763`) to C226 (`:1769`). C226 is new this round, and C220's first file changed.

## Open questions

No question is renumbered; every old number maps to itself. A removed question leaves a one-line "Withdrawn" item, because Markdown
numbers a list from its first item only.

- **Removed (BASE line):** 24 (2083), 25 (2090), 26 (2096), 28 (2125), 30 (2151). Under *Left open*: "An orphaned row accepts only `m` or
  `x`" (2309) and "The `match_source` a withdrawn rebind leaves" (2328).
- **Reworded (BASE line):** 1 (1931), 12 (1966), 14 (2007), 19 (2028), 23 (2060), 29 (2146), 31 (2191), 32 (2212), 35 (2240), 36 (2259) and
  *A conflict between sources* (2299). This round changed 12, 35 and 36.
- **New:** the item of edit 3 (`:2069`).

## What changed, by BASE line

| BASE `v1.md` | Change |
|---|---|
| 48 | *Scope*: the pre-marking row points to R4 |
| 93-94, 101-137 | *Orphaned row* and the offer `orphan` removed; offer items renumbered 1-5, with their "item N" references (also BASE 573) |
| 164-172, 195-197 | R1: the `orphan` row and paragraph removed |
| 229-232 | The content-hash sentence now speaks of any candidate line (`0005:1540-1543`) |
| 314-326, 349-350 | `m`: no orphaned row; an accepted `m` is always `chosen`; the C207 citation is now C206, C223 and C224 |
| 365-373 | R1, `held_match` of a `search` match: exactly one line (edit 1); the pointer to the open item (edit 3) |
| 421-422 | R2: the orphaned-row sentence removed; nothing else in that section |
| 505, 549-551, 579, 597-642 | R3: `orphan`, `orphaned_claim` and `rebound` removed, also from both JSON examples; `null` for two lines (edit 1) |
| 659, 678-687 | *A destination typed over*: rebind and orphan exclusions removed |
| 710-711, 722, 739, 744-748, 766 | R4 intro, check order and stage 1: pause, K1, L2 and L3 removed, the paragraph on edited entries added. K2 keeps its name, because live outcomes cite it |
| 771-779 | Legend: the three "kept only so the checked table keeps its format" items |
| 806-811 | Pause paragraph removed |
| 814-889 | Decide table: 76 rows become 32 (29 for the live cells, then 3 `unreachable` rows for all 2856 dead cells) |
| 890-892, 904-928 | *Live checks* is now *Live check*; L2 and L3 removed |
| 950, 967-968, 973-990 | G1: citations; the text on a lost entry no longer speaks of orphans or rebinds, and its reach is a lower bound only (edit 2) |
| 1002-1057 | G2: the repair-withdrawal and rebind-restore rules removed; the changed copy named among its refusals (edit 1) |
| 1064-1070 | G3: C225 cited, and the pointer to the open item (edit 3); the rule is the same |
| 1073-1127 | Pre-marking and held matches are `chosen` only, in three exclusive cases (edit 1); the `search` rule added |
| 1129-1139 | *The pause in a review* removed |
| 1153-1155, 1216 | R5: the orphaned row and `rebound` removed |
| 1270-1271 | R6: a rejected row only |
| 1324-1330 | *Conformance*: ranges, the withdrawn-ID sentences, and C220's first file (edit 2) |
| 1334-1368 | E1: row `4b7a10` removed. The second block's two orphaned rows are now two EUR lines of the multi-currency source, so C2 still has a ledger to run on, with the same expected result |
| 1650-1679, 1691-1701 | E6: F2, F3, F8 and F9 removed. F1, F7 and F10 keep their names |

## Behaviour that changes for the same input

As in attempt 5. No live cell changes its outcome, but a file about a row whose matched entry was edited used to meet a removed cell and
now meets a live one. An implementer will notice these:

| After the user edited the matched entry | BASE | Now |
|---|---|---|
| `approved`, `chosen`: an older file with `a`, `s`, or `m` on another candidate | exit 5 (C121) | recorded (C122) |
| `approved`, `chosen`: an older file with `?`, or without the row | row unchanged (C123) | withdrawn, `pending` (C122, C222) |
| `applied`: a review written after the edit, with `m` on the edited entry, or `x` | repaired, or `rejected` (C153, C154) | exit 5 until `apply` has returned the row to `pending` (C152) |
| `pending`, `search`: a review written after the edit, with `m` on the edited entry | matched again (C147) | exit 5 (C225); the next `propose` searches again |
| `unverified`, `chosen`: `m` on another candidate, in a review written after the edit | matched to it (C181) | exit 5 (C180) |
| A confirm saved again with its destination typed over | exit 5 (C133) | queued with the edit, as when the entry is unchanged (C144) |
| `u` on the settlement evidence of a row whose match was edited | exit 5 (C145, C148) | accepted, R5 as for any row |

`iteration-v5/build-notes.md` says how the findings of rounds 1 to 3 are answered. That text is unchanged except where the three edits
touch it.

## How to validate by hand

From the harness root, with `F` the patched `v1.md`, `B` the BASE copy (`git -C ../autobook show origin/main:docs/design/specs/review-file/v1.md`)
and `O5` the target's `0005-beancount-ledger.md`, run the six commands below. (R) exits 1 whenever it reports problems, so exit 1 with
exactly 103 is right.

Then read, since no checker judges prose: G1 from `:849` to `:890`, R4's pre-marking `:962-1042`, C220 and C226 (`:1763`, `:1769`), questions 12, 35
and 36, and the new item (`:2069`).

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
  cell outside this child changed (base line 816 -> line 785): Status=approved, Match=none, Orphaned=no, Offer=other, Decision=keep, Same=yes, Edited=yes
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
