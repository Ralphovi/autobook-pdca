# Build notes: issue #302, recovery specification (v1, draft), iteration 2

Base: worktree HEAD `252d303`. Docs only. `patch.diff` has two files:

- `docs/design/specs/recovery/v1.md` (new, 1187 lines), called `rec` below
- `docs/design/specs/README.md:23` (index row: Recovery, v1, draft)

The precondition holds: `docs/design/specs/apply-in/v1.md` is in the tree. The
brief names no test file, so none ships.

## The red gate of iteration 1 is a harness fault and will come back

NEEDS-HUMAN external dependency: gate worktree that tracks the files a patch adds (pdca-harness#1119) — C4-ci cannot go green in Check for this patch: `docs_links.py` reads `git ls-files`, and the driver applies `patch.diff` without tracking the new file, so `README.md:23` is reported as a broken link

- `.github/docs-check/docs_links.py:291` counts only tracked files as link
  targets. The driver's `_apply` (`src/pdca_harness/worktree.py:501`) is a plain
  `git apply`. #300 and #301 failed on the same single link.
- With the file tracked (`git add -N`), `engine/nox.sh gate` exits 0 here: all
  8 sessions, 3289 tests passed, 262 links with 0 broken, 7 ADRs with 0 problems.
- After that run I changed only the indentation and link form of one list item
  (open question 10) and re-ran `docs_links`, `lint_docs` and `typos`: clean.
- I did not drop the index link to turn the gate green. Criterion 10 asks for
  the index entry, and every other row has a link.
- To confirm: `git add -N docs/design/specs/recovery/v1.md`, then
  `./engine/nox.sh gate`. Or look at GitHub CI, where the file is committed.

```toml
[[doctor.checks]]
id    = "gate-tracks-added-files"
cmd   = "grep -qE '\"apply\", *\"(--index|--intent-to-add|-N)\"' src/pdca_harness/worktree.py"
hint  = "upgrade to a pdca-harness release that fixes #1119 (the gate tree tracks files a patch adds); until then a patch that adds and links a doc fails C4-ci"
level = "WARN"
```

(The `cmd` guesses how the fix will look. Adjust it to the real one.)

## Carry-forward: what changed for each finding

| Finding | Change |
|---|---|
| No source for the journal's review ID | `approved_in` is gone from the journal. The reference is the row's `proposal_id`: review-file R3 allows at most one record with a non-null `approved` per row, and `propose` and `decide` refuse while a journal exists. R1 says who fills each field. Test JT4 |
| `resolve` promises exit 4 for a concurrent change and defines no check | R8, *The last comparison*, for all four forms and after every confirmation. RS14, RS15 |
| Cross-batch groups tested only through `--reject` | CS7 (one fails, neither applied), CS8 (both pass, one transaction, kill before the commit), each run naming either batch |
| `resolve` marks a create `applied` beside a hand-booked duplicate | R8.1 repeats W29, W30, W32, W33, W34. RS11 to RS13. Open question 12 |
| RT1 and RT3 do not test R3 | With W29 in `resolve`, RT1 now fails without the sibling rule. RT3 pins the listing. RT5 and RT6 pin the fingerprint rule. R3's *Observable* is rewritten |
| R3 and R4 contradict each other on holds | Holds are found before R3 leaves anything out. CS9 |
| `removed_hash` is not used by any rule | It counts as "still present" in R8.2. The question shows the removed text and likely copies. RS16, RS17. Open question 16 |
| "Never in the kept file" has wrong rows | Defined by its condition, with rows as examples only. FP5a, FP5b |
| JT1 and JT2 do not pin the field list; *Before the table* untested | JT1 and JT2 check every field. BT1 to BT7 |
| Pre-image path may be a symlink or FIFO | R7, *How a path is read* and *Before any exchange back*; branches M16d and M12i. BT7, T08-link, T12i, T16d |
| Metadata tests are all `chmod` | "meta-edit": each such test runs four times (mode, ACL, extended attribute, group) |
| No test that a relinquished entry survives an undo | T12a-kept, RS18 |

The findings held for a human are not decided here. Two of them are now stated
under *Open questions* so that they are visible: the booked destination governs
a reapproval (13), and an undo releases the hold of a lost match (10).

## Where each brief criterion is (lines of `rec`)

| Criterion | Where | Source in 0005 |
|---|---|---|
| 1 journal | R1, :82 | §10.4 :2224, §10.5, §10.6 |
| 2 evidence | R2, :247 | §10.4 :2361, §18.1 |
| 3 retries | R3, :297 | §18.1, §10.3 step 6 |
| 4 commit set | R4, :349 | §10.4 :2382 |
| 5 reapproval | R5, :395 | §18.1 :3493 |
| 6 footprint | R6, :445 | §8.2 :1441 |
| 7 recovery table | R7, :544 | §10.4 :2298, §10.6 |
| 8 resolve | R8, :701 | §10.4 :2361-2410 |
| 9 tests | :889-1068 | |
| 10 index, front matter | :1-11, `README.md:23` | |

## Decisions to check at sign-off

1. **A commit set is holds in both directions**, across batches. Joining rows on
   any one-way link was rejected: rejecting a holder would also reject the row
   it merely holds.
2. **`resolve` runs five step 3 searches** that 0005's "as the read-back would"
   does not name, on the ground of 0005 :3749. The cost: a genuine second payment
   of the same amount needs a new review and an `a` before the row passes.
3. **Only three things rule a lost entry out**: a file unchanged since step 1
   (creates only), a validated claim, ownership. So a lost match holds widely.
4. **A row never written stays `unverified`**, and the user books it by hand. The
   evidence cannot tell it from a deleted entry.
5. **Rows left `unverified` are exit 0.** Exit 4 would tell the driver to stop
   on a run that did what it was asked.
6. **A fingerprint on an entry with another row's ID does not count as present**
   in `resolve` of an undo. 0005 does not say. Otherwise two identical payments
   would block each other's undo.

## Follow-ups to file (nothing outside the two files was edited)

- **Review-file spec**: G1 (the three refused cases are now decided), L4 (allow
  `u` on lines whose entries R6 rules out), C172 (both rows rejected, exit 0),
  C195 (`u` on Z's line is allowed if Z's file is unchanged since step 1; the
  case must say which file Z is in), C196 (stays refused: a lost match), C220
  (`x` rejects `1c3e5a` alone, exit 0, in both files). Open questions 35
  (confirmed), 36 and 52 (settled). E4 should show the booked destination.
- **apply-in**: a claim needs the step-1 file list, or apply cannot use R6's
  file rule. W23 must widen to every possible entry. Align "as written" for a
  row's own write with the read-back at `resolve`.
- **#38, staging**: columns for the evidence fields of R2; `preimages.kind` gets
  `conflict` (0005 :2364 uses it, `src/autobook/staging.py` allows only `before`
  and `rejected`).
- **#39**: the shape of the undo request (R1, *Who fills it*).
- **#274**: what the journal of a bookmark write holds.

## Refuting my own evidence

- **(a) Genuine red?** Yes, for existence only: the file is absent at `252d303`
  (`git cat-file -e` fails) and present with the patch. The gate itself is green
  without the patch too, so it proves only that the document is well formed.
- **(b) Production path?** No. Recovery and `resolve` have no code yet (#38,
  #39). C4-verify reports UNVERIFIABLE (exit 77), as the brief expects.
- **(c) Fixture includes the fault?** Not applicable: no test was executed. The
  graduation tests each name a crash or edit point, but they are text.

By script I checked: 24 distinct combinations plus the committed row, no
duplicate test names, constant column counts in every table, resolved link
labels and anchors, and JSON that parses. **The rules and expected results
themselves were checked by reading only.** The setups most worth a second look
are CS7 and CS8. W23 keeps rows of different batches apart at apply, so they make
two rows hold each other by configuring a clearing account afterwards.

`git status --untracked-files=all` in this sandbox also lists `.claude/*` and
`.mcp.json`. They are sandbox placeholders and not in the patch.
