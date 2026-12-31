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

Review #322, which completes the v1 automatic recovery and `autobook resolve` specification, including its decision table, command forms, crash points, and conformance cases.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm the archived-draft comparison and the affected-path prior-art check before sign-off. The brief records four previous attempts, and the target has a single synthetic base commit, so the review cannot establish what merged or closed work already decided. `brief.md:15`, `brief.md:50`, `docs/design/specs/recovery/v1.md:36` |
| C2 Reproduction (red pre-fix) | PASS | Stashing the patch exposed the two placeholder requirements on the folded #321 base. Restoring it brought back R7.1 and all six R8 subsections. `docs/design/specs/recovery/v1.md:825`, `docs/design/specs/recovery/v1.md:1027` |
| C3 Change | PASS | The patch modifies only the recovery specification. Its edits in R1–R6 connect the existing rules to R7/R8, including the distinction between an overwritten entry and one that was never published. `docs/design/specs/recovery/v1.md:261`, `docs/design/specs/recovery/v1.md:697` |
| C4 Verification (red→green) | NEEDS-HUMAN | Decide whether the specification evidence suffices for this slice. Local `nox` passed spelling and docs and the frozen full gate passed, while the verifier exited 77 because the conformance cases are prose. `gate-logs/C4-ci.log:126`, `gate-logs/C4-ci.log:157`, `gate-logs/C4-verify.log:10`, `docs/design/specs/recovery/v1.md:1347` |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Make the saved bytes at an existing displaced version durable before committing its conflict record. In RS24, the live-ledger sync and the sync of the new journal-side copy can both succeed while the separate save at `preimage_path` is still volatile. A power cut can then erase a save already reported as held. `docs/design/specs/recovery/v1.md:1074`, `docs/design/specs/recovery/v1.md:1097`, `docs/design/specs/recovery/v1.md:1650` |
| T1 Structure | PASS | The matrix contains M00 and all 24 unique hash/pre-image/journal combinations. M12a–j are present and every numbered row has a named conformance case. `docs/design/specs/recovery/v1.md:867`, `docs/design/specs/recovery/v1.md:926`, `docs/design/specs/recovery/v1.md:1435` |
| T2 Shape | PASS | The threat-model path check found no security-relevant implementation path changed. The new specification requires the existing journal-baseline protection and checked exchange back. `gate-logs/T2-threat-model.log:10`, `docs/design/architecture/14-threat-model.md:85`, `docs/design/specs/recovery/v1.md:961`, `docs/design/specs/recovery/v1.md:984` |
| T3 Runtime | N/A | This slice defines conformance cases for the future recovery commands. The target has no changed runtime or test module to exercise, and the collection gate skipped on that basis. `docs/design/specs/recovery/v1.md:1347`, `gate-logs/C4-testenv-collect.log:10` |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution gate runs its substantive audit at publish. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN [impl] | Make the written-journal fallback tests distinguish the prescribed outcomes from a generic exit-4 refusal. T09 needs to assert journal retention and the missing-path message, and T13 needs an observable exchange check because both paths have identical bytes. `docs/design/specs/recovery/v1.md:907`, `docs/design/specs/recovery/v1.md:914`, `docs/design/specs/recovery/v1.md:1553`, `docs/design/specs/recovery/v1.md:1586` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Approve the v1 choices for which files must be durable, how the command reports a displaced save, and when an undo releases matched rows. Those choices govern which decisions survive power loss, which versions users act on, and whether an unresolved match still blocks a dependent undo. `docs/design/specs/recovery/v1.md:1729`, `docs/design/specs/recovery/v1.md:1788`, `docs/design/specs/recovery/v1.md:1818` |

The restored target diff matched `patch.diff` byte for byte and passed `git diff --check`. Local `nox -s gate` ran real `nox` and `typos`. Spelling and docs passed, including six docs-check tests and 268 links with zero broken. The local package resolver could not obtain the lint, type, test, or build dependencies. The frozen CI run completed all eight sessions and recorded 3,520 passing tests and zero licence problems. This is a local toolchain caveat. `gate-logs/C4-ci.log:126`, `gate-logs/C4-ci.log:137`, `gate-logs/C4-ci.log:152`

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: spec-recovery-commands (#322)

All `path:line` references are to `docs/design/specs/recovery/v1.md` at `$PDCA_TARGET`, unless another file is named.

## Findings

- NEEDS-HUMAN [impl] — **T12j and RS42 require an outcome that R4 and R6 do not give, so the split rule for matches has no valid test** (`docs/design/specs/recovery/v1.md:1585`, `:1669`; rules at `:482-486`, `:658-661`, `:719-723`).
  - Setup: V with `c3`, H's narration changed, then `undo B`. T12j says "`c3`, whose entry the undo removed, and `m1` hold each other". Only one direction holds.
  - `m1` does hold `c3`: H as booked is in `c3`'s search.
  - `c3` holds `m1` only if an entry its hold covers "is S's match". H is hand-written, so `m1` names it by content hash. After the edit no entry has that identity.
  - The edited H may be a possible entry of `c3`, but it is not `m1`'s match. R6 itself says "Autobook cannot tell which entry the edited one is, and it does not try".
  - The counterpart route is closed too: both rows have the source account Checking, and a counterpart needs two different source accounts (`docs/design/specs/apply-in/v1.md:761-769`).
  - So the sets are {`c3`} and {`m1`}. By the text, recovery takes M12a: it commits, `c3` becomes `pending`, and `m1` stays `unverified`. T12j requires "unchanged, the journal kept", exit 4. RS42's first run has the same contradiction.
  - An implementation that follows R4 and R6 fails both tests. One that passes them has invented a hold. These are also the only tests of M12j and of the third test that brief criterion 7 asks for.
  - Possible repair without touching R1 to R6: use an H that carries an `autobook-id`, as RA1 does, and leave the ID on when its narration is edited. `m1`'s identity then still resolves, with another fingerprint, so `c3`'s lost entry can hold it.

- NEEDS-HUMAN [impl] — **M12h departs from 0005 without being listed as a departure** (`docs/design/specs/recovery/v1.md:940-942`; exception list at `:38-42`).
  - 0005 §10.6 says that after a failed exchange back Autobook "keeps every version it holds as a file beside the journal ... naming the files" (`docs/design/proposals/draft/0005-beancount-ledger.md:2564-2567`). The exit 4 row of §4.3 says the same of every displaced version.
  - R7 says that stopping "makes no copy" and leaves the previous content inside the journal's JSON until a `resolve`.
  - Failing case: the second variant of T12h-b (`:1581`), where another file replaces the pre-image just before the exchange back. The foreign file ends at the owned path and the new content at `preimage_path`. The previous content is then in no file, only as base64 in `journal.json`, and the message names two files of which neither is it.
  - The document says that any difference from 0005 is a mistake except three named decisions (21, 27, 10). This is none of them, and *Open questions* does not mention it (22 and 26 cover other points). Either write the file at that stop, or list the choice under "Chosen for v1, to confirm".

- NEEDS-HUMAN [impl] — **"Durable first" misses a newly created parent directory** (`docs/design/specs/recovery/v1.md:1074-1081`).
  - The list has each loaded file, the directory of each file, the directories where a pattern is matched, and the directories of files no longer loaded. It does not have the parent of a directory that is itself new.
  - Failing case: while the batch is stuck, the user moves an entry into the new file `hand/2026/moved.bean`, where both `hand/` and `2026/` are new, and includes it by that path. `resolve` syncs the file, `hand/2026/` and the main file's directory, but not `hand/`, which holds the name `2026`.
  - `fsync` of a file or directory does not by itself guarantee the entry that names it in its parent. After a power loss the ledger can lack the file while the row is `applied` and the journal is gone, which is what criterion 2 is meant to exclude.
  - DT5 to DT7a (`:1616-1619`) would not show it: they check only "their directories". Extending the rule to every directory from the file up to the main file's directory would close it.

## The evidence

- **There is no executable red→green proof, and none is claimed.** `C4-verify` is exit 77 because the patch changes one document. That is not a refutation. The `C4-ci` pass covers formatting, links and spelling, and says nothing about whether the decision table and its tests agree. The first finding is a contradiction that the green gate cannot see.
- **The "red" side holds by reading:** the diff removes the one-sentence placeholders of R7 and R8, and no reference to #322 is left in the file. I re-ran `docs/tools/lint_docs.py` and `docs_links.py`: both clean.
- **Not checked:** criterion 1's `diff` against the archived draft and criterion 10's checks are in `build-notes.md`, which is withheld from this review.

## Attempted, could not refute

- **Coverage (criterion 9):** M01 to M24 are all present and match the 3 × 4 × 2 combinations. All 211 test IDs are unique, and each is mapped by name or by a stated group such as `T12b-*`.
- **M09, M11, M13, M15 (criterion 6):** T09, T11, T13 and T15 reach the states they name, and their outcomes follow the *published* rows.
- **Rows left out (criterion 4):** T12a-left agrees with apply-in R7 and R12 for `k1`, `h1`, `e1`, `g1` and `q1`.
- **Undo results (criteria 5 and 7):** RS30, RS41, T12a-match, T12a-undo and T12a-kept follow from R7.1 and R8.2. In RS41 and T12a-match `m1` is alone in its set, as they say.
- **Counting entries put back:** RS16, RS23 and RS27 to RS29 agree with the `rendered_count` and `removed_count` rules.
- **Versions named (criterion 3):** RS24, RS39 and RS40 agree with the four cases in which a version holds no save.
- **Crash points:** KP1 to KP6 agree with R8.5 and R8.6.

The three decisions of criteria 2, 3 and 7 still need approval at sign-off. The brief already raises that, so it is not repeated as a finding.

<!-- pdca:leaf-complete -->

### Advisory — security-review

**Inputs touched:** the diff changes one design document and no code. It specifies how recovery and `resolve` treat three untrusted inputs: counterparty text (payee, narration) that is printed; saves by the ledger's other writers (owned file, pre-image, other included files); and crash or power-loss points. Findings are against the design, as the threat model's *Known gaps* allows while the writer is not built.

## Findings

- NEEDS-HUMAN [impl] — **Medium** (my placing: the scale has no exact entry). `docs/design/specs/recovery/v1.md:1113`: `resolve` can tell the user that a version holds no save the ledger lacks when it does.
  - **Input, and who controls it:** a stale save of the owned file by an editor or Fava. No attacker is needed.
  - **What goes wrong:** the *Naming them* rule says "holds none" for any file whose bytes equal the journal's `previous_content` (also for a path recorded `before` that still has its recorded hash). That shows only that Autobook knew the version, not that the ledger now contains it. The user is told the file is safe to ignore, and it may be the only copy of their bookings. This also contradicts open question 27 (`v1.md:1818`), which says that where `resolve` cannot tell, it reports such a save, and it misses the brief's criterion 3.
  - **Concrete case:** an editor opens the owned file. The user then adds a hand-written entry E to it through Fava. `apply` of J runs and is killed at K4, so `previous_content` holds E. The editor saves its old buffer, without E, over the owned file. `resolve B --keep-current` names the previous content as "holding none", although the ledger has lost E. The same happens under `--dry-run`, and for an undo.
  - **Test gap:** RS24 and RS39 (`v1.md:1650`, `v1.md:1666`) assert "holding none" only where the live file still contains the previous content.
  - **Fix:** say "none" for `previous_content` or a `before` file only where the owned file is shown to contain it. Otherwise name it as the content before the batch, which the ledger may lack. Add the case above as a test.

- NEEDS-HUMAN [impl] — **High** (*personal data reaches a log*). `docs/design/specs/recovery/v1.md:838` and `v1.md:1565`: automatic recovery may print payees and narrations, and nothing keeps them off standard error.
  - **Input, and who controls it:** the narration of an entry, taken from a bank memo that a counterparty wrote.
  - **What goes wrong:** R7 puts recovery's messages under *Text that is shown* (`v1.md:1152`), which only escapes characters. T12a-match requires the narration to appear in the output of `apply --from F`, since it wants the ESC and U+202E "shown as an escape". A driver runs `apply` and may capture its output, unlike the attended `resolve`. The sibling specifications forbid this: `docs/design/specs/apply-in/v1.md:1209` says a message must not repeat a value, "since a payee, a narration or an amount would then reach a log", and the review-file specification (`docs/design/specs/review-file/v1.md:1829`) keeps memos, names, accounts and amounts off standard error.
  - **Concrete case:** T12a-match with the synthetic narration `Praxis Dr. Muster`. The re-run of `apply` lists `m1` with that text, and a driver that logs standard error stores it.
  - **Fix:** have automatic recovery name rows by proposal ID, with fixed reasons and paths, and state that no payee, narration, account or amount goes to standard error. If a listing must show the text, say on which stream. Assert it in T12a-match and in an M12b test. Keep the escaping rule for whatever is still shown.

## Checked, no finding

- **Approval and validation:** M12 validates against the journal's baseline. An undo uses its own checks and never marks a row applied. A committed operation (M00) is only cleaned up. A failed check fails the whole batch (exit 6), except in the attended `resolve`.
- **Saved versions:** M01 to M24 against 0005 §10.4 and §10.6. No row deletes a version or restores over an owned file that has neither hash. Every exchange back looks at both paths first (device and inode for the pre-image) and is checked afterwards. Symbolic links and FIFOs are covered by T08-link, T16d, BT6, BT7 and RS36.
- **Tampered journal:** `scratch_path` is removed only after the journal's shape and `store_id` have been checked, so it cannot name another file (BT2). The message repeats no journal value (BT8).
- **Privacy of files:** the copy of `previous_content` is created `0600`, never widened, and kept in the state directory (KP5).
- **Double booking:** `resolve` repeats the duplicate searches of a create (RS11, RS12, RS34). An edited or lost match keeps its claim after an undo (RS41, T12a-match). Relinquished entries are never removed (T12a-kept, RS18).
- **Terminal forgery in `resolve`:** control, format and separator characters are escaped, and long text is broken by Autobook with a mark on each piece (RS26a, RS26b).
- **Already listed in *Open questions*, so not raised:** a save not yet on disk at step 1, an unreadable journal with no command to clear it, and SQLite's durability settings. The three decisions beyond 0005 are already set for sign-off by the brief. The first finding is about the wording of one of them, not about whether to take it.

This was a reading of the text. No test was run, since the patch ships none and the writer does not exist yet. `C4-verify` is unverifiable for the same reason.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Confirm the archived-draft comparison and the affected-path prior-art check before sign-off. The brief records four previous attempts, and the target has a single synthetic base commit, so the review cannot establish what merged or closed work already decided. `brief.md:15`, `brief.md:50`, `docs/design/specs/recovery/v1.md:36`
- [ ] C4 Verification (red→green) — Decide whether the specification evidence suffices for this slice. Local `nox` passed spelling and docs and the frozen full gate passed, while the verifier exited 77 because the conformance cases are prose. `gate-logs/C4-ci.log:126`, `gate-logs/C4-ci.log:157`, `gate-logs/C4-verify.log:10`, `docs/design/specs/recovery/v1.md:1347`
- [ ] C5 Causal adequacy — Make the saved bytes at an existing displaced version durable before committing its conflict record. In RS24, the live-ledger sync and the sync of the new journal-side copy can both succeed while the separate save at `preimage_path` is still volatile. A power cut can then erase a save already reported as held. `docs/design/specs/recovery/v1.md:1074`, `docs/design/specs/recovery/v1.md:1097`, `docs/design/specs/recovery/v1.md:1650`
- [ ] T5 Judgment — Make the written-journal fallback tests distinguish the prescribed outcomes from a generic exit-4 refusal. T09 needs to assert journal retention and the missing-path message, and T13 needs an observable exchange check because both paths have identical bytes. `docs/design/specs/recovery/v1.md:907`, `docs/design/specs/recovery/v1.md:914`, `docs/design/specs/recovery/v1.md:1553`, `docs/design/specs/recovery/v1.md:1586`
- [ ] Validation — fitness-to-purpose — Approve the v1 choices for which files must be durable, how the command reports a displaced save, and when an undo releases matched rows. Those choices govern which decisions survive power loss, which versions users act on, and whether an unresolved match still blocks a dependent undo. `docs/design/specs/recovery/v1.md:1729`, `docs/design/specs/recovery/v1.md:1788`, `docs/design/specs/recovery/v1.md:1818`
- [ ] **T12j and RS42 require an outcome that R4 and R6 do not give, so the split rule for matches has no valid test** (`docs/design/specs/recovery/v1.md:1585`, `:1669`; rules at `:482-486`, `:658-661`, `:719-723`).
- [ ] **M12h departs from 0005 without being listed as a departure** (`docs/design/specs/recovery/v1.md:940-942`; exception list at `:38-42`).
- [ ] **"Durable first" misses a newly created parent directory** (`docs/design/specs/recovery/v1.md:1074-1081`).
- [ ] **Medium** (my placing: the scale has no exact entry). `docs/design/specs/recovery/v1.md:1113`: `resolve` can tell the user that a version holds no save the ledger lacks when it does.
- [ ] **High** (*personal data reaches a log*). `docs/design/specs/recovery/v1.md:838` and `v1.md:1565`: automatic recovery may print payees and narrations, and nothing keeps them off standard error.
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
- Iteration delta (if iterating): Auto-iterate (round 1): rebuilding for the implementation-level findings — C4 Verification (red→green) — Decide whether the specification evidence suffices for this slice. Local `nox` passed spelling and docs and the frozen full gate passed, while the verifier exited 77 because the conformance cases are prose. `gate-logs/C4-ci.log:126`, `gate-logs/C4-ci.log:157`, `gate-logs/C4-verify.log:10`, `docs/design/specs/recovery/v1.md:1347`; C5 Causal adequacy — Make the saved bytes at an existing displaced version durable before committing its conflict record. In RS24, the live-ledger sync and the sync of the new journal-side copy can both succeed while the separate save at `preimage_path` is still volatile. A power cut can then erase a save already reported as held. `docs/design/specs/recovery/v1.md:1074`, `docs/design/specs/recovery/v1.md:1097`, `docs/design/specs/recovery/v1.md:1650`; T5 Judgment — Make the written-journal fallback tests distinguish the prescribed outcomes from a generic exit-4 refusal. T09 needs to assert journal retention and the missing-path message, and T13 needs an observable exchange check because both paths have identical bytes. `docs/design/specs/recovery/v1.md:907`, `docs/design/specs/recovery/v1.md:914`, `docs/design/specs/recovery/v1.md:1553`, `docs/design/specs/recovery/v1.md:1586`; **T12j and RS42 require an outcome that R4 and R6 do not give, so the split rule for matches has no valid test** (`docs/design/specs/recovery/v1.md:1585`, `:1669`; rules at `:482-486`, `:658-661`, `:719-723`).; **M12h departs from 0005 without being listed as a departure** (`docs/design/specs/recovery/v1.md:940-942`; exception list at `:38-42`).; **"Durable first" misses a newly created parent directory** (`docs/design/specs/recovery/v1.md:1074-1081`).; **Medium** (my placing: the scale has no exact entry). `docs/design/specs/recovery/v1.md:1113`: `resolve` can tell the user that a version holds no save the ledger lacks when it does.; **High** (*personal data reaches a log*). `docs/design/specs/recovery/v1.md:838` and `v1.md:1565`: automatic recovery may print payees and narrations, and nothing keeps them off standard error.. Deferred, not addressed here: 10 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-26

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 9 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
