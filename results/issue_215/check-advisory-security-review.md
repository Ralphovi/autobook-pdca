# Security review (advisory) — issue 215, `docs/design/specs/review-file/v1.md`

**Attacker-reachable inputs touched (in the spec only; no code changes):** the saved review file as `decide` reads it (threat model input 5), and ledger edits by the user or another writer between review and `decide`/`apply` (input 4). The patch changes no memo, OFX, paperless, model or pack handling.

**No security finding in this diff.** I found no path where the new text books something without an `a` in the file, books it twice, or writes anything other than what was shown. This is a reading of the spec against proposal 0005; nothing was executed, and I did not replay the decide table mechanically.

What I checked:

- **Entry edited or deleted, old file saved again** (`v1.md:900`, C221, C225). A confirm or match no longer resolves and G2 exits 5. A held match now also needs at least one entry, so deleting both copies refuses (C200).
- **`a` over a chosen match whose entry was edited** (C122, `v1.md:810` onward for the `applied` rows). `decide` now accepts it where BASE refused it. C122's claim that `apply` then queues it matches 0005 §10.3 step 3: a create on a multi-currency source, or one approved over shown candidates, is queued on any difference from the set the review showed. That covers a deleted entry too. An `applied` row still refuses every changed decision.
- **Copy of an entry that keeps its `autobook-id`** (`v1.md:962`, C226). With both copies shown, nothing is pre-marked. With one shown, G2 refuses the unchanged file (exit 5). Neither books anything. The second case blocks the whole file until the user clears that `m`, which is loud and recoverable.
- **Unchanged save where no line shows the match** (C222, C226). The match and approval are withdrawn and the claim released. This books nothing, and the row returns to `pending`.
- **Removal of the orphan pause, L2 and L3** (`v1.md:813-815`). This follows 0005 §8.2, *A matched entry that changes*. The `unverified` hard hold is still stated, and `x` stays the only decision that releases it.
- **C220 and G1** (`v1.md:833-890`, C220). For a lone row whose entry cannot be located, v1 now requires neither rejecting it nor refusing the file. An implementation could therefore release that hard hold. Sign-off directed this and left it to the recovery specification, so I do not raise it. That specification has to settle it before `decide` implements G1.
- **G3 and the FX confirmation** (`v1.md:2069`). Refusing `a` there fails closed (nothing is recorded). It is already recorded as an open question.
- **Fixtures.** The examples and cases I read use synthetic names and amounts, with no IBAN or real memo.

Note for the human, outside this diff and not a finding against it: `.oss-scanner/threat_model.md` still describes the orphan rebind and the account pause (around lines 861, 880-881 and 1034-1036). Proposal 0005 and `AGENTS.md` no longer have them. Until the threat model is updated, a later review of the code follow-up could rate the removal of the pause as a broken property. It may be worth including in the follow-up issue for the code.

<!-- pdca:leaf-complete -->
