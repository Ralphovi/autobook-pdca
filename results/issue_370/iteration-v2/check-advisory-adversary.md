# Adversarial review: issue 370, iteration 2

**Verdict: not refuted for the brief's own scenarios. One narrow state, rows with a kept edit, still shows the round-1 defect, and two guards of the fix have no test.**

I ran everything in scratch copies of `$PDCA_TARGET`, with synthetic data and the suite's own `Books` world.

## Findings

- NEEDS-HUMAN [human] — **The round-1 defect (exit 0 where case 3 wants exit 5) remains for a row with a kept edit that `propose` queued as `account-not-open`.** `src/autobook/pipeline/review_file.py:1370-1377` leaves out every account that is closed now and has no stored leg. Staging records only the code `account-not-open`, not which account it was about. Two cases reproduced, each with two ordinary candidates:
  - *Split:* the kept edit is 7.00 to `Expenses:Nowhere` (no such account) and 3.00 to `Assets:Deposit` (open, EUR). After `propose`, `Assets:Deposit` is changed to `GBP` and closed on 2026-01-04. The review records `[]`, has no `FX gate:` comment and offers `no_chosen_match`. An unchanged `a` exits 0 with "left as it was, the FX-leg gate's result is not the one the review showed". With `GBP` but no close, the same row is correctly offered `full` and refused with exit 5.
  - *Single account:* the kept edit goes to `Assets:Deposit`, already closed at `propose`. An unchanged `a` exits 5 ("not open"). Change its `open` to `GBP`, review again, and the same `a` exits 0 with that message. The message misleads, since nothing changed after the review.
  - No wrong booking follows: the row stays pending. The pre-fix code gives the same exit 0, so this is a gap and not a regression.
  - It needs a decision because cases 3 and 6 conflict here. With `fx_gate = []` stored, the review cannot tell "changed since" from "closed and GBP at `propose`", which case 6 wants unchanged. Either accept the gap, or relax case 6 for such rows and always judge the account.
- NEEDS-HUMAN [impl] — **The documentation claims more than the code does.** `docs/design/architecture/05-building-block-view.md:2000-2004` says an account "that was closed only since is judged, so that an `a` into it is refused". The split case above contradicts this. `.oss-scanner/threat_model.md:845-855` has the same gap: its exception names only an account that `propose` queued as not open, and in the split case `Assets:Deposit` was open then. The module docstring at `src/autobook/pipeline/review_file.py:11-12` is also out of date: it still says staging records the gate's result "and the file shows it".
- NEEDS-HUMAN [impl] — **Two conditions of the new kept-edit filter are untested.** Each mutation below leaves all 600 tests green (`test_review_candidates`, `test_review_file_cases`, `test_fx_gate`, `test_review_file`), yet each brings back the wrong offer and the exit 0. The only test of this branch, `tests/test_review_candidates.py:2434`, covers a single account that is left out. Both cases use the split above:
  - `posting[0] in stored` replaced by `False` (`src/autobook/pipeline/review_file.py:1375`): `Assets:Deposit` is `GBP` at `propose`, so its leg is stored, and closes afterwards. The correct result is `full` and exit 5; the mutant gives `no_chosen_match` and exit 0.
  - The `_is_open(...)` alternative replaced by `False` (`src/autobook/pipeline/review_file.py:1376`): `Assets:Deposit` stays open and becomes `GBP` after `propose`. The correct result is `full` and exit 5; the mutant gives `no_chosen_match` and exit 0.
- NEEDS-HUMAN [impl] — **Case 8 is a dead end when the source account is no longer configured (minor).** The set-up is one candidate and a stored "destination currency unknown"; the source is then removed from the configuration and the destination's `open` names EUR. The `row.configured` condition at `src/autobook/pipeline/review_file.py:779-785` falls through to "a is refused, whatever the account: mark it s, or leave it at ?". The pre-fix code offered `m` here. Now `a` and `m` are both unavailable and the comment names no way to confirm the entry, although `_CONFIGURE` (`:168`) already has the wording. `docs/design/architecture/05-building-block-view.md:2095-2098` promises the `propose` way out without this exception. Removing the `row.configured` condition also leaves all 600 tests green, so no test covers this state.

## Attempted and not refuted

- **Red→green evidence.** With only `review_file.py` reverted, the same 16 tests fail as in `gate-logs/C4-verify.log`. With the fix, the four test files pass (600). The tests run the real `propose`, `review-file` and `decide` commands. SQL is used only to set a matched row's proposal (which case 5 allows) and a kept edit.
- **Cases 1 to 5, 7 and 8.** The tests assert the offer, the comment, the recorded result and the exit codes. I found no tautology or mocked-away defect.
- **Other states tried:**
  - a row without a proposal whose account closes (the result is kept);
  - a row without a proposal and with one candidate, once the account names EUR (`m` and `a` are refused, and the next `propose` matches it);
  - a candidate deleted or duplicated since `propose`;
  - a kept edit the gate no longer holds (`a` is accepted);
  - an unconfigured source with two candidates.
- **Pre-marking.** I found no way for the fresh gate result to turn a row into `a`: a held leg still bars it (`src/autobook/pipeline/review_file.py:434`), and the batch gate is never recorded.

<!-- pdca:leaf-complete -->
