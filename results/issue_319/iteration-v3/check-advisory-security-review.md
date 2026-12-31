# Security review (advisory)

**Attacker-reachable inputs this diff touches:** OFX memo text, line amounts, line signs and currencies (threat model, *Where untrusted input enters*, item 1). `propose` now feeds them to the normaliser, the creditor-ID reader, the rule engine and the kNN index. The rules file, `config.toml` and the ledger are trusted input.

**Result: no finding, and no NEEDS-HUMAN item.**

## What I checked

I ran the shipped code with `beancount`, `scikit-learn` and `pytest` in a scratch environment. The new module passes there (81 passed). The probes below used synthetic data only.

- **A booking without approval.** The step writes only classification columns (`src/autobook/staging.py:1245`). It writes no decision column and nothing to the ledger. A row is pre-marked only if every gate is recorded as passed (`may_premark`, `src/autobook/pipeline/review_file.py`), and no gate result is staged, so every row stays `?`. The probe's review file showed only `?`.
- **A review that shows something other than what is approved.** A change to the disposition, reason, account, splits, method or rule ID raises `revision`, with NULLs compared by `IS NOT` (`src/autobook/staging.py:1265`). The tests refuse a stale review (exit 3) for a changed account, split, rule ID and queue reason, and for a row's first proposal. `confidence` is the documented exception.
- **A memo that forges a review row or crashes the run.** I ran 12 hostile memos through `propose` and `review-file`: an embedded newline with a fake row, a bidi override, U+2028, control-only and blank text, characters that change length in upper case, a known token repeated 2,000 times, and two `CRED+` tags. All exited 0, none added a row, and the double `CRED+` memo gave no creditor ID.
- **Money.** Splits stay in integer cents. Amounts at both ends of SQLite's 64-bit range split exactly. Lines of 0.00, 0.01 and exactly the fixed part queue as `split-mismatch` and never get a 0-cent posting. `confidence` is the only float, and it is not on a monetary path.
- **Resource exhaustion.** I ran 13 repeated-text shapes under each of the three package profiles, at 50,000 and 200,000 characters. The slowest run took 0.14 s, with no super-linear growth. A run that added 4,000 lines to about 1,000 pending ones, against 5,000 ledger entries, took about 1 s. User-written profiles are trusted and were not probed.
- **Accounts outside the live tree, or a kNN split.** Rule and kNN destinations go through the engine's check for open date, currency and source account (`src/autobook/pipeline/rules.py`, `_unusable`). Only rules produce splits. Both kNN gates are applied by the index, and the thresholds have no default.
- **Personal data in messages.** A queue reason is fixed text, or an engine code with rule IDs. A refused normaliser profile is not quoted (`src/autobook/pipeline/disposition.py`, `load_inputs`). A `[knn]` fault names the key and not the value.
- **A refusal that changes staging.** The rules file, profiles and thresholds are read before the store is opened. The tests cover an older store left byte-identical and a missing store not created.
- **Test coverage of the reachable path.** The module covers incoming lines, currency holds, rejected statements that must not add a currency, and stale reviews. The hostile-memo cases above are not in it. They exercise the normaliser and the review writer, which this patch does not change, so I do not count that as a finding.

## Note for later work (not a finding, unrated)

- `src/autobook/pipeline/disposition.py`, `_columns`: when kNN or a memo-pattern rule decides an ambiguity-flagged line, the engine returns `pre_markable = False`, but staging gets a plain `create` with no trace of the flag. The brief accepts that `pre_markable` has no column, and today every row is `?`, so nothing breaks. The documents mention this only for stale rules. The pre-marking work (#46) must recompute or store the flag. If it relies on `disposition` and `method` alone, it would pre-mark a flagged merchant, which the threat model rates Medium.

The missing ledger search, transfer pairing and screen are already stated in the brief and the threat model, so I do not raise them again.

<!-- pdca:leaf-complete -->
