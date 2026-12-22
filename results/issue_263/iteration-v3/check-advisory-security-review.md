**Attacker-reachable inputs this diff touches: none. No attacker-reachable input touched.** The patch changes prose only, in `docs/design/architecture/14-threat-model.md` and `.oss-scanner/threat_model.md`, so no code path that reads a statement, review file, ledger or model answer changes.

**No findings.**

Because the new prose states security behaviour, I also read the cache and encryption claims against the source. This was a static read; I ran no tests.

- The reader's own load calls `loader._load` (`src/autobook/book/reader.py:370`), not the caching `load_file`.
- A plugin's later load passes through to Beancount's parse (`src/autobook/book/reader.py:566-568`). `is_encrypted_file` returns False for a file outside the snapshot (`src/autobook/book/reader.py:592-594`), so the text on the `gpg` behaviour at `docs/design/architecture/14-threat-model.md:200-203` matches the code.
- The edit at `.oss-scanner/threat_model.md:561-563` narrows the no-pickle-cache guarantee to the reader's own load and names the plugin exception, including its cross-reference to §14.4. It does not claim more protection than the code gives.

<!-- pdca:leaf-complete -->
