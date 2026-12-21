# Security review (advisory): issue_210, review-file `unverified` cells, G1 and E4

**Attacker-reachable inputs this diff touches: none in code.** The patch only changes the design spec `docs/design/specs/review-file/v1.md`. It ships no code, no test and no dependency, and no OFX, paperless, model or rule-pack path. The spec does describe how `decide` should handle one input from the threat model: the review file as handed back (`.oss-scanner/threat_model.md:503-505`, item 5). The threat model treats the user's decisions in that file as **trusted intent once parsed by ID** (`threat_model.md:518`). It also says that a finding against a part that is only designed is a finding against the design (`threat_model.md:799-801`). So I checked the new design against *What must hold* and the severity scale (`threat_model.md:893ff`).

## Checks made (no findings)

- **No booking without approval, nothing written to the ledger.** Every `Status=unverified` row that records something only changes staging. The reapproval rows (`v1.md:848-850`), the rejection row (`v1.md:847`) and the rebind row (`v1.md:856`) each say that nothing is written to the ledger and that the row stays `unverified` until `resolve`. R6's paragraph says the same, and it matches 0005 §10.3 (`0005:1648-1659`). An `a` on an `unverified` row is never part of the write batch, and no cell lets one into it. No finding.
- **Double-booking and create/match conflict.** An `m` on an `unverified` create gives exit 5 and records nothing (`v1.md:853`, C13, Open question 33). Only `search` and `chosen` rows can be rebound (`v1.md:856`); a `none` (create) row cannot be. So a create row can never end up holding a match on top of its own written entry. A different candidate under a row that holds a match gives exit 5 (`v1.md:851`, `v1.md:858`). No finding.
- **Hard hold, and claims across currencies.** The rebind keeps the claim on the orphaned entry, and the account's pause, until `resolve` or a rejection (`v1.md:856`, C181 `v1.md:1847`). This follows the hard-hold rule in 0005 §10.4 (`0005:2230-2234`) and §8.2. The previous round's carry-forward finding on X' is answered. No finding.
- **An old approval reused after a rejection.** G1 gives every row it rejects a new revision (`v1.md:847`, `v1.md:927ff`). C48 (`v1.md:1714`) shows that a second review V that still carries an `a` for a rejected group member is refused with exit 3. This is the guard in 0005:1652-1654 ("can never become a write approval"). No finding.
- **G1 acts on rows the file does not mark `x`, including rows its review does not list** (C47 `v1.md:1713`). It also takes the group from the ledger loaded under the lock, not from the review (C172 `v1.md:1838`). So an edit by another writer (input item 4) can change which rows are rejected. I don't rate this as a finding:
  - the only effect is a rejection that stays in staging: claims are released, the entries are left as the user's, and the ledger is byte-identical;
  - 0005 §10.3 and §10.4 make the rejection group-aware, and G1 does not reach past them;
  - `decide` reports each row it rejects that the file did not mark (`v1.md:927ff`);
  - no outcome on the severity scale applies, because nothing is written, changed or booked twice.

  The cost is that a relinquished entry is never removed by a later undo (`0005:2232-2233`). The user takes that on by marking `x`. This is a design question for 0005, not for this patch.
- **G1 never lifts an exit 5** (C170, C171). A failure inside the group refuses the whole file and records nothing. That is the right granularity under the rubric's *Failure granularity* class. No finding.
- **Privacy and fixtures.** The fixture data in E4 and U1 (`v1.md:1459-1500`) is visibly synthetic: `MUSTERMARKT`, `Zeta Markt`, `Muster ETF`, and a placeholder ULID `01K1A2B3C4D5E6F7G8H9J0KMNP`. It holds no IBAN, no real memo and no credential. Amounts are written as decimal text with whole cents; no float is involved. No finding.
- **Gates.** `gate-logs/C4-ci.log` ends with every session passing, `docs` included. `T2-threat-model` reports that no security-relevant path was touched, which is correct for a change to the spec only. C4-verify is UNVERIFIABLE because the patch is docs only, as the brief expects. That leaves no attacker-reachable test that should exist and is missing.

**Verdict:** no security finding. No input the threat model calls untrusted reaches code, because the patch has none. The design it specifies keeps every decision on an `unverified` row in staging, and it adds no path that writes, double-books or reuses an approval.

<!-- pdca:leaf-complete -->
