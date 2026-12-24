# Adversarial review: issue 176 / skip-malformed-paperless-metadata

**Result: attempted to refute the evidence, the fix and the verdict; could not.** There are no NEEDS-HUMAN findings. I re-ran the proof and all mutations on a scratch copy of the target, in a fresh venv (Python 3.14, `scikit-learn`, `beancount`, `pytest`). The three test files give 243 passed, the same as `gate-logs/C4-verify.log`.

## The evidence: attempted, holds

- **Red for the right reason.** In the C4 red leg, some of the 17 failures only show that a name is missing (`SkipReason("malformed_metadata")`, `BillMatchReport.forms`), so I also reverted `src/autobook/pipeline/trial.py` alone. Both cases of `tests/test_linkage.py:343` (`test_every_month_is_matched_on_the_read_the_skips_are_counted_from`) then fail on the January counts: the matches and the skip count come from different reads. That is the iteration 1 defect itself.
- **The iteration 2 finding is closed.** `tests/test_linkage.py:371` (`test_a_copy_outside_the_months_own_range_does_not_change_its_match`) passes in the C4 red leg, so C4 does not prove it. With plain `survey.forms` in place of `forms_in_range(...)` at `src/autobook/pipeline/trial.py:779`, both of its cases fail. Making either bound of `forms_in_range` strict (`src/autobook/pipeline/bill_matcher.py:514`) also fails a test.
- **(B1) is real.** Under the brief's own mutation of `_invoices` (skip a form whose document already has a `credit_note` form), exactly one test fails: `test_a_document_seen_under_two_checksums_joins_both_invoices`.
- **(B2) is real.** When document 9 no longer matches the `own` row, all three of (12d), (12e) and (12f) fail with "the mixed read pairs no row".
- **Other mutations, each caught by at least one test:** treating a non-200 `/metadata/` status as malformed (11 failures); dropping `parse_constant` (3); asking for metadata before judging the total (1); not summing the skips of the two queries (4); not passing `already_linked` in `linkage` (4).

## The fix: attempted, holds

- **One read against one read per month.** I compared `forms_in_range` plus `match_bills` with a separate `read_and_match_bills` for part of the batch. This covered 3000 random worlds with shared checksums, conflicting copies, credit notes and malformed documents. The forms, matches and bills were identical in all of them (1705 pairs made).
- **Odd `/metadata/` answers over the `Loopback` server** (`src/autobook/pipeline/paperless.py:554-568`). An empty 200 body and a JSON body with a 5000-digit integer are skipped and counted. A 204 raises `PaperlessRefusedError`. A chunked body that breaks off raises `PaperlessUnreachableError`. UTF-8 with a BOM and UTF-16 are read normally.
- **Threat model citations.** `.oss-scanner/threat_model.md:939-941` now points at the right lines: `paperless.py:437` and `:344`, `trial.py:970` and `:1393`.

## Notes: no action asked for

- **One sentence is slightly too strong.** `docs/design/architecture/05-building-block-view.md:952-954` says an answer that breaks off raises `PaperlessUnreachableError`. That holds only when the response states its length or is chunked. A 200 with neither, ended by closing the connection after 30 bytes of the JSON, is counted as `malformed_metadata: 1` and the read goes on (I ran this). The client cannot tell the two apart, and the outcome follows the brief's invariant ("any unusable 200 body … counts as that one document's"). Only the wording is imprecise, so it is not worth another round.
- **Every `/metadata/` answer unusable.** With `<html>` and status 200 for all of them, `bills()` returns no bill, reports `malformed_metadata: 6` and raises nothing (I ran this). The brief's sign-off notes and ch.5 already state this consequence, so it is not a new finding.
- **What the C4 row covers.** "17 of 243 failed" supports (A1), (A2), (A4), (A5) and the single read. It says nothing about (B1), (B2) or the month range limit, which rest on mutation; the runs above confirm them independently.

<!-- pdca:leaf-complete -->
