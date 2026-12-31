# Security review (advisory): spec-recovery-kept-state

**Attacker-reachable inputs this diff touches:** no code path, since the patch is docs only. It fixes the contract that #38 and #39 will build for one untrusted input of the threat model: the ledger's other writers (item 4), meaning a save, edit, deletion or permission change at any moment. A crash at any point is the matching accidental cause. Statement lines and the handed-back review file enter only through rows that are already staged or approved.

`rec` = `docs/design/specs/recovery/v1.md`, `ai` = `docs/design/specs/apply-in/v1.md`. I checked everything by reading. The writer is not built, so no case below could be run.

## Findings

- NEEDS-HUMAN [impl] — **High if an implementation gets it wrong; the finding is a missing test.** `docs/design/specs/recovery/v1.md:674` (tests at `rec:968`, `rec:969`). **Input:** the user's edit, then deletion, of a matched entry.
  - **What goes wrong:** `rec:674` says that both *booked* and *counterpart* reach the accounts a match's reapproval added, and names RA7 and RA7a as the tests. In both tests the held create is Savings **+30.00** against `m1`'s Checking −30.00. Those signs are opposite, so *counterpart* alone holds it. An implementation that feeds the added accounts to *counterpart* and not to *booked* passes both tests.
  - A movement of the **same** sign as the matched line is no counterpart (`ai`, *Possible counterparts*: "amounts of opposite sign"). Only the *booked* transfer screen holds it, through "in either direction in an account that `moved_accounts` names and `postings` does not" (`ai:811`). No test here reaches that path. If it is missed, the create is booked, and the restored entry books the movement twice.
  - **Concrete test, a variant of RA7a:** H carries an `autobook-id` and posts Checking −30.00 / Groceries +30.00. `d1` is a create of Savings **−20.00** to Groceries, same day, made `unverified` in B2 before the edits. Change H to Checking −30.00 / Savings −20.00 / Groceries +50.00, ID left on. Reapprove with `m` on H, `decide`, then delete H. `resolve B2 --keep-current` must leave `d1` `unverified`, with `m1` named as the holder. The same amounts through `apply --from`, as in RA7, must queue the create.

- NEEDS-HUMAN [human] — **High, already disclosed; the brief reserves it for this sign-off.** `docs/design/specs/recovery/v1.md:1075` (open question 16). **Input:** the user's edit, then deletion, of a reapproved match's entry.
  - **What goes wrong:** the evidence keeps `postings` as first matched. A sign change in an account the entry **already** moved is therefore in neither *booked* nor *counterpart*, and a line can be booked twice.
  - **Concrete case:** H carries an `autobook-id` and posts Checking −30.00 / Savings +30.00. Change it to Checking −30.00 / Savings −20.00 / Groceries +50.00, reapprove with `m`, and delete H. A create of Savings −20.00 to Groceries is not held. Put H back, and the ledger has the −20.00 twice.
  - **To decide:** accept the limit for v1, or have a reapproval also keep the postings its review showed. For `apply`, the second needs a change to `apply-in`, which is out of scope here. The disclosure matches the rules as written, and I found no wider form of the gap.

## Checked, no finding

- **Holds released by an edit (R6).** The new ownership condition closes the swapped-ID case. The validated-claim rule at `rec:730` states no such condition, but `ai:484` already requires exactly one entry with that identity and an unchanged fingerprint. FP9a is therefore consistent with it. The remaining limit, an ID that no other entry carries, is disclosed in open question 7.
- **Own-entry exemption (R4, R6).** It needs a unique ID, a passing create read-back and a live claim, and it ends on `rejected` or undo (OE6). *Booked* and *counterpart* still apply (OE3, OE4, OE7).
- **File rule.** It applies to creates only, by path and SHA-256, and is not used where `files` is missing. It therefore errs towards holding.
- **Compare and exchange (R1).** The last compare covers every ledger file, the resolved include set, the kept pre-images and the `lstat` of the owned path, for `apply` and `undo`. JT6 and JT6a cover the changes. The swapped-out content and metadata are checked, and so is the exchange back (JT7, JT10, JT11). No path deletes or overwrites a saved version.
- **No commit without validation.** Passing item 7 commits nothing (JT9). The `resolve` exception leaves failing rows `unverified`, never `applied`. An invalidated approval is stored and survives a later revert (RA6, RA6a).
- **Approval binding (R5).** A reapproved create is bound to its booked destination, and a typed-over account is refused (RA5).
- **Group rejection in place of G1's exit 5 (R4).** It writes nothing to the ledger, and G1's reporting of rows the file did not mark `x` stands.
- **Privacy.** The journal holds ledger content, but it is `0600` in a `0700` directory, under its scratch name too, whatever the umask (JT1, JT3). Nothing here goes to a log, a pack or a model backend. The example data is synthetic.
- **Money.** Amounts are integer cents or decimal strings, never floats.
- **C4-ci red.** Its log shows one failure, `docs/design/specs/README.md:23: broken link: recovery/v1.md`. That is the harness limit the brief accepts, and it has no security meaning.

<!-- pdca:leaf-complete -->
