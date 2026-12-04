## Summary
**User impact:** Autobook cannot yet tell you which invoice or receipt in paperless
belongs to a payment in your bank statement. Every row comes out without a document,
so you have to find the matching bill yourself.

This PR builds the bill matcher. For each batch of bank rows it pairs a row with the
paperless bill or credit note it pays, and only when the pairing is certain. When it is
not certain (two equal bills, a duplicate upload that disagrees with its twin, a
document edited while it was being read), the row stays unlinked instead of getting a
guess. Nothing calls the matcher yet; the later steps that use its links (#41, #29)
come in separate PRs.

Reported in [#28](https://github.com/Ralphovi/autobook/issues/28).

## What to look at
- **The rules.** The architecture chapter on the bill matcher sets out six rules in
  plain words. A row links only when the amount, currency, direction (bill for money
  out, credit note for money in), date window and correspondent all fit, and the row
  and the bill have no other candidate. Duplicate uploads count as one invoice. If the
  copies disagree, the invoice never links. Reading this section first makes the code
  easy to follow.
- **The safety property.** Any doubt about the data leaves the row unlinked. A link
  never changes an amount, date, account or posting.
- **Known gaps.** The threat model lists five cases the matcher cannot see on today's
  paperless reader: documents the reader skips, and documents that change between its
  two queries. They are harmless while nothing calls the matcher. They must be closed
  before #41 writes links.
- **Try it.** `nox -s gate`, or just `pytest tests/test_bill_matcher.py`. The tests
  build small invented batches with the in-memory paperless fake from #27.
- **Stacking.** This branch is cut on top of #27 (draft PR #147), so the diff shows
  #27's changes too until #147 merges. Merge #147 first.

## Root cause
`src/autobook/pipeline/bill_matcher.py` was the skeleton stub: `match_bills()` raised
`NotImplementedError`, so no code paired a bill with a bank row. The rules were specified
in proposal 0002 §4.2–§4.3, ch.5 *Bill matcher* and ch.6 §6.4, but not implemented.

## Fix
- **`src/autobook/pipeline/bill_matcher.py`.** Replaces the stub with the real API.
  - `match_bills` (`:491-524`) is a pure function over the rows, the bills with their
    kind, the configuration and the ids already linked. It returns one
    `(doc_match, doc_id, doc_candidates)` result per row.
  - `read_and_match_bills` (`:527-568`) reads the bills through #27's `PaperlessReader`
    in exactly two queries, bills first and credit notes second. It returns the
    results together with `skipped`, `duplicates_dropped`, `conflicts` and the
    consistent `bills` for #29.
  - The records (`BankRow`, `MatchConfig`, `BillForm`, `BillMatch`, …) are frozen and
    check themselves. The configuration has no defaults: the window comes from D2's
    measurements.
- **Invoices.** Copies are grouped by checksum *or* document id, transitively. An
  invoice whose copies disagree on total, currency, date, correspondent or kind, or
  whose document came back in two forms, is *conflicting* and never pairs. This refines
  proposal 0002 §4.3's "deduplicated by `original_checksum`", and ch.5 says so.
- **Docs.** ch.5 *Bill matcher* gains the API, the six rules and the residuals. ch.6
  §6.4 steps 1–5 now use the same wording. The threat model updates the matcher bullet
  and adds the gaps under *Known gaps*.
- **Tests.** `tests/test_skeleton.py` adds `autobook.pipeline.bill_matcher` to
  `IMPLEMENTED`. The new `tests/test_bill_matcher.py` covers the rules.

## Verification
- **Claim:** a link exists only for a single exact candidate in the date window, with a
  compatible correspondent, matched one-to-one across the batch. Weak candidates count
  toward ambiguity.
  - **Checked:** `src/autobook/pipeline/bill_matcher.py:373-403` (candidates: exact
    cents, currency and kind, the inclusive window, strong or weak fit) and `:406-434`
    (pairs: one candidate per row and one row per invoice).
  - **Test:** `tests/test_bill_matcher.py:297`, `:308`, `:344`, `:352`, `:369`, `:380`.
- **Claim:** duplicates are one invoice; disagreeing copies and documents that change
  between the queries never link.
  - **Checked:** `bill_matcher.py:302-327` (grouping by checksum or id) and `:330-350`
    (conflicts, consumed invoices). A conflicting invoice is refused at `:416`. A
    consumed conflicting invoice is kept as a candidate at `:385-386`.
  - **Test:** `tests/test_bill_matcher.py:321`, `:398`, and one test for each
    disagreeing-copy and changed-document case at `:739`, `:750`, `:760`, `:780`,
    `:806`, `:820`, `:836` and `:846`.
- **Claim:** the result does not depend on the order of rows or bills.
  - **Checked:** candidates and claims are computed for the whole batch before any
    pairing (`bill_matcher.py:406-434`).
  - **Test:** `tests/test_bill_matcher.py:477` builds one mixed batch, including a chain
    where a greedy matcher would link. It checks the result against literal values, then
    over 20 seeded permutations of the rows and the bills.
- **Claim:** a link changes nothing else, and the matcher does not import the ledger.
  - **Checked:** `BillMatch` carries only the row key and the three document fields
    (`bill_matcher.py:235-247`).
  - **Test:** `tests/test_bill_matcher.py:608`. The input rows are frozen and compare
    equal before and after. The test also walks the module's syntax tree with full
    dotted names and resolves relative imports. It refuses `autobook.book` and any
    run-time importer, renamed ones included. The walk is self-tested on literal
    sources.
- **Claim:** two queries per batch, bills first, over a range that cannot overflow;
  reader errors propagate unchanged; an empty batch makes no query.
  - **Checked:** `bill_matcher.py:474-488` (range on ordinals, clamped) and `:545-560`
    (the two queries).
  - **Test:** `tests/test_bill_matcher.py:673`, `:712`, `:726`.
- **Red → green:** with the production change reverted to the stub, 26 of the 31 tests
  in the run fail inside their bodies. The 5 that pass are `tests/test_skeleton.py`.
  With the change applied, all 31 pass. The full `nox -s gate` passes (fmt, lint,
  `mypy --strict`, tests, licences, typos, docs), and the test environment collects
  every test module.
- **Not covered here, by design:** the five threat-model *Known gaps* above. Two need
  staging to store linked checksums (build step 3). The other three need more from
  #27's reader. All five block #41. Two more follow-ups are tracked separately: a
  document with malformed metadata (for example a missing checksum) currently makes
  #27's reader raise, which aborts the batch, and the order test for the changed-checksum
  case does not vary the order of the bills, because the fake sorts them.

https://claude.ai/code/session_01Kp2ALeyeL4XRXhuafADJHv

Fixes #28
