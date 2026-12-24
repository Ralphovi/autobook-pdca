# Brief — issue 235 / say-why-no-acl-support-refuses

> The Plan artifact (docs 02 §PLAN). Do reads ONLY this file.
> All line numbers are on `origin/main` at `eaa33ba`.

- **Slug:** say-why-no-acl-support-refuses
- **Defect:** On a file system that does not report POSIX ACLs (ext4 mounted `noacl`, a tmpfs built without `CONFIG_TMPFS_POSIX_ACL`), reading `system.posix_acl_access` fails with `EOPNOTSUPP` for every file. `_has_acl` passes on every error except `ENODATA` (`src/autobook/pipeline/handback.py:186-196`), and `check` turns it into "it cannot be checked: Operation not supported" (`:123-126`). The refusal is right, because it fails closed. The message is not enough: every file the user saves there is refused, and nothing says that the file system is the cause or what to change.
- **Success criterion:** Tests in `tests/test_review_file_privacy.py` show:
  1. With `os.getxattr` failing with `EOPNOTSUPP` for the access ACL, `decide` still refuses (exit 5, file never parsed, store byte-identical, "nothing was recorded"). The reason starts with `it cannot be checked: `, says that the file's file system does not report ACLs, and says to save the file on one that does, of an accepted type (tmpfs, ext2, ext3, ext4, xfs, btrfs). It names `$XDG_RUNTIME_DIR` only as an example under that condition, never as a sure remedy. The tests assert the parts; that the condition governs every place named is read by the reviewer.
  2. The same when it is `os.listxattr` that fails with `EOPNOTSUPP`.
  3. The advice is for the ACL read only. With `EIO` from the ACL read, and with `EOPNOTSUPP` from the file-system type lookup (`filesystem_type`, replaced with the module's `_inject` helper), the refusal keeps the plain reason and does not contain the advice.
  4. `rules accept --from` on a file in the state of case 1 exits 5 with "the candidate file is refused: ", the same advice, and no mention of a review file.
- **Falsifiability:** Cases 1, 2 and 4 go red on the host under C4-verify (plain pytest): with the production hunks reverted the message is "Operation not supported" and the new assertions fail. Case 3 is a guard. The errno is injected, as the existing test does (`tests/test_review_file_privacy.py:357-372`), because a test cannot mount a file system. No name the patch adds is imported.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Conflicts with:** 234
- **Ordering note:** #234 edits the same module and the same test file. This is a conflict, not a dependency: nothing here needs #234's change. The driver puts the two into different waves, #234 first, and (`wave_mode = "stack"`) folds #234's accepted change into the base this bundle is built on. The line numbers here are those of `eaa33ba` and shift on that base, so find the code by function name. #237 (which file-system types are accepted) is open, not in this batch, and touches the same module.
- **Surfaces:** code
- **Difficulty:** low
- **Scope:** The words of the refusal where the ACL read (`_has_acl`, its `listxattr` and its `getxattr`) fails with `EOPNOTSUPP` (on Linux the same number as `ENOTSUP`). The shared handler in `check` (`handback.py:123-126`) also catches errors of `fstat` and of the type lookup; those keep their words. / out of scope: accepting such a file (the refusal stays, exit 5), which file systems are accepted (#237), the reasons for other errors, the first `lstat` (#234), and a check in `autobook doctor`: Autobook has no such command, so there is nothing to extend (see *Open question*).
- **Repro instruction:** Run the existing case `test_a_file_whose_acl_cannot_be_read_is_refused[EOPNOTSUPP]` and print the captured standard error: it reads "it cannot be checked: Operation not supported". By hand, the same on an ext4 image mounted with `-o noacl` (needs root, not required for this cycle).
- **External dependencies:** none
- **Test file:** tests/test_review_file_privacy.py
- **Citations expected:** Do must cite path:line on the target branch for every change. The type names are already in `_ACCEPTED_TYPES` (`handback.py:34`) and in the type refusal (`:182`).
- **Prior-art check (triage cycles):** Searched by path (`handback.py`, `tests/test_review_file_privacy.py`): `_has_acl` is unchanged since #195 (`dc9409b`). The repository has no open and no closed-unmerged PR.
- **Disposition hint:** likely-fix

## Notes for Do

- `handback` serves two commands. `RefusedError.reason` is put after "the review file is refused: " by `decide` and after "the candidate file is refused: " by `rules accept` (`src/autobook/cli.py:583-587`). The issue's proposed text says "save the review file under …", which would be wrong for the second: write "save it …".
- The ACL is read before the file-system type is checked (`handback.py:179-182`), so a file on a type that is refused anyway can also end here. Advice of the form "another file system that supports POSIX ACLs" would send that user to a file system that is refused again. Naming the accepted types avoids that, and the order of the checks can stay.
- `CONFIG_TMPFS_POSIX_ACL` is a kernel option: without it no tmpfs of that machine reports ACLs, `$XDG_RUNTIME_DIR` included, and that is where the driver already puts the file (proposal 0005 §12). So "save it under $XDG_RUNTIME_DIR" alone would send that user back to where the file is.
- A suitable text: "it cannot be checked: its file system does not report ACLs; save it on one that does (tmpfs, ext2, ext3, ext4, xfs or btrfs), for example under $XDG_RUNTIME_DIR if that one does". The tests should assert the parts named in the criterion, not the whole sentence.
- No document quotes this message, so no document changes.

## Open question

The issue asks whether `autobook doctor` should check the driver's hand-back directory. There is no `doctor` command in the design (proposal 0005 §4.2) or in the code. This brief leaves it out. If it is wanted, it needs an issue of its own.

## STOP discipline

Draft only until Check sign-off. Pushing to a feature/draft branch and opening a
draft PR MAY happen during the cycle (useful for CI feedback). The PR MUST NOT be
marked ready before sign-off accepts.

## Plan-review response

Plan-review response: all three findings accepted. (1) `$XDG_RUNTIME_DIR` is kept, because the issue asks for it and it is the right place on most machines (ext4 `noacl`), but only under the condition that it reports ACLs; criterion 1, Notes and the suggested text say so. (2) No `Depends on`: the change does not need #234's. The ordering note now says how the driver orders the two and what base Do gets. (3) The advice belongs to the ACL read; Scope says so, and criterion 3 has a case that fails if it is put on the shared handler for every `EOPNOTSUPP`.
