Attacker-reachable inputs touched: no code. The patch changes only a spec (`docs/design/specs/review-file/v1.md`), but its rules govern two untrusted inputs: the review file as handed back (threat model, input 5) and ledger edits by other writers (input 4).

**No security finding.** I rated this as design text for a component that is not built. I ran no reproducer, since there is no code to run. I checked the changed rules in `patch.diff` against proposal 0005 (`docs/design/proposals/draft/0005-beancount-ledger.md:1516-1538` and the apply filter and row checks in §10.3); I did not re-read the unchanged parts of the spec.

- **Stale file that confirms or matches an edited or deleted entry** (`docs/design/specs/review-file/v1.md`, R4 *G2* and *A match held, not marked*; C200, C221, C180). The orphan cells that refused these are gone. G2 still refuses them, because it requires the identity to resolve and the review fingerprint to be unchanged. The held-match form now also requires at least one resolving entry. No path was found that records a match on an entry other than the one shown.
- **`a` on a row whose `search` match is no longer shown** (*A `search` match not shown as the proposal*, G3; C225). The review writes `?` rather than `a`, and a typed `a` exits 5. Saving the file unchanged books nothing.
- **Cleared or vanished `chosen` match** (*Pre-marking on a re-review*; C222). `held_match` is `null`, no `m` is written, and saving unchanged withdraws the approval. This fails towards not booking.
- **Stale file with an explicit `a` over an edited `chosen` match** (formerly C121, exit 5). `decide` can now record the create. It is the user's own mark, bound to the candidates the file showed, and `apply` checks the create again (§10.3 step 3). This follows 0005 §8.2, which removes the orphan state, so I don't count it as a finding.
- **Removal of the pause and of rebind and repair** (decide table, L2, L3). This follows 0005. The backstop against a doubled or missing booking is the statement's closing-balance assertion (`0005-beancount-ledger.md:1531-1534`). `unverified` rows still keep their claim as a hard hold, and G1 still covers entries that can no longer be located.

The C4 fix-verification gate is `unverifiable` only because the patch ships no test, which is expected for a documentation change. That is not a security finding.

<!-- pdca:leaf-complete -->
