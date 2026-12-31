# Result — issue 36 / match-existing-search-and-claims

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: The pipeline can tell, for each staged line, whether it is already in the ledger. The correlator's search looks in the line's **source** account in the `existing` contract and returns one result per line: exactly one unclaimed candidate → `match_existing` with the entry's claim key; several, or a hold → `queue` with a fixed reason; none → no match, and classification decides. Claims are per source account and currency, and come from rows that **matched** an entry and rows that **created** one, so a transfer's second side matches the entry its first side created, exactly once.
- Success criterion: The test module proves the following through `autobook.pipeline.correlator.match_existing`, on a synthetic ledger read by the reader and a staging store, both under `tmp_path`. Lines are staged with synthetic OFX through `autobook propose`, and statuses are set through the store. Cases 1 to 9 hold in round 4 and must stay green; cases 10 and 11 are what this round changes.
  1. **One, none, several.** One hand-written entry of the same amount and currency within ±5 days → `match_existing` with its content hash. No candidate → no match, not `queue`. Two → `queue`, "ambiguous match", no claim key. The same number in another currency is not a candidate.
  2. **Transfer.** An entry whose `autobook-id` is the proposal ID of an `applied` row of account A, with postings in A and B: a B line of the matching amount matches it (claim key = that ID). A second B line of that amount in the same call does not, and neither does a pending A line.
  3. **Claims.** An entry claimed for the same source account and currency by another `pending`, `approved` or `applied` row is not a candidate. One claimed by a `skipped` or `rejected` row is. A claim of another account or currency takes nothing. A row's own claim never excludes or holds its own candidate.
  4. **Order.** Lines of one call are searched by post date, then proposal ID. A match claims its entry for the lines after it, also when the matched line is `skipped` or `rejected`. No two lines of one account and currency get the same entry.
  5. **Identical entries.** Where a claim by content hash takes one of several entries with that hash, the line is queued "ambiguous match", never matched to the other one.
  6. **Holds**, one test each: an `autobook-id` that is on more than one entry in the ledger, also where the original is claimed; an entry claimed by another row that is `unverified`, of any account, the line's own account included; an entry that moves more than one currency; trade evidence.
  7. **Own search.** Each line reads the answer to its own account, currency, amount and window. A contract that answers no such search raises `ValueError`. A line of 0.00 needs no search and gets no match. Lines of a multi-currency source are the exception to both (case 11).
  8. **`staging.Store.claims()`** returns the created entry (the proposal ID) of a create that is `applied` or `unverified`, under the condition in Design, *Claims*. `decide.record` then refuses a second claim of it in the same account. For every row with `matched_entry` it returns exactly the tuple it returned before, and no proposal ID appears in two tuples.
  9. `tests/test_skeleton.py` passes with `autobook.pipeline.correlator` in `IMPLEMENTED`, and `correlate_transfers` is still the zero-argument stub that raises `NotImplementedError`.
  10. **Bookmark and postings in transit.** The ledger holds a valid `custom "autobook-reconciled"` directive for the line's account and currency.
     - An entry dated on or before `through_date` is not a candidate if the directive lists neither its claim key nor its content hash. One dated after it is.
     - An entry dated on or before it that `autobook-in-transit` lists **is** a candidate. Tested for a transfer's second side (listed by `autobook-id`, claimed only for the other account), for a hand-written entry (listed by content hash), and for an entry listed by content hash that has gained an `autobook-id` since. Each gives `match_existing`.
     - Every other rule applies to a listed entry as to any candidate: claimed by another row of the account → no match; claimed by an `unverified` row → `queue` with that hold's reason; beside a second free candidate → "ambiguous match"; outside ±5 days → no match.
     - Two identical hand-written entries on or before it, whose shared hash is listed once: both stay candidates → "ambiguous match". The list holds identities, not occurrences, so it cannot say which of them is in transit.
     - A bookmark of another account, or of the same account in another currency, filters nothing, and its list keeps nothing.
  11. **Source with more than one currency.** Every line of a source in `multi_currency_sources` is `queue` with the reason "the source account has more than one currency". One test each: one free candidate; only a candidate another row claims; several candidates; an entry with a duplicated ID; no candidate; an amount of 0.00; a contract that answers no search for the line, which here raises no `ValueError`. Such a line claims nothing in the call. A line of another source in the same call is unaffected.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: The search `match_existing` in `src/autobook/pipeline/correlator.py`, the claim lookup `Store.claims()` in `src/autobook/staging.py`, the correlator's move into `IMPLEMENTED` in `tests/test_skeleton.py`, and the documents that describe them (Design, *Documents*). / out of scope, each with its own home:
  - Calling the search from `autobook propose` and recording its results: #232.
  - Searching again at apply, in the read-back and in recovery: #38. Keep the predicate one function the writer can call.
  - An `unverified` row's hold on an entry that was edited or lost its `autobook-id`: #302 and #38 (*Known limits*).
  - Writing the bookmark and its in-transit list, and noticing that a listed entry was edited: #274 (*Known limits*).
  - The wording of "absent → queue" in AGENTS.md, 0005 and ch.8: #308 (*Decisions already made*).
  - Transfer pairing (#297), the screen against booked transfers (#298), the FX-leg gate and claim-blind candidates (#128), trade screens (#127), candidate lines in the review file (#299).
  - Creator claims that `decide._check_claims` drops for a row decided in the same file (`src/autobook/pipeline/decide.py:481-506`): #229. Do does not edit `decide.py`.
  - The reader, the `existing` contract, AGENTS.md, any proposal or specification, and any write to the ledger or to `proposals`.

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: new-feature
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (98 of 107 failed), green with it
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

Review #36’s source-account ledger matching and claims, including in-transit bookmark entries and the hold on every line of a multi-currency source.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The criteria pin down when a line matches, queues, or goes to classification, including the bookmark and multi-currency cases and the boundaries with the follow-up work. `brief.md:13` `brief.md:23` `brief.md:36` |
| C2 Reproduction (red pre-fix) | PASS | With the two production files stashed, 98 of 107 tests failed in their bodies, reproducing the missing search and missing creator claims. `tests/test_match_existing.py:319` `tests/test_match_existing.py:978` `gate-logs/C4-verify.log:4835` |
| C3 Change | PASS | The search and claim lookup stay within the agreed slice. The transfer test shows that the creating account’s claim leaves the receiving side eligible exactly once, and the existing decision path exercises the same-account refusal. `tests/test_match_existing.py:1118` `tests/test_match_existing.py:978` |
| C4 Verification (red→green) | PASS | All 107 tests passed after restoring the production files. The frozen full suite and container collection passed, and the local full-suite failures were confined to Paperless tests denied sockets by this sandbox. `gate-logs/C4-verify.log:4837` `gate-logs/C4-ci.log:122` `gate-logs/C4-testenv-collect.log:41` |
| C5 Causal adequacy | PASS | The bookmark predicate keeps unevidenced counterpart postings eligible, so a transfer can still match across the cutoff. The multi-currency decision comes before candidate lookup, keeping both conversion legs out of classification even when a search has no answer. `src/autobook/pipeline/correlator.py:91` `src/autobook/pipeline/correlator.py:226` `tests/test_match_existing.py:914` |
| T1 Structure | PASS | Ledger interpretation stays in the ledger package, and the correlator receives typed facts while staging owns the stored claim lookup. The import boundary and skeleton checks passed. `src/autobook/pipeline/correlator.py:22` `src/autobook/staging.py:829` `tests/test_skeleton.py:69` |
| T2 Shape | FAIL | The threat model and architecture overstate when edits release a hold or remove a listed candidate. A synthetic edit to both date and narration kept the same ID in the search window and preserved both protections. `.oss-scanner/threat_model.md:379` `docs/design/architecture/05-building-block-view.md:869` |
| T3 Runtime | PASS | The exercised path used the real reader and staging store with synthetic OFX. It preserved date and proposal-ID ordering and kept the other account’s transfer match available when the multi-currency line queued. `tests/test_match_existing.py:637` `tests/test_match_existing.py:652` `tests/test_match_existing.py:927` |
| T4 Contribution | N/A | The contribution gate ran and deferred because the PR description had yet to be drafted. The substantive audit runs at publish. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN | Confirm the affected-file prior art in merged history and closed or rejected work, including both test paths — the brief records the five production and documentation paths, and the supplied snapshot has only the synthetic base commit. `brief.md:52` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Sign off on the per-account claim rule and on this slice’s reliance on #274 for cross-bookmark transfer protection — the exercised fixture hand-writes the in-transit list, so it cannot establish that the future writer will record an unmatched counterpart. `brief.md:98` `brief.md:125` `tests/test_match_existing.py:1125` |

### Evidence and caveats

- The target matches the supplied patch over the integration base. The local host rerun kept the tests in place and stashed only the production changes. It reproduced 98 failures and nine passes before restoration, then 107 passes.
- An in-memory rollback of the two behaviors described for round 4 produced 22 failures and 85 passes, including failures for the listed transfer, the hash that later gains an ID, and the multi-currency line without a search. The round 4 source was outside the supplied bundle, so this run measures the tests’ sensitivity to those two behaviors. `brief.md:30` `brief.md:59`
- The local nox run passed format, lint, types, licences, typos, and docs. Its test session passed 3,274 tests, with one failure and 117 setup errors from socket permissions in the unchanged Paperless suite. The frozen nox run passed 3,392 tests. Local collection found 3,407 tests. Docker access was denied locally, and the frozen container log shows 3,404 collected. `tests/test_paperless.py:238` `tests/test_paperless.py:788` `gate-logs/C4-ci.log:122` `gate-logs/C4-testenv-collect.log:41`
- The changed-path check independently confirmed the threat-model update, as did the frozen scanner. The content finding is narrower. Changing the date by one day within the window and changing the narration preserved `match_existing` for the ID listed in transit. With another row holding that ID as unverified, the same edited entry returned `queue` with the unverified reason. The edit limits depend on whether the lookup still resolves the stored key within the search window. `gate-logs/T2-threat-model.log:10` `src/autobook/pipeline/correlator.py:140` `src/autobook/pipeline/correlator.py:196` `src/autobook/pipeline/correlator.py:226`

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 36, match-existing search and claims

**Result: attempted to refute the evidence, the search and the claim lookup; could not.** No implementation defect found. One item needs a human decision; it is about text outside this diff's scope.

## Needs a human

- NEEDS-HUMAN [human] — Merged rules still forbid what this diff builds for postings in transit, and no issue is named for aligning them. `src/autobook/pipeline/correlator.py:233-238` keeps an entry dated on or before the bookmark as a candidate if the bookmark lists it. That is settled in the brief and supported by proposal 0005 §11.3 (`docs/design/proposals/draft/0005-beancount-ledger.md:2904-2907`). But `AGENTS.md:342-344` says such an entry "is never a new match candidate", and its review rubric (`AGENTS.md:711-713`) lists offering one as a defect. `docs/design/architecture/14-threat-model.md:91` and proposal 0005 §8.2 itself (`:1451-1453`) say the same, and `docs/design/architecture/06-runtime-view.md:398-399` has apply require the matched entry to be "dated after the account's bookmark". Concrete case: B's 1 April credit matches A's listed 31 March entry here; if #38 implements the runtime view as written, apply queues that row. The brief calls "absent → queue" the only departure from merged text and gives #308 that wording only. Decide whether #308 also takes the in-transit exception, and whether #38 is told.

## Attempts that did not refute it

- **Red to green, re-run.** In a scratch copy with beancount 3.2.3, `tests/test_match_existing.py` gives 98 failed and 5 passed with the two source files at base, and all pass with the patch. The frozen log's 98 of 107 also counts `tests/test_skeleton.py`. The tests go through `autobook propose`, the real store and the real reader (`tests/test_match_existing.py:123-300`), not a copy of the logic.
- **Is the red leg meaningful?** Mostly not by itself: 85 of the 98 failures are only `correlator` having no `Line`, as the brief admits. So I made 28 single-point mutations of `src/autobook/pipeline/correlator.py:88-238` and `src/autobook/staging.py:440-850`: dropping either in-transit identity check, moving the bookmark's date boundary, letting holds ignore claimed candidates, narrowing the create condition, and others. The test module failed for all 28, so it does tell the correct search from a wrong one. I did not run the new tests against round 4's `correlator.py`, which is not among my inputs.
- **Identical entries, claims by hash and the bookmark's list** (`src/autobook/pipeline/correlator.py:152-193`). I compared the code with an independent brute-force model over 1,018 combinations of one to three identical entries, with and without IDs, under every claim and list. There was no wrong match and no wrong "no match". Three combinations are stricter than needed: three identical entries that all have IDs, two of them claimed by ID, the third listed by ID and the hash listed too. The code answers "ambiguous match" where one entry is provably free. That fails safe and is very unlikely, so it is not worth a round.
- **Multi-currency sources** (`src/autobook/pipeline/correlator.py:92-98`). Decided before the search is looked up, so a zero amount or a missing search raises nothing, and the line adds no claim. Found no input that gets past it.
- **`Store.claims()` and its consumer** (`src/autobook/staging.py:829-850`, `src/autobook/pipeline/decide.py:481-506`). The query returns at most one tuple per row, so a created entry cannot displace a row's match claim. The decide, staging, skeleton and import-boundary tests pass with the patch (305 in total, the new module included).
- **Cost.** 500 lines against 10,000 claims take about 0.5 s, so the per-line scan of the claims (`src/autobook/pipeline/correlator.py:127`) is not a problem at a private ledger's size.

## Not findings

- The edited or unlisted in-transit entry, and the `unverified` hold released by an edit, are real gaps. The brief leaves them to #274, #302 and #38, and the code marks them as deferred (`src/autobook/pipeline/correlator.py:138-139`, `:231-232`).
- I did not re-run the full `nox -s gate`. Its frozen log shows 3,392 tests passed and every session successful.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory): issue 36, `match_existing` search and claims

**Attacker-reachable inputs this diff touches:** a staged line's date, amount and currency (OFX file contents, threat model input 1). Ledger entries, their `autobook-id`s and the bookmark's `autobook-in-transit` list come from the ledger's other writers (input 4). No memo, name, IBAN or model output reaches the new code. Nothing calls `match_existing` yet, so no finding can reach the ledger today. `Store.claims()` is live through `decide`.

## Findings

- NEEDS-HUMAN [impl] — **Low** (the scale has no entry for a crash; it breaks *Each failure stops at its own level*, but books nothing). `src/autobook/pipeline/correlator.py:203`: **one line with an extreme date aborts the search for every line.**
  - **Input, and who controls it:** a line's `DTPOSTED`, from the OFX file (a converter bug or a bad file).
  - **What goes wrong:** `line.post_date - _WINDOW, line.post_date + _WINDOW` raises an uncaught `OverflowError` for a date in the last five days of year 9999 or the first five of year 1. No results are returned for any line of the call. The docstring names only `ValueError`. The line stays staged, so once #232 calls the search, each `propose` that includes it would fail again.
  - **Shown by:** I ran a synthetic statement for `Assets:Savings` with `DTSTART` 99991201, `DTEND` 99991231 and one line `DTPOSTED` 99991228, `-42.90`. `autobook propose` admitted it (exit 0) and staged `post_date = 9999-12-28`. Passing that line to `match_existing` with an ordinary line of 2026-03-10 raised `OverflowError: date value out of range`. Direct calls with 9999-12-28 and 0001-01-03 did the same.
  - **Fix:** clamp the window to `datetime.date.min` and `datetime.date.max`, and add that case to `tests/test_match_existing.py`, which has no extreme date. #232 must clamp the same way when it builds the `ExistingSearch`.

- **Low, for information; no action needed in this PR.** `src/autobook/pipeline/correlator.py:127`: **the cost is lines × claims.** Every line copies and scans all the claims, and `_in_window` scans all the searches. The input is the number of staged lines and stored claims. Measured with synthetic data: 4,000 lines took 0.35 s with no claims and 16 s with 40,000 claims; 8,000 lines with no claims took 1.4 s. Claims now include created rows, and they accumulate until statement completion (#274) is built. Ordinary monthly statements are unaffected. Indexing the claims by account and currency would remove it, at the latest when #232 runs this inside the store's transaction.

## Checked, no finding

- **Double-booking through a claim:** two lines of one account and currency do not get the same entry in one call, and a transfer's second side matches once. Copied IDs, identical entries and `unverified` claims queue the line instead of returning "no match".
- **Bookmark:** the list of another account or currency has no effect. A hash that leaves open which identical entry it names is queued as ambiguous.
- **Editing a matched entry:** I confirmed that changing the narration of a hand-written entry claimed by a `pending`, `approved` or `applied` row lets a second line match it. This is what proposal 0005 §8.2 (*A matched entry that changes*) specifies, and the diff documents it at `.oss-scanner/threat_model.md:379`, so it is not a finding. The older threat-model text saying that an orphaned claim pauses matching for the whole account disagrees with both; it predates this patch.
- **`Store.claims()`:** the SQL is parameterised, each row gives at most one tuple, and matched rows keep the tuple they had. In `decide`, the added claims can only cause more refusals.
- **Money:** integer cents and `Decimal` only, no float.
- **Privacy:** queue reasons and the `ValueError` are fixed text. The fixtures are synthetic.
- **Boundary:** the correlator imports no `beancount`, writes nothing and opens no file or connection.
- **Test coverage:** the copied-ID, identical-entry, wrong-currency, `unverified`, multi-currency and missing-search cases are tested, not only the friendly path. The extreme date above is the gap I found.

The brief's settled decisions and known limits (#274, #302, #38, #229, #308) were not raised again. I ran the probes on the target source with Python and Beancount installed in the scratch directory; I did not re-run the full gate, whose frozen log shows a pass.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] T5 Judgment — Confirm the affected-file prior art in merged history and closed or rejected work, including both test paths — the brief records the five production and documentation paths, and the supplied snapshot has only the synthetic base commit. `brief.md:52`
- [x] Validation — fitness-to-purpose — Sign off on the per-account claim rule and on this slice’s reliance on #274 for cross-bookmark transfer protection — the exercised fixture hand-writes the in-transit list, so it cannot establish that the future writer will record an unmatched counterpart. `brief.md:98` `brief.md:125` `tests/test_match_existing.py:1125`
- [x] Merged rules still forbid what this diff builds for postings in transit, and no issue is named for aligning them. `src/autobook/pipeline/correlator.py:233-238` keeps an entry dated on or before the bookmark as a candidate if the bookmark lists it. That is settled in the brief and supported by proposal 0005 §11.3 (`docs/design/proposals/draft/0005-beancount-ledger.md:2904-2907`). But `AGENTS.md:342-344` says such an entry "is never a new match candidate", and its review rubric (`AGENTS.md:711-713`) lists offering one as a defect. `docs/design/architecture/14-threat-model.md:91` and proposal 0005 §8.2 itself (`:1451-1453`) say the same, and `docs/design/architecture/06-runtime-view.md:398-399` has apply require the matched entry to be "dated after the account's bookmark". Concrete case: B's 1 April credit matches A's listed 31 March entry here; if #38 implements the runtime view as written, apply queues that row. The brief calls "absent → queue" the only departure from merged text and gives #308 that wording only. Decide whether #308 also takes the in-transit exception, and whether #38 is told.
- [x] **Low** (the scale has no entry for a crash; it breaks *Each failure stops at its own level*, but books nothing). `src/autobook/pipeline/correlator.py:203`: **one line with an extreme date aborts the search for every line.**
- [x] **The main in-transit scenario rests on a list that 0005 §10.3 does not say contains the entry.**
- [x] **"The bookmark check reports it" is false for the edits that matter, and leaves a gap outside *Known limit*.**
- [x] **"None → no match" contradicts merged text, and the brief gives its follow-up no owner.**
- [x] **The multi-currency rule goes further than the issue's text, and the brief does not say so.**
- [x] **Two outcomes that the new rules create are left unspecified.** Both are small, and one line each would settle them.
- [x] C1 Spec — Decide whether an unverified claim in the searching row’s own account must queue immediately — the brief requires a hold for any account but also subtracts same-account claims, and the reproduced `NO_MATCH` sends that row to classification (`brief.md:74`, `brief.md:94`, `src/autobook/pipeline/correlator.py:119`, `tests/test_match_existing.py:359`).
- [x] C3 Change — Approve widening creator claims to rows with a saved account or split and a retained non-create disposition — otherwise a user-directed create can leave its entry available to a second claim, while the agreed staging condition names only `create` and `create_split` (`brief.md:78`, `src/autobook/pipeline/decide.py:398`, `src/autobook/staging.py:845`, `tests/test_match_existing.py:568`).
- [x] T5 Judgment — Confirm the per-account claim change can ship with the same-review creator-claim case tracked in #229 — a review that includes the creator can still drop its claim during the duplicate check (`brief.md:109`, `brief.md:114`, `src/autobook/pipeline/decide.py:481`).
- [x] `src/autobook/pipeline/correlator.py:119-127`: **should a line on a multi-currency source be queued when it has no free candidate?** Today it returns "no match" (reproduced), because the hold is reached only with exactly one free candidate. The brief's hold is on the line ("The line is queued … when … the source is configured with more than one currency"), and proposal 0005 `:1332-1342` has the user decide every such line, with claimed candidates shown. The brief's result table says "none → no match". The two readings conflict, so a decision is needed before #232 relies on this.
- [x] `src/autobook/staging.py:845-847`: **`claims()` is wider than the condition the brief pins.** The brief specifies `disposition IN ('create', 'create_split')`. The patch also accepts any `applied` or `unverified` unmatched row with a saved `approved_account` or `approved_splits`. I could not break it, and the reason is sound: `decide`'s `create` outcome saves the destination without changing `disposition` (`src/autobook/pipeline/decide.py:398-404`), so the pinned condition would miss those rows. It still departs from an agreed condition and needs explicit acceptance.
- [x] **High (a transfer booked from both statements), `src/autobook/pipeline/correlator.py:166`: the bookmark filter drops in-transit counterpart postings, which §11.3 keeps as candidates.**
- [x] **Phantom prerequisite #238.** The brief says `Depends on: 239, 240, 238, 31` and "bookmarks are #238, without which this slice must not ship". `dependency-state.json` lists `"238": {"exists": false, "state": null}`. Because the bundle is gated on an id that has no bundle, it will either strand or be treated as satisfied without being checked. The planner should either correct the id or drop the "must not ship" claim and record what replaces it. #239 and #240 are only `PLANNED`, not accepted, so this wave cannot start yet.
- [x] **The bookmark filter is a hard rule, but the brief scopes it out and depends on it at the same time.** §8.2 (`sources/0005-beancount-ledger.md:1430-1432`) puts "dated after the source account's bookmark … never a new candidate" inside the search predicate. AGENTS.md says the same ("An entry dated on or before an account's bookmark is never a new match candidate"; review rubric *Ledger leads*). The brief's Scope still says "Out of scope: The bookmark filter (§11.3): the reader does not collect bookmarks yet", while its Ordering note says the slice must not ship without #238 (bookmarks). Both cannot hold. If #238 lands first, the predicate should filter on bookmarks and the success criterion needs a case for it. If #238 does not land first, the predicate as written breaks a MUST rule, and the human should approve that explicitly as a recorded deferral. Right now neither is the case.
- [x] **The Falsifiability and plan-review text gate on an id that is not declared.** Falsifiability says "If #35 is not accepted, the flow never reaches this bundle (`Depends on: 35`)", and the plan-review response repeats "`Depends on: 35` gates this bundle." The actual `Depends on` line no longer has 35; it was split into 239/240/238. So the claim that the red leg measures this patch alone rests on a gate that does not exist. The text should name the ids that are actually declared and say what `$PDCA_VERIFY_BASE` must contain (the `existing` contract from #239 and the trade-evidence flag from #240). `src/autobook/book/reader.py` on `main` has no `existing` builder (only `read`/`load`/`_coa`/`_corpus_rows`…), so the base really does depend on them.
- [x] **The creator-claim design does not say how `Store.claims()` recognises a creator, and the obvious implementation weakens `decide`'s G2 check.** `Store.claims()` (`src/autobook/staging.py:624-632`) reads staging only and cannot see the ledger, so "the row's proposal ID is the entry's `autobook-id`" cannot be checked there. The easy way to implement it is to add a `(S, C, proposal_id, proposal_id)` tuple for every `applied`/`unverified` row. That gives a row that *matched* an entry two tuples. `decide` folds claims into a dict keyed by proposal (`src/autobook/pipeline/decide.py:479-482`: `{proposal: (source, currency, entry) for … in facts.claims}`), so the last tuple wins and the row's real `matched_entry` claim can be silently dropped. That is a duplicate-claim regression on exactly the path this slice is meant to harden, and the brief rules out touching `decide.py`. The brief should state the staging condition for a creator claim (for example `matched_entry IS NULL`, or a create disposition) and add a red→green case: an `applied` *matched* row's claim is still refused by `decide.record` for a second row.
- [x] **The success criterion does not check the regression that a wider `claims()` could cause.** Case 8 only checks that creator claims are added. Nothing checks that the set of claims `decide` already relied on survives unchanged: no row loses its match claim and no tuple is duplicated per proposal. Since `decide` is the only consumer (Impact section) and the change to it is indirect, add one assertion: for rows with `matched_entry`, `claims()` returns exactly the old tuples. Without it, the #229 fix (which is in effect a second logical change bundled here) can only be falsified in one direction.
- [x] **(already raised by the brief; noting only that it is load-bearing)** The thread says "None or several → `queue`" (notes.json body) and AGENTS.md:299-300 says "An ambiguous or absent match is queued". The brief's "none → no match" goes against both, and it decides what cases 3, 5 and 6 assert ("gets no match"). If the human rejects that reading at sign-off, those three tests flip, so this needs to be settled before Do, not at Check.
- [x] C3 Change — Confirm whether applied or unverified rows with a saved destination should reserve their ID when their disposition is outside `create` and `create_split` — this protects reviewed overrides and expands the creator predicate agreed in Plan. `brief.md:78`, `src/autobook/staging.py:845`, `src/autobook/pipeline/decide.py:398`
- [x] T5 Judgment — Confirm merged and closed or rejected work by affected path — the brief records that search for the correlator and staging, and the single-commit target cannot corroborate the history or establish coverage of the other changed paths. `brief.md:53`
- [x] `src/autobook/pipeline/correlator.py:116-120`: **removing an `autobook-id` releases both the creator's claim and the `unverified` hold.**
- [x] `src/autobook/pipeline/correlator.py:113-114`: **the multi-currency-source hold is skipped when the line's only candidate is already claimed.**
- [x] `src/autobook/staging.py:841-849`: **`claims()` is wider than the condition the brief pins.**
- [x] **High once #232/#38 call the search (latent today); `src/autobook/pipeline/correlator.py:116`: the hard hold of an `unverified` row is lost when its entry loses its `autobook-id`.**
- [x] C1 Spec — Confirm #238 lands before #36 ships — the verified base includes bookmarks, and the prerequisite is still open upstream. The matcher depends on that field to exclude reconciled entries (`src/autobook/contracts.py:674`, `src/autobook/pipeline/correlator.py:182`). [Bookmark PR #307](https://github.com/Ralphovi/autobook/pull/307)
- [x] C3 Change — Confirm that a saved destination may establish a creator claim for an applied or unverified row whose disposition is still `queue` or `match_existing` — this extends the brief’s explicit predicate and affects whether `decide` refuses another claim. The existing typed create path can leave either disposition in place (`src/autobook/staging.py:845`, `src/autobook/pipeline/decide.py:398`, `tests/test_match_existing.py:771`).
- [x] C5 Causal adequacy — Decide where to enforce proposal 0005 §8.2’s hold through identity loss before this search is wired into `propose` — removing only an unverified transfer’s ID let its second side match automatically in a reader-backed reproduction (`src/autobook/pipeline/correlator.py:114`, `docs/design/proposals/draft/0005-beancount-ledger.md:1478`).
- [x] T5 Judgment — Sign off on the per-account and currency hard rule with #229 still open — in a review that includes the creator, `decide` can drop that creator’s claim and admit a second one (`AGENTS.md:284`, `src/autobook/pipeline/decide.py:492`). [Issue #229](https://github.com/Ralphovi/autobook/issues/229)
- [x] `src/autobook/pipeline/correlator.py:182-191`: **the bookmark filter drops an in-transit counterpart, so a transfer that straddles a bookmark is not matched and can be booked twice.** Proposal 0005 §11.3 (`docs/design/proposals/draft/0005-beancount-ledger.md:2904-2906`) says a posting recorded in `autobook-in-transit` that no line of the account has matched "stays a candidate for this account's lines after the bookmark until one does".
- [x] `src/autobook/pipeline/correlator.py:114-116`: **an ordinary edit releases the `unverified` hard hold, and the line is then matched automatically.** §8.2 (`0005-beancount-ledger.md:1482-1485`) says the hold "follows the write or the matched entry, not just its ID: an edit, a removed `autobook-id` or a lost identity never releases it".
- [x] `src/autobook/pipeline/correlator.py:117-122`: **the multi-currency-source hold applies only when a free candidate is left.** For a source in `multi_currency_sources`, a line with no candidate, or whose only candidate another row claims, returns no match (both reproduced).
- [x] **High once #232 or #38 calls the search (a line tied to the wrong entry, or booked twice); not reachable today.** `src/autobook/pipeline/correlator.py:114`: **an ordinary edit to an entry held by an `unverified` row releases the hard hold, and the line is then matched automatically.**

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
- By / date: Eduard Ralph / 2026-12-24

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 5 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
- Widen #308 to the in-transit exception (0005 §11.3) in `AGENTS.md:342-344` and `:711-713`, 0005 §8.2, ch.6 `:398-399` and ch.14 `:91`; tell #38 that apply must accept a listed entry on or before the bookmark.
- #232: limit the ±5 day window to the valid date range, in `match_existing` (`correlator.py:203`) and in the `ExistingSearch` it builds, with a test; an extreme `DTPOSTED` now raises `OverflowError` for the whole call.
- Docs: ch.5 *Correlator* and the threat model overstate when an edit releases a hold or drops a listed entry; an entry tracked by `autobook-id` keeps both while it stays in the search window.
