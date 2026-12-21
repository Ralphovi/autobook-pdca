# Build notes: issue_203, review-file R4 decide table (Do, iteration 5)

Target: Ralphovi/autobook @ `main`. Worktree `autobook.pdca-wt`, HEAD `d67b8f3`, which is
`origin/main`. One file changed: `docs/design/specs/review-file/v1.md`, +389 / −36, going
from 1333 to 1686 lines.

`patch.diff` is `git diff origin/main` of that file (sha256 `f19d0fc3…2c9976`). It was
checked two ways:
- it reverse-applies cleanly to the worktree;
- applied to `results/issue_203/repro-main-v1.md` with `patch -o -`, it reproduces the
  patched file byte for byte (`cmp`).

Line references:
- **`main:N`** is a line of `v1.md` on `origin/main`. That file is byte-identical to
  `results/issue_203/repro-main-v1.md` (`cmp`, re-checked this iteration).
- **`v1.md:N`** is a line of the patched file.
- **`0005:N`** is a line of `docs/design/proposals/draft/0005-beancount-ledger.md` in the
  worktree, which is unchanged from `main`. I re-read every 0005 line cited here
  against that file.

This iteration starts from the iteration-4 patch, which Check rejected on four
implementation findings (carry-forward). The rest of that patch was judged sound: the
partition, the pins, the anchors and the human decisions. Section 1 covers what changed
and why. Sections 2–8 cover the whole patch, as the human needs it at sign-off.

## 1. The four carry-forward findings, and what changed

### 1.1 C5: G2's trigger was too narrow for an already-held rebind

**The finding.** A replay of the same rebind, or of the same choice, records the row's
approval without taking a new claim. Iteration 4's G2 ran only "for every row whose outcome
takes a claim", so a replay could skip the fingerprint and unique-resolution checks.
0005 requires those checks at `decide` for every chosen match:
- `0005:1466-1472`: "Each of these — an orphan rebind, a trade-screen choice (§18.1), a §7
  FX confirmation and the match of a line of a multi-currency source account (§7) — is a
  **chosen match**: its recorded identity must resolve to exactly one entry that passes
  the match predicate, is unclaimed by another row and still has the review fingerprint
  the review showed, at `decide`, …";
- `0005:3267-3272`: `decide` runs the same check under the writer lock, with the file's
  choices checked together.

**The changes.**
- **G2** (`v1.md:807-825`) now runs "for every row whose outcome records a `match` or a
  `confirm`". It also says outright that the same choice or rebind seen again "is checked
  like a new one", and names the two ways a replay fails:
  - an identical copy has joined the entry;
  - an entry Autobook created has been edited, and its `autobook-id` still names it.
  "Takes or restores" became "takes, keeps or restores".
- **The two table rows the finding cited** now point at G2 in their outcomes:
  - the chosen-match row `v1.md:747` (the same choice seen again; C136 added to its
    Cases);
  - the same-rebind row `v1.md:750`: "the entry checked again (G2)".
- **C136** (`v1.md:1435`) gains two variants:
  - **Unique resolution on a held rebind.** After C135 the user adds an identical copy of
    R, and F3 is saved again. The claim is not orphaned: the row still finds its entry,
    twice. The outcome is exit 5 through G2.
  - **The same canonical ID with a changed fingerprint.** In a variant of E2, `c5d6e7`
    is saved with `m` on the entry Autobook created, the user edits that entry's
    narration, and the same file is saved again. The outcome is exit 5 through G2. This
    case needs an Autobook-created entry:
    - A hand-written entry's identity is its content hash, over the same fields as the
      review fingerprint (`0005:1374-1381`). Any edit that changes its fingerprint
      changes its identity, so it orphans the claim instead (`0005:1420-1422`), and the
      orphan cells already refuse that (`v1.md:754`, `:756`).
    - An Autobook-created entry is named by its `autobook-id`, and "an entry edited
      since does not pass" (`0005:3153-3155`).
    - So only an Autobook-created entry can keep its canonical ID while its fingerprint
      changes.
- **Second part of the finding: `held_match` `null`.** R1 (`v1.md:361-367`) now requires
  `held_match` "for every `search` match that a line of kind `m` stands for alone". It
  then says that where no line stands for it alone, `held_match` is `null` (R3) and `a`
  decodes as a create (G3; C127, C128). This matches the R3 member row (`v1.md:543`) and
  C127.

**Ruled out:**
- *Adding a separate replay rule.* The brief allows no file-level rule beyond G2 and G3
  ("There is no other file-level rule").
- *A rebind onto an Autobook-created entry for the fingerprint variant.*
  - In E6, every candidate is hand-written. An Autobook-created expense entry on
    `Aktiva:Bank:Waehrungskonto` would be claimed there by the row that created it
    (`0005:1403-1411`), so it could not be a candidate.
  - A transfer entry would add a candidate line under both `c9e2d5` and `d3f1a8` in F1
    and F3: 4 new fenced lines, and a third candidate in every E6 case that counts
    them (C119–C149).
  - E2's `c5d6e7` already has exactly the needed entry (`v1.md:1079-1089`). Using it
    costs 0 new example lines.
  - G2's text names the rebind and the choice together, and 0005 applies the same check
    to both (`0005:1466-1472`).

### 1.2 T5: C13 needed a genuinely current review, and C14 a same-create retry

**The finding.** Iteration 4's C13 reached `unverified` through a completed apply. 0005
reaches it only through an interrupted apply resolved by hand, which also increments the
row's revision (`0005:2213-2232`). F1 is then stale for that row, and the current-review
refusal gives exit 3 (`0005:1641-1646`) before any interim cell is reached.

**A second problem I found while fixing it**, which the finding did not name: an
`unverified` row cannot come from the case's own batch either way.
- *A matched-only batch* writes nothing and makes no journal (`0005:1829-1834`). It
  cannot be interrupted, so it cannot be resolved by hand.
- *Adding `d3f1a8`'s create to the same batch* does not reliably help. Its write
  (−75,00 EUR on `Aktiva:Bank:Waehrungskonto`, 2026-10-08) lands in `c9e2d5`'s match
  window: ±5 days (`0005:1364`), and R, with the same amount and date, is already a
  candidate there (`v1.md:1254-1260`). 0005 detects a write into another row's searched
  account before the write, and queues the later row by the fixed order "date, then
  proposal ID" (`0005:1320-1325`, `0005:3288-3304`, `0005:3328-3332`). That would queue
  `d3f1a8` and leave a matched-only batch.
- Whether a chosen match's baseline covers that window is a reading of 0005 the cases
  should not depend on. So the redesign applies the create alone, which needs neither
  reading.

The same holds for C14: in one file with `a` on `d3f1a8` and `m` on Q, the create would
be queued under that reading, so the create retry uses a file of its own.

**The changes.**
- **C13** (`v1.md:1328`):
  - F1 saved with `a` on `d3f1a8` alone is recorded. Its apply is interrupted after the
    exchange, and the user edits the written entry. Recovery then finds "neither" and
    exits 4 (`0005:2209-2211`). (The offer `full` that F6 gives `d3f1a8` below is from
    *Conventions*, item 4, and `v1.md:179`: any line of a multi-currency source
    account.) `autobook resolve --keep-current` leaves `d3f1a8`
    `unverified`, with a new revision (`0005:2213-2232`).
  - F1 saved again then gives **exit 3**: the stale revision is shown, not hidden.
  - **F6**, a review written after that, is current. It lists `d3f1a8` with the offer
    `full` (*Conventions*, item 4) and `held_match` `null`, and is saved with `?`,
    without the row, `s`, `a` and `x`.
  - Outcomes: the first three are interim no-ops (`v1.md:768-769`); `a` and `x` are
    interim exit 5 (`v1.md:771`).
  - The case says that what F6 otherwise shows for an `unverified` row is #205's. The
    brief says #205 rewrites C13.
- **C14** (`v1.md:1329`):
  - Two files are recorded and applied in turn: F1 with `a` on `b8d1c4` (a confirm) and
    `m` on Q, a matched-only batch; then F1 with `a` on `d3f1a8` (a create) alone.
  - "Each of those two files again" is the confirm, match and create retry: interim
    no-ops on `v1.md:772-774`, the three retry pins.
  - New variant: the second file with `d3f1a8`'s account typed over to
    `Ausgaben:Haushalt`. That is Same `no`; Edited is `no`, because an expense-to-expense
    edit changes no search (R3, `v1.md:631-632`). Outcome: interim exit 5 on
    `v1.md:775`.
- **E6's closing paragraph** (`v1.md:1304-1305`) now says the files stay current "unless
  a case gives a row a new revision (C13)".
- **The K1 interim rows** (`v1.md:770`, `:779-780`) also name C118. K1 is a stage-1 abort,
  which never reads the status. C13 and C14 do not show the offer `orphan` on an
  `unverified` or `applied` row, so the honest case for those cells is C118. The rows still
  name C13 and C14, as (I) requires.

I checked every other case that involves an apply for the same batch-selection problem:
- C117 and C145 are matched-only batches;
- every other E6 case stops at `decide`.

### 1.3 Adversary [impl]: the table's `create` row contradicted C142

**The finding.** Row `create` (`pending`/`approved`, Edited `no`) said "record the create:
`approved` … the approval". Its own case C142, second variant, expects the row "queued, not
approved", which is 0005's rule: `0005:3103-3107` and `0005:2650-2652`. L1 then brought in
non-exit-5 results while sitting under "Where one fails, the file exits 5".

**The changes.**
- **Both `create` rows with Edited `no`** (`v1.md:741-742`) now end: "Where L1 queues the
  row or leaves it out, the same but `pending`, with no approval and no saved
  destination". The outcome stays in the table, which (O) asks for. C142 stays in Cases,
  because it now shows both L1 results on that row.
- **The *Live checks* intro** (`v1.md:787-789`) names L1's two per-row results as the
  exception to "exits 5".
- **L1** (`v1.md:791-799`) says the two results refuse no file "as 0005 states", and
  hands their effect on the row to "the table's `create` rows".
  - `0005:2650-2652` and `0005:3103-3107`: the stale clearing destination queues "that
    row alone".
  - `0005:1153-1161` and `0005:1193-1197`: a changed gate result is "left out, reported,
    until a new review shows it".
- **The order sentence** (`v1.md:666-668`) now says L1's results that refuse no file "are
  part of the table's outcomes, so their order changes no outcome".
- **G3** (`v1.md:826-834`) is judged on the table's outcome, "whether or not L1 queues the
  row", so G3 never depends on L1.
- **C142's second variant** (`v1.md:1441`): "that row alone is queued (L1; …): `pending`,
  with no approval, the rest of the file recorded".
- **Open question 27** (`v1.md:1596-1603`) records the 0005 silence on what "queued" and
  "left out" do to the row beyond that.

**Why "the same as the create, but `pending`"** rather than the alternatives:
- *(B) R3's typed-over queue* (`v1.md:743`), which keeps a `search` match. Here the
  create's release would not happen when L1 queues the row. G2 counts the file's
  releases, so its result would then depend on whether L1 ran first. That would need a
  stage-2 order statement, +1 normative sentence, which the brief's (Pr) says R4 must
  not make: "R4 says so instead of ordering them".
- *(C) Record nothing for the row.* An `approved` row would stay `approved` under a
  create 0005 says is "queued". That contradicts `0005:3106`.
- *Under the chosen reading*, the queue's claim effects equal the create's. G2 sees the
  same releases either way, so stage 2 stays order-free.

### 1.4 C4: the harness validators are not in the reviewer's bundle

This is structural. The reviewer leaf has no access to the harness scripts, so it stays a
NEEDS-HUMAN for re-running at sign-off. What I did:
- pasted every output in section 2;
- appended this iteration's run to `results/issue_203/harness-checks.log`. The v3 record
  above it is kept. The appended part was generated by the commands themselves, not
  copied by hand. It also records the (K)-against-v3 run that iteration 4's reviewer
  could not do.

## 2. Test file and evidence

The brief says: "**Test file:** none in the target. This is a docs-only patch, and
C4-verify is UNVERIFIABLE." So no test is shipped. The binding checks are the brief's
harness scripts, run from the harness root. I never edited a checker, a pin, 0005 or 0004.

### Red on `main` (`results/issue_203/repro-main-v1.md`, `cmp`-identical to `origin/main:v1.md`)

```
== (T)  FAIL: expected exactly one table with header Status | Match | Orphaned | Offer | Decision | Same | Edited | Outcome | Cases, found 0
        exit=1
== (I)  FAIL: results/issue_203/repro-main-v1.md: expected exactly one decide table, found 0
        exit=1
== (K)  FAIL: expected exactly one decide table, found 0
        exit=1
== (P)  #199|i199: 8  #204|i204: 0  #205|i205: 0
== (8)  11 fragments, 0 unresolved    exit=0   (green-only)
```

### (K) red on the rejected v3 table

`iteration-v3/patch.diff` was applied to `repro-main-v1.md` with `patch -o -` and piped to
the checker, so nothing was written:

```
FAIL `pin: Status=approved; Match=chosen; Orphaned=no; Offer=orphan; Decision=match; Edited=no => record`  (2 cells, 2 wrong)
FAIL `pin: Status=applied; Match=none; Orphaned=no; Offer=other; Decision=create; Same=yes; Edited=no => no-op`  (1 cells, 1 wrong)
FAIL `pin: Status=applied; Match=search; Orphaned=no; Offer=other; Decision=confirm; Same=yes; Edited=no => no-op`  (1 cells, 1 wrong)
FAIL `pin: Status=applied; Match=search,chosen,rebound; Orphaned=no; Offer=other; Decision=match; Same=yes; Edited=no => no-op`  (3 cells, 3 wrong)
11 pins, 4 failing     exit=1
```

### Green on the final patched tree (`T=../autobook.pdca-wt/docs/design/specs/review-file/v1.md`)

```
== (T)  python3 -I results/issue_199/check-decision-table.py $T
50 rows, 3360 cells: 0 uncovered, 0 with more than one outcome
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

On (8): the new fragment is `#104-idempotency`, for `[s104]` at `v1.md:1671`, which C13
cites for `resolve`. It joins `#93-version-gate`, added in iteration 4.

### Project runner and commit hooks (on the final tree)

All sessions ran as `PDCA_WORKTREE=…/autobook.pdca-wt ./engine/nox.sh <session>` from the
harness root:
- `nox -s docs`: `lint_docs: OK (7 ADR(s) checked)`, 6 tests OK,
  `docs_links: 178 relative links in 44 Markdown files, 0 broken`,
  `adr_index: 7 ADRs, 0 problems`.
- `nox -s gate`: "Ran 8 sessions in 49 seconds". Every session succeeded: gate, fmt, lint,
  types, test-3.14, licences-3.14, typos, docs. Pipeline exit 0.

The target's `.pre-commit-config.yaml` hooks:
- `gitleaks stdin --no-banner --redact --ignore-gitleaks-allow`, run on the file and on the
  diff: "no leaks found", exit 0 both times.
- `forbid-machine-local-files`: the one touched path does not match its pattern.

Formatting:
- No added prose line is over 80 columns, and no added line has trailing whitespace.
- The only longer added lines are table rows, link definitions and E6's fenced example
  lines. `main` has such lines too.

No commit was made.

## 3. Refuting my own evidence

- **(a) Genuine red? Yes.**
  - With the fix reverted (`main`'s `v1.md`), (T), (I) and (K) exit 1 ("found 0") and
    (P) prints 8.
  - (K) also exits 1 on the rejected v3 table: 4 pins fail, the decision-7 and three
    retry pins (section 2). So a build that repeats v3's choices cannot pass.
- **(b) Production path? Yes, as far as a docs patch has one.** The production artifact
  is the spec file itself. Every check parses the real patched
  `docs/design/specs/review-file/v1.md` in the worktree, not a copy or an excerpt.
  - The v3 and `main` runs parse the bundle's copies, which `cmp`/`patch` show are
    exact.
  - Limit (the brief's *Left to judgement*): the checks prove the format, the partition,
    the interim ownership and the 11 pins. They do not prove that each unpinned cell is
    *right* against 0005. Section 7 lists the cells I decided by judgement.
- **(c) Fixture includes the fault? Yes.** Each of this iteration's findings now has a
  case built on the failing element itself:
  - a held rebind whose entry an identical copy joins (C136);
  - an Autobook-created entry edited under the same `autobook-id` (C136, E2 variant);
  - a row made `unverified` through a really interrupted and resolved batch, with the
    stale file shown failing (C13, exit 3);
  - an applied create retried, and retried with another destination (C14);
  - a trade row whose untouched clearing destination closed (C142).
  - Iteration 4's fixtures are kept: orphaned `search`, `chosen` and rebound claims; an
    identical copy of a matched entry; a claim taken in between (C120); a restore
    conflict (C139); a closed account typed over (C142); a later second candidate (C124's
    P2); applied rows whose entry was edited (C14, C145).

No NEEDS-HUMAN for an external dependency: nothing outside the brief's toolchain (python3,
nox, gitleaks) was needed.

## 4. Amendments, each with its `v1.md` line on `main`

The hunks of `git diff -U0 origin/main` are at these `main` lines: `41,2` `147,0` `338,5`
`356,5` `490,0` `534,0` `579,3` `616,0` `639` `670` `747` `809,3` `1046,0` `1064,0`
`1149,0` `1196,2` `1279,0` `1300,12` `1318,0` `1319,0` `1333`.

**A1** — `held_match` in R3's record.
- `main`: after `:490` (the JSON `"offer"`), after `:534` (the member-table `offer` row),
  and `:579-581` ("None of …").
- Patched: `v1.md:498`, `:543`, `:588-590`.
- The JSON example gets `"held_match": null`. The member row allows only `null` or
  `{"line": …, "match_source": "search"}`, and says when it is `null`. `held_match`
  joins the write-once sentence.

**A2** — R1's row-state bullets and the automatic-match paragraph.
- `main`: `:338-342` (the two row-state abort bullets) and `:356-360` (the end of the
  automatic-trade-match paragraph).
- Patched: `v1.md:343-344` and `:358-367`.
- The bullets become one pointer to stage 2. The paragraph says the line is named by
  `held_match`, never by the live `matched_entry`. `held_match` is required for every
  `search` match a line stands for alone, and is `null` otherwise (this iteration's
  clarification).
- `main:356-360` left to R4 (#199) what `a` means when the same file is read again
  (`decide`, then `apply --from`). R4 now answers it: stage 1 (`v1.md:672-689`) and
  `v1.md:669-670`.
- The legality of a pre-marked `m` is untouched (#204's).

**A4** — the *Conventions* sentence.
- `main`: inserted after `:147`. Patched: `v1.md:150-152`.
- The one sentence on stage 1 and stage 2, under (d).

**A5** — every line that names #199.
- `main:41-42` → `v1.md:41-44`: R6's `unverified` part goes to #205, and the interim rows
  to #204 and #205.
- `main:360` → inside A2: replaced by A2.
- `main:639` → R4, `v1.md:651-834`: written.
- `main:747` → `v1.md:944-945`: R6's `unverified` part goes to #205.
- `main:809-811` → `v1.md:1007-1010`: the conformance note now names R4's cases; E4 and
  R6-`unverified` go to #205.
- `main:1196-1197` → `v1.md:1495`: Open question 12 goes to #204.
- `main:1300-1311`: the closed question is removed; the new left-open items follow at
  `v1.md:1624-1661`.
- `main:1333` → `v1.md:1685-1686`: `[i199]` is replaced by `[i204]` and `[i205]`.

**A6** — R3's typed-over rule, exempted.
- `main`: inserted after `:616`; a pure insertion, so `main:617-618` are byte-identical.
- Patched: `v1.md:626-628`.
- R3's typed-over rule does not apply to `unverified` or `applied` rows, nor to
  `pending`/`approved` rows with a rebind or an orphaned claim. For the rest, the table
  follows R3 (`v1.md:743-744`).

**A8** — R5's *Evidence-only rows*.
- `main`: `:670`. Patched: `v1.md:865-867`.
- The rule is limited to a row still `rejected` when `decide` runs. `main:669` and `:671`
  are unchanged.

The other hunks are pure insertions:
- E6 (`1046,0`);
- C13 and C14 (`1064,0`);
- C116–C149 (`1149,0`);
- Open questions 24–27 (`1279,0`);
- `[s93]` (`1318,0`) and `[s104]` (`1319,0`).

No other text of R1, R2, R3, R5, R6-FX/no-create, *Conventions* or C1–C115 changed.

`docs/design/specs/README.md` is unchanged: the status stays `draft`.

## 5. S1 and L items: where each lives, and its case

Table rows are `v1.md:736-785`.

**Stage 1 and `held_match` for every `search` match**
- Where: R1 `v1.md:358-367`; R3 `:498`, `:543`, `:588-590`; decoding table `:676-683`.
- Cases:
  - C116: the record;
  - C117: the pre-marked `a` decodes as a confirm, and `apply --from` reads it the same
    way;
  - C127 and C128: `held_match` `null`.

**K1** (`a`, `s` or `u` under the offer `orphan`)
- Where: `v1.md:685-689`. Exit-5 rows: `:766-767` (decided) and `:770`, `:779-780`
  (interim).
- Case: C118, plus C13 and C14 on the interim rows.

**K2** (taking a released claim again)
- Where: G2 `v1.md:821-823`. Rows: `:746` (`skipped`/`rejected` confirm), `:750` (the
  same rebind on a released row), and `:747`'s `skipped`/`rejected` part.
- Cases: C119 and C143 (accepted), C120 (exit 5), C147.

**(c)** `approved`, orphaned, under `other`
- `match`, `create`, `confirm`, `skip` → exit 5: row `:754`; cases C121, C133, C140.
- `reject` → record: row `:762`; cases C122, C131, C140.
- `keep`/`omitted` → no-op: row `:740`; cases C123, C140.

**(d) and A4**
- Where: *Conventions* `v1.md:150-152`; R1's pointer `:343-344`; *Order of the checks*
  `:657-670`.
- Cases: every stage-2 exit 5 (C121, C124, C127, C133, C136, C142, C145).

**(b)** the same rebind seen again
- Row `:750`, which now names G2's re-check.
- Cases: C136, C147.

**Withdrawal under 0005 §10.3**
- Row `:738`: a `chosen` match is cleared and restores no orphan; a `rebound` match
  restores from `human_correction`, and G2 counts it; a `search` match is kept.
  Cases: C125, C126, C134, C139, C149.
- Row `:739`: an orphaned `search` match is kept. Case: C134.

**An evidence-only file replayed** (no G4; A8)
- Where: R5 `v1.md:865-867`; decided per row by `:738` and `:761`.
- Case: C149.

**G2**
- Where: `v1.md:807-825`. It now covers every recorded `match`/`confirm`, held claims
  included.
- Cases: C120, C124, C125, C136 (new: held rebind plus identical copy; the
  `autobook-id` entry edited), C139, and C130's second part.

**G3**
- Where: `v1.md:826-834`.
- Cases:
  - C127 (exit 5);
  - C128 (the two-save path, which is intended);
  - C129 (typed over, not reached).
- R4's pointer to apply's re-search is in G3's last sentence, `v1.md:833-834`.

**Decision 7** (the orphan has gone)
- Row `:748`.
- Case: C130, which names the exemption: a line of a multi-currency source account.

**v5 decision 3**: row `:747`; case C132.

**v5 decision 9**: row `:754`; case C133.

**L1**
- Where: `v1.md:791-799`; the table's `create` rows `:741-742`.
- Case: C142. The first variant is the brief's reviewer case: exit 5. The second is the
  untouched trade clearing destination: queued, `pending`, no approval.

**L2**
- Where: `v1.md:800-803`.
- Cases: C145 (`applied`, C108-style: the brief's reviewer case) and C148 (`pending`).

**Precedence (Pr)**
- Where: `v1.md:657-670`; the Open question at `:1624-1635`.
- The 0005 sources are cited in the spec by anchor only:
  - `0005:1631-1637`: `apply`'s order;
  - `0005:1679-1680`: `decide` takes the lock and refuses while a journal exists;
  - `0005:2672-2701`: the two checks of the handed-back file;
  - `0005:1644-1646`: a row "not in that review at all".

**Interim rows**
- Where: `v1.md:768-785`; the Open question at `:1636-1652`.
- Cases: C13 (`unverified`), C14 (`applied`, and the seeded `approved` + `repaired` row),
  and C118 on the three K1 interim rows.

**The pins** and the rows they land on:

| Pin | Row |
|---|---|
| v5 decision 3 | `:747` |
| v5 decision 9 | `:754` |
| (c) `match` | `:754` |
| (c) other decisions | `:754` |
| (c) `reject` | `:762` |
| (c) withdrawal | `:740` |
| decision 7 | `:748` |
| decision 2 | `:738` |
| retry, create | `:772` |
| retry, confirm | `:773` |
| retry, match | `:774` |

## 6. Rubric self-review

- **Money.** No arithmetic. Amounts are display strings in the existing format, with no
  float.
- **Ledger writes and failure granularity.**
  - A file is either recorded in one staging transaction or exits 5 with nothing
    recorded (Pr, L1, L2, G2, G3).
  - L1's two per-row results are 0005's own, and refuse no file. The rest of the file is
    recorded (C142).
- **Idempotency.**
  - A saved file decodes the same way every time (`held_match`, stage 1).
  - An `applied` retry is a no-op, now for the create too (C14).
  - A replay that approves a held claim is re-validated (G2, C136). This was iteration
    4's gap.
- **Double-booking.**
  - G2 checks releases, takes, keeps and restores together, per account and currency.
  - G3 refuses a create that would clear a match the review did not show.
  - K2 lets a released claim be taken again only through G2.
  - The one-candidate condition of 0005 §10.3 step 3 stays `apply`'s.
- **Abstention erosion.** Nothing guesses. An ambiguous state exits 5 or is queued.
- **Out-of-scope rows.** R6's FX and no-create rules are untouched.
- **Privacy.** Every fixture is synthetic: MUSTERMARKT, ZETA MARKT, invented accounts,
  ULIDs and IDs, and no IBAN. C13's F6 adds no example text.
- **Licence.** No dependency was added.
- **Deferrals.** Each one reads "… [#204]" or "… [#205]". No other issue number was
  introduced.
- **DCO.** No commit was made.

## 7. Flags for sign-off: judgement calls (still standing from iteration 4, line numbers updated)

1. **G3's pointer to the two-save path** (`v1.md:833-834`) is neutral: "`apply` checks every
   create again before it books it". The brief wanted "`apply` queues it", but
   `0005:1750-1755` binds a create approved over shown candidates to the set it showed,
   so `apply` may book C128's create over P and its copy. Please confirm decision 6 with
   that in mind.
2. **`s` on an `unverified` row is an interim no-op** (`v1.md:769`), not exit 5. 0005
   states it (`0005:1649-1650`), and the governing (I) sentence asks for 0005's outcome
   where it states one. If you prefer the literal list instead, delete `:769-770` and add
   `skip` to `:771`. (I) stays green either way.
3. **K1 cells are labelled `exit 5`** (`v1.md:766-767`, `:770`, `:779-780`), not
   `unreachable`. Stage 1 has already aborted, and the user sees exit 5.
4. **Same `yes` on a `pending` row.** The Same column (`v1.md:709-712`) says that a row
   naming `pending` with `any` meets `pending` only with `no`, and that Same is `any` for
   `keep`/`omitted`. Only `:752` and `:757` spell this out as `unreachable` rows.
   - A global `unreachable` row would cover `pending`, Match `none` to `rebound`, Same
     `yes`, and every decision but `keep`/`omitted`. It cannot include `repaired`,
     because (I) requires "interim" there.
   - It would replace those two rows, and would split the 14 rows that name `pending`
     with Same `any` for such a decision: `:741`, `:743`, `:745`, `:747`, `:748`,
     `:749`, `:753`, `:754`, `:758`, `:761`, `:762`, `:765`, `:766`, `:767`.
   - Total: 50 + 14 − 2 + 1 = 63 rows. These are the same 14 as in iteration 4's
     notes, shifted by 4 lines.
5. **A `pending` row whose match is `rebound`** (the left-open item at `v1.md:1653-1661`):
   `m` exits 5 (`:751`), and so do `a` and `s` (`:753`).
6. **`approved` + `repaired` + `keep`/`omitted` is an interim no-op** (`:784`). This revision
   records no repair, so the cell is reachable only by seeding (C14).
7. **A typed-over `a` on a `skipped`/`rejected` row clears its match** (`:744`, Open
   question 27).
8. **New this iteration: L1's queue is read as "the create, but `pending`"** (`:741-742`,
   Open question 27). Section 1.3 gives the reasons and the alternatives.
9. **New this iteration: C13's F6 is given the offer `full`** from *Conventions*, item 4. If
   #205 gives `unverified` rows their own offer, it rewrites C13 anyway (brief, *Design*).

**Left for the human, as the carry-forward says** (`deferred-findings.json`). I did not
change them:
- the rebind of an orphaned-again rebound row (`v1.md:755`, Open question 26) against
  `0005:1479`;
- the prior-art corroboration (C1).

## 8. STOP discipline and filesystem

- Nothing was pushed, no PR was opened, nothing was marked ready.
- **Edits:**
  - the worktree's `v1.md`;
  - in the bundle: `patch.diff` and `build-notes.md`, plus the appended section of
    `harness-checks.log`.
  - No checker, pin, 0005 or 0004 was edited.
- **Slip, disclosed:** one command also redirected a scratch copy of the diff to
  `/tmp/claude-v5-wip.diff`, outside the two allowed roots. It holds only this patch's
  text, nothing secret. I did not remove it: cleanup is the harness's.
- **The brief's heads-up for #204** (`brief.md:267-270`) still holds. #204's K3 retry pins
  name every Orphaned value, but a `match` on an orphaned `applied` row is refused here
  (`v1.md:781`, interim exit 5). This brief pins only Orphaned `no`.
