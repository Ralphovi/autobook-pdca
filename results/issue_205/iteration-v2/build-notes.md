# issue 205: build notes, iteration 2 (withheld from the reviewer)

BASE is `956a92c09d5bf5385349429f160af652dd01b4a0` (`stack-base-tip`, and the worktree HEAD,
`pdca-integration/main-r746277a58d04`). One file changes:
`docs/design/specs/review-file/v1.md`, with 214 insertions and 33 deletions. There is no test
file, since the brief names none (docs only). Nothing is committed or pushed, and no PR is open.
`path:line` means the patched file unless it says BASE.

This iteration starts from `iteration-v1/patch.diff`, re-applied unchanged. It then reworks
the parts the carry-forward rejected (below). The table rows, G1, the G2 widening, the `Edited`
definition, R6, questions 33 and 34 and the "Left open" bullet are v1's, unchanged.

## Carry-forward: what changed and why

1. **Pre-mark condition (adversary, C5, security).** The brief's condition is now applied as
   written: "not re-proposed since their last approval (no memo **or revision** change)", the
   same as parent sign-off decision 8.
   - v1 said that the new revision `resolve` gives a row "is no re-proposal". That sentence is
     gone.
   - The rule is now keyed on the revision (`v1.md:1069-1079`): `review-file` pre-marks only
     where the review record holding the approval recorded the row at its current revision.
   - Any new revision rules the pre-mark out: a memo re-proposal (§18.1), a gate-result
     re-proposal (§7, `0005:1153-1154`, the C5 finding), and `resolve`'s own bump
     (§10.4, `0005:2229`). So a row coming straight out of a failed `resolve` is never
     pre-marked.
   - The v1 sentence "`propose` MUST then set the row's `approved` to `null`" is dropped. The
     revision condition already rules out the pre-mark, so that sentence only added a duty on
     `propose`, which is outside this file's scope. C188 no longer asserts it, and C189 no
     longer says "no approval".
   - New sentence (`v1.md:1069-1071`): the row line of an `unverified` row is always `?`, since
     an `a` there is a reapproval. Without it, the general "rows that passed the gates are
     pre-marked `a`" (§12) could pre-fill a create's or confirm's reapproval. That is the same
     default the invariant forbids. v1 avoided it in the fixture only ("each was queued and
     approved by hand"), and that phrase is gone.
2. **E4 split into U1 and U2** (`v1.md:1492-1565`).
   - U1 is written straight after `resolve`. It has no pre-mark and no comment, and the held
     lines are `-`.
   - The user then types `m` on M's and X's lines (C45), a fresh reapproval at the current
     revision.
   - U2 is written after that. It pre-marks both lines and carries the comment.
   - C44 ("saved as written") now records nothing. This is the adversary's "concrete failing
     case", fixed.
3. **T5, C173.** C173 now uses U1, which has no `m`, so `x` reaches stage 2 without a cleared
   mark.
4. **T5, the group in E4.** The S2 units row `f8a0b2` is removed. The group is now an S1 trade
   line and its fee row, `c2d4e6` and `9a0b1c` ("a trade with its settlement rows", §10.4,
   `0005:2234-2236`), as the parent's v3 E4 had it (`issue_199/sources/v1-draft-iteration-v3.md:702-704`).
   - Why not the reviewer's sequence (validate the cash rows first, then make all three
     unresolved): an `applied` cash row does not become `unverified` again through a later
     units batch's `resolve`. 0005 gives no path for that, and S2's row form is outside v1.
   - G1's rule text still names S2 trade groups, citing §18.2.
5. **The `f8a0b2` contradiction.** It no longer exists, since `f8a0b2` is gone.
   - C47 deletes only `9a0b1c`'s line.
   - C48 now uses U1 with `a` on `9a0b1c` and `c2d4e6`'s line deleted. That way the exit 3
     comes from `9a0b1c`'s own revision, not from `c2d4e6`'s.
6. **R5 sentence vs C188** (`v1.md:1178-1179`). It is narrowed to the line marks: "that line
   carries `-` too, like every other line of the row". It no longer says "otherwise written as
   a pre-marked one". R4 now says outright that an unmarked row gets no comment
   (`v1.md:1090`).
7. **Fixture nit.** `3b5d7f` and T now show `Aktiva:Zweitbroker:Clearing`, the second
   broker's clearing account.
8. **C4, the binding checker outputs.** They are pasted below.

Not changed: the reviewer's A6 bullet points at R1 `v1.md:348-351`, "(for an `unverified` row
see R6)". That is R1 text, which (C) freezes, and R6 (`v1.md:1238`) now points straight to
R4's table and G1. The A6 rule itself (R3, `v1.md:675-677`, "R4 decides those rows") was
already on BASE.

## Read first: decisions for sign-off (carried from v1, still open)

- **The precondition fails as written, and Do built anyway.**
  `$PDCA_VERIFY_BASE` is unset in this leaf again. `--interim BASE --own Status=unverified`
  exits 1 with `interim: 3360 cells, 560 deferred to later children, 112 problems`. All 112
  are `unverified × Match=repaired`, the cells #204's own pin makes `unreachable`. The other
  448 are interim, as expected. This is already in `deferred-findings.json` for the human.

NEEDS-HUMAN external dependency: PDCA_VERIFY_BASE — unset in the Do leaf, and the brief's precondition command cannot exit 0 on BASE (112 `Match=repaired` cells #204 made `unreachable`); Do used stack-base-tip 956a92c as BASE and built despite the stop rule. Accept the departure or iterate-plan.

```toml
[[doctor.checks]]
id    = "PDCA_VERIFY_BASE"
cmd   = "test -n \"$PDCA_VERIFY_BASE\""
hint  = "the driver exports it only to the C4 verifier gate; export it to the Do leaf too, or drop it from briefs and use stack-base-tip"
level = "WARN"
```

  (`doctor` runs outside a cycle, so this row can only WARN. The real fix is in the harness.)

- **Two changes outside (C), both needed:**
  - G2 (`v1.md:952-954`; BASE 928-929) now reads "still `approved` or `unverified`". Without
    it, C45 and C190 (a typed `m` reapproval) exit 5.
  - The `Edited` definition (`v1.md:781-787`; BASE 785-789) needs to change so that C175 (an
    expense-to-expense edit with `s` gives exit 5) holds.
- **An `m` on an `unverified` create gives exit 5** (C13, question 34). The other reading is
  `iterate-plan`.
- **New in this iteration, outside the brief's list:** the "row line always `?`" sentence
  (item 1). It sits in R4's pre-mark rule, which (C) allows, but the brief does not name it.
- **The prose is checked by reading only.** No gate reads G1, the pre-mark rule, E4 or the
  cases.

## (A) amendments

- **The A6 pointer** is already on BASE (R3 `v1.md:675-677`), so there is no change.
- **C13** is rewritten into a real case (`v1.md:1740`; BASE 1601).
- **The interim Open question** is removed (BASE 2096-2101).

## Deferrals to #205 on BASE, by text

These are all in this slice, and there are no others:

- BASE 42 (Scope)
- 794 (table format)
- 844-847 (interim rows)
- 999 (pre-mark)
- 1177 (R6)
- 1242 (Conformance)
- 1601 (C13)
- 2096-2101 (the interim Open question)
- 2134 (the `[i205]` link)

## Every R4 and R5 sentence changed

| BASE line | patched | change |
|---|---|---|
| 721-722 | 717-718 | "file-level rules G1, G2 and G3" |
| 785-789 | 781-787 | `Edited` definition |
| 793-795 | 791 | interim-outcome sentence removed |
| 844-847 | 840-858 | 4 interim rows replaced by 19 rows |
| after 915 | 927-939 | G1 added, stated as the one step-4 override of a row's outcome |
| 928-929 | 952-954 | G2: "`approved` or `unverified`" |
| 998-999 | 1023 | "whether it pre-marks an `unverified` row comes with #205" removed |
| 1009 | 1033 | pointer to *Pre-marking an `unverified` row* |
| after 1044 | 1069-1102 | new: the row line is `?`, the revision condition, pre-mark and `#` comment, the unmarked held line (C145's reachability), identical entry |
| after 1118 (R5) | 1178-1179 | `-` on the held, unmarked line |

Outside R4 and R5:

- the Scope paragraph is removed (BASE 41-43);
- R6 `v1.md:1238`;
- the Conformance intro `v1.md:1306`;
- E4 `v1.md:1492`;
- C13, C44-C48 `v1.md:1771`, and C170-C191 `v1.md:1897`;
- questions 33 and 34 (`v1.md:2230`);
- the "Left open" bullet (`v1.md:2277`);
- links: `[s182]` is added and `[i205]` is removed.

`docs/design/specs/README.md` is unchanged, since the status is still `draft`.

## Checker outputs (run from the harness root, read-only scripts)

The BASE runs read `git show HEAD:docs/design/specs/review-file/v1.md` through process
substitution.

```
precondition  check-table-ownership.py --interim BASE --own Status=unverified
              interim: 3360 cells, 560 deferred to later children, 112 problems     exit 1
(T) BASE      63 rows, 3360 cells: 0 uncovered, 0 with more than one outcome        exit 0
(T) PATCHED   78 rows, 3360 cells: 0 uncovered, 0 with more than one outcome        exit 0
(R) BASE/BASE diff: 3360 cells, 560 owned (0 changed), 448 problems                 exit 1
(R) BASE/PATCHED diff: 3360 cells, 560 owned (448 changed), 0 problems              exit 0
(K) BASE      9 pins, 5 failing                                                     exit 1
(K) PATCHED                                                                         exit 0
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
(P) grep -ciE '#199|i199|#204|i204|#205|i205|next revision|later revision|interim'
              BASE 16, PATCHED 0; table rows containing "interim": PATCHED 0
(8) check-0005-anchors.py: 14 fragments, 0 unresolved                               exit 0
```

Other checks:

- `git diff --check` is clean.
- `typos` on the file exits 0.
- `gitleaks stdin` on the file finds no leaks. That is the target's pre-commit hook. I ran it
  directly, so nothing was staged.
- `./engine/nox.sh gate` (the project runner, `pdca.toml:406`) on the worktree, with the final
  file, exits 0.
- `./engine/nox.sh -s docs` passes: "docs_links: 179 relative links in 44 Markdown files,
  0 broken".

## Refuting the evidence

- **(a) Is it red without the fix? Yes for the table and the deferrals.** On BASE, (R) has 448
  problems, (K) fails 5 of 9 pins and (P) prints 16. On the patched file all three are green.
  (T) is green on both, so it only guards the partition. **No for the prose:** nothing
  mechanical goes red if the pre-mark rule, G1, E4 or the cases are wrong. I checked those by
  reading, against 0005 §10.3 (`0005:1648-1676`), §10.4 (`0005:2213-2240`) and §18.1
  (`0005:3093-3098`).
- **(b) Is it the production path? Yes.** The checkers read the delivered spec file. I edited
  no pin and no script. There is no runtime code.
- **(c) Does the fixture include the fault? Yes for what is checked.** BASE holds the real
  interim rows. E4 now includes the exact situation the carry-forward raised: a row whose
  revision `resolve` bumped. C44 shows it gets no pre-mark, and C188 covers a re-proposal
  under both causes. C4-verify is UNVERIFIABLE (docs only).
