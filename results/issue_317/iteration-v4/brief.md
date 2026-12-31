# Design proposal — issue 317 / propose-again-with-typed-account

> Plan artifact (design-proposal form). The design is proposal 0005 §7, *A user's edit
> survives* (`docs/design/proposals/draft/0005-beancount-ledger.md:1244`), and the
> review-file specification, R3, *A destination typed over*
> (`docs/design/specs/review-file/v1.md:661`), both merged. Do reads only this file. Line
> numbers are `origin/main` at `57a9443`. The wave base also holds #318, #319 and #320, so
> lines in the files they change have moved: the quoted text is the anchor. Where a name or a
> reason text differs, the base counts: follow it and say so in `build-notes.md`.

- **Slug:** propose-again-with-typed-account
- **Kind:** enhancement (design proposal)
- **Goal:** When the user types another account over a proposed one and `decide` cannot approve that yet, the next `autobook propose` proposes the row with the typed account, after the same checks as any proposal. The next review shows that account, and `a` approves it unchanged. Today every review shows the old proposal again.
- **Success criterion:** A new test module runs `autobook propose`, `review-file` and `decide` (through `cli.main`) on synthetic statements, a synthetic ledger, rules file and configuration under `tmp_path`, and reads staging with plain SQL. A and B are EUR sources, M is a source with EUR and GBP. Rule R books line X of A to `Expenses:Food`. A **kept edit** is a `pending` row whose `human_correction` holds a `saved` destination. *Falsifiability* says how a test makes one.
  1. **Proposed again.** B is typed over on X and the edit is kept. After the next `propose`, X is `pending` and `create` with `proposed_account` = B and a higher `revision`; `method`, `rule_id` and `human_correction` are unchanged. `review-file` shows B with `?` and no `rule` comment. `a` on it, unedited, gives `approved` with `approved_account` = B.
  2. **An older review.** The review written before that `propose` exits 3 in `decide`, and nothing is recorded.
  3. **The correction is kept, and counted once.** From the first `decide` through the approval in 1, `rule_corrections` holds 1 for R. After the approval `human_correction` still holds `proposed` = `Expenses:Food` and `saved` = B, `Store.rule_corrected(R)` still returns the row, and `decide.corrected_rows` returns it with destination B.
  4. **Stable.** Another `propose` with nothing changed changes no column of any proposal (`ts` aside), no reservation and no count. The same holds for X after R gets another target, and after R is removed.
  5. **Transfers.**
     - B's matching line Y, which a rule books to an expense account, is staged: X is `create` with a reservation in `transfers_pending`, and Y is `queue` with "pending transfer".
     - The ledger holds an entry whose `autobook-id` is the proposal ID of an `applied` row of B, which moves A and B at another amount than X's: X is `queue` with "transfer amounts disagree", and B is still its `proposed_account`.
     - M is typed over instead of B: X is `queue` with the base's "account has more than one currency" and holds no reservation, and M is still proposed.
  6. **An entry that fits X in A.** The second point was settled by the human (*Open questions*, 3).
     - It also moves B: X is `match_existing` with that entry, as on the base, and `human_correction` stays. After the entry is deleted from the ledger, the next `propose` proposes B again.
     - It moves an expense account and not B: X is `queue` with a fixed reason that says the ledger already holds an entry of this amount, with B proposed and `matched_entry` and `match_source` NULL. This also holds where X was matched to that entry before B was typed over. Another line of A that fits the entry is matched to it in the same run.
     - From there, the expense account of that entry is typed over B. Where that edit is **kept**, the next `propose` matches X to the entry. Where `a` approves it at once (the review holds no `shown`), X is an approved create, as on the base: a guard that pins the known limit.
     - Two entries fit: "ambiguous match", with B proposed.
  7. **How the edit ends or changes,** each starting from X proposed with B:
     - `Expenses:Food` typed back, in a review that holds `shown` for X: X is `pending`, `human_correction` holds no `saved`, and the next `propose` classifies X like any row (after R got another target: the new target) and sets the column to NULL. In a review without `shown`, X is `approved` with `Expenses:Food`, `human_correction` holds no `saved`, and neither `corrected_rows` nor the numbers of a stale R count the row. Neither counts a correction.
     - After that approval of `Expenses:Food`, **the same review is saved again** (one test each):
       - with `?`: X is `pending` with the edit to B kept, and the next `propose` changes nothing;
       - with `a` and B unedited: `approved` with B, `proposed` = `Expenses:Food`, `saved` = B, and `corrected_rows` returns it. The count stays 1;
       - with C typed over and `a`: `proposed` = `Expenses:Food`, not B, and `saved` = C. The count is 2.
     - Another account C typed over: `human_correction` holds `proposed` = `Expenses:Food` and `saved` = C. Where that edit is kept too, the next `propose` proposes C. The count for R is then 2.
     - `a`, and then the same review with `?`: X is `pending` again with the edit to B still kept, the count is unchanged, and the next `propose` changes nothing. With C typed over and approved first, `?` brings back the edit to B, and the count stays 2.
     - `s`: `skipped`, with the edit and the count unchanged.
     - A `kind: trade` rule is added that matches X: X is a trade line as on the base, and `human_correction` is NULL.
  8. **An account that can no longer be booked.** B is closed before X's date: X is `queue` with the engine's `account-not-open`, and B is still shown. After B is open again, X is `create`.
  9. **A split the user wrote,** one part to B: the next `propose` stores those parts in `proposed_splits` with `create_split`. `review-file` shows `(split)` with the posting lines, and `a` on it, unedited, approves the same parts.
  10. **Nothing was proposed before** (`(none)`), and B is typed over: as in 1, with `proposed` = `null` in `human_correction`, and no rule is counted.
  11. **An edit on a matched row.** X is matched as in 6, first point, with the edit to B on record. Each of these leaves B on record, and once the entry is deleted, the next `propose` proposes B:
     - C is typed over the shown `(none)` and approved, and then the same review is saved with `?`.
     - The match is confirmed, and then the review is saved with `?`. No review shows a match before #299, so the test records the confirm through `decide.record`, as `_record` in `tests/test_decide.py:313` does.
     - `s` leaves `saved` = B. (The row stays `skipped`; the test ends there.)
- **Falsifiability:** Red on the host under C4-verify (plain pytest, no Docker). On the base `propose` classifies every pending row afresh and never reads `human_correction`, so the row gets R's target again: 1, 5, 6, 8, 9 and 10 fail inside the test bodies on `proposed_account` or `proposed_splits`, and 2 because the old review is still accepted (exit 0). **These reds are read from #320's brief, not seen:** `57a9443` has no classification step, and #320 has no patch yet. What Plan did run on `57a9443`, with the row's columns set by SQL, is the `decide` half (3, 7 and 11). With B as the row's proposal, the base sets `human_correction` to NULL on the approval of B, on a withdrawal and on `s`; `Expenses:Food` typed back records B as `proposed`; and C typed over a matched row and then withdrawn leaves NULL. **How a test makes a kept edit** (Plan ran both ways on `57a9443`):
  - **Through the commands alone** (at least cases 1 to 3 use this way too). After `review-file`, take the currency out of A's `open` directive in the ledger. `decide` with B typed over and `a` then exits 0 with the note "queued, its source or clearing account cannot book it" and leaves the row `pending` with the edit. Put the currency back before the next `propose`. `tests/test_decide.py:1563` changes the ledger in this way.
  - **As it will be after #299.** `decide` keeps an edit that changes the searches only where the review record holds `shown`, and `review-file` records none before #299. So after `review-file` the test adds the row's member to that review's `baselines` with SQL: `{"offer": "no_chosen_match", "held_match": null, "lines": [], "shown": {"exact": [{"account": [...], "currency": "EUR", "entries": []}]}, "approved": null, "unrelated": null}`. This only stands in for what the review will record. The rest is run through the commands.

  The base must hold the accepted patches of #318, #319 and #320 (`$PDCA_VERIFY_BASE`). **Do first checks**, before it writes code, that in this base (a) `propose` classifies, searches, pairs and screens; (b) a matched row has its proposal columns cleared, and a queued one keeps its proposal; (c) `match_existing` can be called again in one run without writing anything; (d) the reason texts of case 5 exist ("account has more than one currency" is #319's text for a **destination**, its criterion 4; the correlator's "the source account has …" is another one). If (a), (b) or (c) is not so, it stops and reports it. For (d) it follows the base. The module imports only what that base has, and reaches new names inside test bodies.
- **Invariant to restore:** An account the user typed for a row is never replaced by the classifier's without the user, and what the classifier had proposed, and the rule that did, stay on record beside it. Sources: 0005 §7 (`:1244-1248`) and §18.1, *One decision per row* (`:3765-3770`); proposal 0004 §4, "Rules go stale".
- **Repo + branch target:** Ralphovi/autobook @ main
- **Depends on:** 320
- **Conflicts with:** 127, 128, 233, 279, 303
- **Ordering note:** #320 (which brings #318 and #319) builds the step of `propose` this slice extends. #299 declares this bundle as its prerequisite: once a review records its searches, such a row stays `pending`, and without this slice it can never be approved. #127, #128, #233 and #279 edit the same step or ch.5, and #303 edits `decide.py`, so none shares a wave with it. #279 builds on this one and declares it; its criterion 1b was changed to match (*Open questions*, 1).
- **Surfaces:** cli, data
- **Scope:** That `propose` proposes a row that has a kept edit with that edit; that `decide` keeps the record of what the classifier had proposed; what `review-file` shows of such a row; and the documents below. / out of scope: showing candidate lines and recording `shown` (#299); the FX-leg gate (#128) and the trade screens (#127); returning `skipped` rows to review (#279); `x` (#303); the writer, and what `undo` leaves on a row (#38); any schema change; any change to `correlator.py`, the reader or the rules engine; any edit to 0005 or to the review-file specification.
- **Difficulty:** high
- **External dependencies:** `nox` `pytest`
- **Test file:** tests/test_propose_typed_over.py
- **Citations expected:** Do must cite path:line on the target branch for every change. Peer callsites to mirror:
  - The step and its write to staging: `src/autobook/pipeline/disposition.py` and the `Store` method beside `decide_row`, as #319 and #320 built them. Extend them; do not add a second search or a second writer.
  - What `decide` records of an edit, and how it counts one: `_correction` (`src/autobook/pipeline/decide.py:356`), the `withdraw` case (`:387`) and `_counted` (`:567`).
  - Why an account cannot be a destination: `_unusable` (`src/autobook/pipeline/rules.py:719`).
  - What the review shows of a staged row: `PendingProposal` (`src/autobook/staging.py:362`) and `_from_staging` (`src/autobook/pipeline/review_file.py:756`).
- **Prior-art check (triage cycles):** Searched by path (`decide.py`, `staging.py`, `review_file.py`, `disposition.py`) and by term, in merged and closed work. #225 built `decide` and #251 the correction counts. Nothing proposes a kept edit, and no pull request that was closed unmerged tried to. No open pull request (2026-12-26).
- **Disposition hint:** new-feature

## Motivation

0005 §7 says that the next review is proposed with the account the user typed. Only the first half exists: `decide` keeps the edit, and nothing reads it again. The user types the same account in every review, and the row can never be approved with it. This happens rarely today, but #299 makes it the ordinary case for every transfer the user corrects.

## Design

**What marks a kept edit.** `status = pending` and a `human_correction` that holds `saved`. No new column is needed. Whatever the reason the row was not approved, the user typed that account and nobody has withdrawn it. A record without `saved` is no edit: a rebind leaves one, and so does an account typed back.

**A third member, `kept_edit`.** `proposed` and `saved` are not enough once a row with a kept edit is decided: the new decision overwrites `saved`, and on a matched row no column holds the edit any more. So `decide` puts the edit the row had into `kept_edit`, in the form of `saved`, whenever it decides such a row and the result is not itself a kept edit. Later decisions on the row carry the member along. Only rows that had a kept edit get this member. Every other row has the record it has today.

**In `propose`.** For a row with a kept edit:
1. The rules are still asked, but only whether the row is a **trade line**. If it is, the base's result stands and `human_correction` becomes NULL: a trade line's destination is never the user's to choose (0005 §7).
2. Otherwise the saved account or parts take the place of the classifier's result: `proposed_account` with `create`, or `proposed_splits` with `create_split`. Everything after that is the base's own: the holds, the pairing, the reservation, the screen, and the comparison that raises `revision`.
3. `method`, `rule_id`, `confidence` and the two version columns are not written. They describe the proposal the user corrected. `rule_corrected` finds a row by its `method` and `rule_id`, so a new rule written there would be charged with a correction the user never made against it.
4. An account that cannot be booked on the row's date or in its currency gives `queue` with the engine's code. The account stays proposed, so the user sees what is wrong.

So a changed or removed rule does not end the edit. The user's word on one row is newer evidence than a rule.

A `pending` row whose record holds no `saved` has no edit: the base's result stands, and `proposed` and `kept_edit` are removed from the record (NULL where nothing is left).

**The search in the source account** (case 6). The base's search runs for these rows too.
- One entry fits, and it moves **every** account the user typed: the booking the user asked for exists already, so it is the match. This is the ordinary way the second side of a transfer resolves. The edit stays on record in case the entry goes away again.
- One entry fits, and it does not: the match is not taken, and the row is `queue` with the edit proposed. If the match won, the user could never approve the typed account. If the row stayed `create`, the line could be booked twice without a word. The entry's own account, typed over, leads to the match only where that edit is kept for another `propose`. `a` on it is otherwise approved at once as a second booking: always before #299, and after it where neither account is one of the user's own (R3). Until then the safe mark is `s`, or the user corrects the entry in the ledger.
- A match that is not taken must not block the entry for another line in the same run. `match_existing` writes nothing, so call it again without those rows until no match is dropped any more.
- A row queued here is not eligible for the pairing, like every row the base's search queues.

**In `decide`.** `human_correction.proposed` is always what the **classifier** had proposed:
- **`proposed` is carried over** from the record of a row that has a kept edit or a `kept_edit` member. It is never taken from the row's current `proposed_account`, which is the user's own by then.
- **`saved`** is the destination the file gives the row, typed over or shown unedited. Where it equals `proposed`, the member is left out: there is no correction, but `proposed` and `kept_edit` stay. Where the row shows no destination (a matched row) and nothing is typed over, `saved` is the kept edit. This holds for every outcome that records a correction, `skip` and `reject` included.
- **A withdrawal** makes `kept_edit` the `saved` one again and removes the member. A row without it is cleared, as today.
- **A match** the user confirms or chooses, and a rebind, save no destination. On a row with a kept edit they keep `proposed` and `kept_edit`, and on any other row they do what they do today.
- **Counting.** Only a destination the file types over can count, and only where it differs from `proposed` and from the `saved` before it. A withdrawal, and an edit approved as shown, never count.
- `Store.corrected` (`src/autobook/staging.py:908`) finds corrected rows by comparing `approved_account` with `proposed_account`. The two are now equal for a row approved with its edit, so it has to go by the `saved` member. Rows without a kept edit must give the same result as before.

**In `review-file`.** Such a row gets no `rule` or `knn` comment, because no rule or model proposed what it shows (R12, item 1: "the method that proposed the row"). For the same reason it is never pre-marked `a`: `may_premark` needs a method, and 0005 has the row shown "for the user to approve". The specification lists no comment for a typed account, so none is added.

**Documents, in the same PR.** ch.5: *Review file*, the points on `human_correction` (`05-building-block-view.md:1643`; it gets the new member), on `corrected_rows` (`:1652`) and on R3 (`:1667`); *Disposition*; the stale-rule text where it says what counts (`:1793`); *Staging store, As built*. Say there how a later step recognises such a row, and that no rule decided it: #128 has to treat it as "only proposed", so that a typed account is queued and never `out_of_scope`. ch.9's status of the order this belongs to. The docstrings of `decide.py`, `staging.py`, `disposition.py` and `review_file.py`. `.oss-scanner/threat_model.md` where a sentence is no longer true.

## Alternatives considered

- **Leave the classifier's result in the `proposed_*` columns and show the edit over it.** `propose` could not tell whether an edit has been searched yet, so an old review would stay valid, and every reader of the proposal would need the rule about edits.
- **A new column for the edit.** Not needed: `human_correction` is JSON and can hold a third member.
- **Keep the proposal columns on a matched row with an edit.** #299 relies on `(none)` there, and it would not help where an account is typed back.
- **Let a single entry that fits always win** (*Open questions*, 3). Simpler and closer to 0005 §8.2, but the row can then not be approved with the typed account while that entry fits. Rejected by the human.
- **Classify the row afresh and drop the edit when the rule changed.** The user would have to type the account again, and does not know why.

## Impact & compatibility

No schema change: `human_correction` gets a member, not the table a column. Books with no kept edit see no difference. An open review that lists such a row becomes stale at the next `propose`, on purpose. NEEDS-HUMAN at sign-off (INTEGRATION §4): this changes when `match_existing` is taken, which is a hard rule.

Known limits, to be stated in the PR:
- **A second booking is possible** where the user approves a destination although an entry of the same amount is in the ledger: the typed account itself, or that entry's own account typed over it (case 6). The queue reason is the only warning until #299, and apply has to search again (#38).
- Where an edit is matched (case 6, first point), the base clears the proposal columns, `rule_id` among them. The rule's count stays, but its re-acceptance numbers lose this row as a miss.
- A row proposed with a split the user wrote cannot be turned back into one account, because the parser lets no `(split)` column be edited. This is so for every proposed split today.
- Where nothing had been proposed, there is no old account to type back. Another account can be typed.

## Open questions

The issue leaves four questions to settle first. Plan's answers are in *Design*. The human settled 1, 2 and 3 on 2026-12-26.

1. **Settled by the human (2026-12-26): a skipped row keeps its edit when #279 returns it,** in the same way: `s` means "not now", and with this slice in the base a returned row with a `saved` account is proposed with it. #279's brief was changed to say so (its case 1b) and depends on this slice.
2. **Settled by the human (2026-12-26): a rule that changes or is removed does not end the edit** (case 4). Only the user does, or a trade rule.
3. **Settled by the human (2026-12-26): a typed account refuses a single entry that fits but does not move it** (case 6, second point). The row is `queue` with the typed account and the reason, and the user decides.
   - *Why:* the user corrected this very line, which is stronger evidence than an equal amount and a near date. 0005 §7 and the specification's R3 have the next review proposed with the edited destination, and R4 (C129, C144) keeps such an edit beside a `search` match.
   - *Accepted risk:* a second booking, where the user approves although it was the same payment (*Known limits*).
   - *Follow-up:* 0005 §8.2 says "**Unambiguous** → nothing is created", with no exception for a typed account. This slice edits no proposal, so #323 adds the exception to §8.2. The PR body names it.
4. The issue says "queued where the transfer is already booked". Where the booked entry has X's own amount in A, this brief matches it, as the base does for every second side of a transfer. Another amount is queued.

## STOP discipline

Draft only until Check sign-off. Pushing to a feature/draft branch and opening a
draft PR MAY happen during the cycle (useful for CI feedback). The PR MUST NOT be
marked ready before sign-off accepts.

## Plan review

- Plan-review response: 1 (same review decided twice) and 2 (matches): accepted, and reproduced on `57a9443`. `kept_edit` was added, with the three sequences in case 7 and the new case 11.
- Plan-review response: 3 (the way to the match): accepted. The claim was wrong. It is corrected, tested in case 6, and listed as a known limit.
- Plan-review response: 4 (the base): accepted in part. *Falsifiability* now says what was run and what was only read, and Do checks the base first. The quoted text stands: it is #319's, for a destination. **Compare this brief with #320's accepted patch before Do starts.**
- Plan-review response: 5 (refusing a single match): put to the human, who confirmed the design on 2026-12-26 (*Open questions*, 3). #323 adds the exception to 0005 §8.2.

## Iteration 1 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 1): rebuilding for the implementation-level findings — C5 Causal adequacy — Preserve the case 6 queue warning when an earlier statement line claims the conflicting entry, and cover the case 8 conflict where an earlier valid ledger match takes precedence over a now-closed destination. Both cases change what the user sees before approval (`src/autobook/pipeline/disposition.py:731`, `src/autobook/pipeline/disposition.py:453`).; **A kept edit can still become impossible to approve when a ledger entry fits but does not move the typed account.** `src/autobook/pipeline/disposition.py:743` asks `passed_over` only about rows that `held_back` (`:343`) did not refuse. `held_back` also returns true when the *typed account itself* has a gate leg (`gated(proposal_id).legs`). The row then gets `match_held = 1` (`:779`), and `src/autobook/pipeline/review_parser.py:959` refuses every `a` on it.. Deferred, not addressed here: 8 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v1/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 2 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 2): rebuilding for the implementation-level findings — C5 Causal adequacy — Preserve the saved account when the user marks an unedited row `s` before re-proposal — the CLI moved the edit out of `saved`, then counted the same edit twice on replay (`src/autobook/pipeline/decide.py:435`, `src/autobook/pipeline/decide.py:704`, `src/autobook/pipeline/disposition.py:381`).; **A closed account in a kept split is hidden when another part has a gate reason.** In `_disposed`, the gate branch (`src/autobook/pipeline/disposition.py:593`) leaves out `gated.problem`; only the other branch (`:602`) adds it.; **`x` on a row with a kept edit has no test.** The brief says the record rule holds for "`skip` and `reject` included". `tests/test_propose_typed_over.py:632` covers only `s`. Taking `"reject"` out of `_SAVES` (`src/autobook/pipeline/decide.py:107`) drops `saved` from the record, and the new module, `test_propose_correlate.py` and `test_decide.py` still pass (262 tests). The code is right today: `x` keeps `proposed`, `saved` and `kept_edit`, and the count stays 1. A twin of the skip test is enough.; **Medium** (the outcome, a transfer booked twice, is High on the scale; rated down because the user must still mark `a` and the row is queued) — `src/autobook/pipeline/disposition.py:767` and `:776`: a row with a kept edit can be told that the ledger's entry "does not move the typed account" while an unclaimed entry that **does** move it is in the window.. Deferred, not addressed here: 8 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v2/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 3 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 3): rebuilding for the implementation-level findings — **`src/autobook/pipeline/disposition.py:803` (guard at `:804-807`): a kept edit is queued as "ambiguous match" over two entries that both move the typed account and that other lines already match. Its transfer is then not paired.**; **`src/autobook/pipeline/decide.py:434-435`: withdrawing a repair turns `kept_edit` into `saved` on a row that is `applied`, and the next rebind then loses the edit and `proposed`.**; **Medium** (the outcome, a row booked twice, is High on the scale; rated down because the user must still mark `a`, the row is queued, and the writer is not built) — `src/autobook/pipeline/disposition.py:812`: **on a source account that is no longer configured, a kept edit removes the refusal to create beside an entry the gate holds, and nothing replaces it.**. Deferred, not addressed here: 7 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v3/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 4 — carry-forward (from the previous attempt)
- Sign-off rationale: Keep the design and the round 4 code as the starting point: the brief's listed cases pass. Rejected because the brief has no rule for what a row with a kept edit must disclose, so each round fixed single cases and the next review found more. 1. Add the rule: `a` is not refused on such a row, so its queue reason names every known fact that could make `a` a second booking (a fitting entry, several entries, a transfer that reserves the line), whatever hold or gate reason also applies. Test the combinations as a matrix, not as single cases. 2. The rule must cover these, all reproduced at sign-off with `a` accepted: - an unrelated entry of the same amount hides "pending transfer", so both sides of one transfer were approved (`src/autobook/pipeline/disposition.py:603`); - a source account that is no longer configured, with two fitting entries, or with the one entry that is exactly the booking typed: the reason names neither (`src/autobook/pipeline/disposition.py:824-832`). ch.5 says it does. 3. Compare a kept split by its net movement per account: a split whose parts cancel out in one account misses its existing booking (`src/autobook/pipeline/disposition.py:366`). 4. Decide when a kept edit ends. Proposed: an edit typed back is over, and a later `s` or `x` does not restore it (`src/autobook/pipeline/decide.py:438-440`). The present brief supports both readings. 5. Still open for the human at Plan: whether rule 1 also covers a row whose matching entry an earlier line has taken (today a plain `create` with no warning, stated in ch.5).
- Sign-off session carry-forward (captured live, before §9 flattened it):
  Keep the design and the round 4 code as the starting point: the brief's listed cases pass. Rejected because the brief has no rule for what a row with a kept edit must disclose, so each round fixed single cases and the next review found more.
  1. Add the rule: `a` is not refused on such a row, so its queue reason names every known fact that could make `a` a second booking (a fitting entry, several entries, a transfer that reserves the line), whatever hold or gate reason also applies. Test the combinations as a matrix, not as single cases.
  2. The rule must cover these, all reproduced at sign-off with `a` accepted:
     - an unrelated entry of the same amount hides "pending transfer", so both sides of one transfer were approved (`src/autobook/pipeline/disposition.py:603`);
     - a source account that is no longer configured, with two fitting entries, or with the one entry that is exactly the booking typed: the reason names neither (`src/autobook/pipeline/disposition.py:824-832`). ch.5 says it does.
  3. Compare a kept split by its net movement per account: a split whose parts cancel out in one account misses its existing booking (`src/autobook/pipeline/disposition.py:366`).
  4. Decide when a kept edit ends. Proposed: an edit typed back is over, and a later `s` or `x` does not restore it (`src/autobook/pipeline/decide.py:438-440`). The present brief supports both readings.
  5. Still open for the human at Plan: whether rule 1 also covers a row whose matching entry an earlier line has taken (today a plain `create` with no warning, stated in ch.5).
- Full previous attempt preserved in `iteration-v4/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).
