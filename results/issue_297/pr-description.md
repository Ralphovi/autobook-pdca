## Summary
**User impact:** money you move between two of your own accounts shows up on both
statements, and Autobook cannot yet tell that the two lines are one transfer, so
it has nothing to stop the same money being booked twice. No command behaves
differently yet: this adds the check that the import step will call.

This PR adds the pairing of the two sides: one is proposed for booking and the
other is queued for you with a plain reason, whether both arrive in one import or
in two.

Reported in [#297](https://github.com/Ralphovi/autobook/issues/297). Refs #7.

## Motivation
"A transfer is booked once" is a hard rule of the project. The existing search
covers a transfer whose first side is already in the ledger. It does not cover
the case where neither side is booked yet.

## What to look at
The crux is which side is kept. It is the one whose entry accounts for both
movements, for example the side that records the bank fee. If both do, the
account listed first in the configuration wins. If neither does, both are queued.
A line with more than one possible partner queues the whole group.

The code is in `src/autobook/pipeline/correlator.py`. To try it, run
`pytest tests/test_correlator.py`; all its data is synthetic.

Known limits:

- A second side that was proposed wrongly, for example as income, can stay
  create-eligible when the first side is itself queued (so it reserves nothing),
  or when the first side leaves its fee inside the transfer amount. These cases
  need the later duplicate checks (#298, #38), which must cover both before
  anything can be booked.
- The call from `propose` (#232) is not built. It has to pass the saved postings
  of approved rows, and decide how to pass a line that the ledger search itself
  queued.
- The existing ledger search, which this PR does not change, still raises
  `OverflowError` for a line dated in the first or last five days of the
  calendar. The new pairing handles those dates.

## Root cause
`correlate_transfers` was a stub and nothing wrote the `transfers_pending` table,
so no step related the two staged sides of one transfer.

## Fix
- **Pairing:** two rows of two accounts are a pair if each posts into the other,
  in one currency, within five days, with opposite signs. Amounts may differ.
- **Rows that cannot be booked** (not eligible, or of an account no longer
  mapped) are left undecided, and their counterpart is queued.
- **Reservations:** each kept row reserves the line it expects in every other
  account it posts into. They are settled in rounds, so input order does not
  matter; a ring of reservations is queued as a whole.
- **Staging:** `transfers_pending` is replaced whole, inside the caller's
  transaction. There is no schema change.
- **Docs:** architecture chapters 5 and 9 and the threat model now describe the
  pass and its limits.
- **Tests:** the test that asserted pairing was still a stub is removed from
  `tests/test_match_existing.py`.

## Verification
| Claim | Code | Test in `tests/test_correlator.py` |
|---|---|---|
| Equal sides give one create and one reservation | `src/autobook/pipeline/correlator.py:395-433` | `:97`, `:139` |
| The fee-bearing side is kept; disagreeing amounts queue both | `correlator.py:425-432` | `:126`, `:148` |
| Several possible partners queue the connected group | `correlator.py:417-420` | `:258`, `:276`, `:340` |
| A later line is caught across imports | `correlator.py:346-364`, `436-444` | `:406`, `:429` |
| The counterpart of an unbookable side is queued | `correlator.py:353-357`, `421-422` | `:447`, `:477`, `:493` |
| Creates plus matches move each account by its lines | `correlator.py:290-373` | `:600` |
| Reservations are recomputed, in the caller's transaction | `src/autobook/staging.py:1154` | `:653`, `:669` |
| Input order does not matter, including chains and rings | `correlator.py:447-458` | `:713`, `:727`, `:740`, `:753` |

`tests/test_correlator.py` has 80 cases. All of them fail without the production
change and pass with it. Without it they fail because the new input type does
not exist, so that shows the pass was missing rather than testing each rule.
The full `nox -s gate` run is green.

Fixes #297
