# Build notes: issue 234, mistyped-path-is-usage-error

Base: `origin/main` at `eaa33ba`. Line numbers are the base's unless marked "patched".

## The change

- `src/autobook/pipeline/handback.py`
  - After `:36`: new `_NOTHING_THERE = {ENOENT, ENOTDIR, ENAMETOOLONG}`.
  - `:107-112`: the first `lstat` re-raises the `OSError` as it is for those three, and
    refuses (`RefusedError`) for every other errno, `ELOOP` included.
  - `:104-105`: the docstring of `check` names the three errnos.
- `src/autobook/cli.py:510` (`_decide`) and `:588` (`_rules_accept`):
  `except FileNotFoundError` becomes `except OSError`. The messages are unchanged.
  `check` turns every other `OSError` into `RefusedError`, so only the three arrive here.
- `docs/design/architecture/05-building-block-view.md:1477-1478` and `:1494-1496`.
- `.oss-scanner/threat_model.md:598-603`.
- `tests/test_review_file_privacy.py`: the comment at `:373-374`; a new `CHANGES` entry
  `_directory_now_a_file` (after `:492` and `:504`); the new "nothing handed back"
  section appended after `:557`.

The second step (`handback.read`, `:137-142`), errors of the open, and the refusal texts
are untouched.

## Alternatives ruled out

- **Re-raise all three as `FileNotFoundError` inside `check`**, leaving `cli.py` alone.
  It saves 2 changed lines, but it builds a `FileNotFoundError` carrying `ENOTDIR` or
  `ENAMETOOLONG`, so the class would say something the errno denies.
- **Catch a tuple of subclasses in the callers.** `ENAMETOOLONG` has no `OSError`
  subclass, so the tuple cannot express it.
- **A new exception class** for "nothing handed back". It adds a public name and a
  `raise ... from` for a contract that "only these three escape as `OSError`" already
  gives.

## One thing to weigh at sign-off

In `_rules_accept` (`cli.py:580-589`) the `try` also encloses `handback.read` and the
`with` exit. `read` turns its own `OSError`s into `RefusedError` (`handback.py:141-142`),
but an `os.close` failure in `HandedBack.__exit__` (`:74`) would now print
"cannot read the candidate file: ..." and exit 2 instead of a traceback. I left it: a
failing close of a read-only descriptor on the accepted file systems is close to
theoretical. `_decide` is not affected, since its `try` holds `check` only. If it should
be exact, split the block as `_decide` does (about 6 lines):

```python
    try:
        handed = handback.check(args.candidate_file)
    except handback.RefusedError ...
    except OSError ...
    try:
        with handed:
            data = handback.read(handed, ...)
    except handback.RefusedError ...
```

Also: a whole path longer than `PATH_MAX`, or a too-long name in a middle component,
gives `ENAMETOOLONG` too, and so exit 2.

## Refuting the test

**(a) Genuine red?** Yes. `engine/scripts/run-verify.sh` on this `patch.diff`:
green leg 70 passed; with the production hunks reverted, 6 failed and 64 passed, then
`PDCA-EVIDENCE: C4 PASS`. The 6 are cases 1, 2 and 4 (`decide`, `decide --check` and
`rules accept`, each for `under_a_file` and `name_too_long`), each returning 5 instead
of 2. The `missing` cases and the new `CHANGES` entry are guards and are green in both
legs, as the brief says.

**(b) Production path?** Yes. The new tests call `autobook.cli.main` for `decide` and
`rules accept`, which runs the real `handback.check`. Nothing is mocked. The second-step
entry calls the real `handback.read`.

**(c) Fixture includes the fault?** Yes. Real paths, no injected errno: a path through
the saved review file itself (a regular file), a name of `PC_NAME_MAX + 1` characters,
and a missing name. `_nothing_at` asserts that the real `lstat` gives the intended errno
before the command runs.

## Checks run

- `engine/nox.sh gate`: success (fmt, lint, types, test-3.14, licences, typos, docs).
- `run-verify.sh`: in the Do sandbox the instance `.venv` is read-only, so
  `sync_deps.py` could not write its lock file and the first run stopped with exit 77
  before any test. I re-ran it with `PDCA_DEPS_STAMP` set to a copy of the existing
  stamp in `$TMPDIR` and `PDCA_PIP=false`, so nothing was installed. It passed.
- `.pre-commit-config.yaml` holds only the secret guard (a filename rule and gitleaks),
  no formatter or linter. I did not run it: nothing was staged or committed.
