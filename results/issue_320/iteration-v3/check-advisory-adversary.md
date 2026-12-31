# Adversarial review: propose-searches-and-correlates (issue 320)

The red→green proof holds. I found one input that still gets a transfer booked twice, and one line of the eligibility check that no test covers.

## Findings

- NEEDS-HUMAN [human] — **A transfer the user already booked by hand is proposed a second time when the entry is within five days of only one of its two lines.** `src/autobook/pipeline/disposition.py:400` marks the matched side `matched`. It then drops out of the pairing (`src/autobook/pipeline/correlator.py:371`), and its other side is no longer held.
  - **Failing case**, run through `cli.main` with the test module's `RULES`: the ledger holds `2026-01-01 A -100.00 / B +100.00`, written by hand. A's line `TOSAVE` is -100.00 on 01-04 and B's line `FROMCHECK` is +100.00 on 01-08. Result: A is `match_existing`, and B is `create` to A with a reservation for -100.00 in A. `decide` then approves that create without objection.
  - **The mirror case fails too:** entry on 01-10, A's line on 01-04, B's line on 01-09. B matches, and A is `create` to B.
  - **Controls:** with the entry on 01-04, both lines match. With no entry at all, B is correctly "pending transfer". So booking the transfer correctly by hand is what releases the hold.
  - **Why it matters:** this breaks the brief's invariant ("of one real movement, `propose` proposes at most one booking"). Both pieces of evidence are at hand: A's match is made in the same run, and the matched entry itself moves B by +100.00. As specified, apply's repeated search would not catch it either, because it uses the same five-day window around B's line.
  - **The documented limit is narrower than the real one.** `docs/design/architecture/05-building-block-view.md:965` and `.oss-scanner/threat_model.md:648` admit this only for an entry "that does not move the other account". Here it does move it.
  - `tests/test_propose_correlate.py:804` does not settle the question: its entry goes to `Expenses:Food`.
  - **Decision needed:** either hold a create whose reservation is for a matched line when the matched entry also moves the create's own account, or accept the limit and correct both documents. Proposal 0005 §7 does not cover the case, and the brief puts changes to `correlator.py` out of scope.

- NEEDS-HUMAN [impl] — **No test covers the source-account half of the currency check for an approved row** (`src/autobook/pipeline/disposition.py:410`). The shipped code is correct; only the test is missing. I removed `record.source_account` from `touched`, and both bundle modules stayed green (203 passed). The full suite showed no failure tied to the change either.
  - The behaviour does change. Approve a line of `Assets:Multi` (-100.00) that a rule books to A, then hand over A's line of +100.00. Shipped code: A's line is "counterpart not bookable" and there is no reservation. Mutant: A's line is "pending transfer", and the approved row holds a reservation for A of 100.00.
  - Brief step 3 requires this ("a row whose source, or any source account its postings go to"). Pending rows are covered through their hold; `test_an_account_typed_over_to_other_currencies_reserves_nothing` (`tests/test_propose_correlate.py:911`) varies only the destination. Adding the case above closes the gap.

## Tried and not refuted

- **Evidence.** I re-ran both legs in my own environment. With the fix, 203 passed; with `src/` reverted, 52 failed and 151 passed, the same counts as `gate-logs/C4-verify.log`. The tests go through `cli.main`, the real reader and SQLite. Only case 14 patches `Reading.existing`, as the brief asks.
- **Mutations.** I made 24 single changes to the wiring in `disposition.py`, `cli.py` and `staging.py`. 17 were caught. Of the 7 survivors, one is the finding above. Five I judged equivalent or redundant by reading the code, not by a probe each. The last widens the caught exceptions to `ArithmeticError` (`src/autobook/cli.py:357`), which I consider too minor to raise.
- **Second pairing pass** (`src/autobook/pipeline/disposition.py:455`). I looked for a row whose "ambiguous transfer" reason disappears once the rows behind an approved line are removed, leaving it a `create`. By reading, every row in an ambiguous group carries that reason, so none of the group is removed. A probe with such a group beside an approved line agreed.
- **Approved rows.** One approved line with three candidate lines on the other side keeps its reservation, and all three stay queued.
- **Already disclosed, so not raised again:** the hold ends once an approved first side becomes `applied`, and two sides whose rules do not name each other's account can both be created.
- **Scale.** 2,000 pending lines took about 0.3 s per run.

## Limits of this review

- The live paperless tests were skipped, as they need the test environment.
- Each of my two parallel full-suite runs had one failure in `tests/test_rules_accept.py`, a different test each time. The diff does not touch that module, and it passed three times out of three when run alone, with and without the fix. I did not find the cause.
- My first test run was started inside the target and left ignored `__pycache__` directories there. No tracked file changed.

<!-- pdca:leaf-complete -->
