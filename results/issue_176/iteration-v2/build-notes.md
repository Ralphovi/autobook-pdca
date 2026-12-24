# Build notes: issue 176, skip-malformed-paperless-metadata (iteration 2)

Base: `origin/main` 272265e. `path:line` is on that base unless marked "after".

I built on the previous attempt. The brief's carry-forward points at `iteration-v1/`; I
opened only its `patch.diff` and `build-notes.md`. The three findings below are what changed
since. Everything else in the patch is round 1's, re-read and re-tested.

## The three carry-forward findings

**1. `NaN` beside a usable checksum was admitted.** Python's `json.loads` accepts `NaN`,
`Infinity` and `-Infinity`, which JSON does not have. `_original_checksum`
(`src/autobook/pipeline/paperless.py:532-535`, after `:554-568`) now passes
`parse_constant=_not_json` (after `:252`), so such a body is skipped and counted. This applies
to `/metadata/` only. I left `_decode` (`:634-637`) alone: making it strict would make
document lists and history answers that are accepted today abort the read, which nobody asked
for. New A1 cases: `nan`, `infinity`, `minus-infinity`, each with a valid checksum beside it.

**2. Threat-model citations.** `.oss-scanner/threat_model.md:937` and `:939` now give the
lines after this patch: `PaperlessClient` `:437`, `_origin` `:344`. The `trial.py` ones on
`:938` were stale already; this patch now edits `trial.py`, so I corrected them too (`:970`
the option, `:1393` where the client is built). Those three lines are the only `path:line`
citations into the changed source files in `docs/`, `.oss-scanner/`, `src/` and `tests/`.

**3. A document skipped only in a monthly read was not counted.** `linkage` read paperless
once for the counts (`src/autobook/pipeline/trial.py:759`) and again for every month
(`:773-778`). It now reads **once**, and matches every month on what that read returned:
- `BillMatchReport.forms` (`src/autobook/pipeline/bill_matcher.py:272-283`, after `:287`):
  every bill the two queries returned.
- `forms_in_range` (after `:499`): the forms a read for some of the rows alone would have
  returned. It uses the same `_created_range` as the real read. The filter is needed: a
  differing copy outside a month's range would otherwise turn an invoice into a conflict.
- `trial.linkage` (after `:776-782`): `match_bills` on those forms.

With paperless unchanged during the run the report is the same: every figure in the existing
planted-numbers test is unchanged. `report_version` stays 1. No match rule changed.

### Alternatives for finding 3
- **Compare the skip counts of the monthly reads with the first read's, then count or refuse**
  (the review's suggestion). About 6 lines in the month loop, but it cannot be exact. Counts
  carry no document ID, so "document A skipped in the first read, B in the month's" looks the
  same as "A skipped twice". It guards the symptom and leaves the reads free to disagree.
  Exact counting needs skipped IDs from the reader, which is #175 and out of scope.
- **A caching `PaperlessReader` wrapper in `trial.py`.** About 30 lines (three protocol
  methods, a cache per type tuple, a date filter). It would have to return an invented
  `skipped` for narrower queries, and works only if the widest query comes first.
- **Chosen:** 26 added lines and 3 removed in `bill_matcher.py`, 9 added and 5 removed in
  `trial.py`, docstrings and imports included. It removes the cause.

Side effect: a run asks for each bill's `/metadata/` once instead of once per overlapping
month plus one.

**Scope:** the brief did not list `trial.py` or `bill_matcher.py`; the carry-forward finding
requires them.

## The rest of the change (from round 1)

- `paperless.py:133-140` (after `:151`): `SkipReason.MALFORMED_METADATA`. `:472-485` (after
  `:493-496`): skip and count, as the total does at `:471-474`. The total is judged first, so
  a document is counted once.
- `_original_checksum` judges only the body of a 200. It calls `_get` and raises
  `PaperlessRefusedError` itself. Wrapping `_json` in `except PaperlessError` would swallow
  the refused and unreachable errors, which are subclasses (M3 below). Re-raising those two
  first is about 6 lines and works today, but any later subclass would be skipped silently.
- Docstrings of `PaperlessError` (`:102-103`), `SkipReason`, `PaperlessReader.bills`
  (`:184-187`), and `linkage` in `trial.py`.
- `tests/fakes/paperless.py:76-88`: an empty `original_checksum` is skipped after the total
  check. The reason is reached by value, so nothing fails at import.
- Docs. ch.5: `:812` (function table), `:835-836`, `:883-884`, `:892-896`, `:905-907`,
  `:941-943`, `:969-970`, and the linkage method `:1939-1979` (one read, documents, limits).
  ch.6: `:606-607`. Threat model: `:477-480`, `:937-939`, `:1027-1030`, `:1037-1039`.
- Tests:
  - A1, A3, A4 in `tests/test_paperless.py`. The `answer-metadata` and `document-metadata`
    rows (`:995`, `:1014`) moved to A1. `test_an_error_status_is_refused_and_named` is
    unchanged.
  - A2, B1, B2 and the `forms_in_range` test in `tests/test_bill_matcher.py`.
  - A5 and the changing-reader test in `tests/test_linkage.py`.
- **(12d) judgement call:** the old 20-seed loop (`tests/test_bill_matcher.py:797-803`) is
  replaced by the `match_bills` loop, not kept beside it. It gave the matcher the same input
  20 times.

## Before declaring done

**(a) Genuine red? Yes.** `engine/scripts/run-verify.sh` on this output directory:
```
green leg: ran 241, failed 0
red leg:   ran 241, failed 17, setup errors 0, import/collection errors 0
PDCA-EVIDENCE: C4 PASS — red without the fix (17 of 241 failed), green with it
```
The 17: 11 A1 cases, the A4 fake test, A2, `forms_in_range`, the planted report (A5) and the
two changing-reader cases.

**(b) Production path? Yes.** A1 and A3 drive the real `PaperlessClient` over loopback HTTP.
A2 drives `read_and_match_bills`, A5 and the changing-reader test drive `trial.linkage`, both
over the fake reader. A4 tests the fake itself, as the brief asks.

**(c) Fixture includes the fault? Yes.** The malformed body is served for document 3 among
the other five bills. A2, A4 and the linkage test have the broken document in the input. The
linkage reader really changes its answer after the first read, in both directions, for a bill
whose loss turns an `ambiguous` January row into a pair.

Reverting everything at once does not show that each part binds, and B1, B2 and A3 cannot go
red that way. So I mutated each part with the same runner. The tree was restored after each
and its diff hash checked at the end.

| Mutation | Result |
|---|---|
| **M1 (B1)**, `_invoices`, `bill_matcher.py:314`: skip a form whose document already has a `credit_note` form | `1 failed, 240 passed`: `test_a_document_seen_under_two_checksums_joins_both_invoices` |
| M1 with the base's `test_bill_matcher.py` | `239 passed`: the old (12d) does not see it |
| **M2 (B2)**, the base's (12d)-(12f) with only the new helper | `3 failed, 236 passed`: exactly (12d), (12e), (12f) |
| **M3 (A3)**, catch the base `PaperlessError` | `21 failed, 220 passed`: every `/metadata/` case of the refusal, redirect and no-answer tests. 6 of the 21 are tests that count requests, because this mutant asks twice |
| **M4 (finding 1)**, plain `json.loads(body)` | `3 failed, 238 passed`: `nan`, `infinity`, `minus-infinity` |
| **M5 (finding 3)**, months read paperless again | `2 failed, 239 passed`: both changing-reader cases |
| **M6**, `forms_in_range` returns every form | `1 failed, 240 passed`: `test_part_of_a_batch_matches_on_its_read_as_on_one_of_its_own` |

## Gate and hooks
`engine/nox.sh gate`: all sessions succeeded (fmt, lint, mypy, test-3.14 with 2985 passed and
15 live tests deselected, licences, typos, docs). Not run: Python 3.11-3.13 (CI's matrix) and
the `live_paperless` tests (none is changed). The repo's commit hooks are the secret guard;
I ran `gitleaks` directly over the changed files (no leaks), not through `pre-commit`.

Runner note: `run-verify.sh` writes a lock into the instance `.venv`, which is read-only to
Do. I used its own `PDCA_DEPS_STAMP` setting with a copy of the stamp in `$TMPDIR`, and
`PDCA_PIP=false` so it could install nothing. The patch changes no dependency.

## For sign-off
- A 200 `/metadata/` answer whose body **breaks off** still raises
  `PaperlessUnreachableError`. I read it as "no answer" (A3), not as an unusable body. It is
  tested and documented.
- The linkage run now also survives a document deleted after its one read; before, a later
  month's 404 stopped the run. A 404 during the one read still stops it, as the brief says.
- A skipped document can hide a competing candidate, so another bill can link. Confirmed at
  Plan, documented with the existing gap.
- If every `/metadata/` answer is unusable, the run succeeds with every bill skipped, and only
  the count shows it. Documented in ch.5.
