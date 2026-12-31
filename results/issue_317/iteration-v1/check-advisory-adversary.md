# Adversarial review: issue 317

One refutation landed. It is a concrete input, and I reproduced it. The red→green evidence holds.

- NEEDS-HUMAN [impl] — **A kept edit can still become impossible to approve when a ledger entry fits but does not move the typed account.** `src/autobook/pipeline/disposition.py:743` asks `passed_over` only about rows that `held_back` (`:343`) did not refuse. `held_back` also returns true when the *typed account itself* has a gate leg (`gated(proposal_id).legs`). The row then gets `match_held = 1` (`:779`), and `src/autobook/pipeline/review_parser.py:959` refuses every `a` on it.
  - **Failing case, run through the commands.** Configure A and B only. `Assets:Pound` is no source, and its `open` names EUR, GBP and USD. X is proposed `Expenses:Food`. Type `Assets:Pound` over it with `a`; the edit is kept. Book `A -10.00 / Expenses:Fees +10.00` on the same day, then run `propose`.
  - **Result.** X is `queue`, "destination currency unknown", with `match_held = 1`. The review says "a is refused, whatever the account". `a` on the unedited row exits 5 with "the entry in the ledger has to be confirmed first", and nothing can confirm an entry before #299. Without the ledger entry, the same steps end in `approved`.
  - **What it contradicts.** Brief case 6, second point, and settled question 3: an entry that moves an expense account and not the typed one gives the fixed reason, and the user decides. The PR's own ch.5 text (*A kept edit*) also says such a row has "no `match_held`", and that for an unknown currency "the user can accept it as proposed".
  - **Two variants also exit 5, with B typed over and kept.** (a) The one fitting entry moves `Assets:Pound`, of unknown currency, and not B. (b) The one fitting entry moves a second currency and not B (`:782`, reason "the entry moves more than one currency").
  - **Tests.** `tests/test_propose_typed_over.py` never combines a kept edit with an entry that the gate holds, so the suite stays green. `test_a_typed_account_of_unknown_currency_is_accepted_once_shown` has no ledger entry. `test_an_entry_that_does_not_move_the_typed_account_is_not_taken` types only B, whose currency is known.
  - **Fix.** Ask `passed_over` first, at least where only the typed account's own leg is held, and add this test. If the #128 hold is meant to win in variants (a) and (b), ch.5 and the PR's known limits have to say so, because the text now promises the opposite.

## Attempted, could not refute

- **Red→green.** Re-run in a fresh Python 3.14 environment on copies of the target: 32 passed with the fix, and 31 failed with 1 passed on the base `src`. This matches `gate-logs/C4-verify.log`. The failures I read in that log are in test bodies, on behaviour, not on imports. The tests go through `cli.main` and read staging with SQL. The one test that calls `decide.record` directly is the exception the brief allows.
- **The one test that passes on the base** is `test_a_kept_edit_stays_whatever_the_rules_say[nothing changed]` (`tests/test_propose_typed_over.py`). It compares two runs and never asserts that B is proposed, so alone it proves nothing about the fix. The first test of the module covers that.
- **Regressions.** `tests/test_decide.py`, `tests/test_propose_correlate.py` and `tests/test_propose_classify.py` pass with the fix (354 tests).
- **Two kept edits that point at each other** (X in A to B, its other side in B to A): one `create` with one reservation, the other "pending transfer", and stable on the next run.
- **Ending or changing an edit.** Tried `x` and then `a` on the same review; the proposed account typed back and then `?`; and another account typed over after a match was dropped. The record and the counts are as the brief says. In the last case the new correction is not counted against R, because the match had cleared `rule_id`. The brief's known limits cover the cleared `rule_id`, but name only the re-acceptance numbers as its effect.

<!-- pdca:leaf-complete -->
