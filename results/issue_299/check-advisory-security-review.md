**Attacker-reachable inputs this diff touches:** OFX line amounts, dates and memos (threat model item 1), which now decide how many ledger entries `review-file` prints; ledger entry texts, which can carry a counterparty's memo and now reach the review file (items 1 and 4); and the review file as handed back (item 5), where `decide` now accepts `m`, confirming `a` and creates over candidates.

One finding. It costs availability only: nothing is booked wrongly and nothing leaks.

## Findings

- NEEDS-HUMAN [human] — **Unrated: the threat model's scale has no availability class; nearest is Low.** `src/autobook/pipeline/correlator.py:976`, `src/autobook/pipeline/review_file.py:1074`: **many equal small payments can make the whole review queue impossible to write.**
  - **Input and who controls it:** the lines of an OFX statement. Anyone who can send money to the account chooses their number and amount.
  - **What goes wrong:** every pending row lists every entry of its amount within ±5 days, claimed ones included. N pending lines beside N booked entries of that amount therefore give N² candidate lines. Over 4 MiB, `review-file` refuses the whole file (exit 2), unrelated rows included. It has no option to list fewer rows, and pending rows are decided only through a review file. Unless the user still has a current earlier one, the queue stays blocked until they change the ledger. On the base, the file grew only with the number of rows.
  - **Shown by:** a synthetic probe through `find_shown`, `_lines` and `write_review_file`, with an in-memory `existing` and a stub store. It used N rows of 0.01 EUR and N two-posting entries on one day, with narrations of about 13 characters. N = 200 gives 3.2 MB; N = 250 is refused with "the review file would be larger than `decide` reads". Longer narrations lower the number. I did not run it through the commands, because `beancount` is not installed here.
  - **Not covered:** `tests/test_decide.py:1732` reaches the limit by the number of rows only, and no test reaches it through candidate lines. The threat model text in this patch does not name the limit.
  - **Why a human:** R3 requires every entry a screen found to be shown, so candidate lines cannot simply be capped. The choices are to review the queue in parts, to change the specification, or to accept this and record it as a limit.

## Checked, no finding

- **Forged or shifted rows:** narrations go through `_shown`, and account names and currencies through `_column`. Candidate and posting lines are checked against the review record by ID, date, amount, currency and account. The new comments are fixed text plus row and line IDs, so no memo or narration reaches them.
- **Approval bound to what was shown:** `approved` comes from the review record. For `m` and a confirming `a`, `decide` requires the identity to resolve in the loaded ledger to the entry shown, with the same fingerprint, passing the predicate and claimed by no other row. Two `m` on one entry, a copy elsewhere, a lost match, and a claim by hash on an entry that has since gained an ID are handled, and each has a test.
- **Double booking:** `a` can still approve a create beside an entry that may be the same payment. The brief and R3 intend this, the review shows the entry and warns, and the patch's threat model says that nothing refuses it. I do not raise it again. It becomes a High path once `apply` (#38) exists, so #38 must keep the second search.
- **Money:** amounts stay `Decimal` or integer cents. `_units` is exact and bounds huge exponents before writing them out. I found no float.
- **Privacy:** the refusals I read on the new `review-file` and `decide` paths use fixed text or a proposal or row ID, and drop the original exception's words. Ledger load errors pass on the reader's own words, as `decide` already did. The review record keeps dates, amounts and accounts but no narrations, as the updated threat model says. Nothing new reaches a model or the network.
- **Refusals:** the owned-file check runs before anything is recorded, and `decide --check` writes nothing.
- **Test evidence:** I did not re-run the suite. I relied on the frozen logs, where C4-ci and C4-verify pass.

<!-- pdca:leaf-complete -->
