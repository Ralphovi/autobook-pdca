# Brief — review-file-refused-unchanged-and-double-booking

> Child 2 of the issue-197 split. `v1` means `docs/design/specs/review-file/v1.md`; code is under
> `src/autobook/pipeline/`. Line numbers are on the integration tip `b78e296`; the quoted text is
> the anchor.

- **Slug:** review-file-refused-unchanged-and-double-booking
- **Defect / goal:** Four behaviours that the specification records as open (questions 38, 39, 40, 57) and that must not be frozen. `review-file` can write a file that `decide` refuses unchanged, twice over: for a staged account named `(split)`, and for a row with more than 10,000 posting lines. The parser reads the account of an untouched part of an edited split as text, against the threat model. And an older review can still book a line beside an entry the ledger already has.
- **Success criterion:** For each of the four, the rule in `v1`, the code and a test agree. For each there is at least one test that fails before the change and passes after it; tests that hold an unchanged result (marked "exit 5", "accepted" or "stay as they are" below) pass on both sides:
  1. **Untouched part (question 38).** Where the user changes the amounts or the number of a proposed split's parts, a part whose posting number the proposal has and whose account column is as shown is booked to the **staged** account, also where escaping changed how it is shown. `_written_split` (`review_parser.py`) today takes `_parsed(posting.account)`. An account the user did type is judged as before.
     - **Only the reading changes, not the checks.** The staged account of such a part goes through the checks every part of a written split has today, at every status: in the chart, not under Equity, not the source account. So C340 keeps its results (exit 5); only its reason, "read as text", changes.
     - **Two parts shown alike.** Where another part of the proposal is shown with the same text but has another staged account, the file does not say which one is meant, for example after the user deleted a part and renumbered the rest. Such a part is read as text, as today, and so normally aborts (exit 5).
     - **This reverses the second half of C324** (`v1:2894`): with two amounts changed and the accounts left alone, the file is accepted and `.1` books to the staged account. C324 is rewritten, and so are R11's paragraph *In a split the user writes*, the third row of its table (`v1:1990`, `:2000`) and chapter 5's "read as text" (`05-building-block-view.md:2072`).
     - Tests: a proposed split with one part whose account name contains a character shown as U+FFFD, saved with another amount on two parts; the same with a part added at the end; and two parts shown alike, the first deleted and the rest renumbered: exit 5. No Beancount ledger opens such an account, so the chart is given to the parser, as `tests/test_decide.py:907` does.
  2. **Placeholder names (question 39).** `review-file` shows a staged account whose own name reads as a placeholder of the account column, `(split)` for example, as `(none)`. Beancount opens no such account, and `0005` §8.1 has an account that is not open shown so. The file saved unchanged is accepted, and `a` on the row aborts until the user types an account. The rule covers a row's account and a part of a proposed split. A candidate's accounts come from the loaded ledger, which opens no such account, so they are not part of it.
     - **Renderer and parser change together.** The parser compares a column with what the renderer shows for the staged account (`_shown_account`, `review_parser.py:469`), so both have to use the same form. Else `(none)` reads as typed over, and a split's part is refused as "a posting needs an account" even at `?`.
     - `(none)` that a user types over the account of a split's part still exits 5 (C325).
     - Tests: `review-file`, then `decide` on its output unchanged, once for a row's account and once for a part of a split; and each with `a`: exit 5.
  3. **Too many posting lines (question 40).** `review-file` refuses to write a review in which a row or candidate line would need more than 10,000 posting lines (R9). It names the staged row by its proposal ID and nothing else (R13), ends as it does for a line over the length limit (R7), and writes no file. Test at 10,000 (accepted by `decide`) and 10,001 lines.
  4. **An offered entry that is a regular match by now (question 57).** `decide` refuses the file (exit 5, nothing recorded) for every `a` that would record a create where all of this holds: the review showed an entry on one of the row's lines of kind `m` with `fx_offered` `true`; the loaded ledger still holds that entry with the identity and the review fingerprint shown; and §7 no longer only offers it. It does not matter whether the account was typed over, whether the row's match is `search`, `chosen` or gone, or whether the row is `pending`, `approved` or `skipped`. The message tells the user how to go on (below).
     - **L1.** With Edited `no`, it makes no difference whether L1 would queue the row: the file is refused, as G3 does it today (`v1:979`). Where the edit changes a search or L1 queues the row for an account typed over (Edited `yes`), the edit is kept and nothing is created, as today.
     - **The message by status**, since `review-file` lists `pending` rows only (`pending_queue`, `src/autobook/staging.py:1649`): on a `pending` row, take a new review; on a `skipped` row, run `autobook propose`, then take a new review; on an `approved` row, the earlier decision stands, and to decide again, save the row with `?` and then take a new review. The text is fixed for each status and quotes nothing (R13). The tests follow each advice until a new review lists the row.
     - One test for each gap that question 57 names, on C238's setup: `a` with the account typed over to one that changes no search; `a` after a confirm with `m`; `a` after `s`. Each records an approved create today.
     - These stay as they are, and tests hold them: the entry changed since the review (C234: accepted); §7 still only offers it (C230, C231, C238's first part: accepted); a match the review showed as an ordinary one (C126, C128, C129: accepted); an account typed over that changes a search (kept as an edit, no create).
  5. In `v1`, the rules (R4 with G3, R9 to R11) say this. Questions 38, 39, 40 and 57 are withdrawn, their numbers not reused. **What the withdrawal of 57 forces in question 58 is part of this change**: its sentences on "the first gap of question 57" (`v1:3396-3400`) go, while the fact that `propose` stores no account on a row it matches stays; and no text points to a withdrawn number. #341 corrects the rest of question 58 before. The list of "known gaps" under G3 goes; C324 and C340 are rewritten as criterion 1 says; the cases the four tests stand for are added with unused numbers; the tests cite them by ID.
  6. `.oss-scanner/threat_model.md` (`:782`) and `docs/design/architecture/05-building-block-view.md` (`:2017`, `:2072` and *What `decide` does not do yet*) agree with the result.
  7. `nox -s gate` passes.
- **Falsifiability:** C4-verify: with the hunks under `src/` reverted, every new test runs, and the red test of each behaviour fails: 1 aborts or books to another account, 2 exits 5, 3 writes a file that `decide` refuses, 4 records an approved create. All of it runs on synthetic ledgers in temporary directories on the host. A new test must import nothing that this patch adds, or the red leg cannot be measured.
- **Invariant to restore:** (a) A file `review-file` wrote is never refused by `decide` when saved unchanged on an unchanged ledger and staging. (b) No approval creates a line beside an entry that the review showed as one §7 only offers (`fx_offered` `true`), that has not changed since, and that §7 no longer only offers. An entry the review showed as an ordinary match is not meant: there the user saw it as a match and chose the create (C126, C128, C129). Source: `0005` §7, §8.2, §12; `v1` R10 (a column left as written is the staged account).
- **Repo + branch target:** Ralphovi/autobook @ main
- **Depends on:** 341
- **Ordering note:** Both edit `v1`, and the rules of `decide` that the sibling settles stand beside G3. The code to change is not on `main` (`57a9443`) yet: `_only_offered`, question 57 and C230 to C239 come with #294, #299, #303 and #309, which #341 declares and builds on. If the base has no `_only_offered` in `decide.py`, or question 38 or 57 is not in `v1`, stop and report it.
- **Surfaces:** data
- **Reproduction:** `v1` questions 38, 39, 40 and 57; C230 to C239 give the setups.
- **Scope (one logical fix) / out of scope:** These four behaviours, in rule, code and test. Sign-off judges 1 to 3 (reading and writing the file) and 4 (what `decide` accepts) apart. / out of scope: other differences between code and specification (questions 41, 43, and 58 but for the paragraph named in 5); the version gate (#46); `apply` (#38); `u` in `decide` (#127); any edit to 0005.
- **External dependencies:** `nox` `typos`
- **Test file:** `tests/test_review_refusals.py` (new)
- **Difficulty:** high
- **Citations expected:** For 1, the untouched column is decided as `_typed` does it in `review_parser.py`; for 2, `_shown_as_proposed` and `_PLACEHOLDERS` in `review_file.py`, and `_typed` and `_shown_account` in `review_parser.py`; for 4, `_only_offered` and `_Table.unapplied` in `decide.py`, which hold the third condition of G3 for the case it reaches today.
- **Prior-art check (triage cycles):** By path: #299 (PR 338) built G3's exception, #294 (PR 337) the split a user writes, #303 (PR 339) removed `x`. No open issue covers the four.
- **Disposition hint:** likely-fix

## Rulings this brief carries

The Plan session of #197 on 2026-12-29 put five rulings to the maintainer and asked "Do you confirm the five rulings, and shall I file the four slices". The answer was "yes, confirm the split". Three of them are carried here:

3. "An untouched part of an edited split keeps its staged account."
4. "An account named `(split)` is shown as `(none)`, and `review-file` refuses a row with more than 10,000 posting lines."
5. "`decide` refuses an `a` that would book a line beside an unchanged entry that is now a regular match. The user sometimes has to take a new review because of this."

Plan has added three points of detail, for the human to confirm at sign-off: two parts shown alike abort; the refusal of 4 does not depend on L1; the message by status.

## Plan-review response

Plan-review response: revised for the base and its stop check (1), the message by status (2), C324 and R11 (3), the checks of an untouched part (4), two parts shown alike (5), the parser's side of `(none)` (6), candidate postings dropped (7), invariant (b) (8), L1 (9), question 58 (10), the source of the rulings (12).
Plan-review response: on 1, `Depends on` stays `341`. #341 names the unmerged prerequisites, and the run folds them into the base that this bundle's wave builds on.
Plan-review response: on 11, the slice stays one bundle. The maintainer confirmed it with behaviour 4 and its price in it, and all four edit the same requirements of `v1`. Sign-off can still send it back for 4 alone.

## STOP discipline

Draft only until Check sign-off. The PR MUST NOT be marked ready before sign-off accepts. This decides what a saved file books, so it is NEEDS-HUMAN at sign-off.

## Iteration 1 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 1): rebuilding for the implementation-level findings — `src/autobook/pipeline/review_file.py:708`: the renderer changed the account column to `(none)` but not the comment above it. `_creates` still decides between "an account" and "another account" from the raw staged value (`none = not (row.destination or row.splits)`). `v1` R4 (`docs/design/specs/review-file/v1.md:1516-1518`) says `a` "needs another account, or one at all where the row shows `(none)`. The comment MUST say so".. Deferred, not addressed here: 14 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v1/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 2 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 2): rebuilding for the implementation-level findings — C5 Causal adequacy — Preserve still-current reviews across an upgrade. Two pre-fix reviews with untouched placeholder-named split parts went from exit 0 to exit 5 against the same staged data and ledger (`src/autobook/pipeline/review_parser.py:481`, `:640`).. Deferred, not addressed here: 14 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v2/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 3 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 3): rebuilding for the implementation-level findings — C5 Causal adequacy — Restrict G5’s added ledger searches to decisions eligible for that rule — searching for offered entries on keep and skip decisions makes a create-only safeguard able to abort a save that creates nothing. `src/autobook/pipeline/decide.py:284`, `src/autobook/pipeline/decide.py:537`, `src/autobook/pipeline/decide.py:940`; `src/autobook/pipeline/review_parser.py:620`: no test holds the "same posting number" half of the untouched-part rule (`docs/design/specs/review-file/v1.md:2175-2179`). I changed the lookup to match the shown text at **any** number. All 333 tests in `test_review_refusals.py`, `test_review_candidates.py` and `test_decide.py` still passed.; `src/autobook/pipeline/decide.py:369`: no test holds "One such entry is enough (C233)" (`docs/design/specs/review-file/v1.md:1216`). I changed G5's `any` to "all of the unchanged offered entries, and at least one". The same 333 tests still passed.; `src/autobook/pipeline/review_parser.py:523`: no test holds the `not block.postings` condition, which the spec states as a rule (`docs/design/specs/review-file/v1.md:2225-2227`). With the condition removed, the same 333 tests still passed.. Deferred, not addressed here: 15 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v3/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).
