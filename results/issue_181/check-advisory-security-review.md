# Security review — issue 181 / record-r1-premise-result

Attacker-reachable inputs this diff touches: **none.** The patch changes only two design documents (`docs/design/architecture/09-build-order-and-roadmap.md:46` and `docs/design/proposals/draft/0004-rules-first-mined-from-history.md:236-283`). No code, config, rule pack, fixture or contract changes. None of the eight entry points in `.oss-scanner/threat_model.md` *Where untrusted input enters* applies: OFX contents, producer/checksum, FITID, other ledger writers, the review file, paperless metadata, model output and rule packs. Nothing reads these lines mechanically. The T2 gate agrees (`gate-logs/T2-threat-model.log`: "no security-relevant path touched").

What I checked:

- **Privacy (threat model *How we rate severity*: data stays on the user's machine; AGENTS.md *Privacy rules*; rubric *Privacy*: no transaction drawn from a real statement or ledger).** I read every added line in both hunks. Real-ledger data appears only as aggregate counts, percentages, gate values, the month range (2011-02 to 2026-11) and the record date. No memo, payee, merchant, account name, creditor ID, IBAN, bank or institution appears. No per-row, per-month or per-account value appears. No path from the author's machine appears. The only path is the repository-relative link `../proposals/draft/0004-rules-first-mined-from-history.md#r1-result` (`09-build-order-and-roadmap.md:46`), which the brief requires. This matches #181's counts-only rule and brief criterion 5. No finding.
- **Residual disclosure in the aggregates.** The history start (2011-01) and the volume (21,310 rows over 190 months) say a little about the author's banking life: its length and roughly how many transactions a month. They do not identify anyone, and the human chose to publish them (brief *Defect*, *Scope*). This is not a finding. I note it only so sign-off confirms it knowingly.
- **Abstention erosion (rubric: a threshold widened without backtest evidence).** The patch only *records* the gates 0.4/0.9. It changes no code default and no threshold, and the recorded choice is the backtest evidence the rubric asks for. The proposal's own text says the gates "start strict and are lowered on evidence" (0004 added prose, *Looser gates* bullet). No finding.
- **Test coverage of an attacker-reachable case.** Not applicable: no attacker-reachable path is touched. C4-verify is UNVERIFIABLE by design for docs-only slices (brief *Falsifiability*). The brief's grep pair is the deterministic check, and it is not a security control.

No findings.

<!-- pdca:leaf-complete -->
