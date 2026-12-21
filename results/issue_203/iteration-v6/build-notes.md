# Build notes: issue_203, review-file R4 decide table (Do, iteration 6)

Target: Ralphovi/autobook @ `main`. Worktree `autobook.pdca-wt`, HEAD `d67b8f3`, which is
`origin/main`. One file changed: `docs/design/specs/review-file/v1.md`, +421 / −36, going
from 1333 to 1718 lines.

`patch.diff` is `git diff origin/main` of that file (sha256 `aa20093c…d632f2`). I checked
it two ways:
- it reverse-applies cleanly to the worktree (`git apply --check -R`);
- applied to `results/issue_203/repro-main-v1.md` with `patch -o -`, it reproduces the
  patched file byte for byte (`cmp`).

Line references:
- **`main:N`** is a line of `v1.md` on `origin/main`. That file is byte-identical to
  `results/issue_203/repro-main-v1.md` (`cmp`, re-checked this iteration).
- **`v1.md:N`** is a line of the patched file.
- **`0005:N`** is a line of `docs/design/proposals/draft/0005-beancount-ledger.md` in the
  worktree, which is unchanged from `main`. I re-read every 0005 line cited here against
  that file.

## 1. Scope: a narrow rebuild of iteration 5

The iteration-5 carry-forward says: "Keep the patch as it is (all validators green …) and
fix only these: 1. … 2. … 3. …".

How this patch relates to v5:
- **Start.** I applied `iteration-v5/patch.diff` to the clean worktree. The resulting
  `git diff` has the same sha256 as that file (`f19d0fc3…2c9976`), so I started from v5
  exactly.
- **Changes.** I changed only the three items. `diff iteration-v5/patch.diff patch.diff`
  shows:
  - the hunks of rows `v1.md:740` and `:755`;
  - G3;
  - cases C123, C129 and C140;
  - Open question 26;
  - the new Open question 28;
  - hunk-header offsets.
- **Plan decisions.** I reopened none of decisions 1–7 (no split, no G4, `applied` retry
  no-op, G3 two-save path, orphan-gone `chosen` match). The 11 pins hold (section 3).

Sections 2–3 cover this iteration's changes and evidence. Sections 4–9 cover the whole
patch, as the human needs it at sign-off. They are carried over from iteration 5, with
line numbers updated.

## 2. The three carry-forward items, and what changed

### 2.1 Item 1: the pinned no-op on an orphaned `chosen`/`rebound` approval

**The finding** (security review; `v1.md:740`, C123, C140): an `approved` row whose
`chosen` or `rebound` claim is orphaned, saved `?` or omitted, stays `approved`. 0005
conflicts on this cell:
- §10.3 says such a row "is not booked, and returns to `pending`", and that a match
  recorded from an `m` the file no longer carries is cleared (`0005:1663-1667`);
- §8.2 says the orphaned claim "is **not** dropped" (`0005:1420-1422`).

The cell is pinned. The brief's (c) withdrawal pin, `brief.md:135`, requires `no-op`.

**The changes.**
- **Row `v1.md:740`.** The outcome still starts `no-op`, so the pin holds. It adds:
  "the row stays `approved`, and `decide` reports that the `?`, or leaving the row out,
  did not clear its match. [§10.3] would withdraw the row (*Open questions*)".
- **C123 (`v1.md:1425`).** Now reads "`approved`, with its approval, its claim orphaned.
  `decide` reports that the `?`, and then leaving the row out, did not clear `c9e2d5`'s
  match".
- **C140 (`v1.md:1442`), first variant.** It gets the same report.
  - The carry-forward names only C123.
  - But C140 is the row's other case, and shows the same cell under the offer `orphan`.
  - Leaving C140 silent would make the two cases of one row disagree.
- **Open question 28 (`v1.md:1619-1635`).** It is under "Choices no source fixes,
  **chosen for v1, to confirm**", like item 23 (a decided cell awaiting confirmation).
  It contains:
  - the conflict, with both 0005 quotes;
  - why R4 keeps the row: clearing a `chosen` match drops the claim, and so does
    replacing a rebind by the `human_correction` entry (`0005:1671-1673`). In both
    cases the orphaned claim the row holds now would go;
  - the consequence, in the carry-forward's words;
  - the candidate 0005 amendment: `pending`, no approval, the match and its orphaned
    claim kept. This is the outcome R4 already gives an orphaned `search` match (row
    `:739`, C134).

**Flag for the human: the "consequence" sentence (`v1.md:1628-1632`).** I wrote it as the
carry-forward states it ("`apply` can book the match the user withdrew"). Read strictly,
0005 narrows it:
- **What 0005 says about the batch.** `apply --from FILE` batches "exactly the rows
  marked `a` in this file", plus chosen matches and rebinds "marked `m` in it"
  (`0005:1648`, `:1658-1663`). And "a stored approval is never a substitute for the file
  being applied" (`0005:1675-1676`).
- **So the kept approval is booked only through a file that marks the row again.** An
  example is a driver's retry of the file that recorded the `m`, after a success it
  did not see.
- **The candidate amendment does not stop that path.** Under it the row is `pending` and
  `chosen`, so `m` records the chosen match (row `:747`), and the same file books it.
- **What the amendment does change for certain:**
  - the row's status and approval between the two files (what `autobook status` shows,
    and what the user believes);
  - it honours §10.3's "returns to `pending`".
- **Where the carry-forward's wider reading comes from.** The CLI table
  (`0005:238`: "`decide`, then book the approved rows") can be read more widely, and then
  the sentence holds without a re-marking file.

If you prefer the narrow statement, `v1.md:1628-1632` is the sentence to change.

The rest of the sentence is accurate:
- "only `autobook undo` reverses that": `0005:3354-3355`;
- for a matched row, undo is the staging-only path (`0005:2242-2244`, `:2322`).

**Ruled out: changing the outcome to the candidate amendment.**
- The pin requires `no-op`, so (K) would fail on "(c) withdrawal" (8 cells).
- The carry-forward says to keep the outcome.

### 2.2 Item 2: the rebind row against 0005 §8.2's "a different candidate … aborts"

**The finding** (`v1.md:755`): on a `pending`/`approved` row whose claim is orphaned, under
the offer `orphan`, `m` on another candidate records a rebind, including when the row is
already `rebound`. `0005:1479` says "A different candidate under a rebound row aborts the
parse". The carry-forward allows either:
- **(A)** restrict the cell so that Match `rebound` exits 5; or
- **(B)** state in the row and in an Open question why a re-orphaned rebind is exempt,
  citing 0005.

**I chose (B), because of what 0005 says:**
- **Where the abort sits.** It ends the passage that opens "An `m` under a row that is
  not orphaned aborts the parse — except under …" (`0005:1458-1466`). That passage
  continues "And under a row already rebound … where the marked candidate's hash prefix
  is the recorded entry: that is the same rebind seen again" (`0005:1472-1478`). The
  abort at `:1479` limits that exception. So it belongs to the rule for rows that are
  not orphaned.
- **How an orphaned row is resolved.** `0005:1442-1448` and `:1480-1481`: "the user
  resolves the orphan in one of two ways; nothing else is accepted": `m` on exactly one
  candidate line "rebinds the row", or `x`.
- **Why a rebound entry's claim can be orphaned.** `0005:1420-1422`: editing any matched
  hand-written entry orphans its claim, whatever the `match_source`.

**What (A) would do: a dead end, not a cost.** Take the state after C135, with R then
edited. Under (A):
- `m` on Q' or R' exits 5 (A's new row);
- `m` on R's old line exits 5 (row `:756`);
- `a`, `s` and `u` exit 5 (K1, `:767`; or `:754` and L2 under `other`);
- `?` is a no-op (`:740`): the orphan and the pause stay;
- only `x` resolves the row (`:762`).

After the `x`, row `:751` (`rejected`, `rebound`, not orphaned, `match`, Same `no`)
refuses every `m` on another candidate (C137). So the line can never again be matched to
the entry the user booked. Only `a` would remain:
- it is a create;
- on a multi-currency source, `apply` step 3 checks it against the set its review showed
  and queues it on any difference (`0005:1750-1755`).

(A) also has a second effect:
- **When it applies.** A `pending` row whose rebind was withdrawn, and whose orphan the
  withdrawal restored (C139), if the writer leaves `match_source` `rebound`. That is the
  left-open item, `v1.md:1685-1693`.
- **What happens.** Such a row could never be rebound again: Same is `no` on `pending`,
  so every `m` is "a different candidate".

**Diff sketch of (A)**, if you prefer it:
- split row `:755` into:
  - `search`, `chosen` → record the rebind;
  - `rebound` → "exit 5: a different candidate under a rebound row ([§8.2])", cases
    C137 and C140;
- C140's last result → exit 5;
- rewrite Open question 26 to state the literal reading and the dead end.

Size: +1 table row, 1 case edit, 1 Open question rewritten. (T) and (K) are unaffected:
none of the brief's 11 pins names Orphaned `yes` with Offer `orphan`, Match `rebound` and
`match`.

**The changes.**
- **Row `v1.md:755`.** It adds: "On a `rebound` row, orphaned again, this rebinds it
  again: [§8.2] gives "A different candidate under a rebound row aborts the parse" within
  its rule for an `m` under a row that is not orphaned (C137), and resolves an orphaned
  row by `m` on one candidate line (*Open questions*)".
- **Open question 26 (`v1.md:1594-1610`)**, rewritten:
  - the reading, and the two ways a rebound row is orphaned again (an edit of the rebound
    entry, C140; or a withdrawal that restores the orphan);
  - "[§8.2] can be read both ways for such a row";
  - three reasons, each with its 0005 quote, cited by anchor;
  - what `human_correction` holds after the new rebind: "the former `matched_entry` …
    as every rebind does";
  - "A 0005 amendment can say which reading holds".
- **C140's last variant (`v1.md:1442`).** Adds "with `human_correction` keeping R's
  identity", so the effect of a second rebind can be checked. This keeps human decision 3:
  it states only what 0005 says the column holds, the old `matched_entry`
  (`0005:1453-1454`).

### 2.3 Item 3 (T5): G3 and a typed-over `a` that changes no search

**The finding.** v5's G3 said "G3 does not reach … a typed-over `a` (C128, C129)". But
G3's condition is Edited `no`, and some type-overs leave Edited `no`:
- the Edited column (`v1.md:713-715`) and R3 (`main:619-620` = `v1.md:631-632`) say that
  an account typed over between two accounts that are not the user's own "changes no
  search, and `a` is recorded as usual";
- so such an `a` has Edited `no`, and G3 does reach it.

C129 showed only a type-over to the user's own account, which is Edited `yes`.

**The changes**, following "a typed-over `a` (Edited=yes) is not refused":
- **G3 (`v1.md:832-836`).** It now exempts "an `a` with Edited `yes`, whose typed-over
  account or split posting changes the row's searches (C129)". It adds that an
  expense-to-expense type-over "changes no search (R3): Edited is `no`, and G3 judges
  that `a` like any other (C129)".
- **C129 (`v1.md:1431`)** gets a second variant: the same F4 `a`, typed over to
  `Ausgaben:Haushalt` instead, "an expense account open on the row's date". The expected
  result is exit 5 (G3), as for C127. The first variant now says Edited `yes`, "which G3
  does not reach".

**Why the new variant is exit 5 and not "accepted":**
- **R3.** R3 records it "as usual" (`main:619-620`). The usual `a` on F4's `b8d1c4` is
  C127's, which G3 refuses.
- **(O) and R3 together.** Suppose Edited meant any type-over. Then the Edited `yes` rows
  (`:743-744`) would queue an expense-to-expense edit with no approval. That contradicts
  R3's "recorded as usual" and breaks (O): "The table agrees with every unamended #198
  rule".
- **The brief.** Its G3 item reads "limited to `pending`/`approved` with `Edited = no`
  … a typed-over create [is] not exit 5 (R3 "refuses no file")". "Refuses no file" is
  R3's typed-over rule. That rule applies only where the saved postings "give another
  set of these searches" (`main:606-616`). So the brief's "typed-over create" is the
  Edited `yes` one.
- **G3's reason still holds.** The create would clear a `search` match the review did
  not show as proposed, whatever expense account it books to.

`Ausgaben:Haushalt` is already used in E6 (Q', `v1.md:1293`, `:1300`, `:1303`) and in C14. The case
says the account is open on the row's date, so L1 does not fire.

## 3. Test file and evidence

The brief says: "**Test file:** none in the target. This is a docs-only patch, and
C4-verify is UNVERIFIABLE." So no test is shipped. The binding checks are the brief's
harness scripts, run from the harness root. I never edited a checker, a pin, 0005 or 0004.
This iteration's run is appended to `results/issue_203/harness-checks.log`. The appended
part was written by the commands themselves, not copied by hand.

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

I applied `iteration-v3/patch.diff` to `repro-main-v1.md` with `patch -o -` and piped the
result to the checker, so nothing was written:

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

### The three carry-forward items, v5 → v6

These are judgement items, and no harness checker covers them. To show the text changed as
the carry-forward asked, I ran an inline stdlib check (a heredoc on stdin; no file
written). It reads the v5 file (v5's patch applied to `repro-main-v1.md`, piped) and the
worktree file, and tests each item's text:

```
v5=False  v6=True   1 row 740: decide reports
v5=False  v6=True   1 C123: decide reports
v5=False  v6=True   1 C140: decide reports
v5=False  v6=True   1 OQ: conflict+consequence+amendment
v5=False  v6=True   2 row 755: names the 1479 abort
v5=False  v6=True   2 OQ26: cites the not-orphaned rule
v5=False  v6=True   3 C129: Edited-no variant, exit 5 (G3)
v5=False  v6=True   3 G3: exemption is Edited `yes` only
all red on v5 and green on v6
```

This proves only that the text is present. Whether it is right against 0005 is the
human's call (section 2 gives the reasoning).

### Project runner and commit hooks (on the final tree)

Both runs used `PDCA_WORKTREE=…/autobook.pdca-wt ./engine/nox.sh <session>` from the
harness root:
- **`nox -s docs`:** `lint_docs: OK (7 ADR(s) checked)`, 6 tests OK,
  `docs_links: 178 relative links in 44 Markdown files, 0 broken`,
  `adr_index: 7 ADRs, 0 problems`.
- **`nox -s gate`:** "Ran 8 sessions in 49 seconds", every one a success: gate, fmt, lint,
  types, test-3.14 (2141 passed, 1 skipped, 15 deselected), licences-3.14, typos, docs.
  Exit 0. `typos` is installed (`~/.cargo/bin/typos`), and the session ran it.

The target's `.pre-commit-config.yaml` hooks:
- **gitleaks.** `gitleaks stdin --no-banner --redact --ignore-gitleaks-allow`, run on the
  file and on the diff: "no leaks found", exit 0 both times.
- **`forbid-machine-local-files`.** The one touched path does not match its pattern.

Formatting:
- No added prose line is over 80 columns, and no added line has trailing whitespace.
- The only longer added lines are table rows, link definitions and E6's fenced example
  lines. `main` has such lines too.

No commit was made.

## 4. Refuting my own evidence

- **(a) Genuine red? Yes.**
  - With the fix reverted (`main`'s `v1.md`), (T), (I) and (K) exit 1 ("found 0"), and
    (P) prints 8.
  - (K) also exits 1 on the rejected v3 table: 4 pins fail (the decision-7 pin and the
    three retry pins).
  - For this iteration's three items, the v5 → v6 check is red on v5 and green on v6 for
    all 8 assertions.
- **(b) Production path? Yes, as far as a docs patch has one.**
  - The production artifact is the spec file itself. Every check parses the real
    patched `docs/design/specs/review-file/v1.md` in the worktree, not a copy or an
    excerpt.
  - The `main`, v3 and v5 runs parse the bundle's copies, or patches applied to them,
    which `cmp` and `patch` show are exact.
  - Limit (the brief's *Left to judgement*): the checks prove the format, the partition,
    the interim ownership and the 11 pins. They do not prove that each unpinned cell is
    *right* against 0005. Section 8 lists the cells decided by judgement.
- **(c) Fixture includes the fault? Yes.** Each item has a case built on the failing
  element itself:
  - **Item 1:** C123 and C140 drive the pinned cell itself (an orphaned `chosen` claim
    and an orphaned `rebound` claim, saved `?` or omitted).
  - **Item 2:** C140's last variant drives a rebound row whose rebound entry the user
    edited, the exact state `0005:1479` is read against. C137 keeps the not-orphaned
    abort.
  - **Item 3:** C129's new variant is the Edited `no` type-over that v5's G3 wording
    wrongly exempted. It sits beside the Edited `yes` one.

No NEEDS-HUMAN for an external dependency: nothing outside the brief's toolchain (python3,
nox, gitleaks, typos) was needed.

## 5. Amendments, each with its `v1.md` line on `main` (unchanged since iteration 5)

The hunks of `git diff -U0 origin/main` are at these `main` lines (the same as v5):
`41,2` `147,0` `338,5` `356,5` `490,0` `534,0` `579,3` `616,0` `639` `670` `747` `809,3`
`1046,0` `1064,0` `1149,0` `1196,2` `1279,0` `1300,12` `1318,0` `1319,0` `1333`.

**A1: `held_match` in R3's record.**
- `main`: after `:490` (the JSON `"offer"`), after `:534` (the member-table `offer` row),
  and `:579-581` ("None of …").
- Patched: `v1.md:498`, `:543` and `:588-590`.

**A2: R1's row-state bullets and its automatic-match paragraph.**
- `main`: `:338-342` and `:356-360`.
- Patched: `v1.md:343-344` and `:358-367`.
- The legality of a pre-marked `m` is untouched (#204's).

**A4: the *Conventions* sentence.**
- `main`: inserted after `:147`.
- Patched: `v1.md:150-152`.

**A5: every line that names #199.**

| `main` | Patched | What happened |
|---|---|---|
| `:41-42` | `v1.md:41-44` | R6's `unverified` part goes to #205; the interim rows go to #204 and #205 |
| `:360` | inside A2 | replaced by A2 |
| `:639` | R4, `v1.md:651-837` | written |
| `:747` | `v1.md:947-948` | R6's `unverified` part goes to #205 |
| `:809-811` | `v1.md:1010-1013` | the note now names R4's cases; E4 and R6-`unverified` go to #205 |
| `:1196-1197` | `v1.md:1498` | Open question 12 goes to #204 |
| `:1300-1311` | removed | the closed question goes; the new left-open items are at `v1.md:1656-1693` |
| `:1333` | `v1.md:1717-1718` | `[i199]` is replaced by `[i204]` and `[i205]` |

**A6: R3's typed-over rule, exempted.**
- `main`: inserted after `:616`.
- Patched: `v1.md:626-628`.

**A8: R5's *Evidence-only rows*.**
- `main`: `:670`.
- Patched: `v1.md:868-870`.

The other hunks are pure insertions:
- E6 (`1046,0` → `v1.md:1249-1312`);
- C13 and C14 (`1064,0` → `:1331-1332`);
- C116–C149 (`1149,0` → `:1418-1451`);
- Open questions 24–28 (`1279,0` → `:1581-1635`);
- `[s93]` (`:1701`) and `[s104]` (`:1703`).

No other text of R1, R2, R3, R5, R6-FX/no-create, *Conventions* or C1–C115 changed.
`docs/design/specs/README.md` is unchanged: the status stays `draft`.

## 6. S1 and L items: where each lives, and its case

The table rows are `v1.md:736-785`. Their positions are the same as in v5, because
this iteration's table edits are within rows.

| Item | Where | Cases |
|---|---|---|
| Stage 1, and `held_match` for every `search` match | R1 `v1.md:358-367`; R3 `:498`, `:543`, `:588-590`; decoding table `:676-683` | C116 (the record); C117 (the pre-marked `a` decodes as a confirm, and `apply --from` reads it the same way); C127 and C128 (`held_match` `null`) |
| K1 | `v1.md:685-689`; exit-5 rows `:766-767` (decided) and `:770`, `:779-780` (interim) | C118; C13 and C14 on the interim rows |
| K2 | G2 `v1.md:821-823`; rows `:746`, `:750`, and `:747`'s `skipped`/`rejected` part | C119 and C143 (accepted), C120 (exit 5), C147 |
| (c), `match`/`create`/`confirm`/`skip` | row `:754` | C121, C133, C140 |
| (c), `reject` | row `:762` | C122, C131, C140 |
| (c), `keep`/`omitted` | row `:740`, now with `decide`'s report; Open question 28 | C123, C140 |
| (d) and A4 | *Conventions* `v1.md:150-152`; R1's pointer `:343-344`; *Order of the checks* `:657-670` | every stage-2 exit 5 (C121, C124, C127, C133, C136, C142, C145) |
| (b), the same rebind seen again | row `:750` (with G2's re-check) | C136, C147 |
| Withdrawal | row `:738`; row `:739` (an orphaned `search` match kept) | C125, C126, C134, C139, C149; C134 |
| An evidence-only file replayed (no G4; A8) | R5 `v1.md:868-870`; decided by rows `:738` and `:761` | C149 |
| G2 | `v1.md:807-825` | C120, C124, C125, C136, C139; C130's second part |
| G3 | `v1.md:826-837`; its pointer to `apply`'s re-search is `:836-837` | C127 (exit 5); C128 (the intended two-save path); C129, first variant (Edited `yes`, not reached) and second variant (Edited `no`, exit 5) |
| Decision 7 (the orphan has gone) | row `:748` | C130, which names the exemption: a line of a multi-currency source account |
| v5 decision 3 | row `:747` | C132 |
| v5 decision 9 | row `:754` | C133 |
| A re-orphaned rebind (this iteration's item 2) | row `:755`; Open question 26 `:1594-1610` | C140's last variant; C137 for the not-orphaned abort (row `:751`) |
| L1 | `v1.md:791-799`; the table's `create` rows `:741-742` | C142: first variant is the brief's reviewer case (exit 5); second is the untouched trade clearing destination (queued, `pending`, no approval) |
| L2 | `v1.md:800-803` | C145 (`applied`, C108-style: the brief's reviewer case); C148 (`pending`) |
| Precedence (Pr) | `v1.md:657-670`; the Open question at `:1656-1667` | — |
| Interim rows | `v1.md:768-785`; the Open question at `:1668-1684` | C13 (`unverified`); C14 (`applied`, and the seeded `approved` + `repaired` row); C118 on the three K1 interim rows |

The precedence sources, cited in the spec by anchor only:
- `0005:1631-1637` (`apply`'s order);
- `0005:1679-1680` (`decide` takes the lock and refuses while a journal exists);
- `0005:2672-2701` (the two checks of the handed-back file);
- `0005:1644-1646` (a row "not in that review at all").

**The pins and the rows they land on:**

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

## 7. Rubric self-review (re-read against this iteration's diff)

- **Money.** There is no arithmetic. The C129 variant adds no amount.
- **Ledger writes and failure granularity.**
  - A file is either recorded in one staging transaction or exits 5 with nothing
    recorded.
  - Item 1's report is output only: the cell stays a staging `no-op`.
  - Item 3's new exit 5 is G3's existing whole-file refusal, which applies only where
    G3 already applies.
- **Idempotency.**
  - A saved file still decodes the same way every time.
  - Item 2 leaves a rebind's `human_correction` as 0005 defines it, the old
    `matched_entry`. So a withdrawal restores exactly the claim that was orphaned when
    the rebind was recorded.
- **Double-booking.**
  - Item 3 closes a gap. Without it, the G3 wording could be read as letting an
    expense-to-expense type-over create over a `search` match the review did not show.
    It now cannot.
  - Item 2's re-rebind still goes through G2: unique resolution, the fingerprint, and no
    other claim.
- **Abstention erosion.** Nothing guesses. Item 1 is a conflict that 0005 itself
  contains. The spec does not resolve it silently: it states it as an Open question,
  with the candidate amendment.
- **Privacy.** The fixtures are synthetic: `Ausgaben:Haushalt` is an invented account
  already in E6. No IBAN and no real memo.
- **Licence.** No dependency was added.
- **Deferrals.** There are no new issue numbers. The 0005 conflict and the reading go to
  "a 0005 amendment", as in Open questions 23–27.
- **DCO.** No commit was made.

## 8. Flags for sign-off

New this iteration:
1. **The consequence sentence of Open question 28** (`v1.md:1628-1632`) follows the
   carry-forward's words. Under §10.3's batch rule it needs a file that marks the row
   again, and the candidate amendment does not stop that path (section 2.1).
2. **Item 2 was answered by (B), not (A).** Section 2.2 shows (A)'s dead end and gives a
   diff sketch, if you prefer the literal reading.
3. **C140 was also edited**: the report in its first variant, `human_correction` in its
   last. The carry-forward named only C123. Both edits follow from items 1 and 2 on the
   same rows.

Still standing from earlier iterations (line numbers updated):

4. **G3's pointer to the two-save path** (`v1.md:836-837`) is neutral: "`apply` checks
   every create again before it books it".
   - `0005:1750-1755` binds a create approved over shown candidates to the set it
     showed, so `apply` may book C128's create over P and its copy.
   - Please confirm decision 6 with that in mind.
5. **`s` on an `unverified` row is an interim no-op** (`v1.md:769`), as 0005 states
   (`0005:1649-1650`).
6. **K1 cells are labelled `exit 5`, not `unreachable`** (`v1.md:766-767`, `:770`,
   `:779-780`).
7. **Same `yes` on a `pending` row is spelled out as `unreachable` only at `:752` and
   `:757`.** The Same column's definition (`v1.md:706-712`) covers the rest.
8. **A `pending` row whose match is `rebound`, after a withdrawal** (`v1.md:1685-1693`):
   - while not orphaned, `m` exits 5 (`:751`), and so do `a` and `s` (`:753`);
   - once orphaned again, `m` under an orphan review rebinds it (`:755`, item 2).
9. **`approved` + `repaired` + `keep`/`omitted` is an interim no-op** (`:784`). It is
   reachable only by seeding (C14).
10. **A typed-over `a` on a `skipped`/`rejected` row clears its match** (`:744`; Open
    question 27).
11. **L1's queue is read as "the create, but `pending`"** (`:741-742`; Open question 27).
12. **C13's F6 is given the offer `full`**, from *Conventions*, item 4.

## 9. Not addressed, by the narrow instruction

- **v5 Check's C5 finding** ("the `omitted` outcomes without a caller") is not in the
  carry-forward's list, so I left it. For the human: the text already gives omitted
  rows a caller.
  - Stage 1 (`v1.md:672-674`) and stage 2 (`:691-693`) both act on "each row the review
    lists", meaning the review record's rows.
  - `omitted` is defined as "the file does not list the row" (`:679`).
  - So an omitted row is decoded and judged.
- **Held for the human, as before** (`deferred-findings.json`): C1 prior art, and the
  adversary's two `[human]` findings, both unchanged:
  - L1's "left out" read as a state change (Open question 27);
  - the `match_source` a withdrawn rebind leaves (the left-open item).

## 10. STOP discipline and filesystem

- Nothing was pushed, no PR was opened, and nothing was marked ready.
- **Edits:**
  - the worktree's `v1.md`;
  - in the bundle: `patch.diff` and `build-notes.md`, plus the appended iteration-6
    section of `harness-checks.log`;
  - no checker, pin, 0005 or 0004.
- **Slip, disclosed.** The `nox -s gate` run redirected its output to
  `/tmp/pdca-nox-gate-unused.log`, which is outside the two allowed roots.
  - It holds only that gate's console output (the session list and the test summary
    quoted in section 3). Nothing secret.
  - I did not remove it: cleanup is the harness's.
- **The brief's heads-up for #204** (`brief.md:267-270`) still holds. A `match` on an
  orphaned `applied` row is refused here (`v1.md:781`, interim exit 5). This brief pins
  only Orphaned `no`.
