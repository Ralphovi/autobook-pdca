**Attacker-reachable inputs this diff touches:** the date, amount and currency of staged OFX lines (converter or bank), and ledger entries written by the user or an editor, including copied `autobook-id` metadata and bookmark directives. No memo, payee, document, model or network input reaches the new code.

Nothing calls `match_existing` yet, so neither finding can change a ledger today. The severities are what each becomes once #232 and #38 call the search. Both were reproduced in a scratch copy of the target with synthetic data, through the patch's own test helpers.

- NEEDS-HUMAN [impl] — **High (a row booked twice), `src/autobook/pipeline/correlator.py:117-128`: a copied `autobook-id` hides the entry that evidences the line.**
  - **Input and who controls it:** the user or their editor duplicates an entry Autobook created, metadata included, and changes its date (a recurring payment, for example).
  - **What goes wrong:** the copy carries the first row's ID, which the new creator claim in `Store.claims()` (`src/autobook/staging.py:829`) holds for that account, so the copy counts as `taken`. The leftover check at `:117` compares only entries inside the ±5-day window. With the original outside it, one taken entry meets one claim, and `:119` returns "no match". The duplicated-ID hold at `:128` looks only at a free candidate, so it never runs. The line goes on to classification as a new booking although the ledger already holds it.
  - **Reproducer:** row 1 (10 March, -42.90) is `applied` with disposition `create`. The ledger holds its entry and a copy with the same `autobook-id` dated 25 March. Searching a -42.90 line of 25 March returns `(None, None, None)`. With the copy and line on 13 March instead, the result is `queue`, "ambiguous match".
  - **Backstop:** proposal 0005 §10.3 (`docs/design/proposals/draft/0005-beancount-ledger.md:1851-1856`) has the writer treat such an entry as a candidate "whatever its claim", but that writer is not built.
  - **Fix:** queue when any `taken` candidate's claim key is in `duplicated`. Add this case to the tests: `test_an_autobook_id_two_entries_carry_holds_the_match` covers only an unclaimed ID.

- NEEDS-HUMAN [human] — **High (a transfer booked from both statements), `src/autobook/pipeline/correlator.py:166`: the bookmark filter drops in-transit counterpart postings, which §11.3 keeps as candidates.**
  - **Input and who controls it:** ordinary bank timing. Savings' statement books a transfer on 10 March, checking's bookmark moves to 10 March, and checking's own line arrives on 12 March. No mistake or attacker is needed.
  - **What goes wrong:** the filter removes every entry dated on or before `through_date` and never reads `Bookmark.in_transit` (`src/autobook/contracts.py:606`). The second side gets "no match" and can be proposed as a new booking.
  - **Reproducer:** the ledger holds the transfer entry of 10 March, created by the savings row, and a valid checking bookmark of 10 March whose `autobook-in-transit` names that entry. Searching checking's -100.00 line of 12 March returns `(None, None, None)`. Without the bookmark it returns `match_existing` with that entry's ID.
  - **Why a human decides:** the texts conflict. Brief criterion 10, §8.2 and `AGENTS.md:343` filter without exception. §11.3 (`docs/design/proposals/draft/0005-beancount-ledger.md:2904-2907`) says such a posting "stays a candidate for this account's lines after the bookmark until one does". Either exempt the identities in `in_transit` here, with a test, or track it as a condition on #232.

**Checked, no finding**

- **Window, amount and currency:** the function re-applies the ±5 days itself. A contract that does not cover a line's window raises an error instead of answering "no match". Amounts are integer cents or `Decimal`, with no float.
- **Claims:** they are kept per source account and currency, and two lines of one call cannot take the same entry. Identical entries with one claim queue. An entry matched by content hash stays claimed after it gains an `autobook-id`.
- **`Store.claims()`:** the SQL is parameterised and yields at most one claim per row. Matched rows' claims are unchanged. The case where `decide` drops a creator's claim is already tracked on #229 and is not raised here.
- **Privacy:** queue reasons and the error message are fixed text, with no memo, account or amount. The test data is synthetic.
- **Boundary:** `correlator.py` imports only `autobook.contracts` and the standard library, never `beancount`.
- **Test run:** `tests/test_match_existing.py` passes in the scratch copy. The full gate was not re-run; its frozen log reports a pass.

<!-- pdca:leaf-complete -->
