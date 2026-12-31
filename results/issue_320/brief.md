# Brief — propose-searches-and-correlates

> Child 3 of the issue-232 split. The design is proposal 0005 §7 and §8 with AGENTS.md's
> hard rules, already merged. Do reads only this file. Line numbers are `origin/main` at
> `57a9443`; the siblings move some, so the quoted text is the anchor. Where a name, type or reason text differs, the code counts:
> follow it and say so in `build-notes.md`.

- **Slug:** propose-searches-and-correlates
- **Defect / goal:** `autobook propose` classifies each pending row alone, so it proposes a new booking for a line the ledger already holds, and for both sides of one transfer. In the same transaction and ledger load, it now searches the ledger before it classifies, then pairs transfers and screens the remaining creates against booked ones.
- **Success criterion:** A new test module runs `autobook propose` (through `cli.main`) on synthetic OFX statements of two accounts, A and B, against a synthetic ledger, rules file and configuration under `tmp_path`, and reads staging back with plain SQL:
  1. A line the user booked by hand has `disposition = match_existing`, `matched_entry` = that entry's content hash, `match_source = search`, no proposal and `applied_entry` NULL. `autobook review-file` lists it as `?` with a comment that the line is already in the ledger.
  2. A line with two candidates is `queue` with "ambiguous match" and no `matched_entry`. Its proposal is still shown.
  3. After the entry of case 1 is edited so that its amount no longer fits, the next `propose` leaves `matched_entry` and `match_source` NULL, the row has the classifier's result, and its `revision` is higher. If only the narration is edited, `matched_entry` is the new hash and the `revision` is higher too.
  4. A transfer between A and B, both sides in one call: one side is `create`, the other `queue` with "pending transfer", and `transfers_pending` holds one reservation, with the kept side's proposal ID.
  5. A second run with nothing changed changes no proposal (`ts` aside) and no reservation. `approved` rows, and pending rows whose `match_source` is `chosen` or `rebound`, are unchanged in every column in every case here.
  6. **Trade lines take no match.** A line a `kind: trade` rule matches stays queued as "no-clearing-account: …" with no `matched_entry` and no claim, although an entry of its amount is in the window. An ordinary line of that amount can match that entry. A line matched before the trade rule was added loses its match and its claim, and its `revision` is higher.
  7. **Held accounts.** No line of a source with several currencies is ever `match_existing`. A line queued because its destination has several currencies, or another one, holds no reservation. The same-currency counterpart of such a transfer is "counterpart not bookable". So is the counterpart of a line whose source left the configuration, and that line holds no match, claim or reservation.
  8. **A second side booked at another amount.** The ledger holds an entry whose `autobook-id` is the proposal ID of an `applied` row of A, moving B by +105.00. A B line of +98.00 in the window that a rule would book is `queue` with "transfer amounts disagree" and keeps its `proposed_account`. If the entry is on or before B's bookmark, the line after it and the reconciled period unchanged, the line is `create`; if staging also holds a B line from that period that is not `applied`, it is `queue` again.
  9. **Bookmark in the search.** With a valid `custom "autobook-reconciled"` directive for the source, an entry that fits a line but is dated on or before it is not the match, and one dated after it is.
  10. **An approved first side.** A line of A that a rule books to B is approved through `review-file` and `decide`. Then B's statement is handed over, and a rule books its line elsewhere: it is "pending transfer".
  11. **An account typed over in the review.** A rule books a line of A to an expense account, and the user types B over it and marks `a`. B's matching line is then "pending transfer". Where the rule named B and the user typed an expense account, B's line is not held. Typed over to a source with several currencies, the row holds no reservation.
  12. **A dropped claim frees the entry in the same run.** An entry created from A matches line X of B. Its amount is edited so that it fits line Y of B. The next `propose` matches Y to it, and X has no match.
  13. **The result does not depend on the run before.** X matched E1. The user books an identical amount as E2, and a line Y of that amount is staged, both entries in both windows. The next `propose` queues X and Y "ambiguous match", and another run changes nothing. The same ledger and lines on an empty store give the same dispositions.
  14. `Reading.existing` raises `decimal.Inexact`, `decimal.Rounded` or `TypeError` (the test makes it raise): exit 2, every staging table as it was, and no message quotes a memo, a name, an account or an amount. Any other exception stays a traceback, with the transaction rolled back.
- **Falsifiability:** Red on the host under C4-verify (plain pytest, no Docker). **Base:** the wave's folded integration branch, which must hold both siblings; `Depends on` declares them. There `propose` classifies but never searches, so 1 to 4 and 6 to 13 are red on a NULL match, a `create` or a missing reservation, and 14 because `existing` is never called and the exit code is 0. Case 5 is a guard. The module may import only what that base has.
- **Invariant to restore:** Of one real movement, `propose` proposes at most one booking, whether the other evidence is in the ledger or in staging. Sources: 0005 §7, §8.2; AGENTS.md, *A transfer is booked once* and the `match_existing` rule.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Depends on:** 318, 319
- **Ordering note:** One sibling makes `screen_creates` follow the bookmark and cuts `match_existing`'s window to the calendar. The other builds the classification step in `disposition.py`, the holds and the staging write that this slice extends. If one is missing in the base, stop and report it.
- **Surfaces:** cli, data
- **Reproduction:** Book a line by hand, then run `propose` with its statement: the row is not `match_existing`.
- **Scope (one logical fix) / out of scope:** The search, pairing and screen inside `propose`'s step; the ledger reading handed on by the CLI; the two match columns in the staging write; the comment on a matched row; the documents below. / Out of scope: any change to `correlator.py` beyond its docstring, to the reader or to the engine; the FX-leg gate and `out_of_scope` (#128); trade screens (#127); payment providers (#233); candidate lines in the review file, and `m` (#299); rows that are not pending (#279); the writer (#38); searching for an account typed over in the review (#317); storing the screen's findings.
- **External dependencies:** none
- **Test file:** tests/test_propose_correlate.py
- **Difficulty:** high
- **Citations expected:** Do must cite path:line on the target branch for every change. Peer callsites to mirror:
  - Turning a failure during a ledger read into a safe refusal: `_read_ledger` (`src/autobook/cli.py:299`).
  - The correlator's arguments, from a store and a contract: `World` in `tests/test_transfer_screen.py`.
- **Prior-art check (triage cycles):** the correlator's functions have no caller in `src/`. No open PR (2026-12-26).
- **Disposition hint:** new-feature

## Design

**The ledger.** The step gets, beside `coa` and `corpus`, a callable that answers an `ExistingRequest`, which the CLI binds to `Reading.existing`. `_read_ledger` returns only the two contracts today, so the CLI has to keep the reading. `existing` can be called more than once on one load.

**Order.**

1. **Search.** Take the pending rows with no match or with `match_source = search`, without the rows of a source that left the configuration and without trade lines (`Classification.trade_line`); any earlier `search` match of those is cleared first. Ask `existing` for each row's account, currency and amount within ±5 days, **cut to the calendar**, none for an amount of zero, and call `match_existing` once over all of them.
   - A source with several currencies, by the base's union, goes into `multi_currency_sources`. All its lines come back queued, trade lines included.
   - `known_currencies` are those of every configured source and every currency staging holds from admitted statements. `clearing_accounts`, `settlement_accounts` and `settlement_windows` are empty until #127.
   - Claims are `Store.claims()` **without those of the rows searched in this call**; their matches are found again from nothing, in `match_existing`'s fixed order. So the result does not depend on the run before (cases 5, 12, 13). The price: a new line with an earlier date can take an unconfirmed match.
   - `match_existing` applies the bookmark itself.
   - One candidate: `match_existing`, `matched_entry`, `match_source = search`, and no proposal columns. A queue reason: the row is still classified, to show a proposal, but keeps this disposition and reason.
2. **Classify** every row that is not matched, holds included, as the base does.
3. **Pair** with `correlate_transfers` over every `pending` and `approved` row. A pending row contributes its proposed postings, an approved one those the user approved (`approved_account` or `approved_splits`; 0005 §10.3 step 3). `sources` are in configuration order; accounts that left the configuration are `unmapped`.
   - Not eligible: a row that steps 1 and 2 queued with a proposal, and a row whose source, or any source account its postings go to, has other currencies than exactly the line's. For an approved row this is judged on the approved postings.
   - `queue` replaces the disposition and reason of a pending row handed over as eligible, one with no proposal ("no-match") included; the proposal stays. "Not decided here" leaves the row as it was. No column of an approved row is written.
4. **Screen** with `screen_creates` the rows the pairing left create-eligible. Ask `existing` for the windows `screen_windows` names. A finding replaces `create` with `queue` and the screen's reason; the proposal, the other decisions and the reservations stay. For an approved row it changes nothing: apply screens again (#38).

**Writing.** The base's staging write also compares and writes `matched_entry` and `match_source`; a change of either raises the revision.

**Review file.** A matched row would look like an unclassified one: `(none)`, `?`, no comment. Add one comment line with fixed text in `review_file._comments`, directly after the `queued:` line, naming no entry. The review-file specification does not list this comment: it is interim until #299 shows the candidate line. Say so in ch.5, where it lists what the code does differently, and do not edit the specification.

**Documents, in the same PR.** ch.5: "Nothing calls any of them yet" (`:843`), *Disposition* (`:1427`), what the review shows of a match (`:1536`), *Staging store, As built* (`:2277`, "no command calls it yet") and `autobook propose` (`:2562`); ch.9's status of order 7; `.oss-scanner/threat_model.md:367` ("none of which anything calls yet (#232)") and the limits after it that "count once something acts on a result"; the docstrings of `correlator.py`, `staging.py` and `cli.py`.

## Impact & compatibility

NEEDS-HUMAN at sign-off: `match_existing` with claims per account, and "a transfer is booked once", are hard rules.

- **Settled by the human (2026-12-24):** a line with no candidate goes on to classification, not to `queue`. And a create typed over a matched row is accepted until #299: `decide` approves it, the comment is the only warning, and apply has to search again (#38).
- **Open until #128:** a transfer into an account with several currencies, or another one, is `queue` where 0005 §7 wants `out_of_scope`, and `a` on such a row still approves it. An asset or liability account that is no source and whose `open` names no currency gives an ordinary `create`.
- **Open until #299:** nothing lets the user confirm a proposed match, so a matched row stays `pending` and is listed on every run.
- A matched row is not classified; #128 has to add that, for the FX-leg gate (§7).

## STOP discipline

Draft only until Check sign-off. The PR MUST NOT be marked ready before sign-off accepts.

## Iteration 1 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 1): rebuilding for the implementation-level findings — C5 Causal adequacy — Preserve search holds when a row has no proposed posting, because pairing masked both an ambiguous match and a duplicated ledger ID as “pending transfer” in CLI probes (`src/autobook/pipeline/disposition.py:383`, `src/autobook/pipeline/disposition.py:239`).; **An approved line and a pending create can both book the same movement.** `src/autobook/pipeline/disposition.py:453` (`_two_sides`) requires each row to post into the other's account. The pairing also queues a row that a kept row only *reserves*. If that reserved row is `approved`, its "pending transfer" result is dropped, because nothing is written to an approved row, and `_behind_approved` (`:434`) does not hold the pending row.; **An approved transfer loses its reservation when an unrelated line arrives, and its real second side becomes `create`.** `src/autobook/pipeline/disposition.py:423` accepts a `queue` result for an approved row, and such a row reserves nothing, although it will still be booked. `_behind_approved` (`:434`) looks only at pending rows the pairing *keeps*, so it misses this.; **Three inputs wired up by this patch can be broken without any test failing.** I made each change below on its own, and all 174 tests in the two bundle files still passed. A probe test for each showed that the change does alter behaviour. The shipped code is correct in all three.; **High** (a transfer proposed for booking from both statements), `src/autobook/pipeline/disposition.py:453` (`_two_sides`, used by `_behind_approved` at `:434`; the result is dropped at `:239`).; **Test gap for the finding above**, `tests/test_propose_correlate.py:590`. `test_an_account_typed_over_away_from_a_source_holds_nothing` covers an approved expense side only where B's line is also booked to an expense account (`FEES`). No test has B's line posting back into A, which is the case that books twice. Add the reproducer above, and its split variant, asserting that B's line is queued.. Deferred, not addressed here: 1 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v1/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 2 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 2): rebuilding for the implementation-level findings — T5 Judgment — Add a CLI regression for a booked entry visible only in an unimported destination account — disabling destination screening left all 189 bundle tests green and let the probe propose a second create (`src/autobook/pipeline/disposition.py:512`, `tests/test_propose_correlate.py:569`).; **Three inputs of the pairing and the screen can be broken with no test failing.** I made each change alone. The two bundle modules stayed green, and so did the other test modules that run `propose`. A probe for each passes on the shipped code and fails on the mutant, so the code is right and only the tests are missing.. Deferred, not addressed here: 1 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v2/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 3 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 3): rebuilding for the implementation-level findings — T5 Judgment — Add a CLI regression that a chosen or rebound match keeps its claim against a later line in the same source. Suppressing those claims left all 203 shipped bundle tests green and let a second line match the same posting in both probe cases (`src/autobook/pipeline/disposition.py:361`, `tests/test_propose_correlate.py:430`).; **No test covers the source-account half of the currency check for an approved row** (`src/autobook/pipeline/disposition.py:410`). The shipped code is correct; only the test is missing. I removed `record.source_account` from `touched`, and both bundle modules stayed green (203 passed). The full suite showed no failure tied to the change either.. Deferred, not addressed here: 3 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v3/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).
