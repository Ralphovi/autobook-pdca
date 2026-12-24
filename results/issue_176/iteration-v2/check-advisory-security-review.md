Attacker-reachable inputs this diff touches: paperless-ngx metadata (threat model, *Where untrusted input enters*, item 6), namely the HTTP 200 body of `/api/documents/{id}/metadata/`, and the `created` date, type, total and checksum of the documents the linkage backtest now matches from one read.

**No security finding.** Nothing here needs a rebuild or a human decision on security grounds.

What I checked:

- **Metadata body** (`src/autobook/pipeline/paperless.py:554-567`). I fed `_original_checksum` a stubbed 200 answer. `NaN` beside a valid checksum, a 5000-digit integer, a cut-off body, an empty body and a duplicate key ending in `""` were all skipped. None raised. Deep nesting and non-UTF-8 bytes are in the patch's tests, which C4 reports green.
- **Failures that must still stop the read** (`src/autobook/pipeline/paperless.py:560-562`). A status other than 200 raises `PaperlessRefusedError`, and `_get` keeps raising for no answer. Both sit outside the `suppress`, so the skip cannot swallow them. The existing status test (`tests/test_paperless.py:828`) and the new no-answer test cover this.
- **Privacy.** The skip path logs nothing and raises nothing, and only an enum count leaves it. The new test checks the result and the log against the forbidden strings. The new `BillMatchReport.forms` field (`src/autobook/pipeline/bill_matcher.py:287`) has one consumer in `src/`, `trial.linkage`, which does not write it to the report.
- **One read for all months** (`src/autobook/pipeline/trial.py:762`, `:777-782`). This closes the iteration-1 case where a document skipped only in a later read was not counted. I compared `forms_in_range` on a whole-batch read with a separate read for part of the batch, over 3000 random synthetic batches against the fake: no difference in matches, bills, conflicts or duplicate counts.
- **Threat model text.** The line numbers it now cites (`paperless.py:437`, `:344`; `trial.py:970`, `:1393`) match the source.

Notes, not findings:

- A skipped bill can hide a competing candidate, so another bill can link. The threat model lists this under *Known gaps* (High once #41 writes links; today only report counts can be skewed). The patch adds malformed metadata as one more way to reach it. The brief records that the human confirmed this at Plan, and #175 tracks it.
- If every `/metadata/` request gets a 200 that is not the expected JSON, the run succeeds with every bill skipped, and only the count shows it. This is documented in ch.5 and was also raised in the brief's sign-off notes.
- By `http.client` behaviour (I did not reproduce it), a 200 body with neither `Content-Length` nor chunking that is cut short reads as complete. It would be counted as `malformed_metadata`, not raised as unreachable. It is still counted, and no wrong checksum can come from a truncated JSON object.

<!-- pdca:leaf-complete -->
