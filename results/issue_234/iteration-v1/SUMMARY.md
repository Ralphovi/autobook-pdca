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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (6 of 70 failed), green with it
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

# Issue #234 — Report mistyped review and candidate paths as usage errors in Autobook.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines three first-lookup errors that warrant exit 2 and separately pins exit 5 for privacy refusals and failed rechecks (`brief.md:8`, `brief.md:21`). |
| C2 Reproduction (red pre-fix) | PASS | With the production changes stashed, six real-path cases returned 5 instead of 2 for `ENOTDIR` and `ENAMETOOLONG` across both commands, including `decide --check` (`tests/test_review_file_privacy.py:612`, `tests/test_review_file_privacy.py:631`). |
| C3 Change | PASS | Both CLI entry points give the specified command-specific diagnostic for the three first-lookup cases, and the living architecture records the exit-code contract (`src/autobook/cli.py:510`, `src/autobook/cli.py:588`, `docs/design/architecture/05-building-block-view.md:1496`). |
| C4 Verification (red→green) | PASS | The independent run reproduced six failures before the fix and 70 passing tests after it. The frozen logs show the full CI gate and container collection passed (`gate-logs/C4-ci.log:147`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Keep usage classification tied to the initial lookup — a fault-injected descriptor close `EIO` now returns 2 from `rules accept` after the file was read (`src/autobook/cli.py:581`, `src/autobook/cli.py:588`, `src/autobook/pipeline/handback.py:77`). |
| T1 Structure | PASS | Both callers share the first-lookup classification, so the two commands agree on which pathname errors count as missing input (`src/autobook/pipeline/handback.py:112`, `src/autobook/cli.py:507`, `src/autobook/cli.py:581`). |
| T2 Shape | PASS | The threat model names the three first-lookup exceptions and documents that failures of the privacy checks still refuse the file (`.oss-scanner/threat_model.md:597`). |
| T3 Runtime | PASS | The rerun showed byte-identical staging on usage errors, no candidate-rule output file, and continued refusal when a checked pathname disappears or its parent becomes a regular file (`tests/test_review_file_privacy.py:510`, `tests/test_review_file_privacy.py:612`, `tests/test_review_file_privacy.py:631`). |
| T4 Contribution | N/A | Contribution artifacts are drafted after Check, so the gate defers their substantive audit until publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm prior-art coverage for both changed documentation paths and the closed or rejected work search — the brief records three source and test paths, and the disposable checkout only has a synthetic base commit (`brief.md:26`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm that exit 2 and the command-specific diagnostic give downstream drivers the right recovery action for all three initial pathname errors, with exit 5 reserved for a hand-back refusal (`docs/design/architecture/05-building-block-view.md:1477`, `docs/design/architecture/05-building-block-view.md:1496`). |

**Independent checks.** I stashed the two production files while retaining the patched tests, then restored them. Python 3.13 gave 6 failed and 64 passed before the fix, 70 passed after it, and 438 passed across the privacy, decide, rules accept, and import-boundary suites. Host collection found 3,189 tests with the optional Fava module skipped. Docker socket access was denied locally, and the local full nox run could not install its dependencies. The spelling and docs sessions passed locally. The frozen CI log records 3,177 passing tests and successful formatting, lint, type, licence, spelling, and docs sessions. The frozen container log records 3,189 collected tests. The threat-model gate reported no matching security-relevant path, so I checked the updated threat-model text directly (`gate-logs/C4-verify.log:178`, `gate-logs/C4-ci.log:117`, `gate-logs/C4-ci.log:147`, `gate-logs/C4-testenv-collect.log:41`, `gate-logs/T2-threat-model.log:10`).

**Descriptor close check.** I ran `rules accept` with a private synthetic candidate and injected `EIO` after closing its descriptor. The base propagated the error. The patch returned 2 and printed `error: cannot read the candidate file: Input/output error`. The candidate had already been read when the close failed (`src/autobook/cli.py:582`, `src/autobook/pipeline/handback.py:77`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 234

**Outcome: could not refute the fix.** There are no NEEDS-HUMAN findings. Two edge cases and one gate remark are recorded below as observations.

## Attempts that failed to refute

- **The evidence reproduces.** I re-ran it in a fresh virtualenv, not from the gate log. With the patch, `test_review_file_privacy.py`, `test_rules_accept.py` and `test_decide.py` give 419 passed. With `src/` reverted, they give 6 failed and 413 passed. The 6 are the ENOTDIR and ENAMETOOLONG cases of `decide`, `decide --check` and `rules accept`, each failing on `5 != 2`, which is the reported defect.
- **The tests use the production path.** They call `cli.main` with real paths, and `_nothing_at` first asserts the errno a real `os.lstat` gives (`tests/test_review_file_privacy.py:598`). The new tests inject nothing. The expected standard error is compared whole, so "refused" cannot slip in.
- **The guards are not vacuous.** Adding `ELOOP` to `_NOTHING_THERE` (`src/autobook/pipeline/handback.py:39`) fails the existing `[ELOOP]` case. Letting `read` re-raise `ENOTDIR` (`handback.py:146`) fails the new `[directory_now_a_file]` case.
- **Other inputs to `check` behave as the brief says.** ENOTDIR also covers `f/x/y` and `link-to-file/x`. A looping directory link, a dangling final link and a directory are still `RefusedError`.
- **No refusal leaks into exit 2 through the wider `except OSError` in `_decide`** (`src/autobook/cli.py:510`). Errors of the open and of the descriptor checks are still turned into `RefusedError` (`handback.py:122-132`), and `with handed:` is outside that `try`.

## Observations (no action required)

- **"There is then no file to check" is not always true for `ENAMETOOLONG`** (`src/autobook/pipeline/handback.py:107-109`; the same reason is given in `docs/design/architecture/05-building-block-view.md:1495-1497` and `.oss-scanner/threat_model.md:599-601`). The kernel also returns it when the whole path exceeds `PATH_MAX`, even if the file exists. Concrete case: a mode `0644` file in 25 nested 200-character directories. `check` on its relative name refuses it for its mode (exit 5). `check` on its absolute path of about 5,000 characters raises `ENAMETOOLONG`, now exit 2. It fails safe, since nothing is opened or parsed, and the brief requires exit 2 for this errno. Only the stated reason is too strong.
- **In `rules accept` the wider `except` also covers closing the file** (`src/autobook/cli.py:581-588`). There the `with` block, and so `os.close` in `HandedBack.__exit__` (`handback.py:77`), is inside the `try`. With an injected `EIO` on close, the patch prints `cannot read the candidate file: Input/output error` and exits 2; before it, the `OSError` escaped `cli.main`. The comment "nothing was handed back" is wrong for that case, but the outcome is safe and arguably better, and a failing close of a read-only local file is not a realistic input.
- **The T2 row's "no security-relevant path touched" is unwarranted as a statement about this diff** (`check-gates.json`, `T2-threat-model`). `src/autobook/pipeline/handback.py` is the check that the threat model describes at `.oss-scanner/threat_model.md:589-604`, so that pass is no evidence that the threat model was considered. It does no harm here: the patch updates that paragraph, and the new text matches the code. The gate's path list is harness matter, outside this diff.

<!-- pdca:leaf-complete -->

### Advisory — security-review

Attacker-reachable inputs this diff touches: the `--from` path of `decide` and `rules accept` (chosen by the driver) and the file-system state at that path, in the hand-back check that runs before the review or candidate file is read.

**No security finding.** The change only moves `ENOTDIR` and `ENAMETOOLONG` on the first `lstat` from exit 5 to exit 2. No file that was refused before is now opened, parsed or recorded.

What I checked (by reading the source; test results are from the frozen gate log, I did not re-run them):

- **The exception still stops the run** (`src/autobook/pipeline/handback.py:111-117`): only `ENOENT`, `ENOTDIR` and `ENAMETOOLONG` are re-raised, and every other `lstat` error is still a `RefusedError`. Both callers return at once (`src/autobook/cli.py:508-511`, `:583-589`), before configuration, ledger, staging or rules file is opened.
- **The wider `except OSError`** (`src/autobook/cli.py:510`, `:588`): the errors from open, `fstat`, ACL and file-system-type checks are already turned into `RefusedError` inside `check` (`handback.py:120-132`), as are those of the second step in `read` (`handback.py:142-147`). So none of them can now come out as exit 2. The one other call newly covered is the `os.close` when the `with` block ends in `rules accept` (`cli.py:581-582`). I have no realistic way to make closing a read-only descriptor fail on the accepted file systems, and it would still record nothing, so it is not a finding.
- **Someone who can change a parent directory** can now get exit 2 where they got exit 5 (by making a parent a regular file). They could already get exit 2 by removing the review file, so they gain nothing.
- **Messages** (`cli.py:511`, `:589`): only `strerror` is printed, never the path or file content.
- **Tests**: they use real paths for all three errors on both commands (`tests/test_review_file_privacy.py:565-631`), and add the `ENOTDIR` case for the second step, which must stay a refusal. The existing `EACCES`/`EIO`/`ELOOP` refusal test is kept. `gate-logs/C4-verify.log` shows 6 of 70 tests red without the fix and all green with it.
- **Threat model** (`.oss-scanner/threat_model.md:598-601`) and chapter 5 now name the same three errors as the code.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C5 Causal adequacy — Keep usage classification tied to the initial lookup — a fault-injected descriptor close `EIO` now returns 2 from `rules accept` after the file was read (`src/autobook/cli.py:581`, `src/autobook/cli.py:588`, `src/autobook/pipeline/handback.py:77`).
- [ ] T5 Judgment — Confirm prior-art coverage for both changed documentation paths and the closed or rejected work search — the brief records three source and test paths, and the disposable checkout only has a synthetic base commit (`brief.md:26`).
- [ ] Validation — fitness-to-purpose — Confirm that exit 2 and the command-specific diagnostic give downstream drivers the right recovery action for all three initial pathname errors, with exit 5 reserved for a hand-back refusal (`docs/design/architecture/05-building-block-view.md:1477`, `docs/design/architecture/05-building-block-view.md:1496`).
- [ ] The list of statements that stop being true misses one. `docs/design/architecture/05-building-block-view.md:1494-1495` says "A check that cannot be made refuses." After the fix, an `lstat` failing with `ENOTDIR` or `ENAMETOOLONG` exits 2 instead. The brief names only `:1476-1478` in ch.5; add this sentence. Related wording to check in the same pass: the module docstring `src/autobook/pipeline/handback.py:14` ("A file whose check cannot be made is refused"). In `.oss-scanner/threat_model.md:598`, "(an `lstat`, … that fails), exits 5" also needs the exception, not only the closing clause the brief quotes.
- [ ] Success criterion 6 asks for "a refusal with exit 5" but points Do at the `_removed` case. That case is in `CHANGES`, whose test calls `handback.read` directly and asserts only `RefusedError` (`tests/test_review_file_privacy.py:519-527`), so no exit code is observed. Say which is wanted: a `CHANGES` entry matching "cannot be checked again" (enough, since this step is out of scope), or a CLI-level test like `test_decide_refuses_a_file_replaced_while_it_loads_the_ledger` (`:540`) that really asserts exit 5.
- [ ] "Notes for Do" states the rule as "A path that cannot name any file … is a usage error", which is broader than the scope. A path through a looping directory symlink also cannot name a file, yet `ELOOP` stays exit 5. Tell Do to name the three errnos in the docstring, ch.5 and threat model, and not to copy the general sentence, which would document behaviour the code does not have.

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
- Iteration delta (if iterating): Auto-iterate (round 1): rebuilding for the implementation-level findings — C5 Causal adequacy — Keep usage classification tied to the initial lookup — a fault-injected descriptor close `EIO` now returns 2 from `rules accept` after the file was read (`src/autobook/cli.py:581`, `src/autobook/cli.py:588`, `src/autobook/pipeline/handback.py:77`).. Deferred, not addressed here: 4 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-22

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 3 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
