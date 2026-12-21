# Security review (advisory): review-file spec v1, candidates (#198)

**Untrusted inputs this diff touches: none at runtime.** The patch is documentation only (`docs/design/README.md`, `docs/design/specs/README.md`, and a new `docs/design/specs/review-file/v1.md`). It changes no code under `src/`, so no attacker-reachable path runs differently. Gate T2-threat-model agrees: "no security-relevant path touched". The spec does set rules for threat-model input #5, *the review file as handed back* (`.oss-scanner/threat_model.md:490-492`). So I read it as a design against that surface and against the Critical bar "an entry differs from what they approved" (`threat_model.md:885-887`).

What I checked, and the result:

- **Memo or narration text forging a candidate line or a mark** (counterparty text → narration of an entry Autobook created → the candidate line's `description` column, `v1.md:242`). How echoed text is escaped is explicitly out of scope and belongs to #32/#194/#196 (`v1.md:62`, open question 5 at `v1.md:1168`). The spec does not let that gap reach a booking:
  - the parser takes structure only from IDs and the review record, never from the displayed text or the no-create comment (`v1.md:137-147`, `v1.md:192`, open question 8);
  - an unknown candidate ID aborts (`v1.md:305`, C4);
  - a duplicated candidate or posting ID aborts (C94, C95);
  - a 12-hex prefix collision aborts as a duplicate rather than resolving by position (`v1.md:1298-1300`);
  - every column except `description` is read-only and compared against the record (`v1.md:300-304`).

  A memo such as `X\n4b7a10.m3fa9c2e1b7d0  m  …` would either repeat a real ID (abort, exit 5) or name an unknown one (abort, exit 5). It cannot approve anything. No finding.
- **Approvals bound to something other than what was shown.** Matches and "unrelated" judgements are recorded with the identity, fingerprint and count the review showed (`v1.md:587-588`, `v1.md:688`). The offer comes from the review record, not the file (`v1.md:767`). No finding.
- **Known ambiguity: the proposed automatic trade match is not recorded.** `v1.md:1302-1310` says that when the same saved file is read again (`decide`, then `apply --from`), `a` plus `u` could be read as a create where the user meant the match. That is the Critical class at `threat_model.md:885-887`. The spec states it openly, and the brief sends it, with R4, to the next revision #199. Under the reviewer protocol, a tracked deferral counts as settled, so I am not raising it as a finding. #199 has to close it before the parser (#194) treats a re-read file as authoritative.
- **Privacy of examples and fixtures.** The spec's examples use synthetic ULIDs, made-up payees (`Zeta Markt`, `UEBERTRAG`) and generic German account names. They contain no IBAN, credential or token. No finding.
- **Money.** Amounts are shown as decimal-comma strings and compared against the record. Nothing introduces a float or a rules-file `value:`. No finding.

Not in this review's scope: the C4 `docs` gate fails on two broken links, `docs/design/README.md:23-24` → `specs/README.md` and `specs/review-file/v1.md` (`gate-logs/C4-ci.log:124-126`). That is a correctness and gate matter for the builder and has no security impact.

**No security findings.** This advisory raises no NEEDS-HUMAN items.

<!-- pdca:leaf-complete -->
