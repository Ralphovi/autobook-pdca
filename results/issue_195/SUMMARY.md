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

Review #195 adds a privacy check to `autobook decide --from FILE` so a saved review can authorize decisions only after the hand-back passes inspection.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm merged and closed or rejected work by affected path — §12 defines the refusal contract, but the path-scoped Git query returned only the synthetic base and the brief cites only #158 as prior art. `docs/design/proposals/draft/0005-beancount-ledger.md:3050`, `brief.md:49` |
| C2 Reproduction (red pre-fix) | PASS | With the production changes stashed, the `0640` test observed exit 0, one parser call, and changed staging, reproducing the unintended approval. `tests/test_review_file_privacy.py:237`, `review-red.log:22` |
| C3 Change | PASS | The privacy check covers `decide` and `decide --check`, preserves the parser and staging decision rules, and leaves `apply` and the writer lock to their tracked scope. `src/autobook/cli.py:448`, `src/autobook/cli.py:474`, `docs/design/architecture/14-threat-model.md:179` |
| C4 Verification (red→green) | PASS | After the red CLI assertions, restoring the patch passed all 171 focused tests, including all 60 privacy cases on tmpfs with real POSIX ACLs. Frozen CI passed 2,392 tests and the container collected 2,404. `review-red.log:739`, `review-green.log:4`, `gate-logs/C4-ci.log:102`, `gate-logs/C4-testenv-collect.log:41` |
| C5 Causal adequacy | PASS | The CLI requires a checked byte source and rejects uncheckable metadata and descriptor or path changes before parsing, addressing the source of the unintended approval. `src/autobook/pipeline/handback.py:99`, `src/autobook/pipeline/handback.py:128`, `src/autobook/cli.py:475` |
| T1 Structure | PASS | Early refusals bypass configuration, ledger, and staging. Refusals during the read still precede parsing and any access to staging. `src/autobook/cli.py:448`, `src/autobook/cli.py:465`, `src/autobook/cli.py:499`, `tests/test_review_file_privacy.py:424` |
| T2 Shape | PASS | The architecture and scanner threat models now record the enforced privacy boundary, the driver's duties, and the lock deferred to #38. The target diff confirms the touch gate. `docs/design/architecture/14-threat-model.md:173`, `.oss-scanner/threat_model.md:446`, `gate-logs/T2-threat-model.log:10` |
| T3 Runtime | PASS | The FIFO tests completed, the read stays within the parser's byte limit plus one, and the descriptor survived closed standard descriptors and closed on exit. `src/autobook/cli.py:476`, `src/autobook/pipeline/handback.py:156`, `tests/test_review_file_privacy.py:221`, `tests/test_review_file_privacy.py:508` |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The gate deferred the substantive audit to its publish run. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | PASS | The owner and mount refusal tests now observe a completed pre-fix CLI run that parsed and recorded the file, and the CLI replacement test independently demonstrates the change in behavior. `tests/test_review_file_privacy.py:82`, `tests/test_review_file_privacy.py:540`, `review-red.log:126`, `review-red.log:257`, `review-red.log:672` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm the driver's supported local storage, completed-save and cleanup workflow, and acceptance of the writer lock deferred to #38 — those conditions define when a saved review is a trustworthy approval. `docs/design/proposals/draft/0005-beancount-ledger.md:3041`, `docs/design/proposals/draft/0005-beancount-ledger.md:3079`, `docs/design/architecture/14-threat-model.md:179` |

The frozen verification wrapper ran zero tests because strict pytest marker validation rejected `applier`. The independent run invoked pytest directly with the project's configuration. Of 50 pre-fix failures, 35 were CLI assertions. Fourteen were direct imports of the new module and one was the skeleton inventory check. The patched target was restored and checked against `patch.diff`. `gate-logs/C4-verify.log:11`, `pyproject.toml:155`, `review-red.log:689`, `review-green.log:4`

The local `nox -s gate` rerun passed format, lint, types, licences, spelling, and docs. Its suite passed 2,292 tests, with 100 Paperless outcomes blocked by socket permissions. The frozen CI log records those tests passing. Docker socket access was also denied locally, so the container import result comes from the frozen log, supported by a local runtime-dependency-only run that collected the same 2,404 tests. `review-ci.log:126`, `review-ci.log:3796`, `review-ci.log:3828`, `gate-logs/C4-ci.log:102`, `gate-logs/C4-testenv-collect.log:41`, `review-collect.log:2422`

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — #195 review-file hand-back privacy check

**Verdict: I tried to refute the evidence, the fix and the verdict, and could not.** Nothing here needs to go back to Do. I found no NEEDS-HUMAN item about the fix.

## The evidence (red→green), re-run here

- `gate-logs/C4-verify.log:10-15` is *unverifiable* because of a harness fault, not because of the patch. The wrapper passed `-m 'not applier'`, but `pyproject.toml:158-161` registers no `applier` marker and runs with `--strict-markers`, so pytest exited 4 and ran 0 tests. I re-ran the proof myself against `$PDCA_TARGET`, using the gate's own `test-3-14` interpreter with `PYTHONPATH=src`, so the target's `src/autobook` was imported:
  - **Green:** `tests/test_review_file_privacy.py` + `tests/test_decide.py` → **167 passed**. This includes the three real `os.setxattr` mask-0 named-user/group ACL cases, which the iteration-1 note said were blocked here.
  - **Red:** in a sandbox copy with the `src/autobook/cli.py` hunk reversed and `pipeline/handback.py` removed → **49 failed, 11 passed**. The 11 that pass are exactly the *accepted* cases (private file, other xattr, base-only ACL, 6 accepted types, 2 closed-descriptor cases), which should pass before the fix. The CLI refusal cases fail as **assertions**, not import errors: `{'exit': 0, 'times parsed': 1, 'staging unchanged': False} != {'exit': 5, ...}`. That covers owner, FIFO, `ramfs`, NFSv4 ACL, ACL `ENOTSUP` and `lstat` `EIO`. So the iteration-1/2 T5 finding (red stopped by `ModuleNotFoundError` or a parser stub) is fixed. `_inject` (`tests/test_review_file_privacy.py:122`) is a no-op only when the module itself is missing. The watched parser in `refused()` (`tests/test_review_file_privacy.py:82`) lets the old CLI run to exit 0. The FIFO test (`:286`) is fed by a non-blocking writer and does not hang on the red leg.
  - The module-level swap tests (`CHANGES`, `tests/test_review_file_privacy.py:495`) fail on the red leg because the module is missing. The brief says they are module-level by design, and the CLI-level swap test (`test_decide_refuses_a_file_replaced_while_it_loads_the_ledger`) fails on red as an assertion.
- The tests use the **production path**: `cli.main(["decide", ...])` → `handback.check` / `handback.read` (`src/autobook/cli.py:448-458`, `:476`). The only injections are the two brief-sanctioned seams (`owner_of`, `filesystem_type`) and `os.*` error injection. The default accepted case runs the real type lookup. I found no tautology or parallel re-implementation.
- **Not a finding, a note on the verdict:** `check-gates.json` reports `"overall": "pass"` while the gating `C4-verify` row is `unverifiable`. Taken alone, that claim is not justified, because the gate never asserted anything. My re-run above closes the gap for this round. The missing marker registration (`applier`) is a harness issue outside this diff.

## The fix — attempts that did not break it

- **Type lookup by descriptor** (`src/autobook/pipeline/handback.py:80`): checked on this host against `findmnt`. A file in `$HOME` → `ext4`, `/etc/hostname` → `ext4`, the sandbox → `tmpfs`, `/proc` → `proc`, `/sys` → `sysfs`. All matched. Mount-point escapes (`\040`) cannot fake the ` - ` separator. A missing `/proc` raises `OSError`, which is refused as uncheckable (exit 5).
- **TOCTOU between `lstat` and open** (`handback.py:99-125`): FIFO or symlink swapped in → `O_NONBLOCK` and `O_NOFOLLOW`, then `fstat` refuses; the test exercises both. A file that vanishes before the open → exit 5 "cannot be opened", which errs on the safe side.
- **Swap between check and read** (`handback.py:128-146`, `_state` `:211`): a chmod/ACL change and revert, or a same-size rewrite with mtime restored, all change ctime, so they are caught. A same-length edit within ext2/3 1-second timestamp granularity could pass. Proposal 0005 already concedes that explicitly (`docs/design/proposals/draft/0005-beancount-ledger.md:3080-3083`, "a defence in depth, not a proof"), so it is not a refutation.
- **Standard descriptors** (`handback.py:159`): opened at fd 0-2 → moved to ≥3 with `F_DUPFD_CLOEXEC` before `_stdout_kept` `dup2`s onto 1. The tests cover both the `>&-` and `2>&-` cases. `os.open` descriptors are non-inheritable, so ledger plugins' child processes cannot inherit the descriptor.
- **ACL parsing** (`handback.py:184-198`): any tag outside `{USER_OBJ, GROUP_OBJ, OTHER}`, including a lone `MASK`, an unknown header or a ragged length, is treated as an ACL. Only `ENODATA` counts as "no ACL", so `ENOTSUP` and `EIO` are refused.
- **Placement**: the check is the handler's first statement, before `configuration.load` (`cli.py:448-458`). The placement test, with no configuration and with the ledger and store absent, gets exit 5, not 2.
- **Test environment**: the `book` container mounts `/tmp` as tmpfs (`testenv/compose.yaml:40-41`). Child-1's `test_decide.py`, which now goes through the hand-back check (`tests/test_decide.py` `chmod 0600`), therefore does not break on an overlay root.

## Residual, already declared (not raised again)

- `src/autobook/cli.py:476`: step B runs after the ledger load but before `_decided`'s `BEGIN IMMEDIATE`, with no writer lock. The brief, the threat model and ch.5 all state this as the #38 gap, so per the rubric it counts as a settled deferral.
<!-- pdca:leaf-complete -->

### Advisory — security-review

# Advisory security review — #195 review-file hand-back privacy check

**Attacker-reachable inputs this diff touches:** the review file as handed back (threat model *Where untrusted input enters* item 5). This covers its path, its file type, owner, mode, ACL and file-system metadata, and the window between the check and the read. The diff does not touch the file's parsed content (child-1's parser owns that), OFX input, the model adapter, paperless or any ledger write.

## Findings

No finding is rated on the threat model's severity scale. What I checked:

- **Refusals before any work** (`src/autobook/cli.py:452`). `handback.check` is the handler's first statement. A `RefusedError` returns exit 5 before `configuration.load`, `_read_ledger` or staging are reached, so a refused file opens no store and reads no ledger. `tests/test_review_file_privacy.py` tests this, including with the ledger and store absent. The only exit-2 path is `FileNotFoundError` from the first `lstat` (`src/autobook/pipeline/handback.py:105-108`). Every other `lstat`, open, `fstat`, xattr or mount-lookup failure becomes a refusal (`handback.py:109-126`), so the check fails closed.
- **Type and symlink races** (`handback.py:112-120`, `:155-165`). `lstat` refuses links and non-regular files before any open. A link swapped in afterwards fails at the open with `ELOOP` (`O_NOFOLLOW`). A FIFO swapped in cannot block (`O_NONBLOCK`) and is refused by the `fstat` in `_checked`. A device swapped in between `lstat` and `open` would be opened once before the `fstat` refusal. That needs a device node the attacker can place in the user's directory. An unprivileged attacker cannot create one with mknod, and with `protected_hardlinks` set cannot hard-link one they don't own. This is the leftover race the brief accepts, so I'm not raising it.
- **Owner, mode and ACL** (`handback.py:168-197`). The owner is compared with `os.getuid()`, and `mode & 0o077` must be zero. `system.nfs4_acl` is refused. The POSIX access ACL is decoded as little-endian (version 2, `<HHI` entries), which matches the kernel's `posix_acl_xattr` format on every byte order. Any tag beyond `USER_OBJ`/`GROUP_OBJ`/`OTHER` is refused, including a masked entry. A malformed value is refused, never ignored. Only `ENODATA` means "no ACL"; `EOPNOTSUPP` and others are refused. I confirmed this standalone (stdlib-only probe on the tmpfs sandbox, synthetic file): a mask-0 named-user ACL set with `os.setxattr` on a `0600` file → refused; a plain `0600` file → accepted; a directory → refused unopened.
- **File-system type** (`handback.py:80-96`). The type comes from the descriptor's `mnt_id` in `/proc/self/fdinfo`, then that mount's line in `/proc/self/mountinfo`. The path is never looked up again. Spaces inside mountinfo fields are escaped, so splitting on ` - ` and taking the first field after it is sound. An unlisted mount raises `OSError` and the file is refused. FUSE (`fuse.*`), overlay, NFS and CIFS are not on the allowlist (`:33`).
- **Swap between the check and the read** (`handback.py:129-147`). The bytes come only from the checked descriptor. Afterwards the owner, mode, size, mtime and ctime are compared, and an `lstat` of the path (not followed) must give the same `(st_dev, st_ino)`. ACL, chmod and chown changes all update ctime and can only be made by the owner or root, so the ctime comparison covers what the step-B re-check skips. Renaming another file over the path, or swapping the parent directory, is caught by the inode comparison and tested (`_renamed_over`, `_directory_swapped`, `_linked_to_itself`). A swap during the ledger load is also tested end to end through `decide`.
- **No leaks.** Refusal text contains only a fixed reason, the octal mode or `strerror`. It never contains the path or file bytes (`handback.py:48-52`, `:216-217`; `cli.py:456`). The tests assert that no memo or name appears on stderr. The descriptor is `O_CLOEXEC` (Python's default, or `F_DUPFD_CLOEXEC` when it is moved above 2, `:155-165`). It is closed on every path, including when `_checked` raises (`:121-126`), and stays open only across the ledger load, whose plugins the threat model already trusts.
- **Read size is bounded** at `MAX_FILE_BYTES + 1` (`cli.py:476`, `handback.py:200-207`). A large file costs no more than child-1's plain read did.
- **Writer lock not taken between the two steps** (`handback.py` docstring, `14-threat-model.md:184`, `.oss-scanner/threat_model.md:458-460`). This is deferred to #38 and stated in the docs, so I'm not raising it. The patch also updates the scanner threat model's hand-back paragraph to the present tense, which resolves the T2 carry-forward from iteration 1.
- **Saved in a directory another user can write.** That user can still rename *another of the user's own* `0600` review files onto the path **before** the check. Such a file passes every check. This is the known gap "Where the driver keeps the review file is the driver's duty" (`.oss-scanner/threat_model.md:918-919`). The patch neither worsens it nor claims to cover it, so it is not a finding.

## Needs a human

- NEEDS-HUMAN [human] — The frozen C4-verify gate did not run any test (`gate-logs/C4-verify.log`: `Unknown marker(s) in '-m' expression: applier`, 0 tests ran, outcome unverifiable). The red→green run of the attacker-facing cases in `tests/test_review_file_privacy.py` (ACL, FIFO, symlink, swap, cannot-check) is therefore unconfirmed by the gate. This is a fault in the verify harness or its marker setup, not in the patch. I could not run the suite myself because `beancount` is not installed for the host interpreter, and building an environment would write outside my sandbox. The stdlib-only probe above confirms the core behaviour of `src/autobook/pipeline/handback.py`; it does not stand in for the red leg. Toolchain unavailable, so this is unconfirmed rather than a finding against the patch.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] C1 Spec — Confirm merged and closed or rejected work by affected path — §12 defines the refusal contract, but the path-scoped Git query returned only the synthetic base and the brief cites only #158 as prior art. `docs/design/proposals/draft/0005-beancount-ledger.md:3050`, `brief.md:49`
- [x] Validation — fitness-to-purpose — Confirm the driver's supported local storage, completed-save and cleanup workflow, and acceptance of the writer lock deferred to #38 — those conditions define when a saved review is a trustworthy approval. `docs/design/proposals/draft/0005-beancount-ledger.md:3041`, `docs/design/proposals/draft/0005-beancount-ledger.md:3079`, `docs/design/architecture/14-threat-model.md:179`
- [x] The frozen C4-verify gate did not run any test (`gate-logs/C4-verify.log`: `Unknown marker(s) in '-m' expression: applier`, 0 tests ran, outcome unverifiable). The red→green run of the attacker-facing cases in `tests/test_review_file_privacy.py` (ACL, FIFO, symlink, swap, cannot-check) is therefore unconfirmed by the gate. This is a fault in the verify harness or its marker setup, not in the patch. I could not run the suite myself because `beancount` is not installed for the host interpreter, and building an environment would write outside my sandbox. The stdlib-only probe above confirms the core behaviour of `src/autobook/pipeline/handback.py`; it does not stand in for the red leg. Toolchain unavailable, so this is unconfirmed rather than a finding against the patch.
- [x] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — 0 tests ran with the fix applied (pytest exit 1), so the green leg asserted nothing — the test is skipped, deselected (a
- [x] **No tracker record to check against.** `notes.json` and `sources/` are not in this bundle; the cwd holds only `brief.md` and `dependency-state.json`. So I could not check the problem statement, the claim "PR #158 is merged design text only", or any maintainer constraint against the thread. The problem framing is checked below against the design docs only (0005 §12, threat model, ch.5). Before sign-off, the human should confirm that no thread comment (a failed attempt, a constraint, "fixed in") is being ignored.
- [x] **The base the brief cites does not exist on `main`.** The brief says `Repo + branch target: Ralphovi/autobook @ main` and "Do must cite path:line on `main` (the folded base, child-1 applied)". It also says "Depends on: 194", but `dependency-state.json` lists 194 as `"state": "PLANNED"`, so it has not landed. On the target there is no `decide` handler in `src/autobook/cli.py`: grepping for `decide|--from` matches nothing. The exit constants are `_EXIT_USAGE 2`, `_EXIT_GATE 3`, `_EXIT_REJECTED 7` and `_EXIT_INTERRUPTED 130` (`cli.py:54-66`), with no exit-5 constant. `src/autobook/pipeline/review_file.py:16` has only `write_review_file`, with no parser. As written, the Reproduction ("on the folded base … run `autobook decide --from FILE`"), the peer citations ("child-1's `decide` handler and its plain read", "child-1's exit-5 constant") and the success criterion "Every child-1 test still passes" all point at code that does not exist on the stated target. Either declare `Stacks on: 194` and use 194's branch as the base, or hold this bundle until 194 merges. Otherwise Do is stranded at the first citation.
- [x] **The RED leg cannot be computed until child-1 exists.** The Falsifiability section says the red leg "reverts this child's production hunks back to child-1's plain read". Without child-1 on the base there is no plain read to revert to. The FIFO-blocks and accepts-`0640` RED behaviour the brief relies on cannot be checked at Plan or Do. This is the same root cause as the previous finding, but it makes the criterion unfalsifiable rather than just badly cited.
- [x] **The swap test needs a seam the scope doesn't give it.** The B1 case "a file changed or replaced between the first check and the read" can only be tested deterministically if something can run *between* step 3 and step 4. The Scope names only "a narrow injectable seam" for the owner and type lookups (brief line 28). The brief should say how the test reaches that gap, for example a hook or split function between check and read. Otherwise Do either invents a third seam (unplanned surface) or writes a racy test. The deterministic alternative is to change the file between two calls of a split API. The criterion "one synthetic test per case" can't be met reliably for this case as scoped.
- [x] **The brief says "before the parse", but 0005 §12 says "the command's first step".** 0005 `:2553-2555` says the inspection happens "as the command's first step (so a file that hangs or is refused never holds the lock, and a refusal recovers and records nothing)". The brief only says "Before the parse, `decide` runs this sequence" (line 19). If child-1's handler opens staging, reads the ledger or the CoA before its read, then putting the check "before the parse" still lets other work happen first. The criterion only asserts "staging byte-identical", which does not catch that. Pin the placement to "first statement of the `decide` handler, before staging/ledger are opened". Line 29 is also garbled ("The check runs directly after the first check"). It presumably means *the read runs directly after the check, with no lock between them*. Fix the wording so Do doesn't misread the ordering.
- [x] **The docs change overclaims the threat-model item.** Brief line 31: "the threat model's abuse-case item moves from open to built". The item at `docs/design/architecture/14-threat-model.md:154-155` is "**[OPEN]** Abuse-case tests for the review-file parser **and the adapter boundary**". This child builds neither the parser's content abuse cases (out of scope, "child-1's parser owns A1–A5") nor the adapter boundary. Flipping it to built would be false. The hand-back item the brief also cites (`:161-166`) is *already* written as present-tense, not `[OPEN]`. In the same way, ch.5 (`05-building-block-view.md:1129-1131`, `:1607`, `:1653`) already describes `decide` refusing a non-private file with exit 5, so "gains the check as built" is really "extend the existing sentence with ACL / symlink / fs-type / swap and mark it built". Restate the docs delta precisely, or it becomes a drive-by edit to an unrelated `[OPEN]` gap.
- [x] **No test covers "the check cannot be made".** 0005 `:2591-2592`: "where the check cannot be made, the file is refused, never parsed unchecked". The brief's Invariant repeats this ("If any of that cannot be shown, nothing is parsed"). But B1 has no case for it: `getxattr` raising `ENOTSUP`/`EOPNOTSUPP`, or the injected type lookup failing or raising. Since the brief leaves the type-read mechanism to Do ("no `os.fstatfs` … Do's choice"), a lookup that fails open is the likeliest bug, and nothing in the criterion would catch it. Add one injected-failure refusal case.
- [x] **The brief cites a rule that doesn't contain the requirement.** The Invariant lists "AGENTS.md *Review interface rules*" as a source. That section (`AGENTS.md:585-606`) covers approval, parse-by-ID and the strict parser, and says nothing about file privacy, ownership or ACLs. The requirement lives only in 0005 §12 and the architecture docs. This is minor, but Do is told to cite peers, and a citation that doesn't support the claim will fail review.
- [x] size backstop — this slice is behaving oversized: 2 round(s) already spent (threshold 2). Recommend answering `iterate-plan` at sign-off and authoring the split in the re-plan (`pdca split`), rather than `iterate-do`: a slice that is too big yields implementation-shaped findings every round, and splitting authors briefs, which is Plan's beat.
- [x] C1 Spec — Confirm whether merged or closed work already covers the affected paths before signing off on #195’s scope. The brief identifies #158 as design work, and the supplied Git history contains only the folded base. `brief.md:49`, `docs/design/proposals/draft/0005-beancount-ledger.md:3050`.
- [x] **Gate evidence, not a code defect: RED/GREEN is unconfirmed.** C4-verify did not run any test: `ERROR: Unknown marker(s) in '-m' expression: applier`, 0 tests ran (`gate-logs/C4-verify.log`). So nothing has shown that the new tests fail with the production hunks reverted to child-1's plain read. Reading the tests, each refusal asserts exit 5, so a plain read that exits 0 would fail them, and the FIFO test is guarded against hanging. Still, that is my reading, not a run. A human should fix the harness's marker expression, or confirm the red leg by hand, before treating the falsifiability criterion as met.

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass (stub oracles).
- Unproven / needs manual run: anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: merged-wider
- Iteration delta (if iterating):
- By / date: Eduard Ralph / 2026-12-14

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 8 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
- Process bugs filed at sign-off: autobook-pdca#40 (C4-verify 0 tests, applier marker), #41 (overall-pass headline), #42 (resolved plan findings in §6), #43 (size backstop) (issue_195)
- #38 writer lock must cover the hand-back check→read window (issue_195)
