# Security review (advisory): review-file hand-back privacy check (#195)

**Attacker-reachable inputs this diff touches:** the review file handed back to `autobook decide --from FILE` (threat model *Where untrusted input enters* item 5). Here the threat is its **container**, not its text: the file's owner, mode, ACL, type, file system and identity over time. Anyone who can write to it can forge an approval. Other local users can reach it, and so can a driver that stores it badly. The parser (content) is child-1's and was not re-reviewed.

## What I checked (target source with the patch applied)

- **Placement.** `handback.check` is the first statement of `_decide` (`src/autobook/cli.py:448-457`). It runs before `configuration.load`, the ledger reader and staging. A refusal returns exit 5 and opens nothing. `test_a_refused_file_opens_no_store_and_reads_no_ledger` covers this.
- **Type and symlink.** `os.lstat` plus `_require_regular` run before any open (`src/autobook/pipeline/handback.py:105`). The file is then opened once with `O_NOFOLLOW | O_NONBLOCK` (`handback.py:155`), and an `ELOOP` from a symlink swapped in after the `lstat` is refused (`handback.py:108-111`). A FIFO swapped in opens without blocking, and `fstat` then refuses it (`handback.py:166`). A device swapped in between the `lstat` and the open would be opened `O_RDONLY`. 0005 §12 explicitly leaves that window to the driver, so it is not a finding.
- **Owner and mode.** `owner_of(fstat) == os.getuid()` and `mode & 0o077 == 0` are checked on the descriptor, not the path (`handback.py:167-171`).
- **ACL** (`handback.py:181-196`):
  - An `nfs4_acl` in `listxattr` is refused.
  - In `posix_acl_access`, any tag other than USER_OBJ, GROUP_OBJ or OTHER is refused. That includes a named-user entry with permissions 0 under a mask, and a bare MASK entry, which is refused conservatively.
  - A wrong version or a ragged length is refused.
  - `ENODATA` alone counts as "no ACL". Any other errno raises and becomes "cannot be checked" (`handback.py:115-118`).
  - I checked the little-endian layout against `posix_acl_xattr.h` (version `u32` = 2; tag `u16`, perm `u16`, id `u32`), and it matches.
- **File system** (`handback.py:79-95`). The mount ID comes from `/proc/self/fdinfo/<fd>` and its type from `/proc/self/mountinfo`, so the lookup goes through the descriptor and never back to the path. I checked whether a crafted mount point could spoof the type through `partition(b" - ")`. It cannot: the kernel escapes spaces in mountinfo path fields as `\040`, so `" - "` only appears as the separator. FUSE (`fuse.*`, `fuseblk`), `overlay` and `nfs` are not in the set and are refused. A missing `mnt_id` or mount line raises `ENOENT` and the file is refused.
- **Swap and change** (`handback.py:123-142`). The file is read through the checked descriptor only. After the read, `fstat` is compared on owner, mode, size, `mtime_ns` and `ctime_ns`, and `lstat(path)` is compared on dev and ino. An in-place write between the steps changes `ctime`, and a rename over the path changes the inode; both are refused. A same-length edit within the timestamp granularity can pass. 0005 §12 documents that as defence in depth and the driver's duty, so it is not a finding.
- **Leakage.** Refusal messages carry only a fixed reason, the octal mode and `strerror` (`handback.py:51, 170, 210-211`). They never include file content or the path. No log or model path is touched.
- **Descriptor hygiene.**
  - The descriptor is closed on every exit: on a `_checked` failure (`handback.py:114`) and by the `with handed:` block in `cli.py`.
  - The checked descriptor is kept above stdio with `F_DUPFD_CLOEXEC`, so it cannot be the descriptor that `decide` later points stdout at (`handback.py:156-162`). `test_a_command_started_with_a_standard_descriptor_closed_reads_the_file` covers this.
- **Tests.** `tests/test_review_file_privacy.py` has a synthetic test for every refusal case in the brief. That includes the mask-0 named-user ACL, the NFSv4 ACL, an unknown ACL form, a lookup that cannot be made, the swaps between `lstat` and open, the swaps and changes between the steps, and the placement test. All of them pass in `gate-logs/C4-ci.log:88` (2389 passed). The tests use only synthetic data.

**Verdict on the code:** I found no exploitable finding in the production change. It implements the 0005 §12 check as specified.

## Findings

- NEEDS-HUMAN [impl] — **Not rated (documentation; no ledger or privacy outcome on the scale).** `.oss-scanner/threat_model.md:446-448` still says "Autobook will check the file it is handed back (designed only; today it is read plainly)". That file's own rule is that "each change that lands code updates this file to describe the code". After this patch the statement is false, and a later reviewer would treat a working check as a known gap. The T2 gate flags the same thing (`gate-logs/T2-threat-model.log`). Fix: rewrite the sentence in the present tense, listing the regular file, owner, `& 0o077`, POSIX and NFSv4 ACL, `O_NOFOLLOW`/`O_NONBLOCK`, accepted file-system types, the swap re-check and the "cannot be checked" refusals. Name `tests/test_review_file_privacy.py`, and say that step B runs without the writer lock until #38. The *Known gaps* bullet at `:907-908` already reads correctly.
- NEEDS-HUMAN [human] — **Gate evidence, not a code defect: RED/GREEN is unconfirmed.** C4-verify did not run any test: `ERROR: Unknown marker(s) in '-m' expression: applier`, 0 tests ran (`gate-logs/C4-verify.log`). So nothing has shown that the new tests fail with the production hunks reverted to child-1's plain read. Reading the tests, each refusal asserts exit 5, so a plain read that exits 0 would fail them, and the FIFO test is guarded against hanging. Still, that is my reading, not a run. A human should fix the harness's marker expression, or confirm the red leg by hand, before treating the falsifiability criterion as met.

<!-- pdca:leaf-complete -->
