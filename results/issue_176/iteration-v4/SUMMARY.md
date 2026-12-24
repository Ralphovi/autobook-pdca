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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (20 of 246 failed), green with it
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

Issue #176 keeps malformed Paperless bill metadata from aborting matching, counts skipped responses in the linkage report, and makes the matcher’s order and stability tests exercise real cases.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines which complete HTTP 200 responses cost one document, which failures still abort the read, and which report and test outcomes demonstrate the difference (`brief.md:9`, `brief.md:18`, `src/autobook/pipeline/paperless.py:554`). |
| C2 Reproduction (red pre-fix) | PASS | With pre-fix production code, a malformed metadata body aborts the real loopback read with `PaperlessError` (`gate-logs/C4-verify.log:581`, `gate-logs/C4-verify.log:632`). The independent matcher, linkage and fake subset had 8 test failures and no collection errors (`tests/test_bill_matcher.py:761`, `tests/test_linkage.py:347`, `tests/test_paperless.py:1143`). |
| C3 Change | NEEDS-HUMAN | Confirm that one read for all months is in scope for the version 1 linkage report — it keeps skips and matches consistent, but later changes in Paperless no longer affect later months in the same run (`src/autobook/pipeline/trial.py:764`, `src/autobook/pipeline/trial.py:779`, `src/autobook/pipeline/trial.py:824`, `tests/test_linkage.py:365`). |
| C4 Verification (red→green) | PASS | The independent subset went from 8 failures to 73 passes. The frozen logs show 20 failures to 246 passes for the complete bundle, 2,990 CI tests passing, and 3,002 tests collected in the test image (`gate-logs/C4-verify.log:1210`, `gate-logs/C4-verify.log:15`, `gate-logs/C4-ci.log:114`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | PASS | The recovery is confined to decoding and validating a complete metadata response after the HTTP check, and every skip that affects matching contributes to the same report. The synthetic changing-reader cases verify both directions of a metadata change (`src/autobook/pipeline/paperless.py:562`, `src/autobook/pipeline/paperless.py:493`, `src/autobook/pipeline/trial.py:848`, `tests/test_linkage.py:347`). |
| T1 Structure | PASS | The reader owns response validation and counts, while the pure matcher still groups invoices and each month uses the same inclusive date window as a standalone read (`src/autobook/pipeline/paperless.py:481`, `src/autobook/pipeline/bill_matcher.py:484`, `src/autobook/pipeline/bill_matcher.py:501`, `src/autobook/pipeline/bill_matcher.py:519`). |
| T2 Shape | PASS | The count fits the existing report field without exposing skipped document details. The threat model covers retyping between queries, and its updated client and origin citations resolve (`src/autobook/pipeline/trial.py:847`, `.oss-scanner/threat_model.md:939`, `.oss-scanner/threat_model.md:1041`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | Non-200 and missing or truncated HTTP responses still stop the read, and bypassing the monthly date filter makes both regression cases change from paired to ambiguous (`src/autobook/pipeline/paperless.py:654`, `tests/test_paperless.py:830`, `tests/test_paperless.py:1127`, `tests/test_linkage.py:392`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution gate deferred its substantive audit to the mandatory publish rerun (`check-gates.json:104`, `gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm the merged and closed prior-art search covered the added linkage and documentation paths — the brief records file-path searches for the reader, matcher and fake and names linkage PR #149, while the target’s single base commit cannot establish the remaining searches (`brief.md:29`, `src/autobook/pipeline/trial.py:764`, `docs/design/architecture/05-building-block-view.md:1956`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether a successful report with every bill counted as `malformed_metadata` is suitable for the linkage backtest — a service-wide malformed HTTP 200 response can suppress pairing across the corpus while the report still succeeds (`tests/test_paperless.py:1105`, `docs/design/architecture/05-building-block-view.md:954`). |

The independent red leg used production source from the stashed pre-fix target and kept the patched tests and fake. The restored target matches `patch.diff` byte for byte. Local collection found 3,002 tests with the optional Fava module skipped. The docs and spelling checks, changed-file formatting, and `git diff --check` passed. The sandbox denied loopback sockets and Docker, so the real HTTP and container results come from the frozen logs. The pinned Ruff and mypy results also come from the CI log (`gate-logs/C4-ci.log:12`, `gate-logs/C4-ci.log:24`).

The matcher test exercised 20 distinct form orders. The order-dependent mutation failed at seed 3, and removing the mixed pair tripped the stability assertion in all three cases. Bypassing the monthly date filter failed both linkage cases (`tests/test_bill_matcher.py:193`, `tests/test_bill_matcher.py:869`, `tests/test_linkage.py:392`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 176, round 4

**Result: I tried to refute the fix and could not.** No implementation defect found. One scope question for the human.

I ran the three bundle test files in a scratch copy of the target: 246 passed. I did not re-run the red leg on the reverted source; for that I read `gate-logs/C4-verify.log`. Instead I broke the fix one place at a time (below).

## For the human

- NEEDS-HUMAN [human] — **The patch changes how the linkage backtest reads paperless, which the brief does not ask for.** `src/autobook/pipeline/trial.py:764` and `:779-784` now read the bills once and match every month on that read, instead of one read per month plus a survey. That adds a public function (`forms_in_range`, `src/autobook/pipeline/bill_matcher.py:501`), a public field (`BillMatchReport.forms`, `:289`) and a rewritten method section (`docs/design/architecture/05-building-block-view.md:1956`). The brief's *Scope* names the reader, the two test checks and the listed texts only. The change came from an auto-iterated round-1 finding, and the brief records no human approval of it. It does close a real gap: without it, a document skipped only in a later month's read is not counted. I found no fault in it: the old and new `linkage` gave identical reports on 400 random synthetic worlds with a paperless that does not change (168 pairs, 60 ambiguous rows, 354 metadata skips). Decide whether it belongs in this PR or in its own.

## What I attacked, without success

- **Bodies that could slip through or abort the batch** (`src/autobook/pipeline/paperless.py:554-568`). An empty body, `null`, a bare string, a boolean checksum, a raw control character and a 5000-digit integer each skip that document only. JSON with a BOM or in UTF-16 is read correctly. A checksum of `" "` is accepted, but the `_str` rule is unchanged and the brief lists only `""`, so this is not a finding.
- **Errors that must still stop the read (A3).** Three mutations each turned tests red: every non-200 status skips, only a 404 skips, and `PaperlessUnreachableError` is swallowed. The last is caught by `tests/test_paperless.py:1127`, the others by the unchanged status test.
- **Skip counts.** Counting only the bill query, reading metadata before judging the total, and removing the `NaN` rule (`paperless.py:566`) each turned tests red. So did removing the skip from the fake.
- **The findings of rounds 1 and 2.** Reading once per month again fails `tests/test_linkage.py:348`. Passing all forms to every month fails `tests/test_linkage.py:393`. Making either end of the range exclusive fails `tests/test_bill_matcher.py:734`.
- **The finding of round 3.** The texts now say that a counted document can still be matched, and tests pin it in both the matcher and the report. I found no remaining claim to the contrary in the changed texts.
- **(B1) and (B2), which the red leg cannot prove.** The brief's own mutation (skip a form whose document already has a credit-note form) now fails `tests/test_bill_matcher.py:868`. With the added row left unpaired, the guard at `:193` fails all three cases with "the mixed read pairs no row".
- **Threat-model citations.** `paperless.py:437`, `:344`, `trial.py:972` and `:1395` all point at the right lines.

## Limit of the gate evidence

- **"Red without the fix (20 of 246 failed)" proves less than it sounds, but the conclusion holds.** Some reds come from a name that does not exist before the fix, not from wrong behaviour. For example, `tests/test_bill_matcher.py:734` fails on the missing `forms` attribute. `tests/test_linkage.py:393` is not among the 20: it guards the new single read and passes on the old code. The mutations above cover both.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory)

**Attacker-reachable inputs touched:** paperless-ngx metadata (threat model, *Where untrusted input enters*, item 6): the body and status of `/api/documents/{id}/metadata/`, and the bill forms built from the document list that are now reused across months.

**No findings.**

What I checked:

- **Metadata body handling** (`src/autobook/pipeline/paperless.py:554-568`). I ran `_original_checksum` on stubbed 200 bodies. A 200,000-deep nesting and a 5,000-digit integer are skipped without a crash. A duplicate key, `1e999`, UTF-16 text, a blank-space string and a lone surrogate are accepted as a checksum. The patch adds no harm from these: the value is compared only for equality, and the report does not write it.
- **What still stops the read** (`paperless.py:562-564`). A non-200 status raises `PaperlessRefusedError`, and `_get` raises `PaperlessUnreachableError` for no answer or a broken-off one. `tests/test_paperless.py:828-830` covers the statuses on `/metadata/`, and the patch adds no-answer cases for it.
- **Leaks.** The parse error, which would hold the body, is suppressed. `_not_json` raises a fixed message, and only a count reaches the result and the report. The new test asserts that nothing sent by paperless appears in the result or the log.
- **One read for all months** (`src/autobook/pipeline/trial.py:764-783`, `src/autobook/pipeline/bill_matcher.py:501-516`). `forms_in_range` limits each month to the same inclusive `created` range as its own read would use, and bills paired earlier are still passed as linked. A copy outside a month's range is tested at `tests/test_linkage.py:822-840`. Nothing is written to the ledger, staging or paperless, and `BillMatchReport.forms` is not serialised.
- **Known gap widened, not re-raised.** A document with malformed metadata used to stop the run. It is now skipped, so another bill can pair in its place, and if every `/metadata/` answer is bad the run succeeds with only the count showing it (`paperless.py:493-496`). The brief records that the human confirmed this at Plan, and the patch documents it in `.oss-scanner/threat_model.md` under *Known gaps* and in ch.5. Today it can only skew the linkage report's counts; the threat model rates this class High once #41 writes links.
- **Threat-model citations.** The updated line references (`paperless.py:437`, `:344`, `trial.py:972`, `:1395`) match the target source.

I did not re-run the test suite or the gates. The frozen logs show `nox -s gate` passing, and 20 of 246 tests failing with the fix reverted.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] C3 Change — Confirm that one read for all months is in scope for the version 1 linkage report — it keeps skips and matches consistent, but later changes in Paperless no longer affect later months in the same run (`src/autobook/pipeline/trial.py:764`, `src/autobook/pipeline/trial.py:779`, `src/autobook/pipeline/trial.py:824`, `tests/test_linkage.py:365`).
- [x] T5 Judgment — Confirm the merged and closed prior-art search covered the added linkage and documentation paths — the brief records file-path searches for the reader, matcher and fake and names linkage PR #149, while the target’s single base commit cannot establish the remaining searches (`brief.md:29`, `src/autobook/pipeline/trial.py:764`, `docs/design/architecture/05-building-block-view.md:1956`).
- [ ] Validation — fitness-to-purpose — Decide whether a successful report with every bill counted as `malformed_metadata` is suitable for the linkage backtest — a service-wide malformed HTTP 200 response can suppress pairing across the corpus while the report still succeeds (`tests/test_paperless.py:1105`, `docs/design/architecture/05-building-block-view.md:954`).
- [x] **The patch changes how the linkage backtest reads paperless, which the brief does not ask for.** `src/autobook/pipeline/trial.py:764` and `:779-784` now read the bills once and match every month on that read, instead of one read per month plus a survey. That adds a public function (`forms_in_range`, `src/autobook/pipeline/bill_matcher.py:501`), a public field (`BillMatchReport.forms`, `:289`) and a rewritten method section (`docs/design/architecture/05-building-block-view.md:1956`). The brief's *Scope* names the reader, the two test checks and the listed texts only. The change came from an auto-iterated round-1 finding, and the brief records no human approval of it. It does close a real gap: without it, a document skipped only in a later month's read is not counted. I found no fault in it: the old and new `linkage` gave identical reports on 400 random synthetic worlds with a paperless that does not change (168 pairs, 60 ambiguous rows, 354 metadata skips). Decide whether it belongs in this PR or in its own.
- [ ] **A4 can pass without being done.** A4 says the fake "skips such a document under the same reason, so the fake and the client still agree on `assert_reader_contract`". The contract compares `skipped` only for the shared world (`tests/fakes/paperless_contract.py:77`). Scope makes adding a malformed document to that world optional ("only if Do adds a malformed document"). So an unchanged fake passes the contract. The brief also never says what "such a document" is in the fake: `SyntheticDocument` has only `original_checksum: str`, defaulting to `"0"*64` (`tests/fakes/paperless_world.py:42`), and `FakePaperless.bills` copies it through unchecked (`tests/fakes/paperless.py:88`). Revise A4 to say that an empty `original_checksum` is the fake's malformed case, and to require a direct red→green assertion (that document is absent and `skipped == {malformed_metadata: 1}`), or require the document in the shared world. A2 depends on this fake behaviour too. The "reach the reason by value, never at import time" rule should also cover `tests/fakes/*`, which the tests import.
- [ ] **The invariant claims more than the fix delivers, and Do is told to keep a sentence that stays false.** The invariant says "One document's bad data costs that document only. It never costs the batch". The brief keeps two per-document aborts: a malformed row in the document *list* (Scope, out of scope), and any non-200 on one document's `/metadata/` (A3), for example a 404 for a document deleted between the list and the metadata request, or a 403/500 for that one document. Defect (1) cites ch.5 `:835-836` "no document aborts the batch" as false today. It stays false after the fix, but Scope only says to "update" it, without saying to what. Narrow the invariant to "a 200 `/metadata/` answer that is malformed", and have ch.5 name the two remaining per-document aborts instead of the absolute claim.
- [ ] **A1 and the invariant conflict on a non-JSON body.** The invariant says "an answer that is not the API's" still stops the read, "because continuing would report 'no bill' for bills that exist". A1 requires a 200 body that is not JSON, or a JSON array, to be skipped. An HTML login or error page from a proxy on `/metadata/` is exactly an answer that is not the API's. If it hits every document, every bill is skipped and the run succeeds. Today it raises through `_shaped("answer", json.loads, body)` (`paperless.py:637`). The issue asks only for "malformed metadata, such as a missing `original_checksum`". The sign-off note covers a changed metadata *format*, and nothing shows the human weighed the non-JSON case. Either limit the skip to a parsed JSON answer with no usable `original_checksum`, so that non-JSON still raises and the `answer-metadata` row of the existing test stays, or keep A1 and reword the invariant to say that any 200 answer on `/metadata/`, JSON or not, counts as that one document's.
- [x] T5 Judgment — Confirm the closed or rejected work has no overlapping fix — the brief records the affected-path search and lists four merged PRs, and the single-commit review snapshot cannot corroborate the closed history (`brief.md:29`).
- [x] **A skip that costs a pair can be reported as 0, so "always counted, never dropped silently" fails in the one production caller.** `linkage` reads paperless once as a survey (`src/autobook/pipeline/trial.py:759`) and again for each month (`:773`). Pairs come from the monthly reads, but `documents.skipped` comes from the survey alone (`:843`); `batch.skipped` is discarded.
- [x] C3 Change — Approve the single-survey policy for the version 1 linkage report — removing a valid bill after the survey yielded six January pairs and one ambiguity with the patch, compared with seven pairs and zero ambiguities under monthly reads. Both recorded zero metadata skips (`src/autobook/pipeline/trial.py:762`, `src/autobook/pipeline/trial.py:775`, `src/autobook/pipeline/trial.py:822`).
- [x] T5 Judgment — Confirm the merged and closed PR search covers the expanded linkage scope — the brief records a path search for the reader, matcher and fake, and the supplied single-commit history cannot corroborate the search for `trial.py` or `test_linkage.py` (`brief.md:29`, `src/autobook/pipeline/trial.py:775`).
- [x] C3 Change — Approve the single survey as the linkage backtest’s sampling policy — the extra scope keeps counts aligned with matches by giving every month the same observation of Paperless, which changes how a version-1 report reflects edits during a run. `src/autobook/pipeline/trial.py:762` `src/autobook/pipeline/trial.py:775`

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
- Iteration delta (if iterating): Human at sign-off chose the narrower option the brief left open (Notes for sign-off, Plan-review finding 3). This overrides the brief's A1 and invariant where they conflict: only a /metadata/ answer that is HTTP 200 AND parses as strict JSON but has no usable original_checksum (a JSON array or other non-object, a missing key, null, "", or a number) is skipped and counted as malformed_metadata. A body that is not strict JSON (an HTML page from a proxy, a truncated body, NaN/Infinity constants) still stops the read with PaperlessError, as it does today. Reason: a proxy or format failure must fail loudly, not turn into a "successful" run with every bill skipped. - Keep the answer-metadata row of test_an_answer_that_is_not_v10_chains_to_nothing (tests/test_paperless.py) as an abort case. Only the document-metadata (bad checksum) row moves to A1. Drop "not JSON" from A1's skip parametrisation and add it as a raise case under A3. - Update the invariant wording in ch.5, 06-runtime-view, the threat model and the docstrings so they say only parsed-JSON-without-a-usable-checksum is skipped, and that a non-JSON 200 body still stops the batch. - Keep everything else as approved at this sign-off: the single read for every month in linkage (forms_in_range, BillMatchReport.forms), the B1/B2 test fixes, the fake's empty-checksum case (A4), and the report key (A5).
- By / date: Eduard Ralph / 2026-12-22

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 3 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
