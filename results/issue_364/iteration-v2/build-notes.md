# Build notes: issue 364, hold the other currency side of an FX leg (attempt 2)

The patch is against the worktree base `ad5ae74`: `main` plus the folded branches for #289,
#355 and #361. "Base" line numbers are at `ad5ae74`, the others are post-patch. The brief's
numbers are at `7d10819`, so they differ.

## Why attempt 1 was rejected, and what changed

Attempt 1 put the hold inside `_pair_reasons`, before the kept sides are settled
(`correlator.py:494`, base). A line of G that got the new reason dropped out of the settling.
The line in a third account that it was reserving was then released and became a plain
`create`, although it was "pending transfer" before.

Now the hold is the **last** step of `_pair`, after today's pairing has finished in full, the
approved-row rules included. It touches only pending, decidable rows that nothing has queued.
So it can turn a row into `queue`, but never releases a row or changes a reason the pairing
gave. This holds by construction, not by an added guard.

## The change (`src/autobook/pipeline/disposition.py`, +52/-13; `correlator.py` is untouched)

- `:1399-1420` `_other_sides`: the opposite-signed lines within ±5 days of each account that
  an *FX leg* or *two currencies* leg names. It reads the row's own legs, not `gate_held`'s
  postings. It compares signs and dates only.
- `:572`: called with the legs of the gate-held rows, without those an approved row already
  accounts for (`taken`).
- `:1522-1526` in `_pair`: such a row without a reason becomes "counterpart not bookable" and
  reserves nothing. `kept` is now computed before this, so `_beside` still sees what the
  pairing kept.
- `:1610` in `_beside`: a row with a kept edit is told of the hold beside any other reason.
- `:1423-1447`, `:1473`, `:1575`, `:1619`, `:1635`: the set is passed through.
- `:172`: `CLASSIFIER_VERSION` 4 -> 5.

Docs: `05-building-block-view.md:1017-1027` (*Correlator*), `:1658-1660` (*Disposition*),
`:1859-1869` (*FX-leg gate*); `.oss-scanner/threat_model.md:710-715, 720-721`;
`14-threat-model.md:90`. Proposal 0005 is not edited.

## One deliberate difference from the brief

*Decided at Plan* puts the hold "before the kept sides are settled". Done literally, that
causes the rejected regression. It also contradicts criterion 9 ("neither side's reason
changes where the pairing has queued the line of G") and "one the pairing itself gives a
reason keep theirs" when a reservation is what queued the line of G. Attempt 1 changed those
to "counterpart not bookable". The placement had two purposes, and both still hold: the line
is not made ineligible before the pairing, and it reserves nothing.

## Ruled out

- **The reviewers' suggestion**: keep the early hold and give the lines a newly held row
  expects "counterpart not bookable" by `setdefault`. It is about 3 lines on top of attempt 1,
  but:
  - B's line loses "pending transfer", which the carry-forward asks to keep;
  - lines further along a chain or ring of reservations can still be released, because the
    held row still leaves the settling;
  - a line whose other side is already approved stays "counterpart not bookable".
- **A `held_into` field on `TransferRow`** (attempt 1). `correlate_transfers` no longer needs
  it, and the edit to `tests/test_correlator.py` it required is gone too.

## Things to weigh at sign-off

1. **The hold is broad on purpose.** Any opposite-signed line in the window is queued, a
   salary among them (0005 §7, "every").
2. **The other side says "pending transfer" with no row in `transfers_pending`.** Criterion 9
   asks for this. The table is not what the reason is read from.
3. **A limit that exists today and stays.** If G's line is itself "pending transfer" because a
   third account reserves it, it reserves nothing, so a line that only it would reserve is
   `create`, as on `main`. Ch.5, *Correlator*, states this limit already.
4. **An approval made before the held line was staged stays** (#38, #348, out of scope). The
   threat model's "Limits" says so.
5. A row with a kept edit can be told three things, for example "destination currency unknown;
   pending transfer; counterpart not bookable".

## Tests

`tests/test_fx_gate.py:3145-3422`, section 14. New since attempt 1:

- `:3330`, the one-way shape from the carry-forward: B's line ruled to income, and one with no
  rule. Each runs with and without A's held line and must be ("queue", "pending transfer")
  both times.
- `:3354`: only B's line is ruled into G. G's line stays "pending transfer", B's stays
  `create`.
- `:3370`: B's line is already approved, to G or to income. G's line stays "pending transfer".

## Refuting the test

- **(a) Genuine red?** Yes. With the `src/` hunks reverted, 14 of 394 failed
  (`test_fx_gate.py` and `test_correlator.py`): cases 1-4 and 6, the split, the second half of
  case 9, the one-way shape and the kept edits. With them applied, all 394 pass. Against
  attempt 1's `src/`, 7 fail: all six new cases that have a held line, and one kept-edit case
  that only checks the order of the reasons. The guards (5, 7, 8, first half of 9) pass on
  both legs, as the brief says.
- **(b) Production path?** Yes. Each test runs `autobook.cli.main(["propose", ...])` over real
  admission, ledger reading, rules, gate, pairing and staging, and reads staging with SQL.
  Nothing is mocked.
- **(c) Fixture includes the fault?** Yes. The GBP source, the EUR line ruled into it, the
  opposite-signed GBP lines and the third account's line are all admitted and staged. All data
  is invented.

## Gate

Run through `engine/nox.sh` with `-R` (existing virtualenvs, no install), because the sandbox
has no access to PyPI.

- `fmt`, `lint`, `types`, `typos`, `docs`: all succeed.
- `test-3.14`, whole suite: 5016 passed, 15 deselected (`live_paperless`).
- `gitleaks` over `patch.diff`: no leaks.
- **Not run:** `licences` (it installs from PyPI; no dependency changed), the target's
  pre-commit wrapper, and `run-verify.sh` itself. Both legs above were run with the nox
  wrapper instead.
- `nox.sh` printed "could not mark the patch's new files as tracked". The cause is the
  sandbox's placeholder files under `.claude/`. The patch adds no file.
