# Adversarial review — issue 355

**Verdict: refuted in one path.** The claims input of the adjustment gives a wrong verdict in both
directions (first finding). The red→green evidence itself holds. I re-ran it in a scratch copy
(beancount 3.x, pytest, no Docker).

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/admission.py:1479-1482`: `_booked_before` drops the
  claims of **every** open row (`again`), but then searches only the lines of the judged run. An
  open row *outside* the run therefore loses its entry to a line inside it. `propose` searches all
  open rows together, oldest first (`src/autobook/pipeline/disposition.py:749-830`), and gives the
  entry to that older row.
  Reproduced through `autobook propose`. The ledger holds +1000.00 on 2025-12-01 and one -15.00
  dated 2025-12-30. Two statements without a closing balance are admitted in this order:
  1 to 5 January with a -15.00 line on 2 January, then 28 to 30 December with a -15.00 line on
  29 December. Staging then has the 29 December row as `match_existing` on that entry and the
  2 January row unmatched. Next comes 1 to 31 January, holding the same 2 January line:
  - closing **970.00** (opens with 985.00, and the ledger has 985.00): **rejected**, with "the
    ledger has 985.00 EUR (1000.00 EUR without the earlier entries that its lines book) … difference
    -15.00 EUR". The ledger is right, and the user is told to correct it.
  - closing **985.00** (opens with 1000.00, and the ledger has 985.00): **admitted**. This breaks
    the brief's invariant that no statement is admitted that disagrees with its ledger.

  The brief asks to leave out "the claims of the rows whose match this run finds again", but here
  that match is never found again. One fix: search the source's other open rows along with the
  run's lines, in the same order, and count only the run's lines in the adjustment.
  `test_a_pending_match_of_a_line_outside_the_run_does_not_hold_the_entry`
  (`tests/test_opening_balance.py:365`) covers only an outside row *later* than the line. It needs
  a twin with an earlier one, in both directions.

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/admission.py:1486`: nothing tests the "dated before
  `coverage_start`" half of criterion 5. With `and entry.entry.date < first` deleted, all 32 tests of
  `tests/test_opening_balance.py` still pass, and so does the rest of the suite (the one failure
  is explained under *Evidence*). The code is right, but a regression would refuse the most
  ordinary case: a payment the user has already booked *inside* the period. With the mutant, a
  ledger of 1000.00 plus -15.00 on 2026-01-05 rejects January closing at 985.00; the patch admits
  it. The `on-the-first-day` case (`tests/test_opening_balance.py:178`) misses it, because its -7.00
  entry matches no line. Add a test with an in-period entry of the line's own amount.

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/admission.py:1435`: the guard `if line.amount_cents`
  is untested. Without it, a judged statement with a 0.00 line raises an uncaught `ContractError`
  ("amount_cents: must be non-zero") out of `propose`, and the suite stays green. The patch handles
  such a statement correctly today. One test with a zero line pins it.

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/admission.py:1480`: nothing shows that the *remaining*
  claims count. With `claims = []`, `tests/test_opening_balance.py`, `tests/test_admission.py` and
  `tests/test_balance_chain.py` all pass (412). The brief requires that "the other claims … count as
  they do there". Add a case where an **approved** row outside the run holds the entry, so that a line
  inside it must not take the entry out.

## Evidence

- **The red→green is real, but the gate's headline number overstates it.** `check-gates.json` says
  "488 of 1009 failed". In `gate-logs/C4-verify.log`, 466 of those are in the five edited contract and
  correlator test modules, nearly all with `TypeError: ExistingRequest.__init__() got an unexpected
  keyword argument 'balance_queries'`. They show a changed signature, not the defect. The proof is the
  22 failures in `tests/test_opening_balance.py`. I got the same 22 failed / 10 passed without the
  fix, and 32 passed with it. 21 of the 22 go through `cli propose`, the production path; the other
  (`test_the_balance_crosses_the_boundary_as_a_contract`) fails only on the missing name.
- In my copy `tests/test_review_file_cases.py` has one failure, also on the unmodified patch. Its
  nested `pytest --collect-only` cannot import the package in my environment. The gate's run is
  green, so I do not count it.

## Attempted and not refuted

- A balance dated before its period is rejected earlier (`admission.py:1052-1053`), so the
  "every day covered" test cannot pass vacuously.
- Judging a rejected file again in `_scan_rejected` keeps the mismatch's reason and its values on
  standard error: only `DOES_NOT_RECONCILE` has its detail replaced.
- An entry fitting several lines, two candidates for one line, a pad, a sub-account, another currency,
  an invalid bookmark and a periodless first call all behave as the brief says.
- Neither the stored reason nor `--json` carries an account or an amount.

<!-- pdca:leaf-complete -->
