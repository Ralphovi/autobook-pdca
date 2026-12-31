## Summary
**User impact:** money you move between two of your own accounts can be booked
twice when one side is already in your books and the other statement shows a
different amount, for example because of a fee. No command behaves differently
yet: this adds the check that the import and booking steps will call.

This PR adds that check: a line that would be booked, and that may be the other
side of a transfer Autobook already booked, is queued for you instead.

Reported in [#298](https://github.com/Ralphovi/autobook/issues/298). Refs #7.

## Motivation
"A transfer is booked once" is a hard rule of the project. The existing ledger
search looks for the same amount, and the transfer pairing only relates two
lines that are both still unbooked. Neither catches a first side that is already
booked at another amount.

## What to look at
The crux is what counts as a possible first side: an entry Autobook created that
moves one of your accounts the same way, in the same currency, within five days,
at any amount. Two things clear it:

- it was booked from a line of that same account, so it cannot be the other
  side; or
- a line of that account is already confirmed to be that entry, and the entry
  has not changed since.

To try it, run `pytest tests/test_transfer_screen.py`; all its data is
synthetic.

The check deliberately errs towards asking. A second transfer or cash withdrawal
within five days to an account of yours that has no statements to import is
always queued, because nothing can ever confirm the first one.

Known limits:

- Nothing calls the screen yet (#232 at proposal time, #38 at apply).
- It does not read the account's bookmark, so an already reconciled entry still
  queues a row. The draft `apply-in` specification leaves such entries out
  (`docs/design/specs/apply-in/v1.md:703`). The two have to be reconciled before
  the screen is called.
- It does not leave out a row's own already written entry, which proposal 0005
  §18.1 asks for. #38 needs that before it can reuse the screen after writing.
- A hard hold is only marked here. Refusing an approval over it is #299 and #38.
  An edit that moves the entry out of the five days, or removes its
  `autobook-id`, releases the hold (#302, #38).
- Until #38 records the fingerprint of an applied entry, no claim can clear a
  finding.
- A first side that was booked as something other than a transfer (as income,
  say) from the other account's own line is not found for that account.

## Root cause
No step compared a row about to be created with booked entries regardless of
amount. The ledger contract could already answer such a request, but nothing in
the pipeline asked for it.

## Fix
- **Screen:** `screen_windows` says what to ask the ledger reader, and
  `screen_creates` evaluates the answer for the rows the pairing left
  create-eligible. It searches the source account and every other asset or
  liability account the row moves, including ones with no statements.
- **Result:** each screened row carries what was found per account, empty
  results included. A finding queues it as "transfer amounts disagree", or as
  "the entry is claimed by an unverified row" with the hold marked.
- **Staging:** a new read, `Store.validated_claims`. There is no schema change.
- **Pairing:** unchanged, including its reservations.
- **Docs:** architecture chapters 5 and 9 and the threat model describe the
  screen and its limits.

## Verification
Code is in `src/autobook/pipeline/correlator.py` unless another file is named.
Test lines are in `tests/test_transfer_screen.py`.

| Claim | Code | Test |
|---|---|---|
| A second side at another amount is queued, from the source or a leg | `:522-574`, `:583-599` | `:291`, `:313`, `:324` |
| Accounts with no statements are searched; legs are summed first | `:583-599` | `:341`, `:353`, `:366` |
| Other signs, currencies and dates, and the account's own entries, do not count | `:602-619` | `:411`, `:433`, `:444`, `:470` |
| An entry of unknown origin counts | `:602-619` | `:385` |
| Only a validated claim clears a finding | `:602-619`, `src/autobook/staging.py:868` | `:484`, `:507`, `:537` |
| An unverified claim is a hard hold and wins over a validated one | `:602-619` | `:555`, `:574`, `:593` |
| A search that was not made is an error, never "nothing found" | `:522-574` | `:626` |
| Pairing decisions and reservations stay; nothing is written | `:522-580` | `:646`, `:654`, `:675` |

The 49 cases in the new test file fail without the production change and pass
with it. Without it they fail because the new names do not exist, so that shows
the screen was missing rather than testing each rule. The full `nox -s gate` run
is green.

Fixes #298
