# Advisory security review — issue 28 / bill-matcher

**Attacker-reachable inputs this diff touches:** paperless-ngx metadata (threat model *Where untrusted input enters* #7). That covers the bill list itself, duplicate uploads, `total_cents`/`currency`/`created`/`correspondent_id`/type/tags, and `original_checksum`, all of which a **document author** or paperless's own model can set, and which can change between the matcher's two queries. Through the reader that data reaches `src/autobook/pipeline/bill_matcher.py:297-429` (invoice grouping, candidates, pairing) and `:522-563` (the two queries). The bank-row fields (`amount_cents`, `currency`, `post_date`, `token`) are statement-derived. In this diff they are only compared for equality and are never parsed or echoed. Nothing calls the matcher yet (`bill_matcher.py:20`).

## Findings

None at any severity on the threat model's scale. Here is what I checked:

- **A document cannot create a link** (*What must hold*: "A document link changes nothing else"; High: "a wrong document link is written").
  - Copies are grouped by checksum **or** document ID, transitively (`bill_matcher.py:303-321`).
  - An invoice is conflicting if any document has more than one form, or if any two forms differ on total, currency, created, correspondent or kind (`:331-333`). A conflicting invoice is never paired (`:411`).
  - A consumed conflicting invoice stays a candidate (`:381`). So a disagreeing copy, a retyped document or a document seen under two checksums can only add candidates or block a pair. None of them can pick a bill.
  - Within a consistent invoice every form has the same five terms, so the fit and the window are the same whichever form is used (`:389-396`). The result does not depend on the order of forms.
  - Invoices are ordered by lowest document ID (`:310`), and `claims` is a `Counter` over sets of positions (`:405`). Nothing depends on input order.
  - The tests cover the hostile cases, not just the friendly one: `tests/test_bill_matcher.py:700-821` (12a–12g plus two records for one document) and `:477` (≥20 seeded permutations including the greedy chain).
- **A weak or correspondent-less bill cannot feed a rule.** A weak fit only ever yields `doc_match="weak"`, never `"linked"` (`:415`). Weak candidates count toward ambiguity (`:408`), so a forged correspondent-less equal-amount bill can only make a row *fail* to link. The invariant allows that ("can only fail to link"). A strong fit needs a confirmed association keyed by correspondent ID (`:355-359`). A forged bill that paperless assigns to a confirmed correspondent is the existing *Known gap* "A wrong bill can be linked", and this diff does not widen it.
- **A link changes nothing else.** `BillMatch` carries only `key`, `doc_match`, `doc_id` and `doc_candidates` (`:229-242`), so there is no amount, date, account or posting. `BankRow` is frozen and re-checked (`:123-164`). The module imports nothing from `autobook.book` (`:28-38`), and the test checks this with a full-dotted-name AST walk (`tests/test_bill_matcher.py:586`).
- **No personal data in errors or results.** Every `_fail` message names a field, a position or a type name, never a token, row key, type name or correspondent (`:73-117`, `:193-209`, `:435-466`). Associations are keyed by correspondent **ID** (`:108-117`), so no correspondent name enters the matcher. `BillMatchReport.bills` carries `Bill` records (IDs, checksum, amounts, dates, tag IDs), which matches the threat model's "IDs, checksums, amounts and dates only". The test fixtures use the invented testenv world (`Beispielmarkt GmbH`, `BEISPIELMARKT`). There is no real memo, IBAN or document.
- **Money is exact.** Amounts are compared as `int` cents with `currency` (`:384`, `:390`). There is no float or money-string parsing; that stays in #27.
- **No crash or hang from documents.**
  - Window arithmetic uses ordinals (`:362-365`), and the query range is clamped to the calendar (`:469-483`). This is tested at `date.min`/`date.max` (`tests/test_bill_matcher.py:673`).
  - `Bill` is a frozen dataclass whose fields are all hashable (`paperless.py:143-153`, `tag_ids` is a tuple), so building the `frozenset`/`set` of forms cannot raise.
  - Grouping is roughly quadratic in the number of copies that share one checksum. I measured it with synthetic data on the patched tree: 8,000 same-checksum documents take 0.18 s. That is in proportion to the input, so it is not a finding.
- **Reader errors propagate unchanged** (`:548-555`, tested at `tests/test_bill_matcher.py:687`). The matcher adds no `__context__` that could carry a response.
- **Stamp, token, writes and model adapter:** none of these is touched. The matcher does no I/O beyond `reader.bills(...)`, writes nothing to paperless or the ledger, and sends nothing to the model.
- **Residuals.** The two cases where a link can still be created are: the linked copy missing from the read, and a credit note retyped to a bill between the queries. Both are recorded as *Known gaps* in the threat model and deferred to staging (build step 3), to be rated High once #41 writes links. They are settled for this review. This diff does not reach past them, because nothing calls the matcher.

The gate evidence agrees. `C4-verify`: red without the fix (26 of 31 failed), green with it. `T2-threat-model`: the threat model was updated alongside `bill_matcher.py`.
<!-- pdca:leaf-complete -->
