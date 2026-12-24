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
