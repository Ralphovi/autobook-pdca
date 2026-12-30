# Build notes: issue #302, recovery specification (v1, draft), iteration 3

Base: worktree HEAD `252d303`. Docs only. `patch.diff` has two files:

- `docs/design/specs/recovery/v1.md` (new, 1324 lines), called `rec` below
- `docs/design/specs/README.md:23` (index row: Recovery, v1, draft)

The precondition holds: `docs/design/specs/apply-in/v1.md` is in the tree. The
brief names no test file, so none ships. I started from the iteration 2 patch
and changed what its findings name.

## The red docs gate is a harness fault and will come back

NEEDS-HUMAN external dependency: gate worktree that tracks the files a patch adds (pdca-harness#1119) — C4-ci cannot go green in Check for this patch: `docs_links.py` reads `git ls-files`, and the driver applies `patch.diff` without tracking the new file, so `README.md:23` is reported as a broken link

- The driver's `_apply` (`src/pdca_harness/worktree.py:501`) is a plain
  `git apply`, so the new file is never tracked. Nothing in the patch can
  change that. Dropping the index link would turn the gate green, but criterion
  10 asks for the index entry and every other row has a link.
- With the file tracked (`git add -N`), `engine/nox.sh gate` exits 0 here: all
  8 sessions, 3289 tests passed, 263 links with 0 broken, 7 ADRs with 0
  problems. After that run I removed one pair of `**` inside a quotation and
  re-ran `docs_links`, `lint_docs` and `typos`: clean.
- The test that failed once in round 2
  (`tests/test_review_file.py`, a socket traceback on stderr) passed here. The
  patch changes no code, so I take it for a flaky test. I did not look into it.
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

## Carry-forward: what changed for each finding of iteration 2

| Finding | Rule | Tests |
|---|---|---|
| A fresh approval is checked against stale inputs | R5: `proposed_postings` is a field of its own and is replaced together with `gate` | RA4, RS21 |
| An undo misses the entry as first rendered | R2, *The rendered fingerprint*: staging keeps it apart from `applied_hash`, and `removed.rendered_hash` comes from it | RS23, RT6 |
| The version file has no permissions, no name, and could replace a save | R8, *Writing `previous_content` to a file*: `0600`, never widened, inherited ACL refused, new ULID, `RENAME_NOREPLACE` | KP5 (with umask and with a default ACL), RS24 (both paths saved) |
| Crash between the `rejected` record and the journal's removal | R1, *Recording a pre-image*: at most once per path, the first `kind` stays, a changed file is never recorded again. K6 is split into K6a and K6b | T06a, T08-rec, KP6 |
| Rollback tests are satisfied by a file hash alone | R7.1: the restarted ledger is never the baseline. New "plugin-edit": what the load returns changes and no file does | T12b-balance, T12b-error, T12b-read, each for `apply` and `undo` |
| No test has a row in `left_out` | R7.1 says what becomes of these rows. New setup L | JT1, JT5, T12a-left, RS25 |
| "Under the current rules" untested | R8.1 sets `approval_valid` | RS19 (hold), RS20 (trade rule), RS21 (gate) |
| The declined S1 dependency check, and `clearing_account` never non-null | none needed. New setup S | RS22, both answers |
| M12h and M12i tested on one exchange back each | none needed | T12h-b, T12h-d, T12i-b, T12i-d, T14i, T16i |
| Control characters in what `resolve` prints | R8, *Text that is shown* | RS26 |

## One finding held for a human that this round had to touch

The adversary's finding "the user can approve one account and have another
validated" was marked for a human. The gate fix rewrites the same rule, and the
old text broke `AGENTS.md` ("exactly the account ... shown there"), so I did not
leave it. R5 now says:

- the booked destination still governs;
- the review must **show** that booked destination for an `unverified` create;
- naming another account is refused (exit 5), which review-file R4 does already
  for a decision that is not the stored one.

It is still listed to confirm (open question 13). The alternative is that such
a row can only be rejected. It needs a change in the review-file specification
(below). Until then the row passes only where the review happens to show the
booked account.

The other held finding, that an undo releases the hold of a lost match, is
unchanged and is open question 10.

## Where each brief criterion is (lines of `rec`)

| Criterion | Where | Source in 0005 |
|---|---|---|
| 1 journal | R1, :82 | §10.4 :2224, §10.5, §10.6 |
| 2 evidence | R2, :263 | §10.4 :2361, §18.1 |
| 3 retries | R3, :327 | §18.1, §10.3 step 6 |
| 4 commit set | R4, :379 | §10.4 :2382 |
| 5 reapproval | R5, :425 | §18.1 :3493 |
| 6 footprint | R6, :493 | §8.2 :1441 |
| 7 recovery table | R7, :592 | §10.4 :2298, §10.6 |
| 8 resolve | R8, :754 | §10.4 :2361-2410 |
| 9 tests | :978-1192 | |
| 10 index, front matter | :1-11, `README.md:23` | |

## Decisions to check at sign-off

New in this round:

1. **A version file with an inherited ACL is refused** (exit 4), as 0005 does
   for the scratch file (:2280). So a default ACL on the ledger's directory
   blocks `resolve`, the only way to clear a conflict, until the user removes
   it. Stripping the ACL instead would avoid that, but departs from 0005.
2. **A file recorded `rejected` is not turned into `conflict`** by a later
   `resolve`. 0005 says "records every version it holds as a pre-image (`kind =
   conflict`)". The path is a key, and rewriting the row would lose what the
   rollback saw.

From before, unchanged:

3. A commit set is holds in both directions, across batches. Joining rows on a
   one-way link would also reject a row that is only held.
4. `resolve` runs five step 3 searches that 0005's "as the read-back would"
   does not name, on the ground of 0005 :3749.
5. Only a file unchanged since step 1 (creates only), a validated claim and
   ownership rule a lost entry out. So a lost match holds widely.
6. A row never written stays `unverified`, and the user books it by hand.
7. Rows left `unverified` are exit 0.
8. A fingerprint on an entry with another row's ID does not count as present in
   `resolve` of an undo.

## Follow-ups to file (nothing outside the two files was edited)

- **Review-file spec**: show an `unverified` create with its booked destination
  and the gate results of the booked postings, and say that this is the "stored
  destination" of R4 (E4). G1 (the three refused cases are now decided), L4
  (allow `u` on lines whose entries R6 rules out), C172 (both rows rejected,
  exit 0), C195 (`u` on Z's line is allowed if Z's file is unchanged since step
  1; the case must say which file Z is in), C196 (stays refused: a lost match),
  C220 (`x` rejects `1c3e5a` alone, exit 0, in both files). Open questions 35
  (confirmed), 36 and 52 (settled).
- **apply-in**: R12 must store the rendered fingerprint with the row. A claim
  needs the step-1 file list, or apply cannot use R6's file rule. W23 must widen
  to every possible entry. Align "as written" for a row's own write with the
  read-back at `resolve`.
- **#38, staging**: columns for the evidence fields of R2 and for the rendered
  fingerprint of an applied row; `preimages.kind` gets `conflict` (0005 :2364
  uses it, `src/autobook/staging.py:224-231` allows only `before` and
  `rejected`).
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

By script I checked: the committed row plus 24 combinations, no duplicate test
names (124 test rows), constant column counts in every table, resolved link labels and
anchors, JSON that parses, and that `patch.diff` applies to a clean copy of the
base and gives the same file. **The rules and expected results themselves were
checked by reading only.** The setups most worth a second look are L (the same
review file applied twice, then exit 3 in T12a-left because `q1` and `e1` have
new revisions) and T12b-read (one plugin change per operation that no balance
shows).

`git status --untracked-files=all` in this sandbox also lists `.claude/*` and
`.mcp.json`. They are sandbox placeholders and not in the patch.
