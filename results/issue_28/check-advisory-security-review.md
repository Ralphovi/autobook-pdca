# Advisory security review — issue 28 / bill-matcher

**Untrusted inputs this diff touches:** paperless-ngx metadata (threat model *Where untrusted input enters* #7): the `Bill` records (total, currency, `created`, correspondent ID, type, checksum) and the document list that `PaperlessReader.bills()` returns, read in `read_and_match_bills` (`src/autobook/pipeline/bill_matcher.py:527-568`). Statement-derived fields (#1/#2) reach the matcher only as a typed `BankRow` (amount in cents, sign, currency, date, normalised token). No caller passes rows yet (`bill_matcher.py:25`). The output is a `BillMatch` hint and not a ledger write, so no review-file, ledger or model-adapter surface is touched.

## Findings

- NEEDS-HUMAN [human] — **No severity today; High once #41 writes links (the threat model rates "a wrong document link is written" as High).** `src/autobook/pipeline/bill_matcher.py:553-560` and `.oss-scanner/threat_model.md:251-270`.
  - **Input and who controls it:** a document author, or paperless's model-assigned metadata, controls whether a competing bill reaches the matcher at all. Clearing or garbling its total field makes the reader skip it, and so does retyping it to an unconfigured type or giving both copies a new checksum between the two queries.
  - **What goes wrong:** the matcher only adds skipped documents to a count, by reason (`:560`). So removing one competitor turns an `ambiguous` row into `linked`. The brief's invariant says a misread total "can only fail to link", and this breaks it. The patch records this case, and two others in the same class (a disagreeing copy missing from the read, and both copies re-checksummed between the queries), as new *Known gaps* (`threat_model.md:261-270`). It says "where that goes is not decided yet" and names no tracking issue. Entries under Known gaps are not reported again by later reviewers, so without an issue nothing makes sure they are closed before #41 starts writing links.
  - **Concrete input (synthetic):** documents 3 and 4, both bills of `EUR42.90` created 2026-01-02, with distinct checksums and the same confirmed correspondent for `BEISPIELMARKT`. One `out` row of 4290 EUR posted 2026-01-05 gives `("ambiguous", None, 2)`. Empty document 4's total field, so the reader returns it as `skipped["missing_total"]`, and the same row gives `("linked", 3, 1)`.
  - **Why `[human]`:** closing this needs more from #27's `PaperlessReader` API (skipped IDs, or one consistent read), which the brief puts out of scope. A human has to decide whether to accept the gap with a tracking issue that blocks #41, or to change #27's API.

## Checked, no finding

- **Privacy:** error messages name only fields and positions, never a token, key or type name (`bill_matcher.py:78-122, 198-213, 440-471`). The module does no logging or printing and no I/O beyond `reader.bills()`. Correspondents appear only as integer IDs, never names (`:191`, `:360`). The test fixtures are synthetic (`Beispielmarkt GmbH` / `BEISPIELMARKT`, invented IDs, no IBANs).
- **Money:** amounts are compared as exact integer cents together with the currency (`:389-395`). No float appears and nothing is parsed from a money string.
- **A link changes nothing else:** `BillMatch` carries only the key and the three `doc_*` fields (`:234-247`). The module does not import `autobook.book`, and the test checks this with its own full-dotted-name syntax walk.
- **Order independence and ambiguity:** candidates and claims are computed for the whole batch (`:406-434`). A conflicting invoice never pairs (`:416`), and a consumed conflicting invoice is kept (`:386`). Weak candidates count toward ambiguity. The tests cover disagreeing copies, documents changed between the queries, and seeded permutations, so these attacker-reachable cases are tested and not only the friendly path.
- **Crash and exhaustion from paperless data:** the query range is computed on ordinals and clamped (`:474-488`), so a date near the ends of the calendar cannot abort the batch. Grouping is roughly quadratic in the number of copies that share one checksum. I timed it in this sandbox: 16,000 identical-checksum documents took 0.48 s, which is proportionate.
- **Weak `doc_id` used as rule input:** only documentation enforces this today (`:238-241`). It is harmless while nothing calls the matcher, and it is for #41 and #43 to honour.

<!-- pdca:leaf-complete -->
