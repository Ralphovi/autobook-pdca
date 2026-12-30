# Result — issue 302 / spec-recovery

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: There is no specification of what survives an interrupted batch and how it is resolved. 0005 §10.4 (`0005:2409-2416`) lists what "the recovery specification must settle", and the review-file specification waits for three of the answers (its open questions 35, 36 and 52). Without them the writer (#38) would have to invent rules for which rows a crash or an edit may release.
- Success criterion: `docs/design/specs/recovery/v1.md` exists, `status: draft`, with the draft's R1 to R8 and these corrections, and the specs index lists it:
  1. **Holds (R4, R6).** A row's own entry that resolves uniquely never lets another row's lost entry hold that row (`0005:3734-3738`). A test has the two rows in different source accounts and batches.
  2. **Width of a lost match (open question 6)** and **3. matched rows in an undo (open question 10)** say what the human decided (*Open questions*).
  4. **Durability (R8).** Before `resolve` commits, every ledger file its decision depends on is durable, not only the owned file. A test shows it for RS13's edit of `hand.bean`.
  5. **Versions (R8).** `resolve` names every version it records, and says when one holds a save the ledger does not contain, with `--dry-run` and for an undo too. RS24 asserts it.
  6. **Rows left out (R7.1).** Recovery follows `apply-in` R7 and R12 for each kind: a row queued for "the entry has an identical copy" keeps its status, match, claim and revision, and `match_changed` is named. Tests cover both.
  7. **An undo (R7.1, R8.2)** clears `applied_hash` with `applied_entry`; T12a-undo checks it.
  8. **M09, M11, M13 and M15** each have a test of the fallback the table requires.
  9. The rule for showing text from the ledger (R8, *Text that is shown*) binds recovery's messages too.
  10. `nox -s gate` passes on a tree in which both files are in the Git index.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: Recovery, `autobook resolve` and what they read, for v1 cash rows and S1 trade creates. / out of scope: S2 trade groups; the fields of `apply-in` and how apply queues a row (#301); code (#38, #39); any edit to 0005, to `apply-in` or to the review-file specification. What an answer changes there goes into `build-notes.md` as a follow-up to file.

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: new-feature
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — N/A — close disposition (no patch to verify)
- C3 Change: none — patch.diff
- C4 Verification (red→green): none — N/A — close disposition (no patch to verify)
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — N/A — close disposition (no patch to verify)
- T2 Shape: none — N/A — close disposition (no patch to verify)
- T3 Runtime: none — N/A — close disposition (no patch to verify)
- T4 Contribution: none — N/A — close disposition (no patch to verify)
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

# Advisory review — SKIPPED (close disposition)

The reviewer leaf was skipped: this bundle's Plan concluded a close / no-fix disposition (split), so there is no patch to review.

- NEEDS-HUMAN — Confirm the close disposition 'split' (no patch was built). Override to a fix path (iterate-to-Do) if the close is wrong.


## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] Confirm the close disposition 'split' (no patch was built). Override to a fix path (iterate-to-Do) if the close is wrong.
- [x] C1 Spec — Confirm prior art by both affected paths before adopting this contract. The brief records a code-state check and issue discussion, while the review clone exposes one snapshot and no closed or rejected work (`brief.md:44`, `brief.md:49`, `docs/design/specs/README.md:23`).
- [x] `C4-ci` is red (`overall: fail`), but the cause is how the gate was run, not the patch. The log's only error is `docs/design/specs/README.md:23: broken link: recovery/v1.md`. `.github/docs-check/docs_links.py` resolves links against `git ls-files`, and the driver left the new file untracked. I reproduced the error in the target. I then applied `patch.diff` with `git apply --index` in a scratch clone: `docs_links` found 260 links and 0 broken, and `adr_index.py`, which the failed session never reached, found 0 problems. The builder cannot fix this by editing the document. Re-run the gate with the file tracked before sign-off. I did not re-run the rest of `nox -s gate`; the frozen log shows its other sessions green.
- [x] `docs/design/specs/recovery/v1.md:395`: a reapproval can approve one account while Autobook marks an entry in another account as validated. After a changed memo the row is proposed again, and RA3 (`rec:840`) requires `c1` to become `applied` "with the booked destination, also where the new proposal names another". So the user types `a` on a row that shows account X, and Autobook validates an entry booked to Y. 0005 says `resolve` "validates the existing entry **against the new approval**" (`0005:3495-3497`), and `AGENTS.md` ties an approval to exactly the account shown. The brief leaves "which destination then governs" to this specification, but the choice is not in the *Chosen for v1, to confirm* list (`rec:919-945`), and nothing requires the review or `resolve` to show the difference. Decide between failing the row when the approved and booked destinations differ, and keeping the rule with a requirement to show the booked destination.
- [x] **High**, `docs/design/specs/recovery/v1.md:715` (with `:491`, and open question 10 at `:940`): **an undo releases the hard hold of an `unverified` match without resolving its conflict.**
- [x] **High if it happens, normally caught later**, `docs/design/specs/recovery/v1.md:676` (with `:685`): **`resolve` can mark a create `applied` beside a hand-booked duplicate without mentioning it.**
- [x] **Criterion 6 misses a state: the entry was never in the kept file.** The brief fixes "three states of the row's own entry", and all three assume an entry that was written or matched. 0005 has reachable paths where a create was never kept. With the *before* hash and foreign content at the pre-image path, recovery "keeps the journal and the file, and exits with code 4 for the user to resolve" (0005 `:2324-2328`). With the *after* hash and a foreign save at that path, it exchanges back and exits 4 (`:2333-2338`). The only way to clear that journal is `resolve --keep-current` (`:2361-2363`), and there "a row that does not pass becomes `unverified`: its entry is present but not validated" (`:2375-2376`). That is false for such a create. Read literally, a row whose entry was never booked becomes a hard hold that makes "every possible counterpart" wait. Criterion 8 ("which status each row gets") does not name the case either. **Revise:** add "never in the kept file" to criterion 6, with its footprint and test. Say whether the evidence can tell it from "deleted or ID removed", and have criterion 8 state the row's status.
- [x] **The falsifiability check contradicts the source it cites.** The brief says that with the *after* hash "any other content leads to an exchange back and exit 4 (`:2333-2347`)". In that same passage, if the live file's metadata changed, "Autobook does not exchange, keeps every file and the journal, and exits with code 4" (0005 `:2338-2343`). The converse half is also incomplete: the previous *content* with changed mode, owner, group or ACL is exchanged back and does not go to steps 6 and 7 (`:2333-2338`). A reviewer using this line as the oracle would fail a correct table, or pass one that exchanges over a user's permission change. **Revise:** condition both halves on the metadata, as criterion 7's branches already do.
- [x] **Criterion 5 does not protect what criterion 2 and G1 need.** It asks only how a reapproval "replaces its evidence, and which destination then governs". RF question 35 needs more: that neither the evidence list nor the replacement "drops that claim or those accounts before `resolve` validates the row or it is `rejected`" (RF `:2776-2788`). A specification could meet criterion 5 by replacing all the evidence and still lose the posted-to accounts. Criterion 5 also omits the state before the reapproval: a changed memo invalidates the old approval of an `unverified` row (0005 `:3493-3497`), and nothing says what `resolve` does with a row that has no valid approval. **Revise:** require a list of which evidence fields a reapproval replaces and which survive it (at least the claim and the original accounts), and the result of `resolve` on an invalidated, not yet reapproved row.
- [x] **Criterion 4 does not name the cases it must answer, and criterion 8 leaves out that rejection is group-aware.** "The cases the review-file specification refuses today" are three separate ones in G1: a hold in one direction only, a link through an edited or unlocatable entry, and rows that hold each other from different batches (RF `:899-906`). The last is the hard one, because `resolve` takes one batch's journal (RF question 36, `:2790-2822`). An answer that skips it could still claim to meet criterion 4. G1 also asks whether rejecting one row releases the link while the other stays `unverified`. Criterion 8 lists `resolve --reject ID` for a single ID and cites only `:2379-2382`, while 0005 calls the same rejection "**group-aware**" (`:1766-1773`). **Revise:** list the three cases and the release question in criterion 4, and require criterion 8 to say which rows `--reject ID` takes.
- [x] **"At least one graduation test per requirement" is too weak for criterion 7.** Criterion 7 is one requirement with a committed row, 24 combinations, and branches for metadata, check result and operation. One test for the whole table would satisfy criterion 9, so most outcomes that decide whether a user's save is kept could go untested. Counting rows shows coverage of the table, not of the tests. 0005's own graduation list already has several separate crash cases (`:4046-4052`, `:4104`, `:4117`). **Revise:** require a test for each reachable table row and branch with a distinct outcome, and one for each `resolve` crash point in criterion 8.
- [x] **The staging gap is wider than the one the brief names.** Criterion 2 must say *where* the evidence is kept, but *Scope* names only the `preimages.kind = conflict` mismatch as a schema follow-up. For retained evidence, 0005's schema offers only `reviews.baselines`, "kept on the row while it is unverified, for resolve retries" (`:2776-2785`). The `proposals` columns in 0005 (`:2701-2735`) and in `src/autobook/staging.py:169-193` have no field for the journal's check inputs or the accounts the entry posted to. Do will have to invent a storage place or leave "where" vague. **Revise:** say that the storage for this evidence is also a gap to list under *Open questions* and in `build-notes.md` for #38, and whether v1 fixes columns or only the logical fields.
- [x] **The scope is larger than the goal states.** The goal and the opening of the success criterion promise to settle "each point of that list" (0005 `:2396-2403`). Criterion 7 (the full automatic-recovery table) and most of criterion 8 (`autobook resolve` as a command) are not on it: 0005 already writes those rules out at `:2298-2394` and `:2405-2410`. The three answers RF waits for (questions 35, 36 and 52) come from criteria 2, 4, 5 and 6. The brief rates itself "high" difficulty, and the table and command are the largest review surface in it. **Decide:** either split criteria 7 and 8 into a second bundle, or keep them and state in the goal that the specification also restates 0005's recovery rules, and which text governs if the two differ.
- [x] **The tracker match could not be checked.** This review received `brief.md` and `dependency-state.json`, but no `notes.json` and no `sources/`. So nothing here confirms that the brief matches issue #302, that no comment there was ignored, or the statement "Widened on 2026-12-24 at the human's request". The human should compare the brief with the #302 thread at sign-off.
- [x] C1 Spec — Confirm prior art by both affected paths before adopting the contract. The brief establishes that journal writing is unbuilt, and the supplied one-commit history cannot establish what merged or closed work already decided (`brief.md:44`, `docs/design/architecture/05-building-block-view.md:2191`).
- [x] `docs/design/specs/recovery/v1.md:423-429` (with `:966`, `:1108-1111`): **after an invalidated approval, the user can approve one account and have another recorded as validated.** **Failing case:** `c1` was booked to Groceries; a changed memo invalidates it and the new proposal is Health; the user marks `a` on the line showing Health; `resolve` marks `c1` `applied` with Groceries. RA3 requires exactly this. `0005:3494-3497` says `resolve` "validates the existing entry against the new approval", and `AGENTS.md` allows only "exactly the account ... shown there". RA3's setup also conflicts with the review-file specification: `ai:307-309` says the approved columns are cleared on invalidation, and `rf:783` accepts a `create` on an `unverified` row only "with the stored destination", otherwise exit 5 (`rf:832`). So RA3's `decide` would be refused, and the row could then end only by rejection. Open question 13 names the choice but neither conflict. Decide whether such a row fails, or whether the review must show the booked account.
- [x] `docs/design/specs/README.md:23`: **the red C4 gate is not a defect of this patch, and another rebuild will not turn it green.** `docs_links.py` reads only tracked files (`git ls-files`), and the gate ran with `recovery/v1.md` untracked. I ran it on a copy of the target: 1 broken link as it stands, 0 broken of 262 links once both files are in the index. `typos` on both files and `lint_docs.py` pass too. The builder cannot fix this from the patch; the harness has to add new files to the index before the gate. Attempt 2 also failed `tests/test_review_file.py:1057`, on a socket traceback in captured stderr. Attempt 1 passed that test with the same patch, and the patch changes no code, so it looks like a flaky test. I did not re-run the full gate.
- [x] external dependency: gate worktree that tracks the files a patch adds (pdca-harness#1119) — C4-ci cannot go green in Check for this patch: `docs_links.py` reads `git ls-files`, and the driver applies `patch.diff` without tracking the new file, so `README.md:23` is reported as a broken link
- [x] C3 Change — Confirm that the two affected paths have no superseding or rejected recovery design in merged history — the disposable target has one base commit and the path-specific GitHub results did not provide complete file history (`docs/design/specs/README.md:23`, `docs/design/specs/recovery/v1.md:7`).
- [x] `rec:910-912`: **an undo that never reached the ledger still undoes its matched rows.** 0005 sends a matched row through the staging-only undo "whenever the **created part of the undo is accepted**" (`0005:2391-2392`). This document says "whenever the operation is committed". **Case:** `undo B` killed at K3, a save into the pre-image (M08), `resolve B --keep-current`. Both created entries are still there and keep `applied`, yet `m1` goes to `pending` and loses its claim. *Open questions* 10 asks to confirm the rule but does not name this case, and RS4 (`rec:1161`) has no counterpart for an undo. By `rec:38` 0005 governs, so its meaning needs a decision.
- [x] `rec:548-574`, `rec:1264-1266`: **one lost entry can stop most matching in the whole store at apply.** Every entry of the ledger is "possible" unless ruled out, and every match to a possible entry waits. `apply` cannot use the file rule, since `apply-in` carries no `files`. So after the user deletes one entry of an `unverified` row, a match in any account, currency or period to a hand-written entry is queued until that row is decided. Only an entry that a validated claim of the lost row's own account names escapes. `ai` limits this today to the same fingerprint or the same amount, and adds "Nothing else waits" (*A lost entry* in its R6). The breadth is safe and is disclosed, but whether it is usable, and which specification holds until `ai` changes, is a scope decision. FP2 and FP3 cannot pass on an implementation of W23 as `ai` has it now.

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass; no gating row passed.
- Unproven / needs manual run: anything flagged in §6.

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
- (empty is the common case)
- Close #302 once #326 and #328 merge; neither PR closes it.
