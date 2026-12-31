## Summary

**User impact:** When reviewing bank lines you could reject one with `x`. The
statement holding that line then stayed unfinished, run after run, unless you
booked the line by hand and Autobook found your entry.

This PR removes `x` for bank lines. To put a line aside, leave it as `?` or mark
it `s` (skip) where the row allows that. Lines you rejected earlier become
skipped and come back in a later review.

Reported in [#303](https://github.com/Ralphovi/autobook/issues/303).

## Motivation

Every bank line has to end up in the ledger before its statement is complete, so
no answer in a review should be final without a booking or a match. The design
documents also contradicted each other: one place said `x` rejects a line for
good, another that later runs look for it again.

## What to look at

- **Try it:** mark `x` on a pending row of a file written by
  `autobook review-file`, then run `autobook decide` on it. Before, it succeeded
  and the row was rejected. Now it stops with exit code 5, names the line, and
  records nothing for any row in the file.
- **Existing data changes once.** Opening an older staging store turns rejected
  rows into skipped ones. It approves nothing. A review file saved before the
  upgrade can still approve such a row until the next `propose`.
- **A loss to accept.** The evidence-only review of rejected rows is gone. If you
  book a line by hand and an unrelated entry has the same amount, the review may
  not be able to settle it, and a closing balance stays deferred until you change
  the ledger.
- **A gap until #38.** `autobook resolve --reject` becomes the only way to reject
  a bank line, and it is not built yet. Nothing can create the rows that would
  need it before #38 either.
- **Merge order.** This builds on the work for #279 (skipped lines come back) and
  #322 (recovery specification), and edits files that #292, #293, #294 and #299
  also touch. Those need to be on `main` first.
- Code is in the review parser, `decide`, the review renderer and the staging
  store. Most of the rest of the diff is specification text and tests.

## Root cause

The parser accepted `x` under several offers and `decide` recorded `rejected`, a
status that does not get a line into the ledger. The design had already been
decided the other way (#216) for this mark, but that was never recorded or
carried out.

## Fix

- The parser refuses `x` on a row line with one fixed message that carries no row
  data, and the reject outcomes are removed from `decide`.
- The renderer writes no `x` and refuses to render a `rejected` row. The comment
  on a held match of an `unverified` row no longer suggests a withdrawal that
  does nothing.
- Schema version 7 changes `rejected` proposals to `skipped` and clears a chosen
  match, as `s` does. It is the one upgrade step that changes rows.
- Proposal 0005, the review-file and recovery specifications, `AGENTS.md`, the
  architecture chapters and the threat model follow. The group rule for rejecting
  moves to `resolve --reject` (0005 §10.4).
- The `evidence_only` offer is no longer written. The parser still reads it, with
  `?` only, so that older saved reviews do not crash it.

## Verification

- **Claim:** `x` on a bank line is refused and the staging tables do not change.
- **Checked:** `src/autobook/pipeline/review_parser.py:82-95` and `:348-349`.
- **Test:** `tests/test_review_no_reject.py:124` covers each offer and row status
  and follows the message's advice; `:154` shows that one `x` refuses the whole
  file.
- **Claim:** each remaining offer keeps its other marks, and `x` in a rule
  candidate file is unaffected.
- **Test:** `tests/test_review_no_reject.py:175`; the rule candidate code is not
  touched.
- **Claim:** earlier rejections become skipped once and return to the review.
- **Checked:** `src/autobook/staging.py:306-317`.
- **Test:** `tests/test_review_no_reject.py:511`, `:540`, `:557` and `:571` (runs
  once, rolls back with its transaction, `decide` upgrades nothing, the next
  `propose` returns the row).
- **Claim:** a rejected row is in no review.
- **Checked:** `src/autobook/pipeline/review_file.py:488-495`.
- **Test:** `tests/test_review_no_reject.py:423` and `:440`.
- **Red to green:** with the production change removed, 68 of the 1685 tests run
  for this check fail; with it, all pass. The full `nox -s gate` passes (4676
  tests; 15 that need a live paperless server are deselected).

Not covered by tests, because the commands do not exist yet: what
`resolve --reject` and undo do with a rejected line. These are written rules
only.

Follow-ups for #38:

- A review of an `unverified` row that holds a match still exits 5 when saved
  unchanged, although the specification says it is accepted. Leaving `?` is
  therefore not enough there. `main` behaves the same way, and no command
  produces such a row yet.
- Decide what stops `a` from creating a rejected line a second time once it is
  back in the review (open question 61 in the review-file specification).

Proposal 0003 still shows `x` for bank lines and is not updated here.

Fixes #303
