Attacker-reachable inputs this diff touches: the body and status of paperless's `/metadata/` answers (the instance, a proxy, or in principle the author of an uploaded document), and the documents from the bill read that the linkage backtest now matches month by month.

**No security findings.**

What I checked (by reading the code; I ran no tests or reproducers of my own):

- **A bad 200 body** (`src/autobook/pipeline/paperless.py:554-568`): not JSON, not UTF-8, too deeply nested, `NaN` or an infinity, the wrong shape, or an empty or non-string checksum skips that one document. The caught exceptions are `_SHAPE_ERRORS` (`:88`), so no `PaperlessError` subclass is swallowed, and nothing from the body is raised or logged.
- **Failures that must still stop the read:** any non-200 status raises `PaperlessRefusedError` (`paperless.py:563-564`), and a failed request still raises from `_get`. `tests/test_paperless.py` covers non-200 on `/metadata/` (`test_an_error_status_is_refused_and_named`) and the patch adds closed, garbled, breaking-off and timed-out answers.
- **Skipped documents are counted:** one count per document (`paperless.py:493-496`), after the total is judged. The linkage report now matches from the same read it counts skips from (`src/autobook/pipeline/trial.py:759`, `:775-782`), so the earlier "skipped in a later read but not counted" case is gone.
- **Monthly matching on one read** (`src/autobook/pipeline/bill_matcher.py:499-514`): `forms_in_range` applies the same `created` bounds a month's own query would, so a copy outside a month's range cannot change that month's result. The new tests in `tests/test_linkage.py` cover this and a reader whose answers change between reads.
- **A skipped competitor can let another bill pair:** the threat model's Known gaps now name malformed metadata for this (`.oss-scanner/threat_model.md:1039-1041`). The brief records that the human confirmed skip-and-count, and today only the report is affected, with no link written. If every `/metadata/` answer is a 200 with an unusable body, the run succeeds and only the count shows it; ch.5 says so.
- **Privacy and writes:** the new `forms` field holds `Bill` records, which I found no code logging or writing to the report. The diff adds no write, backend call or dependency.
- **Threat-model citations** touched by the diff (`paperless.py:437`, `:344`; `trial.py:970`, `:1393`) match the source.

<!-- pdca:leaf-complete -->
