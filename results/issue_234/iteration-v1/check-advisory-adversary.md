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
