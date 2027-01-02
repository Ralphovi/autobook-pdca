# Build notes: issue 364, hold the other currency side of an FX leg (attempt 3)

The patch is against the worktree base `ad5ae74`: `main` plus the folded branches for #289,
#355 and #361. Line numbers are post-patch unless marked "base". The brief's numbers are at
`7d10819`, so they differ.

## What changed since attempt 2

Attempt 2 is kept as it was, with the hold as the last step of `_pair`. Only the direction
test in `_other_sides` is new, as the sign-off asked.

- **Was:** a line of G was held when its sign was opposite to that of the **whole held row**.
- **Now:** it is held when its sign equals that of the **net amount the row posts into that
  account** (`src/autobook/pipeline/disposition.py:1416-1426`). If a -10.00 line is split into
  15.00 food and -5.00 G, money leaves G, so a -4.00 line there may be the other side and a
  +4.00 line may not.
- **Fallback:** a kept row can have a stored leg but no postings (`_kept`, when validation
  discarded the destination). It then goes by the opposite of the row's sign, as before.

For a row that goes into G whole, the two rules give the same answer. The brief's
"opposite-signed" therefore still holds for every case in the success criterion. They differ
only for a split that takes money out of G on a payment, or puts it in on a receipt.

`_other_sides` now takes each held row's `_Gated` (postings and legs) instead of its legs.

## The whole change (`disposition.py`; `correlator.py` is untouched)

- `:1399-1427` `_other_sides`: the lines within ±5 days of each account that an *FX leg* or
  *two currencies* leg names, which move it the way the row does. It reads the row's own
  postings and legs, and compares directions and dates only.
- `:572`: called with the gate-held rows, without those an approved row already accounts for.
- `:1531-1535` in `_pair`: such a row without a reason becomes "counterpart not bookable" and
  reserves nothing. It runs after the pairing has settled, so it releases no other row.
- `:1619` in `_beside`: a row with a kept edit is told of the hold beside any other reason.
- `:1430-1456`, `:1480-1482`, `:1546`, `:1625-1644`: the set is passed through.
- `:172`: `CLASSIFIER_VERSION` 4 -> 5.

Docs: `05-building-block-view.md:1017-1027` (*Correlator*), `:1658-1662` (*Disposition*),
`:1859-1873` (*FX-leg gate*); `.oss-scanner/threat_model.md:710-721`; `14-threat-model.md:90`.
All of them now describe the direction rule. Proposal 0005 is not edited.

## One deliberate difference from the brief (from attempt 2, kept by the sign-off)

*Decided at Plan* puts the hold "before the kept sides are settled". Attempt 1 did that, and it
turned the other side of a same-currency transfer into a plain `create`. The sign-off of
iteration 2 says to keep the hold as the last step.

## Ruled out

- **Judging each posting by itself** instead of the net. With 2.00 and -5.00 both into G it
  would hold lines of both signs, although the gate counts the two as one leg
  (`fx_gate.held_legs`). The `net-of-two-parts` test case covers this.
- **Storing the amount in `fx_gate.Leg`**, so that no fallback is needed. The leg is stored in
  staging as account, currency and result (`_stored_legs`, `load_fx_gate`), so this changes a
  stored format, and rows already staged would still need the fallback.

## Things to weigh at sign-off

1. **The hold is broad on purpose.** Every line in the window that moves G the right way is
   queued, a salary among them (0005 §7, "every").
2. **The fallback can be wrong** for a discarded split of mixed signs on a source that was
   later removed, because staging keeps nothing that tells the direction.
3. The other side can say "pending transfer" with no row in `transfers_pending`. Criterion 9
   asks for this.
4. An approval made before the held line was staged stays (#38, #348, out of scope). The
   threat model's "Limits" says so.
5. The 7 findings in `deferred-findings.json` were left for the human and not looked at.

## Tests

`tests/test_fx_gate.py:3145-3465`, section 14. New in this attempt:

- `:3231`, the case from the sign-off: the typed split 15.00 food / -5.00 G, with G configured
  afterwards. -4.00 GBP is queued as "counterpart not bookable", +4.00 stays `create`. A
  second variant has two parts into G that add up to -5.00.
- `:3252`, the fallback: a kept leg without postings, with a GBP line of each sign.

## Refuting the test

- **(a) Genuine red?** Yes.
  - With `src/` reverted, 17 of 397 fail (`test_fx_gate.py` and `test_correlator.py`). With
    the fix, all 397 pass.
  - Against attempt 2's code, both variants of `:3231` fail: the -4.00 line is `create`.
  - With only the fallback removed, `:3252` fails and nothing else does.
  - The guards (cases 5, 7, 8 and the first half of 9) pass on both legs, as the brief says.
- **(b) Production path?** Yes. Each test runs `autobook.cli.main([...])` for `propose`,
  `review-file` and `decide` over real admission, ledger reading, rules, gate, pairing and
  staging, and reads staging with SQL. Nothing is mocked.
- **(c) Fixture includes the fault?** Yes. The typed split goes through `decide` into staging,
  and the held EUR line and the GBP lines of both signs are admitted and staged. All data is
  invented.

## Gate

Run through `engine/nox.sh` with `-R` (existing virtualenvs, no install).

- `fmt`, `lint`, `types`, `typos`, `docs`: all succeed.
- `test-3.14`, whole suite: 5019 passed, 15 deselected (`live_paperless`).
- `gitleaks` over `patch.diff`: no leaks. It is the scanner the target's commit hook runs.
- **Not run:** `licences` (no dependency changed), the pre-commit wrapper itself, and
  `run-verify.sh`; both legs above were run with the nox wrapper instead.
- `nox.sh` printed "could not mark the patch's new files as tracked". The cause is the
  sandbox's placeholder files under `.claude/`. The patch adds no file.
