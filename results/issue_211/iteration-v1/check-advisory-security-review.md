# Advisory security review: issue_211 (review-file: rendering `unverified` rows)

**Attacker-reachable inputs this diff touches:** none in code. The patch changes only the spec `docs/design/specs/review-file/v1.md`, and no source, test, fixture or dependency (the T2 gate log says "no security-relevant path touched"). At spec level the new text governs what `review-file` renders for two inputs: the review file as handed back (threat model, *Where untrusted input enters*, item 5) and, through re-proposal, OFX memo text (item 1). I checked both below and found nothing.

## What I checked (rated against `.oss-scanner/threat_model.md`, *How we rate severity*)

- **Pre-filled approval on an `unverified` row (Critical/High class: an entry written or reapproved without a fresh act of the user).**
  - At `docs/design/specs/review-file/v1.md:1128-1150`, the `m` pre-mark is allowed only where the row's current revision equals the revision in the review record that holds its approval. It is also barred when the claim is orphaned or the row has settlement evidence.
  - These conditions add to the existing exclusions (R4's own and 0005's never-pre-mark rules, `:1146-1150`) and replace none of them.
  - A counterparty who changes the memo in a later statement causes a re-proposal and a new revision (0005 `:1640-1647`). So a hostile or simply changed memo can never ride on a saved default. C188 covers this: unchanged U2 gives exit 3, and review K is not pre-marked. C189 and C190 show that only a typed `m` reapproves.
  - An edit to M after U2 is written orphans the claim, and the pre-marked `m` is then refused (C210, table row `:857`).
  - Every case says the ledger stays byte-identical, and an `unverified` decision reaches no write batch (§10.3). So the worst outcome is a staging-only reapproval at the same revision as one the user already gave. That is no escalation. No finding.
- **A review file that shows something other than what it records (Critical, "a review file that shows something other than what is written").**
  - The new `#` comment (`:1153-1158`, E4 U2 `:1666`) has free wording. The parser takes nothing from it (`:1158`), so a comment line cannot carry a decision.
  - Echoed memo and narration text already has its line and paragraph separators replaced (threat model, *Review file* bullet), so memo text cannot forge that comment or a row line.
  - A `held_match` recorded without a visible `m` (`:1160-1168`) makes a typed `m` decode as Same `yes`. The user still has to type that `m`, and C197/C198 pin that an `m` on any other line aborts (stage 1, `no_chosen_match`). No finding.
- **`u` on lines an `unverified` row keeps or wrote (wrong judgement or coverage).** The three abort cases at `:1179-1194` are covered by C191 (shared line), C195 (held line) and C196 (the row's own entry), each with "exit 5 at stage 2, nothing recorded". The default `-` ends no coverage (`:1272-1277`, `:1307-1311`; C191, C192). These cases include the hostile path (a user-typed `u`), not only the unchanged save. No finding.
- **Shared-line ambiguity (a match on an identity that resolves to more than one entry, High).** For a `chosen`/`rebound` row on a shared line, `held_match` is `null` and `m` aborts (`:1170-1177`; C191). A `search` row falls back to R1/R5 (C194). Nothing reaches a match on an ambiguous identity. No finding.
- **Privacy and fixtures (Critical/High: real data in a committed fixture).**
  - The new E4 rows and the U2 block (`:1647-1672`) use synthetic IDs (`5e6f70`, `m8d2f4b6a0c13`), invented names ("ZETA MARKT", "Zeta Markt Imbiss") and round amounts.
  - They contain no IBAN, real merchant, document content or correspondent name. No finding.
- **Out of scope:**
  - 0005 has other never-pre-mark rules: "destination currency unknown" (`0005:1148`), "pending transfer" (`0005:1295`) and a destination equal to the source account (`0005:2657`). The patch does not list them. They apply to create or queued rows, not to a held `chosen`/`rebound` match, and the catch-all "no other exclusion applies" at `:1132` covers them anyway. So their absence is no finding.
  - C4-verify is UNVERIFIABLE because the patch is docs only, as the brief expects. That is not a finding.

**Result:** no security finding and no NEEDS-HUMAN item. The patch only specifies behaviour, and the abstention invariant it sets out holds in the cases it adds: a reapproval after a re-proposal, after an orphaning, or over settlement evidence is always a typed act of the user.

<!-- pdca:leaf-complete -->
