**Attacker-reachable inputs this diff touches:** the staged OFX line of a skipped row (amount, date, memo; counterparty or converter), the ledger entries it is searched against (the ledger's other writers), and older review files handed back. All are reached indirectly: the patch adds no parser and no new use of memo text. It sends more rows (`skipped` ones) into the existing disposition step.

## Findings

No finding. Nothing in this diff needs a human security decision.

## What was checked

Paths are in `$PDCA_TARGET`.

- **Approval without the user's consent (would be Critical): not reachable.** `src/autobook/staging.py:1419-1424` always raises `revision`, even where the new proposal equals the old one. The parser refuses a line whose staged revision differs from the listed one (`src/autobook/pipeline/review_parser.py:366`), so an old review with its `s` changed to `a` exits 3. `tests/test_propose_again.py` covers this hostile case with an otherwise unchanged proposal, and checks that staging does not change. The typed-over account goes back only as a proposal; `approved_account` is not written.
- **Decided rows changed or claims released (would be High): not reachable.** The `SELECT` at `src/autobook/staging.py:1411-1413` takes `status = 'skipped'` only. In my probe, `pending`, `approved`, `rejected`, `applied` and `unverified` rows kept every column compared (status, revision, match, source, correction). A skipped row held no claim before (`_CLAIMING`, `src/autobook/staging.py:523`), so clearing its match releases none.
- **Stale match surviving the skip (would be High): not reachable.** `matched_entry` and `match_source` are cleared whatever the source. A leftover `chosen` or `rebound` would otherwise keep the row out of `open_proposals` (`src/autobook/staging.py:934`). The tests cover `search`, `chosen` and `rebound`.
- **Double booking (would be High): no new route.** Rows return before `open_proposals` is read (`src/autobook/cli.py:548-551`), so they go through the same search, FX gate, pairing and screen as other pending rows. Tests cover two lines fitting one entry, an entry another row holds, two candidates, a possible FX leg, a two-currency entry and a trade line. Approving a typed account beside an entry already in the ledger is still possible. That is the documented limit of #317/#299, accepted in the brief (*Open questions*, 3), and is not raised here.
- **Crash or failed run: safe.** The return runs inside the one `propose` transaction (`src/autobook/cli.py:540`). In my probe, an exception raised after `return_skipped` left the rows as they were.
- **Malformed `human_correction`: no crash.** Invalid JSON, a JSON list, a null `saved` and a `kept_edit` without `saved` all return the row with the record unchanged. `kept_edit` is dropped only beside a valid `saved`.
- **Privacy, injection and cost: no change.** The SQL is parameterised. The diff adds no log line, error text, network call or backend input, and no float. The added work is one update by primary key per skipped row. The new tests use invented data.
- **Threat model: matches the code.** `.oss-scanner/threat_model.md` now names `propose` as a writer of these columns, and states two limits: an old review is refused while it holds a returned row's line, and nothing records that a row was skipped, which matters once #46 pre-marks rows.

**How it was verified:** by reading the source, by a synthetic SQLite probe of `Store.return_skipped`, and from the frozen gate logs (C4-verify: 32 of 511 tests fail without the fix, all pass with it). I did not re-run the test suite: `beancount` is not installed for this sandbox's Python.

<!-- pdca:leaf-complete -->
