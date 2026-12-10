## Summary
**User impact:** The backtest that decides whether Autobook's premise holds could
not tell how much of a bank history simple, exact rules would book on their own.
It measured only the fuzzy "similar past memo" guess, so the share it reported
for that guess was too high, and the maintainer had no way to see what is left
for it once rules have had their turn. On a closed standard error, a bad input
also crashed the backtest with a traceback instead of a clean refusal.

This PR makes the backtest mine rules from history at every month, report what
they decide as their own method, and report the similar-memo guess on the rows
the rules left. It also makes the backtest a command, `autobook trial backtest`.

Reported in [#178](https://github.com/Ralphovi/autobook/issues/178).

## Motivation
The first real-history report (#181) needs four numbers: the share of volume
mined rules decide, their held-out precision, and whether kNN beats token-Bayes
on what is left and can abstain reliably there. The design is proposal 0004
(§2, §3, §5 R1) as amended by proposal 0005. This PR builds the measuring part.

## What to look at
- The new `src/autobook/pipeline/mining.py`: how rule candidates are mined and
  scored on rows they never saw.
- The backtest report in `src/autobook/pipeline/trial.py`: new `rule` method,
  `residual` block, `transfers` and `creditor_id_refused` counts, report
  version 2.
- Try it: `autobook trial backtest --corpus corpus.json --coa coa.json --out
  report.json --max-distance X --min-margin Y [--clearing-account ACCOUNT]…
  [--ambiguity-flag WORD]…`. The report holds counts only. A bad option exits 2
  and names the field, never the value.
- Tests: `tests/test_mining.py` (synthetic data only).

## Root cause
The backtest had no rule tier, so the rules the design relies on were never
measured. Separately, `trial._fail` wrote to `sys.stderr` unguarded
(`src/autobook/pipeline/trial.py:715-717` on `main`), which raises when
standard error is closed, unlike `cli._fail` (`src/autobook/cli.py:138-143`).

## Fix
- `mining.mine` builds two kinds of candidate from rows before a cutoff:
  - creditor-ID rules, trusted only from a memo with exactly one `CRED+` tag
    before any purpose tag, so purpose text can remove an ID but never supply
    one;
  - merchant-pattern rules, anchored `^TOKEN(?!\w)`, seeded from a token whose
    own rows agree and which passes the kNN gates. Other merchants cannot veto
    a seed.
  Thresholds are proposal 0004's: at least 6 rows, 0.98 recency-weighted
  agreement, newest row agreeing.
- Rows with an ambiguity flag, transfers (a destination that is some corpus
  row's `source_account`) and clearing-account rows are never mined. Predictions
  for flagged tokens and clearing accounts count as abstentions everywhere kNN
  or token-Bayes is scored.
- Candidates are scored on held-out rows; one with none is `unproven`, with no
  precision. Fields holding tokens, IDs and accounts stay out of `repr`.
- `trial.backtest` gains required `coa` and optional `clearing_accounts` and
  `ambiguity_flags`. Transfers a rule decides count as errors and are reported;
  `methods.rule.transfers + residual.transfers == transfers`.
- `autobook trial backtest` is added (lazy import). Numeric options are parsed
  so a refusal names the field. `trial._fail` is guarded.
- `mine` has one extra optional keyword, `imported_accounts`, so the transfer
  set can be taken over the whole corpus while mining only history.
- `classifier.py` is unchanged. Docs (ch.5, ch.6, ch.9, README, module
  docstrings) and the threat model are updated.

## Verification
- **Claim:** The report has `rule`, `residual`, `transfers` and
  `creditor_id_refused`, at version 2, and no origin month sees its own rows.
- **Checked:** `src/autobook/pipeline/trial.py` (`_history` at `:192`, `:205`,
  `:337` on `main`) builds each origin's history; mining reuses it.
- **Test:** `tests/test_mining.py` report-shape and no-look-ahead tests.
- **Claim:** Held-out scoring is never circular; thresholds, the newest-row
  rule and `default_cutoff` behave as specified.
- **Checked:** `src/autobook/pipeline/classifier.py:412-420` on `main` for the
  recency weight the miner reuses.
- **Test:** `tests/test_mining.py` unproven, wholly-after-cutoff, joint tier-4,
  60-row newest-disagrees and `default_cutoff` tests.
- **Claim:** Flags, transfers and clearing accounts are never mined or credited;
  an unimported loan is mined.
- **Test:** `tests/test_mining.py` exclusion and abstention tests.
- **Claim:** A tier-4 rule needs only 6 rows of its own token, and matches
  tokens ending in punctuation.
- **Test:** `tests/test_mining.py` mixed-partition test, and `MUSTER GMBH.`,
  `SHOP*`, `ZETA`/`ZETAX` tests.
- **Claim:** The creditor ID is trusted only where the bank put it.
- **Checked:** `src/autobook/pipeline/profiles/sepa.toml:7-16`, `:27-45` on
  `main` for the tag set and line-break handling the extractor mirrors.
- **Test:** `tests/test_mining.py` trust-rule table and per-reason counts.
- **Claim:** Refusals exit 2, name the field, never the value, write no report,
  including with standard error closed.
- **Checked:** `src/autobook/cli.py:138-143` on `main` is the guard `trial._fail`
  now copies.
- **Test:** `tests/test_mining.py` command and closed-stderr tests. The
  closed-stderr test fails on `main` with `AttributeError`.
- The full gate (format, lint, strict types, tests, licences, typos, docs)
  passes. With the production changes reverted and the tests kept, 57 of 156
  tests fail; with them, all pass. Each new rule was also reverted on its own,
  and each reversion turned a test red.

For sign-off: the thresholds (6 rows, 0.98, 12-month cutoff) are proposal
0004's, not tuned. The `CRED+`-before-purpose ordering is an assumption about
bank exports, and `creditor_id_refused.after_purpose` shows whether it bites.

Fixes #178
