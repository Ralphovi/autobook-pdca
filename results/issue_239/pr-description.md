## Summary

**User impact:** Autobook cannot yet see what is already in your ledger when it
handles a bank statement, so it has no way to recognise a payment you have
already recorded and could end up booking it a second time.

This PR lets the ledger reader report the entries that could match a statement
line. It is the groundwork only: nothing uses the report yet, so no command
behaves differently, and nothing is written to the ledger.

Reported in [#239](https://github.com/Ralphovi/autobook/issues/239).

## What to look at

- **A new contract, `existing`, version 1.** The caller asks about accounts,
  amounts and date ranges. The answer lists the Autobook IDs in the ledger, the
  entries that match each search, and Autobook's own movements in each screen
  window. It never picks between matches. Since it is a contract, its shape is
  the part that most deserves a close look; it is described in architecture
  chapter 5, §5.1.
- **Every transaction counts, whatever its flag,** including ones your ledger
  plugins add. Only the entries Beancount creates for `pad` are left out.
- **Some requests are refused rather than answered inexactly:** when an entry
  to be returned has a cost Beancount never booked (possible only from a
  plugin), or when a needed sum does not fit 100 digits.
- **To try it:** `pytest tests/ledger/test_existing.py` builds small synthetic
  ledgers and queries them through the reader.

**Merge order:** this branch also carries the commit of #241
(dc9409bd49ed2b92320b0fb42e7ead89776410ea). Merge #241 first; until then its
changes can show up in this diff.

**Known limits, left for a follow-up:**

- In extreme cases the sum depends on posting order. Very large postings of the
  same size that cancel out are added in input order, so one ordering can refuse
  a request that another ordering answers, even though the net is a single cent.
  It refuses; it does not round.
- Chapter 5 and the summing function's docstring say that numbers which cancel
  out add nothing at any exponent. That is too broad: only numbers of the same
  magnitude are cancelled first.
- No test pins the largest-first order in which the magnitudes are added.
- A plugin entry with an empty currency loads cleanly, but a request that
  returns it is refused.

## Root cause

This is a missing capability rather than a defect. Only the ledger package may
import `beancount`, and the reader emitted the chart of accounts and the corpus
but nothing a matcher could search.

## Fix

- `contracts.py`: the typed request, the `existing` dataclasses, and
  `parse_existing` / `serialise_existing`. Request accounts and currencies are
  checked strictly; accounts and currencies carried from loaded entries only
  need to be non-empty text. Parsing also rejects a filled document that lists
  load errors.
- `book/reader.py`: `Reading.existing(request)` builds the answer from the load
  `read()` already did. Net movements are exact decimals, summed in a fixed
  100-digit context that raises instead of rounding.
- `book/identity.py`: a missing flag or narration is encoded as null. Encodings
  of entries that have both are unchanged.
- Chapter 5 and the threat model describe the new contract, including that it
  carries payee and narration to the pipeline, in process.

Not included: settlement evidence and the trade-evidence flag (#240), bookmarks
(#238), any pipeline use (#36), and `autobook export --contract existing`.

## Verification

Line numbers are those of this branch.

| Claim | Where to check | Tests in `tests/ledger/test_existing.py` |
|---|---|---|
| Hand-written and Autobook entries are both candidates | `src/autobook/book/reader.py:864-894` | `:144`, `:182`, `:265`, `:279` |
| Any flag and plugin entries are listed; `pad` entries are not | `src/autobook/book/reader.py:789-803` | `:297`, `:318`, `:429`, `:464` |
| Sums are exact or refused, whatever the caller's decimal context | `src/autobook/book/reader.py:839-861` | `:635`, `:673`, `:702`, `:747`, `:770` |
| Screen lists Autobook's movements by sign and window | `src/autobook/book/reader.py:895-917` | `:836`, `:870` |
| One load, and no contract from a load with errors | `src/autobook/book/reader.py:220-265` | `:904`, `:1061` |
| Only transactions are listed and counted | `src/autobook/book/reader.py:789-803` | `:917` |
| An unbooked cost refuses only a request that would carry it | `src/autobook/book/reader.py:935-962` | `:601`, `:610` |
| The document round-trips and bad documents are rejected | `src/autobook/contracts.py:905`, `:1040` | `:948`, `:997`, `:1010`, `:1042` |

- The new tests fail without the production changes (86 of 86, because the API
  is absent) and pass with them (86 of 86).
- `nox -s gate` passes: format, lint, types, tests, licences, spelling and docs.

Fixes #239
