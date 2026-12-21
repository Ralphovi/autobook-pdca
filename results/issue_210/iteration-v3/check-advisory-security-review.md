# Advisory security review — issue_210 (review-file: `unverified` cells, G1, E4)

**Attacker-reachable inputs touched: none.** The patch changes only `docs/design/specs/review-file/v1.md`, a design spec. It changes no code, test, fixture or config. `pipeline/review_file` is still a stub (`.oss-scanner/threat_model.md:401`), so no changed line runs on an input path. Because the spec sets future behaviour for the review file as handed back (threat model *Where untrusted input enters*, item 5, `.oss-scanner/threat_model.md:503-505`), I also checked the new rules against the threat model's *What must hold* properties. I found nothing.

What I checked:

- **No booking without approval / staging-only.** Every new `unverified` cell and G1 either records to staging only ("nothing written to the ledger", reapproval keeps the row `unverified` until `resolve`) or exits 5 with nothing recorded. No cell puts an `unverified` row in the write batch. The create+`m` cell (Open question 33) exits 5 and records nothing, so no waiting `m` can later turn into a write.
- **G1 reaching rows the user did not mark.** G1 extends a user's `x` to rows that are unresolved, omitted or not listed in the review. It works out the group under the writer lock, from the loaded ledger (C172). This only turns a `no-op` into `rejected`, which is staging-only. It releases claims and leaves the entries as the user's. It never lifts an exit 5 (C171), and a contradicting `a`/`m` on a group member exits 5 (C170). It writes nothing to the ledger and never creates a booking. Ledger edits that change who is in the group come from a trusted source (item 4; the ledger is trusted once the load guards pass), and the worst result is a rejection the user is told about (C47 reports it), not a booking.
- **Review-file structure from memo text (item 5).** The patch adds no parsing rule. Rows are still keyed by ID, and the E4 block uses the existing ID / candidate-line grammar. Memo text has no new way to forge or move a row.
- **Double-booking / claims.** The rebind (C181/C182) keeps the orphaned claim alongside the new one, and G2 re-checks it on replay, including the duplicated-Y case that exits 5. Claims are not released early except by an explicit or G1 rejection.
- **Privacy / fixtures (rubric *Privacy*, brief (7)).** E4 and the new cases use clearly synthetic data: hex IDs, `MUSTERMARKT`, `ZETA MARKT`, `KAUF MUSTER ETF`, German account names in the house style, and round amounts. There is no IBAN, real memo, document or correspondent name, and no credential.
- **Money.** The fixture amounts are display strings in the review-file format. No float or rules-file amount is added.
- **Gates.** `check-gates.json` shows the `nox -s gate` row passing (`gate-logs/C4-ci.log`). C4-verify is unverifiable because the patch is docs only, so there is no test to judge for friendly-path-only coverage.

No findings.

<!-- pdca:leaf-complete -->
