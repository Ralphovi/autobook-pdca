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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (9 of 10 failed), green with it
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

Review of issue #236: document how to create and hand back a private Autobook review file from the shell.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines a runnable private-file workflow, preserves the exit-5 refusal for a plain redirection, and assigns the storage and cleanup guidance to chapter 6, consistent with the review-file contract (`docs/design/proposals/draft/0005-beancount-ledger.md:3062`). |
| C2 Reproduction (red pre-fix) | PASS | With the CLI change stashed, nine assertions failed because the help omitted the privacy warning or copyable command, while the plain-redirection test still observed mode `0644` and exit 5 (`tests/test_review_loop.py:176`, `tests/test_review_loop.py:183`, `gate-logs/C4-verify.log:235`). |
| C3 Change | PASS | The affected help, hand-run guide, cross-reference, and focused tests fit the approved scope and preserve the existing handback checks (`src/autobook/cli.py:206`, `src/autobook/cli.py:219`, `docs/design/architecture/05-building-block-view.md:1365`, `docs/design/architecture/06-runtime-view.md:51`, `src/autobook/pipeline/handback.py:181`). |
| C4 Verification (red→green) | PASS | The Python 3.14 replay went from nine failures and one pass to ten passes after restoring the CLI change. Frozen evidence records 3,188 suite passes and 3,200 tests collected in the book image (`tests/test_review_loop.py:176`, `gate-logs/C4-verify.log:10`, `gate-logs/C4-ci.log:118`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Put the private-directory prerequisite before the copyable command and qualify the `0600` claim — the installed command produced `0644` and exit 5 under an inherited default ACL even in a `0700` directory, so running it first in a traversable directory can expose counterparty names before the check (`src/autobook/cli.py:125`, `src/autobook/cli.py:133`, `docs/design/architecture/06-runtime-view.md:55`, `docs/design/architecture/06-runtime-view.md:64`, `src/autobook/pipeline/handback.py:187`). |
| T1 Structure | PASS | The CLI and architecture put the guidance where users can discover it, and the tests reuse a synthetic store and drive the shell and CLI entry points (`src/autobook/cli.py:206`, `docs/design/architecture/05-building-block-view.md:1365`, `tests/test_review_loop.py:48`, `tests/test_review_loop.py:129`). |
| T2 Shape | PASS | The patch changes help text, prose, and synthetic tests. The threat-model gate found no enforcement path touched, the diff secret scan found no leaks, and the test CLI is the only new subprocess invocation (`src/autobook/cli.py:206`, `tests/test_review_loop.py:71`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | The installed CLI accepted the fresh `0600` file on tmpfs, and the guide's fallback created a `0700` directory under the explicit tmpfs parent despite an inherited default ACL and a different `TMPDIR` (`src/autobook/cli.py:127`, `docs/design/architecture/06-runtime-view.md:70`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check and the substantive audit runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm the affected-path search against merged history and closed or rejected work before sign-off — the brief records the search and cites #32 and #195, while the one-commit snapshot has no remote or PR records. The earlier `umask 077` recipe is corroborated (`docs/design/proposals/draft/0001-gnucash-auto-booking-pipeline.md:713`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether command help and the linked chapter will reach users early enough to prevent exposure — the shell creates the file before Autobook can check its destination (`src/autobook/cli.py:209`, `docs/design/architecture/05-building-block-view.md:1365`, `docs/design/proposals/draft/0005-beancount-ledger.md:3062`). |

The local nox rerun passed formatting, lint, types, licences, spelling, and docs. Its suite reported 3,070 passes. All 118 remaining selected outcomes were Paperless loopback permission failures, and a direct bind to `127.0.0.1` confirmed the sandbox restriction. Local collection found 3,203 tests. Docker access was denied, so the book-image result comes from the frozen log (`tests/test_paperless.py:107`, `gate-logs/C4-ci.log:118`, `gate-logs/C4-testenv-collect.log:41`).

The fallback replay used the guide's substitute-parent instruction on writable tmpfs inside the sandbox. With the installed console script and synthetic data, the copied command gave `0600` and exit 0 in a plain `0700` directory. A default ACL yielded `0644` and exit 5 in both `0700` and `0755` directories.

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 236, round 4

**Result: I could not refute the fix.** No implementation defect found. One scope question for the human, and three minor notes.

## For the human

- NEEDS-HUMAN [human] — `docs/design/architecture/06-runtime-view.md:51-84` and `src/autobook/cli.py:119-150`: the text has outgrown the brief's scope. The brief asked for "one short passage" in 6.1. After three rebuilds it is 35 added lines there plus a help description of about 30 lines, much of it on default ACLs, `setfacl -b`, `/dev/shm` and `$TMPDIR`. Those statements held when replayed (below), so this is not a correctness finding. Decide whether an architecture chapter and a `--help` should carry this much rare-case troubleshooting, or whether the ACL and `/dev/shm` parts should be cut or moved. Another rebuild for further rare cases would make it longer.

## Attempted and not refuted

- **Red→green evidence** (`tests/test_review_loop.py`). Replayed on copies of the target with Python 3.11 and 3.14: 10 passed with the fix; 9 failed and 1 passed with only the `src/autobook/cli.py` hunk reverted. This matches `gate-logs/C4-verify.log`. The one green in both legs is `test_a_plain_redirection_is_still_refused_until_chmod_600`, the guard the brief declares as case 4. The reds are assertion failures, not errors.
- **Production path.** The tests take the command line out of the real `review-file --help` and run it with `/bin/sh` through `autobook.cli.main`. Nothing is mocked and no command is copied into the test in its place, so a wrong command in the help would fail.
- **Earlier CI failure (round 1).** With `FORCE_COLOR=1` on 3.14 the module passes. It also passes with `COLUMNS=30` and `COLUMNS=200`.
- **Earlier directory and ACL failures (rounds 1 to 3).** I ran both `sh` blocks of `docs/design/architecture/06-runtime-view.md` as written, with only `/dev/shm` replaced by a scratch tmpfs directory, because `/dev/shm` is read-only in this sandbox. Shells: `sh`, `bash` and BusyBox `sh`. Parent directory: no default ACL, a plain one, one with a named entry, and one with `u::r-x`. The new directory was `0700` every time. Without an ACL the file was `0600` and accepted. With one it was refused, and the help's `chmod 600`, or `setfacl -b FILE && chmod 600 FILE` for the named entry, led to exit 0.
- **Weakened check** (`tests/test_review_loop.py:183`). `src/autobook/pipeline/handback.py` is not in the diff, and a `0644` file still gives exit 5.
- **Consistency.** The command in 6.1 is identical to the one in the help.

## Not verified

- The refusal for a file system `decide` does not accept (`src/autobook/pipeline/handback.py:191`) was not replayed: the sandbox does not allow mounting one. The advice for it, to copy the file elsewhere, is tested only against an ACL refusal (`test_a_copy_elsewhere_clears_what_the_commands_do_not`); for the file system the test checks the wording only. `zsh` is not installed here.

## Minor notes, no action requested

- `docs/design/architecture/06-runtime-view.md:82-84` tells the user to run `decide`, then delete the file. That is right as built, since the CLI has no `apply` yet. Step 5 of the table above it uses `apply --from FILE`, which needs the same file, so the sentence must change when the writer lands (build step 5).
- The same sentence, and `src/autobook/cli.py:148-149`, do not say "once `decide` succeeds". A user who deletes the file after a parse error (exit 5 with a line number) loses the edits.
- `needs_setfacl` skips two of the ten test cases where `setfacl` is missing. They ran in the C4-verify log (10 passed), but a runner without the `acl` package would skip them and stay green.

<!-- pdca:leaf-complete -->

### Advisory — security-review

Attacker-reachable inputs: no runtime code on an untrusted-input path changes (help text, ch.5/ch.6 prose, one new test). The new guidance does govern how the user keeps the review file, which echoes counterparty text (input 1) and carries the approvals (input 5), so I checked it.

**Findings**

- **Low** (needs the user to have put the file where others can write to it) — `src/autobook/cli.py:142-143`: the refusal advice says "For its mode … run `chmod 600 FILE`" without the condition given at `src/autobook/cli.py:130-131` ("if others could write to it, delete it and create it again").
  - **Input and who controls it:** the saved review file, editable by another local user when it is mode `0666` (or `0660`/`0664` with a shared group) in a directory they can reach, against the help's own directory advice.
  - **What goes wrong:** they change a `?` row to `a`, or change its account. `decide` refuses the mode, the user follows the advice, and `decide` then accepts the altered file as the user's approval.
  - **Concrete case:** with synthetic data, `(umask 000; autobook review-file > FILE)` in a shared directory, edit a row as a second user, `chmod 600 FILE`, then `autobook decide --from FILE`.
  - **Possible fix:** repeat "unless others could write to it" in the refusal paragraph. The ch.6 passage (`docs/design/architecture/06-runtime-view.md:63-64`) already states the condition and sends the reader to the help for refusals. I leave this to sign-off and do not think it alone justifies another round.

**Checked, no finding**

- The documented command `(umask 077 && autobook review-file > FILE)` comes with the new-file condition and the private `0700` directory requirement, which covers a symlink or another user's file planted at `FILE` in a shared directory.
- The `/dev/shm` recipe (`docs/design/architecture/06-runtime-view.md:70`) creates the directory with `mktemp -d`, and the `&&` chain does not `cd` if creation or `chmod` fails.
- The patch does not change what `decide` accepts: the owner, mode, ACL and file-system checks in `pipeline/handback.py` are untouched.
- The test uses a synthetic store (`MUSTERMARKT`). Its ACL entry names only the running user. It covers the refused cases (plain redirection, default ACL) as well as the friendly one. I did not re-run it; `gate-logs/C4-verify.log` records 9 of 10 failing without the fix, and green with it.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] C5 Causal adequacy — Put the private-directory prerequisite before the copyable command and qualify the `0600` claim — the installed command produced `0644` and exit 5 under an inherited default ACL even in a `0700` directory, so running it first in a traversable directory can expose counterparty names before the check (`src/autobook/cli.py:125`, `src/autobook/cli.py:133`, `docs/design/architecture/06-runtime-view.md:55`, `docs/design/architecture/06-runtime-view.md:64`, `src/autobook/pipeline/handback.py:187`).
- [x] T5 Judgment — Confirm the affected-path search against merged history and closed or rejected work before sign-off — the brief records the search and cites #32 and #195, while the one-commit snapshot has no remote or PR records. The earlier `umask 077` recipe is corroborated (`docs/design/proposals/draft/0001-gnucash-auto-booking-pipeline.md:713`).
- [x] Validation — fitness-to-purpose — Decide whether command help and the linked chapter will reach users early enough to prevent exposure — the shell creates the file before Autobook can check its destination (`src/autobook/cli.py:209`, `docs/design/architecture/05-building-block-view.md:1365`, `docs/design/proposals/draft/0005-beancount-ledger.md:3062`).
- [x] `docs/design/architecture/06-runtime-view.md:51-84` and `src/autobook/cli.py:119-150`: the text has outgrown the brief's scope. The brief asked for "one short passage" in 6.1. After three rebuilds it is 35 added lines there plus a help description of about 30 lines, much of it on default ACLs, `setfacl -b`, `/dev/shm` and `$TMPDIR`. Those statements held when replayed (below), so this is not a correctness finding. Decide whether an architecture chapter and a `--help` should carry this much rare-case troubleshooting, or whether the ACL and `/dev/shm` parts should be cut or moved. Another rebuild for further rare cases would make it longer.
- [x] **Cases 3 and 4 are described inconsistently.** Criterion 3 says the test "takes the redirection from the help text's form". Falsifiability says cases 3 and 4 are "green in both legs". With the production hunks reverted, the help has no form to take (`cli.py:171-173` has a one-line `help=` only), so a test that really extracts it goes red. If it stays green, it hardcodes the redirection and does not "keep the documented command true". Pick one. Either case 3 is a third red→green case, or it is a guard with a literal command and its link to the help is only case 1.
- [x] **The test cannot run the documented command as written.** The help form is `autobook review-file > FILE`. The cited precedent (`tests/test_review_file.py:1153-1167`) runs `python -c "from autobook.cli import main; …"` under `/bin/sh -c`, not an `autobook` executable. Say which part of the help text the test extracts (the `umask 077 && … > FILE` wrapper) and what replaces `autobook`. Otherwise "the documented command works" can pass with a help text whose command is wrong.
- [x] **The documented command does not fix the reporter's own next step.** After the refusal in the repro, `review.txt` exists at `0644`. `(umask 077 && … > review.txt)` onto it leaves it `0644` (checked in a shell), so `decide` refuses again. Only "Notes for Do" asks for "use a new file or `chmod 600`", and only in "the passage". Criterion 1 does not require it in `--help`, which is where the command gets copied from. No case covers an existing file. Add the new-file or `chmod 600` sentence to criterion 1. The issue itself names `chmod 600` as a remedy ("with `umask 077` / `chmod 600`").
- [x] **Half of the Scope has no success criterion.** Scope promises a passage in ch.6 §6.1 and a pointer from ch.5. All four criteria test only `--help` and runtime behaviour, so Do can omit both documents and pass. The same applies to the advice in Notes: `$XDG_RUNTIME_DIR`, delete afterwards, never `/tmp`. Add a reviewer-checkable criterion for the passage (it states `0600`, the command, a new file, deletion and the location), or drop it from Scope.
- [x] **"User docs" from the issue has been swapped for design docs without saying so.** The issue asks to "Document the manual loop … in the user docs and `--help`". Scope puts it only in `docs/design/architecture/` (ch.6 and ch.5), which `docs/README.md` calls "the living description of the design". `README.md` has no usage section and there is no user guide, so the choice may be reasonable. "Settled at Plan" records only docs versus `--output`, not where the user docs go. State that the repository has no user docs and that `--help` plus ch.6 stand in for them, or have the maintainer confirm.
- [x] **Location advice needs a fallback.** The brief says "Recommend `$XDG_RUNTIME_DIR` … Never suggest `/tmp`". The contract it cites (0005 §12, ~l.3064) also says what to do when that variable is unset or its file system is refused: a fresh `0700` directory on an accepted file system. A hand-run user in a cron, `su` or container shell may have it unset, and a copied `"$XDG_RUNTIME_DIR/review.txt"` then points at `/review.txt`. Also, `decide` refuses any file system other than tmpfs, ext2/3/4, xfs or btrfs (`handback.py:181-182`), so "private (`0600`)" is not the only condition on the file. Say whether the help uses a plain `FILE` or a path, and whether the passage mentions the fallback and the file-system limit.
- [x] T5 Judgment — Decide whether the recorded path-based prior-art search suffices — the brief records merged work for the affected CLI and architecture files and reports zero closed-unmerged PRs, while the one-commit target can corroborate the historical launcher example only (`brief.md:25`, `docs/design/proposals/draft/0001-gnucash-auto-booking-pipeline.md:713`).
- [x] T5 Judgment — Confirm prior-art coverage for the affected CLI, architecture and test paths — the brief records the production-path search and the old launcher recipe is present, while the one-commit target has no merged or closed PR history to corroborate coverage independently (`brief.md:25`, `docs/design/proposals/draft/0001-gnucash-auto-booking-pipeline.md:713`).
- [x] T5 Judgment — Confirm the recorded file-by-file search covered merged and closed or rejected work — the brief records the search for the CLI and both architecture chapters, and the earlier recipe is present, but the one-commit target has no remote or pull-request records to corroborate that coverage (`brief.md:25`, `docs/design/proposals/draft/0001-gnucash-auto-booking-pipeline.md:713`).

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
- Plan advisory: 6 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
- issue_236 follow-up (C5): in `review-file --help` and ch.6 6.1, put the private `0700` directory prerequisite before the copyable `(umask 077 && …)` command, and qualify the `0600` claim (a default ACL can override it).
