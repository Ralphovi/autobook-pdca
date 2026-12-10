# Build notes — issue 178 (rule mining in the backtest, R1)

Paths are on `main` at fd84046, in the per-cycle worktree. Withheld from the reviewer.

## What I built

| Change | Where |
|---|---|
| Mining library: `MiningRow`, `mining_rows`, `mine`, `default_cutoff`, `Candidate`, `Exclusions`, `RuleSet` / `apply_candidates`, `Decision`, `MiningError`, `MIN_ROWS = 6`, `MIN_AGREEMENT = 0.98` | new `src/autobook/pipeline/mining.py` |
| `KnnIndex.voters` (read-only). `query` and `voters` share `_check_key` and `_neighbours` | `classifier.py` `voters` / `_check_key` / `_neighbours`, called from `query` |
| Backtest: `coa`, `clearing_accounts`, `ambiguity_flags`; method `rule`; `residual` block; `REPORT_VERSION = 2` | `trial.py` `backtest`, `_rule_outcome`, `_abstained`, `_knn_outcome`, `_bayes_outcome`, `_leave_one_out` |
| One shared option helper for both entry points | `trial.add_backtest_arguments`, `trial._run_backtest`, `trial.run` |
| `autobook trial backtest` | `cli.py` `_parser`, `main` |
| Docs | ch.5 §5.2 and §5.5, ch.6 §6.6, ch.9 order 3, README status, module docstrings |
| Tests | new `tests/test_mining.py`; callers updated in `tests/test_backtest.py`, `tests/test_linkage.py`, `tests/ledger/test_export.py`, `tests/test_skeleton.py` |

## Decisions and the reasons

- **Peer (a), the history.** `_history(rows, month)` still builds the kNN and token-Bayes
  history. The mining rows come from a new `_start(month)`, which both use, so there is one
  definition of "before the month" (`trial.py` `_start`). `mine` also filters
  `post_date < cutoff` itself, so there are two independent fences. Mutation checks below.
- **Peer (b), recency weights.** `0.5 ** (age_days / HALF_LIFE_DAYS)`, as `KnnIndex._vote`
  computes them (`classifier.py:418`). `mining._verdict` measures age to the cutoff, with
  `max(0, …)`.
- **Peer (c), imports in test bodies.** `tests/test_mining.py` imports `mining` and `trial`
  only through `importlib.import_module` inside test bodies, via the `mining()` and `trial()`
  helpers. `cli`, `classifier` and `contracts` already exist and are imported at module scope.
- **Peer (d), numeric options.** `--max-distance` / `--min-margin` lose `type=float` and go
  through `_number` in `_run_backtest`, as `_run_linkage` does. New refusals go through
  `_refused` with a `_MINING` root set (`clearing_accounts`, `ambiguity_flags`, `corpus`).
  A coa file refusal has root `coa`. I added `_CoaFileError` so a bad coa file is not
  reported as a bad corpus.
- **Peer (e), voters.** `query` and `voters` call the same `_check_key` and `_neighbours`.
  The check order is unchanged, `as_of` still sits between the key checks and the `exclude`
  check, so `tests/test_knn.py` passes unchanged.
- **Transfers use the coa root, not the path's first component.** `Exclusions` builds the
  transfer set from `CoaAccount.root` (`assets` / `liabilities`), since root names are
  configurable in the ledger.
- **A group's rows, not the neighbourhood's.** Tier 4 gates on the neighbourhood: both kNN
  gates, one destination, one token. The thresholds then apply to the group of all eligible
  non-creditor rows whose token matches `^TOKEN\b`, which can be wider than the neighbourhood.
  Only a qualifying neighbourhood pays for the group scan.
- **`apply_candidates` is a function over a `RuleSet`.** The brief fixes "one function".
  A bare `Sequence[Candidate]` would rebuild the lookup tables per row, so `RuleSet` holds
  the prepared index and the exclusions, and the function holds the ordering. `Decision.deciding`
  holds positions in the `RuleSet`, so held-out scoring credits each deciding candidate
  without identity tricks.
- **`MiningRow.row` is also `repr=False`.** The brief asks only for `creditor_id`. `IndexRow`'s
  repr shows the token, so keeping `row` out too is the safer reading of the "personal data
  stays out of repr" convention.
- **Clearing accounts inside the kNN scoring.** `_knn_outcome` and `_bayes_outcome` take
  `clearing`. An outcome whose candidate or prediction is a clearing account is an abstention
  with `nearest_distance` / `margin` left unset, so the threshold sweep (which re-applies the
  gates to those) cannot accept it. The leave-one-out upper bound gets the same treatment
  ("everywhere it is scored"). Linkage is untouched: it keeps the default `clearing=()`.
- **Report extras.** `thresholds` gains `rule_min_rows` and `rule_min_agreement` so the report
  states the design values it was produced under. They are numbers, not data.

## Findings for the human (sign-off)

1. **A third existing caller of `backtest`.** The brief names `tests/test_backtest.py` and
   `tests/test_linkage.py:282`. `tests/ledger/test_export.py::test_the_exported_corpus_is_a_backtest_input`
   also runs `trial.main(["backtest", …])` and now needs `--coa`. I export the coa from the same
   synthetic ledger, which makes it a real end-to-end check of `export` → `trial backtest`.
2. **`tests/test_skeleton.py` `IMPLEMENTED`** needed `autobook.pipeline.mining` (every module in
   the package counts as a building block with a stub entry point unless listed).
3. **A lazy import in `cli.py`.** The first version imported `trial` at the top of `cli.py`, and
   `tests/ledger/test_export.py::test_with_standard_error_closed…[exported]` went red. With
   standard error closed, importing numpy leaves a library open at descriptor 2, and
   `_stdout_kept` takes that for standard error and points descriptor 1 at it. Evidence:
   `os.close(2); import numpy; os.readlink('/proc/self/fd/2')` gives `libffi.so.8.2.0`. Fix:
   `cli.main` imports `trial` only when the first argument is `trial`
   (`cli.py` `_parser(trial_options=…)` and the branch in `main`), so `export` and `propose`
   behave as before. The cost is that `autobook --help` shows `trial backtest` without its
   options; `autobook trial backtest --help` shows them. A reviewer may prefer making the
   classifier's sklearn/numpy import lazy instead. I did not, to keep `classifier.py` to the one
   read-only method the brief scopes.
4. **`_run` carries `# noqa: PLR0911, PLR0912`.** The extra `except` clauses for the coa and for
   `MiningError` pushed it over the branch limit. It was already `PLR0911` ("one per refusal").
5. **`tier 1` mines a creditor whose rows are not flagged; a flagged row can still be decided by
   it.** Flagged rows are not mined (any tier), but `apply_candidates` step 1 (tier 1) precedes
   the flag check (step 2), as 0005 §6 orders it. The test
   `test_a_creditor_rule_decides_a_flagged_row_and_leaves_the_residual` pins this.
6. **A token that ends in a non-word character cannot be mined.** The pattern is `^` + escape +
   `\b`, and `\b` after a non-word character needs a word character next, so the token does not
   match itself at the end of a string, the group is empty and no candidate is produced. That is
   the conservative direction (a missed rule, never a wrong one), and the pattern shape is the
   brief's. Whether to anchor differently is a design change for #179 / #42.
7. **Spaces inside a `CRED+` value are removed before the shape check**, as the brief says.
   So `CRED+<id> ALPHA STROM` with no following tag reads as one 28-character run and is accepted
   as the ID `<id>ALPHASTROM`. A memo with free text after the ID and no further tag is rare in
   real SEPA data, but it would yield a wrong creditor ID. I kept the brief's rule and did not
   add a test that claims otherwise.
8. **Thresholds (6 rows, 0.98, the 12-month default cutoff) are 0004's design values**, now in
   code (`mining.MIN_ROWS`, `MIN_AGREEMENT`, `_HELD_OUT_YEARS`). INTEGRATION §4: human at sign-off.
9. **Tier 4 cost.** One kNN query per distinct token per partition, per origin month, and one
   group scan per qualifying neighbourhood. Fine for the synthetic corpora here. #181 is a real
   history, so the human may want to time it; I did not optimise, because incremental re-mining
   across origins would change the "re-mine from `history` at every origin" contract.
10. **Not run here:** `typos` (not installed on this host), `nox -s gate` end to end, and the
    `applier` / `live_paperless` suites (they never run on the host). I ran ruff (`format --check`
    and `check`), mypy strict, and the host pytest suite (`-m "not applier and not live_paperless"`)
    using the `.nox/fmt` and `.nox/types` binaries of the main checkout. Results: 1817 passed,
    2 skipped.
11. I left a scratch directory `dbg178k09k/` (three small debug files) in the worktree from a debugging run; it
    is untracked and not in `patch.diff`. I did not remove it (no `rm`).

## Refutation, recorded

- **(a) Genuine red?** Yes. With the production code reverted (base `src/` on `PYTHONPATH`, my
  tests) all 24 tests in `tests/test_mining.py` fail: `trial.backtest` rejects `coa=`, the
  `mining` import raises inside the test body, `KnnIndex.voters` is missing, and
  `autobook trial` is `invalid choice`. The refusal legs of the command test assert that stderr
  names `clearing_accounts[0]` / `max_distance`; argparse's "invalid choice: 'trial'" names
  neither, so those legs are red for the right reason.
  Mutations on the real code, each caught by a named test:
  - `mine` reads `post_date <= cutoff` → `test_mining_sees_no_row_dated_on_or_after_the_cutoff`.
  - `held_out_precision` is 1.0 when unproven → `test_a_candidate_with_no_held_out_rows_is_unproven_…`.
  - The backtest and `mine` both stop filtering by date → 8 failures, including the origin-month
    leak tests and the held-out test.
  - The flagged residual row is not turned into an abstention →
    `test_a_flagged_residual_row_stays_in_the_residual_as_an_abstention`.
- **(b) Production path?** Yes. The tests call `trial.backtest`, `mining.mine`,
  `mining.mining_rows`, `KnnIndex.voters`, and `autobook.cli.main(["trial","backtest",…])`
  (plus `trial.main` for the `python -m` entry). No stand-in, no copy, no mock. The only
  monkeypatch-free seam is the synthetic corpus, in memory.
- **(c) Fixture includes the fault?** Yes, and each exclusion test carries a control. Every
  "no candidate" assertion is paired with the same rows mined without the flag / destination
  (`len(...) == 1`), so the exclusion is what removes it. The origin-month test uses a group of
  exactly 5 history rows plus the month's own rows (7 with them), and then shows the same rule
  deciding in the next month. The clearing test pins accepted counts on the plain run first
  (2 accepted, sweep > 0) before asserting 0 with the clearing account. The residual-flag test
  shows the overall `methods` unchanged between the plain and flagged runs.
  One weakness: a clearing account lies under `assets`, so the transfer rule also excludes it
  from mining (the brief says "excluded twice; harmless"). That test therefore cannot separate
  the two rules for mining. The kNN / token-Bayes clearing abstention tests do separate them,
  because there the transfer rule does not apply.

## Rejected alternatives

- **Add `creditor_id` to `CorpusRow`**: brief says a contract change needs a human.
- **Make sklearn / numpy imports lazy in `classifier.py`** to fix the stderr-closed problem:
  touches the module's import block and its type-check overrides; the cost is a ~6-line
  conditional in `cli.py` (`cli.py` `_parser`, `main`) instead.
- **Pass `Sequence[Candidate]` to `apply_candidates`**: each call would rebuild the creditor and
  pattern lookups, O(candidates) per row, for every held-out row and every backtest row.
  `RuleSet` costs about 25 lines and builds them once.
