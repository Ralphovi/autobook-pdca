# Security review (advisory)

**Attacker-reachable inputs this diff touches:** none in code, since the patch is documentation only. The new specification governs how the future writer treats three inputs of the threat model: saves and permission changes by the ledger's other writers (item 4), the review file handed back (item 5), and crashes at any point.

## Findings

- NEEDS-HUMAN [impl] — **High** (threat model: "the owned file is replaced ... without the compare (every ledger file, the kept pre-images and the resolved include set ...)"), `docs/design/specs/recovery/v1.md:254`. **The last compare before the exchange leaves out the include set and the owned path's file type.**
  - **Input and who controls it:** another program, or the user, adds a file to the ledger tree while the journal and the scratch file are being written.
  - **What goes wrong:** item 6 says only "Compare every file and kept pre-image again, then exchange". A new file that starts to match an `include` glob changes no file on the journal's list, so an implementation of item 6 as written exchanges. 0005 §10.3 step 1 (`docs/design/proposals/draft/0005-beancount-ledger.md:1829-1833`) requires the include set to be compared "with every re-hash before the exchange". 0005 §10.6 also requires the `lstat` of the owned path to be repeated there.
  - **Why the other documents do not close it:** for an `apply`, apply-in W45 and W06 still ask for both checks (`docs/design/specs/apply-in/v1.md:651`, `:612`). But this list says it holds "for `apply` and for `undo` alike" (`:242`), and apply-in's checks do not cover an undo. An undo's own read-back should catch the new file afterwards ("no other file changed", 0005 §10.5). The result is then a write and a rollback (exit 6) where a refusal with nothing exchanged (exit 4) is required.
  - **Test that shows it:** setup J already includes `accounts/*.bean`. In a live run, after item 5, create `accounts/new.bean` with one comment line and change no existing file. Run it for `apply --from F` and for `undo B`. Required: nothing exchanged, the new content recorded `rejected`, no journal left, exit 4. JT6 (`:863`) covers only a save into the already listed `hand.bean`, and only for `apply`.
  - **Fix:** have item 6 name every file, the resolved include set, the kept pre-images and the `lstat` of the owned path (W45, W06), and add this variant to JT6.

## Checked, no finding

- **Journal privacy.** Mode `0600` under the final and the scratch name, in a `0700` directory (R1, JT1, JT3 with umask `022`). The journal holds ledger content and check inputs, and nothing in the text sends them to a log or a backend.
- **Permission changes around the exchange.** W51 and W52 include mode, owner, group, ACL and extended attributes. JT10 runs meta-edit in four variants, so comparing the mode alone fails it.
- **A saved version lost.** An exchange back that finds a second save records nothing and keeps every file (JT11). Records that come without a commit must also be durable before the journal is removed.
- **Applied without validation.** Passing item 7 commits nothing (JT9). The `resolve --keep-current` exception leaves failing rows `unverified`, as 0005 §10.4 says.
- **Approval bound to what was shown.** A reapproved create is validated only against its booked destination, and another account typed over it is refused (R5, RA3, RA5). The gate results and the postings they were computed on are replaced together (RA4).
- **Own-entry exemption.** It needs exactly one entry with the row's proposal ID and a passed read-back (W54 compares date, accounts, amounts and currencies). It ends when the row is rejected or undone (OE6), and the booked and counterpart holds remain (OE3, OE7). I found no edit that uses it to release the lost entry's own hold.
- **File rule.** It applies to creates only, by path and SHA-256. An entry moved into a changed or new file stays a possible entry.
- **Money.** Amounts are integer cents or decimal strings. No float appears in the journal's shape.
- **Limits the document states itself,** not raised again: `apply` keeps the narrower W23 until #38 (FP2 and FP3 pending), `moved_accounts` after a reapproved match (open question 16), and SQLite durability (#38).

**Basis:** I read the text and ran nothing, because the writer and `resolve` are not built. C4-ci is red only for `docs/design/specs/README.md:23: broken link: recovery/v1.md`, the one finding the brief allows.

<!-- pdca:leaf-complete -->
