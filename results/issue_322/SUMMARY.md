# Result — issue 322 / spec-recovery-commands

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: 
- Success criterion: `docs/design/specs/recovery/v1.md` gains the draft's R7 (with R7.1) and R8 (R8.1 to R8.6) and their tests, corrected as follows:
  1. **The text is the draft's**, except for the changes below. `build-notes.md` holds the output of `diff` between the draft's R7, R8 and tests and the new text, each hunk with its criterion or its reason. No rule of R1 to R6 changes. What #321 left out for this slice comes with it: the setups P and C, the edits plugin-edit and path-edit, the tests that its rows in *Requirements to tests* say #322 adds, and the mentions of R7 and R8 it had put in words.
  2. **Durable first (R8).** Before `resolve` commits, it makes durable **every** ledger file its decision depends on, and their directories, not only the owned file. Otherwise an edit in `hand.bean` can be lost in a power cut after the row is `applied`. A test beside DT7 records the calls for RS13's case, where the user deleted a duplicate in `hand.bean`. Where a file cannot be made durable: nothing recorded, exit 4.
     - **A new decision.** 0005 asks `resolve` for one transaction and an `fsync` of the journal's directory (`0005:2418-2423`), and nowhere for an `fsync` of the user's own files. The reason: `resolve` accepts edits made after step 1, and no journal is left to show them.
     - **R7 is not changed.** Automatic recovery accepts no edit of another file: M12b fails when one differs from the journal, and M12a makes the owned file's directory durable (`0005:2360`). One exposure is left, which a live `apply` has too: a file the user saved **before** step 1 that is not on disk yet. *Open questions* names it for #38.
  3. **Versions held (R8).** `resolve` names every version it records, with its path. It says which of them holds a save that the ledger does not contain. It does so for an apply, for an undo and under `--dry-run`. RS24 asserts it, and one test each covers the undo and the `--dry-run`.
  4. **Rows left out (R7.1).** The commit refers to `ai` R7 (`ai:1047`) and R12 (`ai:1217`) for every kind of row, instead of its own summary. A row queued for `the entry has an identical copy` stays `approved` with its match, claim, approval and revision; a row `match_changed` returns to `pending` with its match cleared. T12a-left covers both.
  5. **An undo clears `applied_hash` together with `applied_entry`** (R7.1, R8.2; `ai:217`: it is `null` where the row has no `applied_entry`). T12a-undo checks it.
  6. **M09, M11, M13 and M15** each get a test: a person has copied Autobook's new content over the owned file while the journal is *written*, and the run does what the row with the *published* journal says. The sentence that they "have no test" goes.
  7. **Matched rows in an undo (open question 10).** Two rules, in R8.2 and, for the commit of an undo, in R7.1:
     - **When they follow.** A matched row returns to `pending` only where the removal of at least one created row of the operation is verified. This is how v1 reads "whenever the created part of the undo is accepted" (`0005:2404-2405`): an undo that removed nothing has no accepted part. RS30 changes: `m1` stays `applied`. A batch without a created row to remove has no journal (`ai:313`), so `resolve` never meets one, and no branch is written for it.
     - **An `unverified` match whose entry was edited or lost stays as it is:** `unverified`, with its `matched_entry`, claim, evidence and revision, and it is listed. Its hold therefore goes on (0005 §8.2: "The hold follows the write or the matched entry"). The user ends it with a later `resolve` or `--reject`. Until then it still blocks an undo of the batch that created its entry (exit 4, 0005 §10.5, *A dependent match blocks undo*). An `unverified` match whose entry is unchanged follows like any other.
     - **The split rule comes first.** Where that match is in one commit set with a created row that returns to `pending`, the operation stays uncommitted (exit 4), as R8.2 has it.
     - Tests: RS30; the match alone in its set, its entry edited, through `resolve` and through M12a; and the match in a set with a created row. *Open questions* 10 records both rules, and that §10.5 ("its `matched_entry` is cleared") is read as speaking of a match that can still be located.
  8. **Text that is shown.** The rule for text from the ledger, the journal or a statement binds the messages of automatic recovery as well as those of `resolve`.
  9. **Coverage.** Automatic recovery has one row for a committed operation (M00) and one for each of the 24 combinations (M01 to M24) of
     - owned file: *before* hash, *after* hash, *neither*;
     - pre-image: *missing*, *previous*, *rendered*, *other*;
     - journal: *written*, *published*.

     And it has a branch wherever 0005 decides by something else: the pre-image's metadata with the *before* hash (M05, M06: a and b); the metadata of the live file and of the pre-image, the result of the checks, a change while they run, and an exchange back that finds something else (M12a to M12i, M14a to M14c, M16a to M16d); and the operation, `apply` or `undo`, in what M12 does to the rows. *Requirements to tests* maps every reachable row and branch, each form of `resolve` and each crash point to a test.
  10. **The delegated questions.** The list in `0005:2409-2416` and the one in `ai`, *Not decided*, are #321's (its criterion 7): R1 to R6 answer them. `build-notes.md` checks that `resolve` uses each answer: R3 and R4 in R8.1 and R8.3, R5's invalidated approval in R8.1, R6's states in the listing. An item that #321 left open and that `resolve` needs stops the change.
  11. No placeholder is left, *Open questions* holds the draft's questions of R7 and R8, only this file changes, and `nox -s gate` passes.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: 

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: new-feature
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): unverifiable — patch ships no test (changed: docs/design/specs/recovery/v1.md)
- C4 test environment imports every test module (pytest --collect-only): pass — the patch changes no dependency, test module or testenv/ file — nothing to check
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — no security-relevant path touched
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review #322 fills the recovery specification’s R7 and R8 placeholders with the automatic recovery matrix, the attended `autobook resolve` contract, and conformance cases.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm the affected-path history and comparison with the archived draft before relying on draft fidelity. The brief records four prior attempts, while the supplied snapshot exposes only the folded base commit for this path and has no merged or closed/rejected history to check. `brief.md:15`, `brief.md:50`, `docs/design/specs/recovery/v1.md:31` |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, the structural probe found zero matrix rows and zero R7.1/R8 subsections. Restoring the patch produced M00 and all 24 distinct state combinations, plus R7.1 and R8.1–R8.6. `docs/design/specs/recovery/v1.md:825`, `docs/design/specs/recovery/v1.md:891`, `docs/design/specs/recovery/v1.md:988`, `docs/design/specs/recovery/v1.md:1468` |
| C3 Change | PASS | The tracked diff stays within the recovery document. Edits around R1–R6 replace forward references and tie existing rules to the new recovery contract. `docs/design/specs/recovery/v1.md:36`, `docs/design/specs/recovery/v1.md:262`, `docs/design/specs/recovery/v1.md:697` |
| C4 Verification (red→green) | NEEDS-HUMAN | Decide whether structural red→green and the docs gate suffice for specification sign-off. Local spelling and docs passed and frozen CI passed 3,520 tests. Local package installation blocked the full rerun, and the bundle verifier exited 77 because the recovery conformance cases are prose. `gate-logs/C4-ci.log:126`, `gate-logs/C4-ci.log:156`, `gate-logs/C4-verify.log:10`, `docs/design/specs/recovery/v1.md:1493` |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Make the version report distinguish a confirmed missing save from an uncertain comparison. A synthetic comparison put the same editor addition in the displaced file and after the generated batch in the live file. R8 answer 3 still classified the save as missing, so both resolve and its preview can mislead someone deciding what to recover. `docs/design/specs/recovery/v1.md:1215`, `docs/design/specs/recovery/v1.md:1246`, `docs/design/specs/recovery/v1.md:1250` |
| T1 Structure | PASS | Each automatic recovery state has one matrix row, and the requirements index maps branches, resolve forms and crash points to named cases. `docs/design/specs/recovery/v1.md:899`, `docs/design/specs/recovery/v1.md:1571`, `docs/design/specs/recovery/v1.md:1582` |
| T2 Shape | PASS | The only changed path is the recovery specification, so the path-based threat-model scanner recorded no triggering path. The specification covers output privacy and keeps ledger writes out of resolve. `gate-logs/T2-threat-model.log:10`, `docs/design/specs/recovery/v1.md:838`, `docs/design/specs/recovery/v1.md:1086`, `docs/design/specs/recovery/v1.md:1279` |
| T3 Runtime | N/A | This slice specifies future runtime behavior. The recovery and crash-order cases are conformance requirements for that implementation. `docs/design/specs/recovery/v1.md:1493`, `docs/design/specs/recovery/v1.md:1761` |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The gate recorded the designed deferral and runs the substantive audit at publish. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN [impl] | Exercise wrapping with a command that must print the long narration. RS26b uses reject, which can conform by listing proposal and batch IDs alone. A synthetic listing with no narration passed both stated width and marking predicates. Use the attended undo question, which requires the removed entry text, and assert that the marked pieces contain the full text. `docs/design/specs/recovery/v1.md:1388`, `docs/design/specs/recovery/v1.md:1447`, `docs/design/specs/recovery/v1.md:1817` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Approve the v1 contract at sign-off, specifically the durability cost and refusal behavior for all decision files and held versions, what the version report can promise, and retaining an edited or lost match’s claim until an explicit decision. Those choices govern power-loss safety, recovery instructions, and which later bookings or undos can proceed. `brief.md:60`, `docs/design/specs/recovery/v1.md:1903`, `docs/design/specs/recovery/v1.md:1971`, `docs/design/specs/recovery/v1.md:2009` |

The supplied target contained the folded prerequisite and the applied patch. The stash was popped, the restored diff matched the supplied patch, and `git diff --check` passed. The test-environment gate took its unaffected-path branch because no dependency, test module or test environment file changed. `gate-logs/C4-testenv-collect.log:10`

The local `nox -s typos docs` run passed, including six docs-check tests and 268 relative links. The full local run could not install the pinned lint and type tools, test packages or build backend. The frozen CI log records successful runs of those sessions. `gate-logs/C4-ci.log:139`, `gate-logs/C4-ci.log:145`, `gate-logs/C4-ci.log:152`, `gate-logs/C4-ci.log:156`

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: spec-recovery-commands (round 4)

Two findings, neither a data-loss path. I could not refute the rest of the change after a real attempt; the attempts are listed below.

## Findings

- NEEDS-HUMAN [human] — **"Durable first" can make `resolve` refuse forever on an ordinary host layout** (`docs/design/specs/recovery/v1.md:1149-1159`, `:1170-1171`). `resolve` must make every directory up to the root durable, and none is "passed over for its owner or its mode". Where one cannot be opened for reading, `syncfs` stands in, "through any file or directory of the same file system that can be opened".
  - *Failing case:* `/home` has mode `0711` and its own file system, and each home is a separate one (one ZFS dataset or mount per user). `/home` then holds only mount points, so the user can open nothing on that file system.
  - *Result:* nothing is recorded, the journal stays, exit 4, and the same on every later run. Where the owned file was edited after the crash (M17 to M24), `resolve` is "the one way to clear a journal while keeping the user's version" (0005 §10.4, `docs/design/proposals/draft/0005-beancount-ledger.md:2375`), so `propose`, `apply`, `undo` and `decide` stay blocked too.
  - *What I measured:* as a normal user, opening a `0311` directory gives `EACCES`, and both `fsync` and `syncfs` on an `O_PATH` descriptor give `EBADF`, so there is no way round it. I did not build the mount layout itself.
  - *Why no test shows it:* DT7b (`:1777`) always has an openable file on the same file system, and open question 21 (`:1971-1985`) does not name this limit.
  - *Why it needs you:* it belongs to the criterion 2 decision that is waiting for sign-off. The refusal is safe, but permanent. The options are to accept and document it, or to commit with a warning where the directory cannot be opened and no file of its file system can.

- NEEDS-HUMAN [impl] — **Low: for an undo, `resolve` says the ledger may lack a part of a version that is byte-identical to the owned file** (`docs/design/specs/recovery/v1.md:1226-1232`). For `previous_content` and the new content, the owned file is "compared **instead**" with the previous content without the spans of `removed`. That replaces the equality test as well.
  - *Failing case 1:* U at K4, then the undo's previous content is written back over the owned file (M04, `:916`). Both paths now hold the same bytes. The owned file neither equals the span-less content nor begins with it, because the entries follow where the undone file has only separators. So `preimage_path` gets answer 2, "The ledger may lack a part of it" (`:1237`), which is false. I modelled this with the entry-format separators: equal is true, begins-with is false.
  - *Failing case 2:* U at K3 with only the metadata of the pre-image changed (M06b, `:918`). The owned file still holds everything, and the version Autobook prepared is reported as possibly missing from it.
  - The error is on the cautious side, but criterion 3 asks for a correct statement. The caveat at `:1250` covers merges and edits in the middle, not an identical file. RS30 (`:1821`) runs an undo that was never exchanged, but states no answer for any version.
  - *Fix:* give answer 1 first wherever the owned file equals the version, and for an undo also where it equals or begins with `previous_content`. Add the M04 case for an undo as a test.

## Evidence

- **Red before, green after: confirmed, but only as text.** On the base, R7 and R8 are one placeholder sentence each. With the patch they are complete, and `patch.diff` equals the diff of the target tree. No executable test exists, so the exit 77 in `gate-logs/C4-verify.log` is correct. The green C4-ci row shows only that spelling, links and the existing code tests pass; it says nothing about whether the rules are right.
- I re-ran the docs lint and the link check on the target: both pass. I did not re-run the full `nox -s gate`; for that I rely on `gate-logs/C4-ci.log`.

## Attempted and not refuted

- **R1 to R6 unchanged** (criterion 1): a diff of that section against the base shows only references to #322 replaced by references to R7 and R8.
- **Coverage** (criterion 9): M00 and M01 to M24 are all there, every test named in the document is defined, and every defined test is reached from *Requirements to tests*, directly or through a range or wildcard.
- **RS49** (`:1840`): I expected the apply's pre-image to equal the undo's new content, which would force the answer "holds none". It does not: with two creates, a separator line stays behind after the undo.
- **RS41, RS42, T12j, T12a-match**: the commit sets and the split rule follow from R4 and R6 for each setup.
- **T12b-own, T12h-b, T14c, T16c, RS44, T06a-copy, T12a-file**: I traced each version through the exchanges. Every one ends in a file that is kept, or in the journal that is kept.
- **The last comparison** (`:1173-1197`): replacing a file by equal bytes and rewriting it in place are both caught. The two remaining gaps are named in open question 21.
- **`--dry-run`** (`:1091-1101`; RS9, RS50, RS51): the exit codes agree with the table in R8.5.

<!-- pdca:leaf-complete -->

### Advisory — security-review

**Attacker-reachable inputs this diff touches:** (1) counterparty text (payee, narration, memo) from the ledger, the journal or a statement, shown by recovery and `resolve`; (2) saves, replacements and permission changes by the ledger's other writers, at the owned path, the pre-image path and included files; (3) load errors and entries that a plugin produces. The patch is docs only (`docs/design/specs/recovery/v1.md`), so this rates the design that #38 and #39 will build. Nothing was executed; there is no code to run.

## Findings

- NEEDS-HUMAN [human] — **High if that output is logged** (*personal data reaches a log*); reachable only when `resolve` runs without a terminal. `docs/design/specs/recovery/v1.md:1094`, `:1391`, `:1295`.
  - **Input and who controls it:** the payee and narration of an entry, written by a counterparty.
  - **What goes wrong:** R7 keeps personal text off both output streams, because a driver may log them (`:838`). R8 protects standard error only, and justifies standard output with "for the user who attends it" (`:1295`). But a `--dry-run` "asks nothing, so it needs no terminal" (`:1094`), and it shows "what the question would show". For an undo that is the full text of the removed entry (`:1391`) and the candidate entries. So an unattended run is allowed to print names, accounts and amounts to a stream that a driver or a timer may keep. 0005 §12 gives the driver explicit duties for the one other output of this kind, the review file (private, `0600`, short-lived). Nothing gives such a duty for this output.
  - **Concrete input:** RS50's U (`:1841`) with `c1`'s synthetic narration `Praxis Dr. Muster`, run without a terminal as `resolve B --keep-current --dry-run > run.log`. By R8 the narration must be in `run.log`, and the test passes. RS35 (`:1826`) and the no-terminal run of RS48 (`:1839`) also leave open what standard output may hold when a run refuses for want of a terminal.
  - **Decision needed:** either show proposal IDs and paths only where standard output is no terminal, or accept the output and state the driver's duty, as 0005 §12 does. *Open questions* 24 (`:1994`) records the rule for standard error but not this exception.

## Checked, no finding

- **Terminal forgery.** The escaped categories (Cc, Cf, Cs, Zl, Zp) are the set that the review-file specification bars. Autobook wraps long lines itself and marks each piece. T12a-match, T12b-text, RS26a and RS26b use hostile text and not only friendly text.
- **Text in recovery's messages.** Accounts, amounts and load-error messages are withheld on both streams. The cases with no row or file to name now have a required message (T12b-balance, T12b-error, T12b-failed).
- **Losing a version on a conflict.** I followed M12b, M12d, M12h, M12i, M14 and M16 with a save before, during and after the exchange back. Each version stays at one of the two paths, in the journal, or in a `0600` file beside it. The loss reported in round 3, an older copy saved into the pre-image during a recovered undo, is closed by R7.1 and T12b-own. The same gap in a live undo is listed in *Open questions* for #39.
- **Links, FIFOs and swapped files.** Both paths are read with `lstat`, `O_NOFOLLOW` and `O_NONBLOCK`. The pre-image's device and inode are compared again before an exchange back. A crafted `scratch_path` makes the journal unreadable before anything is removed (BT2).
- **Applied or released without validation.** Recovery uses the journal's baseline and undo's own checks. `resolve` repeats the duplicate searches (W29, W30, W32 to W34), so a payment booked by hand meanwhile leaves the row `unverified` (RS11, RS12, RS34).
- **Booking twice after an undo.** A declined question means the removal is not verified, so the row keeps its claim and no matched row follows (RS47). This closes the round 2 finding. A confirmation that is wrong is the user's own decision.
- **Changes while `resolve` runs.** The last comparison covers content, include set, device, inode and `ctime` (RS14, RS15, RS45). The two cases it cannot see are stated in *Open questions* 21.
- **Privacy of files.** Version files go into the `0700` state directory with mode `0600`, never widened (KP5).
- **Model backends, paperless and money as floats:** not touched.

The three decisions the brief already sends to sign-off (criteria 2, 3 and 7) are not repeated here. I found no security reason against the text's choice in any of them.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] C1 Spec — Confirm the affected-path history and comparison with the archived draft before relying on draft fidelity. The brief records four prior attempts, while the supplied snapshot exposes only the folded base commit for this path and has no merged or closed/rejected history to check. `brief.md:15`, `brief.md:50`, `docs/design/specs/recovery/v1.md:31`
- [x] C4 Verification (red→green) — Decide whether structural red→green and the docs gate suffice for specification sign-off. Local spelling and docs passed and frozen CI passed 3,520 tests. Local package installation blocked the full rerun, and the bundle verifier exited 77 because the recovery conformance cases are prose. `gate-logs/C4-ci.log:126`, `gate-logs/C4-ci.log:156`, `gate-logs/C4-verify.log:10`, `docs/design/specs/recovery/v1.md:1493`
- [x] C5 Causal adequacy — Make the version report distinguish a confirmed missing save from an uncertain comparison. A synthetic comparison put the same editor addition in the displaced file and after the generated batch in the live file. R8 answer 3 still classified the save as missing, so both resolve and its preview can mislead someone deciding what to recover. `docs/design/specs/recovery/v1.md:1215`, `docs/design/specs/recovery/v1.md:1246`, `docs/design/specs/recovery/v1.md:1250`
- [x] T5 Judgment — Exercise wrapping with a command that must print the long narration. RS26b uses reject, which can conform by listing proposal and batch IDs alone. A synthetic listing with no narration passed both stated width and marking predicates. Use the attended undo question, which requires the removed entry text, and assert that the marked pieces contain the full text. `docs/design/specs/recovery/v1.md:1388`, `docs/design/specs/recovery/v1.md:1447`, `docs/design/specs/recovery/v1.md:1817`
- [x] Validation — fitness-to-purpose — Approve the v1 contract at sign-off, specifically the durability cost and refusal behavior for all decision files and held versions, what the version report can promise, and retaining an edited or lost match’s claim until an explicit decision. Those choices govern power-loss safety, recovery instructions, and which later bookings or undos can proceed. `brief.md:60`, `docs/design/specs/recovery/v1.md:1903`, `docs/design/specs/recovery/v1.md:1971`, `docs/design/specs/recovery/v1.md:2009`
- [x] **"Durable first" can make `resolve` refuse forever on an ordinary host layout** (`docs/design/specs/recovery/v1.md:1149-1159`, `:1170-1171`). `resolve` must make every directory up to the root durable, and none is "passed over for its owner or its mode". Where one cannot be opened for reading, `syncfs` stands in, "through any file or directory of the same file system that can be opened".
- [x] **Low: for an undo, `resolve` says the ledger may lack a part of a version that is byte-identical to the owned file** (`docs/design/specs/recovery/v1.md:1226-1232`). For `previous_content` and the new content, the owned file is "compared **instead**" with the previous content without the spans of `removed`. That replaces the equality test as well.
- [x] **High if that output is logged** (*personal data reaches a log*); reachable only when `resolve` runs without a terminal. `docs/design/specs/recovery/v1.md:1094`, `:1391`, `:1295`.
- [x] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/specs/recovery/v1.md)
- [x] **Criterion 7 departs from the text the brief calls governing.** The goal says "0005 §10.4 to §10.6 governs; a difference is a mistake here". 0005 §10.4 sends a matched row through the staging-only undo path "whenever the created part of the undo is accepted" (`0005:2404-2405`). Criterion 7 narrows that to "only where a created row of the batch was undone". The brief records this as a reading in *Open questions*, but also puts any edit of 0005 out of scope. By the brief's own rule a reviewer can fail the slice for meeting criterion 7. The brief should name criterion 7 as a deliberate exception and say who approved it.
- [x] **Criterion 7 leaves a contradiction about undoing an `unverified` match.** 0005 §10.5 says an undone matched row "releases its claim: its `matched_entry` is cleared", and that undoing a matched row first is the order that "always works" to unblock another batch's undo. Criterion 7 says an undo "does not end the hold of an `unverified` match whose entry was edited or lost". This has support in §8.2 ("The hold follows the write or the matched entry, not just its ID"). The brief does not say what happens to the row: does it stay `unverified` with its `matched_entry`, or return to `pending` with the hold kept elsewhere? It should state the resulting status, `matched_entry` and claim, and whether a dependent undo still refuses with exit 4.
- [x] **Criterion 7's branch "or the batch had none" looks unreachable in `resolve`.** `ai` R4 says "A batch of matches alone has no journal, and leaves no row `unverified`" (`ai:313`), and an undo of matched rows "changes staging only" (0005 §10.5). `resolve` exists to clear a journal (`0005:250`). Criterion 9 asks for a test of every *reachable* branch, so Do must either invent a setup or leave the branch untested. Name a case that reaches it, or drop it.
- [x] **Criterion 9's 24 combinations are not defined, and 0005 branches on more than the three axes named.** The brief gives "owned file, pre-image and journal" without listing the values of each, so "falsifiable by counting" has nothing to count against. 0005 §10.4 also branches on metadata: the pre-image's mode, owner, group and ACL state (in both the *before* and *after* cases), and the live file's metadata before an exchange back. It branches on the operation and on whether the checks pass too. A table could have exactly 24 rows and still omit those. List the axis values, and require the metadata, operation and check-result branches explicitly.
- [x] **Criterion 2 adds a contract rule that 0005 does not have, and applies it to one command only.** For `resolve`, 0005 asks only for one staging transaction, then removal of the journal and an `fsync` of its directory (`0005:2418-2423`). Its other `fsync` rules cover Autobook's own files and the owned file's directory, never the user's other ledger files. Making those durable, with exit 4 on failure, is a new decision and should be cited as one. The brief's invariant ("never reports a row `applied` that the ledger on disk does not hold") covers automatic recovery too. There 0005 syncs only the owned file's directory before marking rows applied (`0005:2360`). Say whether R7 has the same exposure or why it does not.
- [x] **The brief does not account for what 0005 requires this specification to settle.** `0005:2409-2416` lists, among others: how retries leave out the batch's own and sibling writes, the commit set of a joint resolution, how a staging-only reapproval of an `unverified` row replaces its evidence, and the footprints of a hard hold on an edited or lost entry. `ai` *Not decided* also hands #302 the reapproval and hold questions. These bear on `resolve`, yet no criterion mentions them, *Citations expected* omits §8.2 and §18.1, and the brief does not say whether R1 to R6 cover them. Map each item to R1 to R6, to R7 or R8, or to a named open question. Otherwise all ten criteria can pass with a required decision missing.
- [x] **Criterion 1 cannot be checked from what the bundle carries.** "The text is the draft's, except for the changes below" depends on a patch at an absolute path in another repository's results directory. No checksum is given and there is no copy in the bundle. No gate checks it either: the brief itself expects C4-verify to report UNVERIFIABLE. The only record of deviations is `build-notes.md`, which Do writes itself. Put the draft's R7 and R8 in the bundle, or pin the patch by hash, and make the check a diff against it.
- [x] **The base this slice needs does not exist yet.** `docs/design/specs/recovery/` is absent at `57a9443`, and `dependency-state.json` gives #321 as `PLANNED`. The brief discloses the dependency and has a stop rule, but several statements are written as present fact: "The base already holds its R1 to R6", "Red on the base: R7 and R8 hold one sentence each", "no file is new". Its rule and test numbers (RS13, RS24, RS30, DT7, T12a, M09 to M15) also rest on text that has not landed. Hold Do until #321 is merged, then recheck those identifiers and the line citations.
- [x] **The scope is several contract decisions, not one fix.** The goal is to fill two placeholders. Criteria 2 (durability of user files), 3 (what `resolve` reports about each version) and 7 (undo of matched rows, and the hold) each set behaviour beyond the 0005 passages quoted above. Criterion 7 needs a human ruling on 0005's meaning. Either split it out, or list these three at the top as the decisions sign-off has to approve, so they are not reviewed as corrections to a draft.
- [x] C1 Spec — Confirm the archived-draft comparison and the affected-path prior-art check before sign-off. The brief records four previous attempts, and the target has a single synthetic base commit, so the review cannot establish what merged or closed work already decided. `brief.md:15`, `brief.md:50`, `docs/design/specs/recovery/v1.md:36`
- [x] C1 Spec — Confirm prior art by the affected file path — the brief lists four archived attempts, and the target’s single synthetic commit only establishes the folded baseline. Sign-off still needs the merged-history and closed or rejected work check for `docs/design/specs/recovery/v1.md`. `brief.md:50`
- [x] **R4 item 4 now contradicts R7.1 and R8.2.** `docs/design/specs/recovery/v1.md:515-517` still says "An undo returns the rows of its own batch, whatever set they are in". The new rules say the opposite in two cases: an `unverified` match whose entry was edited or lost stays (`:1034-1035`, `:1314-1323`), and an undo that would split a set within the batch returns nothing (`:1037-1040`, `:1325-1328`). The exceptions at `:36-42` only cover differences from 0005, not from R4, so an implementer of #39 can follow either text. The brief's criterion 1 forbids changing R1 to R6, so the builder cannot fix this without permission. Decide whether R4 item 4 may get a one-sentence reference to R8.2.
- [x] **M12j is a new outcome of a recovered undo that the sign-off list does not name, and the live undo is left undefined** (`docs/design/specs/recovery/v1.md:946`, `:1037-1040`). 0005 §10.5 gives an undo whose checks pass one result, "the rows return to `pending`", and one whose checks fail the restore. M12j adds a third: the checks pass, nothing is committed, the journal stays, exit 4. The brief asks for the split rule, but its branch list ends at M12i, and *Open questions* 10 (`:1786-1799`) records the two matched-row rules without M12j or its cost. The cost is real. In T12j's state `propose`, `decide`, `apply`, `undo` and `--reject` are all blocked until the user reverts their own edit of H or puts `c3`'s entry back by hand. No text says what a *live* undo does here. If #39 refuses before the exchange, the setups of T12j (`:1639`) and RS42 (`:1724`), which need that undo to reach K4, cannot be built. If it does not, an uninterrupted undo ends in this blocked state too. Confirm M12j with decision 7, and record the live-undo question for #39.
- [x] C3 Change — Confirm the affected path’s merged and closed or rejected history, and the draft comparison required by criterion 1 — the diff is confined to the recovery spec, but the path-scoped Git query returned only the synthetic base commit and the brief names archived attempts whose artifacts are outside this review bundle. `brief.md:15`, `brief.md:50`, `docs/design/specs/recovery/v1.md:825`.

## 7. Proven / not proven
- Proven by which oracle: gates overall = unverifiable; passed: C4-ci (./engine/nox.sh gate), C4-testenv-collect (./engine/scripts/check-testenv-collect.sh).
- Unproven / needs manual run: C4-verify (unverifiable), T4-contribution (deferred); and anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: merged-wider
- Iteration delta (if iterating):
- By / date: Eduard Ralph / 2026-12-26

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 9 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
- Before #38/#39 build on recovery v1: decide `--dry-run` output without a terminal (personal data in logs) and `resolve`'s permanent refusal where a directory can't be synced; correct the version report (moved save, identical file in an undo); make RS26b print the long text; align R4 item 4 with R7.1/R8.2.
