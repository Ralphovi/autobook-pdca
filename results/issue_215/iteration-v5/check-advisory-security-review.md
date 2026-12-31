Attacker-reachable inputs touched: no code. The diff is one spec file whose rules govern how the handed-back review file (threat model, *Where untrusted input enters*, item 5) and user-edited ledger entries (item 4) are to be handled.

**No security finding.**

- Checked, unchanged-save on an edited or deleted match (no severity, no finding): a `search` match that no line shows as the proposal gets `?`, not `a` (`docs/design/specs/review-file/v1.md:1018`). A typed `a` on such a `pending` or `approved` row is refused by G3 (`v1.md:938`; C127, C225). A `chosen` match that no line shows is not marked, and an unchanged save withdraws it without booking (`v1.md:973`; C222).
- Checked, stale review files (no finding): G2 (`v1.md:892`) still refuses a `confirm` or `match` whose entry was edited, deleted or joined by another copy after the review was written (C136, C200, C221), and refuses to re-assert a match that a later decision replaced (C205, C206).
- Checked, removed guards (no finding): the `orphan` offer, rebind and pause states are gone, in line with 0005 §8.2, *A matched entry that changes*. The `unreachable` reason keeps the `unverified` row's hard hold until `resolve` or a rejection (`v1.md:811`), so the removal does not read as releasing it.
- Checked, privacy (no finding): the diff changes only the spec, and a pattern search of its added lines found no IBAN-shaped string.
- Not raised: the built code still implements the orphan and rebind states, and the threat model still mentions them (`.oss-scanner/threat_model.md`, *Known gaps*, "A matched entry edited afterwards"). The brief puts the code removal out of scope as a follow-up. This docs-only patch changes no runtime behaviour, so whoever makes that code change should update the threat model with it.

Limits: this is a reading of the spec text. There is no code or test in the patch to exercise, and I did not rerun the gates or the harness checkers.

<!-- pdca:leaf-complete -->
