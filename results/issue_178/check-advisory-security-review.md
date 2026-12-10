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
