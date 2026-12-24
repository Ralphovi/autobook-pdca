Attacker-reachable inputs touched: none in code. The patch changes two help strings, two architecture passages and a new test. It changes no parsing, rendering, staging write or file check. Its guidance does affect one asset: the review file, which echoes OFX counterparty names (written by whoever pays or bills the user), and who else on the machine can read it.

No blocking finding and nothing that needs a human decision. Two Low hardening notes:

- **Low**, `src/autobook/cli.py:122-130`: the `--help` text never says where to put `FILE`. "Never directly in `/tmp`, nor in a shared or synced folder" appears only in `docs/design/architecture/06-runtime-view.md:63-68`. A user who follows only the help, from a shared non-sticky directory, can have another local user pre-create `FILE` with mode `0666`, or make it a symlink. The redirection then keeps that mode and owner despite `umask 077`, so that user can read the names. Booking stays safe, because `decide` refuses a file the running user does not own, and a symlink. The brief chose to keep the location in ch.6, so this is an optional one-sentence addition to the help.
- **Low**, `src/autobook/cli.py:126-128` (same command at `06-runtime-view.md:59`): "`FILE` must be a new file" is stated but the command does not enforce it. Run over an existing `0644` `FILE`, it writes the names into a file that stays `0644`. `decide` then refuses it, but the names have already been readable. Reproduced with `/bin/sh` and synthetic text: after `echo old > FILE` under umask `022`, the documented form leaves mode `644`. `(umask 077 && set -C && autobook review-file > FILE)` fails with "File exists" and leaves the content untouched. The brief fixes the command's exact text, so adopting `set -C` would also change `COMMAND` in the test. It is optional.

Checked, with no finding:

- The command is a constant in the source, and no statement or ledger text reaches either help string.
- The guidance does not ask the user to loosen any `decide` check, and the patch leaves those checks unchanged.
- `tests/test_review_loop.py` runs only a command taken from the program's own help, against the synthetic store that `tests/test_decide.py` builds.
- The test keeps a plain redirection refused (exit 5), so the privacy check is guarded against weakening.
- `gate-logs/C4-verify.log` shows the three new-behaviour cases red without the fix.

<!-- pdca:leaf-complete -->
