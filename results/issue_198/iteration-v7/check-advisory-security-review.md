# Advisory security review — review-file-spec-candidates (issue 198)

**Attacker-reachable inputs this diff touches:** none in code. The patch only changes documentation (`docs/design/README.md`, `docs/design/specs/README.md`, new `docs/design/specs/review-file/v1.md`). No source, test or config changes. Because the draft spec sets the rules for a parser of an untrusted input, I also checked it against the threat model's input **5, "the review file as handed back"**. That file echoes memo text and ledger narration, so its row and candidate structure must come from the parser, not from what the text looks like (`.oss-scanner/threat_model.md:490-492`). I also checked it against **counterparty text** (memo and narration echoed into candidate lines).

**Findings: none.** Nothing in the spec as written would, once built, break a property on the threat model's severity scale (`threat_model.md:880-1016`).

What I checked, and why it holds (line numbers are in the new `v1.md` as the patch creates it):

- **Forging rows or candidates through echoed text.** The description column of a candidate line shows the ledger entry's narration. The spec does not define how that text is escaped. It hands that job to #32/#194/#196 (`v1.md` "Not defined here" table, about line 67) and says so in Open question 5 (about line 1168). Under the rubric's reviewer protocol that counts as a tracked deferral, so it is settled. The spec's structure also stops forgery even without escaping:
  - IDs are parsed by ID.
  - An unknown candidate ID aborts.
  - A duplicate ID aborts (0005 §12, `target/docs/design/proposals/draft/0005-beancount-ledger.md:2640-2643`).
  - A row line missing any of its candidate lines or posting lines aborts.
  - The ID, date, amount, currency and account columns are read-only and compared against the review record (R1, "Read-only fields").

  So a synthetic narration such as `"X\n9de441.m3fa9c2e1b7d0  m  2026-07-16 ..."` either duplicates a real line ID (exit 5) or names an ID the record does not hold (exit 5). The description is not compared, and it is never stored in `reviews.baselines` (R3 `lines` has no narration field). That means no memo or narration reaches staging through this new structure beyond what staging already holds.
- **The offer and `fx_offered` cannot be forged from the file.** The parser takes both from the review record, "never from the file: not from a comment, and not from the account column" (Conventions, Offer; R3 "The match §7 offers"). A user or memo editing the `#` gate-result comment cannot unlock `m` or `a`.
- **Unapproved create or match.** `a` aborts on no-create, evidence-only and orphan offers, whatever the account column says (R3 "A destination typed over"; R5; R6). `m` is re-checked against §8.2 and §18.1 under the writer lock at `decide` (R1 `m` list). Two `m` on one canonical identity in one account and currency aborts. Currency is compared, never assumed (R6). Claims are per account and currency, which follows the double-booking rubric.
- **What the approval binds to.** The approved set is the `shown` the review recorded, never recomputed at `decide`. "Empty is not none" binds an approval to an empty set. If the record breaks "every shown entry is on a line", `decide` aborts (C85/C92). An approval therefore covers only what the user saw.
- **Money.** `amount_cents` is an integer. A non-cent amount is a `units` decimal string, summed exactly, "never computed through a float" (R3, C86). No `value:` floats.
- **Privacy, model and remote.** The spec sends nothing to the model adapter, a log or a pack. The only mention of a model is as a source of proposed postings (C107).
- **Known risk that is already tracked.** The meaning of `a` with or without the trade-match `u` when the same saved file is read again (`decide`, then `apply --from`) has a double-booking flavour. The spec defers it explicitly to R4/#199 (R1 "An automatic trade match"; Open questions). It is settled under the reviewer protocol and does not get worse here, because no code is built on it yet.
- **Test coverage of the hostile path.** This does not apply: the patch is a draft spec with no code or test. The spec's own conformance cases (C65, C81, C94, C95, C97, C103, C104) do cover the hostile shapes: an edited description, a forged `(split)`, a copied line, and `m` on a candidate that was not offered.

Not a security matter (noted only so it is not misread as one): the C4 `docs` gate fails on two broken relative links at `docs/design/README.md:23-24` (`gate-logs/C4-ci.log:125-126`). That is a correctness and conformance issue for the other reviewers. It does not change the security verdict.

<!-- pdca:leaf-complete -->
