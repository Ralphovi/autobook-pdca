## Summary
**User impact:** If you give `autobook decide --from` or `autobook rules accept
--from` a wrong path, such as one that treats a file as a folder or has an
overlong name, Autobook says your file was refused because it could not be
checked. There is no such file, so you, or a script driving Autobook, go looking
for a permissions problem instead of correcting the path.

Both commands now report such a path the way they already report a missing file:
"cannot read the file", as a usage error.

Reported in [#234](https://github.com/Ralphovi/autobook/issues/234).

## Motivation
Exit code 5 says something about a file that was handed back: it did not pass.
A script that acts on that code reports the wrong problem when there was no file
at all. Nothing unsafe happens today, since nothing is read or recorded.

## What to look at
The point to judge is which errors now count as "no file was handed back":
the file is not there, part of the path is a file and not a folder, or the path
or a name in it is too long. Everything else stays a refusal, including a loop
of symbolic links.

To try it, with `f` an existing private regular file:

    autobook decide --from f/x; echo $?
    autobook rules accept --from f/x --coa f; echo $?

Both printed 5 before and print 2 now.

## Root cause
The hand-back check passed only "file not found" through from its first `lstat`
and turned every other `OSError` into a refusal. Both commands share that check.

## Fix
- `handback.check` raises a new `NothingHandedBackError` (an `OSError`) when the
  first `lstat` fails with `ENOENT`, `ENOTDIR` or `ENAMETOOLONG`.
- `_decide` and `_rules_accept` catch that class instead of `FileNotFoundError`.
  Only the first `lstat` raises it, so a later error, such as a failing close
  after `rules accept` has read the file, is not reported as a missing file.
- The messages are unchanged and still name no path.
- The docstring, chapter 5 of the architecture docs and the threat model now name
  the three errors.

A failing close still escapes as an uncaught `OSError`, as before. The new test
for it expects that, so a change that handles it must update the test too.

## Verification
- **Claim:** `ENOTDIR` and `ENAMETOOLONG` on the first `lstat` exit 2 for
  `decide`, `decide --check` and `rules accept`, and the store is unchanged.
  - **Checked:** `src/autobook/pipeline/handback.py:117-122`,
    `src/autobook/cli.py:510` and `:588`.
  - **Test:** `tests/test_review_file_privacy.py:604` and `:617`, on real paths.
    These cases fail without the fix (exit 5) and pass with it. The missing-file
    cases pass both ways.
- **Claim:** other `lstat` errors are still refused.
  - **Test:** `test_a_file_lstat_cannot_inspect_is_refused`
    (`tests/test_review_file_privacy.py:378`: `EACCES`, `EIO`, `ELOOP`).
- **Claim:** a path that stops working after the check is still refused.
  - **Test:** `tests/test_review_file_privacy.py:495` and `:511` add the case of
    a folder replaced by a file.
- **Claim:** a failing close is not turned into a usage error.
  - **Test:** `tests/test_review_file_privacy.py:636` (injected `EIO`).
- **Whole suite:** `nox -s gate` passes. With the fix reverted, 6 of the 71 tests
  in `tests/test_review_file_privacy.py` fail; with it, all 71 pass.

Fixes #234
