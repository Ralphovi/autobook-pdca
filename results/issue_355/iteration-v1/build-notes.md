# issue 355: build notes

Base: `e5b61f8` (`pdca-integrate: issue_289`, on top of `main` `7d10819`). All `path:line`
citations are on that tree with `patch.diff` applied.

## What changed

`autobook propose` now rejects a first statement whose opening balance is not the ledger's.

- **The check**: `src/autobook/pipeline/admission.py:1388-1499` (`_opening`, `_booked_before`,
  `_money`). Called at `:878-881` (periodless, first statement only) and `:890-891` (all
  others). `_View` gains `anchored`, `run_start`, `lines` (`:695`, `:714-729`). The two fixed
  reasons are at `:144-145`. `existing` is threaded from `admit_statements` (`:212-217`)
  through `_retry`, `_scan_rejected`, `_judge`, `_statement`. `src/autobook/cli.py:563-565`
  passes `Reading.existing` of the load `propose` already made.
- **The ledger's balance, through the contract**: `BalanceQuery` and `BalanceResult`
  (`src/autobook/contracts.py:334-350`, `:648-662`), request field (`:366`, `:375`), answer
  field (`:815-816`, `:832`), parse and serialise (`:1538-1555`, `:1648-1658`). `existing`
  goes from version 4 to 5 (`:121-122`). The reader answers at
  `src/autobook/book/reader.py:319`, `:1358-1379`, summing with `_moved_cents`.
  `correlator.ledger_request` takes `balances` (`src/autobook/pipeline/correlator.py:769`,
  `:783`). New read `Store.proposal_ids_by_key` (`src/autobook/staging.py:924-930`).
- **Documents**: ch.5 `05-building-block-view.md:121-137`, `:241-248`, `:289`, `:506-509`,
  `:570-572`, `:654-655`, `:672-700`, `:3215-3221`; ch.6 `06-runtime-view.md:239-245`; ch.9
  `09-build-order-and-roadmap.md:47`; ch.10 `10-quality-risks-glossary.md:96`; proposal 0005
  `:860-863`, `:3020-3021`, `:4342-4343`; `.oss-scanner/threat_model.md:216-221`, `:257-259`,
  `:294-303`, `:1439-1446`; the `admission.py` module docstring (`:33-70`).

## Why it is shaped this way

- **After the chain checks** (`admission.py:890-891`): a statement that also fails the chain
  keeps that reason and raises its holds as before.
- **Claims**: a staged line is searched under its own proposal ID, and the claims of the
  rows `propose` searches again are left out (`admission.py:1466-1488`), as the brief says.
  Each half has its own test.
- **Entries taken out are keyed by (claim key, content hash)**: the search does not claim an
  entry it only queues a line for (a conversion, a trade), so two lines can both find it.
- **Balance only on standard error**: `cli.py` is unchanged there. It already prints
  `Outcome.detail` in brackets and keeps it out of `--json` and staging.
- `correlator._bookmark` is private and reused, so that "has a bookmark" means what the
  search means by it.

Rejected:

- Values in the recorded reason, or admit-with-a-warning: ruled out by the brief.
- A `Reading.balance()` method outside the contract: it would have saved most of the
  `contracts.py` change (about 75 added lines), but the contracts are the pipeline's only way
  to the ledger.

## Tests

`tests/test_opening_balance.py` is new: 32 cases, all through `autobook propose` except the
contract round trip.

Existing tests changed, in two ways:

- **Ledger worlds got the opening entries their statements imply**: `test_admission.py`
  (new `ACCOUNTS`/`LEDGER` split and `World.book`), `test_balance_chain.py`,
  `test_staging.py`, `test_store_binding.py`. No statement lost a balance, no assertion was
  loosened, and `test_nothing_private_reaches_standard_error_or_a_stored_reason` is
  unchanged.
- **The contract change**: `balance_queries=()` added where tests build an
  `ExistingRequest`; `tests/ledger/test_existing_bookmarks.py` expects version 5.

## Checks run

- `nox -s gate` in the worktree, on the final tree: fmt, lint, types, test-3.14 (4928
  passed), licences, typos, docs all succeeded.
- `engine/scripts/run-verify.sh`: PASS. I set `PDCA_DEPS_STAMP` to a copy of the instance's
  stamp in my temp directory, because the instance venv is read-only to me. Dependencies are
  unchanged.
- `gitleaks stdin` on each changed file: no findings. I did not run `pre-commit run`.

## Refuting the test

**(a) Genuine red?** Yes. `run-verify.sh` reverted every non-test hunk
(`git apply -R --exclude=tests/*`): 488 of 1009 failed, and 0 with the fix. The tree was
restored afterwards (same diff hash). Most of the 488 are old tests failing on the unknown
`balance_queries` argument, which is **not** evidence. The evidence is in the new file: 22 of
32 fail, 21 with an `AssertionError` (admitted where a rejection was expected, or no
rejection line) and the contract test with `no attribute 'BalanceQuery'`.

The other 10 are "must still be admitted" guards and pass without the fix by nature. To show
they bind, I broke one mechanism at a time in a copy of `src/`; each made a test fail:

| Broken | Failing test |
|---|---|
| claims of re-searched rows not left out | `..._pending_match_of_a_line_outside_the_run_...` |
| staged lines not searched under their own ID | `..._match_the_user_approved_is_still_taken_out` |
| entry taken out once per line | `..._taken_out_once_...[queued]` |
| bookmark ignored | `..._account_with_a_bookmark_is_not_judged` |
| admitted balances ignored | `..._older_month_is_not_judged_...` |
| own period instead of the whole covered run | `..._later_statement_is_judged_over_both_...`, `..._waits_for_the_whole_run` |
| uncovered days ignored | `..._waits_for_the_whole_run` |

One test of the brief's case 11 (`test_an_earlier_match_does_not_hide_its_own_entry`) does
not fail if only one of the two claim rules is removed, because for a pending row they
overlap. The first two rows of the table cover each rule separately.

**(b) Production path?** Yes. The tests run `cli.main(["propose", ...])` (and `review-file`,
`decide` in one test) on a real ledger file read by the real reader, with a real SQLite
store. Nothing of Autobook is mocked.

**(c) Fault in the fixture?** Yes. Each rejection test writes a ledger that really disagrees
(missing opening, off by one euro either side, sub-cent posting, entry dated early) and
asserts that nothing is staged. All data is synthetic.

## For sign-off

1. **Contract change** (`existing` 4 to 5): INTEGRATION §4 leaves it to you.
2. **Admission behaviour change**: a user whose opening balance is not booked now gets exit 7.
3. **PR description** must name the departure from the wording of the issue and of 0005:
   the balances are on standard error, not in the recorded reason. The decision is not yet
   recorded on the issue.
4. **Privacy exception**: a driver or service that keeps standard error keeps the balances.

Limits, all following the brief, which you may want to revisit:

- A line you already approved as **create** (not yet applied) that has an entry of the same
  amount dated before the period still has that entry taken out. The search is run on every
  line, whatever its row's status.
- An entry the review would only offer (a conversion or a trade) is taken out like any
  other, if it is the line's only candidate.
- A balance dated after its own period, admitted while the days between are not covered, is
  compared only when a later statement **with a balance** completes the run. If statements
  without a balance fill the gap and none with a balance follows, admission never compares
  it; the completion check (#274) would be the first to.
- In a periodless source's first call, once the first file is rejected, a later file is
  itself judged as first. It may report its own mismatch instead of "previous statement not
  admitted". The whole call is rejected either way.
- Statements already admitted are not judged again.
