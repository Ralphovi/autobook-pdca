# Advisory review: adversary

Docs-only patch, so there is no red→green proof to refute. I attacked the factual claims
in the six entries by running the production reader from the target against Beancount 3.2.3
(from PyPI) and reading Beancount's source. **Entry (d) is refuted, entry (a) contradicts
itself, and (b), (c), (e) and (f) hold.**

`14-threat-model.md` below is `docs/design/architecture/14-threat-model.md` with the patch
applied.

## Findings

- NEEDS-HUMAN [human] — `14-threat-model.md:203-206`, entry (d), accepts a risk that does
  not exist in any Beancount version checked. Beancount validates each `name_*` value
  before it builds a pattern: `options_validate_root_account`
  (`beancount/parser/options.py:121-133`) requires a full match of
  `[\p{Lu}][\p{L}\p{Nd}\-]*`. The same check is in 3.2.0, 3.2.2 and 3.2.3, and
  `pyproject.toml:32` requires `>=3.2,<4`.
  **Concrete case:** `option "name_assets" "(a+)+"`, and likewise `A(`, `A.*`, `A|B` and
  `[A]`, gives `Error for option 'name_assets': Invalid root account name`. The option
  keeps its default `Assets`, and `valid_account_regexp` is never run on the bad value.
  Through the reader this is an ordinary load error, so the contracts are refused. A value
  that passes holds only letters, digits and `-`, so it cannot be a pathological regex.
  The entry's separate statements are true, but its title and "Accepted, same as
  Beancount" are not. The error comes from the brief, which cites
  `grammar.valid_account_regexp` and misses the validator, and which also pins "exactly
  six" entries. A human must therefore choose: drop (d) and close that #137 item as "not a
  risk: Beancount rejects the value", or keep the entry reworded to say so.

- NEEDS-HUMAN [impl] — `14-threat-model.md:189-191`, entry (a), contradicts itself about
  when the window closes. It says "The window stays open until the writer's lock exists
  (build step 5b, #38)", then says the lock binds Autobook only and an editor or Fava needs
  file timestamps as well. Autobook has no writer today, so every save that can cause this
  mix comes from an editor, Fava or another program, and #38's lock closes none of today's
  window. A reader who stops at the first sentence will think #38 resolves it. The
  timestamp half has no owner or issue, although the brief's invariant asks for a reason
  and an owner. The neighbouring `rules accept` entry (`:151-154`) already has the honest
  form: "No lock binds an editor, and no planned mechanism closes these". Suggested fix:
  say the lock will only keep Autobook's own writes out, and that for editors and Fava the
  window stays open with nothing planned to close it.

## Attempted to refute, could not

- **(a), the scenario itself (`:183-189`).** Reproduced with the real `reader.load`. With
  in-place saves (A then B saved, B then A restored, around the reads of each walk) it
  returned `A0` + `B1`, a pair never on disk together, with no error. The same sequence
  using rename saves was refused after three attempts, consistent with the entry's limit to
  saves that keep a file's identity. The entry is also more exact than the brief: the
  save-and-restore must happen around *each* walk, not once between them.
- **(b) (`:192-198`).** A plugin calling `loader.load_file` on a second ledger, with a
  pickle planted beside it, ran the pickle's command during `reader.load`. Reading,
  removing and writing the cache match `beancount/loader.py`. Small imprecision, not worth
  a round: a plugin's load is not left wholly to Beancount, because the reader's
  decryption refusal stays in force for the whole load (`src/autobook/book/reader.py`,
  `_from_snapshot`).
- **(c) (`:199-202`).** "Two or more links" is right. With Python 3.14's `glob`, one
  self-link gave 41 matches and stopped; two were still producing matches when I stopped
  counting at 300,000.
- **(e) (`:207-211`).** The reader loaded an absolute include outside the ledger directory
  without error. The reason given for the preflight refusal matches `AGENTS.md:394-397`.
- **(f) (`:212-217`).** `include ".*"` loaded a planted `.autobook-preimage-…` file and
  returned its entry twice, with no error. Plain `*` does not match these files, so the
  `.*` example is the correct one. Nothing in `src/` creates either file name.
- **Form.** There are six new entries, all in §14.4. §14.5 and the §14.3 rows are
  untouched, and every keyword in the brief's grep list is present. I found no sentence in
  `.oss-scanner/threat_model.md` that contradicts the new entries.

## Evidence and verdict

- **C4-ci's pass says nothing about whether the entries are true.** Its docs session checks
  structure, links and the ADR index (`gate-logs/C4-ci.log`), and the grep list checks only
  that keywords are present. Entry (d) passes both and is still wrong, so a verdict resting
  on "gate green and keywords present" is not warranted for it.
- **T2's "without a threat-model update" is a false alarm here.** The only file it lists is
  the architecture threat model itself.
- **Not checked:** #137's own text (`results/issue_137/notes.json`) is not among my inputs,
  so I could not confirm the brief's account of its eleven items.

<!-- pdca:leaf-complete -->
