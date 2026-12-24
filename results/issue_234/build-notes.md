# Build notes: issue 234, mistyped-path-is-usage-error (iteration 2)

Base: `origin/main` at `eaa33ba`. Line numbers are the base's.

## What changed since iteration 1

The finding: `_rules_accept` caught every `OSError` around a block that also reads and
closes the file (`cli.py:580-589`), so an `EIO` on close, after the read, was reported as
"cannot read the candidate file" with exit 2. Now `handback.check` raises its own
exception, `NothingHandedBackError`, from the first `lstat` only, and both callers catch
only that. A failing close leaves `main` as an `OSError`, as it does on the base.

## The change

- `src/autobook/pipeline/handback.py`
  - `:30`, after `:36`, after `:54`: `NothingHandedBackError(OSError)` and the set of the
    three errnos, `_NOTHING_THERE`.
  - `:104-105`: the docstring of `check` names the exception and the three errnos.
  - `:109-112`: the first `lstat` raises it for `ENOENT`, `ENOTDIR`, `ENAMETOOLONG`.
    Every other errno, `ELOOP` included, is still `RefusedError`.
- `src/autobook/cli.py:510` (`_decide`) and `:588` (`_rules_accept`): catch the new
  exception instead of `FileNotFoundError`. It is an `OSError`, so `exc.strerror` and the
  messages stay as they were, without the path.
- `docs/design/architecture/05-building-block-view.md:1477-1481` and `:1494-1496`;
  `.oss-scanner/threat_model.md:598-603`. They say these errors "count as" no file handed
  back: `ENAMETOOLONG` also comes from an over-long whole path to a file that exists (the
  adversary's observation on iteration 1).
- `tests/test_review_file_privacy.py`: the comment at `:373-374`; a `CHANGES` entry
  `_directory_now_a_file` (after `:492` and `:504`); the "nothing handed back" section
  after `:557`, with a new test for the failing close.

`handback.read`, the errors of the open and the refusal texts are untouched.

## Alternatives ruled out

- **Split the `try` in `_rules_accept`** so that only `check` is inside. It also fixes the
  finding, but the refusal message of the candidate file is then needed in two handlers
  (about 8 more lines in `cli.py`), and correctness again depends on how each caller lays
  out its `try`. The named exception takes 5 lines and holds for any caller.
- **Re-raise all three as `FileNotFoundError`.** 2 lines fewer in `cli.py`, but the class
  would contradict the errno, and a `FileNotFoundError` from elsewhere in the block would
  still be taken for this one.

## Refuting the test

**(a) Genuine red?** Yes. `engine/scripts/run-verify.sh` on this `patch.diff`: 71 passed
with the fix; with the production hunks reverted, 6 failed and 65 passed (`C4 PASS`). The
6 are cases 1, 2 and 4: `decide`, `decide --check` and `rules accept`, each for
`under_a_file` and `name_too_long`. The `missing` cases, the new `CHANGES` entry and the
close test are guards, green in both legs. The close test does catch iteration 1's
defect: with `except OSError` put back in `_rules_accept`, it alone fails (1 failed, 70
passed).

**(b) Production path?** Yes. The tests call `autobook.cli.main`, which runs the real
`handback.check`; the `CHANGES` entry calls the real `handback.read`.

**(c) Fixture includes the fault?** Yes. The three paths are real: one through the saved
review file itself, a name of `PC_NAME_MAX + 1` characters, and a missing name.
`_nothing_at` asserts the errno the real `lstat` gives before the command runs. The close
error is injected (the descriptor is really closed, then `EIO` is raised), since a real
one cannot be produced on a local file.

## Checks run

- `engine/nox.sh gate`: success (fmt, lint, types, test-3.14 with 3178 passed, licences,
  typos, docs). It needs PyPI for the nox environments.
- `run-verify.sh` ran with `PDCA_DEPS_STAMP` set to a copy of the stamp in `$TMPDIR` and
  `PDCA_PIP=false`, because the instance `.venv` is read-only here. Nothing was installed.
- `.pre-commit-config.yaml` holds only the secret guard, no formatter or linter. I did not
  run it: nothing was staged or committed.
