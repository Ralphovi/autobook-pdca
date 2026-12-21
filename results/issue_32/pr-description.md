## Summary
**User impact:** Today you cannot review what Autobook has staged. Saving a review
file is meant to be the one way to approve bookings, and there is no command that
writes that file.

This PR adds `autobook review-file`. It writes your pending rows to the screen (standard
output) as a review file and remembers exactly what it showed. It does not open an
editor, read your ledger or book anything. **In this first version every row is marked
`?`**, because nothing records yet how a row should be booked.

Reported in [#32](https://github.com/Ralphovi/autobook/issues/32).

## Motivation
Saving the file approves every row marked `a`, so the file is where a mistake would be
accepted without anyone noticing. The build order puts it before the ledger writer, so
that the review loop can be tried on real statements while nothing can yet change a
ledger. That is also why pre-marking is cautious: anything unknown is `?`.

## What to look at
- **When a row is pre-marked `a`.** This is the safety property of the change. A row is
  `a` only if every check is recorded as passed, one destination account per posting is
  named, and the file shows the account and currency exactly as proposed.
- **What the file looks like.** The first test in `tests/test_review_file.py` compares a
  whole file byte for byte, on invented rows of each basic kind.
- **Choices the design left open, please confirm them:**
  - A row is identified by the last 6 characters of its proposal ID, longer if two rows
    would share them.
  - Line breaks, tabs, control characters and text-direction characters copied from a
    statement are shown as `�`.
  - Columns are padded and separated by two or more spaces; amounts use a decimal comma
    and no thousands separator.
- **Try it.** `pytest tests/test_review_file.py`, or `nox -s gate`. With a staging store
  that has pending rows, run `autobook review-file`.
- **Stacking.** This branch sits on the specification changes in #207 and #209, so the
  diff includes them until they merge. Merge #207, then #209, then this.

## Root cause
Missing functionality, not a regression. `pipeline/review_file.py` was a stub whose one
function raised `NotImplementedError`, and there was no `review-file` command.

## Fix
- **Renderer** (`src/autobook/pipeline/review_file.py`): typed rows go in; the file text
  and the review record come out, the same bytes for the same input. It covers candidate
  lines, split, trade, currency-exchange, no-create, orphaned and paused rows.
  `may_premark` is the one place that decides `a`.
- **Command** (`src/autobook/cli.py`): reads the pending queue and records the review in
  one transaction, then writes the file. Exit 1 when nothing is pending; exit 2 on a
  store error or a row that cannot be shown. The message names at most that row's
  proposal ID.
- **Staging** (`src/autobook/staging.py`): the queue reader returns six more columns,
  `record_review` is new, and `new_ulid()` is split out of `new_proposal_id()`. The
  schema is unchanged.
- **Writer rule** (`AGENTS.md`): a scoped exception lets `review-file` write staging
  before #38, under the same transaction rule as `propose`. The review loop needs the
  record, and it is built before the writer.
- **Specification** (`docs/design/specs/review-file/v1.md`), one correction: a `search`
  match on a line offered for foreign-exchange confirmation is not recorded as the held
  match. So `a` does not confirm it; only `m` does.
- **Docs:** architecture ch.5 (*Review file*, staging store, command table) and the threat
  model.

## Verification
Line numbers are those of this branch.

- **Claim:** a typed batch renders exactly the expected file.
  - **Checked:** `src/autobook/pipeline/review_file.py:683` (`write_review_file`).
  - **Test:** `tests/test_review_file.py:190`.
- **Claim:** a row that failed a check, or lacks one, is never `a`.
  - **Checked:** `review_file.py:265-325`.
  - **Test:** `tests/test_review_file.py:264` (one failing condition per case) and `:376`
    (all combinations of the check fields).
- **Claim:** candidate and special rows are shown and recorded as the specification says.
  - **Checked:** `review_file.py:333-431`, `:618-670`.
  - **Test:** `tests/test_review_file.py:548`, `:638`, `:734`, `:744`, `:755`, `:796`.
- **Claim:** the command writes the file and records a review of exactly those rows, in
  the transaction that read them.
  - **Checked:** `src/autobook/cli.py:384`, `staging.py:645`, `:696`.
  - **Test:** `tests/test_review_file.py:1016`, `:1090`, `:1111`, `:1149`.
- **Claim:** statement text cannot forge a row, and error messages carry no memo, name,
  account or amount.
  - **Checked:** `review_file.py:438-446`.
  - **Test:** `tests/test_review_file.py:918`, `:1135`, `:1194`, `:1206`, `:1217`, `:1241`.
- **Claim:** no document content reaches the file.
  - **Test:** `tests/test_review_file.py:901`.
- **Red → green:** with the production change reverted, 80 of the 85 tests run fail in
  their bodies; the other 5 are the existing skeleton tests. With it, all pass.
  `nox -s gate` passes (2221 passed, 1 skipped).

## Deviations and follow-ups
- **Out-of-scope rows are not listed**, although the specification shows them for `m`.
  Staging cannot yet say which kind of row it is, what check result to show or how many
  currencies the account holds. #128 owns this; a test pins today's behaviour (`:1121`).
- **The chart of accounts is not read**, although proposal 0005 §4.2 says it is. The file
  shows what staging records, and `decide` (#194) is to check every saved account.
- **No version tuple is recorded.** `decide` (#194) has to skip that comparison for now,
  and the version gate (#46) must treat such a review as stale.
- **Trade lines are never `a`**, which is stricter than proposal 0005 §18.1 allows.
- **`unverified` rows:** the pre-marked `m` follows #32's design; the specification for
  these rows (#205, #211) is not in yet, and its current interim table would refuse such
  a saved file. Nothing creates `unverified` rows today.
- **Two gaps to close before real data reaches these fields.** A typed row with an empty
  currency, or one that shows a currency-exchange check result while its check is marked
  passed, can still be pre-marked `a`. The command cannot produce either today.
- If the file cannot be written after the review is recorded, that review is left unused.

Fixes #32
