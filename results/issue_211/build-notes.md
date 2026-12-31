# Build notes: issue 211, `unverified` rows in the review file, never pre-marked

For the human at sign-off. BASE is `3e067b0` (`origin/main`). `v1.md` is
`docs/design/specs/review-file/v1.md`, the only file changed (+267 −55, documentation only).
`0005` is `docs/design/proposals/draft/0005-beancount-ledger.md`. "BASE `:n`" is a line of `v1.md`
before the patch, "now `:n`" a line after it.

**State.** The specification now says that `review-file` never writes an `m` on an `unverified` row. All of
the brief's checks and the full gate pass on the text in `patch.diff` (blob `670bf18`). No test is shipped,
as the brief says, so C4-verify will report UNVERIFIABLE. No external dependency was missing.

**What you need to decide** is in the next section: four points the brief already marks as new, and
two where the brief's own sentences pull in different directions.

## Decisions to confirm

**Marked as new in the brief:**

1. **`u` is also refused where a hand-written `chosen` match was edited**, not only where a create lost
   its `autobook-id` (L4, now `:864-867`; C196). The price: as long as the row is undecided and the entry
   cannot be found, the user can mark no further entry of the row as unrelated, not even one that is plainly
   something else (question 52).
2. **The exception for lines the judgement already covers** (now `:865-867`, `:874-878`; C195). It lets a
   file with a `u` that `review-file` wrote be saved unchanged.
3. **`-` on the row's own entry where `held_match` is `null`**, although a judgement covers that entry
   (R5, now `:1258-1259`; C212).
4. **Wording in *Conventions*, R1 and R3** (BASE `:147`, `:337-338`, `:345`, `:350`, `:564`). They called the
   line that `held_match` names "pre-marked", which is false for an `unverified` row. What is legal does not
   change.

**Where the brief's sentences pull apart:**

5. **Clearing a `u` ends the judgement, even in a file with no other decision on the row.** Resolution 2 says
   both that such a file "records nothing" and that other lines of a row with a `null` `held_match` follow
   "R5 as it stands", under which a cleared `u` does end the judgement. I followed the second (now
   `:1265-1269`; C195, review U7). Otherwise the user's change would be dropped without a word.
6. **One corner of the invariant stays open, because resolution 2 has it so** (question 53, C212). While an
   identical copy shares its line, the user can mark a `search` match `u`. If the user removes the copy and
   then picks that same entry with `m`, the old judgement on it stays, and a later file with `s` or `x` on the
   row carries it along. Resolution 2 says that a `-` on that line "ends no coverage", and that such a file
   records the judgement "as on any other row". Closing it would take one more sentence in R5 and a change
   to C212.

Two smaller choices:

- U3 and U4 stay two reviews, although the brief says one could do. Their rows are on one account with the
  same date and amount. In one batch each entry would be a candidate of the other row, and G1's open
  question about lost entries would reach into C195 and C196.
- C46 is unchanged. Without a pre-mark it has nothing to add.

## How the last round's findings are answered

- **The pre-mark's gaps** (a correction hold or a changed trade recognition ignored, exclusions not listed, an
  old pre-marked file replacing a newer approval, an account without a settlement screen counted as "no
  evidence"): gone, because no file carries an `m` by default. (N) prints 0 where the rejected version
  prints 1.
- **L4 missed an entry whose `autobook-id` was removed:** fixed. L4 no longer mentions `applied_entry`. Where
  the entry can no longer be located, `u` is refused on every line the judgement does not already cover
  (C195, C196).
- **"The brief's scripts could not be confirmed":** expect this one again. The reviewer does not see these
  notes, and no gate runs those scripts. Their output is at the end of this file.

## What the patch does

Under an `unverified` row, the row line is always `?` and no candidate line carries an `m`. What is recorded
for a `chosen` match depends on how many lines show the matched entry (new rule in R4, now `:1066-1097`):

| How the lines show the entry | Marks | `held_match` | How the user approves the match again |
|---|---|---|---|
| **Named**: one line, for that entry alone | `-` on every line | that line, `chosen` | types `m` on it |
| **Shared**: one line, with an identical entry | `-` on that line | `null` | removes the copy, takes a new review |
| **Not shown as the match**: none, or several | `-` on any line that shows it | `null` | several: removes the copy or its `autobook-id`, takes a new review. None: not possible while no line shows the entry |

In all three, a file saved unchanged, or without the row, changes nothing about the row: it keeps its match,
claim and approval.

- **G2** accepts such a typed `m` on a row that is `approved` or `unverified`.
- **L4** is a new check under the writer lock: `u` on the entry the user chose with `m`, or on the one the row
  wrote, refuses the file. It leaves `search` matches alone.
- **R5** says when a `-` under such a row ends no judgement, and what the user cannot do there.
- **E4** gains the row `5e6f70` and the reviews U2, U3 and U4. There are 16 new cases.

No outcome in the decide table changed.

## Each change, with its BASE line

| BASE | Now | Where | Change |
|---|---|---|---|
| `:147` | `:147-148` | *Conventions*, *Offer*, item 5 | wording: "only on the line `held_match` names with `chosen` (R1, R3)" |
| `:337-340` | `:338-341` | R1, `m` | wording: "pre-marks unless the row is `unverified`"; the rest is re-wrapped |
| `:345-346` | `:346-347` | R1, `m` under `no_chosen_match` | wording: "the one `held_match` names with `chosen`" |
| `:350-352` | `:351-353` | R1, `m` under `fx_confirmation` | wording: the same, with `fx_offered` `false` named first |
| `:437` | `:438-440` | R2, *Indistinguishable candidates* | sentence added: `u` aborts too where one of the entries is the `unverified` row's own; the way out |
| `:564` | `:567` | R3, `held_match` | "or on an `unverified` row names without marking it"; `null` for a shared `chosen` match of such a row; the new rule's title |
| `:729` | `:732` | R4, *Order of the checks* | "the live checks L1 and L4" |
| `:839-841` | `:842-845` | R4, *Live check* | plural; "or the row's live state"; L2 and L3 named as withdrawn and not reused |
| after `:851` | `:856-881` | R4 | **L4**, new; L1's text is unchanged |
| `:935-941` | `:965-972` | R4, G2, the re-assertion sentences | "`approved` or `unverified`"; a held match's row is never `unverified`; "whether `review-file` wrote the `m` or the user typed it" |
| `:1031-1034` | `:1062-1064` | R4, end of *Pre-marking on a re-review* | the deferral to this issue is replaced by "no `unverified` row (below)" |
| before `:1036` | `:1066-1097` | R4 | new rule ***An `unverified` row, never pre-marked*** |
| `:1064` | `:1127-1128` | R4, *A match held, not marked* | sentence added: the match of an `unverified` row is never held |
| `:1101` | `:1165-1166` | R5, *Syntax* | sentence added: `u` aborts on some lines of an `unverified` row (R4, L4) |
| `:1148` | `:1213-1214` | R5, *Keeping and replacing it* | sentence added: `-` on some covered lines too |
| `:1151` | `:1217-1218` | same | when a `u` that `review-file` wrote can make the unedited file abort |
| `:1156` | `:1223` | same | "L4 aside" |
| `:1162-1163` | `:1229-1230` | same | "a row whose match `review-file` pre-marks, holds or only names" |
| `:1165-1166` | `:1232-1233` | same | "carries the `m`, pre-marked or typed" |
| `:1168` | `:1235` | same | "a review that does none of the three" |
| `:1177` | `:1244-1245` | same | pointer: some files under an `unverified` row change no judgement |
| after `:1182` | `:1251-1277` | R5 | new paragraph ***Under an `unverified` row***, with the accepted limit |
| `:1770` | `:1865-1866` | *Conformance* | "C170 to C199, C210 to C212"; names L4, R4 and R5 |
| after `:1987` | `:2084-2090` | E4 | the row `5e6f70` |
| `:2002-2004` | `:2105-2108` | E4, note on U1 | names M and N, and what `held_match` records; the deferral is gone |
| after `:2011` | `:2116-2118` | E4, U1 | three `5e6f70` lines |
| after `:2018` | `:2126-2165` | E4 | U2, U3 and U4 |
| `:2020-2021` | `:2167-2169` | E4 | which state a case starts from |
| `:2192` | `:2340` | C13 | only the parenthesis with the deferral is gone |
| `:2220`, `:2320` | `:2368`, `:2468` | C45, C177 | the halves #210 left, for `5e6f70` |
| after `:2322` | `:2471-2483` | *Cases* | C187 to C199 |
| after `:2327` | `:2489-2491` | *Cases* | C210 to C212 |
| after `:2589` | `:2754-2765` | *Open questions* | question 33 |
| after `:2729` | `:2906-2942` | *Open questions* | questions 51 to 55 |
| `:2803` | – | links | `[i211]` removed |

In the decide table only the *Cases* column gained IDs:

| BASE | Row (all with Status `unverified`) | Added |
|---|---|---|
| `:820` | `keep`, `omitted` | C187, C188, C190, C191, C192, C194, C195, C199, C211, C212 |
| `:822` | `skip` | C191 |
| `:824` | `reject` | C191, C193 |
| `:826` | `search`, `match`, Same `yes` | C212 |
| `:827` | `chosen`, `match`, Same `yes` | C189, C190, C191, C197, C198, C199, C210, C211 |
| `:828` | `match`, Same `no` | C210 |
| `:829` | `create`, `confirm`, Same `no` | C198 |

## Cases, by the brief's list (D)

| (D) item | Case | What it shows |
|---|---|---|
| 1 | C187 | what is written and recorded before and after a reapproval: never an `m`; an unchanged save keeps both approvals |
| 2 | C188 | proposed again: the old review exits 3, the new one saved unchanged records nothing |
| 3 | C189 | `m` typed after that, by `decide` and by `apply --from` |
| 4 | C190 | a `chosen` match on a shared line; then the copy is removed |
| 5 | C191 | a judgement on another entry, through an unchanged save, `m`, `s` and `x`; how it ends |
| 6 | C192 | a `search` match on a shared line, with `u` |
| 7 | C193 | `u` on the row's own `chosen` match, with `?`, `s` and `x`; and `x` alone |
| 8 | C194 | `u` on the entry a create wrote, edited but with its `autobook-id` |
| 9 | C195 | the same without the `autobook-id`; a covered line, before and after another file ends the judgement |
| 10 | C196 | a hand-written `chosen` match edited since |
| 11 | C197 | `m` typed on `5e6f70`'s named line |
| 12 | C198 | `a` on `5e6f70` refused, `m` accepted |
| 13 | C199 | the matched entry edited: a hand-written one, and one Autobook created |
| more | C210 | the typed `m` under the offer `fx_confirmation` |
| more | C211 | several lines show the match, because its `autobook-id` was copied |
| more | C212 | `-` on the row's own entry although a judgement covers it |

## Where each rule comes from in 0005

| Rule | Source |
|---|---|
| The approval is typed, never a default | `:3465-3470` ("a fresh, **staging-only** reapproval"); `:3598-3599` ("While there are any, the row is never pre-marked"); `:2340-2342` (what invalidates an approval) |
| An unmarked row loses nothing | `:1763-1765` ("keeps its match, its claim and its state") |
| Shared or several lines: no guess | `:1458` ("Never guess"); `:1516-1518` |
| Nothing reaches the write batch | `:1742-1753` |
| L4 | `:1482-1486` (a hold is never released by an edit or a lost identity). Applying it to `u` is v1's choice by analogy, and question 52 says so |
| Why `u` on the own entry does harm | `:2014-2020`: an entry judged unrelated no longer defers the closing-balance check for its line |
| Why not `applied_entry` | `:2700-2701`: it is set only after the read-back passes |
| Questions 51, 52 and 55 | `:3690-3697` and `:3716-3718`; `:2367-2373`; `:3856` |

## Evidence

| Check | BASE | Rejected version (iteration 6) | This patch |
|---|---|---|---|
| (P) deferrals to this issue | 4 | 0 | 0 |
| (D) new cases | 0 | 14 | 16 |
| (N) `m` lines in E4 / `5e6f70` lines with `?` | 0 / 0 | **1** / 2 | 0 / 2 |
| (F) frozen text | unchanged | **R12 changed** | unchanged |
| (T), (K), (R) twice, (8) | pass | pass | pass |
| `nox -s gate` | – | – | 8 sessions pass, 3196 tests |

- **(a) Does it go red without the fix? Yes**, for (P), (D) and the second half of (N): on BASE, which is the
  file with the patch reverted, they print 4, 0 and 0. The others pass on both sides and only show that
  nothing broke.
- **(b) Does it run the production path? Only as far as there is one.** The patch has no code. The checks read
  the shipped file itself. **None of them can tell whether a rule says the right thing.** That is for the
  review and for you.
- **(c) Is the fault in the fixtures? Yes.** The cases contain the proposal repeated with a changed memo (C188),
  the identical copy (C190, C192, C212), the edited entry (C194, C196, C199), the removed `autobook-id` (C195),
  the copied one (C211) and the wrong `u` (C193 to C196).

**An extra check of the cases.** I modelled the rules in a throwaway script (839 lines, not shipped) and replayed
19 cases against it: 122 assertions, none wrong. Then I broke 25 rules one at a time, and each time at least one
case failed (output at the end). It is my own reading of the text, so it shows that the cases tell the rules
apart, not that the rules are right. It was worth it once: an earlier C212 did not test its own rule, and I
rewrote it.

**To check by hand**, follow E4 in this order:

1. U1 with `m` typed on M's and X's lines records both reapprovals (C45, C197).
2. U2 then still shows no `m`, and saved unchanged it keeps both (C187).
3. The line comes again with a changed memo: U2 is refused with exit 3, and the next review shows no `m` (C188).
4. U3 with `u` on F: refused, whatever the row line says (C193).
5. U4 after D has lost its `autobook-id`: `u` is refused on both lines (C195).

## What I ruled out, and its cost

| Alternative | Size | Why not |
|---|---|---|
| Keep the pre-mark and add the missing conditions | the last version needed 36 lines of conditions, an R12 entry and wording, one case and parts of others, and still missed two of the three events that invalidate an approval | rejected at the last sign-off |
| Hold a shared `chosen` match, as on `approved` rows | smaller: one word at BASE `:1037`, and the 4 lines of *Shared* go | a held match is read as `match` when the file is saved unchanged or without the row (BASE `:754-764`), so it would approve by default |
| Show `u` on covered lines beside the named line | about 15 lines less (R5's first item, the limit, question 54) | the `m` the user types would abort until the `u` is cleared; resolution 2 decides this |
| Allow `u` where the own entry cannot be located | about 20 lines less (part of L4, question 52, C195, C196) | a file could then record the row's own entry as unrelated; the last sign-off asks for the opposite |
| Refuse that `u` when the file is read, in R5's *Syntax* | about the same | reading the file uses only the file and its record (BASE `:738-739`); L4 needs the row's live state and the ledger |

## Not in this patch

- **The code does the opposite today, and a test pins it.** `src/autobook/pipeline/review_file.py:374` treats
  `approved` and `unverified` rows alike, so the renderer writes `m` on the named line of an `unverified` row, or
  holds the match. `tests/test_review_file.py:726` expects that `m`. `decide` has no L4
  (`src/autobook/pipeline/decide.py:271`). No user meets the difference yet: reviews written from staging show no
  candidate lines, and `decide` refuses every decision on one (`decide.py:638-646`). It needs an issue of its own.
- **The file does not show which line holds the match.** In U1, M and N look alike. A wrong `m` is refused, never
  recorded (C177), but the user has to remember the choice. A comment that names the line is the follow-up the
  brief mentions.
- **`approved` rows keep the candidate-set gap** that the last rounds found on `unverified` ones: their `m` is
  written again even where other candidates have come or gone, so an unchanged save approves the new set. The
  brief names this as a follow-up too.

## Commit readiness

- `patch.diff` holds `v1.md` only. Applied to BASE, it gives blob `670bf18`, the one the gate ran on.
- The repository has no Markdown formatter. Added prose is wrapped at 79 columns, like BASE.
- Nothing was committed, so the commit hook did not run. Its secret-scan command finds nothing in the file, with
  the installed gitleaks 8.21.2; the hook pins 8.30.1.
- All fixtures are synthetic. No tracker, branch or pull request was touched.
- My scratch files are in the worktree's git-ignored `.nox/pdca-211/` and are not in the patch.

## Check outputs

`B` is BASE's `v1.md`, `V` the file under test. The commands are the brief's, run from the harness root:

```
python3 -I results/issue_199/check-decision-table.py V
python3 -I results/issue_203/check-pinned-cells.py --pins-from results/issue_211/brief.md V
python3 -I results/issue_199/check-table-ownership.py --diff B V --own Status=unverified
python3 -I results/issue_199/check-table-ownership.py --diff B V --own Status=pending
python3 -I results/issue_198/check-0005-anchors.py V 0005
```

(P), (N), (D) and (F) are the shell commands in the brief's *Success criterion*, unchanged.

### BASE

```
V blob 7f8dca9b9ee436c092911511515a41f14247a193   B blob 7f8dca9b9ee436c092911511515a41f14247a193
(T) check-decision-table.py V
32 rows, 3360 cells: 0 uncovered, 0 with more than one outcome
exit 0
(K) check-pinned-cells.py --pins-from results/issue_211/brief.md V
ok   `pin: Status=unverified; Match=none,search,chosen; Orphaned=no; Offer=other; Edited=yes; Decision=reject => record`  (6 cells, 0 wrong)
ok   `pin: Status=unverified; Match=none,search,chosen; Orphaned=no; Offer=other; Edited=yes; Decision=create,confirm,match,skip,keep => exit 5`  (30 cells, 0 wrong)
ok   `pin: Status=unverified; Match=none,search,chosen; Orphaned=no; Offer=other; Edited=no; Decision=skip,keep,omitted => no-op`  (18 cells, 0 wrong)
ok   `pin: Status=unverified; Match=none,search,chosen; Orphaned=no; Offer=other; Edited=no; Decision=reject => record`  (6 cells, 0 wrong)
ok   `pin: Status=unverified; Match=search,chosen; Orphaned=no; Offer=other; Decision=confirm,match; Same=no; Edited=no => exit 5`  (4 cells, 0 wrong)
ok   `pin: Status=unverified; Match=search,chosen; Orphaned=no; Offer=other; Decision=confirm,match; Same=yes; Edited=no => record`  (4 cells, 0 wrong)
ok   `pin: Status=unverified; Match=none; Orphaned=no; Offer=other; Decision=match; Same=no; Edited=no => exit 5`  (1 cells, 0 wrong)
ok   `pin: Status=unverified; Match=none; Orphaned=no; Offer=other; Decision=create; Same=yes; Edited=no => record`  (1 cells, 0 wrong)
ok   `pin: Match=rebound,repaired => unreachable`  (1344 cells, 0 wrong)
ok   `pin: Orphaned=yes => unreachable`  (1680 cells, 0 wrong)
ok   `pin: Offer=orphan => unreachable`  (1680 cells, 0 wrong)
11 pins, 0 failing
exit 0
(R) check-table-ownership.py --diff B V --own Status=unverified
diff: 3360 cells, 560 owned (0 changed), 0 problems
exit 0
(R) check-table-ownership.py --diff B V --own Status=pending
diff: 3360 cells, 560 owned (0 changed), 0 problems
exit 0
(P) three commands
4
3
0
(N) two commands
0
0
(D)
0
(F) diff of the frozen parts (nothing between the arrows = no difference)
>>>
<<< exit 0
(8) check-0005-anchors.py V 0005
14 fragments, 0 unresolved
exit 0
```

### The patched file

```
V blob 670bf189f14b4d29342a2805be7925180b895fd9   B blob 7f8dca9b9ee436c092911511515a41f14247a193
(T) check-decision-table.py V
32 rows, 3360 cells: 0 uncovered, 0 with more than one outcome
exit 0
(K) check-pinned-cells.py --pins-from results/issue_211/brief.md V
ok   `pin: Status=unverified; Match=none,search,chosen; Orphaned=no; Offer=other; Edited=yes; Decision=reject => record`  (6 cells, 0 wrong)
ok   `pin: Status=unverified; Match=none,search,chosen; Orphaned=no; Offer=other; Edited=yes; Decision=create,confirm,match,skip,keep => exit 5`  (30 cells, 0 wrong)
ok   `pin: Status=unverified; Match=none,search,chosen; Orphaned=no; Offer=other; Edited=no; Decision=skip,keep,omitted => no-op`  (18 cells, 0 wrong)
ok   `pin: Status=unverified; Match=none,search,chosen; Orphaned=no; Offer=other; Edited=no; Decision=reject => record`  (6 cells, 0 wrong)
ok   `pin: Status=unverified; Match=search,chosen; Orphaned=no; Offer=other; Decision=confirm,match; Same=no; Edited=no => exit 5`  (4 cells, 0 wrong)
ok   `pin: Status=unverified; Match=search,chosen; Orphaned=no; Offer=other; Decision=confirm,match; Same=yes; Edited=no => record`  (4 cells, 0 wrong)
ok   `pin: Status=unverified; Match=none; Orphaned=no; Offer=other; Decision=match; Same=no; Edited=no => exit 5`  (1 cells, 0 wrong)
ok   `pin: Status=unverified; Match=none; Orphaned=no; Offer=other; Decision=create; Same=yes; Edited=no => record`  (1 cells, 0 wrong)
ok   `pin: Match=rebound,repaired => unreachable`  (1344 cells, 0 wrong)
ok   `pin: Orphaned=yes => unreachable`  (1680 cells, 0 wrong)
ok   `pin: Offer=orphan => unreachable`  (1680 cells, 0 wrong)
11 pins, 0 failing
exit 0
(R) check-table-ownership.py --diff B V --own Status=unverified
diff: 3360 cells, 560 owned (0 changed), 0 problems
exit 0
(R) check-table-ownership.py --diff B V --own Status=pending
diff: 3360 cells, 560 owned (0 changed), 0 problems
exit 0
(P) three commands
0
3
0
(N) two commands
0
2
(D)
16
(F) diff of the frozen parts (nothing between the arrows = no difference)
>>>
<<< exit 0
(8) check-0005-anchors.py V 0005
14 fragments, 0 unresolved
exit 0
```

### The rejected version of iteration 6, from (P) on

Its (T), (K) and (R) runs pass as well.

```
(P) three commands
0
3
0
(N) two commands
1
2
(D)
14
(F) diff of the frozen parts (nothing between the arrows = no difference)
>>>
417c417,419
< 7. last, directly above the row line, the **no-create** or the
---
> 7. the **pre-marked `unverified` match** (R4): that clearing its `m` records
>    nothing;
> 8. last, directly above the row line, the **no-create** or the
438a441
> | Pre-marked `unverified` match | `unverified: clearing this m records nothing; the row keeps its match and its approval until autobook resolve decides it` (not built yet) |
<<< exit 1
(8) check-0005-anchors.py V 0005
15 fragments, 0 unresolved
exit 0
```

### `engine/nox.sh gate` on the patched file

```
3196 passed, 15 deselected in 88.79s (0:01:28)
nox > Ran 8 sessions in 2 minutes:
nox > * gate: success
nox > * fmt: success
nox > * lint: success
nox > * types: success, took a second
nox > * test-3.14: success, took 2 minutes
nox > * licences-3.14: success, took 6 seconds
nox > * typos: success
nox > * docs: success, took a second
exit 0
```

### The model

Each line names a rule I broke and the cases that then fail. C44, C45 and C177 are cases BASE already has.

```
122 assertions over 19 cases, 0 wrong
broken: review-file pre-marks                            -> C177, C187, C188, C190, C191, C193, C196, C198, C199, C210, C211, C212, C44
broken: held_match names no chosen line                  -> C187, C188, C189, C190, C191, C197, C198, C199, C210, C211, C45
broken: a shared match is held                           -> C190, C212
broken: several lines: the first is named                -> C211
broken: m only where the offer grants it                 -> C187, C189, C190, C197, C198, C199, C210, C211, C45
broken: G2 accepts only approved                         -> C187, C189, C190, C191, C197, C198, C199, C210, C211, C45
broken: no L4                                            -> C193, C194, C195, C196, C212
broken: L4 only at ?                                     -> C193
broken: L4 forgets the create                            -> C194, C195
broken: L4 ignores a lost entry                          -> C195, C196
broken: L4 goes by the review, not by the ledger         -> C196
broken: L4 spares no covered line                        -> C195
broken: L4 reaches a search match                        -> C192, C212
broken: L4 reaches a rejected row                        -> C193
broken: a covered line carries u beside a named one      -> C191
broken: a covered own line carries u                     -> C212
broken: a - beside a named line ends coverage            -> C191
broken: a - on the own line ends coverage                -> C212
broken: an unchanged save moves the judgement            -> C191, C212
broken: a cleared u records nothing                      -> C195
broken: L4 compares the content, not the identity        -> C194
broken: G2 does not check the entry                      -> C199
broken: a named line reads back as match                 -> C187, C188, C190, C191, C199, C211, C212, C44
broken: the own line goes by the review, not by the lock -> C212
broken: an unchanged save ends the approval              -> C187, C212
```
