## Summary
**User impact:** When a statement file is refused, Autobook still scans it so it can
flag problems for review. A refused file holding statements from two different card
issuers could be flagged against the wrong card, and a real balance conflict on the
second card went unflagged. A refused file with many accounts and balances could also
take seconds to scan, during which the ledger store stays locked for everyone else.

This PR makes each card in a refused file take the issuer of its own part of the file,
and makes the scan's cost grow in proportion to the file's size on every supported
Python version (3.11 to 3.14).

Reported in [#171](https://github.com/Ralphovi/autobook/issues/171).

## What to look at
Everything is inside the refused-file scan, in `statement_source.py`. Admission is not
edited, and the scan's result type is unchanged.

To try it, refuse a file made of two complete OFX bodies with the same card number and
different issuers. Before, the scan showed one card under the first issuer. Now it
shows both, each under its own. For the cost, refuse a file with 1,000 accounts and
1,000 closing balances in one statement on Python 3.13: balance hashes drop from
1,001,000 to 1,000.

## Root cause
The issuer was captured once per file, from the first sign-on, and applied to every
statement, so a later body's card was scanned under the first issuer and could merge
into its entry. Each account became its own scan entry, and every entry carried the
same closing-balance tuple. On Python 3.13 and earlier a tuple's hash is not cached,
so each entry re-hashed all the balances: accounts × balances.

## Fix
- **Issuer per body.** Each top-level element is a body with its own sign-on, tracked
  against every open element, so depth pruning cannot lose it and a nested `OFX` is
  not a body (`src/autobook/pipeline/statement_source.py:673-683`, `:873-904`,
  `:917-927`). `ORG` and `FID` are read before the level-hiding early return in
  `leaf()` (`:937-944`). A body without a sign-on gives `(None, None)`. Runs of one
  issuer are stored once, and `scanned()` re-reads an entry only where a card's issuer
  changes (`:1228-1316`, `_read_as` `:1495-1505`).
- **Linear scan.** A statement's balances are read once per entry read and given a
  number (a hash of their packed bytes, with exact collision handling), so an account
  is de-duplicated in O(1) without re-hashing the balances (`:1256-1285`). Numbering
  by bytes also resists amounts that hash alike as integers.
- **Three more super-linear paths in the same scan**:
  - a statement let go of past the depth limit is re-reported for its first marker
    only (`:821-834`);
  - currencies and issuers longer than 32 characters are kept as one string per parse,
    so equal ones compare in one step (`_text`, `:907-915`);
  - balances that hash alike are no longer compared pairwise.
- Nothing is capped or dropped: every account, closing balance and marker reported
  before is still reported.
- The threat model is updated for issuer provenance and scan cost
  (`.oss-scanner/threat_model.md:137-140`, `:172-181`).

Known limit, unchanged from before: a missing `</FI>` in the first body makes the
parser nest later bodies inside it. That is parser-level attribution of malformed
files, left to #172.

## Verification
- **Claim:** each card in a refused file gets the issuer of its own body, so its
  correction and balance-conflict holds name that card and no other.
- **Checked:** `src/autobook/pipeline/statement_source.py:873-927`, `:937-944`,
  `:1228-1316` on `main`. `src/autobook/pipeline/admission.py` is untouched: the
  second body's entry now maps to its configured source, and the existing per-closing
  loop raises the conflict. The existing "an FI inside the statement establishes
  nothing" case stays green (`tests/test_admission.py:748-757`).
- **Test:** `tests/test_admission.py`
  `test_each_body_of_a_refused_file_holds_its_card_under_its_own_issuer`. It fails
  pre-fix (the hold names the first issuer and there is no `balance_conflict`) and
  passes post-fix. Also in `tests/test_ofx.py`:
  `test_each_body_reads_its_cards_under_its_own_sign_on`,
  `test_an_ofx_below_the_top_level_is_no_body`,
  `test_a_later_body_reads_its_issuer_where_its_sign_on_is_let_go_of`.

- **Claim:** the scan does work linear in accounts + balances on every supported
  interpreter, without dropping anything.
- **Checked:** `src/autobook/pipeline/statement_source.py:1256-1285` (`number_of`,
  `add`). A scratch differential fuzz of about 40,000 multi-body junk files showed
  identical results to the previous parser for single-body files and for entries
  with issuers stripped. Peak memory per file size is unchanged on the existing
  memory tests, and the worst shape is the same as before (6.4×, bound 8×).
- **Test:** `tests/test_ofx.py`
  `test_the_scan_reads_a_closing_balance_once_however_many_accounts_share_it` runs
  the scan in a Python ≤ 3.13 subprocess on the 1,000 × 1,000 file and counts
  `EodBalance.__hash__` and `__eq__` calls, each at most 4·(A+B). Unfixed it makes
  1,001,000 hash calls. Counts, not timings, are asserted. Guards:
  `test_closing_balances_that_hash_alike_are_not_compared_with_one_another`,
  `test_a_statement_let_go_of_is_reported_again_for_its_first_marker_only`,
  `test_a_long_currency_read_again_is_one_string`,
  `test_closing_balances_whose_numbers_are_alike_are_still_told_apart`, and three
  memory-bound cases (`SCAN_FILES`).

- **Suite:** `nox -s test-3.14`, `test-3.13` and `test-3.12` pass in full (2,923
  each); `fmt`, `lint`, `types`, `typos` and `docs` pass. `test-3.11` has one failure,
  `tests/ledger/test_export.py::test_with_standard_error_closed_what_a_plugin_writes_stays_off_standard_output[exported]`,
  which fails identically on the unpatched base.

Fixes #171
