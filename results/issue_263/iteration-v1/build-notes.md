# Build notes: issue 263 (reader-b0-accepted-risks-ch14)

## Change

One hunk in `docs/design/architecture/14-threat-model.md`: six bullets appended to §14.4
(heading at `:119`), before §14.5 (now `:219`). 35 added lines, none removed. §14.3,
§14.5, code and `.oss-scanner/` are untouched. No test file, as the brief says.

Base: worktree HEAD `76c4911`, which is `origin/main` (`12f1bee`) with #262 folded in.
`patch.diff` applies to that base and to `origin/main` alone (both checked). No entry
depends on #262's code. Code lines below are on `76c4911`; the brief's numbers are
`origin/main`'s.

| Entry (doc line) | Code it rests on |
|---|---|
| (a) mixed state, `:183` | `src/autobook/book/reader.py:377-396` (walk, load, walk), `:444-464` (one file at a time), `:402-412` and `:423-428` (what equality compares); `14-threat-model.md:101` (re-walk), `:151-154` (the lock binds Autobook only) |
| (b) plugin `load_file`, `:192` | `reader.py:9-15` (cache behaviour), `:49-50` (plugins), `:579-581` (pass-through); `14-threat-model.md:100` |
| (c) symlink cycle, `:199` | `reader.py:484` (`glob.glob(..., recursive=True)`), `:585` (swap) |
| (d) root names, `:203` | `reader.py:182-190` (`from_options`), `:617-621` (Beancount judges each file by its own options) |
| (e) absolute include, `:207` | `reader.py:482`; `AGENTS.md:394-397`; `AGENTS.md:205-206` (writer is #38's) |
| (f) writer's files, `:212` | `AGENTS.md:394-395`; `reader.py:480-488` (no name filter) |

## Probes

Throwaway scripts in `$TMPDIR` with synthetic ledgers, driving the production reader
(except where a row says otherwise).

- (a) Saved two files around each walk's read of the second, then restored them in
  reverse order. Written in place, the reader **accepted** accounts `A0` + `B1`, a pair
  never on disk. Saved by rename, it refused after three attempts.
- (b) A plugin called `loader.load_file` on a second ledger with a planted, harmless
  pickle beside it. The pickle was unpickled during `reader.read`.
- (c) Two cycle links: `glob.iglob` still produced matches when I stopped it at 200,000.
  One link: 41 matches in a bare `glob`. (Stdlib `glob`, not the reader.)
- (d) `valid_account_regexp` with a root name `(a+)+` puts it into the pattern as is.
  (Called Beancount directly, not the reader.)
- (f) `*`, `*.beancount` and `**/*.beancount` do **not** match the writer's dot-files;
  `.*` and `.autobook-*` do. (Stdlib `glob`.)

## Where the wording is narrower than the brief or #137. Please check these

- **(a)** #137 says closing the window "needs the writer's lock or file timestamps". The
  lock does not bind editors or Fava (`14-threat-model.md:151-154`), so the entry does not
  say #38 closes it. It says the window stays open until the lock exists, and that editors
  and Fava need timestamps as well. **As far as the docs show, nobody plans a timestamp
  check.** If you want one, say so on #38.
- **(a)** The pass needs saves that keep the file's identity. Save-by-rename was caught in
  the probe; I do not claim it always is (inode numbers can be reused).
- **(c)** Needs a `**` pattern and two or more links.
- **(d)** "ledger files", not "main file": an included file's root options also reach
  Beancount's parser.
- **(f)** Only patterns that match hidden files. A plain `*` is not a risk.

## Ruled out

- Editing row 100 or §14.5: pinned out by the brief.
- Editing `.oss-scanner/threat_model.md`. `:560-561` says the reader calls the uncached
  loader, "so no pickle cache is read". That is about the reader's own load, the same
  reading the brief gives row 100. It could be read as broader than (b); your call.
- `reader.py:NNN` citations inside the doc: the neighbouring entries have none and they rot.
- A sentence in (c) saying #262's one-file-two-names refusal comes after the expansion:
  false if this merged without #262.

## Not verified

- Beancount's source was not read. A `sed` on the installed `loader.py` was blocked by a
  deny rule, and I did not open it another way. Beancount behaviour above comes from the
  probes, `reader.py`'s docstring and the brief. "Beancount expands the pattern the same
  way" rests on the reader swapping `glob.glob` in for Beancount's expansion.
- #38 and #134 were not opened on GitHub. "Build step 5b" is the brief's label.
- The full `nox -s gate` was not run. `nox -s docs typos` passed through `engine/nox.sh`.

## Refuting the evidence

There is no test (docs-only), so these apply to the grep and docs checks.

- **(a) Genuine red?** Yes for presence only. In §14.4 at HEAD all six keywords count 0
  and `#134` counts 0; with the patch each keyword counts 1. `#38` goes from 1 to 4, so
  `#38` alone would not bind. `nox -s docs` checks no wording, so it does not bind the
  entries.
- **(b) Production path?** The grep reads the shipped doc. The claims were probed against
  the production reader as listed above. Nothing checks wording; that is sign-off's job.
- **(c) Fault included?** The probes included the fault: the interleaved saves, the
  planted pickle, the cycle links, the hidden pre-image names. (e) was not probed.

## Manual check

```sh
f=docs/design/architecture/14-threat-model.md
for k in 'reverse order' load_file 'symlink cycle' root-name 'absolute include' \
         .autobook-preimage- '#38' '#134'; do
  printf '%s: ' "$k"; sed -n '/^## 14.4/,/^## 14.5/p' $f | grep -cF -- "$k"
done
nox -s docs typos
```

Then read each entry against its item in #137.
