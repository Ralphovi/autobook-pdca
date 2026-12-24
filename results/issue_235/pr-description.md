## Summary
**User impact:** If you save your review file or rules candidate file on a disk
that does not report access control lists (ACLs), Autobook refuses every such
file and only says "Operation not supported". You cannot tell that the disk is
the cause, or where to save the file instead.

This PR keeps the refusal, and makes the message name the cause and say what
kind of file system to save the file on.

Reported in [#235](https://github.com/Ralphovi/autobook/issues/235).

## Motivation
This hits anyone whose working location is, for example, ext4 mounted with
`noacl`, or whose kernel builds tmpfs without ACL support. Saving the file again
in the same place never helps, so without a reason the user is stuck.

## What to look at
The new wording, in the hand-back check that both `decide --from` and
`rules accept --from` use:

> it cannot be checked: its file system does not report ACLs; save it on one that
> does and is tmpfs, ext2, ext3, ext4, xfs or btrfs, for example under
> $XDG_RUNTIME_DIR if that one does

`$XDG_RUNTIME_DIR` is deliberately conditional: on a kernel that builds tmpfs
without ACL support, it does not report ACLs either.

To try it, save a `0600` review file on an ext4 image mounted with `-o noacl`
(needs root) and run `autobook decide --from <file>`. Expect exit 5 and the
message above. The tests simulate the failing system call instead.

## Root cause
On such a file system, reading the access ACL fails with `EOPNOTSUPP`. The ACL
check passed that error to the general "cannot be checked" handler, which can
only repeat the operating system's text.

## Fix
`_checked` in `src/autobook/pipeline/handback.py` catches `EOPNOTSUPP` around the
`_has_acl` call and raises a refusal with the new reason. Any other error is
re-raised unchanged. The general handler is left alone, because it also covers
`fstat` and the file-system type lookup, where this advice would be wrong.

The set of refused files, the order of the checks and the exit code do not
change. The message lists the accepted types because the ACL is read before the
type is checked, so "any file system with ACLs" could send a user to one that is
refused next.

## Verification
Line numbers are with this change applied on top of the fix for #234.

- **Claim:** a file whose ACL read fails with `EOPNOTSUPP` is still refused, now
  with the cause and the advice.
  - **Checked:** `src/autobook/pipeline/handback.py:189-201`.
  - **Test:** `tests/test_review_file_privacy.py:389`, for both `listxattr` and
    `getxattr`: exit 5, file never parsed, staging unchanged. Fails pre-fix,
    passes post-fix.
- **Claim:** the wording also fits `rules accept --from`.
  - **Checked:** `src/autobook/cli.py:583-587` adds "the candidate file is
    refused:", and the reason says "save it", not "review file".
  - **Test:** `tests/test_review_file_privacy.py:396`. Fails pre-fix, passes
    post-fix.
- **Claim:** other errors keep their plain wording.
  - **Checked:** `src/autobook/pipeline/handback.py:192-194` re-raises them.
  - **Test:** `tests/test_review_file_privacy.py:419` (`EIO` from the ACL read)
    and `:427` (`EOPNOTSUPP` from the type lookup). These are guards and pass
    both before and after.
- **Whole suite:** `nox -s gate` passes. A real `noacl` mount was not tried.

Fixes #235
