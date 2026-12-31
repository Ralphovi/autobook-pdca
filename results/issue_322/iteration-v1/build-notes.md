# Build notes: spec-recovery-commands (#322)

One file changes: `docs/design/specs/recovery/v1.md`. No test file (docs only, as the
brief says). Line numbers below are of the patched file unless they say otherwise.
Base: `be3c302` (`main` at `57a9443` plus #321 folded in).

## For sign-off

**The three decisions the brief names (nobody has approved them):**

1. What `resolve` makes durable: R8 *Durable first* (`:1064`), *Open questions* 21.
2. What it says about each version: R8 *Naming them* (`:1113`), *Open questions* 27.
3. Matched rows in an undo: R7.1 (`:996`), R8.2 (`:1260`), *Open questions* 10.

**Choices I made that the brief does not spell out. Please check each:**

- **Live `undo` and the kept hold.** Criterion 7's reading of 0005 §10.5 is recorded in
  *Open questions* 10 as binding #39. It is **not** a requirement on a live undo, since
  the scope is R7 and R8. Without it, a second `undo B` after M12a finds `m1` as a
  matched-only undo and releases the hold that recovery kept. T12a-match recovers with
  `apply --from F` for that reason.
- **M12j is new.** The brief tests the set case "through resolve and through M12a", and
  the draft's table had no branch for "checks pass, but the result splits a set".
- **A second narrow exposure.** The brief says one is left (a file saved before step 1).
  I found another: M11, where a person copied the content over the owned file, commits
  after `fsync` of the directory only. R7 is unchanged (criterion 2); the same *Gaps*
  bullet names it for #38.
- **`--reject` is durable-first too.** The brief says "before `resolve` commits", and
  R8.4 commits. DT5 includes RS8.
- **Directories.** Besides each file's own: include-pattern directories, directories of
  files that are gone (or the nearest one left), and both sides of a symbolic link.
  Without the "nearest one left" clause a deleted directory would block `resolve` for
  ever.
- **"Holds a save"** errs towards yes: only four known contents count as holding none.
  A tighter rule ("differs from the ledger") would flag the apply's own kept pre-image
  during an undo, or Autobook's rendered content.
- **Versions are printed before the last comparison**, so a crash after the commit does
  not leave the user untold. A refused run may then have printed names it did not record.
- **Open-question numbering.** The brief says item 10 records the matched-row rules.
  #321's item 10 (the undo's entry counts) had no numbered reference, so it moved to 17.
- **R1 to R6.** No rule changes. The edits there only turn #321's wording back into
  R7/R8 and M-row references. R2 (`:346`, "for a matched row with the operation") and
  R6 ("returns to `pending` after an undo verified that its write is gone") are
  untouched; they now have to be read with R7.1's two rules.
- **Pre-images are not `fsync`ed by `resolve`.** They are not ledger files. A save into
  one that a power cut takes is then reported as a changed pre-image, not lost silently.

## Changes by `path:line` (base `be3c302`, `docs/design/specs/recovery/v1.md`)

| Base line | Patched | Change and reason |
|---|---|---|
| 29-31, 38-42, 85 | 29, 36, 85 | Motivation, Scope, Conventions: placeholders out; Scope names the three decisions |
| 203, 229, 265, 280, 288, 306, 327, 339 | 202-337 | R1: #321's "#322 adds" wording back to R7/R8 and M-row references |
| 350, 389, 400, 476, 701-711 | 348-707 | R2, R3, R6: the same |
| 829-837 | 827-1334 | R7 and R8 replace the placeholders (diff against the draft below) |
| 843, 853 | 1340, 1350 | Versioning and Conformance intro: "#322 adds" out |
| 882, 891, 904 | 1378-1423 | setups P, C; plugin-edit; path-edit (criterion 1) |
| 912-925 | 1429-1444 | *Requirements to tests*; JT3 |
| 974-975 | 1493-1494 | FP5a, FP5b name M08 and M12d again |
| 994 | 1514-1681 | tests of R7 and R8 |
| 1042-1148 | 1729-1922 | open questions and gaps (criteria 2, 3, 7, 11) |
| 1163 | 1925 | `[i322]` link removed; new links with it |

## Criterion 10: the delegated questions

0005:2409-2416 lists: journal fields and evidence (R1, R2), retries (R3), commit set
(R4), reapproval and destination (R5), footprints (R6), graduation tests (*Conformance*).
apply-in *Not decided* (`apply-in/v1.md:5441` ff.) lists the journal, evidence,
reapproval and what a claim holds beyond W23: R1, R2, R5, R6. Nothing `resolve` needs is
left open. How `resolve` uses each:

| Answer | Where `resolve` uses it |
|---|---|
| R3, R4 | R8.1 ("with R3 and R4"), R8.3 (commit sets, "checked as in R8.1"), R8.4 |
| R5 invalidated approval | R8.1's status table (`approval_valid`), R8.3 ("A row whose `approval_valid` is `false` fails") |
| R6 states in the listing | R6 `:715` ("The listing says that no entry was found"); R8.1 lists the difference; FP5a asserts "listed as not found" |

R8.1 says "with R3 and R4" and not "R6 in place of W23". R6 *Which command follows which
rule* already says `resolve` follows R6, so I left the draft's sentence.

## Citations for the changed rules

- Durable first: 0005:2418-2423 (one transaction, journal directory `fsync`), 0005:2360.
- Versions: 0005 §10.6 *A displaced version is never deleted* (names files only where an
  exchange back fails); §10.4 *Resolving a conflict by hand*.
- Matched rows: 0005:2404-2405 (§10.4), §10.5 (release, *A dependent match blocks
  undo*), §8.2 ("The hold follows the write or the matched entry"); apply-in:313.
- Commit: apply-in R7 (`:1047`), R12 (`:1217`), `:217` (`applied_hash` is `null`
  without `applied_entry`). 0005 §10.3 steps 7 and 8 for the M12 checks and restore.
- Split rule: 0005 §10.4 ("would split rows that must move together").
- Cash predicates the tests use: 0005 §18.1.

## What I rejected

- **Putting the unverified-match rule only in R8.2.** M12a commits an undo too, and
  would release what `resolve` keeps.
- **Fixing the M11 exposure in R7** (also `fsync` the owned file in M12a). It is one
  sentence, but criterion 2 says R7 is not changed. A human can ask for it.
- **Adding L rows to the setup itself** for criterion 4: JT5 asserts `left_out` of L has
  exactly three rows, so the two rows are added in T12a-left only.

## Red to green, and refuting it

There is no test file, so there is nothing to run red then green.

- **(a) Genuine red?** **No, not by any gate.** `nox -s gate` passes with or without the
  patch. The red is by reading and counting: base has 2 "will specify" sentences and 0
  M-rows; patched has 0 and 25 (M00 to M24), plus 10 M12 branches.
- **(b) Production path?** Not applicable: no code. No stand-in was written.
- **(c) Fixture includes the fault?** Not applicable to a run. The spec's new tests do
  name the faulting element (the edited entry, the hand copy, the failing `fsync`).

So criteria 1 to 9 need a human or reviewer reading; C4-verify is expected to report
UNVERIFIABLE.

**Run:** `engine/nox.sh gate` on the worktree: all 8 sessions pass (3520 tests, `typos`,
docs links: 0 broken). `git diff --check` clean; `gitleaks` on the file: no leaks. I did
not run `pre-commit` itself; its hooks are the machine-local file block and gitleaks. My
own script checked links, anchors, table column counts, duplicate test IDs and that
every test ID is in *Requirements to tests* (before the last DT renumbering).

## Criterion 1: draft against new text

Draft: `results/issue_302/iteration-v4/patch.diff`, SHA-256 `44fa0920…2f09e` (checked).
The draft's open questions of R7 and R8 are carried as: draft 8→18, 9→19, 10→10 (rewritten
for criterion 7), 12→20, 14→21 (rewritten, criterion 2), 15→22, 16→17, 19→23, 20→24,
21→25, 22→26; 27 is new (criterion 3). The gaps "An unreadable journal" and "Completion
after `resolve`" are carried; "A save that is not on disk at step 1" is new (criterion 2).
Scope names the three decisions.

### R7 and R8

`diff -U0 draft new`

**Criterion 7: the unverified match is read from staging, so the 'one exception' sentence had to name it. Criterion 8: new paragraph on what recovery prints. The rest of the paragraph is rewrapped.**

````diff
@@ -7,5 +7,9 @@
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
+**What recovery prints** is under R8's *Text that is shown*, like every message
+of `resolve`.
````

**Criterion 7: M12j is a new branch.**

````diff
@@ -89 +93 @@
-| M12 | previous | published | branches M12a to M12i | below |
+| M12 | previous | published | branches M12a to M12j | below |
````

**Criteria 4 and 7: M12a cites apply-in R7 as well as R12, a matched row follows R7.1, and M12a excludes the split case.**

````diff
@@ -100 +104 @@
-| M12a | metadata right, checks pass | `fsync`s the owned file's directory, commits, removes the journal | `applied`; the others as [apply-in R12][ai-r12] | `pending` | continue |
+| M12a | metadata right, checks pass, and not M12j | `fsync`s the owned file's directory, commits, removes the journal | `applied`; the others as [apply-in R12][ai-r12] and [apply-in R7][ai-r7] | `pending`; a matched row as R7.1 says | continue |
````

**Criterion 7, 'the split rule comes first', for recovery.**

````diff
@@ -108,0 +113 @@
+| M12j | metadata right, checks pass, and the result of the undo would split a commit set (R7.1) | commits nothing, keeps the journal | an apply has no such result | unchanged | 4 |
````

**Criteria 4 (apply-in R7 and R12 instead of a summary), 5 (applied_hash) and 7 (both matched-row rules and the split rule in the commit of an undo).**

````diff
@@ -167,10 +172,27 @@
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
+  checks above verify every removal, and an undo with a journal removes at least
+  one entry (R1).
+- An `unverified` match whose entry was edited or lost stays as it is, and is
+  listed.
+
+The split rule comes first. Where such a match is in one commit set (R4) with a
+row that returns to `pending`, nothing is committed (M12j). The set is found as
+R4 and R6 say, on the ledger as the checks loaded it, with the evidence in
+staging. **Recovery of an undo never marks a row applied.**
````

**Criterion 2: every ledger file and directory, R8.4 included. 'step 7' is #321's new name, 'Order of durability, item 7'.**

````diff
@@ -220,6 +242,19 @@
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
+  place. For a path that is a symbolic link, both the link's directory and its
+  target's.
+
+That changes no byte of the ledger. Where a file or a directory cannot be made
+durable, nothing is recorded, a journal stays, and the run exits 4.
````

**Criterion 3.**

````diff
@@ -253,0 +289,17 @@
+**Naming them.** `resolve` MUST name every version it records, with its path,
+also one that staging had recorded before. It says of each whether it **holds a
+save that the ledger does not contain**. It says that it holds none only where
+the file's bytes are those of
+
+- the owned file as it stands,
+- the journal's `previous_content`,
+- the new content (`after_sha256`), or,
+- for a path recorded `before` or `rejected`, the content of that record's hash.
+
+Every other version is named as holding such a save. Whole files are compared,
+so a save that the user has since merged into the owned file among other changes
+is still named. `resolve` prints this before *The last comparison*, so a run
+that stops after the commit has already said it. With `--dry-run` it says the
+same of what it would record; for a file it would still have to write it names
+the directory, since no name is drawn yet.
+
````

**Criterion 8.**

````diff
@@ -276,13 +328,14 @@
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
+entry keeps most control characters as they are ([Entry format][ef]). Wherever
+automatic recovery (R7) or `resolve` prints such text, in a message, a listing,
+a question or a `--dry-run`, every character of Unicode category Cc, Cf, Cs, Zl
+or Zp MUST be shown as a visible escape that names its code point, such as
+`\u001b`, and never as itself. The line breaks of an entry shown over several
+lines are Autobook's own, and each of those lines starts with a mark that no
+line of Autobook's own text starts with. The terminal MUST NOT be left to wrap
+one: Autobook breaks a longer line itself at the width of the terminal, 80
+columns where it does not know the width, and starts every piece with the mark.
+For this a character counts as at least one column, and a wide one as two. So
+no text can clear the screen, hide a listed entry or pass for an answer or a
+question.
````

**#321: R5 now says the first resolve MUST store false also where the row fails for another reason (RA6a). The draft's 'is what failed' contradicted that.**

````diff
@@ -327 +380 @@
-| fails a check, is in a set with a row that fails, or a batch assertion fails | `unverified`, with the evidence of R2 and a new revision; the difference is listed. `approval_valid` is `false` where a changed hold, trade recognition or gate result is what failed (R5) |
+| fails a check, is in a set with a row that fails, or a batch assertion fails | `unverified`, with the evidence of R2 and a new revision; the difference is listed. `approval_valid` is `false` where this run finds a changed hold, trade recognition or gate result, whatever else failed (R5, RA6a) |
````

**Criterion 5.**

````diff
@@ -344 +397 @@
-| its removal is verified | `pending`, as a successful undo: `applied_entry` cleared, claim released, new revision, evidence dropped |
+| its removal is verified | `pending`, as a successful undo: `applied_entry` and `applied_hash` cleared, claim released, new revision, evidence dropped |
````

**Criteria 5 and 7: the two matched-row rules, in place of 'whenever committed'.**

````diff
@@ -380,2 +433,2 @@
-with its claim released and a new revision, whenever the operation is
-committed. A `rejected` row is not touched.
+with `applied_entry` and `applied_hash` cleared, its claim released and a new
+revision, by two rules. A `rejected` row is not touched.
````

**Criterion 7: 'the split rule comes first', a match that stays included, with the way out that such a match adds.**

````diff
@@ -383,8 +436,26 @@
-A result that would split a commit set **within the batch**, one row to
-`pending` and another left `unverified`, "leaves the operation uncommitted, with
-its journal intact" ([0005 §10.4][s104]): no staging change, exit 4, and the
-rows are named. The user removes the entry that is still there, or puts the
-others back, and runs `resolve` again. A row of another batch is no part of the
-operation and splits nothing (R4, item 4). Otherwise one transaction records the
-rows, the pre-images and `committed_ts`; then the journal is removed and its
-directory `fsync`ed. Exit 0.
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
+entry of the match back as it was, and runs `resolve` again. A row of another
+batch is no part of the operation and splits nothing (R4, item 4). Otherwise
+one transaction records the rows, the pre-images and `committed_ts`; then the
+journal is removed and its directory `fsync`ed. Exit 0.
````

### Tests of R7 and R8

`diff -U0 draft new`

**#321 renamed R1's steps to items.**

````diff
@@ -11,2 +11,2 @@
-| BT4 | killed in step 1 of R1's order: only `.journal-tmp-<ULID>` is there | `applied` | two entries appended; the scratch journal removed | 0 |
-| BT5 | killed in step 3: `scratch_path` holds half the content | `applied` | two entries appended; the scratch file removed | 0 |
+| BT4 | killed in item 1 of R1's order: only `.journal-tmp-<ULID>` is there | `applied` | two entries appended; the scratch journal removed | 0 |
+| BT5 | killed in item 3: `scratch_path` holds half the content | `applied` | two entries appended; the scratch file removed | 0 |
````

**Criterion 6: T09.**

````diff
@@ -39,0 +40 @@
+| T09 | M09 | J | K2, copy the pre-image over the owned file, in place, then delete the pre-image | unchanged | unchanged | 4 |
````

**Criterion 6: T11.**

````diff
@@ -40,0 +42 @@
+| T11 | M11 | J | K2, copy the pre-image over the owned file, in place, then write the previous content over the pre-image | rows `applied`, `committed_ts` set, pre-image `before` | unchanged | 0 |
````

**Criterion 5.**

````diff
@@ -42 +44 @@
-| T12a-undo | M12a | U | K4 | rows `pending`, new revisions, `m1`'s claim released | unchanged | 1 |
+| T12a-undo | M12a | U | K4 | rows `pending`, `applied_entry` and `applied_hash` `null`, new revisions, `m1`'s claim released | unchanged | 1 |
````

**Criterion 4.**

````diff
@@ -44 +46 @@
-| T12a-left | M12a | L | K4 | `c1`, `c2`, `m1` `applied`; `q1` `pending`, its reason recorded, no approval, a new revision; `e1` `pending`, `applied_entry` cleared, its claim released, a new revision; `g1` unchanged | unchanged. The run then refuses F itself: `q1` and `e1` have new revisions | 3 |
+| T12a-left | M12a | L, with two more rows in F, both matches to hand-written entries of `hand.bean`: `k1`, a `chosen` match of −70.00 to K, and `h1`, a `search` match of −80.00 to N. Before the run that is killed, the user copies K verbatim and changes N's narration. So `k1` is `queued` with `the entry has an identical copy` and `h1` is `match_changed` | K4 | `c1`, `c2`, `m1` `applied`; `q1` `pending`, its reason recorded, no approval, a new revision; `e1` `pending`, `applied_entry` cleared, its claim released, a new revision; `g1` unchanged; `k1` still `approved`, with its match, claim, approval, disposition and revision; `h1` `pending`, no approval, `matched_entry` and `match_source` cleared, its claim released, a new revision | unchanged. The run then refuses F itself: `q1`, `e1` and `h1` have new revisions | 3 |
````

**Criteria 7 and 8: T12a-match. #321's R6 row ('#322 adds a test of recovery'): T12a-wide.**

````diff
@@ -49,0 +52,2 @@
+| T12a-match | M12a | V; change H's narration, so that `m1`'s entry is lost; then `undo B`, confirmed. `m1`'s synthetic narration and H's new one are `SHOP`, ESC, `[2J`, U+202E | K4, then `apply --from F` | `c1`, `c2` `pending`, `applied_entry` and `applied_hash` `null`, new revisions; `m1` `unverified` with its `matched_entry`, claim, evidence and revision, listed; `committed_ts` set. The output holds no ESC and no U+202E: each is shown as an escape | unchanged. The run then refuses F | 3 |
+| T12a-wide, **until W23 is widened** (then `apply` queues `d1`, the journal holds it in `left_out`, and T12a-left covers such a row) | M12a | J's ledger and batch B, and batch B2 with `d1` and `d2`, as in FP11. B is made `unverified` as in V; B2 is then approved in review file F2; then H's narration is changed, so that `m1`'s entry is lost | K4 of `apply --from F2`; then the same command again | `d1` and `d2` `applied`: recovery follows W23, as `apply` did, although R6 would hold `d1` | unchanged | 0 |
````

**Criterion 9: T12c to T12i also run for U, so the 'Rows after an undo' column of each branch has a test. T12j is criterion 7's new branch. T13 is criterion 6.**

````diff
@@ -59,9 +63,11 @@
-| T12c | M12c | J | K4, meta-edit the owned file | unchanged | unchanged | 4 |
-| T12d | M12d | J | K4, meta-edit the pre-image | unchanged | the previous content at the owned path | 4 |
-| T12e | M12e | J | K4, meta-edit both | unchanged | unchanged | 4 |
-| T12f | M12f | J | K4; while the checks run, a save into the owned file; and, instead, meta-edit it | unchanged | the save, or the new metadata, stays | 4 |
-| T12g | M12g | J | K4, a load error in `hand.bean`; before the restore, a save into the owned file; and, instead, meta-edit it | unchanged | as T12f | 4 |
-| T12h-b | M12h, from M12b | J | K4, a load error in `hand.bean`; between the last look at both paths and the exchange back, a save into the owned file; and, instead, another regular file put in the place of the pre-image | unchanged, the pre-image not recorded, the journal kept | both files where the exchange left them. The first: the previous content at the owned path, the save in the file at `preimage_path`. The second: that other file at the owned path, the new content at `preimage_path` | 4 |
-| T12h-d | M12h, from M12d | J | K4, meta-edit the pre-image; the same two edits at the same point | as T12h-b | as T12h-b | 4 |
-| T12i-b | M12i, from M12b | J | K4, a load error in `hand.bean`; path-edit between the checks and the restore | unchanged, the journal kept | nothing exchanged: both paths, and the files behind a link, as path-edit left them | 4 |
-| T12i-d | M12i, from M12d | J | K4, meta-edit the pre-image; path-edit between that check and the exchange back | as T12i-b | as T12i-b | 4 |
+| T12c | M12c | J; and U | K4, meta-edit the owned file | unchanged | unchanged | 4 |
+| T12d | M12d | J; and U | K4, meta-edit the pre-image | unchanged | the previous content at the owned path | 4 |
+| T12e | M12e | J; and U | K4, meta-edit both | unchanged | unchanged | 4 |
+| T12f | M12f | J; and U | K4; while the checks run, a save into the owned file; and, instead, meta-edit it | unchanged | the save, or the new metadata, stays | 4 |
+| T12g | M12g | J; and U | K4, a load error in `hand.bean`; before the restore, a save into the owned file; and, instead, meta-edit it | unchanged | as T12f | 4 |
+| T12h-b | M12h, from M12b | J; and U | K4, a load error in `hand.bean`; between the last look at both paths and the exchange back, a save into the owned file; and, instead, another regular file put in the place of the pre-image | unchanged, the pre-image not recorded, the journal kept | both files where the exchange left them. The first: the previous content at the owned path, the save in the file at `preimage_path`. The second: that other file at the owned path, the new content at `preimage_path` | 4 |
+| T12h-d | M12h, from M12d | J; and U | K4, meta-edit the pre-image; the same two edits at the same point | as T12h-b | as T12h-b | 4 |
+| T12i-b | M12i, from M12b | J; and U | K4, a load error in `hand.bean`; path-edit between the checks and the restore | unchanged, the journal kept | nothing exchanged: both paths, and the files behind a link, as path-edit left them | 4 |
+| T12i-d | M12i, from M12d | J; and U | K4, meta-edit the pre-image; path-edit between that check and the exchange back | as T12i-b | as T12i-b | 4 |
+| T12j | M12j | V with CS1's `c3`; change H's narration; then `undo B`, confirmed. So `c3`, whose entry the undo removed, and `m1` hold each other | K4, then `apply --from F` | unchanged, the journal kept; `m1` and `c3` named | unchanged | 4 |
+| T13 | M13 | J | K2, copy the pre-image over the owned file, in place | unchanged | exchanged back, same content | 4 |
````

**Criterion 6: T15.**

````diff
@@ -71,0 +78 @@
+| T15 | M15 | J | K2, copy the pre-image over the owned file, in place, then a save into the pre-image | unchanged | the saved version at the owned path | 4 |
````

**Criterion 6: the 'no test' sentence goes.**

````diff
@@ -85,2 +91,0 @@
-M09, M11, M13 and M15 cannot occur through Autobook and have no test.
-
````

**#321 renamed steps to items (DT1). DT2 gains JT7: #321's R1 row asks for a record of a rejected file to be durable before the journal goes.**

````diff
@@ -94,2 +99,2 @@
-| DT1 | a live `apply` of J; a live `undo` as in U | R1's steps 1 to 7, each `fsync` before the next call that depends on it; the commit; ends. The journal is written twice, `written` and `published`, and not again, and each of its files is created with mode `0600` |
-| DT2 | T12b-apply; and a live `apply` of J that a check of step 7 fails | the exchange back; the `fsync` of the owned file's directory; the record of the pre-image; ends |
+| DT1 | a live `apply` of J; a live `undo` as in U | R1's items 1 to 7, each `fsync` before the next call that depends on it; the commit; ends. The journal is written twice, `written` and `published`, and not again, and each of its files is created with mode `0600` |
+| DT2 | T12b-apply; a live `apply` of J that a check of step 7 fails; and JT7 | the exchange back; the `fsync` of the owned file's directory; the record of the pre-image; ends |
````

**Criterion 2: DT5 and DT6.**

````diff
@@ -98,2 +103,2 @@
-| DT5 | RS1, RS5 and RS7 | the `fsync` of the owned file; that of its directory; the last comparison; the commit; for RS1 and RS5, ends |
-| DT6 | RS1 and RS5, with the `fsync` of the owned file made to fail; and, instead, that of its directory | no commit: staging unchanged, the journal kept, exit 4 |
+| DT5 | RS1, RS5, RS7 and RS8 | the `fsync` of every ledger file the run loaded; those of their directories; the last comparison; the commit; for RS1 and RS5, ends |
+| DT6 | RS1 and RS5, with the `fsync` of the owned file made to fail; and, instead, that of its directory; and the first variant of RS13, with that of `hand.bean` | no commit: staging unchanged, exit 4; a journal, where there is one, kept |
````

**Criterion 2: DT7a. #321's R1 row ('every record is durable ... that of a rejected file included'): DT8 widened, DT9 added.**

````diff
@@ -101 +106,3 @@
-| DT8 | the connection to staging that commits | a returned commit survives a power loss: SQLite has `synchronous` `EXTRA`, or `FULL` with a write-ahead log; PostgreSQL has `synchronous_commit` not `off` |
+| DT7a | the first variant of RS13, where the user deleted the duplicate in `hand.bean` | the `fsync` of `hand.bean`, among those of every ledger file; that of its directory; the last comparison; the commit |
+| DT8 | the connection to staging, on which a record is made before a journal is removed: a commit, or the record of a `rejected` file alone | what it returns from survives a power loss: SQLite has `synchronous` `EXTRA`, or `FULL` with a write-ahead log; PostgreSQL has `synchronous_commit` not `off` |
+| DT9 | the first variant of JT6 | the record of the pre-image as `rejected`; ends |
````

**Criterion 3.**

````diff
@@ -130 +137 @@
-| RS24 | both paths saved | J | K4, a save into the owned file and another into the pre-image (M24) | `resolve B --keep-current` | rows `applied`; two `conflict` records: `preimage_path` and a new file | the owned file unchanged; the save at `preimage_path` byte-identical; the new file, beside the journal, holds the previous content. The same where the first name drawn for it is taken there: that file is unchanged too | 0 |
+| RS24 | both paths saved | J | K4, a save into the owned file and another into the pre-image (M24) | `resolve B --keep-current` | rows `applied`; two `conflict` records: `preimage_path` and a new file. The output names both with their paths: `preimage_path` as holding a save that the ledger does not contain, the new file as holding none | the owned file unchanged; the save at `preimage_path` byte-identical; the new file, beside the journal, holds the previous content. The same where the first name drawn for it is taken there: that file is unchanged too | 0 |
````

**Criterion 7: RS30.**

````diff
@@ -137 +144 @@
-| RS30 | undo, never exchanged | U | K3, a save into the file at `preimage_path` | `resolve B --keep-current` | `c1`, `c2` `applied` with their claims, listed as still present and not asked about; `m1` `pending`, its claim released (*Open questions*, 10) | unchanged | 0 |
+| RS30 | undo, never exchanged | U | K3, a save into the file at `preimage_path` | `resolve B --keep-current` | `c1`, `c2` `applied` with their claims, listed as still present and not asked about; `m1` stays `applied` with its claim, since no removal is verified (*Open questions*, 10) | unchanged | 0 |
````

**#321's step/item rename (RS38). Criteria 3 (RS39, RS40) and 7 (RS41, RS42).**

````diff
@@ -145 +152,5 @@
-| RS38 | a leftover of step 3 | J | killed in step 3 of R1's order, half the new content at `scratch_path`; a save into the owned file (M17) | `resolve B --keep-current` | `c1`, `c2` `unverified`, not found; `m1` `applied`; one `conflict` record, of a new file beside the journal with the previous content | the owned file unchanged; `scratch_path` is gone | 0 |
+| RS38 | a leftover of item 3 | J | killed in item 3 of R1's order, half the new content at `scratch_path`; a save into the owned file (M17) | `resolve B --keep-current` | `c1`, `c2` `unverified`, not found; `m1` `applied`; one `conflict` record, of a new file beside the journal with the previous content | the owned file unchanged; `scratch_path` is gone | 0 |
+| RS39 | undo, the versions | U | K4, a save into the file at `preimage_path` | `resolve B --keep-current` | `c1`, `c2`, `m1` `pending`; `preimage_path` and a new file recorded `conflict`; the pre-image of the apply keeps `before`. The output names all three with their paths: `preimage_path` as holding a save that the ledger does not contain, the other two as holding none | unchanged | 0 |
+| RS40 | `--dry-run`, the versions | J | K4, a save into the file at `preimage_path` | `resolve B --keep-current --dry-run` | unchanged, the journal intact, no new file. The output names `preimage_path` as holding a save that the ledger does not contain, and the file it would write into the state directory as holding none | unchanged | 0 |
+| RS41 | undo, an edited match alone in its set | V; change H's narration; then `undo B`, confirmed | K4 | `resolve B --keep-current`; and then `resolve --reject` of `m1`, confirmed | first `c1`, `c2` `pending`; `m1` `unverified` with its `matched_entry`, claim, evidence and revision, listed; committed. Then `m1` `rejected` | unchanged | 0 |
+| RS42 | undo, an edited match in one set with a created row | as T12j | K4; after the first run, H's narration is put back | `resolve B --keep-current`, every question confirmed, twice | first unchanged, the journal intact, `m1` and `c3` named; then `c1`, `c2`, `c3`, `m1` `pending` | unchanged | 4, then 0 |
````

### Setups and edits

`diff -U0 draft new`

No output: identical to the draft (setups P and C, plugin-edit, path-edit).

### Requirements to tests

`diff -U0 draft new`

**#321 had rewritten these rows for its own tests (JT3, JT6a, JT9 to JT11, RA6, RA7). Its rows are kept, and each '#322 adds' phrase is filled with the draft's IDs.**

````diff
@@ -5,2 +5,2 @@
-| R1 | which operations have a journal: JT8. The fields: JT1, JT2, JT5. The reference to the approved set: JT4. The order: JT3, JT6, JT7, DT1 to DT4, DT8. Recording a pre-image: T06a, T08-rec, KP6 |
-| R2 | EV1, EV2. The rendered fingerprint: RT6, RT7, RS23 |
+| R1 | which operations have a journal: JT8. Its mode: JT1, and under its scratch name JT3. The fields: JT1, JT2, JT5. The reference to the approved set: JT4. The order: JT3, JT6, JT6a, JT7. What was swapped out, its metadata included, and a checked exchange back: JT7, JT10, JT11. No commit before the operation's own checks: JT9; the exception of `resolve`: EV1. The order of the calls: DT1 to DT4, DT9. Every record durable before the journal is removed, that of a `rejected` file included: DT8. Recording a pre-image: T06a, T08-rec, KP6 |
+| R2 | EV1, EV2. An approval that is invalid at once: RA6, RA6a. The rendered fingerprint: RT6, RT7; in an undo: RS23 |
````

**Same, for R4 to R6, plus the new tests in the R7 and R8 rows.**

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
+| R7 | before the table: BT1 to BT10. M00: T00. M01 to M04: T01 to T04. M05 and M06, a and b: T05a, T05b, T06a, T06a-undo, T06b. M07 and M08: T07, T08, T08-link, T08-rec. M09 to M11: T09 to T11. M12a: the tests T12a-*; M12b: T12b-*; M12c to M12g: T12c to T12g; M12h and M12i: T12h-*, T12i-*, T14i, T16i; M12j: T12j. M13 to M16: T13, T14a to T14c, T15, T16a to T16d. M17 to M24: T17 to T24. Kill points: K1: T01; K2: T05a; K3: T06a; K4: T12a-apply; K5: T00; K6a and K6b: T06a. An `apply` and an `undo` in M12: T12a-apply and T12a-undo, T12b-apply and T12b-undo, T12c to T12i. What a commit records: T12a-left, T12a-asserted, T12a-deferred, T12a-undo. Matched rows of an undo: T12a-kept, T12a-match, T12j. Shown text: T12a-match. The order: DT2 to DT4 |
+| R8 | the state of the journal: BT8, KP2b to KP2d, RS10. R8.1: RS1 to RS4, RS11 to RS14, RS20, RS21, RS24, RS25, RS32 to RS34, RS36, RS38. R8.2: RS5, RS6, RS16 to RS18, RS22, RS23, RS27 to RS31, RS37, RS39, RS41, RS42. R8.3: RS7, RS13, RS15, RS19, RS33. R8.4: RS8, RS15. `--dry-run`: RS9, RS40, KP2d. Versions named: RS24, RS39, RS40. Durable first: DT5 to DT7a. Questions and shown text: RS26a, RS26b, RS35. Crash points: KP1 to KP6 |
````
