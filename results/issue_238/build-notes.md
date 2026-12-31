# Build notes: issue 238 / reader-existing-bookmarks

## Base

The worktree is at `3e067b0`, 45 commits past the brief's `12f1bee`. `reader.py` changed in
between, so the brief's line numbers are off. Unless marked "new file", `path:line` below is
the line **with the patch applied** on top of `3e067b0`.

## Changes

`src/autobook/contracts.py`
- `:17`, `:115`: version 3.
- `:591` `Bookmark`, `:627` `BookmarkFault`, `:641` `InvalidBookmark`, `:661` two new fields on
  `ExistingContract`, with "one bookmark per account and currency" checked on construction.
- `:864` `_position`: the file/line check `ExistingId` had inline, now shared by three classes.
- `:872` `is_identity`: public, so the reader and the contract have one definition of the
  two identity forms.
- `_integer`'s `minimum` became optional, for the signed balances.
- `:1265`, `:1279`, `:1346`: parse and serialise.

`src/autobook/book/reader.py`
- `:241`, `:347`: `Reading` keeps the configured source accounts (`repr=False`).
- `:273`: `existing` builds the bookmarks. It reuses `self.coa()` for open/close/currencies
  rather than collecting them again.
- `:1179`-`:1320`: `_bookmarks`, `_states`, `_place`, `_bookmark`, `_account_fault`,
  `_recorded`, `_signed_cents`. It is split into three checkers because of ruff's
  return-count limit (PLR0911).
- `_meta_file`/`_meta_line` also accept `data.Custom`.
- `_SHA256` is imported from `contracts`, as the brief asked. Other modules already import
  `_` names across module lines (`rule_candidates.py:63`).

Docs: ch.5 wire shape, contract row and Reader row; `.oss-scanner/threat_model.md` reader
paragraph (`:612`), as the #240 peer commit did.

No existing test needed an edit: both read `contracts.EXISTING_VERSION`.

## Choices the brief did not settle (please check these)

1. **Two top-level keys**, `bookmarks` and `invalid_bookmarks`.
2. **`reason` is a closed set** of nine short phrases, refused by `parse_existing` otherwise.
   A directive with several faults gets the first one in the order ch.5 lists them.
3. **A tie older than the bookmark is not listed.** 0005 §11.3 ties only "the latest date".
   A test pins this (`test_a_tie_before_the_bookmark_is_not_reported`). The other reading
   would be "list every self-contradicting date".
4. **`autobook-in-transit` present but empty (`""` or no value) is invalid.** Autobook leaves
   the key out when there are none. Identities are split on spaces only; repeated spaces are
   allowed, tabs, newlines and commas are not.
5. **Identities are carried as written** (order and repeats kept) and compared as a set, per
   the brief's identity definition.
6. `file`/`line` are nullable, as in `ids`, for plugin-added directives. A copy with no file
   sorts after copies that have one.
7. The bookmark's currency is checked as non-empty text, not as a currency name, the same
   as other ledger-supplied currencies in this contract.

## Things Beancount does that the reader cannot see or fix

- A metadata key written twice on a `custom` directive: from reading `new_metadata`
  (`beancount/core/data.py:519-520`), the last value wins with no error. The duplicate check
  in the grammar is for transactions only. Not tested.
- User metadata named `filename:` or `lineno:` would override the position, for the same
  reason.
- A bare `custom "autobook-reconciled"` with no values is a **load error** under the default
  plugins (`beancount.ops.pad` iterates `None`). It loads cleanly only with
  `plugin_processing_mode "raw"`, so that test and the plugin-value test run in raw mode.
  The brief's "no fixture uses something Beancount rejects" holds for them in that mode.
- There is no size bound on a balance. A hand-written number of more than 4300 digits would
  pass as whole cents and then make `existing_to_json` raise. I added no bound, since the
  brief names none.

## Refuting the test

- **(a) Genuine red?** Yes. `engine/scripts/run-verify.sh`: 93 passed with the fix; with the
  production hunks reverted, 93 of 93 failed; "C4 PASS". The version-2 refusal test fails on
  its assertion (`DID NOT RAISE ContractError`), as the brief wanted. Most others fail on the
  missing feature, which is expected for a new function. I did not mutation-test individual
  rules; they are pinned by exact expected values.
- **(b) Production path?** Yes. Every ledger test goes `reader.read` → `Reading.existing` →
  `serialise_existing`/`parse_existing`, with the real Beancount loader. No mocks.
- **(c) Fixture includes the fault?** Yes. Each bad directive is in the loaded ledger, the
  helper asserts `reading.errors == ()` first, and the test then asserts that directive's
  exact file, line and reason. The tie-break test is built so that Beancount's own order
  would pick the other copy.

## Gates

- `nox -s gate` (3.14): all sessions succeeded; 3289 passed, 15 deselected.
- `gitleaks` over `patch.diff`: no leaks.
- **Running run-verify inside the sandbox:** `sync_deps.py` tried to create a lock in the
  instance `.venv`, which is read-only to me. I ran it with `PDCA_DEPS_STAMP` pointing to a
  copy of the stamp in `$TMPDIR` and `PDCA_PIP=false`. Nothing was installed.
- **Unrelated, on Python 3.11:** `tests/ledger` gave 430 passed, 1 failed:
  `test_export.py::test_with_standard_error_closed_what_a_plugin_writes_stays_off_standard_output[exported]`.
  It also fails with my `src/` hunks reverted. It passes in the 3.14 gate. CI runs the 3.11
  matrix leg, so this may be worth an issue. I did not investigate the cause.
