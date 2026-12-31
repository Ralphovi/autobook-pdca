# Build notes: issue #302, recovery specification (v1, draft)

Base: worktree HEAD `252d303`. Docs only. `patch.diff` has two files:

- `docs/design/specs/recovery/v1.md` (new, lines 1-1010)
- `docs/design/specs/README.md:23` (index row: Recovery, v1, draft)

The precondition holds: `docs/design/specs/apply-in/v1.md` is in the tree.
No external dependency was missing.

## Where each brief criterion is

| Criterion | Where in `recovery/v1.md` | Source in 0005 (`docs/design/proposals/draft/0005-beancount-ledger.md`) |
|---|---|---|
| 1 journal | :82-226 (R1) | §10.4 :2224, §10.5 :2423, §10.6 :2480 |
| 2 evidence | :228-276 (R2) | §10.4 :2361-2381, §18.1 :3431 |
| 3 retries | :278-323 (R3) | §18.1, §10.3 step 6 :1730 |
| 4 commit set | :325-365 (R4) | §10.4 :2382-2385 |
| 5 reapproval | :367-415 (R5) | §18.1, §10.4 :2367-2371 |
| 6 footprint | :417-501 (R6) | §8.2 :1441 |
| 7 recovery table | :503-636 (R7) | §10.3, §10.4, §10.6 |
| 8 resolve | :638-770 (R8) | §10.4 :2361-2413, §4.2 :236, §4.3 :281 |
| 9 graduation tests | :782-915 | |
| 10 index, front matter | :1-11, `README.md:23` | |

## Decisions to check at sign-off

0005 leaves these to this spec. The spec lists the chosen ones under *Open
questions* (:917-976).

1. **A commit set is holds in both directions** (a strongly connected
   component), across batches.
   Rejected: any link joins two rows. Then rejecting a holder also rejects the
   row it merely holds, and the user has to book that line by hand. The brief
   asks whether rejecting one releases a one-way link. With this choice it does.
2. **Evidence records every account the entry posted to** (:242).
   Without it, apply-in's *A lost entry* rule counts every own account, so far
   more rows are queued.
3. **Only the row's own check inputs are kept** (:243-252), not the whole
   journal. A copy of the other lines would outlive their statements, which the
   review rubric treats as a defect. The cost: other rows, config and the ledger
   are read as they are at `resolve` time.
4. **"Never in the kept file" cannot be told from a deleted entry** (:450-457).
   The evidence has what was rendered, not which version the user kept. So the
   row stays `unverified` and the user books the line by hand, even where the
   ledger is byte-identical to step 1. This is safe but awkward. Releasing it
   automatically would need a new status and a proof that no save carried the
   entry elsewhere.
5. **Only three things rule an entry out** (:459-485): the unchanged step-1
   file (creates only), a validated claim, and ownership. Amount and
   fingerprint rule nothing out. This widens apply-in W23, which names
   "fingerprint or amount". A lost **match** therefore holds widely until the
   user decides it.
6. **The row's own write is recognised by read-back**, not by fingerprint
   (:288-291), so a narration edit does not end it. apply-in says "as written".
7. **`resolve` leaving rows `unverified` exits 0** (:749-756). Exit 4 would tell
   the driver to stop on a run that did what it was asked.
8. **`preimages.kind = conflict`**: 0005 uses it (:2364), but the CHECK at
   `src/autobook/staging.py:228` allows only `before` and `rejected`. The spec
   follows 0005 and names the gap. #38 has to change the column.
9. **`resolve` checks no closing balance** (:683-685). This follows 0005
   :2371-2374, which lists the batch assertions. A reviewer may raise it under
   the idempotency class. Rows are still never `applied` on ID presence alone.

## Follow-ups to file (nothing outside the two files was edited)

Review-file spec (`docs/design/specs/review-file/v1.md`):

- **G1** (:885): the commit set is now defined, cycles included. Edited or lost
  entries and cross-batch pairs are decided, no longer refused. A one-way hold
  releases when the holder is rejected.
- **C172** (:2463): after the edits, both rows are rejected with exit 0, not
  exit 5.
- **C195** (:2479): `u` on Z's line is allowed if Z's file is unchanged since
  step 1. The case needs to say which file Z is in.
- **C196** (:2480): stays refused. It is a lost **match**, so the file rule
  does not apply. Of C195 and C196, only C195 changes.
- **C220** (:2492): with the first file and the second-row file, `x` rejects
  `1c3e5a` alone, exit 0, because `5e7a9c` does not hold it back.
- **L4** (:856): allow `u` on lines whose entries R6 rules out.
- **Open question 35** (:2776): confirmed, evidence records posted accounts and
  the claim. **36** (:2790): settled by R4 and R6. **52** (:2917): answered by
  R6.
- **E4** (:2065): the account column of an `unverified` create should show the
  booked destination (R5).

apply-in spec:

- A claim needs the step-1 file list, or apply cannot use R6's file rule.
- W23 must widen to every possible entry, and the "Nothing else waits" sentence
  (:848) goes with it.
- Align "as written" for a row's own write with read-back at `resolve`.

Staging (#38): columns for the R2 fields; `preimages.kind` gets `conflict`.

Still open: completion of a statement after `resolve`; booking a never-written
line; the journal of the bookmark write (#274); S2 groups (question 55).

## Verification

**Red to green.** `test -e docs/design/specs/recovery/v1.md` fails on the base
(the file did not exist) and passes with the patch. The brief names no test
file, so none is shipped. C4-verify reporting UNVERIFIABLE (exit 77) is
expected.

**Gate.** `nox -s gate` on the final tree exits 0: fmt, lint, types,
test-3.14 (3289 passed, 15 deselected), licences, typos, docs (260 relative
links, 0 broken).

- An earlier run had one failure,
  `tests/test_review_file.py::test_hostile_staged_text_renders_its_row_on_one_line`,
  with a traceback from a socket server thread on stderr. It passed on rerun
  with no code change. It looks intermittent and unrelated to a docs change; I
  did not investigate it.
- `licences-3.14` needs network access to PyPI.

**Git status.** Tracked changes are the two files only. The new file is marked
intent-to-add in the worktree so that `git diff` and `docs_links` see it. With
`--untracked-files=all`, `.claude/*` and `.mcp.json` also show. They are
sandbox placeholder devices, not part of the change. Criterion 10 should be
re-checked outside the sandbox.

## Refuting my own test

- **(a) Genuine red?** Only for existence: without the patch the file is
  missing. The gate would pass without the spec too. I did not revert and
  re-run it; the red state is the base, where the file is absent.
- **(b) Production path?** No. There is no production code for recovery or
  `resolve` yet (#38, #39). Nothing executes these rules.
- **(c) Fixture includes the fault?** Not applicable to an executed test. The
  spec's tests each name a crash or edit point, but they are text until #38
  implements them.

So **the correctness of the rules is not mechanically verified**. A green gate
shows the document is well formed and its links resolve. The rules, the
decision table and the test expectations were checked by reading only. None of
the graduation tests has been run, so expect some to need correction when #38
writes them. The places most worth a second reading are decisions 1, 4 and 5,
the M-rows of R7, and the expected exit codes in the test tables.
