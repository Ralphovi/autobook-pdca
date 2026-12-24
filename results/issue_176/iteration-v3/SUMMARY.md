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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (17 of 243 failed), green with it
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

Review of #176, which skips and counts malformed Paperless bill metadata, keeps linkage counts aligned with matches, and makes the matcher’s order and stability tests exercise real behavior.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines which HTTP 200 metadata bodies cost one bill, which errors stop the batch, and what the synthetic tests must establish. The prior-art check covered the affected paths. `brief.md:9` `brief.md:18` `brief.md:29` |
| C2 Reproduction (red pre-fix) | PASS | With the production patch stashed, the missing-checksum probe reproduced the batch-aborting `PaperlessError` and 6 of 71 in-memory tests failed. The frozen run independently shows the red leg over HTTP loopback. `tests/test_paperless.py:1082` `gate-logs/C4-verify.log:984` |
| C3 Change | NEEDS-HUMAN | Approve the single survey as the linkage backtest’s sampling policy — the extra scope keeps counts aligned with matches by giving every month the same observation of Paperless, which changes how a version-1 report reflects edits during a run. `src/autobook/pipeline/trial.py:762` `src/autobook/pipeline/trial.py:775` |
| C4 Verification (red→green) | PASS | After restoring the patch, all 71 local tests passed. Frozen evidence covers the full bundle (17 of 243 red, 243 green), CI (2,987 tests passed), and Docker collection (2,999 collected). `gate-logs/C4-verify.log:15` `gate-logs/C4-verify.log:1002` `gate-logs/C4-ci.log:114` `gate-logs/C4-testenv-collect.log:41` |
| C5 Causal adequacy | PASS | The failure is isolated at decoding a complete HTTP 200 metadata body, and the same survey supplies the backtest’s skip totals and monthly inputs. Both original failure paths are addressed without a capability probe. `src/autobook/pipeline/paperless.py:554` `src/autobook/pipeline/trial.py:779` `src/autobook/pipeline/trial.py:845` |
| T1 Structure | PASS | Monthly filtering uses the same inclusive, clamped date bounds as a fresh query. The linkage test detects loss of that filter in either month. `src/autobook/pipeline/bill_matcher.py:482` `src/autobook/pipeline/bill_matcher.py:499` `tests/test_linkage.py:370` |
| T2 Shape | PASS | The threat model covers the added skip exposure and its updated client and origin citations resolve. The report keeps version 1 and exposes a fixed reason count without response text or document identifiers. `.oss-scanner/threat_model.md:938` `.oss-scanner/threat_model.md:1039` `src/autobook/pipeline/trial.py:130` `tests/test_linkage.py:417` `gate-logs/T2-threat-model.log:10` |
| T3 Runtime | PASS | An unusable total takes precedence over metadata. Transport failures, HTTP refusals, and malformed list, name, or history responses still stop the read, and the 19 local import-boundary tests passed. `src/autobook/pipeline/paperless.py:489` `tests/test_paperless.py:830` `tests/test_paperless.py:1028` `tests/test_paperless.py:1110` |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution gate runs its substantive audit at publish. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN [impl] | Correct the claim that a skipped document is missing from every month — a synthetic retype produced one metadata skip and one pair for the same document. Skips count query results, so the report can count a rejected bill response and still use the valid credit-note response. `src/autobook/pipeline/bill_matcher.py:587` `src/autobook/pipeline/trial.py:732` `docs/design/architecture/05-building-block-view.md:1952` `.oss-scanner/threat_model.md:481` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm that skip-and-count is acceptable for sign-off — a skipped competitor can promote a pair, and an instance-wide stream of malformed HTTP 200 replies can yield a successful report with every bill skipped. `docs/design/architecture/05-building-block-view.md:911` `docs/design/architecture/05-building-block-view.md:948` |

The review sandbox denied loopback sockets and Docker daemon access. The local metadata probe substituted the HTTP transport and went from a batch error to five unchanged bills and one skip. The frozen logs supply the real loopback, pinned CI, and Docker evidence. Local docs and spelling checks passed, and local collection also found 2,999 tests. The available Ruff version passed formatting of the changed Python files and flagged a pre-existing positional-parameter rule on the changed test file. The pinned Ruff run passed in CI. `gate-logs/C4-ci.log:12` `gate-logs/C4-verify.log:10` `gate-logs/C4-testenv-collect.log:10`

The order regression rejected the credit-note-first mutation at seed 3. The stability helper rejected an empty set of pairs. Dropping the monthly date filter failed both new linkage cases. In a separate linkage repro, the same document retyped between queries yielded two ambiguous rows with both forms valid. Malformed bill metadata followed by valid credit-note metadata instead yielded one metadata skip, one pair, and one unmatched row. The wider two-query consistency work is tracked in [#175](https://github.com/Ralphovi/autobook/issues/175).

I matched the changed filenames to the merged client, matcher, backtest, and documentation PRs cited by the brief. The closed-unmerged search returned no PRs, and the closed search for malformed metadata returned the original matcher work. [#147](https://github.com/Ralphovi/autobook/pull/147), [#148](https://github.com/Ralphovi/autobook/pull/148), [#149](https://github.com/Ralphovi/autobook/pull/149), [#223](https://github.com/Ralphovi/autobook/pull/223).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 176 / skip-malformed-paperless-metadata

**Result: attempted to refute the evidence, the fix and the verdict; could not.** There are no NEEDS-HUMAN findings. I re-ran the proof and all mutations on a scratch copy of the target, in a fresh venv (Python 3.14, `scikit-learn`, `beancount`, `pytest`). The three test files give 243 passed, the same as `gate-logs/C4-verify.log`.

## The evidence: attempted, holds

- **Red for the right reason.** In the C4 red leg, some of the 17 failures only show that a name is missing (`SkipReason("malformed_metadata")`, `BillMatchReport.forms`), so I also reverted `src/autobook/pipeline/trial.py` alone. Both cases of `tests/test_linkage.py:343` (`test_every_month_is_matched_on_the_read_the_skips_are_counted_from`) then fail on the January counts: the matches and the skip count come from different reads. That is the iteration 1 defect itself.
- **The iteration 2 finding is closed.** `tests/test_linkage.py:371` (`test_a_copy_outside_the_months_own_range_does_not_change_its_match`) passes in the C4 red leg, so C4 does not prove it. With plain `survey.forms` in place of `forms_in_range(...)` at `src/autobook/pipeline/trial.py:779`, both of its cases fail. Making either bound of `forms_in_range` strict (`src/autobook/pipeline/bill_matcher.py:514`) also fails a test.
- **(B1) is real.** Under the brief's own mutation of `_invoices` (skip a form whose document already has a `credit_note` form), exactly one test fails: `test_a_document_seen_under_two_checksums_joins_both_invoices`.
- **(B2) is real.** When document 9 no longer matches the `own` row, all three of (12d), (12e) and (12f) fail with "the mixed read pairs no row".
- **Other mutations, each caught by at least one test:** treating a non-200 `/metadata/` status as malformed (11 failures); dropping `parse_constant` (3); asking for metadata before judging the total (1); not summing the skips of the two queries (4); not passing `already_linked` in `linkage` (4).

## The fix: attempted, holds

- **One read against one read per month.** I compared `forms_in_range` plus `match_bills` with a separate `read_and_match_bills` for part of the batch. This covered 3000 random worlds with shared checksums, conflicting copies, credit notes and malformed documents. The forms, matches and bills were identical in all of them (1705 pairs made).
- **Odd `/metadata/` answers over the `Loopback` server** (`src/autobook/pipeline/paperless.py:554-568`). An empty 200 body and a JSON body with a 5000-digit integer are skipped and counted. A 204 raises `PaperlessRefusedError`. A chunked body that breaks off raises `PaperlessUnreachableError`. UTF-8 with a BOM and UTF-16 are read normally.
- **Threat model citations.** `.oss-scanner/threat_model.md:939-941` now points at the right lines: `paperless.py:437` and `:344`, `trial.py:970` and `:1393`.

## Notes: no action asked for

- **One sentence is slightly too strong.** `docs/design/architecture/05-building-block-view.md:952-954` says an answer that breaks off raises `PaperlessUnreachableError`. That holds only when the response states its length or is chunked. A 200 with neither, ended by closing the connection after 30 bytes of the JSON, is counted as `malformed_metadata: 1` and the read goes on (I ran this). The client cannot tell the two apart, and the outcome follows the brief's invariant ("any unusable 200 body … counts as that one document's"). Only the wording is imprecise, so it is not worth another round.
- **Every `/metadata/` answer unusable.** With `<html>` and status 200 for all of them, `bills()` returns no bill, reports `malformed_metadata: 6` and raises nothing (I ran this). The brief's sign-off notes and ch.5 already state this consequence, so it is not a new finding.
- **What the C4 row covers.** "17 of 243 failed" supports (A1), (A2), (A4), (A5) and the single read. It says nothing about (B1), (B2) or the month range limit, which rest on mutation; the runs above confirm them independently.

<!-- pdca:leaf-complete -->

### Advisory — security-review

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

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C3 Change — Approve the single survey as the linkage backtest’s sampling policy — the extra scope keeps counts aligned with matches by giving every month the same observation of Paperless, which changes how a version-1 report reflects edits during a run. `src/autobook/pipeline/trial.py:762` `src/autobook/pipeline/trial.py:775`
- [ ] T5 Judgment — Correct the claim that a skipped document is missing from every month — a synthetic retype produced one metadata skip and one pair for the same document. Skips count query results, so the report can count a rejected bill response and still use the valid credit-note response. `src/autobook/pipeline/bill_matcher.py:587` `src/autobook/pipeline/trial.py:732` `docs/design/architecture/05-building-block-view.md:1952` `.oss-scanner/threat_model.md:481`
- [ ] Validation — fitness-to-purpose — Confirm that skip-and-count is acceptable for sign-off — a skipped competitor can promote a pair, and an instance-wide stream of malformed HTTP 200 replies can yield a successful report with every bill skipped. `docs/design/architecture/05-building-block-view.md:911` `docs/design/architecture/05-building-block-view.md:948`
- [ ] **A4 can pass without being done.** A4 says the fake "skips such a document under the same reason, so the fake and the client still agree on `assert_reader_contract`". The contract compares `skipped` only for the shared world (`tests/fakes/paperless_contract.py:77`). Scope makes adding a malformed document to that world optional ("only if Do adds a malformed document"). So an unchanged fake passes the contract. The brief also never says what "such a document" is in the fake: `SyntheticDocument` has only `original_checksum: str`, defaulting to `"0"*64` (`tests/fakes/paperless_world.py:42`), and `FakePaperless.bills` copies it through unchecked (`tests/fakes/paperless.py:88`). Revise A4 to say that an empty `original_checksum` is the fake's malformed case, and to require a direct red→green assertion (that document is absent and `skipped == {malformed_metadata: 1}`), or require the document in the shared world. A2 depends on this fake behaviour too. The "reach the reason by value, never at import time" rule should also cover `tests/fakes/*`, which the tests import.
- [ ] **The invariant claims more than the fix delivers, and Do is told to keep a sentence that stays false.** The invariant says "One document's bad data costs that document only. It never costs the batch". The brief keeps two per-document aborts: a malformed row in the document *list* (Scope, out of scope), and any non-200 on one document's `/metadata/` (A3), for example a 404 for a document deleted between the list and the metadata request, or a 403/500 for that one document. Defect (1) cites ch.5 `:835-836` "no document aborts the batch" as false today. It stays false after the fix, but Scope only says to "update" it, without saying to what. Narrow the invariant to "a 200 `/metadata/` answer that is malformed", and have ch.5 name the two remaining per-document aborts instead of the absolute claim.
- [ ] **A1 and the invariant conflict on a non-JSON body.** The invariant says "an answer that is not the API's" still stops the read, "because continuing would report 'no bill' for bills that exist". A1 requires a 200 body that is not JSON, or a JSON array, to be skipped. An HTML login or error page from a proxy on `/metadata/` is exactly an answer that is not the API's. If it hits every document, every bill is skipped and the run succeeds. Today it raises through `_shaped("answer", json.loads, body)` (`paperless.py:637`). The issue asks only for "malformed metadata, such as a missing `original_checksum`". The sign-off note covers a changed metadata *format*, and nothing shows the human weighed the non-JSON case. Either limit the skip to a parsed JSON answer with no usable `original_checksum`, so that non-JSON still raises and the `answer-metadata` row of the existing test stays, or keep A1 and reword the invariant to say that any 200 answer on `/metadata/`, JSON or not, counts as that one document's.
- [ ] T5 Judgment — Confirm the closed or rejected work has no overlapping fix — the brief records the affected-path search and lists four merged PRs, and the single-commit review snapshot cannot corroborate the closed history (`brief.md:29`).
- [ ] **A skip that costs a pair can be reported as 0, so "always counted, never dropped silently" fails in the one production caller.** `linkage` reads paperless once as a survey (`src/autobook/pipeline/trial.py:759`) and again for each month (`:773`). Pairs come from the monthly reads, but `documents.skipped` comes from the survey alone (`:843`); `batch.skipped` is discarded.
- [ ] C3 Change — Approve the single-survey policy for the version 1 linkage report — removing a valid bill after the survey yielded six January pairs and one ambiguity with the patch, compared with seven pairs and zero ambiguities under monthly reads. Both recorded zero metadata skips (`src/autobook/pipeline/trial.py:762`, `src/autobook/pipeline/trial.py:775`, `src/autobook/pipeline/trial.py:822`).
- [ ] T5 Judgment — Confirm the merged and closed PR search covers the expanded linkage scope — the brief records a path search for the reader, matcher and fake, and the supplied single-commit history cannot corroborate the search for `trial.py` or `test_linkage.py` (`brief.md:29`, `src/autobook/pipeline/trial.py:775`).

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
- Iteration delta (if iterating): Auto-iterate (round 3): rebuilding for the implementation-level findings — T5 Judgment — Correct the claim that a skipped document is missing from every month — a synthetic retype produced one metadata skip and one pair for the same document. Skips count query results, so the report can count a rejected bill response and still use the valid credit-note response. `src/autobook/pipeline/bill_matcher.py:587` `src/autobook/pipeline/trial.py:732` `docs/design/architecture/05-building-block-view.md:1952` `.oss-scanner/threat_model.md:481`. Deferred, not addressed here: 4 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-22

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 3 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
