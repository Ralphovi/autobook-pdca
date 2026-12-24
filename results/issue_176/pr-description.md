## Summary

**User impact:** one document in paperless with incomplete file details stopped
the whole bill-matching run. The user got an error and no report, so no bank row
was matched to any bill.

This PR leaves that one document out, counts it in the report, and matches the
rest.

Reported in [#176](https://github.com/Ralphovi/autobook/issues/176).

## Motivation

Bill matching reads many documents from paperless. A single bad one should not
cost the user the results for all the others, and it should not disappear
without a trace either. Documents with an unusable total are already skipped and
counted; this gives unusable file details the same treatment.

## What to look at

- **What is skipped:** paperless answers the request for a document's details
  with readable data that has no usable file checksum.
- **What still stops the run:** paperless cannot be reached, refuses the
  request, or sends something that cannot be read, such as a proxy's error page
  sent as a success. Such a failure would likely hit every document.
- **A trade-off to weigh:** a skipped bill no longer competes for a bank row.
  Where two equal bills made a row ambiguous, skipping one lets the other pair.
  The linkage backtest is the only caller today, and it writes no links.
- **A limit:** if every answer were readable but lacked the checksum (for
  example after paperless renamed it), the run would succeed with every bill
  skipped. Only the skip count would show it. Before, it stopped with an error.
- **Try it:** `tests/test_paperless.py` and `tests/test_linkage.py` run on
  synthetic data. To reproduce, have the test server answer one document's
  `/metadata/` with `{"original_filename": "x"}`.

## Root cause

The client reads each bill's `original_checksum` from `/metadata/`. A missing or
unusable value raised `PaperlessError`, which propagated out of the batch read.
Unusable totals were already handled per document; this value was not.

## Fix

- `paperless.py`: a `/metadata/` answer that is HTTP 200 and parses as JSON, but
  has no non-empty string `original_checksum`, skips the document under the new
  reason `malformed_metadata`. A body that does not parse still raises, and a
  non-200 status still raises `PaperlessRefusedError`.
- One behaviour gets stricter: `NaN`, `Infinity` and `-Infinity` in a
  `/metadata/` body were accepted before and now raise.
- `trial.py` and `bill_matcher.py`: the linkage backtest reads the bills once
  and matches each month on that read (`forms_in_range`). Without this, a
  document skipped only in a later monthly read would not have been counted.
  `BillMatchReport` gains `forms` for this.
- The report's `documents.skipped` lists the new reason; `report_version` stays
  1.
- Architecture chapters 5 and 6 and the threat model are updated to match.
- Tests: two order and stability checks in `tests/test_bill_matcher.py` could
  not fail; they now can.

Known limits:

- One document can still stop the batch: a malformed row in the document list, a
  non-200 answer for its `/metadata/`, or a `/metadata/` body that does not
  parse.
- A body holding UTF-8-encoded surrogate bytes is not treated as unreadable,
  because Python's `json.loads` accepts it. It is then judged by its checksum
  like any other answer.

## Verification

- **Claim:** one document without a usable checksum is left out and counted; the
  others are unchanged.
  - **Checked:** `src/autobook/pipeline/paperless.py:495-498`, `:556-571`.
  - **Test:** `tests/test_paperless.py:1097`, `:1114`; through the matcher,
    `tests/test_bill_matcher.py:761`.
- **Claim:** unreadable bodies and no answer still stop the read.
  - **Checked:** `src/autobook/pipeline/paperless.py:564-571`.
  - **Test:** `tests/test_paperless.py:1126`, `:1155`.
- **Claim:** the in-memory fake behaves like the client.
  - **Test:** `tests/test_paperless.py:1171`.
- **Claim:** every month is matched on the read the skip counts come from.
  - **Checked:** `src/autobook/pipeline/trial.py:778-783`,
    `src/autobook/pipeline/bill_matcher.py:501-516`.
  - **Test:** `tests/test_linkage.py:348`, `:375`, `:393`.
- **Claim:** the repaired matcher tests can fail.
  - **Checked:** `tests/test_bill_matcher.py:193`, `:868`, `:906`, `:937`;
    deliberately broken variants turn them red.
- **Red to green:** with the source changes reverted, 18 of 250 tests in the
  three test files fail; with them, all 250 pass. `nox -s gate` passes. The
  live paperless tests were not run.

Fixes #176
