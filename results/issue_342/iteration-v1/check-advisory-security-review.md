Attacker-reachable inputs this diff touches: the review file as handed back (threat model input 5: the account column and `a` on a row); staged account names shown in it; and the entries and `open` directives of the loaded ledger, which decide G5 and the posting-line limit.

## Findings

- NEEDS-HUMAN [human] — **Low** (by outcome it is the Critical class "a split posting's account differs", but only the user's own chart can cause it). `src/autobook/pipeline/review_parser.py:581`, `:609`. **Two parts shown alike do not always abort.**
  - **Input and who controls it:** account names in the user's ledger, as staged in a proposed split. No bank or memo text reaches this.
  - **What goes wrong:** a part shown like another part with a different account is read as text. If the ledger has an account literally spelled with U+FFFD, that text is a valid account. Both parts are then booked to it, although the user changed only amounts.
  - **Reproduced** through `review-file` and `decide` on a synthetic ledger that opens `Expenses:Zero<U+200B>Width` and `Expenses:Zero<U+FFFD>Width`. The split is 12,50 to the first and 76,50 to the second. Saved with `a` and the amounts changed to 10,00 and 79,00, `decide` exits 0 and approves both parts to `Expenses:Zero<U+FFFD>Width`. The 10,00 has silently left its staged account.
  - **Why a human:** the patch did not introduce this reading, and the new R11 text allows it ("aborts unless the loaded ledger has an account spelled as shown"). But the brief asks sign-off to confirm that "two parts shown alike abort", which is not quite what is built. Either accept the exception, or have the parser refuse an ambiguous untouched column outright. No test covers this case.

- **Low** (test comment, no wrong booking). `tests/test_review_refusals.py:57`. The comment says no Beancount ledger opens names holding U+200B or U+200C, and the brief gives the same reason for passing the chart straight to the parser. I loaded `open` directives for names with U+200B, U+202E, U+00AD and U+FFFD, and Beancount accepted each without an error. The C324 row in the specification also assumes a ledger that has such an account. So escaped accounts are reachable from a real ledger, and C324, C358 and C359 could run end to end. I ran C324's case that way (U+200B part, amounts changed): it is approved to the staged account, as intended.

## Checked, no finding

- **An untouched part redirected to another account** (`review_parser.py:571-609`). The lookup needs both the posting number and the shown column. Deleting and renumbering parts therefore cannot pick up another part's staged account, except in the look-alike case above. The staged account still passes the chart, Equity and source-account checks at every status.
- **Placeholder names** (`review_file.py:611`, `review_parser.py:470`). The renderer and the parser share one function. A row or part staged as `(split)`, `(none)` or `(orphaned match)` shows `(none)`, and `a` on it is refused until an account is typed. Beancount cannot open these names.
- **Posting-line limit** (`review_file.py:1060`). It is checked before anything is recorded, and the error carries the proposal ID only: no memo, account or amount. One ledger entry of more than 10,000 postings stops the whole review, which is the maintainer's recorded ruling.
- **G5, booking beside an offered entry** (`decide.py:339-374`, `:537`).
  - `decide` always builds the ledger view, and it now includes every listed row whose review showed an offered entry. A row with no match, or one that was skipped, is therefore judged too.
  - Lines of kind `m` come only from the exact search in the source account, which is the account G5 searches again.
  - The refusal comes before both the "queued" and the "create" outcomes. The paths that return earlier record no create.
  - Taking the "still only offered" test out of G3's exception opens no gap: G5 makes the same test for every entry shown as offered.
  - The messages are fixed text and quote nothing.
  - A ledger change after `decide` is left to `apply` (#38), as the threat model says.
- **Not touched:** float money, model or paperless traffic, new logging, dependencies, and `beancount` imports. The new fixtures are synthetic.
- **Test coverage:** apart from the look-alike case above, the new tests cover the unfriendly paths: `a` after `m`, after `s`, after a give-up, with the account typed over, and beside an entry the row was not matched to.

How this was checked: I ran the patch's new test module together with my two reproducers from the scratch directory, and all passed. For the full gate I relied on `gate-logs/`.

<!-- pdca:leaf-complete -->
