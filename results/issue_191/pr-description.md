## Summary

**User impact:** When Autobook learns booking rules from your history, it could
invent a creditor number that your bank statement never contained, or treat one
creditor as many different ones. It could also propose a rule for a shop name
you had booked only once, which would then cover other shops whose names start
the same way.

This PR refuses those creditor numbers, requires six bookings of the exact name
before proposing a shop rule, and corrects what the documentation promises about
who can influence a creditor number.

Reported in [#191](https://github.com/Ralphovi/autobook/issues/191).

## Motivation

A mined rule decides where money is booked, so it has to rest on an identifier
the statement really held and on enough bookings of the name it is built from.
The documentation also has to state the real limits of that trust.

## What to look at

- **Creditor numbers.** A memo such as
  `CRED+DE00ZZZ00000000001 RECHNUNG 4711` used to yield the number with
  `RECHNUNG4711` stuck to it. It now yields none and is counted as malformed.
  The same applies to characters such as `ß`, which used to turn into `SS`.
- **Shop rules.** One booking of `ZETA`, three of `ZETA MARKT` and two of
  `ZETA BACKEREI` used to produce a rule for everything starting with `ZETA`.
  They now produce none.
- **Possible upgrade surprise.** A rules file holding a German creditor number
  that is not 18 characters long is now refused **as a whole**. This can be a
  rule accepted earlier from glued text. `autobook rules accept` and
  `autobook trial mine` only report that the rules file is not valid, without
  saying which rule, so check `match.creditor_id` entries that start with `DE`.
- **Changed mining results.** Some shop rules are no longer proposed. Rows whose
  creditor number is now refused are mined by shop name instead, which can
  produce shop rules that did not appear before. Earlier backtest figures were
  measured without these changes.

## Root cause

The creditor ID was read from the upper-cased memo and checked only against the
generic SEPA shape, so Unicode case mapping and trailing untagged text could
both produce a value that passed. The six-row minimum was applied to the
pattern's whole group, not to the token that seeded the pattern.

## Fix

- `_read_creditor_id` refuses a value whose span came from any non-ASCII
  character. It maps positions character by character, because upper-casing can
  lengthen the memo.
- `is_creditor_id` requires 18 characters for `DE`. The miner, the rule engine
  and the rules-file loader share this check, and the loader's message now says
  so.
- A tier-4 seed needs `MIN_ROWS` rows of its own token. The value of `MIN_ROWS`
  and the kNN gates are unchanged.
- The trust rule itself is unchanged. The docstrings, chapter 5 and the threat
  model now describe it accurately, including that a payer who controls `EREF+`
  or untagged text can supply an ID where the bank wrote none.

Known limits, documented in chapter 5 and pinned by tests: only German IDs have
their length checked, and a too-short German ID is still accepted if the text
after it brings it to 18 characters.

## Verification

Line numbers refer to the files as changed by this PR.

| Claim | Code | Test |
|---|---|---|
| Non-ASCII values yield no ID and count as `malformed` | `src/autobook/pipeline/mining.py:190-197` | `tests/test_mining.py:743`; other non-ASCII text is harmless, `:768` |
| A German ID must have 18 characters | `src/autobook/pipeline/mining.py:212-220` | `tests/test_mining.py:782`, `:789` |
| Other countries' lengths are not checked | `src/autobook/pipeline/mining.py:220` | `tests/test_mining.py:807`, `:815` |
| The rules file refuses a 17-character German ID without quoting it | `src/autobook/pipeline/rules.py:439-443` | `tests/test_rules.py:926` |
| A shop rule needs six rows of its own name | `src/autobook/pipeline/mining.py:537-538` | `tests/test_mining.py:621` |
| The similarity gates and the own-rows-agree check still hold | `src/autobook/pipeline/mining.py:539-549` | `tests/test_mining.py:599`, `:611` |
| IDs from `EREF+` or untagged text are still read (known limit) | `src/autobook/pipeline/mining.py:166-198` | `tests/test_mining.py:723` |

- **Red to green:** with the two source files reverted, 11 of the 229 tests in
  `test_mining.py` and `test_rules.py` fail. With the fix, all 229 pass.
- **Tests for unchanged behaviour** pass both ways by design. Removing the
  similarity gate or the own-rows-agree check makes the matching new test fail.
- **Full gate:** `nox -s gate` passes.

Fixes #191
