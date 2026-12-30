Attacker-reachable inputs this diff touches: the **review file as handed back** (threat model, *Where untrusted input enters*, item 5) and, less directly, the ledger's **other writers** (item 4: an editor or Fava deletes or edits an entry between review and save). The patch changes specification text only (`docs/design/specs/review-file/v1.md`). No code path changes.

## Findings

**None.** Nothing here needs a human decision on security grounds.

## What was checked

This was a reading of the specification. There is no implementation to run it against: `decide` still refuses every file with a `u`, deferred to #127 (`src/autobook/pipeline/decide.py:1009-1016`). C4-verify is "unverifiable" for the same reason (no test shipped), and the brief expects that.

- **Who controls the comparison.** The new rule (`docs/design/specs/review-file/v1.md:1494-1505`) compares the row's `matched_entry` or proposal ID, from staging, with the `entries` of the review record. Neither is read from the text of the saved file, so memo text echoed there cannot make a line look like the row's own entry. A counterparty gains no influence.
- **Suppressing a balance check with a kept judgement.** A judgement that outlives its entry could matter if it hid a later entry from the closing-balance deferral. It cannot: coverage stays bound to identity, fingerprint and count (`docs/design/specs/review-file/v1.md:1437-1439`; proposal 0005 §10.3 step 7). While T and its copy are gone, the judgement matches nothing. An edited, additional or replacement entry is new evidence and defers again. Only the same entries put back are covered, as if they had never left.
- **Protecting too much.** Protection is limited to lines whose recorded `entries` hold the row's own identity. Clearing a `u` on any other line still ends that coverage, also after the loss (`:1504-1505`, `:1507-1512`). C195's U7 and the second half of C214 (`:2837`) cover this negative case.
- **`u` on the row's own entry.** The diff does not touch L4 (`:894-924`). After the loss, `u` still aborts on every line the judgement does not already cover entirely. C214's saved-as-written file passes only through that existing exception.
- **Unapproved or double booking.** The rule changes only the `unrelated` member of review records. It creates no approval, releases no claim, changes no `matched_entry`, and writes nothing to the ledger. The decide table's outcomes are unchanged; only case references were added (`:857`, `:859`).
- **Stale files.** A row rejected since the review, or proposed again with a changed memo, has a new revision, so the old file exits 3 before this rule applies. The rule is also conditioned on the row being `unverified` under the writer lock.
- **Privacy.** The new cases C213 and C214 (`:2836-2837`) use the specification's existing synthetic accounts and IDs. No real memo, IBAN or name appears.

## Note for sign-off (not a finding)

- `docs/design/specs/review-file/v1.md:1503`: where the user clears a `u` on the own entry's line, the file is accepted and the judgement is silently kept, now also after the entry is lost. The brief chooses this deliberately. C212 already does it while the entry is present, and the review record cannot tell this file from an unchanged one. The kept judgement has no effect until the identical entries return, so it does not reach any outcome on the threat model's severity scale.

<!-- pdca:leaf-complete -->
