# Build notes: issue 210, iteration 3 (R4 `unverified` cells, G1, E4)

Target: `docs/design/specs/review-file/v1.md` only, against `956a92c` (stack-base-tip;
`$PDCA_VERIFY_BASE` was not set). `patch.diff` is `git diff 956a92c` of the worktree, and
`git apply --check -R` passes on it. Patched line numbers below are in the worktree
`$PDCA_WORKTREE` = `autobook.pdca-wt-l0`. BASE line numbers come from `git show
956a92c:docs/design/specs/review-file/v1.md`, which has 2135 lines and is byte-identical
to `base-v1.md` in this bundle (`cmp` reports no difference).

This iteration starts from iteration-v2's patch, which still applies cleanly to
`956a92c`. It changes two table lines of the *Conformance* cases, C13 (`:1679`) and C182
(`:1848`), and nothing else. Both edits stay inside a single line, so every patched line
number from iteration 2 still holds.

## Precondition (checked before any edit)

I ran `check-table-ownership.py --interim base-v1.md --own Status=unverified` against
BASE before I applied anything. It exits 1, reporting 112 problems. I recounted them
with the script's own `cell_outcomes`, which gave `560 112 True`:
- there are 560 `unverified` cells;
- 112 of them are not interim, and all 112 are `Match=repaired` (#204's `unreachable`
  row, BASE `:860`);
- no cell outside `unverified` is interim (0).

That is exactly the set the human ruled is not a stop
(`results/issue_205/iteration-v3/SUMMARY.md:331`). A text search found no deferral to
#205 on BASE beyond the brief's list. The (P) grep on BASE counts 16, and every hit is
on a line the brief lists.

## Iteration 2 carry-forward: what changed and why

1. **C182 now has a replay variant with an identical second copy of Y** (`v1.md:1848`).
   - Reviewer T5: C182 succeeds with one Y. C183 refuses through the orphaned-row cell
     after an *edit*, so both cases passed even if G2 was skipped on the replay.
   - The variant: after C181, the user adds an identical second copy of Y, and G is
     saved again.
   - Expected: exit 5 (G2), because Y's identity now resolves to two entries. Nothing is
     recorded, staging is unchanged, and the ledger is byte-identical.
   - Why the claim is not orphaned: 0005 `:1420-1422` makes a claim orphaned when the
     entry's hash changes, so the staged row "no longer finds its entry". A copy changes
     no hash. The row therefore meets the reapproval cell (`v1.md:850`: `chosen`,
     `rebound` / Orphaned `no` / any offer / `match` / Same `yes`). That cell sends it to
     G2, and G2 refuses because the identity does not resolve "to exactly one entry"
     (`v1.md:944-955`; G2 "refuses the file where an identical copy has joined the
     entry").
   - A recorder that skips G2 on the replay now fails this case.
   - Precedent: C136 (`v1.md:1802`, "With R copied: exit 5 (G2): the rebind is held
     already") states the same check for a `pending`/`approved` row. C182's variant
     carries it to `unverified`.
   - The table is unchanged. C182 already sits in `:850`'s Cases column.
2. **C13's `m` sub-case now names a line that F6 is stated to show** (`v1.md:1679`).
   - Adversary finding: F6 never showed a candidate line under `d3f1a8`. If #211 decided
     to render none, the `m` would fail stage 1 as an unknown line, and C13 would pass
     without reaching the `none`/`match` cell (`v1.md:853`).
   - F6 now lists, under `d3f1a8`, the candidate line `d3f1a8.m8a1d6c3f5e20` (R) "as F1
     shows it, R being still unclaimed". This is stated as the fixture, as E4 does for
     U1 (`v1.md:1486-1489`), not as a rendering rule. The sub-case marks `m` on that
     named line.
   - Why R is still unclaimed: C13's history records only `a` on `d3f1a8`, so no row
     claims R. F1 shows R under `d3f1a8` (E6, `v1.md:1584`). The entry `d3f1a8` wrote is
     its own, not R.
   - The parenthetical "(what else it shows for an `unverified` row is [#211][i211]'s)"
     stays. It is one of the three places the brief allows #211.
   - The case now decodes without #211, as (S3) requires.
3. **C4 (the harness checkers and pin input were absent from the review bundle)** is not
   something the patch can change. The checkers live in the harness (`results/issue_199`,
   `results/issue_203`, `results/issue_198`), and the brief says Do never copies or edits
   them. Their outputs from this iteration are pasted in full below, for the human at
   sign-off. Making them part of the reviewer's bundle is a driver/harness change, so I
   leave it to Act.

Not addressed (the carry-forward routes these to the human; they are not build work):
- C172's edit-separates-the-group reading (the adversary's `[human]` item);
- question 33 vs 34;
- prior art;
- the operator contract for an unlisted peer (C47's W);
- the other items in `deferred-findings.json`.

Iteration 1's carry-forward, already addressed in iteration 2 and kept unchanged:
- C182 is a staging-only reapproval checked by G2 (`:849`, `:850`);
- the rebind keeps the hard hold on X' and the pause (`:856`, C181);
- G1 judges the group on the loaded ledger under the lock (`:927-943`, C172), and C47
  covers an unlisted peer (W);
- C45's confirm and C178's `held_match` halves were removed.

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
| Reapproval, Same=yes, not orphaned | C13 (create), C45 (create; chosen match), C179 (`search` via `m`), C182 (rebind again, offer `orphan`; and its copy-of-Y variant, refused by G2) |
| Orphaned, offer `other`, confirm/match | C180 |
| `reject`, then G1 | C13, C47, C170-C173, C184 |
| `skip` is a `no-op` | C13, C46 |
| `keep`/`omitted` is a `no-op` (row cites §10.3 only) | C13, C44, C46 |
| Create with `m` exits 5 | C13 (`m` on R, `d3f1a8.m8a1d6c3f5e20`, a line F6 is stated to show); Open question 33 |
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
iteration 1, items 9-12 from iteration 2, and 13-14 are new in iteration 3.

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
13. **An identical copy of Y does not orphan `1c3e5a`'s claim** (C182's variant). 0005
    `:1420-1422` defines an orphaned claim as one whose entry's hash changed, so the row
    "no longer finds its entry". A copy leaves the hash as it was. The case follows
    C136's existing precedent (`v1.md:1802`, "With R copied: exit 5 (G2)").
14. **F6 shows R under `d3f1a8`** (C13). This is stated as the fixture, not as a
    rendering rule, the way E4 states U1's lines.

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
says. I shipped no stand-in test.

- **(a) Genuine red?** Yes, for what the checkers cover. With BASE's file (`base-v1.md`,
  which is `956a92c`'s blob):

  | Check | BASE | Patched |
  |---|---|---|
  | (R) | exits 1, 448 problems | exits 0, 0 problems |
  | (K) | exits 1, 5 of 9 pins failing | exits 0, 0 failing |
  | (P) grep | 16 | 0 |

  All of these were re-run in this iteration (output below).

  The two edits in this iteration are case text, and no checker reads it. Their "red" is
  by construction:
  - C182 without the variant accepts a recorder that skips G2 on replay;
  - C13 without the named line can pass at stage 1 without reaching `:853`.

  Both now **require** the behaviour they name.
- **(b) Production path?** Yes. The checkers parse the real spec file in the worktree,
  not a copy of its table. They prove only:
  - the partition;
  - ownership;
  - the nine pinned cells.

  G1, E4, the other owned cells and every case outcome, including the two edited ones,
  are **checked by review only**.
- **(c) Fixture includes the fault?** Yes:
  - E4 holds the group (`0b1c2d`, `2d4f6a`) that G1 must reject together.
  - C47 includes the unlisted peer (W), and C172 the changed group.
  - C181 includes the edited former entry X'.
  - C182's variant includes the identical copy of Y that G2 must refuse.
  - C13's F6 includes the candidate line R that the `m` marks.

  Nothing executes these cases until #194 implements them. There is no S2 group fixture,
  by scope.

## Gates

- `nox -s gate` passed in the worktree on the final file. Every session passed: fmt,
  lint, types, test-3.14, licences-3.14, typos and docs. The docs session reported:
  - `lint_docs: OK (7 ADR(s) checked)`;
  - 6 docs-check tests OK;
  - `docs_links: 179 relative links in 44 Markdown files, 0 broken`;
  - `adr_index: 7 ADRs, 0 problems`.
- `pre-commit run --files docs/design/specs/review-file/v1.md` exits 0.
- `git diff --check` is clean.
- `docs/design/specs/README.md` is byte-identical to `956a92c` (`git diff --quiet`).
- Nothing was committed or pushed, and no PR was opened.

## Checker outputs (this iteration)

```
$ precondition: check-table-ownership.py --interim base-v1.md --own Status=unverified
interim: 3360 cells, 560 deferred to later children, 112 problems
exit 1
(recount with the script's cell_outcomes: 560 unverified cells, 112 non-interim, all Match=repaired; 0 interim cells outside unverified)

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
1027:#211 1027:[i211] 1489:#211 1489:[i211] 1679:#211 1679:[i211] 2240:[i211]
```
