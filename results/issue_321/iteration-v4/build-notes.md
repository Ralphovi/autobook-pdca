# Build notes -- issue 321, spec-recovery-kept-state (iteration 4)

Base: `origin/main` at `57a9443`. `docs/design/specs/apply-in/v1.md` is in it, #303 is not.
Line numbers are in the new `docs/design/specs/recovery/v1.md` unless another file is named.
I checked the draft first: the SHA-256 of `results/issue_302/iteration-v4/patch.diff` is
`44fa092050cfbed16daf46a8e0a752549a4bcb8a6d6a93d8aacb98f21788f09e`, as the brief says.
There is no test file, since the brief names none.

This attempt starts from iteration 3's text and changes only what its reviews named and
what I found while checking those changes. The brief's carry-forward cuts its third finding
short, so I worked from the full reviews in `iteration-v3/`.

## What the carry-forward asked, and what became of it

| Finding | Change |
|---|---|
| C5: an edited entry whose ID was put back had a smaller footprint than one whose ID stayed on | The footprint follows the ledger as loaded, whatever edits led to it (:622). The row *Locatable again* points to the first row (:636). FP12 (:912) runs both histories and requires one result |
| OE4 cannot be set up once W23 is widened | OE4 is marked **until W23 is widened** and says why (:917); *Conformance* defines the mark (:792). OE7 (:920) takes its place: the same hold as booked, with both rows in one batch, so no `apply` stands between them |
| R4 does not say what `resolve B2` does with a holder in batch B | A run decides only sets that have a row of the batch it names. So it does not decide that holder, passing or not, and the listing names it and its batch (R4, item 3, :501, and the table, :516). CS14 (:893) is the reviewer's case. The archived draft's R8.3 says the same: "BATCH's `unverified` rows and every row of another batch that is in a commit set with one of them" |
| The durable-commit rule leaves out the records of a `rejected` file | New paragraph *Durable before the journal goes* (:305): it covers every record staging makes before a journal is removed, with or without a commit. The gap (:1002) and the test that #322 adds (:847) are worded the same way |
| "`decide` follows R6" does not say for which decisions | Limited to an `x` on an `unverified` row (:723, *Conventions* :76, question 6 :946). Any other decision is recorded as the review-file specification says, and `apply` checks the hold. FP13 (:913) shows it |
| C4 verification, and C4-ci red | Not a defect of the patch: the frozen log's one finding is the one the brief allows (*Falsifiability*). With both files indexed the whole gate passes (*Criterion 9*). I did not change the patch to work around it |

Found while checking these changes:

- **The footprint of an entry nobody has edited.** Only the old wording of *Locatable
  again* gave it ("as for a located entry: booked and current"), and the fix above reworded
  that row. The rule is now a sentence of its own (:639).
- **Question 14 claimed too much** (:981). For the lost row's own account,
  the entry of a created row is ruled out already, since it is not nobody's there
  (`apply-in` R5). So without the exemption, one deleted entry holds only the rows of
  **other** accounts.
- **No test noticed the file rule being applied to a match too.** That error would end a hold
  on an entry that may be the lost one. The entry N of FP11 (:911) now stands in the main
  file, which no edit touches, so FP11 fails with that error.
- **OE6** (:919) now says "without a `propose` in between": `propose` would make `e1` a match to
  the rejected row's entry.
- **The mode of the journal under its scratch name** had no test, as the security review
  said (Low). JT3 (:860) checks it.

## For the human

1. **NEEDS-HUMAN (brief, *Open questions*, 1): file the issue that widens `ai` W23.** No
   number was given, so the text names #38. I could not look on GitHub: `gh` has no
   credentials in my sandbox. The issue has to cover recovery as well as `apply`. W23 is at
   `apply-in/v1.md:629` and "Nothing else waits" at `:848`.
2. **The wide hold itself** (brief, *Open questions*, 2): question 6, :941.
3. **The own-entry exemption** (criterion 3): question 14, :981.
4. **A reapproved match keeps its old accounts.** All three rounds of reviews raised this, the
   security review as High each time, and the driver deferred it to you. A narrow path can
   book a transfer twice: a posting of the matched entry is moved to another of the user's
   accounts, the match is reapproved, the entry is deleted before `resolve`, a create for
   that other account goes through, and the entry is put back. The brief's criterion 7
   prescribes "not added", so I kept the rule. New in this round: question 16 (:992)
   names the limit and the alternative, which is to add, for a match only, the accounts the
   new review showed.
5. **How I read criterion 4's "`decide`".** The brief has `decide` follow R6 from the start.
   I limited that to an `x` on an `unverified` row, as the review asked. Read literally,
   `decide` would have to check every new match for a hold, and the review-file
   specification has no such check and no outcome for it.

## Judgement calls

1. **Footprints are found anew on each load** (question 15). 0005 §8.2 says an edit never
   releases a hold. I read that of the hold and of what the entry was booked as, and not of
   rows that only an earlier edit had brought in.
2. **OE4 stays**, although it lasts only until W23 is widened, since the brief prescribes it.
   No other setup keeps its rows in two batches after that change: `apply` would then queue
   `d1` whatever is done to `c1`'s entry.
3. **The own-entry rule is limited to lost entries** (:674). In the state "edited, still
   found" the draft's "an entry that has `hash` and is not ruled out" is unchanged.
4. **It covers `applied` rows too.** To run the read-back for such a row, staging must still
   hold its approved date, accounts and amounts after R2's evidence is dropped. #38 has to
   check that.
5. **FP2's case, a changed amount, has no test that is required today.** FP9 to FP11 run
   `resolve` and are not pending; FP2 runs `apply` and is.
6. **The recovery rule has no test here; #322 adds it.** The case is a match that W23 lets
   through and R6 would hold, killed at K4 and then recovered. It must commit until W23 is
   widened. After that `apply` queues the match, and the case cannot arise.
7. **`resolve` of a journal uses R6**, so a row that W23 let through can stay `unverified`
   there. That is a row failure in an attended run, and nothing is rolled back.
8. **Question 7 has a sharp edge.** FP8 changes the *narration* of the original. If the
   user changes its *amount* instead, `c1` passes on the copy, becomes `applied`, and the
   changed original stands beside it, held by nothing.
9. **Some tests lean on a rule that is #322's:** that `resolve` repeats the searches of
   step 3 (the draft's R8.1, question 12). RT3, RT5, RT7, RT9 and FP8 need it. R3's
   *Observable* (:464) says that #322 adds it. The brief says these tests stay.
10. **Question 22 of the draft** (recovery keeps the journal after an exchange back) is left
    to #322 as a row decision, although R1 still states that rule in one sentence.
11. **OE3 does not isolate the counterpart rule:** `c1`'s entry as booked is also in `d1`'s
    transfer screen. The required result is the brief's. FP7 does isolate it.
12. **The brief's test states need an order.** In tests 3 and 4 a plain second `apply` would
    queue `d1` while `c1` is `unverified`, so OE3 runs B2 first and OE4 edits `c1`'s entry
    while B2 runs. In test 5, and in FP11, a match alone writes no journal and cannot
    become `unverified`, so B2 also holds a create `d2`.

Iteration 3's notes said that FP6a was red on the draft as well. That was wrong, for the
reason given above for question 14: `c2` is a row of `c1`'s own account.

## How I checked the rules: a scratch model

Three rounds of reviews each found a test or a rule that did not agree with another one. So
I wrote a small Python model of R3, R4 and R6, of the checks of `apply-in` they use (W20 to
W23, W29 to W31, W33, W35, W54) and of the hold that `propose` has today
(`src/autobook/pipeline/correlator.py:164`). It runs 41 of the 63 tests: each setup has to
be reachable, and each required staging result has to follow. **It is a check of the text
against itself. It is not shipped, and it says nothing about production code.**

- **W23 as it stands:** all 41 give the required result except FP2 and FP3, which are
  marked pending.
- **W23 widened:** all 41, FP2 and FP3 included, except OE4, whose setup becomes
  impossible. That is what the text says.
- **With one rule changed at a time** (26 changes), a test goes red for 21 of them. Among
  them are the wording of round 3 (FP12), the other reading of R4 (CS14), the archived draft
  without the exemption (FP11, OE1, OE2, OE5) and a match exempt too (FP6b, FP11, OE5).
- **Five changes turn no modelled test red.** RT3 covers the first by the listing it
  requires, which the model does not check: a copied sibling left out. The other four have
  no test here:
  - a validated claim rules nothing out, and an entry that is not nobody's is not ruled
    out. Both only hold more;
  - a match as booked counts on its line's day alone. The rule is `apply-in`'s;
  - an entry nobody has edited has no part as booked. The entry is there to be seen.

  I did not add tests for them, to keep this round to its findings. #322 or #38 can.
- **Not in the model:** JT1 to JT11, EV1, RT8, CS7, CS8, CS10, FP5b and RA1 to RA5. I
  checked the changed ones of these (JT3) by reading.

## Refuting the check (no test file, so this is about the checks there are)

- **(a) Genuine red?** Yes, as far as a document can be. `test -e
  docs/design/specs/recovery/v1.md` fails on the base, where the file does not exist. That is
  weak, as the brief says. In the model, FP12 is red with round 3's wording, CS14 with the
  other reading of R4, OE1 and OE2 with the draft's rules (the brief's *Falsifiability*),
  and OE4 cannot be set up once W23 is widened. FP13 is red where `decide` looks for a hold.
- **(b) Production path?** Not applicable, and so a human item: no code changes, and nothing
  in the code can run these tests yet. They are conformance cases for #38 and #322. The
  model is a stand-in and does not count as such a run. C4-verify reports UNVERIFIABLE, as
  the brief expects.
- **(c) Fixture includes the fault?** Yes: the put-back ID beside a copy with the old text
  (FP12), a passing holder in the other batch (CS14), the deleted entry (OE7), and the match
  that a hold covers (FP13).

## Criterion 8: files

In the scratch clone, `git status --porcelain --untracked-files=all`:

    M  docs/design/specs/README.md
    A  docs/design/specs/recovery/v1.md

In the lane worktree the same command also lists `.claude/*` entries and `.mcp.json`. Those
are the sandbox's placeholders. They are not part of the change and not in `patch.diff`.

## Criterion 9: the gate

The scratch clone is in the lane worktree's ignored `.nox/scratch321d/`. The runner is the
instance's `engine/nox.sh`, which runs `nox -s gate` in `$PDCA_WORKTREE`:

    git clone -q --no-hardlinks "$PDCA_WORKTREE" gate-clone
    # copy the two files in, then, in the clone:
    git add docs/design/specs/README.md docs/design/specs/recovery/v1.md
    PDCA_WORKTREE="$PWD" timeout 590 <instance>/engine/nox.sh gate > ../gate3.log 2>&1

My sandbox needs `pypi.org` and `files.pythonhosted.org` allowed for this.
Three runs:

1. On a text that still lacked three small wording changes: exit 0, 3520 passed.
2. On the final files: exit 1. One test failed,
   `tests/test_review_file.py::test_the_command_writes_the_pending_queue_and_records_the_review`.
   The other 3519 tests and every other session passed.
3. On the same final files: exit 0. The end of its log:

~~~~
================ 3520 passed, 15 deselected in 88.91s (0:01:28) ================
nox > Session test-3.14 was successful in 2 minutes.
nox > Running session licences-3.14
nox > Creating virtual environment (virtualenv) using python3.14 in .nox/licences-3-14
nox > python -I -m unittest discover -s tools/licences -q
----------------------------------------------------------------------
Ran 52 tests in 0.004s

OK
nox > python -m pip install .
nox > python -I tools/licences/check_licences.py --pyproject pyproject.toml
check_licences: 14 distributions, 3 by reviewed exception, 0 problems
nox > Session licences-3.14 was successful in 6 seconds.
nox > Running session typos
nox > typos 
nox > Session typos was successful.
nox > Running session docs
nox > python3 docs/tools/lint_docs.py
lint_docs: OK (7 ADR(s) checked)
nox > python3 -I -m unittest discover -s .github/docs-check
......
----------------------------------------------------------------------
Ran 6 tests in 1.579s

OK
nox > python3 -I .github/docs-check/docs_links.py
docs_links: 262 relative links in 47 Markdown files, 0 broken
nox > python3 -I .github/docs-check/adr_index.py
adr_index: 7 ADRs, 0 problems
nox > Session docs was successful in a second.
nox > Ran 8 sessions in 2 minutes:
nox > * gate: success
nox > * fmt: success
nox > * lint: success
nox > * types: success, took a second
nox > * test-3.14: success, took 2 minutes
nox > * licences-3.14: success, took 6 seconds
nox > * typos: success
nox > * docs: success, took a second
~~~~

**The failure in run 2 is a race in the test suite, not this patch.** The test failed
because its captured stderr held a `socketserver` traceback of a request from 127.0.0.1.
Only `tests/test_paperless.py` starts a local server, and it runs just before. One of its
cases answers after 3 seconds (`:1151`) to a client that gives up after 1 (`:1165`). The
server is a `ThreadingHTTPServer` (`:73`), whose handler threads are daemons, so closing it
does not wait for them. The late handler writes to a closed connection, and its traceback
lands in whatever test runs then. Iteration 2 saw the same in
`test_hostile_staged_text_renders_its_row_on_one_line`. I read the cause from the code and
the captured text, and did not reproduce it on its own. **C4-ci can show it again:** a failed
`test-3.14` with such a traceback in `tests/test_review_file.py` is this race. The fix is
outside this slice (*Follow-ups*).

**Commit hooks.** The target's `.pre-commit-config.yaml` holds secret guards only, no
formatter. I ran the installed `gitleaks` 8.21.2 (the pin is 8.30.1) over both staged
blobs: no leaks. The pinned hook itself has not run. `git diff --cached --check` is clean.

**References.** No linter checks a reference inside a document, so I scripted it. Every link
reference is defined and used, and every relative link's file and heading exist. Each of the
63 tests has one row and is named in *Requirements to tests*, and no other test is named. No
name of a #322 row, test or sub-heading is left. The JSON examples parse, and every quotation
is in the document it cites. The script finds planted defects of each kind.

**Prior art, for T5.** In the 93 refs of the local repository no commit touches
`docs/design/specs/recovery/`. Four commits changed the index, all merged: `aa45ca3`,
`6f60862`, `0ea58a8` and `b69ab8f`. I could not search pull requests on GitHub.

## Follow-ups to file

In `apply-in`:

- Widen W23 to R6's footprint, for `apply` and recovery together: every possible entry
  instead of "by its fingerprint or by its amount"; the entry as booked also while it is
  located; the entries with the saved `hash` in the edited state; and the own-entry rule.
  For the last, `claims` carries no create read-back.
- Add the step-1 files of a claim, for the file rule.
- What criterion 7 shows: *Not decided*, `[#302]` (`apply-in/v1.md:5443`) and `:320-323` are
  answered by the recovery specification (evidence, R2; reapproved accounts not added, R5;
  edited, copied and lost entries, R6).

In the review-file specification:

- **G1** and **open question 36** (`review-file/v1.md:2790`): the reach of an `x` is R4's
  commit set, from different batches too. A link in one direction no longer refuses the
  file: the row is rejected alone. Rows edited after they held each other are rejected
  together where they held each other as booked, or do as they stand now (CS12).
- **C220**: the first file then has a required outcome, and the second case is to be worked
  again by R4 and R6.
- **L4**, **C195**, **C196** and **open question 52** (`:2917`): `u` need only be refused on
  an entry that may be the lost one. An entry that R6 rules out can be judged.
- **Open question 35** (`:2776`): R2 records the accounts and R5 keeps them, so its
  assumption holds.
- An `unverified` create is shown with its booked destination, the "stored destination" of
  its R4 (R5 here).

For #38: `propose` finds a hold by the claim's ID or hash only
(`src/autobook/pipeline/correlator.py:164`, `:560`), and the architecture says that the
hold waits for this specification (`docs/design/architecture/05-building-block-view.md:873`).
R6 now has the footprint and leaves to #38 how much of it `propose` looks for.

In the target's test suite: the race described under *Criterion 9*. With
`daemon_threads = False` on `_Server` (`tests/test_paperless.py:73`), `server_close()` waits
for the handlers, which costs up to two seconds in one test. I have not tried it.

For #322:

- The draft's DT1, BT4, RS38 and R7 speak of "R1's steps". They are **items** of R1's order
  now.
- It has to add a test of the width in recovery (*Requirements to tests*, R6), which holds
  only until W23 is widened, and one that a record of a `rejected` file is durable before
  the journal goes (R1).
- A case worth adding to JT6: between item 5 and the exchange a new file appears that the
  main file's include pattern matches.

## Criterion 7: every delegated question

| Question | Requirement | Tests or open question |
|---|---|---|
| Fields of the journal | R1 | JT1, JT2, JT5; what was swapped out and the exchange back JT7, JT10, JT11; the order of the commit JT9, EV1 |
| Fields of the evidence | R2 | EV1, EV2 |
| What a retry leaves out | R3 | RT1, RT2, RT8, RT9 |
| Unique resolution | R3 | RT3 |
| Fingerprint after a reapproval | R3 | RT6 |
| Rejected siblings | R3 | RT4 |
| Edited siblings | R3 | RT5, RT7 |
| Commit set | R4 | CS1 to CS14; questions 5, 15 |
| What a reapproval replaces; which destination governs | R5 | RA1 to RA5 |
| Footprints | R6 | FP1 to FP7, FP12 |
| `ai`: edited, identity kept | R6, first state | FP1, FP12 |
| `ai`: a copy alone keeps it | R6 | FP8; question 7 |
| `ai`: lost, changed amount | R6, possible | FP2 (pending) |
| `ai`: lost, changed account | R6, possible | FP9 |
| `ai`: lost, now a transfer neither row shows | R6, possible | FP10 |
| `ai`: what the evidence takes from the journal | R2 | EV1, EV2 |
| `ai:320-323`: approved accounts in `moved_accounts` | R5 (no) | RA1, RA3 ("as R5's table says"); neither changes the accounts, so none shows a new account left out; question 16 |
| Width of a lost match (brief, criterion 4) | R6 | FP11, FP13, CS13; FP2, FP3 (pending); question 6 |
| Own entry (brief, criterion 3) | R4, R6 | OE1 to OE7; question 14 |

No item is without a requirement and a test or question.

## Criterion 2: every mention in R1 to R6

Draft line, mention, what became of it (the hunk is in the diff below).

| Draft line | Mention | Now |
|---|---|---|
| 193 | R8.2 | "`resolve` can tell ... (#322 adds that rule)" |
| 219 | R7 | cites 0005 §10.4 |
| 244 | R7, *How a path is read* | follows no link (`apply-in`, *The owned path*); #322 adds how a path is read |
| 253 | R7 | its own paragraph, *An exchange back is checked*, from 0005 §10.6; #322 adds the further checks |
| 257 | M12d, M14a, M16a | "#322 adds the rows of recovery's table that say so" |
| 269 | R7, R8 | "of recovery and of `resolve`" |
| 281 | R8.1 | "for an apply its batch assertion fails" |
| 292 | R8 | cites 0005 §10.4 |
| 314 | R8 | "`resolve`'s batch assertion" |
| 329 | R7.1, R8.2 | cites 0005 §10.4, §10.5 |
| 340 | R8.2 | cites 0005 §10.4 for the quoted words |
| 415 | R8.1 | "W29, which `resolve` repeats: #322 adds that rule" |
| 573 | R7 (its rows) | "no row of recovery's table" |
| 578 | M02, M08, M17, M19, M21, M24 (ranges M02-M08, M17-M19, M21-M24) | dropped; the condition stands in words |
| 580 | M12d, M16a | dropped; in words |
| 583-584 | "The same rows", M04 | "The two paths can look the same after another history" |

No M14a or M16a row is named in R6's *Never in the kept file* beyond these. No
test that only #322 adds is named in R1 to R6. `apply-in R8` (:328) is the other
document's requirement. The R1-R6 text also names rows of 0005 and W-checks,
which exist.

Outside R1 to R6, also changed: *Versioning* ("row of R7"), JT3 ("row of R7"),
FP5a (M08), FP5b (M12d), *Not decided* #107 (R7), and the *Requirements to
tests* cells (DT1-DT4, DT8, T06a, T08-rec, KP6, RS19-RS21, RS23, RS37).

Added since the draft: the paragraph on `resolve --keep-current` in R1 (:292) ends
"#322 adds the requirement (R8)". The heading R8 stands, as a placeholder. This round's new
text names no row, sub-heading or test that only #322 has.

## Criterion 6: open questions left for #322 (draft's numbers and text)

~~~~markdown
8. A later `resolve` that fails a row gives it no new revision (R8.3).
9. The exit codes of `resolve`, and that a row left `unverified` is exit 0
   (R8.5).
10. When an edited copy cannot be ruled out in an undo, and that matched rows
    follow whenever the operation is committed (R8.2). [§10.4][s104] has them
    follow "whenever the created part of the undo is accepted". Read as v1 does,
    this has two effects to confirm. An undo that never reached the ledger still
    returns `m1` to `pending`, while `c1` and `c2` stay `applied` (RS30). And an
    `unverified` match whose entry was edited or lost loses its hold, although
    [§8.2][s82] has a hold last until its conflict is resolved. The alternative
    is that matched rows follow only where a created row was undone.
12. `resolve` repeats the duplicate searches of step 3 (R8.1). 0005 has it check
    "as the read-back would" ([§10.4][s104]), and also has an entry count that
    the user added after the batch ([§18.1][s181]). Without them, a payment
    booked by hand while the batch was stuck would be in the ledger twice beside
    an `applied` row.
14. `resolve` makes the owned file durable and compares every file again before
    it commits (R8). 0005 says the first of recovery, and the second of `apply`
    and `undo` only.
15. A file at the pre-image path that is not a regular file, or not the one that
    was checked, is never exchanged in (R7). 0005 has the check for the owned
    path only ([§10.6][s106]).
19. A version file that `resolve` writes is beside the journal and has mode
    `0600`, also where the ledger is readable by a group (R8). So
    `init --rebuild`, which looks for pre-images beside the owned file
    ([§11.1][s111]), does not record it. No program has it open, so no save can
    reach it.
20. How `resolve` shows text that a counterparty may have written, and that it
    refuses where it has a question and no terminal (R8). 0005 only calls it
    "attended".
21. Where the journal of a committed operation is still there, `resolve` removes
    it and then does what was asked (R8). 0005 says that the next run "only
    cleans up", which v1 reads as: it validates and restores nothing for that
    operation.
22. Recovery keeps the journal after an exchange back (M12d, M14a, M16a). 0005
    says only that it exits 4. A live run that exchanges back in step 5 leaves
    no journal (R1). After M12d the next run starts the batch again (M06a).
    After M16a the user's save is at the owned path (M22), so the batch waits
    for `resolve`, which leaves its creates `unverified` although the ledger
    never kept them.
- **An unreadable journal.** v1 has no command that clears one (R8). A journal
  under its final name is always complete, so only a failing disk or an edit by
  hand damages it. What a person may do then has to be written down with
  [#38][i38], since every command that writes is blocked until it is done.
- **Completion after `resolve`.** `resolve` asserts no closing balance. A
  statement whose last rows it marks `applied` stays open until a later batch
  evaluates a balance of its account, and no requirement says one will.
~~~~

## Ruled out

This round:

- **Let `resolve B2` decide the holder in batch B too** (the other reading of R4). It would
  mark rows of a batch `applied` that the user did not name, and the archived draft's R8.3
  says otherwise.
- **Take the footprint from the edits a run has seen**, so that a put-back ID counts for
  less. Autobook does not run while the user edits, so two equal ledgers would then give two
  results.
- **Reach OE4's state by another setup.** After W23 is widened the row is held by what the
  entry was booked as, so `apply` queues it whatever is done to the entry. Only one batch
  can hold both rows then, which is OE7.
- **A hold check in `decide` for every decision.** It would need a new outcome in the
  review-file specification, which is out of scope, and FP3 already has `apply` queue such a
  row.
- **Change `moved_accounts` for a reapproved match.** The brief prescribes "not added". It
  is question 16.
- **Tests for the rules that the model showed to have none** (*How I checked the rules*).
  They would add four rows to the table for rules that no review questioned.

Earlier rounds:

- **The own-entry rule as a change to R3** ("leave S's own write out of R4's holds"): it
  would also drop the hold that R's located entry gives, since R3 leaves siblings out; CS9
  would fail. The rule belongs to R6's "possible".
- **Recovery by R6 from the start**: a batch that W23 let through would be rolled back in
  its own recovery (exit 6), although nothing changed since.
- **OE6 with a second row of `d1`'s own batch and amount**: the two would hold each other
  (CS9), so rejecting `d1` would reject both. Hence a later batch B3.
- **FP9 to FP11 as `apply` tests**: W23 as it stands writes the row, so they could only be
  pending.
- **Keeping every footprint a run has seen**, so that CS12's pair stays together: only a run
  could record it, so the result would depend on whether some command happened to run
  between two edits. It would also need a list of past states per row in staging, which R2
  does not have.
- **Letting W23 set the width of an `x` in `apply --from`**: one file would then reject
  different rows through two commands (CS13), against 0005 §10.3, where that `x` "is the
  same staging-only rejection as `resolve --reject`".

## Criterion 1: `diff <draft> <new>`, each hunk with its criterion or reason

"C2" and so on are the brief's success criteria. "Carry-forward 1" to "3" are the brief's
*Iteration 1* to *3 -- carry-forward*. 70 hunks.

#### `7c7` -- C8: front matter names #321.

~~~~diff
< tracking-issue: "#302"
---
> tracking-issue: "#321"
~~~~

#### `29c29,31` -- C2: Motivation says R7 and R8 are placeholders.

~~~~diff
< crash or an edit may release.
---
> crash or an edit may release. R1 to R6 give them. R7 (automatic recovery) and
> R8 (`autobook resolve`) are placeholders: a later change ([#322][i322]) adds
> them.
~~~~

#### `36c38,39` -- C2: Scope says the same.

~~~~diff
< R1 to R6 settle what 0005 leaves open. R7 and R8 restate the rules 0005 has for
---
> R1 to R6 settle what 0005 leaves open. R7 and R8 are placeholders: a later
> change ([#322][i322]) adds them, and they will restate the rules 0005 has for
~~~~

#### `39,40c42` -- C2: nothing is listed for R7/R8 under Open questions here, so that sentence goes.

~~~~diff
< wrong.** What R7 and R8 add where 0005 is silent is listed under *Open
< questions*.
---
> wrong.**
~~~~

#### `73a76,78` -- Carry-forward 2: what is said of `decide` holds for the decisions of `apply --from`. Carry-forward 3 (`decide`): of a decision on an `unverified` row only.

~~~~diff
> - What R4 to R6 say of a decision on an `unverified` row that `decide` records
>   holds for `apply --from` too: it records a file's decisions "through the same
>   two stages" ([review-file R4][rf-r4]) before it selects its batch.
~~~~

#### `80c85,86` -- C2: Conventions says the same.

~~~~diff
< - **R1** to **R8** are this document's requirements. A requirement of another
---
> - **R1** to **R8** are this document's requirements. R7 and R8 are
>   placeholders until [#322][i322] adds them. A requirement of another
~~~~

#### `107a114,115` -- Carry-forward 2 (review, T2): the example's file set lacked the main file.

~~~~diff
>     {"path": "/books/main.bean",
>      "sha256": "0d93b6f51e7a42c88b05d1f47ce2963ab8407f5e21dc6b90a3f8157e4c62d0b9"},
~~~~

#### `137,139c145,149` -- Carry-forward 2 (review, T2): says what the example abbreviates (rewrapped).

~~~~diff
< The example abbreviates `apply_in`, which is a whole document (below). In the
< journal of an undo, `apply_in`, `entries` and `left_out` are `null`, `released`
< is an array of proposal IDs, and `removed` holds objects of this shape:
---
> The example is of a ledger of two files. It abbreviates `apply_in`, which is a
> whole document (below), `balances` and `first_call.source_accounts`, and its
> hashes are made up. In the journal of an undo, `apply_in`, `entries` and
> `left_out` are `null`, `released` is an array of proposal IDs, and `removed`
> holds objects of this shape:
~~~~

#### `163c173` -- Carry-forward 1: 'item' for 'step'. Carry-forward 2: ACL and extended attributes, which `owned` has no field for.

~~~~diff
< | `owned` | `{mode, uid, gid}`, integers; `mode` the permission bits | never | the owned file's metadata as last checked before the exchange (W48, in step 3 below). Until publication, as read before step 1 below |
---
> | `owned` | `{mode, uid, gid}`, integers; `mode` the permission bits | never | the owned file's metadata as last checked before the exchange (W48, in item 3 of the *Order of durability* below). Until publication, as read before item 1. An ACL or an extended attribute has no field here: the writer refuses a file that has one (W49), and a later comparison with `owned` MUST also find none |
~~~~

#### `193c203` -- C2: mention of R8.2.

~~~~diff
< | `rendered_count`, `removed_count` | integers | never | how many entries the undo found with `rendered_hash`, and how many with `removed_hash`, in the whole ledger. An entry that carries a proposal ID of `removed` is not counted. So R8.2 can tell an entry the user wrote that reads the same from the removed one put back |
---
> | `rendered_count`, `removed_count` | integers | never | how many entries the undo found with `rendered_hash`, and how many with `removed_hash`, in the whole ledger. An entry that carries a proposal ID of `removed` is not counted. So `resolve` can tell an entry the user wrote that reads the same from the removed one put back ([#322][i322] adds that rule) |
~~~~

#### `219c229,230` -- C2: mention of R7.

~~~~diff
< long as the journal exists, since `propose` and `decide` refuse meanwhile (R7).
---
> long as the journal exists, since `propose` and `decide` refuse meanwhile
> ([0005 §10.4][s104]).
~~~~

#### `231c242,243` -- Carry-forward 1 (R1): the same; the list is part of step 5 of `apply`.

~~~~diff
< **Order of durability**, for `apply` and for `undo` alike:
---
> **Order of durability**, for `apply` and for `undo` alike. The numbers are items
> of this list and not steps of `apply`: all seven belong to its step 5.
~~~~

#### `239c251` -- Carry-forward 1 (R1): the same.

~~~~diff
< 5. Publish: write the journal, `published` and with `owned` as step 3 checked
---
> 5. Publish: write the journal, `published` and with `owned` as item 3 checked
~~~~

#### `244,245c256,258` -- C2: mention of R7 (*How a path is read*). Carry-forward 2: content and metadata are both checked.

~~~~diff
< 7. Check what was swapped out, as R7 reads a file (*How a path is read*), then
<    `fsync` the owned file's directory.
---
> 7. Check what was swapped out itself, its content and its metadata, following no
>    link ([apply-in, *The owned path*][ai-path]; [#322][i322] adds how a path is
>    read), then `fsync` the owned file's directory.
~~~~

#### `247c260` -- Carry-forward 1 (R1): the same.

~~~~diff
< Where step 6 finds a change, nothing is exchanged: the file at `preimage_path`
---
> Where item 6 finds a change, nothing is exchanged: the file at `preimage_path`
~~~~

#### `252,265c265,314` -- C2: mentions of R7 and of rows M12d, M14a, M16a. Carry-forward 1: 'item 7'; passing it commits nothing. Carry-forward 2: the writer's metadata; a checked exchange back before the journal goes; `resolve` as the exception. Carry-forward 3 (durable): *Durable before the journal goes* covers every record, not only a commit.

~~~~diff
< Where step 7 finds that what was swapped out is not the previous content with
< the metadata of `owned` (W51), the run exchanges back, checked as R7 says,
< `fsync`s the owned file's directory, records the new content as `rejected`,
< removes the journal and exits 4. That is the outcome `refused` of
< [apply-in R11][ai-r11]. Recovery that finds this state after a crash keeps the
< journal (M12d, M14a, M16a).
< 
< After the checks of step 7 of apply, or of the undo, pass: one staging
< transaction updates the rows, sets `committed_ts` and records the pre-image
< (`before`). Only after it commits is the journal removed and its directory
< `fsync`ed. The commit MUST be durable when it returns: once the journal is gone,
< only staging shows what the operation did. A rollback exchanges back, `fsync`s
< the owned file's directory, records the pre-image (`rejected`) and only then
< removes the journal ([0005 §10.3][s103] step 8).
---
> Where item 7 finds that what was swapped out is not the previous content with
> the writer's metadata (W51: the mode, owner and group of `owned`, "and the
> absence of an ACL or extended attribute", [0005 §10.6][s106]), the run exchanges
> back. Where that exchange back passes its check (below), the run `fsync`s the
> owned file's directory, records the new content as `rejected`, removes the
> journal and exits 4. That is the outcome `refused` of [apply-in R11][ai-r11].
> Recovery that finds this state after a crash keeps the journal; [#322][i322]
> adds the rows of recovery's table that say so.
> 
> **An exchange back is checked** ([0005 §10.6][s106]), here and in a rollback.
> The owned path has to be a regular file still (W06), and what the exchange back
> swaps out has to be exactly the new content with the writer's metadata (W52).
> Otherwise a further change came in, and the run stops: it records nothing, keeps
> the journal and every file, and exits 4. That is the outcome `conflict` of
> [apply-in R11][ai-r11], and `autobook resolve` ends it. [#322][i322] adds the
> further checks of an exchange back.
> 
> **Passing item 7 commits nothing.** It shows what was swapped out, and not that
> the new content loads as approved. The operation's own checks follow on a fresh
> load: for an apply, the read-back of its step 6 and the assertions of its step 7
> ([0005 §10.3][s103], [apply-in R6][ai-r6]); for an undo, its own read-back
> ([0005 §10.5][s105]). In a live run and in automatic recovery alike, only when
> none of them has failed does one staging transaction update the rows, set
> `committed_ts` and record the pre-image (`before`). A deferred closing balance
> is no failure. Where a check fails there, no row is updated and `committed_ts`
> is not set.
> 
> **`autobook resolve --keep-current` is the exception**, since it keeps the
> user's version and does not roll back. For an apply, it commits the operation
> also where a check fails: the rows that do not pass become `unverified` in that
> transaction, all of them where a batch assertion fails, and the versions it
> holds are recorded as `conflict` ([0005 §10.4][s104]). For an undo, it decides
> each row as [0005 §10.4][s104] says. [#322][i322] adds the requirement (R8).
> 
> In each of these, the journal is removed, and its directory `fsync`ed, only
> after the transaction that commits the operation. A rollback commits nothing. It
> exchanges back and, where that passes its check (above), `fsync`s the owned
> file's directory, records the new content (`rejected`) and only then removes the
> journal ([0005 §10.3][s103] step 8).
> 
> **Durable before the journal goes.** Once the journal is gone, only staging
> shows what the operation did, and only staging names the file at
> `preimage_path`. So whatever staging records before a journal is removed MUST be
> durable before the removal: the commit of an operation, and equally a record
> that comes without one, of a file kept as `rejected` after a refusal by item 6,
> an exchange back or a rollback. This holds in a live run, in recovery and in
> `resolve`, and also where an earlier run made the record and this one only
> removes the journal. A power loss could otherwise take the record after the
> journal is gone, and no check of the kept pre-images would report a later save
> into that file ([0005 §10.6][s106]).
~~~~

#### `269,270c318,319` -- C2: mention of R7 and R8.

~~~~diff
< key, so every step here, in R7 and in R8 that records a file MUST first look
< for its path in staging:
---
> key, so every step of this requirement, of recovery and of `resolve` that
> records a file MUST first look for its path in staging:
~~~~

#### `280,281c329,330` -- C2: mention of R8.1.

~~~~diff
<   journal and the file and exits 4; `resolve` reports it, and its batch
<   assertion fails (R8.1).
---
>   journal and the file and exits 4; `resolve` reports it, and for an apply its
>   batch assertion fails.
~~~~

#### `292c341,342` -- C2: mention of R8.

~~~~diff
< A row becomes `unverified` only through `autobook resolve` (R8). The staging
---
> A row becomes `unverified` only through `autobook resolve`
> ([0005 §10.4][s104]). The staging
~~~~

#### `314c364` -- C2: mention of R8.

~~~~diff
< | `errors` | the first load's errors, the baseline of R8's batch assertion | `errors` |
---
> | `errors` | the first load's errors, the baseline of `resolve`'s batch assertion | `errors` |
~~~~

#### `329c379` -- C2: mention of R7.1 and R8.2.

~~~~diff
< row with the operation (R7.1, R8.2).
---
> row with the operation ([0005 §10.4][s104], [§10.5][s105]).
~~~~

#### `340,341c390,391` -- C2: mention of R8.2. The quoted words are 0005 §10.4's (0005:2399-2400).

~~~~diff
< that text (R8.2: "its ID and its rendered fingerprint both absent",
< [0005 §10.4][s104]).
---
> that text ([0005 §10.4][s104]: "its ID and its rendered fingerprint both
> absent").
~~~~

#### `360,362c410,412` -- C3: R3's intro said the holds are found with nothing left out; reworded to agree with R6's exemption (lines rewrapped).

~~~~diff
< govern which rows hold each other: R4 finds the holds with nothing left out. It
< uses [apply-in, *What the batch
< wrote*][ai-wrote], with these meanings.
---
> govern which rows hold each other: R4 finds the holds without these
> exclusions. It uses [apply-in, *What the batch wrote*][ai-wrote], with these
> meanings.
~~~~

#### `415,416c465,467` -- C2: mention of R8.1. The rule it named (`resolve` repeats W29) is #322's, and the sentence says so.

~~~~diff
< `applied` by a `resolve`: its search of the source account (R8.1, W29) finds
< the other row's entry and leaves it out. Once the user changes the narration of
---
> `applied` by a `resolve`: its search of the source account (W29, which
> `resolve` repeats: [#322][i322] adds that rule) finds the other row's entry and
> leaves it out. Once the user changes the narration of
~~~~

#### `427,432c478,486` -- C3: R4's 'before R3 leaves anything out' reworded. Carry-forward 1: only while the row has its claim. Carry-forward 2: found anew each time.

~~~~diff
< while R's entry is lost. **Holds are found on the ledger as it stands, before R3
< leaves anything out**: a sibling's entry as written is in the search, so two
< creates of one batch, account and amount within each other's match window hold
< each other. `resolve`, `--reject` and `decide` compute this on the ledger they
< loaded, under the writer lock. The rows of an `apply` journal that
< `resolve` is checking count as `unverified` for this.
---
> while R's entry is lost. **Holds are found on the ledger as it stands, and R3
> leaves nothing out of them**: a sibling's entry as written is in the search, so
> two creates of one batch, account and amount within each other's match window
> hold each other. One entry gives no hold as a *possible entry*: the own write of
> a created row that still has its claim, towards another row's lost entry (R6,
> *A created row's own entry*). `resolve`, `--reject` and `decide` compute this on
> the ledger they loaded, under the writer lock, each time anew (R6, *Found anew
> on each load*). The rows of an `apply` journal
> that `resolve` is checking count as `unverified` for this.
~~~~

#### `446,449c500,507` -- Carry-forward 3 (R4): which sets a run takes; the listing names the batch.

~~~~diff
< 3. A hold from a row **outside** the set is not lifted. A run takes a holding
<    set before the set it holds. A row validated earlier in the run holds no
<    longer, since its claim is validated. A row still held by an `unverified`
<    row fails, and the listing names that row.
---
> 3. A hold from a row **outside** the set is not lifted. `resolve
>    --keep-current` decides only sets that have a row of the batch it names, a
>    holding set before the set it holds. A row validated earlier in the run holds
>    no longer, since its claim is validated. A row still held by an `unverified`
>    row fails, and the listing names that row and its batch. So where the
>    holder's set has no row of the named batch, the run does not decide it,
>    whether it would pass or not: a `resolve` of its own batch has to come first
>    (CS14).
~~~~

#### `458,459c516,517` -- Carry-forward 3 (R4): one `resolve` or two. Second line, carry-forward 2: 'an edit never shrinks a footprint' contradicted R6; only the booked part never shrinks.

~~~~diff
< | A hard hold in one direction only: R holds S | No. R is decided on its own, then S | Rejecting R releases the link: its claim is gone, and its entry counts for S like any entry. S stays `unverified` and is checked on its own. Rejecting S leaves R as it was |
< | Through an entry that was edited or can no longer be located | As R6's footprint says. An edit never shrinks a footprint, so rows that held each other still do: together. A link in one direction is the case above | Together: rejecting one rejects both. One direction: as above |
---
> | A hard hold in one direction only: R holds S | No. R is decided on its own, then S: in one `resolve` where both sets have a row of the batch it names, otherwise in two (item 3) | Rejecting R releases the link: its claim is gone, and its entry counts for S like any entry. S stays `unverified` and is checked on its own. Rejecting S leaves R as it was |
> | Through an entry that was edited or can no longer be located | As R6's footprint says for the ledger as it stands. What an entry was **booked** as stays in the footprint through every edit, so two creates that held each other by that still do: together. A hold that an edit itself made lasts only as long as the ledger shows it: after a further edit the link can run in one direction or be gone (CS12). A link in one direction is the case above | Together: rejecting one rejects both. One direction: as above |
~~~~

#### `499c557,559` -- C7: ai:320-323, accounts approved in a reapproval are not added to `moved_accounts`. Carry-forward 3: points to question 16.

~~~~diff
< validates the row or it is `rejected`.
---
> validates the row or it is `rejected`. So the accounts approved in a
> reapproval are **not** added to `moved_accounts`: a reapproval writes no entry
> (*Open questions*, 16, has what that leaves open for a match).
~~~~

#### `544,546c604,606` -- C4: apply follows W23 as it stands, so 'the least it queues while lost' no longer agrees with 'Nothing else waits'.

~~~~diff
< ([0005 §8.2][s82]). The footprint below adds to W23, which states what apply
< queues while the entry is located and the least it queues while the entry is
< lost.
---
> ([0005 §8.2][s82]). The footprint below adds to
> W23, which states what apply queues, while the entry is located and
> while it is lost (*Which command follows which rule*, below).
~~~~

#### `560a621,629` -- Carry-forward 2: *Found anew on each load*. Carry-forward 3 (C5): whatever edits led to it.

~~~~diff
> **Found anew on each load.** *Booked* comes from the evidence, so no edit of the
> entry changes it. The other three follow the ledger as the run has loaded it,
> whatever edits led to it: an entry whose ID was taken off and put back has the
> footprint it would have if the ID had stayed on it (FP12). An edit can add a row
> to them, and a further edit, or the entry put back, can take it out again.
> Autobook does not run while the user edits, so it cannot know the states in
> between, and v1 keeps no record of one that a run has seen. The hold itself
> never ends by an edit; which rows it reaches beyond *booked* does change.
> 
~~~~

#### `565c634` -- Carry-forward 3 (C5): 'an entry found', since an identity can be on several entries.

~~~~diff
< | Edited, still found by its identity | a create, or a match named by its `autobook-id`, edited with the ID left on it | yes | booked and current. Where the entry found has another fingerprint than `hash`, also every match to, and create screening, an entry that has `hash` and is not ruled out |
---
> | Edited, still found by its identity | a create, or a match named by its `autobook-id`, edited with the ID left on it | yes | booked and current. Where an entry found has another fingerprint than `hash`, also every match to, and create screening, an entry that has `hash` and is not ruled out |
~~~~

#### `567c636` -- Carry-forward 3 (C5): an ID put back alone gives the first row's footprint.

~~~~diff
< | Locatable again | the user put the ID, the old text or the entry back | yes | as for a located entry: booked and current. Possible and counterpart end. No command is needed |
---
> | Locatable again | the user put the ID, the old text or the entry back | yes | what the first row says for the entry as it now stands, also where only the ID was put back and the entry still differs from `hash`. Possible and counterpart end. No command is needed |
~~~~

#### `570c639,640` -- This round: the footprint of an entry nobody has edited, which only the old wording of the row *Locatable again* gave.

~~~~diff
< An identity that is on more than one entry is located, and every copy is in the
---
> Every located entry has booked and current, also one that nobody has edited. An
> identity that is on more than one entry is located, and every copy is in the
~~~~

#### `573,575c643,645` -- C2: mention of R7's rows ('no row of R7').

~~~~diff
< **Never in the kept file** is defined by this condition and by no row of R7: the
< version now at the owned path was never the new content, nor a later save of it.
< That is so where
---
> **Never in the kept file** is defined by this condition and by no row of
> recovery's table: the version now at the owned path was never the new content,
> nor a later save of it. That is so where
~~~~

#### `578,585c648,653` -- C2: mentions of M02-M08, M17-M19, M21-M24, M12d, M16a, M04, put in words.

~~~~diff
<   meanwhile: M02 to M08, and M17 to M19 and M21 to M24 after a crash before the
<   exchange, for example; or
< - the previous content or a foreign version was exchanged back: M12d and M16a,
<   for example.
< 
< The same rows are also reached otherwise. Where a program wrote the previous
< content over the exchanged file (M04 after the exchange), the entry **was** in
< the file and was overwritten: that is "not locatable".
---
>   meanwhile; or
> - the previous content or a foreign version was exchanged back.
> 
> The two paths can look the same after another history. Where a program wrote the
> previous content over the exchanged file, the entry **was** in the file and was
> overwritten: that is "not locatable".
~~~~

#### `605a674` -- C3: the exemption in the rules-out table, limited to lost entries. Carry-forward 1: and to rows that still have their claim.

~~~~diff
> | It is the own write, as R3 defines it, of a created row that still has its claim, and the claiming row's entry is lost (below) | a create and a match |
~~~~

#### `615,616c684,685` -- C3: 'nothing but a claim or ownership' would contradict the new row.

~~~~diff
<   changed file, nothing but a validated claim or ownership can be ruled out
<   safely.
---
>   changed file, nothing but a validated claim, ownership or a created row's own
>   write can be ruled out safely.
~~~~

#### `623,624c692,747` -- C3: *A created row's own entry*, with its end (carry-forward 1). C4: *Which command follows which rule*, recovery included (carry-forward 1), and the decisions of `apply --from` (carry-forward 2). 'No state of the entry does', to agree with *Found anew on each load*. Carry-forward 3 (`decide`, OE4): of the decisions only an `x` on an `unverified` row follows R6; what `propose` does; what takes OE4's place.

~~~~diff
< **What releases a hold.** No state does. An edit, a removed ID, an "unrelated"
< judgement (`u`) and an approval over shown candidates leave it in place
---
> **A created row's own entry.** Take a created row S that still has its claim (it
> is `unverified` or `applied`, or this run is checking it) and whose entry is its
> own write as R3 defines it: exactly one entry of the ledger has S's proposal ID,
> and that entry passes S's create read-back. That entry is never a *possible
> entry* of the lost entry of another row R: it carries S's ID and passes S's
> read-back, so it is accounted for by S and cannot be R's as well. So it does not
> make R hold S, neither by standing in S's own searches nor otherwise. R's hold
> is not released; it only does not reach through that entry. S is still held
> through:
> 
> - the entry of R while it is located, so two creates of one batch, account and
>   amount hold each other (CS9): each finds the **other's** entry;
> - R's lost entry as it was **booked**;
> - any other possible entry in S's searches or screens; and
> - S being a possible counterpart of R.
> 
> The exemption ends with S's claim. Once S is `rejected`, or an undo has returned
> it to `pending`, an entry of it that is still there is no write of its batch
> (R3) and nothing accounts for it. It is then a possible entry of R's lost entry,
> unless another rule of the table rules it out (OE6).
> 
> A **matched** row is not exempt: it writes nothing, and its entry "stays in its
> own baselines" ([0005 §18.1][s181]). 0005 leaves a row's own verified created
> entry out of the screens searched for **that row**, and does not speak of a
> hold that another row's lost entry gives. That part is decided here (*Open
> questions*, 14).
> 
> **Which command follows which rule.** The width is decided: the wide hold, over
> every possible entry, is the rule of this specification. Until
> [apply-in][ai] is changed, two documents divide it:
> 
> - `resolve` and `--reject` follow R6 from the start. So does an `x` on an
>   `unverified` row: `decide`, and `apply --from` where it records the file's
>   decisions before it selects its batch, reject the same rows for it (R4, item
>   2; CS13). No other decision looks for a hold. A reapproval follows R5, and a
>   decision on a row that is not `unverified` is recorded or refused as the
>   [review-file specification][rf] says, whether or not a hold covers the row
>   (FP13): that is for `apply` to check.
> - The **checks of `apply`** on the rows of its batch, W23 in its steps 3 and 6,
>   follow [apply-in W23][ai-r6] as it stands, with "Nothing else waits"
>   ([apply-in, *A lost entry*][ai-lost]). For these checks apply-in governs, so
>   the writer has one rule at a time.
> - **Recovery of an interrupted apply** follows W23 as well, whether `apply` or
>   `undo` starts it: "A check of step 6 or 7 runs again in recovery"
>   ([apply-in R6][ai-r6]). So a batch that its apply let through is not rolled
>   back in recovery for a hold that only R6 has.
> 
> `propose` looks for holds as well, but it books nothing, and `apply` checks
> every row again. How far `propose` looks is left to [#38][i38].
> 
> [#38][i38] widens W23, for `apply` and for recovery together. Until then FP2,
> FP3 and the *Observable* below are pending that change. From then on `apply`
> queues the created row that OE4's setup needs, and OE7 takes that test's place.
> 
> **What releases a hold.** No state of the entry does. An edit, a removed ID, an
> "unrelated" judgement (`u`) and an approval over shown candidates leave it in place
~~~~

#### `635,637c758,760` -- C4: the Observable is pending.

~~~~diff
< *Observable:* after the user removes the `autobook-id` from the entry of an
< `unverified` create and raises its amount, a match to it for that new amount is
< still queued.
---
> *Observable* (**pending** the change of W23): after the user removes the
> `autobook-id` from the entry of an `unverified` create and raises its amount, a
> match to it for that new amount is still queued.
~~~~

#### `641,817c764,766` -- C2: R7 and R7.1 become the one-sentence placeholder.

~~~~diff
< `apply` and `undo` MUST recover a journal under the writer lock before they do
< anything with the ledger. What they do follows the journal's `operation`, not
< the command: an `apply` also ends an interrupted undo, and an `undo` an
< interrupted apply. It takes its check inputs from the journal, not from the
< configuration or staging as they are by then; the list of kept pre-images is the
< one exception (R7.1). In an `apply` only the first check of the review file
< comes before recovery: a file refused there is exit 5 and leaves the journal
< ([0005 §10.4][s104], [§12][s12]). `propose`, and a `decide` that would record a
< decision, refuse with exit 4 while a journal exists ([0005 §10.4][s104]).
< 
< **Before the table.** A `.journal-tmp-<ULID>` is removed: no exchange follows
< one. A journal is **unreadable** where it does not parse, breaks a table of R1,
< or has an unknown `contract` or `version`. It is left alone: exit 4, with a
< message that names its path and what is wrong with it, and repeats no value from
< it. A journal whose `store_id` is not the store's is refused: exit 2. After
< these checks, and never before them, recovery removes `scratch_path` where it
< exists, since it never reached the ledger. A path that is not named as R1 says
< breaks its table, so no other file can be removed.
< 
< **How a path is read.** The owned path and `preimage_path` are looked at with
< `lstat`, and opened with `O_NOFOLLOW` and `O_NONBLOCK`, so a symbolic link is
< not followed and a FIFO does not hang the run. The content and the metadata are
< those of the open file (`fstat`), which MUST be a regular file. *Missing* means
< that `lstat` finds nothing. An owned path that is missing or not a regular file
< counts as *neither*. A `preimage_path` that is not a regular file counts as
< *other*, whatever a link there points to, and is never exchanged in (M16d).
< 
< **Before any exchange back** ([apply-in, *The owned path*][ai-path]), both paths
< MUST be looked at once more, immediately before it: each is still a regular
< file, and the file at `preimage_path` is the one recovery checked (the same
< device and inode). So a file that was put there meanwhile is never exchanged in,
< whatever it holds. Otherwise nothing is exchanged, every file and the journal
< are kept, exit 4. After an exchange back, the owned file's directory is
< `fsync`ed, and the file at the owned path MUST be that same file. Where it is
< not, Autobook resolves nothing further, as in M12h.
< 
< **The row for a committed operation** comes first and ends the matter.
< 
< | Row | Condition | What recovery does | Exit |
< |---|---|---|---|
< | M00 | staging records `operation_id` as committed, whatever the files hold | removes the journal and `fsync`s its directory; validates and restores nothing | continue |
< 
< *continue*: the run goes on, and its exit code is its own.
< 
< **The other 24 combinations**, for an operation that is not committed:
< 
< - **Owned**: the owned file has the *before* hash, the *after* hash, or
<   *neither*.
< - **Pre-image**: the file at `preimage_path` is *missing*, holds the *previous*
<   content, holds the *new* content (*rendered*), or is anything else (*other*),
<   a path that is not a regular file included.
< - **Journal**: *written* or *published*.
< 
< **Owned file has the *before* hash.** The exchange never happened, or was
< undone. The owned file's directory is `fsync`ed first.
< 
< | Row | Pre-image | Journal | What recovery does | Exit |
< |---|---|---|---|---|
< | M01 | missing | written | nothing to keep: removes the journal | continue |
< | M02 | missing | published | keeps the journal: a version Autobook was keeping is gone | 4 |
< | M03 | previous | written | keeps the journal and the file, records nothing | 4 |
< | M04 | previous | published | keeps the journal and the file, records nothing | 4 |
< | M05 | rendered | written | **a**, the pre-image has the writer's metadata: records it `rejected` where it is not recorded yet (R1, *Recording a pre-image*), removes the journal. **b**, it has not: keeps both, records nothing | a: continue; b: 4 |
< | M06 | rendered | published | **a** and **b** as M05 | a: continue; b: 4 |
< | M07 | other | written | keeps the journal and the file, records nothing | 4 |
< | M08 | other | published | keeps the journal and the file, records nothing | 4 |
< 
< After *continue* no proposal row has changed, and the batch is applied, or
< undone, from the start. M06a is also where a rollback ends that was killed after
< its exchange back, before it recorded the pre-image or after it.
< 
< **Owned file has the *after* hash.** The operation wrote and was never
< validated. The **live metadata** is the owned file's, the **pre-image
< metadata** that of the file at `preimage_path`; each is *right* where it is the
< writer's metadata.
< 
< "Cannot occur" below: the exchange runs only after the published journal is
< durable, so with a *written* journal the owned file has the *after* hash only
< if a person copied Autobook's own new content over it. A run that finds it
< anyway MUST treat it as the row with the *published* journal named there.
< 
< | Row | Pre-image | Journal | What recovery does | Exit |
< |---|---|---|---|---|
< | M09 | missing | written | cannot occur; as M10 | 4 |
< | M10 | missing | published | keeps the journal, marks nothing: it can neither hash nor exchange back, and names the missing path | 4 |
< | M11 | previous | written | cannot occur; as M12 | as M12 |
< | M12 | previous | published | branches M12a to M12i | below |
< | M13 | rendered | written | cannot occur; as M14 | 4 |
< | M14 | rendered | published | not the previous content: **a**, live metadata right: exchanges back and keeps the journal. **b**, live metadata not right: exchanges nothing, keeps every file and the journal. **c**, the exchange back swaps out something other than it checks for: stops as in M12h | 4 |
< | M15 | other | written | cannot occur; as M16 | 4 |
< | M16 | other | published | a regular file: **a**, **b** and **c** as M14. **d**, not a regular file: exchanges nothing, keeps what is there and the journal, and names the path | 4 |
< 
< The branches of M12. Where the pre-image metadata is right and so is the live
< metadata, steps 6 and 7 run (R7.1).
< 
< | Branch | Condition | What recovery does | Rows after an `apply` | Rows after an `undo` | Exit |
< |---|---|---|---|---|---|
< | M12a | metadata right, checks pass | `fsync`s the owned file's directory, commits, removes the journal | `applied`; the others as [apply-in R12][ai-r12] | `pending` | continue |
< | M12b | metadata right, a check fails, another ledger file changed included | the restore (R7.1): exchanges back, records the new content `rejected`, removes the journal | unchanged; none `applied` | each keeps its pre-undo status and claim | 6 |
< | M12c | pre-image metadata right, live metadata not | leaves the file, keeps the journal | unchanged | unchanged | 4 |
< | M12d | pre-image metadata not right, live metadata right | exchanges back, so what was swapped out is at the owned path again; keeps the journal | unchanged | unchanged | 4 |
< | M12e | neither right | exchanges nothing, keeps every file and the journal | unchanged | unchanged | 4 |
< | M12f | the checks run, and the owned file or its metadata changes meanwhile | leaves the file, keeps the journal | unchanged | unchanged | 4 |
< | M12g | a check fails, and at the restore the owned file no longer has the new content and the writer's metadata | exchanges nothing, keeps the journal | unchanged | unchanged | 4 |
< | M12h | an exchange back, of M12b or M12d, swaps out something other than it checks for | stops: both files stay where the exchange left them and are named, nothing is recorded, the journal stays | unchanged | unchanged | 4 |
< | M12i | immediately before an exchange back, of M12b or M12d, a path is no longer the regular file it was | exchanges nothing, keeps every file and the journal | unchanged | unchanged | 4 |
< 
< M12i applies to the exchange back of M14a and M16a too. In M14 and M16, *apply*
< and *undo* rows both stay unchanged. Stopping as in M12h makes no copy: "every
< version it holds" ([0005 §10.6][s106]) is in the files at the two paths and in
< the journal's `previous_content`, which `resolve` writes to a file (R8).
< 
< **Owned file has *neither* hash.** Someone changed it. Recovery touches
< nothing, marks nothing and keeps the journal. `autobook status` shows the
< interrupted batch.
< 
< | Row | Pre-image | Journal | What recovery does | Exit |
< |---|---|---|---|---|
< | M17 | missing | written | touches nothing | 4 |
< | M18 | missing | published | touches nothing | 4 |
< | M19 | previous | written | touches nothing | 4 |
< | M20 | previous | published | touches nothing | 4 |
< | M21 | rendered | written | touches nothing | 4 |
< | M22 | rendered | published | touches nothing | 4 |
< | M23 | other | written | touches nothing | 4 |
< | M24 | other | published | touches nothing | 4 |
< 
< #### R7.1 The checks of M12, the restore and the commit
< 
< The checks run against the journal's baseline, not against the ledger as it
< stands: the other files' hashes, the errors and the balances are the journal's.
< Ledger 6 is a fresh load, and MUST NOT serve as a baseline as well: an
< unchanged file can load differently, through a plugin say, and only the
< journal's errors and balances show that.
< 
< - **For an apply**: every check of [apply-in R6][ai-r6] whose *Steps* name 6 or
<   7, on `apply_in` and the rows of `entries`, with what step 1 found taken from
<   the journal.
< - **For an undo**, its own checks and never apply's
<   ([0005 §10.5][s105]): no removed proposal ID is in the ledger; no error that
<   `errors` does not have; the owned file is the previous content with exactly
<   the removed spans taken out, and no other file changed; every account the
<   removed entries posted to moved by exactly minus those postings, and no other
<   moved; every kept pre-image has its hash; and last, immediately before
<   staging is updated, the live files and the include set equal the read-back
<   snapshot.
< 
< The **kept pre-images** are those staging records when recovery runs, each with
< its recorded hash, and the file at `preimage_path`, with the before hash. Where
< the store is lost ([0005 §11.1][s111]), those of `first_call.preimages` stand
< for the recorded ones.
< 
< The **restore** is the checked exchange back of [0005 §10.6][s106]. It runs only
< while the owned file still has the new content and the writer's metadata, and
< after the look at both paths above. What comes back is the file at
< `preimage_path` as it is by then. That is the previous content, or, where a
< program saved into that file while the checks ran, the save that failed W75. So
< that save is at the owned path and not lost, and the run reports it.
< 
< The searches that apply runs in step 3 alone (W29, W30, W32 to W34) are not
< repeated here. Recovery fails the batch when any other ledger file changed, so
< they would find what they found before the write. `resolve` accepts a changed
< ledger and repeats them (R8.1).
< 
< The **commit** is one staging transaction. For an apply it records what
< [apply-in R12][ai-r12] records for an `applied` outcome, from `entries`,
< `left_out` and the checks' results, a row of `left_out` included: one that is
< `queued` or `entry_missing` returns to `pending` with a new revision, as if the
< run had not been interrupted. For an undo it returns the removed and the
< released rows to `pending`, clears `applied_entry`, gives each a new revision
< and releases the claim of each released row ([0005 §10.5][s105]); a
< relinquished `rejected` row keeps its status and revision. Both set
< `committed_ts` and record the pre-image as `before`. **Recovery of an undo
< never marks a row applied.**
< 
< *Source:* [0005 §10.4][s104] (the three hash cases and staging first),
< [§10.3][s103] steps 7 and 8, [§10.5][s105], [§10.6][s106].
---
> This requirement will specify what automatic recovery of an interrupted `apply`
> or `undo` does with its journal, as a decision table and the checks behind it; a
> later change ([#322][i322]) adds it.
~~~~

#### `821,1077c770,772` -- C2: R8 and R8.1-R8.6 become the one-sentence placeholder.

~~~~diff
< `resolve` is attended and runs under the writer lock. It **never writes a ledger
< file**, never treats a row as validated because its proposal ID is present, and
< never creates an entry. With `--dry-run` it lists what it would do and changes
< nothing: no file, no staging, no journal, no cleanup. Where it has a question to
< ask and no terminal to ask it on, it refuses: exit 4, nothing recorded.
< 
< It has two forms. The first row that applies decides what a run does:
< 
< | Command | State | What it does |
< |---|---|---|
< | both forms | the journal is unreadable (R7) | refused, exit 4; the journal stays |
< | | the journal is another store's (R7) | refused, exit 2; the journal stays |
< | | the journal's operation is committed | M00, and then what was asked, by the rows below for no journal |
< | `resolve BATCH --keep-current` | the journal is BATCH's, `apply` | R8.1 |
< | | the journal is BATCH's, `undo` | R8.2 |
< | | the journal is another batch's | refused, exit 4 |
< | | no journal; BATCH has `unverified` rows | R8.3, the later resolve |
< | | no journal, and no such row | nothing to do, exit 1 |
< | `resolve --reject ID` | a journal exists | refused, exit 4 |
< | | no journal; ID names an `unverified` row | R8.4 |
< | | no journal, and ID names no such row | usage error, exit 2 |
< 
< The cleanup of a committed journal is not what the user asked for, so the exit
< code is that of the rest. `--dry-run` lists the cleanup and what would follow
< it.
< 
< An unreadable journal blocks every command that writes, and v1 has none that
< clears it. One of a later version is recovered by the Autobook that wrote it. A
< damaged one needs a person (*Open questions*).
< 
< `resolve` loads the ledger as step 1 does, with its checks. A load it cannot
< use refuses the run (exit 4). A changed or missing kept pre-image does not
< refuse it: for an apply that is a batch assertion (R8.1, R8.3), and for an undo
< it is reported (R8.2).
< 
< **Durable first.** What `resolve` accepts may not be on disk yet. The run that
< exchanged the files can have stopped before it `fsync`ed their directory (R1,
< step 7), and an editor's save may not be `fsync`ed either. After a power loss
< the ledger could then be the one from before the exchange, while staging says
< `applied` and no journal is left to show it. So before the staging transaction
< of R8.1, R8.2 and R8.3 `resolve` MUST `fsync` the owned file, and then its
< directory. That changes no byte of the ledger. Where either fails, nothing is
< recorded, a journal stays, and the run exits 4.
< 
< **The last comparison.** The writer lock does not bind an editor, so a file can
< change while `resolve` checks or waits for an answer. Immediately before its
< staging transaction, after every confirmation and after the `fsync`s above,
< `resolve` MUST compare again, as W76 does: every live ledger file and the
< include set with the snapshot that **this run** loaded, and every kept pre-image
< with the hash this run saw. Where anything differs, no staging changes, a
< journal stays, and the run exits 4; the next run checks the ledger as it then
< stands. An edit made before the run loaded the ledger is no difference:
< accepting it is what `resolve` is for. This holds for R8.1 to R8.4, since holds
< and commit sets are read from the ledger too.
< 
< **Versions held** (R8.1, R8.2). Every version of the owned file that Autobook
< holds is recorded as a pre-image with `kind` `conflict` (R1, *Recording a
< pre-image*: a path already recorded keeps its record):
< 
< - the file at `preimage_path`, whichever version an exchange back that failed
<   its check has left there;
< - every other `.autobook-preimage-<batch>-*` file of the batch, beside the owned
<   file or beside the journal;
< - the journal's `previous_content`, where neither the owned file nor one of
<   these holds it. `resolve` then writes it to a new file first (below).
< 
< A missing file is reported and not recorded. Files are read as R7 says (*How a
< path is read*): a path that is not a regular file is reported, never followed,
< not recorded and left there, and holds no version. The owned file is left as it
< is.
< 
< What a crash left at `scratch_path`, or as a `.journal-tmp-<ULID>`, is no
< version: it never reached the ledger. `resolve` removes it as recovery does
< (R7), since nothing names it once the journal is gone.
< 
< **Writing `previous_content` to a file.** The file is a whole copy of the
< ledger. It goes **beside the journal**, into the state directory: `resolve`
< writes "staging and the journal directory, never the ledger"
< ([0005 §4.2][s42]). There it is as private as the journal, which holds the same
< bytes.
< 
< 1. It is created as a new `.journal-tmp-<ULID>`, with `O_CREAT | O_EXCL |
<    O_NOFOLLOW` and mode `0600`. That mode is **never widened**, whatever the
<    owned file's is: no exchange follows, so nobody but the user needs to read
<    it.
< 2. It is `fsync`ed and renamed to `.autobook-preimage-<batch>-<ULID>` in the
<    same directory, with a **new** ULID. The rename MUST fail where the name
<    exists (`renameat2` with `RENAME_NOREPLACE`), so no version is ever replaced.
<    The directory is `fsync`ed.
< 
< A crash leaves no half version under that name, and the next run finds the file
< by its content and writes no second one.
< 
< **Text that is shown.** A payee, a narration and any other text from the ledger,
< the journal or a statement can hold what a counterparty wrote, and an entry
< keeps most control characters as they are ([Entry format][ef]). Wherever
< `resolve` prints such text, in a listing, a question or a `--dry-run`, every
< character of Unicode category Cc, Cf, Cs, Zl or Zp MUST be shown as a visible
< escape that names its code point, such as `\u001b`, and never as itself. The
< line breaks of an entry shown over several lines are Autobook's own, and each of
< those lines starts with a mark that no line of `resolve`'s own text starts with.
< The terminal MUST NOT be left to wrap one: `resolve` breaks a longer line itself
< at the width of the terminal, 80 columns where it does not know the width, and
< starts every piece with the mark. For this a character counts as at least one
< column, and a wide one as two. So no text can clear the screen, hide a listed
< entry or pass for an answer or a question.
< 
< #### R8.1 `--keep-current` for an apply
< 
< **Per row** of `entries`, against the ledger as it stands, "as the read-back
< would" ([0005 §10.4][s104]): the checks of [apply-in R6][ai-r6] whose *Steps*
< name 6, and of step 3 alone these:
< 
< - **W14 and W19**, for the current rules;
< - **W29, W30, W32, W33 and W34**, the duplicate searches of a create. The user
<   may have booked the payment by hand while the batch was stuck, and a
<   transfer's other side too. "Every other entry counts, also one the user added
<   after the batch (`autobook resolve` checks the ledger as it stands)"
<   ([0005 §18.1][s181]).
< 
< They run on the row's check inputs and approval, with R3 and R4, and under the
< current rules: the holds in force (W14), trade recognition (W19) and the gate
< are taken as they are now, as are claims, lines, accounts, clearing accounts and
< bookmarks. A changed one of the first three invalidates the approval (R5). A
< create that was never in the kept file fails W54. A create that fails a
< duplicate search stays `unverified`, and the listing names each entry found. The
< user deletes the second entry, or approves the row over it in a new review: the
< create is then bound to the set shown (R5): W31 holds it to exactly that set,
< W33 and W34 count only what is outside it, and W29, W30 and W32 do not apply.
< 
< W17, W18 and W37 to W43 are not repeated. They decide whether an entry may be
< written, and this one is there: W54 compares it with the approved postings, W33
< and W34 find another side that is booked, and R4's holds make an unbooked other
< side wait.
< 
< **For the batch**: no load error that `errors` does not have, and every
< pre-image that staging records is there with its recorded hash (from S2, also
< the position assertions). A save in the file at `preimage_path`, which this run
< is the first to record, is a version held and fails nothing. No balance
< movement, closing balance or file hash is checked, and no statement completes.
< 
< | A row of `entries` | Status it gets |
< |---|---|
< | passes, its whole commit set passes, and the batch assertions hold | `applied`, with `applied_entry`, `applied_hash` (the fingerprint of the entry as validated), a create's rendered fingerprint (R2) and `batch` |
< | fails a check, is in a set with a row that fails, or a batch assertion fails | `unverified`, with the evidence of R2 and a new revision; the difference is listed. `approval_valid` is `false` where a changed hold, trade recognition or gate result is what failed (R5) |
< 
< Where a batch assertion fails, **every** row of the batch becomes `unverified`.
< A row of `left_out` is not touched, and is listed. A row staging no longer
< holds, as after a lost store, is listed and skipped. One staging transaction
< records the rows, the evidence, the pre-images and `committed_ts`; then the
< journal is removed and its directory `fsync`ed. Exit 0, also where rows are
< left `unverified`.
< 
< #### R8.2 `--keep-current` for an undo
< 
< Only the created rows, those of `removed`, are checked. No batch assertion is
< made: 0005 has them for an apply. A changed or missing kept pre-image is
< reported, and it stops the next `propose`, `apply` or `undo`.
< 
< | A created row | Status it gets |
< |---|---|
< | its removal is verified | `pending`, as a successful undo: `applied_entry` cleared, claim released, new revision, evidence dropped |
< | its entry is still present: its proposal ID is in the ledger, or its text was put back (below) | keeps its pre-undo status and claim, and is listed |
< | an edited copy cannot be ruled out, and the user does not confirm the removal | keeps its pre-undo status and claim, and is listed |
< | an S1 trade create whose dependency check of [0005 §18.1][s181], repeated on the current ledger, the user does not confirm | keeps its pre-undo status and claim |
< 
< A removal is **verified** where the proposal ID is not in the ledger and the
< entry's text was not put back, neither as Autobook wrote it (`rendered_hash`)
< nor as the undo removed it (`removed_hash`). The two texts differ where the user
< had edited the entry before the undo, also where an earlier `resolve` had
< validated that edit. Put back without its `autobook-id`, either text is still
< the row's entry, and the user is not asked.
< 
< **Put back** is found by counting. A fingerprint leaves the `autobook-id` out,
< and the ledger may have held another entry that reads the same, such as the
< second of two equal purchases on one day that the user wrote by hand. So a text
< was put back only where the ledger now has more entries with `rendered_hash`
< than `rendered_count`, or more with `removed_hash` than `removed_count`, entries
< with a proposal ID of `removed` left out again. An entry that was there before
< the undo keeps no row. Several removed rows can have had the same text. Where
< fewer entries were put back than there are such rows without their proposal ID
< in the ledger, Autobook cannot tell whose they are: none of these rows counts as
< present, and the user is asked about each.
< 
< **An edited copy cannot be ruled out** once any ledger file has changed. The
< user is then asked about every row whose entry is not present. Where the owned
< file has the *after* hash, and every other file and the include set are as
< `files` has them, this is not asked. The question MUST show the row and the text
< that was removed (from `previous_content`, by `offset` and `length`), as *Text
< that is shown* says. It MUST also list the entries most likely to be the row's:
< those that are nobody's for the row's account ([apply-in R5][ai-r5]) and move
< that account within the row's match window, at any amount, in a file that
< differs from `files` or in the owned file. It says that this list proves
< nothing, also when it is empty: an edit can have changed any field, the date and
< the account included (R6).
< 
< A matched row (`released`) goes through the staging-only undo, to `pending`
< with its claim released and a new revision, whenever the operation is
< committed. A `rejected` row is not touched.
< 
< A result that would split a commit set **within the batch**, one row to
< `pending` and another left `unverified`, "leaves the operation uncommitted, with
< its journal intact" ([0005 §10.4][s104]): no staging change, exit 4, and the
< rows are named. The user removes the entry that is still there, or puts the
< others back, and runs `resolve` again. A row of another batch is no part of the
< operation and splits nothing (R4, item 4). Otherwise one transaction records the
< rows, the pre-images and `committed_ts`; then the journal is removed and its
< directory `fsync`ed. Exit 0.
< 
< #### R8.3 A later `resolve`
< 
< The journal is gone and the evidence is in staging. The rows are BATCH's
< `unverified` rows and every row of another batch that is in a commit set with
< one of them. Each is checked as in R8.1, on its evidence and on the ledger as it
< stands, with its own `errors` as the baseline. A row whose `approval_valid` is
< `false` fails.
< 
< A set becomes `applied`, and its evidence is dropped, where every row of it
< passes, every error of the load is in the `errors` of **each** of its rows, and
< every kept pre-image is unchanged. Its rows are updated together, whichever
< batch each came from. A row that does not pass stays `unverified` as it is,
< with no new revision; one whose approval this run invalidates gets one. One
< staging transaction records the run. Exit 0.
< 
< #### R8.4 `--reject ID`
< 
< It takes the whole commit set of ID (R4), lists the rows and asks for
< confirmation. Where the user declines, nothing changes and the run exits 4.
< Otherwise, in one staging transaction, each row becomes `rejected`, with a
< new revision, no approval in any review record, no evidence and no claim. Its
< entry is left as the user's: no later undo removes it, and Autobook never
< creates a second entry for the line. Nothing is written to the ledger. An `x`
< on an `unverified` row in a review file does the same ([0005 §10.3][s103]).
< Exit 0.
< 
< #### R8.5 Exit codes
< 
< | Code | When | Written |
< |---|---|---|
< | 0 | done, rows that stay or become `unverified` included; a `--dry-run` that found work | as above; nothing under `--dry-run` |
< | 1 | no journal of BATCH and no `unverified` row of it | nothing, but for the cleanup of a committed journal |
< | 2 | usage or configuration error, an ID that names no `unverified` row, a store mismatch | as for 1 |
< | 4 | the writer lock is held; a journal is unreadable or in the way (the table above); the ledger cannot be loaded as step 1 requires, or a file changed during the run (*The last comparison*); an `fsync` fails (*Durable first*); there is a question and no terminal; an undo result would split a commit set; the user declines the confirmation of R8.4 | no staging change; an uncommitted journal stays |
< 
< #### R8.6 Crash points
< 
< `resolve` is crash-safe like a write ([0005 §10.4][s104]).
< 
< | Stops | State left | The next run |
< |---|---|---|
< | before the staging transaction, version files written or not | journal intact, staging unchanged | `resolve` repeats and records the files already there; `apply` or `undo` recovers by R7 |
< | after the transaction, journal still there | the operation is committed | removes the journal (M00) and goes on: `apply` and `undo` as after any recovery, `resolve` with what was asked |
< 
< R8.3 and R8.4 have no journal: their one transaction happens or does not.
< 
< *Source:* [0005 §10.4][s104] (*Resolving a conflict by hand*), [§4.2][s42],
< [§4.3][s43], [§10.3][s103] (`x` on an `unverified` row).
---
> This requirement will specify `autobook resolve`, its forms `--keep-current` and
> `--reject`, their exit codes and their crash points; a later change
> ([#322][i322]) adds it.
~~~~

#### `1083,1087c778,783` -- C2: 'a changed row of R7' names rows that are not there yet (rewrapped).

~~~~diff
< is added, removed or given another meaning, and a changed row of R7, need a new
< `version`. A journal outlives the process that wrote it, and may outlive the
< installed Autobook: a later version MUST either recover a v1 journal by this
< specification or refuse it without touching anything (exit 4). The same holds
< for the evidence on rows that are still `unverified` after an upgrade.
---
> is added, removed or given another meaning, and a changed row of the table that
> [#322][i322] adds as R7, need a new `version`. A journal outlives the process
> that wrote it, and may outlive the installed Autobook: a later version MUST
> either recover a v1 journal by this specification or refuse it without touching
> anything (exit 4). The same holds for the evidence on rows that are still
> `unverified` after an upgrade.
~~~~

#### `1092c788,794` -- C4: a pending test is not required yet. C5: says where recovery, `resolve`, their tests, setups and edits come from. Carry-forward 3 (OE4): the mark *until W23 is widened*.

~~~~diff
< ledgers and statements. The crash tests kill the process at a named point.
---
> ledgers and statements. The crash tests kill the process at a named point. The
> tests run recovery and `resolve`, which [0005 §10.4][s104] defines;
> [#322][i322] adds R7 and R8, their tests, and the setups and edits that only
> those tests use. A test marked **pending** waits for the change of apply-in's
> W23 (R6) and is not required yet. One marked **until W23 is widened** is
> required only until that change, which makes its setup impossible; it names the
> test that takes its place.
~~~~

#### `1116,1121d817` -- C5: setups P and C go to #322.

~~~~diff
< - **P.** J, after a batch A with one create, −15.00 on Checking, was applied. So
<   A's pre-image is kept.
< - **C.** J, where `c1`, `c2` and `m1` are the only lines of Checking's first
<   statement. It covers their day alone. The closing balance it states for that
<   day is the ledger's balance at the end of the day before plus these three
<   lines, so its opening agrees with the ledger and `propose` admits it.
~~~~

#### `1131,1134d826` -- C5: plugin-edit goes to #322.

~~~~diff
< **plugin-edit** changes what the plugin of J does, as the test states. No ledger
< file, include set, pre-image or metadata changes, so every comparison of files
< passes, and only the read-back against the journal's baseline can fail.
< 
~~~~

#### `1148,1159d839` -- C5: path-edit goes to #322.

~~~~diff
< **path-edit** changes what is at one of the two paths, just before an exchange
< back. The test runs **three times**, each run with the same required result:
< 
< 1. the owned file is moved away, and the owned path becomes a symbolic link to
<    it;
< 2. the same is done with the pre-image;
< 3. the pre-image is replaced by another regular file with the same bytes, mode,
<    owner, group, ACL and extended attributes.
< 
< Only the device and inode show the third. An implementation that looks at the
< file type alone passes the first two.
< 
~~~~

#### `1167,1168c847,848` -- C5: rows R1, R2 name only tests that exist here. Carry-forwards 1 and 2: JT9 to JT11, EV1. Carry-forward 3 (durable): the test #322 adds. JT3 for the mode of the scratch journal.

~~~~diff
< | R1 | which operations have a journal: JT8. The fields: JT1, JT2, JT5. The reference to the approved set: JT4. The order: JT3, JT6, JT7, DT1 to DT4, DT8. Recording a pre-image: T06a, T08-rec, KP6 |
< | R2 | EV1, EV2. The rendered fingerprint: RT6, RT7, RS23 |
---
> | R1 | which operations have a journal: JT8. Its mode: JT1, and under its scratch name JT3. The fields: JT1, JT2, JT5. The reference to the approved set: JT4. The order: JT3, JT6, JT7. What was swapped out, its metadata included, and a checked exchange back: JT7, JT10, JT11. No commit before the operation's own checks: JT9; the exception of `resolve`: EV1. [#322][i322] adds a test of the order of the calls, and one that every record is durable before the journal is removed, that of a `rejected` file included. Recording a pre-image: [#322][i322] adds a test |
> | R2 | EV1, EV2. The rendered fingerprint: RT6, RT7; [#322][i322] adds a test of it in an undo |
~~~~

#### `1170,1174c850,852` -- C5: rows R4 to R6 the same; R7, R8 rows go. C3, C7 and both carry-forwards: the new tests, and a pointer for recovery. Carry-forward 3: CS14, FP12, FP13, OE7; FP11 for the file rule.

~~~~diff
< | R4 | a hold in one direction: CS1, CS2. An edited or lost entry: CS3, CS4. Different batches: CS5, CS7, CS8, CS10, and an undo of one RS37. A chain: CS6. Holds before exclusions: CS9. An `x`: CS11 |
< | R5 | RA1, RA3, RA4, RA5. An invalidated approval: RA2, RS19 to RS21 |
< | R6 | an edited entry: FP1. Not locatable: FP2, FP3. Locatable again: FP4. Never in the kept file: FP5a, FP5b. What rules an entry out: FP6a, FP6b. A counterpart: FP7 |
< | R7 | before the table: BT1 to BT10. Each row and branch: T00 to T24, which name them. The order: DT2 to DT4 |
< | R8 | the state of the journal: BT8, KP2b to KP2d, RS10. R8.1: RS1 to RS4, RS11 to RS14, RS20, RS21, RS24, RS25, RS32 to RS34, RS36, RS38. R8.2: RS5, RS6, RS16 to RS18, RS22, RS23, RS27 to RS31, RS37. R8.3: RS7, RS15, RS19, RS33. R8.4: RS8, RS15. `--dry-run`: RS9, KP2d. Questions and shown text: RS26a, RS26b, RS35. Crash points: KP1 to KP6. The order: DT5 to DT7 |
---
> | R4 | a hold in one direction: CS1, CS2; from another batch: CS14. An edited or lost entry: CS3, CS4; edited twice: CS12. Different batches: CS5, CS7, CS8, CS10; [#322][i322] adds a test of an undo of one. A chain: CS6. Holds before exclusions: CS9. An `x`, through `decide` and through `apply --from`: CS11, CS13 |
> | R5 | RA1, RA3, RA4, RA5. An invalidated approval: RA2; [#322][i322] adds a test of a correction hold, of a changed trade recognition and of a changed gate result |
> | R6 | an edited entry: FP1, FP12. Not locatable: FP2, FP3 (both pending), FP11. A copy that alone keeps the identity: FP8. A lost entry changed in its amount: FP2 (pending); in its account: FP9; into a transfer that neither row shows: FP10. Locatable again: FP4; with the ID alone put back: FP12. Never in the kept file: FP5a, FP5b. What rules an entry out: FP6a, FP6b; the file rule for a create only: FP11. A counterpart: FP7. A created row's own entry: OE1 to OE7, of which OE4 until W23 is widened. The rule each command follows: FP11, FP13, CS13; [#322][i322] adds a test of recovery, which holds until W23 is widened |
~~~~

#### `1182c860` -- C2: JT3 named 'the row of R7'. Carry-forward 1 (R1): 'items'. This round: the mode of the journal under its scratch name (security review, Low).

~~~~diff
< | JT3 | J, and again U | kill after each of R1's steps 1 to 7 | `apply --from F`, or `undo B` | as the row of R7 that the state matches | never a part of either content | as that row |
---
> | JT3 | J, and again U, run with a umask of `022` | kill after each of items 1 to 7 of R1's order | `apply --from F`, or `undo B` | after item 1, the journal's scratch file has mode `0600`; each time, what recovery does with that state ([0005 §10.4][s104]; [#322][i322] adds the row of R7 for each) | never a part of either content | as recovery ends it |
~~~~

#### `1185,1186c863,864` -- Carry-forward 1 (R1): 'item' for 'step' in JT6 and JT7.

~~~~diff
< | JT6 a change before the exchange | J | a live run, after step 5 of R1's order: a save into `hand.bean`; and, instead, that save and another into the file at `preimage_path` | `apply --from F` | rows `approved`. The first: the new content recorded `rejected`, no journal left. The second: nothing recorded, the journal and the file kept | the owned file unchanged | 4 |
< | JT7 a change at the exchange | J | a live run, between the comparison of step 6 and the exchange: a save into the owned file | `apply --from F` | rows `approved`; the new content recorded `rejected`, no journal left | the save is at the owned path again | 4 |
---
> | JT6 a change before the exchange | J | a live run, after item 5 of R1's order: a save into `hand.bean`; and, instead, that save and another into the file at `preimage_path` | `apply --from F` | rows `approved`. The first: the new content recorded `rejected`, no journal left. The second: nothing recorded, the journal and the file kept | the owned file unchanged | 4 |
> | JT7 a change at the exchange | J | a live run, between the comparison of item 6 of R1's order and the exchange: a save into the owned file | `apply --from F` | rows `approved`; the new content recorded `rejected`, no journal left | the save is at the owned path again | 4 |
~~~~

#### `1188c866,869` -- Carry-forward 1: JT9. Carry-forward 2: JT10, JT11, and EV1's committed operation.

~~~~diff
< | EV1 | J | as setup V, but before its `resolve` the user also changes the narration of `c1`'s entry and the second account of H | `resolve B --keep-current` | each row has every field of R2, with the values from before these edits: `c1`'s `hash` is the rendered one; `m1`'s `entry`, `postings` and `moved_accounts` are those of H as matched | unchanged | 0 |
---
> | JT9 no commit before the checks | J; and, instead, J applied | a live run, after item 7 of R1's order has passed and before the ledger is loaded again: a save into `hand.bean` | `apply --from F`; and, instead, `undo B`, confirmed | the operation has no `committed_ts`. Rows `approved`; instead, `applied` with their claims. The new content recorded `rejected`, no journal left | the owned file has the previous content again; the save stays in `hand.bean` | 6 |
> | JT10 permissions changed at the exchange | J | as JT7, with meta-edit of the owned file in place of the save | `apply --from F` | rows `approved`; the new content recorded `rejected`, no journal left | the owned file has the previous content and the metadata the user gave it | 4 |
> | JT11 a second save | J | as JT7, and another save into the owned file, which now has the new content, just before the exchange back | `apply --from F` | rows `approved`, no `committed_ts`. Nothing recorded; the journal kept | both saves kept: one version at the owned path, the other at `preimage_path` | 4 |
> | EV1 | J | as setup V, but before its `resolve` the user also changes the narration of `c1`'s entry and the second account of H | `resolve B --keep-current` | each row has every field of R2, with the values from before these edits: `c1`'s `hash` is the rendered one; `m1`'s `entry`, `postings` and `moved_accounts` are those of H as matched. The operation has its `committed_ts`, and no journal is left | unchanged | 0 |
~~~~

#### `1209c890,893` -- Carry-forward 2: CS11 through `apply --from` too; CS12, CS13. Carry-forward 3 (R4): CS14.

~~~~diff
< | CS11 an `x` in a review | V with `c1` and `c2` both −10.00 | a review written in V, `x` on `c1`, `c2` left at `?` | `decide` | both `rejected`, each with a new revision, in one transaction | unchanged | 0 |
---
> | CS11 an `x` in a review | V with `c1` and `c2` both −10.00 | a review written in V, `x` on `c1`, `c2` left at `?` | `decide`; and, instead, `apply --from` that review | both `rejected`, each with a new revision, in one transaction | unchanged | 0 |
> | CS12 edited twice | as CS5 | the edits of CS5; then change `c1`'s entry again, to −14.00 | `resolve --reject` of `d1` | `d1` `rejected` alone: its entry still holds `c1`, but `c1`'s holds `d1` neither as booked (−10.00) nor as it stands. `c1` stays `unverified` with its claim | unchanged | 0 |
> | CS13 one width for an `x` | as OE1 | remove the `autobook-id` of `c1`'s entry and make its postings Savings −25.00 and Groceries +25.00; make those of `d1`'s entry Checking −10.00 and Groceries +10.00, its ID left on; then a review, `x` on `d1`, `c1` left at `?` | `decide`; and, instead, `apply --from` that review | both `rejected` each time, in one transaction: `d1`'s entry is in `c1`'s search, and the entry that may be `c1`'s is in `d1`'s. W23 as it stands would miss the second hold: that entry has neither `c1`'s fingerprint nor its amount on Checking | unchanged | 0 |
> | CS14 a holder in another batch | CS1's rows, proposed together, but in two batches: first B2, with `c3` alone, is made `unverified` as in V, and then B, with `c1`, `c2` and `m1`, without a `propose` in between. So `m1` of B holds `c3` of B2, and not the reverse | none | `resolve B2 --keep-current`; then `resolve B --keep-current`; then `resolve B2 --keep-current` again | first `c3` stays `unverified`, `m1` and B named as what holds it, and no row of B changes, although `m1` would pass; then `c1`, `c2` and `m1` `applied`; then `c3` `applied` | unchanged | 0 |
~~~~

#### `1216,1220c900,904` -- C4: FP2, FP3 pending. FP4 now says 'after FP2's edits', so a required test does not hang on a pending one. C2: FP5a, FP5b named rows M08, M12d.

~~~~diff
< | FP2 removed ID | V | remove `c1`'s `autobook-id`, set its amount to −13.00; approve a match of a −13.00 line to it | `apply --from` | the match queued | unchanged | 0 |
< | FP3 edited hand match | V | edit H's amount to −31.00; approve a match of a −31.00 line to it | `apply --from` | the match queued | unchanged | 0 |
< | FP4 locatable again | after FP2 | put the ID and the amount back | `resolve B --keep-current` | `c1` `applied` | unchanged | 0 |
< | FP5a never exchanged | J killed at K3, a save into the file at `preimage_path`, `apply --from F` (exit 4, M08) | none | `resolve B --keep-current` | `c1`, `c2` `unverified`, listed as not found, with their claims; `m1` `applied` | the previous content | 0 |
< | FP5b exchanged back | J killed at K4, meta-edit the pre-image, `apply --from F` (exit 4, M12d) | none | `resolve B --keep-current` | as FP5a | the previous content | 0 |
---
> | FP2 removed ID, **pending** | V | remove `c1`'s `autobook-id`, set its amount to −13.00; approve a match of a −13.00 line to it | `apply --from` | the match queued | unchanged | 0 |
> | FP3 edited hand match, **pending** | V | edit H's amount to −31.00; approve a match of a −31.00 line to it | `apply --from` | the match queued | unchanged | 0 |
> | FP4 locatable again | after FP2's edits | put the ID and the amount back | `resolve B --keep-current` | `c1` `applied` | unchanged | 0 |
> | FP5a never exchanged | J killed at K3, a save into the file at `preimage_path`, `apply --from F` (exit 4: recovery keeps the journal) | none | `resolve B --keep-current` | `c1`, `c2` `unverified`, listed as not found, with their claims; `m1` `applied` | the previous content | 0 |
> | FP5b exchanged back | J killed at K4, meta-edit the pre-image, `apply --from F` (exit 4: recovery exchanges back and keeps the journal) | none | `resolve B --keep-current` | as FP5a | the previous content | 0 |
~~~~

#### `1224,1380c908,920` -- C7: FP8 (copy alone), FP9 (account), FP10 (transfer). Carry-forward 1: FP11 (the wide hold in `resolve`), OE6 (a rejected row's entry). C3: OE1-OE5. C5: the R7 and R8 test tables go to #322. Carry-forward 3: FP12 (C5), FP13 (`decide`), OE4's mark and OE7. This round: the setups of FP11 and OE6.

~~~~diff
< 
< ### Automatic recovery
< 
< **Before the table.** Each on setup J, killed as stated, with `apply --from F`
< unless the test names another command.
< 
< | Test | Kill point, then edit | Required staging | Required ledger and journal | Exit |
< |---|---|---|---|---|
< | BT1 | K4, the journal's `version` set to 2 | unchanged | unchanged, the journal kept | 4 |
< | BT2 | K4, in turn: the journal's `contract` changed; the journal cut in half; its field `errors` taken out; its `scratch_path` set to the path of `hand.bean` | unchanged | unchanged, `hand.bean` still there, the journal kept | 4 |
< | BT3 | K4, the journal's `store_id` changed | unchanged | unchanged, the journal kept | 2 |
< | BT4 | killed in step 1 of R1's order: only `.journal-tmp-<ULID>` is there | `applied` | two entries appended; the scratch journal removed | 0 |
< | BT5 | killed in step 3: `scratch_path` holds half the content | `applied` | two entries appended; the scratch file removed | 0 |
< | BT6 | K4, move the owned file away and link to it from the owned path; and, instead, only move it away | unchanged | nothing exchanged: the link, the moved file and the pre-image unchanged, the journal kept (*neither*, M20) | 4 |
< | BT7 | K3, and again K4: replace the pre-image by a FIFO | unchanged | the run ends without waiting for a writer; the owned file unchanged, the FIFO and the journal kept (M08, M16d) | 4 |
< | BT8 | the journals of BT1, BT2 and BT3, each with `resolve B --keep-current`, with the same and `--dry-run`, and with `resolve --reject` of `c1` | unchanged | unchanged, the journal kept; the message names its path and repeats no value from it | 4 for those of BT1 and BT2, 2 for that of BT3 |
< | BT9 | K4, another process holds the writer lock | unchanged | unchanged, the journal kept | 4 |
< | BT10 | K4, F gets mode `0640`, so its first check refuses it | unchanged | unchanged, the journal kept | 5 |
< 
< **The table.** Each test below names its row or branch. The command is
< `apply --from F` where the journal is an apply's, and `undo B` again where it is
< an undo's, unless the test names another. After *continue*, a test of J expects
< `c1`, `c2` and `m1` `applied` and two entries appended, exit 0.
< 
< | Test | Row, branch | Setup | Kill point, then edit | Required staging | Required ledger | Exit |
< |---|---|---|---|---|---|---|
< | T00 | M00 | J; and U | K5, then a save | rows as committed; journal removed | unchanged | 0; and 1 |
< | T01 | M01 | J | K1 | `applied` | two entries appended | 0 |
< | T02 | M02 | J | K3, delete the pre-image | unchanged | unchanged | 4 |
< | T03 | M03 | J | K2, write the previous content over the pre-image | unchanged | unchanged | 4 |
< | T04 | M04 | J | K4, write the previous content over the owned file | unchanged | unchanged | 4 |
< | T05a | M05a | J | K2 | the pre-image `rejected`; rows `applied` | two entries appended | 0 |
< | T05b | M05b | J | K2, meta-edit the pre-image | unchanged | unchanged | 4 |
< | T06a | M06a | J | in turn: K3; K6a and K6b, the rollback's cause removed; and K3 with the recovering run itself killed after it has recorded the pre-image | as T05a, that path recorded exactly once | two entries appended | 0 |
< | T06a-undo | M06a | U | K3 | the pre-image `rejected`; then rows `pending`, new revisions, `m1`'s claim released | both entries gone | 0 |
< | T06b | M06b | J | K3, meta-edit the pre-image | unchanged | unchanged | 4 |
< | T07 | M07 | J | K2, a save into the pre-image | unchanged | unchanged | 4 |
< | T08 | M08 | J | K3, a save into the pre-image | unchanged | unchanged | 4 |
< | T08-link | M08 | J | K3, move the pre-image away and link to it from its path | unchanged | unchanged, the link not followed | 4 |
< | T08-rec | M08 | J | K6b, a save into the pre-image | unchanged: the record keeps `rejected` and its hash | unchanged | 4 |
< | T10 | M10 | J | K4, delete the pre-image | unchanged | unchanged | 4 |
< | T12a-apply | M12a | J | K4 | rows `applied`, `committed_ts` set, pre-image `before` | unchanged | 0 |
< | T12a-undo | M12a | U | K4 | rows `pending`, new revisions, `m1`'s claim released | unchanged | 1 |
< | T12a-kept | M12a | V, `resolve --reject` of `c1`, then `undo B`; its journal's `removed` has `c2` alone | K4 | `c1` still `rejected`, with the same revision; `c2` and `m1` `pending`, new revisions | `c1`'s entry still in the owned file, `c2`'s gone | 1 |
< | T12a-left | M12a | L | K4 | `c1`, `c2`, `m1` `applied`; `q1` `pending`, its reason recorded, no approval, a new revision; `e1` `pending`, `applied_entry` cleared, its claim released, a new revision; `g1` unchanged | unchanged. The run then refuses F itself: `q1` and `e1` have new revisions | 3 |
< | T12a-cross | M12a | U; and J | K4, then the other command: `apply --from F` for U, and `undo B`, confirmed, for J | U: rows `pending`, new revisions, `m1`'s claim released, so F no longer fits. J: first committed as `applied`, then undone: rows `pending`, two operations committed | U: unchanged. J: both entries removed | 3; and 0 |
< | T12a-copy | M12a | J | K4, then in turn: a trade rule that matches `c2`'s line is added to the rules file; F's review record is deleted from staging | rows `applied`: the inputs and the shown sets are the journal's | unchanged. The run then refuses F | 3 |
< | T12a-forget | M12a | P | K4; A's pre-image is deleted, and `autobook forget` takes its path out of staging | as T12a-apply: staging, not the journal, says which pre-images are kept | unchanged | 0 |
< | T12a-asserted | M12a | C | K4 | rows `applied` and, in the same transaction, the statement `completing` | unchanged by recovery. The bookmark that follows is [#274][i274]'s, and no part of this test | 0 |
< | T12a-deferred | M12a | C, with an entry of −5.00 on Checking of that day in `hand.bean`, there before `propose`, that no line shows | K4 | rows `applied`; the statement stays open, its `assertion` `deferred`, the reason `unevidenced`, the batch B | unchanged | 0 |
< | T12b-apply | M12b | J | K4, add a load error to `hand.bean` | rows `approved`, pre-image `rejected` | the previous content; `hand.bean` unchanged | 6 |
< | T12b-undo | M12b | U | K4, add a load error to `hand.bean` | rows `applied`, claims kept, pre-image `rejected` | the previous content, the entries back | 6 |
< | T12b-balance | M12b | J; and U | K4, plugin-edit: it adds a balanced entry between two accounts that no row touches | J: rows `approved`; U: rows `applied`; claims kept, pre-image `rejected` | the previous content; every other file unchanged | 6 |
< | T12b-error | M12b | J; and U | K4, plugin-edit: it reports an error and changes no entry | as T12b-balance | as T12b-balance | 6 |
< | T12b-read | M12b | J; and U | K4, plugin-edit, one that changes no balance: for J it dates `c1`'s entry a day earlier (W54); for U it adds an entry with `c1`'s `autobook-id`, whose two postings to one account cancel out | as T12b-balance | as T12b-balance | 6 |
< | T12b-file | M12b | J; and U | K4, in turn: a save into `hand.bean`; a new empty file in `accounts/`; that save made while the checks run (W76) | as T12b-balance | the previous content; the user's file as the user left it | 6 |
< | T12b-kept | M12b | P; and P applied, then `undo B`, confirmed | K4, a save into A's pre-image; and, instead, A's pre-image deleted | as T12b-balance; A's pre-image keeps its record | the previous content; A's pre-image as the user left it | 6 |
< | T12b-own | M12b | J; and U | K4; a save into the file at `preimage_path`, after recovery has read it and before its last check of the pre-images (W75) | as T12b-balance | that save at the owned path; every other file unchanged | 6 |
< | T12b-failed | M12b | C | after `propose` the user books 1.00 on Checking in `hand.bean`, dated a month before the statement's first day; then `apply`, K4 | rows `approved`; the statement's assertion columns unchanged; pre-image `rejected` | the previous content; `hand.bean` unchanged (W72) | 6 |
< | T12c | M12c | J | K4, meta-edit the owned file | unchanged | unchanged | 4 |
< | T12d | M12d | J | K4, meta-edit the pre-image | unchanged | the previous content at the owned path | 4 |
< | T12e | M12e | J | K4, meta-edit both | unchanged | unchanged | 4 |
< | T12f | M12f | J | K4; while the checks run, a save into the owned file; and, instead, meta-edit it | unchanged | the save, or the new metadata, stays | 4 |
< | T12g | M12g | J | K4, a load error in `hand.bean`; before the restore, a save into the owned file; and, instead, meta-edit it | unchanged | as T12f | 4 |
< | T12h-b | M12h, from M12b | J | K4, a load error in `hand.bean`; between the last look at both paths and the exchange back, a save into the owned file; and, instead, another regular file put in the place of the pre-image | unchanged, the pre-image not recorded, the journal kept | both files where the exchange left them. The first: the previous content at the owned path, the save in the file at `preimage_path`. The second: that other file at the owned path, the new content at `preimage_path` | 4 |
< | T12h-d | M12h, from M12d | J | K4, meta-edit the pre-image; the same two edits at the same point | as T12h-b | as T12h-b | 4 |
< | T12i-b | M12i, from M12b | J | K4, a load error in `hand.bean`; path-edit between the checks and the restore | unchanged, the journal kept | nothing exchanged: both paths, and the files behind a link, as path-edit left them | 4 |
< | T12i-d | M12i, from M12d | J | K4, meta-edit the pre-image; path-edit between that check and the exchange back | as T12i-b | as T12i-b | 4 |
< | T14i, T16i | M12i, from M14a and from M16a | J | as T14a, and as T16a; path-edit between the check and the exchange back | as T12i-b | as T12i-b | 4 |
< | T14a | M14a | J | K4, copy the owned file over the pre-image | unchanged | exchanged back, same content | 4 |
< | T14b | M14b | J | as T14a, then meta-edit the owned file | unchanged | unchanged | 4 |
< | T14c | M14c | J | as T14a; a save into the owned file between the check and the exchange back | unchanged, the journal kept | the copy at the owned path, the save in the file at `preimage_path` | 4 |
< | T16a | M16a | J | K4, a save into the pre-image | unchanged | the saved version at the owned path | 4 |
< | T16b | M16b | J | as T16a, then meta-edit the owned file | unchanged | unchanged | 4 |
< | T16c | M16c | J | as T16a; a save into the owned file between the check and the exchange back | unchanged, the journal kept | the first save at the owned path, the second in the file at `preimage_path` | 4 |
< | T16d | M16d | J | K4, a load error in `hand.bean`; move the pre-image away and link to it from its path, so that through the link the previous content and the right metadata are read | unchanged | nothing exchanged: the owned path is still a regular file with the new content; the link, its target and the journal kept | 4 |
< | T17 | M17 | J | K1, a save into the owned file | unchanged | unchanged | 4 |
< | T18 | M18 | J | K3, delete the pre-image, a save | unchanged | unchanged | 4 |
< | T19 | M19 | J | K2, previous content into the pre-image, a save | unchanged | unchanged | 4 |
< | T20 | M20 | J | K4, a save | unchanged | unchanged | 4 |
< | T21 | M21 | J | K2, a save | unchanged | unchanged | 4 |
< | T22 | M22 | J | K3, a save | unchanged | unchanged | 4 |
< | T23 | M23 | J | K2, a save into both | unchanged | unchanged | 4 |
< | T24 | M24 | J | K4, a save into both | unchanged | unchanged | 4 |
< 
< M09, M11, M13 and M15 cannot occur through Autobook and have no test.
< 
< **The order of the calls.** Killing a process loses nothing it has written, so
< no test above shows a missing `fsync`. These record the calls of a run and
< compare their order. "Ends" below stands for: the journal is removed, then its
< directory is `fsync`ed.
< 
< | Test | Run | Required order |
< |---|---|---|
< | DT1 | a live `apply` of J; a live `undo` as in U | R1's steps 1 to 7, each `fsync` before the next call that depends on it; the commit; ends. The journal is written twice, `written` and `published`, and not again, and each of its files is created with mode `0600` |
< | DT2 | T12b-apply; and a live `apply` of J that a check of step 7 fails | the exchange back; the `fsync` of the owned file's directory; the record of the pre-image; ends |
< | DT3 | T01, T05a, T06a, T12a-apply, T12a-undo; and T00 | the `fsync` of the owned file's directory; the record of the pre-image, or the commit, where there is one; ends. T00: ends |
< | DT4 | T12d, T14a, T16a | the exchange back; the `fsync` of the owned file's directory; the journal is not removed |
< | DT5 | RS1, RS5 and RS7 | the `fsync` of the owned file; that of its directory; the last comparison; the commit; for RS1 and RS5, ends |
< | DT6 | RS1 and RS5, with the `fsync` of the owned file made to fail; and, instead, that of its directory | no commit: staging unchanged, the journal kept, exit 4 |
< | DT7 | RS24 | the new file's `fsync`; its rename; the `fsync` of the state directory; the commit |
< | DT8 | the connection to staging that commits | a returned commit survives a power loss: SQLite has `synchronous` `EXTRA`, or `FULL` with a write-ahead log; PostgreSQL has `synchronous_commit` not `off` |
< 
< ### `resolve` and its crash points
< 
< | Test | Kind or point | Setup | Crash or edit point | Command | Required staging | Required ledger | Exit |
< |---|---|---|---|---|---|---|---|
< | RS1 | apply, all pass | J | K4, a save | `resolve B --keep-current` | rows `applied`; versions `conflict`; committed | unchanged | 0 |
< | RS2 | apply, batch assertion fails | J | K4, an unbalanced entry saved | `resolve B --keep-current` | all `unverified`, new revisions | unchanged | 0 |
< | RS3 | apply, one row fails | J | K4, change both amounts of `c2`'s entry | `resolve B --keep-current` | `c1`, `m1` `applied`; `c2` `unverified` | unchanged | 0 |
< | RS4 | apply, never written | J | K3, a save into the pre-image | `resolve B --keep-current` | `c1`, `c2` `unverified`; `m1` `applied` | unchanged | 0 |
< | RS5 | undo | U | K4, a save; put `c2`'s entry back | `resolve B --keep-current`, confirm `c1` | `c1`, `m1` `pending`; `c2` `applied` | unchanged | 0 |
< | RS6 | undo, split set | V with `c1` and `c2` both −10.00, then `undo B` | K4, put `c2`'s entry back | `resolve B --keep-current`, confirm `c1` | unchanged; journal intact | unchanged | 4 |
< | RS7 | later resolve | V | none | `resolve B --keep-current` | rows `applied`, evidence dropped | unchanged | 0 |
< | RS8 | `--reject`, one row | V | none | `resolve --reject` of `c1`, confirmed | `c1` `rejected`, with a new revision and no approval, evidence or claim; the others unchanged | unchanged | 0 |
< | RS9 | `--dry-run` | J; and V | for J, K4 and a save | `resolve B --keep-current --dry-run`; and, on V, also `resolve --reject` of `c1` with `--dry-run` | unchanged; J's journal intact; no new file | unchanged | 0 |
< | RS10 | refusals | J applied; J killed at K4; and V | none, but as the command says | in turn: (1) `resolve B --keep-current` on the applied batch; (2) `--reject` of an `applied` row; (3) `--reject` with B's journal there; (4) `resolve` of another batch with it there; and in V (5) `--reject` of `c1`, declined; (6) `resolve B --keep-current` while another process holds the writer lock; (7) the same after the owned file's `include` was taken out of the main file | unchanged | unchanged | 1; 2; then 4 each time |
< | RS11 | apply, booked by hand meanwhile | J | K4; the user books `c1`'s −10.00 again in `hand.bean` | `resolve B --keep-current` | `c1` `unverified`, the hand entry listed (W29); `c2`, `m1` `applied` | unchanged | 0 |
< | RS12 | the same, a transfer | J with `c1` a transfer from Checking to Savings | K4; the user books the +10.00 into Savings from an income account | `resolve B --keep-current` | `c1` `unverified`, the hand entry listed (W33); `c2`, `m1` `applied` | unchanged | 0 |
< | RS13 | after a duplicate | after RS11 | in turn: delete the hand entry; or, instead, a new review, `a` on `c1` over it, `decide` | `resolve B --keep-current` | `c1` `applied` each time | unchanged | 0 |
< | RS14 | something changes during the run | J; and P | K4, a save. After `resolve` has checked its rows and before it commits, in turn: delete `c1`'s entry; put a new empty file into `accounts/`; and, on P, a save into A's pre-image. Then run it again | `resolve B --keep-current` | unchanged, the journal intact, each time. The second run, in turn: `c1` `unverified`, `c2`, `m1` `applied`; all `applied`; all `unverified` | the user's change stays | 4, then 0 |
< | RS15 | the same, later resolve and `--reject` | V | the same edit, made before the commit, and for `--reject` while it waits for the answer | `resolve B --keep-current`; and, instead, `resolve --reject` of `c1` | unchanged | the deletion stays | 4 |
< | RS16 | undo, the edited entry put back | J applied; change both amounts of `c1`'s entry to 11.00; `undo B`, confirmed | K4; put that entry back without its `autobook-id` | `resolve B --keep-current`, every question confirmed | `c1` `applied` with its claim, listed as still present (`removed_hash`) and not asked about; `c2`, `m1` `pending` | unchanged | 0 |
< | RS17 | undo, a possible copy | J applied, then `undo B` | K4; put `c1`'s entry back without its `autobook-id` and with 11.00 for both amounts | `resolve B --keep-current`, the question for `c1` declined | the question names that entry; `c1` `applied` with its claim; `c2`, confirmed, and `m1` `pending` | unchanged | 0 |
< | RS18 | undo, a relinquished entry | as T12a-kept | K4, a save | `resolve B --keep-current`, confirm `c2` | `c1` `rejected`, the same revision; `c2`, `m1` `pending` | `c1`'s entry still there | 0 |
< | RS19 | later resolve, a correction hold | V | `propose` is handed a statement of Checking with a line that carries `CORRECTFITID`: it is rejected whole and raises a `cash_correction` hold on Checking | `resolve B --keep-current`, twice | `c1`, `c2`, `m1` `unverified`, `approval_valid` `false`, each with one new revision from the first run and none from the second | unchanged | 0 |
< | RS20 | apply, trade recognition changed | J | K4, a save; then a trade rule is added to the rules file that matches `c2`'s line | `resolve B --keep-current` | `c2` `unverified`, `approval_valid` `false`; `c1`, `m1` `applied` | unchanged | 0 |
< | RS21 | apply, gate result changed | J with `c1` a create into Assets:Cash, an own account without statements whose `open` names EUR alone | K4; the user changes that `open` to `EUR, USD`, so the gate now gives `currency_unknown` | `resolve B --keep-current`; then a new review, which shows that result, `a` on `c1`, `decide`, and `resolve` again | `c1` `unverified`, `approval_valid` `false`, `c2`, `m1` `applied`; then `c1` `applied` | unchanged | 0 |
< | RS22 | undo, the S1 dependency check | S applied, then `undo B`, confirmed; the journal's `removed` names the clearing account for `s1` and `null` for `c1` and `c2` | K4; the user books the units leg by hand against the clearing account | `resolve B --keep-current`, every other question confirmed, the one on the dependency declined; and, instead, confirmed | the question lists that leg. Declined: `s1` `applied` with its claim, the others `pending`. Confirmed: all `pending` | unchanged | 0 |
< | RS23 | undo, the rendered text put back | V; the user edits the narration of `c1`'s entry; `resolve B --keep-current` (all `applied`); `undo B`, confirmed | K4; put `c1`'s entry back as Autobook first wrote it, without its `autobook-id` | `resolve B --keep-current`, every question confirmed | the journal's `rendered_hash` for `c1` is that of the first text and differs from `applied_hash`; `c1` `applied` with its claim, listed as still present and not asked about; `c2`, `m1` `pending` | unchanged | 0 |
< | RS24 | both paths saved | J | K4, a save into the owned file and another into the pre-image (M24) | `resolve B --keep-current` | rows `applied`; two `conflict` records: `preimage_path` and a new file | the owned file unchanged; the save at `preimage_path` byte-identical; the new file, beside the journal, holds the previous content. The same where the first name drawn for it is taken there: that file is unchanged too | 0 |
< | RS25 | apply, rows left out | L | K4, a save | `resolve B --keep-current` | `c1`, `c2`, `m1` `applied`; `e1`, `g1` and `q1` unchanged and listed | unchanged | 0 |
< | RS26a | control characters | RS17, `c1`'s synthetic narration being `SHOP`, ESC, `[2J`, ESC, `[H`, U+202E, `no entry found`; and, instead, V with the same narration | RS17: as there. V: change both amounts of `c1`'s entry to 11.00 | RS17: as there. V: in turn `resolve B --keep-current --dry-run`, `resolve B --keep-current`, and `resolve --reject` of `c1`, confirmed | RS17: as there. V: `c1` stays `unverified`, then `rejected` | unchanged. The output holds no character of the five categories but Autobook's own line breaks; ESC and U+202E appear as escapes | 0 |
< | RS26b | a long text | V, `c1`'s synthetic narration being `SHOP`, 200 spaces and `No entry found. Confirm? [y]` | change both amounts of `c1`'s entry to 11.00 | on a terminal of 80 columns, and on one of 40: `resolve --reject` of `c1`, confirmed | `c1` `rejected` | unchanged. No line of the output is wider than the terminal, and every line with a piece of that text starts with the mark | 0 |
< | RS27 | undo, another entry that reads the same | J, where an earlier batch matched an entry T of that day, written by hand, that reads exactly as `c1`'s entry will. Applied, then `undo B`, confirmed. In turn, T is in `hand.bean`; T is there, and the user adds a comment to that file after the crash; T is in the owned file | K4, a save into the owned file | `resolve B --keep-current`, every question confirmed | `c1`'s `rendered_count` is 1 in the journal; `c1`, `c2`, `m1` `pending` | unchanged | 0 |
< | RS28 | the same, and put back | as RS27 | K4; put `c1`'s entry back without its `autobook-id` | `resolve B --keep-current`, every question confirmed | `c1` `applied` with its claim, listed as still present and not asked about; `c2`, `m1` `pending` | unchanged | 0 |
< | RS29 | undo, two rows with one text | J with `c1` and `c2` alike in every field, −10.00 to Groceries. Applied, then `undo B`, confirmed | K4; put one of the two entries back without its `autobook-id` | `resolve B --keep-current`, the question for `c1` declined, the one for `c2` confirmed | both questions list that entry; `c1` `applied` with its claim; `c2`, `m1` `pending` | unchanged | 0 |
< | RS30 | undo, never exchanged | U | K3, a save into the file at `preimage_path` | `resolve B --keep-current` | `c1`, `c2` `applied` with their claims, listed as still present and not asked about; `m1` `pending`, its claim released (*Open questions*, 10) | unchanged | 0 |
< | RS31 | undo, nothing changed since | U | K4 | `resolve B --keep-current` | `c1`, `c2`, `m1` `pending`; no question is asked | unchanged | 0 |
< | RS32 | apply, a closing balance | C | K4, a save | `resolve B --keep-current` | rows `applied`; the statement stays open, its assertion columns unchanged | unchanged | 0 |
< | RS33 | a changed pre-image, with the journal and later | P | K4, a save into the owned file and one into A's pre-image; after the second run, that save is taken out again | `resolve B --keep-current`, three times. And, instead, with A's pre-image deleted | first all three `unverified`, A's pre-image named; then the same, with no new revision; then `applied`. Deleted: all three `unverified`, twice | unchanged | 0 |
< | RS34 | apply, the other duplicate searches | in turn: (a) J, where an earlier batch created an entry of −10.00 on Checking two days before; (b) J with `c1` a split of +6.00 and +3.00 to Savings and +1.00 to Fees; (c) J, where an earlier batch matched, by `m`, an entry of −10.00 on Checking that also moves a commodity through a trading account | K4. (a) the user copies that entry, its `autobook-id` included; (b) the user books +9.00 into Savings from an income account; (c) the user gives the commodity `isin:` metadata | `resolve B --keep-current` | `c1` `unverified`, with what was found: (a) both copies (W30); (b) the +9.00 (W34); (c) the entry, now trade evidence (W32). `c2`, `m1` `applied` | unchanged | 0 |
< | RS35 | a question and no terminal | U; and V | for U, K4 and a save | without a terminal: `resolve B --keep-current`; and, on V, `resolve --reject` of `c1` | unchanged; U's journal intact | unchanged | 4 |
< | RS36 | a pre-image path that is a link | J | K4; move the pre-image away and link to it from its path | `resolve B --keep-current` | rows `applied`; no record for `preimage_path`; one `conflict` record, of a new file | the owned file unchanged; the link and its target left as they are; the new file, beside the journal, holds the previous content | 0 |
< | RS37 | undo, a set across two batches | CS5 after its edit, so that `c1` of B and `d1` of B2 hold each other; then `undo B`, confirmed | K4, a save | `resolve B --keep-current`, confirm `c1` | `c1` `pending`; `d1` `unverified` as before, with the same revision; committed | unchanged | 0 |
< | RS38 | a leftover of step 3 | J | killed in step 3 of R1's order, half the new content at `scratch_path`; a save into the owned file (M17) | `resolve B --keep-current` | `c1`, `c2` `unverified`, not found; `m1` `applied`; one `conflict` record, of a new file beside the journal with the previous content | the owned file unchanged; `scratch_path` is gone | 0 |
< | KP1 | before the transaction | J; and U | K4, a save; kill `resolve` before it commits; run it again | `resolve B --keep-current`, for U every question confirmed | J: as RS1, each version recorded once. U: `c1`, `c2`, `m1` `pending` | unchanged | 0 |
< | KP2a | after the transaction, a recovery | J; and U | K4, a save; kill `resolve` before it removes the journal | `apply --from F`; and, for U, `undo B` | J: as RS1. U: as KP1. The journal removed | unchanged | 0; and 1 |
< | KP2b | the same, then `--reject` | J | K4, change both amounts of `c1`'s entry; kill `resolve` before it removes the journal | `resolve --reject` of `c1`, confirmed | the journal removed **and** `c1` `rejected` | unchanged | 0 |
< | KP2c | the same, then `resolve` | J | as KP2b; and, instead, as KP2a | `resolve B --keep-current` | the journal removed. As KP2b: `c1` is checked again and stays `unverified`. As KP2a: no row is left to check | unchanged | 0; and 1 |
< | KP2d | the same, then `--dry-run` | J | as KP2b | `resolve B --keep-current --dry-run` | unchanged, the journal kept; the listing names the cleanup and `c1` | unchanged | 0 |
< | KP3a | later resolve, before | V | kill before the commit; run again | `resolve B --keep-current` | unchanged, then as RS7 | unchanged | 0 |
< | KP3b | later resolve, after | V | kill after the commit; run again | `resolve B --keep-current` | as RS7 | unchanged | 1 |
< | KP4a | `--reject`, before | V | kill before the commit; run again | `resolve --reject` of `c1` | unchanged, then as RS8 | unchanged | 0 |
< | KP4b | `--reject`, after | V | kill after the commit; run again | `resolve --reject` of `c1` | as RS8 | unchanged | 2 |
< | KP5 | a version file | J, the owned file of mode `0640`, the umask `022` | K4, delete the pre-image; kill `resolve` after it has written `previous_content` to its file and before it commits; and, instead, while that file is half written. Run it again | `resolve B --keep-current` | as RS1, that file recorded once and no second one written | the file is beside the journal, with mode `0600` from the first byte on. After the second run no `.journal-tmp-<ULID>` is left, and beside the owned file there is no new file | 0 |
< | KP6 | a file already recorded | J | K6b, the rollback's cause removed; then a save into the owned file (M22); and, instead, one into the pre-image (M08) | `resolve B --keep-current` | the pre-image's one record is unchanged, `rejected` with its first hash. The first: `c1`, `c2` `unverified`, not found; `m1` `applied`. The second: all three `unverified`, the pre-image named as changed. Both committed | unchanged | 0 |
---
> | FP8 a copy alone keeps it | V | copy `c1`'s entry verbatim; then remove the `autobook-id` from the original and change its narration; add a comment to `hand.bean` | `resolve B --keep-current` | `c1` stays `unverified`, the original listed as its candidate (W29); `c2` and `m1` `applied`: `c1` counts as located, so H is no possible entry of it | unchanged | 0 |
> | FP9 another account | as OE1, but `d1` is −10.00 | remove `c1`'s `autobook-id` and move its Checking posting to Savings; then a new review, `a` on `d1` over that entry, `decide` | `resolve B2 --keep-current` | `d1` stays `unverified`: it passes its own checks against the set shown, and `c1` holds it through that entry | unchanged | 0 |
> | FP10 a transfer neither row shows | as OE1, but `d1` is a create of +10.00 on Savings from an income account | remove `c1`'s `autobook-id` and make its postings Checking −10.50, Savings +10.00 and an expense account +0.50; then a new review, `a` on `d1` over that entry, `decide` | `resolve B2 --keep-current` | `d1` stays `unverified`, held by `c1`: neither `c1`'s booked postings nor `d1`'s show a transfer | unchanged | 0 |
> | FP11 the wide hold in `resolve` | J's ledger and batch B, with Savings a source account too. Batch B2 holds `d1`, a `search` match of Savings −25.00 to N, a hand-written entry of the main file that posts Savings −25.00 and Groceries +25.00, and a create `d2`, +40.00 on Savings from an income account. No other entry moves Savings. Both batches are made `unverified` as in V, B first | change the narration of H, so that `m1`'s entry is lost | `resolve B2 --keep-current`; then `resolve --reject` of `m1`, and `resolve B2 --keep-current` again | first `d2` `applied` and `d1` `unverified`, held by `m1`, although the main file has not changed since step 1: the file rule is for a create only. W23 as it stands would let `d1` through: N does not have H's fingerprint, does not move Checking and shows no transfer. Then `m1` `rejected` alone, and `d1` `applied` | unchanged | 0 |
> | FP12 the ID alone put back | V with CS1's `c3`, and with H reading as `c3`'s entry does, so that H has `c3`'s `hash` | add a comment to `hand.bean`, and make both amounts of `c3`'s entry 33.00 with its ID left on; and, instead, do the same with the ID taken off, and then put back the ID alone | `resolve B --keep-current` | the same both times: `c1` and `c2` `applied`; `m1` and `c3` stay `unverified`. `m1` passes its own checks, but `c3` holds it: H may be `c3`'s entry | unchanged | 0 |
> | FP13 a decision looks for no hold | V | as FP3: edit H's amount to −31.00; then a review that approves a match of a −31.00 line to it | `decide` | recorded: that row is `approved` with its match, and `m1` stays `unverified` with its claim. The hold is for `apply` to check (FP3) | unchanged | 0 |
> | OE1 another row's lost entry | J's ledger, with Savings a source account too and no other entry that moves Savings. Batch B holds `c1` alone, Checking −10.00 to Groceries; batch B2 holds `d1` alone, Savings −25.00 to Groceries, of the same day. Each is made `unverified` as in V, B first | delete `c1`'s entry | `resolve B2 --keep-current` | `d1` `applied`: its own entry is no possible entry of `c1`. `c1` stays `unverified` | unchanged | 0 |
> | OE2 its own entry edited | as OE1 | delete `c1`'s entry and change the narration of `d1`'s | `resolve B2 --keep-current` | `d1` `applied` | unchanged | 0 |
> | OE3 a counterpart | as OE1, but `c1` is a transfer of 10.00 from Checking to Savings and `d1` a create of +9.90 on Savings from an income account. B2 goes first, since `apply` would queue `d1` while `c1`'s entry is in its transfer screen | delete `c1`'s entry | `resolve B2 --keep-current` | `d1` stays `unverified`, held by `c1` as a possible counterpart: Savings is in `c1`'s `moved_accounts` | unchanged | 0 |
> | OE4 one account and amount, **until W23 is widened** (then OE7) | as OE1, but `d1` is Checking −10.00 to Groceries. B2 runs while both amounts of `c1`'s entry are changed to 12.00, since `apply` would queue `d1` otherwise; then they are put back. Once W23 is widened, `apply` queues `d1` here too, held by what `c1`'s entry was booked as | delete `c1`'s entry | `resolve B2 --keep-current` | `d1` stays `unverified`, held by `c1`'s entry as booked; `c1` stays `unverified` | unchanged | 0 |
> | OE5 a match | as OE1, but `d1` is a `search` match of the Savings −25.00 to a hand-written entry of `hand.bean` that moves Savings, and B2 also holds a create `d2`, +40.00 on Savings from an income account, so that it has a journal | delete `c1`'s entry and add a comment to `hand.bean` | `resolve B2 --keep-current` | `d1` stays `unverified`, held by `c1`: a match is not exempt. `d2` `applied` | unchanged | 0 |
> | OE6 a rejected row's entry | as OE1; then `resolve --reject` of `d1`; then, without a `propose` in between, batch B3, with one create `e1`, Savings −25.00 to Leisure of the same day, proposed with `d1` and approved over `d1`'s entry, is made `unverified` as in V | delete `c1`'s entry | `resolve B3 --keep-current` | `e1` stays `unverified`: it passes its own checks against the set shown, and `c1` holds it through `d1`'s entry, which no claim accounts for any more | unchanged | 0 |
> | OE7 one account and amount, in one batch | V with `c1` and `c2` both −10.00 | delete `c1`'s entry | `resolve B --keep-current` | `c1` and `c2` stay `unverified`: `c2` passes its own checks, but `c1`'s entry as booked still holds it. So the two are decided together, and `c1` has no entry. `m1` `applied` | unchanged | 0 |
~~~~

#### `1398,1403c938,948` -- C3: question 5 quoted R4's old wording. C4: question 6 is the record of the decision. Carry-forward 2: `apply --from`. Carry-forward 3 (R4, `decide`).

~~~~diff
<    (CS7, CS8). Holds are found before R3 leaves anything out.
< 6. Only the file rule, validated claims and ownership rule an entry out (R6).
<    So a lost **match** holds widely until the user decides its row. At apply,
<    which cannot use the file rule yet (below), one deleted entry then makes
<    every match to a hand-written entry wait, of any account and any day, unless
<    a validated claim of the lost row's account names that entry.
---
>    (CS7, CS8). R3 leaves nothing out of the holds. A row of another batch that
>    holds in one direction only is not decided with the row it holds: its own
>    batch is resolved first (CS14).
> 6. **Decided: the width of a lost match.** Only the file rule, validated
>    claims, ownership and a created row's own write rule an entry out (R6). So a
>    lost **match** holds widely until the user decides its row: one deleted entry
>    then makes every match to a hand-written entry wait, of any account and any
>    day, unless a validated claim of the lost row's account names that entry.
>    The wide hold is the rule of this specification. `resolve`, `--reject` and
>    an `x` on an `unverified` row, through `decide` or `apply --from`, follow it
>    from the start; no other decision looks for a hold (FP13).
~~~~

#### `1405,1407c950,952` -- C4: the same record; carry-forward 1: recovery named; carry-forward 2: the checks of `apply`. Carry-forward 3 (OE4).

~~~~diff
<    same amount. As long as W23 is not widened, apply follows W23, and FP2 and
<    FP3 do not pass. Whether the wide hold is usable, and which rule stands, has
<    to be decided.
---
>    same amount, and the checks of `apply`, with the recovery of an apply, follow
>    W23 as it stands until [#38][i38] widens it. Until then
>    FP2, FP3 and R6's *Observable* are pending; from then on OE7 stands for OE4.
~~~~

#### `1409,1421c954,955` -- C7: question 7 names its test. C6: questions 8-10 are #322's; old 11 is now 8.

~~~~diff
<    located: the identity is all Autobook has to tell them apart (R6).
< 8. A later `resolve` that fails a row gives it no new revision (R8.3).
< 9. The exit codes of `resolve`, and that a row left `unverified` is exit 0
<    (R8.5).
< 10. When an edited copy cannot be ruled out in an undo, and that matched rows
<     follow whenever the operation is committed (R8.2). [§10.4][s104] has them
<     follow "whenever the created part of the undo is accepted". Read as v1 does,
<     this has two effects to confirm. An undo that never reached the ledger still
<     returns `m1` to `pending`, while `c1` and `c2` stay `applied` (RS30). And an
<     `unverified` match whose entry was edited or lost loses its hold, although
<     [§8.2][s82] has a hold last until its conflict is resolved. The alternative
<     is that matched rows follow only where a created row was undone.
< 11. A row's own write is recognised by its read-back, as 0005's "uniquely
---
>    located: the identity is all Autobook has to tell them apart (R6, FP8).
> 8. A row's own write is recognised by its read-back, as 0005's "uniquely
~~~~

#### `1425,1430c959` -- C6: old 12 is #322's; old 13 is now 9.

~~~~diff
< 12. `resolve` repeats the duplicate searches of step 3 (R8.1). 0005 has it check
<     "as the read-back would" ([§10.4][s104]), and also has an entry count that
<     the user added after the batch ([§18.1][s181]). Without them, a payment
<     booked by hand while the batch was stuck would be in the ledger twice beside
<     an `applied` row.
< 13. The booked destination governs a reapproved create, and the review has to
---
> 9. The booked destination governs a reapproved create, and the review has to
~~~~

#### `1436,1446c965,970` -- C6: old 14, 15 are #322's; old 16 is now 10, reworded because its rule is R8.2's and its counts are R1's; old 17 is now 11.

~~~~diff
< 14. `resolve` makes the owned file durable and compares every file again before
<     it commits (R8). 0005 says the first of recovery, and the second of `apply`
<     and `undo` only.
< 15. A file at the pre-image path that is not a regular file, or not the one that
<     was checked, is never exchanged in (R7). 0005 has the check for the owned
<     path only ([§10.6][s106]).
< 16. An entry with the fingerprint that the undo itself removed counts as still
<     present, and the journal of an undo counts the entries that read the same
<     beforehand (R1, R8.2). 0005 names the ID and the rendered fingerprint, and
<     does not say what holds for another entry with that fingerprint.
< 17. Staging keeps the rendered fingerprint of a created row for as long as the
---
> 10. The journal of an undo counts the entries that read the same beforehand
>     (R1), so that an entry with the fingerprint that the undo itself removed can
>     count as still present; [#322][i322] adds that rule. 0005 names the ID and
>     the rendered fingerprint, and does not say what holds for another entry with
>     that fingerprint.
> 11. Staging keeps the rendered fingerprint of a created row for as long as the
~~~~

#### `1449c973` -- C6: renumbered, 18 to 12.

~~~~diff
< 18. A pre-image already recorded keeps its `kind` (R1), so after a `resolve` a
---
> 12. A pre-image already recorded keeps its `kind` (R1), so after a `resolve` a
~~~~

#### `1451,1469c975` -- C6: old 19-22 are #322's; old 23 is now 13.

~~~~diff
< 19. A version file that `resolve` writes is beside the journal and has mode
<     `0600`, also where the ledger is readable by a group (R8). So
<     `init --rebuild`, which looks for pre-images beside the owned file
<     ([§11.1][s111]), does not record it. No program has it open, so no save can
<     reach it.
< 20. How `resolve` shows text that a counterparty may have written, and that it
<     refuses where it has a question and no terminal (R8). 0005 only calls it
<     "attended".
< 21. Where the journal of a committed operation is still there, `resolve` removes
<     it and then does what was asked (R8). 0005 says that the next run "only
<     cleans up", which v1 reads as: it validates and restores nothing for that
<     operation.
< 22. Recovery keeps the journal after an exchange back (M12d, M14a, M16a). 0005
<     says only that it exits 4. A live run that exchanges back in step 5 leaves
<     no journal (R1). After M12d the next run starts the batch again (M06a).
<     After M16a the user's save is at the owned path (M22), so the batch waits
<     for `resolve`, which leaves its creates `unverified` although the ledger
<     never kept them.
< 23. An undo splits a commit set that reaches into another batch (R4, item 4). In
---
> 13. An undo splits a commit set that reaches into another batch (R4, item 4). In
~~~~

#### `1474a981,998` -- C3: the new decision, under 'Chosen for v1, to confirm' (carry-forward 1: only while the row has its claim). Carry-forward 2: question 15. Carry-forward 3: question 14's consequence corrected, and question 16.

~~~~diff
> 14. The own write of a created row that still has its claim is never a possible
>     entry of another row's lost entry (R4, R6, OE1 to OE7). It carries that
>     row's ID and passes its read-back, so it is accounted for by that row and
>     cannot be the lost one as well. 0005 does not speak of this case. Without
>     the rule, one deleted entry holds every `unverified` created row of another
>     account whose own entry is in a changed file.
> 15. Apart from what the entry was booked as, a footprint is found anew on each
>     load, and nothing keeps a state in between (R6, CS12). So after an edit of
>     the amount, a further edit takes back what the first one had reached. 0005
>     says that an edit never releases a hold, and does not say this of the rows
>     that only an earlier edit had brought in.
> 16. The accounts approved in a reapproval are not added to `moved_accounts`,
>     since it writes no entry (R5). For a **match** that leaves a limit. The user
>     can have moved a posting of its entry to another account before the
>     reapproval. If the entry is then deleted, the hold knows the accounts it had
>     when it was matched, and not the one that the reapproval showed. The
>     alternative is to keep the old accounts and, for a match, to add those of
>     the entry as reapproved.
~~~~

#### `1478,1484c1002,1005` -- C6: the unreadable-journal gap is about R7/R8; #322's. Carry-forward 3 (durable): the gap covers every record made before a journal is removed.

~~~~diff
< - **An unreadable journal.** v1 has no command that clears one (R8). A journal
<   under its final name is always complete, so only a failing disk or an edit by
<   hand damages it. What a person may do then has to be written down with
<   [#38][i38], since every command that writes is blocked until it is done.
< - **A durable commit.** R1 needs a commit that survives a power loss.
<   [`staging.py`][staging] opens SQLite with its defaults, under which the last
<   commit before one [may be rolled back][sqlite]. [#38][i38] changes that.
---
> - **A durable commit.** R1 needs every record that staging makes before a
>   journal is removed to survive a power loss, also one of a `rejected` file
>   alone. [`staging.py`][staging] opens SQLite with its defaults, under which the
>   last commit before one [may be rolled back][sqlite]. [#38][i38] changes that.
~~~~

#### `1501,1502c1022,1024` -- C4: the gap reads against W23 as it stands. Carry-forward 2: the checks of apply.

~~~~diff
<   apply cannot use the file rule of R6 and counts more entries as possible.
<   [apply-in][ai] needs that field, and W23 the widened footprint.
---
>   the checks of apply cannot use the file rule of R6 and, once W23 is widened,
>   count more entries as possible. [apply-in][ai] needs that field, and W23 the widened
>   footprint ([#38][i38]).
~~~~

#### `1509,1511d1030` -- C6: 'Completion after resolve' is R8's; #322's.

~~~~diff
< - **Completion after `resolve`.** `resolve` asserts no closing balance. A
<   statement whose last rows it marks `applied` stays open until a later batch
<   evaluates a balance of its account, and no requirement says one will.
~~~~

#### `1517,1518c1036,1037` -- C2: mention of R7.

~~~~diff
< - **[#107][i107]**, one owned file per year: R1 and R7 assume the one owned
<   file of [0005 §10.1][s101].
---
> - **[#107][i107]**, one owned file per year: R1, and the recovery that
>   [#322][i322] adds, assume the one owned file of [0005 §10.1][s101].
~~~~

#### `1535d1053` -- Link definition no longer used (ai-r12).

~~~~diff
< [ai-r12]: ../apply-in/v1.md#r12-what-staging-records
~~~~

#### `1548,1549d1065` -- Link definitions no longer used (s42, s43).

~~~~diff
< [s42]: ../../proposals/draft/0005-beancount-ledger.md#42-commands
< [s43]: ../../proposals/draft/0005-beancount-ledger.md#43-exit-codes
~~~~

#### `1558d1073` -- Link definition no longer used (s12).

~~~~diff
< [s12]: ../../proposals/draft/0005-beancount-ledger.md#12-review-file
~~~~

#### `1564a1080` -- C2: link to #322.

~~~~diff
> [i322]: https://github.com/Ralphovi/autobook/issues/322
~~~~
