# Adversarial review: issue 373, iteration 2

**Verdict: the fix of `propose` itself stands. I could not refute any of the seven success criteria.** Two side effects need a decision. Both were reproduced by running the target source with and without the patched `disposition.py`, on synthetic data in the scratch directory.

## Findings

- NEEDS-HUMAN [human] — **The patch changes the admission check, which the brief puts out of scope, and can reject a statement that agrees with the ledger.** `claims_before` (`src/autobook/pipeline/disposition.py:356`) runs the same `_run_search`, so the new `matchable` set (`disposition.py:482`) also decides which entries an older line holds in the opening-balance check (`src/autobook/pipeline/admission.py:1508`).
  - Failing case, in the world of `tests/test_opening_balance.py`: a pending line of -15.00 on 29 December is staged. The ledger then opens Assets:Checking on 30 December with 1000.00, and the user dated the -15.00 payment the 30th. January has a line of -4.00, another of -15.00, and closes at 966.00. Ledger and bank both stand at 985.00 on 31 December.
  - Before the patch, January is admitted. After it, January is rejected: "opening balance does not match the ledger … difference -15.00 EUR". The same January closing at 981.00, which disagrees with the ledger by 15.00, is now admitted.
  - Chapter 5 does say that a row `propose` queues "holds nothing here either", so this may be the wanted reading. But neither the brief nor the patch mentions it, and no test covers it: `tests/test_opening_balance.py:688` lists the reasons an older line keeps no entry, without this one. Decide whether admission should follow. If yes, add that case to the list; if no, `claims_before` needs the older rule.

- NEEDS-HUMAN [human] — **A row that used to be approved as a match can now be approved as a second booking.** Case: GROCER -10.00, one fitting entry, the account closed the day before, `propose`. The user then removes the `close` and marks the row `a` without another `propose`.
  - Before the patch: `approved`, `match_existing`, with the entry. After it: `approved` with no `matched_entry` and `approved_account` Expenses:Food, so a create beside the existing entry. `decide` exits 0 and prints nothing.
  - The patch discloses this (`.oss-scanner/threat_model.md:754-759`) and relies on the review's comment and on the search at apply (#38). A row with a typed account has only its queue reason, not the "books it again" comment. No test fixes the behaviour. The brief excludes `decide`, so the question is whether to accept this until #38, or to stage `match_held` for these rows so that `decide` refuses.

## Noted, no action asked

- The review's advice is a dead end while the account stays closed. For such a row `src/autobook/pipeline/review_file.py:814` still says "run `autobook propose`, which searches the ledger for this line again", and that run never matches it. The patch updates the comment at `review_file.py:159-162` but not the advice. The brief puts the wording of the review's comments out of scope.
- A held row without a proposal can lose the hold's reason to "pending transfer" or "counterpart not bookable". The brief accepts this, but says it is already so for a row without a match. That is not true of a row with several fitting entries: it used to read "the source account is not open on the line's date; ambiguous match". It stays queued and claims nothing.

## Attempted and not refuted

- **Red and green evidence.** The bundle's test file passes here (159 passed). `gate-logs/C4-verify.log` shows five failures without the fix, each on the asserted disposition or reason and not on setup or import. The tests drive the real `propose`, `review-file` and `decide` commands. The tests of the closing day and of putting the ledger back are guards, as the brief says.
- **A match from an earlier run.** A row matched while the account was open loses `matched_entry` and `match_source` once it is closed, and its revision rises.
- **Claims.** A held line, with or without a kept edit, left the entry to the later line. A further run changed nothing.
- **Approval while the account is held.** `a` is refused with a note, and the row stays pending.
- **Transfers.** I ran 24 combinations of a held line, the other side's line and one or two entries. None gained a create. In two, the other side went from `create` to "counterpart not bookable", which is safer.
- **Sources with several currencies.** They are now left out by `matchable` too; results were the same as before in the cases I ran.
- **Full suite.** The frozen gate log has 5083 passed. My own run had 5079 passed and one failure, caused by a relative import path in my setup; that test file passes with an absolute path.

<!-- pdca:leaf-complete -->
