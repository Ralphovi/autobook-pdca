## Summary

**User impact:** if you use Autobook for two ledgers, a bank statement imported
for one is silently skipped for the other. The run reports success, but the
second ledger never gets those lines. Saving review decisions with the wrong
configuration can also record them against the other ledger's transactions.

This PR makes Autobook remember which ledger its working data belongs to, and
refuse with an explanation when a configuration names another one.

Reported in [#177](https://github.com/Ralphovi/autobook/issues/177).

## Motivation

Each user has one default place for pending statement lines and decisions,
whatever ledger a configuration names. Someone who keeps separate books, such as
private and business, or a test ledger beside the real one, can lose lines from
one of them without any sign. A clear error is better than a silent skip.

## What to look at

- **The rule:** the first successful import ties the working data to that
  ledger's Autobook-written file (the "owned file"). Imports and decisions for
  another one are then refused.
- **Try it:** make two ledgers with their own configurations, then run
  `autobook propose` with each on the same statement. The second should now exit
  with code 2 instead of reporting a skip.
- **Using two ledgers:** give each its own `XDG_DATA_HOME`, as an absolute path.
- **A trade-off to weigh:** whichever ledger imports first claims existing data.
  A mistyped or moved owned-file path is refused later, and until
  `autobook init` exists the way back is to restore the recorded path.

## Root cause

The default staging store is per user and held nothing that identified a ledger.
`propose` and `decide` opened it for any configuration, so admission's
"already seen" check and the review's rows crossed ledgers. Proposal 0005 §11.1
requires one store per owned file and exit 2 on a mismatch.

## Fix

- `staging.py`: schema version 5 adds an `owned_file` table with at most one
  row. The owned file is compared as its resolved parent directory plus the
  file name as given, stored as bytes.
- `cli.py`: `propose` checks and binds first in its single transaction, so a run
  ending in exit 2 or 3 leaves the store unbound. `decide`, `--check` included,
  only checks.
- `config.py`: a NUL in `[ledger] main` or `owned` is a `ConfigError`.
- Architecture chapter 5 and the threat model are updated. Existing tests that
  pin schema version 4 move to 5.

Behaviour changes to note:

- An older Autobook refuses a store upgraded to version 5.
- When the owned path cannot be written in the file system's encoding (a
  non-ASCII name in an ASCII locale), `propose` used to succeed and now exits 2.

Known limits, until `autobook init` (#38) binds by UUID:

- A store that already mixes two ledgers is not detected.
- A mistyped `owned` value is bound without a warning, and correcting it is then
  refused. There is no command to rebind.
- Two stores used for one owned file are not detected.
- An owned path that is itself a symbolic link is known by the link's own path
  (#110).
- `decide` on a store not yet bound checks nothing, and `review-file` lists
  whichever store `XDG_DATA_HOME` selects.
- A refused `propose` still upgrades an unbound version 4 store to version 5,
  without adding rows or binding it.

## Verification

- **Claim:** a second owned file is refused by `propose`, with no result printed
  and the rows unchanged.
  - **Checked:** `src/autobook/cli.py:442`, `src/autobook/staging.py:684-701`.
  - **Test:** `tests/test_store_binding.py:113`; message without paths, `:125`.
- **Claim:** `decide` refuses too and leaves the store file byte-identical.
  - **Checked:** `src/autobook/cli.py:569`.
  - **Test:** `tests/test_store_binding.py:378`.
- **Claim:** another spelling of the same owned file is not a mismatch.
  - **Checked:** `src/autobook/staging.py:1242-1251`.
  - **Test:** `tests/test_store_binding.py:183`, `:208`.
- **Claim:** an existing version 4 store keeps its rows and is bound by the first
  `propose`; `decide` neither binds nor upgrades an older store.
  - **Checked:** `src/autobook/staging.py:627-629`.
  - **Test:** `tests/test_store_binding.py:275`, `:417`.
- **Claim:** every committing `propose` binds, and a failing one does not.
  - **Test:** `tests/test_store_binding.py:292`, `:302`, `:311`, `:321`.
- **Claim:** an unwritable or invalid path ends in a clean exit 2.
  - **Checked:** `src/autobook/staging.py:1248-1251`,
    `src/autobook/config.py:140`.
  - **Test:** `tests/test_store_binding.py:223`, `:258`, `:398`.
- **Red to green:** with the source changes reverted,
  `tests/test_store_binding.py` has 25 failures and 7 passing guard cases; with
  them, all 32 pass. `nox -s gate` passes. Python 3.11 and 3.12 and the live
  paperless tests were not run.

Fixes #177
