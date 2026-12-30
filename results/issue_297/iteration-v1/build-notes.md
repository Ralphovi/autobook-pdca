# Build notes — issue 297, correlator-pair-staged-transfers

Base: the worktree at `a456d54` (integration branch with #36). Both preconditions held:
`match_existing` is in `correlator.py`, and the correlator is in `IMPLEMENTED`.
Line numbers below are in the patched tree.

## Changes

`src/autobook/pipeline/correlator.py`
- `:4`, `:7-10` module docstring; `:18`, `:24`, `:26-33` imports and `__all__`; `:44-47` the
  four fixed reasons.
- `:255` `TransferRow`, `:278` `PairResult`.
- `:289` `correlate_transfers`. The order is: unknown account refused (`:326`); pairing
  reasons (`:353`); "counterpart not bookable" for lines an unbookable row would have
  reserved, by `setdefault` so the pairing's reason wins (`:360`); rounds (`:362`);
  `transfers_pending` replaced by the kept rows' reservations (`:364`).
- `:379` `_movements` (net per other account, summed in Python), `:390` `_pair_reasons`,
  `:433` `_matching_lines`, `:443` `_settle`.

`src/autobook/staging.py`
- `:21-24` docstring, `:88` `__all__`, `:439` `Reservation`, `:868` `reservations()`,
  `:1154` `replace_reservations()`. The write runs in the caller's transaction, as
  `decide_row` does. No schema change.

Docs
- `05-building-block-view.md`: kept-side rule (`:831-838`), "Built so far" (`:841-844`), the
  pass as built (`:895-923`), the three queue reasons (`:1426-1430`), the schema comment
  (`:2200`), as-built staging (`:2273-2275`).
- `09-build-order-and-roadmap.md:49`: it already said "partly built" (from #36); it now names
  the pass. It cites **#298** for the screen. I inferred that number from the brief's
  "#298 and #232 use them". Please check it.

Outside the brief's list
- `tests/test_match_existing.py` (old `:1056-1063`): removed
  `test_transfer_pairing_is_still_a_stub`. It asserts the thing this slice replaces and
  would turn C4-ci red.
- `.oss-scanner/threat_model.md:88-89`, `:366-367`, `:392-400`: it said pairing was
  "Designed only". This also answers the advisory T2 touch check.

## Judgment calls to check at sign-off

1. **A row downstream of a ring is queued too.** `_settle` follows the brief's procedure
   literally: whatever is still waiting after the rounds is not kept. That includes a row
   reserved only by ring members, although it is not in the ring itself. This sits awkwardly
   with "a line is queued only by a reservation that stands at the end". The alternative is
   to queue only the cycle members and resume the rounds. That needs a strongly-connected
   component pass in topological order, roughly 20 more lines. It would turn such a row
   into a create, so I kept the literal and more cautious reading. No test pins this case.
2. **Posting accounts are path tuples**, not colon strings: `((("Assets","Savings"), 10000),)`.
   That is what `rules.Posting.account` and `staging.load_splits` give, so #232 can pass
   `load_splits(...)` straight in. `source_account` is colon-form, as the brief says.
   #298 and #232 depend on this.
3. **"A line the row would have reserved"** is read as every line matching what the
   unbookable row posts, even when that row also has a pair partner. This errs toward
   queueing.
4. **A row whose account is in neither `sources` nor `unmapped` raises `ValueError`** with
   fixed text. It is a caller bug. Without the check, `sources.index` would raise with the
   account name in the message, or the row would be silently decided.

## Ruled out

- Reading `transfers_pending` back to decide anything. The rows passed in already include
  earlier batches, and the brief says to recompute, not patch.
- A connected-component walk. A pair is isolated exactly when both rows have one partner,
  and every other row with a partner is in a group of three or more. So a degree check on
  the row and its partner gives the same groups.
- An overflow guard on the reservation amount. A split's legs share one direction and sum
  to the line's amount, which already fits SQLite's integer.

## Verification

- `engine/nox.sh gate` on the worktree: success. 3436 tests passed; fmt, lint, types,
  licences, typos and docs passed. After it I made two small edits (one argument to
  `_pair_reasons` with a docstring rewording, and one keyword argument made positional in
  the test). Then I re-ran ruff format and check, mypy (86 files, no issues) and C4-verify,
  but not the whole gate.
- `engine/scripts/run-verify.sh` with my output directory as `PDCA_BUNDLE`: **C4 PASS**.
  Green 147/147; red 45 of 147, all 45 in `tests/test_correlator.py`.
  It first died before any test, because `sync_deps.py` writes a lock in the read-only
  instance `.venv`. I re-ran it with `PDCA_DEPS_STAMP` pointing at a copy of the stamp
  under `$TMPDIR`. The patch changes no dependency.
- Not run: `C4-testenv-collect` (Docker image). The new module imports only the standard
  library, pytest and `autobook`.
- Commit hooks: the target's only hooks are the secret guard. There is no formatter hook.

## Refuting my own test

**(a) Genuine red?** Yes. With the production hunks reverted, all 45 new cases fail inside
their test bodies. But every one fails with `AttributeError` (no `TransferRow`), which only
shows the names are absent. So I also broke 14 rules one at a time in a copy of `src/`
under `$TMPDIR`, and each was caught:

| broken rule | failures |
|---|---|
| group judged by own partners only | 3 |
| "not bookable" overrides the pairing's reason | 2 |
| tie-break reversed | 11 |
| "represents both movements" ignored | 2 |
| a ring kept | 1 |
| no would-be reservations | 5 |
| window exclusive | 1 |
| split legs not summed | 2 |
| row without postings becomes create | 2 |
| `match_existing` row not excluded | 2 |
| same-sign rows paired | 1 |
| queued rows hold reservations | 23 |
| rounds queue by waiting rows, not only kept ones | 1 |
| reservation ignores the amount | 3 |

**(b) Production path?** Yes. Every case calls `correlator.correlate_transfers` and reads
reservations back through a real `staging.Store` under `tmp_path`. Nothing is mocked.

**(c) Fixture includes the fault?** Yes. Ineligible, unmapped, matched, ambiguous, ring,
chain and wrong-currency rows are in the inputs, not filtered out, and the order cases run
every permutation. All data is synthetic. No command calls the pass yet, so nothing here
tests how #232 will fill `TransferRow`.

## For sign-off

Per INTEGRATION §4 this is NEEDS-HUMAN: it implements the hard rule "a transfer is booked
once". The PR should say `Refs #7`, not `Fixes #7`.
