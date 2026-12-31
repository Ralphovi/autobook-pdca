# Advisory security review — issue_211 (review-file v1: `unverified` rendering, pre-mark, `held_match`)

Attacker-reachable inputs this diff touches: **one, in design only.** It is the review file as handed back (threat model, *Where untrusted input enters* item 5: the file echoes memo text, so row structure must come from the parser). The patch changes only `docs/design/specs/review-file/v1.md`. No code, staging, model-adapter, paperless or ledger-writer path changes (`gate-logs/T2-threat-model.log`: "no security-relevant path touched"). OFX contents (item 1) reach the patch only as echoed memo columns in synthetic examples.

## Findings

None at any severity on the threat model's scale.

## What I checked

- **A booking reaching the ledger without the user's approval (Critical).** No new path writes to the ledger. Every `unverified` outcome the patch cites still says "nothing written to the ledger", and the patch adds only case IDs to the *Cases* column (`v1.md:845-866` region). It changes no table *Outcome*, and the (R) freeze in the brief covers this. A pre-marked `m` on an `unverified` row records at most a reapproval (`v1.md:1132-1163`). It never reaches `apply --from`, which books only rows marked `a`, and R4 forbids `a` on an `unverified` row line (`v1.md:1132-1133`).
- **A saved default standing in for a fresh approval (abstention erosion, the brief's invariant).** The pre-mark requires all three of these:
  - an approval held in a review record at the row's current revision;
  - a claim that is not orphaned;
  - no settlement evidence.

  These are added to R4's exclusions and to 0005's never-pre-mark rules (`v1.md:1139-1156`). `resolve` and a re-proposal each give the row a new revision (`v1.md:1142-1144`), so the first review after either one is unmarked (C187, C188). A stale file is still refused with exit 3 (C188). An `m` pre-marked over an edit made after the review is refused with exit 5 (C210).
- **The G2 widening** (`v1.md:1014`) accepts a re-asserted `match` on an `unverified` row only when it is decoded from `m` and the row still holds the same `matched_entry`/`match_source`. A review written while the row was `approved` cannot carry over after an interrupted apply plus `resolve`: the new revision makes that file stale (exit 3) before G2 is reached.
- **Memo text forging or shifting a review row** (input 5). The new `#` comment is fixed text that the renderer writes and the parser ignores (`v1.md:1163`, U2 at `v1.md:1686`). No new row or line structure comes from statement text. The new `u` aborts (`v1.md:1193-1206`, L4 at `v1.md:906`) are decided from staging under the writer lock, not from anything in the file.
- **Unrelated judgements and assertion deferral.** The patch keeps an existing `unrelated` coverage through an unchanged save of an `unverified` row (C191, C192). It also forbids `u` on the line of the entry the row keeps or wrote. An entry the row matched or created therefore cannot be judged "unrelated" and dropped from the closing-balance deferral, which is the safe direction. Keeping a stale judgement can only make the assertion fail (loud) instead of deferring it. It cannot make a wrong balance pass.
- **Privacy and fixtures (rubric *Privacy*).** The new E4 rows and the C187–C199/C210 cases are visibly synthetic:
  - "ZETA MARKT" / "Zeta Markt Imbiss";
  - `Aktiva:Broker:Verrechnung`, `Ausgaben:Freizeit`;
  - made-up ULID-like review IDs, round amounts and 2026 dates.

  They contain no IBANs, real counterparties or document content. Nothing is routed to a model backend, a log or a pack.
- **Patch tests.** The patch is docs-only, so C4-verify is UNVERIFIABLE (`gate-logs/C4-verify.log`) and no runtime test exists to judge. The attacker-relevant spec cases are present and not limited to the friendly path: `u` on the held line, on a shared line and on the create's own entry each abort (C191, C195, C196); an orphan edited after U2 makes the pre-mark refuse (C210); a moved `m` aborts (C198).

Pre-existing debt the diff does not touch (for example the *Known gaps* item on abuse-case tests for the review-file parser) is not raised.

<!-- pdca:leaf-complete -->
