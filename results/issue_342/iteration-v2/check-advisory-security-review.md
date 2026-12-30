**Attacker-reachable inputs touched:** the review file as handed back (threat model, input 5), staged account names shown in it, and the user's ledger (`open` directives, entries under a row). No memo, paperless, model, log or network path changes.

**Result: no finding.** Nothing here needs a human decision from the security side.

What I checked, by reading the source and the frozen gate logs. I ran no tests myself: the dependencies could not be installed in this sandbox. The `C4-verify` log shows 29 of 216 tests red without the fix and all 216 green with it.

- **Untouched split part (`src/autobook/pipeline/review_parser.py:571`, `_untouched_parts`, `_written_split`): no finding.** The staged account is used only when both the posting number and the shown column match the proposal. It then goes through the same checks as before at every status: in the chart, not Equity, not the source account. Amounts stay integer cents and the sum must be exactly zero. A column that parts with different accounts share is not resolved to either of them. The tests cover hidden characters (U+200B, U+200C), renumbering and typed accounts.
- **Placeholder names (`src/autobook/pipeline/review_file.py:611`, `_account_shown`): no finding.** Renderer and parser use the same function, so a staged `(split)` can no longer change how the parser reads the row's structure. `a` on such a row still fails the chart check, and the tests cover this for the row and for a split part.
- **Posting-line limit (`src/autobook/pipeline/review_file.py:1075`, `_check_posting_lines`): no finding.** The 10,000 bound matches the parser's one-to-four-digit posting number. The check runs before the row is rendered. The error holds the proposal ID and no memo, name, account or amount. One entry over the limit stops the whole review, which is loud, writes nothing, and is what the brief asks for.
- **Booking beside an offered entry (`src/autobook/pipeline/decide.py:362`, `_regular_now`, `_Table.unapplied` at `:537`): no finding.** Identity and fingerprint come from the review record, never from the file. The ledger lookup now includes every listed row whose review showed an offered entry, so a row with no match is judged too. The refusal comes before both the `create` and the `queued` outcome, whatever the row's match. Removing the third condition from `_only_offered` opens no gap: an unchanged entry that is a regular match by now is refused by the new check, which also covers accounts typed over, `chosen` matches and `skipped` rows. The messages are fixed text.

Notes, not findings:

- Parts shown alike do not always abort (`src/autobook/pipeline/review_parser.py:571`, `_untouched_parts`). By reading, a split staged to `Expenses:Zero<U+200B>Width` and to an account literally spelled `Expenses:Zero<U+FFFD>Width`, with both amounts edited, books both parts to the second account if the ledger opens it. The patch does not introduce this, and `docs/design/specs/review-file/v1.md:2181` (R11, *Two parts shown alike*) states the exception. It matters only because the brief's summary for sign-off says such parts "abort".
- An `a` recorded while the entry is still only offered stays approved if the `open` directive changes before `apply`. The threat model and the specification (C367) both say so, and it is left to `apply`'s second search (#38, not built).

<!-- pdca:leaf-complete -->
