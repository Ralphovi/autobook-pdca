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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (5 of 6 failed), green with it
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

Review of issue #236, which documents how to create a private review file by hand and submit it to `autobook decide --from`.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines an observable success criterion for the documentation remedy selected at Plan, including a copied shell command and a control that preserves the refusal of a `0644` file (`brief.md:8`, `brief.md:35`, `src/autobook/pipeline/handback.py:186`). |
| C2 Reproduction (red pre-fix) | PASS | With the CLI change stashed, both help commands lacked the required guidance, the command could not be extracted, and the control confirmed plain redirection produced `0644` and exit 5 (`tests/test_review_loop.py:110`, `tests/test_review_loop.py:138`). |
| C3 Change | PASS | Help for both commands and the linked chapter 6 instructions fit the approved scope for documenting the existing stdout and file hand-back interface (`src/autobook/cli.py:195`, `src/autobook/cli.py:205`, `docs/design/architecture/05-building-block-view.md:1365`). |
| C4 Verification (red→green) | PASS | Python 3.14 with `FORCE_COLOR=1` reproduced five assertion failures and one passing control before the fix, then six passes after restoring it. The frozen host gate passed all eight sessions and the book image collected 3,196 tests (`tests/test_review_loop.py:129`, `gate-logs/C4-verify.log:130`, `gate-logs/C4-ci.log:172`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Make the directory guidance reliably establish the prerequisites for private creation — BusyBox `ls -ld` omitted the ACL marker and the copied recipe yielded `0644` and exit 5. An inherited ACL also made the documented `mktemp -d` fallback create an unwritable `0500` directory (`src/autobook/cli.py:132`, `docs/design/architecture/06-runtime-view.md:65`, `docs/design/architecture/06-runtime-view.md:73`). |
| T1 Structure | PASS | The integration test uses a synthetic pending row and real CLI subprocesses, so the shell, staged review, and hand-back verifier are exercised together (`tests/test_review_loop.py:60`, `tests/test_review_loop.py:94`, `tests/test_decide.py:113`). |
| T2 Shape | PASS | The threat-model scan reports no configured security-relevant path touched. Inspection confirms the production hunks are CLI help and hand-back still enforces the privacy check before loading configuration or staging (`gate-logs/T2-threat-model.log:10`, `src/autobook/cli.py:195`, `src/autobook/cli.py:532`). |
| T3 Runtime | PASS | On tmpfs the copied command in an ACL-free directory produced `0600` and exit 0. With a named ACL, `chmod 600` alone still gave exit 5, and the documented ACL removal followed by `chmod 600` gave exit 0 (`tests/test_review_loop.py:129`, `tests/test_review_loop.py:151`, `src/autobook/pipeline/handback.py:189`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. `contribcheck` deferred the audit to its mandatory publish rerun (`check-gates.json:106`, `gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm prior-art coverage for the affected CLI, architecture and test paths — the brief records the production-path search and the old launcher recipe is present, while the one-commit target has no merged or closed PR history to corroborate coverage independently (`brief.md:25`, `docs/design/proposals/draft/0001-gnucash-auto-booking-pipeline.md:713`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether CLI help and chapter 6 are where manual operators will find the guidance before redirecting counterparty names — the documentation remedy depends on reaching them before the first write (`src/autobook/cli.py:122`, `docs/design/architecture/06-runtime-view.md:51`, `brief.md:47`). |

The independent format, lint, type, licence, spelling and docs checks passed. The full local test run reached 3,066 passes, with one failure and 117 setup errors in the unchanged Paperless tests when the sandbox denied loopback sockets. The rerun excluding that module passed all 3,006 selected tests. The frozen host log reports 3,184 passes, including all six review-loop tests. Docker access was denied locally. Host collection reproduced 3,196 tests with the test-only Fava module skipped, and the frozen book-image log confirms container collection (`tests/test_paperless.py:116`, `tests/ledger/test_fava.py:43`, `gate-logs/C4-ci.log:142`, `gate-logs/C4-testenv-collect.log:10`).

In the ACL check, `getfacl` showed the directory’s `default:` entries when BusyBox omitted the marker. In the fallback check, clearing the default ACL from the new directory left its mode at `0500`. After setting the directory to `0700`, the unmodified help command created a `0600` file and `decide` exited 0. The installed CLI and a synthetic staged row exercised both cases on the review filesystem (`src/autobook/cli.py:127`, `docs/design/architecture/06-runtime-view.md:65`, `docs/design/architecture/06-runtime-view.md:70`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 236, round 2

**Result: I tried to refute the evidence, the fix and the verdict, and could not.** No finding needs a rebuild or a human decision, so no bullet is tagged NEEDS-HUMAN. The bullets under "Weak points" are notes only.

I re-ran everything on a private copy of the target, with fresh environments on Python 3.13 and 3.14 (tmpfs, `beancount` from PyPI).

## Refutation attempts that failed

- **Red→green proof (`tests/test_review_loop.py:110-170`): holds.** With `src/autobook/cli.py` put back to `HEAD` (on 3.13), 5 of 6 tests fail; with the fix, 6 of 6 pass. This matches `gate-logs/C4-verify.log`. The failures are assertions, not errors. The path is the production one: `/bin/sh` runs the line taken from the real `--help` output, through `autobook.cli.main`, against a real store, and then the real `decide`.
- **Round 1 finding, coloured help on Python 3.14 (`tests/test_review_loop.py:55-57`): fixed.** 6 of 6 pass on 3.14 with `FORCE_COLOR=1`, which `.github/workflows/ci.yml:29` sets. They also pass on both versions with `COLUMNS=30` and `COLUMNS=500`, so wrapping does not break the assertions, and the command stays on one line (`src/autobook/cli.py:127`).
- **Round 1 finding, inherited default ACLs (`src/autobook/cli.py:132-135`, `docs/design/architecture/06-runtime-view.md:70-76`): the new advice is correct.** In a directory with a default ACL that has a named entry, `setfacl -b FILE` followed by `chmod 600 FILE` gave `0600` and `decide` exited 0. `setfacl -b` alone gave `0644` and exit 5, so the help is right to ask for both. `mktemp -d` does inherit the list, as ch.6 says.
- **An existing file (`src/autobook/cli.py:129-130`): the warning is accurate.** The documented command onto an existing `0644` file left it `0644`, and `decide` exited 5. With `chmod 600 FILE` run first, `decide` exited 0.
- **A weakened check: no.** The patch does not touch `src/autobook/pipeline/handback.py:180-193`, and the plain redirection is still refused with exit 5.

## Weak points (advisory, no action required)

- `tests/test_review_loop.py:151-170`: "5 of 6 failed" overstates the evidence. Both default-ACL cases go red only because `documented()` finds no command in the old help. What they assert after that is kernel and `decide` behaviour that this patch does not change. The independent red evidence is the other three tests, which are the brief's cases 1 to 3, and that is enough.
- `tests/test_review_loop.py:151-170`: the test shows that `chmod 600` alone fails for a named entry, but never runs the repair the help gives (`setfacl -b`, then `chmod`). Only the wording is asserted. The repair worked when I ran it by hand.
- `docs/design/architecture/06-runtime-view.md:73-75`: `ls -ld` and `setfacl -k` do not quite fit together. A directory made by `mktemp -d` under a parent whose default ACL has a named entry also takes that entry into its own access ACL. After `setfacl -k DIR`, `ls -ld DIR` therefore still shows `+` (reproduced), although the documented command then works there (`0600`, `decide` exit 0). A user who checks with `ls` would think the directory is still unsuitable. `setfacl -b DIR` clears both lists. The error is on the safe side.

## Not checked by a run

- Brief criterion 5 (the prose in ch.5 and ch.6) has no red leg, as the brief says. By reading, `06-runtime-view.md:51-68` holds every item it lists, and `05-building-block-view.md:1365-1366` links to it.
- I did not re-run the full `nox -s gate`; `gate-logs/C4-ci.log` shows it passing.

<!-- pdca:leaf-complete -->

### Advisory — security-review

Attacker-reachable inputs this diff touches: **none**. No attacker-reachable input is touched: the only production change is static help text (`src/autobook/cli.py:117-139`, `:198-199`, `:211-214`), the rest is docs and a test, and the check of the handed-back file (`src/autobook/pipeline/handback.py`) is unchanged.

**No security finding.**

Because the new text is advice about who can read counterparty names, I also checked:

- **The command** (`src/autobook/cli.py:127`, `docs/design/architecture/06-runtime-view.md:58`): the subshell sets the umask before the redirection opens `FILE`. The text covers both the existing-file case and the default-ACL case that would leave the file readable.
- **The test** (`tests/test_review_loop.py`): it covers the refused `0644` file and both default-ACL shapes, not only the friendly path, and its store is synthetic. The frozen C4-ci log shows all six tests passing and C4-verify shows five of six failing without the fix. I did not rerun them.
- **Note only, no action required** (Low, `src/autobook/cli.py:119-138`): `--help` does not repeat ch.6's warning against `/tmp` and shared or synced folders (`06-runtime-view.md:67-68`). A user who follows only the help inside a synced folder gets a `0600` file that `decide` accepts, while the sync client can still upload it. The brief deliberately puts the location advice in ch.6, and the threat model leaves where the file is kept to whoever drives the run, so I do not count this as a finding.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C5 Causal adequacy — Make the directory guidance reliably establish the prerequisites for private creation — BusyBox `ls -ld` omitted the ACL marker and the copied recipe yielded `0644` and exit 5. An inherited ACL also made the documented `mktemp -d` fallback create an unwritable `0500` directory (`src/autobook/cli.py:132`, `docs/design/architecture/06-runtime-view.md:65`, `docs/design/architecture/06-runtime-view.md:73`).
- [ ] T5 Judgment — Confirm prior-art coverage for the affected CLI, architecture and test paths — the brief records the production-path search and the old launcher recipe is present, while the one-commit target has no merged or closed PR history to corroborate coverage independently (`brief.md:25`, `docs/design/proposals/draft/0001-gnucash-auto-booking-pipeline.md:713`).
- [ ] Validation — fitness-to-purpose — Decide whether CLI help and chapter 6 are where manual operators will find the guidance before redirecting counterparty names — the documentation remedy depends on reaching them before the first write (`src/autobook/cli.py:122`, `docs/design/architecture/06-runtime-view.md:51`, `brief.md:47`).
- [ ] **Cases 3 and 4 are described inconsistently.** Criterion 3 says the test "takes the redirection from the help text's form". Falsifiability says cases 3 and 4 are "green in both legs". With the production hunks reverted, the help has no form to take (`cli.py:171-173` has a one-line `help=` only), so a test that really extracts it goes red. If it stays green, it hardcodes the redirection and does not "keep the documented command true". Pick one. Either case 3 is a third red→green case, or it is a guard with a literal command and its link to the help is only case 1.
- [ ] **The test cannot run the documented command as written.** The help form is `autobook review-file > FILE`. The cited precedent (`tests/test_review_file.py:1153-1167`) runs `python -c "from autobook.cli import main; …"` under `/bin/sh -c`, not an `autobook` executable. Say which part of the help text the test extracts (the `umask 077 && … > FILE` wrapper) and what replaces `autobook`. Otherwise "the documented command works" can pass with a help text whose command is wrong.
- [ ] **The documented command does not fix the reporter's own next step.** After the refusal in the repro, `review.txt` exists at `0644`. `(umask 077 && … > review.txt)` onto it leaves it `0644` (checked in a shell), so `decide` refuses again. Only "Notes for Do" asks for "use a new file or `chmod 600`", and only in "the passage". Criterion 1 does not require it in `--help`, which is where the command gets copied from. No case covers an existing file. Add the new-file or `chmod 600` sentence to criterion 1. The issue itself names `chmod 600` as a remedy ("with `umask 077` / `chmod 600`").
- [ ] **Half of the Scope has no success criterion.** Scope promises a passage in ch.6 §6.1 and a pointer from ch.5. All four criteria test only `--help` and runtime behaviour, so Do can omit both documents and pass. The same applies to the advice in Notes: `$XDG_RUNTIME_DIR`, delete afterwards, never `/tmp`. Add a reviewer-checkable criterion for the passage (it states `0600`, the command, a new file, deletion and the location), or drop it from Scope.
- [ ] **"User docs" from the issue has been swapped for design docs without saying so.** The issue asks to "Document the manual loop … in the user docs and `--help`". Scope puts it only in `docs/design/architecture/` (ch.6 and ch.5), which `docs/README.md` calls "the living description of the design". `README.md` has no usage section and there is no user guide, so the choice may be reasonable. "Settled at Plan" records only docs versus `--output`, not where the user docs go. State that the repository has no user docs and that `--help` plus ch.6 stand in for them, or have the maintainer confirm.
- [ ] **Location advice needs a fallback.** The brief says "Recommend `$XDG_RUNTIME_DIR` … Never suggest `/tmp`". The contract it cites (0005 §12, ~l.3064) also says what to do when that variable is unset or its file system is refused: a fresh `0700` directory on an accepted file system. A hand-run user in a cron, `su` or container shell may have it unset, and a copied `"$XDG_RUNTIME_DIR/review.txt"` then points at `/review.txt`. Also, `decide` refuses any file system other than tmpfs, ext2/3/4, xfs or btrfs (`handback.py:181-182`), so "private (`0600`)" is not the only condition on the file. Say whether the help uses a plain `FILE` or a path, and whether the passage mentions the fallback and the file-system limit.
- [ ] T5 Judgment — Decide whether the recorded path-based prior-art search suffices — the brief records merged work for the affected CLI and architecture files and reports zero closed-unmerged PRs, while the one-commit target can corroborate the historical launcher example only (`brief.md:25`, `docs/design/proposals/draft/0001-gnucash-auto-booking-pipeline.md:713`).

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
- Iteration delta (if iterating): Auto-iterate (round 2): rebuilding for the implementation-level findings — C5 Causal adequacy — Make the directory guidance reliably establish the prerequisites for private creation — BusyBox `ls -ld` omitted the ACL marker and the copied recipe yielded `0644` and exit 5. An inherited ACL also made the documented `mktemp -d` fallback create an unwritable `0500` directory (`src/autobook/cli.py:132`, `docs/design/architecture/06-runtime-view.md:65`, `docs/design/architecture/06-runtime-view.md:73`).. Deferred, not addressed here: 7 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-22

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 6 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
