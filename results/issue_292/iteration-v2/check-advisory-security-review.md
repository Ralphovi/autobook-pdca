# Security review (advisory): issue 292, changed-match-needs-reset-first

**Attacker-reachable inputs this diff touches:** two, both only as specification text. They are the review file as handed back (threat model, *Where untrusted input enters*, item 5) and ledger edits by another writer (item 4). The patch changes `docs/design/specs/review-file/v1.md` only, with no code, parser, log, model or credential path.

**Result: no finding.** The rule narrows what a file can approve. The outcome it closes is a match applied after "another entry takes its place", which the threat model rates High.

## What I checked

I read each path as "the matched entry Q was edited to Q', and a saved file tries to approve the row". All of this is by reading: no code implements G4 yet, so nothing could be run.

- **Direct approval over a lost match.** `m` on any line, a confirm, and a create with Edited `no` all exit 5, for `search` and `chosen` matches and also where L1 would only queue the row (`docs/design/specs/review-file/v1.md:1037`, `:816`, `:820`, `:822`). C222, C225, C228 and C229 cover them, including the create over a `search` match that G3 does not reach (`:2596`).
- **Two saves of one review.** The first gives the match up and the second marks `m` on Q'. Every outcome that clears the lost match or releases its claim raises the revision in the same transaction (`:1047`), so the second save exits 3 under R9 (`:1548`). C227 and C228 show this for `?`, `s`, `x` and a typed-over account.
- **Leaving the row out of the old file.** The row is then not decided, so this cannot approve it (`:1554`, C227).
- **Moving the row out of G4's reach first.** G4 does not cover `skipped` or `rejected` rows. A `pending` or `approved` row with a lost match reaches those states through a file only by `s` or `x`, and both raise the revision (`:823`, `:826`).
- **Outcomes that keep the lost match.** They raise no revision, but the match stays recorded, so the refusal continues (`:1062`; C134, C225, C229).
- **Held matches.** `?` or an omitted row decodes to `match`, so it is refused where the match is lost (`:1076`, C200).
- **Edits after `decide`.** G4 judges the ledger loaded under the writer lock. A later edit is left to the existing check at apply (0005 §10.3 step 3), which the patch does not weaken.
- **Review-file structure and privacy.** The patch adds no field, column, message or parsing of memo text. The new cases use the spec's synthetic accounts and row IDs.
- **Friendly-path-only coverage.** The new cases include the hostile order (give up, then replay) as well as the accepted one. `C4-verify` is unverifiable because the patch ships no test, as the brief expects. The bundle that builds `decide` (#299) needs executable versions of C222 and C225 to C229.

## Notes, not findings

- **Dropping the `propose` step** for a lost `chosen` match is already put to the human in the brief (*Open questions*, 1) and in question 56 (`:3036`). On the security side, approval still needs a second, explicit mark in a review written after the reset, so nothing is booked without the user's approval under either reading.
- **Retrying `apply --from`.** If a run records a give-up and then stops before booking, for example with exit 4 because the ledger was saved meanwhile, the same file exits 3 on the retry while it lists that row. This fails closed: nothing is booked twice or unapproved. Question 56 already states the cost and the way out (`:3047`).

<!-- pdca:leaf-complete -->
