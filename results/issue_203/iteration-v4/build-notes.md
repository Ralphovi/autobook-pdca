# Build notes: issue_203, review-file R4 decide table (Do)

Target: Ralphovi/autobook @ `main` (worktree `autobook.pdca-wt`, HEAD `d67b8f3` =
`origin/main`). One file changed: `docs/design/specs/review-file/v1.md`, +371 / −36,
1333 → 1668 lines. `patch.diff` is `git diff origin/main` of that file. Its sha256
matches the live diff, and it reverse-applies cleanly.

Line references:
- **`main:N`** is a line of `v1.md` on `origin/main`. That file is byte-identical to
  `results/issue_203/repro-main-v1.md` (checked with `cmp`).
- **`v1.md:N`** is a line of the patched file.
- **`0005:N`** is a line of `docs/design/proposals/draft/0005-beancount-ledger.md` in the
  worktree, which is identical to `main`. I did not use `results/issue_203/sources/`,
  because that copy predates a50c2bc. Every 0005 line cited below was re-read against the
  file.

## 1. What the patch does

- **R4.** It used to be the placeholder `main:639`; it is now `v1.md:646-822`:
  - the intro (`:648-652`);
  - *Order of the checks* (Pr, `:654-666`);
  - *Stage 1*: the decoding table `:672-679` and K1 `:681-685`;
  - *Stage 2*: the columns `:687-718`, "the approval" `:720-723`, and the note that the
    pause is not a column `:725-728`;
  - **the decide table** `:730-781`: 50 rows, 32 decided (`:732-763`) and 18 interim
    (`:764-781`);
  - *Live checks* L1 `:786-793` and L2 `:794-797`;
  - *File-level rules* G2 `:801-814`, with K2 at `:810-812`, and G3 `:815-822`.
- **The amendments** A1, A2, A4, A5, A6 and A8 (section 4).
- **Example E6** (`v1.md:1234-1295`): three review files, F1, F2 and F3, with new
  synthetic IDs and ULIDs.
- **Cases** C13 and C14 (`v1.md:1315-1316`), and C116–C149 (`v1.md:1402-1435`).
  Every case is an insertion; no existing case changed.
- **Open questions:**
  - item 12 now ends "[#204][i204] takes it." (`v1.md:1482`);
  - new items 24–27 (`v1.md:1565-1586`);
  - three new "left open" items: the order of the checks (`:1607-1618`), the interim
    cells (`:1619-1635`), and the `match_source` a withdrawn rebind leaves
    (`:1636-1644`);
  - the closed item `main:1300-1311` is removed.
- **Link definitions:** `[s93]` (0005 §9.3) is added at `v1.md:1652`. `[i199]` is
  replaced by `[i204]` and `[i205]` (`v1.md:1667-1668`).

`docs/design/specs/README.md` is not changed: the status stays `draft`.

## 2. Test file and the evidence

The brief says: "**Test file:** none in the target. This is a docs-only patch, and
C4-verify is UNVERIFIABLE." So no test is shipped. The binding checks are the brief's
harness scripts, run from the harness root. They are pasted below, red and then green.
I never edited a checker, a pin, 0005 or 0004.

### Red on `main` (`results/issue_203/repro-main-v1.md`, `cmp`-identical to `origin/main`)

```
== (T)  python3 -I results/issue_199/check-decision-table.py results/issue_203/repro-main-v1.md
FAIL: expected exactly one table with header Status | Match | Orphaned | Offer | Decision | Same | Edited | Outcome | Cases, found 0
exit=1
== (I)  python3 -I results/issue_199/check-table-ownership.py --interim results/issue_203/repro-main-v1.md --own Status=unverified,applied --own Match=repaired
FAIL: results/issue_203/repro-main-v1.md: expected exactly one decide table, found 0
exit=1
== (K)  python3 -I results/issue_203/check-pinned-cells.py --pins-from results/issue_203/brief.md results/issue_203/repro-main-v1.md
FAIL: expected exactly one decide table, found 0
exit=1
== (P)  grep -c "#199\|i199"  → 8      (#204|i204 → 0, #205|i205 → 0)
== (8)  (green-only)  11 fragments, 0 unresolved   exit=0
```

### Green on the final patched tree (`T=../autobook.pdca-wt/docs/design/specs/review-file/v1.md`)

```
== (T)
50 rows, 3360 cells: 0 uncovered, 0 with more than one outcome
exit=0
== (I)
interim: 3360 cells, 1568 deferred to later children, 0 problems
exit=0
== (K)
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
== (P)
#199|i199: 0  #204|i204: 17  #205|i205: 8
== (8)  python3 -I results/issue_198/check-0005-anchors.py $T ../autobook.pdca-wt/docs/design/proposals/draft/0005-beancount-ledger.md
12 fragments, 0 unresolved
exit=0
```

I checked the 1568 deferred cells by hand:
- 2 statuses (`unverified`, `applied`) × 5 Match values × 112 = 1120;
- 4 statuses × `repaired` × 112 = 448;
- total 1568.

The patch introduces no new deferral issue. `#129` (the writer part) and `#197` were
already linked in the file.

### Project runner and commit hooks (all on the final tree)

All sessions ran as `PDCA_WORKTREE=…/autobook.pdca-wt ./engine/nox.sh <session>` from the
harness root.

- `nox -s gate`:
  ```
  Ran 8 sessions in 50 seconds:
  * gate: success
  * fmt: success
  * lint: success
  * types: success
  * test-3.14: success, took 41 seconds
  * licences-3.14: success
  * typos: success
  * docs: success
  ```
  Pipeline exit 0.
- `nox -s docs`:
  ```
  lint_docs: OK (7 ADR(s) checked)
  Ran 6 tests … OK
  docs_links: 177 relative links in 44 Markdown files, 0 broken
  adr_index: 7 ADRs, 0 problems
  ```
- The target's pre-commit hooks (`.pre-commit-config.yaml`):
  - `gitleaks stdin --no-banner --redact --ignore-gitleaks-allow`, on the file and on the
    diff: "no leaks found" both times.
  - `forbid-machine-local-files`: the one touched path does not match its pattern.
- No prose line I added is over 80 columns. The only longer added lines are table rows,
  link definitions, and E6's fenced example lines; `main` has 61 such fenced lines over
  80, so E6 follows the existing style.

No commit was made.

## 3. Refuting my own evidence

- **(a) Genuine red? Yes.** With the fix reverted (`main`'s `v1.md`):
  - (T), (I) and (K) exit 1 ("found 0");
  - (P) prints 8.

  Output above. `repro-main-v1.md` was first confirmed byte-identical to
  `git show origin/main:docs/design/specs/review-file/v1.md`.
- **(b) Production path? Yes, as far as a docs patch has one.** The production artifact is
  the spec file itself. Every check parses the real patched
  `docs/design/specs/review-file/v1.md` in the worktree, not a copy or an excerpt.

  Limit (the brief's *Left to judgement*): the checks prove the format, the partition
  (all 3360 cells), the interim ownership, and the 11 pins. They do not prove that each
  unpinned cell is *right* against 0005. Section 6 lists the cells I decided by judgement.
- **(c) Fixture includes the fault? Yes.**
  - The pins name exactly the cells v3 got wrong: the decision-5 retries and the
    decision-7 orphan-gone row.
  - E6 and its cases include each failing element a rule exists for:
    - an orphaned `search` claim (F2: C118, C131; F1 after an edit of P: C134);
    - an orphaned `chosen` claim (F3: C130, C135);
    - a rebound entry orphaned again (C140);
    - an identical copy of a matched entry (C124, C127);
    - a released claim taken by another row in between (C120);
    - a restore conflict (C139);
    - a closed account typed over (C142);
    - a second candidate booked after the review (C124's P2);
    - applied rows whose entry was edited (C14, C145).

No NEEDS-HUMAN for an external dependency: nothing outside the brief's toolchain
(python3, nox, gitleaks) was needed.

## 4. Amendments, each with its `v1.md` line on `main`

Every hunk of `git diff -U0 origin/main` is accounted for below. The hunks are at
`main` lines `41,2` `147,0` `338,5` `356,5` `490,0` `534,0` `579,3` `616,0` `639`
`670` `747` `809,3` `1046,0` `1064,0` `1149,0` `1196,2` `1279,0` `1300,12` `1318,0`
`1333`.

| Id | `main` line(s) | Patched line(s) | What |
|---|---|---|---|
| A1 | after `main:490` (JSON `"offer"`), after `main:534` (member-table `offer` row), `main:579-581` ("None of …") | `v1.md:495`, `:540`, `:585-587` | `"held_match": null` is added to the example. The member row is `null` or `{"line": …, "match_source": "search"}` only, and says when it is `null`. `held_match` joins the "written once, never changed" sentence |
| A2 | `main:338-342` (two row-state abort bullets), `main:356-360` (the closing sentence of the automatic-trade-match paragraph `main:350-360`) | `v1.md:343-344`, `:358-364` | the bullets become one pointer to stage 2. The line is named by `held_match`, never by the live `matched_entry`. `held_match` is required for **every** `search` match, so an ordinary pre-marked `a` decodes as a confirm (C116, C117). The "`decide`, then `apply --from`" sentence moved to R4 (`v1.md:665-666`). The pre-mark `m` legality is untouched (#204) |
| A4 | inserted after `main:147` (end of the *Abort* convention, `main:146-147`) | `v1.md:150-152` | the one *Conventions* sentence on stage 1 and stage 2 |
| A5 | the 8 `#199` lines: `main:41-42`, `:360`, `:639`, `:747`, `:809-811`, `:1196-1197`, `:1300-1311`, `:1333` | `v1.md:41-44`; A2's `:358-364`; R4 `:646-822`; `:932-933`; `:995-998`; `:1482`; removed (left-open items `:1607-1644` follow it in the same hunk); `:1667-1668` | Scope: R6's `unverified` part goes to #205, the interim rows to #204/#205. R1: replaced by A2. R4: written. R6-`unverified`: #205. *Conformance*: R4's cases named; E4 and R6-unverified to #205; the gaps C24–C34 and C44–C48 named. Open question 12 goes to #204. The closed Open question is removed. `[i199]` becomes `[i204]` and `[i205]` |
| A6 | inserted after `main:616`; a pure insertion, `main:617-618` byte-identical | `v1.md:623-625` | R3's typed-over rule does not apply to `unverified`/`applied` rows, nor to `pending`/`approved` rows with a rebind or an orphaned claim when `decide` runs: R4 decides those. For the rest, the table defers to R3 (rows `:739-740`) |
| A8 | `main:670` (the sentence `main:668-670` "both leave the row `rejected`") | `v1.md:853-855` | limited to a row still `rejected` when `decide` runs: R4 decides a row another file has decided since. `main:669` and `:671` unchanged |

The other hunks are pure insertions:
- E6 (`1046,0`);
- C13 and C14 (`1064,0`);
- C116–C149 (`1149,0`);
- Open questions 24–27 (`1279,0`);
- `[s93]` (`1318,0`).

No other text of R1, R2, R3, R5, R6-FX/no-create, *Conventions* or C1–C115 changed.

## 5. S1 and L items: table line or rule, and case

Rows are `v1.md:732-781`; each line below is one row or one rule.

- **Stage 1 and `held_match` for every `search` match**
  - Where: R1 `:358-364`; R3 `:495`, `:540`, `:585-587`; decoding table `:672-679`.
  - Cases: C116 (the record), C117 (F1's pre-marked `a` decodes as a confirm;
    `apply --from` reads it the same way).
- **K1** (`a`/`s`/`u` under the offer `orphan`)
  - Where: `:681-685`; cells in rows `:762`, `:763` (decided) and `:766`, `:775`,
    `:776` (interim), all exit 5 (K1).
  - Cases: C118; C13 and C14 for the interim rows.
- **K2**
  - Where: G2's sentence `:810-812`. Rows: `:742` (S/R confirm, "the claim taken again
    (K2)"), `:746` (same rebind, "a released claim taken again (K2)"), `:743`'s S/R part
    (through G2, as is every `match`).
  - Cases: C119 and C143 (accepted), C120 (exit 5: retaken claim held by another row),
    C147.
- **(c)**, `approved` and orphaned under `other`:
  - `match`/`create`/`confirm`/`skip` → exit 5: row `:750`, cases C121, C133, C140.
  - `reject` → record: row `:758`, cases C122, C131, C140.
  - `keep`/`omitted` → no-op: row `:736`, cases C123, C140.
- **(d) / A4**
  - Where: *Conventions* `:150-152`; R1's pointer `:343-344`; Pr `:654-666`.
  - Cases: every stage-2 exit-5 case (C121, C124, C127, C133, C142, C145).
- **(b)**, the same rebind seen again: row `:746`; cases C136, C147.
- **Withdrawal** ([§10.3])
  - Row `:734`: chosen cleared, no orphan; rebound restores from `human_correction`
    (G2 counts it); search kept. Cases C125, C126, C134, C139, C149.
  - Row `:735`: orphaned `search` kept. Case C134.
- **Evidence-only replay** (no G4; A8)
  - Where: R5 `:853-855`; decided per row by `:734` (keep/omitted on `approved`) and
    `:757` (`x`).
  - Case: C149.
- **G2**
  - Where: `:801-814`. Releases, takes and restores are counted together; for a restore
    it checks only "claimed by no other row". The one-candidate condition is left to
    `apply` (`:812-814`).
  - Cases: C120, C124, C125, C139, and C130's second part (Q' no longer exists).
- **G3**
  - Where: `:815-822`.
  - Cases: C127 (exit 5), C128 (the two-save path, intended), C129 (typed-over, not
    reached).
- **Decision 7**, a `chosen` match whose orphan has gone: row `:744`; case C130, which
  names the exemption (a line of a multi-currency source account).
- **v5 decision 3:** row `:743`; case C132.
- **v5 decision 9:** row `:750`; case C133.
- **L1**, a created row's accounts
  - Where: `:786-793`.
  - Case: C142. That is the brief's case (F1, `a` on `c9e2d5` typed over to
    `Ausgaben:Vereine`, closed 2026-09-30), plus the untouched trade-clearing variant,
    which is only queued.
- **L2**, `u` on an orphaned row, judged live for every status
  - Where: `:794-797`.
  - Cases: C145 (`applied`, the C108 style, the brief's case), C148 (`pending`).
- **Pr**
  - Where: `:654-666`; Open question `:1607-1618`.
  - The spec cites 0005 by anchor only. The 0005 sources:
    - `0005:1631-1634` (`apply`'s order);
    - `0005:1679` (`decide` takes the lock and refuses while a journal exists);
    - `0005:2672-2693` (the two file checks);
    - `0005:1645` (a row "not in that review at all").
- **Interim rows**
  - Where: `:764-781`; Open question `:1619-1635`.
  - Cases: C13 (`unverified`), C14 (`applied`, and the seeded `approved` + `repaired` row).

**The pins** map to the table rows as follows:

| Pin | Row |
|---|---|
| v5 decision 3 | `:743` |
| v5 decision 9 | `:750` |
| (c) `match` | `:750` |
| (c) other decisions | `:750` |
| (c) `reject` | `:758` |
| (c) withdrawal | `:736` |
| decision 7 | `:744` |
| decision 2 | `:734` |
| retry, create | `:768` |
| retry, confirm | `:769` |
| retry, match | `:770` |

## 6. Decisions, alternatives, and flags for sign-off

### Changes made in the final self-review (after the first full green run)

1. **A6 made a pure insertion.** A6 had been joined onto `main:617` into one 130-column
   line. Now A6 ends at "R4 decides those rows." (`v1.md:625`), and `main:617-618` follow
   byte-identical. The diff shows R3 gaining three lines and losing none, so (C) can be
   checked at a glance.
   - Cost: +1 line in the file. Every later line moved by one; all numbers here are
     after that move.
2. **Re-flowed my own paragraphs to ≤80 columns.**
   - Pr (`:654-666`): a 99-column line; still 7 lines.
   - The interim Open question (`:1632-1635`): a ragged short line; one line fewer.

   No words changed.
3. **Row `:752` no longer names `pending`.**
   - The problem: it named `pending, approved` with Same `yes` → exit 5. But *Same* is
     `no` on every `pending` row (`:705-707`), so those cells are unreachable, and row
     `:748` already labels the analogous `pending` cells `unreachable`. So the table
     contradicted its own column definition.
   - The fix: `:752` is now `approved` only (exit 5; C140 is an `approved` row). The new
     row `:753` gives `pending | search, chosen, rebound | yes | orphan | match | yes`
     → unreachable. The table went from 49 to 50 rows. (T), (I) and (K) were re-run
     green.
   - Rejected alternatives:
     - Widening `:748` to cover these cells: its rectangle would then take in
       `pending | search | no | other | match | yes` and the like, overlapping rows
       `:743-745` and `:750`, which (T) rejects.
     - Widening the reading sentence to cover every row naming `pending`: 0 rows, but
       `:752` would keep printing "exit 5" on cells a sentence elsewhere makes
       unreachable.

### Flags: please judge these

1. **The two-save pointer (G3, decision 6) versus `0005:1750-1755`.** The brief asks R4 to
   point to §10.3 step 3, "where `apply` … queues it if the entry the user booked is a
   candidate (0005:1746-1750)". But `0005:1750-1755` goes on: "a create the user approved
   over the candidates its review showed (§18.1) … is checked against exactly the
   claim-blind set its review showed … instead, and any difference queues it".

   In C128 the review showed P and its copy, so `apply` may **book** that create, not
   queue it. "`apply` queues it" would contradict 0005, so the pointer is neutral:
   `v1.md:821-822`, "`apply` checks every create again before it books it ([§10.3][s103]
   step 3)". C128 states only `decide`'s result. Please confirm decision 6 holds now that
   the path can end in a booked create over P plus the copy.
2. **`s` on an `unverified` row → `no-op — interim` (`:765`), not `exit 5 — interim`.**
   The brief's "Concretely" list sends every interim cell except keep/omitted, the retry
   and non-approved `repaired` to exit 5. But its governing sentence says an interim row
   "carries the outcome 0005 … already states … Only where neither states one does it
   fall back to `exit 5`". 0005 states it at `0005:1649-1650`: "an `s` there is a no-op
   that keeps the row's state and claim".

   I followed the governing sentence, as decision 5 did for the retries.
   - Cost: +2 rows (`:765`, and `:766` for K1 under `orphan`). Otherwise `skip` would
     simply join `:767`.
   - If you prefer the literal list: delete `:765-766` and add `skip` to `:767`. (I)
     stays green either way.
3. **K1 cells are labelled `exit 5` (K1), not `unreachable`** (`:762-763`, `:766`,
   `:775-776`). Stage 2 never meets them, but the user sees exit 5, and the brief's
   interim rule asks for `exit 5 — interim` there; the decided cells use the same label.

   The applied K1 rows (`:775-776`) stay separate from the retry no-ops (`:768-769`,
   Offer `other`). Otherwise those 4 cells, where stage 1 has already aborted, would read
   "no-op". Cost: +2 rows.
4. **`Same` on `pending`.** The *Same* column says "a table row that names `pending` with
   `any` meets `pending` only with `no`" (`:705-707`). Only `:748` and `:753` are
   explicit `unreachable` rows for `pending` with Same `yes`: they pair with `:746` and
   `:752`, which name Same `yes` and exclude `pending`.

   The global alternative is one `unreachable` row for `pending` × Same `yes`. Every row
   that names `pending` with Same `any` for a decision other than keep/omitted would have
   to split: `:737`, `:739`, `:741`, `:743`, `:744`, `:745`, `:749`, `:750`, `:754`,
   `:757`, `:758`, `:761`, `:762`, `:763`. That is 14 splits, plus 1 global row, minus
   `:748` and `:753`: 50 → 63 rows.
5. **A `pending` row whose `match_source` is `rebound`** exists only after a withdrawn
   rebind, if 0005 leaves `rebound` there (left open, `:1636-1644`).
   - Where the restored entry has come back (Orphaned `no`), `m` exits 5 (`:747`): no `m`
     on a `pending` row is "the recorded choice".
   - `a`/`s` exit 5 (`:749`).

   I read §8.2's "same rebind seen again" as speaking of a row `decide` left `approved`.
6. **`approved` + `repaired` + `keep`/`omitted` → `no-op — interim`** (`:780`). This
   follows the brief's first interim bullet. But §10.3's implicit withdrawal would
   literally return an `approved` row to `pending`; the interim Open question says the
   no-op defers that (`:1631-1633`). This revision records no repair (`:777` is exit 5),
   so the state is reachable only by seeding (C14).
7. **A typed-over `a` on a `skipped`/`rejected` row clears the match the row still
   records** (`:740`, Open question 27 `:1583-1586`), so the row takes no claim back
   without G2. R3 and §7 say only "queued with the edit".
8. **The scoped reading of "a different candidate under a rebound row aborts"**
   (Open question 26, `:1578-1582`; `:747` versus `:751`). It applies while the rebound
   claim is not orphaned. An orphaned-again rebound row can be rebound again (C140).
9. **The orphan has gone on a non-`chosen` row → exit 5** (`:745`, Open question 24
   `:1565-1571`). The offer `orphan` does not record whether a §8.2 exemption applies.

   C131 isolates the cell: after `x`, the claim is released and P' still exists, so G2
   would pass. The exit 5 comes from `:745` alone.
10. **`a`/`s` on a rebound row that is not orphaned → exit 5** (`:749`, Open question 25
    `:1572-1577`). R4 does not look at whether the restored entry has come back; the
    user decides such a row with `m` or `x` first (C138).
11. **The asymmetry between `:735` and `:736`.**
    - An `approved` orphaned `search` row is withdrawn to `pending` with its claim kept,
      because a withdrawal does not clear a `search` match.
    - An `approved` orphaned `chosen`/`rebound` row is a no-op, because clearing it would
      drop the orphaned claim.

    The (c) pin fixes `:736`; `:735` follows from §10.3 together with §8.2.
12. **§7's gate re-run is named in L1** (`:791-793`): an untouched row whose gate result
    changed is "left out and reported". It is one clause and a pointer
    (`0005:1155-1157`, `0005:1194-1196`), so the table's `record` cells are not read as
    overriding 0005. It refuses no file, so (O) holds: only G2, G3 and L1/L2 turn an
    outcome into exit 5.

### Alternatives I ruled out

- **Re-using v3's text, IDs or fixtures.** I read the v3 diff only as a reminder of the
  scenarios, never to paste. E6 uses new candidate IDs (`m5e2a7c9f0d14`,
  `m2c8f4a6e1b97`, `m8a1d6c3f5e20`, `m6f0c2e8a4b71`, `m4d9b1f7c3a86`) and new ULIDs
  (`01K0A1…`, `01K0B2…`, `01K0C3…`). Where v3's cells were rejected, I followed the
  brief's decisions:
  - no G4;
  - `human_correction` is not widened;
  - decision 7 → record;
  - the retries → no-op;
  - no fixed order;
  - L1 and L2 are added;
  - the G3 two-save path is intended.
- **Applying G2 only to K2 rows.** The brief's G2 makes "an identical entry added after
  the review" exit 5 in general, and §18.1 runs the chosen-match check at `decide` for
  every choice, together (`0005:3267-3272`). So G2 covers every `match` and `confirm`
  that takes a claim, plus restores (C124).
- **Listing every row in F2 and F3.** I followed E3's style instead: "F2 lists `c9e2d5`
  and `d3f1a8` as F1 does". That saves 6 + 2 example lines.

  One convention makes this safe (`:1294-1295`): "In a file a case saves, a row the case
  does not mark is `?`, except in a file saved as written". Without it, `b8d1c4`'s
  pre-marked `a` would silently confirm it in cases about `c9e2d5`.

## 7. Self-review against the target rubric (AGENTS.md)

- **Money.** No arithmetic. Amounts are display strings in the existing format; no float.
- **Ledger writes / failure granularity.**
  - A file either records in one staging transaction or exits 5 with nothing recorded
    (Pr, L, G2, G3).
  - The per-row queue/left-out outcomes are 0005's own (the L1 pointer).
- **Idempotency.**
  - A saved file decodes the same every time (`held_match`, stage 1).
  - An `applied` retry is a no-op (`:768-770`).
  - The same choice or rebind seen again is the row's approval (`:743`, `:746`).
- **Double-booking.**
  - G2 checks releases, takes and restores together, and refuses identities that resolve
    to two entries.
  - G3 refuses a create that would clear an unshown match.
  - K2 re-takes a released claim only through G2.
  - §10.3 step 3 stays `apply`'s.
- **Abstention erosion.** Nothing guesses: an ambiguous state exits 5 or is queued
  (`:745`, `:750`).
- **Out-of-scope rows.** R6 FX/no-create is untouched; K1 and L2 add refusals only.
- **Privacy.**
  - Every fixture is synthetic: MUSTERMARKT, ZETA MARKT, `Aktiva:Bank:Girokonto` /
    `Waehrungskonto` / `Tagesgeld`, `Ausgaben:*`.
  - No real statements, IBANs or institution names, and the text stays
    institution-neutral.
- **Licence.** No dependency added.
- **Deferrals.** Each reads "… [#204]/[#205]"; no other issue number was introduced.
- **DCO.** No commit was made; that is the `dco` check's job.

## 8. STOP discipline and filesystem

- Nothing pushed, no PR opened, nothing marked ready.
- Edits were made only in the worktree (`v1.md`) and the bundle (`patch.diff`,
  `build-notes.md`). No checker, pin, 0005 or 0004 was edited.
- **Slip, disclosed:** an earlier gate run wrote its log to `/tmp/issue203-gate.log`,
  outside the two allowed roots. I did not remove it (cleanup is the harness's); it holds
  only nox output. The later runs printed to stdout only.
- The brief's heads-up for #204 (`brief.md:267-270`) still holds. #204's K3 retry pins
  name every Orphaned value, but a `match` on an orphaned `applied` row is refused. In
  this patch the R1 bullet the heads-up cites (`main:338-340`) has become the stage-2
  pointer (`v1.md:343-344`), and those cells are interim exit 5 (`:777`). This brief pins
  only Orphaned `no`.
