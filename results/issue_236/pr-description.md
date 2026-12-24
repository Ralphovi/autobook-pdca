## Summary

**User impact:** if you run the review step by hand and save the review file the
obvious way (`autobook review-file > review.txt`), other users of the machine can
usually read it, counterparty names included. You only find out when
`autobook decide` refuses the file.

This PR documents how to keep the file private, in the commands' `--help` and in
the architecture's runtime view. It does not change what `decide` accepts.

Reported in [#236](https://github.com/Ralphovi/autobook/issues/236).

## Motivation

The review loop can be run by hand, without a driver script. The repository has
no user guide, so `--help` is where someone doing that looks. Until now it did
not say that the file must be private.

## What to look at

- The new text of `autobook review-file --help`. The main command is:

  ```sh
  (umask 077 && autobook review-file > FILE)
  ```

  `FILE` must be new, because a redirection keeps the mode of an existing file.
- To reproduce the original problem: with umask `022` and a pending row, run
  `autobook review-file > review.txt; autobook decide --from review.txt`. It
  still exits 5, and `chmod 600 review.txt` makes it acceptable.
- A judgement call for review: the text also covers default ACLs, refused file
  systems and a fallback directory, so it is longer than a short note. A default
  ACL on the directory overrides the umask; the help says so below the main
  command, not above it.

## Root cause

`decide` requires a review file with no group, other or ACL access
(`src/autobook/pipeline/handback.py`), but a shell redirection under umask `022`
creates it `0644`. Neither command's help mentioned the requirement, and the
hand-run loop in the architecture did not either.

## Fix

- `review-file --help` has a description, printed unwrapped so that commands can
  be copied: the private-file command, where to keep the file, how to check it
  with `decide --check`, and what to do for each kind of refusal.
- The `review-file` entry in `autobook --help` points to it.
- `decide --from` help states that the file must be private.
- Architecture 6.1 gains a passage on the hand-run loop, and the review file
  section in chapter 5 links to it.

## Verification

Line numbers are for `main` with this change and the one for #234, which also
edits `cli.py`.

- **Claim:** both commands' help states the privacy requirement.
  **Checked:** `src/autobook/cli.py:117-150`, `:206-214`, `:225-228`.
  **Test:** `tests/test_review_loop.py`, the three `*_help_*` tests.
- **Claim:** the command taken from the help, run unchanged under umask `022`,
  makes a `0600` file that `decide` accepts.
  **Test:** `test_the_command_the_help_gives_makes_a_file_decide_takes`.
- **Claim:** the check is not weakened; a plain redirection is still refused.
  **Checked:** `handback.py` is not changed by this PR.
  **Test:** `test_a_plain_redirection_is_still_refused_until_chmod_600`.
- **Claim:** the advice for existing files and for mode and ACL refusals works.
  **Test:** the remaining tests in the module, which set real default ACLs. Two
  cases need `setfacl` and are skipped without it.
- **Claim:** the architecture text matches the help and is linked.
  **Checked:** `docs/design/architecture/06-runtime-view.md:51-84` and
  `05-building-block-view.md:1365-1366`. This is prose, with no test.
- **Red to green:** with the `cli.py` change reverted, 9 of the 10 test cases
  fail; the one that passes guards the existing refusal. All 10 pass with it,
  and `nox -s gate` passes.
- **Not covered:** a refusal because of the file system was not reproduced on a
  real mount. The tests check only the wording of that advice.

Fixes #236
