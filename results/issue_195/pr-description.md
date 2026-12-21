## Summary

**User impact:** saving the review file is how you approve transactions, but `autobook decide` believed any file it could read. A file that someone else was able to write, or that was swapped for another one, could be recorded as your approval.

This PR makes `decide` check that the file is private to you before it believes it. If it is not, nothing is recorded and the reason is printed.

Reported in [#195](https://github.com/Ralphovi/autobook/issues/195).

## Motivation

The review design (proposal 0005 §12) and the threat model both require this hand-back check, and `decide` did not have it yet. An approval is only worth something if nobody else could have written it.

## What to look at

`decide` now refuses, with exit code 5, a review file that:

- gives group or others any access, or has an access control list
- belongs to another user
- is a symbolic link, a named pipe or anything else that is not a regular file
- is on a file system other than tmpfs, ext2/3/4, xfs or btrfs
- changes or is replaced while `decide` is running
- cannot be checked

**This changes what you need to do:** a file saved with the common mode `0644` or `0664` is now refused. It must be `0600`.

To try it, save a valid review file, run `chmod 0640 FILE`, then `autobook decide --from FILE`. Before this change it recorded the decisions; now it refuses them.

**Not covered yet:** no writer lock is held between checking the file and reading it, so another `decide` running at the same time is not waited for. The design puts that lock there; it is tracked in #38.

## Root cause

`decide` opened the path it was given with a plain `open()` and parsed whatever came back. Nothing looked at the file's type, owner, permissions or file system, or whether it was still the same file.

## Fix

- New module `src/autobook/pipeline/handback.py`, in two steps.
  - `check` is the first thing `decide` does, before the configuration, ledger or staging store: `lstat`, then one `open` with `O_NOFOLLOW | O_NONBLOCK`, then owner, mode, ACL and file-system checks on the open descriptor.
  - `read` reads through that same descriptor, then confirms that owner, mode, size, mtime and ctime are unchanged and that the path still names the same device and inode.
- A missing file is still a usage error (exit 2). Any other failure to check or open it is a refusal (exit 5). Messages never quote the file.
- The file-system type is taken from the descriptor's mount (`/proc/self/fdinfo` and `/proc/self/mountinfo`), not from `fstatfs` as §12 names it, because Python has no `os.fstatfs`. Without `/proc`, every file is refused.
- A change that keeps the same length within the file system's timestamp granularity can still pass the second check, a limit §12 already states.
- Both threat models and the building block view now describe the check as built. The existing `decide` tests save their file with mode `0600`.

## Verification

- **Claim:** a file that is not private is refused before the configuration, ledger or staging store is opened.
  - **Checked:** `src/autobook/cli.py:448-458`; `src/autobook/pipeline/handback.py:99-125` and `:169-181`.
- **Claim:** only the checked file is read, and a change or replacement between the two steps is refused.
  - **Checked:** `src/autobook/cli.py:476`; `src/autobook/pipeline/handback.py:128-146`.
- **Claim:** an ACL entry is refused even when the mask disables it, and an ACL that cannot be read refuses the file.
  - **Checked:** `src/autobook/pipeline/handback.py:184-197`.
- **Test:** `tests/test_review_file_privacy.py`. With the change to `src/` reverted, that file, `tests/test_decide.py` and `tests/test_skeleton.py` give 50 failures and 121 passes; with it, all 171 pass. Some of the failures are tests that call the new module directly. The command-line refusal cases for owner, file-system type and named pipe fail because the old code parsed the file, recorded it and exited 0.
- **Full gate:** `nox -s gate` passes (2392 tests, 15 deselected).

Fixes #195
