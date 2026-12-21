# Security review (advisory): review-file spec R4 / R6-`unverified` (#199)

**Attacker-reachable inputs this diff touches:** none directly. The patch changes only `docs/design/specs/review-file/v1.md` and has no code. It specifies how `decide` and `review-file` treat **the review file as handed back** (threat model, *Where untrusted input enters*, item 5), so I reviewed it as a design-level finding surface (*Known gaps*: "a finding against a designed-only one is a finding against the design"). I rated against `.oss-scanner/threat_model.md` *What must hold* and *How we rate severity*.

## Findings

No security finding. I checked the following against the patched target:

- **No booking without approval / approved = written.**
  - A reapproval `a` on an `unverified` row is staging-only and never joins a write batch (`docs/design/specs/review-file/v1.md:1011`; C44 `:1443`, C126, C157).
  - An account typed over on an `unverified` row aborts with exit 5. It is never recorded as a destination that differs from the written entry (`v1.md:1029`; C150 `:1549`).
  - A pre-marked `m` is approval of a *match*, so nothing is written. The row line stays `?`, never `a` (`v1.md:815`).
- **Pre-mark exception and file/memo forgery.**
  - `m` on a line that `no_chosen_match` / `fx_confirmation` would otherwise bar is accepted only on the line named by the review record's `held_match` (`v1.md:323`, `:564`). `held_match` is fixed at `review-file` time and never changes afterwards.
  - The exception comes from staging, never from file text, comments or the account column. So memo text echoed in the file cannot widen it.
  - `decide` still applies 0005 §8.2's chosen-match conditions under the lock (predicate passes, unclaimed by another row, fingerprint unchanged; 0005 `:1468-1471`). So an old file replayed after the state changed cannot take a claimed entry.
- **Double-booking / claims.**
  - A released claim is taken again only after a check under the lock (`v1.md:691`; C31 `:1430`).
  - Withdrawing a create over an automatic trade match deliberately does not take the claim back (`v1.md:752`; C155 `:1554`), so no entry can end up claimed by two rows.
  - `m` on an `unverified` create whose entry is still written aborts (C141 `:1540`).
- **Idempotency on a retried `apply --from`.**
  - A listed `applied` row is a no-op on its recorded decision. Any other decision aborts (`v1.md:719`), so a retry cannot create the row again (C32, C34, C145 `:1544`).
  - Withdrawing an applied-orphan repair puts back the exact pre-repair staging state and writes nothing to the ledger (C147 `:1546`, C153/C154).
- **Stale reviews after a group rejection.** A group-aware `x` gives every member a new revision, so an older review that approves a sibling is refused with exit 3 (C47 `:1446`, C140 `:1539`).
- **Pause comment.** The `#` line is written by `review-file`, names only the account, and the parser never reads it (`v1.md:874`). No memo, IBAN or document content is involved.
- **Fixtures.** E4 and E6 (`v1.md:1290`, `:1374`) use only synthetic payees (MUSTERMARKT, ZETA MARKT, KAUF MUSTER ETF) and synthetic ULIDs. No IBANs and no real data.
- **Privacy / boundary / money.** No surface touched. The diff introduces no float, no model or remote path, and no new write target.

## Test coverage of the adversarial cases

This is a docs-only patch. As the brief expects, C4-verify is UNVERIFIABLE (`gate-logs/C4-verify.log`) and C4-ci passed (`gate-logs/C4-ci.log`). The conformance table already includes the hostile and unhappy paths, not just the friendly ones:

- claim taken by another row: C31, C155
- replayed and stale files: C144, C145, C140
- typed-over destination: C150
- write not verifiably gone: C141

Turning these into tests is #32's and #194's job. That is not a finding against this patch.

<!-- pdca:leaf-complete -->
