# Advisory security review: issue #199 (review-file spec, decisions over time)

**Attacker-reachable inputs this diff touches:** none in code. The patch changes only `docs/design/specs/review-file/v1.md`, with no source, test or fixture. It is a design change to how surface 5 of the threat model, *the review file as handed back*, is handled (`.oss-scanner/threat_model.md:503-505`). The review file is a designed-only component (`threat_model.md:401`), so under *Known gaps* (`threat_model.md:799-801`) I reviewed the new normative text as design.

**Result: no findings.** I found nothing that would break a property rated on the threat model's scale.

## What I checked

- **Booking without approval (Critical).** On re-review, `review-file` now pre-marks `m` with a `?` row line, never `a`, and only on rows that are already `approved` or `unverified` and whose match is `chosen` or `rebound` (`v1.md:777-800`). It never pre-marks a `search` match or an `applied` row. A matched row writes nothing to the ledger. So pre-marking cannot put a create into the book that the user did not mark `a`, and it does not widen tier pre-marking (no abstention erosion). A pre-marked `m` whose entry was edited since the review still fails the chosen-match check under the writer lock and aborts with exit 5 (`v1.md:346-350`). Only the recorded `m` of an `applied` row is exempt, and that records nothing (`v1.md:348-350`, `v1.md:709-735`).
- **Double booking or a dropped claim (High).** An implicit or explicit withdrawal never drops a claim that is orphaned when `decide` runs (`v1.md`, *A withdrawn `m`*). Withdrawing a rebind restores the old `matched_entry` and keeps the pause. Withdrawing an applied-row repair returns the row to `applied` with its old `applied_entry`, never to `pending`, so it cannot be re-proposed and created a second time. Taking a released claim again (`x`/`s` then `a`/`m`, or dropping a create's `u`) is checked under the writer lock against other rows' claims and against the predicate, and the parse aborts if either check fails (`v1.md:681-707`; cases C30, C31). An `m` on an `unverified` create aborts unless its write is verifiably gone (R6 table, `v1.md:964+`).
- **Same file read twice (`decide`, then `apply --from`).** The proposed automatic match now comes from the review record's immutable `held_match`, not from the mutable `matched_entry`. A saved file therefore means the same on every read, which closes the earlier open question about the create-over-match `u`.
- **Applied rows.** Only the decision the row was applied with is accepted, and it records nothing. Any other decision aborts. A change still needs `autobook undo` or the orphan repair, and the repair writes nothing to the ledger (C133, C134, C147).
- **`unverified` rows.** Every decision is staging-only and never joins a write batch. A group-aware `x` relinquishes the entries to the user, which matches undo's narrow rule in the threat model (`threat_model.md:437-441`). Typing over an account aborts (C150), so the review file cannot show a destination that differs from what is written.
- **Forging review-file structure.** The only new text `review-file` writes is the `#` pause comment line (`v1.md:827-846`; E6). It is generated text naming the source account, and the parser handles it like any other comment. No memo text is newly echoed, and structure still comes from the parser by ID.
- **Privacy and fixtures.** The examples E4 and E6 use only synthetic merchants (`MUSTERMARKT`, `ZETA MARKT`, `KAUF MUSTER ETF`), synthetic IDs and round amounts. There is no real memo, IBAN or correspondent name. The account names appear only in the local review file.
- **Money, boundary and licence.** Not touched.
- **Test coverage.** The patch ships no executable test. The `C4-verify` gate reports *unverifiable* for that reason, which is expected for a docs-only design change. The spec adds normative cases for the adversarial paths: C13, C14, C28, C31, C33, C47, C48 and C150 are abort or reject cases, not only friendly paths. Executable coverage belongs to the implementing issues (#32, #194, #129).
- **Gates.** `C4-ci` (`nox -s gate`, docs lint included) passed.

No NEEDS-HUMAN items from the security lens.

<!-- pdca:leaf-complete -->
