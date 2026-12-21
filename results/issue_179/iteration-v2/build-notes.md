# Build notes: issue 179 (iteration 2), `trial mine`, the candidate file and `rules accept`

Base: the folded wave base `pdca-integration/main-rd25cefd884af` @ `2ec2ca9`. Line numbers
are in the patched tree (the worktree), unless marked "base".

This iteration starts from the v1 patch (`iteration-v1/patch.diff`, applied unchanged) and
fixes the six carry-forward items. It does not re-submit the rejected parts:
- the `held_back` staging veto is gone;
- the uncounted score columns are bound by a check column;
- the row-count query is replaced by a count that only goes up;
- `--out` and `--rules` are guarded against ledger files;
- the write checks run on the write descriptor itself;
- the `fsync`-failure message is fixed.

## For sign-off (read these first)

1. **Thresholds (human-only per AGENTS.md).** These are unchanged from v1:
   - one correction makes a mined rule stale;
   - `auto = true` needs held-out rows >= `--min-held-out` (and at least 1) and precision
     >= `--min-precision`, both inclusive, compared as exact fractions;
   - neither bar has a default.

   New this time: "a correction" means **each time** a row of the rule is given a
   `human_correction` it did not have. A correction that is withdrawn and later made again
   counts twice. That is the conservative direction, as item 3 asks.
2. **Item 1: the check is a plain SHA-256 hash, not a keyed signature.**
   - It catches an edit made by mistake to the score, offer, cutoff or bars (exit 5). It
     cannot stop a user who recomputes the hash on purpose.
   - I judged a key out of reach: `trial mine` may not write staging, and has no other
     private place to keep one.
   - A user who wants `auto = true` can set it in their own rules file anyway (the test
     `test_a_hand_edit_of_auto_is_honoured_after_a_first_acceptance`).
   - **Decide whether accidental-edit protection is enough.** If not, the alternative is
     for `rules accept` to re-mine from `--corpus`, which needs a new option on the
     command.
3. **Item 2 is met by rewriting the rule's own table, not by appending.** This changes the
   "append only" posture the brief describes:
   - Re-accepting a stale rule rewrites `auto`, `mined_cutoff` and `held_out` in the
     `[[rule]]` table that `rules accept` wrote. The table is found by re-rendering it
     byte for byte from the loaded rule.
   - Nothing else in the user's file changes. A test checks that every byte before and
     after the table is the same.
   - A table the user edited by hand is refused with exit 5 ("edit it there"), and
     `trial mine` does not offer it.
   - Rejected alternatives are listed under "Ruled out" below.
4. **The rewrite uses Linux `renameat2(RENAME_EXCHANGE)` through `ctypes`**
   (`rule_candidates.py:1105-1124`).
   - It is the "checked exchange": once the files are swapped, the moved-out file must be
     the inode that was read and hold the bytes that were read. Otherwise they are swapped
     back.
   - On a file system without the call (NFS, older kernels), the rewrite is refused (exit
     2, nothing written, nothing recorded). There is deliberately no plain-rename
     fallback.
   - Appending new rules does not need it.
   - Side effects of the exchange: the rules file gets a new inode, so a hard link to it
     keeps the old content. A symbolic link is followed and kept (`realpath`), and the
     file mode is kept (`_new_file`, `rule_candidates.py:1127`).
5. **Item 3 uses SQLite triggers** (`staging.py:243-256`). Each trigger adds 1 to
   `rule_corrections` when a row with `method = 'rule'` is stored with a `human_correction`,
   or gets a different one. Nothing subtracts.
   - `decide` writes through the triggers without knowing about them.
   - This also settles the v1 `# deferred: #214` marker: rows removed at completion no
     longer lower the count. The marker is removed.
   - The v2→v3 upgrade starts each count at the corrected rows already stored
     (`staging.py:239-242`).
6. **Item 4: `trial mine --out` cannot list the ledger's includes, because `trial` opens
   no ledger** (brief, *Store location*).
   - `trial mine` refuses the configured main and owned files, the rules file and the
     store by path, existing or not.
   - It refuses any **existing** file that does not start with `# autobook-candidates `
     (`replaceable`, `rule_candidates.py:423`). That covers every included file, and any
     other file of the user's.
   - Remaining gap: a **not yet existing** path that an include *glob* would match later.
   - `rules accept` does load the ledger, so it refuses every loaded file by name and by
     inode (`cli.py:607`, `cli.py:634`), plus the main file, the owned file and the store.
7. **Writer-rule exception and the 0005 §4.2 deviation**, both decided at Plan. AGENTS.md
   (`AGENTS.md:206-220`) is amended again to say that the command rewrites only its own
   table, never a ledger file. The PR body must state both.
8. **Threat model updated** (`.oss-scanner/threat_model.md`): a new rules-file writer
   bullet, and the candidate file added under hand-back item 5. This answers v1's T2
   "unverifiable" finding.
9. **v1 sign-off items still standing**:
   - `trial mine` does not apply the rules file's `ambiguity_flags`;
   - a broken ledger's load errors are passed on unchanged by `rules accept`, and can name
     accounts;
   - no production caller of `rules_not_auto` exists yet, because `propose` does not call
     the cascade.

## The six carry-forward items

| # | Fix | Where | Tests |
|---|---|---|---|
| 1 | The header gains `check=`, a hash of the cutoff and bars. Each line gains a 12th `check` column, a hash of the cutoff, bars, ID, coverage, correct count and offer. Any edit of them exits 5 with the line number. | `rule_candidates.py:189-211` (`_check`, `_header_check`, `_line_check`), `:687-699` (`_header`), `:766-770` (`_choice`) | `test_an_edited_score_refuses_the_whole_file` (4 cases), `test_an_edited_header_refuses_the_whole_file` (3), `test_a_header_with_its_check_made_again_still_refuses_the_lines` |
| 2 | Re-acceptance rewrites the table's `auto`, `mined_cutoff` and `held_out`, both ways. `held_back` is removed from the code, the schema and the docs. | `rule_candidates.py:870-885` (`plan_acceptance`), `:335-376` (`_block`, `_span`), `:915-951` (`_verify`), `:1064-1101` (`_replace`) | `test_accepting_a_rule_again_restores_auto_from_false` (starts from `auto = false`, ends pre-markable), `test_accepting_again_on_weaker_numbers_sets_auto_false`, `test_a_rule_edited_by_hand_is_not_rewritten` |
| 3 | A monotonic counter kept by triggers. `Store.rule_corrections` reads the counter, not a `count(*)` of rows. | `staging.py:211-257`, `:767-772` | `test_a_withdrawn_correction_does_not_hide_a_later_one` (the adversary's exact sequence), `test_a_correction_made_again_after_a_withdrawal_counts`, the v2-upgrade test (counter initialised) |
| 4 | `--out`: path guard plus content sniff. `--rules`: path and inode guard against every loaded ledger file, the main file, the owned file and the store. `_read_ledger_files` returns the loaded paths; `_read_ledger` keeps its signature. | `trial.py:1215-1221`, `rule_candidates.py:410-440`, `cli.py:260-283`, `:603-607`, `:634-638` | `test_the_candidate_file_never_replaces_a_ledger_file_or_another_file` (included, owned not yet made, an unrelated file), `test_the_rules_file_is_never_a_ledger_file_or_the_store` (included, owned, main, store), `test_an_earlier_candidate_file_is_replaced` |
| 5 | On the write descriptor, the file is checked to be a regular file, the user's, private, and holding the bytes read. After the write, the content `before + block` is checked through the same descriptor, then that the path still names it. On a mismatch the block is cut back off (`_take_back`), and nothing is recorded. | `rule_candidates.py:1012-1061` (`_open_to_append`, `_append`), `:1147-1181` | `test_a_rules_file_saved_during_the_append_is_left_as_saved`: 3 save kinds (in place, replaced, replaced at 0644 with the same bytes) × 2 moments (before the open; after the last comparison, which is the reviewer's repro). `test_a_rules_file_saved_during_a_rewrite_is_left_as_saved` covers the 3 kinds on the exchange path. |
| 6 | `Outcome.written` is set as soon as `os.write` or the exchange returns, and cleared only by a successful take-back. The CLI then says "may hold the accepted rules, but nothing was recorded". | `rule_candidates.py:984-988`, `cli.py:658-665` | `test_a_failed_sync_after_a_full_write_does_not_say_nothing_was_written` (fsync raises EIO after a full write), `test_an_append_that_is_not_recorded_leaves_a_stale_rule` |

Other changes in this iteration:
- `RulesFile` (`rule_candidates.py:381`): `read_rules` now returns the bytes as well, so
  `trial mine` offers a stale rule only if its table can be rewritten.
- The `held:N` offer is gone.
- `test_staging.py` expects the new `rule_corrections` table and no `held_back` column.
- ch.5's candidate-file and schema sections are rewritten.
- `trial.py` and `cli.py` docstrings are updated.

## Ruled out

- **Keeping append-only and overriding `auto` from staging** (pass `classify` a `Rules`
  with `auto` raised from an acceptance record). The rules file would then say
  `auto = false` for a rule that pre-marks. Raising `auto` would also have to override a
  user's later hand edit to `false`, which cannot be told apart from ours. The cost is
  about 20 lines, but it makes the file stop being the user's statement of `auto`.
  Rejected on correctness, not cost.
- **Appending a second rule with a new ID on re-acceptance.** #42's `_auto`
  (`rules.py:688-689`, base) requires *every* deciding rule to be `auto`. The old
  `auto = false` rule would still veto, unless the caller filtered it out of `Rules`,
  which is a second hidden input to the cascade.
- **An in-place rewrite (`pwrite` + `ftruncate`) instead of an exchange.** A crash part
  way through would leave a torn rules file. An in-place save racing it could not be
  restored.
- **A plain `os.replace` with a "last look" first.** A save by renaming over the path,
  made between the look and the replace, would be lost without trace. I wrote and dropped
  this; the exchange closes that window.
- **Recording the set of corrected proposal IDs at acceptance** (item 3's other option).
  It departs from the brief's "a count", needs a third table plus a digest in the offer
  column for the "corrected again since this file" check, and still loses corrections on
  rows #214 will delete. The trigger counter keeps "a count" and survives deletion.
- **Bars on the accept command line** (item 1's other option). That fixes the header but
  not the score columns, which set `auto` just the same.

## Known limits

- **Residual race windows** (no lock exists before #38):
  - **Append path:** an editor's save *after* the post-write check overwrites the file
    with the editor's buffer, so the new rule is silently gone. That is safe: no rule, no
    pre-mark. `trial mine` offers the candidate again as `new`.
  - **Exchange path:** the same save after the post-exchange check reverts the rewrite.
    That is the user's own file edit, equivalent to setting `auto` by hand.
  - **Both:** a program holding an open descriptor to the old file can still write into
    the unlinked inode.
- **Glob includes** of a not-yet-existing `--out` (item 6 above).
- **Python 3.14 only locally.** CI runs 3.11-3.13. `renameat2` is in glibc >= 2.28. The
  upsert inside a trigger needs SQLite >= 3.24, which every supported Python bundles.

## Test evidence

- `engine/scripts/run-verify.sh` (the C4-verify gate, run with `PDCA_BUNDLE` and
  `PDCA_WORKTREE`):
  - green leg: 460 passed;
  - red leg (production hunks reverted): 83 of 460 failed, 0 collection or setup errors.
    **All 79 collected cases** of `tests/test_rule_candidates.py` are among the 83. The
    other 4 are the schema-version expectations in `test_admission.py`, `test_skeleton.py`
    and `test_staging.py`.
- `./engine/nox.sh gate`: see "Gate" below.
- Formatter and linters: `ruff format` and `ruff check` over `src` and `tests` (the nox
  `fmt` and `lint` sessions' tools, from `.nox/fmt`), `mypy` (from `.nox/types`), and
  `typos` over the changed files. All are clean.

### Gate

`./engine/nox.sh gate` in the worktree:
- every session succeeds: fmt, lint, types, test-3.14 (2471 passed, 15 deselected),
  licences-3.14, typos, docs;
- the threat-model edit was made after that run, so `docs`, `typos`, `fmt` and `lint` were
  re-run afterwards, and all succeed;
- the final `patch.diff` was re-verified with `run-verify.sh`: C4 PASS, red 83 of 460,
  green 460.

Commit hooks (`.pre-commit-config.yaml`): `gitleaks stdin --ignore-gitleaks-allow` over all
16 changed or new files found nothing, and no file matches the machine-local pattern.
These were run by hand, because nothing is staged for `pre-commit`.

Housekeeping: I removed two scratch logs I had written into the worktree root
(`.verify.log`, `.gate.log`). `git add -N` marks the two new files intent-to-add in the
worktree index, so that `git diff` includes them.

### Refuting my own test

- **(a) Genuine red? Yes.** `run-verify.sh` reverted every production hunk and re-ran:
  all 79 cases of the bundle test failed, on assertions, with no import or collection
  error, because the new names are imported in test bodies.
  - The new item tests also bind against **v1's** logic, by construction:
    - the withdraw test asserts "not pre-markable", which v1's `count(*)` (1 > 1, false)
      gets wrong;
    - the `auto = false` restore test asserts `auto is True`, where v1 left `false`;
    - the edited-score tests expect exit 5, where v1 returned 0 (the reviewer's repro).
  - I did not run the new tests against v1's code itself, only against the base.
- **(b) Production path? Yes.** Every test drives `autobook.cli.main` for `trial mine` and
  `rules accept`, the real `rules.load` and `rules.classify`, the real hand-back check, the
  real SQLite store with its real triggers, and the real `renameat2`.
  - Fault injection patches a seam and then lets production code run unchanged:
    - `rule_candidates._read_through` wraps the real read and performs an editor's save
      at the chosen moment;
    - `rules._rules`, as in v1;
    - `os.fsync` raises EIO;
    - `rule_candidates._exchange` raises EINVAL, to simulate a file system without the
      call;
    - `staging._BUSY_SECONDS` and `Store.record_acceptance`.
- **(c) Fixture includes the fault? Yes.**
  - The editor's saves really happen on disk: in place (same inode), by rename, and by
    rename to a 0644 file with identical bytes.
  - A second connection really holds `BEGIN IMMEDIATE`.
  - Corrections are really written, withdrawn (`human_correction = NULL`, as `decide`
    does) and written again through SQL on the real schema, so the triggers fire as they
    would for `decide`.
  - The ledger fixture really includes a file (`include "…"`), and the refusals are
    checked on it.
  - Staging rows are still seeded with SQL, as the brief says, because no command writes
    `method = 'rule'` yet. So the path from `decide` to the trigger is not exercised end
    to end, only the same UPDATE shapes that `decide` issues (`decide.py:379`, `:388`,
    `:393`, base).
