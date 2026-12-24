Attacker-reachable inputs this diff touches: **none**. No attacker-reachable input is touched: the only production change is static help text (`src/autobook/cli.py:117-139`, `:198-199`, `:211-214`), the rest is docs and a test, and the check of the handed-back file (`src/autobook/pipeline/handback.py`) is unchanged.

**No security finding.**

Because the new text is advice about who can read counterparty names, I also checked:

- **The command** (`src/autobook/cli.py:127`, `docs/design/architecture/06-runtime-view.md:58`): the subshell sets the umask before the redirection opens `FILE`. The text covers both the existing-file case and the default-ACL case that would leave the file readable.
- **The test** (`tests/test_review_loop.py`): it covers the refused `0644` file and both default-ACL shapes, not only the friendly path, and its store is synthetic. The frozen C4-ci log shows all six tests passing and C4-verify shows five of six failing without the fix. I did not rerun them.
- **Note only, no action required** (Low, `src/autobook/cli.py:119-138`): `--help` does not repeat ch.6's warning against `/tmp` and shared or synced folders (`06-runtime-view.md:67-68`). A user who follows only the help inside a synced folder gets a `0600` file that `decide` accepts, while the sync client can still upload it. The brief deliberately puts the location advice in ch.6, and the threat model leaves where the file is kept to whoever drives the run, so I do not count this as a finding.

<!-- pdca:leaf-complete -->
