# Result — issue 195 / review-file-handback-privacy-check

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: 
- Success criterion: A new module `tests/test_review_file_privacy.py` passes with the patch and fails with the production change reverted. It has one synthetic test per case. Each refusal is **exit 5**, records no decision (staging byte-identical), and names the reason on standard error without quoting file content.
  - **(B1) Refused:**
    - a review file of mode `0640`;
    - one owned by another user (injected owner lookup);
    - a `0600` file carrying a named-user POSIX ACL entry, including one the mask disables;
    - a symbolic link to a `0600` file;
    - a FIFO (the test asserts `decide` returns and does not block);
    - a file on a file-system type outside tmpfs, ext2/3/4, xfs and btrfs (injected type lookup);
    - a file changed or replaced between the first check and the read. This one is tested at **module level** through the split API (see *Scope*): the test calls the check step, then rewrites the file or renames another file over the path, then calls the read step, and asserts the module's refusal error. `decide` maps that error to exit 5, which the other cases already show;
    - **the check cannot be made**: the injected file-system-type lookup raises, and reading `system.posix_acl_access` fails with an error other than "no such attribute" (`ENOTSUP`/`EOPNOTSUPP`, injected). Both are refused and never parsed (0005 `:2591-2592`).
  - **Placement:** for a refused file, `decide` opens no staging store and reads no ledger. The test points the configuration's ledger and the store at paths that do not exist, and asserts exit 5 with the hand-back reason, not the store or ledger error.
  - **Accepted:** a `0600` regular file owned by the user, with no ACL, on an accepted file system. `decide` proceeds to child-1's parse and records.
  - Every child-1 test still passes.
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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): unverifiable — 0 tests ran with the fix applied (pytest exit 1), so the green leg asserted nothing — the test is skipped, deselected (a
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — security-relevant paths touched and the threat model updated: docs/design/architecture/14-threat-model.md
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review #195 — Require a private, unchanged saved review file before `autobook decide` records approvals.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | Proposal 0005 defines which saved approvals the driver may hand back, when Autobook must refuse them, and which custody duties stay with the driver (`docs/design/proposals/draft/0005-beancount-ledger.md:3041`, `docs/design/proposals/draft/0005-beancount-ledger.md:3050`). |
| C2 Reproduction (red pre-fix) | PASS | With the production patch stashed, a valid synthetic `0640` review exited 0, approved the row, and changed staging in the independent CLI run (`review-red-repro.log:14`, `tests/test_review_file_privacy.py:69`). |
| C3 Change | PASS | The change stays within the `decide` input boundary and preserves the existing ledger-read and staging transaction paths. The shared writer lock remains tracked in #38 (`src/autobook/cli.py:448`, `src/autobook/cli.py:499`, `docs/design/architecture/14-threat-model.md:183`). |
| C4 Verification (red→green) | PASS | After restoring the patch, the independent `0640` test required exit 5, a pending row, and byte-identical staging. All 171 bundle tests also passed. The frozen verifier stopped on an unknown `applier` marker (`review-restored.log:4`, `gate-logs/C4-verify.log:11`). |
| C5 Causal adequacy | PASS | Parsing depends on the checked descriptor and the post-read consistency check, so a failed privacy check or a detected replacement cannot authorize a decision (`src/autobook/pipeline/handback.py:128`, `src/autobook/pipeline/handback.py:169`, `src/autobook/cli.py:475`). |
| T1 Structure | PASS | Both checks share one descriptor with a bounded lifetime, including when configuration or ledger loading fails (`src/autobook/pipeline/handback.py:55`, `src/autobook/pipeline/handback.py:119`, `src/autobook/cli.py:457`). |
| T2 Shape | PASS | Both threat models describe the hand-back boundary and the pending writer lock. The frozen threat-model check confirms the architecture update (`.oss-scanner/threat_model.md:446`, `docs/design/architecture/14-threat-model.md:179`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | The local run exercised real tmpfs ACLs, bounded FIFO refusal, refusal before ledger and store access, and successful recording for a private file (`tests/test_review_file_privacy.py:166`, `tests/test_review_file_privacy.py:243`, `tests/test_review_file_privacy.py:271`, `tests/test_review_file_privacy.py:378`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. `contribcheck` deferred the substantive audit to publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Let the pre-fix CLI finish and observe parser calls without aborting them — the current parser stub stops owner and filesystem refusal cases before the exit-code and staging assertions can establish how the old CLI handled them (`tests/test_review_file_privacy.py:81`, `tests/test_review_file_privacy.py:231`, `tests/test_review_file_privacy.py:293`, `review-red.log:23`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm the intended driver hands back files from a private directory on a supported Linux filesystem after the editor exits — the driver controls the approval file’s custody before Autobook receives it (`docs/design/proposals/draft/0005-beancount-ledger.md:3041`, `docs/design/proposals/draft/0005-beancount-ledger.md:3084`). |

The production-only stash run yielded 50 failures and 121 passes. The split-API tests that import the new module failed on its absence in the base, while the CLI test that replaces a file during ledger loading reached the old successful exit and changed staging. The owner and filesystem cases reached the parser stub. The FIFO test failed within its timeout. The stash was popped and the restored tree matched the supplied patch (`review-red.log:37`, `review-red.log:90`, `review-red.log:110`, `review-red.log:173`).

The independent run used Python 3.13 and cached dependencies. The frozen Python 3.14 CI run passed 2,392 tests and all eight nox sessions. Docker access was denied locally, so the container collection result comes from the frozen log, which records 2,404 collected tests. Local collection also found 2,404 and skipped the Fava module because Fava was unavailable. The broader local run hit the sandbox’s socket restriction in the Paperless tests. A follow-up run excluding Paperless and Fava passed all 2,230 selected tests (`review-nonnetwork.log:32`). Local docs, typos, changed-file formatting, Ruff lint, and the Gitleaks patch scan passed. Local Ruff was 0.15.0 and frozen CI used 0.14.2 (`gate-logs/C4-ci.log:102`, `gate-logs/C4-ci.log:132`, `gate-logs/C4-testenv-collect.log:41`, `review-collection.log:2407`, `review-suite.log:69`, `review-validators.log:18`, `review-scanners.log:1`).

Prior art checked against main history for all eight affected paths and against the changed-file lists of relevant closed PRs. The closed-PR search returned design work and the predecessor implementation, with no closed-unmerged alternative. PR #158 specified the check and PR #225 delivered the plain-read predecessor. GitHub’s main head matched the source base named in the disposable checkout. [PR #158](https://github.com/Ralphovi/autobook/pull/158) · [PR #225](https://github.com/Ralphovi/autobook/pull/225) · [Main base](https://github.com/Ralphovi/autobook/commit/642945d065998724c5b4532f4b4d0307ace2df7b)

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — #195 hand-back privacy check

**Verdict: I tried to refute the fix and could not.** Nothing below needs to go back to Do. The proof the C4-verify gate could not produce, I reproduced myself. I installed the project into a venv in this scratch directory and ran a copy of the target, so `$PDCA_TARGET` was not touched.

## The red→green evidence

- **I reproduced red→green myself, so the "unverifiable" result is not a fault in the fix.** The gate (`gate-logs/C4-verify.log:10`) ran 0 tests. It failed because the harness's own `-m` expression names an `applier` marker, and `pyproject.toml:158-161` runs pytest with `--strict-markers` but registers no such marker. That is a harness/config fault. My own runs:
  - **Green:** `tests/test_review_file_privacy.py`, `tests/test_decide.py` and `tests/test_skeleton.py` gave 171 passed, including all three real `os.setxattr` ACL cases on tmpfs.
  - **Red:** I reverted the production hunks (`src/autobook/cli.py` back to `HEAD`, `src/autobook/pipeline/handback.py` removed). The new module then gave 49 failed and 11 passed. The 11 that pass are exactly the "accepted" cases: the private file, another xattr, a base-only ACL, the six file-system types and two closed descriptors. Every refusal test fails.
  - This is information for the gate owner, not a defect in this patch.
- **The carry-forward T5 finding is fixed.** It was about the owner and file-system cases at `tests/test_review_file_privacy.py:107`. In the red leg, `test_a_file_of_another_user_is_refused`, `test_a_file_on_another_file_system_type_is_refused[nfs4]` and `..._cannot_be_looked_up_is_refused` now fail with `Failed: the refused file was parsed`. That is a real assertion, reached through `decide`. Before, they died with `ModuleNotFoundError`. `_inject` swallows only the `ModuleNotFoundError` for `autobook.pipeline.handback` itself.
- **The tests run the production path, not a copy of it.** The CLI-level refusals call `cli.main([...])` and patch `review_parser.read_review_id` so the test fails if the file is parsed. They also compare staging digests before and after. The placement test (`tests/test_review_file_privacy.py:379`) points the configuration at a ledger and a store that do not exist. Any version that loaded the configuration, ledger or store before the check would exit 2, not 5, so the test would catch it.

## Attempts to break the fix, none of which landed

- **Exit-code mapping (the carry-forward C5 finding).** `src/autobook/pipeline/handback.py:107` lets only `FileNotFoundError` from `lstat` through. Every other `OSError` becomes `RefusedError`, which `src/autobook/cli.py:452-454` maps to exit 5. Injected `lstat` failures with EACCES, EIO and ELOOP are now exit 5 and are tested (`tests/test_review_file_privacy.py:332`). Fixed.
- **Swap between the check and the read.** `read()` (`handback.py:128`) compares the owner and the mode, size, mtime and ctime of the open descriptor. It then `lstat`s the path again and compares device and inode. I went through each way to change the file:
  - A `chmod`, a `setxattr` that adds an ACL, a `link()` or a rewrite in place all bump ctime.
  - A rename over the file, a swapped directory, or a symlink to the same inode all change the dev/ino the path names.
  - A file removed after the check makes the second `lstat` fail.
  - All of these are tested. I could not build a swap that keeps both ctime and dev/ino.
- **File-system type lookup (`handback.py:80`).** It reads the descriptor's `mnt_id` from `/proc/self/fdinfo` and finds that mount in `/proc/self/mountinfo`, so it never resolves the path again. Spaces inside fields are escaped as `\040`, so the `" - "` separator cannot be spoofed. If `/proc` is missing or the mount was lazily detached, the lookup raises `OSError` and the file is refused.
- **ACL parsing (`handback.py:184`).** Any tag that is not one of the three base tags counts as an ACL, and so does an unknown version or an entry length that does not divide evenly. A mask-only or mask-0 named entry is therefore refused. Exotic NFSv4-style attribute names (OpenZFS `system.nfs4_acl_xdr`, CIFS) slip past the `listxattr` check, but the type allowlist refuses ZFS and CIFS anyway.
- **FIFO, device or a link that appears between `lstat` and `open`.** The open uses `O_NOFOLLOW | O_NONBLOCK`, and `_require_regular` runs again on the `fstat` result. Both are tested at module level. Turning the file into a device would need `CAP_MKNOD` or a same-filesystem hard link to a device node, which is not realistic for a user-owned path.
- **Closed standard descriptors.** `_open` duplicates the file to descriptor 3 or above. Closed 1 and 2 are tested; closed 0 takes the same branch.

## Notes (not NEEDS-HUMAN, at most a wording nit)

- `.oss-scanner/threat_model.md:456` says "only a path with no file at all is exit 2". That is not quite true. I probed `--from regular_file/x`: `lstat` fails with `ENOTDIR`, and `handback.py:109-110` reports it as "it cannot be checked" with exit 5, although no file is there. Refusing is the conservative outcome and does no harm to privacy or the ledger. Only the wording is slightly too broad, so this does not need another round.
- Under the rubric, this diff has no Money, Ledger-write, Boundary or Licence surface. It adds no dependency (standard library only), does not import `beancount`, starts no subprocess, and writes nothing to the ledger. Refusal messages quote neither file content nor the path.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory): review-file-handback-privacy-check (#195)

**Attacker-reachable inputs this diff touches:** one, the review file handed back to `autobook decide --from FILE` (threat model *Where untrusted input enters*, item 5). Specifically its **filesystem identity**: owner, mode, ACL xattrs, file type, file-system type, and whether it is swapped between the check and the read. Its content goes to child-1's parser, which this diff leaves as it was. A local user other than the owner, or a driver or sync tool that drops the file somewhere shared, controls this identity. Saving the file is the approval, so a file someone else could write would be an approval they could forge. On the threat model's scale that is **Critical** ("an entry is written that the user did not approve").

## Findings

No rated finding. The patch closes the gap. It does not widen it.

## What was checked, and why each holds

- **Placement (no forged-approval path before the check):** `handback.check` is the first statement of `_decide` (`src/autobook/cli.py:450`), before `configuration.load`, `_read_ledger` and staging. Refusals return exit 5 through `_fail` (`cli.py:452`), and only `FileNotFoundError` from the initial `lstat` is exit 2 (`cli.py:453-454`). The earlier round's finding (an `lstat` EIO or EACCES gave exit 2) is fixed: `src/autobook/pipeline/handback.py:107-110` maps every other `OSError` to `RefusedError`. Test `test_a_refused_file_opens_no_store_and_reads_no_ledger` covers the placement.
- **Non-regular files:** `lstat` plus `_require_regular` runs before any open (`handback.py:112`). The open uses `O_NOFOLLOW | O_NONBLOCK` (`handback.py:159`), and ELOOP from a symlink planted after the `lstat` is refused (`:117-118`). `fstat` checks the type again (`:172`). A FIFO cannot block, and a device is never opened (tests at `tests/test_review_file_privacy.py:271`, `:279`).
- **Owner and mode:** `owner_of(info) != os.getuid()` and `mode & 0o077` (`handback.py:173-177`). The message shows only the octal mode, never content or path. Every refusal test asserts that the synthetic memo and name are absent from stderr (`tests/test_review_file_privacy.py:96`). That rates **Low** at most ("non-personal information in error messages"), which is acceptable.
- **ACLs:** any POSIX access-ACL tag outside USER_OBJ/GROUP_OBJ/OTHER is refused, so a named entry under a mask-0 MASK is caught (`handback.py:183-198`). So are an unknown header or length (fail closed), any `system.nfs4_acl`, and an xattr read error other than ENODATA (re-raised, then refused at `:126-127`). The tests set real ACLs with `os.setxattr` (`tests/test_review_file_privacy.py:243-249`), not only mocks.
- **File-system type:** this is looked up through the descriptor (`/proc/self/fdinfo/<fd>` `mnt_id` → `/proc/self/mountinfo`, `handback.py:80-95`), never through the path again. I checked the parse: mountinfo escapes spaces as `\040`, so a mount point cannot inject a literal ` - ` that shifts the type field. A missing `mnt_id` or mount line raises, and the file is refused. A non-local or FUSE type is refused (`REFUSED_TYPES` covers nfs4, cifs, overlay, fuse.sshfs, zfs and ramfs).
- **Swap between check and read:** the read goes through the checked descriptor (`handback.py:139`). After it, the code compares owner, mode, size, `mtime_ns` and `ctime_ns`, and runs `lstat(path)` to confirm the same dev/inode (`:140-149`). This holds across the ledger load, which runs the user's plugins between the two steps. `test_decide_refuses_a_file_replaced_while_it_loads_the_ledger` covers that window end-to-end. The module-level swap tests cover rewrite, rename-over, directory swap, self-link and removal.
- **Descriptor hygiene:** an fd ≤ 2 is duplicated above stderr (`handback.py:162-166`), so the `_stdout_kept` redirection in `cli.py:469` cannot alias the review file. The descriptor is closed by `with handed:` on every path, and by `check` itself on a refusal (`handback.py:122-128`).
- **Test coverage of the attacker-reachable cases:** every B1 case in the brief has a dedicated refusal test. Each asserts exit 5, byte-identical staging, that the parser is never called, and that nothing is quoted. The friendly path is not the only one tested. `gate-logs/C4-ci.log:88,102` shows the module green in the gate (2392 passed). I could not re-run the tests here: the sandbox's system Python lacks the installed `autobook` package (`ModuleNotFoundError`). That is an environment gap, not a finding. The C4-verify "unverifiable" result (`gate-logs/C4-verify.log:11`, unknown `-m applier` marker) is a harness problem. It is not a security problem, and the C4 reviewer owns it.
- **Threat-model docs:** `.oss-scanner/threat_model.md:446-460` and `docs/design/architecture/14-threat-model.md:179-184` now describe the built check, in the present tense, and name the #38 lock gap. This settles the previous round's T2 item.

## Considered and not filed (known gaps or out of scope)

- **No writer lock between step A and step B** (#38). This is stated in the brief, the PR docs and the threat model, and the swap re-check makes it narrower. The deferral is settled.
- **A hard link to another file of the user's, put at the path in a shared directory without the sticky bit, on a host with `fs.protected_hardlinks=0`.** It would pass, because it is a user-owned 0600 file. There is no `st_nlink` check, and the parent directory is not checked. Where the file is kept is the driver's duty (threat model *Known gaps*, `.oss-scanner/threat_model.md:918-919`). Child-1's header and staleness checks also bound which review such a file could replay. Not a finding against this diff.
- **Ledger plugins run while the descriptor is open.** Plugins are the user's own trusted configuration (item 4), so this is not a finding.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] T5 Judgment — Let the pre-fix CLI finish and observe parser calls without aborting them — the current parser stub stops owner and filesystem refusal cases before the exit-code and staging assertions can establish how the old CLI handled them (`tests/test_review_file_privacy.py:81`, `tests/test_review_file_privacy.py:231`, `tests/test_review_file_privacy.py:293`, `review-red.log:23`).
- [ ] Validation — fitness-to-purpose — Confirm the intended driver hands back files from a private directory on a supported Linux filesystem after the editor exits — the driver controls the approval file’s custody before Autobook receives it (`docs/design/proposals/draft/0005-beancount-ledger.md:3041`, `docs/design/proposals/draft/0005-beancount-ledger.md:3084`).
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — 0 tests ran with the fix applied (pytest exit 1), so the green leg asserted nothing — the test is skipped, deselected (a
- [ ] **No tracker record to check against.** `notes.json` and `sources/` are not in this bundle; the cwd holds only `brief.md` and `dependency-state.json`. So I could not check the problem statement, the claim "PR #158 is merged design text only", or any maintainer constraint against the thread. The problem framing is checked below against the design docs only (0005 §12, threat model, ch.5). Before sign-off, the human should confirm that no thread comment (a failed attempt, a constraint, "fixed in") is being ignored.
- [ ] **The base the brief cites does not exist on `main`.** The brief says `Repo + branch target: Ralphovi/autobook @ main` and "Do must cite path:line on `main` (the folded base, child-1 applied)". It also says "Depends on: 194", but `dependency-state.json` lists 194 as `"state": "PLANNED"`, so it has not landed. On the target there is no `decide` handler in `src/autobook/cli.py`: grepping for `decide|--from` matches nothing. The exit constants are `_EXIT_USAGE 2`, `_EXIT_GATE 3`, `_EXIT_REJECTED 7` and `_EXIT_INTERRUPTED 130` (`cli.py:54-66`), with no exit-5 constant. `src/autobook/pipeline/review_file.py:16` has only `write_review_file`, with no parser. As written, the Reproduction ("on the folded base … run `autobook decide --from FILE`"), the peer citations ("child-1's `decide` handler and its plain read", "child-1's exit-5 constant") and the success criterion "Every child-1 test still passes" all point at code that does not exist on the stated target. Either declare `Stacks on: 194` and use 194's branch as the base, or hold this bundle until 194 merges. Otherwise Do is stranded at the first citation.
- [ ] **The RED leg cannot be computed until child-1 exists.** The Falsifiability section says the red leg "reverts this child's production hunks back to child-1's plain read". Without child-1 on the base there is no plain read to revert to. The FIFO-blocks and accepts-`0640` RED behaviour the brief relies on cannot be checked at Plan or Do. This is the same root cause as the previous finding, but it makes the criterion unfalsifiable rather than just badly cited.
- [ ] **The swap test needs a seam the scope doesn't give it.** The B1 case "a file changed or replaced between the first check and the read" can only be tested deterministically if something can run *between* step 3 and step 4. The Scope names only "a narrow injectable seam" for the owner and type lookups (brief line 28). The brief should say how the test reaches that gap, for example a hook or split function between check and read. Otherwise Do either invents a third seam (unplanned surface) or writes a racy test. The deterministic alternative is to change the file between two calls of a split API. The criterion "one synthetic test per case" can't be met reliably for this case as scoped.
- [ ] **The brief says "before the parse", but 0005 §12 says "the command's first step".** 0005 `:2553-2555` says the inspection happens "as the command's first step (so a file that hangs or is refused never holds the lock, and a refusal recovers and records nothing)". The brief only says "Before the parse, `decide` runs this sequence" (line 19). If child-1's handler opens staging, reads the ledger or the CoA before its read, then putting the check "before the parse" still lets other work happen first. The criterion only asserts "staging byte-identical", which does not catch that. Pin the placement to "first statement of the `decide` handler, before staging/ledger are opened". Line 29 is also garbled ("The check runs directly after the first check"). It presumably means *the read runs directly after the check, with no lock between them*. Fix the wording so Do doesn't misread the ordering.
- [ ] **The docs change overclaims the threat-model item.** Brief line 31: "the threat model's abuse-case item moves from open to built". The item at `docs/design/architecture/14-threat-model.md:154-155` is "**[OPEN]** Abuse-case tests for the review-file parser **and the adapter boundary**". This child builds neither the parser's content abuse cases (out of scope, "child-1's parser owns A1–A5") nor the adapter boundary. Flipping it to built would be false. The hand-back item the brief also cites (`:161-166`) is *already* written as present-tense, not `[OPEN]`. In the same way, ch.5 (`05-building-block-view.md:1129-1131`, `:1607`, `:1653`) already describes `decide` refusing a non-private file with exit 5, so "gains the check as built" is really "extend the existing sentence with ACL / symlink / fs-type / swap and mark it built". Restate the docs delta precisely, or it becomes a drive-by edit to an unrelated `[OPEN]` gap.
- [ ] **No test covers "the check cannot be made".** 0005 `:2591-2592`: "where the check cannot be made, the file is refused, never parsed unchecked". The brief's Invariant repeats this ("If any of that cannot be shown, nothing is parsed"). But B1 has no case for it: `getxattr` raising `ENOTSUP`/`EOPNOTSUPP`, or the injected type lookup failing or raising. Since the brief leaves the type-read mechanism to Do ("no `os.fstatfs` … Do's choice"), a lookup that fails open is the likeliest bug, and nothing in the criterion would catch it. Add one injected-failure refusal case.
- [ ] **The brief cites a rule that doesn't contain the requirement.** The Invariant lists "AGENTS.md *Review interface rules*" as a source. That section (`AGENTS.md:585-606`) covers approval, parse-by-ID and the strict parser, and says nothing about file privacy, ownership or ACLs. The requirement lives only in 0005 §12 and the architecture docs. This is minor, but Do is told to cite peers, and a citation that doesn't support the claim will fail review.
- [ ] C1 Spec — Confirm whether merged or closed work already covers the affected paths before signing off on #195’s scope. The brief identifies #158 as design work, and the supplied Git history contains only the folded base. `brief.md:49`, `docs/design/proposals/draft/0005-beancount-ledger.md:3050`.
- [ ] **Gate evidence, not a code defect: RED/GREEN is unconfirmed.** C4-verify did not run any test: `ERROR: Unknown marker(s) in '-m' expression: applier`, 0 tests ran (`gate-logs/C4-verify.log`). So nothing has shown that the new tests fail with the production hunks reverted to child-1's plain read. Reading the tests, each refusal asserts exit 5, so a plain read that exits 0 would fail them, and the FIFO test is guarded against hanging. Still, that is my reading, not a run. A human should fix the harness's marker expression, or confirm the red leg by hand, before treating the falsifiability criterion as met.

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass (stub oracles).
- Unproven / needs manual run: anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: iterated-to-Do
- Iteration delta (if iterating): Auto-iterate (round 2): rebuilding for the implementation-level findings — T5 Judgment — Let the pre-fix CLI finish and observe parser calls without aborting them — the current parser stub stops owner and filesystem refusal cases before the exit-code and staging assertions can establish how the old CLI handled them (`tests/test_review_file_privacy.py:81`, `tests/test_review_file_privacy.py:231`, `tests/test_review_file_privacy.py:293`, `review-red.log:23`).. Deferred, not addressed here: 8 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-14

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 8 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
