# Advisory security review — issue_210 (review-file: `unverified` cells, G1, E4)

**Attacker-reachable inputs touched:** none in code. The patch changes only
`docs/design/specs/review-file/v1.md`. That spec sets the rules for the review file
as handed back (threat model, *Where untrusted input enters* item 5). The review file
is still "designed only" (`.oss-scanner/threat_model.md:401`, `pipeline/review_file` is a
stub), so no runtime path changes. I reviewed the spec text as the rule future code must
follow, checking whether any rule it adds would allow a Critical or High outcome once
built.

What I checked, with no finding:

- **Ledger writes / approval (Critical class).** Every new `unverified` cell either
  refuses the file (exit 5) or records "nothing written to the ledger"
  (`v1.md:842-858`, R6 at `v1.md:1227`, "staging-only and never part of the write
  batch"). No cell adds an `unverified` row to a write batch. Edits typed over an
  `unverified` row are refused unless the row is marked `x`, and then the edit is not
  applied (`v1.md:846`, C174–C176). An edit cannot reach the ledger through these rows.
- **G1 rejecting rows the user did not mark (`v1.md:927-965`).** This changes staging
  only: the rows become `rejected`, their claims are released, the entry is "left as the
  user's" and the ledger stays byte-identical (`v1.md:847`, C47). `decide` reports each
  row it rejects that the file does not mark `x`. A conflicting `a`/`m` in the same
  file refuses the file (C170), and G1 never lifts an exit 5 (C171). Where 0005 does
  not decide the grouping (one-way hold, edited or unlocatable entry, cross-batch), G1
  refuses rather than guessing (C172, Open question 36). Because the fallback is to
  refuse, an ambiguous group never gets a partial rejection. After a G1 rejection, an
  older review that still lists the rejected row gets exit 3 through the revision check
  (C48). Replaying a stale review cannot bring the row back.
- **Undo / relinquish (High class).** A rejected `unverified` row's entry is
  relinquished to the user. This fits the threat model's rule that undo never removes
  such an entry. The patch adds no undo path.
- **Double-booking / claims (High class).** An `m` on an `unverified` create is refused
  (`v1.md:853`, "a row is never both matched and created"). A rebind of an orphaned
  `unverified` row keeps the original claim as a hard hold beside the new one, and the
  account's match pause stays in force (`v1.md:856`, C181). This is the conservative
  reading, and it is never read from `human_correction` (Open question 35). Neither rule
  frees an entry for a second booking while the batch is unresolved. G2 still checks
  every recorded `match`/`confirm`, including a duplicated entry identity (C182).
- **Review-file structure from memo text (input 5).** The patch does not change parsing.
  E4's example rows use the existing ID/status layout.
- **Privacy / fixtures.** All E4 data is synthetic: placeholder payees (`MUSTERMARKT`,
  `ZETA MARKT`, `KAUF MUSTER ETF`), placeholder account names and a sample review ULID.
  No IBAN, real memo, document or correspondent appears.
- **Gates.** C4-ci passes. C4-verify is `unverifiable` because the patch ships no
  test. That is expected for a docs-only change and is not a security finding, since
  nothing in the patch can be exercised.

No findings: the patch touches no attacker-reachable input, and the rules it specifies
do not weaken any Critical or High property in the threat model. No NEEDS-HUMAN items.

<!-- pdca:leaf-complete -->
