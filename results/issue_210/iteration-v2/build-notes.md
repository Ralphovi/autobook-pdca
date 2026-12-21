# Build notes: issue 210, iteration 2 (R4 `unverified` cells, G1, E4)

Target: `docs/design/specs/review-file/v1.md` only, against `956a92c` (stack-base-tip;
`$PDCA_VERIFY_BASE` was not set). `patch.diff` is a plain diff on that commit (`git apply
--check -R` passes on the worktree). Patched line numbers below are in the worktree
`$PDCA_WORKTREE` = `autobook.pdca-wt-l0`. BASE line numbers come from `git show
956a92c:docs/design/specs/review-file/v1.md`, which has 2135 lines and is byte-identical
to `base-v1.md` in this bundle.

This iteration starts from iteration-v1's patch, which still applies cleanly. It
changes only what the carry-forward asked for (see *Iteration 1 carry-forward*).

## Precondition (checked before any edit)

`check-table-ownership.py --interim BASE --own Status=unverified` exits 1, reporting 112
problems. The script prints only 25 of them, so I recounted all of them with its own
`cell_outcomes`. The result was `112 True 448`: all 112 non-interim `unverified` cells
are `Match=repaired` (#204's `unreachable` row, BASE `:860`), and the other 448
`unverified` cells are interim. That is exactly the set the human ruled is not a stop
(`results/issue_205/iteration-v3/SUMMARY.md:331`). Searching by text found no other
deferral to #205 on BASE beyond the brief's list.

## Iteration 1 carry-forward: what changed and why

1. **C182 is now a staging-only reapproval checked by G2, not a no-op.**
   - 0005 `:1473-1476` says the same rebind seen again "counts as that row's approval"
     if the row is not yet applied. An `unverified` row is never applied while it stays
     `unverified`.
   - The v1 `no-op` row (`unverified | search, chosen, rebound | no | orphan | match |
     yes | no`) is deleted. The two reapproval rows now take Offer `any` instead of
     `other`:
     - patched `:849` (`search`, a reapproval as a chosen match);
     - patched `:850` (`chosen`, `rebound`, the same choice or rebind seen again).
   - So a repeated `m` under the offer `orphan` records the approval, and G2 checks the
     claim live, as on any other offer.
   - `:850` also says that a claim kept by a rebind, and the pause, stay as they are.
   - C182 (`:1848`) now says: accepted, that row's approval, Y checked again by G2, and
     the row still `unverified`.
   - Cell coverage is unchanged: (T) is 0/0, and the cells moved from the deleted row
     into `:849`/`:850`.
   - Pins: K7 (`Offer=other ... Same=yes => record`) still holds. The extended rows
     only add `orphan` cells, which no pin names.
   - I ruled out an `unreachable` cell for `search`/`chosen` under `orphan` with Same
     `yes`. It is reachable through an Autobook-created entry whose `autobook-id` is
     removed and then restored (C136's E2 variant). The content-hash identity excludes
     metadata, so the shown line can stand for the matched entry. An unreachability
     claim would be wrong there.
   - I also ruled out C131's `exit 5` for `search`. It needs a case, all of my numbers
     are used, and C187 onwards is #211's.
2. **The unverified rebind keeps the hard hold on the former entry and the pause.**
   - Patched `:856`, which is the rebind cell; C181 is at `:1847`.
   - 0005 `:1390-1398` says an entry claimed by an `unverified` row is a hard hold that
     "an edit ... never releases", until its conflict is resolved. 0005 `:1667-1676`
     ties the pause to orphaned claims and to provisional rebinds.
   - The cell now says the claim on the former entry is kept, not released. That hold
     and the pause last "until `resolve` validates the row or it is `rejected`"
     (§10.4), and G2 counts the kept claim.
   - G2's own text already counts a claim a file "keeps" (`:996`), so G2 is not edited.
   - The `reject` row (`:847`) now also releases "the claim its rebind kept". C184's `x`
     (`:1850`) releases the claims on Y' and X', and matching in the account resumes.
   - C181 states that X' stays held and that `Aktiva:Bank:Waehrungskonto` stays paused.
   - This departs from #204's applied repair, which does not keep the former claim, and
     the departure is deliberate. The brief says the rebind "mirrors #204's repair, but
     the row stays `unverified`". The hard hold is what 0005 adds for `unverified`.
3. **G1 now says when its group is judged, adds a report line, and has two new cases**
   (`:927-943`).
   - New sentence: "`decide` finds these rows under the writer lock, in the loaded
     ledger, as G2 judges claims: the group as it stands then, not as it stood when the
     review was written (C172)".
   - New report: "`decide` reports each row it rejects that the file does not mark `x`
     (C47)". This follows R4's existing "decide reports …" pattern (`:813`).
   - Which rows `resolve` groups is still 0005's (§10.4). G1 adds only *when*.
   - **C172** (`:1838`) adds a changed group. After U1 is written, the user changes the
     amounts of both written entries, so that neither is a candidate of the other row.
     An `x` on `0b1c2d` then rejects only `0b1c2d`, and `2d4f6a` stays `unverified`.
     - I edited **both** entries on purpose. With one edit the hold is one-way, and
       whether one-way holds group the rows is 0005's question, which this child does
       not settle.
     - Judgement to check: I read 0005 `:1395-1398` ("the hold follows the write …")
       to mean that an edit does not *release* a hold. I do not read it as freezing the
       hold's screen footprint at the original amount while the write can still be
       located (by its `autobook-id`). Only an unlocated write falls to the recovery
       specification's footprints.
   - **C47** (`:1713`) adds the peer missing from the review record. W, a review that
     lists `0b1c2d` alone, is saved with `x` on it, and both rows are rejected.
     `decide` reports that `2d4f6a` was rejected too.
     - So a recorder that visits only the listed rows fails this case.
     - Reviews listing a subset are already given as fixtures (C181's G, C146).
4. **C45's confirm of T was removed, and so was C178's `a` + `u` on `3b5d7f`.**
   - Both decode (stage 1, `:734-735`) through `3b5d7f`'s `held_match` naming T's line
     with `search`, and E4 never states it.
   - The brief forbids that statement: "#210 … records no `held_match` claim for U1's
     rows", and `held_match` for an `unverified` row is in #211's out-of-scope list. So
     I took the adversary's second option and moved those halves out.
   - C45 is now `m` on X, or `a` on `0b1c2d`, a create whose decoding does not depend on
     `held_match`. C178 is now `a` on `1c3e5a`.
   - C179 (`m` on T) stays. `m` on a candidate line decodes as `match` whatever
     `held_match` says, and the offer `full` allows it (R1, `:315-321`).
   - C180's `a` on `3b5d7f` after T is edited also stays: `:854` gives `exit 5` for
     `create` and `confirm` alike.
   - **Consequence:** the `confirm` half of the reapproval row `:848` has no case in this
     child. Its cells are still pinned (K7 covers `confirm`). #211, which owns
     `held_match` for an `unverified` row, should add the confirm case.

Not addressed here (the carry-forward routes these to the human; they are not build work):
- question numbering 33 vs v4's 34 (C3). I kept **33**, the next free number. #211's
  builder must renumber the question it owns.
- prior art (C1);
- the binding checks not being rows in `check-gates.json`;
- the brief-level items in `deferred-findings.json`.

## What the patch does (whole patch)

- It replaces BASE's four interim rows (`:844-847`) with 17 `unverified` rows (patched
  `:842-858`). `repaired` stays covered by #204's `unreachable` row.
- It adds:
  - G1 (`:927`);
  - R6's `unverified` paragraph (`:1205`);
  - E4 (`:1459`);
  - cases C44-C48 (`:1710-1714`) and C170-C186 (`:1836-1852`);
  - Open question 33 (`:2164`);
  - the `[s182]` and `[i211]` links.
- It rewrites C13 (`:1679`).

## (S3) item to case

| Item | Cases |
|---|---|
| Reapproval, Same=yes, not orphaned | C13 (create), C45 (create; chosen match), C179 (`search` via `m`), C182 (rebind again, offer `orphan`) |
| Orphaned, offer `other`, confirm/match | C180 |
| `reject`, then G1 | C13, C47, C170-C173, C184 |
| `skip` is a `no-op` | C13, C46 |
| `keep`/`omitted` is a `no-op` (row cites §10.3 only) | C13, C44, C46 |
| Create with `m` exits 5 | C13; Open question 33 |
| `match`/`confirm`, Same=no | C177, C178, C185 |
| Orphan rebind, row stays `unverified` | C181 (then C182-C186) |
| (e) Edited=yes | C171, C174, C175, C176 |
| G1 F1 / F2 | C47 / C48 |
| G1 on a changed group; on a peer the review does not list | C172 / C47 (W) |
| C141 analogue | C171 |

## (A) amendments

1. A6's pointer: BASE `:679` already reads "This rule does not apply to an `unverified`
   or `applied` row, ... R4 decides those rows." No edit was needed, and R3 is untouched.
2. C13 is rewritten as a real case (BASE `:1601`, patched `:1679`).
3. The interim Open question is removed (BASE `:2096-2101`).
4. "and an `applied` row is never booked again" is dropped together with the old
   keep/omitted interim row (found by text at BASE `:844`, not at `:775`).

## (C) Every changed sentence, with its BASE line

| BASE line | Change |
|---|---|
| `:41-43` | deferral paragraph in *Scope* deleted |
| `:721-724` | precedence paragraph names G1; one added sentence on G1's override |
| `:787-790` | *Edited* definition widened for `unverified` |
| `:793-795` | "interim" sentence deleted (*Table format* note) |
| `:844-847` | interim table rows replaced (17 rows) |
| after `:915` | G1 added before G2; G2 and G3 text unchanged |
| `:999` | deferral re-pointed from #205 to #211 |
| `:1177-1178` | R6 `unverified` paragraph written |
| `:1241-1243` | *Conformance* case ranges |
| after `:1427` | E4 added |
| `:1601` | C13 |
| after `:1631`, after `:1752` | C44-C48, C170-C186 |
| after `:2063` | Open question 33 |
| `:2096-2101` | interim Open question deleted |
| `:2124`, `:2134-2135` | `[s182]` added, `[i205]` removed, `[i211]` added |

`docs/design/specs/README.md` is byte-identical to BASE (`git diff --quiet`). The
following are unchanged:
- R1, R2, R3, R5, R6-FX/no-create and *Conventions*;
- G2 and G3;
- every BASE case except C13;
- every table row outside `Status=unverified`.

## (P) references to #211 (patched lines)

- `:1027`: R4's pre-mark deferral (BASE `:999`), re-pointed
- `:1489`: E4's note on the block
- `:1679`: C13's parenthetical "what else it shows …"
- `:2240`: link definition

## Choices beyond what the brief pins (please check these at sign-off)

These are judgement cells, and no checker proves them. Items 1-8 carry over from
iteration 1; items 9-12 are new.

1. **Create with Same=no and no typed edit exits 5.** Reason: §10.4 leaves "which
   destination then governs" to the recovery specification.
2. **L1 on a reapproval:** a row that L1 queues or leaves out records nothing (the C46
   variant).
3. *(Replaced by item 9.)*
4. **Own orphaned entry re-marked (Same=yes, orphaned) exits 5**, as the `approved` row
   does (`:857`).
5. **G1 reaches a group member that its review does not list.** This now has a case
   (C47's W).
6. **"Unresolved" means still `unverified`.**
7. **E4's group is two same-amount creates that hold each other**, not a trade with its
   fee line.
8. **E4 states no `held_match`** (as the brief says). Every case that depended on one
   was removed (item 12).
9. **A repeated `m` under the offer `orphan` (Same=yes, not orphaned) is a reapproval
   checked by G2** (`:849`, `:850`). For `search` it is a reapproval as a chosen match,
   as under the other offers. The `approved`-row analogue for `search` is C131's
   `exit 5`. I chose consistency with the other `unverified` reapproval cells, because
   the marked entry is the row's own.
10. **The unverified rebind keeps the claim on the former entry** (a hard hold) and the
    pause until `resolve` or a rejection (`:856`).
11. **G1 judges the group on the loaded ledger under the lock.** C172's both-entries
    edit leaves two groups of one. Here a single `x` rejects only its own row.
12. **The confirm reapproval has no case.** It belongs with #211's `held_match`, so #211
    should add the confirm case.

Note for #211:
- G2's re-assertion text still names `approved` only. A #211 rule that records
  `held_match` for an unmarked `unverified` row must widen G2 with it.
- The Open question this child added is number 33.

## Ruled out

- Stating `3b5d7f`'s `held_match` in E4 (the adversary's first option): the brief forbids
  a `held_match` claim for U1's rows.
- `unreachable` for `search`/`chosen` under `orphan` with Same `yes`: it is reachable
  (item 1 of the carry-forward section).
- Refusing (exit 5) a G1 file whose group changed since the review: the review record
  holds no group (rendering is #211's), so there is nothing to compare against.
  Judging the group on the loaded ledger mirrors G2.
- A one-way-hold case: whether it groups the rows is §10.4's, which is out of scope.
- An S2 group case: out of scope (#211, finding 6).

## Refuting the evidence

There is no test file. The change is prose, and C4-verify is UNVERIFIABLE, as the brief
says.

- **(a) Genuine red?** Yes, for what the checkers cover. With BASE's file (`base-v1.md` =
  `956a92c`'s blob):

  | Check | BASE | Patched |
  |---|---|---|
  | (R) | exits 1, 448 problems | exits 0, 0 problems |
  | (K) | exits 1, 5 of 9 pins failing | exits 0, 0 failing |
  | (P) grep | 16 | 0 |

  I re-ran all of these in this iteration (output below).
- **(b) Production path?** Yes, in the sense that the checkers parse the real spec file,
  not a copy of the table. They prove partition, ownership and nine cells only. G1, E4,
  the other owned cells and every case outcome are **checked by review only**.
- **(c) Fixture includes the fault?** Yes. E4 contains the group (`0b1c2d`, `2d4f6a`)
  that G1 must reject together. C47 includes the unlisted peer (W), and C172 the changed
  group. The rebind fixture (C181) includes the edited former entry X', whose hold is
  the point at issue. Nothing executes these cases until #194 implements them. There is
  no S2 group fixture, by scope.

## Gates

- `nox -s gate` passed on the final file (worktree): fmt, lint, types, test-3.14,
  licences, typos, and docs (lint_docs OK, 6 docs-check tests, 179 links / 0 broken,
  adr_index 0 problems).
- `pre-commit run --files docs/design/specs/review-file/v1.md`: no hook failed.
- Nothing was committed or pushed.

Housekeeping: while recounting the precondition I wrote a scratch copy of its output to
`/tmp/pre.txt`. It holds only checker output on the public BASE spec, and the harness
may discard it.

## Checker outputs (this iteration)

```
$ precondition: check-table-ownership.py --interim base-v1.md --own Status=unverified
exit 1
interim: 3360 cells, 560 deferred to later children, 112 problems
(recount with the script's cell_outcomes: 112 non-interim unverified cells, all Match=repaired; 448 interim)

$ python3 -I results/issue_199/check-decision-table.py <wt>/docs/design/specs/review-file/v1.md
76 rows, 3360 cells: 0 uncovered, 0 with more than one outcome
exit 0

$ python3 -I results/issue_199/check-table-ownership.py --diff results/issue_210/base-v1.md <wt>/docs/design/specs/review-file/v1.md --own Status=unverified
diff: 3360 cells, 560 owned (448 changed), 0 problems
exit 0

$ python3 -I results/issue_203/check-pinned-cells.py --pins-from results/issue_205/brief.md <wt>/docs/design/specs/review-file/v1.md
ok   `pin: Status=unverified; Match=none,search,chosen,rebound; Edited=yes; Decision=reject => record`  (32 cells, 0 wrong)
ok   `pin: Status=unverified; Match=none,search,chosen,rebound; Offer=other; Edited=yes; Decision=create,confirm,match,skip,keep => exit 5`  (80 cells, 0 wrong)
ok   `pin: Status=unverified; Match=none,search,chosen,rebound; Offer=other; Edited=no; Decision=skip,keep,omitted => no-op`  (48 cells, 0 wrong)
ok   `pin: Status=unverified; Match=none,search,chosen,rebound; Edited=no; Decision=reject => record`  (32 cells, 0 wrong)
ok   `pin: Status=unverified; Match=search,chosen,rebound; Orphaned=yes; Offer=other; Decision=confirm,match; Edited=no => exit 5`  (12 cells, 0 wrong)
ok   `pin: Status=unverified; Match=search,chosen,rebound; Orphaned=no; Offer=other; Decision=confirm,match; Same=no; Edited=no => exit 5`  (6 cells, 0 wrong)
ok   `pin: Status=unverified; Match=search,chosen,rebound; Orphaned=no; Offer=other; Decision=confirm,match; Same=yes; Edited=no => record`  (6 cells, 0 wrong)
ok   `pin: Status=unverified; Match=none; Orphaned=no; Offer=other; Decision=match; Same=no; Edited=no => exit 5`  (1 cells, 0 wrong)
ok   `pin: Status=unverified; Match=none; Orphaned=no; Offer=other; Decision=create; Same=yes; Edited=no => record`  (1 cells, 0 wrong)
9 pins, 0 failing
exit 0

$ python3 -I results/issue_198/check-0005-anchors.py <wt>/docs/design/specs/review-file/v1.md <wt>/docs/design/proposals/draft/0005-beancount-ledger.md
14 fragments, 0 unresolved
exit 0

$ red on BASE: check-table-ownership.py --diff base-v1.md base-v1.md --own Status=unverified
diff: 3360 cells, 560 owned (0 changed), 448 problems
exit 1
$ red on BASE: check-pinned-cells.py --pins-from results/issue_205/brief.md base-v1.md
9 pins, 5 failing
exit 1

$ (P) grep -ciE '#199|i199|#204|i204|#205|i205|next revision|later revision|interim' v1.md
patched 0, BASE 16
$ grep -E '^\|' v1.md | grep -c interim
0
$ grep -noE '#211|\[i211\]' v1.md
1027:#211  1027:[i211]  1489:#211  1489:[i211]  1679:#211  1679:[i211]  2240:[i211]
```
