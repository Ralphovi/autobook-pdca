**Attacker-reachable inputs this diff touches: none.** No attacker-reachable input touched: the patch changes only a constant help string (`src/autobook/cli.py:148-167`), a documentation section (`docs/design/architecture/06-runtime-view.md:51-93`) and two tests. No parsing, permission check, ledger write or model request changes.

## Findings

No findings.

## What I checked

The text is guidance on keeping counterparty names private, so I checked that following it is at least as safe as before.

- **Directory claim** (`src/autobook/cli.py:152-154`, `docs/design/architecture/06-runtime-view.md:56-58`): "No other user can reach a file in there, whatever its mode" is right for a user-owned `0700` directory. With an ACL present, the group bits show the ACL mask, so mode `0700` leaves named entries without effect.
- **0600 claim** (`src/autobook/cli.py:156-159`): now qualified before the command. The existing tests at `tests/test_review_loop.py` run the command under a default ACL and confirm that the file can then come out as `0644` and that `decide` refuses it.
- **Nothing protective was dropped**: the new-file requirement, `chmod 600`, delete and recreate if others could write to it, `decide --check` before editing, the ban on shared or synced folders, and chapter 6's ban on putting the file directly in `/tmp` or `/dev/shm` all remain. The commands are unchanged.
- **Chapter 6 order**: the `mktemp` / `chmod 700` / `cd` block (`docs/design/architecture/06-runtime-view.md:67`) now precedes the redirection, so the file is created inside the private directory.
- **Tests**: `gate-logs/C4-verify.log` shows both new tests red with the production change reverted and green with it. I read this log and did not re-run the tests.

<!-- pdca:leaf-complete -->
