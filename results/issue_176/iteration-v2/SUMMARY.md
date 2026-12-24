# Result — issue 176 / skip-malformed-paperless-metadata

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: (1) One paperless document whose `/metadata/` answer is malformed aborts the whole bill-matching batch. `PaperlessClient.bills` (`src/autobook/pipeline/paperless.py:440-487`) reads each bill's checksum through `_original_checksum` (`:532-535`). A body that is not JSON (`_decode`, `:634-637`) or has no usable `original_checksum` (`_str_at`) raises `PaperlessError`. `read_and_match_bills` (`src/autobook/pipeline/bill_matcher.py:531-574`) passes it on, so no row of the batch is matched. A document with an unusable *total* is already skipped and counted (`paperless.py:471-474`). ch.5 also says "no document aborts the batch" (`docs/design/architecture/05-building-block-view.md:835-836`), which is false today. (2) Two order and stability checks in `tests/test_bill_matcher.py` prove nothing. In (12d), the seeded loop (`:797-803`) shuffles documents that `FakePaperless.bills` sorts by ID again (`tests/fakes/paperless.py:69`), so all 20 seeds give the matcher the same input. `assert_mixed_pairs_are_stable` (`:187-194`) loops over paired rows only, and the mixed reads of (12d), (12e) and (12f) pair none (`:796`, `:817`, `:833`), so it asserts nothing there.
- Success criterion: All in `tests/`, on synthetic data.
  - (A1) `tests/test_paperless.py`, live client over the `Loopback` server: when exactly one bill's `/metadata/` answers HTTP 200 with a malformed body, `bills()` returns every other bill unchanged, leaves that document out, and counts it once in `skipped` under a new reason whose value is `malformed_metadata`. Parametrised over: not JSON; a JSON array; `original_checksum` missing, `null`, `""` and a number. Nothing raised, logged or counted contains anything paperless sent.
  - (A2) `read_and_match_bills` over a reader with one such document returns the same matches for the rows of the other bills as without that document, and its `skipped` holds `malformed_metadata: 1`. If both queries skip one, the counts add up to 2.
  - (A3) What is not one document's malformed metadata still stops the read. A non-200 status on `/metadata/` raises `PaperlessRefusedError` (`test_an_error_status_is_refused_and_named`, `:827-852`, stays unchanged), no HTTP answer raises `PaperlessUnreachableError`, and a malformed document *list*, name lookup or history answer raises `PaperlessError`. The first two are subclasses of `PaperlessError` (`paperless.py:106-110`), so catching the base class alone would swallow them.
  - (A4) The in-memory fake does the same. Its malformed case is a `SyntheticDocument` whose `original_checksum` is `""` (`tests/fakes/paperless_world.py:42`; `FakePaperless.bills` copies it through unchecked today, `tests/fakes/paperless.py:88`). Pinned by a direct test on `FakePaperless` in `tests/test_paperless.py`, because `assert_reader_contract` passes without it: that document is absent from `bills`, `skipped == {malformed_metadata: 1}`, and the other bills are unchanged. A document whose total is also unusable is counted once, under the total's reason, as in the client. (A2) uses this case.
  - (A5) The linkage report's `documents.skipped` lists `malformed_metadata` (0 when there is none). `report_version` stays 1: a reason with its count is added and nothing changes meaning.
  - (B1) (12d) also gives `match_bills` its mixed forms directly, in a different order per seed: the bill forms of `state_1` plus the credit-note form of `state_2`, five forms before any that (B2) adds. Every order gives row `r` the outcome `("ambiguous", None, 2)`, with 2 duplicates dropped and 1 conflict.
  - (B2) `assert_mixed_pairs_are_stable` fails when the mixed read has no paired row, and each of (12d), (12e) and (12f) has at least one row that pairs in the mixed read and in both stable reads. Add that row and its own document to each case; the outcomes of the existing rows do not change.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: (1) Skip and count a document whose metadata answer is malformed, in the reader, so that every caller of `bills()` gets it. (2) Make the two vacuous checks of (12d)–(12f) real. Update the text this makes wrong: `docs/design/architecture/06-runtime-view.md:606-607` ("an answer not understood" no longer includes one document's metadata); ch.5 `:835-836`, where "no document aborts the batch" must not stay as an absolute claim (say that an unusable total or malformed metadata skips that document, and name the two single-document cases of the invariant that still stop the batch), `:905-907`, `:936-943` and the `PaperlessError` sentence at `:969-970`; `.oss-scanner/threat_model.md:1037-1039` (the "bill the reader skips" gap now also covers malformed metadata); the docstrings of `SkipReason` and `bills`. Existing tests that must change, and no others: the two `/metadata/` rows (`answer-metadata`, `document-metadata`) of `test_an_answer_that_is_not_v10_chains_to_nothing` (`tests/test_paperless.py:995`, `:1014`), which pin today's abort, move to (A1); the expected `skipped` table at `tests/test_linkage.py:239-245` gains the new key; contract-world counts change only if Do adds a malformed document to the shared world. (B1) and (B2) edit (12d)–(12f) as stated. A prototype at Plan broke exactly the first three. / out of scope: naming the skipped documents or closing any other *Known gap* of the matcher (#175); a malformed row in the document *list*, which still raises because it cannot be checked against the query; a non-200 answer for one document's `/metadata/`, which still raises (A3); any retry; any change to the match rules.

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: likely-fix
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (17 of 241 failed), green with it
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — security-relevant paths touched and the threat model updated: src/autobook/pipeline/bill_matcher.py src/autobook/pipelin
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Issue #176 isolates and counts malformed Paperless bill metadata and makes the matcher’s order and mixed-read stability tests exercise real cases.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines which HTTP 200 bodies cost one document, which failures still abort the read, and which matcher outcomes must be preserved (`brief.md:9`, `brief.md:18`, `tests/test_paperless.py:1081`). |
| C2 Reproduction (red pre-fix) | PASS | With production stashed and the patch’s tests retained, six of 69 local tests failed. The frozen HTTP run records 17 test failures and zero setup or collection errors (`gate-logs/C4-verify.log:17`, `gate-logs/C4-verify.log:985`). |
| C3 Change | NEEDS-HUMAN | Approve the single-survey policy for the version 1 linkage report — removing a valid bill after the survey yielded six January pairs and one ambiguity with the patch, compared with seven pairs and zero ambiguities under monthly reads. Both recorded zero metadata skips (`src/autobook/pipeline/trial.py:762`, `src/autobook/pipeline/trial.py:775`, `src/autobook/pipeline/trial.py:822`). |
| C4 Verification (red→green) | PASS | The local subset went from six failures to 69 passes. The frozen logs show 241 focused passes, 2,985 CI passes, and 2,997 container-collected tests (`gate-logs/C4-verify.log:15`, `gate-logs/C4-ci.log:114`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | PASS | The skip is confined to the body of a completed HTTP 200, and both changing-metadata regression cases failed when I restored monthly reads with the parser fix retained (`src/autobook/pipeline/paperless.py:562`, `tests/test_linkage.py:343`). |
| T1 Structure | PASS | The reader owns the document-level failure, and monthly matching shares the normal reader’s inclusive date bounds. The boundary test checks that a copy one day outside the range cannot introduce a conflict (`src/autobook/pipeline/paperless.py:489`, `src/autobook/pipeline/bill_matcher.py:499`, `tests/test_bill_matcher.py:728`). |
| T2 Shape | PASS | The threat model records the skipped-competitor risk and its changed source references resolve to the client, origin check, and linkage CLI (`.oss-scanner/threat_model.md:938`, `.oss-scanner/threat_model.md:1039`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | The changing-reader probe used two bill and credit-note queries where the monthly implementation used ten. The report retains aggregate skip counts, and non-200 metadata responses still abort the read (`tests/test_linkage.py:367`, `src/autobook/pipeline/trial.py:845`, `tests/test_paperless.py:847`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution gate performs its substantive audit at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm the merged and closed PR search covers the expanded linkage scope — the brief records a path search for the reader, matcher and fake, and the supplied single-commit history cannot corroborate the search for `trial.py` or `test_linkage.py` (`brief.md:29`, `src/autobook/pipeline/trial.py:775`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Accept count-only reporting when every metadata body is malformed — the synthetic probe returned zero eligible bills and six metadata skips, and a single skipped competitor can turn ambiguity into a pair (`docs/design/architecture/05-building-block-view.md:911`, `docs/design/architecture/05-building-block-view.md:950`, `tests/test_linkage.py:360`). |

The reviewer sandbox denied loopback sockets and access to the Docker daemon. The complete HTTP and container results come from the frozen gate logs. I independently exercised all 11 malformed bodies with mocked HTTP responses at `_get`. Before the fix, eight raised `PaperlessError` and three admitted the affected document. After the fix, all 11 omitted and counted that document, and HTTP 404 still raised `PaperlessRefusedError`. Local collection found 2,997 items with Fava unavailable. The changed Python files passed Ruff 0.15.0, and the docs checks, typos, and 52 licence-checker tests passed locally. The frozen CI log records the pinned formatting, lint, type, and installed-dependency licence checks (`gate-logs/C4-ci.log:13`, `gate-logs/C4-ci.log:24`, `gate-logs/C4-ci.log:116`).

The order-dependent mutation failed at seed 3. The current matcher preserved the expected outcome and counts in all 720 permutations of the six forms. The mixed-pair assertion rejected both an empty set of pairs and a changed document ID (`tests/test_bill_matcher.py:187`, `tests/test_bill_matcher.py:845`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 176, iteration 2

**Result:** I could not refute the production fix. I found one gap in its tests: the per-month filter that this diff adds to the linkage backtest can be removed and every test stays green.

## Finding

- NEEDS-HUMAN [impl] — **No test fails when `linkage` stops limiting each month to its own bills.** `src/autobook/pipeline/trial.py:779` passes `forms_in_range(month_rows, survey.forms, config=config)` to the matcher. I replaced it with plain `survey.forms`, and all 241 tests in the three test files still passed.
  - **The filter changes results.** Take a January row of 4290.17 with bill 1 (`created` 2025-01-05), and an April row that widens the read. Bill 2 is a copy with the same checksum and total, `created` 2025-04-05. With the filter, January's row pairs, as it did before this patch. Without it, the two copies conflict and the row is `ambiguous`. Over 250 random corpora, removing the filter changed 31 reports.
  - **What is uncovered.** `tests/test_bill_matcher.py:728` tests `forms_in_range` alone, not that `linkage` calls it. The documents in `tests/test_linkage.py` have no copy of a bill dated outside its month's range. So nothing pins the sentence at `docs/design/architecture/05-building-block-view.md:1956` ("each month sees the bills its own read would ask for").
  - **Fix.** Add the case above to `tests/test_linkage.py` and assert that January's row is `paired`.

## Attempted and not refuted

- **Red→green evidence.** I re-ran the patched tests on a scratch copy: 241 passed. I did not re-run the red side as a whole. `gate-logs/C4-verify.log` shows 17 of 241 failing without the fix, with no collection errors. The live-client tests use the real `PaperlessClient` over HTTP (`tests/test_paperless.py`), not a copy of its logic.
- **A skip missing from the report (carried over from iteration 1).** With only `trial.py` put back to one read per month, both cases of `tests/test_linkage.py:343` fail. They catch that defect itself, not just the missing `SkipReason`.
- **The change from monthly reads to one read.** Old and new `linkage` gave identical reports on 250 random corpora with copies, credit notes and unusable totals, leaving out the new `malformed_metadata` key.
- **`NaN` and the infinities (carried over from iteration 1).** Removing `parse_constant=_not_json` (`src/autobook/pipeline/paperless.py:566`) fails exactly the three tests for them.
- **Swallowed batch errors (A3).** Removing the status check in `_original_checksum` fails 11 tests. A closed connection, a non-HTTP answer, a body that breaks off and a timeout all still raise `PaperlessUnreachableError`.
- **The test-only checks (B1, B2).** The brief's mutation in `_invoices` now fails the (12d) test. `assert_mixed_pairs_are_stable` requires a pair, and (12d), (12e) and (12f) each have one.
- **Threat-model citations (carried over from iteration 1).** `.oss-scanner/threat_model.md:939-941` now points at the right lines in `paperless.py` and `trial.py`.

## Noted, no action asked

- A checksum that is a non-empty placeholder (`" "`, `"n/a"`) still counts as usable. Two different bills that share one, and agree on total, date and correspondent, are merged and can link. The base does the same and the brief does not list this case, so it is not a defect of this diff.

<!-- pdca:leaf-complete -->

### Advisory — security-review

Attacker-reachable inputs this diff touches: paperless-ngx metadata (threat model, *Where untrusted input enters*, item 6), namely the HTTP 200 body of `/api/documents/{id}/metadata/`, and the `created` date, type, total and checksum of the documents the linkage backtest now matches from one read.

**No security finding.** Nothing here needs a rebuild or a human decision on security grounds.

What I checked:

- **Metadata body** (`src/autobook/pipeline/paperless.py:554-567`). I fed `_original_checksum` a stubbed 200 answer. `NaN` beside a valid checksum, a 5000-digit integer, a cut-off body, an empty body and a duplicate key ending in `""` were all skipped. None raised. Deep nesting and non-UTF-8 bytes are in the patch's tests, which C4 reports green.
- **Failures that must still stop the read** (`src/autobook/pipeline/paperless.py:560-562`). A status other than 200 raises `PaperlessRefusedError`, and `_get` keeps raising for no answer. Both sit outside the `suppress`, so the skip cannot swallow them. The existing status test (`tests/test_paperless.py:828`) and the new no-answer test cover this.
- **Privacy.** The skip path logs nothing and raises nothing, and only an enum count leaves it. The new test checks the result and the log against the forbidden strings. The new `BillMatchReport.forms` field (`src/autobook/pipeline/bill_matcher.py:287`) has one consumer in `src/`, `trial.linkage`, which does not write it to the report.
- **One read for all months** (`src/autobook/pipeline/trial.py:762`, `:777-782`). This closes the iteration-1 case where a document skipped only in a later read was not counted. I compared `forms_in_range` on a whole-batch read with a separate read for part of the batch, over 3000 random synthetic batches against the fake: no difference in matches, bills, conflicts or duplicate counts.
- **Threat model text.** The line numbers it now cites (`paperless.py:437`, `:344`; `trial.py:970`, `:1393`) match the source.

Notes, not findings:

- A skipped bill can hide a competing candidate, so another bill can link. The threat model lists this under *Known gaps* (High once #41 writes links; today only report counts can be skewed). The patch adds malformed metadata as one more way to reach it. The brief records that the human confirmed this at Plan, and #175 tracks it.
- If every `/metadata/` request gets a 200 that is not the expected JSON, the run succeeds with every bill skipped, and only the count shows it. This is documented in ch.5 and was also raised in the brief's sign-off notes.
- By `http.client` behaviour (I did not reproduce it), a 200 body with neither `Content-Length` nor chunking that is cut short reads as complete. It would be counted as `malformed_metadata`, not raised as unreachable. It is still counted, and no wrong checksum can come from a truncated JSON object.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C3 Change — Approve the single-survey policy for the version 1 linkage report — removing a valid bill after the survey yielded six January pairs and one ambiguity with the patch, compared with seven pairs and zero ambiguities under monthly reads. Both recorded zero metadata skips (`src/autobook/pipeline/trial.py:762`, `src/autobook/pipeline/trial.py:775`, `src/autobook/pipeline/trial.py:822`).
- [ ] T5 Judgment — Confirm the merged and closed PR search covers the expanded linkage scope — the brief records a path search for the reader, matcher and fake, and the supplied single-commit history cannot corroborate the search for `trial.py` or `test_linkage.py` (`brief.md:29`, `src/autobook/pipeline/trial.py:775`).
- [ ] Validation — fitness-to-purpose — Accept count-only reporting when every metadata body is malformed — the synthetic probe returned zero eligible bills and six metadata skips, and a single skipped competitor can turn ambiguity into a pair (`docs/design/architecture/05-building-block-view.md:911`, `docs/design/architecture/05-building-block-view.md:950`, `tests/test_linkage.py:360`).
- [ ] **No test fails when `linkage` stops limiting each month to its own bills.** `src/autobook/pipeline/trial.py:779` passes `forms_in_range(month_rows, survey.forms, config=config)` to the matcher. I replaced it with plain `survey.forms`, and all 241 tests in the three test files still passed.
- [ ] **A4 can pass without being done.** A4 says the fake "skips such a document under the same reason, so the fake and the client still agree on `assert_reader_contract`". The contract compares `skipped` only for the shared world (`tests/fakes/paperless_contract.py:77`). Scope makes adding a malformed document to that world optional ("only if Do adds a malformed document"). So an unchanged fake passes the contract. The brief also never says what "such a document" is in the fake: `SyntheticDocument` has only `original_checksum: str`, defaulting to `"0"*64` (`tests/fakes/paperless_world.py:42`), and `FakePaperless.bills` copies it through unchecked (`tests/fakes/paperless.py:88`). Revise A4 to say that an empty `original_checksum` is the fake's malformed case, and to require a direct red→green assertion (that document is absent and `skipped == {malformed_metadata: 1}`), or require the document in the shared world. A2 depends on this fake behaviour too. The "reach the reason by value, never at import time" rule should also cover `tests/fakes/*`, which the tests import.
- [ ] **The invariant claims more than the fix delivers, and Do is told to keep a sentence that stays false.** The invariant says "One document's bad data costs that document only. It never costs the batch". The brief keeps two per-document aborts: a malformed row in the document *list* (Scope, out of scope), and any non-200 on one document's `/metadata/` (A3), for example a 404 for a document deleted between the list and the metadata request, or a 403/500 for that one document. Defect (1) cites ch.5 `:835-836` "no document aborts the batch" as false today. It stays false after the fix, but Scope only says to "update" it, without saying to what. Narrow the invariant to "a 200 `/metadata/` answer that is malformed", and have ch.5 name the two remaining per-document aborts instead of the absolute claim.
- [ ] **A1 and the invariant conflict on a non-JSON body.** The invariant says "an answer that is not the API's" still stops the read, "because continuing would report 'no bill' for bills that exist". A1 requires a 200 body that is not JSON, or a JSON array, to be skipped. An HTML login or error page from a proxy on `/metadata/` is exactly an answer that is not the API's. If it hits every document, every bill is skipped and the run succeeds. Today it raises through `_shaped("answer", json.loads, body)` (`paperless.py:637`). The issue asks only for "malformed metadata, such as a missing `original_checksum`". The sign-off note covers a changed metadata *format*, and nothing shows the human weighed the non-JSON case. Either limit the skip to a parsed JSON answer with no usable `original_checksum`, so that non-JSON still raises and the `answer-metadata` row of the existing test stays, or keep A1 and reword the invariant to say that any 200 answer on `/metadata/`, JSON or not, counts as that one document's.
- [ ] T5 Judgment — Confirm the closed or rejected work has no overlapping fix — the brief records the affected-path search and lists four merged PRs, and the single-commit review snapshot cannot corroborate the closed history (`brief.md:29`).
- [ ] **A skip that costs a pair can be reported as 0, so "always counted, never dropped silently" fails in the one production caller.** `linkage` reads paperless once as a survey (`src/autobook/pipeline/trial.py:759`) and again for each month (`:773`). Pairs come from the monthly reads, but `documents.skipped` comes from the survey alone (`:843`); `batch.skipped` is discarded.

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass; passed: C4-ci (./engine/nox.sh gate), C4-verify (./engine/scripts/run-verify.sh), C4-testenv-collect (./engine/scripts/check-testenv-collect.sh).
- Unproven / needs manual run: T4-contribution (deferred); and anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: iterated-to-Do
- Iteration delta (if iterating): Auto-iterate (round 2): rebuilding for the implementation-level findings — **No test fails when `linkage` stops limiting each month to its own bills.** `src/autobook/pipeline/trial.py:779` passes `forms_in_range(month_rows, survey.forms, config=config)` to the matcher. I replaced it with plain `survey.forms`, and all 241 tests in the three test files still passed.. Deferred, not addressed here: 5 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-22

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 3 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
