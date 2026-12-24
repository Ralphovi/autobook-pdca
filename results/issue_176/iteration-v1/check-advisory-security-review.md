Attacker-reachable input touched: the HTTP 200 body of paperless's `/api/documents/{id}/metadata/` (threat model item 6, *Where untrusted input enters*), controlled by the paperless server or anything answering for it, such as a reverse proxy.

- NEEDS-HUMAN [impl] — **Low today (the report only, no write); this is the class the threat model rates High once #41 writes links.** `src/autobook/pipeline/trial.py:842-843` (reads at `:759` and `:773`): a document skipped during a monthly matching read is not counted anywhere in the report. `documents.skipped` comes only from the first `survey` read, and `batch.skipped` is never read. Counting from that one read is the documented design (`docs/design/architecture/05-building-block-view.md`, *Documents*), and it holds for unusable totals only while every read sees the same answer. The linkage run asks for `/metadata/` again in every read, and that answer can fail once. Before this patch, a bad 200 body in a later read aborted the run. Now the run succeeds. Concrete case: document N's metadata is valid on its first request (the survey) and `<html>` with status 200 on the next (its month's batch). The report then shows `malformed_metadata: 0`, although that month's rows were matched without the bill: its row counts as `none`, or a competing bill pairs where the result should have been `ambiguous`. That breaks the brief's invariant "always counted, never dropped silently", and makes the new sentence at `docs/design/architecture/06-runtime-view.md:608-609` untrue for these reads. The patch's tests only cover a document that is malformed on every read (`tests/test_linkage.py` only adds the zero entry). Possible fix: count, or refuse on, skips from the batch reads that the survey did not see, and test it with a reader or `Loopback` override that changes its answer between reads. Found by reading the code; I did not run a reproducer.

Notes, no action requested:

- `docs/design/architecture/05-building-block-view.md:844-847` (Low, wording): "Two things that a single document can cause still stop the batch" leaves out a third. A timeout or broken-off answer on one document's `/metadata/` also raises `PaperlessUnreachableError` (`src/autobook/pipeline/paperless.py:649-659`), and the new test `test_no_answer_for_one_document_s_metadata_stops_the_read` pins that. It fails loudly, so nothing is booked or linked wrongly.
- A skipped competing bill can let another bill link, and a run in which every `/metadata/` answer is unusable now succeeds with only the counts showing it. The patch widens a known gap this way, but the threat model and ch.5 are updated to say so, and the brief records that the human confirmed it at Plan. No link is written today.

Checked, no finding:

- `paperless.py:557-562`: a status other than 200 still raises `PaperlessRefusedError`, and no answer still raises `PaperlessUnreachableError`, both outside the `suppress`.
- Invalid JSON, non-UTF-8 bytes and over-deep nesting all fall under `_SHAPE_ERRORS`. A non-object body, or a missing, null, empty or non-string checksum, is rejected by `_str_at`.
- The skip path logs nothing, raises nothing and counts only a fixed enum value, so nothing paperless sent can leak or chain.
- The connection origin, the token handling, the `GET`-only rule and response size handling are unchanged.
- The C4 log shows the new tests red without the fix. I did not re-run the gates.

<!-- pdca:leaf-complete -->
