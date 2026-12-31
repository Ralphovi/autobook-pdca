# Adversarial review: correlator-pair-staged-transfers (round 2)

**Verdict: not refuted.** The pass does what the brief says on every input I tried, and I found no defect for the builder. One finding is for the human: a case where the brief's own rules leave its stated invariant unmet.

## For the human

- NEEDS-HUMAN [human] — **A side queued as "ambiguous transfer" or "transfer amounts disagree" reserves nothing, so a misclassified second side stays create-eligible** (`src/autobook/pipeline/correlator.py:357`). Concrete case, run against the patch: two identical transfers in one week, with one credit misclassified. `a1` and `a2` = A −100 → B, `b1` = B +100 → A, `b2` = B +100 → `Income:Pay`.
  - Result: `a1`, `a2` and `b1` are queued "ambiguous transfer". `b2` comes back as `create`, and there are no reservations.
  - `b2` is the other side of a staged transfer, and its entry does not represent both movements. The brief's *Invariant to restore* says that the create-eligible side must.
  - With only one A row and no `b1`, the same `b2` is queued "pending transfer". A second transfer therefore removes the protection. An ineligible A row also protects it ("counterpart not bookable", `correlator.py:350-355`).
  - The patch follows the brief here ("A queued row holds none, and a line is queued only by a reservation that stands at the end"), so this is a design decision and not a builder error.
  - To decide: accept it, or also queue the lines that such rows would have reserved. If accepted, the known gaps in `.oss-scanner/threat_model.md:399-402` should name it. They cover only sides whose amounts differ, and here the amounts are equal. Nothing calls the pass yet, so no booking is affected before #232.

## What I tried and could not refute

- **Red to green.** Reproduced in a scratch copy: 52 of 52 cases in `tests/test_correlator.py` fail on the base and pass with the patch. They call the production function, most with a real SQLite store. The red is weak evidence, though: all 52 fail with the same `AttributeError` on `TransferRow` in the `row()` helper (`tests/test_correlator.py:63`), before `correlate_transfers` is called. The brief allows this, but "52 of 154 failed" in `check-gates.json` shows only that the name was missing. The mutants below are the real evidence.
- **Mutants.** I ran 19 changes to `correlator.py`, one of which (the "ring" one) changed nothing by design. Of the 18 real ones, 15 were caught and 3 survived.
  - Two survivors look equivalent: dropping `not mine` at `:434`, where the kept side's reservation queues the row anyway, and testing only waiting rows in `_settle`.
  - The third is a small test gap: no test covers `account != row.source_account` at `:391`. It matters only for a row that posts back into its own source account, which the design refuses elsewhere. It is not worth a round.
- **Round 1 findings.** All three are fixed.
  - Edge dates: the first and last calendar days are tested, and the window is cut to the calendar (`:374`).
  - The "counterpart not bookable" branch: removing it now fails 2 tests.
  - The projection test: it now counts both legs of the matched entry, and it fails if matched rows are treated as unresolved.
- **Fuzzing.** 30,000 random sets of 2 to 6 rows, with an in-memory stand-in for the store: fees, two currencies, ineligible, unmapped and matched rows. There was no violation of any of these:
  - the result does not depend on the input order;
  - two sides of a pair are never both `create`;
  - a kept side always represents its counterpart's amount;
  - a line that a kept row reserves is never `create`;
  - no ineligible, unmapped or matched row is `create`;
  - every reservation belongs to a `create` row.
- **Cost.** A chain of 800 reservations took 0.02 s, and 3,000 mixed rows took 0.1 s.

## Minor, no action requested

- A row whose postings into another account add up to zero (B +50, B −50) stores a reservation with amount 0, and a zero-amount line of B is then queued "pending transfer" (`correlator.py:340-343`). The error is on the safe side, and the input is contrived.
- Two input rows with the same `proposal_id` collapse into the last one without an error (`correlator.py:329`). Proposal IDs are meant to be unique, so only a caller error could cause it.

<!-- pdca:leaf-complete -->
