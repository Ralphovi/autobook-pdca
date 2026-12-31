# Build notes: issue #302, recovery specification (v1, draft), iteration 4

Base: worktree HEAD `252d303`. Docs only. `patch.diff` has two files:

- `docs/design/specs/recovery/v1.md` (new, 1564 lines), called `rec` below
- `docs/design/specs/README.md:23` (index row: Recovery, v1, draft)

The precondition holds: `docs/design/specs/apply-in/v1.md` is in the base. The
brief names no test file, so none ships. I started from the iteration 3 patch
(438 lines added, 198 removed against it; 125 graduation tests became 171).

## For you to decide

1. **The docs gate will be red in Check again.** It is a harness fault and not
   the patch. See the next section.
2. **How widely a lost match holds** (`rec:1399`, open question 6). One deleted
   entry of an `unverified` match can make every match to a hand-written entry
   wait. Safe, but maybe not usable. Held for you since round 3; rule unchanged.
3. **An undo that never reached the ledger still returns `m1` to `pending`**
   (`rec:1413`, open question 10, test RS30). Also held for you, also unchanged.
4. **Recovery keeps the journal after an exchange back** (`rec:1463`, open
   question 22), while a live run that does the same leaves none. After a save
   into the pre-image (M16a) the batch waits for `resolve`, although the ledger
   never kept it.
5. **An unreadable journal has no way out in v1** (`rec:847`, *Gaps*
   `rec:1476`). Every command that writes stays blocked. I did not invent a
   command for it: 0005 has none.

The other choices v1 makes are numbered under *Open questions* in the document.
New in this round: 20 to 23. Reworded or extended: 6, 10, 14, 15, 16 and 19.

If this round does not converge either, the brief names criteria 7 and 8 (R7 and
R8) as the natural cut.

## The red docs gate is a harness fault and will come back

NEEDS-HUMAN external dependency: gate worktree that tracks the files a patch adds (pdca-harness#1119) — C4-ci cannot go green in Check for this patch: `docs_links.py` accepts only files in Git's index as link targets, and the driver applies `patch.diff` without indexing the new file, so `README.md:23` is reported as a broken link

- The driver's `_apply` (`src/pdca_harness/worktree.py:510`) is a plain
  `git apply`. Nothing in the patch can change that. Dropping the link would
  turn the gate green, but criterion 10 asks for the index entry, and every
  other row there is a link. The fault is on record in this instance's
  `process/act-log.md:211` and `:228`.
- Shown here both ways, on the final text. New file not in the index: 1 broken
  link, `README.md:23`. In the index: 266 links, 0 broken.
- **With the file in the index (`git add -N`), `engine/nox.sh gate` exits 0**:
  all 8 sessions, 3289 tests passed, 0 docs problems. The hashes of both files
  were the same before and after that run.
- To confirm: `git add -N docs/design/specs/recovery/v1.md`, then
  `./engine/nox.sh gate`. Or look at GitHub CI, where the file is committed.

```toml
[[doctor.checks]]
id    = "gate-tracks-added-files"
cmd   = "grep -qE '\"apply\", *\"(--index|--intent-to-add|-N)\"' src/pdca_harness/worktree.py"
hint  = "upgrade to a pdca-harness release that fixes #1119 (the gate tree indexes files a patch adds); until then a patch that adds and links a doc fails C4-ci"
level = "WARN"
```

(The `cmd` exits 1 today. It guesses how the fix will look, so adjust it to the
real one.)

## Carry-forward: what changed for each finding of iteration 3

| Finding | Rule now | Tests |
|---|---|---|
| C5: an edited sibling is hidden on later retries | R3 (`rec:376`): "as written" is read from the rendered fingerprint, whatever the row's status. `applied_hash` must not take its place | RT7, RT8 |
| T5: a regular file put in the place of the pre-image | R7 (`rec:668`): same device and inode, "whatever it holds". path-edit has a third variant (`rec:1148`) | T12i-b, T12i-d, T14i, T16i, T12h-b, T12h-d |
| RS19 used a corrected export and no rejected one | none needed | RS19 |
| No test changes a kept pre-image | R7.1 (`rec:788`, `:793`): which ones count, and that a save made during the checks comes back to the owned path | T12b-kept, T12b-own, T12a-forget, RS14, RS33 |
| No test has a closing balance | none needed. New setup C | T12a-asserted, T12a-deferred, T12b-failed, RS32 |
| A committed journal gives `resolve` two answers | R8 (`rec:827`): the first row that applies decides. It cleans up **and** does what was asked | KP2a to KP2d |
| `resolve` has no row for an unreadable journal | R7 defines "unreadable" (`rec:651`), R8 refuses with exit 4, or 2 for another store's | BT2, BT8 |
| An identical entry makes a real removal count as "still present" | R8.2 (`rec:994`): counted. The journal records how many entries read the same before the undo | JT2, RS27, RS28, RS29 |
| High: `resolve` commits without making the exchange durable | R8 (`rec:856`): `fsync` the file, then its directory, before the commit. R1 (`rec:262`): the commit itself must be durable | DT1 to DT8 |
| Low: a wrapped line can pass for Autobook's own text | R8 (`rec:914`): `resolve` breaks the lines itself and marks every piece | RS26a, RS26b |
| C3: prior art | nothing to change. `git log --all` finds no commit that touches a recovery specification or any path with "recovery" in its name | |

## What I found and fixed beyond the findings

- **`resolve` wrote a file into the ledger's directory.** 0005 §4.2 says it
  writes "staging and the journal directory, never the ledger" (`0005:250`). The
  version file is now beside the journal (`rec:896`), which holds the same bytes
  in a `0700` directory. The rule for an inherited ACL is gone with it, and so is
  its exit 4. Because the old text reused `scratch_path`, I also had to say who
  removes a leftover there (RS38).
- **An interrupted undo could never end** where a row of its batch and a row of
  another batch hold each other: every `resolve` would have "split the set" and
  exited 4, and `--reject` is refused while the journal is there. R4 item 4
  (`rec:450`) and R8.2 (`rec:1021`) now limit the split rule to the batch
  (RS37, open question 23).
- **Recovery removes the file that `scratch_path` names.** Nothing tied that
  path to a name. R1 now does, so a damaged journal cannot get another file
  deleted (BT2).
- The first check of the review file comes before recovery (0005 §10.4). R7 did
  not say so (BT10).
- Three rules had no test: which operations have a journal (JT8), a sibling
  counts outside its source account (RT9), a possible counterpart waits (FP7).
- Setup C could not be built at first: with its extra −5.00 entry, admission
  would have rejected the statement. Its balance is now set from the day before.

## Follow-ups to file (nothing outside the two files was edited)

- **Review-file spec**
  - G1: its three refused cases are now decided (R4).
  - L4: `u` can be allowed on lines whose entries R6 rules out.
  - Show an `unverified` create with its booked destination, and say that this is
    the "stored destination" of R4 there.
  - C172, after each edit: both rows `rejected`, exit 0. C195: `u` on Z's line is
    allowed if Z's file is unchanged since step 1; the case has to say which file
    Z is in. C196: stays refused, since a lost match rules out nothing by file.
    C220: `x` rejects `1c3e5a` alone, exit 0, in both files.
  - Open questions 35 (confirmed), 36 and 52 (settled).
- **apply-in**: R12 stores the rendered fingerprint with the row. A claim carries
  the step-1 files, or apply cannot use R6's file rule. W23 widens to every
  possible entry, if you keep that rule (decision 2). FP2 and FP3 cannot pass
  before that.
- **#38**
  - Columns for the evidence of R2 and for the rendered fingerprint.
  - `preimages.kind` gets `conflict` (`src/autobook/staging.py:228`).
  - A durable commit: `staging.py:519` and `:547` open SQLite with its defaults
    (rollback journal, `FULL`). SQLite's own page says that this "is not
    necessarily durable across a power loss" and names `EXTRA`.
  - What a person does with an unreadable journal.
- **#39**: the shape of the undo request, the two counts included.
- **#274**: what the journal of a bookmark write holds.

## Alternatives I rejected

- **Leave out the index link** to get a green gate: one line less, but criterion
  10 is then not met.
- **Keep the version file beside the owned file**: no change to the text, but it
  contradicts `0005:250` and needs the ACL rule, its exit code and its test (about
  8 lines, now removed).
- **Ask the user about every identical entry** instead of counting (R8.2): saves
  two journal fields and about 10 lines, but asks about an entry that Autobook
  can tell apart, and a wrong answer leaves a row `applied` without an entry.
- **Read the split rule strictly** (R8.2): saves R4 item 4 (3 lines) and one
  test, but an interrupted undo can then block the store until the user has put
  the removed entries back.

## Where each brief criterion is (lines of `rec`)

| Criterion | Where | Source in 0005 |
|---|---|---|
| 1 journal | R1, :85 | §10.4 :2224, §10.5, §10.6 |
| 2 evidence | R2, :290 | §10.4 :2361, §18.1 |
| 3 retries | R3, :356 | §18.1, §10.3 step 6 |
| 4 commit set | R4, :422 | §10.4 :2382 |
| 5 reapproval | R5, :472 | §18.1 :3493 |
| 6 footprint | R6, :540 | §8.2 :1441 |
| 7 recovery table | R7, :639 (M00 at :681, M01 to M24 at :699-766) | §10.4 :2298, §10.6 |
| 8 resolve | R8, :819 | §4.2 :250, §10.4 :2361-2410 |
| 9 tests | :1089-1380, the map at :1163 | |
| 10 index, front matter | :1-11, `README.md:23` | |

## Refuting my own evidence

- **(a) Genuine red?** For existence only. The file is absent at `252d303`
  (`git cat-file -e` fails) and present with the patch. The gate shows only that
  the document is well formed. It says nothing about the rules.
- **(b) Production path?** No. Recovery and `resolve` have no code yet (#38,
  #39). C4-verify reports UNVERIFIABLE (exit 77), as the brief expects.
- **(c) Fixture includes the fault?** Not applicable: no test was executed. The
  171 graduation tests each name a crash or edit point, but they are text.

**Checked by script:** M00 and the 24 combinations, each once. Every reachable
row and branch has a test; M09, M11, M13 and M15 have none, since they cannot
occur. No test name is used twice or missing from the requirement map. Constant
column counts in 25 tables. All 40 link labels and their anchors. Both JSON
blocks parse. All quoted passages are verbatim in 0005, apply-in or the
review-file specification. gitleaks finds nothing in either file (8.21.2 here,
the hook pins 8.30.1). `patch.diff` applies to a fresh index of the base and
gives the same two blobs.

**Checked by reading only:** the rules and the expected results. The setups most
worth a second look are RT7 and RT9 (two rows meeting in Savings, with and
without its bookmark), C (closing balances) and L (one review file applied
twice).

## Housekeeping

- `git status --untracked-files=all` here also lists `.claude/*` and `.mcp.json`.
  They are sandbox placeholders and not in the patch.
- The worktree's index has the new file as intent-to-add, from the gate runs.
- Two scratch index files are in the ignored `.nox/`. Gate logs and check scripts
  of this session are under `$TMPDIR`, outside the two roots I was given. I
  noticed late and removed nothing, since cleanup is not mine to do.
- One `sed` read of the brief was refused by the permission rules. I read the
  whole brief with the normal file reader instead.
