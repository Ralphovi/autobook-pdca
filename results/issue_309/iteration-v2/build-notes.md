# Build notes: issue 309 / own-entry-dash-keeps-judgement (iteration 2)

## For sign-off: decide these

1. **C213's `x` step is not built as the brief wrote it.** #303, already in this base,
   made it impossible. C213 uses `s` instead (*Departure*).
2. **Check (b) fails as written, on the base too, and check (c) prints one line.** Both
   come from #303 (*Checks*).
3. **The rule goes beyond the issue**: a `u` the user cleared on the own entry's line
   withdraws nothing (*Extension*).
4. **No case shows the rule for a row's own create** (*No case for the create*).

## What changed since iteration 1

Only the setup of C213's `autobook-id` variant (`v1.md:2836`). The rest of the patch is
the same as in iteration 1.

**The finding is right.** `propose` also searches for a `rejected` row and brings it back
if it finds exactly one candidate (`0005:2877-2880`, `0005:2920-2924`). T carries the date
of the line that created it, 2026-09-08, which is also `3b5d7f`'s date. So the proposal ID
decides which of the two lines is searched first
(`docs/design/architecture/05-building-block-view.md:894-896`,
`src/autobook/pipeline/correlator.py:158-162`). If the other line's ID came first, it
would take T back and `3b5d7f` would never hold it.

**The fix.** The case now says that:
- the other line has the same account, date and amount, and a proposal ID that sorts after
  `3b5d7f`'s;
- the next `propose` searches both lines by post date and then proposal ID, so `3b5d7f`
  comes first and takes T;
- the other row has no candidate left and stays `rejected`.

**For the human:** the search order is in the architecture chapter and the code, not in
0005 §8.2 or §11.2. The case states the order itself and cites §11.2 only for the search
of a rejected row. The code does not search `rejected` rows yet (#38), so this follows the
specified design, not today's behaviour.

**The other carried item (C4, red to green)** needs a human judgement: a docs-only patch
has no executable proof. The reviewer did not have the table checkers, so their output is
below.

## Base

The patch is against the worktree's `HEAD`, `66bd794` (the stack tip), not `origin/main`
`57a9443`. The stack already holds #292, #293, #294, #299 and #303. I did not test the
patch on `57a9443`. Line numbers below are on the patched file.

## Changes, all in `docs/design/specs/review-file/v1.md`

| Line | Change | Criterion |
|---|---|---|
| 857 | decide table, `unverified` with `keep`, `omitted`: adds C213, C214 | 6 |
| 859 | decide table, `unverified` with `skip`: adds C213 | 6, adapted |
| 1494-1504 | R5: the rule, replacing "`decide` goes by the own entry the row has under the writer lock, as L4 does" | 1, 2, 3 |
| 1506-1511 | R5: "where the user has cleared a `u`" now adds "on a line that does not hold the own entry". Without it, the sentence contradicts the rule | 2 |
| 2228 | *Conformance*: "C210 to C214" | 6 |
| 2836 | C213 | 4 |
| 2837 | C214 | 5 |

L4 is unchanged. The brief allowed a pointer sentence there; nothing in L4 needs one.

## Departure: C213's `x` step

The brief saves `x` on `3b5d7f`, gets `rejected`, then expects the offer `evidence_only`
and `u` on the line. After #303 no review file rejects a row (`v1.md:856`, C242), that
offer is withdrawn, and a rejected row is in no review (C244).

C213 saves `s` instead: accepted, the row unchanged, and the judgement still covers both,
now in that review's record. That keeps the point of the step, since without the rule
there would be no judgement left to keep. #303 made the same change to C191.

- **Lost:** the visible `u` in the next review. The line reads `-` either way while the row
  is `unverified`, so the case compares the review record.
- **Criterion 6** wanted C213 on the `unverified` with `reject` line, which no longer
  exists. It is on the `skip` line.
- **Why not "saved as written":** that would leave check (c) empty, but it records nothing,
  so "now in that review's record" would be lost.

## Checks (criterion 7)

`B` is `v1.md` at `HEAD`, `V` the patched file.

```
(a)  B: 0    V: 2

(b)  as written:
       check-decision-table.py          B and V: exit 1, uncovered cells; every one
                                        printed has Decision=reject
       check-table-ownership.py --diff  unverified: exit 1; pending: exit 1
         "FAIL: B: 60 cells not covered exactly once"
     with "reject" taken out of the checkers' Decision values, in memory only:
       29 rows, 2880 cells: 0 uncovered, 0 with more than one outcome       exit 0
       --own Status=unverified: 480 owned (0 changed), 0 problems           exit 0
       --own Status=pending:    480 owned (0 changed), 0 problems           exit 0

(c)  as written: one line differs, the `unverified` with `skip` line,
     Cases "C191" -> "C191, C213".
     with `reject` replaced by `skip` in the freeze's sed: prints nothing

(d)  prints nothing; L4 is word for word identical

(e)  ./engine/nox.sh gate: exit 0; fmt, lint, types, test (4676 passed, 15 deselected),
     licences, typos and docs all succeeded. The patch changes v1.md only.
```

(b) fails because the checkers in `results/issue_199/` still list `reject`, which #303 took
out of the table. I did not change them.

My first gate run failed in types, test and licences because the sandbox blocked PyPI. The
result above is from a second run with PyPI allowed.

I did not run the pre-commit hooks. They are a secret guard (gitleaks and a file-name
block), not a formatter.

## Extension beyond the issue

C192's last file with its `u` cleared, saved after T is gone, now withdraws nothing.
`review-file` wrote that `u`, so here the user did change the file. C212 already gives this
answer while T is there. The review record holds no marks (R3), so `decide` cannot tell
this file from C212's last review; doing so needs a new record member, which is out of
scope. The user can end the judgement only once the row is no longer `unverified`, and
after #303 that goes through `autobook resolve`.

## No case for the create

The rule covers a create through its proposal ID, but no case shows it. L4 refuses `u` on
that entry while the row is `unverified` (C194), and before the write the entry does not
exist. The only route Plan found: after an undo, the user puts the removed entry back,
judges it with `u`, removes it again and approves the create, which writes the same
`autobook-id` once more. Accept the limit, or ask for a case.

## Ruled out

- **Protect every `-` once the own entry is lost.** Satisfies C213, but breaks C195's U7
  and the second half of C214.
- **Record the marks in the review record.** Changes R3's shape; out of scope.
- **Give the other line in C213 a later date instead of a later proposal ID.** T would
  carry that later date, which no longer fits E4's T of 2026-09-08.

## The three questions

There is no test file: the change is specification text only, as the brief expects.

- **(a) Genuine red?** Only as text. On the base, (a) prints 0 and the old sentence is
  there. No command shows that the rule is right.
- **(b) Production path?** No. No code changes, and `decide` still refuses every file with
  a `u` (`src/autobook/pipeline/decide.py:1008-1016`, deferred to #127). C4-verify should
  report UNVERIFIABLE.
- **(c) Fixture includes the fault?** There is no fixture. The cases do contain the fault:
  T and its copy are deleted, edited, or lose their `autobook-id`.

## To validate by hand

1. Take C212's last review, assume T and its copy are deleted, and save it as written. Old
   R5: `decide` finds no own line, so the `-` ends the coverage. New R5: the recorded
   identity equals `matched_entry`, so the judgement stays.
2. C214, saved as written: old R5 keeps the fee only; new R5 keeps T, the copy and the fee.
   With the fee's `u` cleared, new R5 keeps T and the copy.
3. C195's U7: clearing the `u` on Z still ends Z's coverage, since Z is not the own entry.
4. C213's variant: follow the two lines through `propose` in the order the case gives.

## Housekeeping

I kept a copy of the base spec and the check logs in the sandbox's `$TMPDIR`. The
untracked `.claude/*` and `.mcp.json` in the worktree are sandbox placeholders, not part of
the patch.
