# Adversarial review — issue 364

**Result: I could not refute the fix.** One scope question for the human. No implementation defect found.

## For the human

- NEEDS-HUMAN [human] — `src/autobook/pipeline/disposition.py:572`: **an *approved* FX leg does not hold its other side, so that line is still a plain `create`.** `_other_sides` only gets rows from `gate_held`, which is built from the open (pending) rows.
  - Case I ran: G's `open` names `EUR,GBP` and G is not configured. A's -100.00 EUR line to G is queued as "destination currency unknown", and `a` approves it (allowed today). G is then configured and its +85.00 GBP statement arrives. `INCOMING ONE` is `create` to `Income:Salary`.
  - The result is the same with and without the patch, so this is not a regression. The brief's scope covers lines "the FX-leg gate holds", and an approved row is not held.
  - Its *Invariant to restore* is wider, though ("no line is proposed as a create while the evidence at hand says…"). `.oss-scanner/threat_model.md:720-721` says such a row "stays approved", but not that its other side stays a create.
  - Decision: accept this as a limit and track it (for example with #38), or widen the scope. I suggest a follow-up issue, not another round on this patch.

## Attempted and not refuted

- **Red→green evidence.** I re-ran `tests/test_fx_gate.py` in scratch copies of the target with beancount 3.2.3. With the fix, 302 passed. With only `disposition.py` reverted, 17 failed and 285 passed, the same 17 tests as in `gate-logs/C4-verify.log`. The tests call the real `autobook propose` and `decide` commands and read staging with SQL; nothing is mocked.
- **The iteration 2 finding (direction of the leg), `src/autobook/pipeline/disposition.py:1419-1420`.** Fixed. The requested case is there (15.00 food / -5.00 G, with -4.00 and +4.00 GBP), plus a split with two parts into G and the fallback for a kept leg without postings. Going back to the row's sign, removing the fallback, or summing all postings each makes a test fail.
- **The iteration 1 finding (the hold releases a reserved line), `src/autobook/pipeline/disposition.py:1531-1535`.** Fixed. The hold runs after the pairing has settled, and the one-way shape is tested with an income rule and with no rule.
- **Random comparison with the hold on and off.** 400 generated worlds (A, B, G, M; random order, currencies, rules, guesses and splits; no approved rows, kept edits or ledger entries). 535 rows changed, in 297 worlds. Every changed row was in a held leg's account with the right direction, had been a create or had no proposal, and became "counterpart not bookable". No such line stayed a `create`, no other row changed, and the only reservations lost were those of newly held rows.
- **Mutations of the new code.** 9 of 12 made a test fail. The three that survived:
  - Dropping the `excludes` filter (`:1414`) and dropping `- approved` (`:1532`) look equivalent: a source account always has a known currency, and a reason for an approved row is never written.
  - Computing `kept` after the hold instead of before it (`:1531`) is a small test gap. By reading, it only matters for a row with a kept edit that already has another pairing reason, which would lose the extra "pending transfer" text. Not worth a round.

## Observation, no action asked

- `src/autobook/pipeline/disposition.py:1421-1426`: the hold does not end once the user has booked the transfer by hand. With the hand-written entry in the ledger, A's line stays `out_of_scope`, and an unrelated +40.00 GBP line of G in the window stays "counterpart not bookable" on the next `propose` (it was `create` before the patch). This is the safe direction and follows the brief's "every" line; `a` still approves the line. It may matter for #375, which is to review `out_of_scope` rows.

<!-- pdca:leaf-complete -->
