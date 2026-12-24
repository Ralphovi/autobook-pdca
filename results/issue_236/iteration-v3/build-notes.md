# Build notes: issue 236, iteration 3

Line numbers are on the worktree, `b72c1c1` (main `eaa33ba` with #234 folded in), patch applied.

## What changed

- `src/autobook/cli.py:117-144` (`_REVIEW_FILE_HELP`), used at `:203`: the text of
  `review-file --help`. `RawDescriptionHelpFormatter` keeps each command on one line.
- `src/autobook/cli.py:215-219`: `decide --from FILE` must be private (0600, no ACL).
- `docs/design/architecture/06-runtime-view.md:51-88`: the passage on the hand-run loop in 6.1.
- `docs/design/architecture/05-building-block-view.md:1365-1366`: the pointer to it.
- `tests/test_review_loop.py`: new. What `decide` accepts is unchanged.

## The finding carried forward (round 2)

v2 told the user to look for a `+` in `ls -ld`, which BusyBox does not print, and to use
`mktemp -d` as it is, which gives an unwritable `0500` directory under some inherited ACLs.
Both instructions are gone. The new ones do not depend on how a tool prints an ACL:

1. **Directory of mode 0700, set by `chmod 700` after `mktemp -d`.** This repairs the `0500`
   case. It also protects the content whatever ACL is inherited: on a directory with an ACL
   the group bits are the ACL's mask, so `0700` disables every named entry.
2. **`autobook decide --check --from FILE` before editing.** This is the same check that
   `decide` makes, so it cannot disagree with it, and it records nothing.
3. **Repair with `setfacl -b` and then `chmod`,** for the directory and the file. `setfacl -b`
   removes a directory's default ACL too. The text also covers a file that passes the check
   but is not writable (`0400`), and a machine without `setfacl` (use another directory).

I followed the ch.6 commands, taken from the document, with the parent of `mktemp -d` holding
four default ACLs (owner `r-x`; others may read; a named user; owner without any access),
under `/bin/sh` and under `busybox sh` with BusyBox's `mktemp` and `chmod`. All 8 runs ended
with a `0700` directory, a writable `0600` file and `decide` exit 0. `setfacl` was the
host's, as BusyBox has none. That script is not shipped, because the brief leaves case 5 to
the reviewer. The prose was shortened after this run; the commands were not changed.

The round 1 fixes remain: the ACL cases, and `PYTHON_COLORS=0` for coloured help on 3.14.

## Ruled out

- A longer documented command (`… && setfacl -b FILE`): the brief fixes its text.
- `getfacl` in place of `ls -ld`: it is as likely to be missing as `setfacl`, and the user
  would have to interpret it. `decide --check` gives the verdict itself.
- `review-file --output FILE`: settled at Plan. Accepting ACL files: weakens the check.

## Refuting my own test

- **(a) Genuine red? Yes.** With only the `src/` hunk reverted: 7 failed, 1 passed, all
  seven by assertion and none by error. The pass is the case 4 guard, as the brief expects.
  With the hunk: 8 passed (`engine/nox.sh test-3.14 -- tests/test_review_loop.py`).
- **(b) Production path? Yes.** `/bin/sh` runs `autobook.cli.main` in subprocesses, on
  command lines taken from the real help. Only the installed entry point is replaced, by a
  script on `PATH`, as the brief asks. The test adds `--config` to the `decide` commands.
- **(c) Fixture includes the fault? Yes.** The umask is `022` and gives a real `0644` file;
  the ACL cases set a real default ACL, which the kernel applies.

## Checks run

- `engine/nox.sh gate`, Python 3.14, `FORCE_COLOR=1`: all sessions passed (3186 tests, ruff,
  mypy, licences, typos, docs). Python 3.11 to 3.13 were not run.
- `gitleaks` on the patch: no leaks. The commit hook itself was not run.
- `engine/scripts/run-verify.sh` was not run: v2 found that it needs to write in the
  instance's `.venv`, which is read-only to Do. The legs above used the nox runner.

## For the sign-off

- Case 5 is prose; no test covers it.
- The two repair tests skip where `setfacl` is not installed (it is on this host). The ACL
  tests need a temporary directory on a file system with POSIX ACLs.
- The passage is longer than the "short passage" of the brief (38 lines), because of the
  ACL cases that rounds 1 and 2 asked for.
- Leftovers: `.nox/acl236/` in the worktree (ignored by git), and `aclp/`, a small probe
  directory I put in the sandbox's `$TMPDIR` (`/tmp/claude-1000`), outside my two roots.
