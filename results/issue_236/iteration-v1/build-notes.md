# Build notes — issue 236 / document-private-review-loop

Base of the worktree: `b72c1c1` (`pdca-integrate: issue_234` on `eaa33ba`), so line numbers
are a little off the brief's. "Base" below means that commit.

## Changes

| File | Base line | Patched line | What |
|---|---|---|---|
| `src/autobook/cli.py` | after 115 | 117-132 | `_REVIEW_FILE_HELP`, the description of `review-file --help` |
| `src/autobook/cli.py` | after 173 | 190-191 | `description=` and `RawDescriptionHelpFormatter` on the `review-file` parser, so the command stays on one line |
| `src/autobook/cli.py` | 185 | 203 | `--from` help: "it must be private to you (mode 0600)" |
| `docs/design/architecture/06-runtime-view.md` | after 50 | 51-69 | the hand-run passage in 6.1, under "a user can run the same commands by hand" |
| `docs/design/architecture/05-building-block-view.md` | 1365 | 1365-1367 | *Review file* points to 6.1 |
| `tests/test_review_loop.py` | new | 1-130 | four cases, one per criterion 1-4 |

No change to what `decide` accepts, to refusal messages, to proposal 0005, and no new option
(the brief settles that).

## Choices

- Ch.5 pointer in *Review file*, not the command table: a table cell is the wrong place for a
  second sentence, and *Review file* is where the privacy rule already stands.
- The help also says "delete it when you are done". The brief does not ask for it; it is one
  clause, and the file holds counterparty names.
- The help does not say where to keep the file, or name the file-system limit. The brief puts
  both in ch.6 (plan-review response 6).
- The test reuses `tests.test_decide.World` (`World`, `stage`) instead of copying it, as
  `tests/test_store_binding.py:25` and `tests/test_rules_accept.py:40` already do.
- Case 4 also runs `chmod 600` and `decide` again (exit 0). That checks the help's second
  remedy. It is green in both legs, like the rest of case 4.

## Red → green

Project runner: `engine/scripts/run-verify.sh`, with `PDCA_BUNDLE` set to the Do output
directory and `PDCA_DEPS_STAMP` to a copy of the instance stamp in `$TMPDIR` (the instance
venv is read-only to the builder).

    PDCA-EVIDENCE: C4 PASS — red without the fix (3 of 4 failed), green with it

Also `engine/nox.sh gate` on the worktree: all sessions succeeded, 3182 passed,
15 deselected (`live_paperless`). typos and docs lint ran; neither was skipped. Only Python
3.14 was run for `test`; CI runs the matrix.

## Refuting the test

- **(a) Genuine red?** Yes. With the `cli.py` hunk reverted, cases 1, 2 and 3 fail on
  assertions, not errors: the help of `review-file` is only the usage line and `-h`, and case
  3 finds 0 lines with `umask 077`. Case 4 is a guard and passes in both legs, as the brief
  says.
- **(b) Production path?** Yes. Every command runs `autobook.cli.main` from the worktree's
  `src/` in a subprocess, through a `/bin/sh` script named `autobook` on `PATH`. Nothing is
  mocked. The command in case 3 is the line taken from the help, run unchanged.
- **(c) Fixture includes the fault?** Yes. The child shell runs under a real umask `022`, a
  plain redirection gives a real `0644` file, and the real `decide` refuses it with exit 5
  and "mode 0644, not 0600". The store holds one pending row, and the test checks that its
  name is in the file written.

## For sign-off

- **Criterion 5 is prose** (ch.6 passage, ch.5 pointer). No gate reads it for meaning; the
  docs lint and link check only pass it structurally.
- **Place of the user text** (plan-review response 5): `--help` and ch.6 stand in for the
  user documentation the issue names. You chose documentation over an option, but not this
  place, so you can object.
- **Limit of the documented command.** It gives mode `0600`, but `decide` can still refuse
  the file: in a directory on NFS, FUSE or overlay, or one with a default ACL. The refusal
  names the reason. Ch.6 covers the file system; neither text covers a default ACL.
- When nothing is pending, `review-file` exits 1 and the redirection leaves an empty `0600`
  `FILE`. A second run overwrites it and keeps `0600`, so this does no harm.
