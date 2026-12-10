# Build notes — issue 178 / rule-mining-in-backtest (iteration v2)

Target: Ralphovi/autobook @ `main` = `fd84046`. Worktree: `$PDCA_WORKTREE`
(`autobook.pdca-wt`). Line numbers below: "base" means `fd84046`; anything else is
the patched tree.

## Starting point

I started from the v1 patch, which the brief allows. I applied it with
`git apply --exclude=src/autobook/pipeline/classifier.py`, which drops the
`KnnIndex.voters` hunk entirely as the brief requires. **`classifier.py` is not in this
patch** (`git diff --stat` lists 13 files and `classifier.py` is not among them). I then
reworked every item the brief says must not ship unchanged:

| v1 item (must not ship) | v2 change | where |
|---|---|---|
| tier-4 "every voter carries *t*" | a seed is checked on the token's **own rows** by exact token equality, plus (i) the query is accepted and (iii) its candidate is that destination. Other merchants count only through the gates. Only the public `KnnIndex.build`/`query` is used. | `mining.py:484-528` (the (ii) check is at `:507-511`, (i)/(iii) at `:519-521`) |
| `\b` anchor | `^` + `re.escape(t)` + `(?!\w)`, one helper used by both tier-4 patterns and flag carrying | `mining.py:226-233`, flags at `:266` |
| first `CRED+` anywhere | exactly one `CRED+`, standing before any `SVWZ+`/`ABWA+`/`ABWE+`; value up to the next tag of the full set; creditor-ID shape. The refusal reason (`multiple`/`after_purpose`/`malformed`) is returned too. | `mining.py:154-191` |
| transfer = destination under `assets`/`liabilities` root of the coa | transfer = destination ∈ {`source_account` of a corpus row}, taken over the **whole corpus** | `trial.py:497`; `mining.py:541-575` |
| transfer counting | top-level `transfers` counted on its own, plus `methods.rule.transfers` and `residual.transfers`. Rules are **not** exempted from transfers (`apply_candidates` has no transfer check), so a rule-decided transfer is scored as an error. | `trial.py:383-457` (`_Tally`), `:577-588` |
| flag scoring (residual only) | flagged-token kNN/token-Bayes predictions abstain **everywhere** they are scored (methods, residual, by_month, novel_sweep). Flagged residual rows stay in `residual.rows`, and `residual.flagged` counts them. | `trial.py:539-542` |
| v1 also applied clearing to `upper_bound` | reverted. `_leave_one_out` is byte-identical to base (`trial.py:601-620` vs base `:411-431`), as the brief says ("`upper_bound` … is unchanged for both"). | |

Kept from v1: the shared `add_backtest_arguments` helper (`trial.py:854`), the
`--max-distance`/`--min-margin` declarations with no `type=` (they were `type=float` at
base `trial.py:675-676`, and are now parsed with `_number` as `linkage` does, base
`:769`, `:858-859`; patched `trial.py:1089-1105`), the `_CoaFileError`/`_read_coa`
refusal, `_MINING` roots (`trial.py:946`), the lazy `trial` import in `cli.py`
(`cli.py:88-152`, `:613-625`), and v1's callers updated to pass `coa`
(`tests/test_backtest.py`, `tests/test_linkage.py` near base `:282`,
`tests/ledger/test_export.py`).

New in v2:
- `trial._fail` is guarded exactly as `cli._fail` (base `cli.py:138-143`): `trial.py:930-937`,
  replacing base `trial.py:715-717`.
- `creditor_id_refused` top-level counts (`trial.py:589`; `mining.creditor_id_refusal`,
  `mining.py:183-191`).
- The `_Tally` helper (`trial.py:383-457`). I extracted it because the new bookkeeping
  pushed `backtest` past ruff's PLR0915 (59 > 50 statements). It also makes the per-month
  and overall tallies one code path.

## One deliberate API extension — please weigh it at sign-off

The brief fixes `mine(rows, *, coa, cutoff, max_distance, min_margin,
clearing_accounts=(), ambiguity_flags=())`. I added one **optional keyword-only**
parameter, `imported_accounts: Collection[tuple[str, ...]] | None = None`
(`mining.py:550`). Its default is the `source_account` of every row passed.

Why: the brief requires two things at once:
1. The transfer set is taken "over the whole corpus, not per origin".
2. The backtest calls `mine` on `history` only, "never the month's rows" (citation a,
   criterion 2).

Deriving the set inside `mine` from the history alone would miss an account whose first
imported row appears later. A transfer to that account would then be mined as an
ordinary candidate in early origins. That would break the brief's claim that "every
rule-decided transfer is necessarily an error". It would also make the mining exclusion
disagree with the report's `transfers` count.

The alternatives I rejected:
- **Pass all rows to `mine` with `cutoff=start`.** This is correct, because mining only
  reads rows before the cutoff. But it contradicts the "history only" wording, and it
  scores every future row at every origin: about N·M/2 `apply_candidates` calls, roughly
  600k for 20k rows over 60 months, all wasted.
- **A private `_mine` that the backtest calls from `trial.py`.** This is a cross-module
  private call, and it hides the configuration that #179 will also need.

#179's own call (`mine(mining_rows(corpus), …)` over the whole corpus) needs no
argument. The signature #179 builds on is unchanged for every existing parameter.

Public helpers beyond the brief's list, all needed by the listed API or by the report:
`Exclusions`, `RuleSet`, `Decision` (the apply function's types),
`creditor_id_refusal`, `CreditorIdRefusal`, `CREDITOR_ID_REFUSALS`.

## Design points resolved in code

- **Tier-4 seed order.** I build the group (`_matching`, a bisect over the sorted tokens:
  every token that matches `^t(?!\w)` starts with `t`) **before** the kNN query, and skip
  the query when the group has fewer than 6 rows. `_verdict` would refuse such a group
  anyway, so the outcome is unchanged; it only saves queries. It also replaces an
  O(T²) regex scan per partition with O(T log T + matches).
- **Recency weight** = `0.5 ** (age_days / HALF_LIFE_DAYS)`, with ages to the cutoff, as
  in `KnnIndex._vote` (`classifier.py:412-420`, citation b). It has no `(1 - distance)`
  factor, because group membership is exact, not a distance.
- **Tag recognition** mirrors `profiles/sepa.toml:7-16`, `:27-45` (citation g): the full
  tag set, `[\r\n]*` between any two characters and before `+`, no word boundary in
  front. The memo is upper-cased first.
- **The `after_purpose` rule** compares the single `CRED+` position against the
  **first** `SVWZ+`/`ABWA+`/`ABWE+` anywhere in the memo.
- **`imported_accounts` validation**: each must be a tuple of str, otherwise
  `MiningError("imported_accounts[i]: …")`. The CLI cannot reach this, so it is not in
  `_MINING`'s roots.

## Running it

- Development passes used the instance venv's pytest under `timeout` (fast feedback).
  The red→green proof below ran through the project's runner.
- **Project gate**: `PDCA_WORKTREE=… ./engine/nox.sh gate` ran every session green:
  fmt, lint, types (mypy strict, 67 files), test-3.14 (1830 passed, 1 skipped,
  15 deselected), licences, typos, docs.
- **Formatter / commit hooks**: `./engine/nox.sh fmt -- --fix` ran ruff format and ruff
  check `--fix`. It reformatted 2 files and auto-removed one unused `noqa`. The final
  `fmt` and `lint` are clean, so the target's hooks should accept the patch as is.
- **C4-verify**: `PDCA_BUNDLE=results/issue_178 PDCA_WORKTREE=…
  ./engine/scripts/run-verify.sh` reported
  `PDCA-EVIDENCE: C4 PASS — red without the fix (57 of 156 failed), green with it`, exit 0.
  The worktree was restored byte-identical to `patch.diff` afterwards (checked with `cmp`).

## Refuting my own test (forced)

**(a) Genuine red? Yes.** With every production hunk reverted (run-verify.sh), 57 of 156
tests fail. That includes all 34 tests of `tests/test_mining.py`, each run, none a
collection error: the module reaches `autobook.pipeline.mining` only through
`importlib.import_module` inside test bodies (citation c). Reverting the whole patch is
coarse, so I also reverted **each v2 rule on its own** (one in-place mutation at a time,
`tests/test_mining.py` re-run, then restored). Every mutation went red:

| mutation | red tests |
|---|---|
| `(?!\w)` → v1 `\b` | the punctuation tests (MUSTER GMBH., SHOP*), joint tier-4 |
| v1 "first `CRED+` anywhere" | the trust-rule table, purpose-text mining, 2 report refusal counts |
| v1 coa-root transfer test | flag/transfer/clearing ×2, loan-is-mined |
| a tier-4 veto by any other token in the partition (v1's effect) | the 6-row-among-16-merchants test, joint tier-4 |
| unguarded `trial._fail` | the closed-stderr test |
| flag abstention only in the residual (v1) | the flagged-token abstention test |
| rules exempt from transfers | the rule-decided-transfer test |
| joint tier-4 credited to the first candidate only | the joint-coverage test |
| no newest-row rule | the 60-row newest-disagrees test |

**(b) Production path? Yes.**
- The tests call the production `mining.mine`, `mining.mining_rows`,
  `mining.creditor_id_refusal`, `mining.default_cutoff`, `trial.backtest`,
  `trial.main` and `autobook.cli.main`.
- They use the real normaliser, loaded from an empty user directory, so the
  built-in `default` profile applies.
- There is no mock and no re-implementation. The one oracle in a test is the
  recency-weight formula. It is used only to show that the fixture's agreement is still
  ≥ 0.98, so that the newest-row rule, not the agreement threshold, is what refuses
  that group.

**(c) Fixture includes the fault? Yes.**
- (6) puts 16 other merchants with 16 destinations into the same partition, so every
  query has ≥ 15 voters (the v1 failure).
- (7) uses tokens that really end in `.`/`*`. I checked that the default normaliser
  keeps them: `MUSTER GMBH.` → `MUSTER GMBH.`, `SHOP*` → `SHOP*`.
- (8) puts an adversarial `CRED+` inside `SVWZ+` text, and two `CRED+` tags in one memo.
- (9) uses a real imported account: a corpus row whose `source_account` is
  `ZWEITKONTO`.
- (4) uses an unimported loan under `liabilities`.
- The closed-stderr leg sets `sys.stderr = None` and asserts the **returned** 2, never
  a caught `SystemExit`.

## Criterion → test map (`tests/test_mining.py`)

1. Report shape: `:219` (version 2, rule strata and bands like knn, by_month rule
   counts), `:250` (residual counts only undecided rows; `flagged` counts the flagged
   residual row).
2. No look-ahead: `:278`, `:302`.
3. Held-out and thresholds:
   - unproven candidate: `:318`
   - a group wholly after the cutoff: `:334`
   - mining stops at the cutoff: `:362`
   - joint tier-4 counts for each: `:370`
   - 60-row newest disagrees, and the newest-date twins: `:394`
   - `default_cutoff` 2024-03-31 → 2023-03-31 and 2024-02-29 → 2023-02-28: `:426`
4. Never mined, never credited:
   - flag, transfer, clearing for both tiers: `:458`
   - the unimported loan is mined: `:478`
   - the exclusions: `:489`
   - clearing abstention in methods, residual, by_month and sweep: `:528`
   - flag abstention in the same places: `:542`
   - tier 1 still decides a flagged row: `:556`
5. Command: `:821` (exit 0; no memo, token, creditor ID, account, amount or day; same
   report via `python -m`); `:873` (each refusal exits 2, names its field, never the
   value, writes no report).
6. Mixed partition: `:588`.
7. Anchor: `:603` (parametrised over `MUSTER GMBH.` and `SHOP*`), `:616` (ZETA vs ZETAX
   and ZETA MARKT).
8. Creditor ID:
   - the trust-rule table, including the `C\nRED+` and break-before-`+` cases: `:634`
   - `mine` over purpose-text-only `CRED+` gives no tier-1 candidate: `:673`
   - one report count per refusal reason: `:711`
   - `repr` holds no ID, token or account part: `:723`
9. Transfers and closed stderr: `:746` (counted and scored as an error; invariant also
   checked on other reports through `transfers_add_up`), `:943`.

## For the human at sign-off (INTEGRATION §4 human-only items; not external dependencies)

- **Thresholds put into code**: `MIN_ROWS = 6`, `MIN_AGREEMENT = 0.98`
  (`mining.py:85-86`) and the 12-month default cutoff. These are proposal 0004 §2's
  values and were not tuned.
- **Synthetic creditor-ID-shaped values** in fixtures: `DE00ZZZ<11 digits>`
  (`tests/test_mining.py`, `creditor()`). All memos, merchants and accounts are invented.
- **The `CRED+` ordering assumption.** A bank's field 86 must put `CRED+` before
  `SVWZ+`/`ABWA+`/`ABWE+`. Nothing in this bundle proves that for every export. It fails
  safe: a refusal only sends a row to tier 4. `creditor_id_refused.after_purpose` in the
  #181 report shows whether the assumption bites on real history.
- **The `imported_accounts` keyword on `mine`** (above).
- **The copy of `tests/test_mining.py` in this bundle** (`tests/test_mining.py`) is
  byte-identical to the one in `patch.diff`.
- A stray empty directory, `.scratch/norm`, is left in the worktree from a normaliser
  probe. Git does not track empty directories, so it is not in the patch. I did not
  remove it: cleanup is the harness's.
