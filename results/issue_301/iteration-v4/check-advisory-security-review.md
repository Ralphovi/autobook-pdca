# Security review (advisory)

**Attacker-reachable inputs this diff touches:** none in code, since the patch is a draft specification and its index entry. As the contract #37 will build, it covers these untrusted inputs: OFX text and amounts (`rows`, `lines`, `closing_balances`), saves by the ledger's other writers during `apply`, driver-supplied files that raise holds, and paperless document links. I reviewed it as a design, against proposal 0005 and the threat model.

## Findings

- NEEDS-HUMAN [impl] — **High on the scale ("the owned file is replaced ... through an owned path that is a symbolic link"); low likelihood, because the window is only the read-back.** `docs/design/specs/apply-in/v1.md:554` (W06), with W58 and W59 (`:606`, `:607`), W52 (`:600`) and W77 (`:625`): **the exchange back in step 8 has no check that the owned path is still a regular file.**
  - **Input and who controls it:** the owned path, changed by another program of the user's. For example, a dotfile manager or sync tool moves `autobook.beancount` elsewhere and leaves a symlink, after the exchange of step 5 and before the restore of step 8.
  - **What goes wrong:** W06 runs only in steps 1 and 5. The later checks compare content and metadata (mode, owner, group, ACL, extended attributes). Read through the link, all of these are unchanged, so W58, W59 and W77 pass. If the batch then fails, for example at W72, the exchange back swaps the *link* instead of the file. The user's link ends up at the pre-image path, and the rejected batch stays in the file the user moved. The run would still report `rolled_back` (exit 6). The threat model wants the `lstat` check in "the preflight of every write", and the exchange back is a write.
  - **Shown by:** a throwaway script using `renameat2(RENAME_EXCHANGE)` on synthetic files. It exchanged the files, ran `mv owned real/owned; ln -s real/owned owned`, and then compared. Hash, mode, owner, group and inode were all equal through the link. After the second exchange, the owned path held the old content, the pre-image path was the symlink, and `real/owned` still held the rejected batch.
  - **Fix:** run W06 in steps 7 and 8 too, immediately before any exchange back, with outcome `conflict`. Add W06 to R11's `conflict` list for those steps. Proposal 0005 §10.6 names only the preflight and the check before the exchange, so the specification should list this as its own choice under *Open questions*.

## Already open in the specification, not raised again

These are decisions for the human who confirms *Open questions*:

- **Question 13** (`v1.md`, *The `hold` object*): a hold with no resolvable account refuses every `apply` (exit 2), and v1 cannot clear a hold. One file with a correction record for an account that was never configured can therefore stop booking for all accounts. This fails closed: nothing wrong is written.
- **Question 22** (W69, `:617`): a changed reconciled period defers the closing balance, where 0005 §10.3 would fail it. The checks on what the batch itself wrote (W54, W61) still run, so this does not let a wrong entry through.

## Checked, no finding

- **Double booking.** The destination-account search is no longer bounded by the bookmark (W33, W34 and the *Searches and screens* table). This closes the High finding of the previous round: a transfer already booked and reconciled from the other statement now queues the create. Only validated claims hide an entry from a create, and copied identities stay candidates (W30).
- **Transfer sides.** Rows that the gate or an earlier check queued still count as possible counterparts (W37 to W40), so the other side is not booked alone.
- **Approved equals written.** Date, accounts, amounts and currencies are read back (W54), and the owned file's hash must equal the rendered content (W59). The FX gate runs on the proposed and the saved postings separately (W27, W28).
- **Matches.** The identity must be on exactly one entry with the reviewed fingerprint, in step 3 and again in step 6 (W20 to W22). A failure in step 6 rolls the whole batch back, so there is no partial batch.
- **Saves and conflicts.** Apart from the finding above, a changed owned file or changed metadata after the exchange ends as `conflict` and is not exchanged away. A pre-image keeps the hash it had when swapped out, so a later save is not taken as the baseline.
- **Applied status.** Rows are marked applied only where the outcome is `applied`, in one transaction (R12).
- **Money.** Amounts are integer cents with a currency; decimal text is used only for entries the user wrote. A script over all 30 JSON examples found no float, and every posting list sums to zero.
- **Privacy.** Contract errors name the field path and never a value (R11). A match carries no document link, and the paperless base URL is refused if it holds credentials (`src/autobook/pipeline/paperless.py:372`). The narrations in the examples are synthetic, and there is no IBAN, document or correspondent name.

The patch ships no test, as expected for a docs-only change. The `docs` gate failure is a broken link to `apply-in/v1.md` (`gate-logs/C4-ci.log`) and has no security bearing.

<!-- pdca:leaf-complete -->
