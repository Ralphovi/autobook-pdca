# Adversarial review: correlator-screen-follows-bookmark

**Verdict: I could not refute the fix against its brief.** One remaining hole comes from the
rule as specified, not from how it was built. It needs a human decision.

## Finding

- NEEDS-HUMAN [human] — `src/autobook/pipeline/correlator.py:271` (`_unchanged`), with `src/autobook/book/reader.py:1350`: a reconciled period that has changed can still pass as unchanged, and the screen then hides a transfer nobody has accounted for. I ran two cases on the patched code. Both gave `(None, [])`, so the +98.00 line of B stays create-eligible.
  - **Re-dated entry in transit.** The bookmark of B records ledger 105.00, bank 0.00, and `t` (+105.00) in transit. The user moves `t` to 8 days after the bookmark. Autobook then books another +105.00 from a line of A, dated on the bookmark's date. The ledger balance is 105.00 again, `t` is still on exactly one entry, and 105.00 less 105.00 is the bank's 0.00. The new entry is hidden, although no line of B has accounted for it. The arithmetic subtracts `t` from a balance that no longer contains it, because `loaded_in_transit` does not say whether the entry is dated on or before `through_date`.
  - **Offsetting entries.** The bookmark records 0.00 and 0.00. An entry of +105.00 from A and a hand-written -105.00 are then both added before it. The balances agree, so the entry from A is hidden.

  The code follows the brief's *Design* and `docs/design/specs/apply-in/v1.md`, *Searches and screens*, literally. Both cases need amounts that cancel exactly, so they are unlikely. The first can be detected, by treating an in-transit entry dated after `through_date` as a changed period. That rule would have to go into the specification too, or `propose` and apply (#38) would disagree. The second cannot be seen from balances at all. Decide whether to accept both or tighten the first. If accepted, `.oss-scanner/threat_model.md:435` should name the limit: it now discloses only a directive that omits a counterpart posting, not later edits that cancel out.

## Attempted to refute; could not

- **Red→green evidence.** I re-ran the four changed test files in a fresh virtualenv, on copies of the target. Base source with the new tests: 42 failed, 347 passed. Patched: 389 passed. This matches `gate-logs/C4-verify.log`. The case 1 tests fail on the base because the screen returns "transfer amounts disagree", and the case 6 tests fail on `OverflowError`, so they are red for the claimed reasons. The `getattr` in the test helper (`tests/test_transfer_screen.py:254`) does not mask this. Some of the 42 are red only because a field, method or version is new, so the count overstates the behavioural evidence.
- **Weak tests.** I broke the patched source in 13 ways, one at a time, and the changed tests failed each time. The mutations covered each balance comparison, the in-transit count, both date boundaries, the hard hold, the copy count, the source's bookmark used for a leg, padding left out of the balance, an entry named twice, `min` changed to `max` in staging, and an occurrence taking another copy's date.
- **The previous round's defect.** `src/autobook/contracts.py:763` now refuses an occurrence whose date is not that of an entry with its ID that the window can hold, including a date taken from another copy.
- **Other inputs.** These behaved as the rule requires: a caller's decimal context of precision 2, an in-transit entry with a negative movement, a copy dated after the bookmark (still a finding), and two copies both inside an unchanged period (left out).

## Not checked

- I did not re-run the full `nox -s gate`. For lint, types, licences and the rest of the suite I rely on `gate-logs/C4-ci.log`, which reports success.

<!-- pdca:leaf-complete -->
