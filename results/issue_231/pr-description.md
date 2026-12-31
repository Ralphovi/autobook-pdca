## Summary

**User impact:** With a very long account name, `autobook review-file` could write a review file that `autobook decide` then refused, although you had not touched it. Nothing in that review could be decided until you removed a stray `…` from the file by hand.

This PR adds the `…` only where a description was really cut short.

Reported in [#231](https://github.com/Ralphovi/autobook/issues/231).

## Motivation

A review file exists to be saved and read back, so a file the program writes itself must not be refused. It takes an account name of about four thousand bytes to hit this, which is rare, but the whole review is blocked when it happens. The review-file specification already says that only a description is cut.

## What to look at

- The change in behaviour is one condition in the function that shortens long lines: a line with no description is left alone, however long it is.
- To try it: open an account with a name of 4200 characters in the ledger, let a rule propose a split with one part to it, run `autobook review-file`, then run `autobook decide` on the unchanged file. Before this PR `decide` exits 5. With it, `decide` exits 0.
- Long descriptions are still cut and still end in `…`.

## Root cause

`_fitted()` appended `…` to any line over 4096 bytes, including one with no description to cut. A posting line never has a description, so the mark became a sixth column, and the parser takes exactly five.

## Fix

- `src/autobook/pipeline/review_file.py`: `_fitted()` returns the line without trailing white space, and without `…`, when the description is empty or white space only. This covers posting, row and candidate lines. The parser is unchanged.
- Review-file specification: adds case C347 and withdraws open question 37. The candidate-line parts of C347 are marked *(renderer)*, because `review-file` shows no candidate line yet (#299).
- Architecture chapter 5 and the threat model: updated to match.

Open questions 39 and 40 still describe other cases where `decide` refuses an unchanged file. This PR does not change them.

## Verification

Paths and lines are on this branch.

- **Claim:** nothing is marked as cut on a line without a description.
  **Checked:** `src/autobook/pipeline/review_file.py:654-667`; the parser's five-column check at `src/autobook/pipeline/review_parser.py:321-322`.
- **Claim:** a proposed split to a 4200-character account is read back, and approved with its parts when the row is marked `a`.
  **Test:** `tests/test_decide.py:1637`, through `review-file` and `decide`. It also checks that a description with no room left still shows as `…`.
- **Claim:** a candidate's posting line is written the same way and parses.
  **Test:** `tests/test_decide.py:1672`, through the renderer and the parser.
- **Claim:** row and candidate lines with an empty or blank description end with their account.
  **Test:** `tests/test_decide.py:1697`, three kinds of blank.
- **Red and green:** the five new test cases fail without the change to `review_file.py` and pass with it.
- **Claim:** a review over the size limits is still refused.
  **Checked:** `src/autobook/pipeline/review_file.py:769-774`, unchanged. An over-long line was also tried by hand: exit 2, nothing recorded.
- **Claim:** long descriptions are cut as before.
  **Test:** `tests/test_decide.py:1611`.
- `nox -s gate` passes (4179 tests).

Fixes #231
