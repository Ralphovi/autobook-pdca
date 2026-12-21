# Brief — issue 179 / rule-candidates-trial-mine

> The Plan artifact for Ralphovi/autobook#179 (build step 6d, milestone R2 of proposal 0004).
> **Re-planned 2026-12-15 after three Do rounds (`iteration-v1..v3/`) to be SPLIT** into two
> children (A, B below; B depends on A), as the v3 sign-off asked. The design is upstream:
> proposal 0004 §4 (candidate file, `auto` default, staleness, privacy), §5 R2, graduation
> criteria 2 and 4; proposal 0005 §4.2 (`autobook trial mine`). Where they conflict, 0005
> wins over 0004, and both win over this file. Do reads ONLY its child's brief, plus the peer
> callsites under *Citations expected*.

- **Slug:** rule-candidates-trial-mine
- **Goal:** Mined rules reach the user's rules file only through a human accept, measured on a held-out period (child A); a mined rule that review corrects loses `auto` without anyone editing the file (child B).
- **Success criterion:** On synthetic corpora, coa contracts, rules files and staging stores in `tmp_path`, the child test files show:
  - **A1 Round-trip.** `autobook trial mine` writes a candidate file (`--out FILE`, mode `0600`) with one line per candidate: id, status, tier, match, target, held-out coverage and precision; every disagreeing held-out row is a comment line under it. Marking one `a` and running `autobook rules accept --from FILE` appends exactly one rule to the rules file; #42's `rules.load` loads it unchanged, with `created-by = "mined"`, `mined_cutoff` and `held_out`. A synthetic row it matches is classified by `rules.classify` with `method = rule` and that `rule_id`, and #32's renderer shows it as `rule <rule_id>`.
  - **A2 Rejection.** `x` records the rejection in staging; a second `trial mine` with equal held-out numbers does not offer the candidate; one whose coverage or correct count differs offers it again. An already-accepted candidate is not offered again either.
  - **A3 Strict, all or nothing.** An unknown id, a bad status character, a duplicated id, an edited target that is not an open account of `--coa`, or an edited score / cutoff / header bar (a per-line check value over the measured fields and the header's bars) aborts the whole file: exit 5 with the line number, the rules file **byte-identical**, nothing recorded. #195's hand-back check refuses a group-readable candidate file the same way.
  - **A4 Unproven ⇒ `auto = false`.** A candidate with no held-out rows, or below either bar, is accepted with `auto = false`; one meeting both gets `auto = true`.
  - **A5 Privacy.** Nothing either command writes to standard error contains a token, memo, creditor ID or account; `trial mine` writes no standard output.
  - **A6 Concurrency.** A second `rules accept` while the first holds the staging transaction is refused (exit 4, nothing appended or recorded); a rules file changed between read and append is refused the same way, byte-identical. (Code 4 is 0005 §4.3's "another run holds the lock / a file changed during the run", `0005-beancount-ledger.md:288`; `cli.py:52-78` has no constant for it yet, so A adds one beside `_EXIT_REVIEW_FILE`.)
  - **B1 Staleness (count, not date).** A correction (`method = 'rule'`, that `rule_id`, `human_correction` set) recorded after acceptance makes the rule stale — including on a row staged before acceptance; one recorded before acceptance does not; withdrawing a correction never lowers the count (a later correction still counts). A mined rule with no acceptance record is stale.
  - **B2 Effect.** The stale-rule set, passed as `rules.classify(..., not_auto=…)`, makes the row not pre-markable while the rules file stays byte-identical.
  - **B3 Re-mining.** The next `trial mine` flags a stale rule for re-acceptance; re-accepting records a new count and lifts the suspension when the new numbers meet both bars. A rule whose file line says `auto = false` is never raised by Autobook (decided with the human 2026-12-15, option a; supersedes v1 sign-off item 2): `rules accept` only notes, by rule id, that it may now be set by hand. A saved offer older than the current acceptance, or for a rule the user deleted, never restores `auto = true` (the v3 T5 finding).
- **Falsifiability:** RED on the host by C4-verify (pytest on the child's test file, synthetic data, no container): it reverts the production hunks and keeps the test (`engine/scripts/run-verify.sh`, harness side). Reverted, `trial mine` / `rules accept` are not subcommands (argparse exit 2, asserted against 0) and the staleness function does not exist. New names are imported **inside test bodies** only (a module-level or fixture import is a collection/setup error, not red). Fixtures write rules files as literal TOML and seed staging with `sqlite3` on the base v2 schema (`method`, `rule_id`, `human_correction`), since no command writes `method = 'rule'` yet.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Depends on:** 195
- **Conflicts with:** none
- **Ordering note:** #42, #32, #194 and #178 are merged on `main` (PRs #202, #213, #225, #187). #195 (hand-back check, `pipeline/handback.py`) is COMPLETE, PR #241 open; it folds in on the integration base. Child B depends on child A (A owns the staging v3 table and the accept path B re-uses). No production caller of `rules.classify` exists until #232 (6g, `propose` classifies); B exposes the stale set as a library function #232 will pass as `not_auto` — decided with the human 2026-12-15.
- **Writer rule (AGENTS.md `:198-212`; decided with the human 2026-12-10):** `rules accept` writes the rules file and staging before #38. It takes the same scoped exception as `review-file` and `decide`: one `Store.transaction` (`BEGIN IMMEDIATE`) from before its first staging read to one commit; the rules-file append happens inside it. The PR amends the AGENTS.md sentence to name `rules accept`.
- **Decided at Plan (2026-12-15, with the split):**
  - **No ledger load, no ledger-path refusal.** `trial mine --out` behaves exactly as `trial backtest --out` (`_check_out`/`_ReportFile`). `rules accept` checks targets against `--coa FILE` (the exported contract, as `trial` reads it) and loads no ledger, so no plugin output reaches standard error. Refusing outputs inside the ledger's include graph is #110's (owned-file path handling), not this issue's. This supersedes v1 item 4 and v2 item 2.
  - **Append, not rewrite.** One `O_APPEND` write on a single descriptor whose mode/owner are checked with `fstat` and whose content hash is re-checked just before the write; the user's bytes are never re-serialised, renamed or exchanged (no RENAME_EXCHANGE, no swap-back).
  - **Bars.** `--min-precision` and `--min-held-out` are required on `trial mine`, with no default in code (AGENTS.md: thresholds from evidence); out-of-range values (precision outside (0, 1], held-out < 1) are usage errors (exit 2). The bars are written in the candidate-file header, bound by the per-line check value, and stored in the acceptance record.
  - **One correction suspends** (`auto` drops after the first correction beyond the recorded count). Revisited on shadow evidence (#10).
- **Surfaces:** data
- **Scope:** A — `trial mine`, the candidate file and its strict parser, `rules accept` (append; record acceptances and rejections in an additive staging v3), AGENTS.md writer-rule amendment, 0005 §4.2 row amended to `rules accept --from FILE`, ch.5 docs. B — the monotonic per-rule correction count, the stale-rule set for `not_auto`, the re-mining flag in `trial mine`, re-acceptance semantics, ch.5 docs. / out of scope: LLM-drafted candidates (#45); `kind: trade` candidates (#127); the GTK rule builder (#12); `rules cluster|test`; wiring the cascade into `propose` (#232); refusing ledger-included output paths (#110); changing any threshold or algorithm in `mining.py`; packs/export; re-mining on a schedule.
- **Difficulty:** high
- **External dependencies:** none
- **Test file:** child A: `tests/test_rule_candidates.py` (new); child B: `tests/test_rule_staleness.py` (new).
- **Citations expected:** path:line on the folded base. Peer callsites:
  - Mining: `mining.mine` `src/autobook/pipeline/mining.py:552`, `default_cutoff` `:542`, `Candidate` `:331`, `mining_rows` `:232`.
  - Trial shape: `add_backtest_arguments` `src/autobook/pipeline/trial.py:854`, `_ReportFile` `:1005`, `_check_out` `:1046`, `_read_coa` `:1082`; subparser wiring `src/autobook/cli.py:176-188`.
  - Accept command shape: mirror `decide` — subparser `cli.py:156-175`, `_decide` `cli.py:447-482` (exit 5 `_EXIT_REVIEW_FILE` `cli.py:70`, `--check`, `--config`), with #195's `handback.check`/`handback.read` (on the folded base) in place of the plain open.
  - Strictness: `review_parser` `_check_status` `src/autobook/pipeline/review_parser.py:306`, `ReviewFileError` `:110` (line-numbered, quote-nothing errors).
  - Rules: `rules.load` `src/autobook/pipeline/rules.py:258`, mined-rule fields `:39-45`, `classify(..., not_auto=…)` `:609-623`.
  - Staging: `Store.transaction` `src/autobook/staging.py:488`, the v1→v2 upgrade and `_check_schema` `:418-457`, `SCHEMA_VERSION` `:69`.
- **Prior-art check (triage cycles):** Searched by path (`trial.py`, `mining.py`, `rules.py`, `staging.py`, `cli.py`) in merged history and PRs: #187 (#178, mining + backtest), #202 (#42, rules file + `not_auto`), #213 (#32), #225 (#194), open #241 (#195). No PR, open or closed, implements `trial mine`, a candidate file or `rules accept`; the three unpublished attempts are `iteration-v1..v3/` of this bundle (v3: 194 KB / 17 files — the reason for the split; carry its T5 replay finding into B, its A-side append/privacy findings are removed by the decisions above).
- **Disposition hint:** likely-fix

## STOP discipline

Draft only until Check sign-off. Pushing to a feature/draft branch and opening a
draft PR MAY happen during the cycle (useful for CI feedback). The PR MUST NOT be
marked ready before sign-off accepts.
