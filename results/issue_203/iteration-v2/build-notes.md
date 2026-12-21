# Build notes: issue 203, iteration 2 (R4 decide table, decided rows)

One file changed: `docs/design/specs/review-file/v1.md` (+339 / −41). I did not
edit the README row, because the status is still `draft`. The target gets no test
(the patch is docs only), so C4-verify reports UNVERIFIABLE. The binding checks
are the harness scripts. Their full output is pasted below.

Line references:

- "main:N" is a line of `v1.md` on `main`. The worktree `HEAD` is `2fc4ad5`, and
  its `v1.md` is byte-identical to `results/issue_203/repro-main-v1.md`
  (checked with `cmp`).
- "new:N" is a line of the patched file.
- "0005:N" is a line of `docs/design/proposals/draft/0005-beancount-ledger.md`
  on `main`.

## What this iteration changed (the carry-forward)

This iteration starts from the iteration-v1 patch. That patch passed T/I/K/P/8
and the gate. I applied it and changed only what the carry-forward names:

1. **Precedence step 0 vs the version gate** (C3, and the adversary's first
   finding).
   - Step 0 no longer lists the version gate (new:653-657). It now holds only
     §12's pre-lock checks, the lock, the §12 re-check and the journal refusal.
     It also says that 0005 orders those two for `apply` only (0005:2693) and
     leaves the order open for `decide` (0005:1679).
   - A new paragraph after the list (new:669-674) places the version gate only
     where 0005 does: under the lock, before anything is recorded (0005:1633).
     It says that its place among step 0 and steps 1–4 is open, and that a file
     failing both the gate and another step exits with whichever runs first.
   - The Open question (new:1598-1607) now says exactly that.
   - So a conformance test cannot read exit 3 vs exit 5 out of R4 for the
     "parse error + version bump" file. That is what (Pr) "Restate nothing.
     Where 0005 leaves an order open, add an Open question" asks for.
   - The "nothing is recorded unless" sentence also names the version gate
     (new:676-677).
2. **C140 / T5: a different candidate under an already-rebound row.**
   - The old row `approved`/`search,chosen,rebound`/Orphaned `yes`/Offer
     `orphan`/`match`/Same `no` recorded a rebind. I split it into two rows:
     - `search`, `chosen` → record the rebind (new:763, C135);
     - `rebound` → exit 5 (new:764, C140), citing §8.2's "A different
       candidate under a rebound row aborts the parse" (0005:1479).
   - C140's last branch now reads "exit 5: a different candidate under a
     rebound row".
   - With this change, every `rebound` + `match` + Same `no` cell is exit 5:
     new:760 (`no`), new:764 (`yes`/`orphan`) and new:768 (`yes`/`other`).
3. **G2 and `confirm`** (the adversary's third finding).
   - G2 (new:793-806) now also requires, for a `confirm`, that the row's
     search, run again on the loaded ledger, finds that entry as its only
     candidate. This is what 0005 §10.3 step 3 requires of a `search` match
     (0005:1735-1737).
   - It states that a chosen match or a rebind need not be the only candidate
     (0005:1745-1746, 0005:1486-1489).
   - I added the adversary's failing case as a second variant of C124: `b8d1c4`
     is `skipped`, the user books P2, and F1 is saved as written → exit 5.
   - Rejected alternative: "leave the one-candidate check to `apply`". That
     gives a smaller diff (one sentence either way), but `decide` would then
     record an approved `search` match that picks between two candidates, which
     is the rubric's *Double-booking* class. Refusing at `decide` matches how G2
     already treats a twin identity (C124's first variant).
4. **R5 vs R4 on an evidence-only review** (C5).
   - Failing path: `x` → an evidence-only review F4 is written → an older,
     current full review revives the row → F4 saved `?`. The table withdrew the
     row (`pending`). R5 (main:668-669 = new:853-854) says `?` and `x` there
     "both leave the row `rejected`".
   - The table cannot tell the offer `evidence_only` apart: the checker pins
     Offer to `orphan`/`other`.
   - Fix: a file-level rule **G4** (new:815-820). Where the record holds
     `evidence_only` for a row the file lists, and the row is not `rejected` at
     `decide`, the file is exit 5. This is the one override form precedence
     step 4 allows (exit 5 for the whole file), so (O) holds: R5's outcome is
     only ever reached on a rejected row, where the table agrees with it
     (new:743, new:776).
   - New case C149. The old C149 (withdraw an approved create, C53) moved into
     C126 as two more steps (`a`; `?`), so the `approved`/`none` withdrawal
     cell keeps a case. Open question 27 now records G4 as a choice to
     confirm.
   - **This adds a rule the brief does not list** (Scope names G2 and G3 only).
     I chose it as the smallest change that keeps R5 unamended and makes the
     table agree with it.
   - Alternatives I ruled out:
     - make `rejected` final in R4. That contradicts K2, which names
       `rejected` as re-matchable;
     - amend R5. (C) forbids it;
     - an Open question alone. The reviewer showed it cannot override an
       unamended rule.
   - The adversary's G3 bypass via `x` then `a` is not affected by G4. That
     path stays the human's (deferred finding).
5. **C4 evidence absent from the leaf**: the full checker output is pasted
   below.

I also took one deferred item where a fix only adds wording. The *Interim
cells* Open question (new:1585-1593) now names §10.3 step 2's drop-and-report
of an `a` on an already-`applied` row (0005:1706-1715). It also says whether
`apply --from` runs the table is decided with the `applied` cells. It changes
no cell; the human still decides on the interim exit 5.

## Read this first: judgement calls to confirm

No pin covers these. Items 1–9 carry over from iteration v1 unchanged, except
where noted.

1. **Orphan gone is wider than the pin** (new:761). Every
   `pending`/`approved`/`skipped`/`rejected` row with Match
   `none`/`search`/`chosen` gets exit 5 here. Open question 26. The adversary's
   deferred note applies: §8.2 (0005:1458-1468) exempts multi-currency lines,
   and C130's row is one.
2. **`skipped`/`rejected` + `rebound` + another candidate → exit 5** (new:760,
   0005:1479).
3. **A later file replaces a skip or rejection** (`a`, `s`, `m`; K2). Open
   question 24 is reworded. It no longer claims "no source says a rejection is
   final". It cites §18.1 "leaves the rejection as it is" (0005:3378-3379) and
   §18's "keeps its rejection" on re-proposal (0005:2977-2979), and says that
   neither speaks of an older current review.
4. **`pending`/`rebound` is `unreachable`** (new:782). If #129 lets a rebound
   row go back to `pending` unchanged, this row is wrong.
5. **A withdrawal restores `match_source` too** (Open question 25).
6. **The interim rows refuse §8.2's applied retry and §10.3 step 2's
   drop-and-report** (Open question, widened this round).
7. **R5 and evidence-only.** This is now G4 (above). New this round.
8. **G3 overrides R2** for a `search` row whose twin makes `held_match` `null`.
9. **Open questions 24–27** go beyond the two the brief lists.
10. **G4 is outside the brief's listed scope** (see item 4 of the previous
    section). New this round.

The breadth item from the plan review (5) still needs your sign-off.

I found no pin that is wrong against 0005.

## Amendments (A), by `main` line

| Amendment | main lines | What |
|---|---|---|
| A1 | 526 | `"held_match": null` in the JSON example |
| A1 | 537 | member-table row for `held_match` |
| A1 | 579-581 | written with the review; never changes |
| A2 | 338-342 | the two row-state abort bullets become one pointer to stage 2 |
| A2 | 350-360 | the automatic-match paragraph (`held_match`, every `search` match) |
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
- example E6 (new:1232);
- Open questions 24–27 and two *Left open* bullets;
- the `[s105]` link.

## S1 traceability (new line numbers)

| Item | Table line or rule | Case(s) |
|---|---|---|
| stage 1 / `held_match` for every `search` match | R1 paragraph new:358; member row new:539 | C116, C117 |
| K1 (stage 1 aborts `a`, `s`, `u` under `orphan`) → exit 5 | R4 stage 1 text new:679-682 | C118 |
| K2 (re-check of a released claim) → recorded, or exit 5 | G2 new:793-806 (last sentence); rows new:751, 755 | C119 (recorded), C120 (exit 5), C143 |
| (c) `match` → exit 5 | new:766 (`chosen`), new:768 (`rebound`) | C121, C140 |
| (c) other decisions → exit 5 | new:766, new:767 | C121, C138 |
| (c) `reject` → record | new:774, new:775 | C122, C140 |
| (c) withdrawal → no-op | new:748 | C123, C140 |
| (d) / A4 | *Conventions* new:149-151; precedence new:650 | (rule) |
| (b) for `approved` rows | new:759 | C136 |
| G2 (one live resolution; file's choices together) → exit 5 | new:793-806 | C124 (both variants), C125 |
| G3 (v5 decision 6) → exit 5 on `pending`/`approved`, Edited `no` | new:808-814 | C127 (exit 5), C128 (skipped/rejected: accepted), C129 (typed over: accepted) |
| orphan gone → exit 5 | new:761 | C130, C131 |
| v5 decision 3 → record `chosen` | new:756 | C132 |
| v5 decision 9 → exit 5 | new:766 | C133 |
| A6 wide | new:601-603; rows new:747-748, 766-768 | C133, C138, C140 |
| G4 (new, not in S1) → exit 5 | new:815-820 | C149 |

The table is at new:741-788 (46 rows).

## Checks on the patched tree (full output)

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
$ git diff --check          → clean
$ gitleaks stdin < v1.md    → no leaks found
```

The only issue numbers the patch adds are #204 and #205. No other number is
introduced for a deferral.

The target's commit hooks (`.pre-commit-config.yaml`) are the machine-local file
guard and gitleaks. Neither flags a docs change, and gitleaks passes. The target
configures no formatter for Markdown beyond `nox -s docs`/`typos`, and both pass.

## Refuting my own evidence

- **(a) Genuine red? Yes.**
  - On `main`'s `v1.md` (`results/issue_203/repro-main-v1.md`, `cmp`-identical
    to `HEAD`):
    - (T) exits 1: "found 0";
    - (I) exits 1: "expected exactly one decide table, found 0";
    - (K) exits 1: "expected exactly one decide table, found 0";
    - `grep -c` prints 8.
  - Mutation on the patched file, piped through `/dev/stdin`: I changed the
    orphan-gone row (new:761) to `record …`. (K) then exits 1, "7 pins, 1
    failing", with the two cells listed.
- **(b) Production path? Yes, as far as a spec has one.** Every check reads the
  patched `v1.md` itself. No copy of the table and no stand-in is checked.
- **(c) Fixture includes the fault? Partly.**
  - The pins include the cell that sank v6 (orphan gone), and the mutation shows
    (K) binds it.
  - The rest has no mechanical proof: this round's four fixes (step 0, the
    rebound row new:764, G2's one-candidate clause, G4), K1/K2/G2/G3, the case
    texts, E6 and every unpinned cell. They are my reading of 0005. No pin
    covers new:764 or G4, so the human should read those two against 0005:1479
    and R5 (new:851-857).

I checked by hand that each case newly named in a table row reaches that row's
cell:

- C126's new `a`; `?` reaches `approved`/`none` on new:746;
- C140 reaches new:764;
- C149 goes through new:755, then G4;
- C124's second variant goes through new:751, then G2.

## 0005 citations (`docs/design/proposals/draft/0005-beancount-ledger.md`)

- orphan and pause `:1420-1427`;
- rebind, chosen match, and "an `m` under a row that is not orphaned aborts"
  `:1441-1479`:
  - exemptions `:1458-1468`;
  - "A different candidate under a rebound row aborts" `:1479`;
  - a rebound row need not be the only candidate `:1486-1489`;
- `x` / `?` on an orphan `:1480-1484`;
- `apply`'s order (parse, then the version gate) `:1631-1634`;
- implicit withdrawal `:1640-1676`;
- `decide`'s lock and journal `:1679`;
- step 2, drop and report of an applied row `:1706-1715`;
- step 3:
  - a `search` match needs exactly one candidate `:1735-1737`;
  - a chosen match is exempt `:1745-1746`;
- §12:
  - handed-back-file checks `:2671-2700`;
  - re-check under the lock, after recovery for `apply` `:2693`;
- staging `:2495-2524`;
- §18 re-proposal keeps a rejection `:2977-2979`;
- §18.1:
  - *One decision per row* `:3354-3362`;
  - a rejected row offered again for its evidence `:3377-3380`.
