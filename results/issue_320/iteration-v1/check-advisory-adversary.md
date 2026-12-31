# Adversarial review: propose-searches-and-correlates

**Refuted in part.** The red→green evidence holds. The invariant "of one real movement, `propose` proposes at most one booking" does not hold when one side is already `approved`. I reproduced two failing cases through `cli.main`, in a scratch copy of the target.

## Findings

- NEEDS-HUMAN [impl] — **An approved line and a pending create can both book the same movement.** `src/autobook/pipeline/disposition.py:453` (`_two_sides`) requires each row to post into the other's account. The pairing also queues a row that a kept row only *reserves*. If that reserved row is `approved`, its "pending transfer" result is dropped, because nothing is written to an approved row, and `_behind_approved` (`:434`) does not hold the pending row.
  - Failing case, with the module's own `RULES`: `propose` A "GROCER ONE" −100.00 on day 5, which a rule books to `Expenses:Food`, and approve it with `a`. Then `propose` B "FROMCHECK ONE" +100.00 on day 6, which a rule books to A.
  - Result: B's line is `create` to `Assets:Checking` and reserves (A, −10000), the line already approved. `review-file` and `decide` then approve it too, so A's single −100.00 is booked twice.
  - With both rows pending, A's line is correctly queued "pending transfer". Only the approved case leaks.
  - It also happens when a rule named B and the user typed `Expenses:Food` over it, if B's line posts to A. `tests/test_propose_correlate.py:590` covers only a B line that posts to `Expenses:Fees`.
  - `docs/design/architecture/05-building-block-view.md:962` says two sides are caught "if a kept row's postings there add up to the other's amount". That is untrue here.
  - Suggested fix: also hold a pending create whose reservation covers an approved row's line, and add this case as a test.

- NEEDS-HUMAN [impl] — **An approved transfer loses its reservation when an unrelated line arrives, and its real second side becomes `create`.** `src/autobook/pipeline/disposition.py:423` accepts a `queue` result for an approved row, and such a row reserves nothing, although it will still be booked. `_behind_approved` (`:434`) looks only at pending rows the pairing *keeps*, so it misses this.
  - Failing case, extending criterion 10 (`tests/test_propose_correlate.py:552`): approve A "TOSAVE ONE" −100.00 to B, then `propose` B "OTHER ONE" +100.00, which a rule books to `Expenses:Fees`. It is "pending transfer", as required. Then `propose` B "FROMCHECK X" +90.00 on day 7.
  - Result: X and the approved row pair as "transfer amounts disagree", `transfers_pending` is empty, and "OTHER ONE" changes to `create` to `Expenses:Fees` while A's transfer is still approved. B's +100.00 is then proposed for a second booking.
  - From reading the code, "ambiguous transfer" and "counterpart not bookable" on an approved row drop its reservation the same way. I ran only the "amounts disagree" case.
  - Suggested fix: an approved, eligible row's reservations should stand whatever the pairing says of it.

- NEEDS-HUMAN [impl] — **Three inputs wired up by this patch can be broken without any test failing.** I made each change below on its own, and all 174 tests in the two bundle files still passed. A probe test for each showed that the change does alter behaviour. The shipped code is correct in all three.
  - `src/autobook/pipeline/disposition.py:339`: dropping only the claims of the *searched* rows. An ordinary line then cannot take, in the same run, the entry a new trade rule has just released. `tests/test_propose_correlate.py:387` has no second line to show it.
  - `src/autobook/pipeline/disposition.py:492`: passing `[]` for `store.validated_claims()`. A transfer already applied on both sides then queues later creates in B within five days as "transfer amounts disagree".
  - `src/autobook/pipeline/disposition.py:494`: passing `{}` for `origins`. Any entry created from A's own line then queues A's other same-sign creates within five days.

## Attempted and not refuted

- **Red→green evidence.** Reproduced independently: 174 passed with the fix, and 27 failed / 147 passed with the five `src` files reverted, the same counts as `gate-logs/C4-verify.log`. The tests run the production path through `cli.main` and read staging back with SQL. Only the failure tests patch `Reading.existing`, as criterion 14 asks.
- **Other mutations are caught.** Tests fail when the claims are not dropped at all, when `first_unapplied` is emptied, and when any of the three eligibility conditions (`not queued`, `one_currency`, trade line) is removed.
- **Create typed over a matched row.** `decide` clears `matched_entry` on approval (`src/autobook/pipeline/decide.py:398`), so the approved row does enter the pairing.
- **Size.** 3,000 lines with distinct amounts in one statement took about 0.5 s.
- **Unwarranted claim.** The C4 pass is sound for the cases tested, but it does not show that the brief's invariant holds. Every approved-side test uses either reciprocal postings or a B line that does not post to A, and none adds a further B line after the approval.

<!-- pdca:leaf-complete -->
