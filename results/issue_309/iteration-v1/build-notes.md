# Build notes — issue 309 / own-entry-dash-keeps-judgement

## For sign-off: three things to decide

1. **C213's second step is not built as the brief wrote it.** It cannot be on this base.
2. **Check (c) prints one line**, and **check (b) fails as written** on the base and on the
   patch alike. Both follow from #303.
3. **The rule goes beyond the issue** (a cleared `u`), and **no case shows the create
   branch**. Both were foreseen in the brief.

## Base

The patch is against the worktree's `HEAD`, `66bd794` (the stack tip
`pdca-integration/main-r3a2874d2eb44-b309`), **not** `origin/main` `57a9443`. The stack
already holds #292, #293, #294, #299 and #303. All `path:line` below are
`docs/design/specs/review-file/v1.md` on that tree, after the patch. I did not test
whether the patch applies to `57a9443`.

## Changes

| Line | Change | Brief criterion |
|---|---|---|
| 857 | decide table, `unverified` + `keep`/`omitted`: Cases add C213, C214 | 6 |
| 859 | decide table, `unverified` + `skip`: Cases add C213 | 6, translated (below) |
| 1494-1505 | R5: the rule. Replaces "`decide` goes by the own entry the row has under the writer lock, as L4 does (C212)" | 1, 2 |
| 1507-1512 | R5: "as where the user has cleared a `u`" now says "on a line that does not hold the own entry" | consistency (below) |
| 2228 | *Conformance*: "C210 to C214" | 6 |
| 2836 | case C213 | 4 |
| 2837 | case C214 | 5 |

- **1507-1512** is inside the freeze's gap but not in the brief's list. Without the added
  words the sentence says any cleared `u` under a `held_match` `null` row ends coverage,
  which the new rule contradicts for the own line.
- **L4 is untouched.** The brief allowed a pointer sentence. R5 no longer refers to L4
  except for the definition of the own entry, and nothing in L4 reads wrong without one.
- The rule takes the identity from staging and compares it with the review record the
  header names, as R5 already does for `held_match` `chosen`: it rests on what the
  review recorded, not on the ledger.

## Departure 1: C213's `x` step

The brief's step is: "Saved with `x` on `3b5d7f`: accepted, `rejected` … The next review
has the offer `evidence_only` and `u` on their line." After #303:

- no review file rejects a row (R6; the table's `rejected` line at 856; C242);
- the offer `evidence_only` is withdrawn (*Conventions*, *Offer*);
- a rejected row is in no review (*Conventions*, *Rejected row*; C244).

**What I wrote instead:** saved with `s`: accepted, the row unchanged, and the judgement
still covers both, now in that review's record. #303 made the same change to C191. It
keeps the point that matters: without the rule the file saved after the deletion would
have ended the judgement, and the `s` file would record none.

**What is lost:** the visible `u` in a later review. No file takes the row out of
`unverified` any more, and while it is `unverified` the line reads `-` with or without the
judgement. A later `autobook resolve` that validates the row might show a `u`; I built no
case on that, because it depends on recovery behaviour the brief does not cover.

**Criterion 6** asked for C213 on the `unverified` + `reject` table line. That line no
longer exists, so C213 is on the `skip` line instead, the decision C213 now uses.

I preferred `s` to "saved as written". "As written" would leave check (c) empty, but it
records nothing, so it loses the brief's "now in that review's record".

## Check output (criterion 7)

`B` is `git show HEAD:docs/design/specs/review-file/v1.md`, `V` the patched file, run from
the harness root.

```
(a)  B: 0    V: 2

(b)  as written:
       check-decision-table.py V            -> exit 1, uncovered cells, all Decision=reject
       check-table-ownership.py (both)      -> exit 1, "60 cells not covered exactly once" (reported for B)
     with "reject" removed from the checker's Decision domain, in memory only:
       check-decision-table.py V            -> 29 rows, 2880 cells: 0 uncovered, 0 multiple; exit 0
       ownership --own Status=unverified    -> 480 owned (0 changed), 0 problems; exit 0
       ownership --own Status=pending       -> 480 owned (0 changed), 0 problems; exit 0

(c)  freeze, verbatim: one line differs (765c765), the `unverified` + `skip` line,
     Cases "C191" -> "C191, C213".
     With the `reject` alternative in the sed changed to `skip`: prints nothing.

(d)  prints nothing.

(e)  ./engine/nox.sh gate: success (fmt, lint, types, 4676 tests passed / 15
     deselected, licences, typos, docs). The patch changes v1.md only.
```

The (b) failure comes from `results/issue_199/check-decision-table.py`: its `DOMAINS`
still lists `reject`, which #303 removed from the table. I changed no file in the harness.

C4-verify is expected to report UNVERIFIABLE (docs only). There is no test file.

I did not run the repo's pre-commit hooks. They are the secret guard (gitleaks and a
filename block), and `nox -s gate` covers formatting, lint, spelling and docs.

## Extension beyond the issue (name it at sign-off)

C192's last file with its `u` **cleared**, saved after T is lost, now withdraws nothing
(C213). `review-file` wrote that `u`, so here the user did change the file. C212 already
ignores it while T is there. The review record holds no marks (R3), so this file and
C212's last review look the same to `decide`. Separating them needs a new record member,
which is out of scope. The brief says the user can end the judgement once the row is no
longer `unverified` (C191). After #303 the only routes out are through `autobook resolve`,
so check you are content with that.

## No case for the row's own create

The rule covers a create through the proposal ID, but no case shows it. L4 refuses `u`
on that entry while the row is `unverified` (C194), and before the write the entry does
not exist. The only route found takes several manual steps: undo, put the removed entry
back, judge it with `u`, remove it again, approve the create, which writes the same
`autobook-id`. Accept the limit, or ask for a case.

## C213's variant: how T can be Autobook's

As the brief's note says. I found no rule that forbids it. One point worth checking: the
S1-trade-entry exemption from settlement evidence (0005 §10.3 step 7, §18.1) would keep a
lone T that Autobook created out of the evidence. It applies only where the `autobook-id`
resolves to exactly one entry, so with the copy present both count and C192's `u` is legal.

## Ruled out

- **Protect every `-` once the entry is lost:** satisfies C213, but breaks C195's U7 (a
  cleared `u` on Z's line must end coverage) and the second half of C214.
- **New member in the review record holding the marks:** changes R3's shape; out of scope.

## Before "done": the three questions

This is a specification change, so there is no executable test.

- **(a) Genuine red?** Textually only. With the patch reverted, (a) prints 0 and the old
  sentence is there (`HEAD` line 1494-1495). Whether the rule is right is not something a
  command shows.
- **(b) Production path?** Not applicable: no code changes. `decide` refuses every file
  with a `u` today (`src/autobook/pipeline/decide.py:1008-1016`, `# deferred: #127`), so
  the implementation is later work.
- **(c) Fixture includes the fault?** The cases include it: T and its copy are deleted,
  edited, or lose their `autobook-id`.

## Manual validation

1. Read C212's last review, delete T and the copy, save it as written.
2. Old R5: no line holds an entry `decide` can locate as own, the `-` falls under
   "covers an entry on a judgement line exactly where its line is marked `u`", and the
   judgement ends. New R5: the recorded identity equals `matched_entry`, so it stays.
3. C214: old R5 leaves the fee only; new R5 keeps T, the copy and the fee. With the fee's
   `u` cleared: T and the copy.
4. C195's U7 (a cleared `u` on Z's line) still ends Z's coverage, since Z is not the own
   entry.

## Housekeeping

The untracked `.claude/*` and `.mcp.json` in the worktree are sandbox placeholders, not
part of the patch. I made one scratch copy of the base spec at `$TMPDIR/B-v1.md`, outside
the two roots; nothing uses it.
