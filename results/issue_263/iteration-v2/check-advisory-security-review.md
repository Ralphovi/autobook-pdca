Attacker-reachable inputs this diff touches: none (no attacker-reachable input touched). The patch changes only prose in `docs/design/architecture/14-threat-model.md` and `.oss-scanner/threat_model.md`, so no code path handles any input differently.

No security finding, and nothing for a human to adjudicate from this lens.

Because the new text records accepted risks that later reviews will rely on, I also checked its claims against the source:

- Entry (a), `docs/design/architecture/14-threat-model.md:183`: matches what the re-walk compares (`src/autobook/book/reader.py:389-395`, `:402-430`). It says the window stays open for editors and Fava.
- Entry (b), `:194`, and `.oss-scanner/threat_model.md:562`: the nested load reaches Beancount's own `_parse_recursive` (`reader.py:579-581`), and the decryption refusal stays installed for the whole load (`reader.py:592-612`). The cache behaviour of `load_file` could not be run, as `beancount` is not installed here.
- Entry (f), `:215`: consistent with the reader expanding include patterns without filtering them (`reader.py:481-488`).

A note on (b), not a finding: a plugin's own `load_file` also runs without the reader's other load guards, such as the one on `insert_pythonpath` in an included file (`reader.py:466-470` applies only to the reader's snapshot). The entry's "leaves the caching and parsing of such a load to Beancount" (`14-threat-model.md:198-199`) covers this only in general terms. The threat model treats the user's plugins as trusted, so I would not spend another round on it.

<!-- pdca:leaf-complete -->
