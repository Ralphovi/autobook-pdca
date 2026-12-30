**Attacker-reachable inputs this diff touches:** none at runtime, because the patch only adds a document. The contract it fixes will carry these untrusted inputs: payee and narration (counterparty text), statement amounts, dates and line keys (OFX file), the driver's checksums, the user's edits to the ledger during or after a run, and the bill URL. I reviewed it as the design of the writer's apply path, the component the threat model ranks first.

## Findings

- NEEDS-HUMAN [impl] — **High, narrow case** (threat model: "a row is booked twice, or a transfer from both statements"). `docs/design/specs/apply-in/v1.md:793`, with `:298-300` and `:304-311`: **the new reverse counterpart rule misses a lost transfer whose movement in the other bank account is not in whole cents, so the transfer can be booked again.**
  - **Input and who controls it:** a hand-written ledger entry, which the user later edits. No attacker is needed.
  - **What goes wrong:** W23 finds the reverse counterpart only where the claiming row's `other_rows.postings` move the batch row's source account. For an `unverified` match, that field leaves out any sum "not in whole cents" (`:300`). The text says these sums "do not show every movement" (`:304`), but the remedy, `settlement_accounts`, lists settlement accounts only. For an ordinary bank account the evidence is dropped without a trace. `autobook resolve` does keep it (`:309-311`, `:4620-4622`), but `apply-in` has no field that passes it to the writer.
  - **Concrete input:** the third case of C16 (`:3752-3754`) with one change.
    1. The hand-written entry of 9 July is `Savings 200.00`, `Checking -200.005`, `Expenses:Rounding 0.005`. The Savings line of 10 July matched it exactly, and the row is now `unverified`.
    2. The user moves the entry to 15 July, so its content hash is lost.
    3. The batch has the Checking line of 8 July, -201.50, approved as `Expenses:Household`.
    4. `other_rows.postings` holds Savings and no Checking posting, and `settlement_accounts` is `[]`. The batch row does not move Savings either, so neither direction of the counterpart rule applies.
    5. The moved entry is seven days from the line, outside every window. As it was booked, its amount in Checking is not the line's, and a hand-written entry is not in the transfer screen.
    6. The row is `created`, beside a transfer that is still in the ledger. With -200.00 in the entry, C16 says the same row must be queued.
  - **Fix:** carry every account the lost entry moved, by the reader's non-zero rule, instead of only the settlement accounts. Let the second case at `:793` read that field. W23 can still select the settlement accounts from it through `clearing_accounts`. Add this input as a conformance case, since C16 and C20 do not cover it.
  - **Confidence:** worked out from the text. There is no writer to run it against.

## Checked, no finding

- **Balances on or before a bookmark (W73, W74, W78, C19).** Such a balance cannot fail or defer a batch, and `apply-out` never returns a second bookmark for the same day. A held account cannot complete a statement this way: W14 queues every row that touches it, so step 7 does not evaluate the account. A statement can complete although its `already_reconciled` difference is not zero. The brief decided that, and open question 30 states it.
- **Approval against what is written.** `rows` holds only rows marked `a` and matches the user confirmed. W17, W18 and W54 to W56 check the sum, the source posting, and each posting's account, amount and currency. Every posting has an explicit amount.
- **Replacing the file.** The compare runs before the journal and again before the exchange. There is no fallback to a plain rename. A symbolic link that appears before an exchange back ends as `conflict`, and the pre-image hash is never taken again later.
- **Privacy.** Queue reasons are fixed text. The message for a malformed document names the contract and field and must not repeat a value (`:1150-1153`). A hold is reported by kind and checksum.
- **Money.** Amounts are integer cents, or decimal text for amounts the user wrote. No example has a float.
- **Counterparty text.** Payee and narration are read by no check and only rendered in step 4. Escaping is the entry-format specification's job, which this patch does not change.
- **Examples.** I ran a script over every `apply-in` and `apply-out` block. All parse, each object has exactly the keys of its table, and all postings sum to zero. The output rows match the input rows where an example shows both. I found no IBAN-shaped string, and the names are placeholders.
- **Red gate.** `gate-logs/C4-ci.log:307` shows only the broken link to the new file, which the brief attributes to the gate's tree not tracking added files. It has no security meaning.

<!-- pdca:leaf-complete -->
