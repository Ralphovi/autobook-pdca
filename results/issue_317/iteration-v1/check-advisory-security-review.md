Attacker-reachable inputs this diff touches: the review file handed back (accounts and splits typed over, echoed memo text), and OFX line facts (amount, date, memo through the trade rules and the kNN `corrected` rows). It also reads entries saved by the ledger's other writers, through the `match_existing` search.

No Critical, High or Medium finding. One availability finding, confirmed by running it; it fails in the safe direction.

## Findings

- NEEDS-HUMAN [human] — **Low at most (the scale has no entry for it): a kept edit whose account has an unknown currency cannot be approved or changed once one entry fits the line.** `src/autobook/pipeline/disposition.py:739`, with `:343` and `:607`; the refusal is at `src/autobook/pipeline/review_parser.py:959`.
  - **Input and who controls it:** the account the user typed, plus an ordinary entry saved by another ledger writer. No attacker is needed.
  - **What goes wrong:** `held_back` is asked before `passed_over`, and it now judges the user's own typed account. The row is therefore staged `match_held`, and `decide` refuses the whole file for any `a` on it, whatever account is typed. The edit persists by design and `?` is a no-op on a `pending` row, so the user can neither accept it nor replace it. Only `s`, `x` or a change to the ledger gets out. On the base, the next `propose` dropped the edit and matched the row to the entry.
  - **Shown by (synthetic, `tests/test_propose_typed_over.py` world):** `configure(A, B)`; `start()`; save `a` with `Assets:Pound` typed over; book `(A, -1000), (Expenses:Fees, 1000)` on the 10th; `again()`. The row is `queue`, "destination currency unknown", `match_held = 1`. Then `a` unedited, `a` with `Expenses:Fees` and `a` with `Expenses:Food` each exit 5, "the entry in the ledger has to be confirmed first". Another `propose` changes nothing. The same steps on the pre-fix base give `match_existing`.
  - **Also:** ch.5 (`docs/design/architecture/05-building-block-view.md:1632`) says the user can accept such a leg as proposed, which is not so here. `tests/test_propose_typed_over.py:325` covers this account only with no entry in the ledger.
  - **Why a human decides:** refusing the create is what prevents a second booking, so loosening it trades safety for a way out. The options are to accept it until #299 and document it as a known limit, or to let the user replace or withdraw such an edit without approving a create.

## Checked, no finding

- **Booking without approval:** a typed row carries no `method` or `rule_id` into the review (`src/autobook/pipeline/review_file.py:792`, `:816`), so `may_premark` cannot mark it `a`. `propose` never writes `status`, `approved_account` or `approved_splits`.
- **Approved differs from shown:** when the proposal changes to the typed account, the revision goes up. A review written before that, or before an entry appeared, is refused with exit 3 (run). Rewriting `human_correction` does not raise the revision, but no review shows that column.
- **Double booking:** I ran both sides of a typed transfer.
  - Other side arriving after approval: "pending transfer".
  - Row queued because the entry does not move the typed account: the other side is queued, "counterpart not bookable".
  - Two entries that fit: both sides are queued.
  - One entry that moves both accounts: both sides match it.
  - An entry a kept edit passes over is still taken by another line of the same amount, once.
- **Known second-booking limit:** `a` beside an entry that does not move the typed account can still book twice. The brief records this as settled by the human (*Open questions*, 3), the threat model states it, and the queue reason is shown in the review. Not re-raised.
- **Typed destinations:** `_edited` checks again that the account is open, allows the currency and is not the source. It is gated as a guess, so it is never `out_of_scope`. A trade line clears the edit.
- **Record handling in `decide`:** I ran approve, reject, skip, retype and withdraw in sequence on one review. `proposed` stayed the classifier's account, each correction was counted once, and only an approved correction reached the kNN `corrected` rows.
- **Privacy and money:** no new log, message, model or network path. The new queue reason is fixed text, and `human_correction` is kept out of `repr`. Amounts stay integer cents, or `Decimal` for ledger movements.
- **Tests:** the bundle's 32 tests pass here with the patch applied.

<!-- pdca:leaf-complete -->
