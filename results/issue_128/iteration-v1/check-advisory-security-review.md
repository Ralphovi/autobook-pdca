**Attacker-reachable inputs this diff touches:** OFX memo, amount and currency (item 1), through `classify` to the gate and `out_of_scope`; entries saved by the ledger's other writers and the accounts' `open` directives (item 4), through the early match and the live chart; the saved review file (item 5), through the gate in `decide`.

One finding.

- NEEDS-HUMAN [impl] — **High** (threat model: "a row is booked twice"; latent, because the writer is not built, but the approval is recorded today). `src/autobook/pipeline/disposition.py:535` (with `src/autobook/pipeline/correlator.py:174-176` and `src/autobook/pipeline/review_parser.py:958`): **`a` still creates beside a currency conversion the user booked by hand.**
  - **Input and who controls it:** a hand-written conversion in the ledger (the user, an ordinary action), plus a bank line whose memo a rule or kNN books to an expense (the counterparty or the bank writes the memo). No attacker is needed.
  - **What goes wrong:** `match_existing` returns the queue reason "the entry moves more than one currency" for such a candidate, with no `claim_key`. The new loop skips every result without a `claim_key`, so the gate never sees the candidate's postings, `dropped` stays empty and `match_held` is not set. The row's own postings pass, so nothing in `decide` refuses `a`. This is the most typical candidate the gate should hold. Brief case 7 requires exit 5 where only the candidate's postings are held, and 0005 §7 names any candidate with movements in more than one currency as needing `m`. A single-currency entry into the same account is refused correctly.
  - **Reproduced** in a scratch copy with the `tests/test_fx_gate.py` helpers. The ledger holds `2026-01-02 * "conversion"`, `Assets:Checking -10.00 EUR @@ 8.50 GBP`, `Assets:Pound 8.50 GBP`. A rule books `GROCER` to `Expenses:Food`, and the statement line is `GROCER ONE`, `-10.00` EUR.
    - After `propose`: `queue`, "the entry moves more than one currency", `match_held` NULL, `fx_gate` `[]`. The review shows `Expenses:Food` and the reason, but not the entry.
    - After `a` with the account unchanged: `decide` exits 0 and the row is `approved` to `Expenses:Food`. The expected result is exit 5.
    - The same happens where an `auto = false` rule proposes the GBP account and the user types `Expenses:Food` over it: exit 0, `approved`.
  - **Scope:** the queue reason comes from the base, but the refusal beside a held candidate is what this patch adds, and it misses this case. Setting `match_held` for that search result as well would close it.
  - **Test gap:** `test_a_row_whose_one_candidate_is_held_waits_for_confirmation` books only single-currency EUR entries (`Books.book`), so it cannot catch this. Add the conversion above as a case.

**Checked, no finding:**

- **Typed-over accounts and split parts.** Every saved posting is gated against the live chart, the configured currencies and those staging holds. An excluded leg refuses the file; an unknown currency the review did not show records no approval, with or without `shown`. Results are compared per account, currency and result, so a warning for one account does not cover another.
- **A result that changed since the review.** `left_out` records nothing, and it is decided before the parser's own currency check.
- **Stale reviews and upgrades.** A change of `fx_gate` or `match_held` raises `revision`, and NULL equals `[]` and 0. `decide` reads an older store without the new columns. A malformed `fx_gate` value raises and is never read as "nothing held".
- **Transfers.** Rows the gate holds, `out_of_scope` ones included, are ineligible for pairing, reserve nothing, and still make the same-currency counterpart "counterpart not bookable". They skip the amount screen, as 0005 §7 and the brief decide.
- **Discarded destinations.** They reach staging only as gate evidence, or as `proposed_splits` of an `out_of_scope` row. They are not shown as a proposal.
- **Forged review rows.** The gate's comment holds only account, currency and a fixed result text, and no memo text.
- **Privacy.** The new notices hold a row ID or a count: no memo, amount or account. No network or model path is touched.
- **Money.** Cents stay integers; no float was added.
- **Resource use.** The repeated search ends, since each round drops at least one row. 400 identical lines against one held entry took 0.24 s.

<!-- pdca:leaf-complete -->
