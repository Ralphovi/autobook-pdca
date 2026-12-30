# Build notes: issue 297, correlator-pair-staged-transfers (iteration 3)

Base: worktree at `a456d54` (integration branch with #36). Both preconditions hold:
`match_existing` is in `correlator.py`, and the correlator is in `IMPLEMENTED`
(`tests/test_skeleton.py:27`). Line numbers are in the patched tree unless marked "base".

Round 2 rejected one point of the build, not the design. I started from the round-2 patch and
fixed that point. The pairing and settling logic is unchanged.

## What changed since round 2

1. **A reservation amount no line can have.** The OFX parser accepts amounts from -2**63 to
   2**63 - 1 cents (`src/autobook/pipeline/statement_source.py:205-206`). A debit of -2**63
   expects a line of +2**63, which SQLite cannot store, so the insert raised `OverflowError`
   and no row was decided. Such an amount is now not reserved
   (`src/autobook/pipeline/correlator.py:38`, `:347`). This loses nothing: no staged line can
   have that amount, so the reservation could never match one. The debit stays
   create-eligible, and the other rows are decided.
   Tests: `tests/test_correlator.py:200` (the fault, an unrelated row, and a line one cent
   below), `:216` (both ends of the range are still reserved).
2. **The threat model's limits** (`.oss-scanner/threat_model.md:398-404`). The review found the
   sentence on unequal sides wrong: a debit split into +100 and a fee does reserve the +100
   line. It now says when two staged sides are caught, and I ran each case to check it. It
   also names the limit both advisory reviews raised (item 1 below).
3. **A small test gap** the adversary named: a row that posts back into its own account
   reserves nothing there (`tests/test_correlator.py:229`).

Ch.5 also says that such an amount is not reserved (`05-building-block-view.md:914`).

## The whole patch

- `src/autobook/pipeline/correlator.py`: replaces the stub. `TransferRow` `:258`,
  `PairResult` `:281`, `correlate_transfers` `:292`, `_window` `:378`, `_movements` `:389`,
  `_pair_reasons` `:400`, `_matching_lines` `:443`, `_settle` `:453`.
- `src/autobook/staging.py`: docstring `:21-24`, `Reservation` `:439`, `reservations()` `:868`,
  `replace_reservations()` `:1154`, which writes in the caller's transaction. No schema change.
- `docs/design/architecture/05-building-block-view.md`: the *Correlator* section from `:829`,
  the pairing pass from `:895`, the queue reasons, and the two statements on
  `transfers_pending`. `09-build-order-and-roadmap.md:49`.
- Outside the brief's list:
  - `tests/test_match_existing.py` (base `:1056-1062`): removed
    `test_transfer_pairing_is_still_a_stub`, which asserts the stub this slice replaces.
  - `.oss-scanner/threat_model.md`: it said that pairing was not built.

## To check at sign-off

1. **A queued side does not protect its possible second side.** With A -100 -> B twice,
   B +100 -> A, and a second B +100 -> income, the first three are "ambiguous transfer" and the
   last stays `create`. The brief asks for this ("A queued row holds none"), but it leaves the
   brief's invariant unmet there. Accept it, or decide to queue such lines too. The threat
   model now names it.
2. **The search has the calendar overflow, and I left it.** `_in_window`
   (`correlator.py:219`, from #36) raises for a line within five days of either end of the
   calendar. The brief puts the search out of scope. #232 runs the search first, so one such
   line would stop `propose`. It needs its own issue.
3. **A row that only a ring reserves is queued with the ring**, from the brief's "What is left
   then is queued as a whole". A test pins it.
4. **A third account can hold up a whole pair.** If C -100 -> B reserves the kept side B, A
   stays queued as well. The brief asks for this.
5. **Posting accounts are path tuples** (`(("Assets", "Savings"), 10000)`), as `rules.Posting`
   and `staging.load_splits` give them; `source_account` is colon-form. #298 and #232 depend
   on it.
6. **A row in neither `sources` nor `unmapped` raises `ValueError`** with fixed text.
7. Ch.9 cites **#298** for the screen, inferred from the brief's "#298 and #232 use them".
8. INTEGRATION §4: a human must sign off on "a transfer is booked once". The PR says
   `Refs #7`, never `Fixes`.

## Ruled out

- **Cutting the amount to 2**63 - 1.** That would reserve a different amount, which a real line
  can have, and queue that line wrongly. The new test fails on it.
- **Catching `OverflowError`, or skipping the row in `replace_reservations`.** The first
  still loses the batch's reservations. The second would leave the pass and the stored set
  with different reservations.
- **Queueing the debit.** It needs a queue reason the brief does not have.
- **Storing amounts as text.** It needs a schema version, for reservations nothing can match.

## Verification

- `engine/nox.sh gate` on the final tree: all sessions green, 3447 passed. The new tests also
  ran through the `test` session on Python 3.11 to 3.14 before the fix, where only the -2**63
  test failed. The gate itself runs 3.14.
- `engine/scripts/run-verify.sh`: **C4 PASS**. Without the fix 56 of 158 fail, all 56 in
  `tests/test_correlator.py`. Run with `PDCA_DEPS_STAMP` on a copy, because the instance
  `.venv` is read-only to me.
- `gitleaks`, which the commit hook uses, finds nothing in the patch.
- Round 2 saw `test_review_file.py`'s
  `test_hostile_staged_text_renders_its_row_on_one_line` fail once in the full gate, cause
  unknown. It did not fail in my two gate runs. If C4-ci fails there, look at this first.
- Not run: `C4-testenv-collect` (needs Docker). The new test module imports only the standard
  library, pytest and `autobook`.

## Refuting my own test

**(a) Genuine red?** Yes. On the round-2 code the new test failed with the reported error,
`OverflowError: Python int too large to convert to SQLite INTEGER`, raised in
`replace_reservations`. With all production hunks reverted, all 56 cases fail in their test
bodies. Those failures only show that the names are missing, so I also broke single rules:

| broken rule | failures of 56 |
|---|---|
| none (control) | 0 |
| out-of-range amount reserved (round 2's code) | 1 |
| amount cut to 2**63 - 1 instead | 1 |
| range one cent short at the low / at the high end | 1 / 1 |
| a row's own account reserved | 1 |
| pair branch "not bookable" removed (round 1's finding) | 2 |

**(b) Production path?** Yes. Every case calls `correlator.correlate_transfers` with a real
`staging.Store` under `tmp_path` and reads the reservations back from it. Nothing is mocked.

**(c) Fixture includes the fault?** Yes. The -2**63 debit is in the input next to an unrelated
row, with the real SQLite store that raised. All data is synthetic. No command calls the pass
yet, so how #232 fills `TransferRow` is not tested.
