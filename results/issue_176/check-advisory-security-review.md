Attacker-reachable inputs this diff touches: the HTTP 200 body of paperless's `/api/documents/{id}/metadata/` (controlled by paperless or whatever sits in front of it), and the bills read from paperless that the linkage backtest now matches from a single read.

**No security finding.** No new `[impl]` or `[human]` item.

What I checked:

- **Which metadata answers are skipped** (`src/autobook/pipeline/paperless.py:556`). I called `_original_checksum` with a stubbed `_get` and synthetic bodies.
  - JSON that is not an object, or has a list or `null` checksum, returned `None`, so that document is skipped.
  - `NaN`, 200,000-deep nesting, a 5,000-digit integer, an empty body, HTML and bytes that are not text each raised `PaperlessError`, with empty `__cause__` and `__context__`. Nothing crashed with another exception type.
  - A non-200 status still raises `PaperlessRefusedError` before the body is parsed (`paperless.py:567-569`).
- **Privacy** (`paperless.py:571-574`, `src/autobook/pipeline/bill_matcher.py:598`). The new skip path only increments a count. The new `BillMatchReport.forms` field carries the same `Bill` records the matcher already held, and `linkage` does not serialise it (`src/autobook/pipeline/trial.py:778-783`).
- **One read for every month** (`trial.py:781`, `bill_matcher.py:501-516`). `forms_in_range` filters on the same `_created_range` that the per-batch read uses, so a copy outside a month's range does not reach that month's match. The patch adds tests for this. The backtest still writes only its report.
- **Skipped competitor** (`.oss-scanner/threat_model.md`, *Known gaps*). A skipped bill can let another bill link, and a JSON answer without `original_checksum` for every document would skip them all with only the count showing it. The patch widens the existing "skipped bill" gap to cover this and documents it. The brief records that a human chose this behaviour, so I do not raise it again.
- **Test coverage.** The patch tests the hostile cases (unreadable bodies, no HTTP answer, no leaked content) as well as the skip itself. The frozen `gate-logs/C4-verify.log` shows 18 of 250 tests failing without the fix and passing with it. I did not rerun the test suite.

<!-- pdca:leaf-complete -->
