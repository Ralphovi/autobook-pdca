# Security review: issue 208, held match exception at `decide`

**Attacker-reachable inputs touched:** none in code, since the patch changes documentation only. On paper it changes the rules for two untrusted inputs of the threat model: item 4, other writers of the ledger (an editor or Fava adds, edits or deletes a copy of a matched entry), and item 5, the review file as handed back (an unmarked or omitted row now keeps a match).

**Verdict: no finding.** This is a review of design text. The writer and the review-file parser this text governs are designed only, so nothing could be run against it.

What I checked, against the threat model's High item for matches (`.oss-scanner/threat_model.md:1210-1214`: identity resolving to more than one entry, another entry taking its place, a changed fingerprint accepted):

- **A copy added after the review, by an editor or Fava.** The held identity may resolve to no more entries than the review showed, so a further copy refuses the file with exit 5 and nothing recorded (`docs/design/proposals/draft/0005-beancount-ledger.md:1571-1576`). A look-alike with another identity on the same line does not raise that limit (`0005:1573-1574`).
- **An edit that keeps the `autobook-id`.** Each entry of the identity must still have the fingerprint shown, so the edit refuses the file (`0005:1576-1577`). The threat model carries the same count and fingerprint limits (`.oss-scanner/threat_model.md:870-873`).
- **Acceptance while two entries share the identity.** The relaxation stops at `decide`. Apply, the read-back, recovery and `autobook resolve` still require exactly one entry (`0005:1580-1581`), and the row is queued at apply while the copy exists (`0005:1775-1778`, `0005:3653-3655`). The High item is therefore not weakened.
- **An old review file replayed over a later decision.** A row no longer `approved` with that match refuses the file (`0005:1578-1579`), so an unmarked or omitted row cannot restore a rejected, withdrawn or replaced match. On an `applied` row the retry is a no-op (`0005:1581-1582`).
- **Booking without approval.** An omitted row can now stay in the batch, but only for a match the user already chose with `m` and the named review recorded as held. A match writes no ledger entry, and creates still need `a` in the file (`0005:1759`, `0005:1770-1772`).
- **Changed settlement evidence.** §18.1's screens still apply once the copy is gone (`0005:1776-1778`), so the text does not promise acceptance past them.
- **Claims.** The exception names only the count and the fingerprint. The claim check still applies through §18.1's "same check" (`0005:3657-3659`) and is explicit in the specification (`docs/design/specs/review-file/v1.md:957-958`). I found no sequence in which another row could claim the entry while this row is still `approved` with it, so this is not a finding.
- **Privacy, money and other surfaces.** No model, paperless, log, amount or credential path is touched. The patch adds no real memo, IBAN or name.

**Test coverage.** The patch ships no test, which fits a documentation-only change. The hostile cases are already specified as conformance cases for the later code: C32 (copy shown), C136 (further copy, edit keeping the `autobook-id`), C205 (later decision) and C209 (look-alike of another identity, then a further copy), at `docs/design/specs/review-file/v1.md:2207`, `:2303`, `:2325` and `:2327`.

<!-- pdca:leaf-complete -->
