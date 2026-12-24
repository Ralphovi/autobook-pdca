# Adversarial review: issue 236, document-private-review-loop

**Result: not refuted.** I found no NEEDS-HUMAN item. The two residual weaknesses at the end are notes, not requests for a rebuild.

I ran the tests on scratch copies of the target, with Python 3.14, 3.11 and 3.13, beancount 3.2.3 and a real `setfacl`.

## Refutation attempts that failed

- **Red→green evidence holds** (`tests/test_review_loop.py:119-181`). With the `src` and `docs` hunks reverted I got 7 failed, 1 passed. With them applied, 8 passed. This matches `gate-logs/C4-verify.log`. The reds are assertion failures about missing help text, not import or setup errors. The one test green in both legs is the case 4 guard (`tests/test_review_loop.py:147`), as the brief intends.
- **The test uses the production path** (`tests/test_review_loop.py:138`). The command line is taken from the real `--help` output and run unchanged by `/bin/sh` under umask `022`, through a script that calls `autobook.cli.main`. The privacy check is not mocked, and the patch does not touch `src/autobook/pipeline/handback.py`.
- **The round 1 colour failure is fixed** (`tests/test_review_loop.py:59`). All 8 tests pass on 3.14 with `FORCE_COLOR=1` and `COLUMNS=30`, on 3.14 with `COLUMNS=12`, and on 3.11 and 3.13 with `FORCE_COLOR=1`.
- **The round 1 and 2 ACL failures are fixed** (`src/autobook/cli.py:132-140`, `docs/design/architecture/06-runtime-view.md:65-88`).
  - Default ACLs that give the owner `r-x` or nothing produced `0400` and `0000` files. The documented repair made `decide` exit 0 for both.
  - `mktemp -d` under a named default ACL, then `chmod 700`, leaves the ACL mask at `---`. The claim that no other user can reach a file in there therefore holds even before `setfacl -b`.
  - `setfacl -b "$DIR"` also removes the default list, so the documented order works.
- **An existing file behaves as documented** (`src/autobook/cli.py:129-130`). The recipe run onto an existing `0644` file leaves it `0644`. `chmod 600` then makes `decide` exit 0.

## Residual weaknesses (notes, no action required)

- `src/autobook/cli.py:139`: "If it refuses the file … run `setfacl -b FILE && chmod 600 FILE`" is unconditional, but that repairs only mode and ACL refusals. For a private `0600` file on an unaccepted file system (NFS or ZFS, for example), `src/autobook/pipeline/handback.py:192` refuses it before and after the repair. I simulated this by changing the accepted file-system list. The help never names the limit. The refusal message states the cause, ch.6 lists the file systems, and the brief places that limit in ch.6, so this does not break the success criterion.
- `src/autobook/cli.py:134-135`: the check is advised only before the edit. An editor that saves by replacing the file creates a new one, which takes its mode and ACL from the umask or the directory again. In a directory with a named default ACL, a file that had passed `--check` was refused with exit 5 after `cp FILE t; mv t FILE`. The edits are kept, the `0700` directory still protects the file, and the same repair applies, so the cost is one more refusal.

## Not verified

- I did not re-run the full `nox -s gate`. I relied on `gate-logs/C4-ci.log`, which reports 3186 passed on Python 3.14.

<!-- pdca:leaf-complete -->
