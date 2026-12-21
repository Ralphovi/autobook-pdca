# Build notes: issue 203, iteration 3 (R4 decide table, decided rows)

One file changed: `docs/design/specs/review-file/v1.md` (+361 / −41). The README
row is unchanged because the status is still `draft`. The patch is docs only,
so the target gets no test and C4-verify reports UNVERIFIABLE, as the brief
expects. The binding checks are the harness scripts. Their full output is
pasted below and also saved to `results/issue_203/harness-checks.log`, a bundle
file the reviewer can read: the round-2 C4 finding was that the outputs were
missing from the review bundle, and this file is withheld from the reviewer.

Line references:

- "main:N" is a line of `v1.md` on `main`. The worktree `HEAD` is `2fc4ad5`, and
  its `v1.md` is `cmp`-identical to `results/issue_203/repro-main-v1.md`.
- "new:N" is a line of the patched file.
- "0005:N" is a line of `docs/design/proposals/draft/0005-beancount-ledger.md`
  on `main`.

## What this iteration changed (the round-2 carry-forward)

I applied the iteration-v2 patch unchanged and then changed only what the
round-2 carry-forward names.

1. **C5: a live orphan with a `u` judgement** (the reviewer's C108
   counterexample).
   - **Failure.** A saved `?` with `u` on F, where the claim was orphaned after
     the review was written. The table row new:745 (`pending`/`search`/
     Orphaned `yes`/Offer `other`/`keep` → no-op) lets R5 record the `u`.
     R5 says `u` "MUST abort: always on an orphaned row" (main:653, new:855, unchanged).
   - **Why stage 1 can't catch it.** Stage 1 sees only the record. Under (d)/A4
     (new:149-151), a rule that needs live state is `decide`'s.
   - **Fix.** G4 now has a second bullet (new:831-835). A `u` on a
     `pending`/`approved` row whose claim is orphaned at `decide` → exit 5.
     This is R5's own outcome, applied with live state, so (O) holds: the
     added sentence restates no table outcome. It only turns the file into
     exit 5, the one override step 4 allows.
   - **Wording.** The table preamble sentence ("a listed row's `u` marks are
     R5's") now ends "with G4's check of the row's live state" (new:739-740).
   - **Case.** C148 has a second variant (new:1433): C108's file saved after
     C108's P is edited → exit 5 (G4). The brief's case numbers C116–C149 are
     all used, and (C) forbids editing C108, so the variant goes into an R4
     case. Row new:745 now lists C148.
2. **G2's "only candidate" clause for a `confirm`** (the adversary's first
   finding). I took the reviewer's alternative: **remove** the clause.
   - G2 (new:809-814) now says explicitly that §10.3 step 3's one-candidate
     condition on a `search` match (0005:1735-1737) is `apply`'s, and that
     `apply` queues the row that fails it (0005:1828). So a candidate booked
     later does not refuse the file.
   - This is iteration 1's second option ("state explicitly that the
     one-candidate check is left to `apply`"). It matches the brief's K2:
     "recorded if the claim is free and the entry still passes". It also
     avoids the rubric's *Failure granularity* class.
   - C124's second variant (new:1409) now reads: accepted, a confirm of P, and
     `apply` queues `b8d1c4`. Row new:752 now lists C124.
   - **The cost.** `decide` can record an approved `search` match that has two
     candidates at that moment. `apply` never books it: step 3 queues it. I
     record this as a judgement call (item 11 below).
3. **G4 against the interim rows** (the adversary's third finding).
   - G4's evidence-only bullet (new:825-830) is limited to rows that are
     `pending`, `approved` or `skipped` at `decide`.
   - A closing line (new:837-838) says that an `unverified` or `applied` row
     belongs to the interim rows. So G4 no longer overrides new:780 (`applied`
     `keep` → `no-op — interim`) or the interim Open question's "only `?` and
     leaving the row out are accepted".
   - The new orphan-`u` bullet is limited to `pending`/`approved` for the same
     reason. A `skipped`/`rejected` row holds no claim (new:784).
   - The interim Open question (new:1617-1618) now says that G4 does not reach
     those rows, and that R5's orphan-`u` refusal for them is decided with
     them (#204/#205).
4. **A claim restored by a withdrawal** (the security review's finding).
   - G2 (new:800-809) now counts the claim that a `rebound` row's withdrawal
     restores (0005:1671-1674) as taken.
   - No other row may claim the restored entry for the source account and
     currency, whether in staging or in the same file. Otherwise → exit 5.
   - Only that collision is checked. The restored entry is normally orphaned,
     so resolution and fingerprint can't be required.
   - The withdrawal term (new:728-729) now says "(G2 checks it)".
   - C139 (new:1424) has two new variants:
     - **two-file:** Q's edit is reverted. F1 saves `m` on R under `c9e2d5`
       (row new:760, the same rebind seen again) and `m` on Q under `d3f1a8`
       (row new:756), and is accepted. Then F3 `?` on `c9e2d5` → exit 5;
     - **one-file:** F1 `?` on `c9e2d5` + `m` on Q under `d3f1a8` → exit 5.
   - I did not use the reviewer's "a review that lists `d3f1a8` but not
     `c9e2d5`". Whether `review-file` lists an `approved` row is not settled
     here, and F1 lists both rows already.
   - Open question 25 (new:1569-1576) records that 0005 says the withdrawal
     "restores the orphaned claim", but not what happens when another row has
     claimed the entry since. The exit 5 is v1's choice.
   - The C147-path variant the reviewer gave (F2 `m` → `x` → `m` → another row
     takes P → F2 `?`) is covered by the same G2 sentence. I added no
     separate case for it, because the brief's case range is full.
5. **C4 evidence**: see `harness-checks.log` and the pasted output below.

Rejected alternatives this round, with costs:

- **Orphan-`u` as a new G5 instead of a G4 bullet.** Same number of lines
  (about 5). It would add a fourth file-level rule name to precedence step 4,
  the step-4 list (new:663) and Open question 27. Folding it into G4 ("R5
  against the row's live state") changes no other line.
- **Orphan-`u` as split table rows.** The table has no "carries `u`" axis, and
  the checker's axes are fixed, so this is not possible without editing the
  checker, which the brief forbids.
- **G2 keeps the one-candidate clause** but only for K2's released-claim rows.
  This is a one-sentence change, but it still contradicts K2's "recorded if the
  claim is free and the entry still passes" for those rows, which is exactly
  the case the adversary cited. Rejected.

## Read this first: judgement calls to confirm

No pin covers these. Items 1–10 carry over from iteration v2. Line numbers are
updated, and items 7 and 10 are amended.

1. **Orphan gone is wider than the pin** (new:762). Every
   `pending`/`approved`/`skipped`/`rejected` row with Match
   `none`/`search`/`chosen` gets exit 5 there. See Open question 26. §8.2
   exempts multi-currency lines (0005:1458-1468), and C130's row is one.
2. **`skipped`/`rejected` + `rebound` + another candidate → exit 5**
   (new:761, 0005:1479).
3. **A later file replaces a skip or a rejection** (K2; Open question 24,
   new:1564).
4. **`pending`/`rebound` is `unreachable`** (new:783).
5. **A withdrawal restores `match_source` too** (Open question 25).
6. **The interim rows refuse §8.2's applied retry and §10.3 step 2's
   drop-and-report** (interim Open question).
7. **G4, evidence-only bullet.** It is outside the brief's listed scope
   (G2/G3 only). This round it is narrowed to `pending`/`approved`/`skipped`.
   Accept G4 or choose another reconciliation, for example Open question 27
   alone and `keep` for such a row.
8. **G3 overrides R2** for a `search` row whose twin makes `held_match` `null`.
9. **Open questions 24–27** go beyond the two the brief lists.
10. **G4 as a whole is a third file-level rule.** This round adds its
    orphan-`u` bullet. That bullet restates R5's own refusal (main:653) with
    live state, so it is the least discretionary part of G4.
11. **New: a `confirm` with two live candidates is recorded** (G2,
    new:809-814; C124). `apply` queues it per row. This was the reviewer's
    fix, and it reverses iteration 2's choice.
12. **New: a restored claim that collides → exit 5** (G2; C139; Open
    question 25). This goes beyond 0005:1671. The alternatives are: let the
    restore happen and leave the double claim to `apply`'s "unclaimed by
    another row" check (0005:1488, :1745); or clear the restored match.

The breadth item from the plan review (5) still needs your sign-off.

I found no pin that is wrong against 0005.

## Amendments (A), by `main` line

| Amendment | main lines | What |
|---|---|---|
| A1 | 526 | `"held_match": null` in the JSON example |
| A1 | 537 | member-table row for `held_match` |
| A1 | 579-581 | written with the review; never changes |
| A2 | 338-342 | the two row-state abort bullets become one pointer to stage 2 |
| A2 | 350-360 | the automatic-match paragraph (`held_match`, every `search` match; new:358) |
| A4 | after 147 | one *Conventions* bullet (new:149-151) |
| A5 | 41-42 | *Scope* (R4 settled here; R6 `unverified` points at #205) |
| A5 | 357-360 | inside the A2 paragraph |
| A5 | 639 | the R4 body |
| A5 | 747 | R6 `unverified` points at #205 |
| A5 | 809-811 | *Conformance* (R4 cases here; R6 `unverified`/E4 point at #205) |
| A5 | 1196 | Open question 12 points at #204 |
| A5 | 1300-1311 | the "proposed automatic trade match" question is removed |
| A5 | 1333 | `[i199]` removed; `[i204]` and `[i205]` added |
| A6 | 598 (rule at 614-617) | the exemption sentence (new:601-603) |

Additions that are not amendments:

- cases C13/C14 and C116–C149;
- example E6 (new:1250);
- Open questions 24–27 and two *Left open* bullets;
- the `[s105]` link.

R5's text (main:641-744, new:843-946) is not edited. G4 refers to it.

## S1 traceability (new line numbers)

| Item | Table line or rule | Case(s) |
|---|---|---|
| stage 1 / `held_match` for every `search` match | R1 paragraph new:358; member row new:539 | C116, C117 |
| K1 (stage 1 aborts `a`, `s`, `u` under `orphan`) → exit 5 | R4 stage 1 text new:680-683 | C118 |
| K2 (re-check of a released claim) → recorded, or exit 5 | G2 new:794-814; rows new:752, 756 | C119 (recorded), C120 (exit 5), C143 |
| (c) `match` → exit 5 | new:767 (`chosen`), new:769 (`rebound`) | C121, C140 |
| (c) other decisions → exit 5 | new:767, new:768 | C121, C138 |
| (c) `reject` → record | new:775, new:776 | C122, C140 |
| (c) withdrawal → no-op | new:749 | C123, C140 |
| (d) / A4 | *Conventions* new:149-151; precedence new:651-674 | (rule) |
| (b) for `approved` rows | new:760 | C136 |
| G2 (one live resolution; the file's choices together; a restored claim) → exit 5 | new:794-814 | C124 (first variant), C125, C139 (new variants) |
| G3 (v5 decision 6) → exit 5 on `pending`/`approved`, Edited `no` | new:815-821 | C127 (exit 5), C128 (skipped/rejected: accepted), C129 (typed over: accepted) |
| orphan gone → exit 5 | new:762 | C130, C131 |
| v5 decision 3 → record `chosen` | new:757 | C132 |
| v5 decision 9 → exit 5 | new:767 | C133 |
| A6 wide | new:601-603; rows new:748-749, 767-769 | C133, C138, C140 |
| G4 (not in S1) → exit 5 | new:822-838 | C149 (evidence-only), C148 (orphan `u`) |

The table is at new:742-789 (46 rows).

## Checks on the patched tree (full output; also in `harness-checks.log`)

Run from the autobook-pdca root, with `T=../autobook.pdca-wt/docs/design/specs/review-file/v1.md`:

```
$ python3 -I results/issue_199/check-decision-table.py $T                  # (T)
46 rows, 3360 cells: 0 uncovered, 0 with more than one outcome
exit 0
$ python3 -I results/issue_199/check-table-ownership.py --interim $T --own Status=unverified,applied --own Match=repaired   # (I)
interim: 3360 cells, 1568 deferred to later children, 0 problems
exit 0
$ python3 -I results/issue_203/check-pinned-cells.py --pins-from results/issue_203/brief.md $T   # (K)
ok   `pin: Status=approved; Match=search; Orphaned=no; Offer=other; Decision=match; Same=yes; Edited=no => record`  (1 cells, 0 wrong)
ok   `pin: Status=approved; Match=search; Orphaned=yes; Offer=other; Decision=confirm,match; Same=yes; Edited=no => exit 5`  (2 cells, 0 wrong)
ok   `pin: Status=approved; Match=chosen,rebound; Orphaned=yes; Offer=other; Decision=match; Edited=no => exit 5`  (4 cells, 0 wrong)
ok   `pin: Status=approved; Match=chosen,rebound; Orphaned=yes; Offer=other; Decision=create,confirm,skip; Edited=no => exit 5`  (12 cells, 0 wrong)
ok   `pin: Status=approved; Match=chosen,rebound; Orphaned=yes; Offer=other; Decision=reject; Edited=no => record`  (4 cells, 0 wrong)
ok   `pin: Status=approved; Match=chosen,rebound; Orphaned=yes; Offer=other; Decision=keep,omitted; Edited=no => no-op`  (8 cells, 0 wrong)
ok   `pin: Status=approved; Match=chosen; Orphaned=no; Offer=orphan; Decision=match; Edited=no => exit 5`  (2 cells, 0 wrong)
7 pins, 0 failing
exit 0
$ grep -c "#199\|i199" $T ; grep -c "#204\|i204" $T ; grep -c "#205\|i205" $T   # (P)
0
3
5
$ python3 -I results/issue_198/check-0005-anchors.py $T ../autobook.pdca-wt/docs/design/proposals/draft/0005-beancount-ledger.md   # (8)
12 fragments, 0 unresolved
exit 0
$ PDCA_WORKTREE=../autobook.pdca-wt ./engine/nox.sh -s gate                  # (6)
gate: success, fmt: success, lint: success, types: success,
test-3.14: success, licences-3.14: success, typos: success, docs: success
docs_links: 177 relative links in 44 Markdown files, 0 broken
  (after the last two text edits, which changed docs text only, I re-ran
   `nox -s docs typos`: both success)
$ git diff --check                → clean
$ gitleaks stdin --no-banner < v1.md → no leaks found
```

The only issue numbers the patch adds are #204 and #205. No other number is
introduced for a deferral.

The target's commit hooks (`.pre-commit-config.yaml`) are the machine-local
file guard and gitleaks (two hooks). Neither flags a docs change, and gitleaks
passes on the file. The target configures no Markdown formatter other than
`nox -s docs`/`typos`, and both pass.

## Refuting my own evidence

- **(a) Genuine red? Yes.**
  - On `main`'s `v1.md` (`results/issue_203/repro-main-v1.md`,
    `cmp`-identical to `HEAD`; the output is in `harness-checks.log`):
    - (T) exits 1, "found 0";
    - (I) exits 1, "expected exactly one decide table, found 0";
    - (K) exits 1, "expected exactly one decide table, found 0";
    - `grep -c` prints 8.
  - **Mutation, this round.** I piped the patched file through `/dev/stdin`
    with the orphan-gone row (new:762) changed to "record the chosen match …".
    (K) exits 1, "7 pins, 1 failing", and lists the two pinned cells. So (K)
    binds the cell that sank v6.
- **(b) Production path? Yes, as far as a spec has one.** Every check reads the
  patched `v1.md` itself. No copy of the table and no stand-in is checked.
- **(c) Fixture includes the fault? Partly.**
  - The pins include the v6 failure cell, and the mutation shows (K) binds it.
  - This round's four fixes are file-level rules and case texts. No checker
    reads them, because the checkers check cells only. They have no mechanical
    red→green:
    - G2 without the one-candidate clause;
    - G2 counting a restored claim as taken;
    - G4 narrowed to non-interim rows;
    - G4's orphan-`u` bullet.
  - I traced each new case variant by hand to its cell and rule:
    - C124's second variant: row new:752 (`skipped`/`search`/`confirm`) → G2
      passes → recorded;
    - C139's two-file variant: rows new:760 and new:756, accepted; then
      new:747 (withdrawal) → G2 restore collision → exit 5;
    - C139's one-file variant: new:747 + new:756 → G2 collision → exit 5;
    - C148's second variant: C9's row is `pending`/`search`, orphaned at
      `decide`, Offer `other`, `keep` → new:745 no-op → G4 orphan-`u` → exit 5;
    - C149: `approved` at `decide` → G4 evidence-only bullet → exit 5.
  - The human should read G2 (new:794-814) and G4 (new:822-838) against 0005
    §8.2 (0005:1441-1489) and §10.3 (0005:1664-1676, :1735-1746).

## Housekeeping

In this round I wrote one scratch copy of the checker output to
`/tmp/harness-checks-203.txt` before I noticed that it is outside the roots I
own. The canonical copy is `results/issue_203/harness-checks.log`. I did not
delete the `/tmp` file: cleanup is the harness's job.

## 0005 citations (`docs/design/proposals/draft/0005-beancount-ledger.md`)

- orphan and pause `:1420-1427`;
- rebind, chosen match, "an `m` under a row that is not orphaned aborts"
  `:1441-1479`:
  - exemptions `:1458-1468`;
  - "A different candidate under a rebound row aborts" `:1479`;
  - a rebound row need not be the only candidate `:1486-1489`;
  - unclaimed by another row at apply and in the read-back `:1488`;
- `x` / `?` on an orphan `:1480-1484`;
- `apply`'s order (parse, then the version gate) `:1631-1634`;
- implicit withdrawal `:1640-1676`:
  - clearing a rebind "restores the orphaned claim" `:1671-1674`;
- `decide`'s lock and journal `:1679`;
- step 2, drop and report of an applied row `:1706-1715`;
- step 3:
  - a `search` match needs exactly one candidate `:1735-1737`;
  - a chosen match is exempt `:1744-1746`;
- "A row that fails is queued" `:1828`;
- §12:
  - handed-back-file checks `:2671-2700`;
  - re-check under the lock, after recovery for `apply` `:2693`;
- staging `:2495-2524`;
- §18 re-proposal keeps a rejection `:2977-2979`;
- §18.1:
  - *One decision per row* `:3354-3362`;
  - a rejected row offered again for its evidence `:3377-3380`.
