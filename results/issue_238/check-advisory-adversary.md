# Adversarial review — issue 238 / reader-existing-bookmarks

**Result: attempted to refute the evidence, the fix and the gate verdicts; could not.** No finding needs a human decision or another Do round. The notes below are optional.

## Evidence

- **Red→green reproduced.** On Python 3.14.4 with Beancount 3.2.3, the three `existing` modules pass at the target (241 tests). `tests/ledger/test_existing_bookmarks.py` alone, on the pre-fix `HEAD` source, fails 93 of 93. The tests go through `reader.read(...).existing(...)` and then parse/serialise (`tests/ledger/test_existing_bookmarks.py:80-104`), so they exercise the production path.
- **The red leg on its own is weak.** In `gate-logs/C4-verify.log` nearly every failure is a missing attribute or key, which the brief accepts for a missing function. It does not show that the tests can tell a wrong implementation from a right one, so I mutated the bookmark block (`src/autobook/book/reader.py:1179-1318`): 15 of 19 mutants were killed. Those include both open/close boundaries, date order, tie fallback, set identity, sign, currency, and smallest `(file, line)`. The four survivors are covered under *Notes*.
- **C4-ci `flaky: true` is not a code flake.** The first attempt failed in the `types` session, on a broken pip download (`IncompleteRead`, `gate-logs/C4-ci.log:44`). The second attempt passed in full (3289 tests). I did not re-run the full gate myself.

## Attempts to break the fix (`src/autobook/book/reader.py:1229-1318`)

- **Handled correctly:** negative zero, arithmetic amounts (`100.00/4 EUR`), thousands separators, trailing zeros (`1.2300`), a tab between identities, a ledger-balance key with no value, a tie with only an invalid earlier directive, and a directive with several faults.
- **Oversized amounts (4,000 to 5,000 digits):** Beancount rejects them as load errors, so they never reach `_whole_cents`.

## Notes (optional, none blocks)

- `docs/design/architecture/05-building-block-view.md:199-200` promises that a directive with several faults gets the **first** listed reason. The code does this, but no test holds it: with the account check and the bank-balance check swapped (`src/autobook/book/reader.py:1242`), all 93 tests still pass. A case such as `2026-07-05 … Aktiva:Bank:Girokonto 1.234 USD` would pin it.
- Two more documented rules have no test. Changing `split(" ")` to `split()` at `src/autobook/book/reader.py:1302`, which would accept tab-separated identities, survives. So does dropping "a directive without a file sorts last" at `src/autobook/book/reader.py:1225`. The fourth survivor, removing the second `isinstance(..., Amount)` guard, only matters for values a plugin mistypes.
- The contract row at `docs/design/architecture/05-building-block-view.md:243` says `existing` carries "every `autobook-reconciled` directive that does not count". Lines 200-201 of the same file say a tie older than the bookmark is not listed. The detailed text matches the code, the brief's criterion 3 and 0005 §11.3 ("latest date"); the row is just looser.
- If one directive repeats `autobook-statement` with two different checksums, Beancount loads it without an error and the reader sees only the last (observed). The bookmark then counts. The reader cannot detect this from the loaded entries, so it is a Beancount limit and not a defect in this patch.

<!-- pdca:leaf-complete -->
