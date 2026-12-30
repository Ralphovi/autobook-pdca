# Adversarial review: issue 128, FX-leg gate

**Verdict: the core gate stands, but two concrete cases break the behaviour around it.** All probes ran in scratch copies of `$PDCA_TARGET`, through `cli.main`.

- **Red→green reproduced.** `tests/test_fx_gate.py` gives 63 passed with the fix, and 58 failed / 5 passed with `src/` reverted. It goes through the real `propose`, `review-file` and `decide`, not a copy. The "119 of 1022" in `check-gates.json` overstates the evidence: some of those failures only show that schema version 6 or the `fx_gate` column is missing (for example, the four `test_an_account_of_the_lines_currency_only_is_not_held` cases fail with a `KeyError`).

## Findings

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/disposition.py:535`: **`decide` still accepts a create beside the user's own entry when that entry is a real conversion.** The loop skips every result without a `claim_key`. An entry in two currencies comes back as a queue result (`src/autobook/pipeline/correlator.py:176`), so `match_held` is never set.
  - Failing case: a rule with `auto = false` books an EUR line of A to G (GBP). The ledger already holds `A -10.00 EUR @@ 8.60 GBP / G 8.60 GBP`. The row is `queue`, "the entry moves more than one currency", with a held FX leg and `match_held` NULL. `a` with `Expenses:Food` typed over exits 0 and the row is `approved`, so the line would be booked twice.
  - The same row with a single-currency entry exits 5. Criterion 7 asks for that refusal for a row with exactly one candidate whose own postings are held. The base accepts this `a` too, so the patch leaves the hole open rather than creating it. The tests book only single-currency entries by hand.
- NEEDS-HUMAN [impl] — `src/autobook/cli.py:510`, `src/autobook/staging.py:1525`: **the note tells the user to book lines that are already booked.** `out_of_scope_count` counts every pending `out_of_scope` row.
  - Failing case: a rule puts a line out of scope, the user books it by hand, and `propose` runs again. It still says "1 bank line(s) Autobook cannot book; book them by hand". This happens for a single-currency entry (`match_held` = 1) and for a conversion (`match_held` NULL).
  - The note never clears, and following it double-books the line. Criterion 11b wants the number of lines the user *has to* book. `test_propose_says_how_many_lines_it_cannot_book` (`tests/test_fx_gate.py:745`) never books one. A fix that relies on `match_held` alone would miss conversions.
- NEEDS-HUMAN [human] — `src/autobook/pipeline/disposition.py:257`: **hand-booked transfers to an account whose `open` names no currency are no longer matched, in single-currency books too.** `held_back` drops a match for any held leg, "destination currency unknown" included.
  - Case: no rule applies, and the ledger holds a cash withdrawal from A to an asset account opened without a currency. The base gives `match_existing`. The patch gives `queue`, "an entry already in the ledger needs your confirmation", and `a` exits 5. Until #299 the user can only leave, skip or reject the row.
  - This follows proposal 0005 and criterion 7, but the brief's *Impact* section says other rows in such books "are not affected". That is not true for this case, and it can hit every past cash withdrawal. Adding the currency to the `open` directive should clear it (not run), but neither the reason nor a gate comment says so, because the row's own `fx_gate` is `[]`. Accept this knowingly, or ship #299 with it.
- NEEDS-HUMAN [impl] — `src/autobook/pipeline/decide.py:580`: **the "left as it was" notice gives advice that cannot work for an approved row.**
  - Case: approve a row to a EUR account, change that account's `open` to GBP, then run `decide` on the same file again. The base exits 5. The patch exits 0 and says "review it again after `autobook propose`". But `propose` does not touch approved rows and `review-file` does not list them ("nothing to review").
  - The row stays `approved` with a posting the gate now excludes. The notice should say that it is still approved and how to withdraw it.
- NEEDS-HUMAN [impl] — `src/autobook/pipeline/review_file.py:312`: **behaviour the brief asks for has no test.** I broke each line below in turn and the tests stayed green. The first ran against the full suite, the others against the 11 most relevant test modules. A control mutant failed 56 tests.
  - `src/autobook/pipeline/review_file.py:312`: removing `bool(row.fx_legs)` from `may_premark`. The brief requires this refusal (#260).
  - `src/autobook/pipeline/disposition.py:419`: treating a **stale** rule as deciding, which would hide its rows as `out_of_scope`. Criterion 2 names stale rules, but the tests cover only `auto = false`, a flag and kNN.
  - `src/autobook/pipeline/rules.py:704`: dropping the destination that validation discarded for **kNN**. The kNN tests open G without a currency, so this path never runs.
  - `src/autobook/pipeline/fx_gate.py:107`: no longer giving "two currencies" when a line of M goes to a EUR account that is not a source.
  - `src/autobook/staging.py:1357`: a change of `match_held` no longer raising the revision.
- `src/autobook/pipeline/disposition.py:458` (minor, no wrong booking found): when source M is removed from the configuration, a row whose discarded destination was held goes from a stored "FX leg" to `fx_gate = []`. `_kept` rebuilds the postings from columns that never held the discarded destination. `[]` is documented as "ran and held none", which is untrue here.

## Tried and could not refute

- An older review whose row has a new revision still exits 3. The new `left_out` outcome does not hide it, because the parser checks the revision first.
- After an approval, saving an older file with an unknown-currency account typed over returns the row to `pending`, as documented.
- Dropping a held match frees the entry for another line in the same run, and the search loop ends because each round removes at least one row.
- The upgrade treats NULL, `[]` and 0 as equal, so rows with nothing held keep their revision.

<!-- pdca:leaf-complete -->
