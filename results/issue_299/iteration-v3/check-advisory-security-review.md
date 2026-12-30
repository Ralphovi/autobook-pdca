# Security review (advisory): issue 299, candidate lines and chosen match

**Attacker-reachable inputs this diff touches:**
- narrations, amounts and account names of ledger entries, now echoed into the review file. An importer or the user may have copied counterparty text into a narration;
- the ledger's other writers and plugins, because `review-file` now loads the ledger;
- the review file as handed back: `m`, `a`, and edited or dropped candidate lines;
- OFX line amounts and dates, which decide which entries stand under a row.

## Findings

No Critical, High or Medium finding, and nothing that needs a rebuild or a human decision on security grounds.

- **Low** (availability only; the scale has no exact entry, and this fails loudly and records nothing). `target/src/autobook/pipeline/review_file.py:844`, `:1003`: **the review file now grows with rows × matching entries, so one cluster of equal payments can block the review of the whole queue.**
  - **Input and who controls it:** the amount, date and count of payments, by anyone who pays the user many times. Also the length of ledger narrations, where these were copied from a memo.
  - **What goes wrong:** every pending row lists every entry of its amount within ±5 days, claimed ones included, and each line may carry a narration of up to about 4 KB. Over 4 MiB, `review-file` exits 2 for every row, unrelated ones too. The message names neither the rows nor the cause. The ledger stays usable and nothing is booked wrongly.
  - **Shown by** (run through the commands, synthetic data, one account, all lines -10.00 EUR on adjacent days):

    | Pending rows × entries | Narration | Result |
    |---|---|---|
    | 35 × 35 | about 4,000 characters | exit 2 |
    | about 300 × 300 | about 12 characters | exit 2 |
    | about 110 × 110 | about 125 characters | written, 2.3 MB |

  - **Reach:** ordinary bank memos are short, so it takes well over a hundred equal payments in one window. This does not justify another round. A follow-up could cut candidate narrations much shorter than the row's own description, and name the row with the most entries in the error.

## What I checked, with no finding

I ran `tests/test_review_candidates.py` and `tests/test_decide.py` in a scratch copy (213 passed), plus my own probes.

- **Forged rows or lines.** A ledger narration holding a newline and a fake `a` row, U+2028 with a fake header, and a bidi override stayed on its own line. `decide` took the file back and `m` on that line recorded the right entry. The renderer has a hostile-narration test (`target/tests/test_review_file.py:921`).
- **Approval bound to what was shown.** `decide` takes the approved set from the review record. For a match it requires the identity to be in the ledger once, the shown fingerprint, the line's predicate, and no claim by another row, including a claim by the hash held before an `autobook-id` was added (`target/src/autobook/pipeline/decide.py:346`, `:875`). The patch's tests cover an entry edited, deleted, copied, claimed or bookmarked since the review, and two `m` on one entry.
- **Lost match.** No file approves the row, and giving the match up raises the revision, so an older review exits 3 (`target/src/autobook/pipeline/decide.py:838`).
- **Second booking.** The two new comments (`target/src/autobook/pipeline/review_file.py:686`, `:710`) warn where `a` creates beside an unclaimed entry or a possible other side of a transfer. A row already matched, with an expense account typed over it and marked `a`, is approved as a create, and `decide` prints nothing. The old "would book it twice" comment is gone there because the candidate line replaces it. The brief asks for that and the threat model lists the limit, so I do not raise it. The check before writing is #38's.
- **Money.** Amounts go from `Decimal` through `exact_sum` to integer cents or exact decimal text, with no float. Entries a plugin posts with extreme exponents ended in exit 2 at the ledger load, without a traceback.
- **Privacy.** The new refusals name at most a proposal or row ID, never an entry's text. The review record gains entry dates, amounts, accounts and identities but no narration. It stays in the private store, and the threat model now says so. Nothing new reaches a model backend or the network.
- **Store and ledger mix-up.** `review-file` checks the configured owned file before it loads the ledger or writes, and that refusal now has a test (`target/src/autobook/cli.py:633`, `target/tests/test_store_binding.py`).
- **Boundary.** No `beancount` import outside `book/`, no program started, no ledger write.

<!-- pdca:leaf-complete -->
