# Build notes — issue 195, review-file hand-back privacy check

Base: the wave's folded base, `642945d` (child-1 / #194 applied). "base:" lines are
there; other lines are on base + `patch.diff`.

## Read first

1. **C4-verify cannot run on this base. It is a harness defect, not this patch.**
   `engine/scripts/run-verify.sh` runs pytest with
   `-m "not applier and not live_paperless"`. Autobook no longer registers the `applier`
   marker and runs with `--strict-markers`, so pytest exits 4
   (`Unknown marker(s) in '-m' expression: applier`), nothing runs, and the gate reports
   77 UNVERIFIABLE. It will do this for every bundle on this base. I did not touch the
   engine (outside my write roots). The red and green legs below were run through
   `./engine/nox.sh test-3.14` instead.
2. **One mechanism differs from the design text.** 0005 §12 names `fstatfs` and type
   values. The patch reads the type *name* of the descriptor's mount from
   `/proc/self/fdinfo` and `/proc/self/mountinfo`. Reason and alternative are below.
   Ch.5 says so.
3. **For the PR body (the brief asks for it):** there is no writer lock between step A
   and step B (#38). 0005 §12 runs step B under it. Child-1's read is outside the staging
   transaction, so nothing serialises the two steps against another `decide`.

## What changed

| Change | Where |
|---|---|
| New module: the two-step check | `src/autobook/pipeline/handback.py` (`check` :99, `read` :122, `filesystem_type` :80, `owner_of` :75) |
| Step A is the handler's first statement | `src/autobook/cli.py:448-458` (base: `_decide` at :447) |
| Step B replaces the plain read | `src/autobook/cli.py:474-478` (base: :458-463) |
| Refusal maps to child-1's exit 5 | `cli.py:454`, `:478`, constant at :71, `_fail` at :192 |
| Comments and docstrings for exit 5 | `cli.py:7-9`, `:69-70`, `:758-760` |
| Child-1's tests save the file 0600 | `tests/test_decide.py:163` |
| New block listed as implemented | `tests/test_skeleton.py:28` |
| Docs | `14-threat-model.md:179-184`; `05-building-block-view.md:22-23, 31, 1237-1240, 1341-1342, 1349-1352, 1356-1369`, and the stale "not built" sentence removed at :1445 |

The mode and owner test follows the idiom of `staging._check_private`
(`staging.py:433-435`).

Two edits to existing tests were needed:

- `test_decide.py` wrote its saved file with the umask's mode (0644 or 0664). The new
  check rightly refuses that, so without the `chmod` most child-1 tests fail. The brief's
  "every child-1 test still passes" holds with this one-line setup change. No assertion
  changed.
- `test_skeleton.py` requires every block not in `IMPLEMENTED` to be a one-entry stub.

## Decisions

**File-system type without `ctypes`.** My first version called `fstatfs` through
`ctypes`. The full gate caught it:
`test_with_standard_error_closed_what_a_plugin_writes_stays_off_standard_output`
failed. `import ctypes` leaves `libffi.so` open on the lowest free descriptor (I probed
it: with `2>&-`, descriptor 2 is libffi right after the import). `_stdout_kept` then
takes that for standard error. Because `cli.py` imports the module, this broke `export`
too.

The alternative that keeps `fstatfs` is a lazy import with the standard descriptors held:

```python
@contextlib.contextmanager
def _standard_descriptors_held() -> Iterator[None]:
    held = []
    try:
        while (fd := os.open(os.devnull, os.O_RDWR)) <= 2:
            held.append(fd)
        os.close(fd)
        yield
    finally:
        for fd in held:
            os.close(fd)

# in filesystem_type:
    with _standard_descriptors_held():
        import ctypes  # noqa: PLC0415
```

That is about 14 lines plus the `ctypes` call. It guards the symptom and also assumes the
layout of `struct statfs`. The mount lookup loads no native code, is about 6 lines, and
uses only the descriptor. It does not go by device number because btrfs gives a file a
different one from its mount's. If you want the design followed to the letter, the sketch
above is the change.

**Descriptor kept at 3 or above** (`handback.py:150-160`). Step A runs before
`_stdout_kept`. With `>&-` the checked descriptor would be 1, and `_stdout_kept` would
then `dup2` over it.

**Which failures are exit 2 and which exit 5.** `lstat` finding nothing stays exit 2
"cannot read the review file". Child-1 tests that, and there is no file to check.
Everything after a successful `lstat` is exit 5, including an `open` that fails (for
example another user's 0600 file, which the running user cannot open): the check cannot
be made. A directory given as `FILE` changes from exit 2 to exit 5.

**ACLs.** `system.nfs4_acl` is looked for with `listxattr`, because `getxattr` for it
returns `ENOTSUP` on tmpfs and ext4 and would refuse every file. For
`system.posix_acl_access` only `ENODATA` means "none". A value in an unknown form counts
as an ACL.

**Second check, owner.** It compares against the running user, which the first check
already established. My first version ran the injected lookup on both stats, so it could
never differ; its test caught that.

## Ruled out / not done

- The writer lock (#38), `apply`'s inputs, #179's file, content checks, Windows and
  macOS: all out of scope.
- 0005 (draft) and the review-file spec are not edited; the brief limits docs to the
  threat model and ch.5.
- The `[OPEN]` adapter-boundary bullet in the threat model is untouched.

## Residuals

- A same-length edit that lands within the file system's timestamp granularity passes
  the second check. 0005 §12 states this limit.
- Ownership of the *directories* on the path is the driver's duty (0005 §12).
- If `/proc` is not mounted, every file is refused (fail closed).

## Refuting the tests

**(a) Genuine red?** Yes. I reverted the production hunks
(`git apply -R --exclude='tests/*'`, the same as C4) and ran the three test files through
`./engine/nox.sh test-3.14`: **53 failed, 115 passed**. With the patch: **168 passed**.
The 53 reds break down as:

- 18: the plain read reached the parser for a file that must be refused;
- 1: blocked on the FIFO, ended by the test's alarm;
- 5: wrong exit code or message (directory, placement ×2, swap through `decide`,
  skeleton);
- 29: `ModuleNotFoundError` for `handback` inside the test body (the injected owner and
  type cases, the module-level swap cases, the lstat/open race). The brief arranges it
  this way, but it shows only that the module is missing.

So I also disabled each check separately in the patched code and ran the new test file.
All 17 were caught: the lstat refusal, `O_NOFOLLOW`, `O_NONBLOCK`, the dup above 2,
the `fstat` regular-file test, owner, mode, POSIX ACL, NFSv4 ACL, the ACL read error,
file-system type, second-check state, second-check owner, ctime, inode, no-follow on
re-lookup, and the CLI's use of `handback.read`.

**(b) Production path?** Yes. The tests call `autobook.cli.main(["decide", ...])` against
a real config, ledger and staging store, or call the real `handback.check` / `read`.
Injected: the owner lookup, the type lookup, the `ENOTSUP`/`EIO` xattr errors, the NFSv4
attribute name (no local file system can hold one), and an `open` that is denied.

**(c) Fixture includes the fault?** Yes. Every refusal uses a file that really has the
fault (real modes, real POSIX ACLs set with `os.setxattr`, real symlink, FIFO,
directory, `/dev/null`, real rename and rewrite between the steps), and whose content is
an approving review that would otherwise be recorded. The exceptions are owner,
file-system type and NFSv4 ACL, which a test cannot create.

The real type lookup is exercised by every accepted-file test (tmpfs on this host) and by
one test that expects `proc` for `/proc/self/status`.

## Gate

`./engine/nox.sh gate` on the final tree: fmt, lint, mypy, tests (2389 passed, 15
deselected, Python 3.14), licences, typos and docs all succeeded. Python 3.11–3.13 were
not run here; CI's matrix covers them. No new dependency. Not committed or pushed.

The worktree's gitignored `.nox/` holds my scratch files (`mutate.py`, `.probe.py`,
logs). They are not in `patch.diff`.
