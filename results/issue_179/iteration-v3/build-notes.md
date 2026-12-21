# Build notes: issue 179 (iteration 3), `trial mine`, the candidate file and `rules accept`

Base: the folded wave base `pdca-integration/main-rd25cefd884af` @ `2ec2ca9`. Line numbers
are in the patched tree (the worktree), unless marked "base".

This iteration applies the v2 patch (`iteration-v2/patch.diff`) unchanged and fixes the
three narrow defects in the Iteration 2 carry-forward. Everything else is kept as it was,
as the carry-forward asks. v2's notes (`iteration-v2/build-notes.md`) still hold for the
rest of the slice. That includes its sign-off items: the thresholds, the hash check, the
rewrite-by-exchange, the trigger counter and the writer-rule exception.

## For sign-off (read these first)

1. **`trial mine` now reads the ledger's files, to parse their includes.** This is the
   only way to meet carry-forward item 2, because a name that does not exist yet can only
   be known from the include lines.
   - The brief's *Store location* says "`cli.py:7-9` says only that `trial` opens no
     ledger, which stays true". The statement stays true in a narrower sense: nothing is
     *loaded* and no plugin runs. The files are parsed for their `include` options only.
   - The parsing is in the ledger package (`reader.reads`, `src/autobook/book/reader.py:509`),
     so `trial.py` imports nothing of it. The CLI passes it in as a callable
     (`cli.py:989`, `trial.py:1202`, `:1279`).
   - The `cli.py` docstring (`cli.py:17-20`), the `trial.py` docstring and ch.5 say so.
   - **Fail-closed.** Some ledgers have includes that cannot be followed: an encrypted
     file, a FIFO, an unreadable file, or `insert_pythonpath` in an include. For those,
     `_ledger_reads` (`cli.py:618`) answers "reads it". `trial mine` then refuses every
     `--out`, and `rules accept` refuses every `--rules`. The reader already refuses such
     a ledger for `export`, `propose` and `decide`, so this adds no new restriction for a
     supported ledger.
2. **Re-acceptance now requires the rule to be stale at accept time** (item 3a). This is
   a little stronger than "compare against the current acceptance record":
   - An offer of a rule that is no longer stale is refused with exit 5 ("accepted again
     since this file was written"). The exception is when the rule's record and table are
     exactly what this line would write. That is the same file run twice, which gives a
     note and no write.
   - The comparison covers the whole record (count, coverage, correct) and the whole
     rendered table (so `auto`, `mined_cutoff` and `held_out`).
   - Consequence: once a newer file has been accepted, an older one cannot be applied
     until the rule is stale again. I think that is the intended reading.
3. **The rollback message now names a path** (item 3b): "…the later one is kept as
   `<dir>/.rules-XXXX.tmp`…" (`rule_candidates.py:143-157`).
   - It is the rules file's own directory, and holds no token, memo, creditor ID or
     account.
   - Earlier messages of this command named no path. Without the path, the user cannot
     find the kept save, which the carry-forward asks to "say so".
4. **Residual, unchanged from v2:** what a ledger *plugin* prints while `rules accept`
   loads the ledger still goes to standard error (`_sys_stdout_aside`, `cli.py`, as for
   every command). That is the user's own plugin code. Silencing it for this one command
   would take a flag on `_read_ledger_files`, about 6 lines. I left it out because the
   carry-forward scoped item 1 to the loader's refusal messages. Say if you want it.

## The three carry-forward items

| # | Fix | Where | Tests (all red against v2 and the base, green now) |
|---|---|---|---|
| 1 | A ledger that is refused, or loads with errors, gives one fixed, account-free message that points to `autobook export --ledger <main file>` for the loader's words. Before, `str(_Refused)` passed on `Duplicate open directive for Expenses:Food`. | `cli.py:606-612` | `test_a_ledger_that_does_not_load_is_refused_without_quoting_it[a duplicate open]`, `[an unknown account]` (the second also has a `"ZETA MARKT"` memo in the ledger). Checks: exit 2, the fixed text, no `SECRETS`, rules file byte-identical, no store made. |
| 2 | `reader.reads(main, path)` walks the include graph with the reader's own `_snapshot` (the same resolution `read` uses, `reader.py:338-372`) and answers True for the main file, any snapshot file (by normalised path or realpath), or any name an include pattern could match: `**` matches any number of directories, other parts use `fnmatchcase`, and patterns are tried both as written and with their leading fixed directories resolved through symlinks. It errs on the side of matching (a hidden name counts). `trial mine` checks it before `_check_out` and before any `mkstemp` (`trial.py:1229-1237`). `rules accept` checks it beside the v2 `is_one_of` guard (`cli.py:653`), so a first-time create is covered. | `reader.py:509-565`, `cli.py:618-626`, `:653`, `:989`, `trial.py:1202-1205`, `:1229-1237`, `:1279-1291` | `test_the_candidate_file_is_never_made_where_an_include_would_read_it` with 4 cases: named but not made yet (the reviewer's repro), `imports/*.beancount`, `imports/**/*.beancount`, and through a symlinked directory. Each also checks that nothing was created (no file, no `.report-*`), and that a non-matching name beside the include is still written. `test_a_new_rules_file_is_never_made_where_an_include_would_read_it` covers `--rules` under a glob include, not yet made. |
| 3a | `_accepted_again` (`rule_candidates.py:964-1001`) replaces `_check_again`. It keeps both v2 refusals (rule differs; corrected since). It then refuses where the rule is no longer stale and the current record or table differs from this line. Where both are identical, it returns "already done" (a note). `_is_stale` (`:253`) is factored out of `stale_rules` so the two cannot disagree. `plan_acceptance` now takes the whole `History` (`:829`), read in the transaction (`cli.py:713`) or read-only for `--check` (`cli.py:702`). | `rule_candidates.py:253-256`, `:829-890`, `:964-1001`, `cli.py:702`, `:713` | `test_an_older_offer_does_not_undo_a_newer_acceptance`: an older 3/3 `stale:1` offer comes after a newer 3/4 `stale:1` accept. Checks: exit 5, rules file byte-identical, `auto` stays false, record stays `(1, 4, 3)`, not pre-markable; re-running the newer file is a note and changes nothing. |
| 3b | `_new_file` returns the new file's `(st_dev, st_ino)` (`:1163-1182`). After the swap back, `_is_as_made` (`:1185-1199`) checks that the file at the temporary name is still that inode **and** holds exactly the bytes written. Only then is it unlinked. Otherwise `RulesChangedError(name)` keeps it and the message names it (exit 4, nothing recorded). | `rule_candidates.py:143-157`, `:1120-1131`, `:1163-1199` | `test_a_second_save_before_the_rewrite_is_swapped_back_is_kept[in place]`: the second save lands in our new inode, so the identity matches but the bytes do not. `[replaced]`: the second save is a rename over the path, so the identity differs. Checks: exit 4, rules file = first save, `.rules-*` = second save, its name in the message, record unchanged. |

## Ruled out

- **Parsing `include` lines in `trial.py` or `rule_candidates.py`.** That would be ledger
  text parsed outside the ledger package (rubric, *Boundary*), and a second include
  resolver that could drift from the reader's.
- **Having `trial.py` import `autobook.book.reader` directly.** No pipeline module imports
  the ledger package today (`grep autobook.book src/autobook/pipeline` is empty on the
  base). Passing a callable in from the CLI keeps it that way. It costs one keyword on
  `run`/`_run`/`_run_mine` (about 8 lines). Without the callable, `trial mine` writes
  nothing (`trial.py:1234`, fail-closed).
- **`glob.translate` (Python 3.13+) for the pattern match.** CI runs 3.11-3.13, so it is
  not available everywhere. The 14-line component matcher (`reader.py:551-565`) has no
  version dependency.
- **Refusing a `--out` that ends in `.beancount`.** It misses `include "imports/*"` and
  refuses harmless names.
- **For 3a, adding `cutoff` to the staging acceptance record.** The record already holds
  the count and score, and the comparison also checks the rule's rendered table, which
  holds `mined_cutoff`. A schema change would cost a v3 column, its upgrade and tests,
  and would catch nothing more.
- **For 3b, leaving every displaced file in place (never unlinking).** That would litter
  the config directory with `.rules-*` on every single-save race. The identity+bytes check
  removes only the file this run made, as it made it.

## Known limits (new this iteration)

- `_is_as_made` and the `unlink` are two steps. A program writing to the random
  `.rules-*.tmp` name between them would lose that write. Only something aiming at the
  temporary name itself could hit this.
- `reads` over-matches hidden names, and also names reached through a symlink in a
  *wildcard* directory component, in the safe direction (refuse more). It does not model a
  `..` that crosses a symlinked directory inside a pattern.

## Test evidence

- **C4-verify** (`engine/scripts/run-verify.sh`, with `PDCA_BUNDLE` and `PDCA_WORKTREE`),
  on the final `patch.diff`: `PDCA-EVIDENCE: C4 PASS`.
  - Green leg: 470 passed.
  - Red leg (production hunks reverted): 93 of 470 failed, with 0 setup and 0
    import/collection errors.
  - All 89 collected cases of `tests/test_rule_candidates.py` are among the 93. The other
    4 are the schema-version expectations in `test_admission.py`, `test_skeleton.py` and
    `test_staging.py`, as in v2.
- **Against v2's production code** (v2's `src` hunks applied, with this test file), run
  through the nox `test-3.14` session with `-k`: all 10 new cases failed, each on the
  reviewer's repro:
  - the older offer: `assert 0 == 5`;
  - the ledger refusal: stderr was `…Duplicate open directive for Expenses:Food` and
    `…unknown account 'Expenses:Kappa:Omega'`;
  - `--out` at an include: `(0, '') == (2, '')`;
  - the rollback: no `.rules-*` file left, because v2 unlinked the second save.

  After that, v3 was restored. `git diff` was compared byte for byte with `patch.diff`
  and matches.
- **`./engine/nox.sh gate`** on the final tree: every session succeeds (fmt, lint, types,
  test-3.14 with 2481 passed and 15 deselected, licences-3.14, typos, docs).
- **Commit hooks** (`.pre-commit-config.yaml`): `gitleaks stdin --redact
  --ignore-gitleaks-allow` over all 17 changed or new files found nothing, and no file
  matches the machine-local pattern. These were run by hand, because nothing is staged.
- **Housekeeping.** The worktree holds untracked scratch files of mine: `.v3-src.diff`,
  `.v3-rule_candidates.py`, `.verify.log` and `.gate.log`. They are not in `patch.diff`,
  and I left them for the harness to reclaim.
- **Mistake.** One command of mine wrote a throwaway `git diff` to `/tmp/.x`, outside the
  given roots. It holds only the patch text.

### Refuting my own test

- **(a) Genuine red? Yes.**
  - `run-verify.sh` reverted every production hunk: all 89 bundle cases failed on
    assertions, with no collection or setup error, because new names are imported in test
    bodies.
  - The 10 new cases were also run against **v2's** production code, and all 10 failed
    there.
- **(b) Production path? Yes.**
  - Every new test drives `autobook.cli.main`. That reaches the real `reader.reads` and
    `_snapshot` over real ledger files, the real Beancount load (for the
    duplicate-open/unknown-account errors), the real `plan_acceptance` with a real SQLite
    `History`, and the real `renameat2` exchange.
  - The rollback test wraps the real `_read_through` and `_exchange`. Each wrapper does an
    on-disk save and then calls the real function.
- **(c) Fixture includes the fault? Yes.**
  - The ledgers really contain the duplicate `open` and the unknown-account posting.
  - The `include` lines are really in the main file and name a file that really does not
    exist. The patterns are real globs, and the symlink is a real directory link.
  - The two candidate files are really produced by `trial mine` over two corpora at the
    same correction count.
  - Both saves really happen on disk at the two moments, in place and by rename.
