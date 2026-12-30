# Design proposal — issue 36 / match-existing-search-and-claims

> Plan artifact (design-proposal form), **cut** with the human at Plan. The design is
> proposal 0005 §8.2 (the search and claims) with §7 and AGENTS.md's hard rules, already
> merged. This slice is the search and the claim lookup, called directly. Calling it from
> `autobook propose` (and repeating it on every run) moved to #232. Do reads only this file.

- **Slug:** match-existing-search-and-claims
- **Kind:** enhancement (design proposal)
- **Goal:** The pipeline can tell, for each staged line, whether it is already in the ledger. The correlator's search looks in the line's **source** account in the `existing` contract (#35) and returns one result per line:
  - exactly one unclaimed candidate → `match_existing`, with the entry's claim key;
  - several → `queue` ("ambiguous match");
  - none → no match (classification decides).

  Claims are per source account and currency. They come from rows that **matched** an entry and from rows that **created** one, so a transfer's second side matches the entry its first side created, exactly once.
- **Success criterion:** A new test module proves the following through the correlator's search entry point, `autobook.pipeline.correlator.match_existing` (see Design, *Entry point*), on the wave base. It uses a synthetic ledger read by the reader (`existing` contract) and a staging store, both under `tmp_path`. Lines are staged with synthetic OFX (`tests/fixtures/synthetic/ofx_builder.py`) and row statuses set through the store.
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
- **Falsifiability:** Red on the host under C4-verify (pytest, no Docker). With this patch's production hunks reverted, the correlator is the stub (`src/autobook/pipeline/correlator.py`, `raise NotImplementedError`), so cases 1–7, 1b and 10 fail at call time. `Store.claims()` omits created entries (`src/autobook/staging.py:624-631`), so case 8 fails on its assertion. Case 8b is a non-regression guard: it is green before and after the fix, and it goes red only if the wider `claims()` drops or duplicates a match claim. With the production hunks reverted, `correlator.match_existing` does not exist, so cases 1–7, 1b and 10 fail with `AttributeError` inside the test body, which counts as red, not as an import failure. This holds only if the test imports modules present on the base (`autobook.pipeline.correlator`, `autobook.staging`, `autobook.book.reader`, `autobook.cli`, `autobook.pipeline.decide`) and reaches new names inside test bodies. **Base:** this bundle builds in a later wave than every id in `Depends on` (239 in wave 0; 240 and 238 after it), so Do builds on, and C4-verify resets to, the wave's folded integration branch (`$PDCA_VERIFY_BASE`, honoured by `engine/scripts/run-verify.sh:60-73`). That branch must carry #239's `existing` contract, #240's `trade_evidence` flag and #238's `bookmarks` section on `main`. It is not built on bare `main`. If any of the three is not accepted, the flow never reaches this bundle, so the red leg measures this patch alone. **Gate gap:** as for #239, C4-verify runs 0 tests until the harness fix Ralphovi/autobook-pdca#40 lands; until then Do records plain-pytest red/green in `build-notes.md`, and C4 UNVERIFIABLE is a §6 item.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Depends on:** 239, 240, 238, 31
- **Ordering note:** #35 was split at its re-plan (2026-12-15): the `existing` core is #239 and the §18.1 trade-evidence flag this slice reads is #240 (which depends on #239); bookmarks are #238, without which this slice must not ship, so #238's bookmark filter is in this slice's predicate (criterion 10). It runs after all three. **#238 is an open tracker issue (Ralphovi/autobook#238) with no bundle in this batch yet.** Until it is briefed and accepted, the flow holds this bundle as unschedulable. That is intended: per #238 ("Must land before: #36 ships"), this slice must not run on a base without bookmarks. NEEDS-HUMAN: brief #238 (it depends on #239 and edits `reader.py`/`contracts.py` and bumps the `existing` version, like #240, so it must declare `Conflicts with: 240` or `Depends on: 240`). #31 is closed (COMPLETE). #7 depends on this bundle and builds on it in the same module. #232 calls both from `propose`. This also fixes the defect filed as #229 (`Store.claims()` omits creator claims), but the PR does **not** close #229: it references it as `Refs #229`, never with `Fixes`/`Closes`/`Resolves` (human, 2026-12-15).
- **Surfaces:** data
- **Scope:** The search in the correlator block (`src/autobook/pipeline/correlator.py`, a stub today), as a new function `match_existing`: its predicate, the in-call claim bookkeeping, the result per line and the fail-closed holds. Also the claim lookup in `src/autobook/staging.py` (`Store.claims()`), and the one-line move of `autobook.pipeline.correlator` into `IMPLEMENTED` in `tests/test_skeleton.py` (origin/main `:21-38`). That move is needed because the module's `__all__` grows past one name, which `test_every_block_has_one_entry_point_that_is_not_implemented` forbids for unimplemented blocks. This bundle owns that edit; #7 does not repeat it.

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
- **Difficulty:** medium
- **External dependencies:** none
- **Test file:** tests/test_match_existing.py
- **Citations expected:** Do must cite path:line on the target branch for every change. Peer callsites to mirror:
  - Extend the claim lookup in place (`src/autobook/staging.py:624-631`, statuses `_CLAIMING` at `:327`). `decide` consumes it at `src/autobook/pipeline/decide.py:130` and in `_check_claims` (`:479-489`). For every row *not* decided in the review file, `decide` gets creator claims with no change of its own. For a creator row that *is* decided in the file (an `unverified` or `applied` row: `reject_unverified`, `rebind_unverified`, `applied` outcomes, `decide.py:210-213`), `_check_claims` pops its claim and re-adds only `matched_entry`, so its creator claim is dropped for that check. That residue stays with #229 and is out of scope here (see Open questions), which is why the PR says `Refs #229`, not `Fixes`. Do does not edit `decide.py`.
  - Stage lines in tests as `tests/test_admission.py` does (`XDG_DATA_HOME` = `tmp_path`, `cli.main(["propose", …])`, `:262`, `:2692`).
  - Build the `existing` contract through #35's reader API, never by hand-writing its JSON.
- **Prior-art check (triage cycles):** Searched by path (`src/autobook/pipeline/correlator.py`, `src/autobook/staging.py`): the correlator is the skeleton stub (#22, `23ce73f`). Staging gained `matched_entry` / `match_source` / `applied_entry` and `claims()` for `decide` (#194, PR #225). #229 (open) records that `claims()` misses creator claims. There are no open PRs and no closed-unmerged PRs on these paths.
- **Disposition hint:** new-feature

## Motivation

Without the search, a line the user already booked by hand, or a transfer's second side, would be booked again: a duplicate in the ledger (`sev:critical`, P0). This slice is the decision; #232 makes `propose` act on it.

## Design

**Input.**
- The lines to search: proposal ID, source account, post date, amount in cents, currency, status.
- The `existing` contract, built by the caller from the line windows (D−5 … D+5).
- The claims in force, from `Store.claims()`.
- Which source accounts are configured with more than one currency.

The function writes nothing.

**Entry point.** `match_existing(lines, existing, claims, unverified, multi_currency_sources)` in `src/autobook/pipeline/correlator.py`, added to `__all__`. It returns one result per line, keyed by proposal ID: `match_existing` with claim key, `queue` with reason, or no match. `lines` are the inputs below. `existing` is #35's contract object. `claims` is `Store.claims()` as returned. `unverified` is the set of proposal IDs in `unverified` status, read by the caller. `multi_currency_sources` is the set of source accounts configured with more than one currency. Do may choose the concrete types; the name and the five roles are fixed, because #38 and #232 call it. `correlate_transfers` is left exactly as it is for #7.

**Order.** Lines are searched in a fixed order: post date, then proposal ID. A line matched earlier in the call claims its entry for the lines after it. Two lines never select the same entry (AGENTS.md, *A pending match claims too*).

**The predicate.** The candidates for a line of source account S, currency C, amount A and date D are the `existing` candidates for `(S, C, A, D−5, D+5)`, minus every entry claimed for (S, C) by **another** row, minus every entry dated on or before the bookmark's `through_date` for (S, C) in #238's `bookmarks` section (§8.2: "an entry on or before the bookmark is evidenced already and is never a new candidate"). No bookmark for (S, C) filters nothing. The filter is in this function, not only in the caller's request window, so the writer (#38) gets it when it re-runs the predicate. Net movement in S and C equal to A is #239's contract. A row never excludes its own candidate.

**Claims (`Store.claims()`).** An entry is claimed for (S, C) by a row of S and C in `pending`, `approved`, `unverified` or `applied` that refers to it:
- through `matched_entry`, or
- as its **creator**: the row's proposal ID is the entry's `autobook-id`, once the row is `applied` or while it is `unverified`. `Store.claims()` cannot see the ledger, so the staging condition is: status `applied` or `unverified`, `matched_entry IS NULL`, and `disposition IN ('create', 'create_split')` (`staging.py:137-139`). The tuple is `(source_account, currency, proposal_id, proposal_id)`. The entry key is the proposal ID, which is the created entry's `autobook-id` and therefore its claim key.

Each row yields **at most one** tuple. A matched row (`matched_entry` set) is never also a creator. This matters because `decide._check_claims` folds the claims into a dict keyed by proposal ID (`decide.py:479-482`), so a second tuple for one proposal would silently replace its match claim (criterion 8b).

A `rejected` or `skipped` row claims nothing. An `autobook-id` alone does not exclude an entry: the first side's created entry is claimed for A only, so B's search finds it (§8.2).

**Result per line.** Reasons are fixed text, never a memo, name or amount.

| Candidates | Result |
|---|---|
| exactly one | `match_existing`, with the claim key: the valid `autobook-id`, else the content hash. |
| two or more | `queue`, "ambiguous match". Never guess. |
| none | No match. The line goes on to classification, so a new line does not block every create. |

**Fail-closed holds.** The line is queued, never matched automatically, when any of the following holds. Each has a named source, so none needs a contract change:
- the single candidate's `autobook-id` has a ledger-wide count above 1 (uniqueness is a condition for accepting a match). Source: #35's `ids` entry for that ID, its ledger-wide count.
- the candidate is claimed by an `unverified` row of any account (a hard hold, §8.2). Source: `claims` joined to the `unverified` input.
- it moves more than one currency. Source: the candidate's net movement per account and currency (#35), with non-zero movement in two or more currencies.
- it is trade evidence (§7, §18.1). Source: the candidate's trade-evidence flag (#240). This slice only reads the flag, while #127 owns the trade screens. The caller passes the flag's inputs (clearing and settlement accounts, known currencies) when it builds the request, and the tests pass them directly.
- the source is configured with more than one currency (until #128). Source: the `multi_currency_sources` input.

**Boundary.** The correlator imports `autobook.contracts` and `autobook.staging` types only, never `beancount` (`tests/test_import_boundary.py`).

## Alternatives considered

- **Call it from `propose` in this slice.** Cut to #232, which calls search, classification and correlation in order once, instead of `propose` being edited twice.
- **Keep `claims()` match-only and add creator claims inside the search.** Rejected. `decide` would keep accepting a second claim on a created entry (#229), and the two lookups would drift.
- **Queue lines with no candidate (the issue's literal "None → queue").** Rejected. It would queue every new line. "Absent → queue" applies to a row that needs a match, which #7 handles ("pending transfer").

## Impact & compatibility

A new function in a stub module, and a wider `Store.claims()`. The only existing consumer is `decide`, which then refuses a second claim on a created entry. No schema change. Per INTEGRATION §4 this is NEEDS-HUMAN: `match_existing` with per-account claims is a hard rule.

## Open questions

1. **Settled by the human (2026-12-24): "none → no match" is confirmed.** A line with no candidate goes on to classification and is not queued. The question was "none → no match" against the hard rule "an ambiguous or absent match is queued" (AGENTS.md `:299-300`; §8.2 `0005:1437`; the issue's "None or several → queue"). The brief reads "absent" as applying to a row that needs a match. §8.2 opens with "The statement line is already in the ledger", and the pipeline order puts the search *before* classification for every line (`0005:199-200`, "correlate (transfers, match_existing) → classify"; AGENTS.md *A transfer is booked once*). On that reading, a new line with no candidate goes on to classification, and a row that must find a match (a transfer's second side) is queued by #7 as "pending transfer". The literal reading would queue every new line. The human has confirmed this reading; a docs follow-up aligns AGENTS.md's wording. Do does not edit AGENTS.md.
2. **NEEDS-HUMAN: #229's residue.** `decide._check_claims` drops a creator claim for a creator row decided in the same review file (see Citations). This slice does not close that case. It stays on #229.
**Settled at Plan (human, 2026-12-15):** the PR does not close #229; it cites it as `Refs #229` only.
**Settled at Plan (human, 2026-12-15):** the four fail-closed holds stay as interim safety until #127 and #128 own them.

Plan-review response (1st; its point (1) is superseded by the 2nd below, since #35 was split into 239/240/238): Revised. (1) The base is the wave-folded branch (`$PDCA_VERIFY_BASE`) carrying #35. `Depends on: 35` gates this bundle, and in the wave model `Stacks on` is subsumed, so no merge to `main` is needed first. The Falsifiability field now says so. (2) "None → no match" is now an explicit NEEDS-HUMAN for sign-off, with its source reading cited. (3) Each hold names its source field (`ids` count, net movement per currency, trade-evidence flag, `unverified` input, multi-currency input). No contract widening is needed. (4) The entry point is named `match_existing`, `correlate_transfers` is left for #7, and the `test_skeleton.py` IMPLEMENTED edit is scoped here (criterion 9). (5) The `decide` claim is corrected: a creator row decided in the same file loses its creator claim in `_check_claims`. That residue is recorded as staying on #229 (NEEDS-HUMAN), and the PR stays `Refs #229`.

## STOP discipline

Draft only until Check sign-off. Pushing to a feature/draft branch and opening a
draft PR MAY happen during the cycle (useful for CI feedback). The PR MUST NOT be
marked ready before sign-off accepts.

Plan-review response (2nd): Revised. (1, 2) #238 is a real open issue
(Ralphovi/autobook#238, "Must land before: #36 ships") but has no bundle. `Depends on:
238` stays, so the flow holds this bundle rather than shipping it without bookmarks.
Because #238 is a prerequisite, the bookmark filter is now in scope (predicate and
criterion 10), not out of scope. Briefing #238 is flagged NEEDS-HUMAN in the Ordering
note. (3) The Falsifiability base text now names the declared ids (239, 240, 238) and
what `$PDCA_VERIFY_BASE` must contain, and names the harness gate fix
(autobook-pdca#40). (4, 5) The creator-claim staging condition is pinned (applied or
unverified, `matched_entry IS NULL`, create disposition, one tuple per row), and
criterion 8b covers the `decide` regression. (6) "None → no match" stays the human's
call (Open question 1), but is now pinned by one test only (1b). Cases 3, 5 and 6 no
longer depend on it, so if sign-off rejects that reading, only 1b and the table row
change.

## Iteration 1 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 1): rebuilding for the implementation-level findings — C5 Causal adequacy — Restore the ambiguity hold when one row has both a hash and an ID claim on the same entry — in the local reproduction, counting both concealed an unrelated duplicate and let the search choose a different entry automatically (`src/autobook/pipeline/correlator.py:90`, `src/autobook/pipeline/correlator.py:117`, `src/autobook/pipeline/correlator.py:170`).; `src/autobook/pipeline/correlator.py:113-120`: **an entry carrying a copied `autobook-id` is reported as "no match" instead of queued.** The duplicate-ID hold (`:128`) is checked only on the one *free* candidate, after claims have removed the others. The leftover-copy check (`:117`) counts only copies inside this line's window and at this line's amount.; `src/autobook/pipeline/correlator.py:124`: **a row's own `unverified` claim holds the row.** `waiting` does not exclude `line.proposal_id`, while `claimed` (`:105-110`) does. Reproduced: an `unverified` row with `matched_entry` = its only candidate returns `queue`, "the entry is claimed by an unverified row", where the row is itself. The brief says "A row never excludes its own candidate" and wants the predicate reusable by the writer (#38) in recovery, where `unverified` rows are searched again; such a row could never pass. `test_a_row_never_excludes_its_own_candidate` tries only `approved`. Exclude the line's own proposal, or document that callers must.; `tests/test_match_existing.py:443-453`: **criterion 6's "post date first" order is not pinned.** Changing the sort at `correlator.py:87` to `proposal_id` alone leaves all 41 tests in the module green. `stage()` always creates the earlier-dated line first, so ID order and date order agree. Stage the later-dated line first so that they disagree.; `src/autobook/pipeline/correlator.py:157-161,170-173` and `src/autobook/staging.py:847`: **other branches whose removal no test notices.** Each of these mutations left all 41 tests green:; **High (a row booked twice), `src/autobook/pipeline/correlator.py:117-128`: a copied `autobook-id` hides the entry that evidences the line.**. Deferred, not addressed here: 12 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v1/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 2 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 2): rebuilding for the implementation-level findings — C5 Causal adequacy — Preserve the ambiguity and unverified holds — two reader-backed reproductions returned no match and would let classification consider a create when an indistinguishable copy or an unverified write still explained the line. `src/autobook/pipeline/correlator.py:104`, `src/autobook/pipeline/correlator.py:150`. Deferred, not addressed here: 12 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v2/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 3 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 3): rebuilding for the implementation-level findings — `src/autobook/pipeline/correlator.py:172-176`: **no test pins that a line reads the answer to its own search.** The code is correct, but either of these mutations leaves all 64 tests in `tests/test_match_existing.py` green: dropping `search.account` from the comparison, or dropping `search.amount_cents`. Dropping `search.currency` also survives. With either of the first two, a line takes the candidates of another account's or another amount's search, which is a wrong match.. Deferred, not addressed here: 14 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v3/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 4 — carry-forward (from the previous attempt)
- Sign-off rationale: Keep the round 4 code as the base: the gates pass and the search is sound. The same three points came back over several rounds because the brief leaves them open or contradicts proposal 0005. The brief must decide them: 1. Transfers across a bookmark: criterion 10 drops every entry on or before the bookmark, but 0005 §11.3 keeps an unmatched in-transit counterpart as a candidate (`src/autobook/pipeline/correlator.py:197-207`). Suggested: entries listed in `Bookmark.in_transit` stay candidates until matched. 2. Sources with more than one currency: the hold applies only where a free candidate is left (`src/autobook/pipeline/correlator.py:132`). The brief's hold and its result table disagree, 0005 §7 has the user decide every such line, and #232 criterion 14 relies on #36 queueing every one. Suggested: queue every line of such a source with that hold's reason, with or without a candidate, checked first. 3. The hold of an `unverified` row is lost when its entry is edited or loses its `autobook-id` (`src/autobook/pipeline/correlator.py:129-131`), against 0005 §8.2. Decide: queue possible counterparts when the held entry cannot be found by ID or hash, or name an issue that blocks #232 and #38. The planned #298 screen does not cover entries without an `autobook-id`. Also adopt in the brief the wider `Store.claims()` condition, which counts applied or unverified rows with a saved destination (`src/autobook/staging.py:845`): `decide` leaves `disposition` unchanged when it approves a create.
- Sign-off session carry-forward (captured live, before §9 flattened it):
  Keep the round 4 code as the base: the gates pass and the search is sound. The same three points came back over several rounds because the brief leaves them open or contradicts proposal 0005. The brief must decide them:
  1. Transfers across a bookmark: criterion 10 drops every entry on or before the bookmark, but 0005 §11.3 keeps an unmatched in-transit counterpart as a candidate (`src/autobook/pipeline/correlator.py:197-207`). Suggested: entries listed in `Bookmark.in_transit` stay candidates until matched.
  2. Sources with more than one currency: the hold applies only where a free candidate is left (`src/autobook/pipeline/correlator.py:132`). The brief's hold and its result table disagree, 0005 §7 has the user decide every such line, and #232 criterion 14 relies on #36 queueing every one. Suggested: queue every line of such a source with that hold's reason, with or without a candidate, checked first.
  3. The hold of an `unverified` row is lost when its entry is edited or loses its `autobook-id` (`src/autobook/pipeline/correlator.py:129-131`), against 0005 §8.2. Decide: queue possible counterparts when the held entry cannot be found by ID or hash, or name an issue that blocks #232 and #38. The planned #298 screen does not cover entries without an `autobook-id`.
  Also adopt in the brief the wider `Store.claims()` condition, which counts applied or unverified rows with a saved destination (`src/autobook/staging.py:845`): `decide` leaves `disposition` unchanged when it approves a create.
- Full previous attempt preserved in `iteration-v4/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).
