Attacker-reachable inputs this diff touches: ledger entries as loaded (narrations, account names, amounts, `autobook-id`; written by the user, other tools or plugins), now copied into the review file and `reviews.baselines`; the saved review file (`a` and `m` on rows with candidate lines are now recorded); and OFX lines (a counterparty chooses their number and amount), which now multiply with the matching ledger entries.

Method: I read the patch against the target source and ran synthetic probes through `cli.main`, using the patch's own test world. `tests/test_review_candidates.py` passes here (54 passed).

## Findings

- NEEDS-HUMAN [impl] — **High once `apply` (#38) exists; staging only today** ("a row is booked twice"). `src/autobook/pipeline/review_file.py:622` (`_comments`), `src/autobook/cli.py:141`. **A row whose entry was booked after `propose` gets no warning, and `a` approves a second booking.**
  - **Input and who controls it:** the ledger. No attacker is needed: the user books the line by hand between `propose` and `review-file`.
  - **What goes wrong:** staging still holds the classifier's proposal and no match. The row therefore looks like a normal proposal with one exact candidate under it. On a matched row `a` confirms the entry; here `a` creates beside it. The only difference is `(none)` against an account name in the account column. The `--help` text says entries stand there "to confirm with `a` or to choose with `m`, or that `a` would book beside", without saying how to tell which applies. The existing warnings (`_may_be`, `_IN_LEDGER`, the offered-match comment) all depend on a staged match or `match_held`, so none is written.
  - **Why the later check does not catch it:** proposal 0005 §10.3 has `apply` queue an ordinary create when the user booked the entry after the proposal. A create over *shown* candidates is instead compared with the shown set. This patch records the entry in `shown.exact`, so that comparison would find no difference.
  - **Shown by:** in the test world, `world.spent("GROCER ONE")`, then `world.paid("by hand")` with no second `propose`, then `review-file`. Output:
    ```
    #   rule grocer
    JKXXBS                ?   2026-01-05  -10,00 EUR  Expenses:Food  SYNTHETIC SHOP
    JKXXBS.m4bfdec9296b7  -   2026-01-06  -10,00 EUR  Expenses:Food  by hand
    ```
    Saved with `a`, `decide` exits 0 with no notice. The row is `approved` with `approved_account` `Expenses:Food`, and `approved` is `{"decision": "create", "match": null}`.
  - **Suggested fix:** where a kind `m` line stands under a row that `a` would create, and no queue reason or other comment already says so, write a fixed comment that `a` books the line again, and how to match instead (run `propose` again, or `m` where it is offered). Make the help text say when `a` confirms. No test in `tests/test_review_candidates.py` covers an entry added after `propose`, so add one.

- **Low** (the severity scale has no exact entry; it breaks *Each failure stops at its own level*). `src/autobook/pipeline/review_file.py:1197`. **One ledger entry the file cannot show blocks the review of every row.**
  - **Input and who controls it:** a ledger entry, from the user, an importer or a plugin.
  - **What goes wrong:** the refusal of an unshowable *staged* row is older than this patch, but the patch lets a ledger entry trigger it. The message blames "the staged row", so the user is not told to look in the ledger.
  - **Shown by:** an entry that moves `A -10.00 EUR` and also has a pair of USD postings of 1 followed by 110 zeros, with two pending lines, only one of which matches it. `review-file` exits 2 with "the staged row AB-… cannot be shown", and the unrelated row cannot be reviewed either. The input is contrived; naming the entry as the cause would be enough.

- **Low** (no exact entry in the scale; resource use out of proportion to the input). `src/autobook/pipeline/review_file.py:892`, `src/autobook/pipeline/correlator.py:766`. **The file grows with lines × matching entries, and over 4 MiB the whole review is refused.**
  - **Input and who controls it:** the number of equal-amount lines (a counterparty can send many tiny payments) times the equal-amount entries already in the ledger within ±5 days. Claims do not reduce the number, by design.
  - **Shown by:** N lines of -0.01 EUR beside N such entries gives 0.17 MB at N=50, 0.69 MB at 100 and 1.55 MB at 150. At N=250 `review-file` exits 2 ("would be larger than `decide` reads"), and no pending row can be reviewed.
  - **Limits:** it fails closed and books nothing. It also needs the matching entries to be in the ledger already, so I do not ask for a change in this patch. A per-row cap would conflict with "an approval binds only to entries the file shows".

## Checked, no finding

- **Forged rows through a narration:** line breaks, bidi controls, ESC and U+2028 are replaced with U+FFFD; a 9,000-character narration was accepted by `review-file` and `decide`. No probe narration produced an extra row or shifted a column.
- **Entry swapped, edited, copied or claimed between review and `decide`:** `_check_entry` needs the identity to resolve in the whole ledger with the fingerprint shown, then the match predicate, then the claims as they stand after the whole file. Copies with the same `autobook-id` are counted one by one, so they do not pass as a single entry.
- **Lost match and G3's exception:** `_only_offered` accepts when the shown entry has changed or gone. That looks like a bypass, but specification R4 (C234) requires it, and the lost-match check still runs first.
- **What an approval is bound to:** it comes from the review record, not the file or a new search. `record_approvals` clears it in every other review.
- **Money:** `_units` uses `Decimal` and integers only; an amount with 23 decimal places was shown exactly.
- **Privacy:** the new refusals quote no memo, narration, account or amount. Ledger texts reach only the review file and the private staging store, and the threat model now says so. No model or network path is touched.
- **Store binding:** `review-file` checks the owned file before it loads the ledger or records a review.

<!-- pdca:leaf-complete -->
