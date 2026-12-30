# Security review (advisory)

**Attacker-reachable inputs this diff touches: none in running code.** The patch changes three design documents only (`docs/design/architecture/05-building-block-view.md`, `docs/design/specs/recovery/v1.md`, `docs/design/specs/review-file/v1.md`). It does change the rules that later code will follow for two inputs the threat model calls untrusted: the review file as handed back (item 5) and paperless metadata (item 6). I read the new text as a design against *What must hold*.

**No findings.**

What I checked. `v1` is `docs/design/specs/review-file/v1.md`, with line numbers as patched:

- **What the user approves is what is written** (`v1:826-827`, `v1:836-842`). An `a` with an account typed over now decodes to a create to the saved accounts, never to a confirm that drops the typed account. The code already does this (`src/autobook/pipeline/review_parser.py:831-852`). A split the user writes counts as typed over there too (`review_parser.py:523`).
- **A row left out because its gate result changed** (`v1:901-902`, L1 at `v1:936-954`). It gains no approval, and an approval of other postings than the file saves is withdrawn. This matches `src/autobook/pipeline/decide.py:439-455`. Proposal 0005 §7 runs the gate again at apply, so an earlier approval that stays is not booked unchecked. The skipped account check applies only to a row that this file does not approve.
- **Reapproval of an `unverified` create** (`v1:1329` on, C248, C252 to C254). The booked account, its gate results and its searches are what the row shows and what `a` approves. Another account typed over exits 5. The reapproval writes no entry, so it cannot book the line twice, also where the exchange never ran. This agrees with recovery R5.
- **`u` on an entry that may be the row's own** (L4, `v1:955` on; C195, C196, C251). The narrower refusal follows recovery R6. The file rule applies to creates only, and it needs the evidence's `files`. An identity that no longer resolves is still refused, so an old review cannot be used to judge the lost entry as unrelated.
- **Order of the checks** (`v1:769` on). The lock comes before the ledger load, and every refusal comes before anything is recorded. A stale version tuple is still never recorded, whichever exit code wins. `decide --check` goes on while a journal exists, but it records nothing. That the lock, the journal refusal and the version gate are not built is stated in questions 64 and 65, with their issues.
- **The document hint** (R12). These rules stay: no document content, names looked up at writing and not stored, no names in staging, logs, errors or a model backend, and correspondent and tags escaped as echoed text (R11), so they cannot forge a row. The parser reads nothing from the line. The denial of service from an overlong correspondent or tag list stays on record as something the D3 document has to bound. No code writes names there today.
- **Privacy of the examples.** The new conformance cases reuse the document's synthetic accounts and entries. I saw no real memo, IBAN or correspondent.

**Test coverage.** The patch ships no test, as the brief expects for a docs-only change, so C4-verify is `unverifiable` (`gate-logs/C4-verify.log`). The full gate passed (`gate-logs/C4-ci.log`). I ran no code; the comparisons with the code above are by reading.

The choices the brief lists as confirmed at earlier sign-offs (A to F) were taken as settled and not raised again.

<!-- pdca:leaf-complete -->
