# Adversarial review: issue 236, round 2

**Result: I tried to refute the evidence, the fix and the verdict, and could not.** No finding needs a rebuild or a human decision, so no bullet is tagged NEEDS-HUMAN. The bullets under "Weak points" are notes only.

I re-ran everything on a private copy of the target, with fresh environments on Python 3.13 and 3.14 (tmpfs, `beancount` from PyPI).

## Refutation attempts that failed

- **Red→green proof (`tests/test_review_loop.py:110-170`): holds.** With `src/autobook/cli.py` put back to `HEAD` (on 3.13), 5 of 6 tests fail; with the fix, 6 of 6 pass. This matches `gate-logs/C4-verify.log`. The failures are assertions, not errors. The path is the production one: `/bin/sh` runs the line taken from the real `--help` output, through `autobook.cli.main`, against a real store, and then the real `decide`.
- **Round 1 finding, coloured help on Python 3.14 (`tests/test_review_loop.py:55-57`): fixed.** 6 of 6 pass on 3.14 with `FORCE_COLOR=1`, which `.github/workflows/ci.yml:29` sets. They also pass on both versions with `COLUMNS=30` and `COLUMNS=500`, so wrapping does not break the assertions, and the command stays on one line (`src/autobook/cli.py:127`).
- **Round 1 finding, inherited default ACLs (`src/autobook/cli.py:132-135`, `docs/design/architecture/06-runtime-view.md:70-76`): the new advice is correct.** In a directory with a default ACL that has a named entry, `setfacl -b FILE` followed by `chmod 600 FILE` gave `0600` and `decide` exited 0. `setfacl -b` alone gave `0644` and exit 5, so the help is right to ask for both. `mktemp -d` does inherit the list, as ch.6 says.
- **An existing file (`src/autobook/cli.py:129-130`): the warning is accurate.** The documented command onto an existing `0644` file left it `0644`, and `decide` exited 5. With `chmod 600 FILE` run first, `decide` exited 0.
- **A weakened check: no.** The patch does not touch `src/autobook/pipeline/handback.py:180-193`, and the plain redirection is still refused with exit 5.

## Weak points (advisory, no action required)

- `tests/test_review_loop.py:151-170`: "5 of 6 failed" overstates the evidence. Both default-ACL cases go red only because `documented()` finds no command in the old help. What they assert after that is kernel and `decide` behaviour that this patch does not change. The independent red evidence is the other three tests, which are the brief's cases 1 to 3, and that is enough.
- `tests/test_review_loop.py:151-170`: the test shows that `chmod 600` alone fails for a named entry, but never runs the repair the help gives (`setfacl -b`, then `chmod`). Only the wording is asserted. The repair worked when I ran it by hand.
- `docs/design/architecture/06-runtime-view.md:73-75`: `ls -ld` and `setfacl -k` do not quite fit together. A directory made by `mktemp -d` under a parent whose default ACL has a named entry also takes that entry into its own access ACL. After `setfacl -k DIR`, `ls -ld DIR` therefore still shows `+` (reproduced), although the documented command then works there (`0600`, `decide` exit 0). A user who checks with `ls` would think the directory is still unsuitable. `setfacl -b DIR` clears both lists. The error is on the safe side.

## Not checked by a run

- Brief criterion 5 (the prose in ch.5 and ch.6) has no red leg, as the brief says. By reading, `06-runtime-view.md:51-68` holds every item it lists, and `05-building-block-view.md:1365-1366` links to it.
- I did not re-run the full `nox -s gate`; `gate-logs/C4-ci.log` shows it passing.

<!-- pdca:leaf-complete -->
