## Summary
**User impact:** someone relying on the threat model to judge what Autobook
protects them from is not told about five ways that reading their ledger can
still go wrong: from loading a mix of files that never existed, to running code
from a planted cache file when a plugin loads a second ledger. One security
document also says no such cache is ever used, which is not true in that plugin
case.

This PR writes the five risks down as accepted, each with its reason, and
corrects the cache statement. It changes documentation only.

Reported in [#263](https://github.com/Ralphovi/autobook/issues/263).

## Motivation
#137 asks for every finding from the #133 review rounds to be fixed, filed
against the step that will fix it, or recorded as accepted. These five had no
record, so users and reviewers could not tell a deliberate limit from an
oversight.

## What to look at
- `docs/design/architecture/14-threat-model.md`, section 14.4: five new entries.
  The question for review is whether each risk is acceptable and described
  truthfully.
- `.oss-scanner/threat_model.md`: one sentence about the pickle cache.

The last new entry is easy to try. Put a copy of an owned file's older content
beside it as `.autobook-preimage-1-X`, include both the owned file and
`<dir>/.*` from the main file, and run `autobook export`. The entries in the
copy are printed a second time, with exit code 0 and no warning.

**One departure from the issue.** #263 asks for six entries, (a) to (f). This PR
adds five:

> #137's "Root-name options with a pathological regex" is not a risk: Beancount
> refuses a root name that is not a capital letter followed by letters, digits
> and hyphens, so no pattern reaches its regex. The entry that #263 asks for
> under (d) is therefore left out on purpose.

**Known limits of the new text,** left for a follow-up:
- The include-pattern entry names only `autobook export`. `propose` and `decide`
  also load the ledger, and the planned write-time check is not described as
  covering those loads.
- The plugin entry covers the cache. A plugin's own load also skips the reader's
  other file checks, such as refusing a device, which the entry does not say.

## Root cause
The findings were raised in review and never carried into the threat model. The
scanner document's cache sentence did not allow for the reader deliberately
handing a plugin's own `loader.load_file` call to Beancount unchanged.

## Fix
- Section 14.4 goes from 10 to 15 entries: mixed file versions, a plugin's own
  load, symlink cycles, absolute includes, and include patterns that match the
  writer's reserved files. The writer they mention (#38) is not built yet.
  Whether to refuse includes outside the ledger directory stays with #134.
- The scanner sentence now limits "no pickle cache" to the reader's own load and
  points to section 14.4 for the plugin case.

## Verification
Reader line numbers are `main` at `12f1bee1aeb4315004398f5b215a5df0eb76d292`;
document line numbers are with this change applied.

- **Claim:** a mix of file versions can pass the re-check.
  **Checked:** `src/autobook/book/reader.py:352-376` and `:383-408` compare
  content, identity and resolved path, not times. Timed saves replayed against
  the reader loaded a pair that was never on disk.
  (`14-threat-model.md:183-197`)
- **Claim:** a plugin's own load can use the cache.
  **Checked:** `reader.py:518-522`; a planted cache ran code, while the reader's
  own load left it alone. `gpg` was not run. (`14-threat-model.md:198-209`)
- **Claim:** symlink cycles can exhaust memory.
  **Checked:** `reader.py:442`; with two links back up the tree, a capped run
  ended in `MemoryError`, as Beancount's loader did. (`14-threat-model.md:210-213`)
- **Claim:** absolute includes are read, and the writer is to refuse them.
  **Checked:** `reader.py:440`, `AGENTS.md:394-397`; an include outside the
  ledger directory loaded. (`14-threat-model.md:214-218`)
- **Claim:** a pattern can load the writer's reserved files.
  **Checked:** `reader.py:439-446`, `AGENTS.md:394-397`; `.*` loaded a
  pre-image twice over, and a plain `*` did not match it.
  (`14-threat-model.md:219-229`)
- **Claim:** the scanner document agrees with section 14.4.
  **Checked:** `.oss-scanner/threat_model.md:561-563`.
- **Test:** none, because only documentation changes. The behaviour above was
  replayed by hand on Beancount 3.2.x. Phrase and entry counts in section 14.4
  fail without the change and pass with it, and `nox -s gate` passes. The
  statements about the writer are checked against the design text only.

Fixes #263
