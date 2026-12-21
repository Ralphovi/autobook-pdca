# Adversarial review — #195 hand-back privacy check

**Verdict: I tried to refute the fix and could not.** Nothing below needs to go back to Do. The proof the C4-verify gate could not produce, I reproduced myself. I installed the project into a venv in this scratch directory and ran a copy of the target, so `$PDCA_TARGET` was not touched.

## The red→green evidence

- **I reproduced red→green myself, so the "unverifiable" result is not a fault in the fix.** The gate (`gate-logs/C4-verify.log:10`) ran 0 tests. It failed because the harness's own `-m` expression names an `applier` marker, and `pyproject.toml:158-161` runs pytest with `--strict-markers` but registers no such marker. That is a harness/config fault. My own runs:
  - **Green:** `tests/test_review_file_privacy.py`, `tests/test_decide.py` and `tests/test_skeleton.py` gave 171 passed, including all three real `os.setxattr` ACL cases on tmpfs.
  - **Red:** I reverted the production hunks (`src/autobook/cli.py` back to `HEAD`, `src/autobook/pipeline/handback.py` removed). The new module then gave 49 failed and 11 passed. The 11 that pass are exactly the "accepted" cases: the private file, another xattr, a base-only ACL, the six file-system types and two closed descriptors. Every refusal test fails.
  - This is information for the gate owner, not a defect in this patch.
- **The carry-forward T5 finding is fixed.** It was about the owner and file-system cases at `tests/test_review_file_privacy.py:107`. In the red leg, `test_a_file_of_another_user_is_refused`, `test_a_file_on_another_file_system_type_is_refused[nfs4]` and `..._cannot_be_looked_up_is_refused` now fail with `Failed: the refused file was parsed`. That is a real assertion, reached through `decide`. Before, they died with `ModuleNotFoundError`. `_inject` swallows only the `ModuleNotFoundError` for `autobook.pipeline.handback` itself.
- **The tests run the production path, not a copy of it.** The CLI-level refusals call `cli.main([...])` and patch `review_parser.read_review_id` so the test fails if the file is parsed. They also compare staging digests before and after. The placement test (`tests/test_review_file_privacy.py:379`) points the configuration at a ledger and a store that do not exist. Any version that loaded the configuration, ledger or store before the check would exit 2, not 5, so the test would catch it.

## Attempts to break the fix, none of which landed

- **Exit-code mapping (the carry-forward C5 finding).** `src/autobook/pipeline/handback.py:107` lets only `FileNotFoundError` from `lstat` through. Every other `OSError` becomes `RefusedError`, which `src/autobook/cli.py:452-454` maps to exit 5. Injected `lstat` failures with EACCES, EIO and ELOOP are now exit 5 and are tested (`tests/test_review_file_privacy.py:332`). Fixed.
- **Swap between the check and the read.** `read()` (`handback.py:128`) compares the owner and the mode, size, mtime and ctime of the open descriptor. It then `lstat`s the path again and compares device and inode. I went through each way to change the file:
  - A `chmod`, a `setxattr` that adds an ACL, a `link()` or a rewrite in place all bump ctime.
  - A rename over the file, a swapped directory, or a symlink to the same inode all change the dev/ino the path names.
  - A file removed after the check makes the second `lstat` fail.
  - All of these are tested. I could not build a swap that keeps both ctime and dev/ino.
- **File-system type lookup (`handback.py:80`).** It reads the descriptor's `mnt_id` from `/proc/self/fdinfo` and finds that mount in `/proc/self/mountinfo`, so it never resolves the path again. Spaces inside fields are escaped as `\040`, so the `" - "` separator cannot be spoofed. If `/proc` is missing or the mount was lazily detached, the lookup raises `OSError` and the file is refused.
- **ACL parsing (`handback.py:184`).** Any tag that is not one of the three base tags counts as an ACL, and so does an unknown version or an entry length that does not divide evenly. A mask-only or mask-0 named entry is therefore refused. Exotic NFSv4-style attribute names (OpenZFS `system.nfs4_acl_xdr`, CIFS) slip past the `listxattr` check, but the type allowlist refuses ZFS and CIFS anyway.
- **FIFO, device or a link that appears between `lstat` and `open`.** The open uses `O_NOFOLLOW | O_NONBLOCK`, and `_require_regular` runs again on the `fstat` result. Both are tested at module level. Turning the file into a device would need `CAP_MKNOD` or a same-filesystem hard link to a device node, which is not realistic for a user-owned path.
- **Closed standard descriptors.** `_open` duplicates the file to descriptor 3 or above. Closed 1 and 2 are tested; closed 0 takes the same branch.

## Notes (not NEEDS-HUMAN, at most a wording nit)

- `.oss-scanner/threat_model.md:456` says "only a path with no file at all is exit 2". That is not quite true. I probed `--from regular_file/x`: `lstat` fails with `ENOTDIR`, and `handback.py:109-110` reports it as "it cannot be checked" with exit 5, although no file is there. Refusing is the conservative outcome and does no harm to privacy or the ledger. Only the wording is slightly too broad, so this does not need another round.
- Under the rubric, this diff has no Money, Ledger-write, Boundary or Licence surface. It adds no dependency (standard library only), does not import `beancount`, starts no subprocess, and writes nothing to the ledger. Refusal messages quote neither file content nor the path.

<!-- pdca:leaf-complete -->
