# Build notes: issue 297, correlator-pair-staged-transfers (iteration 2)

Base: worktree at `a456d54` (integration branch with #36). Both preconditions hold:
`match_existing` is in `correlator.py`, and the correlator is in `IMPLEMENTED`
(`tests/test_skeleton.py:27`). Line numbers are in the patched tree unless marked "base".

Round 1 rejected three specific points, not the design. So I started from the round-1 patch
and fixed those points; the pairing and settling logic is unchanged.

## What changed since round 1

1. **Overflow at the ends of the calendar.** `_window` (`correlator.py:374`, used at `:342`)
   cuts the reservation window to the days `datetime.date` can hold, with ordinals, as
   `bill_matcher.py:493-498` does. No date lies outside that range, so no line that matched
   before stops matching. Test: `test_the_window_ends_with_the_calendar`
   (`tests/test_correlator.py:180`), at `0001-01-01` and `9999-12-31`, each with an unrelated
   row in the same run, a line on the window's inner day and one a day beyond it.
2. **The untested "counterpart not bookable" branch** (`correlator.py:427`).
   `test_the_other_side_of_a_pair_with_a_fee_is_not_booked_alone` (`:334`) covers a −105/+100
   pair for the ineligible and the unmapped kind. The two "fee left in" cases bind the
   branch. The two "fee split off" cases would also be caught by the reservation loop.
3. **The projection's matched part** (`tests/test_correlator.py:395`). The booked entry now
   counts with both legs, and its applied C line is in C's expected sum. The matched row
   carries a proposal back to C, so the sums are off if the pass creates it. The sums are
   asserted before the list of results.

Also corrected, from the reviewers' notes:
- The `_settle` docstring and ch.5 (`05-building-block-view.md:916-917`) named only the ring.
  They now include a row that only a ring reserves. New test at `tests/test_correlator.py:525`.
- `.oss-scanner/threat_model.md:399-402` now says that two staged sides with different
  amounts, only one proposed into the other's account, both stay create-eligible until #298.

## The whole patch

- `src/autobook/pipeline/correlator.py`: replaces the stub. `TransferRow` `:257`,
  `PairResult` `:280`, `correlate_transfers` `:291`, `_movements` `:385`, `_pair_reasons`
  `:396`, `_matching_lines` `:439`, `_settle` `:449`.
- `src/autobook/staging.py`: docstring `:21-24`, `Reservation` `:439`, `reservations()`
  `:868`, `replace_reservations()` `:1154`, which writes in the caller's transaction. No
  schema change.
- `docs/design/architecture/05-building-block-view.md`: `:831`, `:840`, `:895-922`, `:1428`,
  `:2201`, `:2274`. `09-build-order-and-roadmap.md:49`.
- Outside the brief's list:
  - `tests/test_match_existing.py` (base `:1056-1062`): removed
    `test_transfer_pairing_is_still_a_stub`, which asserts the stub this slice replaces.
  - `.oss-scanner/threat_model.md:88`, `:366`, `:392-402`: it said pairing was not built.

## To check at sign-off

1. **The search has the same overflow, and I left it.** `_in_window` (`correlator.py:218`,
   from #36) still raises for a line within five days of either end of the calendar. The
   brief puts the source-account search out of scope. #232 runs the search first, so one
   such line would still stop a `propose` run there. It fails closed, but on every run.
   It needs its own issue: use `_window` there too, or bound dates at admission.
2. **A row that only a ring reserves is queued with the ring.** This follows the brief's
   "What is left then is queued as a whole". It sits awkwardly with "a line is queued only
   by a reservation that stands at the end". Creating it instead would need a pass that
   finds the cycles first, by my estimate about 20 lines more. It is now documented and
   pinned by a test, so changing the decision means changing that test.
3. **A third account can hold up a whole pair.** With B kept in an A/B pair, a separate
   C −100 → B reservation queues B, and A stays queued. The brief asks for this
   (*Reservations*, "does not release its other side").
4. **Posting accounts are path tuples** (`(("Assets", "Savings"), 10000)`), as
   `rules.Posting` and `staging.load_splits` give them; `source_account` is colon-form.
   #298 and #232 depend on it.
5. **A row in neither `sources` nor `unmapped` raises `ValueError`** with fixed text.
6. Ch.9 cites **#298** for the screen, inferred from the brief's "#298 and #232 use them".
7. INTEGRATION §4: a human must sign off on "a transfer is booked once". The PR says
   `Refs #7`, never `Fixes`.

## Ruled out

- Catching `OverflowError` and queueing the row: this adds a queue reason the brief does not
  have, for a line whose window is well defined once cut.
- Reading `transfers_pending` back to decide: the brief says to recompute, not patch.
- Walking connected components: a pair is isolated exactly when both rows have one partner,
  so a degree check gives the same groups.

## Verification

- `engine/scripts/run-verify.sh`: **C4 PASS**. Green with the fix; without it 52 of 154 fail,
  all in `tests/test_correlator.py`. Run with `PDCA_DEPS_STAMP` on a copy, because the
  instance `.venv` is read-only to me. No dependency changes.
- `engine/nox.sh gate`, run twice on the final tree:
  - **First run failed one test**, `test_review_file.py:1141`
    (`test_hostile_staged_text_renders_its_row_on_one_line`): 3442 passed, 1 failed. The
    assertion is on the exit code and stderr of `autobook review-file`. The log kept only the
    truncated message, so **I do not know the cause**.
  - Second run, nothing changed in between: all sessions green, 3443 passed.
  - 7,500 repeats of that test alone also passed. `review_file` uses neither the correlator
    nor the new staging methods, so I think it is an existing intermittent failure. I have
    not shown that on the base. If C4-ci fails there, look at this first.
- Not run: `C4-testenv-collect` (needs Docker). The new test module imports only the standard
  library, pytest and `autobook`.
- Formatter, linters, types, licences, typos and docs checks pass in both runs.

## Refuting my own test

**(a) Genuine red?** Yes. With the production hunks reverted all 52 cases fail in their test
bodies. Those failures only show that the names are missing, so I also broke single rules in
a copy of `src/`:

| broken rule | failures of 52 |
|---|---|
| none (control) | 0 |
| pair branch "not bookable" removed (survived round 1) | 2 |
| window not cut at the first day / at the last day | 1 / 1 |
| window one day shorter at the end | 3 |
| matched row not excluded (the projection sums fail too) | 3 |
| both sides of a tie kept | 11 |
| ring, and what only it reserves, kept | 2 |
| would-be reservations ignored | 5 |

**(b) Production path?** Yes. Every case calls `correlator.correlate_transfers` with a real
`staging.Store` under `tmp_path` and reads the reservations back from it. Nothing is mocked.

**(c) Fixture includes the fault?** Yes. The unequal ineligible and unmapped sides, both ends
of the calendar, the booked transfer with both legs, rings, chains and ambiguous groups are
all in the input. All data is synthetic. No command calls the pass yet, so how #232 fills
`TransferRow` is not tested.
