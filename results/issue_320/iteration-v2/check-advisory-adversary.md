# Adversarial review: propose-searches-and-correlates

I ran the bundle's two test modules on a scratch copy of the target: 189 passed. I did not re-run the red leg; `gate-logs/C4-verify.log` shows 41 of 189 failing with the production change reverted, on assertions, with no collection error. The tests go through `cli.main`, the production path. Two findings.

- NEEDS-HUMAN [human] — **B's side is still proposed as a second booking of A's line once A's line is in the ledger.** `src/autobook/pipeline/disposition.py:479` (`_behind_approved`) holds B's line only while A's row is `approved`. Reproduced through the CLI:
  - *Approved, then applied.* A's −100.00 is approved to `Expenses:Food`. B's +100.00, which a rule books to A, is "pending transfer". I then set A's row to `applied` with SQL (no writer exists yet) and put its entry in the ledger. The next `propose` turns B's line into `create` to A, so the hold ends as soon as the first booking is real.
  - *Matched.* A's −100.00 matches a hand-written A/Food entry. B's line is `create` to A.
  - *Ambiguous.* A's line is queued "ambiguous match" on two such entries. B's line is `create` to A.

  Booking B's line moves A by −100.00 a second time for one bank line. The brief's invariant is at most one booking "whether the other evidence is in the ledger or in staging". The screen misses it: B's own account has no entry, and in A the entry comes from A's own line (applied) or has no `autobook-id` (by hand).

  The matched case is disclosed (`.oss-scanner/threat_model.md:647`), and `tests/test_propose_correlate.py:708` asserts the `create` as correct. The applied case is not disclosed. To decide: accept this as a limit, add the applied case to the documents and give it an issue before the writer (#38), or extend the hold to lines of A that the ledger already accounts for.

- NEEDS-HUMAN [impl] — **Three inputs of the pairing and the screen can be broken with no test failing.** I made each change alone. The two bundle modules stayed green, and so did the other test modules that run `propose`. A probe for each passes on the shipped code and fails on the mutant, so the code is right and only the tests are missing.
  - `src/autobook/pipeline/disposition.py:440` and `:457`: `configured` replaced by `sorted(configured)`. The brief requires configuration order. The only test that configures B before A (`tests/test_propose_correlate.py:640`) has an approved side, which decides the result by itself. Add: sources configured B, A, with both sides pending. Expect `FROMCHECK ONE` to be `create` and `TOSAVE ONE` "pending transfer".
  - `src/autobook/pipeline/disposition.py:512`: `"liabilities"` dropped from the screened accounts. The test ledger opens no liability account. Add: an entry created from B's line moves `Liabilities:Card` by +105.00, and a line of A of −98.00 is booked there by a rule. Expect "transfer amounts disagree"; the mutant gives `create`.
  - `src/autobook/pipeline/disposition.py:412`: `== {record.currency}` weakened to "has one currency". Only the several-currencies case is tested for an approved row (`tests/test_propose_correlate.py:772`). Add: a EUR line of A approved to `Assets:Pound` (GBP). Expect no reservation.

Attempted and could not refute:

- **An ambiguous group resolved by the second pairing pass** (`src/autobook/pipeline/disposition.py:457`): by reading, every decidable row of such a group has the same reason, so none is taken out and none becomes `create`.
- **An unrelated approved row of the same amount beside a real transfer**, in both configuration orders: A's transfer side stays `create` and B's is "pending transfer".
- **An approved create over a matched row**: `decide` clears `matched_entry`, so the row takes part in the pairing.
- **A source whose only currency is "X."**, which the `existing` request would refuse: admission rejected the statement in my probe, so no search was built.
- **The other wiring**: mutants of the claims, the unverified set, validated claims, first unapplied line, origins, the approved and matched flags and the revision comparison were all killed.

<!-- pdca:leaf-complete -->
