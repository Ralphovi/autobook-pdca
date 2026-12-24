# Security review (advisory)

**Attacker-reachable inputs touched:** paperless-ngx metadata (threat model, *Where untrusted input enters*, item 6): the body and status of `/api/documents/{id}/metadata/`, and the bill forms built from the document list that are now reused across months.

**No findings.**

What I checked:

- **Metadata body handling** (`src/autobook/pipeline/paperless.py:554-568`). I ran `_original_checksum` on stubbed 200 bodies. A 200,000-deep nesting and a 5,000-digit integer are skipped without a crash. A duplicate key, `1e999`, UTF-16 text, a blank-space string and a lone surrogate are accepted as a checksum. The patch adds no harm from these: the value is compared only for equality, and the report does not write it.
- **What still stops the read** (`paperless.py:562-564`). A non-200 status raises `PaperlessRefusedError`, and `_get` raises `PaperlessUnreachableError` for no answer or a broken-off one. `tests/test_paperless.py:828-830` covers the statuses on `/metadata/`, and the patch adds no-answer cases for it.
- **Leaks.** The parse error, which would hold the body, is suppressed. `_not_json` raises a fixed message, and only a count reaches the result and the report. The new test asserts that nothing sent by paperless appears in the result or the log.
- **One read for all months** (`src/autobook/pipeline/trial.py:764-783`, `src/autobook/pipeline/bill_matcher.py:501-516`). `forms_in_range` limits each month to the same inclusive `created` range as its own read would use, and bills paired earlier are still passed as linked. A copy outside a month's range is tested at `tests/test_linkage.py:822-840`. Nothing is written to the ledger, staging or paperless, and `BillMatchReport.forms` is not serialised.
- **Known gap widened, not re-raised.** A document with malformed metadata used to stop the run. It is now skipped, so another bill can pair in its place, and if every `/metadata/` answer is bad the run succeeds with only the count showing it (`paperless.py:493-496`). The brief records that the human confirmed this at Plan, and the patch documents it in `.oss-scanner/threat_model.md` under *Known gaps* and in ch.5. Today it can only skew the linkage report's counts; the threat model rates this class High once #41 writes links.
- **Threat-model citations.** The updated line references (`paperless.py:437`, `:344`, `trial.py:972`, `:1395`) match the target source.

I did not re-run the test suite or the gates. The frozen logs show `nox -s gate` passing, and 20 of 246 tests failing with the fix reverted.

<!-- pdca:leaf-complete -->
