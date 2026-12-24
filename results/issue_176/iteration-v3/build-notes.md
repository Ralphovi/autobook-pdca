# Build notes: issue 176, skip-malformed-paperless-metadata (iteration 3)

Base: `origin/main` 272265e. `path:line` is on that base unless marked "after".

The brief's carry-forward points at `iteration-v2/`. I read its patch, its build notes and its
three Check reviews. This patch is that one plus one test. Production code, docs and threat
model are unchanged from round 2.

## The carry-forward finding

**No test failed when `linkage` stopped limiting each month to its own bills**
(`src/autobook/pipeline/trial.py:779` after). `forms_in_range` was tested alone, but not that
`linkage` calls it.

New: `test_a_copy_outside_the_months_own_range_does_not_change_its_match`
(`tests/test_linkage.py:371` after). Two copies of one invoice are dated 5 January and
5 April. Read together they conflict and pair with nothing; each month's own range holds only
one, so the row pairs. It runs for a January row (copy too late) and an April row (copy too
early). It also asserts `duplicates_dropped == 1`, which shows the read did hold both copies.

It is green on the base, where each month was read separately: it pins behaviour that this patch
must keep. The proof that it binds is the mutation, M7 below.

## The change as a whole

- `src/autobook/pipeline/paperless.py:133-140`: `SkipReason.MALFORMED_METADATA`. `:472-485`:
  skip and count, as the total does at `:471-474`. The total is judged first, so a document is
  counted once.
- `_original_checksum` (`:532-535`) judges only the body of a 200. It calls `_get` and raises
  `PaperlessRefusedError` itself. Catching the base `PaperlessError` round `_json` would
  swallow the refused and unreachable errors, which are subclasses (M3). Re-raising those two
  first is about 6 lines, but any later subclass would be skipped silently.
- `NaN`, `Infinity` and `-Infinity` are not JSON, but `json.loads` takes them, so this one call
  passes `parse_constant=_not_json`. `_decode` (`:634-637`) is left alone: making it strict
  would make document lists and history answers that are accepted today abort the read.
- `src/autobook/pipeline/trial.py:759`, `:773-778`: `linkage` reads paperless **once** and
  matches every month on that read. Before, it counted skips from one read and matched on
  others, so a document malformed only in a later read was missing and not counted.
  `BillMatchReport.forms` (`src/autobook/pipeline/bill_matcher.py:272-283`) carries what was
  read; `forms_in_range` (`:499` after) selects a month's part, with the same `_created_range`
  as a real read.
- `tests/fakes/paperless.py:76-88`: an empty `original_checksum` is skipped after the total
  check. The reason is reached by value, so nothing fails at import.
- Docs: ch.5 `:812`, `:835-836`, `:883-884`, `:892-896`, `:905-907`, `:941-943`, `:969-970`,
  `:1939-1979`; ch.6 `:606-607`. Threat model `:477-480`, `:937-939`, `:1027-1030`,
  `:1037-1039`.
- `tests/test_paperless.py`: A1, A3, A4. The `answer-metadata` and `document-metadata` rows
  (`:995`, `:1014`) moved to A1. `tests/test_bill_matcher.py`: A2, B1, B2, `forms_in_range`.
  `tests/test_linkage.py`: A5, the changing reader, and the new test.
- (12d): the old 20-seed loop (`tests/test_bill_matcher.py:797-803`) is replaced by the
  `match_bills` loop. It gave the matcher the same input 20 times.

**Scope:** the brief did not list `trial.py` or `bill_matcher.py`. The round 1 finding on
uncounted skips requires them.

### Alternatives to the single read
- **Compare each month's skip counts with the first read's.** About 6 lines in the month loop,
  but not exact: counts carry no document ID, so "A skipped first, B skipped later" looks like
  "A skipped twice". It guards the symptom. Naming skipped documents is #175, out of scope.
- **A caching reader wrapper in `trial.py`.** About 30 lines (three protocol methods, a cache
  per type tuple, a date filter), and it would have to invent `skipped` for narrower queries.
- **Chosen:** 26 lines added and 3 removed in `bill_matcher.py`, 9 added and 5 removed in
  `trial.py`, docstrings and imports included. It removes the cause.

## Before declaring done

**(a) Genuine red? Yes.** `engine/scripts/run-verify.sh` on this output directory:
```
green leg: ran 243, failed 0
red leg:   ran 243, failed 17, setup errors 0, import/collection errors 0
PDCA-EVIDENCE: C4 PASS — red without the fix (17 of 243 failed), green with it
```
The 17: 11 A1 cases, the A4 fake test, A2, `forms_in_range`, the planted report (A5) and the
two changing-reader cases. The new test's two cases are not among them; see M7.

**(b) Production path? Yes.** A1 and A3 drive the real `PaperlessClient` over loopback HTTP.
A2 drives `read_and_match_bills`; A5, the changing-reader test and the new test drive
`trial.linkage`, over the fake reader. A4 tests the fake itself, as the brief asks.

**(c) Fixture includes the fault? Yes.** The malformed body is served for document 3 among
the other five bills. A2, A4 and the changing-reader test have the broken document in the
input. The new test's read holds the conflicting copy, and the test asserts that.

B1, B2, A3 and the new test cannot go red by reverting production, so I mutated each part, all
re-run this round with the same runner. The tree was restored and compared with `patch.diff`
after each.

| Mutation | Result |
|---|---|
| **M1 (B1)**, `_invoices`, `bill_matcher.py:314-316`: skip a form whose document already has a `credit_note` form | `1 failed, 242 passed` |
| **M2 (B2)**, the base's `test_bill_matcher.py` with only the new `assert_mixed_pairs_are_stable` | `3 failed, 238 passed` |
| **M3 (A3)**, `_original_checksum` catches the base `PaperlessError` | 18 failed: redirects 5, error statuses 6, no answer 4, and the 3 constants, because this mutant uses plain `_json` |
| **M4**, plain `json.loads(body)` | `3 failed, 240 passed`: `nan`, `infinity`, `minus-infinity` |
| **M5**, months read paperless again | `2 failed, 241 passed`: both changing-reader cases |
| **M6**, `forms_in_range` returns every form | `3 failed, 240 passed`: its own test and both new cases |
| **M7 (this round's finding)**, `linkage` passes `survey.forms` | `2 failed, 241 passed`: both new cases |

Output for the test-only parts and M7:
```
M1: FAILED tests/test_bill_matcher.py::test_a_document_seen_under_two_checksums_joins_both_invoices
M2: FAILED tests/test_bill_matcher.py::test_a_document_seen_under_two_checksums_joins_both_invoices
    FAILED tests/test_bill_matcher.py::test_a_document_retyped_between_the_queries_never_pairs
    FAILED tests/test_bill_matcher.py::test_a_copy_retyped_between_the_queries_never_pairs
M7: FAILED tests/test_linkage.py::test_a_copy_outside_the_months_own_range_does_not_change_its_match[1]
    FAILED tests/test_linkage.py::test_a_copy_outside_the_months_own_range_does_not_change_its_match[4]
```

## Gate and hooks
`engine/nox.sh gate`: all sessions succeeded (fmt, lint, types, test-3.14 with 2987 passed and
15 deselected, licences, typos, docs). Not run: Python 3.11-3.13 (CI's matrix) and the
`live_paperless` tests, none of which is changed. The repo's commit hook is the secret guard; I
ran `gitleaks` directly over the changed files (no leaks), not through `pre-commit`.

Runner note: `run-verify.sh` writes a lock into the instance `.venv`, which is read-only to
Do. I used its own `PDCA_DEPS_STAMP` setting with a copy of the stamp in `$TMPDIR`, and
`PDCA_PIP=false` so it could install nothing. The patch changes no dependency.

## For sign-off
- **One read instead of monthly reads** in the linkage report. With paperless unchanged during
  the run the figures are the same. If it changes, the report now shows the state of the one
  read. A document deleted after it no longer stops the run; a 404 during it still does.
- A 200 `/metadata/` answer whose body **breaks off** still raises
  `PaperlessUnreachableError`. I read it as "no answer" (A3). It is tested and documented.
- A skipped document can hide a competing candidate, so another bill can link. Confirmed at
  Plan, documented with the existing gap.
- If every `/metadata/` answer is unusable, the run succeeds with every bill skipped, and only
  the count shows it. Documented in ch.5.
