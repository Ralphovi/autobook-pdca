# Security review (advisory): issue_205, review-file v1, `unverified` rows

**Attacker-reachable inputs this diff touches:** the patch changes only a design spec (`docs/design/specs/review-file/v1.md`) and ships no code. The rules it specifies cover four inputs from the threat model: the review file as handed back (item 5), OFX memo text that re-proposes a row (item 1), hand edits to matched entries that orphan a claim (item 4, other writers), and `resolve --keep-current`. Following *Known gaps*, every finding below is a finding against the design.

## Findings

- NEEDS-HUMAN [human] — **Rated below Low (no ledger write; nothing on the threat model's scale applies). Where: `docs/design/specs/review-file/v1.md:1069-1084` (*Pre-marking an `unverified` row*), and E4 at `:1525-1529`.** The new rule pre-marks `m` on an `unverified` `chosen`/`rebound` row whenever "a review record holds the approval". It also says that the new revision `resolve` gives a row "is no re-proposal" (`:1082-1084`). The brief allows the pre-mark only for rows "not re-proposed since their last approval (**no memo or revision change**)". 0005 §10.4 increments every `unverified` row's revision "so no old review can book it". So the patch treats a revision bump that the brief's wording excludes as harmless.
  - **Concrete case:** E4 as written. `resolve` has bumped every row's revision, yet `5e6f70` and `1c3e5a` are pre-marked. Saving the file unchanged (C44) records a reapproval of both, and the user typed nothing.
  - **What limits the harm:**
    - the decision is staging-only and never enters the write batch (0005 §10.3, `0005:1648-1659`);
    - G2 re-checks the review fingerprint and the claim (`v1.md:940-953`);
    - a memo re-proposal still nulls the approval and removes the pre-mark (C188, `:1889`);
    - an orphaned claim is never pre-marked.
  - **What remains:** a default the user did not set can feed the reapproval that a later attended `resolve` validates against. The patch reads 0005 consistently: only a re-proposal invalidates the approval (§18.1, `0005:3093-3096`). The brief's parenthetical reads otherwise. Under the brief's literal wording E4/C44/C187 would pre-mark nothing. Which reading the human wants is a scope decision on the v6 "medium" pre-mark advisory, so this is not something the builder should iterate on.

## Checked, no finding

- **Review-file structure (item 5).** The new `#` comment's text is fixed by Autobook, carries no memo text, and "the parser takes nothing from it" (`:1076-1077`). Row structure still comes from the parser alone. Parser abuse cases are an existing *Known gap*, and this diff does not widen them.
- **Edits on `unverified` rows.** The *Edited* column now counts every typed-over account on an `unverified` row as an edit, even where no search changes (`:783-785`). Every such decision except `x` exits 5 (table row at `:844`; C174, C175). This is stricter than before, so an edit can never pass as a reapproval.
- **Unapproved or duplicate writes.** I looked for a table cell for `unverified` that produces a write and found none. Every `record` outcome is staging-only, and every case says the ledger is byte-identical. An `m` on an `unverified` create exits 5 (`:853`), so a row cannot be both matched and created, and no double booking is introduced.
- **G1 group rejection (`:927-939`).**
  - It only rejects: no write, claims released, the entries left as the user's. That is the safe direction (a relinquished entry is then never removed by undo).
  - It never lifts an `exit 5` (C171). A `create`/`confirm`/`match` on a group member in the same file refuses the file (C170).
  - Each rejected row gets a new revision, so a stale review's `a` on a member exits 3 (C48, `:1749`).
  - It reaches rows the review does not list (`f8a0b2`). 0005 §10.3 requires this ("group-aware … never one alone").
- **Chosen and rebound matches.** G2's widened clause accepts a re-asserted match on an `unverified` row only where the row still holds the held entry with the same `match_source`, and the fingerprint check stays in place (`:940-953`). Re-binding an `unverified` row records staging only, under G2 (C181). A second rebind exits 5 (C184).
- **Fixtures.** E4 and the new cases use visibly synthetic data: `Muster…`, `Zeta Markt`, a placeholder ULID, and made-up account names. They contain no IBANs or real memos.
- **Gates.** T2 (threat-model touch) passes with "no security-relevant path touched", which is correct for a docs-only change to a designed-only component. C4-verify is UNVERIFIABLE because the patch is docs only, as the brief expects.

No other security finding.
<!-- pdca:leaf-complete -->
