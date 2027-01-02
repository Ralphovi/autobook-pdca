# Adversarial review — issue 370

Result: the red→green evidence holds, and the fix holds for the eight cases of the brief. One narrow input still gives the old behaviour. All runs were on a scratch copy of the target (beancount 3.2.3); "pre-fix" is the base `review_file.py` under the new tests.

## Finding

- NEEDS-HUMAN [human] — `src/autobook/pipeline/review_file.py:1371`: where the destination's currencies change **and** the account is no longer open on the row's date, the review still shows no gate result, and `a` is left out with exit 0. That is the symptom of the second direction, and criterion 3 asks for exit 5.
  - **Failing case (run):** a rule with `auto = false` into `Assets:Deposit` (`open … EUR`), two ordinary entries, one line of 5 January; `propose` stores `[]`. Then the `open` names `GBP` (or no currency) and `2026-01-01 close Assets:Deposit` is added. `review-file` shows no `FX gate:` comment and offers `no_chosen_match`. `a` gives exit 0 and "left as it was, the FX-leg gate's result is not the one the review showed". The same happens with `Assets:Savings`, closed, once the configuration lists GBP for it.
  - **Cause:** `_legs_now` leaves out an account that is not open unless a stored leg names it, but `decide` gates it anyway and compares the results first (`src/autobook/pipeline/review_parser.py:954`).
  - **Impact is low:** nothing is booked, pre-fix code does the same, and ch.5 states the rule (`docs/design/architecture/05-building-block-view.md:2009`).
  - **Why a human decides:** the filter is there for case 6. A kept edit into an account closed before `propose` must keep its review unchanged. That row has the same mismatch with no change at all: `a` gives exit 0 and advises another `propose`, which changes nothing (also on pre-fix code). So the brief's "`decide` no longer finds a difference" is not true of accounts that are not open. Accept this as a known limit, or open a follow-up that has `decide` check "not open" before it compares the gate results.

## Attempted and not refuted

- **Red→green evidence.** Reproduced: 15 tests of `tests/test_review_candidates.py` fail on pre-fix code, the same 15 as in `gate-logs/C4-verify.log`, and pass with the fix. They run the real `propose`, `review-file` and `decide` commands. Only the C231 test sets staging with SQL, as the brief allows. `test_an_account_closed_since_propose_is_still_gated` (`tests/test_review_candidates.py:2888`) and `test_an_account_propose_left_out_of_the_gate_stays_out` (`:2900`) pass before the fix too: they are guards, not evidence. The second does not mark the row `a`, so it does not show the mismatch above.
- **Case 6, no change since `propose`.** I logged every call in which `_legs_now` differs from the stored legs, order included, over the whole suite (5033 passed, 16 skipped). It differed in 15 tests, each of which changes the chart or configuration after `propose`, or sets a proposal with SQL.
- **One candidate that section 7 only offers** (an entry that also moves GBP, or one into an account with two currencies), gate released (`review_file.py:782`). The offer becomes `fx_confirmation`, the comment names the `m` line, `m` is accepted and `a` refused. No dead end.
- **One candidate, gate released, then the entry deleted or a second one booked** (`review_file.py:782`). The comment sends the user to `propose`. With a second entry, the next `propose` stores an ordinary ambiguous row.
- **A destination typed over and kept, then a review without `propose`.** The result is the same as on pre-fix code.

## Known limit, no action asked

- `src/autobook/pipeline/review_file.py:1375`: a discarded split is gated again only on the accounts its stored legs name. With a split into `Assets:Savings` and `Assets:Deposit`, where `Deposit` gains EUR and `Savings` gains GBP after `propose`, the review shows no gate result, while the next `propose` holds `Savings`. Staging does not keep the discarded parts, the brief decided on this rule, and the row shows `(none)`, so it cannot be approved without typing an account.

<!-- pdca:leaf-complete -->
