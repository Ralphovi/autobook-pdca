# Adversarial review — issue #195 (review-file hand-back privacy check)

**Verdict: I tried to refute the fix and could not.** Nothing below blocks it. The fix and
its tests hold up against every attack I made. The notes are advisory only.

## The evidence

- **The C4-verify gate's "unverifiable" result is a harness fault, not a weak test.**
  `gate-logs/C4-verify.log` shows pytest exiting 4 with `Unknown marker(s) in '-m' expression: applier`.
  The run-verify script passes `-m 'not applier'`, but `target/pyproject.toml:159-161`
  registers only `live_paperless`, and `--strict-markers` is on. So the gate never ran a test.
  I re-ran the red→green proof myself, in a scratch venv with `beancount` 3.2.3 and
  pytest 9.2.0, on tmpfs:
  - **Green** (target as patched): `tests/test_review_file_privacy.py`, `tests/test_decide.py`
    and `tests/test_skeleton.py` give 167 passed and 1 failed. The one failure is
    `test_corrections_become_corrected_index_rows_never_corpus_rows`, which needs `numpy`.
    numpy is missing from my venv, and that test has nothing to do with this diff.
    `gate-logs/C4-ci.log:88,102` shows the whole suite green on the builder's host
    (2389 passed).
  - **Red**: I took a scratch copy, set `src/autobook/cli.py` back to child-1's plain
    `open(...).read`, and removed `pipeline/handback.py`. Result: 52 failed, 5 passed. The
    5 that pass are the accept-path tests, which child-1 also passes, as it should. Every
    refusal fails, and the decide-level ones fail as ordinary assertions: exit 0 where 5 is
    expected. The FIFO test fails through its SIGALRM guard
    (`tests/test_review_file_privacy.py:553-566`) and does not hang.
- **The tests go through the production code, not a copy.** The owner and type
  injections patch module globals that `_checked`/`read` look up at call time
  (`src/autobook/pipeline/handback.py:331,361,368`). The ACL refusals use a real kernel
  `setxattr` with a mask-0 named entry (`tests/test_review_file_privacy.py:649-654`). The
  placement test runs against a missing configuration or ledger and a missing store
  (`:765-782`). The swap-during-ledger-load test patches `reader.read`, which
  `cli.py:216` looks up through the module (`:881-898`). I found no test that passes by
  tautology.

## The fix — attacks tried, none landed

- **Symlink, FIFO or device swapped in between `lstat` and `open`.** `O_NOFOLLOW` gives
  `ELOOP`, which is refused. `O_NONBLOCK` stops a FIFO from blocking, and the `fstat`
  then refuses it (`handback.py:302-307,347,360`). Both cases are tested (`:747-762`).
  A device swapped into that window does get opened, even though the comment at
  `handback.py:300` says "a device is never opened". 0005 §12
  (`0005-beancount-ledger.md:3053-3055`) makes that window the driver's duty, so this is
  not a defect.
- **ACL checks.** I tried a masked named user, a masked named group, an NFSv4 xattr, an
  unknown ACL version, and a `getxattr` failing with `EOPNOTSUPP` or `EIO`. All are
  refused (`handback.py:373-387`). A mask-only ACL is mode-equivalent, so the kernel never
  stores it. If it did, the check would refuse it (`0x10` is not in `_BASE_TAGS`), which
  is the safe direction.
- **Type lookup.** The patch reads the mount ID from `/proc/self/fdinfo` and looks it up
  in `mountinfo` (`handback.py:275-291`). That uses the descriptor, not the path, as the
  brief requires. A missing `/proc`, an unlisted mount or a missing `mnt_id` all raise
  `OSError`, which is refused ("cannot be checked"). FUSE (`fuse.*`), overlay and NFS
  types are not in the list (`:228`).
- **Changes between check and read.** The patch compares owner, mode, size, mtime_ns and
  ctime_ns, and re-checks dev/ino with `lstat` (`handback.py:324-335`). An in-place
  rewrite of the same length inside the timestamp granularity can still pass. 0005
  (`:3080-3082`) accepts that residual explicitly, so it is not a refutation. Only the
  owner, root, or a writer holding a descriptor opened while the file was still writable
  can make such a change.
- **Closed standard descriptors.** `F_DUPFD_CLOEXEC` moves the descriptor to 3 or above
  (`handback.py:348-355`), and the tests cover a closed fd 1 and a closed fd 2.
- **Descriptor leak or exception paths.** `check` closes the descriptor on any
  exception, including Ctrl-C (`:308-314`). `HandedBack.__exit__` closes it in the CLI
  (`cli.py:457-458`).

## Things the reviewer might have taken on trust (none is a NEEDS-HUMAN)

- **Exit code for `lstat` errors.** `cli.py:455-456` maps every `lstat` `OSError` to
  exit 2, not just "not found". For example, `decide --from /root/x.review` (an
  unsearchable parent directory) exits 2 with "Permission denied". The new doc text
  (`05-building-block-view.md:1352-1353`, "a `FILE` that `lstat` does not find") only
  loosely covers that. Nothing is parsed or recorded, so the brief's invariant still
  holds. This is a wording nit, not a defect.
- **`test_decide.py` now depends on the host file system.** `tests/test_decide.py:163`
  sets the file to 0600, and the real type lookup then runs, so child-1's whole `decide`
  suite assumes pytest's temporary directory is on tmpfs, ext2/3/4, xfs or btrfs. On a
  developer host with ZFS or overlay `/tmp`, or with `--basetemp` on NFS, every
  accept-path test there exits 5. The brief accepted this environment shape ("External
  dependencies") and CI runners satisfy it. I record it here only so it is not a surprise
  later.

<!-- pdca:leaf-complete -->
