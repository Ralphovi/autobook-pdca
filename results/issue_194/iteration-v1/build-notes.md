# Build notes: #194, review-file parser and `autobook decide`

Base: the folded base in the worktree, tip `3e494e1 pdca-integrate: issue_32`.
`base:N` is a line there. `new:N` is a line in a file this patch creates.

## Result

- C4 (`engine/scripts/run-verify.sh`): 81 passed with the fix. With the production
  change reverted, 77 failed and 4 passed, with no setup or collection errors. All 76
  `tests/test_decide.py` tests fail on red, plus one `tests/test_skeleton.py` test.
- `nox -s gate`: fmt, lint, types, test-3.14 (2297 passed, 1 skipped for gnucash,
  15 deselected), licences, typos and docs all succeed.
- `patch.diff` matches the worktree. `test_decide.py` here is a copy of the test in it.
- Nothing committed or pushed, no PR. Publish must add the DCO sign-off.
- Schema unchanged (`user_version` 2). External dependencies: none.

## For you at sign-off

1. **`human_correction IS NOT NULL` no longer means only "corrected".** The brief (A4)
   says #179 counts on that. The spec's R4 also records a rebind's former match
   (`matched_entry`, `match_source`, `applied_entry`) in the same column, and the spec
   wins on replacement and withdrawal. A correction is the `proposed`/`saved` keys
   (`decide.py new:344`). #179 should test for `saved`. `Store.corrected` does not read
   the column; it compares approved with proposed account.
   **Other places where the spec overrides the brief's wording** (spec followed):
   - A1 says an omitted `approved` row returns to `pending`. An `approved` row whose
     `chosen` or `rebound` claim is orphaned stays `approved`, and `decide` reports it
     (open question 28). A repair is withdrawn back to `applied`, or kept.
   - A1: withdrawing a rebind restores `match_source` and `applied_entry` as well as
     `matched_entry`.
   - A4 says `a` records `approved_account`. Confirming a `search` match or a `chosen`
     match records `approved` with no approved account.
   - A4: `a` does not always approve. It leaves the row `pending` where the typed
     destination changes the searches, or where a trade's clearing account is not open.

2. **The approved set (R3) and "unrelated" (R5) are not persisted.** The spec says
   `decide` stores both in `reviews.baselines`; the brief puts that out of scope. The
   brief's reason ("no v2 column holds them") is inaccurate, since `reviews.baselines`
   could. Nothing is lost today: no review rendered from staging has a baseline object,
   and `decide` exits 5 on any candidate line (`decide.py new:566`). The slice that
   produces candidates must persist them before it removes that guard.
3. **One spec change, please confirm** (`v1.md` base:684, R3 "A destination typed
   over"): `a` on a row whose review record has no `shown` is not queued for a typed
   destination. The review ran no search, so no approved set can be left behind.
   Applying R3 to every row would defer every typed transfer for good, today: the row
   goes `pending`, the next review shows `(none)` again, and typing it again queues it
   again. `apply` searches again (0005 section 10.3 step 3).
4. **Conformance is partial.** The spec's *Conformance* section has #194 test every
   C-case. This builds and tests the brief's A1 to A5 only.
5. **Gaps that need the ledger or the journal** (none reachable today, since nothing
   writes `applied`, `unverified`, a match or an orphan):
   - `StagedRow.orphaned` is never set by `load_facts`; orphan cells are tested with
     typed facts.
   - G1 group and hold rejection is not built.
   - The claim check counts `matched_entry` only. The claim an `unverified` row keeps
     after a rebind (spec open question 35) lives in the journal (#38), so it is not
     counted.
   - G2's identity, predicate and fingerprint checks are not built.
6. **`corrected_rows` yields approved and applied rows only.** A rejected or skipped
   row with an edited destination is "decided" but not confirmed, so I left it out.
   Splits are left out (no single destination). Nothing feeds an index from it yet.
7. **A review over 4 MiB** could be written by `review-file` and then refused by
   `decide`; the writer does not check the limit.
8. **I wrote outside my roots once.** Some early pytest runs set
   `PYTHONPYCACHEPREFIX=/tmp/pdca-l0-pyc`, which left a bytecode cache there. It is
   safe to delete; I did not remove it.

## For the PR body

- The version tuple comparison and per-row version check are skipped: `review-file`
  records `version_tuple` NULL and the section 9.3 gate is not built
  (`decide.py new:560`, `# deferred: #46`).
- S2 must add the trade-group extension (0005: `x` on an `unverified` row "rejects the
  group's unresolved rows together").
- Spec change: item 3 above.
- AGENTS.md now grants `decide` the scoped writer exception (decided at Plan).

### Parser-owned choices (documented in ch.5, for #196)

- UTF-8, no BOM.
- LF only, including a final line. CRLF is refused.
- File at most 4 MiB, line at most 8192 bytes (`review_parser.py new:53-54`).
- Unicode categories Cc, Cf, Cs, Zl and Zp are refused **everywhere**, the description
  and comments included. The brief says "outside the escaped description column"; the
  renderer never emits them, so refusing everywhere rejects nothing it writes.
- Columns are separated by one or more spaces. Blank and `#` lines are skipped.
- A posting number is `0` or at most 4 digits without a leading zero.
- Accounts and all echoed values are compared byte-exact, with no normalisation.

### Spec "chosen for v1, to confirm" items the parser or decide table implements

- R1 candidate lines: 1 (ID form), 5 (description not compared), 6 (deleting only
  some candidate lines aborts).
- Marks: 7 (create over a trade match), 8 (offer from the record), 9 (`m` on
  indistinguishable candidates), 11 (`u`), 14, 15, 19 (offers), 23 (`m` on an FX
  confirmation per candidate).
- Typed-over destination: 21, 27 (and item 3 above).
- Decide table: 24, 25, 26, 28 (an orphaned match is kept and reported), 29, 30, 32,
  34 (`m` on an `unverified` create is refused), 35 (partly, see item 5 above).

## Changes, with base lines

| File | Where | What |
|---|---|---|
| `src/autobook/pipeline/review_parser.py` | new | Pure parser: decode `new:215`, blocks by ID `new:336`, chart checks `new:389`, destinations `new:449`, splits `new:482`, candidates `new:530`, marks `new:633`, one row's decision `new:768`, entry point `new:835`, two-`m` check `new:863` |
| `src/autobook/pipeline/decide.py` | new | Facts `new:106`, R4 table `new:181`, columns per outcome `new:352`, claim check `new:469`, `record` `new:537`, `decide` `new:551`, `corrected_rows` `new:581` |
| `src/autobook/cli.py` | base:7 (docstring), base:48 (import), base:61-64 (exit 5), base:148 (subparser), base:415 (`_decide`), base:655-671 (dispatch) | The command. One `Store.transaction` opens before the first staging read |
| `src/autobook/staging.py` | base:14, 40-52 (docstring, imports, exports), base:275 (record types, split stored form), base:469 (readers), base:644 (`decide_row`) | Decision writes on v2 columns |
| `src/autobook/pipeline/review_file.py` | base:738-740 (`_from_staging`) | Stored splits are now shown as split rows. Without this, a recorded split could not be re-reviewed. `"[]"` still shows `(none)` |
| `tests/test_decide.py` | new | A1 to A5 |
| `tests/test_skeleton.py` | base:27, base:31 | Both new modules added to `IMPLEMENTED` |
| `AGENTS.md` | base:212 | Writer rule names `decide` |
| `docs/design/architecture/05-building-block-view.md` | base:22-30, base:1338 (As built #194), base:1637-1658 (staging), base:1823 (CLI table) | As built |
| `docs/design/architecture/14-threat-model.md` | base:154 | `[OPEN]` bullet split: parser built, adapter boundary still open |
| `docs/design/specs/review-file/v1.md` | base:684 | Item 3 above |

## Design choices and what I ruled out

- **Sibling module for the parser,** not `review_file.py`: the brief allows either, and
  the parser is a pure function with no rendering state. It reuses that module's column
  and money helpers, so both sides have one definition of them.
- **`decide` and `record` are separate** so A4's `m` record step is tested with typed
  decisions, while the command refuses candidate lines.
- **A plan is built for every row before any write** (`decide.py new:497`), so a
  refusal from the decide table or the claim check records nothing even without the
  rollback.
- **Exit 5 constant is `_EXIT_REVIEW_FILE`,** not `_EXIT_DECIDE`: the code names the
  refused input, as 0005 section 4.3 does.
- **The ledger is loaded before the transaction,** following the brief's step order.
  `propose` loads it inside. No staging fact is read outside the transaction.
- **Strict R3 on every row:** rejected for the behaviour in item 3, not for cost.
- Fields beyond the brief's column list: `applied_entry` is written for a rebind or
  repair, because the spec's R4 needs it.

## Self-review fixes before hand-off

- A posting number of thousands of digits hit Python's integer limit and exited 2, not
  5. The ID pattern is now bounded, with an abuse case.
- The claim check ran on a withdrawal that kept a search match. It now runs only when
  a withdrawal restores a rebound entry.
- One automatic-trade-match test did not agree with its seeded staging row. Fixed.

## Refuting my own test

**(a) Genuine red? Yes.** The C4 red leg reverts the production change: 77 of 81 fail,
including every `test_decide.py` test. Most fail simply because the command and modules
are absent, so I also disabled single safeguards, one at a time, restoring the file
each time. Each was caught:

| Disabled | Result (76 tests) |
|---|---|
| Claim check | 1 failed |
| `--check` writes nothing | 1 failed |
| Revision comparison | 2 failed |
| Restoring a rebound row's claim | 1 failed |
| Withdrawal of an omitted approved row | 4 failed |
| Two `m` on one entry | 1 failed |
| New revision on an `unverified` rejection | 1 failed |

**(b) Production path? Yes.** The tests call `autobook.cli.main`,
`review_parser.parse_review_file` and `decide.record`, against a real `Store`, a real
Beancount ledger loaded by the ledger package, and files from #32's writer (edited by
hand in the test). Nothing is mocked.

**(c) Fixture includes the fault? Yes.** Each abort case contains the faulty line or
value and asserts the staging file byte-identical; a companion test shows the unfaulted
file is accepted. Stale cases really re-propose or change the header. **Limit:** states
nothing can produce yet (`unverified`, `applied`, matches, orphans) are seeded with SQL
or built as typed facts, so they are not evidence that a later writer produces the same
shapes.
