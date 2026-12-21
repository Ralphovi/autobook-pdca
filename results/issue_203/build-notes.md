# Build notes: issue_203, review-file R4 decide table (Do, iteration 7)

Target: Ralphovi/autobook @ `main`. Worktree `autobook.pdca-wt`, HEAD `d67b8f3`, which is
`origin/main`. One file changed: `docs/design/specs/review-file/v1.md`, +435 / −36, going
from 1333 to 1732 lines.

`patch.diff` is `git diff origin/main` of that file (sha256 `94f975e4…48779e`). I checked
it two ways:
- it reverse-applies cleanly to the worktree (`git apply --check -R`);
- applied to `results/issue_203/repro-main-v1.md` with `patch -o -`, it reproduces the
  patched file byte for byte (`cmp`).

Line references:
- **`main:N`** is a line of `v1.md` on `origin/main`. That file is byte-identical to
  `results/issue_203/repro-main-v1.md` (`cmp`, re-checked this iteration).
- **`v1.md:N`** is a line of the patched file.
- **`0005:N`** is a line of `docs/design/proposals/draft/0005-beancount-ledger.md` in the
  worktree, which is unchanged from `main`. I re-read every 0005 line cited here.

## 1. Scope: a narrow rebuild of iteration 6

The iteration-6 carry-forward says: "Keep the patch as it is (T, I, K, anchors all green,
#199=0, #204=17, #205=8 …) and fix only these: 1. … 2. … 3. … 4. …".

- **Start.** I applied `iteration-v6/patch.diff` to the clean worktree. The resulting
  `git diff origin/main` has the same sha256 as that file (`aa20093c…d632f2`), so I
  started from v6 exactly.
- **Changes.** Only the four items, plus one Cases cell that item 1 makes necessary
  (section 2.1). Against v6 the diff touches only:
  - *Order of the checks* (`v1.md:664-671`, one sentence, rewrapped);
  - the *Stage 2* opening (`v1.md:692-697`);
  - the Edited column (`v1.md:717-721`);
  - table row `v1.md:747` (C129 added to its Cases);
  - v6 row `:755`, now split into rows `v1.md:761` and `:762`;
  - G3 (`v1.md:833-845`);
  - cases C129 (`v1.md:1439`) and C140 (`v1.md:1450`);
  - Open questions 26 (`v1.md:1602-1620`) and 28 (`v1.md:1629-1649`);
  - hunk-header offsets.
- **Settled items.** I reopened none of Plan decisions 1–7, and nothing else that is
  settled. The 11 pins hold (section 3). The table has 51 rows, one more than v6.

## 2. The four carry-forward items

### 2.1 Item 1: C129 / G3, a type-over to another open expense account

**The ask.** "a destination typed over to another open expense account must NOT be refused.
Make G3 exempt any `a` whose destination the file types over (whether or not a search
changes), or redefine Edited so such an edit is `yes`. Then make G3's text, the Edited
definition, R3's citation and C129's second variant agree: accepted, not exit 5."

**I took the first option: G3 exempts every `a` whose destination the file types over.**
The changes:
- **G3 (`v1.md:833-845`).** It now fires only where the file "types over neither the row's
  account nor a destination posting of its split". It does not reach "an `a` whose
  destination the file types over, whether or not the edit changes the row's searches: the
  table decides that `a` as R3 does, with Edited `yes` where the edit changes them and `no`
  where it changes none, as between two accounts that are not the user's own (C129)". It
  states no outcome, so (O) holds: the table decides.
- **Edited (`v1.md:717-721`).** The definition is unchanged. It adds: an edit that changes no
  search, such as one between two accounts that are not the user's own, "is `no`: `decide`
  records that `a` "as usual" (R3), and G3 does not refuse it (C129)".
- **R3's citation.** R3 itself is unchanged (`main:619-620`, `v1.md:631-632`: "An edit
  between two accounts that are not the user's own changes no search, and `a` is recorded
  as usual"), and so is Open question 21 (`main:1238-1244`). G3, Edited and C129 now cite
  R3 for exactly that: "recorded as usual" is the table's Edited `no` create row,
  `v1.md:747`.
- **C129 (`v1.md:1439`), second variant.** It is now "accepted, with Edited `no`: `decide`
  records the `a` as usual (R3), so `b8d1c4` is an approved create to `Ausgaben:Haushalt`,
  with the approval, its `search` match cleared and released. G3 refuses neither: the file
  types over the row's account, which C127's `a` does not". The first variant is unchanged
  apart from dropping "which G3 does not reach".
- **Row `v1.md:747`'s Cases** gets C129. The second variant now lands on that row
  (`pending`, `search`, Orphaned `no`, `other`, `create`, Edited `no`). The Cases column is
  "the cases that show it" (`v1.md:728`). This is the one edit outside the four items'
  named spots; it follows from item 1.

**Ruled out: redefining Edited so that a type-over that changes no search is `yes`.** The
cost is correctness, not size:
- Under that definition, C129's second variant lands on the Edited `yes` row
  (`v1.md:749`): "record R3's *A destination typed over*: `pending`, no approval, the edit
  kept for the next review".
- That contradicts R3's "`a` is recorded as usual" (`main:619-620`) and Open question 21
  (`main:1243-1244`). (O) requires "The table agrees with every unamended #198 rule". (C)
  keeps R3 unchanged except by A6, and A6 exempts only row classes.
- Keeping R3 would mean splitting rows `:749-750` by "does the edit change a search". The
  checker fixes the axes and their values (`check-decision-table.py`'s `HEADER` and
  `DOMAINS`), so the split cannot be an axis. It would be a carve-out in two Outcome texts,
  which re-encodes the current definition of Edited under another name.
- Size, for comparison: against v6 the chosen option replaces 13 lines with 16 (Edited
  1 → 3, G3 10 → 11, C129 1 → 1, row `:747` 1 → 1; counted with `difflib` on the two
  files). The alternative is about the same (the Edited bullet, two Outcome texts, C129),
  but it breaks (O) and (C).

**Consequence, for the human.** C129's second variant now books a create over P and its
identical copy, the `search` match cleared. At `apply`, `0005:1750-1755` checks "a create the
user approved over the candidates its review showed" against "exactly the claim-blind set
its review showed". F4 showed P and the copy on one line, so `apply` can book the create next
to them. The type-over is the user's explicit signal. G3 still refuses the same `a` with
nothing typed over (C127). That is what the ask says; I note it because G3's guard now
depends on whether the user edited the account column.

### 2.2 Item 2: the rebind row, `Match = rebound` exits 5

**The ask.** "Restrict that cell so Match=rebound exits 5 (follows 0005 §8.2:1479 literally).
Keep search/chosen as they are. Update C140's last variant and Open question 26 to match."

**The changes.**
- **v6 row `:755` is split:**
  - `v1.md:761`: `pending`, `approved` | `search`, `chosen` | `yes` | `orphan` | `match` |
    `no` | any → "record the rebind …", as before but without v6's sentence about a
    rebound row. Cases C135, C147.
  - `v1.md:762`: `pending`, `approved` | `rebound` | `yes` | `orphan` | `match` | `no` | any
    → "exit 5: a different candidate under a rebound row ([§8.2]), also where its claim is
    orphaned again, since the offer `orphan` does not record which orphaned claim the review
    showed (*Open questions*)". Case C140.
- **C140 (`v1.md:1450`), last variant.** F3 with `m` on Q' after the user edited R now
  expects "exit 5: a different candidate under a rebound row, although F3 shows `c9e2d5`
  orphaned: the claim F3 showed orphaned was the one on Q, not the one on R". This is the
  very state the ask names: a review that showed orphan Q, a row whose current orphan is R'.
- **Open question 26 (`v1.md:1602-1620`), rewritten:**
  - the literal reading, "for every rebound row, whether or not its claim is orphaned
    (C137, C140)";
  - the two ways a rebound row is orphaned again: an edit of the rebound entry, or a
    withdrawal that restored the orphaned claim while staging still records `rebound`.
    The second ties to the left-open item on the `match_source` a withdrawn rebind leaves,
    which is unchanged;
  - the reason, as given at sign-off: the review record holds only the offer `orphan`;
  - the consequence: "of the decisions, only `x` resolves such a row ([§8.2]), even under a
    later review that shows the edited rebound entry, and after the `x` no `m` on another
    candidate is accepted (C137)";
  - the other reading, kept as the alternative a 0005 amendment could choose. It "would
    need the review record to keep which claim the review showed orphaned". That would be
    a change to R3's record, beyond A1, so it is named, not made.

What 0005 says (`0005:1472-1479`): "And under a row already rebound (`match_source =
rebound`) where the marked candidate's hash prefix is the recorded entry: that is the same
rebind seen again. … A different candidate under a rebound row aborts the parse." The new
row follows the last sentence with no condition, as asked. The `search`/`chosen` cells are
unchanged (the item-2 cell check in section 3 shows all 8 still `record`).

**Flag (not changed, because the ask says "Keep search/chosen as they are").** The same gap
can reach a **`chosen`** row whose claim moved after the orphan review. In E6:
1. F1 `m` on Q (row `:753`).
2. The user edits Q; F3 is written (offer `orphan`, lines Q' and R).
3. F3 `x` (row `:769`).
4. F1 `m` on R, a chosen match again, the claim retaken through G2 (row `:753`, K2).
5. The user edits R.
6. F3 `m` on Q' now lands on row `:761` (`approved`, `chosen`, Orphaned `yes`, `orphan`,
   `match`, Same `no`), and records a rebind to Q'. F3 showed the orphan on Q, not on R.

G2 still checks Q' (unique, predicate, F3's fingerprint, unclaimed), so nothing is booked
twice by this path. But the user resolves R's orphan without a review that showed R'. A
`search` row cannot get there: its claim is always on the entry `held_match` names, and a
confirm re-takes only that one.

Closing it is **not** a matter of moving `chosen` into row `:762`. That would also refuse
the ordinary rebind of a `chosen` row whose own match was edited, C135 (F3 `m` on R, row
`:761`), which §8.2 allows (`0005:1442-1448`). The cell cannot tell the two apart. Closing
it needs what Open question 26 names for `rebound`:
- the review record keeping which claim it showed orphaned, beyond A1; or
- a 0005 rule that a moved claim makes older reviews of the row stale.

The ask kept `chosen`, so I changed nothing; this is the human's call.

### 2.3 Item 3: Open question 28's consequence sentence

**The ask.** "Per 0005 §10.3 (:1648-1663), `apply` books only rows the applied file marks,
so a lingering approval alone is not booked. State the real consequence (the row stays
`approved` and is reported; a later `m` books it either way), and keep the candidate 0005
amendment."

**The new sentences (`v1.md:1638-1645`):** "The consequence: the row stays `approved`, with
the approval the user meant to withdraw, and `decide` reports it. That approval alone books
nothing: `apply` books only the rows the file it applies marks ([§10.3]: "a stored approval
is never a substitute for the file being applied"). Once the orphan has cleared, for example
because the user reverts the edit, `apply --from` a later file that marks `m` on the row's
entry again books the match, as it would book a `chosen` match had `decide` returned the row
to `pending`." The candidate amendment follows unchanged.

Sources:
- the batch: `0005:1648` ("exactly the rows marked `a` in this file") and `:1658-1663`
  (rebinds and chosen matches "marked `m` in it");
- the quote: `0005:1674-1676`.

Why "either way" is stated for a `chosen` match only:
- **`chosen`.** Under R4 the row is `approved`. An `m` on its entry lands on row `:753`
  (Offer `other`) or `:754` (Offer `orphan`), and is booked from that file. Withdrawn by
  §10.3 (`pending`, `none`) or under the amendment (`pending`, `chosen`), the `m` lands on
  row `:753` and is booked too.
- **`rebound`.** Under R4 the `m` on its entry is the same rebind seen again (row `:756`),
  and is booked. That is covered by "a later file … books the match".
- **A withdrawn `rebound` row.** What a later `m` does depends on the left-open
  `match_source`. With `rebound` kept, item 2's row `:762`, or row `:757`, refuses it.
  "Either way" would be wrong there, so the sentence does not claim it.

The v6 sentence's "only `autobook undo` reverses that" goes. The overstatement was that
`apply` could book the withdrawn match on its own.

### 2.4 Item 4: stage 2 judges every row the review lists, omitted rows included

**The changes.**
- ***Stage 2* opening (`v1.md:692-697`):** "Stage 2 judges every row the review lists, which
  is every row whose revision the review recorded ([§10.3]), and not only the rows the file
  still shows: a row the file omits is judged with its decoded decision `omitted`, like any
  other row (C123, C134)."
  - "Every row whose revision the review recorded" ties the set to `0005:1638-1641`
    (`review-file` "records that review in staging (`reviews`) with the version tuple and
    each row's revision").
  - That is a set an implementer can iterate. It does not depend on the lines the file
    returns, nor on which rows have a `baselines` object (R3 keys `baselines` only on some
    rows, `main:484-488`).
- ***Order of the checks* (`v1.md:664-666`):** "Then stage 2 judges every row the review
  lists, the rows the file omits included". This is the same statement at the place
  precedence is given.

Stage 1 already says "It gives each row the review lists exactly one decoded decision"
(`v1.md:674-675`), with `omitted` in its table (`:680`), so it is unchanged.

## 3. Test file and evidence

The brief says: "**Test file:** none in the target. This is a docs-only patch, and C4-verify
is UNVERIFIABLE." So no test is shipped. The binding checks are the brief's harness scripts,
run from the harness root. I never edited a checker, a pin, 0005 or 0004. This iteration's
runs are appended to `results/issue_203/harness-checks.log` by the commands themselves
(`tee -a`), not copied by hand.

### Red on `main` (`results/issue_203/repro-main-v1.md`, `cmp`-identical to `origin/main:v1.md`)

```
(T)  FAIL: expected exactly one table with header Status | Match | Orphaned | Offer | Decision | Same | Edited | Outcome | Cases, found 0     exit 1
(I)  FAIL: results/issue_203/repro-main-v1.md: expected exactly one decide table, found 0     exit 1
(K)  FAIL: expected exactly one decide table, found 0     exit 1
(P)  #199|i199: 8
```

### (K) red on the rejected v3 table (`iteration-v3/patch.diff` applied to `repro-main-v1.md`, piped)

```
FAIL `pin: Status=approved; Match=chosen; Orphaned=no; Offer=orphan; Decision=match; Edited=no => record`  (2 cells, 2 wrong)
FAIL `pin: Status=applied; Match=none; Orphaned=no; Offer=other; Decision=create; Same=yes; Edited=no => no-op`  (1 cells, 1 wrong)
FAIL `pin: Status=applied; Match=search; Orphaned=no; Offer=other; Decision=confirm; Same=yes; Edited=no => no-op`  (1 cells, 1 wrong)
FAIL `pin: Status=applied; Match=search,chosen,rebound; Orphaned=no; Offer=other; Decision=match; Same=yes; Edited=no => no-op`  (3 cells, 3 wrong)
11 pins, 4 failing     exit 1
```

### Green on the final patched tree (`T=../autobook.pdca-wt/docs/design/specs/review-file/v1.md`)

```
== (T)  python3 -I results/issue_199/check-decision-table.py $T
51 rows, 3360 cells: 0 uncovered, 0 with more than one outcome
exit=0
== (I)  python3 -I results/issue_199/check-table-ownership.py --interim $T --own Status=unverified,applied --own Match=repaired
interim: 3360 cells, 1568 deferred to later children, 0 problems
exit=0
== (K)  python3 -I results/issue_203/check-pinned-cells.py --pins-from results/issue_203/brief.md $T
ok   `pin: Status=approved; Match=search; Orphaned=no; Offer=other; Decision=match; Same=yes; Edited=no => record`  (1 cells, 0 wrong)
ok   `pin: Status=approved; Match=search; Orphaned=yes; Offer=other; Decision=confirm,match; Same=yes; Edited=no => exit 5`  (2 cells, 0 wrong)
ok   `pin: Status=approved; Match=chosen,rebound; Orphaned=yes; Offer=other; Decision=match; Edited=no => exit 5`  (4 cells, 0 wrong)
ok   `pin: Status=approved; Match=chosen,rebound; Orphaned=yes; Offer=other; Decision=create,confirm,skip; Edited=no => exit 5`  (12 cells, 0 wrong)
ok   `pin: Status=approved; Match=chosen,rebound; Orphaned=yes; Offer=other; Decision=reject; Edited=no => record`  (4 cells, 0 wrong)
ok   `pin: Status=approved; Match=chosen,rebound; Orphaned=yes; Offer=other; Decision=keep,omitted; Edited=no => no-op`  (8 cells, 0 wrong)
ok   `pin: Status=approved; Match=chosen; Orphaned=no; Offer=orphan; Decision=match; Edited=no => record`  (2 cells, 0 wrong)
ok   `pin: Status=approved; Match=none,search,chosen,rebound; Orphaned=no; Offer=other; Decision=keep,omitted; Edited=no => record`  (16 cells, 0 wrong)
ok   `pin: Status=applied; Match=none; Orphaned=no; Offer=other; Decision=create; Same=yes; Edited=no => no-op`  (1 cells, 0 wrong)
ok   `pin: Status=applied; Match=search; Orphaned=no; Offer=other; Decision=confirm; Same=yes; Edited=no => no-op`  (1 cells, 0 wrong)
ok   `pin: Status=applied; Match=search,chosen,rebound; Orphaned=no; Offer=other; Decision=match; Same=yes; Edited=no => no-op`  (3 cells, 0 wrong)
11 pins, 0 failing
exit=0
== (P)  #199|i199: 0  #204|i204: 17  #205|i205: 8
== (8)  python3 -I results/issue_198/check-0005-anchors.py $T ../autobook.pdca-wt/docs/design/proposals/draft/0005-beancount-ledger.md
13 fragments, 0 unresolved
exit=0
```

How the 1568 deferred cells add up:
- 2 statuses × 5 Match values × 112 = 1120;
- 4 statuses × `repaired` × 112 = 448.

### The four items, v6 → v7

These are judgement items, and no harness checker covers them. Two build-time checks, each
red on v6 (its patch applied to `repro-main-v1.md`, piped) and green on v7. Neither writes a
file. Both are in `harness-checks.log`.

**Item 2 as cells.** `check-pinned-cells.py` itself, with three pins of mine fed on stdin.
They are not the brief's pins, and no file holds them:

```
v6: FAIL `pin: Status=pending,approved; Match=rebound; Orphaned=yes; Offer=orphan; Decision=match; Same=no => exit 5`  (4 cells, 4 wrong)  -> line 755: "record the rebind …"
    ok   `pin: Status=pending,approved; Match=search,chosen; Orphaned=yes; Offer=orphan; Decision=match; Same=no => record`  (8 cells, 0 wrong)
    ok   `pin: Status=pending,approved; Match=search; Orphaned=no; Offer=other; Decision=create; Same=no; Edited=no => record`  (2 cells, 0 wrong)
    3 pins, 1 failing   exit 1
v7: all three ok   3 pins, 0 failing   exit 0
```

The second and third pins are controls. `search`/`chosen` stay `record` ("Keep search/chosen
as they are"). The C129 cell stays the `record` create row: G3 is a file-level rule, not a
cell.

**Items 1–4 as text.** An inline stdlib check (heredoc on stdin):

```
v6=False  v7=True   1 G3: exempts any typed-over destination
v6=False  v7=True   1 G3: no longer judges an Edited-no type-over 'like any other'
v6=False  v7=True   1 Edited: a no-search edit is recorded as usual (R3), G3 does not refuse it
v6=False  v7=True   1 C129: second variant accepted (approved create), no exit 5
v6=False  v7=True   2 C140: last variant exit 5 (a different candidate under a rebound row)
v6=False  v7=True   2 OQ26: literal reading for every rebound row
v6=False  v7=True   3 OQ28: no 'apply can book'/'only undo' consequence
v6=False  v7=True   3 OQ28: approval alone books nothing; later m books it; amendment kept
v6=False  v7=True   4 Stage 2: judges every row the review lists, omitted included
v6=False  v7=True   4 Order of the checks: omitted rows included
all red on v6 and green on v7
```

The text check proves only that the text is present. Whether it is right against 0005 is the
human's call; section 2 gives the reasoning.

### Project runner and commit hooks (on the final tree)

Both runs used `PDCA_WORKTREE=…/autobook.pdca-wt ./engine/nox.sh <session>` from the
harness root, with output piped to `grep`/`tail` (nothing written to a file):
- **`nox -s docs`:** `lint_docs: OK (7 ADR(s) checked)`, 6 tests OK,
  `docs_links: 178 relative links in 44 Markdown files, 0 broken`,
  `adr_index: 7 ADRs, 0 problems`.
- **`nox -s gate`**, re-run after the last wording change: "Ran 8 sessions in 49 seconds",
  every one a success: gate, fmt, lint, types, test-3.14 (2141 passed, 1 skipped,
  15 deselected), licences-3.14, typos, docs. Exit 0.

The target's `.pre-commit-config.yaml` hooks:
- **gitleaks.** `gitleaks stdin --no-banner --redact --ignore-gitleaks-allow`, on the file
  and on the diff: "no leaks found", exit 0 both times.
- **`forbid-machine-local-files`.** The one touched path does not match its pattern.
- `typos` on the file directly: exit 0.

Formatting:
- `git diff --check origin/main` is clean.
- No added prose line is over 80 columns. The only longer added lines are table rows, link
  definitions and E6's fenced example lines, as on `main` and in v6.

No commit was made.

## 4. Refuting my own evidence

- **(a) Genuine red? Yes.**
  - With the fix reverted (`main`'s `v1.md`), (T), (I) and (K) exit 1 ("found 0"), and (P)
    prints 8.
  - (K) also exits 1 on the rejected v3 table: 4 pins fail (the decision-7 pin and the
    three retry pins).
  - For this iteration's items, reverting to v6 turns the item-2 cell pin red (4 cells,
    `record`) and all 10 text assertions false.
- **(b) Production path? Yes, as far as a docs patch has one.**
  - The production artifact is the spec file itself. Every check parses the real patched
    `docs/design/specs/review-file/v1.md` in the worktree, not a copy or an excerpt.
  - The `main`, v3 and v6 runs parse the bundle's copy or patches applied to it. `cmp`
    shows the copy is exact, and the v6 patch applies to it with no fuzz or offset.
  - The item-2 cell check runs the brief's own checker (`check-pinned-cells.py`), not a
    re-implementation of it.
  - Limit (the brief's *Left to judgement*): the checks prove the format, the partition,
    the interim ownership, the 11 pins and this iteration's cells and text. They do not
    prove that each unpinned cell is *right* against 0005. Section 8 lists the judgement
    calls.
- **(c) Fixture includes the fault? Yes.** Each item's case drives the failing element
  itself:
  - **Item 1:** C129's second variant is the open-expense-account type-over that v6
    refused. It sits beside the Edited `yes` variant and C127's untyped `a`, which G3
    still refuses.
  - **Item 2:** C140's last variant is the exact state the ask names: F3 showed orphan Q,
    and the row's current orphan is R'. C137 keeps the not-orphaned abort.
  - **Item 3:** Open question 28 cites C123 and C140, the cases of the pinned no-op cell
    (`v1.md:746`).
  - **Item 4:** C123 and C134 each have an "again without the row" variant: the omitted row
    whose withdrawal an implementer who iterates only the file's lines would miss.

No NEEDS-HUMAN for an external dependency: nothing outside the brief's toolchain (python3,
nox, gitleaks, typos) was needed.

## 5. Amendments, each with its `v1.md` line on `main` (unchanged since iteration 5)

The hunks of `git diff -U0 origin/main` are at these `main` lines (the same as v5 and v6):
`41,2` `147,0` `338,5` `356,5` `490,0` `534,0` `579,3` `616,0` `639` `670` `747` `809,3`
`1046,0` `1064,0` `1149,0` `1196,2` `1279,0` `1300,12` `1318,0` `1319,0` `1333`.

| Amendment | `main` | Patched |
|---|---|---|
| A1, `held_match` in R3's record | after `:490` (JSON `"offer"`), after `:534` (member-table `offer` row), `:579-581` ("None of …") | `v1.md:498`, `:543`, `:588-590` |
| A2, R1's row-state bullets and automatic-match paragraph | `:338-342`, `:356-360` | `v1.md:343-344`, `:358-367`; a pre-marked `m`'s legality is untouched (#204's) |
| A4, the *Conventions* sentence | inserted after `:147` | `v1.md:150-152` |
| A6, R3's typed-over rule exempted | inserted after `:616` | `v1.md:626-628` |
| A8, R5's *Evidence-only rows* | `:670` | `v1.md:876-878` |

**A5: every line that names #199.**

| `main` | Patched | What happened |
|---|---|---|
| `:41-42` | `v1.md:41-44` | R6's `unverified` part goes to #205; the interim rows go to #204 and #205 |
| `:360` | inside A2 | replaced by A2 |
| `:639` | R4, `v1.md:651-845` | written |
| `:747` | `v1.md:955-956` | R6's `unverified` part goes to #205 |
| `:809-811` | `v1.md:1018-1021` | the note now names R4's cases; E4 and R6-`unverified` go to #205 |
| `:1196-1197` | `v1.md:1506` | Open question 12 goes to #204 |
| `:1300-1311` | removed | the closed question goes; the new left-open items are at `v1.md:1670-1707` |
| `:1333` | `v1.md:1731-1732` | `[i199]` is replaced by `[i204]` and `[i205]` |

The other hunks are pure insertions:
- E6 (`1046,0` → `v1.md:1257-1320`);
- C13 and C14 (`1064,0` → `:1339-1340`);
- C116–C149 (`1149,0` → `:1426-1459`);
- Open questions 24–28 (`1279,0` → `:1589-1649`);
- `[s93]` (`:1715`) and `[s104]` (`:1717`).

No other text of R1, R2, R3, R5, R6-FX/no-create, *Conventions* or C1–C115 changed. This
iteration touched none of them. `docs/design/specs/README.md` is unchanged: the status stays
`draft`.

## 6. S1 and L items: where each lives, and its case

The table is `v1.md:740-792`: the header at `:740` and 51 rows at `:742-792`.

| Item | Where | Cases |
|---|---|---|
| Stage 1, and `held_match` for every `search` match | R1 `v1.md:358-367`; R3 `:498`, `:543`, `:588-590`; decoding table `:677-684` | C116 (the record); C117 (the pre-marked `a` decodes as a confirm, and `apply --from` reads it the same way); C127 and C128 (`held_match` `null`) |
| K1 | `v1.md:686-690`; exit-5 rows `:773-774` (decided) and `:777`, `:786-787` (interim) | C118; C13 and C14 on the interim rows |
| K2 | G2 `v1.md:828-830`; rows `:752`, `:756`, and `:753`'s `skipped`/`rejected` part | C119 and C143 (accepted), C120 (exit 5), C147 |
| (c), `match`/`create`/`confirm`/`skip` | row `:760` | C121, C133, C140 |
| (c), `reject` | row `:769` | C122, C131, C140 |
| (c), `keep`/`omitted` | row `:746`; Open question 28 `:1629-1649` | C123, C140 |
| (d) and A4 | *Conventions* `v1.md:150-152`; R1's pointer `:343-344`; *Order of the checks* `:657-671`; stage 2's set of rows `:692-697` | every stage-2 exit 5 (C121, C124, C127, C133, C136, C142, C145) |
| (b), the same rebind seen again | row `:756`, with G2's re-check | C136, C147 |
| Withdrawal | row `:744`; row `:745` (an orphaned `search` match kept) | C125, C126, C134, C139, C149; C134 |
| An evidence-only file replayed (no G4; A8) | R5 `v1.md:876-878`; decided by rows `:744` and `:768` | C149 |
| G2 | `v1.md:814-832` | C120, C124, C125, C136, C139; C130's second part |
| G3 | `v1.md:833-845`; its pointer to `apply`'s re-search is `:844-845` | C127 (exit 5); C128 (the intended two-save path); C129, first variant (Edited `yes`) and second (Edited `no`, typed over): both accepted, not reached |
| Decision 7 (the orphan has gone) | row `:754` | C130, which names the exemption: a line of a multi-currency source account |
| v5 decision 3 | row `:753` | C132 |
| v5 decision 9 | row `:760` | C133 |
| A rebound row and a different candidate (item 2) | rows `:757` (not orphaned) and `:762` (orphaned, under `orphan`); Open question 26 `:1602-1620` | C137; C140's last variant |
| Omitted rows judged (item 4) | `v1.md:664-666`, `:692-697` | C123, C134 ("again without the row") |
| L1 | `v1.md:798-806`; the table's `create` rows `:747-748` | C142: the first variant is the brief's reviewer case (exit 5); the second is the untouched trade clearing destination (queued, `pending`, no approval) |
| L2 | `v1.md:807-810` | C145 (`applied`, C108-style: the brief's reviewer case); C148 (`pending`) |
| Precedence (Pr) | `v1.md:657-671`; the Open question at `:1670-1681` | — |
| Interim rows | `v1.md:775-792`; the Open question at `:1682-1698` | C13 (`unverified`); C14 (`applied`, and the seeded `approved` + `repaired` row); C118 on the three K1 interim rows |

The precedence sources, cited in the spec by anchor only:
- `0005:1631-1637` (`apply`'s order);
- `0005:1679-1680` (`decide` takes the lock and refuses while a journal exists);
- `0005:2672-2701` (the two checks of the handed-back file);
- `0005:1644-1646` (a row "not in that review at all").

**The pins and the rows they land on:**

| Pin | Row |
|---|---|
| v5 decision 3 | `:753` |
| v5 decision 9 | `:760` |
| (c) `match` | `:760` |
| (c) other decisions | `:760` |
| (c) `reject` | `:769` |
| (c) withdrawal | `:746` |
| decision 7 | `:754` |
| decision 2 | `:744` |
| retry, create | `:779` |
| retry, confirm | `:780` |
| retry, match | `:781` |

## 7. Rubric self-review (re-read against this iteration's diff)

- **Money.** There is no arithmetic. No amount was added or changed.
- **Ledger writes and failure granularity.**
  - A file is either recorded in one staging transaction or exits 5 with nothing recorded.
    Item 2's new exit 5 is a cell outcome, and it refuses the whole file, as every exit 5
    does.
  - Item 1 removes a whole-file refusal (G3) for one class of `a` only, and the table
    decides that `a` as R3 already says.
- **Idempotency.** A saved file still decodes the same way every time. Item 4 makes the set
  of judged rows the review record's, so a replay that omits a row withdraws it the same
  way each time.
- **Double-booking.**
  - Item 2 removes a path that rebound a row to an entry chosen under a review that did not
    show the current orphan.
  - Item 1 lets a typed-over create clear a `search` match the review did not show as
    proposed. That is the human's explicit ask. `apply` step 3 still checks the create
    against the set its review showed (`0005:1750-1755`). The consequence is flagged in
    section 2.1.
  - The `chosen` variant of item 2's gap is flagged, not changed (section 2.2).
- **Abstention erosion.** Nothing guesses. Item 1 trusts an explicit user edit. Items 2 and
  3 only narrow or correct.
- **Privacy.** The fixtures are synthetic and unchanged in kind: `Ausgaben:Haushalt` and
  E6's names are invented. No IBAN and no real memo.
- **Licence.** No dependency was added.
- **Deferrals.** There are no new issue numbers. The readings go to "a 0005 amendment", as
  in Open questions 23–28.
- **DCO.** No commit was made.

## 8. Flags for sign-off

New this iteration:
1. **Item 1 consequence** (section 2.1): C129's second variant books a create over P and
   its copy; `apply` checks it only against the set F4 showed. Confirm that this is the
   intended reach of "must NOT be refused".
2. **Item 2, the `chosen` gap** (section 2.2): steps 1–6 rebind a `chosen` row through a
   review that showed a different orphan. Not changed, per "Keep search/chosen as they
   are". It cannot be closed in the table without also refusing C135's ordinary rebind.
   It needs record data or a 0005 rule.
3. **Item 2 consequence** (Open question 26): of the decisions, only `x` resolves a
   re-orphaned rebound row, even under a review that shows the edited entry. After it, no
   `m` on another candidate is accepted, so the line is booked by a create, or matched again
   to the same entry once that entry is back unchanged (row `:756`).
4. **Item 3 wording** (section 2.3): "either way" is stated for a `chosen` match only.
5. **Row `:747` gained C129 in its Cases**: the one edit outside the four named spots.

Still standing from earlier iterations (line numbers updated):

6. **G3's pointer to the two-save path** (`v1.md:844-845`) is neutral: "`apply` checks
   every create again before it books it". `0005:1750-1755` binds a create approved over
   shown candidates to the set it showed, so `apply` may book C128's create over P and its
   copy (decision 6).
7. **`s` on an `unverified` row is an interim no-op** (`v1.md:776`), as 0005 states
   (`0005:1649-1650`).
8. **K1 cells are labelled `exit 5`, not `unreachable`** (`v1.md:773-774`, `:777`,
   `:786-787`).
9. **Same `yes` on a `pending` row is spelled out as `unreachable` only at `:758` and
   `:764`.** The Same column's definition (`v1.md:710-716`) covers the rest.
10. **A `pending` row whose match is `rebound`, after a withdrawal** (`v1.md:1699-1707`):
    - while not orphaned, `m` exits 5 (`:757`), and so do `a` and `s` (`:759`);
    - once orphaned again, `m` under an orphan review now exits 5 too (`:762`, item 2).
      In v6 it rebound.
11. **`approved` + `repaired` + `keep`/`omitted` is an interim no-op** (`:791`). It is
    reachable only by seeding (C14).
12. **A typed-over `a` on a `skipped`/`rejected` row clears its match** (`:750`; Open
    question 27).
13. **L1's queue is read as "the create, but `pending`"** (`:747-748`; Open question 27).
14. **C13's F6 is given the offer `full`**, from *Conventions*, item 4.

## 9. Not addressed, by the narrow instruction

- **Held for the human** (`deferred-findings.json`): the C1/T5 prior-art and breadth items,
  and the older brief-level findings. I left them as they are.
- **Answered by this iteration's items:**
  - `deferred-findings.json` item 15 (the rebind row against `0005:1479`) is item 2;
  - the v6 adversary's two `[human]` findings (`iteration-v6/check-advisory-adversary.md`)
    are items 3 (Open question 28's consequence) and 2 (a rebind under a review that showed
    a different orphan);
  - v6 Check's C5 and T5 `[impl]` findings are items 4 and 1.
- **The left-open item on the `match_source` a withdrawn rebind leaves** (`v1.md:1699-1707`)
  is unchanged. Open question 26 now points at it for the orphaned case.
- **The brief's heads-up for #204** (`brief.md:267-270`) still holds. A `match` on an
  orphaned `applied` row is refused here (`v1.md:788`, interim exit 5). This brief pins
  only Orphaned `no`.

## 10. STOP discipline and filesystem

- Nothing was pushed, no PR was opened, and nothing was marked ready. No commit was made.
- **Edits:**
  - the worktree's `v1.md`;
  - in the bundle: `patch.diff` and `build-notes.md`, plus the appended iteration-7
    sections of `harness-checks.log`;
  - no checker, pin, brief, 0005 or 0004.
- **Slip, disclosed.** Early on, comparing against v6, I ran
  `git diff origin/main > /tmp/v7-candidate.diff`. That writes outside the two allowed
  roots.
  - It holds only an intermediate diff of the spec. Nothing secret.
  - I did not remove it: cleanup is the harness's.
  - Every later command piped its output or wrote inside the roots.
