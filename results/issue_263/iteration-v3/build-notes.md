# Build notes: issue 263 (reader-b0-accepted-risks-ch14), attempt 3

## Decide first: is (d) a risk at all?

Entry (d), "A root-name option with a pathological regex", ships as the brief specifies:
"accepted, same as Beancount, with no further claim". But I confirmed that the installed
Beancount (3.2.3) does not let such a value through. `options_validate_root_account`
(`beancount/parser/options.py:121-133`) requires every `name_*` value to be a plain
account-name component. With `option "name_assets" "(a+)+"` the reader's load reports
`Invalid root account name: '(a+)+'` and the option stays `Assets`. Each sentence of the
entry is true, but the risk it accepts does not occur in this version.

The carry-forward keeps this choice for you, and the brief pins six entries, so I did not
change it. The options:

1. Drop (d) and close that item of #137 as "not a risk".
2. Keep six entries and replace the last sentence of (d) with: "Not reachable with the
   supported Beancount: it refuses a `name_*` value that is not a plain account-name
   component, so the value never reaches the pattern. Recorded because the reader relies
   on that check and has none of its own."

I would take option 2.

## Change

- `docs/design/architecture/14-threat-model.md`: six bullets added at the end of §14.4
  (heading `:119`), new lines `:183-223`, before §14.5 (now `:225`). Nothing removed;
  everything before §14.4 and from §14.5 on is byte-identical to the base.
- `.oss-scanner/threat_model.md:561-563` (was `:561`): one sentence qualified, unchanged
  from attempt 2. The old text ("no pickle cache is read, written or removed")
  contradicts (b), which is the condition under which the brief lets this file be touched.

No test file: docs-only, as the brief says. The base is worktree HEAD `76c4911`, which is
`origin/main` (`12f1bee`) with #262 folded in; `patch.diff` applies to both. Its scanner
hunk has one line of context, because #262 rewrote lines just below it.

Code lines are on `76c4911`; the brief's numbers are `origin/main`'s.

| Entry | Rests on |
|---|---|
| (a) mixed state, `:183` | `src/autobook/book/reader.py:369-396` (walk, load, walk), `:402-428` (what equality compares), `:434-498` (one file at a time); §14.3 row `:101`; `:151-154` (the lock binds Autobook only) |
| (b) plugin `load_file`, `:195` | `reader.py:9-15`; `:579-581` (parse passed through); `:592-594` (`encrypted` is False outside the snapshot); `:596-606` (hooks for the whole load); §14.3 row `:100` |
| (c) symlink cycle, `:205` | `reader.py:484`, `:585` |
| (d) root names, `:209` | `reader.py:182-190` |
| (e) absolute include, `:213` | `reader.py:482`; `AGENTS.md:394-397` |
| (f) writer's files, `:218` | `AGENTS.md:394-395`; `reader.py:480-488` (no name filter) |

## The two carry-forward findings of round 2

1. **(a), "saves in place pass it" was too broad.** The entry now says the re-walk catches
   a save, in place or by rename, whenever the two walks read something different, and that
   this case passes only because the saves and restores are in place and both walks read
   the same.
2. **(b), there is no refusal for a plugin's encrypted ledger.** The entry now says `gpg`
   does not run, and that the file is not refused but parsed as plain text: the plugin
   gets errors in place of entries, and the reader reports them only if the plugin does.

The fixes from round 1 (conditional cache access, the scanner sentence, no claim that
#38 closes (a)'s window) are kept.

## Also for the human to weigh

- **(a) departs from the brief's literal wording** ("until the writer's lock exists"),
  because the round 1 finding rejected that sentence.
- **(a)'s timestamp half has no owner.** The entry says it is not planned. If you want it,
  it needs an issue.
- **(b): the silent case may deserve an issue.** A plugin that ignores the second load's
  errors works from missing data while the reader reports a clean load. This is existing
  code behaviour, out of scope here.

## Probes

Throwaway scripts and synthetic ledgers, production reader, left in the worktree's
git-ignored `.nox/probe263/`.

- **(a)** The entry's sequence, in place, in both walks: accepted as `A0` + `B1`, no
  errors. The same with saves by rename: refused. One lasting in-place save during the
  load: caught, load retaken, new bytes loaded.
- **(b)** A plugin called `loader.load_file` on an `.asc` with a PGP header and on a
  `.gpg`. Both gave 0 entries and three parser or lexer errors; the reader's own error
  list was empty, and a marker `gpg` first on `PATH` was never run.
- **(b), cache** Read in Beancount's `pickle_cache_function` (`loader.py:198-273`):
  unpickles if the file exists, removes it when stale, writes after a slow load. The
  planted-pickle run is attempt 2's; not repeated.
- **(d)** As above. **(e)** An absolute include loaded without error.
- **(c) and (f)** Not rerun; the text is unchanged from attempts 1 and 2.

## Ruled out

- Editing the §14.3 pickle-cache row: pinned out by the brief.
- Making the reader refuse a plugin's encrypted load: code is out of scope.
- `reader.py:NNN` citations in the entries: the neighbouring entries have none.

## Gates

`engine/nox.sh gate`: all 8 sessions green, 2929 tests passed. After that run I reworded
one sentence of (b) and reran only `docs` and `typos`, both green. `gitleaks` finds
nothing in the patch; the repo's `pre-commit` hooks themselves were not run.

## Refuting the evidence

There is no test, so these apply to the grep and the docs checks.

- **(a) Genuine red?** Yes, for presence only. At the base all six keywords and `#134`
  count 0 in §14.4; with the patch each counts 1, and §14.4 goes from 10 to 16 entries.
  `#38` goes from 1 to 4, so it does not bind on its own. No check judges wording.
- **(b) Production path?** The grep reads the shipped document, and (a), (b), (d) and (e)
  were probed against the production reader. The wording rests on sign-off.
- **(c) Fault included?** Yes in the probes: interleaved saves, encrypted-looking files
  and the bad option value were real inputs. (c)'s memory exhaustion was never run to
  the end.

## Manual check

```sh
f=docs/design/architecture/14-threat-model.md
for k in 'reverse order' load_file 'symlink cycle' root-name 'absolute include' \
         .autobook-preimage- '#38' '#134'; do
  printf '%s: ' "$k"; sed -n '/^## 14.4/,/^## 14.5/p' $f | grep -cF -- "$k"
done
```

Then read each entry against its item in #137.
