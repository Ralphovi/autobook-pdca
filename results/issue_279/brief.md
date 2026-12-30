# Design proposal — issue 279 / propose-searches-again-for-skipped-rows

> Plan artifact (design-proposal form). The design is proposal 0005 §7, §8.2 and §11.2,
> already merged, and a maintainer decision of 2026-12-14 that is not in the documents yet
> (*Rejected lines*). Do reads only this file. Line numbers are on `origin/main` at `d13e147`. `0005` means
> `docs/design/proposals/draft/0005-beancount-ledger.md`. The wave base also holds #36,
> #297, #298, #232 and #128 and may hold #127 and #233, so lines in the files those change
> will have moved. The quoted text is the anchor.

- **Slug:** propose-searches-again-for-skipped-rows
- **Kind:** enhancement (design proposal)
- **Goal:** A bank line the user skipped comes back to the review, and if the user booked it by hand in the meantime, the next `autobook propose` finds that entry and proposes it as the line's match. This is one of three steps: the user can confirm that match only after #299, and statements complete only with #274. Without this one, such a line keeps its statement open for good, because a statement completes only when every line of it is matched or created (0005 §11.2, `:2836-2844`).
- **Success criterion:** A new test module runs `autobook propose`, `review-file` and `decide` (through `cli.main`) on synthetic statements and ledgers under `tmp_path`, and reads staging with plain SQL:
  1. **Skipped comes back.** After `s` on a row, the next `propose` makes it `pending` and gives it the proposal a pending row would get. Its `revision` is higher, `review-file` lists it as `?`, and the review it was skipped in exits 3 in `decide`.
  1b. **An account typed over with the skip comes back with the row** (settled by the human, 2026-12-26). Rule R books the line to `Expenses:Food`, and `s` is saved with the account typed over to B, another of the user's accounts. After the next `propose` the row is `pending` with `proposed_account` = B and a higher `revision`, and `method`, `rule_id`, and `proposed` and `saved` in `human_correction` are unchanged. `review-file` shows B, and `a` on it, unedited, approves B. R's correction count is 1 throughout, and `Store.rule_corrected(R)` still returns the row. One test each:
     - the same after R got another target, after another rule decides the line, and after R is removed;
     - the row was already proposed again with B (#317) when it was skipped with `s`: the same result, and the returned row's record holds no `kept_edit`;
     - `Expenses:Food` was typed back over B and the row then skipped, so the record holds no `saved`: the row is classified like any other, and `human_correction` is NULL;
     - a `kind: trade` rule now matches the line: a trade line as in case 5, and `human_correction` is NULL;
     - an entry that fits the line and moves B: `match_existing` as in case 2, and the edit stays on record;
     - an entry that fits the line and does not move B: `queue` with #317's reason, with B proposed and no `matched_entry`.
  1c. **A skipped possible FX leg.** A line the FX-leg gate queued ("possible FX leg", #128) is skipped, and the user books it by hand. It returns as `queue` with no `matched_entry`, as #128's case 7 has it for a pending row, and never as `match_existing`. The same holds for a line whose only candidate moves two currencies.
  2. **Skipped without an edit, then booked by hand.** The next `propose` records `disposition = match_existing`, `matched_entry` = the entry's content hash, `match_source = search`, `status = pending` and a higher `revision`. `review-file` lists the row as `?` with #232's comment that the line is already in the ledger.
  3. **Skipped, nothing to match.** With two candidates the row is `queue` with "ambiguous match". With none it is classified and paired like a pending row. A second `propose` with nothing changed gives it no new revision.
  4. **Claims hold.** An entry claimed by a row of the same account and currency that this search does not cover (`approved`, `applied`, or pending with a `chosen` match) is not proposed. Between rows it does cover, a returned one and a pending one alike, #232's order decides (post date, then proposal ID). Two skipped lines that fit one entry: exactly one gets it. Until it has a new match, a skipped row claims nothing.
  5. **Trade lines.** No clearing account is configured. A skipped line that a `kind: trade` rule matches returns with `disposition = queue`, `matched_entry` NULL and `match_source` NULL, although one entry of its amount is in the window. This holds on a base with #127 as well: that entry moves no recorded clearing account. The test does not pin the reason's text.
  6. One row each in `rejected`, `approved`, `applied` and `unverified` (seeded with SQL where no command writes the status) has the same value in every column after the `propose` that returns a skipped row as before it. For a `skipped` row the **status** decides, whatever its `disposition`: one seeded with `out_of_scope` returns like any other. Rows that are `pending` already, `out_of_scope` ones included, are #232's and #128's and not tested here.
- **Falsifiability:** Red on the host under C4-verify (plain pytest, no Docker). The base's step covers `pending` rows only (#232, its case 9: "Rows that are not `pending` are unchanged in every column"), so with the production hunks reverted cases 1, 2, 3 and 4 (one of two gets it) fail inside the test bodies, and so do 1b and 5, whose rows stay `skipped` on the base. Case 6 is a guard. Case 1c is red too: on the base the row stays `skipped`. The base must hold the accepted patches of #232, #128 and #317 (`$PDCA_VERIFY_BASE`). **Do first checks** that the base's `propose` proposes a `pending` row again with the `saved` account of its `human_correction` (#317); if not, it stops and reports it. The module imports only what that base has, and reaches new names inside test bodies.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Depends on:** 36, 128, 238, 297, 298, 317, 320
- **Conflicts with:** 127, 233
- **Ordering note:** #232 was split on 2026-12-26 into #318 (the screen follows the bookmark), #319 (classification) and #320 (search, pairing and screen in `propose`). #320 builds on the other two, so it is the one declared; where this brief says #232, read the three together. Extends the step #232 adds to `propose`; #232's brief keeps that step callable for a chosen set of rows for this purpose. #36 (the search), #238, #297 and #298 come with #232 and are declared so that the base is checked for each. #128 is a real prerequisite: 0005 §7 (`:1282-1287`) names a possible FX leg, skipped and booked by hand, as the very row that returns, and says that a row the gate holds back is "never matched automatically" (`:1319-1322`). Without the gate in the base, this slice would match it automatically. #317 proposes a row again with the account the user typed, and case 1b only hands it the returned rows. #127 and #233 edit the same step, `staging.py` or ch.5, so neither shares a wave with this bundle. It lands before #274, which completes statements. #274 is not in this batch.
- **Surfaces:** cli, data
- **Scope:** That `propose` returns skipped rows to `pending` and runs #232's step on them. / out of scope: `rejected` rows and the mark `x` (*Rejected lines*, below); `pending` rows (#232); `out_of_scope` rows (*Out-of-scope rows*, below); the FX-leg gate (#128); trade screens (#127); completing a statement (#274); candidate lines and confirming a match (#299); rows a changed match returns to `pending` at apply (§8.2, #38); how a row is proposed with the user's typed-over destination (#317), which this slice only applies to returned rows; any schema change; and any edit to proposal 0005 or to the review-file specification.
- **Difficulty:** medium
- **External dependencies:** `nox` `pytest`
- **Test file:** tests/test_propose_again.py
- **Citations expected:** Do must cite path:line on the target branch for every change. Peer callsites to mirror:
  - The step and its writer as #232 built them (`src/autobook/pipeline/disposition.py` and the `Store` method that writes proposal columns and raises `revision`). Extend them; do not add a second search.
  - What `s` leaves on a row: `src/autobook/pipeline/decide.py:434-449` (`skip`). A `search` match stays in `matched_entry` after it.
  - The statuses that claim: `_CLAIMING` in `src/autobook/staging.py`, and `Store.claims` (`:827`).
- **Prior-art check (triage cycles):** Searched by path (`staging.py`, `decide.py`, `cli.py`) and by status: only `decide` writes `skipped`, and nothing reads such a row again. No open PR.
- **Disposition hint:** new-feature

## Motivation

`s` means "not now". The bank still shows the line, so it must end up in the ledger. Either Autobook proposes it again, or the user books it by hand and expects Autobook to notice (0005 §7, `:1285-1287`: "a skipped row returns as `?` on the next run, whose `match_existing` search then offers that entry as its match").

## Rejected lines

The issue also asks for `rejected` rows, and asks which status one gets when its entry is found. The maintainer settled this on 2026-12-14, in the discussion of proposal 0005 (PR #216): **`x` is dropped for bank lines.** The record is issue #303, filed on 2026-12-24: "The review file no longer offers `x` (reject) for a bank line. … The maintainer decided this on 2026-12-14, in the discussion of proposal 0005 (#216) … This part was not [carried out], and was not recorded." #303 says `Depends on: #279` ("until then a skipped line does not come back") and takes over what happens to rows that are `rejected` already. The text of #279 is older than #303 and still asks for them. Every bank line has to end up in the ledger, so "do not book this" is never a final answer. A line the user books by hand is marked `s`, and this slice finds it.

That decision is not carried out yet: 0005 §7, §11.2 and §12, the review-file specification and `decide` still have `x`. Carrying it out is #303, which must land before #274, because a `rejected` line keeps its statement open. So this slice builds no search, no status change and no record for `rejected` rows. It leaves them as they are.

## Design

On every `propose`, in #232's transaction and on its ledger load, `skipped` rows are made `pending` first, then searched, classified, paired and screened like every pending row. One call to #36's search covers all of them, and #232 leaves out the old claims of the rows it searches, so its fixed order (post date, then proposal ID) decides between two rows. A stale match or proposal on the row is replaced by the new result. The row always gets a new revision when it returns.

**The user's edit on a skipped row** (case 1b). `s` means "not now", so it does not take back an account the user typed. `skip` leaves that account as `saved` in `human_correction` (`_changes`, `src/autobook/pipeline/decide.py:434-449`). #317 proposes every `pending` row whose record holds `saved` with that account, and leaves `method` and `rule_id` as they are. So this slice makes the row `pending` **before** #317's part of the step runs, removes a `kept_edit` member where `saved` is there too (`saved` is the kept edit again), and adds no rule of its own about edits.
- **The rule's evidence stays right.** `Store.rule_corrected` reads the edit together with the row's current `rule_id`. That stays the rule the user corrected, so no other rule is charged with it, and the first one keeps the row as a miss.
- **One loss remains**, and it is #317's: where the returned row is matched, the base clears its proposal columns, `rule_id` among them. The count stays, but the rule's re-acceptance numbers lose the row.
- **A typed account and a booking by hand can disagree.** Where the user typed B with `s` and then booked the line by hand to another account, the entry is not taken as the match: the row is `queue` with B and a reason (#317, *Open questions*, 3). Typing that entry's account leads to the match only where the edit is kept for another `propose`, and `a` can book the line twice until #299 shows the entry. A row skipped **without** an edit is matched as in case 2.

**It returns as `?`.** 0005 §7 (`:1286`) says so for the next run. Nothing on this base is ever pre-marked, because staging records no gate result, so criterion 1 holds without a record. Once the gates are recorded, a returned row that passes them all could be written `a`, and a file saved unchanged would approve a line the user had skipped. This slice adds no column for it (*Open questions*, 2).

**Out-of-scope rows.** The issue also names them, and its "Done when" has the next `propose` record the entry as the row's match. 0005 §7 forbids that: a row the FX-leg gate holds back "is confirmed with `m` as a chosen match, never matched automatically" (`:1319-1322`). So this slice does not touch them. #128 searches and gates them again on every run (its brief, cases 7 and 11), and offering the entry for `m` needs candidate lines for such rows in the review file, which come after #299 in an issue of their own. A skipped row can hardly be `out_of_scope`: such rows are not in the review, and #128 keeps the lines of a source with several currencies as `queue`. If one is, it returns (case 6), and the base's step decides its disposition again.

**Documents, in the same PR:** ch.5 *Disposition* and *Staging store* (*As built*), with one sentence that a skipped row returns with the account typed over it; the docstring of `staging.py`; ch.9, order 7.

## Alternatives considered

- **Search `rejected` rows too, and return them to `pending` with the match.** An earlier version of this brief. Rejected: it needs a schema version, a second kind of pending row and a memory of refused matches, all for a mark that is to go away.
- **Search skipped rows but leave them `skipped`.** Rejected: 0005 §7 has them return as `?`, and a skipped row holds no claim on what the search finds.
- **Clear the edit unless the classifier proposes the same again.** An earlier version of case 1b. Rejected by the human (2026-12-26): the user would have to type the account again.

## Impact & compatibility

No schema change. A skipped row that is listed again makes every open review that lists it stale, on purpose. Per INTEGRATION §4 this is NEEDS-HUMAN at sign-off: `match_existing` with per-account claims is a hard rule.

The PR says `Closes #279`: a comment on the issue (2026-12-26) limits it to `skipped` rows, which this slice delivers (*Open questions*, 1).

## Open questions

1. **Settled (2026-12-26): the scope of #279 is `skipped` rows only.** A comment on the issue records it: `rejected` rows went to #303, and `out_of_scope` rows to #128. Offering an entry for `m` on an `out_of_scope` row needs an issue of its own (#299's brief leaves it out).
2. **NEEDS-HUMAN: may a returned row be pre-marked later?** 0005 §7 says `?` for the next run and nothing about the runs after it. The slice that records the gates (#46 is the nearest issue) has to answer it, and needs a mark on the row if the answer is no. Until then every row is `?`.
3. A returned row with a match shares #232's gap: an account typed over it and marked `a` becomes an approved create for a line that is already in the ledger. The human accepted this for #232 until #299 lands (2026-12-24; its brief, *Impact & compatibility*), and the same applies here. Apply's repeated search is the backstop (0005 §10.3 step 3, #38).

## STOP discipline

Draft only until Check sign-off. Pushing to a feature/draft branch and opening a
draft PR MAY happen during the cycle (useful for CI feedback). The PR MUST NOT be
marked ready before sign-off accepts.

Plan-review response: seven findings, all accepted. (1) The lost miss is stated and accepted, and ch.5's text is on the list; the cause is the new `rule_id`, not the clearing. (2, 3) Case 1b compares the destination too and names the result for a match, for "no-match" and for an ambiguous row. (4) That the edit is not shown is stated. (5) Case 6 has one check per status, and pending `out_of_scope` rows are dropped from it. (6) #128 is now a prerequisite, with case 1c. (7) #303 is confirmed on the tracker; the comment on #279 was posted on 2026-12-26.

Revised 2026-12-26: the human settled that a skipped row keeps the account typed over it (#317, *Open questions*, 1). Case 1b and *The user's edit on a skipped row* were rewritten and #317 became a prerequisite. This replaces the answers to (1) to (4) above, except that an ambiguous row still shows its proposal.

## Iteration 1 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 1): rebuilding for the implementation-level findings — T2 Shape — Decide whether to update the threat model’s inventory of decision-column writers — `propose` can now change an existing row’s status and invalidate saved reviews, while the inventory describes those columns under `decide` (`.oss-scanner/threat_model.md:58`, `src/autobook/staging.py:1420`, `gate-logs/T2-threat-model.log:10`).; **Unrated (documentation; no runtime harm).** `.oss-scanner/threat_model.md:57-64` and `:613-619`: the threat model no longer describes the code.. Deferred, not addressed here: 9 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v1/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).
