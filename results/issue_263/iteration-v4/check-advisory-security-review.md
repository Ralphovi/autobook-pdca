**Attacker-reachable inputs touched: none.** No attacker-reachable input touched: the diff only edits prose (`docs/design/architecture/14-threat-model.md:183-226`, `.oss-scanner/threat_model.md:561-564`) and changes no code or parsing path.

**No findings.** Because the patch writes down accepted risks, I also checked the new text for claims that would understate one:

- (a) `14-threat-model.md:183-200`: the described interleaving does pass `_snapshot(path) == snapshot` (`src/autobook/book/reader.py:391`, `:423-428`). The limit on the writer's lock agrees with `AGENTS.md:196-206`.
- (b) `14-threat-model.md:201-210`: a nested load passes through to Beancount's parse (`reader.py:579-581`), and the swapped `is_encrypted_file` returns False for files outside the snapshot (`reader.py:592-594`). The entry says that a planted cache file runs code, so the risk is not softened. The scanner-model sentence carries the same exception.
- (d) `14-threat-model.md:215-218`: I found no regex compiled from the root names in `reader.py`.
- (f) `14-threat-model.md:224-229`: it matches the preflight rule at `AGENTS.md:394-396`, and states that the reader does not refuse such a pattern today.
- (c) and (e): each names the residual effect and who closes it or why it is accepted. I saw no security property that either entry misstates.

Limit: I did not locate an installed Beancount, so its internals (cache unpickling order, glob and regex behaviour inside the loader) were not re-verified from library source, and I ran no reproducer.

<!-- pdca:leaf-complete -->
