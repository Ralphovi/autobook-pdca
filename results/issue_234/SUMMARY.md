# Result — issue 234 / mistyped-path-is-usage-error

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: `autobook decide --from PATH` exits 2 (usage) only when the last component of the path is missing. A path that cannot name a file for another reason exits 5, "the review file is refused: it cannot be checked", as if a file existed and were not private. `handback.check` re-raises only `FileNotFoundError` from its first `lstat` and turns every other `OSError` into `RefusedError` (`src/autobook/pipeline/handback.py:107-112`). `rules accept --from PATH` goes through the same check and has the same defect (`src/autobook/cli.py:578-589`). Reproduced on 2026-12-22 for both commands: `missing` gives 2, `f/x` (where `f` is a regular file) gives 5 with "Not a directory", and a 300-character name gives 5 with "File name too long". It fails safe, since nothing is parsed or recorded, but a driver that reads exit 5 as "your review file is not private" reports the wrong thing.
- Success criterion: Tests appended to `tests/test_review_file_privacy.py` show each of the following with real paths, not an injected errno, unless stated:
  1. `decide --from <regular file>/x` (`ENOTDIR`) exits 2. Standard error starts with `error: cannot read the review file: ` and does not contain "refused". The store is byte-identical.
  2. The same for a last component longer than the file system allows (`ENAMETOOLONG`).
  3. The same for a missing file (`ENOENT`). This is a guard: it is green before and after.
  4. `rules accept --from` exits 2 for the paths of cases 1 and 2, with `error: cannot read the candidate file: `.
  5. Every other `lstat` error is still a refusal with exit 5. The existing `test_a_file_lstat_cannot_inspect_is_refused` (`:378`, `EACCES`, `EIO`, `ELOOP`) passes unchanged.
  6. In the second step (`handback.read`), a path that has become `ENOENT` or `ENOTDIR` since the check still raises `RefusedError`, "it cannot be checked again". The existing `_removed` entry of `CHANGES` (`:495-505`) covers `ENOENT`; add an entry there whose parent directory was renamed away and replaced by a regular file. That level is enough: that `decide` turns a `RefusedError` of the second step into exit 5 is already pinned by `test_decide_refuses_a_file_replaced_while_it_loads_the_ledger` (`:540`).
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: What the first `lstat` of the hand-back check reports as "nothing was handed back" (`ENOENT`, `ENOTDIR`, `ENAMETOOLONG`), and that both callers give it exit 2. In the same PR, the statements that stop being true: the docstring of `handback.check` (`handback.py:101-106`), ch.5 `docs/design/architecture/05-building-block-view.md:1476-1478` ("or a `FILE` that `lstat` does not find") and `:1494-1495` ("A check that cannot be made refuses"), `.oss-scanner/threat_model.md:597-600` (both "an `lstat`, … that fails" and "only a path with no file at all is exit 2") and the comment above `test_a_file_lstat_cannot_inspect_is_refused`. / out of scope: the refusal messages themselves (#235), the list of accepted file systems (#237), any errno other than the three (`ELOOP` stays a refusal), errors of the open or of the second step, and any exit-code renumbering.

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: likely-fix
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (6 of 71 failed), green with it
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

Review of #234, which makes the first lookup’s `ENOENT`, `ENOTDIR` and `ENAMETOOLONG` usage errors for `autobook decide` and `autobook rules accept`.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines the three first-lookup errors, both CLI outcomes, the staging invariant and the second-step refusal cases in executable terms (`brief.md:8`, `tests/test_review_file_privacy.py:526`, `tests/test_review_file_privacy.py:604`, `tests/test_review_file_privacy.py:617`). |
| C2 Reproduction (red pre-fix) | PASS | The base returned 5 for real `ENOTDIR` and `ENAMETOOLONG` in both commands, including `decide --check`. The six failures were exit-code mismatches (`tests/test_review_file_privacy.py:612`, `tests/test_review_file_privacy.py:631`, `gate-logs/C4-verify.log:172`). |
| C3 Change | PASS | The patch stays within #234’s CLI error contract, regression coverage and corresponding architecture and threat-model text (`src/autobook/cli.py:510`, `src/autobook/cli.py:588`, `docs/design/architecture/05-building-block-view.md:1477`, `.oss-scanner/threat_model.md:599`). |
| C4 Verification (red→green) | PASS | Independent pytest rerun moved from 6 failed and 65 passed to 71 passed. The frozen logs show all eight Nox sessions succeeded and 3,190 tests collected in the test image (`tests/test_review_file_privacy.py:604`, `gate-logs/C4-verify.log:180`, `gate-logs/C4-ci.log:147`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | PASS | The first lookup is the source of the usage result. Both runs passed the descriptor-close `EIO` guard and the second-step refusal guards for `ENOENT` and `ENOTDIR` (`src/autobook/pipeline/handback.py:116`, `src/autobook/pipeline/handback.py:147`, `tests/test_review_file_privacy.py:510`, `tests/test_review_file_privacy.py:636`). |
| T1 Structure | PASS | Both command paths use the shared hand-back check, so they apply the same usage and refusal boundary (`src/autobook/pipeline/handback.py:109`, `src/autobook/cli.py:507`, `src/autobook/cli.py:581`). |
| T2 Shape | PASS | The threat model’s narrow exception matches the code and the exit-5 tests for initial lookup faults such as `EACCES`, `EIO` and `ELOOP` (`.oss-scanner/threat_model.md:599`, `src/autobook/pipeline/handback.py:119`, `tests/test_review_file_privacy.py:375`). |
| T3 Runtime | PASS | Both usage paths return before reading candidate or review bytes. The tests observed byte-identical staging, command-specific diagnostics and no rules file creation (`src/autobook/cli.py:510`, `src/autobook/cli.py:588`, `tests/test_review_file_privacy.py:612`, `tests/test_review_file_privacy.py:631`). |
| T4 Contribution | N/A | The PR description is drafted after Check. The contribution gate deferred its audit to the mandatory publish rerun (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm prior-art coverage for the five changed paths before sign-off — the brief records three path checks and a repo-wide closed-unmerged PR check. The single-commit target has no upstream history or PR records to verify merged and rejected work independently (`brief.md:26`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm that drivers should treat these three first-lookup errors as usage errors — the exit code controls whether they prompt for a corrected path or report a hand-back refusal (`src/autobook/cli.py:510`, `src/autobook/cli.py:588`). |

The red run used an archive of the disposable target’s base with only the test hunks applied. The green run used the patched target with the byte-identical test file. Both ran with CPython 3.13 and the real file system.

The broader host suite passed 3,057 tests and skipped the optional Fava module. The sandbox denied AF_INET socket creation in all 118 Paperless failures or setup errors. The frozen Nox run passed the Paperless suite (`tests/test_paperless.py:116`, `tests/test_paperless.py:788`, `gate-logs/C4-ci.log:89`, `gate-logs/C4-ci.log:117`).

The host collected 3,190 tests. Docker socket access was denied locally, so the container verdict relies on the frozen image-build and collection log (`gate-logs/C4-testenv-collect.log:10`, `gate-logs/C4-testenv-collect.log:41`). Docs validation, spelling, licence-check unit tests and Ruff checks on the changed Python files passed locally. The frozen Nox run covers the pinned tools, full formatting and lint, type checks, the licence scan and the Python 3.14 suite (`gate-logs/C4-ci.log:147`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 234, iteration 2

**Verdict: attempted to refute the evidence, the fix and the gate verdict; could not.** Nothing here needs a human decision or a rebuild. I re-ran everything below in a scratch copy of the target (Python 3.14, `beancount` and `scikit-learn` from PyPI).

## Refutation attempts that failed

- **Red→green is real.** With `cli.py` and `handback.py` reverted, 6 of 71 tests fail, all on exit 5 against 2. With the fix, 71 pass. This matches `gate-logs/C4-verify.log`. The tests drive `cli.main` with real paths, confirm the errno with a real `lstat`, and compare standard error exactly (`tests/test_review_file_privacy.py:604-632`). `test_decide.py`, `test_rules_accept.py` and `test_skeleton.py` pass too (424 in total with the bundle file).
- **The iteration 1 defect is fixed and pinned.** Changing the handler at `src/autobook/cli.py:588` back to `except OSError` turns `tests/test_review_file_privacy.py:636` red. That test is green on the red leg, so it is a guard against the v1 regression and not evidence for the issue's own defect.
- **The guards detect the wrong fixes.** Adding `ELOOP` to `src/autobook/pipeline/handback.py:39` fails the `ELOOP` case of `tests/test_review_file_privacy.py:378`. Letting `read` raise the usage error (`src/autobook/pipeline/handback.py:152`) fails both `_removed` and the new `_directory_now_a_file` (`tests/test_review_file_privacy.py:511`).
- **No input found that breaks the classification** (`src/autobook/pipeline/handback.py:116-122`). I ran both commands in a real process:
  - Exit 2: a missing file, `f/x`, a 300-character name as the last or a middle component, a path of 2,500 components, and a path through a dangling directory link.
  - Exit 5: a dangling link or a looping link as the last component, a path through a looping link, a directory, and an empty argument.
- **No contradicting text found.** I read proposal 0005 §12, ch.5, ch.14, `.oss-scanner/threat_model.md` and the review-file spec. The edited sentences name the three errors and match the code (`docs/design/architecture/05-building-block-view.md:1477`, `:1495`; `.oss-scanner/threat_model.md:599`).

## Notes, no action needed for this diff

- **A failing close still ends in a traceback.** An `EIO` from the close at `src/autobook/pipeline/handback.py:82` escapes `cli.main`, so the process exits 1, which ch.5 defines as "Nothing to do" (`docs/design/architecture/05-building-block-view.md:2445`). This was so before the patch and is outside the brief's scope. The new test asserts that the `OSError` escapes (`tests/test_review_file_privacy.py:650`), so a later change that handles it must also change that test.
- **The T2 pass carries no information.** `check-gates.json` reports "no security-relevant path touched", but the patch changes `src/autobook/pipeline/handback.py:119`, the privacy check of the handed-back file. The gate did not recognise the path. The patch does update `.oss-scanner/threat_model.md:599`, so only the gate's path list is at fault, not this change.

<!-- pdca:leaf-complete -->

### Advisory — security-review

Attacker-reachable inputs touched: the path of the handed-back review file (`decide --from`) and of the rule candidate file (`rules accept --from`), at the first `lstat` of the hand-back check (threat model, *Where untrusted input enters*, item 5). The parsing of the file's content is unchanged.

**No security finding.**

What I checked, by reading the target source and the frozen gate logs (I did not re-run tests):

- **No file gets past the check** (`src/autobook/pipeline/handback.py:117-122`): `ENOENT`, `ENOTDIR` and `ENAMETOOLONG` now raise `NothingHandedBackError` instead of `RefusedError`. Both still raise before the open, so nothing is read, parsed or recorded. Only the exit code and the message change (5 to 2). Every other `lstat` errno is still a refusal.
- **Later errors are not reclassified** (`src/autobook/cli.py:510`, `:588`): both callers catch only the new class, which only the first `lstat` raises. Errors from the open and the descriptor checks, including a file removed after the `lstat` and the `ENOENT` from `filesystem_type`, still become `RefusedError` (`handback.py:125-137`). Errors in the second step still do too (`handback.py:148-153`). An `OSError` from the close in `rules accept` is not reported as "nothing handed back".
- **Messages** (`cli.py:511`, `:589`): only the system's error text is printed, with no path and no file content.
- **Tests** (`tests/test_review_file_privacy.py`): the three errnos use real paths for `decide`, `decide --check` and `rules accept`, with the store digest unchanged. The `EACCES`, `EIO` and `ELOOP` refusals are still pinned, and the second-step `ENOTDIR` case is added. `gate-logs/C4-verify.log` shows the `ENOTDIR` and `ENAMETOOLONG` cases failing without the fix and all 71 tests passing with it.
- **Threat model text** (`.oss-scanner/threat_model.md:599-601`): it names the three-errno exception as the code implements it.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] T5 Judgment — Confirm prior-art coverage for the five changed paths before sign-off — the brief records three path checks and a repo-wide closed-unmerged PR check. The single-commit target has no upstream history or PR records to verify merged and rejected work independently (`brief.md:26`).
- [x] Validation — fitness-to-purpose — Confirm that drivers should treat these three first-lookup errors as usage errors — the exit code controls whether they prompt for a corrected path or report a hand-back refusal (`src/autobook/cli.py:510`, `src/autobook/cli.py:588`).
- [x] The list of statements that stop being true misses one. `docs/design/architecture/05-building-block-view.md:1494-1495` says "A check that cannot be made refuses." After the fix, an `lstat` failing with `ENOTDIR` or `ENAMETOOLONG` exits 2 instead. The brief names only `:1476-1478` in ch.5; add this sentence. Related wording to check in the same pass: the module docstring `src/autobook/pipeline/handback.py:14` ("A file whose check cannot be made is refused"). In `.oss-scanner/threat_model.md:598`, "(an `lstat`, … that fails), exits 5" also needs the exception, not only the closing clause the brief quotes.
- [x] Success criterion 6 asks for "a refusal with exit 5" but points Do at the `_removed` case. That case is in `CHANGES`, whose test calls `handback.read` directly and asserts only `RefusedError` (`tests/test_review_file_privacy.py:519-527`), so no exit code is observed. Say which is wanted: a `CHANGES` entry matching "cannot be checked again" (enough, since this step is out of scope), or a CLI-level test like `test_decide_refuses_a_file_replaced_while_it_loads_the_ledger` (`:540`) that really asserts exit 5.
- [x] "Notes for Do" states the rule as "A path that cannot name any file … is a usage error", which is broader than the scope. A path through a looping directory symlink also cannot name a file, yet `ELOOP` stays exit 5. Tell Do to name the three errnos in the docstring, ch.5 and threat model, and not to copy the general sentence, which would document behaviour the code does not have.
- [x] T5 Judgment — Confirm prior-art coverage for both changed documentation paths and the closed or rejected work search — the brief records three source and test paths, and the disposable checkout only has a synthetic base commit (`brief.md:26`).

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
- Pre-existing: an `EIO` from the descriptor close in `handback.py:82` escapes `cli.main` as a traceback (exit 1, "Nothing to do"); file a follow-up — the new test at `tests/test_review_file_privacy.py:650` pins the escape.
- T2 gate path list does not recognise `src/autobook/pipeline/handback.py` as security-relevant (reported "no security-relevant path touched").
