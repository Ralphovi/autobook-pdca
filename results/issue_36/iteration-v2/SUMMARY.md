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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (56 of 62 failed), green with it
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

Issue #36 adds source-account ledger matching and creator claims so an already-booked bank line or transfer side is recognized before classification.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines the source, currency, amount, date window, bookmark, and claim rules that determine whether a staged line can reuse a ledger entry. The human settled the no-candidate case in favor of classification. `brief.md:70`, `brief.md:113` |
| C2 Reproduction (red pre-fix) | PASS | With the two production changes stashed, 56 of 62 tests failed in their bodies. Search cases hit the missing correlator API, and creator-claim cases exposed the missing reservation. `tests/test_match_existing.py:246`, `tests/test_match_existing.py:698`, `gate-logs/C4-verify.log:2649` |
| C3 Change | NEEDS-HUMAN | Confirm whether applied or unverified rows with a saved destination should reserve their ID when their disposition is outside `create` and `create_split` — this protects reviewed overrides and expands the creator predicate agreed in Plan. `brief.md:78`, `src/autobook/staging.py:845`, `src/autobook/pipeline/decide.py:398` |
| C4 Verification (red→green) | PASS | Restoring the patch brought all 62 bundle tests to green. Another 439 boundary, reader, staging, and decide tests passed locally. The frozen nox gate passed and the container collected 3,359 tests. `gate-logs/C4-verify.log:12`, `gate-logs/C4-ci.log:152`, `gate-logs/C4-testenv-collect.log:41` |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Preserve the ambiguity and unverified holds — two reader-backed reproductions returned no match and would let classification consider a create when an indistinguishable copy or an unverified write still explained the line. `src/autobook/pipeline/correlator.py:104`, `src/autobook/pipeline/correlator.py:150` |
| T1 Structure | PASS | The search takes reader contracts and staging claims without crossing the ledger boundary. The import-boundary tests passed independently, and transfer pairing still has its stub entry point. `src/autobook/pipeline/correlator.py:22`, `src/autobook/pipeline/correlator.py:197`, `tests/test_import_boundary.py:46` |
| T2 Shape | PASS | The threat model covers the matching surface and fixed queue reasons. The touch gate confirmed the update, and the documentation checks passed locally. `.oss-scanner/threat_model.md:365`, `gate-logs/T2-threat-model.log:10` |
| T3 Runtime | PASS | The direct search is read-only, enforces its own date and bookmark bounds, and refuses an incomplete search window before it can feed classification. The date and proposal-ID ordering passed in both input orders. `src/autobook/pipeline/correlator.py:86`, `src/autobook/pipeline/correlator.py:167`, `tests/test_match_existing.py:521` |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution gate deferred its substantive audit to the required publish rerun. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN | Confirm merged and closed or rejected work by affected path — the brief records that search for the correlator and staging, and the single-commit target cannot corroborate the history or establish coverage of the other changed paths. `brief.md:53` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether this standalone search provides the required protection before #232 wires it into proposal generation, including whether the per-account hard rule is met for hand-booked entries and transfer counterparts. Keep the same-review creator-claim case tracked in #229 as agreed in Plan. `AGENTS.md:284`, `brief.md:37`, `brief.md:114` |

### Reproduced causal failures

- **An ID claim and a hash claim can hide a copy.** Using synthetic OFX and a real reader contract, I staged one creator claim by ID and a different row's pending claim by the content hash of the same transaction. The ledger then contained the identified transaction and an otherwise identical hand-written copy. The reader returned two candidates with one content hash. The search returned no match because it assigned the hash claim to the leftover copy, although the hash could refer to the ID-claimed transaction. Retain the ambiguity hold when the claims may overlap across rows. The existing alias test covers two keys held by one row. `src/autobook/pipeline/correlator.py:150`, `tests/test_match_existing.py:487`
- **The same-account filter can discard the only unverified candidate before the hold runs.** I staged an unverified creator and a second line in the same source account and currency. The sole ledger candidate carried the creator's ID. Passing that proposal in the unverified set returned no match. The existing transfer test expects that fall-through for account A, while the brief's hold applies to another unverified row of any account. Exercise this case with the hard hold in force and keep the separate test that lets the creator find its own entry. `brief.md:94`, `src/autobook/pipeline/correlator.py:104`, `tests/test_match_existing.py:362`, `tests/test_match_existing.py:437`

The disposable target matched the complete patch before and after the stash. Local tests ran on CPython 3.13 with cached Beancount 3.2.3. Local collection found 3,359 tests with the optional Fava module skipped. Docker access was unavailable in the reviewer sandbox, so the exact container collection and pinned nox sessions are supported by their frozen logs. I reran the docs checks, spelling check, licence-checker unit tests, and import-boundary tests locally.

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 36, match-existing-search-and-claims

The red→green evidence holds, and I found no input that breaks the search as the brief specifies it. Three points need a human decision. In each, the patch follows one reading of the brief, or departs from it on purpose.

## Needs a decision

- NEEDS-HUMAN [human] — `src/autobook/pipeline/correlator.py:116-120`: **removing an `autobook-id` releases both the creator's claim and the `unverified` hold.**
  - Reproduced: line A1 has created a transfer (A −100, B +100), and the user then deletes the entry's `autobook-id`. A second −100 line of A and the +100 line of B both return `match_existing` on the entry's content hash. This happens whether A1 is `applied` or `unverified` (and passed in `unverified`).
  - The A result is the harmful one: a second real payment is taken as already booked by A1's entry.
  - Proposal 0005 §8.2 says the hold follows the write "not just its ID", that "a removed `autobook-id`" never releases it, and that every possible counterpart waits while the write cannot be located (`docs/design/proposals/draft/0005-beancount-ledger.md`, "Claims serve match selection").
  - The brief defines this hold only as `claims` joined to `unverified`, so the patch meets the brief and the gap is in the brief. The search could detect the case from its current inputs: a creator claim whose proposal ID is missing from `existing.ids`. Decide whether that check belongs here or in the recovery/writer slice (#38). No test or doc line records the gap.

- NEEDS-HUMAN [human] — `src/autobook/pipeline/correlator.py:113-114`: **the multi-currency-source hold is skipped when the line's only candidate is already claimed.**
  - Reproduced: with checking in `multi_currency_sources` and its one candidate claimed by another pending row, the line returns no match and goes on to classification. The early return comes before the hold at `:119`.
  - The brief supports two readings. Its holds section says "the line is queued" when the source has more than one currency, which depends on the line and not on a candidate. Its result table says none → no match. Proposal §7 wants candidates on such accounts shown claim-blind, including claimed ones.
  - `test_a_multi_currency_source_is_not_matched_automatically` covers only a free candidate. Confirm that leaving this case to #128 is intended.

- NEEDS-HUMAN [human] — `src/autobook/staging.py:841-849`: **`claims()` is wider than the condition the brief pins.**
  - The brief gives the creator condition as `disposition IN ('create', 'create_split')`. The patch also counts `applied` or `unverified` rows of any disposition that have `approved_account` or `approved_splits`.
  - I tried to refute the widening and could not. `decide` saves the destination of a create and does not change `disposition` (`src/autobook/pipeline/decide.py`, `_changes`, case `"create" | "queued"`), so the pinned condition would miss every queued row the user turned into a create. This needs only an acknowledgement that the plan's condition was changed.

## Minor, no action required

- `tests/test_skeleton.py:27`: moving the correlator into `IMPLEMENTED` removes the only assertion that `correlate_transfers` raises `NotImplementedError`. Replacing its body with `return None` leaves all 62 tests green, so criterion 9's "unchanged" clause rests on reading the diff. The diff does leave the function unchanged, and #7 replaces it.
- `src/autobook/pipeline/correlator.py:89`: a `skipped` or `rejected` line and a later live line can both return `match_existing` with the same claim key (reproduced). This follows from "a rejected or skipped row claims nothing", but it is an exception to "two lines never select the same entry". `tests/test_match_existing.py:550` checks only the second line's result. The caller (#232) must not record a match on a released row.

## Attempted and not refuted

- **Red→green.** I re-ran it in a scratch environment (Python 3.14). With the fix, 62 tests pass. With `correlator.py` and `staging.py` reverted, 56 fail and 6 pass, the same as `gate-logs/C4-verify.log`. The 6 that pass on red are four skeleton tests, the criterion 8b guard, and the test that an unwritten create claims nothing. The tests call the production search, the real reader and the real store, with no mocks.
- **Mutations.** Of 30 single-change mutations, 27 were caught. One survivor is the `correlate_transfers` stub above. The other two do not change behaviour: extending `free` instead of returning "unclear" at `correlator.py:158` (at least two entries are always left there), and dropping `matched_entry IS NULL` in `claims()` (the first clause already selects those rows).
- **Iteration 1 findings.** I could not reproduce the ones named in the brief: a copied `autobook-id` hiding an entry, a row held by its own `unverified` claim, a row counted twice through a hash claim and an ID claim, and the unpinned post-date order. Each now has a test that fails when its fix is removed.
- **Other inputs tried.** All gave a safe result: a later row's stored claim against an earlier line, an entry that gains an ID and is then copied, trade evidence beside a claimed entry, and a created entry beside an identical hand-written one.
- **`decide` with the wider `claims()`.** Each row still yields at most one tuple, so the dict in `_check_claims` (`src/autobook/pipeline/decide.py:488-491`) loses no match claim.

<!-- pdca:leaf-complete -->

### Advisory — security-review

**Attacker-reachable inputs this diff touches:** the staged line's date, amount and currency (converter/driver); the ledger entries and their `autobook-id` metadata, through the `existing` contract (the ledger's other writers). No memo, document, credential or model output reaches the new code. Nothing calls `match_existing` yet; the wider `Store.claims()` is live through `decide`.

## Findings

- NEEDS-HUMAN [human] — **High once #232/#38 call the search (latent today); `src/autobook/pipeline/correlator.py:116`: the hard hold of an `unverified` row is lost when its entry loses its `autobook-id`.**
  - **Input and who controls it:** the `autobook-id` line on an entry Autobook wrote, which the user, an editor or a load-time plugin can remove. No attacker is needed.
  - **What goes wrong:** the hold compares only the claimed key with the candidate's current key and hash. Once the ID is gone, the creator's claim resolves to nothing, and the entry looks like a free hand-written one. Both a transfer's second side and another line of the creator's own account then match it automatically. Proposal 0005 §8.2 says the opposite: "an edit, a removed `autobook-id` or a lost identity never releases it — while it cannot be located, every possible counterpart waits". In the creator's own account, a second real payment of the same amount would be absorbed by the first one's entry.
  - **Shown by** (run against the target with the real reader and store): take the module's `_transfer(world, "unverified")`, rewrite the entry without `autobook_id`, then call `world.search(first_b, second_a, unverified=(created,))`. Both lines return `match_existing` with the content hash; both should be `queue`. With the ID present, the patch's own test shows `queue` for the second side. No test covers the removed ID.
  - **Why a human:** the brief defines this hold only as `claims` joined to `unverified`, which the patch implements. §10.4 leaves the covered "footprints" to the recovery specification. Decide whether to queue here whenever an `unverified` claim by ID is absent from `existing.ids` (that list is ledger-wide, so this needs no contract change), or to track it as a precondition of #232/#38. A hash claim that no longer resolves cannot be detected from today's inputs. If deferred, `.oss-scanner/threat_model.md` (*Correlation pass*) should state the limit; it currently describes the hold without it.

## Notes for the callers (no action needed in this patch)

- **Low, `src/autobook/pipeline/correlator.py:167`:** a line dated within five days of `0001-01-01` or `9999-12-31` raises `OverflowError`, not the documented `ValueError`. A broken converter could send such a date, and the OFX date parser accepts any valid calendar date. The caller has to compute the same window to build its request, so #232 must handle it first.
- **Stale claims, `src/autobook/pipeline/correlator.py:104`:** a pending line that now matches another entry still holds its earlier staged claim for the rest of the call, so a later line can get "no match" for the entry just released. I reproduced this with stub contract objects. It follows the brief's definition of a claim, but #232 should record the new result and search again before treating "no match" as a reason to create.

## Checked, no finding

- **Copied IDs:** the duplicate-ID hold reads the ledger-wide count and also covers claimed candidates, so a copy no longer hides behind the original's claim.
- **Identical entries:** a copy left over beside a claimed entry queues as ambiguous, including where one row holds both a hash and an ID claim on one entry.
- **Scoping:** claims are per source account and currency, and a row's own claim neither excludes nor holds its candidate.
- **Window and bookmark:** both are applied inside the function, and an uncovered window raises an error instead of returning "no match".
- **`Store.claims()`** (`src/autobook/staging.py:829`): at most one tuple per row, match claims unchanged, values bound as SQL parameters. The gap for a creator row decided in the same review file is already on #229 and is not raised again.
- **Money:** cents stay integers and net movements are compared as `Decimal` made from text; no float.
- **Privacy:** queue reasons and the error message are fixed text; the new tests use synthetic data.
- **Cost:** quadratic in lines per call. 8,000 lines took 2.7 s with empty candidate lists, which is not out of proportion for a statement.
- **Boundary:** no `beancount` import and no write in the search.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C3 Change — Confirm whether applied or unverified rows with a saved destination should reserve their ID when their disposition is outside `create` and `create_split` — this protects reviewed overrides and expands the creator predicate agreed in Plan. `brief.md:78`, `src/autobook/staging.py:845`, `src/autobook/pipeline/decide.py:398`
- [ ] C5 Causal adequacy — Preserve the ambiguity and unverified holds — two reader-backed reproductions returned no match and would let classification consider a create when an indistinguishable copy or an unverified write still explained the line. `src/autobook/pipeline/correlator.py:104`, `src/autobook/pipeline/correlator.py:150`
- [ ] T5 Judgment — Confirm merged and closed or rejected work by affected path — the brief records that search for the correlator and staging, and the single-commit target cannot corroborate the history or establish coverage of the other changed paths. `brief.md:53`
- [ ] Validation — fitness-to-purpose — Decide whether this standalone search provides the required protection before #232 wires it into proposal generation, including whether the per-account hard rule is met for hand-booked entries and transfer counterparts. Keep the same-review creator-claim case tracked in #229 as agreed in Plan. `AGENTS.md:284`, `brief.md:37`, `brief.md:114`
- [ ] `src/autobook/pipeline/correlator.py:116-120`: **removing an `autobook-id` releases both the creator's claim and the `unverified` hold.**
- [ ] `src/autobook/pipeline/correlator.py:113-114`: **the multi-currency-source hold is skipped when the line's only candidate is already claimed.**
- [ ] `src/autobook/staging.py:841-849`: **`claims()` is wider than the condition the brief pins.**
- [ ] **High once #232/#38 call the search (latent today); `src/autobook/pipeline/correlator.py:116`: the hard hold of an `unverified` row is lost when its entry loses its `autobook-id`.**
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
- Iteration delta (if iterating): Auto-iterate (round 2): rebuilding for the implementation-level findings — C5 Causal adequacy — Preserve the ambiguity and unverified holds — two reader-backed reproductions returned no match and would let classification consider a create when an indistinguishable copy or an unverified write still explained the line. `src/autobook/pipeline/correlator.py:104`, `src/autobook/pipeline/correlator.py:150`. Deferred, not addressed here: 12 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-24

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 6 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
