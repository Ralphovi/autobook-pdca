Attacker-reachable inputs this diff touches: **none**. The only new value the guard reads is the user's own `[ledger] owned` setting, which the threat model trusts. OFX contents and the handed-back review file pass the new check without being read by it.

No findings. What I checked, by reading the source (I ran no tests or reproducers):

- **Order of the check.** `propose` checks and binds inside its one transaction, before the ledger load and admission (`src/autobook/cli.py:439-443`). `decide` checks inside `BEGIN IMMEDIATE`, before any row is read (`src/autobook/cli.py:568-570`). A refusal records nothing, not even source holds. The schema upgrade that `propose` commits when it opens an older store is documented.
- **Refusal text** (`src/autobook/staging.py:299-304`). It is fixed text, with no path, memo, account or amount.
- **Stored path** (`src/autobook/staging.py:685-697`, `1238-1243`). It is bound as a parameter and compared as bytes. It is private staging data and is not printed anywhere in this diff. A NUL in the path is now refused as a configuration error (`src/autobook/config.py:140`).
- **Upgrade** (`src/autobook/staging.py:613-626`). The change is additive, and version 4 is no longer re-run on a version 4 store.
- **Accidental misuse.** An all-rejected or all-skipped `propose` binds an unbound store, so a wrong `--config` on the first run decides the ledger. The brief requires this (criterion 8), the human confirmed it at Plan, and the limit is documented. It is not a finding.
- **Gate evidence.** `gate-logs/C4-ci.log` shows attempt 1 failing `test_a_private_file_is_accepted_and_recorded`: a `socketserver` traceback from `127.0.0.1` appeared in the captured stderr. Attempt 2 passed all 3022 tests. The traceback looks like output from another test's local server, not from this patch.

<!-- pdca:leaf-complete -->
