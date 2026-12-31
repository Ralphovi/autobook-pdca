# Adversarial review: correlator-screen-follows-bookmark

**Verdict:** I could not refute the red→green evidence or the implementation of the rule as
the brief states it. One concrete ledger defeats the brief's *invariant* while meeting every
condition of its *rule*. That is a design decision, so it is tagged for the human.

- NEEDS-HUMAN [human] — **A `pad` in the reconciled period hides a new, unreconciled first side, so the transfer can be booked twice** (`src/autobook/pipeline/correlator.py:282`, `src/autobook/book/reader.py:1283`). I ran this case with the test module's own `World`:
  - B has `pad` on day −4 and `balance B 300.00 EUR` on day +1. Its bookmark on day 0 records 300.00 for both the bank and the ledger.
  - *After* that bookmark, a line of A creates the +105.00 entry in B on day 0. No line of B has accounted for it.
  - The loader shrinks the padding by 105.00, so `loaded_balance_cents` stays 30000, `_unchanged` is true, and `screen_creates` returns no finding for B's +98.00 line.
  - With an ordinary opening entry in place of the pad, the balance becomes 40500 and the line is queued ("transfer amounts disagree").

  The builder followed the brief: criterion 5 says the pad counts in the balance. The threat model discloses the limit (`.oss-scanner/threat_model.md:442`), but names no tracking issue for it. It still breaks the brief's invariant, "only where the bookmark proves that a line of the searched account has already accounted for it". It needs a `pad` before the entry and its `balance` after it, so a pad used only for an opening balance is not affected. Decide whether to accept the limit under "a transfer is booked once", or to fail closed where padding posts to the account in the period, which would also change the `apply-in` rule.

## Attempted to refute; could not

- **Red→green evidence.** Re-run here in a fresh environment (Python 3.13, beancount 3.2.3): 417 passed with the fix; 71 failed and 346 passed with the base sources and the new tests, the same counts as `gate-logs/C4-verify.log`. The brief's core cases fail for the stated reasons: case 1 on the finding itself (`tests/test_transfer_screen.py:787`), case 5 on the missing `Occurrence.date`, case 6 on `OverflowError` in `_in_window`. Many of the 71 are only missing-field `KeyError`s, so the count overstates the behavioural evidence, but the core cases do not depend on them. The tests use the real reader, store and correlator.
- **The rule** (`src/autobook/pipeline/correlator.py:271`, `:661`). I compared reader → serialise → parse → `screen_creates` with an independently written oracle over about 42,000 random ledgers: copied IDs, alike entries with and without an ID, several postings to the account, two currencies, identities named by ID and by hash, wrong balances, and unapplied lines around the date. The period was unchanged in about 10,000 of them. There was no mismatch. This run had no pads, no claims and one source-account window per ledger.
- **False refusals by the new cross-checks** (`src/autobook/contracts.py:815`). No contract the reader built was refused in those ledgers.
- **Weak tests.** I applied 24 single-point mutations to the rule, the reader's facts, the contract checks and the staging read; 21 were killed. The three survivors are not defects:
  - Two are in the guards of `_moved_cents` for a posting without a finite number (`src/autobook/book/reader.py:1322`). The four plugin-made postings I tried all stopped the load or the request before that guard mattered.
  - One hard-codes `EUR` in the `unapplied` lookup (`src/autobook/pipeline/correlator.py:279`). The code is correct; no test has an unapplied line under a non-EUR bookmark.
  - A further mutation, removing the size guard before `int()`, did not finish, so it is not counted.
- **Cost of the added checks.** With 10,000 entries with an ID, 30 in transit and 300 windows, `existing` takes 0.35 s against 0.28 s on the base.

Not re-run: the full `nox -s gate`. I relied on `gate-logs/C4-ci.log` for it.

<!-- pdca:leaf-complete -->
