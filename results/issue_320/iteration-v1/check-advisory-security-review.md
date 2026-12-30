Attacker-reachable inputs this diff touches: **OFX lines** (amount, date, currency and memo, which now decide the ledger search, the pairing and the screen), **entries of the loaded ledger** (other writers and plugins), and the **typed-over account of a saved review**, read back from staging.

## Findings

- NEEDS-HUMAN [impl] — **High** (a transfer proposed for booking from both statements), `src/autobook/pipeline/disposition.py:453` (`_two_sides`, used by `_behind_approved` at `:434`; the result is dropped at `:239`).
  - **Input and who controls it:** two ordinary OFX lines of one transfer. No attacker is needed: the first side's rule, or the user, names an expense account. The first side's memo is counterparty text and can steer that rule.
  - **What goes wrong:** the pairing keeps a pending create whose reservation names an *approved* line, and answers "pending transfer" for the approved line (`src/autobook/pipeline/correlator.py:392`, `:402`). That answer cannot be written to an approved row, so it is dropped. The guard for this case only fires when *each* side posts into the other's account. An approved side booked to an expense account does not, so the pending side stays `create`. One movement in A then has two bookings, and A would move by -200.00 for a 100.00 payment.
  - **Shown by** (run against the target with the patch's own `Ledger` fixture and `RULES`):
    ```python
    world.proposed(world.lines(A, ("GROCER ONE", -10000, 5)))
    world.approve_one("GROCER ONE")                 # approved to Expenses:Food
    world.proposed(world.lines(B, ("FROMCHECK ONE", 10000, 6)))
    # actual: FROMCHECK ONE is pending / create / Assets:Checking, and transfers_pending
    # holds (Assets:Checking, -10000) for it, although that line is approved elsewhere
    ```
    Control: without the `approve_one` call, `GROCER ONE` is queued as "pending transfer", so only one side is bookable. Approval alone removes the protection. A split posting into A (`PARTS ONE` +101.00: fee 1.00, rest A) gives the same result as `create_split`.
  - **Mitigation today:** nothing writes to a ledger yet, the pending row is shown as `?`, and apply is designed to screen again (#38). The threat model's new text covers only "the approved side of the same transfer", and this case is not among its limits.
  - **Fix direction:** also queue a pending row that the pairing keeps when one of its reservations is for an approved row the pairing does not keep. This does not conflict with brief case 11, where B's line posts to an expense account and reserves nothing in A.

- NEEDS-HUMAN [impl] — **Test gap for the finding above**, `tests/test_propose_correlate.py:590`. `test_an_account_typed_over_away_from_a_source_holds_nothing` covers an approved expense side only where B's line is also booked to an expense account (`FEES`). No test has B's line posting back into A, which is the case that books twice. Add the reproducer above, and its split variant, asserting that B's line is queued.

## Checked, no finding

- **Match over-typed as a create:** a matched row approved with B typed over it loses its `matched_entry`, reserves its counterpart, and B's line is "pending transfer".
- **Extreme amounts:** a line of -2^63 cents is staged and searched without a crash; the search limit includes it.
- **Resource use:** 4,000 unmatched lines took 0.7 s. 3,000 lines that each match an entry took 3.6 s, against 0.5 s for 1,000, so growth is roughly quadratic. 1,000 transfer pairs took 0.4 s. Not out of proportion at realistic statement sizes.
- **Privacy:** the new refusal is fixed text raised `from None`; the review comment is fixed text and names no entry; the new queue reasons are fixed text. The new test data is synthetic.
- **SQL:** `ids_with_status` interpolates only `?` marks; statuses are bound.
- **Approval binding:** a change of `matched_entry` or `match_source` raises `revision`, so an older review cannot approve the row.
- **Boundary and money:** no `beancount` import outside the ledger package, no ledger write, no network call and no float on an amount in the changed lines.

Not re-raised, because the brief or the threat model settles them: a create typed over a matched row (#299, #38), no search for a typed-over account (#317), `queue` instead of `out_of_scope` (#128), and a first side already *applied* as an expense, which the screen does not find by design.

<!-- pdca:leaf-complete -->
