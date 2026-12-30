# Brief — correlator-booked-transfer-screen

> Child 2 of the issue-7 split: the amount-independent transfer screen, at proposal time. The
> design is proposal 0005 §7 (*A booked side whose amount differs*) and §8.2 (*only validated
> claims hide evidence*), already merged. Do reads only this file.

- **Slug:** correlator-booked-transfer-screen
- **Defect / goal:** Goal: a create that may be the second side of a transfer Autobook has already booked at another amount is queued, not booked again. The exact search (#36) misses that case: A's −105 was booked as +105 to B, and B's own line says +98. The pairing pass misses it too, because the first side is no longer a staged, unbooked row. Nothing on the base compares a create with booked entries regardless of amount.
- **Success criterion:** A new test module proves the following through a new function, `autobook.pipeline.correlator.screen_creates`. The `existing` contract is built by the reader from a synthetic ledger, and the staging store is under `tmp_path`:
  1. The ledger holds an entry Autobook created from an A line (its `autobook-id` is the proposal ID of an `applied` row of A) that moves B by +105 EUR. A create-eligible B line of +98 EUR in the window is queued "transfer amounts disagree".
  2. The same holds in a destination leg: a create from A that posts into B is queued when the ledger holds an entry created from **another** A line, or from a line of a third account, that moves B with the same sign and currency as that leg, in the window. Two legs into one account are summed first. The creating row is `applied`, with `applied_entry` and a current `applied_hash`, as #38 will write it.
     - It also holds where B is an asset or liability account of the user's that is no configured source.
  3. None of these queues the row: an entry of the opposite sign, in another currency or outside the window; an entry created from a line of the searched account itself (in the source account, and in a leg an entry created from a B line, its creating row fully `applied` as in case 2); an entry with no `autobook-id`; one that moves only an income, expense or equity account of the row.
  4. Once an `applied` B row in that currency validly claims the entry (`applied_entry` is its ID, and `applied_hash` is its current fingerprint), the B create is not queued.
  5. The claim does not hide the entry, and the create is queued, in each of these cases: the claiming row is `pending` or `approved`; it claims in another currency; the entry was edited since (another fingerprint) or `applied_hash` is NULL; a copy of the entry with the same `autobook-id` is in the ledger (count 2).
  5b. **Hard hold.** Where an `unverified` row claims an entry found, by a match or as the row that created it, the create is queued with #36's text for that hold ("the entry is claimed by an unverified row"), and the finding is marked as held. That no approval overrides it is up to those who read the mark (#299, #38).
  6. An occurrence whose `autobook-id` names no row in staging queues the create: its origin is unknown.
  7. Every screened row carries its result: per searched account and currency, the ID, the review fingerprint and the count of each entry found, and whether it is held (case 5b). A row with no finding carries an empty result, distinct from "not screened".
  8. A create whose window is missing from the contract is an error, never an empty result.
  9. The screen changes nothing else. Rows the pairing queued keep their reason. For a kept side of a pair that the screen queues, the other side stays "pending transfer" and the reservation set is unchanged. With an empty ledger, every decision of the pairing pass comes through unchanged.
- **Falsifiability:** Red on the host under C4-verify (pytest, no Docker). **Base:** the wave's folded integration branch (`$PDCA_VERIFY_BASE`), which carries the sibling's accepted pairing pass and #36. The names below are those of the sibling's brief; where its code differs, the code wins. With this patch's production hunks reverted, `correlator.screen_creates` does not exist, so every case is red with `AttributeError` inside its test body. The test may import only modules the base has (`autobook.pipeline.correlator`, `autobook.staging`, `autobook.contracts`, `autobook.book.reader`) and reaches new names inside test bodies.
- **Invariant to restore:** No create is proposed while an entry Autobook booked from another account's line may be its first side and no validated match accounts for that entry. Sources: proposal 0005 §7 and §8.2; AGENTS.md *A transfer is booked once*.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Depends on:** 36, 297
- **Ordering note:** Takes the sibling's per-row result as input, and edits the same two source files. #36 is declared too, because this function uses its text for an `unverified` claim and its `claims()`. On 2026-12-24 #36 waits for sign-off and #297 is not built; the driver builds this bundle only when both are accepted. The `existing` contract's `screen` section is on `main` (#239). #232 calls this after the pairing pass, and #38 calls it again at apply.
- **Surfaces:** data
- **Reproduction:** n/a (new behaviour). On the base, the B line of case 1 comes out of the pairing pass create-eligible.
- **Scope (one logical fix) / out of scope:** In `src/autobook/pipeline/correlator.py`: `screen_creates`, added to `__all__`, and `screen_windows`, which says which `ScreenWindow`s a set of creates needs, so that the caller can build the `ExistingRequest`. In `src/autobook/staging.py`: one small read of the validated claims, next to `claims()` (`:827`). `claims()` itself stays as it is, because it carries claims of every status and never `applied_entry`. Docs currency, in the same PR (under `docs/design/architecture/`): ch.5 *Correlator* (`05-building-block-view.md:826-843`) does not mention this screen, so add it there in short, with a pointer to §7; and move the screen from "not built" to "built" in the status of ch.9, order 7 (`09-build-order-and-roadmap.md:49`), which the sibling changes first.

  Out of scope, each with its own home:
  - Changing the pairing, the side choice or the reservations: the sibling child.
  - Calling this from `autobook propose`: #232.
  - At apply: running it again, conflicts between two selected rows, the pre-write projection: #38.
  - Writing the result to `reviews.baselines`, and a create approved over the entries shown: the review-file specification.
  - Trade and settlement screens (#127), the FX-leg gate (#128).
  - Refusing an approval over a held entry: #299 at `decide`, #38 at apply. This slice marks it.
  - A first side that B's own line booked as something other than a transfer (B's +98 as income, then A's −105 to B). It is no finding here (*What counts as a finding*). At an equal amount apply's search in the destination account finds it (0005 `:1889-1899`, #38). At another amount B's closing balance shows it.
  - Provenance of entries whose creating row has left staging with its completed statement: #217. Case 6 is the fail-closed answer until then.
  - Any change to the `existing` contract or the reader, and any write to the ledger or to staging.
- **External dependencies:** none
- **Test file:** tests/test_transfer_screen.py
- **Difficulty:** medium
- **Citations expected:** Do must cite path:line on the target branch for every change. Peer callsites to mirror:
  - `ScreenWindow`, `Occurrence` and `ScreenResult` (`src/autobook/contracts.py:276`, `:525`, `:539`). The sign is the searched account's own movement: `debit` is negative, `credit` positive (`:121-123`).
  - `Reading.existing` (`src/autobook/book/reader.py:253`) to build the contract in tests; never write its JSON by hand.
  - `Store.proposals` (`staging.py:798`), which already gives the source account of a proposal ID. Reuse it for an entry's origin.
  - `Store.claims` (`staging.py:827`) as the form of the new read.
- **Prior-art check (triage cycles):** Searched by path (`correlator.py`, `staging.py`, `contracts.py`) on 2026-12-24: the reader answers `screen` windows since #239, and nothing in `pipeline/` asks for them. No open PR.
- **Disposition hint:** new-feature

## Design

**Rows screened.** Every row the pairing pass leaves create-eligible, whatever its destination: a credit classified as income may be a transfer's second side (§7). Rows it queued keep their decision and are not screened.

**Where it looks.** For each create, its source account with the sign of the line, and each destination or split leg that is one of the user's **own accounts**, with the sign of the row's net movement there. Own accounts are the asset and liability accounts of the `coa` contract, unimported ones included (0005 `:304`, `:1381-1382`), as `_Chart.own` has them (`src/autobook/pipeline/review_parser.py:402-406`). Per account and currency, within ±5 days of the line's date. A leg whose postings net to zero has no sign and needs no window.

**What counts as a finding.** An occurrence in that window, unless one of these holds:
- it was created from a line of the searched account itself (join its `autobook-id` to the creating row's source account in staging). Only another account's line can be a first side. **The origin is compared with the searched account, never with the create's own source account.** So in the leg into B, an entry of another A line counts, and one of a B line does not. 0005 says so twice: §7 looks for an entry "from another account's line, with a posting in this line's account" (`:1385-1388`), and §18.1 has "two A→B transfers in each other's transfer screen" (`:3700`);
- it is hidden by a **validated** claim of the searched account and currency: an `applied` row there has `applied_entry` = the occurrence's ID and `applied_hash` = its current review fingerprint, and the ID's ledger-wide count is 1.

**A creating row's own claim** needs no rule: its entry is left out in its own account by its origin, and in every other account the row claims nothing. So the read does not have to tell a creating row from a matching one.

**Why `applied_hash`.** For an entry Autobook created, `applied_entry` holds the `autobook-id`, which an edit does not change. §8.2 calls a claim validated only while the entry is unchanged, and `applied_hash` holds the fingerprint as validated (`05-building-block-view.md:2100`). The new read therefore returns `(source_account, currency, applied_entry, applied_hash)` of `applied` rows. A NULL hash hides nothing. No code writes `applied_hash` yet (#38 will), so tests set it with SQL.

**Names and inputs.** `screen_windows(rows, paired, own_accounts)` returns the windows. `screen_creates(rows, paired, existing, validated, origins, claims, unverified, own_accounts)` returns one result per screened row. `rows` and `paired` are the sibling's `TransferRow`s and `PairResult`s; "create-eligible" is `outcome == "create"`. `validated` is the new read, `origins` maps a proposal ID to its source account (from `Store.proposals`), and `claims` and `unverified` are what #36's `match_existing` takes. An unimported account has no claims, so a finding there is never hidden.

**Result.** One finding or more → the row is queued "transfer amounts disagree", or with the text of the hard hold if one of them is held. The text quotes no memo, name or amount. The findings are returned as a list of occurrences, so a copied entry is never collapsed into one, and an empty list is returned as such: a later review binds it as the baseline (§7).

**Pairing stays as it was.** A kept side that the screen queues keeps its reservation, and its counterpart stays queued. The user may still approve that create over the entry shown (not over a held one), so releasing the counterpart could book the transfer twice.

**Boundary.** The function writes nothing and never imports `beancount` (`tests/test_import_boundary.py`). All fixtures are synthetic.

## Alternatives considered

- **Run the screen inside `correlate_transfers`.** Rejected: the writer needs the screen alone at apply, and a new required input would change the sibling's signature and tests.
- **Let a pending or approved claim hide an entry.** Rejected by §8.2: claims of those statuses serve match selection only.

## Impact & compatibility

A new function that no command calls yet. No schema change: `applied_entry` and `applied_hash` exist since version 2 (`staging.py:188-189`). Per INTEGRATION §4 this is NEEDS-HUMAN at sign-off: "a transfer is booked once" is a hard rule. The PR closes its own sub-issue and says `Refs #7`, never `Fixes`, `Closes` or `Resolves` for #7.

## Open question

**NEEDS-HUMAN at sign-off: a second transfer to an unimported account.** 0005 searches every own account. So a second booking from A to such an account, within five days of the first and in the same direction, is always queued "transfer amounts disagree", because no line there can ever claim the first. Two cash withdrawals in one week are an example. The user approves the second in the review. This slice follows 0005; an exception would be a change of the proposal.

## STOP discipline

Draft only until Check sign-off. Pushing to a feature/draft branch and opening a
draft PR MAY happen during the cycle (useful for CI feedback). The PR MUST NOT be
marked ready before sign-off accepts.

Plan-review response: seven findings, six accepted and one answered. (1) Case 2 was wrong and case 3 right: the origin is compared with the searched account, as §7 and `:3700` have it. The reviewer's other rule (exempt only in the source account) would queue every transfer into an account that had any booking of its own in the window. What this leaves open is under *Out of scope*. (2) Case 2 has a fully applied creating row, and a creating row's own claim no longer matters. (3) The hard hold has its own case and mark (5b). (4) Legs into unimported own accounts are searched; the effect is an open question. (5) The names and inputs are stated. (6) #36 is declared. (7) Answered: checked at this pass. #298 has no comment, #7's text agrees with the goal, and the repository has no open PR.

## Iteration 1 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 1): rebuilding for the implementation-level findings — T2 Shape — Decide whether to refresh the threat-model inventory in #298 so readers can distinguish the available duplicate screen from pending apply-time enforcement. The scanner flagged both changed modules, and the inventory still lists this screen as designed only. `.oss-scanner/threat_model.md:399`, `gate-logs/T2-threat-model.log:10`; `.oss-scanner/threat_model.md:399-402` is false after this patch. It still lists "the amount-independent screen of a line against booked entries (§7, #298)" as **Designed only**, and says that until then "a transfer whose first side was booked with another amount is not caught". `:366` ("Built: the search and the transfer pairing") and `:88` (what of `correlator` is built) omit the screen too. The file's own header says "each change that lands code updates this file to describe the code". The T2 gate flagged the missing update as `unverifiable`, and this is the concrete text that is wrong. Fix: move the screen to "Built", with its limits (nothing calls it yet; the hold is found only on entries inside the window; an ID staging does not hold counts as another account's). Leave the apply-time part (#38) as designed only.; **Threat model left stale (documentation; no severity on the scale, no exploit).** `.oss-scanner/threat_model.md:399` still lists the amount-independent screen as "Designed only" and says that until then "a transfer whose first side was booked with another amount is not caught". Lines 88 and 366 also name only the search and the pairing as built. The file's own introduction requires each change that lands code to update it, and gate T2 flags the same omission. What goes wrong: a later reviewer treats a defect in the screen as a gap in unbuilt design. Fix: move the screen to "Built" and state its limits: nothing calls it yet (#232); an edit that moves the entry out of the window, or a removed `autobook-id`, releases the hold (#302, #38); the entry of an account's own line is not a finding there, by design; the run at apply and the projection of the batch's other rows are still not built (#38). Shown by: `patch.diff` touches `src/autobook/pipeline/correlator.py` and `src/autobook/staging.py`, but not this file.. Deferred, not addressed here: 10 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v1/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).
