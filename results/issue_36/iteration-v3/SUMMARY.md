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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (62 of 68 failed), green with it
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

Review issue #36’s read-only search for existing ledger entries and per-account, per-currency claims that prevent duplicate matching.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm #238 lands before #36 ships — the verified base includes bookmarks, and the prerequisite is still open upstream. The matcher depends on that field to exclude reconciled entries (`src/autobook/contracts.py:674`, `src/autobook/pipeline/correlator.py:182`). [Bookmark PR #307](https://github.com/Ralphovi/autobook/pull/307) |
| C2 Reproduction (red pre-fix) | PASS | With the changed tests on the pre-fix base, 50 cases failed on the missing search API and 12 on absent creator claims. Six passed, including the existing match-claim regression guard (`tests/test_match_existing.py:250`, `tests/test_match_existing.py:758`, `tests/test_match_existing.py:792`). |
| C3 Change | NEEDS-HUMAN | Confirm that a saved destination may establish a creator claim for an applied or unverified row whose disposition is still `queue` or `match_existing` — this extends the brief’s explicit predicate and affects whether `decide` refuses another claim. The existing typed create path can leave either disposition in place (`src/autobook/staging.py:845`, `src/autobook/pipeline/decide.py:398`, `tests/test_match_existing.py:771`). |
| C4 Verification (red→green) | PASS | The independent run went from 62 failures and 6 passes to 68 passes. The frozen full gate recorded 3,353 passing tests, and the container collected 3,365 tests (`gate-logs/C4-verify.log:3171`, `gate-logs/C4-ci.log:122`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | NEEDS-HUMAN | Decide where to enforce proposal 0005 §8.2’s hold through identity loss before this search is wired into `propose` — removing only an unverified transfer’s ID let its second side match automatically in a reader-backed reproduction (`src/autobook/pipeline/correlator.py:114`, `docs/design/proposals/draft/0005-beancount-ledger.md:1478`). |
| T1 Structure | PASS | Keeping the matcher behind the reader contract lets callers reuse it without introducing a Beancount dependency in the pipeline. The import boundary and skeleton checks passed (`src/autobook/pipeline/correlator.py:22`, `tests/test_skeleton.py:27`). |
| T2 Shape | PASS | Integer cents and currency identify the reader search, and fixed queue reasons keep statement data out of diagnostics. The threat model records the identity-loss limitation (`src/autobook/pipeline/correlator.py:29`, `src/autobook/pipeline/correlator.py:173`, `.oss-scanner/threat_model.md:373`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | Reader-backed tests independently confirmed that the second side of a transfer matches once, that copied IDs queue even when the creator has a claim, and that reconciled entries are excluded (`tests/test_match_existing.py:355`, `tests/test_match_existing.py:623`, `tests/test_match_existing.py:832`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The gate deferred by design and runs the substantive audit at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Sign off on the per-account and currency hard rule with #229 still open — in a review that includes the creator, `decide` can drop that creator’s claim and admit a second one (`AGENTS.md:284`, `src/autobook/pipeline/decide.py:492`). [Issue #229](https://github.com/Ralphovi/autobook/issues/229) |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether the synthetic reader and staging evidence is sufficient for the standalone matcher ahead of #232, when its results will begin to drive real decisions (`docs/design/architecture/05-building-block-view.md:837`, `tests/test_match_existing.py:366`). |

## Evidence

- I kept the target checkout read-only. For the red leg I exported its pre-fix commit into the review directory and copied in the two patched tests. Both legs ran with Python 3.13 and the cached Beancount and scikit-learn packages. Another 608 reader, contract, staging, decision, and import-boundary tests passed with the patch applied. The reverse patch check also passed against the supplied target.
- The frozen full gate shows format, lint, types, tests, licences, spelling, and docs succeeding (`gate-logs/C4-ci.log:152`). The local docs validators, format and lint on the four changed Python files, diff whitespace check, and secret scan passed. Local Ruff 0.15.0 reported formatting and lint differences in two untouched tests. The frozen gate used 0.14.2. Docker socket access was denied locally, so the container collection result comes from the frozen log.
- For C5 I staged both sides of a synthetic transfer, marked the creator unverified, and ran the test module’s reader-backed search. With the original ID, the other side queued. With the same date, amounts, and postings and only the ID removed, it returned `match_existing` with the content hash. The brief specifies a hold based on resolvable claim keys and excludes orphaned-claim work. The proposal separately requires possible counterparts to wait when the unverified write loses its identity. This is a scope decision. The patch adds no optional-capability probe or load-time fallback.
- I queried merged history on `main` by all six affected paths. The correlator traces back to skeleton commit `23ce73f`, the staging claim lookup to #225, and the new match test file has no history on `main`. GitHub returned 96 closed PRs, all merged. Among open PRs, #305 overlaps the threat model and #307 overlaps the threat model and architecture chapter. Both leave the correlator and staging paths untouched. [Decide PR #225](https://github.com/Ralphovi/autobook/pull/225), [Held-match PR #305](https://github.com/Ralphovi/autobook/pull/305), [Bookmark PR #307](https://github.com/Ralphovi/autobook/pull/307)

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 36, `match_existing` search and claims

**Evidence: reproduced, not refuted.** I re-ran the proof on a copy of `$PDCA_TARGET`. With the fix, `test_match_existing.py`, `test_skeleton.py` and `test_decide.py` give 175 passed. With `src/` reverted, the two bundle modules give 62 failed and 6 passed, the same as `gate-logs/C4-verify.log`. The tests use the real reader, the real store and `decide.record`, not a copy of them. Most of the red is `AttributeError` (no such function), which the brief allows. So the red shows the function is new; the evidence that each case is pinned is mutation testing. 16 of the 21 mutants I ran were killed. Three of the survivors are the second finding, one is the coverage note below, and one looks equivalent.

## Findings

- NEEDS-HUMAN [human] — `src/autobook/pipeline/correlator.py:182-191`: **the bookmark filter drops an in-transit counterpart, so a transfer that straddles a bookmark is not matched and can be booked twice.** Proposal 0005 §11.3 (`docs/design/proposals/draft/0005-beancount-ledger.md:2904-2906`) says a posting recorded in `autobook-in-transit` that no line of the account has matched "stays a candidate for this account's lines after the bookmark until one does".
  - Reproduced: an `applied` create in Checking wrote the transfer dated 10 March. The Savings bookmark is dated 10 March and lists that entry's ID in `autobook-in-transit`. The Savings line is dated 11 March. The reader returns the entry as the one candidate and `Bookmark.in_transit` holds its ID (`src/autobook/contracts.py:606`), but the search returns no match. The line then goes on to classification and can be created a second time.
  - The code follows the brief: its predicate and criterion 10 exclude every entry on or before `through_date`, with no in-transit exception. So the brief conflicts with the proposal, and the human must decide. Either exempt entries whose claim key is in the bookmark's `in_transit`, with a test, or defer it to a tracked issue that lands before #232 calls the search. No test, doc or threat-model line in the patch mentions the gap.

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/correlator.py:172-176`: **no test pins that a line reads the answer to its own search.** The code is correct, but either of these mutations leaves all 64 tests in `tests/test_match_existing.py` green: dropping `search.account` from the comparison, or dropping `search.amount_cents`. Dropping `search.currency` also survives. With either of the first two, a line takes the candidates of another account's or another amount's search, which is a wrong match.
  - The cause is that no test puts two lines in one call that differ only in account, or only in amount. The transfer cases (`tests/test_match_existing.py:355`) differ in both, by sign.
  - A test that kills both: search Checking −42.90, Checking −7.00 and Savings −42.90 in one call, each with its own entry, and expect each line to match its own. I ran it: it passes on the patch and fails under both mutations.

- NEEDS-HUMAN [human] — `src/autobook/pipeline/correlator.py:114-116`: **an ordinary edit releases the `unverified` hard hold, and the line is then matched automatically.** §8.2 (`0005-beancount-ledger.md:1482-1485`) says the hold "follows the write or the matched entry, not just its ID: an edit, a removed `autobook-id` or a lost identity never releases it".
  - Reproduced twice. (a) An `unverified` Savings row matched a hand-written entry by hash; changing only the narration turns the Checking line's result from `queue` to `match_existing`. (b) An `unverified` create whose entry loses its `autobook-id`; a second line of the same account then matches that entry.
  - The patch documents (b) as a limit (`.oss-scanner/threat_model.md:373`, `docs/design/architecture/05-building-block-view.md:854-856`). It does not document (a), which needs only a corrected typo. The brief limits the hold to `claims` joined to `unverified`, and the function's inputs carry no amount or date for an unverified row, so closing this changes the fixed five-role interface. Accept it with a tracked issue, or widen the inputs before #38 and #232 depend on them.

- NEEDS-HUMAN [human] — `src/autobook/pipeline/correlator.py:117-122`: **the multi-currency-source hold applies only when a free candidate is left.** For a source in `multi_currency_sources`, a line with no candidate, or whose only candidate another row claims, returns no match (both reproduced).
  - The brief says the line is queued when the source has more than one currency, but its result table says no candidate means no match. §7 (`0005-beancount-ledger.md:1331-1340`) says such a line's candidates are shown claim-blind and the user decides every line. The claimed case matters most: the entry that may hold both legs of a conversion is not reported to the caller.
  - Decide whether this function queues those lines, or whether #232/#128 must do so. As built, a caller cannot tell the claimed case from "nothing in the ledger".

## Attempted and not refuted

- **Claims by hash and by ID (`correlator.py:144-161`), the subject of rounds 1 and 2.** I looked for an input where one row's claim hides two entries, or where a copy hides behind the original's claim, and found none. Identical content implies the same date, so the window and the bookmark cannot separate copies. Mutating the `by_id` subtraction, the `left` filter, the "alone in its content" test, or either hold's use of claimed candidates turns a test red.
- **Over-queueing, which fails safe.** Take an applied create and a hand-written entry of identical content, and search two further lines in one call. The first matches the hand-written entry; the second is queued as "ambiguous match" although both entries are taken. Criterion 6 still holds, because the second line is not matched to that entry.
- **`Store.claims()` (`src/autobook/staging.py:829-850`).** It returns one tuple per row, and match claims are unchanged. It is wider than the condition the brief pins: a saved destination also counts as a create. That is justified, because `decide`'s `create` outcome saves the destination and leaves `disposition` alone. The extra claims name a proposal ID that no entry carries unless the row wrote one.
- **Coverage note, no action asked.** Hard-coding `"EUR"` in the in-call claim (`correlator.py:90`) also survives the tests, because every in-call case is in EUR.

<!-- pdca:leaf-complete -->

### Advisory — security-review

Attacker-reachable inputs this diff touches: the date, amount and currency of a staged statement line (from the OFX file, so the bank or converter controls them), and ledger entries after a plugin or a user edit. Nothing calls `match_existing` yet, so its behaviour can't be reached from the CLI today. The wider `Store.claims()` is live, through `decide`.

## Findings

- NEEDS-HUMAN [human] — **High once #232 or #38 calls the search (a line tied to the wrong entry, or booked twice); not reachable today.** `src/autobook/pipeline/correlator.py:114`: **an ordinary edit to an entry held by an `unverified` row releases the hard hold, and the line is then matched automatically.**
  - **Input and who controls it:** the ledger entry, edited by the user or rewritten by a plugin. No attacker is needed.
  - **What goes wrong:** the hold is found only by comparing the claim's key with the candidates' `claim_key` and `content_hash`. Proposal 0005 §8.2 says the opposite: "an edit, a removed `autobook-id` or a lost identity never releases it — while it cannot be located, every possible counterpart waits".
  - **Reproduced** with the bundle's own `World` helpers. The line and the other row are both -42.90 EUR in checking:
    1. The other row is `unverified` and matched the entry by hash. The line gives `queue`, "claimed by an unverified row". Change only the narration (`spent(narration="typo fixed")`) and it gives `match_existing`.
    2. The other row is an `unverified` create. Remove the entry's `autobook-id` and the line goes from `queue` to `match_existing`.
    3. The same create, with the ID kept and the entry's amount changed to 42.91: the line gets no match, so it goes on to be created.
  - **Documentation:** `.oss-scanner/threat_model.md:373` and chapter 5 record only case 2 as a limit. Case 1, the likelier edit, is not stated, and no test covers any of the three.
  - **Why this is a human decision:** the brief fixes the function's five inputs, and `unverified` is a set of IDs with no account, amount or date. The search therefore cannot tell which lines are possible counterparts of a claim it cannot locate. Either widen that input here, or accept the limit, state it in full and make closing it a condition of #232 and #38. `existing.ids` is ledger-wide, so a missing `autobook-id` can already be detected; a lost content hash cannot.

- **Note for #232, not a defect against this brief.** `src/autobook/pipeline/correlator.py:104`: a pending row's old claim stays in force for the whole call, even when the same call has just queued that row.
  - **Reproduced:** row P (day 0) is pending and matched entry "one" (day 0). Entry "two" (day -4) is then added. Searching P with a second line Q (day 3) gives P `queue`, "ambiguous match", and gives Q no match, although "one" is in Q's window and P no longer selects it.
  - **Consequence:** §8.2 counts a pending claim, so the result follows the design. It is safe only if the create screen ignores claims that are not validated, as §8.2 requires. That screen is not built yet, so #232 should not book from "no match" without it.

## Checked, no finding

- **Money:** the search compares integer cents, and tests net movements for zero with `Decimal` built from the contract's text. No float.
- **Privacy:** queue reasons and the `ValueError` are fixed text, with no memo, account, amount or name. The patch adds no logging or network use. The test data is synthetic.
- **Ambiguity and identity:** several candidates, identical entries sharing one hash, and an `autobook-id` on more than one entry all queue. The duplicate-ID and `unverified` holds also cover claimed candidates, so round 2's two reproductions are closed and have tests.
- **Missing search:** a contract that does not cover the line's window raises an error instead of reporting "no match".
- **`Store.claims()`:** the SQL is parameterised and gives at most one claim per row. Match claims are unchanged. Including rows with a saved destination goes slightly past the brief's create-disposition condition, and it closes a gap: `decide` saves a destination without changing the disposition.
- **`decide` residue:** a creator row decided in the same review file still loses its claim in `_check_claims`. This is already tracked in #229 and not raised again.
- **Resource use:** cost grows with lines × claims. 4,000 lines against 10,000 claims took about 8 s here; not disproportionate for a local batch.
- **Boundary:** the correlator does not import `beancount`, and nothing is written to the ledger or staging.

I ran five probe tests against the target source in a temporary environment. I did not re-run the full gate; its frozen log shows the bundle's 68 tests passing with the fix.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Confirm #238 lands before #36 ships — the verified base includes bookmarks, and the prerequisite is still open upstream. The matcher depends on that field to exclude reconciled entries (`src/autobook/contracts.py:674`, `src/autobook/pipeline/correlator.py:182`). [Bookmark PR #307](https://github.com/Ralphovi/autobook/pull/307)
- [ ] C3 Change — Confirm that a saved destination may establish a creator claim for an applied or unverified row whose disposition is still `queue` or `match_existing` — this extends the brief’s explicit predicate and affects whether `decide` refuses another claim. The existing typed create path can leave either disposition in place (`src/autobook/staging.py:845`, `src/autobook/pipeline/decide.py:398`, `tests/test_match_existing.py:771`).
- [ ] C5 Causal adequacy — Decide where to enforce proposal 0005 §8.2’s hold through identity loss before this search is wired into `propose` — removing only an unverified transfer’s ID let its second side match automatically in a reader-backed reproduction (`src/autobook/pipeline/correlator.py:114`, `docs/design/proposals/draft/0005-beancount-ledger.md:1478`).
- [ ] T5 Judgment — Sign off on the per-account and currency hard rule with #229 still open — in a review that includes the creator, `decide` can drop that creator’s claim and admit a second one (`AGENTS.md:284`, `src/autobook/pipeline/decide.py:492`). [Issue #229](https://github.com/Ralphovi/autobook/issues/229)
- [ ] Validation — fitness-to-purpose — Decide whether the synthetic reader and staging evidence is sufficient for the standalone matcher ahead of #232, when its results will begin to drive real decisions (`docs/design/architecture/05-building-block-view.md:837`, `tests/test_match_existing.py:366`).
- [ ] `src/autobook/pipeline/correlator.py:182-191`: **the bookmark filter drops an in-transit counterpart, so a transfer that straddles a bookmark is not matched and can be booked twice.** Proposal 0005 §11.3 (`docs/design/proposals/draft/0005-beancount-ledger.md:2904-2906`) says a posting recorded in `autobook-in-transit` that no line of the account has matched "stays a candidate for this account's lines after the bookmark until one does".
- [ ] `src/autobook/pipeline/correlator.py:172-176`: **no test pins that a line reads the answer to its own search.** The code is correct, but either of these mutations leaves all 64 tests in `tests/test_match_existing.py` green: dropping `search.account` from the comparison, or dropping `search.amount_cents`. Dropping `search.currency` also survives. With either of the first two, a line takes the candidates of another account's or another amount's search, which is a wrong match.
- [ ] `src/autobook/pipeline/correlator.py:114-116`: **an ordinary edit releases the `unverified` hard hold, and the line is then matched automatically.** §8.2 (`0005-beancount-ledger.md:1482-1485`) says the hold "follows the write or the matched entry, not just its ID: an edit, a removed `autobook-id` or a lost identity never releases it".
- [ ] `src/autobook/pipeline/correlator.py:117-122`: **the multi-currency-source hold applies only when a free candidate is left.** For a source in `multi_currency_sources`, a line with no candidate, or whose only candidate another row claims, returns no match (both reproduced).
- [ ] **High once #232 or #38 calls the search (a line tied to the wrong entry, or booked twice); not reachable today.** `src/autobook/pipeline/correlator.py:114`: **an ordinary edit to an entry held by an `unverified` row releases the hard hold, and the line is then matched automatically.**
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
- Iteration delta (if iterating): Auto-iterate (round 3): rebuilding for the implementation-level findings — `src/autobook/pipeline/correlator.py:172-176`: **no test pins that a line reads the answer to its own search.** The code is correct, but either of these mutations leaves all 64 tests in `tests/test_match_existing.py` green: dropping `search.account` from the comparison, or dropping `search.amount_cents`. Dropping `search.currency` also survives. With either of the first two, a line takes the candidates of another account's or another amount's search, which is a wrong match.. Deferred, not addressed here: 14 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-24

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 6 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
