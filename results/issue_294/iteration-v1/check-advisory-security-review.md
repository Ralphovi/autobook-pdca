# Security review (advisory): issue 294, review-spec-user-splits

**Attacker-reachable inputs this diff touches:** none in running code; the patch changes only `docs/design/specs/review-file/v1.md`. By design it covers two inputs of the threat model: the review file as handed back (item 5), and the statement line's name and memo (item 1), whose narration selects the earlier entry that `previous_split` copies.

## Findings

- NEEDS-HUMAN [human] — **No severity on the threat model's scale** (it falls under the known gap "a user who approves a wrong booking gets it"). `docs/design/specs/review-file/v1.md:1955`, with `:1957` and `:2075`, and case C355: a stale split that happens to balance has no safeguard but the `?`.
  - **Input and who controls it:** an ordinary statement line, no attacker needed. A loan with a constant instalment has the same total every month, while its interest and principal change.
  - **What goes wrong:** last month's parts always sum to this month's amount, so the abort that stops a stale proposal never fires for such a loan. One `a` books the old interest and principal. The source account still balances, so its closing balance does not show the error. The only hint in the file is the bare word `previous_split`.
  - **Concrete input:** C352's first row (−1000,00 EUR, parts `212,40 EUR` and `787,60 EUR`), where the lender's real parts this month are `210,05 EUR` and `789,95 EUR`. Saved with `a` and nothing else changed, C355 requires "accepted", with no correction recorded.
  - **Why it is not a High or Critical finding:** the row is never pre-marked, and the file shows exactly what would be booked.
  - **Decision:** accept this as it is, or have the comment say that the amounts are an earlier entry's. The brief fixes both the comment's form and the `a` on a balanced split, so the builder cannot settle it alone. Questions 59 and 60 do not mention it.

## Checked, no finding

- **Booking without approval:** the previous split is always `?`, also where it balances (`v1.md:1919`). An `approved` row does not show it again, so saving that review unchanged withdraws the approval and does not re-approve stale parts (`:1928`, C356).
- **Shown differs from written:** a part is allowed only with an account "as the file shows it" that R11 accepts (`:1942`). An account that escaping would change therefore gets no previous split. The source account and Equity are excluded too.
- **Double booking:** a row with a candidate line gets no previous split, nor does one where a search for a part would find a candidate (`:1937`). A "pending transfer" row is not excluded by name, but the text adds no way round 0005's rule that such a row is never booked while its reservation stands, and the user can already type a split there.
- **Forged rows and leaks:** the method comment is one fixed word, with no amount and no text of the earlier entry (`:2075`). C331 now applies the "no name, account, amount or description" rule to the new refusals C348 to C351 and C353.
- **Refusals against the parser, by reading it (not run):** `src/autobook/pipeline/review_parser.py:536` (`_source_posting`), `:547` (`_part`) and `:561` (`_written_split`) refuse C348, C349 and C350 at the lines the cases name. `:596` (`_split_postings`) checks the sum at every status, which matches C353. Amounts are integer cents throughout; no float is involved.
- **Blocking the whole file:** a changed instalment makes a file saved unchanged exit 5. That fails closed, follows 0005 §12, names a way out, and is already put to the human in question 60, so it is not raised again.
- **Test coverage:** C4-verify is unverifiable because the patch ships no test. That is expected for a docs-only change and is not a finding. The new cases cover the hostile paths (changed `.0`, zero part, one cent off, closed account, unbalanced at `?`, `s` and `x`), not only the friendly one.

<!-- pdca:leaf-complete -->
