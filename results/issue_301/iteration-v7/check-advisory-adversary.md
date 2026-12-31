# Adversarial review: issue_301, round 7

I tried to refute the evidence, the five fixes of iteration 6, and the examples. Two concrete cases break the text. Both are contained fixes.

- NEEDS-HUMAN [impl] — **A lost transfer is still booked twice when its movement in the other account is not in whole cents.** `docs/design/specs/apply-in/v1.md:793` decides the new reverse direction of W23 from the claiming row's `postings`. For an `unverified` match, those leave out any sum "not in whole cents" (`:300`), and `:304` says so itself: "Those sums do not show every movement". Fix 4 closed this gap for settlement accounts only.
  - Failing case: this is the third example of C16 with a fee of 1.505. The user wrote Savings +200.00, Checking -201.505, Expenses:Fees 1.505, which sums to exactly zero. The Savings line of +200.00 matched it, the row became `unverified`, and the user then moved the entry to 15 July. The batch has the Checking line of 8 July, -201.50, approved as an expense.
  - Result: `other_rows.postings` has no Checking object, so the claiming row does not move the batch row's account. The batch row posts to Expenses, so the other direction fails too. `settlement_accounts` is `[]`, because Checking is no settlement account. The exact search compares -201.50 with -201.505 and finds nothing. No rule holds the row, and the payment is booked twice. Step 7 would then defer the balance (`unevidenced`), but the second entry is already in the ledger.
  - Fix: `:310` already has `autobook resolve` keep every account the entry moved, by the reader's rule. Carry the user's own accounts among them, not only the settlement accounts, and let the counterpart rule at `:793` read that field. As it stands, `:796` ("Nothing else waits") confirms the row goes through.

- NEEDS-HUMAN [impl] — **After a partial completion, a statement that straddles the bookmark has line keys without a line, and by the text it can never complete.** `docs/design/specs/apply-in/v1.md:342` fills `statements.line_keys` from `statement_lines`, "lines it shares with another statement included". When an earlier statement completes, 0005 §11.2 deletes the shared proposals (`docs/design/proposals/draft/0005-beancount-ledger.md:2859`, `:2865`), so `lines` no longer holds them. The specification does not say what a key without an object in `lines` means.
  - Failing case: the run after C15. Its third statement holds SYN-0032, SYN-0033 and SYN-0034 and stays open past the new bookmark of 15 July. The first two proposals are then deleted. "Applied" is defined only through a line's `status` and claim (`:846`), so these two keys are not applied. W73 (`:644`) needs "every line of it is applied", and `:963` strikes out every later balance that confirms this statement.
  - Result: the statement never completes, and no later bookmark is set for the account in that currency.
  - 0005 says that the shared line "goes with it", which may mean the `statement_lines` row as well, but its list of deletions names only the completing statement's own. Fix: say that `line_keys` leaves out a line whose proposal left staging with a completed statement, or that such a key counts as applied. C15 is the natural place to show it.

## Attempted and not refuted

- **The red C4-ci gate.** The only failure is `docs/design/specs/README.md:22: broken link: apply-in/v1.md` (`gate-logs/C4-ci.log`). I reproduced it in the target. In a scratch copy with the new file added to the index, the same checker reports 230 links and 0 broken. `lint_docs.py` and `typos` pass on the target. The log shows 3289 tests passed. I did not re-run the full gate. The brief's account of this failure holds.
- **C4-verify.** Exit 77 is right: the patch ships no test, so there is no red→green proof to re-run. Nothing executable shows that the rules of R6 are correct.
- **The examples.** I wrote my own script instead of trusting the builder's. All 48 JSON blocks parse, their keys equal their tables, and no field marked `never` is null. Postings sum to zero, rows agree with their lines, every `applied` or `unverified` line has a claim, and matched hashes equal the approved ones.
- **The quotes in the R6 table.** Every quote in its 78 rows is in 0005 word for word, after normalising white space and markup.
- **Fix 1, balances on or before a bookmark.** I worked through C19: the difference of -20.00, the euro balance of 1,463.00 and the single new bookmark are right. I found no path to a second directive for one day, nor a completion in a held account, since W14 and W62 keep such an account out of step 7.
- **Fix 2, currencies seen only on a line.** Open question 29 now says what the human decided.
- **Fix 5, C16 and C20.** In the second and third examples of C16, and in C20, I found no other screen or pairing rule that would hold the row. Each isolates the rule it is meant to show.

<!-- pdca:leaf-complete -->
