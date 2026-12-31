# Build notes: spec-recovery-commands (#322), iteration 3

One file changes: `docs/design/specs/recovery/v1.md`. No test file (docs only, as the brief says). Line numbers are
of the patched file unless marked. Base: `be3c302` (`main` at `57a9443` with #321 folded
in). I started from the second attempt's patch and changed what the carry-forward names;
the rest of that attempt stands.

## The carry-forward findings of round 2

| Finding | What changed |
|---|---|
| C5: a file replaced by one with the same bytes after its `fsync` passes the last comparison | R8, *Equal bytes are not enough* (`:1140`): each `fsync`ed file must still be the same one (device, inode) with the `ctime` from just before its `fsync`; each directory the same one. The `ctime` also catches the same bytes written again in place |
| T5: no test for it | RS45 (`:1786`): renamed over, rewritten in place, a version, a directory above; also R8.3 and `--reject`. DT7c (`:1728`): the next run `fsync`s the replacement |
| `resolve` says "holds none" of a save that deleted the end of the file, or emptied it | *Naming them* (`:1175`): "begins with" counts only for bytes Autobook knows; any other version needs equality. RS46 (`:1787`), with `--dry-run` and for an undo |
| M12b's message rule cannot be met where no file or row is at fault | R7 (`:849`): then the check and a count, that accounts are not shown, `bean-check` for an error's text, and a hint at a plugin where no other ledger file changed. T12b-balance (`:1675`), T12b-error and T12b-failed now state their message |
| A declined question still counts as a verified removal | R8.2 (`:1313`): verified only where the user also confirmed **every** question about the row, the S1 dependency check included. The table's rows no longer overlap. RS47 (`:1788`) declines all, and the dependency alone |
| No test of `resolve`'s standard error | A requirement on every test of `resolve` (`:1734`), text to find in RS26a, RS42 and the new RS48 (`:1789`) |
| C4: no executable proof | Nothing to build: the brief ships no test. See *Red to green* |

Two findings were deferred to the human, since they need R1 to R6 or #39. I only wrote
down what fits in this slice's text: R8.2 says that its rules say when R4 item 4's return
happens, and *Open questions* 10 (`:1849`) names M12j, its cost, and that #39 decides
what a live undo does there. R4 itself is unchanged.

## For sign-off

**The three decisions the brief names (nobody has approved them):**

1. What `resolve` makes durable: R8 *Durable first* (`:1098`), *Open questions* 21. Wider
   than the brief's text: also the directories above, the versions held, and that they are
   still the same files at the commit.
2. What it says about each version: *Naming them* (`:1175`), *Open questions* 27.
3. Matched rows in an undo: R7.1 (`:1038`), R8.2 (`:1354`), *Open questions* 10.
   **M12j** (`:961`) is a new outcome that comes with it: a recovered undo whose checks
   pass, not committed. The user then has to put the entry back and run `resolve`.

**Choices of mine to check:**

- **`ctime` for files, not for directories.** Any save beside the ledger changes a
  directory's `ctime`, so comparing it would refuse runs for nothing. A directory moved
  away and back between its `fsync` and the commit is not seen. Nor is a rewrite of the
  same bytes within one tick of the file system's clock.
- **A `chmod` in that window is exit 4 too**, since it changes the `ctime`. Running again
  is enough.
- **A save that adds to a version is called a save the ledger lacks, also where the owned
  file begins with it.** That can be a false alarm, never a false "none".
- **No account in M12b's message**, only a count, so the user has to look it up. The
  alternative is to show it on standard output, which a driver may log.
- **A live run differs from recovery after a failed exchange back.** R1 is #321's, so
  *Gaps* (`:1969`) hands it to #38.
- From the earlier attempts: M11 commits after an `fsync` of the directory only (*Gaps*,
  for #38), since criterion 2 leaves R7 unchanged there. `--reject` is durable-first too.
  A directory above that the user may not write to is passed over. #321's old item 10
  moved to 17.
- **R1 to R6:** no rule changes. The edits there turn #321's placeholder wording back into
  references to R7, R8 and M-rows.

## Criterion 10: the delegated questions

0005:2409-2416: journal fields and evidence (R1, R2), retries (R3), commit set (R4),
reapproval and destination (R5), footprints (R6), graduation tests (*Conformance*).
apply-in *Not decided*: the same rules. Nothing `resolve` needs is left open.

| Answer | Where `resolve` uses it |
|---|---|
| R3, R4 | R8.1 ("with R3 and R4"), R8.3 (sets, "checked as in R8.1"), R8.4 |
| R5, invalidated approval | R8.1's status table (`approval_valid`), R8.3 |
| R6, states in the listing | R6 ("The listing says that no entry was found"); R8.1; FP5a |

## Citations for the changed rules

- Durable first: 0005:2418-2423, 0005:2360. Versions and M12h: 0005 §10.6, *A displaced
  version is never deleted*.
- Privacy: apply-in R11 ("would then reach a log"); review-file R13 (*Nothing of the file
  on standard error*); threat model (`14-threat-model.md:110`, "Logs carry IDs and counts").
- Verified removal: 0005:2399-2403 (the ID, the fingerprint, and "the user confirms"; the S1
  check). Matched rows: 0005:2404-2405, §10.5, §8.2; `apply-in/v1.md:313`.
- Commit: apply-in R7 (`:1047`), R12 (`:1217`), `:217`; 0005 §10.3 steps 7 and 8. Split
  rule: 0005 §10.4. Cash predicates of the tests: §18.1.

## What I rejected

- **Repeating the `fsync`s after the last comparison** instead of comparing `ctime`: a
  replacement between the comparison and the second `fsync` would be made durable
  unchecked. The order `fsync`, compare, commit stays, with two more bullets.
- **Dropping "begins with" altogether:** the entries of the batch are at the end of the
  owned file, so RS24, RS40 and RS44 would all report a part as possibly missing.
- **A question for each matched row** in place of a stricter "verified": 0005 has the user
  confirm removals, not matches.
- **Changing R4 or R6** (for M12j, or for R4 item 4): #321's rules, which criterion 1
  forbids.
- **Fixing M11 in R7** (also `fsync` the owned file): one sentence, against criterion 2.

## Red to green, and refuting it

No test file, so nothing runs red then green.

- **(a) Genuine red?** **No, not by any gate:** `nox -s gate` passes with or without this
  text. The red is by reading: the base holds R7 and R8 as placeholders, and has no M-row.
- **(b) Production path?** **No:** there is no code yet, and no stand-in was written.
- **(c) Fixture includes the fault?** **Not run.** The specified tests name the failing
  element: the same-byte replacement, the deleting save, the declined question, the
  narration to look for.

So criteria 1 to 9 need a human or reviewer to read them; C4-verify is expected to report
UNVERIFIABLE (exit 77).

**Run:** `engine/nox.sh gate`, all 8 sessions green (3520 tests, 0 broken
links). A first run failed because the sandbox refused PyPI; the second had it allowed.
After it I only rewrapped three lines, and ran `docs` and `typos` again: green.
`gitleaks dir` on the file is clean. My own script: no duplicate test ID, and even table
columns. The target's `pre-commit` was
not run.

## Criterion 1: draft against new text

Draft: `results/issue_302/iteration-v4/patch.diff`, SHA-256 `44fa0920…2f09e`, checked again.
Draft open questions of R7 and R8 are carried as 8→18, 9→19, 10→10 (rewritten, criterion 7),
12→20, 14→21 (rewritten, criterion 2), 15→22, 16→17, 19→23, 20→24 (privacy added), 21→25,
22→26; 27 is new (criterion 3). New gaps: a save not on disk at step 1 (criterion 2), and a
live run whose exchange back fails. *Setups and edits* are identical to the draft where no
hunk is shown. Each hunk below is `diff -U0 draft new`, with its reason first.

### R7 and R8

**Criterion 7 (an `unverified` match is read from staging). Criterion 8 and carry-forward (privacy): what recovery prints, and the message of an exit 4 that the tests can check. Iteration 3: what a failed check names where no row and no file is at fault.**

````diff
@@ -7,5 +7,33 @@
-configuration or staging as they are by then; the list of kept pre-images is the
-one exception (R7.1). In an `apply` only the first check of the review file
-comes before recovery: a file refused there is exit 5 and leaves the journal
-([0005 §10.4][s104], [§12][s12]). `propose`, and a `decide` that would record a
-decision, refuse with exit 4 while a journal exists ([0005 §10.4][s104]).
+configuration or staging as they are by then. The exceptions are the list of
+kept pre-images and, in an undo, an `unverified` match (R7.1). In an `apply`
+only the first check of the review file comes before recovery: a file refused
+there is exit 5 and leaves the journal ([0005 §10.4][s104], [§12][s12]).
+`propose`, and a `decide` that would record a decision, refuse with exit 4
+while a journal exists ([0005 §10.4][s104]).
+
+**What recovery prints.** Recovery runs inside `apply` or `undo`, whose output a
+driver may log. So on neither output stream may it show a payee, a narration, a
+memo, an account or an amount, from the ledger, the journal or a statement: such
+a value "would then reach a log" ([apply-in R11][ai-r11]). It names a row by its
+proposal ID, a file by its path, and a load error by its file and line and never
+by its message, and gives a fixed reason. Where it stops with exit 4 at a row
+of the tables below, the message MUST name the batch, both paths, what the run
+found at each in the terms of the tables (at the pre-image path *missing*, say),
+and for a branch the reason that decided it. What it does show, a path included,
+is under R8's *Text that is shown*.
+
+Where a check fails (M12b), the message MUST name the check, by a fixed text,
+and what it failed on: a row, a file, or a load error with its file and line. A
+check can also fail where there is none of these to name:
+
+- a balance moved that the operation did not move, or a closing balance is not
+  the expected one (W61, W72, and the balance check of an undo). The message
+  then gives the check and the number of balances that failed it, and says that
+  their accounts are not shown;
+- a load error has no file or no line (R1, `errors`). The message then gives the
+  check, the number of such errors, and the file where there is one, and says
+  that Beancount's own `bean-check` shows their text. Autobook does not run it.
+
+Where a balance moved or a new error came although no ledger file changed but by
+the operation, the message says that too, since the cause is then outside the
+files: a plugin, say, or another version of Beancount.
````

**Criterion 7: M12j is a new branch.**

````diff
@@ -89 +117 @@
-| M12 | previous | published | branches M12a to M12i | below |
+| M12 | previous | published | branches M12a to M12j | below |
````

**Criteria 4 and 7: M12a cites apply-in R7 as well as R12, a matched row follows R7.1, and M12a excludes the split case.**

````diff
@@ -100 +128 @@
-| M12a | metadata right, checks pass | `fsync`s the owned file's directory, commits, removes the journal | `applied`; the others as [apply-in R12][ai-r12] | `pending` | continue |
+| M12a | metadata right, checks pass, and not M12j | `fsync`s the owned file's directory, commits, removes the journal | `applied`; the others as [apply-in R12][ai-r12] and [apply-in R7][ai-r7] | `pending`; a matched row as R7.1 says | continue |
````

**Carry-forward (M12h): 0005 §10.6 wants every version as a file.**

````diff
@@ -107 +135 @@
-| M12h | an exchange back, of M12b or M12d, swaps out something other than it checks for | stops: both files stay where the exchange left them and are named, nothing is recorded, the journal stays | unchanged | unchanged | 4 |
+| M12h | an exchange back, of M12b or M12d, swaps out something other than it checks for | stops: both files stay where the exchange left them, a previous content that neither holds is written to a file (below), every file is named, nothing is recorded, the journal stays | unchanged | unchanged | 4 |
````

**Criterion 7, 'the split rule comes first', for recovery.**

````diff
@@ -108,0 +137 @@
+| M12j | metadata right, checks pass, and the result of the undo would split a commit set (R7.1) | commits nothing, keeps the journal | an apply has no such result | unchanged | 4 |
````

**Carry-forward (M12h): the paragraph said that no copy is made; it now says when one is.**

````diff
@@ -111,3 +140,12 @@
-and *undo* rows both stay unchanged. Stopping as in M12h makes no copy: "every
-version it holds" ([0005 §10.6][s106]) is in the files at the two paths and in
-the journal's `previous_content`, which `resolve` writes to a file (R8).
+and *undo* rows both stay unchanged.
+
+**Stopping as in M12h** "keeps every version it holds as a file beside the
+journal" and names the files ([0005 §10.6][s106]). Two versions are the files at
+the two paths, and they stay there. The third is the journal's
+`previous_content`. Where neither path holds these bytes, recovery MUST write
+them to a file beside the journal, as R8 says (*Writing `previous_content` to a
+file*); where an earlier run has written that file, it is found by its content
+and no second one is written. The message names it with the other two. The file
+is not recorded until `resolve` does so (R8, *Versions held*). Where it cannot
+be written, or the run is killed first, the journal still holds the content, and
+the message of a run that failed to write it says so; the exit code stays 4.
````

**Criteria 4 (apply-in R7 and R12), 5 (applied_hash) and 7 (matched-row rules, split rule). Iteration 3: why recovery has nothing to ask.**

````diff
@@ -167,10 +205,28 @@
-The **commit** is one staging transaction. For an apply it records what
-[apply-in R12][ai-r12] records for an `applied` outcome, from `entries`,
-`left_out` and the checks' results, a row of `left_out` included: one that is
-`queued` or `entry_missing` returns to `pending` with a new revision, as if the
-run had not been interrupted. For an undo it returns the removed and the
-released rows to `pending`, clears `applied_entry`, gives each a new revision
-and releases the claim of each released row ([0005 §10.5][s105]); a
-relinquished `rejected` row keeps its status and revision. Both set
-`committed_ts` and record the pre-image as `before`. **Recovery of an undo
-never marks a row applied.**
+The **commit** is one staging transaction. It sets `committed_ts` and records
+the pre-image as `before`.
+
+For an apply it records what [apply-in R12][ai-r12] records for an `applied`
+outcome, from `entries`, `left_out` and the checks' results, as if the run had
+not been interrupted. That covers every row of `left_out`, whatever its status:
+R12 says what each status records, and for a `queued` row
+[apply-in R7][ai-r7] says what its `queue_reason` records.
+
+For an undo it returns the removed rows to `pending`, clears `applied_entry` and
+with it `applied_hash` ([apply-in R4][ai-r4]: `null` where the row has no
+`applied_entry`), and gives each a new revision. A relinquished `rejected` row
+keeps its status and revision. A matched row, one of `released`, follows the two
+rules of R8.2:
+
+- It returns to `pending` only where the removal of at least one created row of
+  the operation is verified. It then has `applied_entry` and `applied_hash`
+  cleared, its claim released and a new revision ([0005 §10.5][s105]). The
+  checks above verify every removal: no ledger file has changed but by the undo,
+  so an edited copy is ruled out and there is nothing to ask (R8.2). And an undo
+  with a journal removes at least one entry (R1).
+- An `unverified` match whose entry was edited or lost stays as it is, and is
+  listed by its proposal ID, with that reason.
+
+The split rule comes first. Where such a match is in one commit set (R4) with a
+row that returns to `pending`, nothing is committed (M12j). The set is found as
+R4 and R6 say, on the ledger as the checks loaded it, with the evidence in
+staging. **Recovery of an undo never marks a row applied.**
````

**Criterion 2: every ledger file. Carry-forward: the directories above, and the versions held. 'item 7' is #321's name.**

````diff
@@ -220,6 +276,32 @@
-step 7), and an editor's save may not be `fsync`ed either. After a power loss
-the ledger could then be the one from before the exchange, while staging says
-`applied` and no journal is left to show it. So before the staging transaction
-of R8.1, R8.2 and R8.3 `resolve` MUST `fsync` the owned file, and then its
-directory. That changes no byte of the ledger. Where either fails, nothing is
-recorded, a journal stays, and the run exits 4.
+*Order of durability*, item 7), and an editor's save may not be `fsync`ed
+either, in the owned file or in any other. After a power loss the ledger could
+then be the one from before the exchange, or lack an edit that the decision
+rests on, such as a duplicate that the user deleted in another file, while
+staging says `applied` and no journal is left to show it. So before the staging
+transaction of R8.1 to R8.4 `resolve` MUST make durable **every ledger file its
+decision depends on**:
+
+- it `fsync`s every live file of the include set as this run loaded it, the
+  owned file included;
+- and then their directories: that of each of those files, each in which an
+  `include` pattern is matched, and that of each file which the journal's or a
+  row's evidence `files` lists and this run no longer loads. Where such a
+  directory is gone itself, the nearest one above it that is there takes its
+  place;
+- and then **every directory above each of these**, up to the root. A directory
+  can be new itself, and its name is in the one above it: without this, a file
+  moved into a new directory can be gone after a power loss although the file
+  and its own directory were `fsync`ed. A directory above that the user may not
+  write to is passed over, since the user can have added no name there.
+
+Where a part of a path is a symbolic link, this holds for the directory of the
+link and for that of its target. `fsync` changes no byte of the ledger.
+
+**The versions too.** A save into a version that Autobook holds need not be on
+disk either, and after the commit `resolve` has reported it as held. So before
+the staging transaction of R8.1 and R8.2 `resolve` MUST also `fsync` every file
+that it records as a version, or finds recorded (*Versions held*), and then its
+directory. For a file that it writes itself, the steps below do that.
+
+Where a file or a directory cannot be made durable, nothing is recorded, a
+journal stays, and the run exits 4.
````

**Carry-forward: a version about to be recorded is compared again too. Iteration 3: equal bytes are not enough.**

````diff
@@ -232,3 +314,18 @@
-with the hash this run saw. Where anything differs, no staging changes, a
-journal stays, and the run exits 4; the next run checks the ledger as it then
-stands. An edit made before the run loaded the ledger is no difference:
+and every version of *Versions held* with the hash this run saw.
+
+**Equal bytes are not enough.** A program can replace a file by another one with
+the same bytes, or write the same bytes into it again, after its `fsync`. The
+hash is then equal, and neither the new content nor the new name need be on
+disk. So the comparison MUST also find what was made durable:
+
+- each file that was `fsync`ed above is still the same one, by device and inode,
+  and its status-change time (`ctime`) is the one it had immediately before its
+  `fsync`. It is looked at after its content was read. For a file that `resolve`
+  wrote itself, the `ctime` is the one after its rename;
+- each directory that was `fsync`ed is still the same one, by device and inode.
+  Its `ctime` is not compared: it changes with every file that an editor puts
+  beside the ledger.
+
+Where anything differs, no staging changes, a journal stays, and the run exits
+4; the next run makes durable what is there by then, and checks the ledger as it
+then stands. An edit made before the run loaded the ledger is no difference:
````

**Criterion 3. Carry-forward: 'none' only where the owned file is shown to contain the version. Iteration 3: the "begins with" test only for bytes Autobook knows.**

````diff
@@ -252,0 +350,36 @@
+
+**Naming them.** `resolve` MUST name every version it records, with its path,
+also one that staging had recorded before. It says of each whether it **holds a
+save that the ledger does not contain**. That Autobook knows the bytes of a
+version does not show that the ledger still has them: an editor may have written
+an older copy over the owned file. So there are three answers:
+
+1. **It holds none**: only where the owned file, as it stands, is shown to
+   contain it. How that is shown depends on whether Autobook **knows the bytes**
+   of the version: they are the journal's `previous_content`, the new content
+   (`after_sha256`), or what the hash of the path's own earlier record (`before`
+   or `rejected`) names.
+   - *Known bytes*: the owned file is equal to the version, or begins with it
+     and what follows starts a new line. For the `previous_content` and for the
+     new content, the owned file is compared instead with what the operation
+     left of the previous content: for an apply the `previous_content` itself,
+     and for an undo that content without the spans of `removed`. The entries
+     that the batch wrote or the undo took out are no save.
+   - *Any other bytes* are a program's save: only where the owned file is equal
+     to the version. That the owned file begins with it shows nothing here. A
+     save that deletes the end of the file leaves such a beginning, and an empty
+     file is one of every file, while the ledger still has the entries that the
+     save deleted.
+2. **The ledger may lack a part of it**: known bytes, where that is not shown.
+   The version is named as what it is: the content before this operation, the
+   content Autobook prepared for it, or that of an earlier operation of the
+   batch.
+3. **It holds such a save**: any other bytes that are not those of the owned
+   file. What the save lacks counts as well as what it adds.
+
+Whole contents are compared, so a save that the user has since merged into the
+owned file at another place, or an edit in the middle of that file, gives
+answer 2 or 3 although nothing may be missing. `resolve` prints this before *The
+last comparison*, so a run that stops after the commit has already said it. With
+`--dry-run` it says the same of what it would record; for a file it would still
+have to write it names the directory, since no name is drawn yet.
````

**Criterion 8. Carry-forward (privacy): paths, output streams.**

````diff
@@ -276,13 +409,20 @@
-**Text that is shown.** A payee, a narration and any other text from the ledger,
-the journal or a statement can hold what a counterparty wrote, and an entry
-keeps most control characters as they are ([Entry format][ef]). Wherever
-`resolve` prints such text, in a listing, a question or a `--dry-run`, every
-character of Unicode category Cc, Cf, Cs, Zl or Zp MUST be shown as a visible
-escape that names its code point, such as `\u001b`, and never as itself. The
-line breaks of an entry shown over several lines are Autobook's own, and each of
-those lines starts with a mark that no line of `resolve`'s own text starts with.
-The terminal MUST NOT be left to wrap one: `resolve` breaks a longer line itself
-at the width of the terminal, 80 columns where it does not know the width, and
-starts every piece with the mark. For this a character counts as at least one
-column, and a wide one as two. So no text can clear the screen, hide a listed
-entry or pass for an answer or a question.
+**Text that is shown.** A payee, a narration and any other text from the
+ledger, the journal or a statement can hold what a counterparty wrote, and an
+entry keeps most control characters as they are ([Entry format][ef]). The path
+of a file can hold such characters too. Wherever automatic recovery (R7), within
+what it may show, or `resolve` prints any of this, in a message, a listing, a
+question or a `--dry-run`, every character of Unicode category Cc, Cf, Cs, Zl
+or Zp MUST be shown as a visible escape that names its code point, such as
+`\u001b`, and never as itself. The line breaks of an entry shown over several
+lines are Autobook's own, and each of those lines starts with a mark that no
+line of Autobook's own text starts with. The terminal MUST NOT be left to wrap
+one: Autobook breaks a longer line itself at the width of the terminal, 80
+columns where it does not know the width, and starts every piece with the mark.
+For this a character counts as at least one column, and a wide one as two. So
+no text can clear the screen, hide a listed entry or pass for an answer or a
+question.
+
+The listings and questions of `resolve` go to standard output, for the user who
+attends it. On **standard error** `resolve` MUST NOT show a payee, a narration,
+a memo, an account or an amount either: a message there follows R7's *What
+recovery prints*.
````

**#321: R5 now says the first resolve MUST store false also where the row fails for another reason (RA6a). The draft's 'is what failed' contradicted that.**

````diff
@@ -327 +467 @@
-| fails a check, is in a set with a row that fails, or a batch assertion fails | `unverified`, with the evidence of R2 and a new revision; the difference is listed. `approval_valid` is `false` where a changed hold, trade recognition or gate result is what failed (R5) |
+| fails a check, is in a set with a row that fails, or a batch assertion fails | `unverified`, with the evidence of R2 and a new revision; the difference is listed. `approval_valid` is `false` where this run finds a changed hold, trade recognition or gate result, whatever else failed (R5, RA6a) |
````

**Criterion 5.**

````diff
@@ -344 +484 @@
-| its removal is verified | `pending`, as a successful undo: `applied_entry` cleared, claim released, new revision, evidence dropped |
+| its removal is verified | `pending`, as a successful undo: `applied_entry` and `applied_hash` cleared, claim released, new revision, evidence dropped |
````

**Iteration 3 (a row booked twice): the user's confirmation is part of what verifies a removal, as in 0005 §10.4, and the rows of the table exclude each other.**

````diff
@@ -346,9 +486,20 @@
-| an edited copy cannot be ruled out, and the user does not confirm the removal | keeps its pre-undo status and claim, and is listed |
-| an S1 trade create whose dependency check of [0005 §18.1][s181], repeated on the current ledger, the user does not confirm | keeps its pre-undo status and claim |
-
-A removal is **verified** where the proposal ID is not in the ledger and the
-entry's text was not put back, neither as Autobook wrote it (`rendered_hash`)
-nor as the undo removed it (`removed_hash`). The two texts differ where the user
-had edited the entry before the undo, also where an earlier `resolve` had
-validated that edit. Put back without its `autobook-id`, either text is still
-the row's entry, and the user is not asked.
+| its entry is not present, an edited copy cannot be ruled out, and the user does not confirm the removal | keeps its pre-undo status and claim, and is listed |
+| an S1 trade create whose entry is not present, and whose dependency check of [0005 §18.1][s181], repeated on the current ledger, the user does not confirm | keeps its pre-undo status and claim, and is listed |
+
+A removal is **verified** only where all of this holds:
+
+- the proposal ID is not in the ledger;
+- the entry's text was not put back, neither as Autobook wrote it
+  (`rendered_hash`) nor as the undo removed it (`removed_hash`);
+- the user confirmed **every** question that this run asks about the row: the
+  one about an edited copy, and that of the S1 dependency check. 0005 has this
+  in its definition: "where an edited copy cannot be ruled out, the user
+  confirms" ([§10.4][s104]). Where nothing is asked about the row, the first two
+  are enough (RS31).
+
+So a row whose question is declined is not verified: it keeps its claim, and no
+matched row follows because of it (RS47).
+
+The two texts differ where the user had edited the entry before the undo, also
+where an earlier `resolve` had validated that edit. Put back without its
+`autobook-id`, either text is still the row's entry, and the user is not asked.
````

**Criteria 5 and 7: the two matched-row rules, and 'the split rule comes first'.**

````diff
@@ -380,11 +531,30 @@
-with its claim released and a new revision, whenever the operation is
-committed. A `rejected` row is not touched.
-
-A result that would split a commit set **within the batch**, one row to
-`pending` and another left `unverified`, "leaves the operation uncommitted, with
-its journal intact" ([0005 §10.4][s104]): no staging change, exit 4, and the
-rows are named. The user removes the entry that is still there, or puts the
-others back, and runs `resolve` again. A row of another batch is no part of the
-operation and splits nothing (R4, item 4). Otherwise one transaction records the
-rows, the pre-images and `committed_ts`; then the journal is removed and its
-directory `fsync`ed. Exit 0.
+with `applied_entry` and `applied_hash` cleared, its claim released and a new
+revision, by two rules. A `rejected` row is not touched.
+
+- **Only behind a verified removal.** It returns only where the removal of at
+  least one created row of the operation is verified, and otherwise keeps its
+  pre-undo status and claim. So v1 reads "whenever the created part of the undo
+  is accepted" ([0005 §10.4][s104]): an undo that removed nothing has no
+  accepted part (RS30). An undo without a created row to remove has no journal
+  (R1), so `resolve` never meets one.
+- **Not over an edited or a lost entry.** An `unverified` match whose entry was
+  edited or lost stays as it is, `unverified` with its `matched_entry`, claim,
+  evidence and revision, and is listed. Its entry is neither edited nor lost
+  where at least one entry of the ledger has the identity that its claim names,
+  and every one that has it has the fingerprint `hash`; such a match follows
+  like any other. The hold of one that stays goes on: "The hold follows the
+  write or the matched entry" ([0005 §8.2][s82]). The user ends it with a later
+  `resolve` or `--reject`. Until then it still blocks an undo of the batch that
+  created its entry (exit 4, [0005 §10.5][s105], *A dependent match blocks
+  undo*).
+
+**The split rule comes first.** A result that would split a commit set **within
+the batch**, one row to `pending` and another left `unverified`, a match that
+stays included, "leaves the operation uncommitted, with its journal intact"
+([0005 §10.4][s104]): no staging change, exit 4, and the rows are named. The
+user removes the entry that is still there, puts the others back, or puts the
+entry of the match back as it was, and runs `resolve` again. R4, item 4, has an
+undo return "the rows of its own batch"; this rule and the two above say when. A
+row of another batch is no part of the operation and splits nothing (R4, item
+4). Otherwise one transaction records the rows, the pre-images and
+`committed_ts`; then the journal is removed and its directory `fsync`ed. Exit 0.
````

**Iteration 3: a replaced file is exit 4 as well.**

````diff
@@ -425 +595 @@
-| 4 | the writer lock is held; a journal is unreadable or in the way (the table above); the ledger cannot be loaded as step 1 requires, or a file changed during the run (*The last comparison*); an `fsync` fails (*Durable first*); there is a question and no terminal; an undo result would split a commit set; the user declines the confirmation of R8.4 | no staging change; an uncommitted journal stays |
+| 4 | the writer lock is held; a journal is unreadable or in the way (the table above); the ledger cannot be loaded as step 1 requires, or a file changed or was replaced during the run (*The last comparison*); an `fsync` fails (*Durable first*); there is a question and no terminal; an undo result would split a commit set; the user declines the confirmation of R8.4 | no staging change; an uncommitted journal stays |
````

### Requirements to tests

**#321 had rewritten these rows for its own tests (JT3, JT6a, JT9 to JT11, RA6, RA7). Its rows are kept, and each '#322 adds' phrase is filled with the draft's IDs.**

````diff
@@ -5,2 +5,2 @@
-| R1 | which operations have a journal: JT8. The fields: JT1, JT2, JT5. The reference to the approved set: JT4. The order: JT3, JT6, JT7, DT1 to DT4, DT8. Recording a pre-image: T06a, T08-rec, KP6 |
-| R2 | EV1, EV2. The rendered fingerprint: RT6, RT7, RS23 |
+| R1 | which operations have a journal: JT8. Its mode: JT1, and under its scratch name JT3. The fields: JT1, JT2, JT5. The reference to the approved set: JT4. The order: JT3, JT6, JT6a, JT7. What was swapped out, its metadata included, and a checked exchange back: JT7, JT10, JT11. No commit before the operation's own checks: JT9; the exception of `resolve`: EV1. The order of the calls: DT1 to DT4, DT9. Every record durable before the journal is removed, that of a `rejected` file included: DT8. Recording a pre-image: T06a, T08-rec, KP6 |
+| R2 | EV1, EV2. An approval that is invalid at once: RA6, RA6a. The rendered fingerprint: RT6, RT7; in an undo: RS23 |
````

**#321 rewrote these rows for its own tests; its rows are kept and filled with the draft's IDs and the new tests. Iteration 3: the new tests.**

````diff
@@ -8,5 +8,5 @@
-| R4 | a hold in one direction: CS1, CS2. An edited or lost entry: CS3, CS4. Different batches: CS5, CS7, CS8, CS10, and an undo of one RS37. A chain: CS6. Holds before exclusions: CS9. An `x`: CS11 |
-| R5 | RA1, RA3, RA4, RA5. An invalidated approval: RA2, RS19 to RS21 |
-| R6 | an edited entry: FP1. Not locatable: FP2, FP3. Locatable again: FP4. Never in the kept file: FP5a, FP5b. What rules an entry out: FP6a, FP6b. A counterpart: FP7 |
-| R7 | before the table: BT1 to BT10. Each row and branch: T00 to T24, which name them. The order: DT2 to DT4 |
-| R8 | the state of the journal: BT8, KP2b to KP2d, RS10. R8.1: RS1 to RS4, RS11 to RS14, RS20, RS21, RS24, RS25, RS32 to RS34, RS36, RS38. R8.2: RS5, RS6, RS16 to RS18, RS22, RS23, RS27 to RS31, RS37. R8.3: RS7, RS15, RS19, RS33. R8.4: RS8, RS15. `--dry-run`: RS9, KP2d. Questions and shown text: RS26a, RS26b, RS35. Crash points: KP1 to KP6. The order: DT5 to DT7 |
+| R4 | a hold in one direction: CS1, CS2; from another batch: CS14. An edited or lost entry: CS3, CS4; edited twice: CS12. Different batches: CS5, CS7, CS8, CS10, and an undo of one: RS37. A chain: CS6. Holds before exclusions: CS9. An `x`, through `decide` and through `apply --from`: CS11, CS13; where review-file G1 had an exit 5: CS2 (one direction), CS15 (an edited or lost entry), CS13 (different batches) |
+| R5 | RA1, RA3, RA4, RA5. An account that a reapproval adds: RA7, RA7a. An invalidated approval: RA2; by the first `resolve`: RA6, RA6a; by a correction hold, a changed trade recognition and a changed gate result that the new review shows: RS19 to RS21 |
+| R6 | an edited entry: FP1, FP12. Not locatable: FP2, FP3 (both pending), FP11. A copy that alone keeps the identity: FP8. A lost entry changed in its amount: FP2 (pending); in its account: FP9; into a transfer that neither row shows: FP10, FP10a. Locatable again: FP4; with the ID alone put back: FP12. Never in the kept file: FP5a, FP5b. What rules an entry out: FP6a, FP6b; the file rule for a create only: FP11; ownership, not by an ID on two entries: FP9a. A counterpart: FP7; in an account a reapproval added: RA7, RA7a. A created row's own entry: OE1 to OE7, of which OE4 until W23 is widened. The rule each command follows: FP11, FP13, CS13; recovery, until W23 is widened: T12a-wide |
+| R7 | before the table: BT1 to BT10. M00: T00. M01 to M04: T01 to T04. M05 and M06, a and b: T05a, T05b, T06a, T06a-undo, T06b. M07 and M08: T07, T08, T08-link, T08-rec. M09 to M11: T09 to T11. M12a: the tests T12a-*; M12b: T12b-*; M12c to M12g: T12c to T12g; M12h and M12i: T12h-*, T12i-*, T14i, T16i; M12j: T12j. M13 to M16: T13, T14a to T14c, T15, T16a to T16d. M17 to M24: T17 to T24. Kill points: K1: T01; K2: T05a; K3: T06a; K4: T12a-apply; K5: T00; K6a and K6b: T06a. An `apply` and an `undo` in M12: T12a-apply and T12a-undo, T12b-apply and T12b-undo, T12c to T12i. What a commit records: T12a-left, T12a-asserted, T12a-deferred, T12a-undo. Matched rows of an undo: T12a-kept, T12a-match, T12j. The file that M12h writes: T12h-b, T12h-d, T14c, T16c, RS44. What recovery prints: every test of the table with exit 4 or 6, of which T12b-balance, T12b-error and T12b-failed have no row and no file to name; T12a-match, T12b-text. The order: DT2 to DT4 |
+| R8 | the state of the journal: BT8, KP2b to KP2d, RS10. R8.1: RS1 to RS4, RS11 to RS14, RS20, RS21, RS24, RS25, RS32 to RS34, RS36, RS38, RS43, RS44. R8.2: RS5, RS6, RS16 to RS18, RS22, RS23, RS27 to RS31, RS37, RS39, RS41 to RS43, RS46, RS47. R8.3: RS7, RS13, RS15, RS19, RS33. R8.4: RS8, RS15. `--dry-run`: RS9, RS40, RS43, RS46, KP2d. Versions named: RS24, RS39, RS40, RS43, RS44, RS46. Durable first: DT5 to DT7c. The last comparison: RS14, RS15; the same bytes again: RS45. Questions and shown text: RS26a, RS26b, RS35. Nothing personal on standard error: every test of `resolve`, of which RS26a, RS42 and RS48 have the text to find. Crash points: KP1 to KP6 |
````

### Tests of R7 and R8

**#321 renamed R1's steps to items.**

````diff
@@ -11,2 +11,2 @@
-| BT4 | killed in step 1 of R1's order: only `.journal-tmp-<ULID>` is there | `applied` | two entries appended; the scratch journal removed | 0 |
-| BT5 | killed in step 3: `scratch_path` holds half the content | `applied` | two entries appended; the scratch file removed | 0 |
+| BT4 | killed in item 1 of R1's order: only `.journal-tmp-<ULID>` is there | `applied` | two entries appended; the scratch journal removed | 0 |
+| BT5 | killed in item 3: `scratch_path` holds half the content | `applied` | two entries appended; the scratch file removed | 0 |
````

**Carry-forward (T5): an exit 4 test must not pass on any refusal. Iteration 3: M12b too.**

````diff
@@ -22,0 +23,7 @@
+
+A test below with exit 4 also requires that the journal is kept, byte for byte,
+and that the message names what R7 asks for (*What recovery prints*): what the
+run found at each of the two paths, and the branch's reason. So a run that
+refuses for another reason does not pass it. A test of M12b requires in the same
+way that the message names the check that failed and what R7 says of it; the
+table gives it where there is no row and no file to name.
````

**Criterion 6 (T09, T11). Carry-forward (T5): the journal kept, the missing path named.**

````diff
@@ -40 +47,3 @@
-| T10 | M10 | J | K4, delete the pre-image | unchanged | unchanged | 4 |
+| T09 | M09 | J | K2, copy the pre-image over the owned file, in place, then delete the pre-image | unchanged | unchanged; the journal, *written*, kept. The message names `preimage_path` as missing, as in T10 | 4 |
+| T10 | M10 | J | K4, delete the pre-image | unchanged | unchanged, the journal kept. The message names `preimage_path` as missing | 4 |
+| T11 | M11 | J | K2, copy the pre-image over the owned file, in place, then write the previous content over the pre-image | rows `applied`, `committed_ts` set, pre-image `before` | unchanged | 0 |
````

**Criterion 5.**

````diff
@@ -42 +51 @@
-| T12a-undo | M12a | U | K4 | rows `pending`, new revisions, `m1`'s claim released | unchanged | 1 |
+| T12a-undo | M12a | U | K4 | rows `pending`, `applied_entry` and `applied_hash` `null`, new revisions, `m1`'s claim released | unchanged | 1 |
````

**Criterion 4.**

````diff
@@ -44 +53 @@
-| T12a-left | M12a | L | K4 | `c1`, `c2`, `m1` `applied`; `q1` `pending`, its reason recorded, no approval, a new revision; `e1` `pending`, `applied_entry` cleared, its claim released, a new revision; `g1` unchanged | unchanged. The run then refuses F itself: `q1` and `e1` have new revisions | 3 |
+| T12a-left | M12a | L, with two more rows in F, both matches to hand-written entries of `hand.bean`: `k1`, a `chosen` match of −70.00 to K, and `h1`, a `search` match of −80.00 to N. Before the run that is killed, the user copies K verbatim and changes N's narration. So `k1` is `queued` with `the entry has an identical copy` and `h1` is `match_changed` | K4 | `c1`, `c2`, `m1` `applied`; `q1` `pending`, its reason recorded, no approval, a new revision; `e1` `pending`, `applied_entry` cleared, its claim released, a new revision; `g1` unchanged; `k1` still `approved`, with its match, claim, approval, disposition and revision; `h1` `pending`, no approval, `matched_entry` and `match_source` cleared, its claim released, a new revision | unchanged. The run then refuses F itself: `q1`, `e1` and `h1` have new revisions | 3 |
````

**Criteria 7 and 8 (T12a-match), privacy. T12a-wide is the recovery test that #321's R6 row leaves to #322.**

````diff
@@ -49,0 +59,2 @@
+| T12a-match | M12a | V; change H's narration, so that `m1`'s entry is lost; then `undo B`, confirmed. `m1`'s synthetic narration and H's new one are `Praxis Dr. Muster`, ESC, `[2J`, U+202E | K4, then `apply --from F` | `c1`, `c2` `pending`, `applied_entry` and `applied_hash` `null`, new revisions; `m1` `unverified` with its `matched_entry`, claim, evidence and revision, listed; `committed_ts` set. The output names `m1` by its proposal ID and says that its entry was edited or lost. Neither stream holds a narration, an account, an amount, an ESC or a U+202E | unchanged. The run then refuses F | 3 |
+| T12a-wide, **until W23 is widened** (then `apply` queues `d1`, the journal holds it in `left_out`, and T12a-left covers such a row) | M12a | J's ledger and batch B, and batch B2 with `d1` and `d2`, as in FP11. B is made `unverified` as in V; B2 is then approved in review file F2; then H's narration is changed, so that `m1`'s entry is lost | K4 of `apply --from F2`; then the same command again | `d1` and `d2` `applied`: recovery follows W23, as `apply` did, although R6 would hold `d1` | unchanged | 0 |
````

**Criterion 9 (T12c to T12i for U too), 7 (T12j), 6 (T13). Carry-forward: T12b-text; the file of M12h; T12j with an H that carries an `autobook-id`; T13 compares inodes. Iteration 3: the message of T12b-balance, T12b-error and T12b-failed; the other T12b tests take only rows, claims and pre-image from T12b-balance.**

````diff
@@ -52,16 +63,19 @@
-| T12b-balance | M12b | J; and U | K4, plugin-edit: it adds a balanced entry between two accounts that no row touches | J: rows `approved`; U: rows `applied`; claims kept, pre-image `rejected` | the previous content; every other file unchanged | 6 |
-| T12b-error | M12b | J; and U | K4, plugin-edit: it reports an error and changes no entry | as T12b-balance | as T12b-balance | 6 |
-| T12b-read | M12b | J; and U | K4, plugin-edit, one that changes no balance: for J it dates `c1`'s entry a day earlier (W54); for U it adds an entry with `c1`'s `autobook-id`, whose two postings to one account cancel out | as T12b-balance | as T12b-balance | 6 |
-| T12b-file | M12b | J; and U | K4, in turn: a save into `hand.bean`; a new empty file in `accounts/`; that save made while the checks run (W76) | as T12b-balance | the previous content; the user's file as the user left it | 6 |
-| T12b-kept | M12b | P; and P applied, then `undo B`, confirmed | K4, a save into A's pre-image; and, instead, A's pre-image deleted | as T12b-balance; A's pre-image keeps its record | the previous content; A's pre-image as the user left it | 6 |
-| T12b-own | M12b | J; and U | K4; a save into the file at `preimage_path`, after recovery has read it and before its last check of the pre-images (W75) | as T12b-balance | that save at the owned path; every other file unchanged | 6 |
-| T12b-failed | M12b | C | after `propose` the user books 1.00 on Checking in `hand.bean`, dated a month before the statement's first day; then `apply`, K4 | rows `approved`; the statement's assertion columns unchanged; pre-image `rejected` | the previous content; `hand.bean` unchanged (W72) | 6 |
-| T12c | M12c | J | K4, meta-edit the owned file | unchanged | unchanged | 4 |
-| T12d | M12d | J | K4, meta-edit the pre-image | unchanged | the previous content at the owned path | 4 |
-| T12e | M12e | J | K4, meta-edit both | unchanged | unchanged | 4 |
-| T12f | M12f | J | K4; while the checks run, a save into the owned file; and, instead, meta-edit it | unchanged | the save, or the new metadata, stays | 4 |
-| T12g | M12g | J | K4, a load error in `hand.bean`; before the restore, a save into the owned file; and, instead, meta-edit it | unchanged | as T12f | 4 |
-| T12h-b | M12h, from M12b | J | K4, a load error in `hand.bean`; between the last look at both paths and the exchange back, a save into the owned file; and, instead, another regular file put in the place of the pre-image | unchanged, the pre-image not recorded, the journal kept | both files where the exchange left them. The first: the previous content at the owned path, the save in the file at `preimage_path`. The second: that other file at the owned path, the new content at `preimage_path` | 4 |
-| T12h-d | M12h, from M12d | J | K4, meta-edit the pre-image; the same two edits at the same point | as T12h-b | as T12h-b | 4 |
-| T12i-b | M12i, from M12b | J | K4, a load error in `hand.bean`; path-edit between the checks and the restore | unchanged, the journal kept | nothing exchanged: both paths, and the files behind a link, as path-edit left them | 4 |
-| T12i-d | M12i, from M12d | J | K4, meta-edit the pre-image; path-edit between that check and the exchange back | as T12i-b | as T12i-b | 4 |
+| T12b-balance | M12b | J; and U | K4, plugin-edit: it adds a balanced entry between two accounts that no row touches | J: rows `approved`; U: rows `applied`; claims kept, pre-image `rejected`. The message names the check of the balances, says that two balances failed it, that their accounts are not shown and that no ledger file changed but by the operation, and neither stream holds an account or an amount | the previous content; every other file unchanged | 6 |
+| T12b-error | M12b | J; and U | K4, plugin-edit: it reports an error that has no file and no line, and changes no entry | as T12b-balance for the rows, the claims and the pre-image. The message names the check of the load errors, says that one new error has neither file nor line, that `bean-check` shows its text and that no ledger file changed but by the operation, and neither stream holds the text of the error | as T12b-balance | 6 |
+| T12b-read | M12b | J; and U | K4, plugin-edit, one that changes no balance: for J it dates `c1`'s entry a day earlier (W54); for U it adds an entry with `c1`'s `autobook-id`, whose two postings to one account cancel out | rows, claims and pre-image as T12b-balance | as T12b-balance | 6 |
+| T12b-file | M12b | J; and U | K4, in turn: a save into `hand.bean`; a new empty file in `accounts/`; that save made while the checks run (W76) | rows, claims and pre-image as T12b-balance | the previous content; the user's file as the user left it | 6 |
+| T12b-kept | M12b | P; and P applied, then `undo B`, confirmed | K4, a save into A's pre-image; and, instead, A's pre-image deleted | rows, claims and pre-image as T12b-balance; A's pre-image keeps its record | the previous content; A's pre-image as the user left it | 6 |
+| T12b-own | M12b | J; and U | K4; a save into the file at `preimage_path`, after recovery has read it and before its last check of the pre-images (W75) | rows, claims and pre-image as T12b-balance | that save at the owned path; every other file unchanged | 6 |
+| T12b-failed | M12b | C | after `propose` the user books 1.00 on Checking in `hand.bean`, dated a month before the statement's first day; then `apply`, K4 | rows `approved`; the statement's assertion columns unchanged; pre-image `rejected`. The message names the check of the closing balance (W72) and says that one balance failed it, without its account or an amount | the previous content; `hand.bean` unchanged (W72) | 6 |
+| T12b-text | M12b | J; and U | K4; in turn: an entry with the narration `Praxis Dr. Muster` that does not balance is added to `hand.bean`; a new empty file is put into `accounts/`, whose name is `x`, ESC, `[2J`, U+202E, `.bean` | rows, claims and pre-image as T12b-balance. The first names `hand.bean`, with the line where it reports the load error, and neither stream holds the narration, an account or an amount, nor the text of the load error. The second names the new file, with ESC and U+202E shown as escapes, and neither stream holds one of the two characters | the previous content; the user's file as the user left it | 6 |
+| T12c | M12c | J; and U | K4, meta-edit the owned file | unchanged | unchanged | 4 |
+| T12d | M12d | J; and U | K4, meta-edit the pre-image | unchanged | the previous content at the owned path | 4 |
+| T12e | M12e | J; and U | K4, meta-edit both | unchanged | unchanged | 4 |
+| T12f | M12f | J; and U | K4; while the checks run, a save into the owned file; and, instead, meta-edit it | unchanged | the save, or the new metadata, stays | 4 |
+| T12g | M12g | J; and U | K4, a load error in `hand.bean`; before the restore, a save into the owned file; and, instead, meta-edit it | unchanged | as T12f | 4 |
+| T12h-b | M12h, from M12b | J; and U | K4, a load error in `hand.bean`; between the last look at both paths and the exchange back, a save into the owned file; and, instead, another regular file put in the place of the pre-image | unchanged, the pre-image not recorded, the journal kept | both files where the exchange left them. The first: the previous content at the owned path, the save in the file at `preimage_path`. No further file is written. The second, whose file has a content of its own: that file at the owned path, the new content at `preimage_path`, and the previous content in a new file beside the journal, of mode `0600`. The message names every file there is | 4 |
+| T12h-d | M12h, from M12d | J; and U | K4, meta-edit the pre-image; the same two edits at the same point | as T12h-b | as T12h-b | 4 |
+| T12i-b | M12i, from M12b | J; and U | K4, a load error in `hand.bean`; path-edit between the checks and the restore | unchanged, the journal kept | nothing exchanged: both paths, and the files behind a link, as path-edit left them | 4 |
+| T12i-d | M12i, from M12d | J; and U | K4, meta-edit the pre-image; path-edit between that check and the exchange back | as T12i-b | as T12i-b | 4 |
+| T12j | M12j | V with CS1's `c3`, and, as in RA1, with `m1` a `chosen` match and H carrying an `autobook-id`, one that no staged line has; change H's narration, the ID left on; then `undo B`, confirmed. So `m1` holds `c3`: H is in `c3`'s search. And `c3`, whose entry the undo removed, holds `m1`: H is in a changed file, so it is a possible entry of `c3`, and by its ID it is still `m1`'s match | K4, then `apply --from F` | unchanged, the journal kept; `m1` and `c3` named | unchanged | 4 |
+| T13 | M13 | J | K2, copy the pre-image over the owned file, in place | unchanged | exchanged back. Both files have the same bytes, so the test compares their inodes: the two have changed places. The journal, *written*, kept | 4 |
````

**Carry-forward (T5): identical bytes, so inodes are compared.**

````diff
@@ -69 +83 @@
-| T14a | M14a | J | K4, copy the owned file over the pre-image | unchanged | exchanged back, same content | 4 |
+| T14a | M14a | J | K4, copy the owned file over the pre-image, in place | unchanged | exchanged back: as in T13, the inodes have changed places. The journal kept | 4 |
````

**Criterion 6 (T15). Carry-forward (M12h): T14c.**

````diff
@@ -71 +85,2 @@
-| T14c | M14c | J | as T14a; a save into the owned file between the check and the exchange back | unchanged, the journal kept | the copy at the owned path, the save in the file at `preimage_path` | 4 |
+| T14c | M14c | J | as T14a; a save into the owned file between the check and the exchange back | unchanged, the journal kept | the copy at the owned path, the save in the file at `preimage_path`, the previous content in a new file beside the journal; all three named | 4 |
+| T15 | M15 | J | K2, copy the pre-image over the owned file, in place, then a save into the pre-image | unchanged | the saved version at the owned path | 4 |
````

**Carry-forward (M12h): T16c.**

````diff
@@ -74 +89 @@
-| T16c | M16c | J | as T16a; a save into the owned file between the check and the exchange back | unchanged, the journal kept | the first save at the owned path, the second in the file at `preimage_path` | 4 |
+| T16c | M16c | J | as T16a; a save into the owned file between the check and the exchange back | unchanged, the journal kept | the first save at the owned path, the second in the file at `preimage_path`, the previous content in a new file beside the journal; all three named | 4 |
````

**Criterion 6: the 'no test' sentence goes.**

````diff
@@ -85,2 +99,0 @@
-M09, M11, M13 and M15 cannot occur through Autobook and have no test.
-
````

**#321 renamed steps to items (DT1). DT2 gains JT7: #321's R1 row asks for a record of a rejected file to be durable before the journal goes.**

````diff
@@ -94,2 +107,2 @@
-| DT1 | a live `apply` of J; a live `undo` as in U | R1's steps 1 to 7, each `fsync` before the next call that depends on it; the commit; ends. The journal is written twice, `written` and `published`, and not again, and each of its files is created with mode `0600` |
-| DT2 | T12b-apply; and a live `apply` of J that a check of step 7 fails | the exchange back; the `fsync` of the owned file's directory; the record of the pre-image; ends |
+| DT1 | a live `apply` of J; a live `undo` as in U | R1's items 1 to 7, each `fsync` before the next call that depends on it; the commit; ends. The journal is written twice, `written` and `published`, and not again, and each of its files is created with mode `0600` |
+| DT2 | T12b-apply; a live `apply` of J that a check of step 7 fails; and JT7 | the exchange back; the `fsync` of the owned file's directory; the record of the pre-image; ends |
````

**Criterion 2 (DT5, DT6, DT7a). Carry-forward: DT4 with T13, DT7 with the version's `fsync`, DT7b. DT8 and DT9: #321's R1 asks that the record of a `rejected` file be durable. Iteration 3: DT7c.**

````diff
@@ -97,5 +110,9 @@
-| DT4 | T12d, T14a, T16a | the exchange back; the `fsync` of the owned file's directory; the journal is not removed |
-| DT5 | RS1, RS5 and RS7 | the `fsync` of the owned file; that of its directory; the last comparison; the commit; for RS1 and RS5, ends |
-| DT6 | RS1 and RS5, with the `fsync` of the owned file made to fail; and, instead, that of its directory | no commit: staging unchanged, the journal kept, exit 4 |
-| DT7 | RS24 | the new file's `fsync`; its rename; the `fsync` of the state directory; the commit |
-| DT8 | the connection to staging that commits | a returned commit survives a power loss: SQLite has `synchronous` `EXTRA`, or `FULL` with a write-ahead log; PostgreSQL has `synchronous_commit` not `off` |
+| DT4 | T12d, T13, T14a, T16a | the exchange back; the `fsync` of the owned file's directory; the journal is not removed |
+| DT5 | RS1, RS5, RS7 and RS8 | the `fsync` of every ledger file the run loaded; those of their directories and of the directories above; for RS1 and RS5, that of the file at `preimage_path` before that of its directory; the last comparison; the commit; for RS1 and RS5, ends |
+| DT6 | RS1 and RS5, with the `fsync` of the owned file made to fail; and, instead, that of its directory; the first variant of RS13, with that of `hand.bean`; DT7b's run, with that of `hand/`; and RS24, with that of the file at `preimage_path` | no commit: staging unchanged, exit 4; a journal, where there is one, kept |
+| DT7 | RS24 | the new file's `fsync`; its rename; the `fsync` of the state directory; the commit. And the `fsync` of the file at `preimage_path`, which holds a save; that of its directory; the last comparison; the commit |
+| DT7a | the first variant of RS13, where the user deleted the duplicate in `hand.bean` | the `fsync` of `hand.bean`, among those of every ledger file; that of its directory; the last comparison; the commit |
+| DT7b | J, K4; the user moves H, unchanged, into the new file `hand/2026/moved.bean`, where `hand/` and `hand/2026/` are both new, and includes it by that path in the main file; `resolve B --keep-current` (all three `applied`) | the `fsync` of `moved.bean`; those of `hand/2026/`, of `hand/` and of the main file's directory; the last comparison; the commit; ends |
+| DT7c | the second runs of RS45 | the `fsync` of what is there by then: of the new owned file, by its inode, of `hand.bean`, of the new `hand/` and of the new file at `preimage_path`; those of their directories; the last comparison; the commit |
+| DT8 | the connection to staging, on which a record is made before a journal is removed: a commit, or the record of a `rejected` file alone | what it returns from survives a power loss: SQLite has `synchronous` `EXTRA`, or `FULL` with a write-ahead log; PostgreSQL has `synchronous_commit` not `off` |
+| DT9 | the first variant of JT6 | the record of the pre-image as `rejected`; ends |
````

**Iteration 3 (privacy): every test of `resolve` reads standard error apart.**

````diff
@@ -103,0 +121,5 @@
+
+Every test below also requires that **standard error** holds no payee,
+narration, memo, account or amount of the ledger, the journal or a statement,
+and no text of a load error (R8, *Text that is shown*). So the two output
+streams are read apart.
````

**Carry-forward: the variant of the last comparison for a version.**

````diff
@@ -120 +142 @@
-| RS14 | something changes during the run | J; and P | K4, a save. After `resolve` has checked its rows and before it commits, in turn: delete `c1`'s entry; put a new empty file into `accounts/`; and, on P, a save into A's pre-image. Then run it again | `resolve B --keep-current` | unchanged, the journal intact, each time. The second run, in turn: `c1` `unverified`, `c2`, `m1` `applied`; all `applied`; all `unverified` | the user's change stays | 4, then 0 |
+| RS14 | something changes during the run | J; and P | K4, a save. After `resolve` has checked its rows and before it commits, in turn: delete `c1`'s entry; put a new empty file into `accounts/`; and, on P, a save into A's pre-image; and, on J, a save into the file at `preimage_path`. Then run it again | `resolve B --keep-current` | unchanged, the journal intact, each time. The second run, in turn: `c1` `unverified`, `c2`, `m1` `applied`; all `applied`; all `unverified`; all `applied` | the user's change stays | 4, then 0 |
````

**Criterion 3. The save appends its line, so that 'holds none' can be shown.**

````diff
@@ -130 +152 @@
-| RS24 | both paths saved | J | K4, a save into the owned file and another into the pre-image (M24) | `resolve B --keep-current` | rows `applied`; two `conflict` records: `preimage_path` and a new file | the owned file unchanged; the save at `preimage_path` byte-identical; the new file, beside the journal, holds the previous content. The same where the first name drawn for it is taken there: that file is unchanged too | 0 |
+| RS24 | both paths saved | J | K4, a save that appends its line to the owned file, and another into the pre-image (M24) | `resolve B --keep-current` | rows `applied`; two `conflict` records: `preimage_path` and a new file. The output names both with their paths: `preimage_path` as holding a save that the ledger does not contain, the new file as holding none, since the owned file begins with it | the owned file unchanged; the save at `preimage_path` byte-identical; the new file, beside the journal, holds the previous content. The same where the first name drawn for it is taken there: that file is unchanged too | 0 |
````

**Iteration 3 (privacy): RS26a looks at standard error too.**

````diff
@@ -132 +154 @@
-| RS26a | control characters | RS17, `c1`'s synthetic narration being `SHOP`, ESC, `[2J`, ESC, `[H`, U+202E, `no entry found`; and, instead, V with the same narration | RS17: as there. V: change both amounts of `c1`'s entry to 11.00 | RS17: as there. V: in turn `resolve B --keep-current --dry-run`, `resolve B --keep-current`, and `resolve --reject` of `c1`, confirmed | RS17: as there. V: `c1` stays `unverified`, then `rejected` | unchanged. The output holds no character of the five categories but Autobook's own line breaks; ESC and U+202E appear as escapes | 0 |
+| RS26a | control characters | RS17, `c1`'s synthetic narration being `SHOP`, ESC, `[2J`, ESC, `[H`, U+202E, `no entry found`; and, instead, V with the same narration | RS17: as there. V: change both amounts of `c1`'s entry to 11.00 | RS17: as there. V: in turn `resolve B --keep-current --dry-run`, `resolve B --keep-current`, and `resolve --reject` of `c1`, confirmed | RS17: as there. V: `c1` stays `unverified`, then `rejected` | unchanged. The output holds no character of the five categories but Autobook's own line breaks; ESC and U+202E appear as escapes. Standard error holds none of the narration, not even escaped | 0 |
````

**Criterion 7: RS30.**

````diff
@@ -137 +159 @@
-| RS30 | undo, never exchanged | U | K3, a save into the file at `preimage_path` | `resolve B --keep-current` | `c1`, `c2` `applied` with their claims, listed as still present and not asked about; `m1` `pending`, its claim released (*Open questions*, 10) | unchanged | 0 |
+| RS30 | undo, never exchanged | U | K3, a save into the file at `preimage_path` | `resolve B --keep-current` | `c1`, `c2` `applied` with their claims, listed as still present and not asked about; `m1` stays `applied` with its claim, since no removal is verified (*Open questions*, 10) | unchanged | 0 |
````

**#321's rename (RS38). Criteria 3 (RS39, RS40), 7 (RS41, RS42). Carry-forward: RS43, RS44. Iteration 3: RS45 to RS48, and RS42 on standard error.**

````diff
@@ -145 +167,11 @@
-| RS38 | a leftover of step 3 | J | killed in step 3 of R1's order, half the new content at `scratch_path`; a save into the owned file (M17) | `resolve B --keep-current` | `c1`, `c2` `unverified`, not found; `m1` `applied`; one `conflict` record, of a new file beside the journal with the previous content | the owned file unchanged; `scratch_path` is gone | 0 |
+| RS38 | a leftover of item 3 | J | killed in item 3 of R1's order, half the new content at `scratch_path`; a save into the owned file (M17) | `resolve B --keep-current` | `c1`, `c2` `unverified`, not found; `m1` `applied`; one `conflict` record, of a new file beside the journal with the previous content | the owned file unchanged; `scratch_path` is gone | 0 |
+| RS39 | undo, the versions | U | K4, a save into the file at `preimage_path` | `resolve B --keep-current` | `c1`, `c2`, `m1` `pending`; `preimage_path` and a new file recorded `conflict`; the pre-image of the apply keeps `before`. The output names all three with their paths: `preimage_path` as holding a save that the ledger does not contain, the other two as holding none | unchanged | 0 |
+| RS40 | `--dry-run`, the versions | J | K4, a save into the file at `preimage_path` | `resolve B --keep-current --dry-run` | unchanged, the journal intact, no new file. The output names `preimage_path` as holding a save that the ledger does not contain, and the file it would write into the state directory as holding none | unchanged | 0 |
+| RS41 | undo, an edited match alone in its set | V; change H's narration; then `undo B`, confirmed | K4 | `resolve B --keep-current`; and then `resolve --reject` of `m1`, confirmed | first `c1`, `c2` `pending`; `m1` `unverified` with its `matched_entry`, claim, evidence and revision, listed; committed. Then `m1` `rejected` | unchanged | 0 |
+| RS42 | undo, an edited match in one set with a created row | as T12j | K4; after the first run, H's narration is put back | `resolve B --keep-current`, every question confirmed, twice | first unchanged, the journal intact, `m1` and `c3` named by their proposal IDs, on standard error without H's narration, an account or an amount; then `c1`, `c2`, `c3`, `m1` `pending` | unchanged | 4, then 0 |
+| RS43 | an older copy over the owned file | in turn: J at K4; U at K4; J at K3. In each, before B was applied, a program read the owned file, and the user then added to its end a balanced entry E, between two accounts that no row touches | the program writes its older copy, without E, over the owned file, in place | `resolve B --keep-current --dry-run`; then the same without `--dry-run`, every question confirmed | first unchanged. Then J: `c1`, `c2` `unverified`, not found, `m1` `applied`; U: `c1`, `c2` and `m1` `pending`. In both runs the output says that the ledger may lack a part of the previous content, of the new content at `preimage_path` (K3), and of the pre-image of the apply (U), and names each as what it is. It says of no version with E that it holds none | unchanged, without E | 0 |
+| RS44 | after a failed exchange back | J | as T14c, its run ended | `resolve B --keep-current` | rows `applied`; two `conflict` records: `preimage_path`, named as holding a save that the ledger does not contain, and the file that recovery wrote beside the journal, named as holding none | unchanged; no second file with the previous content | 0 |
+| RS45 | the same bytes again | J; DT7b's ledger; and V | for J, K4 and a save. After the `fsync`s of `resolve` and before its last comparison, in turn: a new file with the same bytes and the same metadata is renamed over the owned file; the same bytes are written into `hand.bean` again, in place; on J alone, the file at `preimage_path` is replaced as the owned file was; on DT7b's ledger, `hand/` is moved away and replaced by a new directory of that name, into which `hand/2026/` is moved. Then run it again | `resolve B --keep-current`; and, on V, also `resolve --reject` of `c1`, confirmed | unchanged each time, a journal intact, although every hash is equal. The second run: J and DT7b's ledger: all `applied`; V: as RS7, and as RS8 | unchanged by `resolve` | 4, then 0 |
+| RS46 | a save that deletes | J; and U. In each the owned file ended, before B was applied, with a balanced entry E written by hand, between two accounts that no row touches | K4; a program writes into the file at `preimage_path`, in place: what the owned file held before B was applied, without E; and, instead, nothing, so that the file is empty | `resolve B --keep-current --dry-run`; then the same without `--dry-run` | first unchanged. Then J: all `applied`; U: `c1`, `c2`, `m1` `pending`, no question asked. In both runs the output names `preimage_path` as holding a save that the ledger does not contain, although the owned file begins with these bytes, and the file with the previous content, written or to be written, as holding none | unchanged, with E | 0 |
+| RS47 | undo, questions declined | U; and S with `s1` and `m1` alone marked `a`, applied, then `undo B`, confirmed | K4. U: put the entries of `c1` and `c2` back without their `autobook-id`, with 11.00 and 21.00 for their amounts. S: the user books the units leg by hand, as in RS22 | `resolve B --keep-current`. U: both questions declined. S: the question about an edited copy confirmed, the one on the dependency declined | U: `c1`, `c2` **and `m1`** stay `applied` with their claims and revisions, `c1` and `c2` listed. S: the same for `s1` and `m1`. No removal is verified, so no match follows. Both committed | unchanged | 0 |
+| RS48 | personal text and the two streams | J; and V | J: K4, add to `hand.bean` an entry with the synthetic narration `Praxis Dr. Muster` that does not balance. V: give `c1`'s entry that narration | J: `resolve B --keep-current`. V: `resolve B --keep-current`; and, instead, `resolve --reject` of `c1`, once confirmed and once without a terminal | J: all `unverified`. V: `c1` `unverified`, `c2`, `m1` `applied`; `c1` `rejected`; unchanged | unchanged. Standard error holds neither that narration, an account, an amount nor the text of the load error, each time; what `resolve` shows of the entry is on standard output | 0; then 0, 0 and 4 |
````
