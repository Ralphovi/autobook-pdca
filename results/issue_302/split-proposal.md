<!-- pdca:split-proposal v1 -->
# Split proposal — issue 302

<!-- Each child is a COMPLETE brief. Delimiters are HTML comments; `pdca split --accept`
     parses these markers; keep them exactly as written. -->

## Why this slice is oversized

Four attempts, 1564 lines, and each Check round found new gaps in another part of the document. The sign-off of attempt 4 asked for the split and named the cut. The two halves have different sources and different readers:

1. **What is kept and what a hold covers** (R1 to R6: the journal, the evidence, retries, commit sets, reapproval, footprint). This settles what 0005 left open, and it is what the review-file specification waits for.
2. **What a command does with it** (R7, the automatic-recovery table, and R8, `autobook resolve`). This mostly restates 0005 and applies the first half.

The draft exists and most of it was found good. Each child takes its half and corrects the defects of the last sign-off that fall into it: one and one open question in child-1; five, one open question and one security note in child-2.

**Seams considered and rejected.** *R7 apart from R8*: both use one commit rule, one way to read a path and one set of test setups. *The tests apart*: a requirement without its test is what the earlier rounds kept finding.

## Wave sketch

- **First: child-1.** It brings the document, the index row, the setups and kill points every test uses, and R1 to R6.
- **Then: child-2**, `Depends on: child-1`. It fills R7 and R8 in the same file.

**To do by hand after `--accept`** (ordering fields may name only siblings):

1. Both children edit `docs/design/specs/README.md` or the new file only. #197 declares `302`; point it at child-2's issue. #303 names `302` under `Conflicts with`; point it at both.
2. #38's precondition on the tracker names #302's criterion 6. That is child-1.
3. Child-1 says `Refs #302`; child-2 may say `Fixes #302`.

**To confirm when accepting:** the two open questions of the parent brief (width of a lost match, matched rows in an undo). The children carry the suggested answers.

<!-- pdca:child child-1 -->
# Brief — spec-recovery-kept-state

> Child 1 of the issue-302 split. Do reads this file and **reuses the archived draft**: the
> new file `docs/design/specs/recovery/v1.md` in
> `/home/eddie/development/autobook/autobook-pdca/results/issue_302/iteration-v4/patch.diff`.
> `0005` means `docs/design/proposals/draft/0005-beancount-ledger.md`, `ai` means
> `docs/design/specs/apply-in/v1.md`. Line numbers are on `origin/main` at `57a9443`.

- **Slug:** spec-recovery-kept-state
- **Defect / goal:** Nothing specifies what an interrupted batch leaves behind for the next run, nor which rows a crash or an edit may release. 0005 §10.4 (`0005:2409-2416`) lists it as open, and the review-file specification's open questions 35, 36 and 52 wait for it. This slice settles that half: the journal, the evidence on `unverified` rows, retries, rows decided together, reapproval, and the footprint of a hard hold.
- **Success criterion:** `docs/design/specs/recovery/v1.md` is added with the draft's R1 to R6, and:
  1. **The text is the draft's**, except for the changes below. `build-notes.md` lists every other change with its reason.
  2. **R7 and R8 are placeholders**: each heading stands with one sentence that names what it will specify and that a later change adds it. Every reference to them in R1 to R6 still resolves and reads correctly. *Motivation*, *Scope* and *Conventions* say the same.
  3. **Own entry (R4, R6).** The specification says that a row's own entry, where its identity resolves to exactly one entry, never lets another row hold that row, whatever that other row has lost. 0005 leaves such an entry "out of every account and every screen searched for that row" (`0005:3734-3738`). R4's "before R3 leaves anything out" is reworded so that it no longer contradicts this, and two creates of one batch, account and amount still hold each other (CS9).
     - New test: `c1` (Checking, −10.00, batch B) and `d1` (Savings, −25.00 to Groceries, batch B2) are both `unverified`. The user deletes `c1`'s entry. `resolve B2 --keep-current`: `d1` becomes `applied`.
  4. **Width of a lost match (open question 6).** The wide hold stays, and the text says that `ai` W23 holds less until it is widened. FP2, FP3 and R6's *Observable* are marked as pending that change, and *Conformance* says that a pending test is not required yet.
  5. **Conformance** holds the setups, kill points and edits of the draft, all of them, since child-2's tests use them, and the tests JT, EV, RT, CS, RA and FP. *Requirements to tests* lists R1 to R6 only.
  6. **Open questions** keeps the draft's questions that belong to R1 to R6 and to what exists today (staging columns, `preimages.kind`, a durable commit, a lost store). `build-notes.md` lists those left for child-2, with their text.
  7. The index lists the specification as v1, draft, and the front matter names this slice's tracker issue. `git status --porcelain --untracked-files=all` shows the two files only.
  8. `nox -s gate` passes on a tree in which both files are in the Git index.
- **Falsifiability:** Red on the base: `test -e docs/design/specs/recovery/v1.md` fails. Criterion 3 is red on the draft: by its R4 and R6, `d1` stays `unverified` in the new test. C4-verify reports UNVERIFIABLE (exit 77) into §6, because the patch changes `docs/` only. **C4-ci will be red for a reason that is not in the patch:** the gate's tree does not index new files, so the index's link looks broken (pdca-harness#1119). Do not change the patch to work around it.
- **Invariant to restore:** No crash, edit or lost identity lets Autobook write a second booking for a line or release a hold by itself. Source: `0005` §8.2 (`:1482-1486`) and §10.4.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Ordering note:** #300 and #301 are merged; Do first checks that `docs/design/specs/apply-in/v1.md` is in its tree. A sibling adds R7 and R8 afterwards.
- **Surfaces:** data
- **Reproduction:** n/a (new document)
- **Scope (one logical fix) / out of scope:** R1 to R6 with their tests, and the frame of the document. / out of scope: R7, R8 and their tests (the sibling); S2 trade groups; the fields of `apply-in`; code (#38, #39); any edit to 0005, `apply-in` or the review-file specification. `build-notes.md` lists the follow-ups to file: widening W23, and what G1, L4, C195, C196, C220 and open questions 35, 36 and 52 of the review-file specification have to change.
- **External dependencies:** `nox` `typos`
- **Test file:** none (docs only; the checks are criteria 1 to 8 and `nox -s gate`)
- **Difficulty:** high
- **Citations expected:** the 0005 passage for each changed rule; `ai` R5, *A lost entry* and W23 (`ai:629`) for the footprint.
- **Prior-art check (triage cycles):** Four attempts at the whole document are archived in `results/issue_302/iteration-v1/` to `iteration-v4/`. The findings of attempt 4 are in its `SUMMARY.md` §6. No open pull request.
- **Disposition hint:** new-feature

## Notes for Do

- Do not restructure the draft. Four rounds have checked its text; every sentence that changes has to be checked again.
- The tests of R1 to R6 run `resolve` and recovery. They stay as they are: the commands exist in 0005 §10.4, and the sibling specifies them in full.
- #303 may take the mark `x` off `unverified` rows. R4 item 2 and CS11 describe that `x`. If #303 is in the base, `resolve --reject` alone rejects, and CS11 goes.

## STOP discipline

Draft only until Check sign-off. The PR MUST NOT be marked ready before sign-off accepts.
This settles a contract, so it is NEEDS-HUMAN at sign-off.
<!-- pdca:end child-1 -->

<!-- pdca:child child-2 -->
# Brief — spec-recovery-commands

> Child 2 of the issue-302 split. Do reads this file and **reuses the archived draft**: the
> new file `docs/design/specs/recovery/v1.md` in
> `/home/eddie/development/autobook/autobook-pdca/results/issue_302/iteration-v4/patch.diff`.
> The base already holds its R1 to R6, setups and tests, added by the sibling. `0005` means
> `docs/design/proposals/draft/0005-beancount-ledger.md`, `ai` means
> `docs/design/specs/apply-in/v1.md`. Line numbers are on `origin/main` at `57a9443`.

- **Slug:** spec-recovery-commands
- **Defect / goal:** The recovery specification has R7 and R8 as placeholders. This slice fills them: the decision table of automatic recovery, and `autobook resolve` with its forms, exit codes and crash points. For these rules 0005 §10.4 to §10.6 governs; a difference is a mistake here.
- **Success criterion:** `docs/design/specs/recovery/v1.md` gains the draft's R7 (with R7.1) and R8 (R8.1 to R8.6) and their tests, corrected as follows:
  1. **The text is the draft's**, except for the changes below. `build-notes.md` lists every other change with its reason. No rule of R1 to R6 changes.
  2. **Durable first (R8).** Before `resolve` commits, it makes durable **every** ledger file its decision depends on, and their directories, not only the owned file. Otherwise an edit in `hand.bean` can be lost in a power cut after the row is `applied`. A test beside DT7 records the calls for RS13's case, where the user deleted a duplicate in `hand.bean`. Where a file cannot be made durable: nothing recorded, exit 4.
  3. **Versions held (R8).** `resolve` names every version it records, with its path. It says which of them holds a save that the ledger does not contain. It does so for an apply, for an undo and under `--dry-run`. RS24 asserts it, and one test each covers the undo and the `--dry-run`.
  4. **Rows left out (R7.1).** The commit refers to `ai` R7 (`ai:1047`) and R12 (`ai:1217`) for every kind of row, instead of its own summary. A row queued for `the entry has an identical copy` stays `approved` with its match, claim, approval and revision; a row `match_changed` returns to `pending` with its match cleared. T12a-left covers both.
  5. **An undo clears `applied_hash` together with `applied_entry`** (R7.1, R8.2; `ai:217`: it is `null` where the row has no `applied_entry`). T12a-undo checks it.
  6. **M09, M11, M13 and M15** each get a test: a person has copied Autobook's new content over the owned file while the journal is *written*, and the run does what the row with the *published* journal says. The sentence that they "have no test" goes.
  7. **Matched rows in an undo (open question 10).** In R8.2 a matched row returns to `pending` only where a created row of the batch was undone, or the batch had none; and an undo does not end the hold of an `unverified` match whose entry was edited or lost. RS30 changes (`m1` stays `applied`), and a test covers the hold. *Open questions* says how this reads "whenever the created part of the undo is accepted" (`0005:2374-2407`).
  8. **Text that is shown.** The rule for text from the ledger, the journal or a statement binds the messages of automatic recovery as well as those of `resolve`.
  9. **Coverage.** Automatic recovery has one row for a committed operation and one for each of the 24 combinations of owned file, pre-image and journal. *Requirements to tests* maps every reachable row and branch, each form of `resolve` and each crash point to a test.
  10. No placeholder is left, *Open questions* holds the draft's questions of R7 and R8, only this file changes, and `nox -s gate` passes.
- **Falsifiability:** Red on the base: R7 and R8 hold one sentence each. Criteria 2 to 8 are each red on the archived draft by reading: for example, its R8 `fsync`s "the owned file, and then its directory", and it says "M09, M11, M13 and M15 … have no test". Criterion 9 is falsifiable by counting. C4-verify reports UNVERIFIABLE (exit 77) into §6, because the patch changes `docs/` only. C4-ci should be green: no file is new.
- **Invariant to restore:** A run after a crash either finishes the operation, restores what was there, or stops with every version kept. It never reports a row `applied` that the ledger on disk does not hold. Source: `0005` §10.4.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Depends on:** child-1
- **Ordering note:** The sibling adds the document this slice completes. If R1 to R6 are not in the base, stop and report it.
- **Surfaces:** data
- **Reproduction:** n/a (new text)
- **Scope (one logical fix) / out of scope:** R7, R8, their tests and their open questions. / out of scope: R1 to R6 (the sibling); S2 trade groups; code (#38, #39); any edit to 0005, `apply-in` or the review-file specification. The third value `conflict` of `preimages.kind`, which the CHECK in `src/autobook/staging.py:230` does not allow, stays an open question for #38.
- **External dependencies:** `nox` `typos`
- **Test file:** none (docs only; the checks are criteria 1 to 10 and `nox -s gate`)
- **Difficulty:** high
- **Citations expected:** the 0005 passage for each changed rule (§10.3 steps 7 and 8, §10.4, §10.5, §10.6); `ai` R4, R7 and R12.
- **Prior-art check (triage cycles):** Four attempts at the whole document are archived in `results/issue_302/iteration-v1/` to `iteration-v4/`. The findings of attempt 4 are in its `SUMMARY.md` §6. No open pull request.
- **Disposition hint:** new-feature

## Notes for Do

- Do not restructure the draft. Take the changed passages one by one.
- #303 may take the mark `x` off `unverified` rows. R8.4 says that "an `x` on an `unverified` row in a review file does the same". If #303 is in the base, that sentence goes.

## STOP discipline

Draft only until Check sign-off. The PR MUST NOT be marked ready before sign-off accepts.
This settles a contract, so it is NEEDS-HUMAN at sign-off.
<!-- pdca:end child-2 -->
