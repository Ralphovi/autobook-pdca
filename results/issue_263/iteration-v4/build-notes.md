# Build notes: issue 263 (reader-b0-accepted-risks-ch14), attempt 4

## For you to decide

**1. Entry (d) accepts a risk that does not occur.** It ships as the brief words it
("accepted, same as Beancount, with no further claim"), because the carry-forward keeps
this choice for you. I confirmed the finding again: with the installed Beancount (3.2.3),
`option "name_assets" "(a+)+"` is a load error, `name_assets` stays `Assets`, and the value
never reaches the account pattern (`options_validate_root_account`,
`beancount/parser/options.py:121-133`). Either drop (d) and close that item of #137 as "not
a risk", or keep six entries and replace (d)'s last sentence with this, which I would do:

> Not reachable with Beancount 3.2.3, the version tested: it refuses a `name_*` value
> that is not a plain account-name component, so the value never reaches the pattern.
> Recorded because the reader relies on that check and has none of its own.

**2. Entry (a) has no owner for editors and Fava, and closing it looks cheap.** The entry
says comparing timestamps is not planned. I tried it on a throwaway copy of the reader:

```diff
 class _Read:            # src/autobook/book/reader.py:412
+    times: tuple[int, int]
 return _Read(           # :524-528
+    times=(status.st_mtime_ns, status.st_ctime_ns),
```

With those two lines the entry's sequence is refused instead of accepted. Not checked: the
test suite, two saves within one timestamp tick, and needless retakes after a `chmod`. Code
is out of scope here. If you want it, file an issue and name it in the entry.

## What changed since attempt 3

- **Finding 1, the lock's reach.** (a) now says #38's lock closes the window only to
  Autobook's own writes, and only for a load made under the same lock: `propose`, `apply`,
  `undo` and `decide` are to take it, `autobook export` is not (`AGENTS.md:198-206`;
  proposal 0005 `:2448-2456`; `src/autobook/cli.py:289-307` loads with no lock).
- **Finding 2, "a pair that was never on disk together".** The example now gives every
  condition that makes this true; see the table below.
- **My own corrections.** (f) said entries count "twice"; with two kept pre-images it is
  three times, so it now says "more than once". (c)'s last sentence stands on its own.

(b), (d), (e) and the scanner sentence are as in attempt 3.

## The change

Lines are on the worktree base `76c4911` (`origin/main` `12f1bee` plus #262); the brief's
`reader.py` numbers are `origin/main`'s. `patch.diff` applies to both, and the (a), (b),
(c) and (f) probes bear out the same wording on `origin/main`'s reader.

| Where | What | Rests on |
|---|---|---|
| `docs/design/architecture/14-threat-model.md:183-197` | (a) mixed state | `reader.py:372-399` (walk, load, walk), `:402-428` (what is compared), `:445-449` (one file at a time); 14.3 rows `:72`, `:101` |
| `:198-207` | (b) plugin's `load_file` | `reader.py:577-581` (parse passed through), `:592-599` (no refusal outside the snapshot); 14.3 row `:100` |
| `:208-211` | (c) symlink cycle | `reader.py:484`; `beancount/loader.py:500` |
| `:212-215` | (d) root names | `reader.py:182-190`; `beancount/parser/grammar.py:109-127` |
| `:216-220` | (e) absolute include | `reader.py:482`; `AGENTS.md:395-397` |
| `:221-226` | (f) the writer's files | `reader.py:480-488` (no name filter); `AGENTS.md:394-395` |
| `.oss-scanner/threat_model.md:561-563` | "no pickle cache is read, written or removed" now covers the reader's own load only | It contradicted (b), the one case in which the brief allows touching this file |

No test file: docs-only, as the brief says, so C4-verify will report UNVERIFIABLE.

## Evidence

The production reader ran on synthetic ledgers; saves were injected between its reads.

**(a), dropping one stated condition at a time:**

| Sequence | Reader | Pair ever on disk together |
|---|---|---|
| As worded | loads, no errors | **no** |
| Other file saved first (round 3's counterexample) | loads | yes |
| Restored in the same order | loads | yes |
| Second walk's saves in the other order | loads | yes |
| No saves in the second walk | mix not accepted | |
| Saves, or restores, by rename | mix not accepted | |

It is worded as an example ("Suppose") because it is not the only way: with three files,
four in-place writes in all are enough, one of them a restore.

- **(b)** A pickle planted beside the second ledger ran its code; one beside the main
  ledger did not. A slow second load wrote a cache, a stale one was removed. Encrypted
  `.asc` and `.gpg` files gave the plugin errors and no entries, a marker `gpg` never ran,
  and the reader reported the errors only when the plugin passed them on.
- **(c)** One link: 41 matches. Two links: `MemoryError` after 23 s under a 400 MiB limit,
  ledger directory unchanged.
- **(e)** An absolute include outside the ledger directory loaded without error.
- **(f)** `.*` and `.autobook*` load the reserved files without error; `*`, `*.beancount`
  and `**/*` do not. Nothing in `src/` creates either name.

The scripts are in the worktree's git-ignored `.nox/probe263/`.

## Also worth knowing

- **(a) departs from the brief's literal wording** ("until the writer's lock exists"),
  because round 1 rejected that sentence as contradicting itself.
- **Found, not changed:** proposal 0005 `:2512-2516` says `include "owned/*"` would pick up
  the writer's hidden files. It does not; only a pattern whose last part starts with a dot
  does. This matters for #38's preflight.
- **"Build step 5b"** is the brief's tracker label. The repository's documents say step 5.

## Ruled out

- Editing 14.3's rows 100 or 101, or 14.5: pinned out by the brief.
- `reader.py:NNN` citations inside the entries: the neighbouring entries have none.

## Gates

`engine/nox.sh gate`: all 8 sessions green, 2929 tests passed, on the final text. A first
run failed in `types`, `test` and `licences` only because my sandbox blocked PyPI. I ran
both pre-commit checks (file names, `gitleaks`) by hand, both clean, not `pre-commit` itself.

## Refuting the evidence

There is no shipped test, so this is about the keyword check and the probes.

- **(a) Genuine red?** Yes, for presence only. At the base all six keywords and `#134`
  count 0 in 14.4; patched, each counts 1, in its own entry, and 14.4 goes from 10 to 16
  entries. `#38` was already there (1, now 4), so it proves nothing alone. No check judges
  the wording.
- **(b) Production path?** Yes. The keyword check reads the shipped document, and the
  probes call the real `reader.load`; only the timing of the saves is injected.
- **(c) Fault included?** Yes: real interleaved saves, a real planted pickle, real link
  cycles run until memory ran out, real reserved files.

## Manual check

```sh
f=docs/design/architecture/14-threat-model.md
for k in 'reverse order' load_file 'symlink cycle' root-name 'absolute include' \
         .autobook-preimage- '#38' '#134'; do
  printf '%s: ' "$k"; sed -n '/^## 14.4/,/^## 14.5/p' $f | grep -cF -- "$k"
done
```

Then read each entry against its item in #137.
