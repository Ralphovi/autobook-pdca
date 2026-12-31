# Result — issue 232 / propose-classifies-and-correlates

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: `autobook propose` gives every pending row a proposal. After admission, in the same transaction and on the same ledger load, it searches the ledger for each row, classifies it through the rules file and then kNN, pairs transfers, screens the remaining creates against transfers already booked, and records the result in staging. Every run repeats this for the pending rows, and a changed result gives the row a new revision.
- Success criterion: A new test module runs `autobook propose` (through `cli.main`) on synthetic OFX statements of two accounts, against a synthetic ledger, rules file and configuration under `tmp_path`, and reads staging back with plain SQL:
  1. A line the user booked by hand is recorded with `disposition = match_existing`, `matched_entry` = that entry's content hash and `match_source = search`. `applied_entry` is NULL.
  2. A line with two candidates is recorded with `disposition = queue` and `queue_reason` "ambiguous match", and no `matched_entry`.
  3. After the entry of case 1 is edited so that it no longer fits (its amount), the next `propose` leaves `matched_entry` and `match_source` NULL, the row has the classifier's proposal or is queued, and its `revision` is higher. If only the narration is edited, `matched_entry` is the new hash and the `revision` is higher too.
  4. A line one rule decides has `method = rule`, that `rule_id`, `proposed_account` = the rule's target, and `disposition = create`. A line a split rule decides has `disposition = create_split` and `proposed_splits` holding the destination postings in the form `staging.load_splits` reads, summing to minus the line's amount.
  5. With thresholds configured, a residual line close to the ledger's history has `method = knn`, the voted account and a `confidence`. A residual line far from it is queued with nothing proposed. With no thresholds configured, both are queued, and `propose` still exits 0.
  6. A transfer between the two accounts, both sides in one call: one side is `create`, the other `queue` with "pending transfer", and `transfers_pending` holds one reservation, with the kept side's proposal ID.
  7. A second `propose` with nothing changed (the same files handed over again) changes no column of any proposal except, where Do has a reason to write it, `ts`. Every `revision` stays as it is.
  8. A review written before a run that changed a listed row cannot approve it: `decide` on that file exits 3 and records nothing. This covers a row staged with no proposal by an older `propose` (revision 0, disposition NULL) that now gets its first one.
  9. Rows that are not `pending` are unchanged in every column. So are a pending row's decision columns (`approved_account`, `approved_splits`, `human_correction`), and all columns of a pending row whose `match_source` is `chosen` or `rebound`.
  10. `classifier_version` and `normaliser_version` are set on every classified row. `classifier_version` differs after a rule is added and after a threshold changes.
  11. A failure leaves every staging table as it was and exits 2. No message quotes a memo, a name, an account or an amount of a row. Two groups:
     - before the ledger loads: an invalid rules file, an invalid normaliser profile, and an invalid `[knn]` table (each of: one key alone, a wrong type, a value out of range). For `[knn]` the test requires that the message names `max_distance` or `min_margin`, because the base exits 2 as well, on the unknown key `knn`;
     - after admission: `Reading.existing` raises `decimal.Inexact`, `decimal.Rounded` or `TypeError` (the test makes it raise). No catch-all is wanted: any other exception is a bug and stays a traceback, with the transaction rolled back.
  12. `autobook review-file` lists every pending row afterwards, all marked `?`. A matched row has a comment saying that the line is already in the ledger.
  13. **A trade line takes no match.** With a `kind: trade` rule for the source, a line it matches is queued with `queue_reason` "no-clearing-account: " followed by the trade rule's ID (the format is in step 2), has no `matched_entry`, and holds no claim, although an entry of the same amount is in the ledger and in the window. A second, ordinary line of that amount can match that entry. A line that was matched before the trade rule was added loses its match and its claim, and its `revision` is higher.
  14. **A multi-currency account is held.** M is a source with two currencies. The test runs the first point in both ways an account can have them: configured with two, and configured with one while staging holds an admitted statement of another.
     - Every line **of** M is `queue`, never `create` or `match_existing`, a purchase that a rule decides and a line a trade rule matches included. `queue_reason` is the fixed text #36 gives for this hold. `proposed_account` stays, so the review shows the proposal.
     - A line of another source that a rule books **into** M is `queue` with `queue_reason` "account has more than one currency", and holds no reservation.
     - The same-currency counterpart of such a transfer, in a source with one currency, is queued "counterpart not bookable".
     - A EUR line that a rule books into a source whose only currency is GBP, with an `open` that names no currency, is `queue` with `queue_reason` "account has another currency", and holds no reservation.
  14b. **A source that left the configuration.** Its pending rows are `queue` with "the source account is not configured", keep the classifier's proposal, and hold no match, claim or reservation. The matching line of a configured account is "counterpart not bookable". Once the source is configured again, the next `propose` decides them like any pending row.
  15. **A second side booked at another amount is not booked again.** The ledger holds an entry whose `autobook-id` is the proposal ID of an `applied` row of account A, moving B by +105.00. A B line of +98.00 in the window that a rule would book is recorded as `queue` with the screen's reason ("transfer amounts disagree"), keeps its `proposed_account`, and is not `create`.
  15b. **A reconciled first side does not queue a line.** As case 15, but the entry is dated on or before B's bookmark, the B line after it, and the reconciled period is unchanged (step 4). The B line is `create`. It is `queue` with "transfer amounts disagree", as in case 15, in each of these variants:
     - the bookmark names the entry as in transit (its balances are valid for that);
     - the ledger's balance at the end of the bookmark's date is not the one the bookmark records, because a hand-written entry was added before it;
     - an identity the bookmark names as in transit is on no entry, or on two;
     - the balance less the entries in transit is not the bank balance the bookmark records;
     - staging holds a line of B, in that currency, dated on or before the bookmark, whose status is not `applied`;
     - the bookmark is of another account or another currency.

     The same holds for a destination leg: a create from A that posts into B is judged by **B's** bookmark there, not by A's.
  16. **Bookmark.** The ledger has a valid `custom "autobook-reconciled"` directive for the source account and currency. An entry that fits a line but is dated on or before the bookmark is not the line's match, and one dated after it is.
  17. **An approved first side.** A line of A that a rule books to B is approved through `review-file` and `decide`. Then B's statement is handed over, and a rule books B's line elsewhere. B's line is `queue` with "pending transfer", not `create`, and A's row is unchanged in every column.
  17b. **An account typed over in the review.** A rule books a line of A to an expense account. The user types B over it and marks `a`; `decide` records the row as `approved` with `approved_account` = B. After B's statement, B's matching line is "pending transfer". The other way round, where the rule named B and the user typed an expense account, B's line is not held. Typed over to M, the row holds no reservation. The approved row is unchanged in every column each time.
  18. **A dropped claim frees the entry in the same run.** An entry whose `autobook-id` is the proposal ID of an `applied` row of A matches line X of B. Its amount is then edited so that it fits line Y of B instead. The next `propose` matches Y to it, and X has no match.
  18b. **The result does not depend on the run before.** X matched E1. The user books an identical amount as E2, and a line Y of that amount is staged, both entries in both windows. The next `propose` queues X and Y "ambiguous match". Another run with nothing changed changes nothing. The same ledger and lines on an empty staging store give the same dispositions.
  19. **Corrected rows feed the index.** With thresholds configured, several lines of one token are booked by the user in the review to an expense account the ledger's history never used for it, and are approved. A new line of that token gets that account with `method = knn`.
  20. `autobook propose` started as a subprocess with `2>&-` still writes its complete report to standard output, and nothing else.
  21. **Lines at the ends of the calendar (#316).** `match_existing` gives a result for a nonzero line dated `0001-01-03` and for one dated `9999-12-29`, where `existing` holds a search over the window cut to the calendar, and does not raise `OverflowError`. A matching entry in that window is found. These tests call the function and go into `tests/test_match_existing.py`: admission rejects such a line in a statement with an ordinary period. The searches this slice builds are cut to the calendar in the same way.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: One orchestration step after admission inside `propose`'s transaction, and what it needs: the ledger reading handed on by the CLI, the kNN thresholds in the configuration, the staging writes, the bookmark rule of the transfer screen with the ledger facts it needs from the reader (step 4), the calendar fix of #316, the comment on a matched row in the review file, and the documents that stop being true. / out of scope: the LLM tail (#45); the FX-leg gate and multi-currency accounts (#128); payment-provider modes (#233); trade screens and clearing-account configuration (#127); the batch and version gates (#46); bill linking (#41); the writer (#38); changing the search (the calendar fix of case 21 aside), the engine, the index or the pairing itself; any change to the screen beyond the bookmark rule of step 4; storing gate results or pre-marking anything `a`; candidate lines in the review file, which `decide` still refuses; the `out_of_scope` disposition (#128, *Impact & compatibility*); searching or proposing again for `skipped`, `rejected` and `out_of_scope` rows (#279); searching for an account typed over in the review, and proposing it again (§7, *A user's edit survives*; no issue has it yet, see *Open questions*, 7); and any threshold value.

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: new-feature
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — N/A — close disposition (no patch to verify)
- C3 Change: none — patch.diff
- C4 Verification (red→green): none — N/A — close disposition (no patch to verify)
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — N/A — close disposition (no patch to verify)
- T2 Shape: none — N/A — close disposition (no patch to verify)
- T3 Runtime: none — N/A — close disposition (no patch to verify)
- T4 Contribution: none — N/A — close disposition (no patch to verify)
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

# Advisory review — SKIPPED (close disposition)

The reviewer leaf was skipped: this bundle's Plan concluded a close / no-fix disposition (split), so there is no patch to review.

- NEEDS-HUMAN — Confirm the close disposition 'split' (no patch was built). Override to a fix path (iterate-to-Do) if the close is wrong.


## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] Confirm the close disposition 'split' (no patch was built). Override to a fix path (iterate-to-Do) if the close is wrong.
- [x] **1. False premise: an own account typed over in the review does reach `approved`.**
- [x] **2. The multi-currency hold can fail open: it reads the configuration only.**
- [x] **3. The claim rule makes the result depend on the previous run, which breaks criterion 7 and "never guess".**
- [x] **4. Transfers into a multi-currency account get the wrong disposition, without saying so.**
- [x] **5. The FX-leg gap is wider than the brief admits.**
- [x] **6. The bundle cannot be built yet, and its declared dependencies do not show it.**
- [x] **7. Two criteria contradict the design on `queue_reason`.**
- [x] **8. The scope is more than one reviewable change, and part of it is not in the issue.**

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass; no gating row passed.
- Unproven / needs manual run: anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: merged-wider
- Iteration delta (if iterating):
- By / date: Eduard Ralph / 2026-12-26

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 8 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
