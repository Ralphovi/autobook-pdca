# Build notes: #194, review-file parser and `autobook decide` (iteration 2)

Base: the folded base in the worktree, tip `3e494e1 pdca-integrate: issue_32`.
`base:N` is a line there. `new:N` is a line in the patched tree.

This iteration starts from iteration 1's patch (`iteration-v1/patch.diff`, applied
unchanged) and fixes the six defects the sign-off carry-forward names. It does not redo
the slice. Iteration 1's notes (`iteration-v1/build-notes.md`) still describe the rest of
the design; the points from them that are still open are repeated under *Still open*
below.

## Result

- **C4** (`engine/scripts/run-verify.sh`): PASS. Green leg: 99 passed. Red leg (every
  non-`tests/` hunk reverted): 95 of 99 failed, with no setup or collection errors.
- **Red against iteration 1's code.** The 17 new test cases also fail against iteration
  1's production code with this iteration's tests, and the 76 older cases pass there. So
  each new test binds one of the six fixes, and each fails on behaviour (see *Refuting my
  own test*).
- **Gate** (`./engine/nox.sh gate`): exit 0, all eight sessions green (*Gate run*, at
  the end).
- `ruff format`, `ruff check` (`.nox/fmt/bin/ruff`, the gate's pinned 0.14.2) and
  `mypy --strict` (`.nox/types/bin/mypy`) are clean over the tree.
- `patch.diff` is `git diff` of the worktree. `test_decide.py` here is a copy of the test
  in it.
- Nothing is committed or pushed, and there is no PR. Publish must add the DCO sign-off.
- The schema is unchanged (`user_version` 2). External dependencies: none.

## The six carry-forward items

### 1. T3: no migration before validation; `--check` and refusals leave staging byte-identical

**What was wrong.** `_decide` opened staging with `staging.open_store()`. That creates a
missing store and upgrades a version 1 store in its own committed transaction
(`staging.py base:399-424`), before the file was parsed.

**Fix.**
- `cli._decided` (`cli.py new:484`) checks the framing and the header first, with
  `review_parser.read_review_id(data)`, which is pure. Staging is not opened for a file
  refused there (exit 5 for framing, exit 3 for no header).
- It then opens staging with the new `staging.open_current()` (`staging.py new:393`).
  This opens an existing store as it is, using SQLite `mode=rw` so a store removed in
  between is not recreated. It returns None for a missing store, an empty one, or a
  version 1 store, because none of these can hold a `reviews` row: that table is version
  2 only (`staging.py base:172`). It refuses an unknown version as `open_store` does.
- With None, `decide` exits 3, "the header names no recorded review", and nothing is
  created or upgraded.
- `open_store` is unchanged, so `propose` and `review-file` still upgrade.

**Tests.**
- `test_a_version_1_store_is_left_as_it_is` (`tests/test_decide.py new:777`) covers three
  cases: no header (exit 3), invalid UTF-8 (exit 5), and a header the store cannot hold
  (exit 3). Each runs with and without `--check`. Each asserts that the store bytes are
  identical and that `user_version` is still 1.
- `test_decide_creates_no_store` (`new:809`) checks that no directory or file appears.

**Alternative ruled out.** I considered adding a flag to `open_store` (`create=False,
upgrade=False`). It is the same size, about 15 changed lines inside `open_store` against
the 40-line separate function. But it would put two contracts in one function, which
`propose` and `review-file` would then have to keep passing correctly. The separate
function leaves their path untouched.

### 2. C5a: an older review must not re-assert a match a later decision ended (G2)

**What was wrong.** The decide table gave the outcome `chosen` for a `match` on a
`rejected` row, so an older review restored `approved`. The spec's G2 (`v1.md
base:1011-1022`) says a `match` that re-asserts the review's held match is accepted only
while the row is still `approved` and holds that entry with the held `match_source`.

**Fix.**
- The parser marks such a decision `Decision.reasserts`. That is a `match` decoded from
  a held match, or `m` on the line `held_match` names with `chosen` or `rebound`
  (`review_parser.py new:797`, and `new:852` for an omitted row with a held match).
- `decide._plan` calls `_check_reasserted` (`decide.py new:500`, called at `new:530`)
  for every such decision whose outcome records something. The outcomes `noop` and
  `kept_orphan` record nothing (`_RECORDS_NOTHING`, `decide.py new:73`); G2 judges "only
  an outcome that records".
- The check refuses with exit 5 unless the row has `status = approved`, its
  `matched_entry` is the decision's entry, and its `match_source` is the held one.

**Test.** `test_an_older_review_never_reasserts_a_match_a_later_decision_ended`
(`new:1272`). Saved as written while the row holds the match, the file is accepted and
records nothing. Then the row is changed to each of: rejected; rejected with the claim
cleared; withdrawn to pending; approved but with another `match_source`. In each case
`record` raises "no longer holds the match", and staging is byte-identical.

**Reach.** This is reachable only through `decide.record()` with typed decisions. The
CLI still refuses every candidate line (exit 5) until correlation exists.

### 3. C5b: `a` with an edited destination is a create to it, never a confirm of the old match

**What was wrong.** `_decoded` read `a` on a row whose `held_match` is a `search` line as
`confirm`, whatever the account column said. So the edit was dropped, and a closed typed
account was never checked against L1 (`_checked_create` runs for creates only).

**Fix.** `_decoded` takes `typed_over` (`review_parser.py new:723`). `a` decodes to
`confirm` only when the account column is untouched. Otherwise it is a `create` to the
typed account, as C129 says ("decide records the `a` as usual … an approved create to
`Ausgaben:Haushalt` … its `search` match cleared and released"). Being a create, it now
goes through L1 (`_checked_create`), so a closed account exits 5. Where the edit changes
the searches, the existing R3 path (`typed_over` outcome, row stays `pending`) still
applies; it already covered both `create` and `confirm`.

**Test.** `test_a_on_an_account_typed_over_creates_to_it_and_confirms_no_match`
(`new:1217`). The same file decodes as a confirm when untouched. Typed over to an open
expense account, it is a `create` with no match and the approval `create`, and it records
`approved`, `approved_account` = the typed account, the `search` match cleared, and
`human_correction` `{proposed, saved}`. Typed over to `Expenses:Closed`, it raises "not
open on the row's date".

### 4. T2: `.oss-scanner/threat_model.md` describes the built parser and `decide`

Changes:
- `:54-66` (base `:50-60`): `decide` writes the decision columns of `proposals`; it opens
  the store as it is; a `decide` call is one `BEGIN IMMEDIATE` transaction.
- `:407-410` and `:422-449` (base `:402-420`): the Review file bullet says reading back is
  built, and describes:
  - the renderer's description elision and size refusal;
  - the parser's framing limits, UTF-8 without BOM, LF only, and refusal of
    control/format/bidi characters;
  - matching by ID, byte-exact accounts, and the untouched column being the staged
    account;
  - exit 3 and exit 5, framing checked before staging is opened, and the one
    transaction;
  - what is not built: the version gate, ledger-side claim checks, the journal refusal,
    and the hand-back privacy check.
- `:910-914` (base `:880-883`): the *Known gaps* open item is narrowed to the adapter
  boundary, with a pointer to the built parser tests. This matches the ch.14 edit.

I left the design-level *What must hold* bullets alone (writer lock, version gate at
`decide`). They describe the design, not what is built, and the Review file bullet now
says which parts are not built.

### 5. A long name or memo must not make `review-file` write a file its own parser refuses

**What was wrong.** The renderer echoed the description unbounded, and `decide` refuses
a line over 8192 bytes.

**Fix**, all in the renderer, which is the only writer of echoed text:
- The limits now live in `review_file.py` (`new:73-75`, `MAX_FILE_BYTES`,
  `MAX_LINE_BYTES`). The parser imports them (`review_parser.py new:34`) and still
  exports them, so the two sides cannot drift.
- `_layout` builds each line through `_fitted` (`review_file.py new:631`). It cuts the
  description short with `…` where the line would be longer than `_WRITTEN_LINE_BYTES`,
  which is half the parser's line limit. The cut is on a UTF-8 character boundary. The
  ellipsis always follows the two column-separating spaces, so it can never join the
  account column.
- `write_review_file` raises the new `ReviewTooLargeError` (`new:749`, class `new:801`)
  when the text would still exceed either limit. That happens with many rows over 4 MiB,
  or with columns too long by themselves. `review-file` maps that error to exit 2, with
  nothing recorded and no row quoted (`cli.py new:432`), because the error is raised
  inside its transaction before `record_review`.

**Why half the limit, not the limit itself.** My first version elided to exactly 8192
bytes. The round-trip test then failed: `_edit` in the test rejoins the columns with two
spaces, which added one byte, and the edited line went over the limit. That is a real
user case: typing a longer account over a near-limit line would be refused. Half the limit
leaves 4 KiB for edits. The description is display-only (the parser never reads it), so
a shorter description costs nothing.

**Alternative ruled out.** The parser could count only the columns before the
description toward the line limit. That is about 10 lines in `_decode`. But a single
4 MiB line would then pass the framing check, so the per-line bound the abuse cases rely
on would be gone, and the renderer would still write files near the file-size limit.
Fixing the writer removes the cause and keeps the parser's limits uniform.

**Tests.**
- `test_a_long_description_round_trips` (`new:1487`) uses ASCII, two-byte and
  three-byte names. Every line is at most 4096 bytes, `…` is present, the file saved
  unchanged is accepted, and `a` records the row.
- `test_a_review_too_large_to_read_back_is_not_written` (`new:1504`) uses 1100 rows,
  about 4.5 MB. It expects exit 2, no standard output, "nothing was recorded", and a
  byte-identical store.

**For the human.** This changes #32's renderer in two places: descriptions over about
4 KiB are cut, and a new exit-2 refusal exists for oversized queues. Both are documented
in ch.5 *Layout*/*Echoed text* (`05-building-block-view.md new:1334-1335`) and
*Framing and encoding* (`new:1385-1390`).

### 6. An untouched account column records the staged account

**What was wrong.** `_typed` returned `_parsed(column)`, the displayed text read back.
The renderer shows whitespace and Cc/Cf characters as U+FFFD (`review_file.py
base:438-445`), so an untouched column could name another account.

**Fix.** `_typed` (`review_parser.py new:434`) takes the staged account. Where the column
equals what the renderer shows for it, `_typed` returns the staged account with
`typed_over=False`. Only a typed-over column is parsed, and it must then be in the chart
byte for byte. The split posting path uses the same function.

**Test.** `test_an_untouched_account_column_records_the_staged_account` (`new:895`). A
plain row and a split each propose `Expenses:Zero​Width`, shown as
`Expenses:Zero�Width`, with both accounts in the chart. Marked `a` and untouched,
both record the staged account, with `human_correction` NULL.

**Limit.** No Beancount ledger can open such account names (its account grammar allows
neither Cf characters nor U+FFFD). So this is tested with a typed chart passed to the
parser and `record`, not through the CLI's real ledger load.

## Not ruled at sign-off: flagged, not resolved

1. **`v1.md:684-686`, the sentence iteration 1 added**, still reads: "So is `a` on a row
   for which the review record holds no `shown` … recorded as usual." I kept it and the
   matching code (`searches_changed` requires `shown`), as the carry-forward asks.
   Removing it would make every typed-over transfer on a review written from staging
   stay `pending` for good (iteration 1's notes, item 3). The human should ratify or
   reject it.
2. **Rebind and `human_correction`.** The spec's R4 records a rebind's former match in
   `human_correction`. Brief A4 says the column is NULL unless the destination changed.
   The code still follows R4 (`decide.py` `rebind` / `rebind_unverified`). A correction
   is the `proposed`/`saved` keys, so #179 should test for `saved`, not `IS NOT NULL`.
   Reachable only through `record()` today.

## Deferred to §10 at sign-off: not touched

- Trade-line detection via `clearing_accounts` (`decide._staged`).
- kNN double-count of corrected rows (`staging.Store.corrected` returns approved and
  applied rows).

## Other changes this iteration

- **A5 abuse cases now assert their reason.** The adversary found that
  `test_the_parsers_abuse_cases_abort_and_record_nothing` checked only "exit 5 and a line
  number", so "a no-break space" really exercised "malformed ID".
  - `ABUSES` (`tests/test_decide.py new:1421`) maps each case to the reason it must
    produce.
  - The no-break-space case is split in two: between columns, which gives "malformed
    ID", and inside an account, which gives "no such account in the ledger".
  - With this, ch.14's claim (`14-threat-model.md` patched `:154-157`) is precise.
- **mypy fix in `cli._review_file`.** The `isinstance` change needed a rebinding-free
  form (`refusal = …`) to satisfy strict mode and PLR0911.

## Still open (from iteration 1, unchanged)

- The approved set (R3) and "unrelated" (R5) are not persisted. `reviews.baselines`
  could hold them. `decide` exits 5 on any candidate line, so nothing is lost today, but
  the slice that produces candidates must persist them before it removes that guard.
- Conformance is partial: A1 to A5 and the six carry-forward items, not every C-case.
- Ledger-side checks are not built (G1, G2's identity, predicate and fingerprint, and
  orphan detection). `StagedRow.orphaned` is never set by `load_facts`.
- `corrected_rows` yields approved and applied rows only, and no splits.
- PR body items: the version tuple is skipped (`# deferred: #46`); S2 must add the
  trade-group extension; AGENTS.md grants `decide` the writer exception.

## Writes outside my roots

- `engine/scripts/run-verify.sh` and pytest's default `tmp_path` write under `/tmp`
  (`mktemp`, `/tmp/pytest-of-eddie`). Both are the harness and the test runner, not mine.
- For the iteration-1 comparison I ran pytest directly, wrapped in `timeout 600` with
  `PYTHONDONTWRITEBYTECODE=1` and the same flags `run-verify.sh` uses. The project runner
  cannot run tests against a different production tree.
- The gate log is in the worktree's `.nox/gate-194.log`, an ignored directory.

## Refuting my own test

**(a) Genuine red? Yes.**
- The C4 red leg reverts every production hunk: 95 of 99 fail.
- That alone would not prove the six fixes, because most tests fail simply when
  `decide` is absent. So I also ran this iteration's tests against **iteration 1's
  production code**: I reverted the tree's production hunks and applied
  `iteration-v1/patch.diff`'s production hunks in their place. All 17 new cases failed,
  and the 76 older ones passed. The failure reasons were the defects themselves:

| Test | Fails on iteration 1 with |
|---|---|
| v1 store, all 6 cases | store bytes changed (migrated), e.g. `(5, False) != (5, True)` |
| creates no store | the `elsewhere` directory exists |
| untouched column | destination `('Expenses', 'Zero�Width')` |
| typed-over `a` | kind `confirm`, not `create` |
| older review re-asserts, 4 cases | `DID NOT RAISE ReviewFileError` |
| long description, 3 cases | a 9061-byte line |
| too-large review | `review-file` exit 0 |

  The re-assertion test first failed on a missing attribute (`decision.reasserts`), which
  is a proxy for the fix, not the behaviour. I removed that assertion, so it now fails on
  the refusal itself.

**(b) Production path? Yes.**
- The tests call `autobook.cli.main` (`decide`, `review-file`),
  `review_parser.parse_review_file`, `decide.load_facts` and `decide.record`.
- They run against a real SQLite `Store` and a real Beancount ledger loaded by the
  ledger package, and use files from #32's writer. Nothing is mocked.
- The v1-store test runs the CLI against an on-disk version 1 schema, the same schema
  `tests/test_staging.py` upgrades.

**(c) Fixture includes the fault? Yes.**
- The v1 store is a real version 1 file.
- The re-assertion fixture really changes the row after the review is recorded, at the
  same revision.
- The typed-over fixture has a real `search` match and a closed account in the chart.
- The long-name fixture stages a 9000-character name through staging.
- The oversize fixture stages 1100 real rows.
- **Limit:** the untouched-column fixture uses a typed chart, because no Beancount ledger
  can open those names. The `m`, rebind and re-assertion cases go through `record()`
  with typed decisions, because no review written from staging can show a candidate yet.

## Gate run

`./engine/nox.sh gate` exited 0. Every session succeeded:

- fmt
- lint
- types
- test-3.14: 2315 passed, 1 skipped, 15 deselected
- licences: 0 problems
- typos: ran the binary, no findings
- docs: lint OK, 0 broken links

`patch.diff` equals `git diff` of the worktree after the gate, and the bundle's
`test_decide.py` equals the worktree's.
