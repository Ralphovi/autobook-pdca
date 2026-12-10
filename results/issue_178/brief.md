# Design proposal — issue 178 / rule-mining-in-backtest (iteration v2)

> The Plan artifact for Ralphovi/autobook#178 (build step 2g, milestone R1 of proposal
> 0004). The design itself is already written and merged upstream: proposal 0004
> (§2, §3, §5 R1) as amended by proposal 0005 (§6.1, §18.1, *Relation to the other
> proposals*). This file resolves what those documents leave open for implementation.
> Where they conflict, 0005 wins over 0004, and both win over this file. Do reads ONLY
> this file, plus the one other artifact named next.
>
> **v2 of this brief.** The v1 build (`iteration-v1/patch.diff`) passed every gate but
> was sent back to Plan at sign-off for four design gaps in the v1 brief, plus two
> implementation items. The human decided all of them in this Plan session
> (2026-12-09); see *What changed from v1*. The v1 patch still applies cleanly to
> `main` at `fd84046` (checked with `git apply --check`), so Do MAY open it and start
> from it, changing what this brief changes. This brief wins wherever the two differ.
> Do MUST NOT ship any of these from v1 unchanged: its tier-4 voter rule, its `\b`
> anchor, its first-`CRED+` extractor, its transfer test and counting, and its
> flag scoring. Do MUST drop v1's
> `src/autobook/pipeline/classifier.py` hunk (`KnnIndex.voters`) entirely, because
> v2 does not change `classifier.py`.

- **Slug:** rule-mining-in-backtest
- **Kind:** enhancement (design proposal)
- **Goal:** The rolling-origin backtest mines rule candidates from history at every origin month. It reports what they decide as method `rule`, with the same strata and bands as `knn`. It also reports `knn` and `token_bayes` on the **residual**, the rows `rule` did not decide. Every test-month transfer row is accounted for as either rule-decided or residual. Mining is a reusable library function with non-circular held-out scoring (#179 reuses it for `trial mine`). The backtest runs as `autobook trial backtest …`.
- **Success criterion:** On synthetic corpora, `tests/test_mining.py` shows all nine of the following.
  - (1) **Report shape.** `trial.backtest(...)` returns a report with `report_version == 2`. Its `methods.rule` has `strata` (`seen`/`novel`/`all`) and `bands` shaped like `methods.knn`. Its `residual.methods.knn` and `residual.methods.token_bayes` count only the rows `rule` did not decide, `residual.flagged` counts the residual rows whose token carries an ambiguity flag, and its `months.by_month[<m>]` carries `rule` counts.
  - (2) **No look-ahead.** A creditor-ID group that reaches 6 agreeing rows only when the origin month's own rows are counted does not decide any row of that month, so a rule mined at origin *m* never sees a row dated ≥ *m*.
  - (3) **Held-out scoring and thresholds.** The mining library function, given a cutoff, reports a candidate with no held-out rows as `unproven`, with no precision. A group whose rows all fall on or after the cutoff yields no candidate. A held-out row decided jointly by two agreeing tier-4 candidates counts once in **each** one's held-out coverage. A tier-1 group of at least 60 agreeing rows dated within 30 days of its newest row, whose recency-weighted agreement is therefore still ≥ 0.98, yields no candidate when its single newest row disagrees. It also yields none when two rows share the newest date and one of them disagrees. `default_cutoff` returns 2023-03-31 for rows whose newest is 2024-03-31, and 2023-02-28 for rows whose newest is 2024-02-29.
  - (4) **Never mined, never credited.** No ordinary candidate is produced for a token carrying an ambiguity flag, for a transfer destination (a destination that is the `source_account` of some corpus row, meaning an imported account), or for a configured clearing account. 6 agreeing creditor-ID rows whose destination is a `liabilities` account that no corpus row has as `source_account` (an unimported loan) **do** yield a tier-1 candidate. A kNN or token-Bayes prediction of a clearing account, and any kNN or token-Bayes prediction for a row whose token carries an ambiguity flag, count as abstentions in `methods.knn`, `methods.token_bayes`, `residual.methods.*` and `novel_sweep`, even when the kNN gates would accept the prediction. A flagged residual row still stays in `residual.rows`.
  - (5) **Command line.** `autobook.cli.main(["trial", "backtest", …])` writes that report and exits 0, and the report contains no memo, token, creditor ID, account, amount or day. The same call exits 2 and writes no report for each of these, and in every case stderr names the field and never the value:
    - a `--clearing-account` the coa does not hold (`clearing_accounts[0]`);
    - a `--clearing-account` under a root other than `assets` (`clearing_accounts[0]`);
    - a non-numeric `--max-distance` (`max_distance`);
    - an `--ambiguity-flag` that is not `[A-Z0-9]+` (`ambiguity_flags[0]`);
    - a `--coa` file that is not a valid `coa` contract (`coa`);
    - a corpus whose destination is missing from the coa (`corpus`).
  - (6) **Tier 4 keeps the 6-row minimum in a mixed partition.** In one `(source_account, sign)` partition, 6 rows of token `ZETA MARKT` all go to one expense account, and at least 16 rows of other merchants go to 16 different expense accounts. That partition yields a tier-4 candidate for `ZETA MARKT`. The same partition with only 5 `ZETA MARKT` rows yields none.
  - (7) **Tier-4 patterns match tokens that end in punctuation.** 6 agreeing rows of token `MUSTER GMBH.` and 6 of `SHOP*` each yield a tier-4 candidate whose pattern matches its own rows. A candidate for `ZETA` does not decide a row whose token is `ZETAX`, but does decide one whose token is `ZETA MARKT`.
  - (8) **The creditor ID is trusted only where the bank put it.** The extractor returns no creditor ID for a memo whose only `CRED+` stands inside the `SVWZ+` purpose text, nor for a memo with two `CRED+` tags (one real, one in the purpose text). It returns the ID for a memo whose single `CRED+` tag, before `SVWZ+`, is split by a line break (`C\nRED+…`). `mine` over 6 agreeing rows whose only `CRED+` is in the purpose text yields no tier-1 candidate (the report holds counts only, so this leg is asserted on the library, not the report). In the backtest report, `creditor_id_refused` counts test-month rows that have at least one `CRED+` tag but no accepted ID, split as `multiple`, `after_purpose` and `malformed`, and one synthetic row of each kind increments only its own count. `repr()` of a `MiningRow` and of a `Candidate` contains neither the creditor ID, the token, nor any account component.
  - (9) **Transfers and closed stderr.** In a backtest where a mined rule matches a test-month transfer row, `methods.rule.transfers` counts it and it also counts as an error in `methods.rule`. In every report, `methods.rule.transfers + residual.transfers == transfers` (the test months' transfer rows). And with `sys.stderr` set to `None` (standard error closed), `trial.main(["backtest", …])` given an invalid corpus file returns 2 and writes no report, and `autobook.cli.main(["trial", "backtest", …])` given a `--clearing-account` the coa does not hold returns 2 and writes no report.
- **Falsifiability:** RED is produced on the host by C4-verify (`engine/scripts/run-verify.sh`, pytest in the per-cycle worktree, synthetic in-memory corpora, no container). That gate reverts only the production hunks and keeps the tests in place (`run-verify.sh:7-9`, `:245`). Reverting has these effects:
  - `trial.backtest`'s report has no `methods.rule`, `residual` or `transfers` key, so (1), (2) and (9)'s invariant fail as assertions.
  - The mining module no longer exists, so an `importlib.import_module` inside a test body raises, and (3), (4), (6), (7) and (8) are counted as ran and failed. (4)'s abstention legs and (8)'s report leg assert keys and counts the reverted report lacks.
  - `autobook.cli` has no `trial` subcommand, so argparse raises `SystemExit(2)` and (5) fails. (5)'s refusal legs expect exit 2 too, so each one must also assert that stderr names its field (`clearing_accounts[0]`, `max_distance`, `ambiguity_flags[0]`, `coa`, `corpus`). Argparse's "invalid choice: 'trial'" names neither, which keeps those legs red and stops a bare exit-code check from passing vacuously.
  - (9)'s closed-stderr leg is red on today's `main` too: `trial.main(["backtest", "--corpus", <invalid>, …])` with `sys.stderr = None` raises `AttributeError` from the unguarded `trial._fail` (`src/autobook/pipeline/trial.py:715-717`). This was reproduced in Plan with a synthetic file. The test must call `main` directly and assert the **returned** value is 2, not catch `SystemExit` or `BaseException`.

  Every leg runs real tests, so the gate reaches a genuine red without being UNVERIFIABLE. That holds only if the test module does **not** import the new mining module at module level; see *Citations* (c).
- **Repo + branch target:** Ralphovi/autobook @ main
- **Depends on:** none
- **Conflicts with:** none
- **Ordering note:** The tracker prerequisites #24 (kNN index) and #25 (rolling-origin backtest) are both closed and on `main`, so nothing in this batch gates it. #181 (premise report on real history) consumes this work but is human-run and not briefed. #179 (R2, `trial mine`) and #42 (rules file) build on this mining function later. #186 (filed in this Plan session: the rule match language as regular expressions) follows it. None of them is in this batch.
- **Surfaces:** data
- **Scope:**
  - A mining library function covering tier 1 (creditor ID) and tier 4 (merchant pattern), with the never-mined exclusions and held-out scoring.
  - Method `rule`, residual `knn`/`token_bayes` and the transfer accounting in the rolling-origin backtest.
  - `autobook trial backtest` as a command of `autobook`.
  - A guarded `trial._fail`.
  - The ch.5 (intro, §5.2, §5.5) / ch.6 §6.6 / ch.9 text and the `trial.py` and `cli.py` module docstrings that describe what is now built (AGENTS.md makes docs currency a merge requirement for a CLI change).
  - The threat model's *Rolling-origin backtest* bullet (`.oss-scanner/threat_model.md:333-342`).
  - Existing `trial.backtest` callers updated to pass `coa`: `tests/test_backtest.py` and `tests/test_linkage.py:282`.

  / out of scope:
  - **Any change to `src/autobook/pipeline/classifier.py`.** v2's tier 4 needs only the public `KnnIndex.build`/`query`; v1's `KnnIndex.voters` is dropped.
  - Any change to the `linkage` subcommand, its report, its `residual.note` wording or `LINKAGE_REPORT_VERSION`.
  - The rule match language beyond the one anchored-literal form below (#186).
  - `trial mine`, the candidate file and its parser (#179, R2).
  - The rules file, rule engine and tier-3 flags as configuration (#42).
  - LLM-drafted candidates (#45, step 8).
  - `kind: trade` candidates (S1, #127).
  - Any change to the `corpus` or `coa` contracts, or to the normaliser and its profiles.
  - Any change to the kNN gates or `HALF_LIFE_DAYS`.
  - Running on real history and recording the R1 decision in proposal 0004 or ch.9 (#181, human-run).
  - `autobook trial mine` / `trial accept`.
- **Difficulty:** high
- **External dependencies:** none
- **Test file:** tests/test_mining.py
- **Citations expected:** Do must cite `path:line` on `main` for every change. Peer callsites to mirror:
  - (a) Build the per-origin history exactly as `trial.backtest` does: `_history(rows, month)` and `_by_month` (`src/autobook/pipeline/trial.py:192`, `:205`, `:337`). Re-mining uses the same `history`, never the month's rows.
  - (b) Get recency weights as `KnnIndex._vote` computes them, `0.5 ** (age_days / HALF_LIFE_DAYS)` (`src/autobook/pipeline/classifier.py:412-420`).
  - (c) Reach new API from a test through `importlib.import_module` inside the test body, as `tests/test_admission.py:2531` does, so the reverted leg fails instead of failing collection.
  - (d) Declare numeric options the way `trial._parser` declares them for `linkage`: no `type=`, because argparse's own refusal would quote the value (`src/autobook/pipeline/trial.py:689-691`). Parse them with `_number` as `_run_linkage` does (`src/autobook/pipeline/trial.py:769`, `:858-859`). Do **not** copy `backtest`'s current `type=float` (`trial.py:675-676`).
  - (e) Refuse inputs as `trial._run` does, through `_refused` with a known set of field roots, naming the field and never the value (`src/autobook/pipeline/trial.py:751-766`, `:900-935`).
  - (f) Guard the trial module's error writer exactly as the top-level CLI guards its own: `cli._fail` suppresses `AttributeError`, `OSError` and `ValueError` around `sys.stderr.write` and still returns the exit code (`src/autobook/cli.py:138-143`). `trial._fail` (`trial.py:715-717`) writes unguarded.
  - (g) Recognise SEPA tags the way the post-#141 `sepa` profile does: the full tag set, no word boundary in front, `[\r\n]*` between any two characters of a tag including right before the `+` (`src/autobook/pipeline/profiles/sepa.toml:7-16`, the tag alternations at `:27-45`).
- **Disposition hint:** new-feature

## What changed from v1

The human's decisions in this Plan session (2026-12-09), on the four sign-off gaps:

1. **Tier 4 clusters on the token's own rows, not on all 15 nearest voters.** v1 required "every voter carries token *t*". Voters are every row at or below the 15th-smallest distance (`classifier.py:49-50`, `:219-240`), so in a partition with more than 15 rows the other merchants always vote and veto. That made 0004 §2's 6-row minimum effectively 15. Plan reproduced it with v1's code: 6 `ZETA MARKT` rows and 16 other merchants gave 22 voters, of which 16 carried another token; the query was accepted with share 0.995. v2's rule is in *Design → Tier 4*. Merely dropping the "carries *t*" condition was rejected, because the other merchants' differing destinations would still break unanimity.
2. **The pattern anchor is `(?!\w)`, not `\b`.** `^` + `re.escape(t)` + `\b` never matches a token that ends in a non-word character (`MUSTER GMBH.`, `SHOP*`). This was checked with Python's `re`. `(?!\w)` matches those, still refuses `ZETA` against `ZETAX`, and still matches `ZETA` against `ZETA MARKT`. A full rule match language is #186, not here.
3. **`CRED+` trust rule.** A memo with two or more `CRED+` tags has no creditor ID. So has one whose single `CRED+` tag stands after an `SVWZ+`, `ABWA+` or `ABWE+` tag, because that is counterparty-written text. Both cases fall through to tier 4. This reverses v1's "first `CRED+` anywhere" and its test that locked in a "last tag" case.
4. **Transfers a rule matches** are decided by `rule` as production would decide them and scored as errors, and the report also counts them, so #181 sees the whole transfer population (*Backtest*).

The two implementation items: `trial._fail` is guarded (criterion 9, citation f), and the threat model's backtest bullet is updated (*Docs*).

## Motivation

Ch.9 order 3 is the premise test, and it asks the wrong question until rules exist in it. It currently asks kNN to carry the head of the volume, which deterministic creditor-ID and memo rules would decide anyway (0004 *Motivation*, §5 R1 *Retires*). The decision point (#181) needs four numbers: what share of volume mined rules decide, at what held-out precision, and whether kNN beats token-Bayes on the residual and can abstain reliably there. ch.9 records "Not yet built: rule mining (R1) and `autobook trial`" (`docs/design/architecture/09-build-order-and-roadmap.md:46`). The gap review of 2026-12-09 added the `autobook trial backtest` command so that #181 runs through `autobook`, not through `python -m autobook.pipeline.trial`. v1's two silent coverage drags (gaps 1 and 2) would have made #181's "share mined rules decide" too low, with no way to see why. That is why they are fixed in the design, not left to tuning.

## Design

**Where the code goes.** Put the mining library in a new module, `src/autobook/pipeline/mining.py`. It is pipeline code, must never import `gnucash` or `beancount`, and holds no CLI. `trial.py` imports it. `cli.py` gains a `trial` subcommand group with `backtest`. It reuses the trial module's parsing, refusal and report-writing machinery (`_ReportFile`, `_refused`) and does not copy it. The `trial` import in `cli.py` is lazy, so the other commands do not pay for scikit-learn. `python -m autobook.pipeline.trial backtest` stays and takes the same options. Both entry points build their `backtest` options from one shared helper. `classifier.py` is not changed.

**The library API (#179 reuses it, so it is fixed here).** `IndexRow` has no `raw_memo` (`classifier.py:106-116`), so the creditor ID has to be carried next to it:

- `MiningRow`, a frozen dataclass with `row: IndexRow` and `creditor_id: str | None`. `creditor_id` is kept out of `repr`.
- `mining_rows(corpus: CorpusContract, normaliser: Normaliser) -> tuple[MiningRow, ...]`. It builds the index rows with `classifier.index_rows` and pairs each one, in order, with the creditor ID extracted from the **same corpus row's `raw_memo`**. The ID is never re-extracted from the normalised token, which still holds the `CRED+` value (`profiles/sepa.toml:47-55`, the "Kept tags" rule).
- `mine(rows: Sequence[MiningRow], *, coa: CoaContract, cutoff: datetime.date, max_distance: float, min_margin: float, clearing_accounts: Collection[tuple[str, ...]] = (), ambiguity_flags: Collection[str] = ()) -> tuple[Candidate, ...]`. Each `Candidate` holds its tier, key, destination, mining agreement, held-out coverage, held-out precision (`None` when `unproven`) and held-out disagreeing rows.
- `default_cutoff(rows) -> datetime.date` (see *Held-out scoring*). `backtest` calls `mine` with the origin's first day as `cutoff`.
- One function that applies candidates to a row in the order below. `mine`'s held-out scoring and `backtest` both use it.

Do may add private helpers, but these public names and signatures are what #179 builds on.

**Inputs the corpus does not carry, and where each comes from.** None of them is a contract change.

- **Creditor ID.** Extracted from the row's `raw_memo`, upper-cased.
  - Recognise every tag of the full SEPA set (`EREF+ KREF+ MREF+ CRED+ DEBT+ COAM+ OAMT+ SVWZ+ ABWA+ ABWE+ IBAN+ BIC+ BREF+ RREF+ PURP+`) the way the `sepa` profile does. No word boundary is required in front, and line breaks may stand between any two characters of a tag, including right before the `+` (citation g).
  - If the memo holds **no `CRED+` tag, or more than one**, it has no creditor ID.
  - If its **single** `CRED+` tag stands **after** any `SVWZ+`, `ABWA+` or `ABWE+` tag, it has no creditor ID. Those values are written by the counterparty or the user (purpose text, ultimate debtor or creditor). The rule assumes a bank's field 86 puts the creditor ID before them. No source in this bundle proves that for every export the `sepa` profile serves, so the assumption is made visible, not trusted silently: the report counts every refusal (`creditor_id_refused`, below). If #181 finds an account where `after_purpose` is large, it can tell "the extractor refused" apart from "rules do not cover". The human confirms the ordering assumption at sign-off.
  - Otherwise the value runs from that tag up to the next tag of the full set, or the end. It is accepted only if, with line breaks and spaces removed, it has the SEPA creditor-identifier shape: two letters, two digits, three alphanumerics, then 1–28 alphanumerics.
  - Any row with no creditor ID goes to the merchant-pattern tier and is never an error. The extraction does not depend on which normaliser profile the source account maps to.
  - This fails safe. Whoever controls the purpose text can at most *remove* a row's creditor ID, sending it to tier 4. They cannot substitute their own.
- **Ambiguity flags.** There is no rules file yet (#42), so flags are a caller-supplied collection of upper-case words. The CLI takes them as a repeatable `--ambiguity-flag WORD`, empty by default. A normalised token *carries* a flag when it matches `^FLAG(?!\w)`, the same anchoring as a tier-4 pattern. A flag must be a non-empty upper-case word (`[A-Z0-9]+`); anything else is refused at `ambiguity_flags[<i>]`.
- **Transfers.** A row is a transfer when its `destination_account` equals the `source_account` of some row in the supplied corpus, meaning an **imported** account. Both are `tuple[str, ...]` (`classifier.py:106-116`).
  - The set is taken over the whole corpus, not per origin. Which accounts are imported is import configuration, not an observed label, so this is not look-ahead.
  - This is the population 0004 §2 excludes "because the structural checks own" it (proposal 0004 §2, *Never mined*). Production sends exactly these rows to `match_existing`.
  - A row to an **unimported** own account (a loan, a savings account, a card settled by direct debit) is classified like any other row in production. So it is mined and decided like any other row, and it is *not* a transfer here.
  - The backtest still needs a `coa` contract (`contracts.coa_from_json`, as `autobook export --contract coa` prints it), to validate clearing accounts. A corpus destination missing from the `coa` is a refusal that names the field and not the account, because it means the corpus and the coa come from different ledgers.
  - `backtest` therefore gains a required keyword `coa`, and the CLI gains a required `--coa FILE`. Existing callers and `tests/test_backtest.py` are updated to pass it.
- **Clearing accounts.** S1 configuration does not exist yet (#127), so these are a caller-supplied collection of account paths.
  - The CLI takes them as a repeatable `--clearing-account ACCOUNT`, written as the ledger writes it (components joined by `:`). The collection is empty by default.
  - Every clearing account must be an account the supplied `coa` holds, under the `assets` root. Anything else is a refusal located at `clearing_accounts[<i>]` that never quotes the value: an account the coa does not hold, one under another root, or a malformed path.
  - `mine` and `backtest` raise this refusal as a typed error. The CLI maps it through `_refused` with a new root set holding `clearing_accounts` and `ambiguity_flags`.
  - A typo therefore fails loudly and does not quietly switch off 0005 §18.1's abstention rule.

**What is never mined** (0004 §2 as amended by 0005). Mining leaves out the following rows:
- rows whose token carries an ambiguity flag;
- transfer rows;
- rows whose destination is a clearing account: these are never an ordinary candidate, and `kind: trade` waits for S1;
- rows that are not `observed`/`corrected`, which the corpus contract already guarantees.

`out_of_scope` rows and split templates are vacuous for a two-split, ledger-exported corpus that has no disposition. Do states this in the docstring and adds no code path for them. Schedulable recurring debits **are** mined (0005 removes 0004's exclusion). So a candidate's destination is never an imported account. It may be an unimported `assets` or `liabilities` account, such as a loan.

**Candidate thresholds.** Named module constants with 0004 §2's values, citing it: at least 6 rows, and recency-weighted agreement of at least 0.98 on one destination. Agreement uses `classifier.HALF_LIFE_DAYS`, with ages measured to the mining cutoff. The most recent row must agree, and if several rows share the latest date, all of them must agree. These are design values. A different value is a threshold change and needs a human, so Do implements the stated ones and does not tune them.

- **Tier 1, creditor ID.** Group the eligible rows by `(source_account, sign, creditor_id)`. A group that meets the thresholds becomes a candidate for its winning destination.
- **Tier 4, merchant pattern.**
  - Take the eligible rows **without** a creditor ID, per `(source_account, sign)`, and build a `KnnIndex` over them with the caller's `max_distance`/`min_margin` (the public `KnnIndex.build`).
  - For every distinct non-blank token *t*, call the public `KnnIndex.query(t, …, as_of=cutoff)`. *t* is a **seed** when three things hold:
    - (i) the result is accepted, so both gates pass;
    - (ii) the partition's rows whose token is exactly *t* all name one destination, so they are unanimous;
    - (iii) that destination is the query's `candidate`.
  - (ii) is defined by **exact token equality** over the partition's rows, and Do implements it that way. Do must **not** implement it as "the query's distance-0 voters". The vectoriser is `char_wb` 3–5-grams (`classifier.py:204-206`), which treats words separately, so a reordered token (`MARKT ZETA` against `ZETA MARKT`) has the same n-gram counts and also snaps to distance 0 (`classifier.py:277-285`). Those rows are not *t*'s own rows. "Unanimous" is taken over *t*'s own rows only.
  - Rows of other merchants still take part in the query and its gates, but they can never veto a seed by disagreeing. Their only effect is through the margin gate, as in production.
  - No voter list is needed, so `classifier.py` is untouched and `mining.py` reads no private attribute of it.
  - A seed proposes the pattern `^` + `re.escape(t)` + `(?!\w)` (never `\b`). Its group is the partition's eligible rows without a creditor ID whose token matches the pattern, and the thresholds above apply to that group. kNN is the gate on the cluster here and does not classify. Mixed-token clusters are LLM drafting (#45).
  - This is the "grouping on the normalised token" that 0004's *Open questions* names as the alternative to kNN neighbourhoods, kept behind the kNN gates.

**Applying candidates to a row** (one deterministic order, following the precedence table in 0005 §6):

1. A tier-1 candidate exists for the row's `(source_account, sign, creditor_id)`: it decides.
2. Otherwise, if the row's token carries an ambiguity flag, `rule` does not decide (tier 3 forces `?`).
3. Otherwise, the row is decided by the tier-4 candidates of its `(source_account, sign)` whose pattern matches its token, if all of them name one destination. If they disagree, or none matches, `rule` does not decide.

A `rule` decision's confidence, for the bands, is the deciding candidate's recency-weighted agreement on its mining rows. When several tier-4 candidates agree, it is the lowest of their agreements. Transfer rows are **not** exempt from this order: a rule decides a transfer whenever the row matches, as the rule engine would.

**Held-out scoring (0004 §3, never circular).**
- The library function takes a `cutoff` date and mines only rows dated before it. The default cutoff is twelve months before the newest row: the same day of the month, clamped to the month's last day.
- Each candidate is scored on the rows dated on or after the cutoff that it would decide under the order above. Its held-out coverage is that count, and its held-out precision is correct over coverage. If several agreeing tier-4 candidates decide a row together, the row counts in **each** one's coverage, and as correct or incorrect for each. A row that tier 1 decides counts only for the tier-1 candidate. A row whose matching tier-4 candidates disagree is decided by none of them and counts for none. It returns its disagreeing rows for #179's candidate file.
- A candidate with zero held-out rows is `unproven`, and its precision is `None`, never 1.0.
- Because mining sees only rows before the cutoff, a group whose rows all lie on or after the cutoff yields no candidate at all.
- Candidate objects hold tokens, creditor IDs and accounts, which are personal data. Following the convention of `NormalisedMemo` and `KnnError`, those fields stay out of `repr` and out of every message.

**Backtest.** At every origin month *m*, `backtest` calls the mining function on `history`, the rows dated before *m*'s first day, with the origin as the cutoff. It applies every candidate mined there to *m*'s rows. The origin month is the method's held-out period, so the backtest applies no inner cutoff and no unproven filter. The report changes as follows, and `REPORT_VERSION` becomes 2:
- `methods.rule` gets the same `strata` and `bands` as `methods.knn`. Its strata are `seen` and `novel` exactly as today, keyed on `(source_account, sign, token)`.
- `methods.knn` and `methods.token_bayes` stay over all test rows, as today, except that production's two refusals below now count as abstentions in them as well.
- A new `residual` block holds `rows` and `methods.knn` and `methods.token_bayes` (strata and bands), computed only over the rows `rule` did not decide. Their kNN index and token-Bayes counts still use the whole history, as in production.
- **Production refusals are abstentions wherever kNN or token-Bayes is scored.** That means `methods.knn`, `methods.token_bayes`, `residual.methods.*`, `months.by_month` and `novel_sweep`. One principle governs both refusals: never credit what production would refuse.
  - A row whose token carries an ambiguity flag. AGENTS.md: "a flagged merchant is never pre-marked by a memo pattern, kNN or the LLM". A flagged residual row stays in `residual.rows`, because it is still work for the human. The residual reports a `flagged` row count.
  - A prediction of a configured clearing account (0005 §18.1).
  - `upper_bound` (the leave-one-out ceiling) is unchanged for both. It is a ceiling, never an estimate of production. With no flags and no clearing accounts configured, every existing number is identical to today's.
- **Transfers are accounted for in full.**
  - The report gains a top-level `transfers`: the number of test-month rows that are transfers.
  - `methods.rule` gains `transfers`: how many of them `rule` decided. Each of those is also scored in `methods.rule`'s strata like any decided row. No candidate names an imported account, so every rule-decided transfer is necessarily an error, and the report shows that population instead of hiding it.
  - `residual.transfers` counts the transfer rows `rule` left. These stay in the residual and are scored as usual. Production routes them to `match_existing`, so #181 can subtract this count. Whether to drop them from the residual's kNN numbers is out of this brief's scope; the count is what makes the question answerable.
  - Invariant, asserted by the test: `methods.rule.transfers + residual.transfers == transfers`.
- `months.by_month[<m>]` gains `rule` counts, plus `residual` counts per method.
- `novel_sweep` and `upper_bound` are unchanged.
- `creditor_id_refused` (top level) counts the test-month rows that have at least one `CRED+` tag but no accepted creditor ID, split by reason: `multiple`, `after_purpose` and `malformed` (the value fails the creditor-identifier shape). These are counts only.

The report remains counts, rates, versions, thresholds and months only (ch.8.5). It holds no candidate list, token, creditor ID or account.

**Command.** `autobook trial backtest --corpus FILE --coa FILE --out FILE --max-distance X --min-margin Y [--normaliser-dir DIR] [--clearing-account ACCOUNT]… [--ambiguity-flag WORD]… [--json]`.
- Exit codes are those of `trial.main`: 0 when the report is written, 2 for a refusal or usage error, with no report written.
- A refusal names the field, never the value. That means `--max-distance` / `--min-margin` lose `type=float` and are parsed with `_number`, as `linkage` parses them, in both entry points.
- New refusals and their field roots:
  - a coa file that is not a valid `coa` contract (`coa`);
  - a corpus destination missing from the coa (located at the corpus row, root `corpus`);
  - a clearing account (`clearing_accounts`);
  - an ambiguity flag (`ambiguity_flags`).
- `trial._fail` is guarded like `cli._fail` (citation f). With standard error closed, every refusal still returns 2 and writes no report, through both entry points.

**Docs.**
- **ch.5** (`docs/design/architecture/05-building-block-view.md`).
  - **Intro** (`:40-43`). It says `autobook` has two commands and the backtest runs as `python -m …`. Update it to include `autobook trial backtest`, with `linkage` still on `python -m`.
  - **§5.2.** Update the trial and classifier text to describe what is now built, including tier 4's "token's own rows behind the kNN gates" clustering and the `CRED+` trust rule. Update "Built so far: the backtest and the linkage backtest" (`:1172-1173`) to include rule mining and the `autobook trial backtest` entry point.
  - **§5.5.** Update "Of these commands, four exist today … for now run as `python -m …`" (`:1580-1583`) so that `autobook trial backtest` is listed as built. Fix the table row for `autobook trial backtest …` (`:1557`). It reads exported files (corpus, coa, profiles) and never the ledger, so its ledger-access column becomes `none`, as for `trial linkage`.
- **ch.6 §6.6** (`docs/design/architecture/06-runtime-view.md`, the backtest command block and the paragraphs after it).
  - Show `autobook trial backtest` as the entry point, with `python -m autobook.pipeline.trial backtest` kept.
  - List the new flags (`--coa`, `--clearing-account`, `--ambiguity-flag`) and the new refusals.
  - Its closing paragraph should no longer list rule mining as unbuilt machinery; the rule builder stays unbuilt (#42).
- **ch.9.** In the status column for order 3, `rule mining (R1)` and `autobook trial backtest` move from "not yet built" to built. The decision stays open (#181).
- **Threat model.** Update the *Rolling-origin backtest* bullet (`.oss-scanner/threat_model.md:333-342`):
  - it now also measures mined rules and runs as `autobook trial backtest`;
  - it reads `--coa` besides the corpus and profiles;
  - it extracts creditor IDs from counterparty-influenced `raw_memo` under the trust rule above;
  - `Candidate`/`MiningRow` hold creditor IDs, tokens and accounts in memory, kept out of `repr` and messages;
  - "creditor ID" joins the report's "holds no …" list.
- **Module docstrings and what stays.** Update `trial.py`'s module docstring for the backtest. Update `cli.py`'s module docstring, "Built so far: ``autobook export`` … and ``autobook propose``" (`src/autobook/cli.py:3-6`), to include `autobook trial backtest`. Its linkage section, which says "the rule tiers do not exist yet" (`trial.py:30-33`), stays as it is. So does the linkage report's `residual.note` (`trial.py:637-641`, asserted by `tests/test_linkage.py:275`). Both stay true because the production rule engine (#42) still does not exist, and the linkage residual is still kNN abstentions.
- **Proposal 0004** is not edited: it is a draft whose graduation is recorded by #181.

## Alternatives considered

- **Tier 4 unanimity over all 15 nearest voters (v1).** This silently raises the 6-row minimum to 15 in any real partition (see *What changed from v1*, 1). Rejected.
- **Tier 4 unanimity over the voters within `max_distance`.** Near spellings such as `ZETA MARKT 12` and `ZETA MARKT 13` would also have to agree. This keeps kNN as a real clusterer, but it needs a voter API on `KnnIndex`, which widens the change into the classifier. It also changes the design's "same occurrence thresholds" into something the gate thresholds govern. Rejected by the human for now. R1's report can say whether the token-own-rows rule is too coarse.
- **`CRED+`: take the first or the last tag.** Either lets text in the purpose field choose the creditor ID (v1's security finding). Rejected for the fail-safe rule above.
- **Rules never decide transfer rows.** This hides the errors #181 needs to see. Rejected.
- **Add `creditor_id` (and flags) to the `corpus` contract.** This is cleaner long-term, but a contract change needs a human (INTEGRATION §4) and would reopen #26's reader. Extracting the ID from `raw_memo` gives the same value without touching a contract.
- **Decide transfers by the `coa` root (destination under `assets`/`liabilities`).** This was v2's first draft, and the plan review rejected it. It also excludes rows to unimported own accounts (loans, savings, cards settled by direct debit). 0004 excludes transfers only because the structural checks own them, and they do not own these rows: production classifies them like any other row. These rows are often deterministic and carry a creditor ID, so excluding them would understate #181's "share rules decide". That is the kind of silent coverage drag v2 exists to remove.
- **Apply only proven candidates in the backtest.** This mixes acceptance policy (R2, #179) into the method's measurement. The origin month already is the held-out period.

## Impact & compatibility

- **API and report.** `trial.backtest` gains the required keyword `coa` and optional `clearing_accounts` and `ambiguity_flags`. The report version changes from 1 to 2. Existing callers in `tests/test_backtest.py` and `tests/test_linkage.py:282` must pass `coa` and otherwise keep passing.
- **Module entry point.** `python -m autobook.pipeline.trial backtest` gains `--coa`, and a non-numeric threshold is now refused through `_refused` rather than by argparse. With stderr closed, a refusal now returns 2 instead of raising `AttributeError`.
- **Unchanged.** The `linkage` subcommand, its report and `LINKAGE_REPORT_VERSION`. `classifier.py` is not touched.
- **Human-only items expected at sign-off (INTEGRATION §4).**
  - New thresholds (6 rows, 0.98, the 12-month cutoff), stated in 0004 but put into code here.
  - Any synthetic fixture with a creditor-ID-shaped value. Fixtures use obviously synthetic IDs (e.g. `DE00ZZZ00000000001`) and synthetic memos only, with no real statement, memo, IBAN, document or correspondent name (#178, AGENTS.md).
- **Side effects.** Nothing is written anywhere except the report file, and nothing leaves the machine.

## Open questions

These are resolved above for Do. The maintainer can overrule any of them at sign-off.

1. The creditor ID comes only from `CRED+` (chosen), not from any creditor-ID-shaped run in the memo.
2. The transfer test is "destination is an imported account, i.e. some corpus row's `source_account`" (chosen in the plan-review revision, replacing "under `assets`/`liabilities`"). An imported clearing account is excluded twice, which is harmless. The maintainer may restore the coa-root test at sign-off. It costs coverage on unimported own accounts (see *Alternatives*).
6. The `CRED+`-after-purpose-text rule assumes bank ordering, and the human confirms it at sign-off. `creditor_id_refused.after_purpose` shows whether it bites on real history.
3. #178's *Done when* reads "a candidate mined from rows all inside the held-out period is reported unproven". With mining restricted to rows before the cutoff, such a group yields no candidate, and "unproven" applies to a candidate with zero held-out rows. Both are tested.
4. Residual `knn` uses the full history, as production does, not a residual-only index.
5. Tier 4 is the token's own rows behind the kNN gates (decided 2026-12-09). Whether near-spelling clusters are worth a voter API is for R1's report and #186 to show.

## STOP discipline

Draft only until Check sign-off. Pushing to a feature/draft branch and opening a
draft PR MAY happen during the cycle (useful for CI feedback). The PR MUST NOT be
marked ready before sign-off accepts.

Plan-review response: revision pass 2026-12-09 (plan-advisory-plan-reviewer.md). All 7 findings were addressed in place, with no rebuttals:
- the transfer test is now imported-account membership;
- `creditor_id_refused` counts were added, and the ordering assumption goes to the human;
- the untested decisions now have criterion legs in (1), (3), (4), (5) and (8), and held-out crediting is defined;
- flag and clearing abstentions now have one scope;
- the distance-0 equivalence was replaced by exact token equality;
- the stale ch.5 and `cli.py` docs were added to scope;
- v1's `classifier.py` hunk is named as must-drop.
