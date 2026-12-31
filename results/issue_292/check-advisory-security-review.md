Attacker-reachable inputs this diff touches: the review file as handed back (threat model, *Where untrusted input enters*, item 5) and ledger edits made by another writer between review and `decide` (item 4). The patch changes specification text only (`docs/design/specs/review-file/v1.md`); no code path changes.

## Findings

**No finding.** The patch tightens the approval boundary and I found no input that it newly lets through. This is a reading of the specification: nothing was executed, and there is no `decide` implementation of G4 to run (C4-verify exits 77, as the brief expects).

## What was checked

The outcome at stake is the threat model's High item on matches: "another entry takes its place", or a chosen match accepted for an entry the user did not review as such. A double booking from a create over a lost match is the other one.

- **Direct approval over a lost match.** `create` with Edited `no`, `confirm` and `match` all exit 5 on a `pending` or `approved` row, for both match sources (`docs/design/specs/review-file/v1.md:828`, `:832`, `:834`, G4 at `:1038`). A held match decodes `?` and an omitted row to `match`, so it is refused too (`:1105-1106`). The create over a `search` match that the review did show, which G3 does not reach, is covered by C229 (`:2627`).
- **Two-step replay.** Giving the match up and then saving the same review with `m` on the edited entry: `?` and an omitted row (`:827`), a typed-over account (`:830`), `s` (`:835`) and `x` (`:838`) each give a new revision where they give up the match, so the replay exits 3. `s` on a `pending` row with a lost `chosen` match now clears it, also where its claim was already gone. The table, G4 (`:1068-1071`) and C228 (`:2626`) agree on this.
- **The case with no new revision.** A lost `search` match kept under `?` or a typed-over account stays on the row, so the refusal continues. It opens no replay (`:1087-1092`, C225, C229).
- **Omitting the row.** A stale review that leaves the row out decides its other rows and not this one, so the omission cannot approve it (`:1076`, C227 at `:2625`).
- **`apply --from` stopped or repeated.** The repeat exits 3 with nothing recorded or booked, so it cannot book a row twice. In 0005 §10.3, journal recovery runs before the review file is parsed and its revisions are checked, so the new exit 3 does not block recovery of an interrupted batch.
- **States G4 leaves alone.** An identity that resolves to a changed or duplicated entry remains G2's (C136, C226). `unverified` and `applied` rows keep their table outcomes (C180, C14, C152).
- **Test coverage of the hostile path.** C227 to C229 state the replay and refusal cases, not only the accepted ones. They are specification cases; executable tests fall to #299.
- **Privacy and money.** The new cases use the specification's synthetic ledger and row IDs. The diff adds no new output, log or model-adapter path and no amount arithmetic.

The approval-rule choices in the brief's *Open questions* 1 and 2 (`decide` standing in for `propose` after a lost `chosen` match, and refusing `a`) are already marked for the human at sign-off. They are not raised again here.

<!-- pdca:leaf-complete -->
