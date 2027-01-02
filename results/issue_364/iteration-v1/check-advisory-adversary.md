# Adversarial review: issue 364

One concrete refutation: the fix turns a queued line back into a plain `create` (first bullet). The red→green evidence itself holds.

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/correlator.py:579-580` with `:494`: **the new hold un-queues the other side of a same-currency transfer, so that line becomes a `create`.** A line of G that gets the new reason drops out of `_settle(decidable - reasons.keys(), …)`, so its reservation disappears. If its other side in a third account does not post back to G (only one side is ruled), nothing else queues that side.
  - **Failing case**, run through `autobook propose` with sources A (EUR), B (GBP) and G (GBP). Rules: `OVER`→G, `MOVE`→B, `INCOMING`→`Income:Salary`. Lines: A `OVER` -100.00 EUR, G `MOVE` +85.00 GBP, B `INCOMING` -85.00 GBP.
  - **Before the patch:** G's line is `create` to B and reserves -85.00 there; B's line is `queue`, "pending transfer".
  - **After the patch:** G's line is `queue`, "counterpart not bookable"; `transfers_pending` is empty; B's line is **`create` to `Income:Salary`**.
  - **Why it matters:** this breaks the brief's invariant ("No line is proposed as a create while the evidence at hand says that it may be the other side of a transfer"), and it is a regression the patch introduces. The hold covers every opposite-signed line of G within ±5 days, so one EUR line can release several such counterparts. In the same case, approving both rows with `a` is accepted by `decide` (exit 0), which books the movement twice.
  - **Why the tests miss it:** `tests/test_fx_gate.py:3303` (case 9) rules both sides (`MOVE`→B and `BACK`→G), so the pair reason protects B's line. No test has a one-sided rule.
  - **Possible fix, tried on a scratch copy:** also give "counterpart not bookable", by `setdefault`, to the decidable rows that a newly held row `expects`. B's line is then queued, and `test_fx_gate.py`, `test_correlator.py` and `test_propose_classify.py` all still pass.

- `src/autobook/pipeline/correlator.py:579` (minor, no double booking): a line of G that was "pending transfer" only through a reservation now reads "counterpart not bookable". I saw this where B's row is ruled into G, and also where B's row is already **approved** into G. In the approved case the user is no longer told that an approved row books this line. The brief says a row the pairing already gives a reason keeps it, but it also fixes the place of the hold before the kept sides are settled, and that placement causes the change. The sentence at `docs/design/architecture/05-building-block-view.md:1012` ("gives no reason of its own") does not say that reservation reasons are replaced.

- `src/autobook/pipeline/correlator.py:585-596` (minor test gap): removing the `row.gate_held` condition from `_held_into_account_of` leaves all tests in the three modules above green. The condition appears to matter only for `_if_let_in`, which clears `gate_held` but leaves `held_into` set. Nothing pins it.

**Attempted and could not refute**

- **Red→green:** re-run in my own virtualenv. With `src/` reverted, 12 of 386 fail, the same 12 as in `gate-logs/C4-verify.log`; with the fix, 386 pass. The tests go through `autobook propose`, not a re-implementation.
- **A no longer configured:** its held line still queues G's line.
- **A row held only for its one ledger candidate:** it does not spread the hold to other lines of G, as the brief asks.
- **Not re-run:** the full `nox -s gate`. I relied on the C4-ci row for it.

<!-- pdca:leaf-complete -->
