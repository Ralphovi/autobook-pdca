# Result — issue 178 / rule-mining-in-backtest

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: The rolling-origin backtest mines rule candidates from history at every origin month. It reports what they decide as method `rule`, with the same strata and bands as `knn`. It also reports `knn` and `token_bayes` on the **residual**, the rows `rule` did not decide. Every test-month transfer row is accounted for as either rule-decided or residual. Mining is a reusable library function with non-circular held-out scoring (#179 reuses it for `trial mine`). The backtest runs as `autobook trial backtest …`.
- Success criterion: On synthetic corpora, `tests/test_mining.py` shows all nine of the following.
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
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: 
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

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: new-feature
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (57 of 156 failed), green with it
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — no security-relevant path touched
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review of #178, which adds per-origin rule mining and residual classifier scoring to `autobook trial backtest` and fixes refusals when stderr is closed.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines what R1 must measure, including held-out decisions, refusals and transfer errors, and leaves real-history acceptance to #181 (`brief.md:24`, `brief.md:51`). |
| C2 Reproduction (red pre-fix) | PASS | With only production changes stashed, 57 of 156 tests failed in test bodies. With the original CLI arguments, an invalid corpus and closed stderr reproduced the specific `AttributeError` (`gate-logs/C4-verify.log:16`, `tests/test_mining.py:943`). |
| C3 Change | PASS | The change stays in trial tooling, its CLI, callers and docs. Backtest uses strictly earlier rows for mining, and the classifier and linkage report are untouched by the feature (`src/autobook/pipeline/trial.py:513`, `src/autobook/pipeline/trial.py:1163`). |
| C4 Verification (red→green) | PASS | Restoring production changes brought the bundle from 57 failures to 156 passes. The frozen full suite passed 1,830 tests and the test-environment gate collected 1,850 (`gate-logs/C4-verify.log:10`, `gate-logs/C4-ci.log:90`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Reject non-ASCII creditor-ID values before uppercasing. In a synthetic rerun, a malformed value aliased an ASCII ID, pushed a five-row group over the six-row minimum and caused a rule decision without incrementing `malformed` (`src/autobook/pipeline/mining.py:142`, `src/autobook/pipeline/mining.py:164`). |
| T1 Structure | PASS | The library can be reused by #179 without the CLI, held-out scoring shares the backtest's decision order, and unrelated commands keep their lazy import boundary (`src/autobook/pipeline/mining.py:600`, `src/autobook/cli.py:614`). |
| T2 Shape | PASS | The report, validated field refusals and object representations do not expose private identifiers in the tested paths. The threat-model gate did not classify the paths as security-relevant, but the updated model documents the actual data boundary (`tests/test_mining.py:723`, `tests/test_mining.py:821`, `.oss-scanner/threat_model.md:333`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | Both entry points returned 2 without a report with descriptor 2 actually closed. A second synthetic check confirmed that a source account first appearing in April still excludes its transfers from March's mining evidence (`src/autobook/pipeline/trial.py:497`, `src/autobook/pipeline/trial.py:930`). |
| T4 Contribution | N/A | The PR and commit text are drafted after Check. The contribution gate deferred by design and runs the substantive audit at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm prior art by affected path before accepting the scope. The path-scoped Git query returned only the synthetic base commit, and the bundle has no closed or rejected work by path to rule out a repeated approach (`patch.diff:1`, `brief.md:48`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm that supported bank exports mark counterparty text and place the bank's `CRED+` before it, approve the six-row and 0.98 thresholds and 12-month cutoff, and confirm the test IDs are synthetic. These are assumptions behind the evidence #181 will use, not conclusions from synthetic green tests (`src/autobook/pipeline/mining.py:85`, `src/autobook/pipeline/mining.py:154`, `tests/test_mining.py:72`). |

Local gate caveats. Formatting, lint, types, docs, typos and the runtime licence check passed independently. The sandbox denied loopback sockets in the unrelated Paperless tests and had no GnuCash bindings, so the full-suite and container-collection verdicts rely on the frozen logs for those legs. The changed paths did not require either dependency (`gate-logs/C4-ci.log:88`, `gate-logs/C4-testenv-collect.log:41`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 178 / rule-mining-in-backtest (v2)

I re-ran the proof on a scratch copy of `$PDCA_TARGET` using the instance venv: `tests/test_mining.py` passes 34/34. I read `gate-logs/C4-verify.log` (red 57/156, green 156/156) and `gate-logs/C4-ci.log` (gate green, nothing skipped except the GnuCash-image test). I then mutated the production code and fed the patched code crafted inputs. The red→green is genuine and runs the production path. The tier-4 clustering conditions that v2 exists to define are not pinned by any test, and two claims about the creditor-ID extractor go further than its behaviour supports.

- NEEDS-HUMAN [impl] — **Tier 4's kNN gate is untested: deleting it leaves every test green.** At `src/autobook/pipeline/mining.py:517-521` (`index.query(...)` and `if not result.accepted or result.candidate not in own: continue`) I tried three mutations: drop gate (i), drop gate (iii), and replace the whole condition with `if False:`. With each one, `tests/test_mining.py`, `test_backtest.py` and `test_linkage.py` still pass (93/93). The brief says "kNN is the gate on the cluster here" (brief *Design → Tier 4*), but `tests/test_mining.py:588-596` (criterion 6) only shows that other merchants *cannot veto*. No test shows the gate *refusing* anything. Concrete case: 6 rows `ZETA MARKT` → `Lebensmittel` and 10 rows `ZETA MARKTS` (or `MARKT ZETA`) → `Miete` in one partition. As built, this mines nothing because the margin gate fails. With the gate deleted it mines `^ZETA\ MARKT(?!\w)` and `^ZETA\ MARKTS(?!\w)`. Add this as a criterion-6 leg so that a regression back to "no gate" goes red.
- NEEDS-HUMAN [impl] — **Tier-4 condition (ii), "the token's own rows are unanimous", is also untested.** At `src/autobook/pipeline/mining.py:509-511` (`if len(own) != 1: continue`), replacing the check with `pass` keeps all 93 tests green. Concrete case: 1 row `ZETA` → `Miete` dated 2021-01-05, plus 12 rows `ZETA` → `Lebensmittel` in January 2025, cutoff 2025-03-01. Recency-weighted agreement is 0.987 ≥ 0.98 and the newest row agrees, so only (ii) stops the candidate. As built: no candidate. With (ii) removed: `^ZETA(?!\w)` with 13 rows. The brief names (ii) as one of three seed conditions, so it needs a leg.
- NEEDS-HUMAN [human] — **A one-row seed can make a rule that decides merchants it has never seen.** At `src/autobook/pipeline/mining.py:512-516`, the 6-row minimum is applied to the *pattern group*, not to the seed's own rows. As built: 1 row `ZETA`, 3 rows `ZETA MARKT` and 2 rows `ZETA BACKEREI`, all → `Lebensmittel`, mine `^ZETA(?!\w)` with `rows=6`. No single merchant reaches 6 rows. Held out, that rule then decides a novel `ZETA APOTHEKE` (booked to `Miete`) as `Lebensmittel`. This follows the brief's wording ("its group is the partition's eligible rows … whose token matches the pattern"). It does sit uneasily with the rubric's *abstention erosion* ("a change that makes a novel merchant look familiar") and with criterion 6's framing of a 6-row minimum per merchant. The backtest's `rule` novel stratum will show it. #179 reuses `mine` for real candidates, though, so the maintainer should decide whether a seed needs ≥ `MIN_ROWS` rows of its own.
- NEEDS-HUMAN [human] — **"It cannot substitute one" is wider than the trust rule.** See `.oss-scanner/threat_model.md:345-347` and `docs/design/architecture/05-building-block-view.md:1193`. The rule only distrusts `CRED+` after `SVWZ+`/`ABWA+`/`ABWE+` (`src/autobook/pipeline/mining.py:171-173`). The payer of a credit transfer writes `EREF+` (and a creditor writes `MREF+`), and both stand *before* `CRED+` in bank order. Checked on the built code: `_read_creditor_id("EREF+CRED+DE00ZZZ00000000001 SVWZ+ GUTSCHRIFT")` returns `('DE00ZZZ00000000001', None)`. So on a row with no bank `CRED+`, a counterparty can *add* a creditor ID of their choosing and move the row into that tier-1 group. A row that already has a bank `CRED+` is safe, because a second tag triggers `multiple`. Under the brief's rule this cannot be fixed in code (`EREF+CRED+…` looks the same as glued tags), so the human should either confirm the residual risk or reword the claims to "text in the purpose field cannot substitute one".
- NEEDS-HUMAN [human] — **Trailing untagged text is accepted silently as part of the creditor ID.** At `src/autobook/pipeline/mining.py:174-180` with `:142`, the value runs to the next tag *or the end*, spaces are stripped, and the shape allows up to 35 characters. Checked: `CRED+DE00ZZZ00000000001 RECHNUNG 4711` → `DE00ZZZ00000000001RECHNUNG4711`, and `… MAX MUSTERMANN` → `DE00ZZZ00000000001MAXMUSTERMANN`. Both are *accepted*, so they count in neither a tier-1 group nor `creditor_id_refused`. Varying text splits the creditor's rows into groups of one. That is the silent coverage drag `creditor_id_refused` was added to expose (brief *Inputs*). The patch matches the brief's literal spec (brief line 122), so the human should decide whether a memo that ends right after `CRED+` (no following tag) is common in their exports, and whether such a value should go to `malformed`.

Attempted and could not refute:

- The closed-stderr leg (`tests/test_mining.py:943-957`). In C4 it went red on argparse rejecting `--coa` (`SystemExit: 2`, verify log), not on the unguarded `_fail` the brief cites. I reverted *only* the `contextlib.suppress` at `src/autobook/pipeline/trial.py:930-935`, and the test goes red with `AttributeError`, so the guard is genuinely covered.
- No look-ahead: `mine` gets only `post_date < start` rows (`trial.py` `backtest`), and its `_scored` sees no held-out rows.
- Transfer accounting: `rule.transfers + residual.transfers == transfers` holds by construction in `_Tally.add`.
- Flag and clearing abstention reaches `novel_sweep` because `_abstained` clears `nearest_distance`/`margin`.
- Field-only refusals: `corpus.rows[i].destination_account` falls under the `_MINING` root `corpus`.
- The CLI imports `trial` lazily only for `trial` calls.
- Scale: a 6,000-row, 36-month synthetic corpus ran in about 7 s.
- Mutating the `apply_candidates` step-2 flag check (`mining.py:402-403`) also leaves the tests green. As far as I can work out, that step cannot be reached in the backtest: a token a tier-4 pattern matches has the seed's first word, so under single-word `^FLAG(?!\w)` flags the seed carries the flag too and is never mined. I am not filing it as a defect.
- The C4 gate is green and had no material skips. T2 printed "no security-relevant path touched", which is non-gating, and the threat model was updated anyway.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Advisory security review — issue 178 / rule-mining-in-backtest (v2)

**Attacker-reachable inputs this diff touches:** counterparty-written `raw_memo` text (threat model *Where untrusted input enters* item 1, reaching the backtest through the exported corpus), which the new creditor-ID extractor parses (`src/autobook/pipeline/mining.py:154-180`). Also touched: the user's own CLI settings (`--coa`, `--clearing-account`, `--ambiguity-flag`, the thresholds). Those are trusted configuration, and checked here only for value leaks in messages.

Rated on the threat model's scale. The backtest writes only `--out` (a report of counts), opens no ledger and makes no network call. So nothing in this diff can reach the ledger, a review row or a model backend. The worst outcome **today** is skewed evidence for #181. The finding below matters because the brief makes this extractor the fixed library API that #179 and #42 build on.

## Findings

- NEEDS-HUMAN [human] — **Low today, Medium-class once rules pre-mark (#42):** the trust rule only stops a forged creditor ID from replacing one the bank already wrote. Where the bank wrote no `CRED+` at all, any memo text can supply one, and the extractor accepts it. Location: `src/autobook/pipeline/mining.py:164-180`. **Input and who controls it:** anyone who pays the user controls the `EREF+` (and `KREF+`/`MREF+`) value of a SEPA credit transfer. Those fields stand *before* `SVWZ+`, and such a row has no bank-written `CRED+` for a forged one to collide with. A memo with no SEPA tags at all (any non-`sepa` profile; the brief makes extraction profile-independent) is entirely counterparty text. **What goes wrong:** the single `CRED+` the counterparty wrote is accepted as the row's creditor ID. It keys a tier-1 lookup (`mining.py:397-401`), and a candidate mined from genuine rows for that (public, registered) creditor ID then decides the forged row. Tier 1 sits *above* the ambiguity flag (`mining.py:397-403`), so the forged row also skips the flag check. In this diff that is one wrong `rule` decision in the counts. Once #42 pre-marks rule decisions, a stranger's payment would reach the review file pre-marked `a` to the creditor's account. That bypasses the flag, the outcome the threat model's Medium tier describes, done through a forged tier 1 instead of a lower tier. **Reproducer** (synthetic; the extractor's own code run standalone, `probe.py` in this sandbox):
  - `EREF+CRED+DE00ZZZ00000000001 SVWZ+RECHNUNG 42` returns `('DE00ZZZ00000000001', None)`: accepted.
  - `KREF+X MREF+CRED+DE00ZZZ00000000001 SVWZ+X` returns the ID: accepted.
  - `SOME NAME CRED+DE00ZZZ00000000001` (no SEPA tags) returns the ID: accepted.
  - The case that *is* defended: `EREF+A MREF+B CRED+DE11ZZZ00000000002 SVWZ+CRED+DE00ZZZ00000000001` returns `(None, 'multiple')`.

  Closing this needs a design choice the brief did not make: trust `CRED+` only where the bank marks the row as a direct debit (a business-transaction code the corpus does not carry, which means a contract change), or refuse a `CRED+` that follows an `EREF+`/`KREF+`/`MREF+` value with no separator. The second option would also refuse the brief's "glued tags" real-bank case. So it is a decision for the human, which fits the brief's own note that the human confirms the ordering assumption at sign-off.

- NEEDS-HUMAN [impl] — **Low (the security model claims more than the code does):** three places say purpose text "can at most remove a row's creditor ID … it cannot substitute one":
  - the new threat-model bullet, `.oss-scanner/threat_model.md:343-349`;
  - ch.5, `docs/design/architecture/05-building-block-view.md:1192-1193`;
  - the docstring at `src/autobook/pipeline/mining.py:157-162`.

  As the probe above shows, that holds only for a row whose memo already carries a bank-written `CRED+`. Reviewers use the threat model as the rubric, so this wording would lead later reviewers of #179/#42 to treat forged-ID cases as settled. The patch's tests miss this case. `tests/test_mining.py:638-660` covers only purpose-text, multiple-tag and malformed cases. `tests/test_mining.py:640` ("glued tags", `EREF+NOTPROVIDEDCRED+…SVWZ+…`) accepts an ID from exactly the shape a payer can write into `EREF+`, and nothing says so. **Fix:** narrow the wording in all three places to "where the bank wrote a `CRED+`, other text can at most remove it; on a row with none, memo text before the purpose tags can supply one". Then add a case to the extractor table pinning the `EREF+CRED+…` acceptance as a known, recorded behaviour, so a later change to it is deliberate.

## Checked, no finding

- **Report contents:** `trial.backtest` (`src/autobook/pipeline/trial.py`, report built near `:554-598`) adds only counts, rates, the two threshold constants, and `creditor_id_refused`, whose keys are the fixed reasons in `mining.CREDITOR_ID_REFUSALS`. It contains no creditor ID, token, account, amount or day. It is written through the existing `_ReportFile` (new file beside `--out`, then replaced).
- **Messages:**
  - `MiningError` texts name only a field path (`clearing_accounts[i]`, `ambiguity_flags[i]`, `corpus.rows[i].destination_account`).
  - `_refused` passes on only a leading field path whose root is in `_MINING`/`{COA_NAME}`, and never the error text (`trial.py:976-991`).
  - The thresholds lost `type=float` and go through `_number`, so argparse no longer quotes a value.
  - The coa read error reports only the exception type.
- **`repr`:** `MiningRow.row` and `creditor_id`, and `Candidate.source_account`, `key`, `destination` and `held_out_disagreeing`, are all `repr=False`, and so is `Decision.destination`.
- **Closed stderr:** `trial._fail` is now guarded like `cli._fail`.
- **Regex safety:** every tier-4 pattern is `^` + `re.escape(token)` + `(?!\w)`, so no token can inject regex syntax. The tag patterns are `[\r\n]*`-separated literals; I found no catastrophic backtracking. The ambiguity-flag regex is built from `[A-Z0-9]+` words only.
- **Boundary:** `mining.py` imports neither `beancount` nor `gnucash`. `cli.py` imports `trial` lazily and only for a `trial` call. `classifier.py` is not changed.
- **Gates:** C4 green. T2-threat-model reports "no security-relevant path touched", but the patch updates the threat model anyway.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] C5 Causal adequacy — Reject non-ASCII creditor-ID values before uppercasing. In a synthetic rerun, a malformed value aliased an ASCII ID, pushed a five-row group over the six-row minimum and caused a rule decision without incrementing `malformed` (`src/autobook/pipeline/mining.py:142`, `src/autobook/pipeline/mining.py:164`).
- [x] T5 Judgment — Confirm prior art by affected path before accepting the scope. The path-scoped Git query returned only the synthetic base commit, and the bundle has no closed or rejected work by path to rule out a repeated approach (`patch.diff:1`, `brief.md:48`).
- [x] Validation — fitness-to-purpose — Confirm that supported bank exports mark counterparty text and place the bank's `CRED+` before it, approve the six-row and 0.98 thresholds and 12-month cutoff, and confirm the test IDs are synthetic. These are assumptions behind the evidence #181 will use, not conclusions from synthetic green tests (`src/autobook/pipeline/mining.py:85`, `src/autobook/pipeline/mining.py:154`, `tests/test_mining.py:72`).
- [x] **Tier 4's kNN gate is untested: deleting it leaves every test green.** At `src/autobook/pipeline/mining.py:517-521` (`index.query(...)` and `if not result.accepted or result.candidate not in own: continue`) I tried three mutations: drop gate (i), drop gate (iii), and replace the whole condition with `if False:`. With each one, `tests/test_mining.py`, `test_backtest.py` and `test_linkage.py` still pass (93/93). The brief says "kNN is the gate on the cluster here" (brief *Design → Tier 4*), but `tests/test_mining.py:588-596` (criterion 6) only shows that other merchants *cannot veto*. No test shows the gate *refusing* anything. Concrete case: 6 rows `ZETA MARKT` → `Lebensmittel` and 10 rows `ZETA MARKTS` (or `MARKT ZETA`) → `Miete` in one partition. As built, this mines nothing because the margin gate fails. With the gate deleted it mines `^ZETA\ MARKT(?!\w)` and `^ZETA\ MARKTS(?!\w)`. Add this as a criterion-6 leg so that a regression back to "no gate" goes red.
- [x] **Tier-4 condition (ii), "the token's own rows are unanimous", is also untested.** At `src/autobook/pipeline/mining.py:509-511` (`if len(own) != 1: continue`), replacing the check with `pass` keeps all 93 tests green. Concrete case: 1 row `ZETA` → `Miete` dated 2021-01-05, plus 12 rows `ZETA` → `Lebensmittel` in January 2025, cutoff 2025-03-01. Recency-weighted agreement is 0.987 ≥ 0.98 and the newest row agrees, so only (ii) stops the candidate. As built: no candidate. With (ii) removed: `^ZETA(?!\w)` with 13 rows. The brief names (ii) as one of three seed conditions, so it needs a leg.
- [x] **A one-row seed can make a rule that decides merchants it has never seen.** At `src/autobook/pipeline/mining.py:512-516`, the 6-row minimum is applied to the *pattern group*, not to the seed's own rows. As built: 1 row `ZETA`, 3 rows `ZETA MARKT` and 2 rows `ZETA BACKEREI`, all → `Lebensmittel`, mine `^ZETA(?!\w)` with `rows=6`. No single merchant reaches 6 rows. Held out, that rule then decides a novel `ZETA APOTHEKE` (booked to `Miete`) as `Lebensmittel`. This follows the brief's wording ("its group is the partition's eligible rows … whose token matches the pattern"). It does sit uneasily with the rubric's *abstention erosion* ("a change that makes a novel merchant look familiar") and with criterion 6's framing of a 6-row minimum per merchant. The backtest's `rule` novel stratum will show it. #179 reuses `mine` for real candidates, though, so the maintainer should decide whether a seed needs ≥ `MIN_ROWS` rows of its own.
- [x] **"It cannot substitute one" is wider than the trust rule.** See `.oss-scanner/threat_model.md:345-347` and `docs/design/architecture/05-building-block-view.md:1193`. The rule only distrusts `CRED+` after `SVWZ+`/`ABWA+`/`ABWE+` (`src/autobook/pipeline/mining.py:171-173`). The payer of a credit transfer writes `EREF+` (and a creditor writes `MREF+`), and both stand *before* `CRED+` in bank order. Checked on the built code: `_read_creditor_id("EREF+CRED+DE00ZZZ00000000001 SVWZ+ GUTSCHRIFT")` returns `('DE00ZZZ00000000001', None)`. So on a row with no bank `CRED+`, a counterparty can *add* a creditor ID of their choosing and move the row into that tier-1 group. A row that already has a bank `CRED+` is safe, because a second tag triggers `multiple`. Under the brief's rule this cannot be fixed in code (`EREF+CRED+…` looks the same as glued tags), so the human should either confirm the residual risk or reword the claims to "text in the purpose field cannot substitute one".
- [x] **Trailing untagged text is accepted silently as part of the creditor ID.** At `src/autobook/pipeline/mining.py:174-180` with `:142`, the value runs to the next tag *or the end*, spaces are stripped, and the shape allows up to 35 characters. Checked: `CRED+DE00ZZZ00000000001 RECHNUNG 4711` → `DE00ZZZ00000000001RECHNUNG4711`, and `… MAX MUSTERMANN` → `DE00ZZZ00000000001MAXMUSTERMANN`. Both are *accepted*, so they count in neither a tier-1 group nor `creditor_id_refused`. Varying text splits the creditor's rows into groups of one. That is the silent coverage drag `creditor_id_refused` was added to expose (brief *Inputs*). The patch matches the brief's literal spec (brief line 122), so the human should decide whether a memo that ends right after `CRED+` (no following tag) is common in their exports, and whether such a value should go to `malformed`.
- [x] **Low today, Medium-class once rules pre-mark (#42):** the trust rule only stops a forged creditor ID from replacing one the bank already wrote. Where the bank wrote no `CRED+` at all, any memo text can supply one, and the extractor accepts it. Location: `src/autobook/pipeline/mining.py:164-180`. **Input and who controls it:** anyone who pays the user controls the `EREF+` (and `KREF+`/`MREF+`) value of a SEPA credit transfer. Those fields stand *before* `SVWZ+`, and such a row has no bank-written `CRED+` for a forged one to collide with. A memo with no SEPA tags at all (any non-`sepa` profile; the brief makes extraction profile-independent) is entirely counterparty text. **What goes wrong:** the single `CRED+` the counterparty wrote is accepted as the row's creditor ID. It keys a tier-1 lookup (`mining.py:397-401`), and a candidate mined from genuine rows for that (public, registered) creditor ID then decides the forged row. Tier 1 sits *above* the ambiguity flag (`mining.py:397-403`), so the forged row also skips the flag check. In this diff that is one wrong `rule` decision in the counts. Once #42 pre-marks rule decisions, a stranger's payment would reach the review file pre-marked `a` to the creditor's account. That bypasses the flag, the outcome the threat model's Medium tier describes, done through a forged tier 1 instead of a lower tier. **Reproducer** (synthetic; the extractor's own code run standalone, `probe.py` in this sandbox):
- [x] **Low (the security model claims more than the code does):** three places say purpose text "can at most remove a row's creditor ID … it cannot substitute one":
- [x] **The transfer definition contradicts the brief's own reasoning and quietly lowers the share of volume #181 sees decided by rules.** The brief treats any row whose destination is under `assets`/`liabilities` as never mined (brief l.117, l.128). 0004 justifies excluding transfers only because "The structural checks own both" (`sources/0004…md:135-136`). The brief itself says production sends a transfer to `match_existing` only when the other side is imported, and that "a transfer to an unimported own account, such as a loan, is classified like any other row" (brief l.172). By 0004's rationale, those unimported-account rows (loan repayments and credit-card settlements by direct debit, typically creditor-ID bearing and fully deterministic) are classifier work and should be mineable. The brief rejects "destination ∈ the corpus's source accounts" because it "misses unimported own accounts such as savings and loans" (l.213), but those are exactly the rows the structural checks do *not* own. As written, every such row is excluded from tier 1. If a rule matches one, it is scored as an error (l.171). Otherwise it is credited to kNN in the residual. This is the kind of silent coverage drag the brief says v2 exists to remove (l.90). The planner should either justify the assets/liabilities test against 0004's rationale or switch to imported-source-account membership, using the coa only for the clearing-account check.
- [x] **The `CRED+` ordering rule rests on an unverified claim about banks, and the report cannot show when it misfires.** The rule discards the ID when the single `CRED+` comes after `SVWZ+/ABWA+/ABWE+` (l.111), on the claim that "a bank's field 86 puts the creditor ID before them". No source or fixture backs that for every export the `sepa` profile serves (the profile itself allows glued and line-wrapped fields, `sepa.toml:9-14`). If any bank or CAMT export orders `SVWZ+` first, tier 1 silently drops to zero for that account and the rows fall to tier 4. The report is counts-only (l.178) and has no count of distrusted or dropped `CRED+` tags, so #181 cannot tell "rules don't cover" from "the extractor refused". The brief should add a privacy-safe count (rows with a `CRED+` tag but no accepted ID, perhaps split by reason) to the report and to criterion (1) or (8). Otherwise the human should confirm the ordering claim.
- [x] **Design decisions with no red→green leg, so Check cannot falsify them.** The criteria (l.21-30) do not cover these:
- [x] **Flag abstention and clearing abstention are applied inconsistently.** A clearing-account prediction is an abstention "everywhere it is scored" (l.176). A flagged row is an abstention only in `residual` (l.168), while "`methods.knn` and `methods.token_bayes` stay over all test rows, as today" (l.166). So the whole-population kNN numbers still credit predictions that production refuses ("a flagged merchant is never pre-marked by a memo pattern, kNN or the LLM", AGENTS.md). Both are justified by the same principle (l.168, "never credit what production would refuse"). The brief should pick one scope for both, or say why they differ.
- [x] **The tier-4 rationale states something false about the code.** The brief says "The rows of (ii) are the query's distance-0 voters. Identical tokens snap to distance 0" (l.143). The partition uses `TfidfVectorizer(analyzer="char_wb", ngram_range=(3,5))` (`classifier.py:204-206`), which pads and splits words separately. Two tokens with the same words in a different order (`ZETA MARKT` / `MARKT ZETA`) therefore get identical n-gram counts and also snap to distance 0 (`classifier.py:277-284`). The design is still sound, because (ii) is defined by exact token equality. But Do is told to cite this equivalence, and could implement (ii) as "distance-0 voters" instead. The planner should drop the equivalence or qualify it.
- [x] **The living docs that `autobook trial backtest` makes stale are missing from scope.** The Docs scope names ch.5 §5.2, ch.6 §6.6, ch.9, the threat model and `trial.py`'s docstring (l.48, l.190-203). These go stale too and are not listed:
- [x] **"Do reads ONLY this file" (l.8) conflicts with "Do MAY start from `iteration-v1/patch.diff`" (l.14).** The v1 patch also carries `KnnIndex.voters` in `classifier.py`, which v2 puts out of scope (l.53). The "MUST NOT ship unchanged" list (l.15-16) names four items and not this one. If Do starts from v1, the brief should list the classifier hunk among what must be dropped, or drop the permission to start from v1.
- [x] size backstop — this slice is behaving oversized: patch is 124 KB (threshold 100 KB). Recommend answering `iterate-plan` at sign-off and authoring the split in the re-plan (`pdca split`), rather than `iterate-do`: a slice that is too big yields implementation-shaped findings every round, and splitting authors briefs, which is Plan's beat.

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass (stub oracles).
- Unproven / needs manual run: anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: merged-wider
- Iteration delta (if iterating):
- By / date: Eduard Ralph / 2026-12-09

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 7 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
- issue_178 follow-up: add tests that go red if tier-4's kNN gate or the "own rows unanimous" check (ii) is removed (adversary L160/L161).
- issue_178 follow-up (before #42): narrow "cannot substitute one" wording in threat model / ch.5 / mining.py docstring; pin `EREF+CRED+…` acceptance in a test (forged creditor ID where bank wrote none).
- issue_178 follow-up: reject non-ASCII creditor-ID values before uppercasing (count as `malformed`).
- issue_178 follow-up: decide whether trailing untagged text after `CRED+` should go to `malformed` instead of being glued into the ID.
- issue_178 follow-up (before #179): decide whether a tier-4 seed token needs ≥ MIN_ROWS rows of its own.
