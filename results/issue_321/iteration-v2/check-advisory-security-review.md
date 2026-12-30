# Security review (advisory): spec-recovery-kept-state

**Untrusted inputs this diff touches:** saves, edits, deletions and restores of ledger entries by the ledger's other writers (threat model, *Where untrusted input enters*, item 4), and crash points. The review file (item 5) is touched through `decide` on `unverified` rows. The patch is documentation only and nothing in it runs, so the finding is against the contract that #38 and #39 will build. I traced it through the text; no reproducer can be run yet.

## Findings

- NEEDS-HUMAN [human] — **High (a transfer booked from both statements): after a reapproved match is lost, the hold does not cover the accounts that the reapproval showed.** `docs/design/specs/recovery/v1.md:518`, with the table row at `:504`.
  - **Input and who controls it:** an edit, then a temporary removal, of a matched entry by the user's editor or Fava. No attacker is needed.
  - **What goes wrong:** R5 keeps `postings` and `moved_accounts` as first matched, because "a reapproval writes no entry". That reason fits a create, whose booked destination governs. It does not fit a match, which never wrote an entry. A match's reapproval replaces `hash` and approves the entry as it now stands, which can post to other accounts. Once that entry is lost, the *booked* and *counterpart* footprints (`:577`) still use the old accounts.
  - **Concrete case (synthetic; Checking and Savings are both sources):**
    1. `m1` is an `unverified` `chosen` match of Checking −30.00 to H. H carries an `autobook-id` and posts to Groceries, as in RA1 (`:825`).
    2. The user changes H's second posting to Savings +30.00, keeping the ID. A new review shows this, and `m` on H is recorded. `moved_accounts` stays Checking and Groceries.
    3. Before a `resolve` validates `m1`, the user moves H to a file that is not included.
    4. A Savings line of +30.00 is approved as a create from an income account, and `apply` runs. H is not in the ledger, so no search or screen finds it. `m1`'s evidence does not name Savings and the create does not move Checking, so neither counterpart condition of apply-in's *A lost entry* holds (`docs/design/specs/apply-in/v1.md:830`). The create is written.
    5. The user puts H back and `resolve` marks `m1` `applied`. The transfer is now booked by H and again by the create. A stated Savings closing balance may expose it later; without one, nothing in this path does.
  - **Test coverage:** RA1 changes only H's narration. EV2 and FP7 use accounts recorded at the first match or write. No test loses a match after a reapproval that changed its accounts.
  - **Possible fix:** for a match, add the accounts of the reapproved entry to `moved_accounts`, never removing the old ones, and count its shown postings as booked too. Add the case above as a test.
  - **Why `[human]`:** the brief (criterion 7) prescribes "kept, so they are not", so a builder cannot change this without a decision.

## Observation, no action required

- **Low, wording only:** item 6 of R1's order (`docs/design/specs/recovery/v1.md:247`) says "every file and kept pre-image". It does not repeat that the resolved include set and the regular-file check on the owned path are compared again. The rules exist in apply-in W06, W44 and W45 and in 0005 §10.6, and `files` is defined as the include set, so I do not count this as a gap. JT6 tests only a save into an existing file. A new file matching an `include` glob after item 5 would be a useful extra case for #38 and #39.

## Checked, no finding

- **Own-entry exemption (R4, R6, OE1 to OE6).** It needs exactly one entry with the row's ID, a passing create read-back and a claim still in force. It does not lift holds through the lost entry as booked, through counterparts or through other possible entries. It ends on rejection or undo, and matches are not exempt. I found no way for it to release a second booking.
- **Commit and rollback order (R1).** The journal is durable before the exchange. No row is committed before the read-back and assertions, and the journal is removed only after the staging commit. A changed pre-image never becomes the new baseline. This agrees with 0005 §10.4 and §10.6.
- **Evidence source (R2).** Fields come from the journal, not from the ledger as `resolve` finds it, so an edit after the crash cannot rewrite the baseline.
- **Reapproval of a create (R5).** The booked destination is shown and governs, and another account typed over it is refused with exit 5 (RA5).
- **Privacy.** The journal holds the previous ledger content and the `apply_in` text. It is `0600` in a `0700` directory, under its scratch name too. Nothing here sends that content to a model backend, a log or a pack. The examples are synthetic.
- **Money.** Amounts are integer cents or decimal strings; no float.
- **Already disclosed, not raised again:** `apply` keeps the narrower W23 until #38 widens it, a copy that alone keeps an ID counts as located (open question 7), and the cost of the wide hold (open question 6).
- **Gate log.** The only finding in `gate-logs/C4-ci.log` is the broken link the brief allows (`docs/design/specs/README.md:23`). It has no security relevance.

<!-- pdca:leaf-complete -->
