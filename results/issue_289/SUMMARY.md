# Result — issue 289 / private-directory-before-the-command

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: `autobook review-file --help` and architecture ch.6 §6.1 give the copyable command `(umask 077 && autobook review-file > FILE)` before they say that FILE belongs in a private directory (mode `0700`). A user who copies the command on first sight runs it wherever they are. Both texts also say without qualification that the command makes the file private (`This command makes it 0600`, "This creates it private"). A default ACL on the directory overrides the umask, so that can be false. The caveat stands two paragraphs further down in the help and four in ch.6.
- Success criterion: In the output of `autobook review-file --help`, (1) the step that puts FILE in a directory of the user's own with mode 0700 comes before the line with the `umask 077` command, and (2) the caveat that a default ACL of the directory can override the umask also comes before that line, with the statement that the command makes the file 0600. Two new tests, one for each point, assert the position in the text and not only that the words occur. Every existing test of `tests/test_review_loop.py` stays green. Ch.6 §6.1 has the same order and the same caveat (read at review; no test reads it).
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: The order of the steps and the wording of the 0600 claim, in `_REVIEW_FILE_HELP` (`src/autobook/cli.py:137-176`) and in ch.6 §6.1 (`docs/design/architecture/06-runtime-view.md:51-90`). / out of scope: what `decide` accepts or refuses; the advice on each refusal; the `decide --help` text; proposal 0001's old snippet (`0001-gnucash-auto-booking-pipeline.md:713`); any new command or option.

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: likely-fix
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (2 of 12 failed), green with it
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

Issue #289 moves the private-directory instructions and the default ACL caveat ahead of the copyable review-file command in CLI help and architecture §6.1.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines a visible privacy failure and two independently testable conditions for readers who copy the first command they see (`brief.md:7`). |
| C2 Reproduction (red pre-fix) | PASS | With the production changes stashed, each new assertion failed at its own check against emitted CLI help and the ten existing tests passed (`tests/test_review_loop.py:173`, `tests/test_review_loop.py:178`). |
| C3 Change | PASS | Both user entry points meet the agreed prerequisites before the first redirection, including entry into the fallback directory in §6.1 (`src/autobook/cli.py:152`, `docs/design/architecture/06-runtime-view.md:67`, `docs/design/architecture/06-runtime-view.md:77`). |
| C4 Verification (red→green) | PASS | The independent rerun went from two expected failures to all 12 review-loop tests passing, matching the frozen red→green gate (`gate-logs/C4-verify.log:43`). |
| C5 Causal adequacy | PASS | Addressing the instructions where the reader first acts prevents reliance on a later warning after a potentially exposed file has been written (`src/autobook/cli.py:152`, `src/autobook/cli.py:159`). |
| T1 Structure | PASS | The help presents the copyable command on its own line, and §6.1 orders setup, redirection and the pre-edit check as a usable procedure (`src/autobook/cli.py:159`, `docs/design/architecture/06-runtime-view.md:83`, `docs/design/architecture/06-runtime-view.md:89`). |
| T2 Shape | PASS | The revised guidance fits the documented responsibility for where review files are kept, and the threat-model gate reported no covered path touched (`.oss-scanner/threat_model.md:1348`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | Running the copied command produced an accepted `0600` file in the ordinary case, and the kernel-inherited ACL cases were refused until the documented remedies were applied (`tests/test_review_loop.py:199`, `tests/test_review_loop.py:229`). |
| T4 Contribution | N/A | The PR description is drafted after Check and the substantive contribution audit runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm earlier merged, closed and rejected work for the three affected paths — the brief records a file-by-file search and identifies #236 and PR #284, and the single-commit target cannot corroborate that history (`brief.md:19`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether a reader copying the first command can identify a suitable private directory and understand when `0600` is conditional — the directory is what protects counterparty names if inherited permissions are broader than expected (`src/autobook/cli.py:152`, `docs/design/architecture/06-runtime-view.md:56`). |

### Verification evidence

I ran the actual CLI and verified that its rendered help places mode `0700` and the ACL qualification before the single copyable redirection. I read §6.1 and checked the same sequence, including the fallback `cd` and the pre-edit check. The disposable target matched the supplied patch again after the stash was restored (`src/autobook/cli.py:152`, `docs/design/architecture/06-runtime-view.md:67`).

Independent formatting, lint, type, licence, spelling and documentation checks passed. The Python 3.13 full-suite rerun passed 4,776 tests and hit sandbox-denied loopback sockets in 118 Paperless cases. The frozen Python 3.14 nox run passed 4,894 tests and all eight sessions (`tests/test_paperless.py:116`, `tests/test_paperless.py:781`, `gate-logs/C4-ci.log:152`, `gate-logs/C4-ci.log:182`).

Docker socket access was denied in the review sandbox. Local collection in a runtime-only environment with pytest collected 4,906 tests, matching the frozen container run (`gate-logs/C4-testenv-collect.log:41`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 289

**Verdict: could not refute.** No NEEDS-HUMAN findings. One factual inaccuracy, carried over from the old text, is noted for information.

## Refutation attempts

- **Red→green evidence: holds, reproduced independently.** I ran `tests/test_review_loop.py` in a scratch copy with its own venv (beancount, scikit-learn, pytest, hypothesis). With the fix: 12 passed. With `src/autobook/cli.py` from the pre-fix commit: 2 failed, 10 passed, the same two tests as in `gate-logs/C4-verify.log`. I did not re-run the full `nox -s gate`; for that I rely on `gate-logs/C4-ci.log`.
- **"Each test is red on its own": holds.** `tests/test_review_loop.py:170` and `:176`. Moving only the directory paragraph (`src/autobook/cli.py:152-154`) below the command fails only the directory test. Moving only the ACL caveat (`src/autobook/cli.py:157`) below the command fails only the 0600 test. Neither hides the other.
- **Tautology or parallel copy: no.** `tests/test_review_loop.py:163-167` runs the real `autobook review-file --help` in a subprocess and splits the output at the command. It asserts that the command was found, so a missing command cannot pass silently.
- **Broken help hooks: none.** The `umask 077` and `decide --check` lines, the "For a file that exists already", "For its mode" and "For an ACL" advice, and "as described above" (`src/autobook/cli.py:173`) all still resolve. The existing tests that run those commands pass. The changed help lines are at most 79 characters wide.
- **Is the new 0600 caveat true? Yes.** `src/autobook/cli.py:156-157`, `docs/design/architecture/06-runtime-view.md:77-80`. In a `0700` directory that had inherited a default ACL, a redirection under `umask 077` made a `0644` file.
- **Chapter 6 order: matches the criterion.** The directory step and its `cd "$DIR"` (`docs/design/architecture/06-runtime-view.md:56-67`) and the ACL caveat (`:73-75`, `:78-79`) both come before the command (`:83`). The closed file-system list and the warning against a bare `mktemp -d` are kept. No test covers this order, as the brief says.

## For information, no action required for this issue

- `docs/design/architecture/06-runtime-view.md:73-75` says `chmod 700` is needed because a default ACL overrides "the mode `mktemp` asks for". I could not reproduce that. Under permissive default ACLs, with and without a named-user entry, `mktemp -d` still made a `0700` directory (ext file system, umask `022` and `000`). A default ACL replaces the umask, but the mode requested by the program still limits the result. The `chmod 700` is harmless and the instructions remain safe; only the stated reason is wrong. The pre-fix text made the same claim, and this patch moved and reworded it. If the paragraph is edited again, drop "and the mode `mktemp` asks for" and call the `chmod` a precaution.

<!-- pdca:leaf-complete -->

### Advisory — security-review

**Attacker-reachable inputs this diff touches: none.** No attacker-reachable input touched: the patch changes only a constant help string (`src/autobook/cli.py:148-167`), a documentation section (`docs/design/architecture/06-runtime-view.md:51-93`) and two tests. No parsing, permission check, ledger write or model request changes.

## Findings

No findings.

## What I checked

The text is guidance on keeping counterparty names private, so I checked that following it is at least as safe as before.

- **Directory claim** (`src/autobook/cli.py:152-154`, `docs/design/architecture/06-runtime-view.md:56-58`): "No other user can reach a file in there, whatever its mode" is right for a user-owned `0700` directory. With an ACL present, the group bits show the ACL mask, so mode `0700` leaves named entries without effect.
- **0600 claim** (`src/autobook/cli.py:156-159`): now qualified before the command. The existing tests at `tests/test_review_loop.py` run the command under a default ACL and confirm that the file can then come out as `0644` and that `decide` refuses it.
- **Nothing protective was dropped**: the new-file requirement, `chmod 600`, delete and recreate if others could write to it, `decide --check` before editing, the ban on shared or synced folders, and chapter 6's ban on putting the file directly in `/tmp` or `/dev/shm` all remain. The commands are unchanged.
- **Chapter 6 order**: the `mktemp` / `chmod 700` / `cd` block (`docs/design/architecture/06-runtime-view.md:67`) now precedes the redirection, so the file is created inside the private directory.
- **Tests**: `gate-logs/C4-verify.log` shows both new tests red with the production change reverted and green with it. I read this log and did not re-run the tests.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] T5 Judgment — Confirm earlier merged, closed and rejected work for the three affected paths — the brief records a file-by-file search and identifies #236 and PR #284, and the single-commit target cannot corroborate that history (`brief.md:19`).
- [x] Validation — fitness-to-purpose — Decide whether a reader copying the first command can identify a suitable private directory and understand when `0600` is conditional — the directory is what protects counterparty names if inherited permissions are broader than expected (`src/autobook/cli.py:152`, `docs/design/architecture/06-runtime-view.md:56`).
- [x] **Criterion (2) can pass while the reader who copies on first sight still misses the caveat.** The brief accepts the ACL caveat "in the same sentence or the next one". In the help, the claim sentence ends in a colon and runs straight into the command (`src/autobook/cli.py:151-153`: "This command makes it 0600:" and then `(umask 077 && …)`). The "next sentence" is therefore the one after the command (`:155`). Moving "A default ACL of the directory overrides the umask" from `:163` to `:155` would satisfy the brief, but the unqualified claim would still be all that stands above the command. That is the reader the Defect line describes ("A user who copies the command on first sight"). Ch.6 has the same shape (`docs/design/architecture/06-runtime-view.md:55-59`). Suggested revision: require the caveat **before the command line** in both texts, and have the test assert that position. It is also easier to test than "same or next sentence", which has no clear meaning across an indented command block.
- [x] **The planned red does not show that the caveat assertion works.** The brief says "A new test asserts both", and Falsifiability counts one revert as red for both. In a single test, the order assertion fails first on `main` ("mode 0700" at `cli.py:159` follows "umask 077" at `:153`), so pytest never reaches the caveat assertion. A vacuous one would go unnoticed, for example `"default ACL" in text`, which already passes on `main` because of `:163`. Suggested revision: ask for two tests, or require each assertion to be shown red on its own against today's text.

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
- By / date: Eduard Ralph / 2026-12-31

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 2 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
- Ch.6 §6.1: drop the claim that a default ACL overrides the mode `mktemp` asks for; call the `chmod 700` a precaution.
