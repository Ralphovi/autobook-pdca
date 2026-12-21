# Adversarial review: reader-existing-core (iteration 4)

I attacked three things: the red→green evidence, the fix itself (with probes and single mutations), and the reviewer's claims. Only one finding needs a human. The rest are refutation attempts that failed, listed so the human can see what was tried.

## Finding a human must adjudicate

- NEEDS-HUMAN [impl] — `src/autobook/book/reader.py:241-247` and `:922-926` → `src/autobook/contracts.py:301` (`ExistingAmount.__post_init__` → `_currency`, regex at `contracts.py:147`).
  - **What breaks.** A clean load can still abort the whole `existing` request because of one plugin transaction. That is the class the human ruled on in iteration 3: a plugin's balanced transaction, with a value Beancount's types allow, must not abort the request.
  - **Why.** `ids` is built for every eligible transaction that has a valid ID, whatever the request asks. Each posting goes through `ExistingAmount`, and its currency must match the hand-written-ledger regex `_CURRENCY`. Beancount's `Amount.currency` accepts any `str`, and the load does not check a plugin's currency spelling.
  - **Failing case** (reproduced against `$PDCA_TARGET` src with Beancount 3.2.3):
    - A plugin adds a balanced transaction dated `2025-01-02` with `autobook-id: "AB-0123456789ABCDEFGHJKMNPQRS"` and postings `Aktiva:Girokonto -5.00 eur` / `Ausgaben:Lebensmittel 5.00 eur`.
    - The ledger also has a hand-written `2026-03-02` entry, `Aktiva:Girokonto -10.00 EUR`.
    - `reader.read(...)` is clean (`errors == ()`, and `coa()` builds).
    - `reading.existing(ExistingRequest((ExistingSearch(GIRO, "EUR", -1000, 2026-03-01, 2026-03-31),), ()))` raises `ContractError("currency: not a currency name: 'eur'")`. The March hand-written match is therefore never offered, even though the plugin entry is outside the window and in another currency.
  - **Same class elsewhere.** The other contract checks on carried values can do the same. One is a plugin account component that `_account` refuses (see `contracts.py:625-633`).
  - **Fix.** The previous round's fix for flag and narration is the precedent: carry the entry as loaded. Either check an entry's currency as non-empty text rather than against `_CURRENCY` (the request's own `ExistingSearch.currency` can stay strict), or decide explicitly that a refusal is wanted and document it in ch.5 §5.1. Add a clean-load plugin regression either way.
  - **Likelihood.** Low, since a plugin writing a lowercase commodity is unusual. If the human considers the iteration-3 ruling limited to flag and narration, re-tag this `[human]`.

## Refutation attempts that did not land (no action needed)

- **Red→green evidence holds.** I built a sandbox venv with Beancount 3.2.3 and pytest and re-ran `tests/ledger/test_existing.py`:
  - Patched target: 71 passed.
  - Pre-fix `reader.py`, `identity.py` and `contracts.py` (taken from `HEAD`): 71 failed. Every failure is `AttributeError` for a missing `ExistingSearch`, `ScreenWindow` or `Reading.existing`, as the brief's Falsifiability section expects.
  - The test module imports only modules that already exist and calls `Reading.existing`, the production path. It is not a re-implementation. `gate-logs/C4-verify.log` matches.
- **Mutation probes** (on a sandbox copy):
  - These mutants were each killed by at least one test:
    - dropping the pad filter (`reader.py:783`);
    - a plain `+` instead of `_SUM_CONTEXT.add` (`:820`);
    - a strict candidate window;
    - unsorted tags;
    - claim key always the hash;
    - removing the claim-key-listed check, the screen-count check or the fingerprint check;
    - `* 100` instead of the exact compare;
    - `< 2**63` as the upper bound;
    - removing the `:` check;
    - removing the screen's `moved == 0` skip.
  - Two mutants survived, both trivial and not raised:
    - `type(value) is int` → `isinstance` in `_meta_line` (`reader.py:808`), which only matters for a `bool` line number;
    - removing the duplicate-`net_movements` refusal (`contracts.py:439`), which the reader cannot produce because it builds from a dict.
- **Exact sum at extreme exponents** (`reader.py:763`). `_SUM_CONTEXT.add(1E+999999999999999999, 1)` raises `MemoryError`. But a plugin carrying such a number, or one tiny enough to need that many digits (`1E-999999999999999999`), never yields a clean load: Beancount's own `infer_tolerances` raises `InvalidOperation` inside `reader._load` (`reader.py:348`). That behaviour is pre-existing, not from this diff. Exponents that do load (about ±10^6) sum in milliseconds. Not a refutation.
- **Screen sign.** `debit` means a negative posting. That is stated at `contracts.py` (`ScreenSign` comment) and in ch.5 §5.1, and pinned by `test_only_a_non_zero_posting_moves_an_account`, so it is consistent.
- **Identity change** (`identity.py`, flag/narration may be null). No other `src/` caller of `content_hash`/`encode` relies on it raising. Every previously hashable entry encodes byte-identically, so not bumping `ENCODING` is warranted.
- **Rubric surfaces touched:**
  - *Double-booking*: searches are keyed by currency, candidates carry no file or line, and the result is claim-blind.
  - *Idempotency*: the ID pattern matches `review_file.py:60`.
  - *Boundary*: `beancount` is imported only in `book/`.
  - *Privacy*: the threat model now names payee and narration crossing in process.
  - I found no violations.
- **Verdict claims.** `check-gates.json` reports C4 pass on green evidence I could reproduce. I found no claim there that is unwarranted.

<!-- pdca:leaf-complete -->
