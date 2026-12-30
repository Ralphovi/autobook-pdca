# Security review (advisory): issue 309

**Attacker-reachable inputs touched:** two, in specification text only: the review file as handed back (threat model, *Where untrusted input enters*, item 5) and saves by the ledger's other writers (item 4). The patch changes only `docs/design/specs/review-file/v1.md`. No code, parser, writer, model adapter or paperless path changes.

**No finding.** This is a review by reading. The rule is not built, so there was nothing to run.

What I checked, against the threat model's severity scale:

- **Unapproved, wrong or double booking.** `docs/design/specs/review-file/v1.md:1494-1505` only decides whether a `-` ends an existing "unrelated" judgement. It approves nothing, and changes no status, match or claim. In the decision table only the case lists of two rows change (`v1.md:857`, `v1.md:859`), both still no-ops. L4 is not in the diff, so every `u` it refuses today is still refused.
- **Text or a file steering the rule.** The own entry's identity comes from staging, and the line's `entries` from the review record the header names (`v1.md:1499-1502`). Neither comes from memo text or from anything echoed in the file. A counterparty's memo cannot make a line count as the own entry.
- **A kept judgement hiding a wrong closing balance.** This is the one harmful direction, since a judgement ends a deferral.
  - It covers only the exact identity, fingerprint and count the user saw (`v1.md:1437-1440`; `docs/design/proposals/draft/0005-beancount-ledger.md:2053-2060`). An edited or replaced entry, or an extra copy, defers the assertion again. While the entries are gone, it permits nothing.
  - If the kept judgement is wrong and the entry really is the line's own, the line is subtracted as unapplied while its posting is in the ledger. By my reading the assertion then fails, which is loud, not a silent pass.
- **The protection reaching too far.** It is limited to lines that hold the own entry's identity. Clearing a `u` on any other line still ends that coverage, also after the loss (`v1.md:1504-1505`; C195, and C214 at `v1.md:2837`). If such a line also holds another entry, a review written after the loss no longer shows the own identity there, so the user can clear that entry's `u` as usual.
- **A cleared `u` on the own entry's line that withdraws nothing** (`v1.md:1502-1503`, C213). The brief states this extension and sends it to sign-off. It writes nothing to the ledger and has the limited effect described above, so I raise no separate security item.
- **Case coverage.** C213 and C214 cover the unfriendly paths: deletion, a narration edit, a removed `autobook-id`, restored entries, a cleared `u`, and a file that also carries a live `u`.
- **Privacy.** The new cases use synthetic accounts, amounts and IDs. No memo, IBAN, document or correspondent name is added.

C4-verify is unverifiable because the patch ships no test, as expected for a docs-only change. That is not a security finding.

<!-- pdca:leaf-complete -->
