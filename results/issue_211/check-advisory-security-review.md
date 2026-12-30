**Attacker-reachable inputs this diff touches:** two, at design level only. They are the review file as handed back (threat model input 5: marks on an `unverified` row) and entries changed by the ledger's other writers (input 4: an edited, copied or deleted entry, or a removed `autobook-id`). The patch changes one specification, `docs/design/specs/review-file/v1.md`; no code, parser or test changes.

## Findings

**No finding.** Nothing is rated on the threat model's scale, and there is no NEEDS-HUMAN item from this lens.

## What was checked

All paths are `docs/design/specs/review-file/v1.md` in the patched target. This was checked by reading: there is no code to run for these rules.

- **Approval by default (would be Critical).** An `unverified` row always gets `?` and never a written `m` (`:1066`). A file saved unchanged, or without the row, records no reapproval, also after a changed memo has invalidated the old one (C187, C188, `:2471-2472`). An older review of a re-proposed row exits 3. A review that pre-marked the row while it was `approved` cannot reapprove it later either, because `resolve` gives an `unverified` row a new revision (C13).
- **A staging-only decision reaching the write batch (would be Critical).** G2 now also accepts a re-asserted `m` on an `unverified` row (`:965`). The approval stays staging-only, the row stays `unverified`, and the `apply --from` route is covered: its write batch holds no such row (C189, `:2473`). This agrees with 0005 §10.3.
- **`m` landing on the wrong entry (would be High).** The file does not show which line holds the match, so a user, or a look-alike narration, could steer the `m` to another line. That fails closed: another candidate exits 5 (C177; C210, `:2489`), as does an entry edited since (C199, `:2483`) and a shared or duplicated identity (C190; C211, `:2490`). The rewording of R1 (`:346`, `:352`) makes no additional line legal for `m`.
- **The row's own entry recorded as unrelated.** L4 (`:856`) refuses `u` under the writer lock. The cases cover a `chosen` match, a created entry edited since, a removed `autobook-id` and an edited hand-written match (C193 to C196, `:2477-2480`). I also tried a stale review whose `u` was covered when written (exit 5, C195), and an `autobook-id` removed and then restored between review and `decide`. In the second, L4 does not abort on the old line, but the judgement is bound to the content-hash identity shown, so it does not cover the restored entry.
- **Judgements hidden from the user.** While `held_match` names a line, an earlier `u` on another entry is not shown and cannot be ended there (`:1270`). L4 also leaves out `search` matches. Neither writes a booking or changes an amount, account or date. The brief accepts both, and *Open questions* 53 and 54 (`:2926`, `:2931`) record them, so they are not raised again.
- **Refusal as a block on bookkeeping.** A lost own entry makes `u` exit 5 on every uncovered line (`:2917`). Nothing is recorded, the file saved unchanged is still accepted, and the user can clear the `u`. This is a deliberate fail-closed choice with no ledger effect.
- **Row forgery through echoed text.** The patch adds no comment, column or echoed field, and changes neither the framing rules nor matching by ID.
- **Privacy of the examples.** The added rows, names and amounts (E4's U1 to U4, `:2116-2165`) are visibly synthetic. They hold no IBAN, document content, correspondent name or credential.
- **Adverse-path coverage.** The new cases are mostly refusals and stale-file sequences, not only the friendly path. `C4-verify` is unverifiable because the patch ships no test, which is expected for a specification-only change. The rules above need executable tests when `decide` implements them.

<!-- pdca:leaf-complete -->
