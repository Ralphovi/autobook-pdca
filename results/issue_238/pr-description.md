## Summary

**User impact:** Autobook cannot yet tell how far you have reconciled an account
with your bank. Once it records that in your ledger, an entry you have already
reconciled could still be offered to you again as a match for a new statement
line. Nothing goes wrong today, because nothing writes these records yet.

This PR makes Autobook read them: for each statement account and currency it
reports the latest reconciliation it can trust, and lists every record it cannot
trust, with the reason.

Reported in [#238](https://github.com/Ralphovi/autobook/issues/238).

## Motivation

Proposal 0005 §8.2 says an entry dated on or before an account's bookmark is
already evidenced and is never a new match candidate. The matching step needs
the bookmarks from the reader to apply that rule, so reading them has to be in
place before that step ships and before anything writes the first bookmark.

## What to look at

A bookmark is a `custom "autobook-reconciled"` directive in the ledger.
Beancount accepts it even if the account does not exist, is closed or does not
allow the currency, so Autobook has to check each one itself. A doubtful record
never counts: the account falls back to an older one, or to none, so more gets
checked rather than less.

To try it, put such a directive in a synthetic ledger and ask the reader for
`existing`:

```
2026-02-28 custom "autobook-reconciled" Aktiva:Bank:Girokonto 1234.56 EUR
  autobook-ledger-balance: 1284.56 EUR
  autobook-statement: "<64 lowercase hex digits>"
```

It appears under `bookmarks`. Remove `autobook-statement` and it moves to
`invalid_bookmarks`. Nothing else in the answer changes: matching does not use
bookmarks yet.

Choices worth a second opinion:

- A disagreement between two records *older* than the chosen bookmark is not
  listed; only the latest date can tie.
- An `autobook-in-transit` key that is present but empty makes the directive
  invalid.
- Each in-transit identity must be an `AB-…` ID or a 64-digit content hash
  (§8.2). Whatever writes bookmarks later has to use these forms.

## Root cause

The `existing` contract had no place for bookmarks, and nothing in `src/` read
`custom "autobook-reconciled"` directives.

## Fix

- `contracts.py`: `existing` goes from version 2 to 3 and gains `bookmarks` and
  `invalid_bookmarks`. A version 2 document is refused.
- `book/reader.py`: collects the directives from every loaded file, validates
  each, and picks the newest valid one per account and currency. Different
  records on the latest date count for neither; identical copies count once.
- Architecture chapter 5 and the threat model describe the new section.

The request is unchanged. Writing bookmarks, narrowing searches by them and
showing invalid ones to the user are not part of this PR.

A limit the reader cannot close: if a metadata key is written twice on one
directive, Beancount loads it without an error and keeps only one value.

## Verification

Line numbers are on `main` at `3e067b0` with this change applied. All test names
are in `tests/ledger/test_existing_bookmarks.py`; its ledgers are synthetic.

| Claim | Code | Test |
|---|---|---|
| The newest valid directive per account and currency wins, across included files | `src/autobook/book/reader.py:1179` | `test_the_newest_directive_of_each_account_and_currency_is_the_bookmark` |
| Account must be a configured statement account, open that day (both ends included), and allow the currency | `src/autobook/book/reader.py:1265` | `test_an_account_that_cannot_be_bookmarked_is_reported`, `test_a_directive_dated_on_the_open_or_the_close_date_counts` |
| Malformed values, balances, checksum or identities are listed and the earlier bookmark is used | `src/autobook/book/reader.py:1228`, `:1285` | `test_a_malformed_directive_is_reported_and_the_earlier_one_counts` |
| A tie on the latest date counts for neither; copies count once | `src/autobook/book/reader.py:1203` | `test_two_different_directives_on_the_latest_date_count_for_neither`, `test_identical_directives_count_once_at_the_first_file_and_line` |
| Candidates are not filtered by bookmarks | `src/autobook/book/reader.py:273` | `test_the_bookmark_filters_no_candidate` |
| The section round-trips; version 2 is refused | `src/autobook/contracts.py:1121`, `:1346` | `test_the_document_is_version_3_and_carries_both_lists`, `test_a_version_2_document_is_refused` |

- The new module has 93 tests. All fail without the source change and pass with
  it.
- `nox -s gate` on Python 3.14: all sessions passed (3289 tests).
- On Python 3.11,
  `test_export.py::test_with_standard_error_closed_what_a_plugin_writes_stays_off_standard_output[exported]`
  failed both with and without the source change.

Fixes #238
