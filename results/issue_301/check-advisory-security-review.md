# Security review (advisory)

**Attacker-reachable inputs this diff touches:** none at runtime, because the patch adds one draft specification and one index row and no code. I reviewed it as the contract #37 will build. In that role it carries counterparty text (`rows.payee`, `rows.narration`), bank-stated amounts, dates and closing balances, a paperless document ID (`rows.document_url`), and a ledger that other programs can change during or after a run.

**Result: no finding.** Nothing here needs a human decision or a rebuild on security grounds.

## What I checked

Paths are in `docs/design/specs/apply-in/v1.md` unless another file is named. I traced each case by reading the rules against proposal 0005 and `.oss-scanner/threat_model.md`. No writer exists, so nothing could be run against an implementation.

- **Double booking (High class), evidence of a lost entry: this round's change.** The `other_row` object now takes `postings` and `moved_accounts` from the journal, never from the ledger as `autobook resolve` finds it. `null` ("not known") is distinct from `[]`. I tried four cases, and W23 queues the row in each:
  - the user moves the matched entry between the crash and `resolve` (C16);
  - an invalidated approval leaves only the old proposed destination in staging (C17);
  - a fee makes the two sides differ, -201.50 against 200.00 (C16);
  - no record exists. The entry then counts as having moved every one of the user's own accounts, and only the affected rows wait (C16).
- **Double booking, one side approved as an expense in the same batch.** Checking -200.00 is approved as an expense and Savings +200.00 as a transfer from Checking. The reciprocal pairing (W39) does not see this pair. The projection (W42) does, because the second entry would enter the first row's transfer screen, so the later row is queued. Split over two batches, W33 catches it, since the destination search ignores claims.
- **Approved is what is written (Critical class).** W54 compares date, accounts, amounts and currencies. It does not name payee, narration, value date or document URL. W59 covers those by comparing the owned file's bytes with the rendered content. A plugin that rewrites the entry at load makes it "not as written" (W56), so it then counts against the batch's own searches.
- **Partial batch and conflicts (High class).** A failure in step 6 rolls back the whole batch and never queues a single row. Every exchange back is preceded by the symbolic-link check (W06) and checked by W52 and W77. A `conflict` marks no row applied and keeps every version.
- **False reconciliation.** A crafted or wrong closing balance cannot complete a statement over an outstanding line, an unevidenced posting, a changed reconciled period or an unconfirmed second currency (W65 to W74). The checks that depend on the "unrelated" judgements (W66, W67, W68, W70, W72) now read `unrelated`.
- **Holds.** A hold without a resolvable account refuses the run instead of being dropped. A hold on any leg queues a create (W14).
- **Counterparty text and privacy.** Payee and narration are plain strings, and the entry format escapes them (`docs/design/specs/entry-format/v1.md`, R5), so a memo cannot add a line to the ledger. A refused document is reported by contract and field path, "MUST NOT repeat a value". `queue_reason` is a closed set of fixed texts, and `apply-out` has no memo field.
- **Money.** Amounts are integer cents. The two decimal fields of `apply-out` are strings, so no float enters the contract.
- **Fixtures.** Names and narrations in the examples are visibly synthetic. A search for IBAN-shaped values and e-mail addresses found none. A throwaway script parsed every JSON block. It confirmed the exact key sets of the `apply-in`, `row` and `other_row` objects, zero-sum `postings`, a `lines` object for every `line_keys` entry, and `null` in `postings` exactly where `moved_accounts` is `null`.

## Notes, not findings

- **Settled deferral.** W23 does not fully cover an `unverified` entry that was edited but keeps its `autobook-id`, for example one moved out of the match window. It also does not cover a lost entry whose amount or account was changed. The specification leaves both to #302 under *Not decided*. They fall in the High class (a transfer booked twice), so #302 should close them before the writer ships.
- **Example coverage.** Every example has `"document_url": null`, so no `apply-in` vector exercises a linked bill. The entry-format vectors cover how the link is rendered.
- **Red C4-ci.** The only failure in `gate-logs/C4-ci.log` is the broken link to `apply-in/v1.md`, which the brief explains as an untracked-file artefact of the gate. It has no security bearing.

<!-- pdca:leaf-complete -->
