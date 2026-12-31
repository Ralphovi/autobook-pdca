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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (39 of 45 failed), green with it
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

Review issue #36’s standalone search for existing ledger entries and its per-source-account, per-currency claims, which prevent duplicate bookings.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Decide whether an unverified claim in the searching row’s own account must queue immediately — the brief requires a hold for any account but also subtracts same-account claims, and the reproduced `NO_MATCH` sends that row to classification (`brief.md:74`, `brief.md:94`, `src/autobook/pipeline/correlator.py:119`, `tests/test_match_existing.py:359`). |
| C2 Reproduction (red pre-fix) | PASS | With the two production files stashed, 39 of 45 tests failed in their bodies. Search cases reached the missing `Line` API, creator cases exposed missing claims, and six guards passed (`tests/test_match_existing.py:246`, `tests/test_match_existing.py:564`, `gate-logs/C4-verify.log:1880`). |
| C3 Change | NEEDS-HUMAN | Approve widening creator claims to rows with a saved account or split and a retained non-create disposition — otherwise a user-directed create can leave its entry available to a second claim, while the agreed staging condition names only `create` and `create_split` (`brief.md:78`, `src/autobook/pipeline/decide.py:398`, `src/autobook/staging.py:845`, `tests/test_match_existing.py:568`). |
| C4 Verification (red→green) | PASS | Restoring the patch passed all 45 bundle tests and 19 boundary tests locally. The frozen full gate passed 3,330 tests, and local host collection and frozen container collection each found 3,342 tests. Sandbox socket restrictions affected the local full run (`gate-logs/C4-verify.log:10`, `gate-logs/C4-ci.log:121`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Restore the ambiguity hold when one row has both a hash and an ID claim on the same entry — in the local reproduction, counting both concealed an unrelated duplicate and let the search choose a different entry automatically (`src/autobook/pipeline/correlator.py:90`, `src/autobook/pipeline/correlator.py:117`, `src/autobook/pipeline/correlator.py:170`). |
| T1 Structure | PASS | The reader supplies ledger facts and the correlator can reuse the same source-account predicate at future rechecks without taking on ledger I/O. All 19 import-boundary tests passed (`src/autobook/book/reader.py:253`, `src/autobook/pipeline/correlator.py:23`, `src/autobook/pipeline/correlator.py:139`). |
| T2 Shape | PASS | Queue messages disclose no entry details. The threat-model update covers the new automatic-match surface and passed the path-touch gate (`src/autobook/pipeline/correlator.py:30`, `.oss-scanner/threat_model.md:365`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | Real Beancount reads and SQLite staging exercised integer-cents matching, source currency, the date boundary and bookmarks through the direct search, the runtime entry point for this slice (`tests/test_match_existing.py:293`, `tests/test_match_existing.py:371`, `tests/test_match_existing.py:629`, `gate-logs/C4-verify.log:12`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution gate deferred its substantive audit to publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm the per-account claim change can ship with the same-review creator-claim case tracked in #229 — a review that includes the creator can still drop its claim during the duplicate check (`brief.md:109`, `brief.md:114`, `src/autobook/pipeline/decide.py:481`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether this standalone search is fit for later `propose` and apply integration once the ambiguity defect and hold precedence are resolved — an automatic choice can misassociate a statement line with a ledger entry (`src/autobook/pipeline/correlator.py:65`, `src/autobook/pipeline/correlator.py:117`, `docs/design/architecture/05-building-block-view.md:837`). |

### Evidence for sign-off

- **Ambiguity reproduced on the patched target.** Stage same-account, same-amount lines at day 0, day 5 and day 12. Give the first row the hash claim on a day-1 entry, then add a valid `autobook-id` to that entry. Give the day-12 row the hash claim on a day-9 entry, then add an identical copy of the day-9 entry and a distinct day-8 entry of the same amount. Searching the day-5 row alone returned `queue` with `ambiguous match`. Searching day 0 and day 5 together matched day 0 by the new ID and returned `match_existing` for the distinct day-8 entry. The day-9 ambiguity still exists. The existing duplicate-copy test exercises one claim key in isolation (`tests/test_match_existing.py:432`).
- **Unverified hold reproduced on the patched target.** With an unverified A-side creator and a second matching A line, the search returned `(None, None, None)` for that line and queued the B side with `the entry is claimed by an unverified row`. The bundle test explicitly expects both outcomes. The proposal describes an unverified claim as a hard hold and distinguishes match selection from create screens (`tests/test_match_existing.py:359`, `docs/design/proposals/draft/0005-beancount-ledger.md:1471`).
- **Gate evidence and host limits.** The local `nox -s gate` passed format, lint, types, licences, spelling and docs. Its suite reported 3,212 passes and 118 socket permission failures or setup errors. The frozen full suite passed, and the frozen Docker gate imported the whole suite in the book image. Docker socket access was unavailable locally. A local collection with runtime dependencies and pytest reproduced the image’s 3,342 tests. The red and green legs exercised the prerequisite reader contracts on the supplied folded base. The brief’s earlier zero-tests caveat did not occur (`brief.md:29`, `gate-logs/C4-ci.log:121`, `gate-logs/C4-ci.log:151`, `gate-logs/C4-testenv-collect.log:10`, `gate-logs/C4-testenv-collect.log:41`, `gate-logs/C4-verify.log:1881`).
- **Prior art by affected path.** The merged skeleton introduced the correlator and skeleton test, #225 touched staging, the skeleton test, chapter 5 and the threat model, and #164 established the current threat-model baseline. `tests/test_match_existing.py` is new against the supplied base. GitHub searches for closed issues and closed-unmerged PRs by the affected paths found no rejected overlapping implementation. The open #305 also touches the threat model and concerns keeping a held choice at `decide` when a copy appears. Its apply-time rule still queues an ambiguous choice. [Skeleton commit](https://github.com/Ralphovi/autobook/commit/23ce73fbd9550c23d0dcfa3cf5873cf46f5ef11a), [PR #225](https://github.com/Ralphovi/autobook/pull/225), [PR #164](https://github.com/Ralphovi/autobook/pull/164), [PR #305](https://github.com/Ralphovi/autobook/pull/305).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 36, `match_existing` search and claims

**Outcome: the red→green evidence holds. The fix has one confirmed fail-open case, which can lead to a double booking.** I re-ran everything on a scratch copy of the target (Python 3.13, beancount 3.2.3).

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/correlator.py:113-120`: **an entry carrying a copied `autobook-id` is reported as "no match" instead of queued.** The duplicate-ID hold (`:128`) is checked only on the one *free* candidate, after claims have removed the others. The leftover-copy check (`:117`) counts only copies inside this line's window and at this line's amount.
  - Reproduced: checking row R1 is `applied` and created an entry (day 0, −42.90, `autobook-id` = R1). The user copies that entry for a second payment on day 6 and leaves the ID in. The search for the day-6 line returns `(None, None, None)`, although `existing.ids` gives that ID a count of 2.
  - The same happens when the original has another amount (−10.00 on day 0, the copy −42.90 on day 1).
  - With the copy on day 1 at the same amount, the result is `queue`, "ambiguous match". So the outcome depends on where the *original* falls.
  - "No match" sends the line to classification, and the payment can be booked twice. Proposal 0005 `:1851-1855` states the rule for a create's screen at apply: an entry whose identity resolves to more than one ledger entry "is a candidate whatever its claim, so a copied applied entry queues … instead of hiding behind the original's claim". That later screen is not built, so nothing catches this today.
  - Suggested fix: queue when any candidate in `taken` has its claim key in `duplicated`. `tests/test_match_existing.py:470` covers only an unclaimed copy; add the claimed case.

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/correlator.py:124`: **a row's own `unverified` claim holds the row.** `waiting` does not exclude `line.proposal_id`, while `claimed` (`:105-110`) does. Reproduced: an `unverified` row with `matched_entry` = its only candidate returns `queue`, "the entry is claimed by an unverified row", where the row is itself. The brief says "A row never excludes its own candidate" and wants the predicate reusable by the writer (#38) in recovery, where `unverified` rows are searched again; such a row could never pass. `test_a_row_never_excludes_its_own_candidate` tries only `approved`. Exclude the line's own proposal, or document that callers must.

- NEEDS-HUMAN [impl] — `tests/test_match_existing.py:443-453`: **criterion 6's "post date first" order is not pinned.** Changing the sort at `correlator.py:87` to `proposal_id` alone leaves all 41 tests in the module green. `stage()` always creates the earlier-dated line first, so ID order and date order agree. Stage the later-dated line first so that they disagree.

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/correlator.py:157-161,170-173` and `src/autobook/staging.py:847`: **other branches whose removal no test notices.** Each of these mutations left all 41 tests green:
  - ignoring the bookmark's *account*, so a bookmark on Savings would hide Checking entries (a wrong "no match");
  - dropping the content hash from `_keys`, although its docstring describes a behaviour that depends on it;
  - dropping `approved_splits IS NOT NULL` from `claims()`;
  - counting zero net movements as a second currency.

- NEEDS-HUMAN [human] — `src/autobook/pipeline/correlator.py:119-127`: **should a line on a multi-currency source be queued when it has no free candidate?** Today it returns "no match" (reproduced), because the hold is reached only with exactly one free candidate. The brief's hold is on the line ("The line is queued … when … the source is configured with more than one currency"), and proposal 0005 `:1332-1342` has the user decide every such line, with claimed candidates shown. The brief's result table says "none → no match". The two readings conflict, so a decision is needed before #232 relies on this.

- NEEDS-HUMAN [human] — `src/autobook/staging.py:845-847`: **`claims()` is wider than the condition the brief pins.** The brief specifies `disposition IN ('create', 'create_split')`. The patch also accepts any `applied` or `unverified` unmatched row with a saved `approved_account` or `approved_splits`. I could not break it, and the reason is sound: `decide`'s `create` outcome saves the destination without changing `disposition` (`src/autobook/pipeline/decide.py:398-404`), so the pinned condition would miss those rows. It still departs from an agreed condition and needs explicit acceptance.

## Attempted and not refuted

- **Red→green proof.** Reproduced: 45 pass with the fix; 39 fail and 6 pass with `correlator.py` and `staging.py` reverted, matching `gate-logs/C4-verify.log`. The tests use the production `propose`, store, reader and `decide.record`. 33 of the 39 failures are only `AttributeError` on the missing `correlator.Line`, which the brief allows. That red leg shows the function was absent, not that each rule is tested, so the mutation results above matter more. The other 6 fail on the `claims()` assertion.
- **Claims already in force (criterion 8b).** No duplicate or changed tuple for a matched row.
- **Other claim and window rules.** Mutations of the ±5-day window, the claim's account, the claim's currency, the bookmark's currency, the proposal-ID tiebreak, the identical-copy check and the release of skipped or rejected lines were all caught.
- **Transfers.** The second side matches the created entry once, and a second line of the creator's account does not take it.
- **Boundary and privacy.** The correlator imports no `beancount`, and queue reasons are fixed text.

<!-- pdca:leaf-complete -->

### Advisory — security-review

**Attacker-reachable inputs this diff touches:** the date, amount and currency of staged OFX lines (converter or bank), and ledger entries written by the user or an editor, including copied `autobook-id` metadata and bookmark directives. No memo, payee, document, model or network input reaches the new code.

Nothing calls `match_existing` yet, so neither finding can change a ledger today. The severities are what each becomes once #232 and #38 call the search. Both were reproduced in a scratch copy of the target with synthetic data, through the patch's own test helpers.

- NEEDS-HUMAN [impl] — **High (a row booked twice), `src/autobook/pipeline/correlator.py:117-128`: a copied `autobook-id` hides the entry that evidences the line.**
  - **Input and who controls it:** the user or their editor duplicates an entry Autobook created, metadata included, and changes its date (a recurring payment, for example).
  - **What goes wrong:** the copy carries the first row's ID, which the new creator claim in `Store.claims()` (`src/autobook/staging.py:829`) holds for that account, so the copy counts as `taken`. The leftover check at `:117` compares only entries inside the ±5-day window. With the original outside it, one taken entry meets one claim, and `:119` returns "no match". The duplicated-ID hold at `:128` looks only at a free candidate, so it never runs. The line goes on to classification as a new booking although the ledger already holds it.
  - **Reproducer:** row 1 (10 March, -42.90) is `applied` with disposition `create`. The ledger holds its entry and a copy with the same `autobook-id` dated 25 March. Searching a -42.90 line of 25 March returns `(None, None, None)`. With the copy and line on 13 March instead, the result is `queue`, "ambiguous match".
  - **Backstop:** proposal 0005 §10.3 (`docs/design/proposals/draft/0005-beancount-ledger.md:1851-1856`) has the writer treat such an entry as a candidate "whatever its claim", but that writer is not built.
  - **Fix:** queue when any `taken` candidate's claim key is in `duplicated`. Add this case to the tests: `test_an_autobook_id_two_entries_carry_holds_the_match` covers only an unclaimed ID.

- NEEDS-HUMAN [human] — **High (a transfer booked from both statements), `src/autobook/pipeline/correlator.py:166`: the bookmark filter drops in-transit counterpart postings, which §11.3 keeps as candidates.**
  - **Input and who controls it:** ordinary bank timing. Savings' statement books a transfer on 10 March, checking's bookmark moves to 10 March, and checking's own line arrives on 12 March. No mistake or attacker is needed.
  - **What goes wrong:** the filter removes every entry dated on or before `through_date` and never reads `Bookmark.in_transit` (`src/autobook/contracts.py:606`). The second side gets "no match" and can be proposed as a new booking.
  - **Reproducer:** the ledger holds the transfer entry of 10 March, created by the savings row, and a valid checking bookmark of 10 March whose `autobook-in-transit` names that entry. Searching checking's -100.00 line of 12 March returns `(None, None, None)`. Without the bookmark it returns `match_existing` with that entry's ID.
  - **Why a human decides:** the texts conflict. Brief criterion 10, §8.2 and `AGENTS.md:343` filter without exception. §11.3 (`docs/design/proposals/draft/0005-beancount-ledger.md:2904-2907`) says such a posting "stays a candidate for this account's lines after the bookmark until one does". Either exempt the identities in `in_transit` here, with a test, or track it as a condition on #232.

**Checked, no finding**

- **Window, amount and currency:** the function re-applies the ±5 days itself. A contract that does not cover a line's window raises an error instead of answering "no match". Amounts are integer cents or `Decimal`, with no float.
- **Claims:** they are kept per source account and currency, and two lines of one call cannot take the same entry. Identical entries with one claim queue. An entry matched by content hash stays claimed after it gains an `autobook-id`.
- **`Store.claims()`:** the SQL is parameterised and yields at most one claim per row. Matched rows' claims are unchanged. The case where `decide` drops a creator's claim is already tracked on #229 and is not raised here.
- **Privacy:** queue reasons and the error message are fixed text, with no memo, account or amount. The test data is synthetic.
- **Boundary:** `correlator.py` imports only `autobook.contracts` and the standard library, never `beancount`.
- **Test run:** `tests/test_match_existing.py` passes in the scratch copy. The full gate was not re-run; its frozen log reports a pass.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Decide whether an unverified claim in the searching row’s own account must queue immediately — the brief requires a hold for any account but also subtracts same-account claims, and the reproduced `NO_MATCH` sends that row to classification (`brief.md:74`, `brief.md:94`, `src/autobook/pipeline/correlator.py:119`, `tests/test_match_existing.py:359`).
- [ ] C3 Change — Approve widening creator claims to rows with a saved account or split and a retained non-create disposition — otherwise a user-directed create can leave its entry available to a second claim, while the agreed staging condition names only `create` and `create_split` (`brief.md:78`, `src/autobook/pipeline/decide.py:398`, `src/autobook/staging.py:845`, `tests/test_match_existing.py:568`).
- [ ] C5 Causal adequacy — Restore the ambiguity hold when one row has both a hash and an ID claim on the same entry — in the local reproduction, counting both concealed an unrelated duplicate and let the search choose a different entry automatically (`src/autobook/pipeline/correlator.py:90`, `src/autobook/pipeline/correlator.py:117`, `src/autobook/pipeline/correlator.py:170`).
- [ ] T5 Judgment — Confirm the per-account claim change can ship with the same-review creator-claim case tracked in #229 — a review that includes the creator can still drop its claim during the duplicate check (`brief.md:109`, `brief.md:114`, `src/autobook/pipeline/decide.py:481`).
- [ ] Validation — fitness-to-purpose — Decide whether this standalone search is fit for later `propose` and apply integration once the ambiguity defect and hold precedence are resolved — an automatic choice can misassociate a statement line with a ledger entry (`src/autobook/pipeline/correlator.py:65`, `src/autobook/pipeline/correlator.py:117`, `docs/design/architecture/05-building-block-view.md:837`).
- [ ] `src/autobook/pipeline/correlator.py:113-120`: **an entry carrying a copied `autobook-id` is reported as "no match" instead of queued.** The duplicate-ID hold (`:128`) is checked only on the one *free* candidate, after claims have removed the others. The leftover-copy check (`:117`) counts only copies inside this line's window and at this line's amount.
- [ ] `src/autobook/pipeline/correlator.py:124`: **a row's own `unverified` claim holds the row.** `waiting` does not exclude `line.proposal_id`, while `claimed` (`:105-110`) does. Reproduced: an `unverified` row with `matched_entry` = its only candidate returns `queue`, "the entry is claimed by an unverified row", where the row is itself. The brief says "A row never excludes its own candidate" and wants the predicate reusable by the writer (#38) in recovery, where `unverified` rows are searched again; such a row could never pass. `test_a_row_never_excludes_its_own_candidate` tries only `approved`. Exclude the line's own proposal, or document that callers must.
- [ ] `tests/test_match_existing.py:443-453`: **criterion 6's "post date first" order is not pinned.** Changing the sort at `correlator.py:87` to `proposal_id` alone leaves all 41 tests in the module green. `stage()` always creates the earlier-dated line first, so ID order and date order agree. Stage the later-dated line first so that they disagree.
- [ ] `src/autobook/pipeline/correlator.py:157-161,170-173` and `src/autobook/staging.py:847`: **other branches whose removal no test notices.** Each of these mutations left all 41 tests green:
- [ ] `src/autobook/pipeline/correlator.py:119-127`: **should a line on a multi-currency source be queued when it has no free candidate?** Today it returns "no match" (reproduced), because the hold is reached only with exactly one free candidate. The brief's hold is on the line ("The line is queued … when … the source is configured with more than one currency"), and proposal 0005 `:1332-1342` has the user decide every such line, with claimed candidates shown. The brief's result table says "none → no match". The two readings conflict, so a decision is needed before #232 relies on this.
- [ ] `src/autobook/staging.py:845-847`: **`claims()` is wider than the condition the brief pins.** The brief specifies `disposition IN ('create', 'create_split')`. The patch also accepts any `applied` or `unverified` unmatched row with a saved `approved_account` or `approved_splits`. I could not break it, and the reason is sound: `decide`'s `create` outcome saves the destination without changing `disposition` (`src/autobook/pipeline/decide.py:398-404`), so the pinned condition would miss those rows. It still departs from an agreed condition and needs explicit acceptance.
- [ ] **High (a row booked twice), `src/autobook/pipeline/correlator.py:117-128`: a copied `autobook-id` hides the entry that evidences the line.**
- [ ] **High (a transfer booked from both statements), `src/autobook/pipeline/correlator.py:166`: the bookmark filter drops in-transit counterpart postings, which §11.3 keeps as candidates.**
- [ ] **Phantom prerequisite #238.** The brief says `Depends on: 239, 240, 238, 31` and "bookmarks are #238, without which this slice must not ship". `dependency-state.json` lists `"238": {"exists": false, "state": null}`. Because the bundle is gated on an id that has no bundle, it will either strand or be treated as satisfied without being checked. The planner should either correct the id or drop the "must not ship" claim and record what replaces it. #239 and #240 are only `PLANNED`, not accepted, so this wave cannot start yet.
- [ ] **The bookmark filter is a hard rule, but the brief scopes it out and depends on it at the same time.** §8.2 (`sources/0005-beancount-ledger.md:1430-1432`) puts "dated after the source account's bookmark … never a new candidate" inside the search predicate. AGENTS.md says the same ("An entry dated on or before an account's bookmark is never a new match candidate"; review rubric *Ledger leads*). The brief's Scope still says "Out of scope: The bookmark filter (§11.3): the reader does not collect bookmarks yet", while its Ordering note says the slice must not ship without #238 (bookmarks). Both cannot hold. If #238 lands first, the predicate should filter on bookmarks and the success criterion needs a case for it. If #238 does not land first, the predicate as written breaks a MUST rule, and the human should approve that explicitly as a recorded deferral. Right now neither is the case.
- [ ] **The Falsifiability and plan-review text gate on an id that is not declared.** Falsifiability says "If #35 is not accepted, the flow never reaches this bundle (`Depends on: 35`)", and the plan-review response repeats "`Depends on: 35` gates this bundle." The actual `Depends on` line no longer has 35; it was split into 239/240/238. So the claim that the red leg measures this patch alone rests on a gate that does not exist. The text should name the ids that are actually declared and say what `$PDCA_VERIFY_BASE` must contain (the `existing` contract from #239 and the trade-evidence flag from #240). `src/autobook/book/reader.py` on `main` has no `existing` builder (only `read`/`load`/`_coa`/`_corpus_rows`…), so the base really does depend on them.
- [ ] **The creator-claim design does not say how `Store.claims()` recognises a creator, and the obvious implementation weakens `decide`'s G2 check.** `Store.claims()` (`src/autobook/staging.py:624-632`) reads staging only and cannot see the ledger, so "the row's proposal ID is the entry's `autobook-id`" cannot be checked there. The easy way to implement it is to add a `(S, C, proposal_id, proposal_id)` tuple for every `applied`/`unverified` row. That gives a row that *matched* an entry two tuples. `decide` folds claims into a dict keyed by proposal (`src/autobook/pipeline/decide.py:479-482`: `{proposal: (source, currency, entry) for … in facts.claims}`), so the last tuple wins and the row's real `matched_entry` claim can be silently dropped. That is a duplicate-claim regression on exactly the path this slice is meant to harden, and the brief rules out touching `decide.py`. The brief should state the staging condition for a creator claim (for example `matched_entry IS NULL`, or a create disposition) and add a red→green case: an `applied` *matched* row's claim is still refused by `decide.record` for a second row.
- [ ] **The success criterion does not check the regression that a wider `claims()` could cause.** Case 8 only checks that creator claims are added. Nothing checks that the set of claims `decide` already relied on survives unchanged: no row loses its match claim and no tuple is duplicated per proposal. Since `decide` is the only consumer (Impact section) and the change to it is indirect, add one assertion: for rows with `matched_entry`, `claims()` returns exactly the old tuples. Without it, the #229 fix (which is in effect a second logical change bundled here) can only be falsified in one direction.
- [ ] **(already raised by the brief; noting only that it is load-bearing)** The thread says "None or several → `queue`" (notes.json body) and AGENTS.md:299-300 says "An ambiguous or absent match is queued". The brief's "none → no match" goes against both, and it decides what cases 3, 5 and 6 assert ("gets no match"). If the human rejects that reading at sign-off, those three tests flip, so this needs to be settled before Do, not at Check.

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
- Iteration delta (if iterating): Auto-iterate (round 1): rebuilding for the implementation-level findings — C5 Causal adequacy — Restore the ambiguity hold when one row has both a hash and an ID claim on the same entry — in the local reproduction, counting both concealed an unrelated duplicate and let the search choose a different entry automatically (`src/autobook/pipeline/correlator.py:90`, `src/autobook/pipeline/correlator.py:117`, `src/autobook/pipeline/correlator.py:170`).; `src/autobook/pipeline/correlator.py:113-120`: **an entry carrying a copied `autobook-id` is reported as "no match" instead of queued.** The duplicate-ID hold (`:128`) is checked only on the one *free* candidate, after claims have removed the others. The leftover-copy check (`:117`) counts only copies inside this line's window and at this line's amount.; `src/autobook/pipeline/correlator.py:124`: **a row's own `unverified` claim holds the row.** `waiting` does not exclude `line.proposal_id`, while `claimed` (`:105-110`) does. Reproduced: an `unverified` row with `matched_entry` = its only candidate returns `queue`, "the entry is claimed by an unverified row", where the row is itself. The brief says "A row never excludes its own candidate" and wants the predicate reusable by the writer (#38) in recovery, where `unverified` rows are searched again; such a row could never pass. `test_a_row_never_excludes_its_own_candidate` tries only `approved`. Exclude the line's own proposal, or document that callers must.; `tests/test_match_existing.py:443-453`: **criterion 6's "post date first" order is not pinned.** Changing the sort at `correlator.py:87` to `proposal_id` alone leaves all 41 tests in the module green. `stage()` always creates the earlier-dated line first, so ID order and date order agree. Stage the later-dated line first so that they disagree.; `src/autobook/pipeline/correlator.py:157-161,170-173` and `src/autobook/staging.py:847`: **other branches whose removal no test notices.** Each of these mutations left all 41 tests green:; **High (a row booked twice), `src/autobook/pipeline/correlator.py:117-128`: a copied `autobook-id` hides the entry that evidences the line.**. Deferred, not addressed here: 12 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-24

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 6 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
