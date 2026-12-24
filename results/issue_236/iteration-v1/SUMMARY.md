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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (3 of 4 failed), green with it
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

Review of issue #236, documenting how to create and hand back a private Autobook review file when running the commands by hand.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines the user-visible privacy failure, the three expected pre-fix failures, the refusal control, and the documentation-only scope (`brief.md:7`, `brief.md:14`, `brief.md:20`). |
| C2 Reproduction (red pre-fix) | PASS | With the fix stashed, both help assertions and command extraction failed as expected, while the control still reproduced mode `0644` and exit 5 (`tests/test_review_loop.py:88`, `tests/test_review_loop.py:105`, `tests/test_review_loop.py:118`). |
| C3 Change | PASS | The patch stays within the planned CLI help and two architecture passages, and covers the specified wording, new-file caveat, fallback location, and cleanup (`src/autobook/cli.py:119`, `src/autobook/cli.py:197`, `docs/design/architecture/05-building-block-view.md:1365`, `docs/design/architecture/06-runtime-view.md:51`). |
| C4 Verification (red→green) | PASS | The independent rerun moved from three assertion failures and one pass to four passes, and all 262 review-related tests passed. The frozen full suite and container collection passed (`tests/test_review_loop.py:88`, `gate-logs/C4-verify.log:54`, `gate-logs/C4-ci.log:118`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Qualify the recipe for inherited default ACLs — in a fresh `0700` tmpfs directory with a default ACL, the exact help command produced `0644` and `decide` exited 5. With a named ACL entry, `chmod 600` still left a file that `decide` refused (`src/autobook/cli.py:124`, `docs/design/architecture/06-runtime-view.md:62`, `src/autobook/pipeline/handback.py:186`). |
| T1 Structure | PASS | Users encounter the instructions at the two CLI entry points, and the building-block chapter links to the hand-run procedure (`src/autobook/cli.py:187`, `docs/design/architecture/05-building-block-view.md:1365`). |
| T2 Shape | PASS | The example is copyable as one line, and the existing threat model covers permission, ACL, and location checks. The frozen path scan reported no security-relevant path touched (`src/autobook/cli.py:126`, `docs/design/architecture/14-threat-model.md:250`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | With the installed CLI and a synthetic pending row on tmpfs without a default ACL, the copied command produced `0600` and returned through `decide` with exit 0. Plain redirection produced `0644` and exit 5 (`pyproject.toml:34`, `tests/test_review_loop.py:105`, `tests/test_review_loop.py:118`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check, and `contribcheck` performs the substantive audit at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Decide whether the recorded path-based prior-art search suffices — the brief records merged work for the affected CLI and architecture files and reports zero closed-unmerged PRs, while the one-commit target can corroborate the historical launcher example only (`brief.md:25`, `docs/design/proposals/draft/0001-gnucash-auto-booking-pipeline.md:713`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether command help plus the architecture chapter gives hand-run users enough guidance to choose a private location before redirecting — the copied command worked in the ordinary directory tested, and the storage guidance lives in chapter 6 (`src/autobook/cli.py:126`, `docs/design/architecture/06-runtime-view.md:62`). |

The local offline `nox -s gate` reran formatting, lint, types, licences, spelling, and docs successfully. Its test session passed 3,064 cases and hit sandbox-denied loopback binds in 118 existing Paperless cases. The frozen gate ran the full selected suite and passed all 3,182 cases. Docker socket access was denied locally. Host collection found 3,194 tests, including all four new cases, and the frozen container log also records 3,194 collected (`tests/test_paperless.py:116`, `review-nox.log:4479`, `gate-logs/C4-ci.log:118`, `gate-logs/C4-testenv-collect.log:41`).

The ACL repro used the installed entry point and the same synthetic world as the review-loop tests. On tmpfs, I set a default POSIX ACL on the parent, used `mktemp -d` beneath it, and copied the help line into that fresh directory. With group and other read bits in the inherited default ACL, the new file was `0644`. In a second run with a named default ACL entry, the prescribed `chmod 600` changed the mode to `0600` and the handback still failed on the surviving ACL (`docs/design/architecture/06-runtime-view.md:59`, `src/autobook/pipeline/handback.py:186`, `tests/test_review_loop.py:72`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — issue 236 / document-private-review-loop

One refutation landed: the new test fails in the project's own CI on Python 3.14. The production change itself held up.

- NEEDS-HUMAN [impl] — `tests/test_review_loop.py:102`: `test_decide_help_says_the_file_must_be_private` **fails under the repo's CI environment on Python 3.14**. `.github/workflows/ci.yml:29` sets `FORCE_COLOR: "1"` for every job, and the matrix (`ci.yml:72`) runs 3.14. There argparse colours its help even into a pipe, and `Shell` passes `os.environ` on unchanged (`tests/test_review_loop.py:42-46`). The help then holds `\x1b[1;36m--from\x1b[0m \x1b[1;33mFILE\x1b[0m …`, so the literal `--from FILE the saved review file; …` is not found.
  - Reproduced at `$PDCA_TARGET` on 3.14: `FORCE_COLOR=1 pytest tests/test_review_loop.py` gives 1 failed, 3 passed. Without the variable, 4 passed.
  - It is new with this patch: the rest of the suite passes on 3.14 with `FORCE_COLOR=1` (3175 passed, 1 skipped because `fava` is not in my environment). On 3.13 with `FORCE_COLOR=1` the new module passes.
  - Fix: set `NO_COLOR="1"` in `Shell.env`. Checked: with both variables set, all 4 pass.
- **Unwarranted claim in `check-gates.json`:** the C4-ci `pass` does not show that CI will be green. That gate ran on 3.14.4, but its log shows no colour output, so `FORCE_COLOR` was evidently not set. C4-verify has the same blind spot.

Attempted and not refuted:

- **Red→green.** Re-run in a scratch copy with `src/autobook/cli.py` from the base commit: 3 failed, 1 passed, each on an assertion and not an error, the same as `gate-logs/C4-verify.log`. With the fix: 4 passed. The test takes the command from the real `--help` output (`tests/test_review_loop.py:106`) and runs it through `/bin/sh` and `autobook.cli.main`, so it exercises the production path.
- **Help layout.** At `COLUMNS=30` all 4 tests pass; the raw description (`src/autobook/cli.py:190-191`) keeps the command on one line. In coloured 3.14 output the description, command included, carries no escape codes.
- **Weakened check.** `src/autobook/pipeline/handback.py` is untouched, and case 4 still gets exit 5 on a `0644` file.
- **Documents against criterion 5.** `docs/design/architecture/06-runtime-view.md:51-68` has every item asked for (reason, command, new file or `chmod 600`, location and fallback, never directly in `/tmp`, deletion), agrees with proposal 0005 §12, and ch.5 links to it.

Noted, no action asked:

- `src/autobook/cli.py:124` ("This command makes it 0600") does not hold in a directory with a default POSIX ACL, where the kernel ignores the umask. With `setfacl -d -m g::r-x,o::r-x DIR`, a file created under `umask 077` came out `0644`. `decide` still refuses such a file, and the recommended `$XDG_RUNTIME_DIR` or `mktemp -d` directory normally has no default ACL. The brief fixed this wording and command.

<!-- pdca:leaf-complete -->

### Advisory — security-review

Attacker-reachable inputs touched: none in code. The patch changes two help strings, two architecture passages and a new test. It changes no parsing, rendering, staging write or file check. Its guidance does affect one asset: the review file, which echoes OFX counterparty names (written by whoever pays or bills the user), and who else on the machine can read it.

No blocking finding and nothing that needs a human decision. Two Low hardening notes:

- **Low**, `src/autobook/cli.py:122-130`: the `--help` text never says where to put `FILE`. "Never directly in `/tmp`, nor in a shared or synced folder" appears only in `docs/design/architecture/06-runtime-view.md:63-68`. A user who follows only the help, from a shared non-sticky directory, can have another local user pre-create `FILE` with mode `0666`, or make it a symlink. The redirection then keeps that mode and owner despite `umask 077`, so that user can read the names. Booking stays safe, because `decide` refuses a file the running user does not own, and a symlink. The brief chose to keep the location in ch.6, so this is an optional one-sentence addition to the help.
- **Low**, `src/autobook/cli.py:126-128` (same command at `06-runtime-view.md:59`): "`FILE` must be a new file" is stated but the command does not enforce it. Run over an existing `0644` `FILE`, it writes the names into a file that stays `0644`. `decide` then refuses it, but the names have already been readable. Reproduced with `/bin/sh` and synthetic text: after `echo old > FILE` under umask `022`, the documented form leaves mode `644`. `(umask 077 && set -C && autobook review-file > FILE)` fails with "File exists" and leaves the content untouched. The brief fixes the command's exact text, so adopting `set -C` would also change `COMMAND` in the test. It is optional.

Checked, with no finding:

- The command is a constant in the source, and no statement or ledger text reaches either help string.
- The guidance does not ask the user to loosen any `decide` check, and the patch leaves those checks unchanged.
- `tests/test_review_loop.py` runs only a command taken from the program's own help, against the synthetic store that `tests/test_decide.py` builds.
- The test keeps a plain redirection refused (exit 5), so the privacy check is guarded against weakening.
- `gate-logs/C4-verify.log` shows the three new-behaviour cases red without the fix.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C5 Causal adequacy — Qualify the recipe for inherited default ACLs — in a fresh `0700` tmpfs directory with a default ACL, the exact help command produced `0644` and `decide` exited 5. With a named ACL entry, `chmod 600` still left a file that `decide` refused (`src/autobook/cli.py:124`, `docs/design/architecture/06-runtime-view.md:62`, `src/autobook/pipeline/handback.py:186`).
- [ ] T5 Judgment — Decide whether the recorded path-based prior-art search suffices — the brief records merged work for the affected CLI and architecture files and reports zero closed-unmerged PRs, while the one-commit target can corroborate the historical launcher example only (`brief.md:25`, `docs/design/proposals/draft/0001-gnucash-auto-booking-pipeline.md:713`).
- [ ] Validation — fitness-to-purpose — Decide whether command help plus the architecture chapter gives hand-run users enough guidance to choose a private location before redirecting — the copied command worked in the ordinary directory tested, and the storage guidance lives in chapter 6 (`src/autobook/cli.py:126`, `docs/design/architecture/06-runtime-view.md:62`).
- [ ] `tests/test_review_loop.py:102`: `test_decide_help_says_the_file_must_be_private` **fails under the repo's CI environment on Python 3.14**. `.github/workflows/ci.yml:29` sets `FORCE_COLOR: "1"` for every job, and the matrix (`ci.yml:72`) runs 3.14. There argparse colours its help even into a pipe, and `Shell` passes `os.environ` on unchanged (`tests/test_review_loop.py:42-46`). The help then holds `\x1b[1;36m--from\x1b[0m \x1b[1;33mFILE\x1b[0m …`, so the literal `--from FILE the saved review file; …` is not found.
- [ ] **Cases 3 and 4 are described inconsistently.** Criterion 3 says the test "takes the redirection from the help text's form". Falsifiability says cases 3 and 4 are "green in both legs". With the production hunks reverted, the help has no form to take (`cli.py:171-173` has a one-line `help=` only), so a test that really extracts it goes red. If it stays green, it hardcodes the redirection and does not "keep the documented command true". Pick one. Either case 3 is a third red→green case, or it is a guard with a literal command and its link to the help is only case 1.
- [ ] **The test cannot run the documented command as written.** The help form is `autobook review-file > FILE`. The cited precedent (`tests/test_review_file.py:1153-1167`) runs `python -c "from autobook.cli import main; …"` under `/bin/sh -c`, not an `autobook` executable. Say which part of the help text the test extracts (the `umask 077 && … > FILE` wrapper) and what replaces `autobook`. Otherwise "the documented command works" can pass with a help text whose command is wrong.
- [ ] **The documented command does not fix the reporter's own next step.** After the refusal in the repro, `review.txt` exists at `0644`. `(umask 077 && … > review.txt)` onto it leaves it `0644` (checked in a shell), so `decide` refuses again. Only "Notes for Do" asks for "use a new file or `chmod 600`", and only in "the passage". Criterion 1 does not require it in `--help`, which is where the command gets copied from. No case covers an existing file. Add the new-file or `chmod 600` sentence to criterion 1. The issue itself names `chmod 600` as a remedy ("with `umask 077` / `chmod 600`").
- [ ] **Half of the Scope has no success criterion.** Scope promises a passage in ch.6 §6.1 and a pointer from ch.5. All four criteria test only `--help` and runtime behaviour, so Do can omit both documents and pass. The same applies to the advice in Notes: `$XDG_RUNTIME_DIR`, delete afterwards, never `/tmp`. Add a reviewer-checkable criterion for the passage (it states `0600`, the command, a new file, deletion and the location), or drop it from Scope.
- [ ] **"User docs" from the issue has been swapped for design docs without saying so.** The issue asks to "Document the manual loop … in the user docs and `--help`". Scope puts it only in `docs/design/architecture/` (ch.6 and ch.5), which `docs/README.md` calls "the living description of the design". `README.md` has no usage section and there is no user guide, so the choice may be reasonable. "Settled at Plan" records only docs versus `--output`, not where the user docs go. State that the repository has no user docs and that `--help` plus ch.6 stand in for them, or have the maintainer confirm.
- [ ] **Location advice needs a fallback.** The brief says "Recommend `$XDG_RUNTIME_DIR` … Never suggest `/tmp`". The contract it cites (0005 §12, ~l.3064) also says what to do when that variable is unset or its file system is refused: a fresh `0700` directory on an accepted file system. A hand-run user in a cron, `su` or container shell may have it unset, and a copied `"$XDG_RUNTIME_DIR/review.txt"` then points at `/review.txt`. Also, `decide` refuses any file system other than tmpfs, ext2/3/4, xfs or btrfs (`handback.py:181-182`), so "private (`0600`)" is not the only condition on the file. Say whether the help uses a plain `FILE` or a path, and whether the passage mentions the fallback and the file-system limit.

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
- Iteration delta (if iterating): Auto-iterate (round 1): rebuilding for the implementation-level findings — C5 Causal adequacy — Qualify the recipe for inherited default ACLs — in a fresh `0700` tmpfs directory with a default ACL, the exact help command produced `0644` and `decide` exited 5. With a named ACL entry, `chmod 600` still left a file that `decide` refused (`src/autobook/cli.py:124`, `docs/design/architecture/06-runtime-view.md:62`, `src/autobook/pipeline/handback.py:186`).; `tests/test_review_loop.py:102`: `test_decide_help_says_the_file_must_be_private` **fails under the repo's CI environment on Python 3.14**. `.github/workflows/ci.yml:29` sets `FORCE_COLOR: "1"` for every job, and the matrix (`ci.yml:72`) runs 3.14. There argparse colours its help even into a pipe, and `Shell` passes `os.environ` on unchanged (`tests/test_review_loop.py:42-46`). The help then holds `\x1b[1;36m--from\x1b[0m \x1b[1;33mFILE\x1b[0m …`, so the literal `--from FILE the saved review file; …` is not found.. Deferred, not addressed here: 7 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-22

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 6 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
