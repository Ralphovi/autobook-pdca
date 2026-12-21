# Security review (advisory) — issue 42, rules file and rule engine

**Attacker-reachable inputs this diff touches:** counterparty memo text, as the normalised token and the creditor ID (`src/autobook/pipeline/rules.py:545-564`, `:660-674`), and the kNN result, untrusted for correctness (`rules.py:651-655`). The rules file itself is trusted by the threat model ("the user's own rules file and config"), but the loader's privacy check and error text are new, so I reviewed them too.

**Verdict:** nothing Critical, High or Medium that is new in this diff. One Low design question for the human and one Low note for the wiring step. No finding needs a rebuild.

## Findings

- NEEDS-HUMAN [human] — **Low** — `src/autobook/pipeline/rules.py:179` (`_SPLIT_KEYS`) and `:758-783` (`_split`): a split template's fixed `cents` has no currency, so it is applied in whatever currency the row has.
  - **Input and who controls it:** the row's currency (the statement) meeting a rule with no `source`. No attacker is needed; a creditor that bills a second account in another currency is enough.
  - **What goes wrong:** a template written for EUR books its fixed part as the same number in USD, and the row is pre-markable. The exact-sum check passes because the remainder absorbs the difference. The destination currency check (`rules.py:717`) only helps when the destination's `open` names currencies.
  - **Shown by:** rule `{ creditor_id = "DE98ZZZ09999999999" }` with `fixed 1250` + `remainder`, no `source`; row `out`, 2000 cents, `USD`, from a USD account, destinations opened without a currency list. Result: postings −2000 / +1250 / +750 USD, `pre_markable=True`.
  - **Why `[human]`:** the schema follows the brief and proposal 0005 §6.1 (`0005-beancount-ledger.md:981-999`), which give a split no currency. Whether to add one, or to require `source` on a split rule, is a file-format decision, and it is cheapest before #179 starts appending to this format. It does not block: the review file still shows every posting with its currency.

- **Low, note for the wiring step, no rebuild asked** — `src/autobook/pipeline/rules.py:615`, `:631`, `:644`: `clearing_accounts` defaults to `None`, and with it the `clearing-account` guard is off.
  - **Shown by:** `classify(row, rules, coa, knn=<accepted, account = the clearing account>)` with the keyword omitted returns `method="knn"`, `pre_markable=True`. So does a memo rule whose `target` is the clearing account. With the mapping passed, both queue as `clearing-account`.
  - **Why it matters:** `.oss-scanner/threat_model.md:389-393` (added by this patch) states the guard without that condition. Nothing calls the engine yet, so nothing is exposed today. A trade line itself fails closed (`no-clearing-account`).
  - **Test cover:** `tests/test_rules.py:1157` covers the guard only with the mapping given.
  - **Suggestion:** when `propose` is wired, make the keyword required so a caller cannot forget it.

## Settled, not re-raised

- **Forged creditor ID** (a `CRED+` the counterparty can place before `SVWZ+`, for example after `EREF+`, reaches tier 1, which stands above the flag). Sign-off of iteration 2 accepted this as a Medium risk for a follow-up issue. I confirmed the diff adds no second extractor: `rules.py:563` calls `mining.read_creditor_id` (`src/autobook/pipeline/mining.py:193-200`), which is the existing `_read_creditor_id` (`mining.py:164-190`) unchanged. `tests/test_rules.py:385-407` covers the smuggled-after-purpose case through the engine.
- **The flag matches a token's start only** (`X PAYPAL .VENDORX` and `PAYPALX …` carry no flag, so a memo rule can pre-mark them). That is `compile_flags` in #186's module (`src/autobook/pipeline/rule_pattern.py:220-240`), fixed by #186's brief and already on the folded base; this diff only calls it (`rules.py:637`). Out of scope here.

## Checked, no finding

- **Flag gate (Medium on the scale).** A flagged token is never pre-markable through a memo rule (also at `priority = 1000`), through kNN, or through both; a flagged trade line is queued. `rules.py:646-657`, `:754`, `:803-804`; tests at `tests/test_rules.py:183-225`, `:1129`.
- **kNN result.** Accepted only when `failed_gates` is empty and `account` is set (`rules.py:651`). An account outside the live tree, not open, in a disallowed currency, or equal to the source account queues the row. A result with a failed gate and an account set is ignored. No split can come from kNN.
- **Money.** Integer cents only: `type(cents) is int` at load (`rules.py:474`), so a float, `inf`, `nan`, `1e2`, a string and a boolean are all refused. Postings sum to zero by construction, with the right signs for `in` and `out`. A zero remainder and fixed postings over the line queue as `split-mismatch`. No float appears in the module or its tests.
- **Rule targets.** Not checked at load, but a target must be an account of the live chart at row time (`rules.py:709-716`), so target text with a newline or a made-up account queues as `account-not-open`.
- **Loader robustness.** About 45 malformed files (wrong types in every field, nested lists, a 5,000-digit integer, 100,000-deep nesting, NUL, BOM, UTF-16, duplicate keys): each is a `RulesError`, none an uncaught exception.
- **Error and `repr` privacy.** No message quoted the pattern or the creditor ID, and none chained tomllib's error, which holds the whole file. `repr` of `Rules`, `Row`, `Classification` and `Posting` shows no account, token, creditor ID or amount (`tests/test_rules.py:1253`).
  - One wording nit: `.oss-scanner/threat_model.md:385-386` says no error quotes "the file's text", but a rule's `id` and an unknown key written in lowercase letters are quoted (`rules.py:354`, `:509`). That matches the `config.py` precedent the brief names, so the sentence overstates slightly; it is not a leak finding.
- **File privacy.** `fstat` and the read use one descriptor (`rules.py:280-293`), so there is no check-then-open race. A directory, a FIFO, a device, a `0644` file and another owner are refused before any parse. A symbolic link is followed and its target is checked, which I take as intended.
- **Side channels.** `rules.py` logs nothing, starts no program, opens no connection, writes nothing, and does not import `beancount`.
- **Fixtures.** Synthetic only: the test creditor ID `DE98ZZZ09999999999`, invented tokens, no IBAN.

One small behaviour worth knowing, not raised: on a trade line, an ordinary rule that agrees with the clearing account but has `auto = false` (or is in `not_auto`) does not hold the row back; only the trade rule's own `auto` counts (`rules.py:815`). Chapter 5's sentence "one such rule is enough to hold it back" (`docs/design/architecture/05-building-block-view.md:1032`) reads as if it would. The destination is the clearing account either way.

## How this was checked

- Read `patch.diff`, `brief.md`, the threat model, and the gate logs (`C4-ci`: gate green, 2141 passed; `C4-verify`: 175 of 228 red without the fix, green with it).
- Ran two probe scripts against the target source, read-only, on the host's Python 3.14.4 with synthetic data. The host has no scikit-learn, so the probes used an import-only stand-in for `TfidfVectorizer`; no kNN index was built, and `KnnResult` values were constructed by hand. Every behaviour quoted above comes from those runs.

<!-- pdca:leaf-complete -->
