# Adversarial review: reader-existing-core (iteration 5)

**Method.** I ran the target tree against the instance's nox venv interpreter (Beancount 3.2.3, `PYTHONPATH=$PDCA_TARGET/src`). `tests/ledger/test_existing.py` gave 86 passed, the same as `gate-logs/C4-verify.log`. The C4 red leg (86 of 86 failed) fails on `AttributeError` because the API is missing, as the brief's Falsifiability section intends. So the red leg alone shows only that the API exists. To test whether the suite pins behaviour, I ran mutants against a scratch copy, and I wrote plugin probes in the scratch cwd.

## Findings

- NEEDS-HUMAN [impl] — The architecture doc and the docstring promise more than the code does. See `docs/design/architecture/05-building-block-view.md:171` ("A zero, and numbers that cancel out, add nothing, at any exponent") and `src/autobook/book/reader.py:842-845` / `:767`. `_exact_sum` pairs numbers only when they have the same `adjusted()` exponent (`reader.py:853-855`). Numbers that cancel across exponents are still added at full scale.
  - **Failing case (reproduced):** a plugin adds a balanced transaction in the March window. Its `Aktiva:Girokonto` postings are `-3.00`, `1E-200`, `-5E-201` and `-5E-201`, which net to exactly `-3.00`. The ledger also holds a hand-written `-10.00` entry. `reading.existing(ExistingRequest((search(-1000),), ()))` raises `decimal.Inexact` at `reader.py:860`. The entry that breaks it is not a candidate, but its net in the searched account has to be computed to rule it out.
  - Under the round-4 ruling an error here is allowed ("a clean error or exact result, never MemoryError"), so the behaviour is acceptable. The sentence is not: #36 and child-2 will build on it.
  - **Fix:** limit the wording to "numbers of the same magnitude that cancel". Alternatively, list a cancellation across magnitudes among the cases that fail the request.

- Advisory, not worth a round on its own: the summation order the docstring specifies ("from the largest magnitude down", `reader.py:845`, `:857`) is not pinned by any test. Changing `sorted(by_magnitude, reverse=True)` to `sorted(by_magnitude)` leaves all 86 tests green; I re-ran this with no bytecode cache.
  - **Concrete case (reproduced):** a plugin entry with Girokonto postings `1E+120`, `-` followed by 120 nines, and `-1.01`, plus `Ausgaben:Lebensmittel 0.01`. Production finds it as a candidate for `search(-1)`. The ascending mutant raises `Inexact`.
  - If the doc fix above goes back to Do anyway, add this entry to `test_a_sum_far_beyond_any_context_is_exact` (`tests/ledger/test_existing.py:673`).

## Refutations I tried that did not hold

- **Round-4 ruling item 1 (plugin currency or account as loaded).** Covered by `test_a_plugin_currency_outside_the_window_hides_no_match` and `test_a_candidate_carries_plugin_currencies_as_loaded`. The request stays strict (`contracts.py` `_currency` is still used by `ExistingSearch`/`ScreenWindow`). I could not refute this.
- **Item 2 (bounded context).** `_SUM_CONTEXT` has `prec=100` and traps Inexact and Rounded (`reader.py:769-778`). Dropping the Inexact/Rounded traps is caught by the suite. `0E-10000000000` and `0E-999999999999999999` next to cash return exactly, with no MemoryError. I could not refute this, apart from the doc overclaim above.
- **Item 3 (CostSpec).** It is refused deliberately with a `TypeError` that has the reader's own message (`reader.py` `_existing_posting`), and the refusal is documented in ch.5 §5.1. An entry the contract would not carry refuses nothing; both directions are tested. I could not refute this.
- **Mutants the suite catches:** a strict lower date bound on the search, a strict upper date bound on the screen, removing the pad filter, removing the zero-partial skip in `_exact_sum`, and removing `moved == 0` from the screen (`reader.py:909`). An early run said the last one survived. That result came from a stale bytecode cache; with the cache cleared, `test_only_a_non_zero_posting_moves_an_account` kills it.
- **A plugin `Cost` with `date=None` on an ID-carrying entry.** The load is clean, but `existing()` raises `ContractError` from `ExistingCost` (`contracts.py` `_plain_date`). I am not raising this: Beancount types `Cost.date` as a required `datetime.date` ("There should always be a valid date", `beancount/core/position.py:38-39`). That differs from the flag and narration case the round-3 ruling covered, where Beancount's types allow `None`.
- **`identity.encode` writes null for a missing flag or narration without bumping `ENCODING`** (`src/autobook/book/identity.py:81`, `:83`). Every entry that has both fields encodes byte-for-byte as before, and such entries were refused until now. So no hash that was ever recorded can change. I could not refute this.
- **Parse cross-checks.** Non-empty `errors` is now refused. A claim key that is an ID must be listed in `ids` with the same entry. Undecodable decimal text raises `ContractError`. All three hold as written.
- **T2.** The threat-model sentence now names `existing` and says it carries payee and narration in process (`.oss-scanner/threat_model.md:462-465`). It is accurate.

Overall I could not refute the fix's behaviour against the brief or the round-4 rulings. The one defect is that the living doc overstates the cancellation guarantee.

<!-- pdca:leaf-complete -->
