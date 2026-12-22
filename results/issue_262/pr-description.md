## Summary

**User impact:** A ledger that reaches one file under two names, for example through a shortcut to a file that is also picked up by a wildcard include, has that file's transactions counted twice, with no warning. In less common setups, loading a ledger could also run a plugin placed in a shared folder, or open a hardware device, and the chart of accounts and transaction notes could end up in logs or error traces.

This PR makes loading refuse the unsafe layouts, checks the file Autobook may write to more strictly, and keeps ledger contents out of that debug output.

Reported in [#262](https://github.com/Ralphovi/autobook/issues/262).

## Motivation

Autobook decides how to book new transactions from what it loads out of the ledger. A file counted twice, or a verdict about the wrong file, undermines that. A ledger in a folder that other people can write to should not be able to supply code just because the main file is opened through a shortcut there.

## What to look at

The change is in how the ledger is loaded (`src/autobook/book/reader.py`), with tests and threat-model text.

**Two layouts that loaded before are now refused:**

- One file reached under two names (symlink or hard link) by the includes. To fix such a ledger, keep only one of the names.
- A main file that sets `insert_pythonpath` and is opened through a symlink from a different directory. To fix it, open the file in the directory that really holds it.

To reproduce the double counting: create `books/a.beancount` with one transaction, add a symlink `books/b.beancount` pointing to it, and include `books/*.beancount` from the main file. Before, the transaction appears twice. Now loading fails and names both files.

## Root cause

Loaded files were told apart by path only, and the plugin import directory follows the main file's path as named, not where the file lives. Non-regular files were checked only after opening, the owned-file check looked up the same path several times, and two private fields were left in the default `repr`.

## Fix

- A second name for an already-read file is refused. If either name no longer points to that file, a save changed the tree during the read, so the load is retried instead.
- `insert_pythonpath` is refused in a main file named through a symlink whose directory is not the file's real one. A symlinked *directory* is fine.
- Include files are checked with `stat` before opening. The check on the opened file stays in place.
- The owned-file check opens the file once without following a final symlink, and judges that opened file.
- The chart of accounts and corpus are left out of the `repr` of a loaded ledger.
- The reader's docstring and both threat models describe the new refusals.

Known limits:

- A main file *hard-linked* into a shared directory can still use `insert_pythonpath`, because that directory does hold the file.
- A file swapped for a device between the `stat` and the open would still be opened, then refused.
- The owned-file check still resolves the parent directory by path after opening the file. Repointing a parent symlink at that moment can wrongly refuse the file.

## Verification

Line numbers are in this branch.

| Claim | Checked in `src/autobook/book/reader.py` | Test in `tests/ledger/test_reader.py` |
|---|---|---|
| Symlink and hard-link aliases are refused | `:449-458` | `:667` |
| A save during the load is retried, not reported as an alias | `:451-457`, `:492-498` | `:688`, `:962` |
| The main file matched by its own pattern still loads | `:447` | `:737` |
| No plugin path through a symlinked main file; symlinked directories still work | `:466-481` | `:754`, `:782` |
| Devices are refused unopened | `:501-509` | `:796` |
| A symlink or other file swapped in during the owned-file check is refused | `:656-686` | `:818`, `:938` |
| The main file is never accepted as the owned file, including after saves | `:689-704` | `:879`, `:917` |
| `repr` shows neither accounts nor memos | `:225-226` | `:849` |

With the changes to `reader.py` reverted, 10 of the 68 reader tests fail. Seven of those show the five problems above. The other three cover related owned-file cases, where the old code also refused or never reached the step the test exercises. With the change, all 68 pass, and the full `nox -s gate` is green.

Fixes #262
