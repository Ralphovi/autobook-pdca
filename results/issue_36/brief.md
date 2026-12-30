# Design proposal — issue 36 / match-existing-search-and-claims

> Plan artifact (design-proposal form), re-planned on 2026-12-24 after four build rounds.
> The design is proposal 0005 §8.2 (search and claims), §7, §11.3 and AGENTS.md's hard
> rules, already merged, with one departure: a line with no candidate is "no match", not
> queued (*Decisions already made*). This slice is the search and the claim lookup, called directly.
> Do reads this file and the round 4 patch it starts from (*Starting point*).
> Line numbers are on the wave base `44d81be` unless marked "round 4".

- **Slug:** match-existing-search-and-claims
- **Kind:** enhancement (design proposal)
- **Goal:** The pipeline can tell, for each staged line, whether it is already in the ledger. The correlator's search looks in the line's **source** account in the `existing` contract and returns one result per line: exactly one unclaimed candidate → `match_existing` with the entry's claim key; several, or a hold → `queue` with a fixed reason; none → no match, and classification decides. Claims are per source account and currency, and come from rows that **matched** an entry and rows that **created** one, so a transfer's second side matches the entry its first side created, exactly once.
- **Success criterion:** The test module proves the following through `autobook.pipeline.correlator.match_existing`, on a synthetic ledger read by the reader and a staging store, both under `tmp_path`. Lines are staged with synthetic OFX through `autobook propose`, and statuses are set through the store. Cases 1 to 9 hold in round 4 and must stay green; cases 10 and 11 are what this round changes.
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
- **Falsifiability:** Red on the host under C4-verify (pytest, no Docker). With the production hunks reverted the correlator is the stub (`src/autobook/pipeline/correlator.py:16`), so cases 1 to 7, 10 and 11 fail inside their test bodies, and `Store.claims()` omits created entries (`src/autobook/staging.py:827-835`), so case 8 fails on its assertion. Round 4's gate run showed this: 70 of 79 red without the fix, 79 green with it. The matched-row half of case 8 and case 9 are guards and pass on both legs. A missing function says little about cases 10 and 11, so Do also runs their new tests **against the unchanged round 4 `correlator.py`** and records the result in `build-notes.md`. There, the listed-entry cases that expect a match, a hold or "ambiguous match" must fail, and so must the multi-currency cases other than "one free candidate". The test module imports only what the base has and reaches new names inside test bodies. **Base:** the wave's integration branch (`$PDCA_VERIFY_BASE`), which must hold the `existing` contract, the `trade_evidence` flag and the `bookmarks` section.
- **Invariant to restore:** No line is matched or passed on as new while the ledger, the claims or the bookmark say that an existing entry may already be that line, except where *Known limits* below names the issue that owns the gap. Sources: proposal 0005 §7 (`:1332-1342`), §8.2 (`:1475-1486`), §11.3 (`:2852-2856`, `:2899-2907`); AGENTS.md, *`match_existing` searches the row's source account* and *A pending match claims too*.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Depends on:** 239, 240, 238, 31
- **Ordering note:** #239, #240 and #31 are merged to `main`. #238 (bookmarks) is built and is draft PR Ralphovi/autobook#307, so this bundle builds on the integration branch that folds it, and #307 must merge before this PR does. #297, #298, #232 and #128 build on this bundle. #232's criterion 14 relies on case 11: every line of a multi-currency source is queued with this slice's fixed text.
- **Surfaces:** data
- **Scope:** The search `match_existing` in `src/autobook/pipeline/correlator.py`, the claim lookup `Store.claims()` in `src/autobook/staging.py`, the correlator's move into `IMPLEMENTED` in `tests/test_skeleton.py`, and the documents that describe them (Design, *Documents*). / out of scope, each with its own home:
  - Calling the search from `autobook propose` and recording its results: #232.
  - Searching again at apply, in the read-back and in recovery: #38. Keep the predicate one function the writer can call.
  - An `unverified` row's hold on an entry that was edited or lost its `autobook-id`: #302 and #38 (*Known limits*).
  - Writing the bookmark and its in-transit list, and noticing that a listed entry was edited: #274 (*Known limits*).
  - The wording of "absent → queue" in AGENTS.md, 0005 and ch.8: #308 (*Decisions already made*).
  - Transfer pairing (#297), the screen against booked transfers (#298), the FX-leg gate and claim-blind candidates (#128), trade screens (#127), candidate lines in the review file (#299).
  - Creator claims that `decide._check_claims` drops for a row decided in the same file (`src/autobook/pipeline/decide.py:481-506`): #229. Do does not edit `decide.py`.
  - The reader, the `existing` contract, AGENTS.md, any proposal or specification, and any write to the ledger or to `proposals`.
- **Difficulty:** medium
- **External dependencies:** none
- **Test file:** tests/test_match_existing.py
- **Citations expected:** Do must cite path:line on the target branch for every change. Callsites to use:
  - `Bookmark` with `in_transit` (`src/autobook/contracts.py:591-606`), and `Candidate` with `claim_key` and `content_hash` (`:470-486`).
  - How the reader fills `in_transit` from the directive (`src/autobook/book/reader.py:1299-1304`): identities separated by spaces, each an `autobook-id` or a content hash.
  - `decide` approving a create without changing `disposition` (`src/autobook/pipeline/decide.py:398-404`).
- **Prior-art check (triage cycles):** Searched by path on 2026-12-24 (`correlator.py`, `staging.py`, ch.5, ch.9, the threat model). On `main` the correlator is still the skeleton stub (`23ce73f`; `2d0c81d` changed it for the ledger design). No closed, unmerged PR touches any of these paths. Open PRs: #307 (#238) edits ch.5 and the threat model and is in the base; #305 also edits the threat model, for another issue.
- **Disposition hint:** new-feature

## Starting point

Round 4 passed every gate, and its search was judged sound. **Do not rebuild it.** Apply `results/issue_36/iteration-v4/patch.diff` (in the bundle directory, beside this file) to the worktree and change only what this brief changes. Its base blobs are identical to those of `44d81be`. If it does not apply, stop and report that.

What changes against round 4:
1. Entries the bookmark lists as in transit stay candidates (case 10).
2. The multi-currency hold covers every line of the source and is decided first (case 11).
3. The documents: the multi-currency limit is gone, the in-transit limit is replaced by what it still depends on, and every limit names its issue.

Everything else in round 4 is confirmed, including the points its notes put up for decision: `Line` has no status; a match of a `skipped` or `rejected` line claims its entry; a 0.00 line gets no match, except on a multi-currency source; an `unverified` claim in the line's own account queues the line.

## Design

**Entry point.** `match_existing(lines, existing, claims, unverified, multi_currency_sources)`, as in round 4. The name and the five roles are fixed, because #232 and #38 call it. It writes nothing. Queue reasons are fixed text, never a memo, name, account or amount.

**The predicate.** For a line of source account S, currency C, amount A and date D: the entries `existing` returns for (S, C, A), dated D−5 to D+5, less those at or before the bookmark of (S, C) that it does not list as in transit, less those another row claims for (S, C).

**In transit.** A bookmark is written when a statement completes, and `autobook-in-transit` lists the postings by which the ledger's balance differs from the bank's on that day (0005 `:2852-2856`, `:2868-2872`). Without this rule, a transfer booked from A on 31 March and credited to B on 1 April gets "no match" in B once B's March statement completes, and can be booked twice. §11.3 keeps such a posting as a candidate "until one does" match it. "Until matched" needs no code of its own: the matching row's claim excludes the entry, and once that row's statement completes, the newest bookmark no longer lists it. An entry is listed if its `claim_key` **or** its `content_hash` is in `in_transit`, because an entry matched by hash may gain an ID later.

0005 is not consistent about who is on that list. §10.3 step 7 records only the postings "that lines dated after it matched" (`:2152-2154`), which leaves out a counterpart no line has matched yet. §11.3 has such a counterpart "recorded there" (`:2904-2907`), and step 7 itself adds it to the expected balance (`:2071-2089`), so the bookmark's two balances only agree with the list if it is on it. This slice follows §11.3. It reads the list and does not write it, so the transfer above is only safe once the writer (#274) lists unmatched counterparts too (*Known limits*).

**Order of the answers for one line.** The first that applies wins:

| # | Condition | Result |
|---|---|---|
| 1 | S is in `multi_currency_sources` | `queue`, "the source account has more than one currency" |
| 2 | several free candidates, or unclear which of several identical ones is free | `queue`, "ambiguous match" |
| 3 | any candidate, claimed or not, has an ID that is on more than one entry | `queue`, that hold's reason |
| 4 | any candidate, claimed or not, is claimed by another row that is `unverified` | `queue`, that hold's reason |
| 5 | no free candidate | no match |
| 6 | the candidate moves more than one currency, or is trade evidence | `queue`, that hold's reason |
| 7 | one free candidate | `match_existing` with its claim key |

Row 1 needs nothing from the contract and is decided before the search is looked up, so a missing search raises no error there. 0005 §7 has the user decide **every** line of such a source, because one leg of a conversion looks like an ordinary line. "No match" would send the other leg to classification and on to a create.

**Claims (`Store.claims()`).** At most one tuple per row, `(source_account, currency, entry, proposal_id)`:
- a row with `matched_entry`, in `pending`, `approved`, `unverified` or `applied`: that entry;
- a row without one, in `applied` or `unverified`, that is a create: its own proposal ID, which is the entry's `autobook-id`. A create is a row whose `disposition` is `create` or `create_split`, **or** which has a saved `approved_account` or `approved_splits`. The second half is needed because `decide` saves the destination of a create and leaves `disposition` as it was.

One tuple per row matters: `decide._check_claims` keys the claims by proposal ID, so a second tuple would replace a row's match claim.

**Known limits.** Three gaps are left open here. Do adds no partial rule for them, and no test that pins today's behaviour as wanted.

*1. The list must hold unmatched counterparts (#274).* If #274 writes the list by §10.3's narrower sentence, B's line gets "no match" and the transfer can be booked twice. Case 10 cannot show this, because its fixture writes the directive by hand. No code writes a bookmark today.

*2. A listed entry that is edited (#274).* A new payee, narration, flag or tag changes the content hash, and an `autobook-id` can be removed. The entry is then no longer recognised as listed, and its line gets "no match". The check on every run does not report it, because it compares balances only (0005 `:2930-2934`) and these edits move none. The contract cannot show it either: `existing.ids` lists entries with an ID only.

*3. The hold of an `unverified` row (#302, #38).* The hold is found by the claim's ID or hash. If the user edits a held hand-written entry, or removes a held entry's `autobook-id`, it is no longer found and the entry can be matched. 0005 §8.2 forbids that, and it is **deliberately not solved here**:
- No row can be `unverified` yet. No code in `src/` sets that status; `apply` and `autobook resolve` will (#38). So #232 is not affected.
- 0005 gives the question of which lines such a hold covers to the recovery specification (`:1485-1486`, `:2371-2374`). That is #302, criterion 6. A rule invented here would pre-empt it.
- The contract cannot answer it: `existing.ids` lists entries with an ID only, so whether a hand-written entry is still in the ledger cannot be seen outside the searched windows.

#38 must not write an `unverified` row before it implements #302's answer; a comment on #38 records this. #302's criterion 6 asks for "the footprint of a hard hold when the write or the match was edited or can no longer be located".

**Documents, in the same PR.** Round 4's edits stay, with these changes:
- `docs/design/architecture/05-building-block-view.md`, *Correlator*: describe the in-transit rule and the multi-currency rule as built, and remove the limit about multi-currency sources. Replace the limit about postings in transit with *Known limits* 1 and 2, naming #274: the rule protects a transfer only if the writer lists unmatched counterparts, and an edited entry is no longer recognised. The multi-currency hold moves out of the list of holds on a single candidate. The limit about the `unverified` hold names #302 and #38. The one about "no match" names #38, whose apply screens created rows again (§10.3 step 3).
- `.oss-scanner/threat_model.md`, *Correlation pass*: the same corrections.
- The docstrings in `correlator.py` that describe the bookmark and the holds.

**Boundary.** The correlator never imports `beancount` (`tests/test_import_boundary.py`). All fixtures are synthetic.

## Alternatives considered

- **Queue lines while an `unverified` row's entry cannot be found.** Not taken, for the three reasons under *Known limits*, 3. A narrow rule has holes, because an edit may change amount, date or account. The rule without holes queues every line of every account, and for hand-written entries it also fires when the entry is untouched but outside the searched windows.
- **Drop every entry on or before the bookmark** (the earlier brief). Contradicts §11.3 and books a transfer across a bookmark twice.
- **Hold a multi-currency source only where a free candidate is left** (the issue's text, and the earlier brief's table). The issue queues such a line "instead of matched" and sends one with no candidate to classification. Contradicts §7 ("the user decides every line") and #232's criterion 14 ("Every line **of** M is `queue`, never `create` or `match_existing`"). This is a deliberate departure from the issue; the PR description says so.
- **Queue lines with no candidate** (the issue's literal "None → queue"). Rejected by the human on 2026-12-24: it would queue every new line.

## Impact & compatibility

A new function that no command calls yet, and a wider `Store.claims()`, whose only consumer is `decide`; it now refuses a second claim on a created entry. No schema change. Per INTEGRATION §4 this is NEEDS-HUMAN at sign-off: `match_existing` with per-account claims is a hard rule. The PR closes #36 and says `Refs #229`, never `Fixes`, `Closes` or `Resolves` for #229.

## Decisions already made

For the reviewers: these are settled and are not open findings unless the code departs from them.
- "None → no match" (human, 2026-12-24), as the issue says: "A line with no candidate goes on to classification". It departs from merged text in three places: AGENTS.md `:294-295`, 0005 `:1458` and `docs/design/architecture/08-crosscutting-concepts.md:111`. All three are aligned in one separate change, not in this PR: #308. Ch.5's own sentence is corrected here, as in round 4.
- The four interim holds stay until #127 and #128 own them (human, 2026-12-15).
- #229 stays open, with the residue in `decide._check_claims` (human, 2026-12-15).
- The wider create condition in `Store.claims()` (human, round 4 sign-off).
- In-transit entries stay candidates, and the multi-currency hold covers every line (human, round 4 sign-off, as suggested there).
- The `unverified` hold through an edit or a lost ID is left to #302 (defines it) and #38 (implements it); no rule for it here (human, 2026-12-24).

## Open questions

None. The two follow-ups are on the tracker: a comment on #274 records *Known limits* 1 and 2 and the correction 0005 `:2152-2154` needs, and #308 aligns the "absent → queue" wording.

## Plan-review response

Plan-review response: all five findings of 2026-12-24 were checked against `44d81be` and the tracker, and the brief was revised for each: (1) and (2) *In transit*, *Known limits* 1 and 2, *Documents*; (3) *Decisions already made*; (4) *Alternatives considered*; (5) cases 7, 10 and 11, and row 1 of the table. The writer the first finding calls #38 is #274. Round 4's patch applies cleanly to `44d81be`.

## STOP discipline

Draft only until Check sign-off. Pushing to a feature/draft branch and opening a
draft PR MAY happen during the cycle (useful for CI feedback). The PR MUST NOT be
marked ready before sign-off accepts.
