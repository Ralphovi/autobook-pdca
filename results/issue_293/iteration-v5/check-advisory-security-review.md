Attacker-reachable inputs this diff touches: the review file as handed back (threat model, *Where untrusted input enters*, item 5: what `a` and `m` do on a row) and the ledger's other writers (item 4: edits to the matched entry, its copies and `open` directives). No memo, OFX, paperless or model input is touched. The patch changes `docs/` only, so every finding is against the design; no code behaviour changes.

## Findings

- NEEDS-HUMAN [impl] — **Low.** `docs/design/specs/review-file/v1.md:1376-1382`: the new comment of an offered match can tell the user that `m` confirms the entry when `decide` will refuse that `m`.
  - **Input and who controls it:** the ledger, edited by the user in an editor. No attacker is needed.
  - **What goes wrong:** the comment switches to "remove the copy first" only where the copy shares the entry's line or is on *another of the row's lines*. G2 requires the identity to resolve to exactly one entry in the whole loaded ledger. The specification already covers a copy that no line of the row shows, for a `chosen` match (`v1.md:1221-1229`, C226). For an offered match with such a copy, the comment MUST say that `m` confirms the entry, and that `m` then exits 5 for the whole file. The `a` is accepted, because all three conditions of G3's exception look only at the row's lines. The user is told to use a mark that fails, and the mark that works books the line a second time.
  - **Concrete input:** C230's state after the edit. The user copies G, `autobook-id` included, as a template for the next transfer and dates the copy 2026-11-12, outside `Q7M2XB`'s ±5 day window. A review written then shows G's line alone, and the comment says `m on Q7M2XB.m… confirms it; a books the line again`. With the `m`: exit 5 (G2). With the `a`: accepted, an approved create beside G.
  - **Test gap:** no case covers this. All five copies in C233 are on one of the row's lines.
  - **Fix:** make the condition "or any other entry in the loaded ledger has the same identity", and add this copy to C233.
  - **Rating:** a line booked twice is on the High scale. This is rated down because the `m` fails loudly, the comment does say what `a` does, and the user must type the `a`.

## Checked, no finding

- **Booking without approval.** An offered row is always written `?`, so a file saved unchanged creates nothing (`v1.md:1330-1351`, C230). The create needs an `a` the user typed.
- **Double booking from an older review.** The third condition of G3's exception compares the identity and fingerprint with the loaded ledger under the writer lock. It refuses the create where the entry is unchanged and §7 no longer only offers it, for a change of the source configuration (C236) and of an `open` directive (C238). It does not depend on the version gate, which is not built. Where the entry was edited back, `apply` queues the create on the fingerprint difference (0005 §10.3 step 3, C234).
- **Several entries with the recorded identity.** One line that is not offered, or one unchanged copy that is no longer offered, is enough to refuse (C233). An offered line of another identity does not open the exception (C235).
- **Lost match.** G4 still refuses the `a` after a deletion or an edit of a hand-written entry (C232, C234).
- **Undoing the change between `decide` and `apply`.** The approved create can then be booked beside the entry. Question 57 states this, and it matches what the comment said `a` does, so it is not raised as a finding.
- **Forged structure or comments.** The new comment holds only a line ID and fixed text, no memo or payee text. The parser takes nothing from it, and `fx_offered` comes from the review record, never from the file.
- **Privacy.** The new cases use synthetic accounts, amounts and IDs. Nothing new reaches a log, a pack or a model backend.
- **Gate evidence.** `C4-verify` is unverifiable (exit 77) because the patch ships no test, which the brief expects. No reproducer was run: the exception and the comment are not built (#299), so the finding above rests on reading the rules against each other.

<!-- pdca:leaf-complete -->
