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
- T2 security-relevant change also updates the threat model: unverifiable — security-relevant paths changed without a threat-model update: src/autobook/pipeline/handback.py — decide at sign-off wh
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Issue #237 adds recovery advice when `autobook decide` or `autobook rules accept` refuses a file on an unsupported file system, and explains why the list is closed.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines a testable recovery message for both commands and limits the documentation claim to the evidence required to accept a file-system type. `brief.md:7`, `brief.md:14`, `src/autobook/pipeline/handback.py:189` |
| C2 Reproduction (red pre-fix) | PASS | Stashing the production hunk while retaining the new tests yielded 11 assertion failures, each caused by missing save advice, including one for `rules accept`. `tests/test_review_file_privacy.py:359`, `gate-logs/C4-verify.log:314` |
| C3 Change | PASS | Both commands tell users where to save the file and make the `$XDG_RUNTIME_DIR` example conditional. Chapter 6 ties inclusion on the list to the mode and ACL describing permissions. `src/autobook/pipeline/handback.py:203`, `docs/design/architecture/06-runtime-view.md:64` |
| C4 Verification (red→green) | PASS | The local rerun went from 11 assertion failures to 79 passes after restoring the hunk. The frozen logs show all eight nox sessions succeeded and the built test image collected 3,208 tests. `tests/test_review_file_privacy.py:386`, `gate-logs/C4-verify.log:316`, `gate-logs/C4-ci.log:148`, `gate-logs/C4-testenv-collect.log:41` |
| C5 Causal adequacy | PASS | The common refusal branch was the source of the missing guidance for both commands. The message now supplies it at that point, after the existing ACL checks. `src/autobook/pipeline/handback.py:189`, `src/autobook/pipeline/handback.py:203`, `src/autobook/cli.py:546`, `src/autobook/cli.py:621` |
| T1 Structure | PASS | One advice assertion covers both entry points, and the shared candidate-file helper checks exit status, staging and the rules file for both refusals. `tests/test_review_file_privacy.py:356`, `tests/test_review_file_privacy.py:365`, `tests/test_review_file_privacy.py:447` |
| T2 Shape | NEEDS-HUMAN | Decide at sign-off whether the threat model needs to mention the new stderr advice — the path trigger fired, while an AST comparison showed only a static message changed and the documented trust boundary and refusal guarantees still cover it. `gate-logs/T2-threat-model.log:10`, `src/autobook/pipeline/handback.py:203`, `.oss-scanner/threat_model.md:589` |
| T3 Runtime | PASS | Both commands exit 5 before parsing or recording, the refusal keeps mount-provided names and file contents out of stderr, and all six accepted types pass the existing test. `src/autobook/cli.py:550`, `src/autobook/cli.py:624`, `tests/test_review_file_privacy.py:93`, `tests/test_review_file_privacy.py:218`, `tests/test_review_file_privacy.py:386` |
| T4 Contribution | N/A | The PR description is drafted after Check and the substantive contribution audit runs at publish. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN | Confirm the search covered closed or rejected work on all three affected paths — the brief records the path search and four merged precedents, but the supplied target has one snapshot and no remotes to verify whether earlier decisions apply. `brief.md:25` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether the conditional example and chapter 6 give affected users enough direction to pick a private, supported location — both commands printed the advice and exited 5 with `overlay` injected, and the real hand-back check accepted a `0600` file on the sandbox's tmpfs. `src/autobook/pipeline/handback.py:203`, `docs/design/architecture/06-runtime-view.md:64` |

The local rerun used Python 3.13 and cached dependencies. Spell and docs checks passed, and cached Ruff 0.15.0 passed on the changed Python files. The full local suite recorded 3,075 passes. Paperless tests hit `PermissionError` creating loopback sockets, and Fava was unavailable. The offline nox installer could not supply its pinned dependencies, and the sandbox denied Docker access. The frozen logs show the full nox run (3,196 tests passed, with 15 live tests deselected) and a successful collection run in the test image. `tests/test_paperless.py:116`, `tests/test_paperless.py:788`, `tests/ledger/test_fava.py:43`, `gate-logs/C4-ci.log:118`, `gate-logs/C4-ci.log:148`, `gate-logs/C4-testenv-collect.log:10`, `gate-logs/C4-testenv-collect.log:41`

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 237

**Attempted to refute the evidence, the fix and the verdict; could not.** There are no NEEDS-HUMAN findings.

## Evidence

- **Red→green reproduced independently.** I ran `tests/test_review_file_privacy.py` on a scratch copy of the target (Python 3.14.4, dependencies freshly installed from PyPI). With the patch, 79 passed. With only `src/autobook/pipeline/handback.py` put back to the pre-fix base, 11 failed and 68 passed. This matches `gate-logs/C4-verify.log`. All 11 fail on the missing advice (`tests/test_review_file_privacy.py:359`), not on an import or setup error.
- **It runs the production path.** The tests call `cli.main` for both `decide` and `rules accept`. Only the type lookup is replaced; the refusal at `src/autobook/pipeline/handback.py:203-208` is the real one.
- **The guards are not empty.** They are green in both legs by design, so I mutated the fix. Putting the found type into the message fails all 10 refused-type cases, at the `found not in err` assertion (`tests/test_review_file_privacy.py:393`). Adding `zfs` to the accepted set fails the `zfs` case and the `rules accept` test.
- **The test refactor loses nothing.** The existing `rules accept` test for a file system without ACLs now uses `_refused_by_rules_accept`. Every assertion it had (exit 5, empty stdout, unchanged digest, the "candidate file" prefix, no "review file", no rules file made) is still there. The test over `ACCEPTED_TYPES` is unedited.

## Fix

- **Wording holds for both commands.** The reason says "it", so it reads correctly after both prefixes (`src/autobook/pipeline/handback.py:57` and `src/autobook/cli.py:628`).
- **Behaviour is unchanged.** The accepted set, the order of the checks and the exit code are untouched. Only the text of one refusal differs, and it does not reuse the ACL advice.
- **`$XDG_RUNTIME_DIR` unset, or itself on a refused type.** The message offers it only "if that is on one of them", as the brief requires. Where it is unset, the six named types are still valid advice, and `review-file --help` (`src/autobook/cli.py:133-146`) covers the rest.

## Documentation and verdict

- **Chapter 6 makes the claim the brief allows, and no stronger one** (`docs/design/architecture/06-runtime-view.md:66-71`). It names no refused type as unreliable and does not say that every file on ZFS gets this refusal. The shell command that follows is unchanged.
- **T2 `unverifiable` (exit 77) is not a defect.** The threat model describes which types are accepted and that a refusal names its reason. Neither changes here.

## Not verified

- I did not see the refusal on a real overlay mount: the sandbox does not permit `unshare`. The evidence for refused types therefore rests on the injected type name, which is what the brief specifies. The lookup itself is not changed by this patch.

<!-- pdca:leaf-complete -->

### Advisory — security-review

Attacker-reachable inputs this diff touches: the file-system type name of the handed-back review or candidate file (a FUSE subtype is chosen by whoever mounted it) and the refusal path for that file. No parsing, accept/reject decision, exit code or write path changes.

**No security finding.**

What I checked (by reading the code, the diff and the frozen gate logs; I ran no tests myself):

- **Type name not echoed** (`src/autobook/pipeline/handback.py:203-208`): the new reason is a constant string. `found` is never interpolated, and `$XDG_RUNTIME_DIR` is literal text, not expanded. A mounter-chosen subtype cannot reach standard error here. `rules accept` prints only `exc.reason` after a fixed prefix (`src/autobook/cli.py:626-630`).
- **What gets accepted** (`src/autobook/pipeline/handback.py:34`, `:203`): the set of six types, the condition and the check order (owner, mode, ACL, then type) are unchanged. A refused file is still never read or parsed.
- **Tests:** the refused-type test runs through `handed.refused` (exit 5, staging unchanged, parser called zero times) and asserts for every refused type, including `fuse.sshfs`, that the name is absent from standard error. The `rules accept` test injects only `zfs`, which is enough because both commands get the same constant reason. `gate-logs/C4-verify.log` records 11 of 79 failing without the fix and green with it.
- **Advice and documentation** (`docs/design/architecture/06-runtime-view.md:66-71`): the message recommends `$XDG_RUNTIME_DIR` only on condition that it is on an accepted type, and names no shared directory. The chapter keeps its warning against putting the file directly in `/tmp` or `/dev/shm`. The new sentences on the closed list loosen nothing.
- **T2 gate (exit 77):** I see no need to edit `.oss-scanner/threat_model.md`. The patch adds no input, moves no trust boundary and changes no must-hold property, and the existing description of the check (accepted types, exit 5 with a reason) stays accurate.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] T2 Shape — Decide at sign-off whether the threat model needs to mention the new stderr advice — the path trigger fired, while an AST comparison showed only a static message changed and the documented trust boundary and refusal guarantees still cover it. `gate-logs/T2-threat-model.log:10`, `src/autobook/pipeline/handback.py:203`, `.oss-scanner/threat_model.md:589`
- [ ] T5 Judgment — Confirm the search covered closed or rejected work on all three affected paths — the brief records the path search and four merged precedents, but the supplied target has one snapshot and no remotes to verify whether earlier decisions apply. `brief.md:25`
- [ ] Validation — fitness-to-purpose — Decide whether the conditional example and chapter 6 give affected users enough direction to pick a private, supported location — both commands printed the advice and exited 5 with `overlay` injected, and the real hand-back check accepted a `0600` file on the sandbox's tmpfs. `src/autobook/pipeline/handback.py:203`, `docs/design/architecture/06-runtime-view.md:64`
- [ ] T2 security-relevant change also updates the threat model unverifiable — security-relevant paths changed without a threat-model update: src/autobook/pipeline/handback.py — decide at sign-off wh
- [ ] **The Defect line overstates which refusal a ZFS user sees.** The brief says a home on ZFS "gets this for every file saved there". The ACL read runs before the type check (`handback.py:189-204`), and an `EOPNOTSUPP` there gives the "does not report ACLs" message, which already says where to save. From my knowledge of OpenZFS, not checked in this run, a dataset with `acltype=off` answers the access-ACL read that way. Such a user never reaches the message being changed. The fix is still valid. Narrow the claim (ZFS with `acltype=posixacl`, or any file system whose ACL read succeeds) so that neither the ch.6 sentence nor the PR text repeats it. The injected lookup in the Repro runs on the test host's file system, so it cannot show this.
- [ ] **Criterion 6 does not say which "why" ch.6 must state.** It points to *Settled at Plan*, whose four bullets mix different things: a principle (each accepted type widens what counts as approval), a ZFS detail (`acltype`), a limit of the tests, and a workaround. Nothing there shows that f2fs or bcachefs permissions are *not* described by mode and ACL. Do could easily write that the refused types have unreliable permissions, which the brief does not support, and a reviewer has no stated text to check it against. Give the claim in one sentence, for example: "the list is closed: a type is accepted only once it is established that mode and ACL describe its permissions; a type not on the list is refused, which does not mean it is known to be unsafe". The proposal already gives the principle (`docs/design/proposals/draft/0005-beancount-ledger.md`, §12: "a fixed list of local types whose permissions the mode and ACL describe").
- [ ] **One "Notes for Do" constraint has no check.** "Do not put the type that was found into the message" appears in no success criterion. The existing test only asserts that the reason contains "its file system is not" (`tests/test_review_file_privacy.py:346`), so a message ending "(it is fuse.sshfs)" would pass criteria 1–5. Add a guard to criterion 1: the refused type's name does not appear in the output. `overlay`, `zfs`, `fuse.sshfs` and the others are distinctive enough to assert this, since none of them is part of an accepted type's name or of the expected advice.

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass; passed: C4-ci (./engine/nox.sh gate), C4-verify (./engine/scripts/run-verify.sh), C4-testenv-collect (./engine/scripts/check-testenv-collect.sh).
- Unproven / needs manual run: T4-contribution (deferred); and anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: iterated-to-Do
- Iteration delta (if iterating): Auto-iterate (round 1): rebuilding for the implementation-level findings — T2 Shape — Decide at sign-off whether the threat model needs to mention the new stderr advice — the path trigger fired, while an AST comparison showed only a static message changed and the documented trust boundary and refusal guarantees still cover it. `gate-logs/T2-threat-model.log:10`, `src/autobook/pipeline/handback.py:203`, `.oss-scanner/threat_model.md:589`. Deferred, not addressed here: 4 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-23

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 3 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
