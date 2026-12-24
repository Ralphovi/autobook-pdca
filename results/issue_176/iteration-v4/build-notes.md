# Build notes: issue 176, iteration 4

Base: `main` at 272265e. `path:line` is the base, unless it says *after*: then it is the tree with this patch. The carry-forward block points at `iteration-v3/`, so I read that attempt and started from its patch.

## In short

- **The round-3 finding is right, and is fixed.** The text promised more than the code does: a document can be counted as skipped and still be matched. I reproduced it, corrected the claim everywhere it stood, and pinned the real behaviour with two tests.
- **Production behaviour is the same as in iteration 3.** In `src/`, only docstrings changed since then.
- C4 verify: 20 of 246 tests fail without the fix, none with it. Full gate: 2990 passed.
- No external dependency was missing. One commit hook could not run in the sandbox (see *Checks*).

## For you to decide at sign-off

1. **The linkage backtest reads paperless once, not once per month.** The brief does not ask for this; round 1's finding does (see *The whole change*). If paperless does not change during a run, the report is the same: I compared both versions on 2,400 random synthetic worlds and none differed. If it does change, the report now shows the state of that one read, where before each month showed its own.
2. **A skip count is per query, not per document.** If someone retypes a document between the backtest's two queries, it can be counted and still matched, or counted twice. A count that names its documents is #175.
3. **If every `/metadata/` answer is unusable, the run succeeds** and only `malformed_metadata` shows it. The brief's notes name this as a consequence of the rule confirmed at Plan. A test now pins it (after: `tests/test_paperless.py:1105`). The narrower rule, where a body that is not JSON still stops the read, would change that test and (A1).
4. **A 200 answer whose body is shorter than its stated length still stops the read**, as `PaperlessUnreachableError` (`paperless.py:621-632`). I read that as the brief's "no answer" (A3), not as malformed metadata.
5. **A single document can still stop the batch**, as the brief leaves it: a malformed row in the document list, or a non-200 answer for its `/metadata/`. ch.5 names both (after: `:836-842`).

## The round-3 finding

`skipped` adds up what each of the two queries skipped (after: `bill_matcher.py:590`). It names no document. Bills are read first, then credit notes, so both queries see a bill that is retyped to a credit note between them. With one such document, and one matching row for each kind:

| Metadata in the bill query | In the credit-note query | Skips counted | Result |
|---|---|---|---|
| valid | valid | 0 | conflict, no pair |
| malformed | valid | 1 | the credit note pairs |
| valid | malformed | 1 | the bill pairs |
| malformed | malformed | 2 | no pair |

What does hold: a document that a month lacks *because it was skipped* is always counted. The reverse does not hold.

Three statements were wrong, not only the one the finding names:

- a skipped document is "missing from every month" (the finding);
- it is "counted once": it is counted twice if both queries skip it;
- a bill retyped between the queries "becomes a conflict" (ch.5 `:897-899`, threat model `:1031-1033`, both older than this patch): not if the reader skips it in one of them.

Corrected at (all after): `bill_matcher.py:278-281`, `trial.py:732-736`, `paperless.py:138-143`; ch.5 `:903-906`, `:912-917`, `:1956-1961`, `:1971-1975`; threat model `:481-483`, `:1034-1037`, `:1041-1046`.

Pinned by (after): `tests/test_bill_matcher.py:794`, the last three rows of the table (the first is (12e)), and `tests/test_linkage.py:375`, one skip and one pair in the report.

**Why I changed the claim and not the behaviour.** To make the old claim true, the matcher would have to hold back the form that one query returned when the other skipped the same document:

```diff
 class BillQueryResult:                       # paperless.py:158; holds only counts today
+    skipped_ids: frozenset[int]
 # client (:487) and fake (tests/fakes/paperless.py:91): collect the IDs, about 4 lines each
 # read_and_match_bills, after both queries:
+    forms = [form for form in forms if form.bill.document_id not in skipped_ids]
```

That is about 12 lines, but it names the skipped documents and changes what can match. The brief rules out both ("naming the skipped documents", "any change to the match rules").

## Also changed this round

- **New test:** every `/metadata/` answer is a proxy's HTML page (after: `tests/test_paperless.py:1105`). Iteration 3 had no test that fails if the client counts at most one malformed document (mutation P1 below).
- **ch.5 on what stops a batch** said that "two things" a single document can cause do so. A timeout on its `/metadata/` is a third, so the list no longer claims to be complete. It still names the brief's two (after: `:836-842`).
- **ch.5 on a body that breaks off** now says "cut short of the length it states" (after: `:953-960`). With no stated length the client cannot tell, and the document counts as malformed.
- **The timeout case of (A3)** now gives the client 1 s against a 3 s delay (was 0.5 s against 2 s), so that a slow machine does not time out on an earlier request.
- **Line citations in the threat model** (`:937-939`): this patch moves two of them; the two for `trial.py` were already wrong on the base. All four are checked (after: `:940-942`).

## The whole change

| Change | Base | After |
|---|---|---|
| New reason `malformed_metadata` | `paperless.py:140` | `:150-151` |
| Skip and count, as the total does at `:471-474` | `paperless.py:474`, `:484` | `:493-496`, `:506` |
| Judge only the body of a 200 `/metadata/` answer; any other status, or no answer, still raises | `paperless.py:532-535` | `:554-568` |
| Refuse `NaN` and the infinities, which `json.loads` takes (round 1) | `paperless.py:48`, `:238` | `:48`, `:252-256` |
| Docstrings of `PaperlessError`, `SkipReason`, `bills` | `paperless.py:103`, `:134`, `:186` | `:103-107`, `:138-143`, `:197-199` |
| The matcher's report also holds the `forms` it read; `forms_in_range` picks a month's part (rounds 1, 2) | `bill_matcher.py:25-26`, `:276`, `:494` | `:25-27`, `:57`, `:278-289`, `:501-518`, `:598` |
| `linkage` matches every month on the read its counts come from (round 1) | `trial.py:730-731`, `:773-775` | `:99-100`, `:732-736`, `:778-781` |
| The fake skips an empty checksum, after the total | `tests/fakes/paperless.py:4-5`, `:78` | `:4-6`, `:80-83` |
| ch.5 *Bill matcher* | `:812`, `:835-836`, `:883-884`, `:893-899`, `:905-907` | `:812-813`, `:836-842`, `:889-890`, `:899-906`, `:912-917` |
| ch.5 *The paperless client* | `:943`, `:969-970` | `:953-960`, `:987` |
| ch.5 linkage backtest | `:1940-1942`, `:1948-1952`, `:1977-1979` | `:1956-1961`, `:1963-1965`, `:1971-1975`, `:2000-2002` |
| ch.6: malformed metadata is not a refusal | `:606-607` | `:608-609` |
| Threat model | `:480`, `:937-939`, `:1028-1033`, `:1037-1039` | `:481-483`, `:940-942`, `:1031-1037`, `:1041-1046` |

**Why `linkage` changed.** It read paperless once for the counts (`trial.py:759`) and again for each month (`:773`), and threw away what the monthly reads skipped. A metadata answer that failed only in a monthly read could cost a pair while the report showed 0 skips. That breaks the invariant "always counted, never dropped silently".

Tests (after):

- `tests/test_paperless.py`: (A1) `:1090`, (A3) `:1127`, (A4) `:1143`. The two `/metadata/` rows of the existing test (`:995`, `:1014`) moved to (A1).
- `tests/test_bill_matcher.py`: (A2) `:761`; (B1) in (12d) `:868`; (B2) the helper `:193` and the row "own" with document 9 in (12d), (12e) `:906` and (12f) `:937`; `forms_in_range` `:734`.
- `tests/test_linkage.py`: (A5) `:247`; one read `:348`; the range filter, which is round 2's finding, `:393`.

## Ruled out, and what it would cost

- **Catch `PaperlessError` around `_json`** (4 lines). It is the base class of "refused" and "unreachable", so it swallows both: 18 tests fail (M3). Re-raising those two first takes 7 lines, as many as the chosen code (after: `:562-568`). It would silently skip on any subclass added later, and still accept `NaN`.
- **Refuse `NaN` in `_decode` for every answer** (1 line at `:637`). It would also stop the read for lists and histories that are accepted today, which the brief does not ask for.
- **Keep the monthly reads and compare their skip counts with the first read's** (about 4 lines in `trial.py`). It guards the symptom, and is not exact: counts name no document, so "A skipped in the first read, B in the month's" looks the same as "A in both".
- **A reader that caches the first read** (about 30 lines: three methods and a range filter). It would have to invent `skipped` for a month, because the counts carry no dates.
- **Chosen: one read.** `bill_matcher.py` +28/−3 and `trial.py` +11/−5, docstrings included. It removes the cause: counts and matches come from the same answers.

## Is the test binding?

**(a) Does it fail without the fix? Yes.** The project's verifier (`engine/scripts/run-verify.sh`) reverted the production files and ran the three test files:

```
20 failed, 226 passed in 5.99s
   (host: pytest exit 1; ran 246, failed 20, setup errors 0, import/collection errors 0)
PDCA-EVIDENCE: C4 PASS — red without the fix (20 of 246 failed), green with it
```

Why they fail: 9 with the brief's abort (`PaperlessError: … not in the expected v10 shape`), 6 because the reason does not exist, 3 because the bill is admitted (`NaN`, `Infinity`, `-Infinity`), 1 on the report's table, 1 because the matcher's report has no `forms`.

25 cases are new. 19 of them fail without the fix, and so does the changed report table. The other six pass, by design, and a mutation shows that each can fail:

- the four "no answer" cases of (A3), which pin behaviour that must not change (M3);
- the two cases of the range filter: the base read each month's own range anyway (M7).

(12d), (12e) and (12f) are test-only, so M1 and M2 stand in for the revert.

**(b) Does it run production code? Yes.** (A1) and (A3) call the real `PaperlessClient` over HTTP against the loopback server. (A2) and (B1) call `read_and_match_bills` and `match_bills`. The linkage tests call `trial.linkage`. (A4) tests the fake itself, as the brief asks. (A2) and the linkage tests read through that fake.

**(c) Is the fault in the fixture? Yes.** The server answers document 3's `/metadata/` with the malformed body while the other five bills answer normally. (A2) has the malformed bill, and a row that would match it, among three good ones. In the retype tests the second query really gets a different answer from the first. (B1) shuffles the forms the mixed read returns, with the retyped document in both kinds.

## Mutations

All through `engine/nox.sh test-3.14`, on the final tree. After each one the files were restored; at the end 246 passed and the tree was equal to `patch.diff`.

**M1, for (B1):** the brief's mutation in `_invoices` (`bill_matcher.py:314-316`).

```diff
     for form in forms:
+        if any(o.kind == "credit_note" for o in forms_of.get(form.bill.document_id, ())):
+            continue
         forms_of.setdefault(form.bill.document_id, set()).add(form)
```

With this patch's `tests/test_bill_matcher.py` (shortened; it fails at the first bad seed, 3):

```
>           assert outcome(pure) == expected, seed
E           AssertionError: 3
E             {'r': ('ambiguous', None, 3)} != {'r': ('ambiguous', None, 2)}
tests/test_bill_matcher.py:901: AssertionError
FAILED tests/test_bill_matcher.py::test_a_document_seen_under_two_checksums_joins_both_invoices
1 failed, 28 passed in 0.05s
```

With the base's version of that file, whose seeds all gave the matcher the same input:

```
26 passed in 0.06s
```

A short script over the same forms counted the seeds that see the mutation:

```
6 forms, 20 distinct orders in 20 seeds; wrong under the mutation: 10 [3, 5, 9, 12, 13, 14, 16, 17, 18, 19]
```

The brief counted 11 of 20 with five forms. (B2) adds a sixth, which changes the orders.

**M2, for (B2):** the base's (12d), (12e) and (12f) with only the new `assert_mixed_pairs_are_stable` (shortened: the first line appears once per test).

```
E       AssertionError: the mixed read pairs no row
FAILED tests/test_bill_matcher.py::test_a_document_seen_under_two_checksums_joins_both_invoices
FAILED tests/test_bill_matcher.py::test_a_document_retyped_between_the_queries_never_pairs
FAILED tests/test_bill_matcher.py::test_a_copy_retyped_between_the_queries_never_pairs
3 failed, 23 passed in 0.08s
```

**The others**, against all three files:

| Mutation | Result | What fails |
|---|---|---|
| M3: catch `PaperlessError` around `_json` | 18 failed, 228 passed | 5 redirects, 6 error statuses, 4 "no answer", 3 constants |
| M4: plain `json.loads` | 3 failed, 243 passed | `nan`, `infinity`, `minus-infinity` |
| M5: every month reads paperless again (round 1) | 2 failed, 244 passed | `test_every_month_is_matched_on_the_read_the_skips_are_counted_from`, both cases |
| M7: every month sees all forms (round 2) | 2 failed, 244 passed | `test_a_copy_outside_the_months_own_range_does_not_change_its_match`, both cases |
| P1: the client counts at most one | 1 failed, 245 passed | `test_where_no_metadata_is_usable_only_the_counts_show_it` |
| P2: left out but not counted | 12 failed, 234 passed | all 11 cases of (A1), and the test of P1 |
| P6: metadata judged before the total | 2 failed, 244 passed | the test of P1, and `test_bill_query_returns_the_planted_records_from_both_pages` |
| P8: the second query's skips replace the first's | 6 failed, 240 passed | among them (A2) and both retype tests |

**One read against monthly reads.** A throwaway script, not in the patch, ran the base's `trial.py` (loaded from git, on the patched matcher and fake) and the patched one on the same random synthetic worlds: copies, credit notes, unusable totals, about 12% malformed metadata. As a control it also ran the patched version without the range filter.

| Worlds | Pairs | Malformed skips | Reports that differ | Control: reports that differ |
|---|---|---|---|---|
| 1,200 sparse | 711 | 954 | 0 | 133 |
| 1,200 dense | 2,987 | 3,102 | 0 | 593 |

## Checks

- **Gate** (`engine/nox.sh gate`): every session passed (format, lint, types, tests, typos, licences, docs); 2990 passed, 15 deselected. The three test files also pass on Python 3.11, 3.12 and 3.13.
- **Commit hooks** (`.pre-commit-config.yaml`): the patch touches none of the files the filename hook forbids. **The pinned gitleaks v8.30.1 did not run**, because the sandbox refuses github.com. I ran the hook's two checks with the installed gitleaks 8.21.2 instead: no leaks. The pinned hook runs when you commit.
- **Not run:** `C4-testenv-collect` and the `live_paperless` tests, which need Docker. The patch adds no dependency.
- The verifier ran with `PDCA_PIP=false` and its dependency stamp copied to my output directory, because the instance root is read-only to me.
- Nothing was committed or pushed.
