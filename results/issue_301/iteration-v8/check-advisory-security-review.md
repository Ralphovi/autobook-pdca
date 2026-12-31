**Attacker-reachable inputs this diff touches:** none in running code, since the patch is `docs/` only. The contract it fixes will carry three untrusted inputs from the threat model: OFX line text, amounts, dates and closing balances (counterparty, driver); the paperless document link (document author); and edits by the ledger's other writers at any moment. I reviewed it as a design, against proposal 0005 and `.oss-scanner/threat_model.md`.

## Findings

- NEEDS-HUMAN [impl] — **High if built as written** (threat model: "a row is booked twice, or a transfer from both statements"). `docs/design/specs/apply-in/v1.md:296`, `:298-302` and `:4982-4991`: **the evidence W23 needs for a lost match is said to be kept by `autobook resolve`, but nothing says it is captured before the user can change the entry.**
  - **Input and who controls it:** a hand-written ledger entry, edited or deleted by the user or an editor between a crash and `autobook resolve`.
  - **What goes wrong:** `other_rows.postings` and `moved_accounts` must describe the entry "when the match was approved". For a match, `apply-in` carries only its identity and hash (`:237-239`). 0005 §10.4 gives the journal a copy of the `apply-in` inputs and the owned file's previous content, but only hashes of the other ledger files. If the entry is in another file and has changed, `resolve` cannot rebuild what it moved. The field also has no value for "not known": `[]` is defined as "the row is not `unverified`" (`:296`). An implementer then has two choices. Writing `[]` switches off the claiming row's side of the counterpart rule and the settlement rule. Refusing the document blocks every `apply`.
  - **Concrete case (synthetic, C16's third case with the edit moved earlier):**
    1. A batch holds a create and a Savings line of 10 July, +200.00, matched to a hand-written transfer of 9 July (Savings +200.00, Checking -200.00) in `main.beancount`.
    2. The run crashes after the exchange. The user saves the owned file, and moves the transfer to 15 July. Its content hash changes, so no entry has the match's identity.
    3. `autobook resolve BATCH --keep-current` leaves the match `unverified`. It cannot tell which entry was matched, so it has no postings to keep.
    4. The Checking line of 8 July, -201.50, approved as an expense, has no exact candidate. Without Checking in `moved_accounts`, W23 lets the create through, and the payment is booked twice: as an expense of 201.50 beside the transfer of 200.00.
  - **Why the examples miss it:** C16 and C20 both have the user change the entry *after* `resolve`, so they cover only the easy order.
  - **Fix:** say in R4 and in the #302 item that the writer takes a match's postings and moved accounts from ledger 1, once W20 has passed, and that they are in the journal before the exchange. `resolve` copies them and never reads them from the ledger as it stands. State what holds if they are missing: treat the entry as having moved every one of the user's own accounts, so the row waits. Add the order above as a case under C16.

## Checked, no finding

- **Approval and what is written:** only rows marked `a` are written (R5). `rows.postings` is tied to the row by W17 and W54, and a mismatch rolls the batch back. The FX gate runs separately on the proposed and the saved postings (W27, W28).
- **Memo text:** `payee`, `narration` and `document_url` decide no check. They reach the ledger only through the entry format's quoted text, which escapes quotes, backslashes and line breaks. `other_rows` and `lines` carry no memo.
- **Personal data in logs:** queue reasons are a closed set of fixed texts, `failed_check` is an ID, and the message for a malformed document must not repeat a value (R11).
- **Document link:** `null` on every match, and set only from a `linked` bill. The paperless client refuses a base URL with a user name or password (`src/autobook/pipeline/paperless.py:372`).
- **Money:** integer cents, or decimal text for amounts the user wrote. No float appears in the tables or the examples.
- **Exchange, symbolic links and conflicts:** W06 and W44 to W52, W58 to W60 and W75 to W77 match 0005 §10.3, §10.4 and §10.6. A saved version is never exchanged away, and no pre-image is hashed again later.
- **Partial batches:** a failure in step 6 or 7 fails the whole batch, and a non-`applied` outcome marks no row applied (R11, R12).
- **This round's three fixes:**
  - Leaving departed lines out of `line_keys` does not hide an unbooked line: the strike-out rule reads `lines` for the whole account and currency, whichever statement holds the line.
  - `moved_accounts` closes the sub-cent case.
  - Dropping the counting rule closes the copied-entry case (C17).
- **Examples:** a script over all 53 JSON blocks found no float, no `line_keys` entry without a line, no create whose postings do not sum to zero or do not start with the row's amount, and `moved_accounts` filled exactly on the `unverified` rows. The data looks synthetic, and I found no IBAN.

Not raised: open questions 13, 22 and 29, which the human has decided, and the red `C4-ci`, which is the known false broken link for an untracked file. No reproducer was run, because the writer is not built; the finding rests on reading the specification and 0005.

<!-- pdca:leaf-complete -->
