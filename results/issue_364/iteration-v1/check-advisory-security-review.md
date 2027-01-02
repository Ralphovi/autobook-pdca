Attacker-reachable inputs this diff touches: **statement lines** (amount sign, posting date, currency and source account of each admitted OFX line, controlled by the bank or whoever can cause a payment), and **which account a rule or guess proposes**. They now decide which other rows are queued. Memo text, review-file parsing, paperless data and the model adapter are not touched.

- NEEDS-HUMAN [impl] — **High** (a transfer booked from both statements). `src/autobook/pipeline/correlator.py:578-580`, with the loop that should cover it at `:490-492`. **Queueing a line for a held FX leg releases the same-currency line it was reserving, which becomes a plain `create`.**
  - **Input and who controls it:** ordinary statement lines on three of the user's accounts. No attacker is needed.
  - **What goes wrong:** the new hold gives a decidable row a reason, so it is not kept and reserves nothing. The loop that queues "the lines it expects" runs only over `unresolved.keys() - decidable`, so it skips this row. If the third-account line is not itself ruled back into G, it is not a pair partner and nothing queues it. Before the patch it was "pending transfer".
  - **Concrete input**, run through `propose`, `review` and `decide` in the `tests/test_fx_gate.py` world. A is EUR; B and G are GBP sources, configured in the order A, B, G. Rules: `OVER` to G, `MOVE` to B, `SHOP` to `Expenses:Food`. Lines, all on one day: A `OVER ONE` -100.00 EUR, G `MOVE ONE` +85.00 GBP, B `SHOP ONE` -85.00 GBP.

    | | MOVE ONE (G) | SHOP ONE (B) | reservations |
    |---|---|---|---|
    | production change reverted | `create` | `queue`, "pending transfer" | 1 |
    | with the patch | `queue`, "counterpart not bookable" | **`create`, no reason** | 0 |

    With the patch, `a` on both rows in the same review is accepted (exit 0) and both become `approved`. The -85.00 GBP leaving B is then approved twice: once as the transfer, once as food. The review gives no warning on the SHOP row. `a` on both was also accepted before the patch, but the SHOP row then said "pending transfer".
  - **Why it is in scope:** the patch creates this case. It is the harm the brief's invariant forbids, moved to a third account. Chapter 5 already admits that a second side can stay create-eligible where the first is queued, but this line was caught before. Apply's planned check for two sides of one transfer (#38) is not there yet.
  - **Suggested fix:** have the `:490-492` loop also cover rows queued by `_held_into_account_of`. `setdefault` keeps "pending transfer" for case 9. A scratch version of this queued the SHOP row, and the existing correlator and FX-gate tests still passed.

- NEEDS-HUMAN [impl] — **High** (test gap for the finding above). `tests/test_fx_gate.py:3303-3321`. `test_a_line_that_is_half_of_a_transfer_in_its_own_currency` covers only the friendly shape, where B's line is ruled back into G and so is a pair partner. Add the one-way shape: B's line ruled to an expense, and one with no rule. Assert that neither is `create` and that neither loses its transfer reason.

Checked, no finding:

- **Hold condition:** `_held_into_account_of` requires opposite signs, a date within five days, and an account named by an *FX leg* or *two currencies* leg. *Unknown* currency is left out through `fx_gate.excludes`. No amount or rate is compared across currencies, and no float is introduced.
- **Stale approval:** the GBP line's disposition and reason change, so its revision rises and an older review cannot approve it. The patch's staged-first test covers this.
- **Approved and taken rows:** an approved row keeps its standing reservations in `_pair`. A held line that an approved row books is `matched`, so it holds nothing.
- **Kept edits:** `_if_let_in` clears `gate_held`, which disables `held_into` for the row being asked about. `_beside` reports the new reason.
- **Resource use:** the new scan is held rows times decidable rows. 3,000 by 3,000 with no early hit took 0.33 s, against 0.01 s before. That is not out of proportion.
- **Privacy:** queue reasons stay fixed text. No memo, account or amount reaches a log or model request, and the fixtures are synthetic.

<!-- pdca:leaf-complete -->
