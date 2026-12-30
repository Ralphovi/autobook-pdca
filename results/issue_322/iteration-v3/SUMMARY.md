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

Review #322’s replacement of the recovery specification’s R7 and R8 placeholders with automatic crash recovery and the attended `autobook resolve` contract.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines the crash invariant, makes proposal 0005 the governing source, and identifies the three policy decisions that require sign-off. `brief.md:13`, `brief.md:38`, `docs/design/specs/recovery/v1.md:37`. |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, R7 and R8 were placeholders and the matrix probe found zero rows. Restoring the patch produced M00 and all 24 distinct uncommitted combinations. `docs/design/specs/recovery/v1.md:825`, `docs/design/specs/recovery/v1.md:895`, `docs/design/specs/recovery/v1.md:1061`. |
| C3 Change | NEEDS-HUMAN | Confirm the affected path’s merged and closed or rejected history, and the draft comparison required by criterion 1 — the diff is confined to the recovery spec, but the path-scoped Git query returned only the synthetic base commit and the brief names archived attempts whose artifacts are outside this review bundle. `brief.md:15`, `brief.md:50`, `docs/design/specs/recovery/v1.md:825`. |
| C4 Verification (red→green) | NEEDS-HUMAN | Decide whether document-level evidence is enough for this specification round — the local structural probe, spelling and docs checks passed, and the frozen full gate passed with 3,520 tests. Local package downloads failed at DNS, and the recovery conformance cases are prose: the bundle verifier exited 77 because there is no executable regression test. `gate-logs/C4-ci.log:126`, `gate-logs/C4-ci.log:156`, `gate-logs/C4-verify.log:10`, `docs/design/specs/recovery/v1.md:1446`. |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Make the durability check account for a changed directory entry even if its parent is now read-only — an owner can create an include subtree and then remove write permission from an intermediate ancestor. R8 skips that ancestor, leaving a name the committed decision relies on potentially unsynced. `docs/design/specs/recovery/v1.md:1105`, `docs/design/specs/recovery/v1.md:1115`, `docs/design/specs/recovery/v1.md:1727`. |
| T1 Structure | PASS | Each matrix ID from M00 through M24 has a conformance row. The requirements index connects the branch cases and the crash points to their expected outcomes. `docs/design/specs/recovery/v1.md:1534`, `docs/design/specs/recovery/v1.md:1535`, `docs/design/specs/recovery/v1.md:1643`. |
| T2 Shape | PASS | The change is confined to one Markdown spec, and the local docs check found zero broken relative links. The threat-model path scan and test-environment gate both reported that their triggering paths were untouched. `docs/design/specs/recovery/v1.md:1435`, `gate-logs/T2-threat-model.log:10`, `gate-logs/C4-testenv-collect.log:10`. |
| T3 Runtime | N/A | This slice defines a runtime contract for the later writer and undo work. The patch changes only the specification. `brief.md:45`, `docs/design/specs/recovery/v1.md:1962`. |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The frozen gate deferred its substantive audit to the publish rerun. `gate-logs/T4-contribution.log:10`. |
| T5 Judgment | NEEDS-HUMAN [impl] | Require the dry-run test for `--reject` to assert that the preview names the whole affected commit set — RS9 checks unchanged state and exit 0, so an empty preview or one that hides other rows whose claims would be released passes. `docs/design/specs/recovery/v1.md:1063`, `docs/design/specs/recovery/v1.md:1403`, `docs/design/specs/recovery/v1.md:1749`. |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Approve the durability scope, how confidently the command labels displaced saves, and when undo preserves a matched row’s claim — these choices determine what survives power loss, which versions users know to inspect, and when a dependent match still blocks undo. `docs/design/specs/recovery/v1.md:1849`, `docs/design/specs/recovery/v1.md:1914`, `docs/design/specs/recovery/v1.md:1947`. |

For C5, I exercised the permission condition on a synthetic nested include in the reviewer sandbox. After the owner changed the intermediate ancestor to mode `0500`, the file was still readable and opening and syncing the ancestor succeeded. The fixture establishes that current write permission cannot tell whether that ancestor received a new name. DT7b exercises newly created directories with ordinary permissions.

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: spec-recovery-commands

Two concrete refutations (RS48 and the answer about a recorded version) and one gap. Paths are relative to `$PDCA_TARGET`.

- NEEDS-HUMAN [impl] — **RS48 requires a result that the specification's own checks do not give.** `docs/design/specs/recovery/v1.md:1789`. In its V part the only edit is `c1`'s narration, and the test requires `c1` `unverified` after `resolve B --keep-current`.
  - A narration edit passes the create read-back. W54 compares date, accounts, amounts and currencies (`docs/design/specs/apply-in/v1.md:660`), and W55 only cost and price.
  - R3 says the same (`v1.md:426-429`), and three other tests rest on it: RS23 makes the same edit of `c1` in V and expects all rows `applied` (`:1763`), RT5 says the edited `c2` "passes its own checks" (`:1559`), and OE2 has `d1` `applied` (`:1606`).
  - `c2` is −20.00, so no commit set holds `c1` back. A conforming `resolve` gives `applied`, and no implementation can pass both RS23 and RS48.
  - The V run also misses its purpose: a row that passes has no difference to list, so a leak in that listing is not provoked. This is the test added for round 2's standard-error finding. Fix: also change both amounts of the entry, as RS26a does (`:1766`).
- NEEDS-HUMAN [impl] — **`resolve` reports a save that does not exist, for a file an earlier `resolve` recorded.** `docs/design/specs/recovery/v1.md:1171-1202`. The known bytes are this journal's two contents and what a path's `before` or `rejected` record names. Everything else is called "a program's save" and gets answer 3 unless it equals the owned file. A `conflict` record is left out, but it often names bytes that Autobook knows and nobody saved into.
  - Failing case: setup V. Its `resolve` records the untouched `preimage_path` of the apply as `conflict`; the file holds exactly the content before B. Then `undo B`, killed at K4, a line appended to the owned file, and `resolve B --keep-current`.
  - That file is one of "every other `.autobook-preimage-<batch>-*` file of the batch". The owned file begins with it and contains all of it, but is not equal to it. So the output says it "holds a save that the ledger does not contain", which is false and sends the user looking for a lost edit. Criterion 3 asks for the opposite.
  - RS39 (`:1780`) does not catch it, because in U the earlier pre-image has the kind `before`. The tests that do an undo after V (RS6, RS23, RS41, RS42) require nothing about the versions named.
  - Fix: let `resolve` keep, with the record, whether the bytes were known when it recorded them, or give a file that still has its recorded `conflict` hash an answer that does not assert a save. Add a test with V, then an undo.
- NEEDS-HUMAN [impl] — **What `--dry-run` does with a question is not specified.** `docs/design/specs/recovery/v1.md:1063-1067`, `:1412-1419`. The text says that `--dry-run` "lists what it would do", and that a run with "a question to ask and no terminal" exits 4. It does not say whether a `--dry-run` asks.
  - Failing case: U, K4, a save, then `resolve B --keep-current --dry-run` without a terminal. One reading exits 4 and lists nothing; the other lists `c1` and `c2` as "would be asked" and exits 0. For an undo the result depends on the answers, so the listing differs too.
  - Exit codes overlap in the same way: where the result would split a commit set (RS42's state), R8.5 gives 0 for "a `--dry-run` that found work" and 4 for "an undo result would split a commit set".
  - RS9, RS40, RS43 and RS46 do not settle it: none runs `--dry-run` without a terminal, and none has a split. State the rule and add one test for each.

## What I tried and could not refute

- **Red to green.** On the base commit R7 and R8 are one placeholder sentence each, and the patch fills both, so the structural red to green holds. `C4-ci` proves formatting, spelling, links and the unchanged code tests, and nothing about whether the rules or the test tables are right. `C4-verify` is exit 77, as the brief expects for a change to `docs/` only. I did not re-run the gate.
- **R1 to R6.** The hunks there replace the wording about #322 with references to R7 and R8. I found no changed rule.
- **Coverage.** M00 to M24 and all branches of M05, M06, M12, M14 and M16 have a test. M09, M11, M13 and M15 now have tests that tell the prescribed outcome from a generic refusal (missing path named, inodes compared).
- **Round 2 findings.** The deleting save (RS46), the same bytes written again (RS45), a failed check with no row or file to name (T12b-balance, T12b-error, T12b-failed) and a declined question (RS47) each have a rule and a test that agree. The standard-error rule is there, but its test RS48 is wrong as above.
- **The split rule.** T12j and RS42 follow from R4 and R6: `m1` holds `c3` through the located H, and `c3`'s lost entry holds `m1` because `hand.bean` changed.
- **Not checked.** Criterion 1's `diff` against the archived draft and criterion 10 are recorded in `build-notes.md`, which I do not have.

The three decisions of criteria 2, 3 and 7 still need sign-off, as the brief says. I add no separate finding for them.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory): recovery R7 and R8

**Attacker-reachable inputs this diff touches:** none in running code (one specification file changes). The behaviour it prescribes for #38 and #39 handles two untrusted inputs: other programs' saves to the ledger and to displaced files at any moment (threat model, *Where untrusted input enters*, item 4), and counterparty text (payees, narrations) shown again by recovery and `resolve` (item 1). Findings are rated as if the text were implemented as written. Nothing was executed; there is no code to run.

## Findings

- NEEDS-HUMAN [impl] — **High if implemented as written** (*the previous content is overwritten or deleted on a conflict*; narrow timing). `docs/design/specs/recovery/v1.md:1017` (the restore), `:953` (M12b). A recovered **undo** can destroy the only copy of the entries it removed.
  - **Input, and who controls it:** a save into the file at `preimage_path` while the checks of M12 run, by an editor or Fava that still has the old file open. No attacker is needed.
  - **What goes wrong:** the save replaces the previous content in that file, W75 fails, and the restore puts the save at the owned path. M12b then removes the journal, which held the last copy of `previous_content`. The text says the save "is at the owned path and not lost", but says nothing about the previous content. For an apply, the `rejected` file still contains it (previous content plus the batch). For an undo, the `rejected` file is the content *without* the removed entries, so their text is gone, including any edits the user made to them. The rows also stay `applied`, although the ledger no longer has their entries. That breaks the brief's invariant.
  - **Why it is inconsistent:** the same save made just before recovery reads the file is M16a, which keeps the journal. M12h also requires `previous_content` to be written to a file when neither path holds it.
  - **Concrete case:** setup U, with `c1`'s narration edited by the user before `undo B`. Kill at K4 and run `undo B`. After recovery has read the pre-image and before W75, a program writes its older copy, from before B was applied, into `preimage_path` in place. Result: exit 6, no journal, `c1` and `c2` `applied`, neither entry in the ledger, and the edited `c1` in no file.
  - **The test misses it:** T12b-own (`:1680`) uses a "save", defined as writing a comment line, so the previous content survives in it.
  - **Possible fix:** where the file that came back does not hold `previous_content`, write that content beside the journal as M12h does, record it and name it, before the journal is removed. Or keep the journal. Add the case above to T12b-own.

- **Low** (no exact entry in the scale; for the builder to take along, not a reason for a round on its own). `docs/design/specs/recovery/v1.md:973`: the file that M12h writes is a whole copy of the ledger, and it is recorded only if `resolve` ends the operation.
  - **Concrete case:** T12h-b, second variant (`:1688`), which leaves a foreign file at the owned path, the new content at `preimage_path`, and the previous content in a file beside the journal. The user copies the previous content back over the owned file and runs `apply` again. That is M06a, which records only `preimage_path` and removes the journal.
  - **What goes wrong:** the copy stays in the state directory, and `autobook status`, which lists recorded pre-images, never shows it. It is private (`0600`), so nothing is exposed, but the user is not told that a full copy of their ledger remains.

## Checked, no finding

- **Round 2's two High findings are closed.**
  - A *verified* removal now requires every question asked about the row to be confirmed (`:1313`), and RS47 covers declined questions, the S1 dependency included.
  - Standard error is covered by a rule for every `resolve` test (`:1736`), with RS26a, RS42 and RS48 supplying text to find.
- **Booking twice:** M00 never validates again. The commit and the row updates are one transaction. `resolve` repeats the duplicate searches (R8.1). I tried to defeat the "put back" count with a hand-written twin that is deleted while the removed entry is restored. The ledger has then changed, so the user is asked.
- **Recovery's baseline:** M12 uses the journal's hashes, errors and balances, and undo's own checks for an undo. Recovery of an undo marks no row `applied`. A `rejected` row is not touched.
- **Exchanges:** nothing is exchanged where the owned file has *neither* hash or changed metadata. Links, FIFOs and swapped files are refused by type, device and inode (M12i, M16d; BT6, BT7, T12i-*).
- **Journal as input:** `scratch_path` is removed only after the journal's tables are checked, so a journal that names `hand.bean` deletes nothing (BT2). Messages repeat no value from it (BT8).
- **Counterparty text:** the escaped categories (Cc, Cf, Cs, Zl, Zp) are those the review-file specification bars. Line marks and Autobook's own wrapping stop a narration from passing for a prompt (RS26a, RS26b). File names are covered (T12b-text).
- **Privacy in recovery:** neither stream shows a payee, narration, memo, account, amount or load-error text (T12a-match, T12b-balance, T12b-error, T12b-failed, T12b-text).
- **Stale confirmation:** the last comparison runs after every answer and also finds a replacement with the same bytes (RS14, RS15, RS45).
- **Version files:** created `0600` in the state directory, never widened, and never written over an existing name (KP5, RS24).

The three decisions the brief reserves for sign-off (durability, versions named, matched rows in an undo) are not raised again here. I found no security objection to them.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C3 Change — Confirm the affected path’s merged and closed or rejected history, and the draft comparison required by criterion 1 — the diff is confined to the recovery spec, but the path-scoped Git query returned only the synthetic base commit and the brief names archived attempts whose artifacts are outside this review bundle. `brief.md:15`, `brief.md:50`, `docs/design/specs/recovery/v1.md:825`.
- [ ] C4 Verification (red→green) — Decide whether document-level evidence is enough for this specification round — the local structural probe, spelling and docs checks passed, and the frozen full gate passed with 3,520 tests. Local package downloads failed at DNS, and the recovery conformance cases are prose: the bundle verifier exited 77 because there is no executable regression test. `gate-logs/C4-ci.log:126`, `gate-logs/C4-ci.log:156`, `gate-logs/C4-verify.log:10`, `docs/design/specs/recovery/v1.md:1446`.
- [ ] C5 Causal adequacy — Make the durability check account for a changed directory entry even if its parent is now read-only — an owner can create an include subtree and then remove write permission from an intermediate ancestor. R8 skips that ancestor, leaving a name the committed decision relies on potentially unsynced. `docs/design/specs/recovery/v1.md:1105`, `docs/design/specs/recovery/v1.md:1115`, `docs/design/specs/recovery/v1.md:1727`.
- [ ] T5 Judgment — Require the dry-run test for `--reject` to assert that the preview names the whole affected commit set — RS9 checks unchanged state and exit 0, so an empty preview or one that hides other rows whose claims would be released passes. `docs/design/specs/recovery/v1.md:1063`, `docs/design/specs/recovery/v1.md:1403`, `docs/design/specs/recovery/v1.md:1749`.
- [ ] Validation — fitness-to-purpose — Approve the durability scope, how confidently the command labels displaced saves, and when undo preserves a matched row’s claim — these choices determine what survives power loss, which versions users know to inspect, and when a dependent match still blocks undo. `docs/design/specs/recovery/v1.md:1849`, `docs/design/specs/recovery/v1.md:1914`, `docs/design/specs/recovery/v1.md:1947`.
- [ ] **RS48 requires a result that the specification's own checks do not give.** `docs/design/specs/recovery/v1.md:1789`. In its V part the only edit is `c1`'s narration, and the test requires `c1` `unverified` after `resolve B --keep-current`.
- [ ] **`resolve` reports a save that does not exist, for a file an earlier `resolve` recorded.** `docs/design/specs/recovery/v1.md:1171-1202`. The known bytes are this journal's two contents and what a path's `before` or `rejected` record names. Everything else is called "a program's save" and gets answer 3 unless it equals the owned file. A `conflict` record is left out, but it often names bytes that Autobook knows and nobody saved into.
- [ ] **What `--dry-run` does with a question is not specified.** `docs/design/specs/recovery/v1.md:1063-1067`, `:1412-1419`. The text says that `--dry-run` "lists what it would do", and that a run with "a question to ask and no terminal" exits 4. It does not say whether a `--dry-run` asks.
- [ ] **High if implemented as written** (*the previous content is overwritten or deleted on a conflict*; narrow timing). `docs/design/specs/recovery/v1.md:1017` (the restore), `:953` (M12b). A recovered **undo** can destroy the only copy of the entries it removed.
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/specs/recovery/v1.md)
- [ ] **Criterion 7 departs from the text the brief calls governing.** The goal says "0005 §10.4 to §10.6 governs; a difference is a mistake here". 0005 §10.4 sends a matched row through the staging-only undo path "whenever the created part of the undo is accepted" (`0005:2404-2405`). Criterion 7 narrows that to "only where a created row of the batch was undone". The brief records this as a reading in *Open questions*, but also puts any edit of 0005 out of scope. By the brief's own rule a reviewer can fail the slice for meeting criterion 7. The brief should name criterion 7 as a deliberate exception and say who approved it.
- [ ] **Criterion 7 leaves a contradiction about undoing an `unverified` match.** 0005 §10.5 says an undone matched row "releases its claim: its `matched_entry` is cleared", and that undoing a matched row first is the order that "always works" to unblock another batch's undo. Criterion 7 says an undo "does not end the hold of an `unverified` match whose entry was edited or lost". This has support in §8.2 ("The hold follows the write or the matched entry, not just its ID"). The brief does not say what happens to the row: does it stay `unverified` with its `matched_entry`, or return to `pending` with the hold kept elsewhere? It should state the resulting status, `matched_entry` and claim, and whether a dependent undo still refuses with exit 4.
- [ ] **Criterion 7's branch "or the batch had none" looks unreachable in `resolve`.** `ai` R4 says "A batch of matches alone has no journal, and leaves no row `unverified`" (`ai:313`), and an undo of matched rows "changes staging only" (0005 §10.5). `resolve` exists to clear a journal (`0005:250`). Criterion 9 asks for a test of every *reachable* branch, so Do must either invent a setup or leave the branch untested. Name a case that reaches it, or drop it.
- [ ] **Criterion 9's 24 combinations are not defined, and 0005 branches on more than the three axes named.** The brief gives "owned file, pre-image and journal" without listing the values of each, so "falsifiable by counting" has nothing to count against. 0005 §10.4 also branches on metadata: the pre-image's mode, owner, group and ACL state (in both the *before* and *after* cases), and the live file's metadata before an exchange back. It branches on the operation and on whether the checks pass too. A table could have exactly 24 rows and still omit those. List the axis values, and require the metadata, operation and check-result branches explicitly.
- [ ] **Criterion 2 adds a contract rule that 0005 does not have, and applies it to one command only.** For `resolve`, 0005 asks only for one staging transaction, then removal of the journal and an `fsync` of its directory (`0005:2418-2423`). Its other `fsync` rules cover Autobook's own files and the owned file's directory, never the user's other ledger files. Making those durable, with exit 4 on failure, is a new decision and should be cited as one. The brief's invariant ("never reports a row `applied` that the ledger on disk does not hold") covers automatic recovery too. There 0005 syncs only the owned file's directory before marking rows applied (`0005:2360`). Say whether R7 has the same exposure or why it does not.
- [ ] **The brief does not account for what 0005 requires this specification to settle.** `0005:2409-2416` lists, among others: how retries leave out the batch's own and sibling writes, the commit set of a joint resolution, how a staging-only reapproval of an `unverified` row replaces its evidence, and the footprints of a hard hold on an edited or lost entry. `ai` *Not decided* also hands #302 the reapproval and hold questions. These bear on `resolve`, yet no criterion mentions them, *Citations expected* omits §8.2 and §18.1, and the brief does not say whether R1 to R6 cover them. Map each item to R1 to R6, to R7 or R8, or to a named open question. Otherwise all ten criteria can pass with a required decision missing.
- [ ] **Criterion 1 cannot be checked from what the bundle carries.** "The text is the draft's, except for the changes below" depends on a patch at an absolute path in another repository's results directory. No checksum is given and there is no copy in the bundle. No gate checks it either: the brief itself expects C4-verify to report UNVERIFIABLE. The only record of deviations is `build-notes.md`, which Do writes itself. Put the draft's R7 and R8 in the bundle, or pin the patch by hash, and make the check a diff against it.
- [ ] **The base this slice needs does not exist yet.** `docs/design/specs/recovery/` is absent at `57a9443`, and `dependency-state.json` gives #321 as `PLANNED`. The brief discloses the dependency and has a stop rule, but several statements are written as present fact: "The base already holds its R1 to R6", "Red on the base: R7 and R8 hold one sentence each", "no file is new". Its rule and test numbers (RS13, RS24, RS30, DT7, T12a, M09 to M15) also rest on text that has not landed. Hold Do until #321 is merged, then recheck those identifiers and the line citations.
- [ ] **The scope is several contract decisions, not one fix.** The goal is to fill two placeholders. Criteria 2 (durability of user files), 3 (what `resolve` reports about each version) and 7 (undo of matched rows, and the hold) each set behaviour beyond the 0005 passages quoted above. Criterion 7 needs a human ruling on 0005's meaning. Either split it out, or list these three at the top as the decisions sign-off has to approve, so they are not reviewed as corrections to a draft.
- [ ] C1 Spec — Confirm the archived-draft comparison and the affected-path prior-art check before sign-off. The brief records four previous attempts, and the target has a single synthetic base commit, so the review cannot establish what merged or closed work already decided. `brief.md:15`, `brief.md:50`, `docs/design/specs/recovery/v1.md:36`
- [ ] C1 Spec — Confirm prior art by the affected file path — the brief lists four archived attempts, and the target’s single synthetic commit only establishes the folded baseline. Sign-off still needs the merged-history and closed or rejected work check for `docs/design/specs/recovery/v1.md`. `brief.md:50`
- [ ] **R4 item 4 now contradicts R7.1 and R8.2.** `docs/design/specs/recovery/v1.md:515-517` still says "An undo returns the rows of its own batch, whatever set they are in". The new rules say the opposite in two cases: an `unverified` match whose entry was edited or lost stays (`:1034-1035`, `:1314-1323`), and an undo that would split a set within the batch returns nothing (`:1037-1040`, `:1325-1328`). The exceptions at `:36-42` only cover differences from 0005, not from R4, so an implementer of #39 can follow either text. The brief's criterion 1 forbids changing R1 to R6, so the builder cannot fix this without permission. Decide whether R4 item 4 may get a one-sentence reference to R8.2.
- [ ] **M12j is a new outcome of a recovered undo that the sign-off list does not name, and the live undo is left undefined** (`docs/design/specs/recovery/v1.md:946`, `:1037-1040`). 0005 §10.5 gives an undo whose checks pass one result, "the rows return to `pending`", and one whose checks fail the restore. M12j adds a third: the checks pass, nothing is committed, the journal stays, exit 4. The brief asks for the split rule, but its branch list ends at M12i, and *Open questions* 10 (`:1786-1799`) records the two matched-row rules without M12j or its cost. The cost is real. In T12j's state `propose`, `decide`, `apply`, `undo` and `--reject` are all blocked until the user reverts their own edit of H or puts `c3`'s entry back by hand. No text says what a *live* undo does here. If #39 refuses before the exchange, the setups of T12j (`:1639`) and RS42 (`:1724`), which need that undo to reach K4, cannot be built. If it does not, an uninterrupted undo ends in this blocked state too. Confirm M12j with decision 7, and record the live-undo question for #39.

## 7. Proven / not proven
- Proven by which oracle: gates overall = unverifiable; passed: C4-ci (./engine/nox.sh gate), C4-testenv-collect (./engine/scripts/check-testenv-collect.sh).
- Unproven / needs manual run: C4-verify (unverifiable), T4-contribution (deferred); and anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: iterated-to-Do
- Iteration delta (if iterating): Auto-iterate (round 3): rebuilding for the implementation-level findings — C4 Verification (red→green) — Decide whether document-level evidence is enough for this specification round — the local structural probe, spelling and docs checks passed, and the frozen full gate passed with 3,520 tests. Local package downloads failed at DNS, and the recovery conformance cases are prose: the bundle verifier exited 77 because there is no executable regression test. `gate-logs/C4-ci.log:126`, `gate-logs/C4-ci.log:156`, `gate-logs/C4-verify.log:10`, `docs/design/specs/recovery/v1.md:1446`.; C5 Causal adequacy — Make the durability check account for a changed directory entry even if its parent is now read-only — an owner can create an include subtree and then remove write permission from an intermediate ancestor. R8 skips that ancestor, leaving a name the committed decision relies on potentially unsynced. `docs/design/specs/recovery/v1.md:1105`, `docs/design/specs/recovery/v1.md:1115`, `docs/design/specs/recovery/v1.md:1727`.; T5 Judgment — Require the dry-run test for `--reject` to assert that the preview names the whole affected commit set — RS9 checks unchanged state and exit 0, so an empty preview or one that hides other rows whose claims would be released passes. `docs/design/specs/recovery/v1.md:1063`, `docs/design/specs/recovery/v1.md:1403`, `docs/design/specs/recovery/v1.md:1749`.; **RS48 requires a result that the specification's own checks do not give.** `docs/design/specs/recovery/v1.md:1789`. In its V part the only edit is `c1`'s narration, and the test requires `c1` `unverified` after `resolve B --keep-current`.; **`resolve` reports a save that does not exist, for a file an earlier `resolve` recorded.** `docs/design/specs/recovery/v1.md:1171-1202`. The known bytes are this journal's two contents and what a path's `before` or `rejected` record names. Everything else is called "a program's save" and gets answer 3 unless it equals the owned file. A `conflict` record is left out, but it often names bytes that Autobook knows and nobody saved into.; **What `--dry-run` does with a question is not specified.** `docs/design/specs/recovery/v1.md:1063-1067`, `:1412-1419`. The text says that `--dry-run` "lists what it would do", and that a run with "a question to ask and no terminal" exits 4. It does not say whether a `--dry-run` asks.; **High if implemented as written** (*the previous content is overwritten or deleted on a conflict*; narrow timing). `docs/design/specs/recovery/v1.md:1017` (the restore), `:953` (M12b). A recovered **undo** can destroy the only copy of the entries it removed.. Deferred, not addressed here: 10 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-26

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 9 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
