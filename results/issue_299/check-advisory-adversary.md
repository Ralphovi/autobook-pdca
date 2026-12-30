# Adversarial review: issue 299, candidate-lines-and-chosen-match

I could not break the fix itself. Two rules it implements can be removed with the whole suite still green. Both are test gaps, not wrong behaviour in the patch.

I re-ran everything in my own environment (beancount 3.2.3), on copies of `$PDCA_TARGET`.

## Findings

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/correlator.py:841` (`taken`, called for G2 at `src/autobook/pipeline/decide.py:882`): **no test holds that this new claim check is per source account.** Replace `(source, currency) == (line.source_account, line.currency)` with `currency == line.currency`, and the whole suite stays green (4611 passed, 1 skipped). The change is not equivalent. Concrete case:
  - The user books one transfer by hand, `Assets:Checking -10.00 EUR` / `Assets:Savings 10.00 EUR`. `propose` matches the Checking line and the Savings line to it.
  - `a` on the Checking row, then `a` on the Savings row. The patch accepts both. The mutant refuses each of them with exit 5 ("another row already claims the matched entry"), so neither side can be confirmed.
  - This is the rubric's *Double-booking* class ("a claim that is not per source account (the second side of a transfer unable to match …)") and the brief's hard rule.
  - `tests/test_review_candidates.py:879` covers only the currency half: two currencies of one account. A test of the flow above closes the gap.
- NEEDS-HUMAN [impl] — `src/autobook/pipeline/correlator.py:933` (`find_shown`, `own`): **no test holds that the user's liability accounts are searched as destinations.** With `("assets", "liabilities")` cut to `("assets",)`, the whole suite stays green (4611 passed, 1 skipped). Concrete case:
  - A rule books a Checking line of -10.00 to `Liabilities:Card`. The ledger already holds `Liabilities:Card 10.00 EUR` / `Assets:Deposit -10.00 EUR`.
  - The patch shows that entry as an `e` line and records the `Liabilities:Card` search in `shown.exact`. The mutant shows no candidate line and no warning, and `a` is accepted as an approved create to `Liabilities:Card`, with the entry neither shown nor bound. That is the invariant the brief sets out to restore.
  - Every destination in `tests/test_review_candidates.py` is an asset account (`B`, `DEPOSIT`). A card case next to `:1053` closes the gap.

## The evidence

- **The red→green proof holds.** `tests/test_review_candidates.py` gives 162 passed with the fix, and 154 failed / 8 passed on the pre-fix source. The failures are inside test bodies, and the tests go through `cli.main`, not a copy of the production code.
- **The gate's "725 of 1392 failed" overstates the proof.** Only 154 of those failures are in the new module (`gate-logs/C4-verify.log`). The other 571 are in existing test files that the patch also edits, for example the shared `World.review` helper, which now passes `--config` (`tests/test_propose_classify.py:310`). Read 154 as the evidence.
- **The 8 tests that pass before the fix** include the guards the brief announces: criterion 13 (`tests/test_review_candidates.py:2384`) and the empty queue of criterion 14 (`:2420`).

## Attempted and not refuted

- **Comments against `decide`.** 4,000 random worlds (hand-booked, copied, edited and deleted entries, duplicate IDs, FX entries, A/B/M sources). No comment promised an `m` or an `a` that `decide --check` then refused, and no unclaimed fitting entry went without a warning.
- **Approvals and claims.** 2,500 random sequences of stale reviews, ledger edits and decisions. No entry was claimed twice for one account and currency, a refused file changed no proposal row, and a non-null `approved` stood in exactly one review for each approved row and in none for any other. One run tripped my own check, not the specification: an identical entry with its own `autobook-id` is a different identity, so G2 rightly accepts the `m`.
- **Hostile ledger text.** Control and bidirectional characters, a 200,000-character narration, a 3,000-character account name and zero amounts with extra decimals all display and can be decided. 200,000 random sums through `_units` were exact.
- **Speed.** 1,600 rows over 1,600 entries: under 2 seconds each for `review-file` and `decide`.
- **Other mutants.** Of 58 applied, 52 were caught by the tests I ran them against. Besides the two above, four survived that subset, and I ask for no work on them: `correlator.py` `find_shown` without the `unverified` set (no row has that status before #38), `decide.py` `_Ledger` with only EUR as a known currency (I found no behaviour it changes), `review_file.py` `_confirming` comparing gate legs without their result, and a constructor check in `Candidate`.
- **A limit, not a defect.** Lines grow as rows times fitting entries. 300 equal lines over 300 equal entries within one window exceed the 4 MiB file limit, and `review-file` exits 2 for the whole queue. 200 rows over 200 unclaimed Autobook entries still fit (3.5 MB). I do not consider this realistic for personal accounts.

<!-- pdca:leaf-complete -->
