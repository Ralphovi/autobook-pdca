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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (18 of 250 failed), green with it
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

Issue #176 keeps bill matching running when a valid Paperless metadata response lacks a usable checksum, keeps unreadable responses fatal, and restores meaningful matcher regression checks.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The latest sign-off sets a clear failure boundary for each metadata response and explicitly approves using one read for monthly matches and skip counts (`brief.md:65`, `brief.md:68`). |
| C2 Reproduction (red pre-fix) | PASS | With the reader fix stashed, an injected HTTP 200 response missing the checksum raised `PaperlessError` and denied the batch its five usable bills (`tests/test_paperless.py:1097`, `gate-logs/C4-verify.log:1083`). |
| C3 Change | PASS | The patch stays within the approved reader, linkage and test changes. The new reason is additive in report version 1 (`src/autobook/pipeline/trial.py:130`, `src/autobook/pipeline/trial.py:847`). |
| C4 Verification (red→green) | PASS | Four failures became 30 passes in the independent subset. The frozen host gate shows 18 red failures and 250 green passes, full CI shows 2,994 passes, and the test image collected 3,006 tests (`gate-logs/C4-verify.log:15`, `gate-logs/C4-verify.log:1094`, `gate-logs/C4-ci.log:115`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Reject invalid UTF-8 before interpreting the checksum — the reader currently treats an HTTP 200 body containing raw surrogate bytes as JSON, so a response that should stop the read can silently skip a bill or admit it into matching (`src/autobook/pipeline/paperless.py:568`, `tests/test_paperless.py:1075`). |
| T1 Structure | PASS | Keeping failure classification in the shared reader and reusing the matching date range keeps callers aligned on what to skip and which bills each month can see (`src/autobook/pipeline/paperless.py:495`, `src/autobook/pipeline/bill_matcher.py:515`). |
| T2 Shape | PASS | The report adds a count without exposing document data, and the threat model records how a skipped response can affect pairing and how a retyped document can still pair (`src/autobook/pipeline/trial.py:847`, `.oss-scanner/threat_model.md:1041`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | Monthly matches and skip counts use the same read, and a conflicting copy outside a month's date range stays outside that month's match (`src/autobook/pipeline/trial.py:779`, `tests/test_linkage.py:348`, `tests/test_linkage.py:393`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check and the substantive audit reruns at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | PASS | The order-dependent mutation failed at seed 3, and stripping all mixed pairs triggered the stability assertion in each of (12d)–(12f) (`tests/test_bill_matcher.py:199`, `tests/test_bill_matcher.py:893`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm at sign-off that aggregate skip counts are enough for the linkage backtest — a skipped competitor can turn ambiguity into a pair, and loss of the checksum field across all otherwise valid replies can produce a successful report with every bill skipped (`.oss-scanner/threat_model.md:1041`, `docs/design/architecture/05-building-block-view.md:963`). |

### Independent evidence

- **Strict JSON finding.** I injected HTTP 200 responses at the transport boundary of the real `PaperlessClient.bills()` using the existing synthetic document list. An `original_filename` string containing the raw byte sequence `ED A0 80` failed strict UTF-8 decoding. With a missing checksum the read nevertheless returned five bills and one `malformed_metadata` skip, the same result as valid JSON missing the checksum. With a nonempty checksum it returned all six bills and zero metadata skips. A standalone invalid continuation byte raised `PaperlessError`, which explains why the existing `not-text` case passes. The raw surrogate needs its own regression under the signed-off abort rule (`brief.md:65`, `src/autobook/pipeline/paperless.py:568`, `tests/test_paperless.py:1075`). [RFC 8259 §8.1](https://www.rfc-editor.org/rfc/rfc8259#section-8.1)
- **Host caveat.** The sandbox denied AF_INET sockets and the Docker API, and local `nox -s gate` could not install its pinned tools and dependencies. Its spelling and documentation sessions passed, as did the licence checker's 52 unit tests. I used the frozen logs for the full loopback suite, CI and container collection. They show zero setup or collection errors in both verification legs and successful format, lint, type, licence, spelling and documentation checks (`gate-logs/C4-verify.log:16`, `gate-logs/C4-verify.log:1093`, `gate-logs/C4-ci.log:145`, `gate-logs/C4-testenv-collect.log:41`).
- **Prior art.** I checked the merged PRs' changed-file lists against the affected paths and searched the repository's closed work by path and for closed unmerged PRs. The merged client, matcher, backtest and documentation work contains no competing metadata-skip fix, and the closed-unmerged search returned none. The matcher gaps remain tracked in open issue #175 (`brief.md:29`). [Client #147](https://github.com/Ralphovi/autobook/pull/147) · [Matcher #148](https://github.com/Ralphovi/autobook/pull/148) · [Backtest #149](https://github.com/Ralphovi/autobook/pull/149) · [Docs #223](https://github.com/Ralphovi/autobook/pull/223) · [Known gaps #175](https://github.com/Ralphovi/autobook/issues/175)

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 176, skip-malformed-paperless-metadata (iteration 5)

**I tried to refute the evidence, the fix and the sign-off conformance, and could not.** There are no NEEDS-HUMAN findings. The two notes at the end need no action.

I worked on a scratch copy of the pre-fix base plus `patch.diff`, which matches the target source. I ran only the three bundle test files, not the full `nox -s gate`; for that I rely on `gate-logs/C4-ci.log`.

## Refutation attempts that failed

- **Red→green proof.** It reproduces: 250 pass with the patch, and 18 of 250 fail with only the `src/` hunks reverted, with no collection errors. That matches `gate-logs/C4-verify.log`. The patched files also pass on Python 3.11 and 3.13. The client tests run the real `PaperlessClient` over the loopback server, not a copy of it.
- **Weak tests.** I made eleven single mutations of the production code, and every one turned at least one test red:
  - the brief's own (B1) mutation in `_invoices`, now caught by `tests/test_bill_matcher.py:868`;
  - `forms_in_range` removed at `src/autobook/pipeline/trial.py:781`, which was the iteration 2 finding;
  - each of its two date bounds dropped, and each made exclusive (`src/autobook/pipeline/bill_matcher.py:516`);
  - `parse_constant` removed, a non-200 status turned into a skip, and the skip left uncounted (`src/autobook/pipeline/paperless.py:568`, `:566`, `:497`);
  - `already_linked` no longer carried from month to month, and metadata asked for before the total is judged.
- **The single read changes a monthly result.** I compared `linkage` with a version that reads paperless once per month, as the base did. Over 400 random synthetic worlds the two reports were identical every time (230 paired and 51 ambiguous rows in total). The worlds had shared checksums, both document kinds, malformed documents and rows across six months.
- **The sign-off's narrower rule is not met.** It is. An array, a string, `null`, a missing key, `""`, a number and a boolean are skipped and counted. An HTML page, an empty or truncated body, and `NaN` or `Infinity` stop the read with `PaperlessError` (`src/autobook/pipeline/paperless.py:568`). The `answer-metadata` abort row is kept (`tests/test_paperless.py:1020`).
- **Stale citations in the threat model** (the iteration 1 finding). All four line numbers at `.oss-scanner/threat_model.md:940-942` that this patch changed are exact on the patched source.

## Notes, no action needed

- **The `NaN` case is a new abort, not today's behaviour.** The sign-off says such a body stops the read "as it does today". On the base, `json.loads` accepts `NaN`, so a body with a valid checksum and a `NaN` elsewhere was matched. The three `nan`/`infinity` tests are red before the fix for that reason. The patch does what the sign-off asked for; only the "as today" premise is wrong.
- **One kind of valid JSON still stops the read.** A body with an integer literal of 5000 digits raises `PaperlessError`, because Python limits integer conversion and `json.loads` raises `ValueError` (`src/autobook/pipeline/paperless.py:568`). By the wording at `docs/design/architecture/05-building-block-view.md:957`, a numeric `original_checksum` of that size should be skipped. It fails loudly and I know of no way paperless would send it, so it is not worth a rebuild.

<!-- pdca:leaf-complete -->

### Advisory — security-review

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

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] C5 Causal adequacy — Reject invalid UTF-8 before interpreting the checksum — the reader currently treats an HTTP 200 body containing raw surrogate bytes as JSON, so a response that should stop the read can silently skip a bill or admit it into matching (`src/autobook/pipeline/paperless.py:568`, `tests/test_paperless.py:1075`).
- [x] Validation — fitness-to-purpose — Confirm at sign-off that aggregate skip counts are enough for the linkage backtest — a skipped competitor can turn ambiguity into a pair, and loss of the checksum field across all otherwise valid replies can produce a successful report with every bill skipped (`.oss-scanner/threat_model.md:1041`, `docs/design/architecture/05-building-block-view.md:963`).
- [x] **A4 can pass without being done.** A4 says the fake "skips such a document under the same reason, so the fake and the client still agree on `assert_reader_contract`". The contract compares `skipped` only for the shared world (`tests/fakes/paperless_contract.py:77`). Scope makes adding a malformed document to that world optional ("only if Do adds a malformed document"). So an unchanged fake passes the contract. The brief also never says what "such a document" is in the fake: `SyntheticDocument` has only `original_checksum: str`, defaulting to `"0"*64` (`tests/fakes/paperless_world.py:42`), and `FakePaperless.bills` copies it through unchecked (`tests/fakes/paperless.py:88`). Revise A4 to say that an empty `original_checksum` is the fake's malformed case, and to require a direct red→green assertion (that document is absent and `skipped == {malformed_metadata: 1}`), or require the document in the shared world. A2 depends on this fake behaviour too. The "reach the reason by value, never at import time" rule should also cover `tests/fakes/*`, which the tests import.
- [x] **The invariant claims more than the fix delivers, and Do is told to keep a sentence that stays false.** The invariant says "One document's bad data costs that document only. It never costs the batch". The brief keeps two per-document aborts: a malformed row in the document *list* (Scope, out of scope), and any non-200 on one document's `/metadata/` (A3), for example a 404 for a document deleted between the list and the metadata request, or a 403/500 for that one document. Defect (1) cites ch.5 `:835-836` "no document aborts the batch" as false today. It stays false after the fix, but Scope only says to "update" it, without saying to what. Narrow the invariant to "a 200 `/metadata/` answer that is malformed", and have ch.5 name the two remaining per-document aborts instead of the absolute claim.
- [x] **A1 and the invariant conflict on a non-JSON body.** The invariant says "an answer that is not the API's" still stops the read, "because continuing would report 'no bill' for bills that exist". A1 requires a 200 body that is not JSON, or a JSON array, to be skipped. An HTML login or error page from a proxy on `/metadata/` is exactly an answer that is not the API's. If it hits every document, every bill is skipped and the run succeeds. Today it raises through `_shaped("answer", json.loads, body)` (`paperless.py:637`). The issue asks only for "malformed metadata, such as a missing `original_checksum`". The sign-off note covers a changed metadata *format*, and nothing shows the human weighed the non-JSON case. Either limit the skip to a parsed JSON answer with no usable `original_checksum`, so that non-JSON still raises and the `answer-metadata` row of the existing test stays, or keep A1 and reword the invariant to say that any 200 answer on `/metadata/`, JSON or not, counts as that one document's.

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass; passed: C4-ci (./engine/nox.sh gate), C4-verify (./engine/scripts/run-verify.sh), C4-testenv-collect (./engine/scripts/check-testenv-collect.sh).
- Unproven / needs manual run: T4-contribution (deferred); and anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: merged-wider
- Iteration delta (if iterating):
- By / date: Eduard Ralph / 2026-12-22

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 3 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
