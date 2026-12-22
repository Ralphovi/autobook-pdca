# Adversarial review: issue_263, iteration 2

Docs-only patch, so there is no red→green to re-run. `C4-verify` says UNVERIFIABLE, as the brief predicted, and `C4-ci` green says nothing about wording. I checked the six entries by running the target's `reader.py` against Beancount 3.x on synthetic ledgers in my sandbox. One statement did not hold.

## Findings

- NEEDS-HUMAN [impl] — `docs/design/architecture/14-threat-model.md:198-201`, entry (b), describes a plugin's load of an encrypted ledger wrongly. It says the reader "leaves the caching and parsing of such a load to Beancount" but "its refusal to run `gpg` stays in force". No refusal happens in that case. The swapped `is_encrypted_file` returns False for any file outside the snapshot (`src/autobook/book/reader.py:592-594`), so `load_file` never reaches `refuse` (`:596-599`) and parses the ciphertext as ledger text.
  - **Failing case:** the main file names a plugin that calls `loader.load_file("enc.asc")`, where the file holds a PGP message. The plugin got 0 entries and two syntax/lexer errors. `reader.load` raised no `EncryptedLedgerError` and returned an empty error list. A `.gpg` file behaved the same way: parsed as text, no refusal.
  - **Why it matters:** a plugin that ignores the second load's errors works from missing data while Autobook reports a clean load. The entry leads a reader to expect a loud refusal.
  - **Suggested wording:** "`gpg` is still never run: an encrypted file loaded this way is not refused but parsed as text, so the plugin gets errors instead of its entries."
  - The code behaviour predates this diff. Only the new sentence is in scope here.

## Minor, no action required

- `docs/design/architecture/14-threat-model.md:190-191`, entry (a): "The writer's lock … will keep only Autobook's own writes out of it" holds only for commands that take the lock. Those are `propose`, `apply`, `undo` and `decide` (proposal 0005 §10.6, `docs/design/proposals/draft/0005-beancount-ledger.md:2449-2450`). `autobook export` also loads through the reader and is not in that list. The effect is small: Autobook writes only the owned file, and this mix needs two files to change.

## Attempted to refute; could not

- **(a), `14-threat-model.md:183-193`:** I saved two files in place between a walk's reads and restored them in reverse order, in both walks. The reader accepted old `a.bean` with new `b.bean` and reported no error, as the entry says. The same saves made by rename were refused after three attempts, so "saves in place pass it" is accurate. The first-round contradiction about when the window closes is gone.
- **(b), cache part, `:194-198`:** a pickle planted beside the plugin's second ledger ran its code during `reader.load`. The conditional wording ("can unpickle", "may also write or remove") matches Beancount's loader.
- **(c), `:202-205`:** one link back up the tree gave a bounded 41 matches. Two links gave over 100,000 matches in 5 seconds, unfinished. "Two or more" is right. I did not run it to memory exhaustion.
- **(d), `:206-209`:** `valid_account_regexp` joins the `name_*` values into the pattern unescaped, and the reader only copies and compares them as strings (`reader.py:182-199`). My one attempt at a slow pattern did not blow up, so the slowdown itself is not demonstrated.
- **(e), `:210-214`:** the reader joins only relative patterns and takes absolute ones as they are (`reader.py:482`). The preflight reason matches `AGENTS.md:395-397`.
- **(f), `:215-221`:** `include "o/.*"` loaded a pre-image next to the owned file and counted its transaction twice, with no error. `include "o/*"` did not match it. No code under `src/` creates either file name today.
- **Success criterion:** §14.4 gains exactly six entries, every grep keyword is present, `#38` and `#134` both appear, and §14.5 and the §14.3 rows are untouched.
- **`.oss-scanner/threat_model.md:560-564`:** the old text said no pickle cache is read, written or removed, which entry (b) contradicts. The edit is therefore inside the brief's scope exception, and the new sentence is accurate.

Not checked: the wording against #137's own item text, because `results/issue_137/notes.json` is not among my inputs. The brief rests sign-off on that comparison.

<!-- pdca:leaf-complete -->
