# Build notes: issue 203 (R4 decide table, decided rows)

One file changed: `docs/design/specs/review-file/v1.md` (+313 / −41). No
README row edit, because the status is still `draft`. No test in the target
(docs only), so C4-verify will report UNVERIFIABLE.

`v1.md` lines below are `main` lines ("main:N") unless marked "new:N" (the
patched file). `HEAD` of the worktree is `2fc4ad5`; its `v1.md` is identical to
`origin/main` (`d67b8f3`), so `patch.diff` applies to `main`.

## Read this first: judgement calls to confirm

No pin covers these. Each is a choice I made.

1. **Orphan gone, wider than the pin.** The pin names `approved`/`chosen`. I
   apply exit 5 to every `pending`, `approved`, `skipped` and `rejected` row
   with Match `none`/`search`/`chosen` (new:755). For `skipped`/`rejected` this
   narrows K2: a row that `x` rejected under the orphan review cannot be
   re-matched from that same file. 0005 §8.2 supports it (`0005:1458`, "`x` …
   the user books it by hand"). Open question 26.
2. **`skipped`/`rejected` + `rebound` + another candidate → exit 5**
   (new:754), from §8.2 "A different candidate under a rebound row aborts"
   (`0005:1479`) and the `main:341-342` bullet. A literal reading of K2 would
   record it.
3. **A later file replaces a skip or rejection** (`a`, `s`, `m`), for example
   `rejected` + create → recorded (new:744). v6 did the same. Open question 24.
4. **`pending`/`rebound` is `unreachable`** (new:775), as the parent brief's
   example says. It relies on every return to `pending` restoring or releasing
   the match. 0005 does not say what `match_source` an `apply`-queued row keeps
   (writer part, #129). If #129 lets a rebound row go back to `pending`
   unchanged, this row is wrong.
5. **Withdrawal restores `match_source` too.** 0005 says `human_correction`
   keeps the old `matched_entry` (`0005:1453`, `:1671`). Keeping the former
   `match_source` beside it is mine. Open question 25.
6. **Interim refuses §8.2's applied retry** (`0005:1477`), because the brief's
   interim rule is "any other Decision → exit 5". The *Interim cells* open
   question says so. It also refuses §10.3's staging-only `a`/`x`/`s` on
   `unverified`. Until #204/#205 land, the draft is stricter than 0005 there.
7. **R5 and evidence-only.** `main:668-669` says `?` on an `evidence_only`
   record leaves the row `rejected`. If an older, still-current review revived
   the row first, the table withdraws it instead. The Offer axis cannot tell
   `evidence_only` apart, and R5 may not be amended. Raised as Open question 27.
8. **G3 overrides R2** (`main:403-407`, "`a` creates over all") for a `search`
   row whose twin makes `held_match` `null`. File-level overrides are allowed,
   and G3 says it does this.
9. **Open questions 24–27** are more than the brief listed (interim cells and
   precedence order). 26 is the one the brief allows for an undecided
   orphan-gone sub-case. 24, 25 and 27 record choices a reviewer would
   otherwise find unrecorded. Drop them if unwanted.

The plan review's breadth item (5) still stands for your sign-off: one patch
reaches R1, R3, R4, *Conventions*, *Conformance* and *Open questions*.

I found no pin that is wrong against 0005.

## Amendments (A), by `main` line

| Amendment | main lines | What |
|---|---|---|
| A1 | 526 | `"held_match": null` in the JSON example |
| A1 | 537 | member-table row for `held_match` (inserted before `approved`) |
| A1 | 579-581 | written with the review; never changes |
| A2 | 338-342 | two row-state abort bullets → one pointer to stage 2 |
| A2 | 350-360 | automatic-match paragraph (`held_match`, every `search` match) |
| A4 | after 147 | one *Conventions* bullet (new:149) |
| A5 | 41-42 | *Scope* |
| A5 | 357-360 | inside the A2 paragraph |
| A5 | 639 | R4 body |
| A5 | 747 | R6 `unverified` → #205 |
| A5 | 809-811 | *Conformance* |
| A5 | 1196 | Open question 12 → #204 |
| A5 | 1300-1311 | "proposed automatic trade match" question removed |
| A5 | 1333 | `[i199]` removed; `[i204]`, `[i205]` added |
| A6 | 598 | exemption sentence, placed in R3's first paragraph (the rule it limits, `main:614-617`, is unchanged) |

Additions that are not amendments:

- cases C13/C14 (after `main:1064`) and C116–C149 (after `main:1149`);
- example E6 (before `main:1047`);
- Open questions 24–27 and two *Left open* bullets;
- the `[s105]` link (after `main:1319`).

Two small A4/A5 wording notes:

- A4 says stage 1 judges "a row's marks" by the file and its record only.
  Without "marks" it would seem to drop §12's live account-open check.
- Precedence step 0 keeps the version gate, as the parent brief settles. 0005
  only places it before any recording (`0005:1633`), and the open question on
  order says so.

## S1 traceability (new line numbers)

| Item | Table line or rule | Case(s) |
|---|---|---|
| stage 1 / `held_match` for every `search` match | R1 paragraph new:358; member row new:539 | C116, C117 |
| K1 | R4 stage 1 text new:673-676 | C118 |
| K2 | G2, new:786-796 (last sentence) | C119, C120, C143 |
| (c) `match` | new:759 (`chosen`), new:761 (`rebound`) | C121, C140 |
| (c) other decisions | new:759 (`chosen`), new:760 (`rebound`) | C121, C138 |
| (c) `reject` | new:767, new:768 | C122, C140 |
| (c) withdrawal | new:742 | C123, C140 |
| (d) / A4 | *Conventions* new:149; precedence new:650 | (rule) |
| (b) approved rows | new:753 | C136 |
| G2 | new:786 | C124, C125 |
| G3 (v5 decision 6) | new:797 | C127 (exit 5), C128 (skipped/rejected), C129 (typed over) |
| orphan gone | new:755 | C130, C131 |
| v5 decision 3 | new:750 | C132 |
| v5 decision 9 | new:759 | C133 |
| A6 wide | new:601-603; rows new:741-742, 759-761 | C133, C138, C140 |

The table is at new:735-781.

## Ruled out

- **Pasting the v6 table.** Re-derived instead. Where v6 differs:
  - its `rejected`/`skipped` + `match` rows recorded `chosen` under any offer,
    including orphan gone and `rebound` with a different candidate (items 1
    and 2);
  - `pending`/`approved` + orphan offer + not orphaned recorded `chosen` (the
    v6 sign-off's finding (a)).
- **Letting impossible states fall into ordinary rows** instead of
  `unreachable` rows. That saves 4 rows, but a `skipped` row with Orphaned
  `yes` would then "record" an outcome.
- **A case per unreachable row.** Not required by (T), and no fixture can
  reach them.

## Checks on the patched tree

```
$ check-decision-table.py v1.md                                   (T)
45 rows, 3360 cells: 0 uncovered, 0 with more than one outcome        exit 0
$ check-table-ownership.py --interim v1.md --own Status=unverified,applied --own Match=repaired   (I)
interim: 3360 cells, 1568 deferred to later children, 0 problems      exit 0
$ check-pinned-cells.py --pins-from results/issue_203/brief.md v1.md  (K)
ok  v5 d3  approved/search/no/other/match/yes/no => record   (1 cells, 0 wrong)
ok  v5 d9  approved/search/yes/other/confirm,match => exit 5 (2 cells, 0 wrong)
ok  (c) match => exit 5                                      (4 cells, 0 wrong)
ok  (c) create,confirm,skip => exit 5                        (12 cells, 0 wrong)
ok  (c) reject => record                                     (4 cells, 0 wrong)
ok  (c) keep,omitted => no-op                                (8 cells, 0 wrong)
ok  orphan gone => exit 5                                    (2 cells, 0 wrong)
7 pins, 0 failing                                                     exit 0
$ grep -c "#199\|i199" v1.md  → 0      "#204\|i204" → 3      "#205\|i205" → 5      (P)
  issue links in the file: 32 33 129 194 196 197 204 205
$ check-0005-anchors.py v1.md 0005                                    (8)
12 fragments, 0 unresolved                                            exit 0
$ ./engine/nox.sh gate  (PDCA_WORKTREE)                               (6)
gate, fmt, lint, types, test-3.14, licences-3.14, typos, docs: success
2141 passed, 1 skipped, 15 deselected; docs_links 177 links, 0 broken
$ git diff --check: clean.  gitleaks over v1.md: no leaks found.
```

(K) output is abbreviated to one line per pin; the script prints the full pin
text.

## Refuting my own evidence

- **(a) Genuine red? Yes.** On `main`'s `v1.md`
  (`git show HEAD:… > copy`): (T) exit 1 "found 0", (I) exit 1 "found 0",
  (K) exit 1 "found 0", `grep -c` = 8. The copy is `repro-main-v1.md` in this
  bundle. Mutations on the patched file, piped through stdin:
  - orphan-gone row changed to `record` → (K) fails that pin (2 cells);
  - "interim" dropped from one `applied` row → (I) reports 320 problems.
- **(b) Production path? Yes, as far as a spec has one.** All checks read the
  patched `v1.md`. No stand-in or copy of the table is checked.
- **(c) Fixture includes the fault? Partly.** The pins include the cell that
  sank v6 (orphan gone). **But the checkers prove shape, ownership and seven
  pinned cell kinds only.** K1, K2, G2, G3, the case texts, E6 and every
  unpinned cell are my reading of 0005, with no mechanical proof.

I also cross-checked by hand, then by a throwaway in-memory script, that each
case named in a table row reaches that row's cell (none missing). It caught two
fixture errors I fixed:

- C120 first had the claiming row in the same review. The second file would
  have withdrawn it and released the claim.
- E6's queued rows first showed `(none)`, so `a` on them would abort at parse.

## 0005 citations (`docs/design/proposals/draft/0005-beancount-ledger.md`)

- orphan and pause `:1420-1427`;
- rebind, chosen match, "under a row that is not orphaned aborts" `:1441-1479`
  (`:1458`, `:1479`);
- `x` / `?` on an orphan `:1480-1484`;
- `decide`/implicit withdrawal `:1629-1679` (version gate `:1633`, `decide`'s
  lock and journal `:1679`);
- unique identity `:1736-1741`;
- §12 handed-back-file checks `:2671-2700` (under-lock re-check `:2693`);
- staging `:2495-2524`;
- chosen-match conditions `:3255-3275`;
- *One decision per row* `:3354-3362`.
