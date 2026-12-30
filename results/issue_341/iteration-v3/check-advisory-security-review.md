# Security review (advisory)

**Attacker-reachable inputs this diff touches:** none in running code, since the patch changes `docs/` only. It does change the contract for four untrusted inputs of the threat model: the review file as handed back (5), ledger edits by other writers (4), paperless metadata (6) and, through a changed memo that makes `propose` propose a row again, OFX text (1). I reviewed the rules as they would be built.

**Result: no finding.** No NEEDS-HUMAN item from this lens.

This is a reading of the text. No reproducer was run, because the changed rules have no implementation yet (`docs/design/specs/review-file/v1.md`, questions 62 to 65). C4-verify is unverifiable for the same reason.

## What I checked

- **`u` hiding a row's own lost entry, which could lead to a double booking** (`docs/design/specs/review-file/v1.md:923-942`). The user, or a stale review file, controls the `u`; a ledger edit makes the own entry unlocatable.
  - The narrower L4 takes its exclusions from recovery R6 (`docs/design/specs/recovery/v1.md:702-732`). A file unchanged since step 1 cannot hold an entry the operation had yet to write, so the file rule is sound for a create. It is barred for a match, where a plugin can change what unchanged text loads as.
  - Without the evidence's `files`, the rule is not applied, so L4 refuses more and not less.
  - An identity in an older review that no longer resolves counts as possible. C251 covers it with `u` on D's, F's and Z's old lines.
  - A judgement ended by another file does not carry over: the `u` is judged as new (C195).
- **Approving one account while another is booked** (`docs/design/specs/review-file/v1.md:1288-1321`). A counterparty's changed memo can cause a new proposal.
  - The account column, the gate results, the offer, the searches and `shown` all follow the booked postings, and never the ledger's edited entry. This agrees with recovery R5 (`docs/design/specs/recovery/v1.md:582-598`).
  - Another account typed over exits 5. C248 and C252 cover both directions and the hostile case, not only the friendly one.
  - Leaving out the method and queue reason hides that the classifier now disagrees. Question 66 records that cost. The reapproval writes no entry, so it is not a finding.
- **Order of `decide`'s checks** (`docs/design/specs/review-file/v1.md:764-785`).
  - The hand-back check stays before the lock, so a FIFO or a refused file cannot hold it. The second check stays before the parse, so a file swapped in between is refused before its content is used, within the limits 0005 §12 states.
  - The version gate now follows the parse but still precedes every recording, so a stale review cannot be recorded. The ledger is read under the lock only.
  - Every failure records nothing. C249 and C250 cover the two newly decided pairs.
- **Document hint** (`docs/design/specs/review-file/v1.md:2167-2196`). A document's author or a model controls the correspondent and tags.
  - Leaving the form free drops no protection. The ban on document content, the ban on storing names or sending them to a log or model, and the R11 escaping that stops a forged row all remain. The parser reads nothing from the line.
  - The denial of service by an overlong tag or correspondent stays on record as an obligation on the D3 document. The command writes no hint today, so nothing is exposed now.
  - Marking a weak match is likewise left to that document, as the brief decides.
- **Data in the examples.** The new cases use synthetic names, accounts and amounts. I saw no IBAN, credential or real memo.

<!-- pdca:leaf-complete -->
