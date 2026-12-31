Attacker-reachable inputs this diff touches: **counterparty text** (the payee and memo that become a line's narration, which decides whether a row gets a `previous_split`; threat model, input 1) and **the review file as handed back** (input 5). The patch changes only the specification; no code changes.

- NEEDS-HUMAN [human] — **Counterparty text can put a row in a state where it cannot be booked to one account, and the file is refused until the user deals with it.** `docs/design/specs/review-file/v1.md:1961`, `docs/design/specs/review-file/v1.md:1968`.
  - **Severity:** none on the threat model's scale, which has no level for a blocked review. Nothing is booked without approval.
  - **Input and who controls it:** the narration, written by the counterparty. 0005 §12 picks the earlier entry by source account and narration alone (`docs/design/proposals/draft/0005-beancount-ledger.md:3078`), not by amount. A merchant that always sends the same text triggers this with no ill intent.
  - **What goes wrong:** the previous split replaces whatever else was proposed (`v1.md:1934`), and then:
    - typing one account over `(split)` is refused (`v1.md:1971`, C325; `src/autobook/pipeline/review_parser.py:508`);
    - reducing it to one part is refused (`review_parser.py:578`);
    - `s` and `x` abort too while the parts do not balance.

    So the only ways on are to invent a balancing split of two or more non-zero parts, or to delete the row's lines. Deleting them leaves the row undecided, and nothing in the text stops the next review from showing the same split again.
  - **Concrete input:** the user once booked `-80,00 EUR`, narration `MUSTERMARKT`, as `50,00 EUR` to `Ausgaben:Haushalt` and `30,00 EUR` to `Ausgaben:Freizeit`. A later queued line is `-12,00 EUR`, narration `MUSTERMARKT`, all household. The file shows 50,00 + 30,00. Saved at `?` it exits 5. `Ausgaben:Haushalt` typed over `(split)` exits 5. A single part of `12,00 EUR` exits 5. (Read from the parser code, not run.)
  - **What is already covered:** question 60 (`v1.md:3519`) discloses the whole-file abort at `?`, `s` and `x`. It does not mention that a single-account booking is impossible, or that counterparty text selects the row. Cases C352 to C356 do not cover it either.
  - **Decision needed:** accept this for v1 and add it to question 60, or let an account typed over `(split)` stand on a `previous_split` row. The brief fixes "typing over `(split)` stays refused", so the builder cannot change it alone.

Checked, no finding:

- **Booking without approval.** The row line is always `?`, also where the parts balance (`v1.md:1919`; C352, C355). An unbalanced split aborts at every status (`v1.md:1961`; C353), which matches the exact-sum check in `review_parser.py`.
- **Double booking.** The previous split is not shown beside a candidate line, nor where a search for one of its parts would find one (`v1.md:1937`). Changing the amount of a part in one of the user's own accounts leaves the row queued for a new review instead of approving it over an old search (`v1.md:1971`; C354).
- **Approvals and gates.** An `approved` row is not shown with the split again (`v1.md:1928`; C356). Trade lines, no-create offers, `fx_confirmation` and rows with an FX gate result are excluded (`v1.md:1931` to `1936`).
- **Accounts.** Each part must be open on the row's date, allow the currency and be allowed by R11, judged on the account as the file shows it (`v1.md:1946`). That keeps out an account that escaping changed into a name the ledger does not have.
- **Forged rows and leaks.** The method comment is the fixed word `previous_split`, with no amount and no text of the earlier entry (`v1.md:2079`), so no narration reaches a new place in the file. C331 now holds the new refusals, C348 to C351 and C353, to a fixed reason with no name, account or amount.
- **Money.** The new cases use whole cents. C349 (a zero part) and C350 (one cent off) cover the hostile side as well as the accepted one.
- **Test data.** Names and amounts in the new cases are synthetic.

Limits: `previous_split` is not built, so C352 to C356 could not be exercised. C4-verify is unverifiable because the patch ships no test, as the brief expects.

<!-- pdca:leaf-complete -->
