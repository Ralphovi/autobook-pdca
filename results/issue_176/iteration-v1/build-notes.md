# Build notes — issue 176, skip-malformed-paperless-metadata

Base: `origin/main` 272265e. `path:line` below is on that base unless marked "after".

## What changed, and why

### Reader — `src/autobook/pipeline/paperless.py`
- `:133-140` (after `:137-151`): new `SkipReason.MALFORMED_METADATA = "malformed_metadata"`,
  docstring widened.
- `:472-485` (after `:485-501`): the checksum is read before the `Bill` is built. None is
  counted and skipped, the same way as the total at `:471-474`. The total is still judged
  first, so a document is counted once.
- `:532-535` (after `:549-562`): `_original_checksum` returns `str | None`. It calls `_get`,
  raises `PaperlessRefusedError` for non-200 itself, and judges only the body of a 200.
  `_get` raises `PaperlessUnreachableError` as before. It suppresses the same
  `_SHAPE_ERRORS` as `_shaped`, so non-JSON, non-UTF-8, too deeply nested and wrong-shaped
  bodies are all one case. Nothing is kept or chained from the body.
- `:102-103` and `:184-187`: docstrings of `PaperlessError` and `PaperlessReader.bills`. The
  brief names `SkipReason` and `bills`; I also touched `PaperlessError` because "raised when
  an answer cannot be understood" was no longer true.

No change to `bill_matcher.py` (`:566` already sums the skips of both queries) or to
`trial.py` (`:842-844` already lists every `SkipReason`; `report_version` stays 1).

### Alternatives ruled out
- Wrap the existing `_json` call in `except PaperlessError: return None`. This swallows
  refused and unreachable, which are subclasses. Proven by mutation M3 below: 15 tests red.
- The same wrapper with `except (PaperlessRefusedError, PaperlessUnreachableError): raise`
  first. It is about the same size (6 lines) and works today. It is a deny-list, so any
  later `PaperlessError` subclass raised through `_json` would be skipped silently. The
  chosen form names what is skipped: the body of a 200.
- Skipping in `read_and_match_bills`: other callers of `bills()` would not get it, and the
  matcher cannot tell which document raised.

### Fake — `tests/fakes/paperless.py`
`:76-88` (after `:80-83`): an empty `original_checksum` is skipped after the total check. The
reason is reached by value, `SkipReason("malformed_metadata")`. Docstring `:3-6` says so.

### Docs
- ch.5 `:835-836`: the absolute "no document aborts the batch" is replaced, and the two
  single-document cases that still stop the batch are named.
- ch.5 `:892-894` and threat model `:1027-1029`: "malformed `/metadata/` answer" added to
  the reasons a linked copy can be missing from a read. The brief did not list these; the
  list was incomplete without it.
- ch.5 `:905-907` and threat model `:1037-1039`: the "bill the reader skips" gap.
- ch.5 `:941-943`: the new skip, what still raises, and that an all-malformed answer now
  succeeds with only the count showing it.
- ch.5 `:969-970`: the `PaperlessError` sentence.
- ch.6 `:606-607`: one sentence added after it.

### Tests
- `tests/test_paperless.py`: A1 (8 bodies; the six the brief lists, plus non-UTF-8 and too
  deeply nested), A3 (no answer on one document's `/metadata/` only: closed, not HTTP, 200
  that breaks off, timeout; the existing all-requests test fails on the first request and
  never reaches metadata), A4 (the fake). Removed the `answer-metadata` and
  `document-metadata` rows at `:995` and `:1014` with their ids, as the brief says.
  `test_an_error_status_is_refused_and_named` is unchanged.
- `tests/test_linkage.py:239-245`: `"malformed_metadata": 0` (A5).
- `tests/test_bill_matcher.py`: A2 new test; B2 in the helper at `:187-194` and a row "own"
  with document 9 in (12d), (12e), (12f) (`:780-833`). The expected bill-ID lists gain 9;
  the outcomes of the existing rows are unchanged.
  - **(12d) judgement call:** I *replaced* the 20-seed `read_two_states` shuffle loop
    (`:797-803`) with the `match_bills` loop. It gave the matcher the same input 20 times,
    so nothing is lost. The brief says "also gives", which I read as "besides the mixed
    read", still there at `:793`. If you meant keep the loop too, it is 6 lines to restore.

The shared synthetic world is unchanged, so the contract counts are unchanged.

## Before declaring done

**(a) Genuine red?** Yes. `engine/scripts/run-verify.sh` with `PDCA_BUNDLE` set to my output
directory:

```
== C4 green leg ... 235 passed
== C4 red leg: bundle test(s) with the production change reverted
11 failed, 224 passed   (ran 235, setup errors 0, import/collection errors 0)
PDCA-EVIDENCE: C4 PASS — red without the fix (11 of 235 failed), green with it
```
The 11: the A2 test, the linkage report, the 8 A1 cases and the A4 fake test.

**(b) Production path?** A1 and A3 drive the real `PaperlessClient` over loopback HTTP. A2
drives the production `read_and_match_bills` over the fake; A5 the production
`trial.linkage`. A4 tests the fake itself, which is what the brief asks, so it is a
test of the stand-in's contract and not of the client.

**(c) Fixture includes the fault?** Yes. The malformed body is served for document 3 among
the other five bills; A2 and A4 include the empty-checksum document in the input.

The A3, B1 and B2 checks cannot go red from a production revert, so I mutated instead,
with the same runner. A mutated tree fails in the green leg. The tree was restored after
each and checked with `cmp`.

**M1 (B1), the mutation from Plan** in `_invoices` (`bill_matcher.py:314`): skip a form
whose document already has a `credit_note` form.
```
new tests:      FAILED test_a_document_seen_under_two_checksums_joins_both_invoices  (seed 3)
                1 failed, 234 passed
original file:  234 passed      <- the old (12d) does not see it
```

**M2 (B2):** original (12d)–(12f) fixtures with only the new helper.
```
AssertionError: the mixed read pairs no row   (x3)
FAILED ...test_a_document_seen_under_two_checksums_joins_both_invoices
FAILED ...test_a_document_retyped_between_the_queries_never_pairs
FAILED ...test_a_copy_retyped_between_the_queries_never_pairs
3 failed, 231 passed
```

**M3 (A3):** `_original_checksum` catching the base `PaperlessError` around `_json`.
```
FAILED test_a_redirect_to_another_origin_is_not_followed[/metadata/-301..308]   (5)
FAILED test_an_error_status_is_refused_and_named[/metadata/-400..503]           (6)
FAILED test_no_answer_for_one_document_s_metadata_stops_the_read[all four]      (4)
15 failed, 220 passed
```

## Gate
`engine/nox.sh gate`: success. fmt, lint, mypy (81 files), test-3.14 (2979 passed, 15
deselected live tests), licences, typos, docs all ran. Python 3.11–3.13 were not run (CI's
matrix does). The `live_paperless` tests were not run; none of the changed tests is one.
gitleaks over the changed files: clean.

**Runner note (instance, not the patch):** `run-verify.sh` first stopped before any test,
because `lib/sync_deps.py:44` writes its lock into the instance `.venv`, which is read-only
to Do. I used the script's own `PDCA_DEPS_STAMP` override with a copy of the stamp in
`$TMPDIR`, and `PDCA_PIP=false` so it could not install anything. The patch changes no
dependency.

## For sign-off
- A 200 `/metadata/` answer whose body **breaks off** still raises
  `PaperlessUnreachableError` (existing `_get` behaviour). I read it as "no answer" (A3),
  not as an "unusable 200 body". It is tested (`breaks-off`) and documented. It could be
  caused by one document; if you count it as malformed, `_get` would need to change.
- A skipped document can hide a competing candidate, so another bill can link. You
  confirmed this at Plan; it is documented with the existing gap.
- If every `/metadata/` answer is unusable, the run now succeeds with every bill skipped.
  Documented in ch.5.
