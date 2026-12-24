# Build notes: issue 236, iteration 4

Line numbers are on the worktree, `b72c1c1` (main `eaa33ba` with #234 folded in), patch applied.

## What changed

- `src/autobook/cli.py:117-150` (`_REVIEW_FILE_HELP`), used at `:212-213`: the text of
  `review-file --help`, printed as written so that no command is wrapped.
- `src/autobook/cli.py:208-211`: the entry in `autobook --help` points to that text.
- `src/autobook/cli.py:225-228`: `decide --from FILE` must be private (0600, no ACL).
- `docs/design/architecture/06-runtime-view.md:51-84`: the passage on the hand-run loop in 6.1.
- `docs/design/architecture/05-building-block-view.md:1365-1366`: the pointer to it.
- `tests/test_review_loop.py`: new. What `decide` accepts is unchanged.

## The finding carried forward (round 3)

1. **The fallback now names its parent directory** (ch.6:70):
   `mktemp -d /dev/shm/review.XXXXXX`, a tmpfs. `mktemp -d` alone follows `$TMPDIR`, which I
   reproduced with the uutils, GNU and BusyBox versions; a named parent ignores it in all
   three. The passage says why the parent must stay, and what to do where `/dev/shm` fails.
2. **The repair now depends on the reason `decide` names** (cli.py:142-146): `chmod` for the
   mode, `setfacl` and `chmod` for an ACL, a copy in another directory for the file system.

Two things I found on the way, which the finding does not mention:

- **Splitting by reason is not enough.** `decide` checks mode, ACL, then file system
  (`handback.py:187-191`). On NFSv4 it therefore names the ACL, never the file system, and
  no `setfacl` clears that. So the copy is also the way out "where these do not help". A
  plain `cp` leaves an ACL behind, so it covers a machine without `setfacl` too.
- **`df -T` is not reliable either.** BusyBox's called the tmpfs `/dev/shm` a `devtmpfs`
  here. The text names no tool to look the type up; `decide --check` gives the verdict.

I also took up the two Low notes of the last security review: the help now says "never in a
shared or synced folder", and to recreate a file that others could write to.

## Replayed by hand

Commands taken out of ch.6 and the help, against the real `decide`:

- The fallback line as written, in `/dev/shm`, under dash, bash and `busybox sh`: accepted.
- With another parent, `$TMPDIR` elsewhere, and 7 parents (no default ACL and six hostile
  ones, which gave files of mode 0644, 0444, 0400, 0044, 0664 and 0440): all 21 runs ended
  with a `0700` directory and a writable `0600` file that `decide` accepts. The BusyBox runs
  had no `setfacl`. Nothing was created in `$TMPDIR`.
- A parent that is missing or not writable: the line fails, and the shell stays where it was.
- File-system refusals: the type was **injected**, as `tests/test_review_file_privacy.py`
  does. I had no refused mount, and no real NFSv4.

## Ruled out

- **A command that picks the directory by its type**: one more line of about 150 characters,
  `for p in …; do case $(stat -f -c %T "$p") in tmpfs|ext2/ext3|xfs|btrfs) …`. It would be a
  second copy of the list in `handback.py:34`, in another spelling.
- **Repeating the advice on refusals in ch.6**: about 5 more lines that no test runs. Ch.6
  points to the help, whose commands the tests run.
- **A test with an injected file-system type**: about 12 lines that would mostly test the
  injection. The refusal itself is covered by `tests/test_review_file_privacy.py:339`.
- `review-file --output FILE`: settled at Plan.

## Refuting my own test

- **(a) Genuine red? Yes.** With only the production hunks reverted: 9 failed, 1 passed. All
  nine fail on assertions. The pass is the case 4 guard, as the brief expects.
- **(b) Production path? Yes.** `/bin/sh` runs `autobook.cli.main` in subprocesses, on
  commands taken from the real help. Only the installed entry point is replaced, by a script
  on `PATH`, as the brief asks. The test adds `--config` to the `decide` commands.
- **(c) Fixture includes the fault? Yes.** Umask `022` gives a real `0644` file, and the ACL
  cases set a real default ACL, which the kernel applies.
- **Does it catch wrong advice, and not only missing advice? Yes.** I put six wrong versions
  into the help, one at a time. Five went red, v3's rejected sentence among them. The sixth
  (`setfacl` without the `chmod`) passed, so I added
  `test_the_command_against_an_acl_clears_the_mode_as_well`, and it is now caught.

## Checks run on the final patch

- `engine/scripts/run-verify.sh`: `C4 PASS — red without the fix (9 of 10 failed), green with
  it`. `PDCA_DEPS_STAMP` pointed to a copy of the stamp, as the instance is read-only to Do.
- `engine/nox.sh gate` with `FORCE_COLOR=1` on 3.14: all sessions passed, 3188 tests.
- The new module on 3.11, 3.12 and 3.13: 10 passed on each.
- `gitleaks` 8.21.2 on the four files and the patch: no leaks. The hook pins 8.30.1; the hook
  itself was not run.

## For the sign-off

- Case 5 is prose; no test covers it.
- The pointer in `autobook --help` (cli.py:208-211) is not in the success criterion. I added
  it because the reviewers kept asking whether users will find the help in time.
- The passage is 34 lines, longer than the brief's "short passage". Rounds 1 to 3 asked for
  the ACL and fallback parts.
- Two tests need `setfacl` and are skipped without it. It is installed here.
- Possible follow-up, out of scope here: on NFSv4 `decide` blames an ACL when the file system
  is the cause, because it checks the ACL first.
- Leftovers: `.nox/probe236/` in the worktree (ignored by git). The `/dev/shm` run wrote
  outside my two roots, in the sandbox's own `/dev/shm`; a check afterwards found it empty.
