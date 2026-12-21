# #242: `trial mine` and `rules accept` (build notes)

Base: the worktree, HEAD `0760b63`. All `path:line` below are in that tree **with `patch.diff` applied**.

## State on the final tree
- `nox -s gate`: all sessions pass (2543 passed, 15 deselected).
- C4 (`engine/scripts/run-verify.sh`): green 446/446; red with production reverted, 67 failed of 446, no collection or setup errors.
- Target's pre-commit hooks (secret guard, gitleaks) pass on all 17 touched files.
- No external dependency was needed. Nothing was pushed and no PR was opened.

## Please decide or check at sign-off
1. **No rules file yet.** `trial mine` treats a missing *default* rules file as empty, but `rules accept` refuses with exit 2 and says to create one holding `version = 1`, mode 0600 (`src/autobook/pipeline/rule_candidates.py:451`). I did not auto-create it: a mistyped `--rules` would make a file that nothing loads.
2. **Edited target.** The rule gets `auto = false` and **no** `held_out`, because the score measured only the mined destination (`rule_candidates.py:488`). The staging acceptance record still holds the mined candidate's numbers. #243 reads that record, so check this is what it should see.
3. **`trial mine --out <the rules file>` would overwrite the rules file.** Not guarded: the brief says `--out` behaves exactly as the backtest's, which does not guard it either. #110 is about ledger-included paths, not this one.
4. **kill -9 between append and commit** leaves the rule in the file with no record. It is then not offered again, and `a` on it is refused. Documented in ch.5. Closing this needs #38's journal.
5. **An editor saving the rules file between the hash check and the write** (atomic rename) would lose the appended rule while staging records it. The window is a few syscalls wide and is not guarded.
6. `_check_targets` also refuses a target equal to the source account (`rule_candidates.py:433`). The brief does not ask for this; such a rule would book a line back to where it came from.
7. Choices the brief leaves open: `--min-held-out` must be at least 1 (0 is no bar); `--cutoff` is an optional addition (default: `mining.default_cutoff`); `--rules` is optional for `trial mine`; `rules accept` prints nothing on success and has no `--json`, like `decide`.

## What changed and why

**New `src/autobook/pipeline/rule_candidates.py`**: bars `:112-132`, candidate id `:135`, filtering `:163`, writer `:218`, strict parser `:289`/`:322`, accept `:379`, target check `:433`, rule text `:488`, append/take-back `:514-575`.
- The order in `accept` is what gives A3 and A7: parse, targets, rules-file clash, and only then open staging. A refused file therefore leaves a v2 store byte-identical.
- The rules snapshot is read before the lock and its hash is re-checked on the open descriptor just before the single `O_APPEND` write. A failed commit truncates the append, but only if the size is exactly before + written.
- The check value covers the header's cutoff and bars and every column except id, status and target. The id is verified by recomputing it.
- What `render` writes it first parses back, so `trial mine` cannot emit a file `rules accept` would reject for size or line length.

**`src/autobook/staging.py`**: `SCHEMA_VERSION = 3` `:75`; additive `_SCHEMA_3` `:207`; `open_as_is` `:404` (no schema change on open); `open_current` accepts v2 and v3 `:454`; `_upgrade` `:540` and `Store.upgrade` `:588` run inside the accept transaction; `rule_rejections` `:745`, `record_acceptance` `:962`, `record_rejection` `:981`.
- `open_store` could not be used for `accept`: it upgrades on open, so a refusal would have changed a v2 store (A7).

**`src/autobook/cli.py`**: `trial mine` subparser `:192-200`, `rules accept` parser `:204-232`, `_rules_accept` `:559-601` (mirrors `_decide`: `handback.check` first, exit 5 for the file, 2 for store or rules file), dispatch `:864-865`. A coa error names only the exception type, because a `ContractError` quotes the value it refuses.

**`src/autobook/pipeline/trial.py`**: `add_mine_arguments` `:899-919`; `_ReportFile` now writes bytes so both commands share it `:1045-1068`; rules ids and flags, rejections and `_run_mine` `:1145-1202`; dispatch and refusals `:1266-1273`. `"rows"` is added to `_MINING` `:978` so that "no rows to take a cutoff from" is located.

**Small changes**: `pipeline/rules.py:274-291` splits `load` into `read_content` + `loads` (accept needs the exact bytes) and `:240-241`, `:355` expose the flag words to mining. `pipeline/handback.py:55` keeps `reason`, so the refusal can say "candidate file". `pipeline/mining.py:9-11` is docstring only.

**Docs**: `AGENTS.md:206-216` (writer rule names `rules accept`), `docs/design/proposals/draft/0005-beancount-ledger.md:255-258` (§4.2 rows), ch.5 `05-building-block-view.md:1528-1591` and its module, schema and command tables, ch.6 `06-runtime-view.md:614-616`, ch.14 `14-threat-model.md:78`, `.oss-scanner/threat_model.md`.

**Existing tests I edited**, all because of the version bump or the new module: `tests/test_staging.py` (version 3, two new tables, unknown-version examples now 4), `tests/test_admission.py:2618-2633` (same), `tests/test_skeleton.py:34` (module listed as implemented). No assertion was dropped.

## Ruled out
- **Copying the review file's framing and column rules** instead of importing `review_parser._decode` and `review_file._UNSHOWABLE`/`_column`. A copy is about 35 lines that could drift (`_decode`, `review_parser.py:227-254`; `_shown` and `_column`, `review_file.py:451-458`, with `_UNSHOWABLE`). The import is 2 lines, but it uses private names across modules. Making them public would be a rename in two modules outside this scope. Say if you want that.
- **Rewriting the rules file (temp file + rename)**: excluded by the brief's "append, not rewrite".
- **Keeping `held_out` and `auto` on an edited target**: it would pre-mark a destination that was never measured.

## Refuting the test
**(a) Genuine red?** Yes. C4 reverted the production hunks and kept the tests: 67 failed, green with the fix. Of the cases in `tests/test_rule_candidates.py`, the only two that passed on the red leg are `test_decide_works_on_a_version_2_store_and_leaves_it_so[decide]` and `[decide --check]`, which the brief names as regression guards.

**(b) Production path?** Yes. Commands go through `autobook.cli.main`; the appended file is loaded with the real `rules.load`, classified with `rules.classify` and rendered with the review-file renderer. The busy-lock, changed-file and failed-commit cases use a real SQLite lock or patch one call in production code to inject the fault.

**(c) Fixture includes the fault?** Yes. The history has disagreeing held-out rows, an unproven candidate and a closed account; rules files include a clashing hand-written rule; staging is a real v2 database built from `staging._SCHEMA_1 + _SCHEMA_2`; unsafe modes are real `chmod`s. All data is invented.

The named test is in the worktree at `tests/test_rule_candidates.py` (also in `patch.diff`), with a copy beside these notes.
