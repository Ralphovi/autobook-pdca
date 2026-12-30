**Attacker-reachable or wrong-by-accident inputs this diff touches:** OFX amounts, currencies and memo text (they choose the rule and so the gate result), the ledger's `open` directives and entries (other writers), the review file as handed back, and older staging stores.

One finding.

- NEEDS-HUMAN [impl] — **Critical by outcome (an entry in an account other than the one last approved), but latent: the writer is not built, and it needs a second edit plus a ledger change.** `src/autobook/pipeline/decide.py:246` (with `src/autobook/pipeline/decide.py:414`, `src/autobook/pipeline/decide.py:555` and `src/autobook/pipeline/review_parser.py:916`): **a replaced approval stays in force when the gate leaves the row out.**
  - Input and who controls it: the saved review file (the user), and the `open` directive of a non-source account (any other writer of the ledger).
  - What goes wrong: "typed over" is judged against the *proposal*, not against the approval staging already holds. If the user approved a typed account and then changes the row back to the proposed one, the row counts as not typed over. If the gate's result has changed meanwhile, the outcome is `left_out`, which records nothing. The old approval stands, although the file now names another account. The row is then `approved` for a destination the user has replaced.
  - The notice does not reveal it. It says "still approved", but not that the approval is for a different account than the file shows. `decide` exits 0.
  - Shown by running it (synthetic, on the `Books` world of `tests/test_fx_gate.py`):
    1. A rule proposes `Assets:Euro` (`open` names EUR) for `OVER ONE`, -10.00 EUR.
    2. Save `a` with `Expenses:Food` typed over. The row is `approved` for `Expenses:Food`.
    3. Change the `open` of `Assets:Euro` to GBP, or to name no currency.
    4. In the same review, save `a` with `Assets:Euro` again. Result: exit 0, `approved_account` is still `Expenses:Food`.
    5. Control, without step 3: the same save records `Assets:Euro`.
  - Suggested fix: where an `approved` row is left out and the saved postings differ from the approved ones, withdraw the approval (`pending`) and say so. Keep today's behaviour where they are the same.
  - The test gap: `tests/test_fx_gate.py:1372` covers only an approval of the proposed account itself, so the replaced approval is not tested.

**Checked, no finding**

- **Approving an excluded leg.** An unchanged "possible FX leg", an account typed over, a typed split part and a split the user writes all reach `_gate` before an approval is recorded (`src/autobook/pipeline/review_parser.py:957`). The results shown are compared per account and currency, so a warning for one account does not cover another.
- **Creating beside an entry already in the ledger.** `match_held` refuses `a` whatever account is typed. A store staged before the upgrade is covered through the search's queue reason (`src/autobook/pipeline/decide.py:110`). Several candidates, and the gate at apply, are recorded limits (#299, #38), so I do not raise them.
- **Stale reviews.** A changed gate result raises the revision. The one exception, the first `match_held` after an upgrade, is safe because `decide` reads it from the row, not from the review.
- **Hidden lines.** `out_of_scope` rows are left out of the queue and of `status_counts`, and are reported as a count on standard error.
- **Memo text in the review file.** The new comments hold accounts, currencies and fixed texts, passed through the existing escaping. A memo with encoded newlines, a fake gate comment and a fake row added no line to the review.
- **Privacy.** The new notices carry only counts, row IDs and fixed text. No memo, account or amount reaches standard error, and nothing new reaches a model backend.
- **Money.** The gate adds up integer cents or `Decimal`; I found no float.
- **Resource use.** The repeated search grows quadratically when many lines of one amount compete for one entry: 800 such lines on one day took 0.85 s. That is not out of proportion.
- **SQL.** The one interpolated query (`Store.proposals` in `src/autobook/staging.py`) inserts one of two constants, never input.

I ran `tests/test_fx_gate.py` against the target: 170 passed.

<!-- pdca:leaf-complete -->
