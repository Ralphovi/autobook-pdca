Attacker-reachable inputs this diff touches: OFX line facts (post date, amount, currency; set by the bank, a counterparty or the converter), and ledger entries saved by the ledger's other writers (entry text, copied, removed or edited `autobook-id`, `autobook-reconciled` directives). No memo, payee, document or model output is read by the new code.

**Reachability today: none for the search.** Nothing calls `match_existing` yet (#232 will), and it writes nothing. Only the wider `Store.claims()` is live, through `decide`, and it only makes `decide` refuse more. The severities below apply once a caller acts on the results.

## Findings

- NEEDS-HUMAN [human] — **High once #232 or #38 acts on the result (a transfer booked from both statements): `src/autobook/pipeline/correlator.py:197-207` drops an entry that the bookmark itself lists as in transit.**
  - Input and cause: ordinary bank timing, no attacker. The first side of a transfer is booked on 31 March, A's statement line. B's statement completes through 31 March, and the credit reaches B on 1 April.
  - What goes wrong: the filter removes every entry dated on or before `through_date` and never reads `Bookmark.in_transit`. B's line gets "no match" and goes on to classification, where it can be proposed as a new booking. Proposal 0005 §11.3 says such a counterpart posting "stays a candidate for this account's lines after the bookmark until one does".
  - Reproduced with synthetic contract objects: entry `AB-…` of 2026-03-31 moving Checking -100.00 and Savings +100.00; Savings bookmark through 2026-03-31 with that ID in `in_transit`; Savings line of 2026-04-01, +100.00 EUR. Without the bookmark the result is `match_existing`; with it, no match.
  - Why human: the code follows the brief, whose predicate and criterion 10 exclude every entry on or before the bookmark. The patch records the limit in the threat model and chapter 5 but names no tracking issue. Decide whether to widen this slice or to make the fix a stated blocker of #232.

- NEEDS-HUMAN [human] — **High once #232 or #38 acts on the result (one entry answers for two rows, or a match is made past a hard hold): `src/autobook/pipeline/correlator.py:129-131` loses the `unverified` hold when the held entry is edited.**
  - Input and cause: the user or another ledger writer edits the narration of a hand-written entry that an `unverified` row matched, or removes a created entry's `autobook-id`.
  - What goes wrong: the hold is found only by comparing the claim with a candidate's current ID or hash. After the edit neither agrees, so another line matches the entry automatically. Proposal 0005 §8.2 says that an edit, a removed `autobook-id` or a lost identity "never releases it", and that every possible counterpart waits while the entry cannot be located.
  - Reproduced with synthetic contract objects: row P1 `unverified`, claiming hash `aaaa…` in Checking; line P2 of -42.90 EUR in the window. With the entry unedited, P2 is queued ("the entry is claimed by an unverified row"). With the narration changed (hash `bbbb…`), P2 is `match_existing`.
  - Why human: the brief defines this hold as `claims` joined to `unverified`, which cannot see a lost entry. The caller could queue when an `unverified` claim resolves to no entry, but that needs an input or rule the brief does not give. The limit is documented without a tracking issue.

## Checked, no finding

- **Copied `autobook-id`:** the duplicate-ID hold uses the ledger-wide count and looks at claimed candidates too (`correlator.py:127`), so a copy cannot hide behind the original's claim. Tested, including an original outside the window or at another amount.
- **Identical entries:** content hashes cover the date and postings, so hand-written copies fall in the same window and are queued as ambiguous (`correlator.py:147-174`). A match by hash therefore cannot rest on a duplicate the search did not see.
- **Two lines, one entry:** claims made in the call bind later lines of the same account and currency. Order is fixed by post date, then proposal ID, not by input order.
- **Wrong or narrow contract:** a line whose window was not asked for raises instead of reading as "no match" (`correlator.py:194-196`). The message is fixed text.
- **Forged or malformed bookmark:** only the reader's validated `bookmarks` are used; `invalid_bookmarks` filter nothing. A valid one moved forward by hand is believed by design (§11.3).
- **`Store.claims()`** (`src/autobook/staging.py:829-850`): the SQL is parameterised, each row gives at most one tuple, and match claims are unchanged. The added saved-destination condition covers rows the user turned into a create, which would otherwise leave their entry unclaimed.
- **Money:** integer cents in the search; `Decimal` built from text and compared only with zero. No float.
- **Privacy and boundary:** queue reasons are fixed strings, nothing is logged, and the module imports only `autobook.contracts`. Test data is synthetic.
- **Resource use:** time grows with the square of the number of lines and claims. Measured with as many claims as lines, all amounts distinct: 2,000 lines 0.4 s, 8,000 lines 8 s. Not out of proportion for real statements.
- **Test coverage:** the hostile and accidental cases above are tested, except the two findings, which no test pins.

Evidence limits: `beancount` and `pytest` are not installed here, so I did not re-run the test module. I relied on the frozen C4-verify log (70 of 79 red without the fix, green with it) and ran my reproductions directly against `correlator.match_existing`.

<!-- pdca:leaf-complete -->
