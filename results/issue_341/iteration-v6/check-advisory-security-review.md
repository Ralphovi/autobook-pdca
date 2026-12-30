Attacker-reachable inputs this diff touches: none in code. The patch changes three Markdown files. The contract it edits does describe two untrusted surfaces: the saved review file, and (from D3 on) the correspondent and tags of a paperless document.

**Verdict: no finding.** No attacker-reachable input is touched, because no parser, renderer, store, ledger or network path changes. The specification text was still read as the contract that later code will follow.

What I checked:

- **L4 no longer refuses every `u`** (`docs/design/specs/review-file/v1.md:941-959`). The risk is that a user marks the row's own entry as unrelated and so hides it from the closing-balance check. The exits still cover the uncertain cases. A changed file, a match row, and a check that does not hold the evidence's `files` all still count the entry as possible (`docs/design/specs/recovery/v1.md:708-732`). A review line whose entry has since left the ledger also exits 5 (C251, `v1.md:2999`). C195 and C196 cover both the changed-file and the unchanged-file case. As built, `decide` refuses every `u` (`src/autobook/pipeline/decide.py:1009-1016`), so nothing is loosened today.
- **Stored destination of an `unverified` create** (`v1.md:1306-1362`). The review shows the booked postings and the gate result for those same postings. An account typed over exits 5 (C248). A reapproval writes no ledger entry. A changed memo or a new rule proposal therefore cannot get one account approved while another is booked.
- **Order of `decide`'s checks** (`v1.md:764-797`). Any check that ends `decide` records nothing. The ledger is read only under the writer lock, and the second check of the file is also under it. Parsing before the version gate changes only which exit code is reported; a stale review is still not recorded. `--check` passes an existing journal but records nothing.
- **FX-leg gate inside the parse** (`v1.md:2287-2303`). A row left out by a changed gate result stays `pending` without an approval (C255), so skipping the currency check on it approves nothing. The code already works in this order (`src/autobook/pipeline/review_parser.py:968-977`).
- **Document hint** (`v1.md:2212-2240`). The bans on document content, on storing names, and on names reaching staging, a log, an error message or a model stay binding. Correspondent and tags remain echoed text under R11, and the parser reads nothing from the line. One overlong correspondent or tag list could block the whole review. That hazard stays on record, with a requirement that the D3 document bound the length. No hint is written before D3.
- **Test coverage.** The patch ships no executable test, as the brief expects for a docs-only change. `gate-logs/C4-verify.log` reports it as unverifiable (exit 77). The refusal cases are written as conformance cases (C195, C196, C248 to C255), not only the accepting ones.

I did not run a reproducer: there is no changed code to run. These conclusions come from reading the text against the target source.

<!-- pdca:leaf-complete -->
