# Result — issue 36 / match-existing-search-and-claims

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: The pipeline can tell, for each staged line, whether it is already in the ledger. The correlator's search looks in the line's **source** account in the `existing` contract (#35) and returns one result per line:
  - exactly one unclaimed candidate → `match_existing`, with the entry's claim key;
  - several → `queue` ("ambiguous match");
  - none → no match (classification decides).

  Claims are per source account and currency. They come from rows that **matched** an entry and from rows that **created** one, so a transfer's second side matches the entry its first side created, exactly once.
- Success criterion: A new test module proves the following through the correlator's search entry point, `autobook.pipeline.correlator.match_existing` (see Design, *Entry point*), on the wave base. It uses a synthetic ledger read by the reader (`existing` contract) and a staging store, both under `tmp_path`. Lines are staged with synthetic OFX (`tests/fixtures/synthetic/ofx_builder.py`) and row statuses set through the store.
  1. A hand-written entry of the same amount and currency within ±5 days → `match_existing`, with the entry's content hash as claim key.
  1b. A line with no candidate gets no match (not `queue`). This is the only test that pins Open question 1. If sign-off rejects that reading, only this case and the table row change.
  2. Two such entries → `queue`, "ambiguous match", no claim key.
  3. Transfer: an entry carrying `autobook-id` = the proposal ID of an `applied` row of account A, with postings in A and B. A B line of the matching amount matches it (claim key = that ID). A second B line of the same amount and currency, searched in the same call, does **not**. A pending A line of that amount does not either, because the creator claims it for A.
  4. An entry with the same number in another currency is not a candidate.
  5. An entry claimed for the same source account and currency by another `pending` row is not a candidate; one claimed by a `rejected` or `skipped` row is.
  6. Two lines of one account and the same amount with one candidate, searched in one call → the earlier (post date, then proposal ID) matches, and the other is not matched to that entry (its result for "no candidate left" is case 1b's).
  7. Each fail-closed hold below queues instead of matching, one test per hold, each built from the `existing` field named for it in Design.
  8. `staging.Store.claims()` includes the created entry of an `applied` and of an `unverified` create row (its proposal ID; condition in Design, *Claims*), so `decide.record`'s claim check refuses a second claim of it in the same account (#229's case).
  8b. No regression in the claims `decide` already relied on. For every row with `matched_entry`, `claims()` returns exactly the tuple it returned before. No proposal ID appears in two tuples. An `applied` *matched* row's claim is still refused by `decide.record` when a second row of the same account and currency takes that entry.
  9. `tests/test_skeleton.py` still passes, with `autobook.pipeline.correlator` added to `IMPLEMENTED`. `correlate_transfers` is unchanged (still the zero-argument stub that raises `NotImplementedError`) for #7 to replace.
  10. Bookmark (§8.2, §11.3; #238's `bookmarks` section). The synthetic ledger has a valid `custom "autobook-reconciled"` directive for the source account and currency. An entry otherwise matching the line but dated on or before the bookmark's `through_date` is not a candidate. One dated after it is. A bookmark for the same account in another currency filters nothing.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: The search in the correlator block (`src/autobook/pipeline/correlator.py`, a stub today), as a new function `match_existing`: its predicate, the in-call claim bookkeeping, the result per line and the fail-closed holds. Also the claim lookup in `src/autobook/staging.py` (`Store.claims()`), and the one-line move of `autobook.pipeline.correlator` into `IMPLEMENTED` in `tests/test_skeleton.py` (origin/main `:21-38`). That move is needed because the module's `__all__` grows past one name, which `test_every_block_has_one_entry_point_that_is_not_implemented` forbids for unimplemented blocks. This bundle owns that edit; #7 does not repeat it.

  Out of scope (each has its own home):
  - Calling the search from `autobook propose`, recording results in staging (`disposition`, `matched_entry`, `match_source`, `queue_reason`), repeating it on every run, and the new revision when a result changes: #232.
  - Re-running the search at apply, in the read-back and in recovery: the writer (#38). Keep the predicate one reusable function the writer can call.
  - Showing matches in the review file, chosen matches, and binding to the review fingerprint (the review-file spec).
  - Transfer pairing and `transfers_pending` (#7).
  - The FX-leg gate and full multi-currency handling (#128).
  - Trade and settlement screens (#127).
  - Collecting and validating bookmarks: the reader's `bookmarks` section is #238. This slice only applies it (Design, *The predicate*). The pre-bookmark statement scan is #221.
  - Orphaned claims and rebinding: dropped from proposal 0005 by #214, which supersedes the issue's PR #101 addenda.
  - Any write to the ledger or to `proposals`.

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: new-feature
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (70 of 79 failed), green with it
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — security-relevant paths touched and the threat model updated: src/autobook/pipeline/correlator.py src/autobook/staging.p
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review of #36, the read-only search for existing ledger entries and the per-account, per-currency claims that prevent a second match.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines observable matching, queue, and no-match outcomes through the reader and staging store, so the duplicate-booking risk can be tested independently of the future CLI caller (`tests/test_match_existing.py:254`, `tests/test_match_existing.py:400`). |
| C2 Reproduction (red pre-fix) | PASS | With the two production files stashed, 70 of 79 tests failed in their bodies (58 missing API errors and 12 assertion failures), exposing both the absent search and missing creator claims (`tests/test_match_existing.py:274`, `tests/test_match_existing.py:880`; `gate-logs/C4-verify.log`). |
| C3 Change | NEEDS-HUMAN | Approve using a saved account or split to infer a creator claim beyond the brief's create dispositions, and confirm the #229 boundary — a real `decide.record` run refused the match alone but accepted it when the unverified creator was reapproved in the same review (`src/autobook/staging.py:845`, `src/autobook/pipeline/decide.py:398`, `src/autobook/pipeline/decide.py:492`). |
| C4 Verification (red→green) | PASS | Restoring the production files took the same 79 tests to green and 301 adjacent tests passed. Frozen evidence records all nox sessions passing, including 3,364 tests, and 3,376 tests collecting in Docker (`gate-logs/C4-ci.log`, `gate-logs/C4-verify.log`, `gate-logs/C4-testenv-collect.log`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Keep the interim multi-currency source hold when the only eligible entry is already claimed — the reader-backed Travel EUR case queued while the entry was free, then returned no match after another row claimed it, sending the line toward classification despite the configured hold (`src/autobook/pipeline/correlator.py:132`, `tests/test_match_existing.py:830`). |
| T1 Structure | PASS | The standalone predicate can be reused by the writer with the same reader contract, while staging retains claim ownership and the import-boundary test passes (`src/autobook/pipeline/correlator.py:22`, `src/autobook/pipeline/correlator.py:64`, `src/autobook/staging.py:829`, `tests/test_import_boundary.py:46`). |
| T2 Shape | PASS | The threat model covers how claims and copied IDs affect duplicate booking, and queue reasons carry no ledger or statement text. The frozen scanner confirms both relevant source paths and the threat-model update (`.oss-scanner/threat_model.md:365`, `src/autobook/pipeline/correlator.py:28`; `gate-logs/T2-threat-model.log`). |
| T3 Runtime | PASS | The search consumes a supplied snapshot and fails explicitly when the requested window is missing, avoiding a false no-match decision from incomplete evidence (`src/autobook/pipeline/correlator.py:185`, `tests/test_match_existing.py:340`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution gate ran and deferred its substantive audit to the required publish rerun (`gate-logs/T4-contribution.log`). |
| T5 Judgment | NEEDS-HUMAN | Confirm prior-art coverage for the affected paths — the brief records merged and closed-work searches for the correlator and staging, but the disposable target has one synthetic commit and no remotes, and the bundle gives no path-search record for the changed docs or tests (`brief.md`, Prior-art check). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether the per-account claim policy and the documented limits are acceptable for this standalone slice — an edit to narration alone lifted an unverified hold, and a valid bookmark hid its listed in-transit counterpart. Both outcomes matter before #232 or the writer acts on the search results (`docs/design/architecture/05-building-block-view.md:860`, `src/autobook/pipeline/correlator.py:129`, `src/autobook/pipeline/correlator.py:202`). |

The independent red→green run used Python 3.13 and Beancount 3.2.3 from the local package cache. Docs, spelling, and formatting and lint for the changed Python files passed locally. The host collected 3,376 tests and skipped the optional Fava module. Docker access was unavailable locally. The frozen logs provide the Docker collection result and the pinned nox results.

The new search-key test failed when account, currency, or amount was removed in three separate in-memory runs, covering the prior-round gap (`tests/test_match_existing.py:355`). The patch adds no optional-capability probe or load-time fallback.

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 36, `match_existing` search and claims

**Result:** I could not refute the red→green evidence, and I found no implementation defect to send back. Two documented limits need a human decision, because they give wrong answers once a caller acts on the result and no tracking issue is named for them. `$PDCA_TARGET` was only read; I ran everything in scratch copies.

## For the human

- NEEDS-HUMAN [human] — `src/autobook/pipeline/correlator.py:129`: **the hold of an `unverified` row is lost when its entry loses its `autobook-id`, and the entry is then matched automatically.** Proposal 0005 §8.2 says a removed `autobook-id` "never releases" the hold.
  - Reproduced: A's row is `unverified` and created a transfer. The user removes the `autobook-id` line. B's second side then returns `match_existing` with the content hash instead of `queue`. A's own second payment of the same amount also matches that entry.
  - The code follows the brief, which defines the hold as `claims` joined to `unverified`. The limit is written down (`docs/design/architecture/05-building-block-view.md:862-865`), but without an issue number.
  - For an entry Autobook created, the loss can be seen without a contract change: the unverified proposal ID is no longer in `existing.ids`.
  - Decide whether this belongs here, or in a named issue that must land before #232 or #38 uses the result.
- NEEDS-HUMAN [human] — `src/autobook/pipeline/correlator.py:203-207`: **a transfer's second side gets "no match" when the bookmark lists its entry as in transit.** §11.3 says such a counterpart posting "stays a candidate for this account's lines after the bookmark until one does" match it.
  - Reproduced: A's `applied` row created the transfer, dated 10 March. B's bookmark is through 10 March and names that ID in `autobook-in-transit`. B's line of 11 March returns no match and goes on to classification, which is the double booking this slice exists to prevent.
  - The same filter hides an entry held by an `unverified` row: with B's bookmark on the entry's date, B's line returned no match instead of `queue`.
  - The code follows criterion 10, which filters on `through_date` alone. The data needed is already in the contract (`Bookmark.in_transit`). The limit is documented (`05-building-block-view.md:866-868`), again without an issue number.
  - Decide whether criterion 10 was too narrow, or name the issue that must land before #232.

## Notes, no action asked

- `src/autobook/staging.py:841-849`: `claims()` is wider than the condition the brief pins. It also counts an `unverified` or `applied` row that has a saved destination but no create disposition. I think this is right: `decide` saves the destination and never sets `disposition`, so the brief's condition would miss those rows. An ID with no entry in the ledger claims nothing, so I found no harmful case.
- `src/autobook/pipeline/correlator.py:132-133`: the multi-currency-source hold applies only where a free candidate is left. Where another row claims the only candidate, the line gets no match, although the brief says a line of such a source is queued. This is documented (`05-building-block-view.md:872-874`) and matters only once a caller creates from "no match".
- The "70 of 79 failed" figure overstates what the red leg shows. 58 of the 70 are the same `AttributeError` (`correlator` has no attribute `Line`), so they show only that the function was absent. The other 12 fail on assertions. The mutation run below is the better evidence that the tests tell right from wrong.

## Attempted, could not refute

- **Red→green.** Reproduced on the host with the project's virtual environment: 79 passed with the fix; 70 failed and 9 passed with `correlator.py` and `staging.py` reverted. The tests use the production path: `propose`, the staging store, the reader's `existing` contract and `decide.record`. Nothing is mocked.
- **Weak tests.** I made 35 single mutations of the search and of `claims()`: sort order, own-claim exclusion, each part of the search key, window and bookmark bounds, each hold but the multi-currency-source one, the ambiguity branches and the SQL. 33 were caught. The two survivors do not change behaviour: the list returned beside `unclear` is never read, and `coalesce` makes the `matched_entry IS NULL` test redundant. The gaps named in iterations 1 to 3 are closed.
- **Two lines getting one entry.** I looked for a way through content-hash duplicates, an entry that gains an ID, and a row holding both a hash and an ID claim. I found none.
- **A written entry whose row is still `approved`.** The search does let another line of the account take that entry, because `claims()` leaves such a row out. By design the state is not reachable from `propose`: §10.4 makes it refuse to run while a batch journal exists.
- **Two rows that already hold the same claim.** Both get no match. I found no way for the search itself to create that state; the route through `decide` is the residue the brief leaves on #229.

<!-- pdca:leaf-complete -->

### Advisory — security-review

Attacker-reachable inputs this diff touches: OFX line facts (post date, amount, currency; set by the bank, a counterparty or the converter), and ledger entries saved by the ledger's other writers (entry text, copied, removed or edited `autobook-id`, `autobook-reconciled` directives). No memo, payee, document or model output is read by the new code.

**Reachability today: none for the search.** Nothing calls `match_existing` yet (#232 will), and it writes nothing. Only the wider `Store.claims()` is live, through `decide`, and it only makes `decide` refuse more. The severities below apply once a caller acts on the results.

## Findings

- NEEDS-HUMAN [human] — **High once #232 or #38 acts on the result (a transfer booked from both statements): `src/autobook/pipeline/correlator.py:197-207` drops an entry that the bookmark itself lists as in transit.**
  - Input and cause: ordinary bank timing, no attacker. The first side of a transfer is booked on 31 March, A's statement line. B's statement completes through 31 March, and the credit reaches B on 1 April.
  - What goes wrong: the filter removes every entry dated on or before `through_date` and never reads `Bookmark.in_transit`. B's line gets "no match" and goes on to classification, where it can be proposed as a new booking. Proposal 0005 §11.3 says such a counterpart posting "stays a candidate for this account's lines after the bookmark until one does".
  - Reproduced with synthetic contract objects: entry `AB-…` of 2026-03-31 moving Checking -100.00 and Savings +100.00; Savings bookmark through 2026-03-31 with that ID in `in_transit`; Savings line of 2026-04-01, +100.00 EUR. Without the bookmark the result is `match_existing`; with it, no match.
  - Why human: the code follows the brief, whose predicate and criterion 10 exclude every entry on or before the bookmark. The patch records the limit in the threat model and chapter 5 but names no tracking issue. Decide whether to widen this slice or to make the fix a stated blocker of #232.

- NEEDS-HUMAN [human] — **High once #232 or #38 acts on the result (one entry answers for two rows, or a match is made past a hard hold): `src/autobook/pipeline/correlator.py:129-131` loses the `unverified` hold when the held entry is edited.**
  - Input and cause: the user or another ledger writer edits the narration of a hand-written entry that an `unverified` row matched, or removes a created entry's `autobook-id`.
  - What goes wrong: the hold is found only by comparing the claim with a candidate's current ID or hash. After the edit neither agrees, so another line matches the entry automatically. Proposal 0005 §8.2 says that an edit, a removed `autobook-id` or a lost identity "never releases it", and that every possible counterpart waits while the entry cannot be located.
  - Reproduced with synthetic contract objects: row P1 `unverified`, claiming hash `aaaa…` in Checking; line P2 of -42.90 EUR in the window. With the entry unedited, P2 is queued ("the entry is claimed by an unverified row"). With the narration changed (hash `bbbb…`), P2 is `match_existing`.
  - Why human: the brief defines this hold as `claims` joined to `unverified`, which cannot see a lost entry. The caller could queue when an `unverified` claim resolves to no entry, but that needs an input or rule the brief does not give. The limit is documented without a tracking issue.

## Checked, no finding

- **Copied `autobook-id`:** the duplicate-ID hold uses the ledger-wide count and looks at claimed candidates too (`correlator.py:127`), so a copy cannot hide behind the original's claim. Tested, including an original outside the window or at another amount.
- **Identical entries:** content hashes cover the date and postings, so hand-written copies fall in the same window and are queued as ambiguous (`correlator.py:147-174`). A match by hash therefore cannot rest on a duplicate the search did not see.
- **Two lines, one entry:** claims made in the call bind later lines of the same account and currency. Order is fixed by post date, then proposal ID, not by input order.
- **Wrong or narrow contract:** a line whose window was not asked for raises instead of reading as "no match" (`correlator.py:194-196`). The message is fixed text.
- **Forged or malformed bookmark:** only the reader's validated `bookmarks` are used; `invalid_bookmarks` filter nothing. A valid one moved forward by hand is believed by design (§11.3).
- **`Store.claims()`** (`src/autobook/staging.py:829-850`): the SQL is parameterised, each row gives at most one tuple, and match claims are unchanged. The added saved-destination condition covers rows the user turned into a create, which would otherwise leave their entry unclaimed.
- **Money:** integer cents in the search; `Decimal` built from text and compared only with zero. No float.
- **Privacy and boundary:** queue reasons are fixed strings, nothing is logged, and the module imports only `autobook.contracts`. Test data is synthetic.
- **Resource use:** time grows with the square of the number of lines and claims. Measured with as many claims as lines, all amounts distinct: 2,000 lines 0.4 s, 8,000 lines 8 s. Not out of proportion for real statements.
- **Test coverage:** the hostile and accidental cases above are tested, except the two findings, which no test pins.

Evidence limits: `beancount` and `pytest` are not installed here, so I did not re-run the test module. I relied on the frozen C4-verify log (70 of 79 red without the fix, green with it) and ran my reproductions directly against `correlator.match_existing`.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C3 Change — Approve using a saved account or split to infer a creator claim beyond the brief's create dispositions, and confirm the #229 boundary — a real `decide.record` run refused the match alone but accepted it when the unverified creator was reapproved in the same review (`src/autobook/staging.py:845`, `src/autobook/pipeline/decide.py:398`, `src/autobook/pipeline/decide.py:492`).
- [ ] C5 Causal adequacy — Keep the interim multi-currency source hold when the only eligible entry is already claimed — the reader-backed Travel EUR case queued while the entry was free, then returned no match after another row claimed it, sending the line toward classification despite the configured hold (`src/autobook/pipeline/correlator.py:132`, `tests/test_match_existing.py:830`).
- [ ] T5 Judgment — Confirm prior-art coverage for the affected paths — the brief records merged and closed-work searches for the correlator and staging, but the disposable target has one synthetic commit and no remotes, and the bundle gives no path-search record for the changed docs or tests (`brief.md`, Prior-art check).
- [ ] Validation — fitness-to-purpose — Decide whether the per-account claim policy and the documented limits are acceptable for this standalone slice — an edit to narration alone lifted an unverified hold, and a valid bookmark hid its listed in-transit counterpart. Both outcomes matter before #232 or the writer acts on the search results (`docs/design/architecture/05-building-block-view.md:860`, `src/autobook/pipeline/correlator.py:129`, `src/autobook/pipeline/correlator.py:202`).
- [ ] `src/autobook/pipeline/correlator.py:129`: **the hold of an `unverified` row is lost when its entry loses its `autobook-id`, and the entry is then matched automatically.** Proposal 0005 §8.2 says a removed `autobook-id` "never releases" the hold.
- [ ] `src/autobook/pipeline/correlator.py:203-207`: **a transfer's second side gets "no match" when the bookmark lists its entry as in transit.** §11.3 says such a counterpart posting "stays a candidate for this account's lines after the bookmark until one does" match it.
- [ ] **High once #232 or #38 acts on the result (a transfer booked from both statements): `src/autobook/pipeline/correlator.py:197-207` drops an entry that the bookmark itself lists as in transit.**
- [ ] **High once #232 or #38 acts on the result (one entry answers for two rows, or a match is made past a hard hold): `src/autobook/pipeline/correlator.py:129-131` loses the `unverified` hold when the held entry is edited.**
- [ ] **Phantom prerequisite #238.** The brief says `Depends on: 239, 240, 238, 31` and "bookmarks are #238, without which this slice must not ship". `dependency-state.json` lists `"238": {"exists": false, "state": null}`. Because the bundle is gated on an id that has no bundle, it will either strand or be treated as satisfied without being checked. The planner should either correct the id or drop the "must not ship" claim and record what replaces it. #239 and #240 are only `PLANNED`, not accepted, so this wave cannot start yet.
- [ ] **The bookmark filter is a hard rule, but the brief scopes it out and depends on it at the same time.** §8.2 (`sources/0005-beancount-ledger.md:1430-1432`) puts "dated after the source account's bookmark … never a new candidate" inside the search predicate. AGENTS.md says the same ("An entry dated on or before an account's bookmark is never a new match candidate"; review rubric *Ledger leads*). The brief's Scope still says "Out of scope: The bookmark filter (§11.3): the reader does not collect bookmarks yet", while its Ordering note says the slice must not ship without #238 (bookmarks). Both cannot hold. If #238 lands first, the predicate should filter on bookmarks and the success criterion needs a case for it. If #238 does not land first, the predicate as written breaks a MUST rule, and the human should approve that explicitly as a recorded deferral. Right now neither is the case.
- [ ] **The Falsifiability and plan-review text gate on an id that is not declared.** Falsifiability says "If #35 is not accepted, the flow never reaches this bundle (`Depends on: 35`)", and the plan-review response repeats "`Depends on: 35` gates this bundle." The actual `Depends on` line no longer has 35; it was split into 239/240/238. So the claim that the red leg measures this patch alone rests on a gate that does not exist. The text should name the ids that are actually declared and say what `$PDCA_VERIFY_BASE` must contain (the `existing` contract from #239 and the trade-evidence flag from #240). `src/autobook/book/reader.py` on `main` has no `existing` builder (only `read`/`load`/`_coa`/`_corpus_rows`…), so the base really does depend on them.
- [ ] **The creator-claim design does not say how `Store.claims()` recognises a creator, and the obvious implementation weakens `decide`'s G2 check.** `Store.claims()` (`src/autobook/staging.py:624-632`) reads staging only and cannot see the ledger, so "the row's proposal ID is the entry's `autobook-id`" cannot be checked there. The easy way to implement it is to add a `(S, C, proposal_id, proposal_id)` tuple for every `applied`/`unverified` row. That gives a row that *matched* an entry two tuples. `decide` folds claims into a dict keyed by proposal (`src/autobook/pipeline/decide.py:479-482`: `{proposal: (source, currency, entry) for … in facts.claims}`), so the last tuple wins and the row's real `matched_entry` claim can be silently dropped. That is a duplicate-claim regression on exactly the path this slice is meant to harden, and the brief rules out touching `decide.py`. The brief should state the staging condition for a creator claim (for example `matched_entry IS NULL`, or a create disposition) and add a red→green case: an `applied` *matched* row's claim is still refused by `decide.record` for a second row.
- [ ] **The success criterion does not check the regression that a wider `claims()` could cause.** Case 8 only checks that creator claims are added. Nothing checks that the set of claims `decide` already relied on survives unchanged: no row loses its match claim and no tuple is duplicated per proposal. Since `decide` is the only consumer (Impact section) and the change to it is indirect, add one assertion: for rows with `matched_entry`, `claims()` returns exactly the old tuples. Without it, the #229 fix (which is in effect a second logical change bundled here) can only be falsified in one direction.
- [ ] **(already raised by the brief; noting only that it is load-bearing)** The thread says "None or several → `queue`" (notes.json body) and AGENTS.md:299-300 says "An ambiguous or absent match is queued". The brief's "none → no match" goes against both, and it decides what cases 3, 5 and 6 assert ("gets no match"). If the human rejects that reading at sign-off, those three tests flip, so this needs to be settled before Do, not at Check.
- [ ] C1 Spec — Decide whether an unverified claim in the searching row’s own account must queue immediately — the brief requires a hold for any account but also subtracts same-account claims, and the reproduced `NO_MATCH` sends that row to classification (`brief.md:74`, `brief.md:94`, `src/autobook/pipeline/correlator.py:119`, `tests/test_match_existing.py:359`).
- [ ] C3 Change — Approve widening creator claims to rows with a saved account or split and a retained non-create disposition — otherwise a user-directed create can leave its entry available to a second claim, while the agreed staging condition names only `create` and `create_split` (`brief.md:78`, `src/autobook/pipeline/decide.py:398`, `src/autobook/staging.py:845`, `tests/test_match_existing.py:568`).
- [ ] T5 Judgment — Confirm the per-account claim change can ship with the same-review creator-claim case tracked in #229 — a review that includes the creator can still drop its claim during the duplicate check (`brief.md:109`, `brief.md:114`, `src/autobook/pipeline/decide.py:481`).
- [ ] `src/autobook/pipeline/correlator.py:119-127`: **should a line on a multi-currency source be queued when it has no free candidate?** Today it returns "no match" (reproduced), because the hold is reached only with exactly one free candidate. The brief's hold is on the line ("The line is queued … when … the source is configured with more than one currency"), and proposal 0005 `:1332-1342` has the user decide every such line, with claimed candidates shown. The brief's result table says "none → no match". The two readings conflict, so a decision is needed before #232 relies on this.
- [ ] `src/autobook/staging.py:845-847`: **`claims()` is wider than the condition the brief pins.** The brief specifies `disposition IN ('create', 'create_split')`. The patch also accepts any `applied` or `unverified` unmatched row with a saved `approved_account` or `approved_splits`. I could not break it, and the reason is sound: `decide`'s `create` outcome saves the destination without changing `disposition` (`src/autobook/pipeline/decide.py:398-404`), so the pinned condition would miss those rows. It still departs from an agreed condition and needs explicit acceptance.
- [ ] **High (a transfer booked from both statements), `src/autobook/pipeline/correlator.py:166`: the bookmark filter drops in-transit counterpart postings, which §11.3 keeps as candidates.**
- [ ] C3 Change — Confirm whether applied or unverified rows with a saved destination should reserve their ID when their disposition is outside `create` and `create_split` — this protects reviewed overrides and expands the creator predicate agreed in Plan. `brief.md:78`, `src/autobook/staging.py:845`, `src/autobook/pipeline/decide.py:398`
- [ ] T5 Judgment — Confirm merged and closed or rejected work by affected path — the brief records that search for the correlator and staging, and the single-commit target cannot corroborate the history or establish coverage of the other changed paths. `brief.md:53`
- [ ] `src/autobook/pipeline/correlator.py:116-120`: **removing an `autobook-id` releases both the creator's claim and the `unverified` hold.**
- [ ] `src/autobook/pipeline/correlator.py:113-114`: **the multi-currency-source hold is skipped when the line's only candidate is already claimed.**
- [ ] `src/autobook/staging.py:841-849`: **`claims()` is wider than the condition the brief pins.**
- [ ] **High once #232/#38 call the search (latent today); `src/autobook/pipeline/correlator.py:116`: the hard hold of an `unverified` row is lost when its entry loses its `autobook-id`.**
- [ ] C1 Spec — Confirm #238 lands before #36 ships — the verified base includes bookmarks, and the prerequisite is still open upstream. The matcher depends on that field to exclude reconciled entries (`src/autobook/contracts.py:674`, `src/autobook/pipeline/correlator.py:182`). [Bookmark PR #307](https://github.com/Ralphovi/autobook/pull/307)
- [ ] C3 Change — Confirm that a saved destination may establish a creator claim for an applied or unverified row whose disposition is still `queue` or `match_existing` — this extends the brief’s explicit predicate and affects whether `decide` refuses another claim. The existing typed create path can leave either disposition in place (`src/autobook/staging.py:845`, `src/autobook/pipeline/decide.py:398`, `tests/test_match_existing.py:771`).
- [ ] C5 Causal adequacy — Decide where to enforce proposal 0005 §8.2’s hold through identity loss before this search is wired into `propose` — removing only an unverified transfer’s ID let its second side match automatically in a reader-backed reproduction (`src/autobook/pipeline/correlator.py:114`, `docs/design/proposals/draft/0005-beancount-ledger.md:1478`).
- [ ] T5 Judgment — Sign off on the per-account and currency hard rule with #229 still open — in a review that includes the creator, `decide` can drop that creator’s claim and admit a second one (`AGENTS.md:284`, `src/autobook/pipeline/decide.py:492`). [Issue #229](https://github.com/Ralphovi/autobook/issues/229)
- [ ] `src/autobook/pipeline/correlator.py:182-191`: **the bookmark filter drops an in-transit counterpart, so a transfer that straddles a bookmark is not matched and can be booked twice.** Proposal 0005 §11.3 (`docs/design/proposals/draft/0005-beancount-ledger.md:2904-2906`) says a posting recorded in `autobook-in-transit` that no line of the account has matched "stays a candidate for this account's lines after the bookmark until one does".
- [ ] `src/autobook/pipeline/correlator.py:114-116`: **an ordinary edit releases the `unverified` hard hold, and the line is then matched automatically.** §8.2 (`0005-beancount-ledger.md:1482-1485`) says the hold "follows the write or the matched entry, not just its ID: an edit, a removed `autobook-id` or a lost identity never releases it".
- [ ] `src/autobook/pipeline/correlator.py:117-122`: **the multi-currency-source hold applies only when a free candidate is left.** For a source in `multi_currency_sources`, a line with no candidate, or whose only candidate another row claims, returns no match (both reproduced).
- [ ] **High once #232 or #38 calls the search (a line tied to the wrong entry, or booked twice); not reachable today.** `src/autobook/pipeline/correlator.py:114`: **an ordinary edit to an entry held by an `unverified` row releases the hard hold, and the line is then matched automatically.**

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass; passed: C4-ci (./engine/nox.sh gate), C4-verify (./engine/scripts/run-verify.sh), C4-testenv-collect (./engine/scripts/check-testenv-collect.sh).
- Unproven / needs manual run: T4-contribution (deferred); and anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: iterated-to-Plan
- Iteration delta (if iterating): Keep the round 4 code as the base: the gates pass and the search is sound. The same three points came back over several rounds because the brief leaves them open or contradicts proposal 0005. The brief must decide them: 1. Transfers across a bookmark: criterion 10 drops every entry on or before the bookmark, but 0005 §11.3 keeps an unmatched in-transit counterpart as a candidate (`src/autobook/pipeline/correlator.py:197-207`). Suggested: entries listed in `Bookmark.in_transit` stay candidates until matched. 2. Sources with more than one currency: the hold applies only where a free candidate is left (`src/autobook/pipeline/correlator.py:132`). The brief's hold and its result table disagree, 0005 §7 has the user decide every such line, and #232 criterion 14 relies on #36 queueing every one. Suggested: queue every line of such a source with that hold's reason, with or without a candidate, checked first. 3. The hold of an `unverified` row is lost when its entry is edited or loses its `autobook-id` (`src/autobook/pipeline/correlator.py:129-131`), against 0005 §8.2. Decide: queue possible counterparts when the held entry cannot be found by ID or hash, or name an issue that blocks #232 and #38. The planned #298 screen does not cover entries without an `autobook-id`. Also adopt in the brief the wider `Store.claims()` condition, which counts applied or unverified rows with a saved destination (`src/autobook/staging.py:845`): `decide` leaves `disposition` unchanged when it approves a create.
- By / date: Eduard Ralph / 2026-12-24

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 6 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
