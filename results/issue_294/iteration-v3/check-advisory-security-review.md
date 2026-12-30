# Security review (advisory): issue 294, review-spec-user-splits

**Attacker-reachable inputs this diff touches:** two, both only as specification text (the patch changes no code). (1) The payee and memo text of an OFX line: 0005 §12 picks the earlier entry by source account and narration, so this text decides whether a row gets a `previous_split`. (2) The structure of the review file as handed back.

## Findings

- NEEDS-HUMAN [human] — **No level on the threat model's scale fits; I would treat it as below Medium (availability only, nothing is booked).** `docs/design/specs/review-file/v1.md:1967`, with the display conditions at `docs/design/specs/review-file/v1.md:1923`: **a payer can cause the whole-file abort.** This adds a trigger to the abort the brief already puts to sign-off (its open questions 1 and 2).
  - **Input and who controls it:** the name and memo of an incoming payment, written by the payer. 0005 selects the earlier entry on source account and narration alone (`docs/design/proposals/draft/0005-beancount-ledger.md:3078`), not on sign or amount. None of the new display conditions looks at the row's direction either.
  - **What goes wrong:** an incoming cent whose narration equals that of a past loan instalment can be shown with the instalment's parts. They cannot balance the row, so the file exits 5 at `?`, `s` and `x`, and no decision on any other row is recorded. Without the previous split, this row saved at `?` would block nothing (`docs/design/proposals/draft/0005-beancount-ledger.md:1429`).
  - **Concrete input (synthetic):** an earlier Autobook entry with narration `DARLEHEN 4711`, source −1000,00 EUR, parts 212,40 EUR to `Ausgaben:Zinsen` and 787,60 EUR to `Passiva:Darlehen:Haus`. New line: +0,01 EUR on the same account, same narration, queued, no candidate. Every listed condition can hold. The parts and `.0` sum to +1000,01 EUR, and the file saved as written aborts. The parser already refuses such a sum at any status (`src/autobook/pipeline/review_parser.py:622`).
  - **Limits:** the payer must know or guess the exact narration. The abort is loud and names the row's line, and deleting that row's lines clears it. The offer is not built, so I derived this from the text and the parser source and did not run it.
  - **Decision:** accept it, or show the previous split only where the row has the same sign as the earlier entry's source posting. That narrows 0005's selection rule, which the brief puts out of scope. If it is adopted, C356 should gain the opposite-sign row. A same-sign row with a copied narration would still abort, as designed.

## Checked, no finding

- **Booking without approval:** the row is always `?`, also where the parts balance (`v1.md:1919`, C352). Unbalanced parts are refused at every status (C353). Balanced parts are recorded only on the user's `a` (C355).
- **Shown versus booked:** the earlier entry's amounts are shown unchanged, and `.0` is this row's own posting. A corrected split is read as the user's text, and each part must be an account R11 allows (`v1.md:1952`).
- **Double booking:** the previous split is not shown beside a candidate line, on a row holding a match, or on one marked `match_held`. A correction that changes a search in one of the user's own accounts is not approved at once (`v1.md:1979`, C354, C357), so R3's safeguard holds.
- **FX and trade lines:** both are excluded, and the FX gate result is also checked on the parts of the previous split.
- **Forged rows or comments:** the method comment is the fixed word `previous_split`, with no amount or text from the earlier entry (`v1.md:2090`), and the parser ignores comments. R11's escaping still applies to the accounts shown.
- **Money:** parts are whole cents and the sum is exact. C349 (zero part) and C350 (one cent off) cover the hostile cases, matching `_part` and `_written_split` in the parser.
- **Privacy:** C331 now covers C348 to C351 and C353, so those refusals must hold no name, account, amount or description. The new examples are synthetic. Nothing new reaches a model backend, a log or a pack.
- **Gates:** C4-verify is `unverifiable` because the patch ships no test, which the brief expects for a docs-only change. It is not a security finding.

<!-- pdca:leaf-complete -->
