# Build notes: issue 309 / own-entry-dash-keeps-judgement (iteration 3)

`v1.md` is `docs/design/specs/review-file/v1.md`, `0005` is
`docs/design/proposals/draft/0005-beancount-ledger.md`. Line numbers are on the patched file.

## For sign-off: decide these

1. **Is a trace through the specification enough evidence?** This is the finding that
   stopped iterations 1 and 2. No build can remove it: the patch is specification text, and
   `decide` still refuses every file with a `u` (`src/autobook/pipeline/decide.py:1009`,
   deferred to #127). The trace is under *To validate by hand*.
2. **C213's `x` step is not built as the brief wrote it.** #303, already in this base, made
   it impossible. C213 uses `s` instead (*Departure*).
3. **Check (b) fails as written, on the base too, and check (c) prints one changed line.**
   Both come from #303 (*Checks*).
4. **The rule goes beyond the issue**: a `u` the user cleared on the own entry's line
   withdraws nothing (*Extension*).
5. **No case shows the rule for a row's own create** (*No case for the create*).
6. **The patch does not apply to `origin/main` (`57a9443`)**: 3 of its 4 hunks fail there.
   It needs the stack below it, and C213's `s` step needs #303 in particular. The brief
   says "no prerequisite"; that no longer holds.

## What changed since iteration 2

- **C214 (`v1.md:2837`) gained its last sentence**: "But for R5's rule on the own entry's
  line, the first of these two files would leave a judgement on the fee only, and the second
  none." C193 to C196 and C212 use the same "But for L4" form. The case now states the
  outcome without the rule beside the outcome with it, so a reader can check red against
  green in the specification itself.
- **Everything else in the patch is as in iteration 2.** The carried finding names no defect
  in the rule or the cases, so I did not change them for the sake of change.
- **All checks were rerun**, and two controls added: the unmodified table checker on the
  commit before #303, and the adapted checker on a table with an outcome altered on purpose.

The reviewer could not run the table checkers because `results/issue_199/` was not among its
inputs. They do exist in the harness root, and their output is below.

## Base

The patch is against the worktree's `HEAD`, `66bd794`, the tip of a stack that already holds
#292, #293, #294, #299 and #303.

## Changes, all in `v1.md`

| Line | Change | Criterion |
|---|---|---|
| 857 | decide table, `unverified` with `keep`, `omitted`: adds C213, C214 | 6 |
| 859 | decide table, `unverified` with `skip`: adds C213 | 6, adapted |
| 1494-1505 | R5: the rule, replacing "`decide` goes by the own entry the row has under the writer lock, as L4 does" | 1, 2, 3 |
| 1507-1512 | R5: "where the user has cleared a `u`" now adds "on a line that does not hold the own entry". Without it, the sentence contradicts the rule | 2 |
| 2228 | *Conformance*: "C210 to C214" | 6 |
| 2836 | C213 | 4 |
| 2837 | C214 | 5 |

L4 is unchanged. The brief allowed a pointer sentence there; nothing in L4 needs one.

**Why this fix.** The review record already keeps the identity of every entry on a line, and
staging keeps the row's own one. Comparing the two needs no ledger, so losing the entry
cannot change the answer. R5 already treats a `held_match` of `chosen` that way.

## Departure: C213's `x` step

The brief saves `x` on `3b5d7f`, gets `rejected`, then expects the offer `evidence_only` and
`u` on the line. After #303 no review file rejects a row (`v1.md:856`, C242), that offer is
withdrawn, and a rejected row is in no review (C244).

C213 saves `s` instead: accepted, the row unchanged, and the judgement still covers both,
now in that review's record. Without the rule there would be no judgement left to keep, so
the point of the step survives. C191 has the same `s` outcome.

- **Lost:** the visible `u` in the next review. The line reads `-` either way while the row
  is `unverified`, so the case compares the review record.
- **Criterion 6** wanted C213 on the `unverified` with `reject` line, which no longer
  exists. It is on the `skip` line.
- **Why not "saved as written":** that would leave check (c) empty, but it records nothing,
  so "now in that review's record" would be lost.

C213's `autobook-id` variant depends on `propose` searching `3b5d7f` before the other
purchase line. That order (post date, then proposal ID) is in
`docs/design/architecture/05-building-block-view.md:894-895` and
`src/autobook/pipeline/correlator.py:158-162`, not in 0005 §11.2, which the case cites only
for the search of a rejected row. The code does not search rejected rows yet (#38).

## Checks (criterion 7)

`B` is `v1.md` at `HEAD`, `V` the patched file, `P` the file at `HEAD~1`, before #303.

```
(a)  B: 0    V: 2

(b)  as written:
       check-decision-table.py  P: 32 rows, 3360 cells: 0 uncovered                 exit 0
                                B: 29 rows, 3360 cells: 60 uncovered                exit 1
                                V: 29 rows, 3360 cells: 60 uncovered                exit 1
       check-table-ownership.py --diff B V, --own Status=unverified and =pending:
                                FAIL: B: 60 cells not covered exactly once          exit 1
     with "reject" taken out of the checkers' Decision values, in memory:
       check-decision-table.py  B and V: 29 rows, 2880 cells: 0 uncovered,
                                0 with more than one outcome                        exit 0
       --own Status=unverified: 2880 cells, 480 owned (0 changed), 0 problems       exit 0
       --own Status=pending:    2880 cells, 480 owned (0 changed), 0 problems       exit 0
     control, one `skipped` outcome altered on purpose, --own Status=unverified:
       2880 cells, 480 owned (0 changed), 12 problems

(c)  as written: one line differs, the `unverified` with `skip` line,
     Cases "C191" -> "C191, C213".
     with `skip` also covered by the freeze's sed: prints nothing

(d)  prints nothing; L4 is word for word identical

(e)  ./engine/nox.sh gate: exit 0; fmt, lint, types, test (4676 passed, 15 deselected),
     licences, typos and docs all succeeded. The patch changes v1.md only.
```

(b) fails as written because the checkers in `results/issue_199/` still list `reject`, which
#303 took out of the table. They pass on `P`. I did not change them.

To repeat the adapted run from the harness root, load the checker as a module, call
`DOMAINS["Decision"].remove("reject")`, then its `main`. The ownership script holds the same
`DOMAINS` object, so the same line works there.

I did not run the pre-commit hooks. They are a secret guard (gitleaks and a file-name
block), not a formatter.

## Extension beyond the issue

C192's last file with its `u` cleared, saved after T is gone, now withdraws nothing.
`review-file` wrote that `u`, so here the user did change the file. C212 already gives this
answer while T is there. The review record holds no marks (R3), so `decide` cannot tell this
file from C212's last review; doing so needs a new record member, which is out of scope. The
user can end the judgement only once the row is no longer `unverified`, and after #303 that
goes through `autobook resolve`.

## No case for the create

The rule covers a create through its proposal ID, but no case shows it. L4 refuses `u` on
that entry while the row is `unverified` (C194), and before the write the entry does not
exist. The only route Plan found: after an undo, the user puts the removed entry back,
judges it with `u`, removes it again and approves the create, which writes the same
`autobook-id` once more. Accept the limit, or ask for a case.

## Ruled out

- **Protect every `-` once the own entry is lost.** Satisfies C213, but breaks C195's U7 and
  the second half of C214.
- **Record the marks in the review record.** Changes R3's shape; out of scope.
- **Ship a small model of R5 as a test**, to turn C4 green. It would run my reading of the
  rule, not `decide`, so its green result would prove nothing.

## The three questions

There is no test file: the change is specification text only, as the brief expects.

- **(a) Genuine red?** Only as text. On the base, (a) prints 0 and the old sentence is
  there. No command shows that the rule is right.
- **(b) Production path?** No. No code changes. C4-verify should report UNVERIFIABLE.
- **(c) Fixture includes the fault?** There is no fixture. The cases do contain the fault:
  T and its copy are deleted, edited, or lose their `autobook-id`.

## To validate by hand

| File saved after T and its copy are gone | Old R5 leaves | New R5 leaves |
|---|---|---|
| C213: C212's last review, as written | no judgement | T and the copy |
| C213: C192's last file, `u` cleared | no judgement | T and the copy |
| C214: as written, `u` on the fee | the fee | T, the copy and the fee |
| C214: the fee's `u` cleared | no judgement | T and the copy |

For each row: old R5 looks for the own entry in the ledger, finds none, and so applies the
ordinary replacement (`v1.md:1458-1462`), which keeps only lines marked `u`. New R5
(`v1.md:1494-1505`) compares `matched_entry` with the recorded `entries`, finds T's line, and
its `-` ends nothing.

Then check that C195's U7 is unchanged: clearing the `u` on Z still ends Z's coverage, since
Z is not the own entry.

## Housekeeping

Scratch copies of the specification and the check logs are in the sandbox's `$TMPDIR`. The
untracked `.claude/*` and `.mcp.json` in the worktree are sandbox placeholders, not part of
the patch.
