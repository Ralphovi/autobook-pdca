Attacker-reachable inputs this diff touches: **none**. It changes only prose, in `docs/design/architecture/14-threat-model.md` §14.4 and `.oss-scanner/threat_model.md`, and no input's handling changes.

Because the patch records accepted risks, I also read entries (a), (b), (c), (e) and (f) against the reader code, for statements that understate what stays open. I found nothing that lets a booking reach the book. Two Low notes follow. Claims about Beancount's own behaviour are unverified here: the command that would have located an installed Beancount was denied, and I did not retry it. I ran no reproducer.

- NEEDS-HUMAN [human] — **Low** (needs a pattern the user wrote), `docs/design/architecture/14-threat-model.md:224-229`: entry (f) names only `export` as the load left exposed, and accepts it because "`export` writes no ledger file".
  - **Other loads:** `propose` and `decide` load through the same `reader.read` (`src/autobook/cli.py:440`, `:523`) and are not writes of the ledger, so the preflight as the entry describes it would not cover them either. Both use only `coa` today.
  - **Indirect effect:** an `export` corpus is what `autobook trial mine` mines rules from. A pre-image loaded a second time would count the same transactions twice, so it could inflate a candidate rule's support, and an accepted rule could later pre-mark rows.
  - **Concrete case (once the writer exists):** the main file has `include ".*"`, added after a write. A merchant booked once then appears once in the owned file and again in the kept pre-image, so the exported corpus holds two rows for it.
  - **To decide:** whether the acceptance reason still holds with this effect. The brief dictated the current wording, so this is not a builder slip.
- **Low**, `docs/design/architecture/14-threat-model.md:198-209` and `.oss-scanner/threat_model.md:561-563`: entry (b) presents a plugin's own `load_file` as an exception to the pickle-cache row only.
  - The reader passes that second load straight through (`src/autobook/book/reader.py:577-581`), so its files also get none of the snapshot checks: no refusal of a FIFO or device, and none of `insert_pythonpath` in an included file. Only the `gpg` block still applies (`reader.py:592-605`).
  - So the §14.3 load-guard row (`14-threat-model.md:101`) does not cover that ledger either. Example: a plugin loads a second ledger whose included file sets `insert_pythonpath`.
  - The pattern needs a plugin the user chose to run, so it is not a new attacker capability. One clause in (b) would stop a reader assuming the other guards apply. The brief limits this patch to five entries and fixes (b)'s wording, so this is optional.

Also checked, with no finding:
- **(a):** it matches the snapshot's equality test, which compares content, identity and resolved path (`reader.py:402-430`).
- **Scanner sentence:** it limits the plugin exception to the second ledger and keeps "its own load reads, writes and removes no pickle cache".
- **(b), encrypted files:** `gpg` stays blocked for a plugin's load, as the entry says.
- **Privacy:** the added text holds no memo, IBAN, document, correspondent name or credential.

<!-- pdca:leaf-complete -->
