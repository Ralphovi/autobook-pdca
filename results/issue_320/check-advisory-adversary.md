# Adversarial review: propose-searches-and-correlates (iteration 4)

**Result: the red→green evidence holds, and I found no case where the patch breaks its success criterion.** One finding needs a human scope decision. Paths are relative to `$PDCA_TARGET`; everything ran in a scratch copy, on Python 3.13.

## Finding

- NEEDS-HUMAN [human] — **A transfer side is still proposed as `create` when its counterpart line is queued "ambiguous match", because the ledger may already hold the transfer.** `src/autobook/pipeline/disposition.py:263` and `:422` make the ambiguous line ineligible, but the pairing then queues the other side only if the ambiguous line's own proposal points at it.
  - Reproduced through `cli.main`:
    - The ledger holds a hand-booked transfer A→B of 100.00 on 11 January, and a separate +100.00 into B on 9 January.
    - A's line is `TOSAVE` −100.00 on 5 January. The transfer is six days away, outside the search window.
    - B's line is +100.00 on 10 January.
  - Result: B's line is `queue` "ambiguous match". A's line is an ordinary `create` into B, with a reservation and no comment. Approving it would book the transfer a second time.
  - The outcome depends on what classifies B's line. If a rule books it to A, A's line is "counterpart not bookable". If nothing matches, or a rule books it to an income account, A's line is `create`.
  - The brief asks for the pairing as built, so this is not a slip by the builder. It does strain the brief's invariant ("at most one booking, whether the other evidence is in the ledger or in staging").
  - It is the same kind of gap as the documented one for a *matched* first side, which may be among the findings already deferred. The documented limits (`.oss-scanner/threat_model.md:648`, `docs/design/architecture/05-building-block-view.md:965`) say only "matched an entry", so they do not cover this case. `tests/test_propose_correlate.py:448` asserts the reservations of such creates, so the suite fixes the behaviour.
  - To decide: accept it and widen the two limits, or queue a create whose reservation is for a line the search queued.

## Attempted to refute; could not

- **The red→green proof.** With `src/` reverted, 83 of 247 tests fail; with the fix, all 247 pass. Both match `gate-logs/C4-verify.log`. The red failures are assertions on staged rows, reservations or calls to the ledger, plus one `IndexError`, not import or collection errors. The tests call `cli.main` and read SQLite; only case 14 patches `Reading.existing`, as the brief asks.
- **Weak tests, the reason for rounds 1 to 3.** I made 56 single-change mutants of `disposition.py`, `cli.py`, `staging.py` and `review_file.py`; 54 were killed. From reading the code, the two survivors do not change behaviour:
  - Dropping `not queued` at `disposition.py:422`: the other two conditions, or the removed-source check, already cover each such row.
  - Treating a `chosen` or `rebound` row as unmatched: it has no postings in either case, and nothing is written to it.
- **Double booking, repeat runs and order.** 8,000 random worlds passed, half of them with frequent approvals. They mixed hand-booked entries, splits, trade rules, a source with two currencies, and approved or applied rows.
  - No pending create shared an exact-amount movement with another create or an unmatched approved row.
  - No entry was claimed twice for one account, and a second run changed nothing.
  - Where nothing had been decided, a fresh store given the same files in another order gave the same dispositions.
  - The same check does fail on mutants that remove the approved-row protection. It does not cover rows matched to the ledger, which is where the finding above lies.
- **The second pairing pass** (`disposition.py:427`). I looked for a row that keeps an "ambiguous transfer" reason in the first pass and becomes `create` in the second. There is none: every row of such a group is ambiguous, so none of them is taken out.
- **Cost on a large ledger.** 1,000 pending lines against 13,000 entries took about one second.

The other gate results I read (`C4-ci`, `T2-threat-model`) are consistent with their logs. I did not re-run the full `nox` gate.

<!-- pdca:leaf-complete -->
