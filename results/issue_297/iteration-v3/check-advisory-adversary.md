# Adversary: correlator-pair-staged-transfers (iteration 3)

I could not refute the fix itself. No input I tried makes the current code break the brief. I found one hole in the test evidence and one gap in the interface for the human.

## Findings

- NEEDS-HUMAN [impl] — **No test covers a row that posts into two of the user's other accounts, and breaking that case books a line twice.** The brief says a kept create holds "one `transfers_pending` entry per such account". Every row in `tests/test_correlator.py` posts into at most one other account of the user's. The closest cases are two legs to the *same* account (`tests/test_correlator.py:121`) and a leg to the row's own account (`:229`). I made three single changes in a scratch copy, and all 56 cases still passed each time:
  - `src/autobook/pipeline/correlator.py:346`: build a reservation for the first account only.
  - `src/autobook/pipeline/correlator.py:364`: store only the first reservation of each kept row.
  - `src/autobook/pipeline/correlator.py:411`: look for counterparts in the first account only.

  Concrete case: `a` = A −200.00 → (B +100.00, C +100.00), `b` = B +100.00 → Income, `c` = C +100.00 → Income. The patch gives `a` create, `b` and `c` "pending transfer", and two reservations. With the `:346` change, `c` comes back as `create`, so the C movement is booked twice. For `:411`: `a` = A −205.00 → (B +100.00, C +105.00) and `c` = C +100.00 → A −100.00. The patch queues both as "transfer amounts disagree". The changed code returns `create` for `a`. Fix: add both cases, and assert both reservations in the first one. The production code is correct here; only the proof is missing.

- NEEDS-HUMAN [human] — **A line that the `match_existing` search *queued* has no defined place in this pass's input.** `MatchResult.disposition` can be `"queue"`, for example for an ambiguous match (`src/autobook/pipeline/correlator.py:70-76`). `TransferRow` has only `matched` ("resolved as `match_existing`") and `eligible` ("the FX-leg gate's result") (`:263-267`). By those definitions such a row is passed as `eligible=True, matched=False`. It can then come back as `create` and hold a reservation that queues its counterpart, although the ledger may already hold its entry. Passing it as `eligible=False` avoids that, but stretches the documented meaning and queues the counterpart as "counterpart not bookable". The brief fixes the field names and does not mention this case. Nothing calls the pass yet, so nothing is wrong today. Decide which way #232 must pass these rows, and record it there or in the docstring.

## Attempted and not refuted

- **Red→green.** The green leg reproduces here: 56 passed in `tests/test_correlator.py` on a copy of the target. I did not re-run the red leg. The frozen log (`gate-logs/C4-verify.log`) shows 56 failures inside test bodies, with no setup or collection errors. That red only shows that the names are missing, which the brief allows, so I relied on mutation instead. The tests call the production function and a real SQLite store.
- **Mutation, 28 real changes to `correlator.py` and `staging.py`.** 23 were caught, including the "counterpart not bookable" branch that iteration 1 found untested (`src/autobook/pipeline/correlator.py:430-431`). Three survivors are the finding above. One is equivalent: in `_settle` (`:473`), testing against `waiting` alone gives the same result. The last, `<= 0 <=` in the sign test (`:416-418`), differs only for a zero-amount line.
- **Order dependence and double booking.** I ran 6,000 random sets of 2 to 6 rows over three accounts, with fees, bare, ineligible and matched rows, each in three more shuffled orders. The results and reservations never depended on the order, every holder was a `create`, and no `create` matched a standing reservation.
- **Iterations 1 and 2.** The calendar ends and the ±2⁶³-cent limits are handled (`:343-350`, `:378-386`) and tested. The projection test now counts both legs of the already booked entry (`tests/test_correlator.py:435`).
- **Two staged sides that both stay `create`.** A −105.00 → (B +105.00) with B +100.00 → Income gives two creates. This follows from the brief's definition of a pair (each side proposed into the other's account), and the patch states it in `.oss-scanner/threat_model.md`. It is a known limit, not a defect of this diff.
- **Two unrelated transfers in one window.** A→B 100.00 and A→B 500.00 within five days, with both B sides staged, queue all four rows as "ambiguous transfer". Proposal 0005 §10.3 requires this, because pairing ignores amounts. It is safe, but it will add manual work for anyone who makes frequent transfers.
- **Zero net movement.** A row with +50.00 and −50.00 to B reserves 0 cents there (`src/autobook/pipeline/correlator.py:347`), so a 0.00 line in B is queued. This is contrived and errs towards queueing, so I ask for no change.

<!-- pdca:leaf-complete -->
