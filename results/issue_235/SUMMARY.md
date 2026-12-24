# Result — issue 235 / say-why-no-acl-support-refuses

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: On a file system that does not report POSIX ACLs (ext4 mounted `noacl`, a tmpfs built without `CONFIG_TMPFS_POSIX_ACL`), reading `system.posix_acl_access` fails with `EOPNOTSUPP` for every file. `_has_acl` passes on every error except `ENODATA` (`src/autobook/pipeline/handback.py:186-196`), and `check` turns it into "it cannot be checked: Operation not supported" (`:123-126`). The refusal is right, because it fails closed. The message is not enough: every file the user saves there is refused, and nothing says that the file system is the cause or what to change.
- Success criterion: Tests in `tests/test_review_file_privacy.py` show:
  1. With `os.getxattr` failing with `EOPNOTSUPP` for the access ACL, `decide` still refuses (exit 5, file never parsed, store byte-identical, "nothing was recorded"). The reason starts with `it cannot be checked: `, says that the file's file system does not report ACLs, and says to save the file on one that does, of an accepted type (tmpfs, ext2, ext3, ext4, xfs, btrfs). It names `$XDG_RUNTIME_DIR` only as an example under that condition, never as a sure remedy. The tests assert the parts; that the condition governs every place named is read by the reviewer.
  2. The same when it is `os.listxattr` that fails with `EOPNOTSUPP`.
  3. The advice is for the ACL read only. With `EIO` from the ACL read, and with `EOPNOTSUPP` from the file-system type lookup (`filesystem_type`, replaced with the module's `_inject` helper), the refusal keeps the plain reason and does not contain the advice.
  4. `rules accept --from` on a file in the state of case 1 exits 5 with "the candidate file is refused: ", the same advice, and no mention of a review file.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: The words of the refusal where the ACL read (`_has_acl`, its `listxattr` and its `getxattr`) fails with `EOPNOTSUPP` (on Linux the same number as `ENOTSUP`). The shared handler in `check` (`handback.py:123-126`) also catches errors of `fstat` and of the type lookup; those keep their words. / out of scope: accepting such a file (the refusal stays, exit 5), which file systems are accepted (#237), the reasons for other errors, the first `lstat` (#234), and a check in `autobook doctor`: Autobook has no such command, so there is nothing to extend (see *Open question*).

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: likely-fix
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (3 of 75 failed), green with it
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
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

Review of issue #235, which makes Autobook explain how to recover when it cannot read a hand-back file’s ACLs and must refuse the file.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines a diagnostic-only fix with observable exit, parse and store guarantees for both commands, and distinguishes an ACL read error from the same errno in the filesystem lookup (`brief.md:8`, `brief.md:19`). |
| C2 Reproduction (red pre-fix) | PASS | With only the production fix stashed, both `decide` cases and the `rules accept` case failed on the generic “Operation not supported” diagnostic while 72 tests passed (`tests/test_review_file_privacy.py:380`, `gate-logs/C4-verify.log:105`). |
| C3 Change | PASS | The advice applies only to `EOPNOTSUPP` from the ACL check, uses the accepted filesystem types and makes the runtime-directory example conditional. The scope stays within the shared diagnostic and its tests (`src/autobook/pipeline/handback.py:34`, `src/autobook/pipeline/handback.py:189`, `tests/test_review_file_privacy.py:427`). |
| C4 Verification (red→green) | PASS | The same 75 tests passed after restoring the fix. The frozen full gate passed 3,182 tests and the image collected 3,194. The local rerun matched the collection count and encountered the Paperless socket restriction described below (`gate-logs/C4-verify.log:13`, `gate-logs/C4-ci.log:117`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | PASS | The defect is the generic diagnostic when the ACL check cannot establish privacy. The error-specific refusal explains that cause at the failing operation while preserving the privacy decision (`src/autobook/pipeline/handback.py:189`, `src/autobook/pipeline/handback.py:208`). |
| T1 Structure | PASS | Both command entry points use the same hand-back check, so the recovery advice has a single source and each command supplies its own file label (`src/autobook/cli.py:503`, `src/autobook/cli.py:578`). |
| T2 Shape | PASS | The fixed diagnostic exposes no file contents and retains the documented policy of refusing a file whose privacy cannot be checked. The frozen threat-model gate reported no matching security-relevant path (`src/autobook/pipeline/handback.py:196`, `docs/design/architecture/14-threat-model.md:250`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | Refusal closes the checked descriptor before either command reads the file. The CLI tests confirmed exit 5, byte-identical staging and zero review parses, and the candidate refusal created no rules file (`src/autobook/pipeline/handback.py:131`, `tests/test_review_file_privacy.py:90`, `tests/test_review_file_privacy.py:407`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution gate runs its substantive audit at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm the brief’s prior-art conclusion for both changed paths — it records a path-based history and PR search, but the supplied target has only a synthetic base commit and no remote refs, so it cannot corroborate the #195 history or the closed-unmerged PR result (`brief.md:24`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether the observed wording gives affected users enough information to choose an ACL-reporting filesystem — both commands gave conditional `$XDG_RUNTIME_DIR` advice and exited 5 when either ACL read was made to return `EOPNOTSUPP` (`src/autobook/pipeline/handback.py:196`, `tests/test_review_file_privacy.py:378`). |

The local `nox -s gate` run passed formatting, lint, types, licences, spelling and docs. Its test session passed 3,064 cases and encountered 118 socket permission failures, all in the Paperless tests. A direct socket probe reproduced the sandbox denial. Docker access was also denied, so I matched the frozen image’s 3,194-test collection in a local Python 3.14 environment with just pytest and the project’s runtime dependencies. The frozen gate logs record the full successful runs in their intended environments (`tests/test_paperless.py:116`, `tests/test_paperless.py:788`, `gate-logs/C4-ci.log:147`, `gate-logs/C4-testenv-collect.log:41`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 235

**Attempted to refute the evidence, the fix and the verdict; could not. No NEEDS-HUMAN findings.**

## Evidence

- **Red→green reproduced independently.** I ran `tests/test_review_file_privacy.py` on copies of the target, in a fresh environment with the declared dependencies. With `src/autobook/pipeline/handback.py` reverted: 3 failed, 72 passed. With the fix: 75 passed. The three failures are the ones in `gate-logs/C4-verify.log`, and they fail on the missing advice, not on setup.
- **The production path is exercised.** The tests call `cli.main` for `decide` and `rules accept`, and only the errno is injected (`tests/test_review_file_privacy.py:372`).
- **The injected errno matches a real kernel.** I called `handback.check` on `/proc/self/environ`, a regular file, mode 0400, owned by the user, on a file system without ACLs. `listxattr` succeeds there and `getxattr` fails with errno 95. The old code says "Operation not supported"; the new code gives the advice (`src/autobook/pipeline/handback.py:196`). 20 refusals leaked no descriptor. A real ext4 `noacl` mount was not tried: the sandbox does not allow mounts.
- **The tests are not tautologies.** I made seven changes to the fix, and six turned the tests red: advice for every errno, accepting the file, dropping "if that one does", dropping btrfs from the list, writing "save the review file", and moving the type lookup into the new `try`.
- The seventh, an extra `os.fstat` inside the new `try` (`src/autobook/pipeline/handback.py:189`), stayed green. No test guards that `fstat` errors keep their plain words. Criterion 3 does not ask for one, and the code as written is right, so this is a note and not a finding.

## Fix

- **Fails closed.** `EOPNOTSUPP` always raises `RefusedError`, and every other errno is re-raised to the shared handler unchanged (`src/autobook/pipeline/handback.py:191-200`).
- **No advice from the wrong call.** The `try` holds only `_has_acl`, so `EOPNOTSUPP` from the type lookup at `src/autobook/pipeline/handback.py:203` keeps its plain reason.
- **No remedy that is refused again.** A file on an unlisted type can reach this message before the type check. The text requires a file system that reports ACLs *and* is an accepted type, and it puts `$XDG_RUNTIME_DIR` under that condition (`src/autobook/pipeline/handback.py:197-199`).
- **Wording fits both commands.** The reason says "save it", and `rules accept` puts its own prefix before it. The test checks that "review file" does not appear.
- **Note for #237, no action here:** the accepted types are now written out in two messages (`src/autobook/pipeline/handback.py:198` and `:204`) besides `_ACCEPTED_TYPES` (`:34`). A change to the list must update all three.

## Verdict

- **No unwarranted claim found that affects this diff.** `check-gates.json` says "red without the fix (3 of 75 failed), green with it", which is what I got. The replaced `EOPNOTSUPP`/`EIO` test lost no coverage: both errnos are now tested for both `listxattr` and `getxattr`.
- **Not re-run:** the full `nox` gate. Its log, `gate-logs/C4-ci.log`, shows every session successful.

<!-- pdca:leaf-complete -->

### Advisory — security-review

**Attacker-reachable inputs touched:** one, the file handed back (the review file, or the `rules accept --from` candidate file), and only the outcome of reading its ACL. The patch changes the words of a refusal, not what is accepted.

**No security finding.**

What I checked (by reading the source; the test results come from the frozen gate log, I did not re-run them):

- **Still fails closed.** `src/autobook/pipeline/handback.py:189-201`: `EOPNOTSUPP` from `_has_acl` raises `RefusedError`, and every other errno is re-raised to the existing handler. No path now returns `info` where it refused before.
- **No descriptor leak or re-wrapping.** `RefusedError` is not an `OSError`, so `handback.py:133-137` closes the descriptor and re-raises it with the new reason unchanged.
- **Nothing leaks into the message.** The new reason (`handback.py:196-200`) is a fixed string, with no path, file content, ACL value or memo. It names `$XDG_RUNTIME_DIR` literally, without expanding it.
- **The advice does not weaken a check.** It names only the accepted types and makes `$XDG_RUNTIME_DIR` conditional. A file saved there goes through the same owner, mode, ACL and type checks.
- **Tests on the reachable case.** `tests/test_review_file_privacy.py:389-393` covers both ACL calls, with exit 5, the file never parsed and staging unchanged. `:396-415` covers `rules accept`, and `:419-436` checks that other errors keep the plain reason. `gate-logs/C4-verify.log` shows 3 tests failing without the fix, and C4-verify passes with it.
- **Threat model.** Its statement that a failed ACL or type lookup exits 5 with the reason (`.oss-scanner/threat_model.md:598`) still holds, so it needs no update.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] T5 Judgment — Confirm the brief’s prior-art conclusion for both changed paths — it records a path-based history and PR search, but the supplied target has only a synthetic base commit and no remote refs, so it cannot corroborate the #195 history or the closed-unmerged PR result (`brief.md:24`).
- [x] Validation — fitness-to-purpose — Decide whether the observed wording gives affected users enough information to choose an ACL-reporting filesystem — both commands gave conditional `$XDG_RUNTIME_DIR` advice and exited 5 when either ACL read was made to return `EOPNOTSUPP` (`src/autobook/pipeline/handback.py:196`, `tests/test_review_file_privacy.py:378`).
- [x] **The mandated advice is wrong for one of the issue's own two cases.** The defect names "a tmpfs built without `CONFIG_TMPFS_POSIX_ACL`". That is a kernel build option, so it affects every tmpfs on that kernel, `$XDG_RUNTIME_DIR` included, and the design says tmpfs is what `$XDG_RUNTIME_DIR` is (`handback.py:32-33`). The driver is also told to put the review file under `$XDG_RUNTIME_DIR` in the first place (proposal 0005 §12). Such a user would be told to "save it under $XDG_RUNTIME_DIR, or on tmpfs …", which is where the file already is and where it fails. Criterion 1 requires naming both, so the tests would lock this in. The "with ACL support" qualifier in the suggested text only partly rescues it. Revise so that the advice does not present `$XDG_RUNTIME_DIR` or tmpfs as a sure remedy. For example, say "on a file system with POSIX ACL support (tmpfs, ext2/3/4, xfs or btrfs)" and mention `$XDG_RUNTIME_DIR` only conditionally ("if it reports ACLs"). Then adjust criterion 1 to match. The issue text proposes `$XDG_RUNTIME_DIR`, so the planner should say why the brief keeps or qualifies it.
- [x] **The build order is stated only in prose.** The brief says "#234 edits the same module and the same test file, and builds first", but it declares only `Conflicts with: 234` and no `Depends on` or `Stacks on`. It also pins all line numbers to `origin/main` at `eaa33ba` with target `main`. If "builds first" does not mean "merged into main first", Do builds on a base without #234, and the stated order has no effect. Either declare the dependency, or drop "builds first" and say that the two merge conflicts are resolved later. No `dependency-state.json` was provided, so #234's state could not be checked.
- [x] **Minor: the scope is narrower than the obvious place to make the change, and no test tells them apart.** Scope says the new words apply "where the ACL read fails with `EOPNOTSUPP`". The natural edit is the shared handler at `handback.py:122-127`, which also catches `OSError` from `os.fstat` and `filesystem_type`. Case 3 guards only `EIO` from the ACL read, so an `EOPNOTSUPP` from the type lookup would get the ACL advice and still pass every test. Either say that the branch belongs at the `_has_acl` call, or accept the wider mapping explicitly.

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
- By / date: Eduard Ralph / 2026-12-22

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 3 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
