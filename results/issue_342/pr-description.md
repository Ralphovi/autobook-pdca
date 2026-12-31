## Summary
**User impact:** Saving a review file can fail although you changed nothing, or
only changed amounts in a split. Worse, saving an older review can book a payment
a second time, beside an entry your ledger already has.

This PR makes unchanged review files save cleanly, keeps the accounts you left
alone in an edited split, and refuses the save that would double book.

Reported in [#342](https://github.com/Ralphovi/autobook/issues/342).

## Motivation
The review-file specification records these four behaviours as open questions.
They have to be decided and fixed before the format is declared stable, or the
faults become part of it.

## What to look at
There are four separate changes. The last one is the one to judge most
carefully, because it changes which decisions are accepted.

1. **Edited split.** A part whose account you did not touch keeps its account,
   also where the file cannot show the name exactly. If two parts look the same
   but have different accounts, the text is read as written, which normally
   refuses the file.
2. **Odd account names.** An account named `(split)`, `(none)` or
   `(orphaned match)` is shown as `(none)`. Reviews written earlier still save.
3. **Very large rows.** `review-file` now stops with an error, and writes no
   file, for a row needing more than 10,000 posting lines.
4. **Possible double booking.** A review offers an existing entry without
   counting it as a match, and the entry has become a regular match by the time
   you save. Creating a new line beside it (`a`) is now refused, and the message
   says how to go on for a pending, skipped or approved row.

To try the fourth: take a review that only offers an entry, widen the currencies
of the account's `open` directive so that the entry counts as a match, then save
the old review with `a`.

This builds on the work for #294, #299, #303, #309 and #341 and should be merged
after it.

## Root cause
The parser read the account of an untouched part of an edited split from the
shown, escaped text, and nothing kept the writer within the names and line counts
the parser can read. The guard against creating beside a match only looked at the
row's current match, so it missed an offered entry once the account had been
typed over, the row had been confirmed or skipped, or the match was gone.

## Fix
- An untouched split part is looked up by its posting number and shown text, and
  gets its staged account. The account checks that follow are unchanged.
- The writer and the parser share one rule for how a staged account is shown.
- `review-file` refuses more than 10,000 posting lines, naming only the proposal.
- `decide` refuses any `a` that would create a line beside an entry the review
  showed as only offered, that is unchanged and is now a regular match. The
  ledger is searched for it only where the `a` would create.
- The specification withdraws questions 38, 39, 40 and 57 and adds the matching
  conformance cases.

## Verification
Line numbers are those of this change.

- **Claim:** an untouched split part keeps its staged account.
  **Checked:** `src/autobook/pipeline/review_parser.py:582` and `:620`; rule at
  `docs/design/specs/review-file/v1.md:2185`; cases C324, C340, C358, C359, C373.
- **Claim:** a file with a placeholder-like account name saves unchanged.
  **Checked:** `src/autobook/pipeline/review_file.py:611`,
  `src/autobook/pipeline/review_parser.py:474`; cases C360, C361, C371, C372,
  C374.
- **Claim:** `review-file` writes no row the parser cannot read back.
  **Checked:** `src/autobook/pipeline/review_file.py:958-968`; cases C362 and
  C363, at 10,000 and 10,001 lines.
- **Claim:** an older review cannot create beside an entry that is now a match.
  **Checked:** `src/autobook/pipeline/decide.py:340`, `:371` and `:546`; rule at
  `docs/design/specs/review-file/v1.md:1197`; cases C233, C364 to C370, C375,
  C376.
- **Test:** `tests/test_review_refusals.py` is new. Without the source changes,
  37 of the 257 tests in it and `tests/test_review_candidates.py` fail; with them
  all pass. One existing test there now expects the new message.
- The repository gate (`nox -s gate`) passes.

## Known limits
Not changed here:

- The new refusal also hits a real second payment whose offered entry belongs to
  another row. A new review lists the row again and then accepts `a`.
- Like other refusals, it rejects the whole file. For an approved row, the
  message does not say that a new review is enough to decide the other rows.
- Two split parts that look alike are read as written. If the ledger opens an
  account spelled exactly as shown, the part goes to that account.

Fixes #342
