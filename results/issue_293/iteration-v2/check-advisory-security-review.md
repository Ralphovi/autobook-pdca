Attacker-reachable inputs this diff touches: **the review file as handed back** (threat model, *Where untrusted input enters*, item 5: the user's `a`, and which review the header names) and **ledger edits by other writers** (item 4: an entry edited or copied with its `autobook-id`). The patch changes the specification only; no code runs differently today.

## Findings

- NEEDS-HUMAN [human] — **Low** (the outcome, a line booked twice, is on the High scale; rated down because the user must save the `a` themselves on a review that shows the entry, and neither the exception nor the writer is built). `docs/design/specs/review-file/v1.md:3186-3194`, with the rule at `:1086-1092`: G3's exception is safe for an offer that came from the *configuration* only once the version gate (#46) exists, but nothing orders #299, which builds the exception, after #46.
  - **Input and who controls it:** an older saved review file, handed back by the user or the driver.
  - **What shows it:** C236 (`v1.md:2698`) run without the version gate. GBP is added to the statement currencies of `Aktiva:Bank:Tagesgeld`, and a review is written that offers H. GBP is taken out again, and H is confirmed from a new review. Then the older review is saved with `a`. H's fingerprint never changed, so the candidate set at apply equals the one shown, and the create is booked beside H. Without the exception, G3 refuses the same file with exit 5.
  - **Already in the text:** question 57 states this consequence plainly, so the specification hides nothing. What is left is a sequencing decision: have #299 wait for #46, or have it refuse the exception while a review's `version_tuple` is `NULL`. It belongs on #299 and needs no rebuild of this patch.

No other finding.

## What I checked

- **Can file text trigger the exception?** No. Both conditions read the review record and the row's staged `matched_entry` (G3 at `v1.md:1051-1069`, and R3 at `:601-622`), never the file. An echoed memo or an edited read-only column cannot set `fx_offered`.
- **Can the exception clear a match the user was not shown?** No. It needs at least one line of kind `m` holding the recorded identity, and every such line offered. C235 now tests the first condition alone: G is moved out of the window but still resolves, so G4 does not apply. It also covers a different offered entry, J. C233 tests a copy that is not offered.
- **Double booking through an undone edit (C234).** The create is bound to pairs of identity and review fingerprint. The fingerprint covers date, flag, payee, narration, tags, links and postings (proposal 0005 §18.1, `0005-beancount-ledger.md:3575-3583`), so undoing an edit that added postings changes the set, and apply queues the row. The argument holds, and the patch now limits it to edits of the entry.
- **Double booking through an undone configuration change (C231, C236).** Statement currencies are in the version tuple (0005 §9.3), and `decide` and `apply` refuse a review whose tuple is no longer the validated one (0005 §10.3). R8 has the gate treat a review with a `NULL` tuple as stale (`v1.md:1585-1589`), so reviews written before #46 cannot pass once it exists.
- **Unapproved booking from a file saved unchanged.** The row line stays `?` and is decoded `keep`. R4 now gives the right reason: a pre-marked `a` would create a booking the user did not ask for.
- **Other refusals.** G4 (a lost match), L1, the abort on a possible FX leg, and R6's no-create offers are all stated as unaffected.
- **Privacy and test data.** The new cases use invented accounts, amounts and IDs, with no memo, IBAN or credential.
- **Tests.** The patch ships none, as the brief expects, and `C4-verify` is unverifiable for that reason (`gate-logs/C4-verify.log`). The unfriendly paths are specified as cases C232, C233, C235 and C236 for #299 to implement. I ran no reproducer, because the rule has no code yet; everything above is from reading the texts.

<!-- pdca:leaf-complete -->
