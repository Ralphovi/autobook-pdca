# Adversarial review: issue 176

One refutation holds. In the linkage backtest, the only caller today, a skipped bill can go uncounted. The reader change and the red→green evidence stood up.

## Findings

- NEEDS-HUMAN [human] — **A skip that costs a pair can be reported as 0, so "always counted, never dropped silently" fails in the one production caller.** `linkage` reads paperless once as a survey (`src/autobook/pipeline/trial.py:759`) and again for each month (`:773`). Pairs come from the monthly reads, but `documents.skipped` comes from the survey alone (`:843`); `batch.skipped` is discarded.
  - **Why it matters now:** before this patch, a malformed `/metadata/` body in any read aborted the run. Now the reader returns a skip (`src/autobook/pipeline/paperless.py:488-491`), and the monthly one is lost.
  - **Failing case (run with the live `PaperlessClient` over `Loopback`):** one EUR 42.90 row and its bill, document 3. The first `/metadata/` request is good; the second answers 200 with `<html>busy</html>`. Result: `paired: 0, none: 1` and `malformed_metadata: 0`. The pre-fix client raises `PaperlessError` on the same input. If only the first request is bad, the report says `paired: 1` and `malformed_metadata: 1`.
  - **Limit:** this needs an answer that changes between reads, such as a proxy's 200 error page. A permanently malformed document is counted correctly.
  - **Unwarranted claim:** `docs/design/architecture/06-runtime-view.md:608-609` says such a document "is skipped and counted in the report's `documents.skipped`". (A5) does not catch this, because `tests/test_linkage.py:245` only pins the 0.
  - **Decision needed:** the brief puts the fix in the reader and did not consider the second read. Options: report or refuse on a monthly `malformed_metadata` skip, or accept the gap and document it. Monthly counts cannot simply be added, because month ranges overlap and the reader does not name the documents (#175).

- NEEDS-HUMAN [impl] — **The patch makes two source citations in the threat model wrong.** `.oss-scanner/threat_model.md:937` cites `PaperlessClient` at `src/autobook/pipeline/paperless.py:419`, and `:939` cites `_origin` at `:326`. Both were exact on the base. The 13 lines added above them move the class to `:432` and the function to `:339`. The patch edits this file but leaves both citations. T2-threat-model only checks that the file was touched. (The `trial.py` citations on `:938` were already stale and are not part of this diff.)

- Minor, no action required: `docs/design/architecture/05-building-block-view.md:952-953` says an answer "that breaks off" raises `PaperlessUnreachableError`. That is true only when the break is detectable. A 200 answer without `Content-Length`, closed after `{"original_check`, is counted as `malformed_metadata` (run). The code follows the brief here, since any unusable 200 body is that document's; only the sentence is too broad.

## Attempted, could not refute

- **Red→green.** Re-run in a scratch copy for `tests/test_paperless.py` and `tests/test_bill_matcher.py`: 10 failed and 187 passed with the base `paperless.py`, 197 passed with the patch. The failures are the intended ones and go through the production client over HTTP. `tests/test_linkage.py` cannot be collected here because `sklearn` is missing, so its red (the 11th failure) rests on `gate-logs/C4-verify.log`. For the first finding I stubbed `sklearn`, which a one-month corpus never uses.
- **Swallowed errors (A3).** Making `_original_checksum` return `None` for a non-200 status turns 11 existing tests red. Closed, non-HTTP, truncated (with `Content-Length`) and timed-out answers are pinned at `tests/test_paperless.py:1103`.
- **Bodies that escape the skip.** Invalid UTF-8, nesting too deep, an array, and a missing, null, empty or numeric checksum are all skipped and counted once.
- **The fake (A4).** Checking metadata before the total turns `tests/test_paperless.py:1119` red, so "counted once, under the total's reason" is really tested.
- **(B1).** The brief's mutation of `_invoices` (skip a form whose document already has a `credit_note` form) now turns `tests/test_bill_matcher.py:818` red, and only that test.
- **(B2).** `tests/test_bill_matcher.py:193` fails when the mixed read pairs nothing, and each of the three cases has a row that pairs in all three reads. The outcomes of the existing rows are unchanged.

<!-- pdca:leaf-complete -->
