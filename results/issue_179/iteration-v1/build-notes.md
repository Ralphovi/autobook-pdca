# Build notes: issue 179, `trial mine`, the candidate file and `rules accept`

Base: the folded wave base `pdca-integration/main-rd25cefd884af` @ `2ec2ca9`. In the tables,
"base" lines are on that commit and "new" lines are in the patched tree.

## For sign-off (read these first)

1. **Thresholds (human-only per AGENTS.md).** One correction makes a mined rule stale.
   `auto = true` needs held-out rows >= `--min-held-out` and at least 1, and
   precision >= `--min-precision`. Both bounds are inclusive and compared as exact fractions.
   Neither bar has a default.
2. **Writer-rule exception** (decided at Plan). AGENTS.md is amended. The PR body must state it.
3. **0005 §4.2 deviation** (decided at Plan). The row is now `rules accept --from FILE`. The
   PR body must state it.
4. **"Restores `auto` from its new numbers" is only partly possible with an append-only file.**
   A re-acceptance appends nothing and cannot turn a file's `auto = false` into `true`
   (`classify`'s `not_auto` only takes away).
   - File `true`, weak new numbers: the rule is **held back** in staging.
   - File `false`, good new numbers: a note tells the user to edit the file.
5. **`trial mine` does not apply the rules file's `ambiguity_flags`.** Only
   `--ambiguity-flag` excludes tokens from mining, as the brief's option list says. The cascade
   still never pre-marks a flagged token, so this is noise in the candidate list, not an unsafe
   booking. Proposal 0004 says "never mined", so you may want the union as a follow-up.
6. **Stderr and ledger load errors.** `rules accept` loads the ledger for the `coa` as `decide`
   does. A broken ledger's load errors are passed on unchanged (`cli.py` `_read_ledger`, base
   `:204-234`) and can name accounts. Criterion (6) holds for everything the new code writes.

## What the patch does, with citations

| Change | Where |
|---|---|
| Staging v3: tables `rule_acceptances` and `candidate_rejections`; additive upgrade of v1 and v2 | `staging.py` base `:69`, `:197`, `:442-467`; new `:210-230`, `:531-547` |
| `StoreBusyError`, so that a held store gives exit 4 and not exit 2 | `staging.py` base `:215`, `:491-493`, `:460-463` |
| `open_readonly` (`mode=ro`, same privacy check). `open_current` now also accepts v2, or `decide` would refuse every existing store after the version bump | `staging.py` base `:393-430` |
| Read and record methods, and the correction count | `staging.py` base `:653` (new block before `_statements`) |
| New module: ID, staleness, renderer, strict parser, plan, append, record | `pipeline/rule_candidates.py` (new): `candidate_id` `:161`, `stale_rules` `:191`, `rules_not_auto` `:215`, `render_candidate_file` `:388`, `parse_candidate_file` `:611`, `plan_acceptance` `:679`, `append_rules` `:791` |
| `trial mine` | `trial.py` base `:854-885` (`add_mine_arguments` reuses the backtest options), `:1027` (`write_text` on `_ReportFile`), `:1149` (`_run_mine`), `:1163-1199` (dispatch and refusals) |
| `rules accept` and the `mine` subparser | `cli.py` base `:101-189`, `:517` (new block), `:773-783` |
| `RulesError`, `StoreError` and exit codes 4 and 5 | `cli.py` base `:58-75` |
| `RulePattern.text`, to compare a file's rule with a candidate | `rule_pattern.py` base `:167` |
| `handback.RefusedError.reason`, so the message says "candidate file" | `handback.py` base `:51` |
| Docs | ch.5 base `:946`, `:1052` (new subsection), `:1471`, `:1745-1765`, `:1952-1975`; ch.6 `:614`; ch.9 `:45`; 0005 `:257`; AGENTS.md `:206-212` |
| Existing tests updated for schema v3 and the new module | `test_staging.py`, `test_admission.py` `:2618-2633`, `test_skeleton.py` `:33` |

`rules.py` (#42) and `mining.py` are unchanged.

## Choices the brief left open

- **Line format.** The brief's seven columns are followed by `source sign mined offer`.
  - A mined rule needs `source` and `sign`, and the accept command has no corpus to get them
    from. They are also what a human needs to judge the rule.
  - `mined` (the mined destination) lets the ID still be verified when `target` is typed over.
  - `offer` is `new`, `stale:N` or `held:N`.
  - The alternative was for `trial mine` to record the offered candidates in staging, which the
    brief forbids ("never writes ... staging").
- **An edited target that is open** is accepted with `auto = false` and no `held_out`, because
  the score did not measure it.
- **Replaying an old file.** A `new` line whose rule is already in the file changes nothing.
  Otherwise the first candidate file, run again, would re-bless a stale rule the user never saw
  flagged.
- **A `stale:N` line when the rule was corrected again** since the file was written is refused
  (exit 5), so those later corrections cannot be absorbed unseen.
- **A stale rule whose file entry was edited, or that is no longer mined,** gets only a comment
  and no line, so unmeasured numbers never restore it.
- **A first acceptance with `auto = false` adds no staging veto.** A later hand edit to `true`
  is honoured. My first draft stored the veto and would have silently overridden the user's edit.
- **`--out` is refused** if it is the ledger main or owned file, the rules file or the staging
  store. Files the ledger includes are not known without loading it.

## Ruled out

- **Rewriting the rule's `auto` on re-acceptance.** It needs an in-place edit of the user's
  TOML: find the `[[rule]]` span, patch or add the `auto =` line, and do a compare-and-replace
  instead of one `O_APPEND`. My estimate is 60-100 lines plus a TOML span scanner, and it
  breaks "keeping the user's file as written" and criterion (5)'s byte-identity.
- **Verifying through a temporary file and `rules.load`.** I call the loader's own
  `_parse` and `_rules` on the bytes instead (the same code as `rules.py:272-273`), so no file
  is created in the config directory.

## Known limits

- **No production caller of `rules_not_auto` yet**, because `propose` does not call the cascade
  (#42). Whoever wires it must pass `rules_not_auto(loaded, store)`.
- **Count-based staleness:**
  - A withdrawn correction plus a new one leaves the count unchanged.
  - When #214 removes completed rows, the count drops. This is marked `# deferred: #214` in
    `staging.rule_corrections`; **please confirm #214 should carry it**.
  - Where several rules agree on a row, `proposals.rule_id` names only the first, so only it
    collects the correction.
- **No file lock.** An editor saving *in place* between the final read and the write could
  interleave with the append. An atomic-rename save in that window is detected (the path no
  longer names the written inode) and nothing is recorded.
- **Tested on Python 3.14 only** (the local interpreter). CI runs 3.11-3.13. The new
  `sqlite_errorcode` needs 3.11 or later, which is the project's floor.
- **Testenv leg not run** (no `live_paperless` test touched, no dependency change).

## Test evidence

- `./engine/nox.sh gate` in the worktree: all sessions succeed (fmt, lint, types, 2442 tests,
  licences, typos, docs).
- `engine/scripts/run-verify.sh`: green leg 431 passed; red leg 54 failed and 377 passed, with
  no collection or setup errors. All 50 cases in `test_rule_candidates.py` are among the 54.

- Commit hooks: gitleaks (with `--ignore-gitleaks-allow`) on all 15 changed and new files found
  nothing, and none matches the machine-local file pattern. The same checks were run by hand,
  not through `pre-commit`, because nothing is staged.

### Refuting my own test

- **(a) Genuine red?** Yes. `run-verify.sh` reverted the production hunks and re-ran: all 50 new
  cases failed. In a first run, 7 negative cases passed without the fix, because argparse also
  exits 2. They now assert the specific setting or refusal text, and fail red.
- **(b) Production path?** Yes. The tests drive `autobook.cli.main` for both commands, the real
  `rules.load`, `rules.classify`, `review_file.write_review_file`, the real hand-back check and
  a real SQLite store. Three tests patch a seam to inject a fault: `_BUSY_SECONDS`,
  `rules._rules` (edits the rules file between read and append) and `Store.record_acceptance`
  (fails after the append).
- **(c) Fixture includes the fault?** Yes.
  - The corpus has a disagreeing held-out row, an unproven group and a too-thin group.
  - A second `sqlite3` connection really holds `BEGIN IMMEDIATE`.
  - The rules file is really changed, both in place and by rename.
  - Corrections are really written to rows staged before acceptance.
  - Staging rows are seeded with SQL, as the brief says, because no command writes
    `method = 'rule'` yet. So the path from `decide` to `human_correction` on a rule row is
    **not** exercised end to end.
