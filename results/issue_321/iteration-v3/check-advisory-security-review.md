# Security review (advisory): recovery specification v1, R1 to R6

**Attacker-reachable inputs this diff touches:** none in code, since the patch is documentation only. The contract it sets governs three untrusted inputs of the threat model: saves by the ledger's other writers (item 4), the review file as handed back (item 5), and OFX line data copied into the journal (item 1). Nothing was executed. The findings come from tracing the text against `0005` and `apply-in`.

`rec` is `docs/design/specs/recovery/v1.md`.

## Findings

- NEEDS-HUMAN [human] — **High (a transfer booked from both statements): a reapproved match drops an account from its hold once its entry is deleted.** `docs/design/specs/recovery/v1.md:542`, with the table at `:529-530`.
  - **Input and who controls it:** an edit, then a deletion, of a matched entry, by the user or another program that writes the ledger.
  - **What goes wrong:** R5 keeps `postings` and `moved_accounts` as first matched, also for a match, because "a reapproval writes no entry". That reason fits a create, whose booked destination cannot change. A match never wrote an entry, and its reapproval accepts the entry as it now stands: `hash` is replaced (`rec:528`). The evidence then holds the new fingerprint beside the old accounts.
  - **Concrete case:**
    1. Take RA1 (`rec:865`): `m1` is `unverified`, a `chosen` match of Checking −30.00 to H, and H carries an `autobook-id`. Savings is a source account too.
    2. The user moves H's second posting from Groceries to Savings (+30.00). A new review has `m` on H, and `decide` records it.
    3. H is deleted before `resolve` runs.
    4. A Savings statement shows +30.00 in the match window, and the user approves a create for it from an income account.
  - **Why nothing holds that create:** while H was there, *current* held it. After the deletion, *booked* knows only Checking and Groceries, no *possible* entry is left, and the *counterpart* rule finds Savings neither in `moved_accounts` nor through the create's postings. This follows from R6 and from `apply-in` W23 alike, so widening W23 does not close it. If H is then restored, "no command is needed" (`rec:619`), `m1` can pass on its own match, and Savings has the +30.00 twice.
  - **How this differs from open question 15** (`rec:952`): that question accepts forgetting a state no run recorded. Here `decide` did record an approval of it.
  - **Test gap:** RA1 changes the narration only, so no test shows this.
  - **Decision needed:** the brief (criterion 7) prescribes "kept", so this is not the builder's to change alone. One option is to keep the old accounts and, for a match only, add those of the entry as reapproved. `apply-in` leaves that addition open (`docs/design/specs/apply-in/v1.md:320-323`). The other is to accept the limit and list it under *Open questions*.

- **Low (test coverage, no action required for this round): the private-file rule is tested only on the final journal.** `docs/design/specs/recovery/v1.md:830`.
  - R1 requires mode `0600` "under its scratch name too" (`rec:99-101`), but JT1 looks only at K3, at `journal.json`. An implementation that creates `.journal-tmp-<ULID>` under the process umask and tightens it later passes. The `0700` directory still keeps other users out, hence Low.
  - A check that would show it: run J with umask `022`, kill after item 1 of the *Order of durability*, and require mode `0600` on the scratch journal.

## Known limit, already put to sign-off

- Until #38 widens W23, the checks of `apply` and its recovery use the narrower hold (`rec:708-718`). An `unverified` entry whose ID was removed **and** whose amount was changed can therefore still be matched by another line through `apply` (FP2, FP3). This gap is in `apply-in` today. The patch does not widen it, and marks it as pending. I do not raise it as a finding.

## Checked, no finding

- **Own-entry exemption (`rec:674-699`).** It needs a unique proposal ID and a passing create read-back, and ends with the row's claim. Located entries, entries as booked, other possible entries and counterparts still hold the row. I found no way for one entry to clear two rows through it.
- **File rule (`rec:653-662`).** It applies to creates only and compares path and hash with step 1. An unchanged file cannot hold an entry that was not yet written.
- **Commit and rollback (`rec:226-265`).** Passing the swap check commits nothing. A failed check updates no row, except under the attended `resolve --keep-current`. Each exchange back is checked for content and metadata, and a further save ends as a conflict with every version kept.
- **Pre-image records (`rec:267-281`).** A changed or missing file never replaces a recorded hash, so a displaced save cannot become the baseline.
- **Metadata at the exchange (`rec:134`, `rec:799-810`).** Mode, group, ACL and extended attributes are all compared, and JT10 tests each one.
- **Review-file decisions.** An `x` takes the whole set through `decide` and `apply --from` alike (CS11, CS13). A reapproval that names another account is refused with exit 5 (RA5).
- **Privacy.** The journal holds the previous ledger content and the check inputs, in a `0600` file under a `0700` directory. The text sends none of it to a log, a pack or a model backend. The examples and tests are synthetic.
- **Money.** Amounts are integer cents or decimal strings, never floats.
- **Gate evidence.** The only broken link in `gate-logs/C4-ci.log` is `docs/design/specs/README.md:23`, the one the brief allows. It has no security relevance.

<!-- pdca:leaf-complete -->
