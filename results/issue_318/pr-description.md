## Summary
**User impact:** a transfer between two of your own accounts that you reconciled
long ago can still hold up a new line on the other account, which is queued with
"transfer amounts disagree". Separately, a line dated at the very start or end of
the calendar stops the whole matching run with an error. No command behaves
differently yet: these are checks that the import and booking steps will call.

This PR lets the check skip an entry that the account's reconciliation bookmark
already covers, and keeps the date window inside the calendar.

Reported in [#318](https://github.com/Ralphovi/autobook/issues/318). Also fixes
#316.

## Motivation
"A transfer is booked once" is a hard rule of the project. The check that guards
it should be right before the import step starts calling it. The `apply-in`
specification leaves reconciled entries out, so without this change the import
and booking steps would disagree.

## What to look at
The crux is when an older entry may be skipped. It must be dated on or before
the bookmark of the account being searched, must not be listed as still in
transit, and the reconciled period must still add up. If any of that cannot be
shown, the entry counts, because a wrongly skipped entry can book money twice
while a wrongly counted one only queues a line.

To try it, run `pytest tests/test_transfer_screen.py tests/test_match_existing.py`;
all the data is synthetic.

**Known limits.** The period check compares balances, so it misses changes that
leave the balance as it was, and can then skip an entry it should have counted:

- amounts in the period that cancel out;
- a `pad` in the period that shrinks to make up for an added entry;
- an entry in transit moved past the bookmark while another of the same amount
  is added.

This follows the rule as specified. The rule should be tightened for the last two
before bookmarks are written (#274) or the booking step uses it (#38).

## Root cause
The transfer screen never read the bookmark, and the ledger contract did not say
when a screened entry is dated or what the ledger holds for a bookmarked period.
The exact-match search built its five-day window without the calendar clamp that
the pairing and the screen already use (#316).

## Fix
- **Rule:** `screen_creates` applies the bookmark of the searched account and
  currency. It takes a new required argument, `unapplied`, from the new
  `Store.first_unapplied`, so a caller cannot leave that fact out unnoticed.
- **Facts:** the reader reports the date of each screened entry and, per
  bookmark, the ledger balance and what each entry in transit moves. A value it
  cannot give exactly in cents is reported as missing.
- **Contract (version 3 to 4):** it refuses a screen result or in-transit facts
  that the listed entries contradict, since a wrong date, hash or direction
  could hide a transfer. The ledger balance and some other facts remain the
  reader's word; the threat model lists them.
- **Calendar:** `_in_window` uses the existing `_window` helper.
- **Docs:** architecture chapter 5 and the threat model.

A caller should read `first_unapplied` only after the lines it is screening have
been staged.

## Verification
Line numbers are those with this change applied to `main`.

| Claim | Code | Test |
|---|---|---|
| A reconciled entry is no finding | `src/autobook/pipeline/correlator.py:271`, `:641` | `tests/test_transfer_screen.py:771` |
| Without a bookmark that covers it, or with a fact missing, it counts | `src/autobook/pipeline/correlator.py:271` | `tests/test_transfer_screen.py:806`, `:844`, `:877` |
| A destination account is judged by its own bookmark | `src/autobook/pipeline/correlator.py:551` | `tests/test_transfer_screen.py:888` |
| An unverified claim stays a hard hold whatever the date | `src/autobook/pipeline/correlator.py:641` | `tests/test_transfer_screen.py:906` |
| The staging fact cannot be omitted | `src/autobook/staging.py:883` | `tests/test_transfer_screen.py:917`, `:933` |
| The reader dates entries and reports the period | `src/autobook/book/reader.py:1267`, `:1322` | `tests/test_transfer_screen.py:948` |
| Contradicting documents are refused | `src/autobook/contracts.py:585`, `:848` | `tests/test_transfer_screen.py:994`, `:1030` |
| Lines at either end of the calendar are searched | `src/autobook/pipeline/correlator.py:223` | `tests/test_match_existing.py:1291` |

With only the production code reverted, 71 of the 417 tests in the changed test
files fail, and all 417 pass with it. Many of the 71 fail only because the
contract gained fields; the two defects themselves show in the reconciled-entry,
destination-account and calendar cases. The full `nox -s gate` run is green
(`live_paperless` tests are deselected there).

Fixes #316

Fixes #318
