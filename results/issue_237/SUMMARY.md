# Result — issue 237 / refused-file-system-says-where-to-save

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: `autobook decide` and `autobook rules accept` believe a file handed back only on tmpfs, ext2/3/4, xfs or btrfs (`src/autobook/pipeline/handback.py:34`). On any other file system, every file is refused with "its file system is not tmpfs, ext2, ext3, ext4, xfs or btrfs" (`handback.py:203-204`), and nothing says what to do about it. A user whose home is on such a file system (for example ZFS with `acltype=posixacl`, f2fs or bcachefs), or who works in a container on overlayfs, gets this for every file saved there, provided that the file system answers the ACL read. That read comes first (`handback.py:189-204`): a file system that reports no ACLs, as a ZFS dataset without `acltype` is expected to (not tried), gets the refusal next to it, which has given that advice since #235 (`:194-200`).
- Success criterion: In `tests/test_review_file_privacy.py`, through the injected type lookup:
  1. For every refused type, `decide` exits 5, records nothing and never parses the file (as today). The reason still starts with "its file system is not", names all six accepted types, and now also says to save the file on one of them, with `$XDG_RUNTIME_DIR` as an example and only under the condition that it is on one. The type that was found (`zfs`, `fuse.sshfs`, …) appears nowhere in what is written to standard error; the test asserts this for every refused type.
  2. The refused types tested include `zfs`, `overlay`, `f2fs`, `bcachefs` and `ecryptfs`, besides those listed today.
  3. `rules accept` gives the same advice for a refused type: exit 5, "the candidate file is refused", nothing recorded, and the words "review file" nowhere in the message.
  4. The accepted types are unchanged: the existing test over `ACCEPTED_TYPES` passes unedited, and that list still holds exactly the six.
  5. The advice about ACLs ("does not report ACLs") does not appear in this refusal.
  6. Read by the reviewer, not tested: chapter 6 §6.1 says, next to the list it already gives (`docs/design/architecture/06-runtime-view.md:64-67`), that the list is closed on purpose, and why. It makes this claim and no stronger one: *saving the file is the approval, so a type is accepted only once it is established that the mode and the ACL describe its permissions; a type that is not on the list is refused, which does not mean that it is known to be unsafe.* It does not say that ZFS, f2fs, bcachefs or any other refused type has unreliable permissions, and does not say that every file on ZFS gets this refusal.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: What the refusal of an unaccepted file-system type tells the user, for both commands that take a file back, and one or two sentences in ch.6 §6.1 on why the list is closed. / out of scope: the list itself, any other refusal's wording or exit code, the order of the checks, proposal 0005 §12 (it already says that any other type is refused, `0005-beancount-ledger.md:3084-3089`), ch.5, the `review-file --help` text (it already names the list and says what to do, `src/autobook/cli.py:133-146`), #288 and #289.

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: likely-fix
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (11 of 79 failed), green with it
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — security-relevant paths touched and the threat model updated: src/autobook/pipeline/handback.py
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review of issue #237, which makes `autobook decide` and `autobook rules accept` explain where to save a file refused because of its file-system type.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The approved scope gives users a way to retry within the existing six-type approval policy, with a conditional runtime-directory example and distinct ACL guidance. `brief.md:8`, `brief.md:28`, `src/autobook/pipeline/handback.py:34` |
| C2 Reproduction (red pre-fix) | PASS | With the production hunk stashed, all ten `decide` cases and the `rules accept` case refused as expected and failed on the missing save advice. The other 68 passed. `tests/test_review_file_privacy.py:359`, `gate-logs/C4-verify.log:315` |
| C3 Change | PASS | The refusal keeps the six accepted types and the separate ACL diagnosis. The architecture text explains the evidence required for acceptance, so readers can distinguish a policy refusal from an established permission problem. `src/autobook/pipeline/handback.py:189`, `src/autobook/pipeline/handback.py:203`, `docs/design/architecture/06-runtime-view.md:66` |
| C4 Verification (red→green) | PASS | Restoring the production hunk made all 79 focused tests pass. The independent re-run agrees with the frozen verification, and the CI and test-environment logs show completed validation. `tests/test_review_file_privacy.py:386`, `gate-logs/C4-verify.log:317`, `gate-logs/C4-ci.log:148`, `gate-logs/C4-testenv-collect.log:41` |
| C5 Causal adequacy | PASS | The missing next step originated in the shared refusal itself. The base and patched production ASTs match after normalizing that message, so both commands get the guidance at the original decision point. `src/autobook/pipeline/handback.py:203`, `src/autobook/cli.py:550`, `src/autobook/cli.py:624` |
| T1 Structure | PASS | Both commands use the same hand-back check, so the advice has one source and each command keeps its own file label. `src/autobook/cli.py:550`, `src/autobook/cli.py:624` |
| T2 Shape | PASS | The threat model now covers the user-facing advice and why stderr omits the detected file-system name. The touch check independently records the security-sensitive path and its documentation update. `.oss-scanner/threat_model.md:599`, `gate-logs/T2-threat-model.log:10` |
| T3 Runtime | PASS | Both exercised CLI paths returned exit 5 with conditional save advice and their respective file labels. The focused tests also verified the refusal's staging, parsing and output guarantees and all six accepted types. `tests/test_review_file_privacy.py:113`, `tests/test_review_file_privacy.py:218`, `tests/test_review_file_privacy.py:377` |
| T4 Contribution | N/A | Contribution artifacts are intentionally drafted after Check. The gate runs its substantive audit at publish. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN | Resolve any overlap with closed or rejected work on the touched paths — the brief records the three original path searches, and the single-commit target cannot corroborate closed or rejected coverage or the newly touched threat-model path. `brief.md:25`, `.oss-scanner/threat_model.md:599` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether users whose home and runtime directories are both on refused file systems can identify a usable save location from the message and documented fallback — their approvals remain blocked until they can save the file on an accepted volume. `src/autobook/pipeline/handback.py:205`, `docs/design/architecture/06-runtime-view.md:70` |

The target's synthetic base records the brief's commit `3e75efa`, and the restored patch passed `git diff --check` and a reverse-apply check. The focused CLI re-run used Python 3.13 with cached Beancount 3.2.3. Direct calls with an injected `zfs` type and a private synthetic file showed the same advice on stderr from both commands, each with its own prefix and exit 5. The lookup injection exercises the branch specified in the brief, which lists no external dependencies. `brief.md:15`, `brief.md:22`

The independent docs validators, spelling checker, and formatting and lint checks on both Python files passed. The local collection found 3,208 tests and reported the optional Fava module skip. The frozen CI log records 3,196 passed on Python 3.14, including Fava, and success for formatting, lint, types, licences, spelling and docs. The Docker socket was inaccessible to the reviewer. The frozen test-environment log reports a worktree image build and 3,208 tests collected successfully in that environment. `gate-logs/C4-ci.log:52`, `gate-logs/C4-ci.log:118`, `gate-logs/C4-ci.log:148`, `gate-logs/C4-testenv-collect.log:10`, `gate-logs/C4-testenv-collect.log:41`

The brief records the by-path history results for `handback.py`, its test and architecture chapter 6, including PRs #241, #280, #283 and #284. The supplied target has one synthetic commit and no remote, which limits independent prior-art confirmation. `brief.md:25`

The broader local suite passed 3,075 tests. All 118 unsuccessful outcomes were in `tests/test_paperless.py`, where the sandbox denies loopback sockets. A direct socket check returned the same permission error. The frozen CI run passed that module. `tests/test_paperless.py:116`, `tests/test_paperless.py:788`, `gate-logs/C4-ci.log:89`

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — issue 237

**Verdict: could not refute the fix.** I found no concrete failing case. One item needs a human decision; it concerns scope, not a defect.

## For the human

- NEEDS-HUMAN [human] — `.oss-scanner/threat_model.md:599`: the patch edits the threat model, although the brief says "No edit is needed" and expected `T2-threat-model` to report exit 77. The edit came from the round-1 carry-forward, whose finding was itself worded "Decide at sign-off". The new text matches the code (`src/autobook/pipeline/handback.py:203-208`) and changes no guarantee. The T2 row's "pass" shows only that both files were touched, not that the edit was wanted. Keep it or drop it.

## Refutation attempts that failed

- **Red→green evidence** (`tests/test_review_file_privacy.py:387`, `:396`): I re-ran it on a copy of the target, in a fresh venv. With the production hunk reverted, 11 tests fail, all on the missing "save it on one of them"; the output is today's bare message. None fails on an import or setup error. With the fix, the whole file passes, as does `tests/test_review_loop.py`. This matches `gate-logs/C4-verify.log`.
- **Production path**: the tests replace only `handback.filesystem_type`, then run the real `decide` and `rules accept` commands and check exit code, standard error and recorded state. The refusal is not mocked away.
- **Weak assertions**: I changed the production code four ways, and each turned tests red: showing the found type (11 fail), dropping the `$XDG_RUNTIME_DIR` condition (11), writing "review file" in the reason (1), and accepting `zfs` (2).
- **"Exactly the six" (criterion 4)** (`src/autobook/pipeline/handback.py:34`): the set is unchanged, so the criterion holds. It holds by reading, not by test: adding an untested type (`nilfs2`) leaves the file green. That gap predates this patch, so I do not ask for a change.
- **Wrong advice** (`src/autobook/pipeline/handback.py:203-208`): the ACL check still runs first, so a file system without ACLs keeps its own message. The `$XDG_RUNTIME_DIR` example is conditional, so it stays true where that directory is on a refused type. The reason says "it", which reads correctly after the `rules accept` prefix (`src/autobook/cli.py:626-630`).
- **Chapter 6 over-claiming (criterion 6)** (`docs/design/architecture/06-runtime-view.md:66-70`): it makes the claim the brief allows and no stronger one. It names no refused file system as unreliable.

## Not checked

- The refusal on a real unaccepted mount. I tried a private overlayfs mount, but this session's permission rules denied the command, and I did not pursue it. The type lookup (`src/autobook/pipeline/handback.py:90`) is not changed by this patch, and the brief settles on injected types, so this does not weaken the verdict.
- The full `nox` gate. I relied on `gate-logs/C4-ci.log`, which reports all sessions successful.

<!-- pdca:leaf-complete -->

### Advisory — security-review

Attacker-reachable inputs this diff touches: the handed-back review file and rule candidate file (only the refusal path for an unaccepted file-system type), and the file-system type name from `/proc/self/mountinfo`, part of which whoever mounted a FUSE file system chooses.

**No security finding.**

What I checked:

- `src/autobook/pipeline/handback.py:203-209`: the new refusal is a plain string literal. The type found, the path and the file content are not interpolated, and `$XDG_RUNTIME_DIR` is printed literally, not expanded. A mounter-chosen `fuse.<subtype>` therefore cannot reach standard error through `decide` or through `rules accept` (`src/autobook/cli.py:626-630`).
- `src/autobook/pipeline/handback.py:180-210`: the accepted list, the condition and the order of the owner, mode, ACL and type checks are unchanged. No file that was refused before is now accepted, and the refusal still comes before the file is read or parsed.
- `tests/test_review_file_privacy.py:395-414`: the tests cover the refusing side. Every refused type asserts that the found name is absent, and the shared helper asserts exit 5, "nothing was recorded" and an unchanged world digest for `rules accept`. The frozen `gate-logs/C4-verify.log` shows 11 failures without the production change and a pass with it. I did not re-run the tests.
- `.oss-scanner/threat_model.md:599-601`: this patch edits the rubric itself. The added sentence matches the code, and the reworded `ENOENT`/`ENOTDIR`/`ENAMETOOLONG` exception says what it said before. No property or severity level is weakened.
- `docs/design/architecture/06-runtime-view.md:65-72`: the added sentences do not advise relaxing any permission or using an unaccepted type. The existing warning against putting the file directly in `/tmp` or `/dev/shm` is still there.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] T5 Judgment — Resolve any overlap with closed or rejected work on the touched paths — the brief records the three original path searches, and the single-commit target cannot corroborate closed or rejected coverage or the newly touched threat-model path. `brief.md:25`, `.oss-scanner/threat_model.md:599`
- [x] Validation — fitness-to-purpose — Decide whether users whose home and runtime directories are both on refused file systems can identify a usable save location from the message and documented fallback — their approvals remain blocked until they can save the file on an accepted volume. `src/autobook/pipeline/handback.py:205`, `docs/design/architecture/06-runtime-view.md:70`
- [x] `.oss-scanner/threat_model.md:599`: the patch edits the threat model, although the brief says "No edit is needed" and expected `T2-threat-model` to report exit 77. The edit came from the round-1 carry-forward, whose finding was itself worded "Decide at sign-off". The new text matches the code (`src/autobook/pipeline/handback.py:203-208`) and changes no guarantee. The T2 row's "pass" shows only that both files were touched, not that the edit was wanted. Keep it or drop it.
- [x] **The Defect line overstates which refusal a ZFS user sees.** The brief says a home on ZFS "gets this for every file saved there". The ACL read runs before the type check (`handback.py:189-204`), and an `EOPNOTSUPP` there gives the "does not report ACLs" message, which already says where to save. From my knowledge of OpenZFS, not checked in this run, a dataset with `acltype=off` answers the access-ACL read that way. Such a user never reaches the message being changed. The fix is still valid. Narrow the claim (ZFS with `acltype=posixacl`, or any file system whose ACL read succeeds) so that neither the ch.6 sentence nor the PR text repeats it. The injected lookup in the Repro runs on the test host's file system, so it cannot show this.
- [x] **Criterion 6 does not say which "why" ch.6 must state.** It points to *Settled at Plan*, whose four bullets mix different things: a principle (each accepted type widens what counts as approval), a ZFS detail (`acltype`), a limit of the tests, and a workaround. Nothing there shows that f2fs or bcachefs permissions are *not* described by mode and ACL. Do could easily write that the refused types have unreliable permissions, which the brief does not support, and a reviewer has no stated text to check it against. Give the claim in one sentence, for example: "the list is closed: a type is accepted only once it is established that mode and ACL describe its permissions; a type not on the list is refused, which does not mean it is known to be unsafe". The proposal already gives the principle (`docs/design/proposals/draft/0005-beancount-ledger.md`, §12: "a fixed list of local types whose permissions the mode and ACL describe").
- [x] **One "Notes for Do" constraint has no check.** "Do not put the type that was found into the message" appears in no success criterion. The existing test only asserts that the reason contains "its file system is not" (`tests/test_review_file_privacy.py:346`), so a message ending "(it is fuse.sshfs)" would pass criteria 1–5. Add a guard to criterion 1: the refused type's name does not appear in the output. `overlay`, `zfs`, `fuse.sshfs` and the others are distinctive enough to assert this, since none of them is part of an accepted type's name or of the expected advice.
- [x] T5 Judgment — Confirm the search covered closed or rejected work on all three affected paths — the brief records the path search and four merged precedents, but the supplied target has one snapshot and no remotes to verify whether earlier decisions apply. `brief.md:25`

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass; passed: C4-ci (./engine/nox.sh gate), C4-verify (./engine/scripts/run-verify.sh), C4-testenv-collect (./engine/scripts/check-testenv-collect.sh).
- Unproven / needs manual run: T4-contribution (deferred); and anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: merged-wider
- Iteration delta (if iterating):
- By / date: Eduard Ralph / 2026-12-23

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 3 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
