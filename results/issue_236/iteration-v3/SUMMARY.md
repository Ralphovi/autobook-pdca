# Result — issue 236 / document-private-review-loop

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: Run by hand, `autobook review-file > review.txt` under the usual umask `022` makes a `0644` file, and `autobook decide --from review.txt` refuses it: "group or others have access to it (mode 0644, not 0600)", exit 5 (reproduced on 2026-12-22). Nothing tells the user beforehand. `autobook review-file --help` prints only its usage line, `decide --help` says only "the saved review file" (`src/autobook/cli.py:171-188`), and the architecture says a user can run the commands by hand (`docs/design/architecture/06-runtime-view.md`, end of 6.1's step table) without saying that the file must be private. Until the refusal, the file with its counterparty names is readable by every user of the machine.
- Success criterion: A new test module shows:
  1. `autobook review-file --help` exits 0 and its text, with white space collapsed, says that the file must be private (`0600`), gives on one line of its own the command that creates it so, `(umask 077 && autobook review-file > FILE)`, says that `FILE` must be a new file because a redirection keeps the mode of an existing one, gives `chmod 600` for a file that exists already, and names `decide --from`.
  2. `autobook decide --help` says that `--from FILE` must be private to the user (`0600`).
  3. The documented command works. The test takes the line that contains `umask 077` out of the output of `review-file --help` and runs it unchanged with `/bin/sh -c`, under umask `022`, against a synthetic store, in an empty working directory (so the file is really called `FILE`). `autobook` is found through `PATH`: a small script the test writes, which runs `autobook.cli.main` with the test's interpreter. The new file has mode `0600`, and `decide --from` on it exits 0.
  4. With the same store and umask `022`, a plain redirection gives a `0644` file and `decide` exits 5. The check itself is not weakened.
  5. Read by the reviewer, not tested: the passage in ch.6 6.1 says that the file must be private (`0600`) and why, gives the same command as the help, says to use a new file or `chmod 600`, says where to keep it (`$XDG_RUNTIME_DIR`; where that is unset or on a file system `decide` refuses, a fresh `0700` directory of the user's on tmpfs, ext2/3/4, xfs or btrfs; never directly in `/tmp`, nor in a shared or synced folder), and says to delete it afterwards. Ch.5 points to it.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: The help texts of `review-file` and `decide --from`, and one short passage on the hand-run loop in `docs/design/architecture/06-runtime-view.md` 6.1, with ch.5's *Review file* section or its command table (`05-building-block-view.md:2424`) pointing to it. The repository has no user documentation: `README.md` has no usage section and `docs/` holds only design documents. So `--help` is the user's text, and ch.6, which already says that a user can run the commands by hand, holds the longer one. / out of scope: a new user guide or README section, a new `--output FILE` option (see *Settled at Plan*), any change to what `decide` accepts, the refusal messages (#234, #235), the driver contract (0005 §12), and `trial mine --out`, which already writes its file `0600`.

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: likely-fix
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (7 of 8 failed), green with it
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

Review issue #236’s CLI help and architecture guidance for creating, checking, and handing back a private review file.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines a diagnostic failure and a measurable hand-back outcome under umask `022`, with the existing refusal as a negative control (`tests/test_review_loop.py:138`, `tests/test_review_loop.py:147`). |
| C2 Reproduction (red pre-fix) | PASS | With the production changes stashed, seven assertions failed on missing instructions and the plain-redirection control passed. This isolates the help defect from the existing permission check (`tests/test_review_loop.py:119`, `tests/test_review_loop.py:147`, `gate-logs/C4-verify.log:14`). |
| C3 Change | PASS | The help and linked §6.1 passage cover the settled documentation scope, including the private location, existing-file permissions, and cleanup. The CLI contract is preserved (`src/autobook/cli.py:200`, `docs/design/architecture/05-building-block-view.md:1365`, `docs/design/architecture/06-runtime-view.md:51`). |
| C4 Verification (red→green) | PASS | After restoring the patch, all eight bundle tests passed locally, including under Python 3.14 with CI’s `FORCE_COLOR=1`. The frozen full suite passed with 3,186 tests, and the container collected 3,198 (`tests/test_review_loop.py:54`, `gate-logs/C4-ci.log:118`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Make the fallback command select an accepted filesystem and limit the ACL repair advice to permission and ACL refusals — bare `mktemp -d` followed `$TMPDIR` in the replay, so the fallback can create another file on a refused mount and `setfacl` plus `chmod` cannot resolve that refusal (`docs/design/architecture/06-runtime-view.md:64`, `src/autobook/cli.py:139`, `src/autobook/pipeline/handback.py:191`). |
| T1 Structure | PASS | The repository has one detailed hand-run procedure reachable from chapter 5, and the tests reuse the established synthetic staging fixture through the real CLI entry point (`docs/design/architecture/05-building-block-view.md:1366`, `tests/test_review_loop.py:43`, `tests/test_review_loop.py:103`). |
| T2 Shape | PASS | The help change preserves the hand-back privacy checks, and the fixture uses synthetic counterparties. The threat-model gate found no path requiring an update (`src/autobook/pipeline/handback.py:181`, `tests/test_decide.py:113`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | The copied command produced an accepted `0600` review, plain redirection produced `0644` and exit 5, and the documented ACL repair recovered a review on tmpfs while preflight left staging byte-identical (`tests/test_review_loop.py:138`, `tests/test_review_loop.py:147`, `docs/design/architecture/06-runtime-view.md:74`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check and audited by the mandatory publish rerun (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm the recorded file-by-file search covered merged and closed or rejected work — the brief records the search for the CLI and both architecture chapters, and the earlier recipe is present, but the one-commit target has no remote or pull-request records to corroborate that coverage (`brief.md:25`, `docs/design/proposals/draft/0001-gnucash-auto-booking-pipeline.md:713`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether users running the loop by hand are likely to find the help and §6.1 before redirecting output — the settled documentation remedy depends on reaching users before they save counterparty names (`src/autobook/cli.py:119`, `docs/design/architecture/06-runtime-view.md:47`). |

The local `nox -s gate` replay exercised the available checks. The review sandbox denied the loopback socket used by Paperless tests and access to the Docker API. The frozen logs show the full host suite passing and the test-environment image collecting every module (`tests/test_paperless.py:116`, `gate-logs/C4-ci.log:118`, `gate-logs/C4-testenv-collect.log:10`).

The fallback replay used a real tmpfs and an inherited ACL. The documented `chmod` gave the directory mode `0700`. The generated file initially had mode `0444` and preflight exited 5. The documented repair removed the inherited ACL, gave the file mode `0600`, and both preflight and final hand-back exited 0. The separate overlay refusal check passed with the mount type injected, as the existing test specifies (`docs/design/architecture/06-runtime-view.md:69`, `docs/design/architecture/06-runtime-view.md:86`, `tests/test_review_file_privacy.py:339`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 236, document-private-review-loop

**Result: not refuted.** I found no NEEDS-HUMAN item. The two residual weaknesses at the end are notes, not requests for a rebuild.

I ran the tests on scratch copies of the target, with Python 3.14, 3.11 and 3.13, beancount 3.2.3 and a real `setfacl`.

## Refutation attempts that failed

- **Red→green evidence holds** (`tests/test_review_loop.py:119-181`). With the `src` and `docs` hunks reverted I got 7 failed, 1 passed. With them applied, 8 passed. This matches `gate-logs/C4-verify.log`. The reds are assertion failures about missing help text, not import or setup errors. The one test green in both legs is the case 4 guard (`tests/test_review_loop.py:147`), as the brief intends.
- **The test uses the production path** (`tests/test_review_loop.py:138`). The command line is taken from the real `--help` output and run unchanged by `/bin/sh` under umask `022`, through a script that calls `autobook.cli.main`. The privacy check is not mocked, and the patch does not touch `src/autobook/pipeline/handback.py`.
- **The round 1 colour failure is fixed** (`tests/test_review_loop.py:59`). All 8 tests pass on 3.14 with `FORCE_COLOR=1` and `COLUMNS=30`, on 3.14 with `COLUMNS=12`, and on 3.11 and 3.13 with `FORCE_COLOR=1`.
- **The round 1 and 2 ACL failures are fixed** (`src/autobook/cli.py:132-140`, `docs/design/architecture/06-runtime-view.md:65-88`).
  - Default ACLs that give the owner `r-x` or nothing produced `0400` and `0000` files. The documented repair made `decide` exit 0 for both.
  - `mktemp -d` under a named default ACL, then `chmod 700`, leaves the ACL mask at `---`. The claim that no other user can reach a file in there therefore holds even before `setfacl -b`.
  - `setfacl -b "$DIR"` also removes the default list, so the documented order works.
- **An existing file behaves as documented** (`src/autobook/cli.py:129-130`). The recipe run onto an existing `0644` file leaves it `0644`. `chmod 600` then makes `decide` exit 0.

## Residual weaknesses (notes, no action required)

- `src/autobook/cli.py:139`: "If it refuses the file … run `setfacl -b FILE && chmod 600 FILE`" is unconditional, but that repairs only mode and ACL refusals. For a private `0600` file on an unaccepted file system (NFS or ZFS, for example), `src/autobook/pipeline/handback.py:192` refuses it before and after the repair. I simulated this by changing the accepted file-system list. The help never names the limit. The refusal message states the cause, ch.6 lists the file systems, and the brief places that limit in ch.6, so this does not break the success criterion.
- `src/autobook/cli.py:134-135`: the check is advised only before the edit. An editor that saves by replacing the file creates a new one, which takes its mode and ACL from the umask or the directory again. In a directory with a named default ACL, a file that had passed `--check` was refused with exit 5 after `cp FILE t; mv t FILE`. The edits are kept, the `0700` directory still protects the file, and the same repair applies, so the cost is one more refusal.

## Not verified

- I did not re-run the full `nox -s gate`. I relied on `gate-logs/C4-ci.log`, which reports 3186 passed on Python 3.14.

<!-- pdca:leaf-complete -->

### Advisory — security-review

Attacker-reachable inputs this diff touches: **none**. No attacker-reachable input touched: the patch changes help text, design prose and a test module, and leaves the review-file check (`src/autobook/pipeline/handback.py`) and the parser as they were.

Because the new text tells users how to keep a private file and how to repair a refused one, I also read it for unsafe advice. I found no Critical, High or Medium issue. The two Low notes below are optional and neither needs a human decision.

- **Low** (needs a user-side misconfiguration), `src/autobook/cli.py:139-140`, `docs/design/architecture/06-runtime-view.md:87`: the repair `setfacl -b FILE && chmod 600 FILE` is offered for any refused file, but it restores privacy only from now on. Input and who controls it: a review file that another local user could write (`0664` or `0666`, or a named ACL write entry) in a directory they can reach, against the advice to use a `0700` directory. That user can change a row's status to `a`; after the repair `decide` accepts the file, because `handback._checked` sees only the current mode and ACL. A concrete case is a synthetic file set to `0666`, one row edited from `?` to `a`, then `chmod 600`, then `decide --from`. A possible fix is one sentence saying to create the file afresh if others could have written it. The `chmod 600` advice for an existing file is what the brief asks for.
- **Low**, `src/autobook/cli.py:132-133`: `--help` asks for a `0700` directory of the user's own but, unlike ch.6 and proposal 0005 §12, does not say to keep the file out of synced folders. A `0700` folder that a sync client uploads satisfies the help, `decide` accepts the file, and the counterparty names leave the machine. A possible fix is to add "not in a shared or synced folder" to that sentence.

Also checked, with no finding:
- The documented command creates the file under `umask 077`, and both texts say a redirection keeps an existing file's mode.
- The claim that a `0700` directory protects files with wider modes holds for files created inside it. `chmod 700` also masks any inherited named ACL entries on the directory.
- The test's data comes from the synthetic `test_decide.World`, and it drives only a script and commands the test or the help text supplies.
- The C4-ci log reports 3186 passed with no skips, so the `setfacl` repair cases were not skipped. I did not rerun them.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C5 Causal adequacy — Make the fallback command select an accepted filesystem and limit the ACL repair advice to permission and ACL refusals — bare `mktemp -d` followed `$TMPDIR` in the replay, so the fallback can create another file on a refused mount and `setfacl` plus `chmod` cannot resolve that refusal (`docs/design/architecture/06-runtime-view.md:64`, `src/autobook/cli.py:139`, `src/autobook/pipeline/handback.py:191`).
- [ ] T5 Judgment — Confirm the recorded file-by-file search covered merged and closed or rejected work — the brief records the search for the CLI and both architecture chapters, and the earlier recipe is present, but the one-commit target has no remote or pull-request records to corroborate that coverage (`brief.md:25`, `docs/design/proposals/draft/0001-gnucash-auto-booking-pipeline.md:713`).
- [ ] Validation — fitness-to-purpose — Decide whether users running the loop by hand are likely to find the help and §6.1 before redirecting output — the settled documentation remedy depends on reaching users before they save counterparty names (`src/autobook/cli.py:119`, `docs/design/architecture/06-runtime-view.md:47`).
- [ ] **Cases 3 and 4 are described inconsistently.** Criterion 3 says the test "takes the redirection from the help text's form". Falsifiability says cases 3 and 4 are "green in both legs". With the production hunks reverted, the help has no form to take (`cli.py:171-173` has a one-line `help=` only), so a test that really extracts it goes red. If it stays green, it hardcodes the redirection and does not "keep the documented command true". Pick one. Either case 3 is a third red→green case, or it is a guard with a literal command and its link to the help is only case 1.
- [ ] **The test cannot run the documented command as written.** The help form is `autobook review-file > FILE`. The cited precedent (`tests/test_review_file.py:1153-1167`) runs `python -c "from autobook.cli import main; …"` under `/bin/sh -c`, not an `autobook` executable. Say which part of the help text the test extracts (the `umask 077 && … > FILE` wrapper) and what replaces `autobook`. Otherwise "the documented command works" can pass with a help text whose command is wrong.
- [ ] **The documented command does not fix the reporter's own next step.** After the refusal in the repro, `review.txt` exists at `0644`. `(umask 077 && … > review.txt)` onto it leaves it `0644` (checked in a shell), so `decide` refuses again. Only "Notes for Do" asks for "use a new file or `chmod 600`", and only in "the passage". Criterion 1 does not require it in `--help`, which is where the command gets copied from. No case covers an existing file. Add the new-file or `chmod 600` sentence to criterion 1. The issue itself names `chmod 600` as a remedy ("with `umask 077` / `chmod 600`").
- [ ] **Half of the Scope has no success criterion.** Scope promises a passage in ch.6 §6.1 and a pointer from ch.5. All four criteria test only `--help` and runtime behaviour, so Do can omit both documents and pass. The same applies to the advice in Notes: `$XDG_RUNTIME_DIR`, delete afterwards, never `/tmp`. Add a reviewer-checkable criterion for the passage (it states `0600`, the command, a new file, deletion and the location), or drop it from Scope.
- [ ] **"User docs" from the issue has been swapped for design docs without saying so.** The issue asks to "Document the manual loop … in the user docs and `--help`". Scope puts it only in `docs/design/architecture/` (ch.6 and ch.5), which `docs/README.md` calls "the living description of the design". `README.md` has no usage section and there is no user guide, so the choice may be reasonable. "Settled at Plan" records only docs versus `--output`, not where the user docs go. State that the repository has no user docs and that `--help` plus ch.6 stand in for them, or have the maintainer confirm.
- [ ] **Location advice needs a fallback.** The brief says "Recommend `$XDG_RUNTIME_DIR` … Never suggest `/tmp`". The contract it cites (0005 §12, ~l.3064) also says what to do when that variable is unset or its file system is refused: a fresh `0700` directory on an accepted file system. A hand-run user in a cron, `su` or container shell may have it unset, and a copied `"$XDG_RUNTIME_DIR/review.txt"` then points at `/review.txt`. Also, `decide` refuses any file system other than tmpfs, ext2/3/4, xfs or btrfs (`handback.py:181-182`), so "private (`0600`)" is not the only condition on the file. Say whether the help uses a plain `FILE` or a path, and whether the passage mentions the fallback and the file-system limit.
- [ ] T5 Judgment — Decide whether the recorded path-based prior-art search suffices — the brief records merged work for the affected CLI and architecture files and reports zero closed-unmerged PRs, while the one-commit target can corroborate the historical launcher example only (`brief.md:25`, `docs/design/proposals/draft/0001-gnucash-auto-booking-pipeline.md:713`).
- [ ] T5 Judgment — Confirm prior-art coverage for the affected CLI, architecture and test paths — the brief records the production-path search and the old launcher recipe is present, while the one-commit target has no merged or closed PR history to corroborate coverage independently (`brief.md:25`, `docs/design/proposals/draft/0001-gnucash-auto-booking-pipeline.md:713`).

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
- Iteration delta (if iterating): Auto-iterate (round 3): rebuilding for the implementation-level findings — C5 Causal adequacy — Make the fallback command select an accepted filesystem and limit the ACL repair advice to permission and ACL refusals — bare `mktemp -d` followed `$TMPDIR` in the replay, so the fallback can create another file on a refused mount and `setfacl` plus `chmod` cannot resolve that refusal (`docs/design/architecture/06-runtime-view.md:64`, `src/autobook/cli.py:139`, `src/autobook/pipeline/handback.py:191`).. Deferred, not addressed here: 7 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-22

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 6 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
