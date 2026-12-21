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
- T2 security-relevant change also updates the threat model: unverifiable — security-relevant paths changed without a threat-model update: docs/design/architecture/14-threat-model.md — decide at s
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review #195 makes `autobook decide --from FILE` check that a handed-back review file is private and stable before using it to record approvals.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm whether merged or closed work already covers the affected paths before signing off on #195’s scope. The brief identifies #158 as design work, and the supplied Git history contains only the folded base. `brief.md:49`, `docs/design/proposals/draft/0005-beancount-ledger.md:3050`. |
| C2 Reproduction (red pre-fix) | PASS | With the production change stashed, the CLI accepted a valid synthetic `0640` review, exited 0 and changed the staged row to approved. `src/autobook/cli.py:448`, `tests/test_review_file_privacy.py:206`. |
| C3 Change | PASS | The privacy check enters through `decide` before configuration or ledger loading, and the existing parser and staging workflow receives only bytes returned by the checked descriptor’s read. `src/autobook/cli.py:448`, `src/autobook/cli.py:474`. |
| C4 Verification (red→green) | NEEDS-HUMAN | Confirm the complete red→green run on a host with a second mapped UID/GID and a valid pytest marker expression. The `0640` CLI check flipped to exit 5 with byte-identical staging, four ACL fixtures were blocked locally, and the frozen verification wrapper ran zero tests. `tests/test_review_file_privacy.py:112`, `gate-logs/C4-verify.log:10`. |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Give initial inspection errors the privacy-refusal exit code. Injected `lstat` EIO and EACCES each produced generic exit 2, so drivers cannot handle these uncheckable hand-backs through their exit-5 refusal path. `src/autobook/pipeline/handback.py:106`, `src/autobook/cli.py:451`, `docs/design/proposals/draft/0005-beancount-ledger.md:3088`. |
| T1 Structure | PASS | Descriptor ownership and Linux inspection stay in the standard-library hand-back module, with the CLI owning the descriptor lifetime and exit mapping. `src/autobook/pipeline/handback.py:55`, `src/autobook/cli.py:448`. |
| T2 Shape | NEEDS-HUMAN | Decide whether to update the scanner threat model in #195 so security reviewers see the enforced hand-back boundary. The architecture chapter records it as built, while the scanner summary still says the file is read plainly. `docs/design/architecture/14-threat-model.md:179`, `.oss-scanner/threat_model.md:446`, `gate-logs/T2-threat-model.log:10`. |
| T3 Runtime | PASS | The patched CLI returned promptly for a FIFO, accepted a private file on real tmpfs, and refused between-step changes. The descriptor read remains bounded by the parser limit. `tests/test_review_file_privacy.py:148`, `tests/test_review_file_privacy.py:253`, `tests/test_review_file_privacy.py:436`, `src/autobook/cli.py:476`. |
| T4 Contribution | N/A | Contribution artifacts are drafted after Check and the substantive audit runs at publish. `gate-logs/T4-contribution.log:10`. |
| T5 Judgment | NEEDS-HUMAN [impl] | Make the pre-fix owner and filesystem refusal cases reach `decide` so they test its old behavior. Their lookup seams import the stashed module first, and the red run hit `ModuleNotFoundError` before either assertion. `tests/test_review_file_privacy.py:103`, `tests/test_review_file_privacy.py:213`, `tests/test_review_file_privacy.py:275`. |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm that supported drivers can hand back a private file on an accepted filesystem after the editor exits and keep it stable while the writer lock remains pending under #38. The metadata comparison has filesystem timestamp granularity limits. `docs/design/proposals/draft/0005-beancount-ledger.md:3071`, `docs/design/architecture/14-threat-model.md:179`. |

### Evidence

- The target matched the supplied patch. I stashed the two production paths and left the test and fixture changes in place for pytest. The privacy suite on the folded base reported 52 failures and 5 passes, including 29 in-test missing-module failures and three ACL fixture errors. After restoring the patch, the three touched test modules reported 164 passes and four ACL fixture errors. The FIFO red leg failed through its timeout guard. The separate CLI run verified that the patch refused the same `0640` input with exit 5, left the row pending and preserved staging byte for byte. `tests/test_review_file_privacy.py:129`, `tests/test_review_file_privacy.py:204`, `tests/test_review_file_privacy.py:457`.
- The sandbox maps only UID/GID 1000. The kernel rejected the ACL fixtures’ alternate IDs with `EINVAL`. All four cases passed in a supplemental run with the fixture IDs substituted in memory to use the mapped ID. That run exercised real POSIX ACL xattrs on tmpfs with named entries and a zero mask. The frozen CI run shows all 57 privacy cases passing with the shipped fixtures. `tests/test_review_file_privacy.py:112`, `tests/test_review_file_privacy.py:225`, `tests/test_review_file_privacy.py:386`, `gate-logs/C4-ci.log:86`.
- Local `nox -s gate` passed format, lint, types, licences, spelling and docs. Its test session reported 2,285 passes, 15 deselections, four ACL fixture failures, and one failure and 99 setup errors caused by denied Paperless loopback sockets. Frozen CI reported 2,389 passes and 15 deselections. Local pytest collected 2,404 tests. Docker access was denied locally and the frozen container log reports 2,401 collected. I also reproduced the frozen verifier’s unknown-`applier` error directly with pytest. `gate-logs/C4-ci.log:102`, `gate-logs/C4-ci.log:132`, `gate-logs/C4-testenv-collect.log:10`, `gate-logs/C4-testenv-collect.log:41`, `gate-logs/C4-verify.log:11`, `pyproject.toml:155`.
- I checked Git history by all seven paths in `patch.diff`. The two architecture files, CLI and two existing test files resolve to the single folded-base commit. Both added paths have no prior entry there. Remote refs and closed or rejected work were unavailable in the review bundle. `brief.md:3`, `brief.md:49`.

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — issue #195 (review-file hand-back privacy check)

**Verdict: I tried to refute the fix and could not.** Nothing below blocks it. The fix and
its tests hold up against every attack I made. The notes are advisory only.

## The evidence

- **The C4-verify gate's "unverifiable" result is a harness fault, not a weak test.**
  `gate-logs/C4-verify.log` shows pytest exiting 4 with `Unknown marker(s) in '-m' expression: applier`.
  The run-verify script passes `-m 'not applier'`, but `target/pyproject.toml:159-161`
  registers only `live_paperless`, and `--strict-markers` is on. So the gate never ran a test.
  I re-ran the red→green proof myself, in a scratch venv with `beancount` 3.2.3 and
  pytest 9.2.0, on tmpfs:
  - **Green** (target as patched): `tests/test_review_file_privacy.py`, `tests/test_decide.py`
    and `tests/test_skeleton.py` give 167 passed and 1 failed. The one failure is
    `test_corrections_become_corrected_index_rows_never_corpus_rows`, which needs `numpy`.
    numpy is missing from my venv, and that test has nothing to do with this diff.
    `gate-logs/C4-ci.log:88,102` shows the whole suite green on the builder's host
    (2389 passed).
  - **Red**: I took a scratch copy, set `src/autobook/cli.py` back to child-1's plain
    `open(...).read`, and removed `pipeline/handback.py`. Result: 52 failed, 5 passed. The
    5 that pass are the accept-path tests, which child-1 also passes, as it should. Every
    refusal fails, and the decide-level ones fail as ordinary assertions: exit 0 where 5 is
    expected. The FIFO test fails through its SIGALRM guard
    (`tests/test_review_file_privacy.py:553-566`) and does not hang.
- **The tests go through the production code, not a copy.** The owner and type
  injections patch module globals that `_checked`/`read` look up at call time
  (`src/autobook/pipeline/handback.py:331,361,368`). The ACL refusals use a real kernel
  `setxattr` with a mask-0 named entry (`tests/test_review_file_privacy.py:649-654`). The
  placement test runs against a missing configuration or ledger and a missing store
  (`:765-782`). The swap-during-ledger-load test patches `reader.read`, which
  `cli.py:216` looks up through the module (`:881-898`). I found no test that passes by
  tautology.

## The fix — attacks tried, none landed

- **Symlink, FIFO or device swapped in between `lstat` and `open`.** `O_NOFOLLOW` gives
  `ELOOP`, which is refused. `O_NONBLOCK` stops a FIFO from blocking, and the `fstat`
  then refuses it (`handback.py:302-307,347,360`). Both cases are tested (`:747-762`).
  A device swapped into that window does get opened, even though the comment at
  `handback.py:300` says "a device is never opened". 0005 §12
  (`0005-beancount-ledger.md:3053-3055`) makes that window the driver's duty, so this is
  not a defect.
- **ACL checks.** I tried a masked named user, a masked named group, an NFSv4 xattr, an
  unknown ACL version, and a `getxattr` failing with `EOPNOTSUPP` or `EIO`. All are
  refused (`handback.py:373-387`). A mask-only ACL is mode-equivalent, so the kernel never
  stores it. If it did, the check would refuse it (`0x10` is not in `_BASE_TAGS`), which
  is the safe direction.
- **Type lookup.** The patch reads the mount ID from `/proc/self/fdinfo` and looks it up
  in `mountinfo` (`handback.py:275-291`). That uses the descriptor, not the path, as the
  brief requires. A missing `/proc`, an unlisted mount or a missing `mnt_id` all raise
  `OSError`, which is refused ("cannot be checked"). FUSE (`fuse.*`), overlay and NFS
  types are not in the list (`:228`).
- **Changes between check and read.** The patch compares owner, mode, size, mtime_ns and
  ctime_ns, and re-checks dev/ino with `lstat` (`handback.py:324-335`). An in-place
  rewrite of the same length inside the timestamp granularity can still pass. 0005
  (`:3080-3082`) accepts that residual explicitly, so it is not a refutation. Only the
  owner, root, or a writer holding a descriptor opened while the file was still writable
  can make such a change.
- **Closed standard descriptors.** `F_DUPFD_CLOEXEC` moves the descriptor to 3 or above
  (`handback.py:348-355`), and the tests cover a closed fd 1 and a closed fd 2.
- **Descriptor leak or exception paths.** `check` closes the descriptor on any
  exception, including Ctrl-C (`:308-314`). `HandedBack.__exit__` closes it in the CLI
  (`cli.py:457-458`).

## Things the reviewer might have taken on trust (none is a NEEDS-HUMAN)

- **Exit code for `lstat` errors.** `cli.py:455-456` maps every `lstat` `OSError` to
  exit 2, not just "not found". For example, `decide --from /root/x.review` (an
  unsearchable parent directory) exits 2 with "Permission denied". The new doc text
  (`05-building-block-view.md:1352-1353`, "a `FILE` that `lstat` does not find") only
  loosely covers that. Nothing is parsed or recorded, so the brief's invariant still
  holds. This is a wording nit, not a defect.
- **`test_decide.py` now depends on the host file system.** `tests/test_decide.py:163`
  sets the file to 0600, and the real type lookup then runs, so child-1's whole `decide`
  suite assumes pytest's temporary directory is on tmpfs, ext2/3/4, xfs or btrfs. On a
  developer host with ZFS or overlay `/tmp`, or with `--basetemp` on NFS, every
  accept-path test there exits 5. The brief accepted this environment shape ("External
  dependencies") and CI runners satisfy it. I record it here only so it is not a surprise
  later.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory): review-file hand-back privacy check (#195)

**Attacker-reachable inputs this diff touches:** the review file handed back to `autobook decide --from FILE` (threat model *Where untrusted input enters* item 5). Here the threat is its **container**, not its text: the file's owner, mode, ACL, type, file system and identity over time. Anyone who can write to it can forge an approval. Other local users can reach it, and so can a driver that stores it badly. The parser (content) is child-1's and was not re-reviewed.

## What I checked (target source with the patch applied)

- **Placement.** `handback.check` is the first statement of `_decide` (`src/autobook/cli.py:448-457`). It runs before `configuration.load`, the ledger reader and staging. A refusal returns exit 5 and opens nothing. `test_a_refused_file_opens_no_store_and_reads_no_ledger` covers this.
- **Type and symlink.** `os.lstat` plus `_require_regular` run before any open (`src/autobook/pipeline/handback.py:105`). The file is then opened once with `O_NOFOLLOW | O_NONBLOCK` (`handback.py:155`), and an `ELOOP` from a symlink swapped in after the `lstat` is refused (`handback.py:108-111`). A FIFO swapped in opens without blocking, and `fstat` then refuses it (`handback.py:166`). A device swapped in between the `lstat` and the open would be opened `O_RDONLY`. 0005 §12 explicitly leaves that window to the driver, so it is not a finding.
- **Owner and mode.** `owner_of(fstat) == os.getuid()` and `mode & 0o077 == 0` are checked on the descriptor, not the path (`handback.py:167-171`).
- **ACL** (`handback.py:181-196`):
  - An `nfs4_acl` in `listxattr` is refused.
  - In `posix_acl_access`, any tag other than USER_OBJ, GROUP_OBJ or OTHER is refused. That includes a named-user entry with permissions 0 under a mask, and a bare MASK entry, which is refused conservatively.
  - A wrong version or a ragged length is refused.
  - `ENODATA` alone counts as "no ACL". Any other errno raises and becomes "cannot be checked" (`handback.py:115-118`).
  - I checked the little-endian layout against `posix_acl_xattr.h` (version `u32` = 2; tag `u16`, perm `u16`, id `u32`), and it matches.
- **File system** (`handback.py:79-95`). The mount ID comes from `/proc/self/fdinfo/<fd>` and its type from `/proc/self/mountinfo`, so the lookup goes through the descriptor and never back to the path. I checked whether a crafted mount point could spoof the type through `partition(b" - ")`. It cannot: the kernel escapes spaces in mountinfo path fields as `\040`, so `" - "` only appears as the separator. FUSE (`fuse.*`, `fuseblk`), `overlay` and `nfs` are not in the set and are refused. A missing `mnt_id` or mount line raises `ENOENT` and the file is refused.
- **Swap and change** (`handback.py:123-142`). The file is read through the checked descriptor only. After the read, `fstat` is compared on owner, mode, size, `mtime_ns` and `ctime_ns`, and `lstat(path)` is compared on dev and ino. An in-place write between the steps changes `ctime`, and a rename over the path changes the inode; both are refused. A same-length edit within the timestamp granularity can pass. 0005 §12 documents that as defence in depth and the driver's duty, so it is not a finding.
- **Leakage.** Refusal messages carry only a fixed reason, the octal mode and `strerror` (`handback.py:51, 170, 210-211`). They never include file content or the path. No log or model path is touched.
- **Descriptor hygiene.**
  - The descriptor is closed on every exit: on a `_checked` failure (`handback.py:114`) and by the `with handed:` block in `cli.py`.
  - The checked descriptor is kept above stdio with `F_DUPFD_CLOEXEC`, so it cannot be the descriptor that `decide` later points stdout at (`handback.py:156-162`). `test_a_command_started_with_a_standard_descriptor_closed_reads_the_file` covers this.
- **Tests.** `tests/test_review_file_privacy.py` has a synthetic test for every refusal case in the brief. That includes the mask-0 named-user ACL, the NFSv4 ACL, an unknown ACL form, a lookup that cannot be made, the swaps between `lstat` and open, the swaps and changes between the steps, and the placement test. All of them pass in `gate-logs/C4-ci.log:88` (2389 passed). The tests use only synthetic data.

**Verdict on the code:** I found no exploitable finding in the production change. It implements the 0005 §12 check as specified.

## Findings

- NEEDS-HUMAN [impl] — **Not rated (documentation; no ledger or privacy outcome on the scale).** `.oss-scanner/threat_model.md:446-448` still says "Autobook will check the file it is handed back (designed only; today it is read plainly)". That file's own rule is that "each change that lands code updates this file to describe the code". After this patch the statement is false, and a later reviewer would treat a working check as a known gap. The T2 gate flags the same thing (`gate-logs/T2-threat-model.log`). Fix: rewrite the sentence in the present tense, listing the regular file, owner, `& 0o077`, POSIX and NFSv4 ACL, `O_NOFOLLOW`/`O_NONBLOCK`, accepted file-system types, the swap re-check and the "cannot be checked" refusals. Name `tests/test_review_file_privacy.py`, and say that step B runs without the writer lock until #38. The *Known gaps* bullet at `:907-908` already reads correctly.
- NEEDS-HUMAN [human] — **Gate evidence, not a code defect: RED/GREEN is unconfirmed.** C4-verify did not run any test: `ERROR: Unknown marker(s) in '-m' expression: applier`, 0 tests ran (`gate-logs/C4-verify.log`). So nothing has shown that the new tests fail with the production hunks reverted to child-1's plain read. Reading the tests, each refusal asserts exit 5, so a plain read that exits 0 would fail them, and the FIFO test is guarded against hanging. Still, that is my reading, not a run. A human should fix the harness's marker expression, or confirm the red leg by hand, before treating the falsifiability criterion as met.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Confirm whether merged or closed work already covers the affected paths before signing off on #195’s scope. The brief identifies #158 as design work, and the supplied Git history contains only the folded base. `brief.md:49`, `docs/design/proposals/draft/0005-beancount-ledger.md:3050`.
- [ ] C4 Verification (red→green) — Confirm the complete red→green run on a host with a second mapped UID/GID and a valid pytest marker expression. The `0640` CLI check flipped to exit 5 with byte-identical staging, four ACL fixtures were blocked locally, and the frozen verification wrapper ran zero tests. `tests/test_review_file_privacy.py:112`, `gate-logs/C4-verify.log:10`.
- [ ] C5 Causal adequacy — Give initial inspection errors the privacy-refusal exit code. Injected `lstat` EIO and EACCES each produced generic exit 2, so drivers cannot handle these uncheckable hand-backs through their exit-5 refusal path. `src/autobook/pipeline/handback.py:106`, `src/autobook/cli.py:451`, `docs/design/proposals/draft/0005-beancount-ledger.md:3088`.
- [ ] T2 Shape — Decide whether to update the scanner threat model in #195 so security reviewers see the enforced hand-back boundary. The architecture chapter records it as built, while the scanner summary still says the file is read plainly. `docs/design/architecture/14-threat-model.md:179`, `.oss-scanner/threat_model.md:446`, `gate-logs/T2-threat-model.log:10`.
- [ ] T5 Judgment — Make the pre-fix owner and filesystem refusal cases reach `decide` so they test its old behavior. Their lookup seams import the stashed module first, and the red run hit `ModuleNotFoundError` before either assertion. `tests/test_review_file_privacy.py:103`, `tests/test_review_file_privacy.py:213`, `tests/test_review_file_privacy.py:275`.
- [ ] Validation — fitness-to-purpose — Confirm that supported drivers can hand back a private file on an accepted filesystem after the editor exits and keep it stable while the writer lock remains pending under #38. The metadata comparison has filesystem timestamp granularity limits. `docs/design/proposals/draft/0005-beancount-ledger.md:3071`, `docs/design/architecture/14-threat-model.md:179`.
- [ ] **Not rated (documentation; no ledger or privacy outcome on the scale).** `.oss-scanner/threat_model.md:446-448` still says "Autobook will check the file it is handed back (designed only; today it is read plainly)". That file's own rule is that "each change that lands code updates this file to describe the code". After this patch the statement is false, and a later reviewer would treat a working check as a known gap. The T2 gate flags the same thing (`gate-logs/T2-threat-model.log`). Fix: rewrite the sentence in the present tense, listing the regular file, owner, `& 0o077`, POSIX and NFSv4 ACL, `O_NOFOLLOW`/`O_NONBLOCK`, accepted file-system types, the swap re-check and the "cannot be checked" refusals. Name `tests/test_review_file_privacy.py`, and say that step B runs without the writer lock until #38. The *Known gaps* bullet at `:907-908` already reads correctly.
- [ ] **Gate evidence, not a code defect: RED/GREEN is unconfirmed.** C4-verify did not run any test: `ERROR: Unknown marker(s) in '-m' expression: applier`, 0 tests ran (`gate-logs/C4-verify.log`). So nothing has shown that the new tests fail with the production hunks reverted to child-1's plain read. Reading the tests, each refusal asserts exit 5, so a plain read that exits 0 would fail them, and the FIFO test is guarded against hanging. Still, that is my reading, not a run. A human should fix the harness's marker expression, or confirm the red leg by hand, before treating the falsifiability criterion as met.
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — 0 tests ran with the fix applied (pytest exit 1), so the green leg asserted nothing — the test is skipped, deselected (a
- [ ] T2 security-relevant change also updates the threat model unverifiable — security-relevant paths changed without a threat-model update: docs/design/architecture/14-threat-model.md — decide at s
- [ ] **No tracker record to check against.** `notes.json` and `sources/` are not in this bundle; the cwd holds only `brief.md` and `dependency-state.json`. So I could not check the problem statement, the claim "PR #158 is merged design text only", or any maintainer constraint against the thread. The problem framing is checked below against the design docs only (0005 §12, threat model, ch.5). Before sign-off, the human should confirm that no thread comment (a failed attempt, a constraint, "fixed in") is being ignored.
- [ ] **The base the brief cites does not exist on `main`.** The brief says `Repo + branch target: Ralphovi/autobook @ main` and "Do must cite path:line on `main` (the folded base, child-1 applied)". It also says "Depends on: 194", but `dependency-state.json` lists 194 as `"state": "PLANNED"`, so it has not landed. On the target there is no `decide` handler in `src/autobook/cli.py`: grepping for `decide|--from` matches nothing. The exit constants are `_EXIT_USAGE 2`, `_EXIT_GATE 3`, `_EXIT_REJECTED 7` and `_EXIT_INTERRUPTED 130` (`cli.py:54-66`), with no exit-5 constant. `src/autobook/pipeline/review_file.py:16` has only `write_review_file`, with no parser. As written, the Reproduction ("on the folded base … run `autobook decide --from FILE`"), the peer citations ("child-1's `decide` handler and its plain read", "child-1's exit-5 constant") and the success criterion "Every child-1 test still passes" all point at code that does not exist on the stated target. Either declare `Stacks on: 194` and use 194's branch as the base, or hold this bundle until 194 merges. Otherwise Do is stranded at the first citation.
- [ ] **The RED leg cannot be computed until child-1 exists.** The Falsifiability section says the red leg "reverts this child's production hunks back to child-1's plain read". Without child-1 on the base there is no plain read to revert to. The FIFO-blocks and accepts-`0640` RED behaviour the brief relies on cannot be checked at Plan or Do. This is the same root cause as the previous finding, but it makes the criterion unfalsifiable rather than just badly cited.
- [ ] **The swap test needs a seam the scope doesn't give it.** The B1 case "a file changed or replaced between the first check and the read" can only be tested deterministically if something can run *between* step 3 and step 4. The Scope names only "a narrow injectable seam" for the owner and type lookups (brief line 28). The brief should say how the test reaches that gap, for example a hook or split function between check and read. Otherwise Do either invents a third seam (unplanned surface) or writes a racy test. The deterministic alternative is to change the file between two calls of a split API. The criterion "one synthetic test per case" can't be met reliably for this case as scoped.
- [ ] **The brief says "before the parse", but 0005 §12 says "the command's first step".** 0005 `:2553-2555` says the inspection happens "as the command's first step (so a file that hangs or is refused never holds the lock, and a refusal recovers and records nothing)". The brief only says "Before the parse, `decide` runs this sequence" (line 19). If child-1's handler opens staging, reads the ledger or the CoA before its read, then putting the check "before the parse" still lets other work happen first. The criterion only asserts "staging byte-identical", which does not catch that. Pin the placement to "first statement of the `decide` handler, before staging/ledger are opened". Line 29 is also garbled ("The check runs directly after the first check"). It presumably means *the read runs directly after the check, with no lock between them*. Fix the wording so Do doesn't misread the ordering.
- [ ] **The docs change overclaims the threat-model item.** Brief line 31: "the threat model's abuse-case item moves from open to built". The item at `docs/design/architecture/14-threat-model.md:154-155` is "**[OPEN]** Abuse-case tests for the review-file parser **and the adapter boundary**". This child builds neither the parser's content abuse cases (out of scope, "child-1's parser owns A1–A5") nor the adapter boundary. Flipping it to built would be false. The hand-back item the brief also cites (`:161-166`) is *already* written as present-tense, not `[OPEN]`. In the same way, ch.5 (`05-building-block-view.md:1129-1131`, `:1607`, `:1653`) already describes `decide` refusing a non-private file with exit 5, so "gains the check as built" is really "extend the existing sentence with ACL / symlink / fs-type / swap and mark it built". Restate the docs delta precisely, or it becomes a drive-by edit to an unrelated `[OPEN]` gap.
- [ ] **No test covers "the check cannot be made".** 0005 `:2591-2592`: "where the check cannot be made, the file is refused, never parsed unchecked". The brief's Invariant repeats this ("If any of that cannot be shown, nothing is parsed"). But B1 has no case for it: `getxattr` raising `ENOTSUP`/`EOPNOTSUPP`, or the injected type lookup failing or raising. Since the brief leaves the type-read mechanism to Do ("no `os.fstatfs` … Do's choice"), a lookup that fails open is the likeliest bug, and nothing in the criterion would catch it. Add one injected-failure refusal case.
- [ ] **The brief cites a rule that doesn't contain the requirement.** The Invariant lists "AGENTS.md *Review interface rules*" as a source. That section (`AGENTS.md:585-606`) covers approval, parse-by-ID and the strict parser, and says nothing about file privacy, ownership or ACLs. The requirement lives only in 0005 §12 and the architecture docs. This is minor, but Do is told to cite peers, and a citation that doesn't support the claim will fail review.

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
- Iteration delta (if iterating): Auto-iterate (round 1): rebuilding for the implementation-level findings — C4 Verification (red→green) — Confirm the complete red→green run on a host with a second mapped UID/GID and a valid pytest marker expression. The `0640` CLI check flipped to exit 5 with byte-identical staging, four ACL fixtures were blocked locally, and the frozen verification wrapper ran zero tests. `tests/test_review_file_privacy.py:112`, `gate-logs/C4-verify.log:10`.; C5 Causal adequacy — Give initial inspection errors the privacy-refusal exit code. Injected `lstat` EIO and EACCES each produced generic exit 2, so drivers cannot handle these uncheckable hand-backs through their exit-5 refusal path. `src/autobook/pipeline/handback.py:106`, `src/autobook/cli.py:451`, `docs/design/proposals/draft/0005-beancount-ledger.md:3088`.; T2 Shape — Decide whether to update the scanner threat model in #195 so security reviewers see the enforced hand-back boundary. The architecture chapter records it as built, while the scanner summary still says the file is read plainly. `docs/design/architecture/14-threat-model.md:179`, `.oss-scanner/threat_model.md:446`, `gate-logs/T2-threat-model.log:10`.; T5 Judgment — Make the pre-fix owner and filesystem refusal cases reach `decide` so they test its old behavior. Their lookup seams import the stashed module first, and the red run hit `ModuleNotFoundError` before either assertion. `tests/test_review_file_privacy.py:103`, `tests/test_review_file_privacy.py:213`, `tests/test_review_file_privacy.py:275`.; **Not rated (documentation; no ledger or privacy outcome on the scale).** `.oss-scanner/threat_model.md:446-448` still says "Autobook will check the file it is handed back (designed only; today it is read plainly)". That file's own rule is that "each change that lands code updates this file to describe the code". After this patch the statement is false, and a later reviewer would treat a working check as a known gap. The T2 gate flags the same thing (`gate-logs/T2-threat-model.log`). Fix: rewrite the sentence in the present tense, listing the regular file, owner, `& 0o077`, POSIX and NFSv4 ACL, `O_NOFOLLOW`/`O_NONBLOCK`, accepted file-system types, the swap re-check and the "cannot be checked" refusals. Name `tests/test_review_file_privacy.py`, and say that step B runs without the writer lock until #38. The *Known gaps* bullet at `:907-908` already reads correctly.. Deferred, not addressed here: 10 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-14

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 8 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
