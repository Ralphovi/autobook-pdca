# Adversarial review — issue 35 / reader-existing-contract (iteration 3)

I reproduced the evidence myself because C4-verify could not. I made a venv in the scratch directory with `beancount` 3.2.3 and pytest, and ran the probes below on the patched source at `$PDCA_TARGET`.

- **The red→green proof holds. The UNVERIFIABLE result is a harness fault, not a fault in the fix.** `gate-logs/C4-verify.log` stops at `Unknown marker(s) in '-m' expression: applier`. The repo runs pytest with `--strict-markers` (`pyproject.toml:158`) and registers only `live_paperless` (`pyproject.toml:159-161`). The verify script's `-m "not applier"` therefore aborts before any test runs. I re-ran the proof by hand:
  - Green: `tests/ledger/test_existing.py` gives **94 passed** with the patch.
  - Red: on a copy where only `src/autobook/book/reader.py` and `src/autobook/contracts.py` are restored to `HEAD`, the same file gives **94 failed**, at call time and not at import.
  - The test's module-level imports are only `contracts`, `identity`, `reader` and `beancount.core.data`, and every new name sits inside a test body or a lambda, so the red leg is a real red. Tests 1–11 all call the production `reader.read(...).existing(...)` path; none of them re-implements it.
  - The harness's `applier` marker filter should be fixed or registered for this repo. That is not this bundle's work.

- NEEDS-HUMAN [human] — **A user-written transaction with any flag other than `*` or `!` is missing from `existing`, which can double-book it.**
  - Where: `src/autobook/contracts.py:109-112` admits only `*` and `!`. Its comment says "Every other flag the loader gives its own transactions", which is not true. The filter is applied at `src/autobook/book/reader.py:783`.
  - Beancount's grammar also accepts the flags `?`, `#`, `%`, `&`, `M` and `R` on a hand-written transaction.
  - Case reproduced: `2026-03-02 ? "hand"` with `Aktiva:Girokonto -42.90 EUR` / `Ausgaben:Lebensmittel 42.90 EUR` loads cleanly, with `errors == ()`. `Search(GIRO, EUR, -4290, 03-01..03-07)` then returns **no candidate**. The same holds for `#`, `%`, `&`, `M` and `R`. The pipeline would then create the line a second time (rubric: *Double-booking*).
  - The same filter hides Autobook's own entries. An Autobook entry that the user re-flags `#` (`autobook-id: "AB-01JZ8M3Q6T5W9X2C4V7B1N0PKD"`) gives `ids == ()`, so the ID looks missing to the pipeline (rubric: *Idempotency*, "a missing entry silently re-created"). It also vanishes from the screen, settlement and trade-evidence sections.
  - Why [human]: the brief itself prescribes "flag `*` or `!`", and that premise is wrong. Proposal 0005 defines no flag rule for eligibility. A human should restate the rule as "exclude the loader's synthesised entries", either by the loader flags `P`/`S`/`T`/`C`/`U` or by the entry having no real source file. The threat-model sentence at `.oss-scanner/threat_model.md:465` repeats the same wrong premise and would need the same correction.

- NEEDS-HUMAN [impl] — **The settlement branch of the trade-evidence flag still counts a posting that moves nothing.**
  - Where: `src/autobook/book/reader.py:880` tests `len(entry.postings) >= 3`. That counts every posting, including zero ones. Line `:877` (`moved`) already drops zero postings for the account test, but not for the count.
  - Case reproduced: `Aktiva:Broker:Verrechnung -42.90 EUR` / `Ausgaben:Lebensmittel 42.90 EUR` / `Ausgaben:Gebuehren 0.00 EUR` gives `trade_evidence=True`. The same entry without the `0.00` memo leg gives `False`; that case is the suite's own `two-on-settlement`.
  - This is the third version of the defect fixed in rounds 1 (clearing branch) and 2 (settlement leg of zero). The test `settlement-leg-of-zero` only covers a zero posting *on* the settlement account, not a zero posting elsewhere that pushes the count to 3. An ordinary two-leg payment would be sent to manual review.
  - Fix: count only postings where `_moves(posting)` is true, and add this case to the test.

- I tried to refute the following and could not:
  - **Net-movement matching** (`reader.py:842-847`): another currency, the other sign, non-whole cents, either side of the window, and −42.90 plus +20.00 inside one account are all tested. The probes agree.
  - **Searches**: `amount_cents=0` is now refused (`contracts.py`, `Search.__post_init__`).
  - **Reader and parser agree**: the reader's `net` text and cents match what `_net_of` recomputes (both use `Context(capitals=1).to_sci_string` and `line_cents`), so a clean load does not trip the contract's own validation.
  - **`ids`**: line numbers move when lines are added above, and content hashes and claim keys stay stable.
  - **Screen**: signs, counts for copied IDs, and the requirement of a valid ID behave as specified. A `pad` `P` entry is excluded.
  - **Load once**: the contract is built from the existing load, with no second load.
  - **Scale**: with 15,000 Autobook IDs, 300 searches and 150 screen windows, the build takes 0.92 s and the JSON parse with full cross-section validation takes 0.75 s. No scalability problem.

<!-- pdca:leaf-complete -->
