# Build notes: issue 263 (reader-b0-accepted-risks-ch14), attempt 2

## Change

- `docs/design/architecture/14-threat-model.md`: six bullets added at the end of §14.4
  (heading `:119`), new lines `:183-220`, before §14.5 (now `:222`). Nothing removed;
  §14.3 and §14.5 are untouched.
- `.oss-scanner/threat_model.md:561-563` (was `:561`): one sentence qualified.

No test file: docs-only, as the brief says. Base is worktree HEAD `76c4911`, which is
`origin/main` (`12f1bee`) with #262 folded in. `patch.diff` applies to both (checked with
`git apply --cached --check`). The scanner hunk has one line of context instead of three,
because #262 rewrote the lines two below it.

Code lines are on `76c4911`; the brief's numbers are `origin/main`'s.

| Entry | Rests on |
|---|---|
| (a) mixed state, `:183` | `src/autobook/book/reader.py:369-396` (walk, load, walk), `:402-428` (what equality compares), `:434-498` (one file at a time); row 101; `:151-154` (the lock binds Autobook only) |
| (b) plugin `load_file`, `:194` | `reader.py:9-15`, `:49-50`; `:579-581` (parse passed through); `:601-606` (encryption hooks for the whole load); row 100 |
| (c) symlink cycle, `:202` | `reader.py:484`, `:585` |
| (d) root names, `:206` | `reader.py:182-190` |
| (e) absolute include, `:210` | `reader.py:482`; `AGENTS.md:394-397` |
| (f) writer's files, `:215` | `AGENTS.md:394-395`; `reader.py:480-488` (no name filter) |

## The three carry-forward findings

1. **(b) cache access is now conditional.** The title says "can use"; the text says "if a
   readable `.<name>.picklecache` is beside that ledger, the call can unpickle it", and it
   "may also write or remove one". The entry no longer implies the whole load is
   untouched: caching and parsing go to Beancount, the refusal to run `gpg` stays.
2. **Scanner model: qualified.** Read plainly, "no pickle cache is read, written or
   removed" contradicts entry (b), and that is the condition under which the brief lets
   this file be touched. It now speaks of the reader's own load and points to §14.4. I
   left `:640` and `:654` alone: they describe the threat and the reader's own guard, and
   both are true as written.
3. **(a) no longer contradicts itself.** "The window stays open until the writer's lock
   exists" is gone. The entry says the window stays open, #38's lock will keep only
   Autobook's own writes out, and nothing planned closes it for an editor or Fava. That
   is the form `rules accept` uses at `:151-154`.

I also spelled out (a)'s sequence, because the save and reverse-order restore must happen
in *both* walks.

## For the human to weigh

- **(a) departs from the brief's literal wording** ("the window that stays open until the
  writer's lock exists"), because the carry-forward finding rejected that sentence.
- **(a) the timestamp half still has no owner.** The entry says it is not planned, so it
  is accepted with a reason but no issue. I searched `AGENTS.md` and `docs/design` and
  found no plan for it. If you want it, it needs an issue.
- **(c)** is limited to `**` patterns and two or more links; **(d)** says "ledger files",
  not "main file", since included files carry these options too; **(f)** is limited to
  patterns that match hidden files, which a plain `*` does not.

## Probes

Throwaway script in `$TMPDIR`, synthetic ledgers, production reader.

- **(a)** Ran the entry's exact sequence in both walks, writing in place, by wrapping
  `_read_regular`. The reader accepted `A0` + `B1`. The only states ever on disk were
  `A0 B0`, `A1 B0` and `A1 B1`.
- **(b)** A plugin called `loader.load_file` on a second ledger. With no cache file,
  nothing was unpickled and none was written. With a planted, harmless pickle, it was
  unpickled during the reader's load. With second ledgers named `.gpg`, or `.asc` holding a
  PGP header, no program was started; Beancount reported one error for each.
- **(b) write/remove** was not probed. It rests on `reader.py:9-12` and
  `tests/ledger/test_reader.py:500-509`.
- (c), (d) and (f) keep attempt 1's text and probes (see `iteration-v1/build-notes.md`);
  I did not rerun them. (e) was not probed.

## Ruled out

- Editing row 100: pinned out by the brief.
- Dropping #38 from (a): the lock does close the window for Autobook's own later writes.
- `reader.py:NNN` citations in the entries: the neighbouring entries have none.

## Gates

`engine/nox.sh gate`: all sessions green, 2929 tests passed. An earlier run failed in
`types`, `test` and `licences` only because the sandbox blocked PyPI. The repo's
pre-commit hooks (secret scan, forbidden machine-local files) were not run; the patch
adds prose to two tracked files.

## Refuting the evidence

There is no test, so these apply to the grep and the docs checks.

- **(a) Genuine red?** Yes, for presence only. At HEAD all six keywords and `#134` count 0
  in §14.4; with the patch each counts 1. `#38` goes from 1 to 4, so it does not bind on
  its own. `nox -s docs` checks no wording.
- **(b) Production path?** The grep reads the shipped document, and (a) and (b) were
  probed against the production reader. Nothing mechanical checks the wording; sign-off
  does.
- **(c) Fault included?** Yes in the probes: the interleaved saves and the planted pickle
  were real. No for (e), which was not probed.

## Manual check

```sh
f=docs/design/architecture/14-threat-model.md
for k in 'reverse order' load_file 'symlink cycle' root-name 'absolute include' \
         .autobook-preimage- '#38' '#134'; do
  printf '%s: ' "$k"; sed -n '/^## 14.4/,/^## 14.5/p' $f | grep -cF -- "$k"
done
```

Then read each entry against its item in #137.
