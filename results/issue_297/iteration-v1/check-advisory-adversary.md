# Adversarial review: correlator-pair-staged-transfers (#297)

**Outcome:** I could not refute the production code against the brief. The evidence has two
gaps: one branch that prevents a wrong booking is untested, and part of the projection test
cannot fail.

## Findings

- NEEDS-HUMAN [impl] — **The "counterpart not bookable" branch of the pairing is untested, and removing it books a line that must be queued.** The branch is `src/autobook/pipeline/correlator.py:420-421`. I replaced its body with `pass` in a scratch copy, and all 45 cases in `tests/test_correlator.py` still passed. Every row in the case-7 test (`tests/test_correlator.py:267-284`) has equal amounts, so the reservation loop at `correlator.py:356-360` gives the same reason and hides the branch. The branch matters when the amounts differ by a fee. Concrete case: `x` = A −105.00 → (B, +105.00), `eligible=False`; `b` = B +100.00 → (A, −100.00). The patch queues `b` as "counterpart not bookable". The mutant returns `create` for `b` and stores a reservation for it. The result is the same with `x` in an unmapped account. This is the harm proposal 0005 §7 names ("rather than booked alone, since it may not represent both movements"). Brief case 7 defines a counterpart as "the other side of a pair, **or** a line the row would have reserved", and only the second half is proven. Fix: add the unequal-amount pair for both the ineligible and the unmapped kind.
- NEEDS-HUMAN [impl] — **The matched part of the projection test (brief case 8) is true by construction.** At `tests/test_correlator.py:348` and `:368`, the test adds a hand-written `(A, 5000)` for `t3a`, which is `t3a`'s own line amount (`:342`), so that term cancels whatever the pass does. The comment above the row says the booked entry is "C -50.00, A +50.00", but the C leg is left out. Counting the whole entry, as case 8 asks ("the matched entries move each source account by exactly the sum of its staged lines"), would leave C off by −50.00, because no C line for the first side is in the sums. Fix: count both legs of the entry, and include the already-applied C line in C's expected sum. The equal-amount and fee parts of the test are sound.

## Notes (no action required)

- **The red run shows only that the names are missing.** I reproduced it: 45 of 45 fail on the base, all with `AttributeError: ... no attribute 'TransferRow'` from the `row` helper (`tests/test_correlator.py:63`). The brief allows any kind of failure. But "45 of 147 failed" in `check-gates.json` does not show that each case detects its own defect, which is how the first finding got through.
- **Rows downstream of a ring are queued too.** In the case-11 ring, if `d` also posts +50 to a fifth account E, E's +50 line comes back "pending transfer" with no reservation stored. This follows the brief's "what is left then is queued as a whole" and is the safe direction. The wording at `correlator.py:450-451` and `docs/design/architecture/05-building-block-view.md:916-917` mentions only the ring itself.
- **An ineligible or unmapped line that does not post into B does not queue B's line.** With `x` = A −100, ineligible and no postings, and `b` = B +100 → A, `b` is `create`. This matches the brief's definition of a counterpart, and `x` can never be created, so nothing is booked twice.

## Attempted and not refuted

- **Red→green:** 45 failed on the base source and 45 passed with the patch, run on the host's Python 3.14 against the production `correlate_transfers` and a real SQLite store. `tests/test_match_existing.py` could not be collected here because `beancount` is not installed; for that file I rely on `gate-logs/C4-ci.log` (3436 passed).
- **Invariants:** 3000 random sets of 2 to 6 rows over four accounts, with fees, two currencies, and ineligible, matched, unmapped and unproposed rows. There were no violations of: at most one `create` per pair; a kept side of a pair represents the other's amount; no line exactly reserved by a kept row is created; only created rows hold reservations; no dependence on input order.
- **Mutations:** about 20 single edits to the pass. The tests caught those to the netting of legs, the ambiguity count on either side, eligibility, the unmapped exclusion, both window bounds, the reason order, the settling rounds and the status independence. Other than the first finding, the survivors were equivalent, touched zero-amount or self-posting rows, or concerned reservations and postings into an unmapped account.
- **Boundary:** importing the correlator, which now imports `autobook.staging`, does not load `beancount`.

<!-- pdca:leaf-complete -->
