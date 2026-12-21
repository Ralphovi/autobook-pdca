<!-- pdca:split-proposal v1 -->
# Split proposal — issue 179

<!-- Each child is a COMPLETE brief, not a sketch. A filled Slug alone makes `state.state`
     classify the materialised file as PLANNED, so `pdca flow` skips Plan and sends it
     straight to Do — a child missing `Repo + branch target` then builds successfully and
     has nowhere to publish. Fill every field. -->

<!-- Delimiters are HTML comments, not headings, DELIBERATELY: each child body is a full
     draft brief and may contain arbitrary headings and fenced code blocks, so anything
     that could also appear inside a child cannot be its boundary. `pdca split --accept`
     parses these markers; keep them exactly as written. -->

## Why this slice is oversized

#179 makes two separate promises, and the re-planned brief (2026-12-15) already labels them
A and B:

1. **Admission (A1–A6).** A mined rule reaches the user's rules file only through a human
   accept, and that accept is measured on a held-out period. This covers `autobook trial
   mine`, the candidate file and its strict parser, `rules accept` (an append inside one
   staging transaction), acceptance and rejection records in an additive staging v3, the
   AGENTS.md writer-rule amendment and the 0005 §4.2 row. It is complete without B: an
   accepted rule fires through `rules.classify` with `method = rule`, a rejected candidate
   is not offered again, and an unproven one gets `auto = false`. Each of these can be
   observed, tested and merged on its own.
2. **Suspension (B1–B3).** A mined rule that review keeps correcting loses `auto` without
   anyone editing the file. This covers a monotonic per-rule correction count, the stale-rule
   set passed to `classify(..., not_auto=…)`, the re-mining flag in `trial mine`, and the
   meaning of re-acceptance. It is a different defect ("a proven rule goes bad silently")
   with a different test, built on data A creates (acceptance records) and on writers
   (`decide`, `review-file`) that A does not touch.

The evidence is three Do rounds (`iteration-v1..v3/`). v3 came to 194 KB across 17 files and
reached sign-off with two NEEDS-HUMAN items. Both were on the B side: the T5 saved-offer
replay that recreated a deleted rule with `auto = true`, and the C3 question of who calls
the stale set. The A-side append and privacy findings have since been settled by the Plan
decisions in the brief. The size and the failures both point to the same seam.

**Seam considered and rejected:** splitting A again into "`trial mine` writes the candidate
file" and "`rules accept` parses it". The candidate file is one contract: the per-line check
value is computed by mine and verified by accept, and A2's rejection suppression lives in
mine but reads accept's records. Splitting there would put one contract across two PRs.
Neither half would deliver the issue's outcome alone, and the result would be three
children stacked serially, adding a full cycle for no parallelism. If child-1 trips the size
guard again, this is the fallback seam, in that order (mine first, then accept, which
depends on it).

**Decided with the human (2026-12-15): option (a), the narrow reading.** It affects child-2's success criterion. B3
says re-acceptance "restores `auto` from the new numbers (including from `auto = false`)".
On the base, `rules.load` refuses a duplicate id (`rules.py:332`), and `not_auto` can only
*lower* `auto` (`_auto`, `rules.py:688-689`). The brief also decided "append, not rewrite".
Together, these leave no mechanism that raises a rule written with `auto = false` to `true`.
Child-2's brief therefore states B3 narrowly: re-acceptance lifts a *staleness suspension*,
and a rule whose file line says `auto = false` stays false until the user edits it. The
alternative is to have A always write `auto = true` and hold unproven rules down through
staging. That would change A4 and the meaning of the file. The human chose (a): the file's `auto`
is the user's, staging only ever lowers it, and this supersedes v1 sign-off item 2.

## Wave sketch

- **Wave 1: child-1** (admission) on its own.
- **Wave 2: child-2** (staleness), built on the integration branch after child-1 is folded.

These cannot share a wave. child-2 is meaningless without child-1's output:
- Staleness is counted from the **acceptance record** that `rules accept` writes. B1's "a
  mined rule with no acceptance record is stale" only makes sense once that record exists.
- B3 extends `trial mine` (the re-mining flag) and the accept path (re-acceptance), both of
  which child-1 creates.
- Both children edit `src/autobook/pipeline/trial.py`, the new
  `src/autobook/pipeline/rule_candidates.py`, `src/autobook/staging.py` (the schema version)
  and the ch.5 docs.

The `Depends on: child-1` edge already keeps them in separate waves, so no `Conflicts with`
is declared; it would add nothing.

There is no parallelism to gain here, and that is expected: this is a stacked split. The
gain is that each cycle is about half the size of v3, and the B-side semantics that failed
v3 get a cycle and a review of their own.

External ordering, outside the ordering fields because those name siblings only: child-1
builds on #195's hand-back check (`pipeline/handback.py`, COMPLETE, PR #241 open), which is
already folded on the integration base `pdca-integration/main-rd25cefd884af`. #42, #32, #194
and #178 are merged on `main`.

<!-- pdca:child child-1 -->
- **Slug:** rule-candidates-mine-accept
- **Defect / goal:** Mined rules (#178's `mining.mine`) have no route into the user's rules file. There is no `autobook trial mine` and no `autobook rules accept`, so a candidate can only be adopted by hand-copying, with no held-out measurement, no record of the decision and no `created-by = "mined"` provenance. Goal: a mined rule reaches the rules file **only** through a human accept of a candidate measured on a held-out period, and a rejected candidate is not offered again unless its numbers change. Design: proposal 0004 §4 (candidate file, `auto` default, privacy), §5 R2, graduation criterion 2; proposal 0005 §4.2 (`autobook trial mine`). Where they conflict, 0005 wins over 0004, and both win over this brief.
- **Success criterion:** In `tests/test_rule_candidates.py`, on synthetic corpora, coa contracts, rules files and staging stores in `tmp_path`:
  - **A1 Round-trip.** `autobook trial mine --out FILE` writes a candidate file (mode `0600`) with one line per candidate: id, status, tier, match, target, held-out coverage and precision. Every disagreeing held-out row appears as a comment line under its candidate. Marking one `a` and running `autobook rules accept --from FILE` appends exactly one rule to the rules file. #42's `rules.load` loads it unchanged, with `created-by = "mined"`, `mined_cutoff` and `held_out`. A synthetic row it matches is classified by `rules.classify` with `method = rule` and that `rule_id`, and #32's renderer shows it as `rule <rule_id>`.
  - **A2 Rejection.** `x` records the rejection in staging. A second `trial mine` with equal held-out numbers does not offer the candidate; one whose coverage or correct count differs offers it again. An already-accepted candidate is not offered again either.
  - **A3 Strict, all or nothing.** Each of the following aborts the whole file with exit 5 and the line number, leaves the rules file **byte-identical** and records nothing: an unknown id, a bad status character, a duplicated id, an edited target that is not an open account of `--coa`, or an edited score, cutoff or header bar (caught by a per-line check value over the measured fields and the header's bars). #195's hand-back check refuses a group-readable candidate file the same way.
  - **A4 Unproven ⇒ `auto = false`.** A candidate with no held-out rows, or below either bar, is accepted with `auto = false`. One meeting both bars gets `auto = true`.
  - **A5 Privacy.** Nothing either command writes to standard error contains a token, memo, creditor ID or account. `trial mine` writes no standard output.
  - **A6 Concurrency.** A second `rules accept` while the first holds the staging transaction is refused (exit 4, nothing appended or recorded). A rules file changed between read and append is refused the same way and stays byte-identical. Exit code 4 is 0005 §4.3's "another run holds the lock / a file changed during the run" (`0005-beancount-ledger.md:288`). `cli.py:52-78` has no constant for it yet, so this child adds one beside `_EXIT_REVIEW_FILE`.
- **Falsifiability:** RED on the host by C4-verify (pytest on `tests/test_rule_candidates.py`, synthetic data, no container), which reverts the production hunks and keeps the test. Reverted, `trial mine` and `rules accept` are not subcommands: argparse exits 2, which the test asserts against 0. New names are imported **inside test bodies** only, because a module-level or fixture import is a collection/setup error, not red. Fixtures write rules files as literal TOML and seed staging with `sqlite3` on the base v2 schema.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Reproduction:** n/a, new functionality. Today `autobook trial mine …` and `autobook rules accept …` exit 2 (unknown subcommand) on the integration base.
- **Scope (one logical fix) / out of scope:** `trial mine` (arguments mirror `trial backtest`; `--out` behaves exactly as `_check_out`/`_ReportFile`; `--min-precision` and `--min-held-out` required, no default in code, out-of-range values exit 2). The candidate-file writer and its strict parser, including the per-line check value. `rules accept --from FILE --coa FILE` (mirrors `decide`: `--check`, `--config`, exit 5 on a bad file, #195's `handback.check`/`handback.read` instead of a plain open). One `O_APPEND` write inside one `Store.transaction`, on a descriptor whose mode and owner are checked with `fstat` and whose content hash is re-checked just before the write. An additive staging v3 holding acceptance records (rule id, held-out numbers, bars, `mined_cutoff`, an acceptance sequence/time) and rejection records (candidate id, coverage, correct count). The AGENTS.md writer-rule amendment naming `rules accept`. The 0005 §4.2 row amended to `rules accept --from FILE`. ch.5 docs for both commands. / Out of scope: everything about staleness (correction counting, the stale set, `not_auto` wiring, re-mining flags, re-acceptance of an existing rule; that is child-2). LLM-drafted candidates (#45). `kind: trade` candidates (#127). The GTK rule builder (#12). `rules cluster|test`. Wiring the cascade into `propose` (#232). Refusing ledger-included output paths (#110). Changing any threshold or algorithm in `mining.py`. Packs/export.
- **Writer rule (AGENTS.md `:198-212`; decided with the human 2026-12-10):** `rules accept` writes the rules file and staging before #38. It takes the same scoped exception as `review-file` and `decide`: one `Store.transaction` (`BEGIN IMMEDIATE`) from before its first staging read to one commit, with the rules-file append inside it. The PR amends the AGENTS.md sentence to name `rules accept`.
- **Decided at Plan (2026-12-15):** No ledger load and no ledger-path refusal: targets are checked against `--coa FILE` only, so no plugin output reaches standard error. Append, not rewrite: the user's bytes are never re-serialised, renamed or exchanged. Bars are written in the candidate-file header, bound by the check value, and stored in the acceptance record. **Decided with the human (2026-12-15, option a):** A4 stands as written: the rule's file line carries `auto`, and nothing in Autobook ever raises it (staging only lowers it, child-2). This supersedes v1 sign-off item 2.
- **Citations expected:** `path:line` on the folded integration base. Mining: `mining.mine` `src/autobook/pipeline/mining.py:552`, `default_cutoff` `:542`, `Candidate` `:331`, `mining_rows` `:232`. Trial shape: `add_backtest_arguments` `src/autobook/pipeline/trial.py:854`, `_ReportFile` `:1005`, `_check_out` `:1046`, `_read_coa` `:1082`; subparser wiring `src/autobook/cli.py:176-188`. Accept shape: `decide` subparser `cli.py:156-175`, `_decide` `cli.py:447-482`, `_EXIT_REVIEW_FILE` `cli.py:70`. Strictness: `_check_status` `src/autobook/pipeline/review_parser.py:306`, `ReviewFileError` `:110`. Rules: `rules.load` `src/autobook/pipeline/rules.py:258`, mined-rule fields `:39-45`, `classify` `:609-623`. Staging: `Store.transaction` `src/autobook/staging.py:488`, v1→v2 upgrade and `_check_schema` `:418-457`, `SCHEMA_VERSION` `:69`.
- **Ordering note:** Builds on #195 (COMPLETE, PR #241 open), folded on the integration base. #42, #32, #194 and #178 are merged on `main`. child-2 builds on this child's accepted result.
- **Prior art:** `iteration-v1..v3/` of parent bundle 179 (unpublished). The v2 test file at `results/issue_179/test_rule_candidates.py` covers much of A1–A6 and may be mined for fixtures, but it predates the 2026-12-15 decisions (no ledger, append-only, required bars). Drop its staleness cases.
- **Surfaces:** data
- **External dependencies:** none
- **Test file:** `tests/test_rule_candidates.py` (new)
- **Difficulty:** high
- **Disposition hint:** likely-fix
<!-- pdca:end child-1 -->

<!-- pdca:child child-2 -->
- **Slug:** mined-rule-staleness
- **Defect / goal:** Once child-1 lands, an accepted mined rule keeps `auto = true` however often review corrects it. Nothing counts corrections against a `rule_id`, so a rule that has gone bad keeps pre-marking rows until someone edits the rules file by hand. Goal: a mined rule that review corrects loses `auto` **without anyone editing the file**, `trial mine` flags it for re-acceptance, and re-acceptance lifts the suspension. Design: proposal 0004 §4 (staleness), §5 R2, graduation criterion 4.
- **Success criterion:** In `tests/test_rule_staleness.py`, on synthetic rules files and staging stores in `tmp_path`:
  - **B1 Staleness (count, not date).** A correction (`method = 'rule'`, that `rule_id`, `human_correction` set) recorded after acceptance makes the rule stale, including on a row staged before acceptance. One recorded before acceptance does not. Withdrawing a correction never lowers the count, so a later correction still counts. A mined rule (`created-by = "mined"`) with no acceptance record is stale. One correction suspends: `auto` drops after the first correction beyond the recorded count.
  - **B2 Effect.** The stale-rule set, returned by a library function and passed as `rules.classify(..., not_auto=…)`, makes the row not pre-markable, while the rules file stays byte-identical.
  - **B3 Re-mining.** The next `trial mine` flags a stale rule for re-acceptance. Re-accepting records a new correction count baseline, which lifts the suspension when the new held-out numbers meet both bars and keeps it when they do not. A saved offer older than the current acceptance, or for a rule the user has deleted from the file, never lifts the suspension and never re-appends the rule (the v3 T5 finding: a `stale:1` offer replayed after deletion and a second correction must not recreate the rule with `auto = true` or mark both corrections as seen). **Decided with the human (2026-12-15, option a):** re-acceptance never raises a rule whose file line says `auto = false` (`rules.load` refuses duplicate ids, `rules.py:332`; `not_auto` only lowers, `rules.py:688-689`; the rules file is append-only). When such a rule's new numbers meet both bars, `rules accept` writes a note to standard error that its `auto` may now be set by hand, naming the rule id only (no token, memo, creditor ID or account); a test asserts the note and that the rules file stays byte-identical. This supersedes v1 sign-off item 2.
- **Falsifiability:** RED on the host by C4-verify (pytest on `tests/test_rule_staleness.py`, synthetic data, no container), which reverts this child's production hunks and keeps the test. Reverted, the staleness function does not exist (imported inside test bodies only, so the failure is red, not a collection error), corrections are not counted, and `trial mine`'s output carries no re-acceptance flag. Fixtures seed staging with `sqlite3` (`method`, `rule_id`, `human_correction`), since no command writes `method = 'rule'` yet, and write rules files as literal TOML.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Reproduction:** n/a, new functionality. On child-1's result: accept a proven candidate, record a `human_correction` on a `method = 'rule'` row with its `rule_id`, and `classify` still returns the row pre-markable.
- **Scope (one logical fix) / out of scope:** A monotonic per-rule correction count, incremented where corrections are written (the staging update path, `staging.py:833`, reached from `decide.py` and `review-file`) so that withdrawing a correction does not decrement it, in an additive schema step on top of child-1's v3 (or folded into v3 if child-1 is not yet released; decide at Plan). A correction-count baseline stored with each acceptance. The library function returning the stale-rule set for `not_auto`. The re-mining flag in `trial mine`'s candidate file. Re-acceptance through `rules accept` of an already-present rule (records a new baseline, never appends a second rule with the same id). ch.5 docs. / Out of scope: everything child-1 owns (the candidate-file format beyond the stale flag, admission, rejection records, the append mechanism). Wiring the stale set into `propose` (#232, decided with the human 2026-12-15: B exposes the function, #232 passes it). Changing the suspension threshold (one correction suspends; revisited on shadow evidence, #10). Rewriting or editing the rules file in any way. Re-mining on a schedule.
- **Writer rule:** Counting a correction happens inside the transaction that already writes it (`decide`/`review-file`'s scoped exception, AGENTS.md `:198-212`), so no new writer is introduced. Re-acceptance stays inside child-1's `rules accept` transaction.
- **Citations expected:** `path:line` on the integration branch with child-1 folded. Staging: `Store.transaction` `src/autobook/staging.py:488`, the proposals update `:833`, `human_correction` column `:156`, `SCHEMA_VERSION` `:69`, `_check_schema` `:418-457`. Correction writers: `src/autobook/pipeline/decide.py:379-456`. Rules: `classify(..., not_auto=…)` `src/autobook/pipeline/rules.py:609-623`, `_auto` `:688-689`, duplicate-id refusal `:332`. Child-1's acceptance record, `trial mine` writer and `rules accept` path, cited on the folded base.
- **Ordering note:** Depends on child-1: it reads child-1's acceptance records, extends its `trial mine` and `rules accept`, and edits the same files. No production caller of the stale set exists until #232.
- **Prior art:** Parent bundle 179's `iteration-v3/` implemented a version of this. See `iteration-v3/check-review.md` T5 (saved-offer replay after deletion) and the stale-offer target-edit note (exit 5 telling the user to edit the rules file). The second note should be settled in this child's Plan: either refuse with a clear instruction or honour the edit with `auto = false`.
- **Surfaces:** data
- **External dependencies:** none
- **Test file:** `tests/test_rule_staleness.py` (new)
- **Difficulty:** medium
- **Depends on:** child-1
- **Disposition hint:** likely-fix
<!-- pdca:end child-2 -->
