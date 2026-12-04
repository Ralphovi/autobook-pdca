# Security review (advisory) — issue 29 / linkage-backtest-report

**Untrusted inputs this diff touches:** paperless-ngx metadata (threat model entry 7: totals, `created` dates, correspondent IDs, the document list, and duplicate copies) through #27's reader into #28's matcher and the report. Corpus memo tokens (entry 1, counterparty text) reach the kNN and the in-memory association counters. Neither reaches the report. The CLI flags and the Secret Service token belong to the user and count as trusted, but the "What must hold" privacy property still covers them: no credential or value may appear in an error or the report.

## Findings

- **Low** (misconfiguration only; nothing is linked today) — `src/autobook/pipeline/bill_matcher.py:208-209` and `:557`.
  - **Input:** the patch changes #28's `MatchConfig` contract, which now accepts an empty `credit_note_types`. The second query is then skipped.
  - **What goes wrong:** with no credit-note type configured, a credit note that shares a checksum with a bill is never read. The threat model (`.oss-scanner/threat_model.md:286`) says such a pair forms "one conflicting invoice" that cannot link, but here the bill is read alone and can link (or pair, in the backtest).
  - **Today:** the only caller is the linkage backtest. It writes no link, so the only effect is a skewed `paired` count. That is reachable only through the user's own settings, which makes it Low on the threat model's scale.
  - **Later:** the relaxation is in the matcher's shared config, so #41 (link writing) inherits it. With an empty list, the protection against "bill and credit note copies disagree" disappears without any warning.
  - **Docs:** ch.5 `:424-437` documents the empty case. The threat model's *Known gaps* list does not.
  - **Reproduce:** `MatchConfig(credit_note_types=())`, then a fake reader holding a bill and a credit note with the same checksum and amount, plus one outgoing row in the window. `match_bills` returns `weak` with a `doc_id`. With the credit-note type configured, it returns no pair.
  - This change to #28's module goes beyond the brief's scope ("any change to #27's or #28's modules, beyond what a defect … forces"). Whether link-writing callers may run with no credit-note type is a contract decision.
- NEEDS-HUMAN [human] — **Low**, `src/autobook/pipeline/bill_matcher.py:209`. Should `MatchConfig` keep accepting empty `credit_note_types` for every caller, or should only the backtest be allowed it? The alternative is that #41 refuses it or adds the case to the threat model's *Known gaps*. With it empty, a bill whose credit-note twin shares its checksum can link instead of conflicting (reproducer above). Today the effect is only on the backtest's counts.

## Checked, no finding

- **Credential before input checks:** `_run_linkage` (`src/autobook/pipeline/trial.py:787-813`) does these before `lookup_token` / `PaperlessClient`, in this order:
  1. parses the numbers without argparse `type=`;
  2. validates currency, window, types, field and thresholds (`_linkage_config`);
  3. checks the URL (`paperless.check_base_url`, `paperless.py:361`, which runs the same `_base_url` as the client and the lookup);
  4. checks `--out` (`_check_out`).

  `tests/test_linkage.py:607-688` cover each refusal with both credential paths patched to fail.
- **Error text:** `_refused` (`trial.py:751-766`) prints only a leading field path whose root is in `_SETTINGS`, never the error's own text. The new `PaperlessError` branch (`:922-924`) maps each type to a fixed phrase.
  - `tests/test_linkage.py:502-527` plants the token, a URL path and a query in the error text and asserts that none of them reaches stderr.
  - `:557-568` asserts that a refused type name is shown only as `document_types[0]`.
  - `_check_out`'s `OSError` is raised `from None`, so no path reaches stderr.
- **Report privacy:** the report holds only these:
  - counts, rates, `SkipReason` enum values, `_label` months and integer lags;
  - `currency`, restricted to `[A-Z]{3}` (`trial.py:203`, `:293`);
  - the thresholds, after `KnnIndex.build` has rejected NaN and inf.

  Correspondent IDs and tokens stay in the local `associations` dict (`:397`) and leave it only as band counts. `tests/test_linkage.py:336-364` searches the JSON for every memo, token, account component, ISO date, document ID, correspondent ID, type name and amount (as cents and as decimal text). This is the attacker-relevant case, and it is covered.
- **No future data / batch semantics:** `associations` is updated only after the month's residual split (`trial.py:440-445`). The kNN history is `_history`, rows dated before the month. Bills paired earlier are passed as `already_linked` (`:404-409`). This skews only the counts and the human's decision; it is not a booking path. The one gap, a re-link when an earlier copy is missing from a later read, is already in *Known gaps* (`threat_model.md:273-276`).
- **Crash from paperless data:** `bills[match.doc_id]` (`trial.py:418`) cannot raise `KeyError`. A paired `doc_id` is the invoice's lowest ID (`bill_matcher.py:425`), and `bills` holds the lowest-ID representative of every consistent, unconsumed invoice (`:518-523`). Reader errors propagate to `main` and become exit 2 with no report.
- **Writes nothing but `--out`:** the new `_ReportFile` (`trial.py:586-624`):
  - creates its temporary file with `mkstemp`: `O_EXCL`, mode 0600, beside `--out`;
  - fsyncs it, then `os.replace`s it, so an existing symlink or hard link at `--out` is replaced, not written through;
  - always discards the temporary file in `main`'s `finally` (`:899-904`).

  `_check_out` refuses a directory, and another user's file in a sticky directory. Tests `:446-472`, `:502-527` and `:691-711` assert that no `.report-*.tmp` is left and that an earlier report survives a failed write. The client is GET-only (#27, untouched apart from the `check_base_url` wrapper). Nothing touches the ledger, staging or paperless.
- **Money / boundary:** `BankRow.amount_cents` comes from the corpus's integer cents (`trial.py:382`). The only floats are rates over counts. No `beancount`, `gnucash` or `ofxstatement` import is added. No new program is started beyond #27's `secret-tool lookup`.
- **Backtest:** its write path now also goes through `_ReportFile`. Its report becomes 0600 instead of following the umask. That is more private and changes no keys or values.
- **Threat model currency:** `.oss-scanner/threat_model.md:32-33`, `:62-63`, `:76-91` and `:266-269` now describe the linkage backtest as the matcher's and client's one caller, which writes no link. T2 passed (`gate-logs/T2-threat-model.log`). This closes the previous round's Low finding.
<!-- pdca:leaf-complete -->
