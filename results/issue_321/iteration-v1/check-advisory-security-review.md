# Security review (advisory): recovery specification, R1 to R6

**Attacker-reachable inputs this diff touches:** no code path, since the patch is documentation only. As a design for the writer, journal and claims (the threat model's top components) it governs one untrusted input, *the ledger's other writers*: an editor or Fava save, a removed `autobook-id`, a changed or deleted entry. It also governs accidental crashes. Findings are therefore against the design. Nothing was executed, because the writer, recovery and `resolve` do not exist yet.

## Findings

- NEEDS-HUMAN [human] — **High (a transfer booked from both statements), narrow path.** `docs/design/specs/recovery/v1.md:496` and `:510`: reapproving an `unverified` **match** replaces `hash` with the newly shown entry's fingerprint, but keeps the old `postings` and `moved_accounts`. The stated reason, "a reapproval writes no entry", holds for a create. It does not separate the cases for a match, because a match never writes an entry, yet R2 (`:311`) still records the accounts of the entry it matched.
  - **Input and who controls it:** the matched entry, edited by the user in an editor or Fava. No attacker is needed.
  - **What goes wrong:** the evidence then pairs the new entry's fingerprint with the old entry's accounts. If that entry is lost before `resolve`, the counterpart hold misses an account the user was shown and approved.
  - **Concrete case (synthetic):**
    1. `m1` is `unverified`, a chosen match of Checking −30.00 to H. H carries an `autobook-id` and posts Checking −30.00, Visa +30.00.
    2. The user edits H to Checking −30.00, Visa +20.00, Savings +10.00. A new review shows it, and `m` plus `decide` reapproves it. The identity and the Checking movement still agree. `moved_accounts` stays Checking and Visa.
    3. Before `resolve`, the user removes the `autobook-id` and changes H to Checking −30.10, Visa +20.20, Savings +9.90.
    4. A Savings line of +10.00 is approved as a create from an income account, then `apply` runs.
  - **Why nothing else catches it:** the exact search misses 9.90, and the transfer screen needs the ID. W23 as it stands looks only for the same fingerprint or the claiming row's amount (`docs/design/specs/apply-in/v1.md:629`). The counterpart rule would queue the line, but only if `moved_accounts` named Savings.
  - **Limits:** once W23 is widened to R6's possible entries, this edited-entry case should be held. The case where H is **deleted** stays unheld, although FP7 (`:818`) requires that hold for a deleted entry whose accounts are recorded.
  - **Test gap:** RA1 (`:805`) changes only H's narration, so no test reapproves a match whose accounts changed.
  - **Decision needed:** the brief (criterion 7) fixes "not added", so this is not the builder's to change. The safer rule is to keep the old accounts and, for a match only, **add** those of the entry the new review showed. A test would be the case above, expecting the Savings row to be queued.

## Checked, no finding

- **Second booking after a crash (R1).** The journal is durable before the exchange, and the pre-image is durable and published before it. The compare is repeated, the replace is an exchange, and the journal goes only after a durable staging commit. The spec itself lists the store's current commit durability as a gap for #38.
- **Displaced versions (R1).** A pre-image with a changed hash is never re-recorded, so a later save cannot become the baseline. The refusal and rollback paths keep the displaced or rejected content.
- **The new own-entry exemption (R4, R6, OE1 to OE5).** It needs a unique proposal ID and a passing create read-back, and it applies to created rows only. Another row's entry stays held while located, as booked, through other possible entries and as a counterpart. I found no edit that uses the exemption to get a second entry written.
- **Holds under edits (R3, R4, R6).** An edited sibling counts again, also in later runs, because the rendered fingerprint is kept apart from `applied_hash`. The file rule is limited to creates and to files with an unchanged hash.
- **Approval binding (R5).** A create is validated only against its booked destination, and a review naming another account is refused (RA5). I found no path to an unapproved account.
- **Money.** Journal amounts are integer cents or decimal strings. No float appears.
- **Privacy.** The journal holds the owned file's previous content and the check inputs. It is `0600` in a `0700` directory, under its scratch name too. The examples and tests use synthetic data.
- **Width of W23 until #38 (FP2, FP3 pending).** This is a real interim gap in `apply`, but the brief decided it and the spec records it as open question 6. The writer is not built, so it is not raised again. It does need W23 widened before the writer ships.
- **Gate C4-ci.** Its log shows one failure, `docs/design/specs/README.md:23: broken link: recovery/v1.md`, which is the one the brief allows. It has no security relevance.

<!-- pdca:leaf-complete -->
