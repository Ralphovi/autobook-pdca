# Design proposal — issue 317 / propose-again-with-typed-account

> Plan artifact (design-proposal form), second Plan pass after four build rounds. The design
> is proposal 0005 §7, *A user's edit survives*
> (`docs/design/proposals/draft/0005-beancount-ledger.md:1244`), and the review-file
> specification, R3, *A destination typed over* (`docs/design/specs/review-file/v1.md:661`),
> both merged. Line numbers are the stack base `d9491b5` (`main` `57a9443` with #318, #319,
> #320 and #128), unless they are marked *round 4*. The quoted text is the anchor.
>
> **Start from round 4.** Apply `iteration-v4/patch.diff` (in this bundle) to the base and
> build on it. Its design was accepted at sign-off, and its 72 tests pass (Plan re-ran them on
> `d9491b5`). It was sent back because no rule said what a row with a kept edit has to
> disclose. **New in this brief: case 12 with *The disclosure rule*, case 13, the end of an
> edit in case 7, and net movements in case 9.** All else is settled: do not redesign it.

- **Slug:** propose-again-with-typed-account
- **Kind:** enhancement (design proposal)
- **Goal:** When the user types another account over a proposed one and `decide` cannot approve that yet, the next `autobook propose` proposes the row with the typed account, after the same checks as any proposal. The next review shows that account together with everything known that could make it a second booking, and `a` approves it unchanged. Today every review shows the old proposal again.
- **Success criterion:** The test module runs `autobook propose`, `review-file` and `decide` (through `cli.main`) on synthetic statements, a synthetic ledger, rules file and configuration under `tmp_path`, and reads staging with plain SQL. A and B are EUR sources. M is an account that a case configures as it needs: as a source, or not at all, where its currency is unknown. Rule R books line X of A to `Expenses:Food`. A **kept edit** is a `pending` row whose `human_correction` holds a `saved` destination. *Falsifiability* says how a test makes one.
  1. **Proposed again.** B is typed over on X and the edit is kept. After the next `propose`, X is `pending` and `create` with `proposed_account` = B and a higher `revision`; `method`, `rule_id` and `human_correction` are unchanged. `review-file` shows B with `?` and no `rule` comment. `a` on it, unedited, gives `approved` with `approved_account` = B.
  2. **An older review.** The review written before that `propose` exits 3 in `decide`, and nothing is recorded.
  3. **The correction is kept, and counted once.** From the first `decide` through the approval in 1, `rule_corrections` holds 1 for R. After the approval `human_correction` still holds `proposed` = `Expenses:Food` and `saved` = B, `Store.rule_corrected(R)` still returns the row, and `decide.corrected_rows` returns it with destination B.
  4. **Stable.** Another `propose` with nothing changed changes no column of any proposal (`ts` aside), no reservation and no count. The same holds for X after R gets another target, and after R is removed.
  5. **Transfers.**
     - B's matching line Y, which a rule books to an expense account, is staged: X is `create` with a reservation in `transfers_pending`, and Y is `queue` with "pending transfer".
     - The ledger holds an entry whose `autobook-id` is the proposal ID of an `applied` row of B, which moves A and B at another amount than X's: X is `queue` with "transfer amounts disagree", and B is still its `proposed_account`.
     - M is typed over instead of B while it is a source with EUR only, and the edit is kept. M then becomes a source with EUR and GBP, and `propose` runs: X is `queue` with "possible FX leg", never `out_of_scope`, and holds no reservation. M is still proposed. (With both currencies from the start, `decide` refuses the file with exit 5 and keeps no edit: `src/autobook/pipeline/review_parser.py:918`.)
  6. **An entry that fits X in A** (*Open questions*, 3).
     - It also moves B: X is `match_existing` with that entry, and `human_correction` stays. After the entry is deleted from the ledger, the next `propose` proposes B again. `method` and `rule_id` are NULL from the match on, and the count stays 1: a guard that pins the known limit.
     - It moves an expense account and not B: X is `queue` with "the ledger already holds an entry of this amount that does not move the typed account", with B proposed and `matched_entry`, `match_source` and `match_held` NULL. This also holds where X was matched to that entry before B was typed over. Another line of A that fits the entry is matched to it in the same run, whichever line comes first.
     - From there, the expense account of that entry is typed over B. Where that edit is **kept**, the next `propose` matches X to the entry. Where `a` approves it at once (the review holds no `shown`), X is an approved create: a guard that pins the known limit.
     - Two entries fit: "ambiguous match", with B proposed.
  7. **How the edit ends or changes,** each starting from X proposed with B:
     - `Expenses:Food` typed back, in a review that holds `shown` for X: X is `pending`, `human_correction` holds no `saved`, and the next `propose` classifies X like any row (after R got another target: the new target) and sets the column to NULL. In a review without `shown`, X is `approved` with `Expenses:Food`, `human_correction` holds no `saved`, and neither `corrected_rows` nor the numbers of a stale R count the row. Neither counts a correction.
     - **An edit typed back is over.** After either of the two above, X is marked `s`, and in another test `x`, with nothing typed over, before any `propose`: `human_correction` holds no `saved`, `rule_staleness.corrected` for R does not list the row, and the count is unchanged. The row stays `skipped` or `rejected`: a `?` after it is a no-op, as the specification has it, and changes nothing in the record.
     - After the approval of `Expenses:Food`, **the same review is saved again** with nothing between (one test each):
       - with `?`: X is `pending` with the edit to B kept, and the next `propose` changes nothing (`?` takes back the approval, and with it the typing back);
       - with `a` and B unedited: `approved` with B, `proposed` = `Expenses:Food`, `saved` = B, and `corrected_rows` returns it. The count stays 1;
       - with C typed over and `a`: `proposed` = `Expenses:Food`, not B, and `saved` = C. The count is 2.
     - Another account C typed over: `human_correction` holds `proposed` = `Expenses:Food` and `saved` = C. Where that edit is kept too, the next `propose` proposes C. The count for R is then 2.
     - `a`, and then the same review with `?`: X is `pending` again with the edit to B still kept, the count is unchanged, and the next `propose` changes nothing. With C typed over and approved first, `?` brings back the edit to B, and the count stays 2.
     - `s`, and in another test `x`, on a row whose edit has **not** been typed back: the edit and the count are unchanged, also where the row has not been proposed again yet and still shows `Expenses:Food`.
     - A `kind: trade` rule is added that matches X: X is a trade line as on the base, and `human_correction` is NULL. After that rule is removed again, the next `propose` gives R's target, not B, and the count stays 1: a guard that pins the known limit.
  8. **An account that can no longer be booked.** B is closed before X's date: X is `queue` with the engine's `account-not-open`, and B is still shown. After B is open again, X is `create`.
  9. **A split the user wrote,** one part to B: the next `propose` stores those parts in `proposed_splits` with `create_split`. `review-file` shows `(split)` with the posting lines, and `a` on it, unedited, approves the same parts. **Compared by net movement:** for a split of +4.00 and −4.00 to B and 10.00 to `Expenses:Fun`, the entry that moves A and `Expenses:Fun` is the match (`match_existing`). An entry that moves A and `Expenses:Fees` is not.
  10. **Nothing was proposed before** (`(none)`), and B is typed over: as in 1, with `proposed` = `null` in `human_correction`, and no rule is counted.
  11. **An edit on a matched row.** X is matched as in 6, first point, with the edit to B on record. Each of these leaves B on record, and once the entry is deleted, the next `propose` proposes B:
     - C is typed over the shown `(none)` and approved, and then the same review is saved with `?`.
     - The match is confirmed, and then the review is saved with `?`. No review shows a match before #299, so the test records the confirm through `decide.record`, as `_record` in `tests/test_decide.py:313` does.
     - `s` leaves `saved` = B. (The row stays `skipped`; the test ends there.)
  12. **The disclosure rule, as a matrix.** X has a kept edit, and one parametrised test crosses every *transfer fact* with every *cover*. The expected texts are literals in the test, never read from a run:

      | Transfer fact | Its text, under every cover |
      |---|---|
      | none | no text |
      | an approved row of B leads to A and reserves X's line | "pending transfer" |
      | a line of B is approved to an expense account, and X would book it again | "pending transfer" |
      | a pending row of B leads to A, and B comes first in the configuration | "pending transfer" |
      | two pending rows of B lead to A | "ambiguous transfer" |
      | the other side is booked at another amount (case 5) | "transfer amounts disagree" |

      | Cover | Its text, under every transfer fact |
      |---|---|
      | nothing | no text |
      | one entry that fits and does not move B | "the ledger already holds an entry of this amount that does not move the typed account" |
      | two entries that fit, neither of which moves B | "ambiguous match" |
      | A no longer configured | "the source account is not configured" |
      | A no longer configured, with that one entry, or with those two | the text for A, then the text for the entry or entries |
      | A no longer configured, with the one entry that moves B | the text for A, then "the ledger already holds an entry of this amount that moves the typed account" |
      | the gate holds the typed destination: 6.00 to B and 4.00 to M, which is no source here | "destination currency unknown" |
      | the same, with one entry that does not move B | the text of the gate, then the text for the entry |

      - **In each cell** `queue_reason` is exactly the cover's text and then the transfer fact's, joined by `"; "`. It is NULL, and X a create, only under "nothing" with "none". `review-file` shows the reason. A second `propose` changes nothing. Then `a` on the unedited row exits 0 **and leaves X `approved`**, with `approved_account` = B, or with the typed parts in `approved_splits`. Exit 0 alone proves nothing: `decide` also exits 0 where it leaves a row `pending`.
      - The entries that fit move A and an expense account. With the split, the line of B approved to an expense account is of 6.00, B's part. All other lines of B are as with one account.
      - Left out of the matrix: a **pending** row of B, or two, together with the entry that moves the typed account. That entry is matched to a row of B, so the transfer fact itself changes. For the one pending row the reason names the entry and no transfer.
      - The two that sign-off reproduced are also tests of their own: an unrelated entry no longer hides "pending transfer"; and A no longer configured, with the one entry that is exactly the booking typed, says "the ledger already holds an entry of this amount that moves the typed account".
  13. **The entry an earlier line has taken** (*Open questions*, 5). Another line of A, dated before X and of the same amount, is matched to the one entry that moves A and B. X is `queue` with "an entry of this amount that moves the typed account is matched to another line", and B is proposed. X still reserves its other side: B's own line Y stays `queue` with "pending transfer". `a` on X approves it. Once that match is confirmed (recorded as in 11), the next `propose` gives `create` and no reason.
- **Falsifiability:** Red on the host under C4-verify (plain pytest, no Docker). On the base, `propose` classifies every pending row afresh and never reads `human_correction`, so X gets R's target again: every case fails inside the test bodies (round 4's log: 72 of 72 failed without the fix, on assertions, not on imports). **The new cases are also red on round 4's code.** Plan ran them there on `d9491b5`, each with `a` accepted (exit 0):

  | Known fact | Cover | What round 4 says |
  |---|---|---|
  | pending transfer (approved side) | one entry / two entries | only the entry / only "ambiguous match" |
  | pending transfer (approved side) | A not configured, with 0, 1 or 2 entries | nothing of the transfer |
  | transfer amounts disagree | one entry / two entries / A not configured / the gate | nothing of the transfer |
  | ambiguous transfer; pending transfer with B first | one entry | only the entry |
  | two entries, or the one that moves B | A not configured | nothing of the entries |
  | case 13 | — | plain `create`, no reason |
  | split of case 9 with parts that cancel out | — | "does not move the typed account", no match |
  | typed back, then `s` or `x` | — | `saved` = B again |

  **How a test makes a kept edit** (round 4's `Books` helper has both):
  - **Through the commands alone** (at least cases 1 to 3 use this way). After `review-file`, take the currency out of A's `open` directive in the ledger. `decide` with B typed over and `a` then exits 0 and leaves the row `pending` with the edit. Put the currency back before the next `propose`.
  - **As it will be after #299.** `decide` keeps an edit that changes the searches only where the review record holds `shown` (`src/autobook/pipeline/review_parser.py:950`), and `review-file` records none before #299. So the test adds the row's member to that review's `baselines` with SQL, as `Books.searched` does.

  The verify base must hold #318, #319, #320 and #128 (`$PDCA_VERIFY_BASE`). If `iteration-v4/patch.diff` does not apply to it, stop and report that.
- **Invariant to restore:** (1) An account the user typed for a row is never replaced by the classifier's without the user, and what the classifier had proposed, and the rule that did, stay on record beside it. Two exceptions, both under *Known limits*: a match clears the rule from the row, and a trade rule ends the edit and its record (0005 §7, `:1244`, and §18.1, *One decision per row*, `:3765`; proposal 0004 §4, "Rules go stale"). (2) One economic event is booked once (`docs/principles.md` §6, *Idempotency / double-booking*, C4 and C5; AGENTS.md `:374`, *A transfer is booked once*). Where `a` is not refused, the queue reason is the only thing that keeps (2), so **no known reason why `a` could book a second time may be hidden by another reason**.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Depends on:** 128, 320
- **Conflicts with:** 127, 233, 279, 303
- **Ordering note:** #320 (which brings #318 and #319) builds the step of `propose` this slice extends, and round 4's code calls #128's gate in the same step. Both are built and COMPLETE, and none is merged: PRs #324, #325, #327 and #329 (a draft) have to merge before this one. #299 declares this bundle as its prerequisite: once a review records its searches, such a row stays `pending`, and without this slice it can never be approved. #127, #233 and #279 edit the same step or ch.5, and #303 edits `decide.py`, so none shares a wave with it. #279 builds on this one and declares it. **#323 is no prerequisite:** it changes documents only, and says itself that it must land with or after this one. Between the two merges `main` differs from the text of 0005 §8.2 in the one case of *Open questions*, 3; that gap is accepted, and the PR body names it and #323.
- **Surfaces:** cli, data
- **Scope:** That `propose` proposes a row that has a kept edit with that edit, and says in its queue reason what is known against it; that `decide` keeps the record of what the classifier had proposed; what `review-file` shows of such a row; and the documents below. / out of scope: **what a row without a kept edit is told**, also where the base hides a reason there (`test_a_reservation_does_not_change_why_the_search_queued_a_line` in `tests/test_propose_correlate.py` pins it); refusing `a` anywhere it is accepted today; showing candidate lines and recording `shown` (#299); the trade screens (#127); any change to the gate's own verdicts (#128); returning `skipped` rows to review (#279); `x` (#303); the writer, and what `undo` leaves on a row (#38); any schema change; any change to `correlator.py`, the reader or the rules engine; any edit to 0005 or to the review-file specification.
- **Difficulty:** high
- **External dependencies:** `nox` `pytest`
- **Test file:** tests/test_propose_typed_over.py
- **Citations expected:** Do must cite path:line on the target branch for every change. Peer callsites to mirror:
  - A reason added after the pairing without taking the row out of it: how `disposition_rows` lays the result of `_screen` (`src/autobook/pipeline/disposition.py:1015`) over a row that keeps its reservation. Case 13 behaves like that.
  - Several reasons joined in one text: `_disposed` (`src/autobook/pipeline/disposition.py:490`).
  - What the pairing and the screen would say of a row: `_pair` (`:943`) and `_screen`. `_pair` replaces the stored reservations each time it runs.
  - What an entry moves, net and without zeros: `held_back` and `passed_over` in `disposition_rows` (round 4: `:343`, `:360`).
  - What `decide` records of an edit: `_correction` (`src/autobook/pipeline/decide.py:393`), the `withdraw` case (`:424`), `_counted` (`:633`), and round 4's `_edit_history` and `_carried` (round 4: `:416`, `:425`).
- **Prior-art check (triage cycles):** Repeated on 2026-12-27, by path (`decide.py`, `staging.py`, `review_file.py`, `disposition.py`, on `origin/main`) and by term ("typed over", `human_correction`). #225 built `decide` and #251 the correction counts. Nothing merged proposes a kept edit. No pull request other than Dependabot's was closed unmerged. Open pull requests on these files are the four of the stack this slice builds on.
- **Disposition hint:** new-feature

## Motivation

0005 §7 says that the next review is proposed with the account the user typed. Only the first half exists: `decide` keeps the edit, and nothing reads it again. The user types the same account in every review, and the row can never be approved with it. This happens rarely today, but #299 makes it the ordinary case for every transfer the user corrects.

## Design

**What marks a kept edit.** `status = pending` and a `human_correction` that holds `saved`. No new column is needed. Whatever the reason the row was not approved, the user typed that account and nobody has withdrawn it. A record without `saved` is no edit: a rebind leaves one, and so does an account typed back.

**A third member, `kept_edit`.** Once a row with a kept edit is decided, the new decision overwrites `saved`, and on a matched row no column holds the edit any more. So `decide` puts the edit the row had into `kept_edit`, in the form of `saved`, whenever it decides such a row and the result is not itself a kept edit. Later decisions on the row carry the member along. Only rows that had a kept edit get this member.

**In `propose`.** For a row with a kept edit:
1. The rules are still asked, but only whether the row is a **trade line**. If it is, the base's result stands and `human_correction` becomes NULL: a trade line's destination is never the user's to choose (0005 §7).
2. Otherwise the saved account or parts take the place of the classifier's result. Everything after that is the base's own: the holds, the gate, the pairing, the reservation, the screen, and the comparison that raises `revision`. The gate treats the row as only proposed: it queues it, and never makes it `out_of_scope`.
3. `method`, `rule_id`, `confidence` and the two version columns are not written. They describe the proposal the user corrected. `rule_corrected` finds a row by its `method` and `rule_id`, so a new rule written there would be charged with a correction the user never made against it.
4. An account that cannot be booked on the row's date or in its currency gives `queue` with the engine's code. The account stays proposed, so the user sees what is wrong.

So a changed or removed rule does not end the edit. A `pending` row whose record holds no `saved` has no edit: the base's result stands, and `proposed` and `kept_edit` are removed from the record (NULL where nothing is left).

**The search in the source account** (case 6).
- One entry fits, and it moves **every** account of the typed destination's **net** movement: the booking the user asked for exists already, so it is the match. An account whose parts cancel out is not moved and is not asked for. The edit stays on record in case the entry goes away again.
- One entry fits, and it does not: the match is not taken, and the row is `queue` with the edit proposed. If the match won, the user could never approve the typed account.
- A match that is not taken must not block the entry for another line in the same run. The number of searches stays bounded, as round 4's test pins.
- An entry that moves the typed account and that the gate holds sets `match_held`, as on the base, and `a` is refused until #299.

**The disclosure rule** (cases 12 and 13). `decide` does not refuse `a` on a row with a kept edit, except where `match_held` is set or the destination or the source cannot be booked. So wherever it accepts `a`, `queue_reason` names **every** one of these facts that holds for the line:

| Fact | Text |
|---|---|
| One entry fits and does not move the typed destination | "the ledger already holds an entry of this amount that does not move the typed account" |
| One entry fits and moves it, but the row is not matched to it, because A is not configured | "the ledger already holds an entry of this amount that moves the typed account" (new) |
| Several entries fit | "ambiguous match" |
| The search's own reasons (a duplicate `autobook-id`, an unverified claim, trade evidence) | as on the base |
| The entry that moves it is matched to another line, and the user has not confirmed that match | "an entry of this amount that moves the typed account is matched to another line" (new) |
| What the pairing or the screen says of the row: "pending transfer", "ambiguous transfer", "counterpart not bookable", "transfer amounts disagree" | as on the base |

- **No fact hides another.** A hold, a gate reason, an engine code or another fact stands beside them, never in their place. So adding an entry that no row is matched to, or taking A out of the configuration, never removes a transfer fact from the reason. (A second entry that fits does replace the text for one entry with "ambiguous match", which tells of both.)
- For a row that the base keeps out of the pairing and the screen, the last line means what they **would** say if only this row were let in, with every other row as this run hands it to the pairing. A source that is no longer configured counts as the last one in the configuration order. Where the pairing would keep the row, it has nothing to say, and the other side carries the reason, as today.
- **Telling changes nothing else.** It gives the row no reservation or match and takes none away, and no other row gets another result, reservation or match by it. In case 13 the row is told, and is paired as if it were not.
- Order: the hold or the gate's reason first, then the engine's code, the ledger facts, the transfer facts. No part appears twice.
- An entry whose match the user **has** confirmed, or that a decided row claims, is settled and is not told of.
- Rows without a kept edit are told what they are told on the base.

**In `decide`.** `human_correction.proposed` is always what the **classifier** had proposed:
- **`proposed` is carried over** from the record of a row that has a kept edit or a `kept_edit` member. It is never taken from the row's current `proposed_account`, which is the user's own by then.
- **`saved`** is the destination the file gives the row, typed over or, for `a`, shown unedited. Where it equals `proposed`, the member is left out: there is no correction, but `proposed` stays.
- **`s` and `x` approve nothing.** Where nothing is typed over, they keep the edit the row has, whatever the row shows (none where it is matched).
- **An edit typed back is over.** Once the user has typed `proposed` back, `s` and `x` do not bring the edit back. Two cases have the same record and must be told apart: a match that was confirmed also leaves no `saved`, and there `s` keeps the edit (case 11). Only `?` directly on the approval of the account typed back restores the edit, because it takes back that very decision.
- Until the next `propose` the row still shows B. If `a` is then given to B unedited, that is the user's word again: `proposed` = `Expenses:Food`, `saved` = B, and no further count.
- **A withdrawal** (`?`) makes `kept_edit` the `saved` one again and removes the member, unless the edit is over. A row without it is cleared, as today. The withdrawal of a repair leaves the row `applied` and the record as it was.
- **A match** the user confirms or chooses, and a rebind, save no destination. On a row with a kept edit they keep `proposed` and `kept_edit`, and on any other row they do what they do today.
- **Counting.** Only a destination the file types over can count, and only where it differs from `proposed` and from the `saved` before it. A withdrawal, and an edit approved as shown, never count.
- `Store.corrected` (`src/autobook/staging.py:1085`) goes by the `saved` member for a row that has had a kept edit. Rows without one give the same result as before.

**In `review-file`.** Such a row gets no `rule` or `knn` comment, because no rule or model proposed what it shows (R12, item 1), and it is never pre-marked `a`. Its queue reason is shown whole.

**What changes in round 4's tests.** `test_two_entries_that_earlier_lines_take` (the three cases with an entry that moves B) and `test_a_transfer_beside_two_that_are_booked_is_paired` now expect the text of case 13; in the second the pairing and the reservation stay as they are. Any other test that has to change is a sign that settled behaviour moved: say which and why in `build-notes.md`.

**Documents, in the same PR.** Round 4's texts in ch.5 (*Disposition, A kept edit*; *Review file*; the stale-rule text; *Staging store*), ch.9, the docstrings and `.oss-scanner/threat_model.md` stay, corrected where this brief changes them. The docstring of `src/autobook/pipeline/rule_staleness.py` (`:30`) says "A correction is never taken in without being measured". Name the two exceptions there: a row matched since, and one a trade rule took. Change no code in that module. In ch.5 at least: "No other reason hides it" becomes the disclosure rule; "An entry that does move the typed account goes to the first line … is not told of the entry" is no longer true; and the point on `s` and `x` gets the edit that is over.

## Alternatives considered

- **Fix the reproduced cases one by one.** Rounds 1 to 4 did that, and each review found the next combination. The matrix and "no fact hides another" replace the list.
- **Refuse `a` on such rows** (`match_held`) instead of telling. The typed account could then not be approved before #299: round 1's finding.
- **Give the entry to the edited row first** (case 13). An edit would take an entry that an earlier line fits, unlike any other row, and that line would be booked again instead.
- **Leave the classifier's result in the `proposed_*` columns and show the edit over it.** `propose` could not tell whether an edit has been searched yet, so an old review would stay valid.
- **A new column for the edit.** Not needed: `human_correction` is JSON and can hold a third member.
- **Let a single entry that fits always win** (*Open questions*, 3), or **drop the edit when the rule changed** (2). Rejected by the human.

## Impact & compatibility

No schema change. Books with no kept edit see no difference. An open review that lists such a row becomes stale at the next `propose`, on purpose. NEEDS-HUMAN at sign-off (INTEGRATION §4): this changes when `match_existing` is taken, which is a hard rule.

Known limits, to be stated in the PR:
- **A second booking is still possible** where the user approves in spite of the reason: with the typed account, or with an entry's own account typed over it (case 6). Until #299 shows the candidates, the reason is the only warning, and apply has to search again (#38).
- A row without a kept edit is told less than one with it: the base lets a reason of the search hide "pending transfer" there.
- An entry that moves the typed account and that the gate holds bars `a` until #299. Until then: `s`, `x` or a change to the ledger.
- The warning of case 13 cannot be cleared by confirming the other line's match before #299. The user can approve the row all the same.
- Where an edit is matched, the base clears `method` and `rule_id`, and they do not come back when the entry goes away and the edit is proposed again (case 6). The rule's count stays, so a mined rule stays suspended until it is accepted again, but its re-acceptance numbers lose this row as a miss, and a further correction there is not counted.
- A trade rule that matches the row ends the edit for good: the typed account and what had been proposed are both gone, also where that rule was too broad and is removed again (case 7). The count stays; the re-acceptance numbers lose this row as a miss. The user types the account again.
- A row proposed with a split cannot be turned back into one account, as for every proposed split today. Where nothing had been proposed, there is no old account to type back.

## Open questions

1. **Settled by the human (2026-12-26): a skipped row keeps its edit when #279 returns it.** #279's brief says so and depends on this slice.
2. **Settled by the human (2026-12-26): a rule that changes or is removed does not end the edit** (case 4). Only the user does, or a trade rule.
3. **Settled by the human (2026-12-26): a typed account refuses a single entry that fits but does not move it** (case 6, second point), also where the gate would hold that entry. The user corrected this very line, which is stronger evidence than an equal amount and a near date. Accepted risk: a second booking, where the user approves although it was the same payment. 0005 §8.2 (`:1455`) says "**Unambiguous** → nothing is created" with no exception; #323 adds it, and the PR body names it.
4. **From the sign-off of round 4 (2026-12-26): an edit typed back is over,** and a later `s` or `x` does not restore it (case 7).
5. **Settled by the human (2026-12-27): the disclosure rule covers a row whose matching entry an earlier line has taken** (case 13). The earlier line got the entry by amount and date alone, while the user named B for this one, so the entry may well be this row's. Without a word, one payment is booked twice and the other never. The cost is one more line to read where two equal transfers lie within five days.
6. The issue says "queued where the transfer is already booked". Where the booked entry has X's own amount in A, this brief matches it, as the base does for every second side of a transfer. Another amount is queued.

## STOP discipline

Draft only until Check sign-off. Pushing to a feature/draft branch and opening a
draft PR MAY happen during the cycle (useful for CI feedback). The PR MUST NOT be
marked ready before sign-off accepts.

## Plan review, 2026-12-27

Checked on `d9491b5` with round 4's patch, by running the cases. Every cell of case 12 can be set up there, and `a` approves the row in each.

- Plan-review response: *Matrix takes its expected value from the code* and *`a` exits 0 proves no approval* — revised. Case 12 now gives each text as a literal and requires `approved` with the typed destination.
- Plan-review response: *Case 5, third point* — revised. `decide` does refuse M with two currencies (exit 5). The case now gives the sequence that works.
- Plan-review response: *Two entries that fit* — revised. Neither moves B.
- Plan-review response: *The rule is lost for a matched edit* — true, and the invariant is narrowed rather than the design widened. The base clears the rule on every match. The count, which suspends the rule, is not lost. Case 6 pins the limit, and the docstring is corrected.
- Plan-review response: *A trade rule erases the edit* — true. *Open questions*, 2 settles that it ends the edit. The invariant names the exception, *Known limits* the loss, and case 7 tests the rule's removal.
- Plan-review response: *More than one logical fix* — the brief stands. Without the disclosure rule this slice would let `a` approve a kept edit while the reason hides a known second booking, which breaks invariant (2). The rule covers only rows this slice creates, in the same step of `propose`. A split stays the human's to choose.
- Plan-review response: *#323 is not declared* — revised. The *Ordering note* says why it is no prerequisite and that the gap is accepted.
