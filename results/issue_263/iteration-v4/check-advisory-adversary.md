# Adversarial review: issue 263 (accepted reader risks, ch.14 §14.4)

I ran the entries' factual claims against the real `src/autobook/book/reader.py` with
Beancount 3.2.3 from PyPI, in a throwaway environment. One entry does not hold: (d)
records a risk that Beancount already blocks. I could not refute the other five.

## Refuted

- NEEDS-HUMAN [human] — `docs/design/architecture/14-threat-model.md:212-215`, entry (d),
  accepts a risk that cannot occur with the Beancount versions Autobook allows. The entry
  says Beancount "builds its account-name pattern from" the `name_*` options and accepts
  "a root-name option with a pathological regex". It leaves out that Beancount checks each
  value first: `beancount/parser/options.py:121-133` (`options_validate_root_account`)
  only lets through a capital letter followed by letters, digits and hyphens
  (`beancount/core/account.py:37`, `ACC_COMP_TYPE_RE`). No regex metacharacter reaches
  `valid_account_regexp`.
  **Concrete case:** through `reader.load`, `option "name_assets" "(?:A|A)+Z"` gives the
  load error `Invalid root account name: '(?:A|A)+Z'` and returns at once. `"(("` gives
  the same error, where compiling it would have raised. Both results are the same on
  3.2.0, 3.2.2 and 3.2.3 (`pyproject.toml:32` allows `>=3.2,<4`; 3.2.1 had no wheel for my
  Python, so it is untested).
  **Why this is a human decision:** the error comes from the brief. It lists (d) as an
  accepted risk, asks for "accepted, same as Beancount, with no further claim", and fixes
  the count at six entries. Either keep the entry and correct it, for example "Beancount
  refuses a root name that is not letters, digits and hyphens, so no pattern reaches its
  regex; nothing to accept", or drop it and record #137's item as not a risk.

## Attempted, not refuted

- **(a) the mix of files, `:183-197`.** I replayed the entry's save order through the real
  `_load`. The load passed after two walks with `a` old and `b` new, and that pair was
  never on disk together. With `b` saved first the pair had been on disk, so the qualifier
  "starting with the one already read" is needed and correct. `export` loads the ledger
  with no lock (`src/autobook/cli.py:289-294`), as the entry says. I found no plan in the
  repo's docs to compare ledger file timestamps. I could not read issue #38 itself.
- **(b) a plugin's own load, `:198-207`.** A planted `.second.beancount.picklecache` ran
  its code when a plugin called `loader.load_file`, and the call then removed the file.
  A `.gpg` file and a PGP `.asc` file loaded the same way were parsed as text. The plugin
  got errors and no entries, and the reader's own load reported no error.
- **(c) the symlink cycle, `:208-211`.** One link back up the tree ends after 41 matches.
  With two links, `glob.glob` had not finished after 60 seconds. "Two or more" is right.
  I saw the hang but did not run it until memory ran out.
- **(e) the absolute include, `:216-220`.** The reader loads one without an error, and
  `AGENTS.md:394-397` gives the preflight refusal as the entry states it.
- **(f) the writer's files, `:221-226`.** With a pre-image and a scratch file beside the
  owned file, `.*` loaded all three copies of one transaction with no error. `*` loaded
  only the owned file, so limiting the entry to patterns that match hidden files is right.
- **Success criterion.** There are six new entries, every keyword in the brief's grep list
  is present in §14.4, and §14.5 and the §14.3 rows are unchanged. The edit at
  `.oss-scanner/threat_model.md:561-563` is allowed by the brief, because the old sentence
  contradicted (b).
- **Gate evidence.** `C4-verify` is UNVERIFIABLE because the patch has no code or test, as
  the brief expected. There is no red→green proof to refute. No gate checks whether the
  entries are true, so the green `C4-ci` run says nothing about the finding on (d).

<!-- pdca:leaf-complete -->
