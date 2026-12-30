**Attacker-reachable inputs this diff touches:** none in running code. The patch changes three documents and no code. As contract text, it changes rules for four inputs the threat model calls untrusted: the review file as handed back (item 5), the ledger's other writers (item 4), counterparty memo text through a later proposal (item 1), and paperless metadata in the document hint (item 6). I reviewed it as a design change on those paths.

## Findings

No security finding. Nothing here needs a human decision on security grounds.

## What was checked

All `v1` references are to `docs/design/specs/review-file/v1.md`. Checks were made by reading. No test was run, since the patch has none to run and none of its new rules is built.

- **Edited ledger, `u` on a possible own entry (`v1:945-964`, L4).** The case is a user or editor who removes an `autobook-id` or edits a matched entry, after which a `u` could hide the row's own entry from the closing-balance check. L4 now accepts `u` in more cases than before, but only where recovery R6 rules the entry out (`docs/design/specs/recovery/v1.md:702-740`).
  - The file rule is limited to creates. An entry in a file unchanged since step 1 cannot be one the batch had yet to write.
  - A check without the evidence's `files` counts more entries as possible, not fewer.
  - A line whose identity no longer resolves is refused, so an older review is no way round it (C251). C195 and C196 cover the hostile direction as well as the friendly one.
- **Memo change that re-proposes an `unverified` create (`v1:1311-1366`).** The review shows the booked account, and its gate results and searches follow the booked postings. Another account typed over exits 5. This closes the "approve one account, validate another" case and agrees with recovery R5 (`docs/design/specs/recovery/v1.md:579-600`). An `a` there writes no entry, so leaving out the "books it again" comment hides no second booking. The candidate line stays visible (C253).
- **Order of `decide`'s checks (`v1:765-818`).** Every refusal still comes before anything is recorded, and the version gate still precedes recording, so a review from before a version change is not booked. The ledger is read only under the writer lock. The journal refusal precedes the parse, as 0005 §10.4 requires. `--check` passes a journal but records nothing.
- **Row left out because its gate result changed (`v1:922-935`, C255, C256).** The text matches `src/autobook/pipeline/decide.py:439-453`: nothing is recorded, except that an approval of other postings than the file saves is withdrawn. A row that stays approved is not booked on that alone, since `apply` runs the gate again (question 27).
- **Gate limited to an `a` that creates (R13, step 5; chapter 5).** This matches `src/autobook/pipeline/review_parser.py:968-977`. An `a` that confirms a match writes no entry, so no ungated posting can reach the ledger this way.
- **Document hint (R12, *The document hint*).** The privacy rules remain: no document content; names looked up at writing and not stored; none in staging, logs, errors or a model backend. Correspondent and tags are still echoed text under R11, so they cannot forge a row. The parser reads nothing from the line. An over-long correspondent or tag list could block a whole review; that hazard is recorded as something the D3 document must bound, and the command writes no hint before D3.
- **Test data in the new cases (C248 to C256).** The accounts, amounts and names are synthetic placeholders. I saw no IBAN, credential or real memo.

## Note, not a finding

- `.oss-scanner/threat_model.md:795` still says `decide` runs the FX-leg gate on "every row marked `a` that is not `applied`". This patch corrects the same sentence in chapter 5 to creates only, as the code does. The threat-model line predates the patch and the difference has no security effect; it can be aligned when that file is next edited.

<!-- pdca:leaf-complete -->
