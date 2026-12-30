# Security review (advisory)

**Attacker-reachable inputs this diff touches:** none in running code (three design documents only). The rules it changes govern four untrusted inputs of the threat model: the review file as handed back (item 5), edits by the ledger's other writers (item 4), paperless correspondents and tags (item 6), and, through the changed-memo re-proposal, OFX memo text (item 1). I reviewed the text as the design later code will follow.

**No findings.** Nothing here needs a human decision on security grounds.

What I checked (all by reading; no test exists or could run for these rules yet):

- **`u` on a row's own entry, L4** (`docs/design/specs/review-file/v1.md:917-935`). Input: a review file older or newer than a user's ledger edit. L4 is narrower than before, so I looked for a way to record the row's own write as "unrelated".
  - The file rule applies to creates only, and not where the evidence's `files` is missing. This matches recovery R6 (`docs/design/specs/recovery/v1.md`, *What rules an entry out*).
  - An older review whose line names an identity that no longer resolves is refused (C251, `:2927`). This closes the hole the previous round reported.
  - A `u` replayed from an older review (C195, "U6 again", `:2882`) is accepted only where the unchanged file rules the entry out. It creates nothing and, by R5 and recovery R6, releases no hold and keeps the entry as duplicate evidence.
  - One residual case is not raised: another row's `autobook-id` put on the lost entry. Recovery already records it as its open question 7, and this patch only refers to that table.
- **Approving one account while another is booked** (`:1281`, C248 at `:2924`). Input: a later statement with a changed memo, which makes `propose` name another account. The row and its gate results come from the evidence's booked postings, not from the new proposal or the edited ledger entry. Another account typed over it exits 5. A reapproval writes nothing to the ledger.
- **Order of `decide`'s checks** (`:758-775`). The lock comes before the ledger read and the parse, as the threat model requires. The journal refusal, second file check, parse and version gate all come before anything is recorded, so a stale review is still never recorded. A file with both a parse error and a stale tuple changes only its exit code (5, not 3). C249 and C250 cover the two new pairs. That today's code has no lock, journal refusal or version gate is recorded as questions 64 and 65 (`:3461`, `:3464`), and matches `src/autobook/cli.py` and `src/autobook/pipeline/decide.py`.
- **Document hint** (`:2148-2166`). Input: correspondent and tags, set by a document's author or a model. Freeing the form keeps the protections: no document content, names not stored, correspondent and tags escaped as echoed text (R11), and nothing on the line read by the parser. A forged row in a tag therefore stays inside a comment. The denial-of-service hazard, one long tag list blocking the whole review, stays on record with a duty on D3's document to bound the length. How a weak match is marked is on the list that document has to settle.
- **Examples and cases.** The new ones use synthetic names, accounts and amounts. I saw no real memo, IBAN, document or credential.

**Test coverage.** The patch ships no test, as the brief expects. The hostile paths above are written as conformance cases (C195, C196, C248 to C251), which the issues that build the behaviour (#38, #46, #127) can turn into tests.

<!-- pdca:leaf-complete -->
