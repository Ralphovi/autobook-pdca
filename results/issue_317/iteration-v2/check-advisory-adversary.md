# Adversarial review, issue 317 (advisory)

I ran everything in scratch copies of `$PDCA_TARGET`, with beancount and scikit-learn installed. The red→green proof holds, and both carry-forward defects are fixed. I found one gap in the design, one implementation defect and one test gap.

## Findings

- NEEDS-HUMAN [human] — **A kept edit can be booked twice with no warning, when an earlier line takes the entry that moves the typed account.** `src/autobook/pipeline/disposition.py:802` (`continue`) skips such a row without a word.
  - **Case (run):** X is a line of A, -10.00 on 10 Jan, with B typed over and kept. "OTHER LINE" is an unrelated line of A, -10.00 on 9 Jan, that no rule matches. The ledger holds one entry, A -10 / B +10.
  - **Result:** the other line gets `match_existing`. X becomes `create` to B, with no queue reason and no comment. `a` on it, unedited, gives `approved` with B, a second booking of the transfer. With the other line on 11 Jan, X matches the entry, as case 6 (first point) asks.
  - **Why it matters:** an entry that does *not* move B is reported whichever line comes first (`tests/test_propose_typed_over.py:428`). The entry that does move B is more likely to be X's own booking, and it is the one not reported.
  - **What to decide:** ch.5 documents this as "goes to the first line that fits it, as for any row", and the base does the same for ordinary rows. The brief does not settle it, and its known limits name the queue reason as the only warning until #299. Either accept it and list it as a limit, queue X with a reason, or let the row whose typed account the entry moves take it first. No test covers the case: removing the branch leaves the new module, `test_propose_correlate.py` and `test_decide.py` green.

- NEEDS-HUMAN [impl] — **A closed account in a kept split is hidden when another part has a gate reason.** In `_disposed`, the gate branch (`src/autobook/pipeline/disposition.py:593`) leaves out `gated.problem`; only the other branch (`:602`) adds it.
  - **Case (run):** X is kept as a split, 4.00 to B and 6.00 to `Assets:Pound`, which is not a configured source and whose currency is unknown. B is then closed before X's date.
  - **Result:** the row and its review say only "destination currency unknown", which ch.5 says the user can accept as proposed. `a` then exits 5, "the account is not open on the row's date; nothing was recorded", so every other decision in that file is refused too.
  - **Expected:** the brief (*Design*, "In `propose`", point 4) wants the engine's code in the reason. ch.5 documents the omission ("where the gate gives no reason of its own"), so its text needs the same change. Add `gated.problem` to the gate branch's reasons, and a test with this split.

- NEEDS-HUMAN [impl] — **`x` on a row with a kept edit has no test.** The brief says the record rule holds for "`skip` and `reject` included". `tests/test_propose_typed_over.py:632` covers only `s`. Taking `"reject"` out of `_SAVES` (`src/autobook/pipeline/decide.py:107`) drops `saved` from the record, and the new module, `test_propose_correlate.py` and `test_decide.py` still pass (262 tests). The code is right today: `x` keeps `proposed`, `saved` and `kept_edit`, and the count stays 1. A twin of the skip test is enough.

- Minor, no action needed: `src/autobook/pipeline/decide.py:433` treats `withdraw_repair` like `withdraw`. The row returns to `applied` with `saved` = the edit and no `kept_edit`, so a later rebind loses the edit. I ran this on the functions only. `docs/design/specs/review-file/v1.md:778` calls the `rebound` and `repaired` states unreachable.

## Attempted, could not refute

- **Evidence.** 47 passed with the fix, and 47 failed with `src/` reverted. The failures are inside the test bodies, on the wrong proposal, reason or record, not on imports. The tests run the real commands through `cli.main`; only the match confirmation goes through `decide.record`, as the brief allows.
- **Carry-forward.** The queue reason survives an earlier line taking an entry that does not move the typed account. A closed account is named beside the entry that fits. A gate leg on the typed account no longer sets `match_held` for an entry that does not move it.
- **Record and count.** `x`, then `a` with a third account, then `?` on one review brings back the edit to B, with the count at 2.
- **Mutations.** I made 16 small changes to the new code: 10 were caught and 6 survived. Two of the survivors are the test gaps above. The other four are the rebind record on `x`, the `currency-not-allowed` exception at the gate, the check for a configured source, and leaving out `rule_id` in the review. I found no wrong result behind those four.
- **Not re-run.** I did not repeat the full `nox -s gate`; `gate-logs/C4-ci.log` shows all sessions passing.

<!-- pdca:leaf-complete -->
