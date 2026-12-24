# Adversarial review: issue 235

**Attempted to refute the evidence, the fix and the verdict; could not. No NEEDS-HUMAN findings.**

## Evidence

- **Red→green reproduced independently.** I ran `tests/test_review_file_privacy.py` on copies of the target, in a fresh environment with the declared dependencies. With `src/autobook/pipeline/handback.py` reverted: 3 failed, 72 passed. With the fix: 75 passed. The three failures are the ones in `gate-logs/C4-verify.log`, and they fail on the missing advice, not on setup.
- **The production path is exercised.** The tests call `cli.main` for `decide` and `rules accept`, and only the errno is injected (`tests/test_review_file_privacy.py:372`).
- **The injected errno matches a real kernel.** I called `handback.check` on `/proc/self/environ`, a regular file, mode 0400, owned by the user, on a file system without ACLs. `listxattr` succeeds there and `getxattr` fails with errno 95. The old code says "Operation not supported"; the new code gives the advice (`src/autobook/pipeline/handback.py:196`). 20 refusals leaked no descriptor. A real ext4 `noacl` mount was not tried: the sandbox does not allow mounts.
- **The tests are not tautologies.** I made seven changes to the fix, and six turned the tests red: advice for every errno, accepting the file, dropping "if that one does", dropping btrfs from the list, writing "save the review file", and moving the type lookup into the new `try`.
- The seventh, an extra `os.fstat` inside the new `try` (`src/autobook/pipeline/handback.py:189`), stayed green. No test guards that `fstat` errors keep their plain words. Criterion 3 does not ask for one, and the code as written is right, so this is a note and not a finding.

## Fix

- **Fails closed.** `EOPNOTSUPP` always raises `RefusedError`, and every other errno is re-raised to the shared handler unchanged (`src/autobook/pipeline/handback.py:191-200`).
- **No advice from the wrong call.** The `try` holds only `_has_acl`, so `EOPNOTSUPP` from the type lookup at `src/autobook/pipeline/handback.py:203` keeps its plain reason.
- **No remedy that is refused again.** A file on an unlisted type can reach this message before the type check. The text requires a file system that reports ACLs *and* is an accepted type, and it puts `$XDG_RUNTIME_DIR` under that condition (`src/autobook/pipeline/handback.py:197-199`).
- **Wording fits both commands.** The reason says "save it", and `rules accept` puts its own prefix before it. The test checks that "review file" does not appear.
- **Note for #237, no action here:** the accepted types are now written out in two messages (`src/autobook/pipeline/handback.py:198` and `:204`) besides `_ACCEPTED_TYPES` (`:34`). A change to the list must update all three.

## Verdict

- **No unwarranted claim found that affects this diff.** `check-gates.json` says "red without the fix (3 of 75 failed), green with it", which is what I got. The replaced `EOPNOTSUPP`/`EIO` test lost no coverage: both errnos are now tested for both `listxattr` and `getxattr`.
- **Not re-run:** the full `nox` gate. Its log, `gate-logs/C4-ci.log`, shows every session successful.

<!-- pdca:leaf-complete -->
