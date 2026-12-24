Attacker-reachable inputs this diff touches: **none**. No attacker-reachable input touched: the new decision (which owned file a store belongs to) comes only from the user's own `[ledger] owned` setting and the private staging store, both trusted. OFX and review-file parsing are unchanged, and their contents never choose the recorded or compared path.

No security findings.

What I checked (by reading the source and the frozen gate logs; I did not run the code):

- Both configuration-reading commands that use staging check the binding inside their one transaction, before reading rows: `propose` at `src/autobook/cli.py:442` (also before the ledger load) and `decide`, `--check` included, at `src/autobook/cli.py:569`.
- An OFX file can affect only whether a `propose` call commits. An all-rejected call binds (`src/autobook/staging.py:694`), as the brief requires, but to the configured path, not to anything taken from the file.
- The refusal text (`src/autobook/staging.py:299`) and the encoding error raised by `_owned_entry` (`src/autobook/staging.py:1242`) hold no path, memo or account. The stored path stays in the private staging store.
- The known weak spots are documented limits in the patch and the brief, not new exposure: `decide` on an unbound store checks nothing, a symlink at the owned name is not followed (#110), and `review-file` reads no configuration.
- The gate logs show the full gate green (3026 passed) and the bundle's tests red without the fix, green with it. They include refusal cases for `propose` and `decide`.
<!-- pdca:leaf-complete -->
