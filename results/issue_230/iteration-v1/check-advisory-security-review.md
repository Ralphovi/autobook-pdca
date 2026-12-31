**Attacker-reachable inputs this diff touches: none in code.** The patch changes three documents and `tests/test_fx_gate.py`; nothing under `src/` changes. The documents make one existing behaviour normative for the review file as handed back (threat model, *Where untrusted input enters*, item 5): a split the user writes on a row the FX-leg gate only queued. The guess that queued the row can come from the kNN tier, which counterparty memo text influences.

## Findings

No finding.

## What I checked

The question was whether the newly normative "MUST accept" lets a booking through that the user did not approve, or puts an amount into an account of another currency. I read this from the source:

- **The offer still limits it.** Only `full` and `no_chosen_match` allow a written split (`src/autobook/pipeline/review_parser.py:93`, `:570`). An `out_of_scope` row gets `no_create` or `no_create_multi` before any other offer is considered, and a row that takes `m` only for its candidate gets `fx_confirmation` (`_offer` in `src/autobook/pipeline/review_file.py`). The two cases in the 0005 definition match this.
- **The gate sees every saved part.** `_decision` passes all written parts to `_gate`, which refuses the file for an excluded leg. A part of unknown currency that the review did not show gives no approval. The comparison is by account, currency and result, so a warning shown for one account does not cover another.
- **No create beside a held entry.** `row.match_held` refuses the file before the gate runs, for a written split too.
- **The amounts and accounts stay strict.** Parts are integer cents, must sum exactly, and cannot go to the source account, an Equity account or an account outside the chart (`_written_split`). No float is involved.
- **The unsafe paths are tested, not only the friendly one.** The new tests cover a part into the account the gate named (exit 5, staging unchanged), a part of unknown currency (pending, edit kept), a shown candidate (no approval), and both refused offers.
- **Privacy.** The new fixtures use synthetic names and accounts. No memo, IBAN or credential reaches a new place.

## Limits of this review

- I could not run the new tests: `beancount` is not installed in this sandbox. The frozen gate log shows the whole suite passing, `tests/test_fx_gate.py` included (`gate-logs/C4-ci.log:75`, `:137`), so nothing here rests on an unconfirmed result.
- Not raised, because the threat model already records them and this patch does not widen them: a row with several candidates can be created beside them until #299, and apply does not run the gate yet (#38).

<!-- pdca:leaf-complete -->
