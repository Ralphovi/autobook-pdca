# Build notes: issue 309 / own-entry-dash-keeps-judgement (iteration 4)

`v1.md` is `docs/design/specs/review-file/v1.md`, `recovery` is
`docs/design/specs/recovery/v1.md`, `0005` is
`docs/design/proposals/draft/0005-beancount-ledger.md`. Line numbers are on the patched file
unless marked "base". The base is the worktree's `HEAD`, `66bd794`, the tip of a stack that
already holds #292, #293, #294, #299 and #303. The brief counts lines on `origin/main`
(`57a9443`).

## For sign-off: decide these

1. **Is a trace through the specification enough evidence (C4)?** This finding stopped all
   three earlier rounds, and no build can remove it. The patch is specification text, and
   `decide` still refuses every file with a `u` (`src/autobook/pipeline/decide.py:1009-1016`,
   deferred to #127). The trace is under *To validate by hand*. The reviewer could not run
   the table checkers, because `results/issue_199/` is not among its inputs; their output is
   under *Checks*.
2. **One step of C213 differs from the brief.** The brief saves `x` on `3b5d7f`. #303 removed
   that from this base. C213 gets to the same proof, a visible `u` in the next review, through
   `autobook resolve --reject` (*C213's changed step*).
3. **Check (b) fails as the brief writes it, also on the base without the patch.** Its
   checkers still know the decision `reject`, which #303 took out of the table. Without that
   value they pass, and no outcome changed (*Checks*).
4. **The rule goes beyond the issue**, as the brief says. A `u` that the user clears on the
   own entry's line withdraws nothing while the row is `unverified` (*Extension*).
5. **No case shows the rule for a row's own create** (*No case for the create*).
6. **The patch needs the stack below it.** 3 of its 4 hunks do not fit `origin/main`, and
   C213's new step rests on texts that only #303 brings (C246, and *A rejected row* in 0005
   §11.2). The brief says "no prerequisite"; that no longer holds.

## What changed since iteration 3

- **C213 no longer uses `s`.** Iterations 1 to 3 put `s` where the brief has `x`. That hid the
  point of the step: under an `unverified` row the line reads `-` either way, so the kept
  judgement showed only in the review record. It also put C213 into the table's `skip` row,
  which check (c) then printed. The new step shows the `u`, the `skip` row is untouched, and
  (c) prints nothing.
- **C213's `autobook-id` variant cites the text that states the search order**, architecture
  ch. 5, *Correlator*. Round 3's adversary noted that 0005 §11.2 does not state it.
- **R5 says how the user can end the protected coverage** (`v1.md:1507-1508`). Round 1's
  adversary found that nothing told a user that a cleared `u` is ignored there.
- The rule itself and C214 say what they said before, in clearer sentences.

## Changes, all in `v1.md`

| Base | Patched | Change | Criterion |
|---|---|---|---|
| 857 | 857 | decide table, `unverified` with `keep`, `omitted`: adds C213, C214 | 6 |
| 1494-1496 | 1494-1503 | R5: the rule. Replaces "`decide` goes by the own entry the row has under the writer lock, as L4 does (C212)" | 1, 3 |
| 1496-1497 | 1505-1510 | R5: a cleared `u` on such a line withdraws nothing, and how the coverage can be ended; every other line follows the rules as before | 1, 2 |
| 1499-1502 | 1512-1517 | R5: "where the user has cleared a `u`" now adds "on a line that does not hold the own entry". Without it, the sentence contradicts the rule | 2 |
| 2218 | 2233 | *Conformance*: "C210 to C214" | 6 |
| after 2825 | 2841 | C213 | 4 |
| after 2825 | 2842 | C214 | 5 |

L4 (`v1.md:894-924`) is unchanged. The brief allows a pointer sentence there; I added none,
because R5 names L4 and says how the two differ.

**Why this fix.** The review record keeps the identity of every entry on a line
(`v1.md:626-639`), and staging keeps the row's own one. Comparing the two needs no ledger, so
losing the entry cannot change the answer. R5 already treats a `held_match` of `chosen` that
way (`v1.md:1462-1467`).

## C213's changed step

The brief: save `x`, the row becomes `rejected`, the next review has the offer
`evidence_only` and shows `u`. On this base no review file rejects a row (`v1.md:856`), `x`
aborts (`v1.md:1740-1745`), the offer is withdrawn (`v1.md:159`) and a rejected row is in no
review (C244).

C213 now takes the one route #303 left. The user puts back T alone, `resolve --reject`
rejects the row, `propose` finds T and brings the row back, and the user puts back the copy.
The next review shows their line with `u`. Without the rule it would show `-`.

| Step | Source |
|---|---|
| `--reject` clears the approval, the claim and the row's evidence; the entry stays the user's | 0005:2388-2392, `recovery:1427-1443` |
| That does not touch the judgement: the row's evidence has no field for it | `recovery:354-372` |
| Only a changed memo ends a judgement, "in **every** state", `rejected` included | 0005:3565-3576, `v1.md:1482-1483` |
| `propose` finds one candidate, so the row is `pending` with T as its match | 0005:2920-2924, C246 |
| The judgement does not hide T from that search; it counts only in the closing-balance check | 0005:2053-2056 |
| With the copy back, their line is not the proposed match's, so `u` is legal and the row line is `?` | C192, `v1.md:1286-1308` |

- **Not stated in the case:** which offer the returned row has. *Open questions* 61
  (`v1.md:3430`) leaves that open. `u` is legal under each offer it could get
  (`v1.md:1396-1403`).
- **Lost against the brief:** a file with a decision on the row that moves the judgement into
  its own record, after the entries are back. C214 shows that move instead.
- **Criterion 6** also wants C213 in the table row for `unverified` with `reject`. That row no
  longer exists.
- `propose` does not search rejected rows in code yet (#38), so this step is specification
  only, as C244, C246 and C247 are.

## C213's `autobook-id` variant

No rule forbids the brief's route, so I kept it. What it depends on:

- T is free for `3b5d7f`: a `rejected` row releases its claim, and "an `autobook-id` alone does
  not make an entry unavailable" (0005:1494-1506).
- `3b5d7f` is searched first. `propose` searches `pending` and `rejected` rows (0005:2510-2511)
  by post date, then proposal ID (`docs/design/architecture/05-building-block-view.md:894-896`,
  `src/autobook/pipeline/correlator.py:158-162`). So the case says that the other row's
  proposal ID sorts after `3b5d7f`'s, which answers round 1's finding.
- `u` is legal on T's line although Autobook wrote T. 0005:3698-3706 leaves such an entry out
  of the settlement evidence only while it has its `applied_hash` and its `autobook-id` names
  one entry. Here the copy carries the ID too, and T's row was never `applied`.

## Checks (criterion 7)

`B` is `v1.md` at `HEAD`, `V` the shipped file (SHA-256 `a9a9b6b5…`), `P` the file at
`HEAD^1`, before #303.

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
     controls, each on a table altered on purpose:
       a case ID that does not exist:               error, exit 1
       the changed row's outcome altered:           12 changed (--own unverified),
                                                    12 problems (--own pending)
       a `skipped` row's outcome altered:           12 problems

(c)  prints nothing        control, one word of C212 altered: prints that row
(d)  prints nothing        control, one word taken out of L4: prints it
     L4 is word for word identical

(e)  ./engine/nox.sh gate: exit 0; fmt, lint, types, test (4676 passed, 15 deselected),
     licences, typos and docs succeeded. Same checksum of V before and after the run.
     The patch changes v1.md only.
```

I did not change the checkers. To repeat the adapted run from the harness root:

```
python3 -I -B - V <<'PY'
import importlib.util, sys
s = importlib.util.spec_from_file_location("c", "results/issue_199/check-decision-table.py")
m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
m.DOMAINS["Decision"].remove("reject")
sys.exit(m.main(sys.argv[1]))
PY
```

The ownership script holds the same `DOMAINS` object, so the same line works there. The
lasting fix is to drop `"reject"` from line 23 of `check-decision-table.py`, in the harness.

**Commit hooks.** The target's hooks are a secret guard, not a formatter. I ran its scan,
`gitleaks stdin`, over the changed file: no leaks (a planted key is found). My version is
8.21.2, the hook pins 8.30.1. I did not run `pre-commit` itself.

## Extension beyond the issue

C192's last file with its `u` cleared, saved after T is gone, now withdraws nothing.
`review-file` wrote that `u`, so here the user did change the file. C212 already gives this
answer while T is there. The review record holds no marks (R3), so `decide` cannot tell this
file from C212's last review. The user can end the judgement only once the row is no longer
`unverified`; R5 now says so, and C213's returned row shows the `u` to clear.

## No case for the create

The rule covers a create through its proposal ID, but no case shows it. L4 refuses `u` on that
entry while the row is `unverified` (C194), and before the write the entry does not exist. The
only route Plan found: after an undo, the user puts the removed entry back, judges it with
`u`, removes it again and approves the create, which writes the same `autobook-id` once more.
Accept the limit, or ask for a case.

## Ruled out

- **Protect every `-` once the own entry is lost.** It satisfies C213 but breaks two stated
  outcomes: C195's U7 and the second half of C214.
- **Record the marks in the review record**, so that `decide` could tell a cleared `u` from a
  `-` that `review-file` wrote. The brief rules it out, since it changes R3's shape: a member in
  the table and the JSON example (`v1.md:539-556`, `:584`), in the record `review-file` writes
  (`src/autobook/pipeline/review_file.py:1006`), in the tests that hold such records (12 lines
  in 4 files name its neighbour `fx_offered`), and a rule for reviews recorded without it.
- **Ship a small model of R5 as a test**, to turn C4 green. It would run my reading of the
  rule, not `decide`, so its green result would prove nothing.
- **Keep `s` in C213.** See *What changed since iteration 3*.

## The three questions

There is no test file: the change is specification text only, as the brief expects.

- **(a) Genuine red?** Only as text. Without the patch, (a) prints 0 and the old sentence is
  there. No command shows that the rule is right.
- **(b) Production path?** No. No code changes, and no code reaches R5 while `decide` refuses
  `u` (#127). C4-verify should report UNVERIFIABLE (exit 77).
- **(c) Fixture includes the fault?** There is no fixture. The cases do contain the fault: T
  and its copy are deleted, edited, or lose their `autobook-id`.

## To validate by hand

| File saved after T and its copy are gone | Old R5 leaves | New R5 leaves |
|---|---|---|
| C213: C212's last review, as written | no judgement | T and the copy |
| C213: C192's last file, `u` cleared | no judgement | T and the copy |
| C214: as written, `u` on the fee | the fee | T, the copy and the fee |
| C214: the fee's `u` cleared | no judgement | T and the copy |

1. Read C212 (`v1.md:2840`) up to its last review: `-` on one line for T and its copy,
   `held_match` `null`, the judgement covering both.
2. Old R5 (base `v1.md:1494-1497`) looks for the own entry in the ledger and finds none. So the
   ordinary replacement applies (`v1.md:1458-1462`), which keeps only lines marked `u`.
3. New R5 (`v1.md:1494-1503`) compares `matched_entry` with the recorded `entries`, finds T's
   line, and its `-` ends nothing.
4. Check that C195's U7 (`v1.md:2828`) is unchanged: clearing the `u` on Z still ends Z's
   coverage, since Z is not the own entry.

## Possible follow-up, not in this patch

Round 3's adversary found that the protection stops when `resolve` marks the row `applied`.
0005:2380 states no new revision for that, so C212's last review could then be saved unchanged
and end the coverage. The brief limits the rule to `unverified` rows, and the base behaves the
same way.

## Housekeeping

Two temporary git index files, `pdca309-index.*`, are in the worktree's git-ignored `.nox/`; I
used them to check that `HEAD` plus the patch gives the shipped file. The untracked `.claude/*`
and `.mcp.json` in the worktree are sandbox placeholders, not part of the patch.
