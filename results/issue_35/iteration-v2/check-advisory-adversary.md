# Adversarial review: issue 35, reader `existing` contract (iteration 2)

**Evidence re-run.** The frozen C4-verify gate is `unverifiable`. Its log (`gate-logs/C4-verify.log`) shows pytest exit 4: `Unknown marker(s) in '-m' expression: applier`. The harness passes `-m 'not applier'`, but the target registers only `live_paperless` under `--strict-markers` (`target/pyproject.toml:158-161`). That is a harness/config mismatch, not a defect in the fix.

I re-ran the proof myself in a venv in my sandbox (beancount 3.2.3, Python 3.14):
- **Green:** `tests/ledger/test_existing.py` gives 76 passed against `$PDCA_TARGET`.
- **Red:** I reverted `src/autobook/book/reader.py` and `src/autobook/contracts.py` to `HEAD` in a sandbox copy. All 76 tests fail, each with `AttributeError` at call time (`contracts.Search`, `serialise_existing`, `Reading.existing`, …), not with an import or collection error.
- **Production path:** the tests go through `reader.read(...).existing(...)`, not a re-implementation.
- **CI:** `gate-logs/C4-ci.log:46` shows the module ran inside the full gate (2408 passed).

The red→green claim stands.

**Iteration-1 findings rechecked; all four are fixed:**
- A zero-amount search is refused (`contracts.py` `Search.__post_init__`).
- A zero clearing posting no longer sets the flag (`src/autobook/book/reader.py:878`).
- A fingerprint that differs from the content hash is refused.
- Large whole-cent amounts round-trip through `line_cents`.

The `.oss-scanner/threat_model.md:458-467` entry now describes `existing`.

## Findings

- NEEDS-HUMAN [human] — A user-written transaction with a flag other than `*` or `!` is invisible to every section (`src/autobook/book/reader.py:783`, `src/autobook/contracts.py:112`). Beancount accepts `?`, `#`, `%` and `&` as transaction flags, and its loader never generates any of them (`beancount/core/flags.py` lists only P/S/T/C/M plus `*`/`!`).
  - **Reproduced:** the ledger holds `*` entry `AB-01JZ8M3Q6T5W9X2C4V7B1N0PKD` plus a copy with the same ID flagged `?` (and again with `#`, `%`, `&`). It loads with no errors. The contract lists the ID with `count == 1`, and the screen occurrence also has count 1.
  - **Consequences:** a copied entry looks like the only one, which is the property `contracts.py:585` says must never happen (§18.1). If the user flags the *only* Autobook entry `?`, its ID disappears from `ids`. That is the rubric's *Idempotency* "missing entry silently re-created" path once #36/#38 consume `ids`. A hand-written `?` entry for the same bank movement is also no candidate, so the line gets classified and created a second time (*Double-booking*).
  - **Why `[human]`:** the brief settles eligibility as "flag `*` or `!`". The builder followed it, but the brief's own stated intent is "transactions someone wrote in a ledger file", and that intent is better served by excluding the loader's flags (P, S, T, C, U, M) than by allowing two. At minimum, `ids`/`count` arguably should count every transaction that carries the ID, whatever its flag.
- NEEDS-HUMAN [impl] — The settlement branch of the trade-evidence flag still counts a posting that moves nothing (`src/autobook/book/reader.py:880`). Iteration 1 fixed exactly this for the clearing branch (`:878`, `_moves`) but not here.
  - **Reproduced:** an ordinary −42.90 EUR split to Lebensmittel 30.00 and Gebühren 12.90, plus `Aktiva:Broker:Verrechnung 0.00 EUR`, gets `trade_evidence=True`. That sends a valid match to manual review.
  - **Fix:** require `_moves(posting)` on the settlement posting (or decide in a test that a zero leg counts), and add the case next to the zero-clearing test.
- Not a refutation: two non-zero clearing postings that cancel out (+5/−5 EUR) set the flag, and a sub-account of a clearing account (`Aktiva:Broker:Clearing:Sub`) does not. Both match a literal reading of §18.1 ("a posting moves a passed-in clearing account", exact account names), so I don't raise them.
- Unwarranted gate claim: `check-gates.json` reports `"overall": "pass"` while the gating C4-verify row is `unverifiable`. The harness, not the reviewer, produced that, and my re-run supplies the missing red→green. I score it as an evidence gap that is now closed, not as a defect in the fix. The `applier` marker mismatch in the verify script should be fixed separately.

I also tried and failed to break:
- the exact-sum net movement (`_EXACT` context, no zero-start exponent drift)
- currency-scoped matching
- inclusive windows
- the loader-`P` exclusion
- ledger-wide counts within `*`/`!`
- `NetMovement.amount_cents` coherence on parse
- `ExistingContract` count cross-checks
- the `_entries` field mirroring `_loaded` (`reader.py:211`)
- refusal on a load error (`reader.py:223-227`)
- `@@` total-priced postings between known currencies (correctly clear)
<!-- pdca:leaf-complete -->
