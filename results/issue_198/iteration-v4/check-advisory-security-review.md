# Advisory security review — review-file-spec-candidates (#126 / issue_198)

**Attacker-reachable inputs this diff touches:** none in code. The patch only changes documentation (`docs/design/README.md`, `docs/design/specs/README.md`, new `docs/design/specs/review-file/v1.md`). No runtime path changes. The new spec does set *normative* rules for surface 5 of the threat model ("the review file as handed back", `.oss-scanner/threat_model.md:490-492`), and it echoes counterparty text (surface 1, via ledger narrations). So I reviewed the spec as a contract for the future parser and renderer.

## What I checked (no finding)

- **Memo or narration forging a row** (threat model `:439`, `:490-492`). The candidate line's description column is the entry's narration (`docs/design/specs/review-file/v1.md:213`), which can carry bank memo text. The spec does not define escaping. It lists that work explicitly as owned by #32, #194 and #196 (`v1.md:61`), and records the consequence as a settled decision: the description is not compared because escaping is undefined (`v1.md:982`). Under the rubric's reviewer protocol this is a tracked deferral, so I do not raise it. The structural defences the spec *does* define all key on IDs and on fields compared against the review record, not on how the text looks:
  - abort on an unknown candidate ID for the row (`v1.md:268`);
  - abort on a mark other than `-`, `m` or `u`;
  - abort on a row line missing candidate or posting lines (`v1.md:270-271`);
  - abort on duplicate candidate or posting IDs (C94/C95, `v1.md:963-964`);
  - read-only ID, date, amount, currency and account columns compared against the record (`v1.md:261-266`).

  These match the threat model's requirement that structure comes from the parser.
- **Double-booking / match safety.** `m` is allowed only on kind-`m` lines and under offers that permit it. It aborts under `no_chosen_match`, where the spec cites "Ambiguous or absent → queue. Never guess" (C88). It aborts when two `m` claim one entry in the same account and currency. `decide` re-checks the chosen-match conditions under the writer lock (`v1.md:278-306`). Candidates are searched in the row's source account **and currency** (`v1.md:189-191`, `:216-222`), so the spec has no amount-without-currency match.
- **Approval binding / a create without approval.** The create over an automatic trade match needs `a` plus exactly one `u` on the proposed line. Any other `u` aborts, `review-file` never pre-writes `u` there, and so "a `u` the user sees on that line is always one the user typed" (`v1.md:315-346`). This closes the obvious pre-marked-create route. R5 `u` never changes status, claim or `matched_entry` (`v1.md:616-619`), and a rejected row can never become a match (C41, C69).
- **Money.** Amounts are shown as the net movement per account and currency. The multi-currency case uses `(split)` with every posting listed, and a `null` amount versus a shown amount aborts (C81, `v1.md:249-254`). The spec introduces no float or rounding.
- **Privacy.** The spec adds no model, log or remote-backend crossing. Candidate lines show narrations of the user's own ledger entries in the user's local review file, which is already covered by the privacy and permission check it references (`v1.md:56`). Its examples use synthetic memos (`MUSTER ENTGELT`, `UEBERTRAG`) and synthetic account names. I saw no real IBAN, memo or correspondent.
- **Test coverage.** As a spec, its conformance table includes the abuse cases for this surface: unknown, duplicate or missing lines, `m` on the wrong kind or offer, stray `u` with `a`, and `(split)` mismatch. It does not cover only the friendly path.

## Findings

None. This is a docs-only patch. It neither weakens a threat-model property nor reaches past a known gap. The one security-relevant omission (escaping of echoed text) is explicitly deferred to #32, #194 and #196.

(The failing `C4-ci` gate is the `docs` nox session. It is a docs build or lint failure, not a security matter, so it is outside this lens.)

<!-- pdca:leaf-complete -->
