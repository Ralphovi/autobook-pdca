# Build notes: issue 176, attempt 5

Base: `main` at 272265e. Line numbers are those after the patch, unless a line says "base".

## What changed since the attempt you reviewed

Your narrower rule is in. A `/metadata/` answer costs its document only if it is HTTP 200,
parses as strict JSON and has no usable `original_checksum`. A 200 body that does not parse
stops the read with `PaperlessError`.

- **Code:** one step moved. In `_original_checksum`
  (`src/autobook/pipeline/paperless.py`, now `:556-571`) the parse now raises, and only the
  checksum lookup can lead to a skip.
- **Tests:** in `tests/test_paperless.py` the `answer-metadata` row is back as an abort case
  (`:996`, `:1020`). "Not JSON" is out of A1. A3 has eight bodies that stop the read
  (`:1125-1142`): a proxy page, an empty body, one cut short, one that is not text, one
  nested too deeply, `NaN`, `Infinity` and `-Infinity`. The attempt-4 test that expected a
  proxy page for every document to succeed is gone.
- **Text:** ch.5, ch.6, the threat model and the docstrings state the new rule.
- **Untouched:** `bill_matcher.py`, `trial.py`, `tests/fakes/paperless.py`,
  `tests/test_bill_matcher.py` and `tests/test_linkage.py` are byte-identical to attempt 4.

## Please look at these three points

1. **A run can still succeed with every bill skipped.** If paperless renamed or dropped
   `original_checksum`, each answer would still be JSON, so each document is skipped. I ran
   it: 24 of 24 bills skipped, nothing paired, exit 0. The base stopped with exit 2. Your
   rule asks for this (a missing key is a skip), but your reason (a format failure must fail
   loudly) points the other way. I kept the rule and named the gap in ch.5 (`:963-965`) and
   the threat model (`:1048-1049`). Stopping when a query returns no bill and skipped some
   for their metadata would take about two lines in `PaperlessClient.bills`, a test and the
   text. Its price: a batch whose only bill has no checksum would stop too.
2. **`NaN` and `Infinity` did not stop the read before.** The decision says "as it does
   today", but the base accepts such a body and returns the bill. It stops now, as you
   asked, so one document whose metadata held such a constant would stop every run that
   reads it.
3. **A single document can still stop the batch in three ways:** a malformed row in the
   document list, a status other than 200 on its `/metadata/`, and now a body that does not
   parse. ch.5 names them (`:836-843`).

## Changes

"After N" means that lines were added below line N.

| Change | File | Base | Now |
|---|---|---|---|
| Reason `malformed_metadata` | `src/autobook/pipeline/paperless.py` | after `:140` | `:150-151` |
| Skip and count, in the way the total does it (base `:471-474`) | `src/autobook/pipeline/paperless.py` | after `:474`, `:484` | `:495-498`, `:508` |
| Metadata read: status, strict parse, then the checksum | `src/autobook/pipeline/paperless.py` | `:532-535` | `:556-571` |
| `_not_json`, which refuses `NaN` and the infinities, and its import | `src/autobook/pipeline/paperless.py` | after `:238`, `:48` | `:254-258`, `:48` |
| Docstrings of `PaperlessError`, `SkipReason`, `bills` | `src/autobook/pipeline/paperless.py` | `:103`, `:134`, `:186` | `:103-107`, `:138-143`, `:197-201` |
| `forms_in_range`, `BillMatchReport.forms` | `src/autobook/pipeline/bill_matcher.py` | after `:494`, `:276`, after `:283`, after `:573` | `:501-518`, `:278-281`, `:289`, `:598` |
| Module docstring and `__all__` | `src/autobook/pipeline/bill_matcher.py` | `:25-26`, after `:55` | `:25-27`, `:57` |
| Linkage matches every month on one read; imports, docstring | `src/autobook/pipeline/trial.py` | `:773-775`; after `:98`, `:730-731` | `:778-781`; `:99-100`, `:732-736` |
| Fake skips a document with an empty checksum (A4); docstring | `tests/fakes/paperless.py` | after `:78`; `:4-5` | `:80-83`; `:4-6` |
| A1, A3, A4 (the row at base `:1014` and `:1026` moved to A1) | `tests/test_paperless.py` | after `:1056` | `:1056-1201` |
| A2, and the tests of `forms_in_range` and of a retyped document | `tests/test_bill_matcher.py` | after `:725` | `:734-813` |
| B1, B2 | `tests/test_bill_matcher.py` | `:190-194`, `:781-832` | `:196-202`, `:869-953` |
| A5 | `tests/test_linkage.py` | after `:244` | `:247` |
| The tests of the one read | `tests/test_linkage.py` | after `:321` | `:325-412` |
| Bill matcher section | `docs/design/architecture/05-building-block-view.md` | `:812`, `:835-836`, `:883-884`, `:893-899`, `:905-907` | `:812-813`, `:836-843`, `:890-891`, `:900-907`, `:913-918` |
| Paperless client section | `docs/design/architecture/05-building-block-view.md` | `:943`, `:970` | `:954-965`, `:992-993` |
| Linkage section | `docs/design/architecture/05-building-block-view.md` | after `:1938`, `:1940-1942`, `:1948-1952`, `:1977-1979` | `:1962-1967`, `:1969-1971`, `:1977-1981`, `:2006-2008` |
| What stops a linkage run | `docs/design/architecture/06-runtime-view.md` | after `:607` | `:608-610` |
| Linkage, *Known gaps*, and four stale line citations | `.oss-scanner/threat_model.md` | after `:480`, `:1028-1039`, `:937-939` | `:481-483`, `:1031-1049`, `:940-942` |

Why linkage reads once is explained in `iteration-v4/build-notes.md`. You approved it, and I
did not revisit it.

## What I ruled out

- **Strict parsing for every answer, not only `/metadata/`.** It is about four lines
  shorter, because `_original_checksum` could go back to `_json`. But one `NaN` total in the
  document list would then stop the whole read. Today that document is counted as
  `unparseable_total` and the other bills are read. I ran both.
- **Leaving `json.loads` as it is.** It saves `_not_json` (5 lines) and an import, but
  bodies with `NaN` or `Infinity` are then accepted, which your decision rules out.
- **Catching `PaperlessError` around the read.** It is no longer than the patch, but it also
  swallows the refused and unreachable errors, which are subclasses. 24 tests fail under it.
- **Sharing `_decode`'s status check through a new parameter.** It saves three lines in
  `_original_checksum` and changes four in two helpers that every other request uses. I kept
  the form you approved.

## Does the evidence hold?

**(a) Does the test go red without the fix? Yes.** C4-verify, run on this patch:
"C4 PASS — red without the fix (18 of 250 failed), green with it". All 18 ran and failed,
with no import error. The new cases that stay green there pin behaviour the base already
has, or are B1/B2. I proved those by mutation, below.

**(b) Does it drive production code? Yes.** The client tests run `PaperlessClient` over a
real socket against a loopback HTTP server. The matcher and linkage tests run
`read_and_match_bills`, `match_bills` and `trial.linkage`, with the in-memory fake in the
place of paperless. With good metadata, the real command gives the same report through the
live client as through the fake.

**(c) Does the fixture include the fault? Yes.** The server sends the bad body for document
3. The A1 tests check that this document is missing and counted; the A3 tests check that the
request for its metadata was the last one made. In the fake, the fault is the empty checksum
that the criterion names.

### B1, by mutation

In `_invoices`, a form is skipped if its document already has a credit-note form. This is the
mutation in the brief. Output, shortened:

```
=== the BASE's test file
26 passed in 0.06s

=== the PATCH's test file
tests/test_bill_matcher.py:901: in test_a_document_seen_under_two_checksums_joins_both_invoices
    assert outcome(pure) == expected, seed
E   AssertionError: 3
E     {'r': ('ambiguous', None, 3)} != {'r': ('ambiguous', None, 2)}
FAILED tests/test_bill_matcher.py::test_a_document_seen_under_two_checksums_joins_both_invoices
1 failed, 28 passed in 0.07s

=== seeds with a wrong result, mutated
5 forms: 11 of 20 seeds wrong: [0, 3, 5, 6, 8, 10, 11, 12, 13, 16, 17]
6 forms: 10 of 20 seeds wrong: [3, 5, 9, 12, 13, 14, 16, 17, 18, 19]
=== not mutated
5 forms: 0 of 20 seeds wrong: []
6 forms: 0 of 20 seeds wrong: []
```

Five forms is the brief's case, with the count it measured at Plan. Six is the test as it
ships, with the document that B2 adds.

### B2, by mutation

The base's test file, with only `assert_mixed_pairs_are_stable` replaced by the new one.
Output, shortened:

```
E   AssertionError: the mixed read pairs no row          (three times)
FAILED tests/test_bill_matcher.py::test_a_document_seen_under_two_checksums_joins_both_invoices
FAILED tests/test_bill_matcher.py::test_a_document_retyped_between_the_queries_never_pairs
FAILED tests/test_bill_matcher.py::test_a_copy_retyped_between_the_queries_never_pairs
3 failed, 23 passed in 0.06s
```

These are (12d), (12e) and (12f). The base's file as it is: 26 passed.

### Other mutations

Each ran against all three test files, and each was caught:

| Mutation | Failed, of 250 |
|---|---|
| The rule of attempt 4: a body that does not parse is skipped | 9 |
| Every `PaperlessError` of the metadata read is a skip | 24 |
| A status other than 200 is a skip | 11 |
| `NaN` and the infinities are accepted | 3 |
| JSON that is not an object stops the read | 2 |
| At most one document is counted | 1 |
| The document is skipped but not counted | 7 |
| Metadata is judged before the total | 2 |
| The fake returns the document with the empty checksum | 5 |
| The second query's skips replace the first's | 6 |
| The report leaves out a reason with count 0 | 2 |
| Every month reads paperless again | 2 |
| Every month is matched on all bills of the read | 2 |

### The real command, end to end

`trial.main(["linkage", …])` with the live client over the loopback server. Only the Secret
Service lookup was replaced.

| `/metadata/` answers | Base | Now |
|---|---|---|
| All good | exit 0, 19 paired | exit 0, 19 paired |
| One document: JSON without the key | exit 2, no report | exit 0, `malformed_metadata: 1` |
| One document: HTML page, status 200 | exit 2, no report | exit 2, no report |
| Every document: HTML page, status 200 | exit 2 after one metadata request | the same |
| Every document: JSON without the key | exit 2, no report | exit 0, all 24 bills skipped (point 1) |

In the second row, 20 rows pair instead of 19: the skipped bill was one of two equal ones,
so an ambiguous row found a single candidate. That is the residual you accepted at Plan.

The message on exit 2 is "paperless's answer was not understood (PaperlessError)".

## Checks

- **Full gate** (`engine/nox.sh gate`): every session passed; 2994 tests passed, and 15 were
  deselected because they need a live paperless.
- **Python 3.11, 3.12, 3.13:** the three test files pass on each (250). The gate ran 3.14.
- **Commit hooks:** I staged the patch on a clean copy of the base. No file name is on the
  forbidden list. The pinned gitleaks v8.30.1 could not be downloaded (the sandbox refuses
  github.com), so I ran the hook's two scans with the installed 8.21.2: no findings, and a
  made-up token that I planted was found. The publish commit will run the pinned version.
- **Threat-model check:** passes.
- **Not run:** the live paperless tests (`nox -s live`) and the check that the test
  environment can import every test module. Both need Docker, which I cannot reach from here.
  The only module-level import the patch adds to the test files is `dataclasses`, from the
  standard library.

Two details of the parse, both as on the base: JSON that Python's parser refuses (nested too
deeply, or an integer of more than 4,300 digits) stops the read, and a 200 answer whose body
is shorter than its stated length raises `PaperlessUnreachableError`.
