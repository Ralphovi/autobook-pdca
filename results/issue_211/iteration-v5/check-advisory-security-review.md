# Security review (advisory): issue_211, `unverified` rows in the review-file spec

Attacker-reachable inputs this diff touches: **the review file as handed back** (threat model, untrusted input 5) and **the ledger's other writers** (input 4: the user or an editor adds, copies or edits an entry between two reviews). The patch is documentation only. The rules bind the renderer and `decide`, so I rated them as design. No new echoed text, no model, pack, paperless or OFX input, and no ledger write.

## Findings

- NEEDS-HUMAN [human] — **Medium (closest fit; the scale lists no staging-only reapproval), `docs/design/specs/review-file/v1.md:1069-1091` (*Pre-marked* conditions), `:2749-2752` (question 33).** An unchanged save can renew an approval over candidates the user has not approved.
  - **Input, and who controls it:** a new, non-identical ledger entry, added by the user or another ledger writer after the approval.
  - **What goes wrong:** the conditions compare the row's revision, the matched entry's fingerprint and the settlement evidence. They do not compare the candidates now shown with the approved candidate set. R3 (`:654-658`) says that set is the review record's `shown`, and C189 moves the approval to the new record on an unchanged save. So the saved default replaces the approved set with a larger one. 0005 §18.1 (`0005-beancount-ledger.md:3648-3654`) keeps such baselines on `unverified` rows and compares them "in every `resolve`", so this can remove the difference `resolve` would have reported.
  - **Input that shows it:** save U1 with `m` on M's line of `5e6f70`. The user then books P by hand: −19,99 EUR from `Aktiva:Bank:Girokonto`, dated 2026-09-03, with another narration. Revision, M's fingerprint and settlement evidence are unchanged, so the next review MUST pre-mark M. Saved unchanged, it approves M over {M, N, P}; U1's approval was over {M, N}. No case covers this: C191 adds only an identical copy, C199 only edits M, and U2 is written "with the ledger unchanged".
  - **Why it needs a decision:** question 33 rejects a held match because it would reapprove "over a candidate set with the copy in it", and says the approval must still cover "the row and the entry as they stand". The same objection applies here. Against it: 0005 §8.2 lets other candidates remain beside a chosen match, P is visible in the review, `approved` rows already behave this way, and the brief fixed the conditions. Nothing is written to the ledger by this path.
  - **Choice:** either add a condition that `shown` equals the approving record's `shown`, with a case, or state in question 33 that a changed candidate set is deliberately accepted.

- **Low, `docs/design/specs/review-file/v1.md:1732` and `:2144` (example wording; no action required).** The comment says that clearing the `m` "records nothing" and that the row "keeps its match". It does not say that the earlier **approval** also stays, which C46 requires. A user who clears the `m` of `5e6f70` in U2 to take the approval back leaves U1's approval in force for a later `resolve`. The comment also does not name `x`, the mark that does end it. Suggested wording: "the row keeps its match and approval; x rejects it".

## Checked, no finding

- **Booking without approval.** Decisions on `unverified` rows stay out of the write batch, also through `apply --from` (C189). The row line is always `?`, never `a`.
- **Reapproval after a re-proposal or over settlement evidence.** Both leave the row unmarked, so a typed `m` is needed (C188, C190, C193). A `resolve` that leaves a row `unverified` increments its revision (0005 §10.4), so an old file with a pre-marked `m` ends with exit 3.
- **Edited or copied match.** An edited hand-written entry fails G2. An edited entry that Autobook created is not pre-marked, because its fingerprint is compared (C199). An identical copy gives `held_match` `null`, and `m` there aborts (C191).
- **G2 widened to `unverified`.** It still requires that the row holds the same entry with the same `match_source`, so a stale review cannot choose the match again after a later decision.
- **L4.** `u` on the row's own entry refuses the file whatever the row line says (C191, C195, C196). The marks `review-file` writes there are `-`, so an unedited file does not abort. The `search` exception (C194) is what the brief's resolution 3 asks for.
- **Forged structure.** The new comment is fixed text with no memo or account in it, and R12 has the parser ignore annotation lines. `held_match` comes from the review record, never from the file.
- **Privacy and money.** The new fixtures are visibly synthetic, and no amount rule changes.
- **Gates.** `C4-ci` passes. `C4-verify` is unverifiable because the patch ships no test, as expected for a docs-only change. I ran no reproducer: the findings come from reading the rules, not from running code.

<!-- pdca:leaf-complete -->
