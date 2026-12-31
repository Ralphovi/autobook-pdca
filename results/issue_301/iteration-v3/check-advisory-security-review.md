**Attacker-reachable inputs this diff touches:** the diff is a specification, with no code. It fixes how the future writer treats statement lines (OFX contents, item 1 of *Where untrusted input enters*), driver-supplied files that raise holds (item 2), entries that the ledger's other writers save (item 4), and echoed payee and narration text. The writer is designed only, so this is judged against the design.

## Findings

- NEEDS-HUMAN [impl] — **High** (threat model: "a transfer [booked] from both statements"). `docs/design/specs/apply-in/v1.md:576-580`, with W32 and W33 (`:532`, `:533`), the bound form in W30 (`:530`), and open question 15 (`:3505`): **the bookmark switches off the duplicate search in a transfer's destination account, so a transfer already booked from the other statement is created again.**
  - **Input and who controls it:** two ordinary bank statements handed over at different times. No attacker is needed.
  - **What goes wrong:** the text says an entry on or before "the bookmark of the **searched** account" is "in no exact search". W32 and W33 search the destination account, and both read `bookmarks`. The design limits the match predicate by the **source** account's bookmark (0005 §8.2; `docs/design/architecture/05-building-block-view.md:1368`), and only because such an entry cannot be a new *match*. The destination search never selects a match. It only queues, and it ignores claims because the entry "may be this very transfer" (0005 §10.3 step 3). That the entry is evidenced by the destination's own line is the reason to queue, not a reason to hide it. Question 15 justifies the bound for the transfer screen only, by claims that are gone. It does not say that the destination duplicate search loses its evidence too.
  - **Concrete case (synthetic, traced by hand):**
    1. B's line of 29 June, +100.00, was booked as entry E: B +100.00, `Income:Other` -100.00. B's June statement completed, so B's bookmark is 30 June with a balance of 1,000.00. E is not in `in_transit`.
    2. A's statement arrives later with a line of 1 July, -100.00. The user approves a create A -100.00, B +100.00.
    3. A's search finds nothing, because E does not move A. B's search would find E, two days away, but the bookmark hides it. W34 does not help, since the same bound applies there. W36 to W39 see no counterpart, because B's row has left staging. The row is written, and B now holds 1,100.00.
    4. B's July statement has no lines and closes at 1,000.00. The new posting is a counterpart posting (`:624-627`) and its span is covered, so the expected balance is 1,000.00 + 100.00 = 1,100.00. W69 records `asserted`, and the statement can complete over the double booking.
  - **The user is not warned:** the spec requires the review to build what it shows by the same rules (`:584-586`), so the review shows no candidate either. The remaining signal is the later `autobook status` report of an unmatched in-transit posting.
  - **Before B completes, the same row is queued** as `needs a match decision`. The result therefore depends on which statement is finished first.
  - **Fix:** apply the bookmark only to searches that can select a match, and to the source account's own searches. Exempt the destination searches of W32 and W33, and the destination screens W30 and W42 compare. Narrow question 15 to match. Add the case above as a conformance example, expecting `queued` with `needs a match decision`. None of C1 to C11 covers it: C10 is the only example after a completed statement, and there the older transfer was matched on both sides.

## Checked, no finding

- **Approval:** the batch is only rows marked `a`, plus chosen or held matches (R5). Withdrawn approvals are excluded, `unverified` rows never enter, and an empty shown set stays distinct from none (R2).
- **Re-run and crash paths:** a row in the ledger already, or `applied` with its entry gone, is left out and never re-created (W09 to W11). `decide` leaves an `applied` row `applied`, so a refused batch does not lose `was_applied`. A batch that is not applied marks nothing applied (R12).
- **Compare, exchange and rollback:** the include set, the kept pre-images, metadata, symbolic links, ACLs and the checked exchange back all have a check (W01 to W07, W40, W44 to W52, W57 to W59, W72 to W74). A conflict exchanges nothing away. The pre-image hash is the one seen at the check, so a later save cannot become the baseline (`:738-742`).
- **Matches:** `match.hash` is never null. Identity must resolve to one entry in the whole ledger, in step 3 and again in step 6, and a failure after the write rolls the whole batch back.
- **Money:** integer cents with a currency; the ledger's own amounts are decimal strings. I parsed every JSON example: none holds a float, and every create's postings sum to zero.
- **Privacy:** contract errors name the field path and MUST NOT repeat a value (`:814-817`). A refused hold is named by kind and checksum only. The examples use synthetic names, with no IBAN.
- **Holds:** a hold that resolves to no account refuses the run instead of being dropped. One file for an unconfigured account can then stop `apply` for every account. The spec states this itself as open question 13, so it is not raised again here.

No reproducer was run, because the writer does not exist yet. The finding rests on the text of the spec and of proposal 0005.

<!-- pdca:leaf-complete -->
