# Build notes: issue 236, iteration 2

Line numbers are on the worktree, `b72c1c1` (main `eaa33ba` with #234 folded in), patch applied.

## What changed

- `src/autobook/cli.py:117-139` (`_REVIEW_FILE_HELP`), used at `:195-200`: `review-file
  --help` now says the file must be private, gives the command on its own line, says "new
  file or `chmod 600`", warns about directory ACLs, and names `decide --from`. It uses
  `RawDescriptionHelpFormatter`, so argparse cannot wrap the command.
- `src/autobook/cli.py:211-214`: `decide --from FILE` says "private to you (mode 0600, no
  ACL)" and points to `review-file --help`.
- `docs/design/architecture/06-runtime-view.md:51-76`: the longer passage in 6.1.
- `docs/design/architecture/05-building-block-view.md:1365-1366`: pointer from *Review file*.
- `tests/test_review_loop.py`: new. What `decide` accepts is unchanged.

## The two findings carried forward

1. **Inherited default ACLs.** Reproduced with `setfacl -d` on tmpfs, umask 077:
   - Default ACL `u::rwx,g::rx,o::rx`: the file is `0644`; `chmod 600` repairs it.
   - Default ACL with a named entry: the file is `0644+`; after `chmod 600` it is `0600+`
     and still refused; `setfacl -b FILE` then `chmod 600 FILE` leaves only base entries.
   - `mktemp -d` below such a directory inherits the default ACL; `setfacl -k DIR` removes
     it, and the command then gives `0600`.

   The help now says to use a directory whose `ls -ld` shows no `+`, and gives `setfacl -b`
   for a file that already took entries. Ch.6 adds `mktemp -d` and `setfacl -k`. The test
   `test_a_default_acl_defeats_the_command_as_the_help_warns` sets a real default ACL and
   shows both refusals.
2. **Coloured help under `FORCE_COLOR` on Python 3.14.** The test's subprocess now sets
   `PYTHON_COLORS=0`, which Python checks before `FORCE_COLOR`. Without that setting the
   `decide` help test fails under `FORCE_COLOR=1` on 3.14; with it, it passes.

## Ruled out

- Changing the command to survive an ACL (adding `&& chmod 600 FILE`, `setfacl -b`): the
  brief fixes the command's text, `chmod` alone fails with named entries, and the file would
  still be readable until the `chmod` ran.
- `review-file --output FILE`: rejected by the maintainer at Plan.
- Accepting ACL files in `decide`: the check must not be weakened.

## Refuting my own test

- **(a) Genuine red? Yes.** With only the `src/` hunk reverted (`engine/nox.sh test-3.14 --
  tests/test_review_loop.py`): 5 failed, 1 passed. All five are assertion failures, not
  errors. The one that passes is the case 4 guard, as the brief expects. With the hunk: 6 passed.
- **(b) Production path? Yes.** Real `/bin/sh` subprocesses run `autobook.cli.main`, with
  the command line taken from the real help output. Only the installed entry point is
  replaced, by a script on `PATH`, as the brief asks.
- **(c) Fixture includes the fault? Yes.** Umask `022` is set on the subprocess and gives a
  real `0644` file; the ACL cases set a real default ACL that the kernel applies.

## Checks run

- `engine/nox.sh gate` on Python 3.14 with `FORCE_COLOR=1`: all sessions passed (ruff format
  and lint, mypy, 3184 tests, licences, typos, docs). 3.11 to 3.13 were not run.
- `gitleaks` on the patch, (stands in for the commit hook, which was not run): no leaks.
- `engine/scripts/run-verify.sh` could **not** be run here: it exits 77 because it writes a
  lock in the instance's `.venv`, which is read-only to Do. The red and green legs above went
  through the nox runner instead. Check runs the real C4-verify.

## For the sign-off

- Case 5 (the ch.6 passage and the ch.5 pointer) is prose; no test covers it.
- `setfacl -b` and `-k` were checked by hand only: the tests do not call `setfacl`, which a
  CI machine may not have.
- `test_a_default_acl_…` needs a temporary directory on a file system with POSIX ACLs, as
  `tests/test_review_file_privacy.py` already does.
