# Adversarial review: correlator-screen-follows-bookmark

One attempt broke the rule, through a `pad`. The code does what the brief says there, so the question is for a human. I could not refute the red→green evidence or the rest of the fix.

- NEEDS-HUMAN [human] — **A `pad` can hide a change to the reconciled period, and the screen then leaves out an unmatched first side.** `_with_loaded` sums the loader's padding into `loaded_balance_cents` (`src/autobook/book/reader.py:1344`, `:1355`), and `_unchanged` relies on that balance to notice an added entry (`src/autobook/pipeline/correlator.py:283`).
  - **Failing case, reproduced** with `World` from `tests/test_transfer_screen.py`:
    1. B has a `pad` on day −4, a `balance` of 300.00 on day +1, and a bookmark on day 0 with both balances at 300.00.
    2. A late statement of A then books a transfer that moves B by +105.00 on day 0. The bookmark does not list it.
    3. Beancount shrinks the padding by 105.00. The loaded balance stays at 30000 cents and the load reports no error.
    4. `screen_creates` for B's +98.00 line on day +1 returns `(None, [])`. The entry is not found, and the line stays create-eligible.
  - **Control:** with an ordinary opening entry in place of the `pad`, the same case gives "transfer amounts disagree".
  - **Why it matters:** before this patch the screen queued this line. Once `propose` and apply use the screen, the transfer can be booked twice. The case needs a `pad` whose interval covers the new entry and whose `balance` falls after the bookmark date.
  - **Why it is not the builder's to settle:** brief criterion 5 requires padding to count, and `docs/design/specs/apply-in/v1.md:714-720` compares only balances and does not mention `pad`. Options are to treat the period as changed where such a `pad` spans the bookmark date, or to accept the risk and record it. `.oss-scanner/threat_model.md:433-435` names only a directive that leaves a posting off its list, which is a different case: here the directive was correct when written.

## Attempted and not refuted

- **Red→green.** I re-ran the four changed test modules on the host, with beancount 3.2.3. With the fix, 380 pass. With the four `src/` files put back to the base, 34 fail and 346 pass, the same counts as `gate-logs/C4-verify.log`. The causes are the ones the brief gives: the screen still finds the entry, the contract fields are missing, and `OverflowError` for both calendar ends. Some of the 34 are red only because a new name or field is missing, but cases 1, 3 and 6 fail on behaviour. I did not re-run the full `nox` gate.
- **Tests that pass for the wrong reason.** I made 13 single-line mutations and the tests caught every one. They covered both balance checks, the in-transit count, the date boundaries in the screen, the reader and staging, the hard hold, use of the source's bookmark for a leg, leaving padding out, summing an entry twice, the occurrence date, hash carriers, and `min` against `max` in `first_unapplied`.
- **Bookmark of the wrong account.** `_bookmark` is called with the searched window's account and currency (`src/autobook/pipeline/correlator.py:607`), and the leg test fails if the source's is used.
- **Copied `autobook-id`.** Two copies on or before a bookmark whose balances include both are left out, although `count > 1` still blocks a validated claim. `docs/design/specs/apply-in/v1.md:703` sets the one-entry condition for claims only, so this follows the specification.
- **Cost of the new facts.** `existing` hashes every transaction when a bookmark lists a content hash. On 20,000 synthetic entries that took about 0.10 s, against 0.01 s without one.

<!-- pdca:leaf-complete -->
