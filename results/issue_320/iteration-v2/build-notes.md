# Build notes: issue 320, `propose` searches and correlates (attempt 2)

Base: `main` with `pdca-integrate: issue_318` and `issue_319` (`8a1972c`); both siblings are
present. Line numbers are for the patched tree. Nothing was pushed and no PR was opened.

## Decide at sign-off

The brief marks this NEEDS-HUMAN: `match_existing` with claims per account, and "a transfer
is booked once", are hard rules. Most important first.

1. **An approved row counts as booked** (`disposition.py:427-496`). The brief does not ask
   for this; attempt 1's review does. Two rules, both only for pending rows the pairing may
   decide:
   - An approved row's reservations stand even where the pairing queues it.
   - A pending row is "pending transfer" if an approved row reserves its line, or if it
     would itself reserve an approved row's line, whatever account that one is approved to.
   - Cost: a real transfer can be held because an unrelated approved line of the same amount
     lies within five days. The user can still mark it `a`.
2. **A matched line does not hold the other side.** A's line matches an entry the user booked
   to an expense account, and B's line is then proposed as a create into A. A moves twice.
   - I left it so: the brief and ch.5 say a `match_existing` row takes no part in the pairing,
     and the screen has the same limit for applied rows.
   - It is stated in ch.5 and the threat model, and pinned by
     `test_a_matched_line_takes_no_part_in_the_pairing`.
   - To hold it instead, drop `and not row.matched` at `disposition.py:493` and include
     matched pending rows there: about 3 lines. The price is that, with two equal transfers
     within five days, B's second line waits until A's second statement arrives.
3. **A line the search queued without a proposal keeps the search's reason**
   (`disposition.py:262-263`). The brief's *Pair* step reads as if only a row queued *with* a
   proposal were ineligible; its *Search* step says the reason is kept. The review asked for
   the second reading.

## What the carry-forward asked, and what I did

| Finding | Fix | Test |
|---|---|---|
| Search reason masked by "pending transfer" | search-queued rows are not eligible (`:262`) | `test_a_reservation_does_not_change_why_the_search_queued_a_line` (ambiguous and duplicated ID) |
| Approved line and pending create book one movement | `_behind_approved` (`:479`) replaces `_two_sides` | `test_a_line_approved_elsewhere_…` (3 cases), `test_a_split_does_not_book_…` |
| Approved row loses its reservation | reservations stand (`:460`) | `test_an_approved_transfer_keeps_its_reservation` (2 cases) |
| Three inputs no test covered | code was right | `test_another_line_takes_the_entry_…`, `test_a_transfer_applied_on_both_sides_…`, `test_an_entry_of_the_account_s_own_line_…` |
| C3: rows classified before the search | only trade rules are read before it (`:215-225`); the proposal and the kNN query come after, for unmatched rows only | order only, no visible effect |

On C3: a call to `rules.classify` still comes before the search where the file has trade
rules, because the brief names `Classification.trade_line` and the engine is out of scope.

`_two_sides` repeated the pairing's predicate and is gone. The new code calls the
correlator's own `_movements`, `_window` and `_expected`. `transfers_pending` is written once
more after the pairing (`:460`), since `correlate_transfers` cannot be told that an approved
row stands and the brief limits `correlator.py` to its docstring.

**Ruled out:** a loop that re-pairs until nothing changes (attempt 1). Which rows are behind
an approved one depends on the rows alone, so one more pairing is enough. A throwaway random
check of `_pair` (60,000 sets of 2 to 7 rows, not shipped) found no pending create that
covers, or is covered by, an approved line, and no change where no row is approved.

## Other places I read the brief one way

- **Trade lines are not eligible for pairing**, or a reservation could replace their
  "no-clearing-account" reason, against criterion 6.
- **"Counterpart not bookable" (criterion 7)** can reach only an eligible counterpart. A line
  that itself posts into the account with several currencies keeps its own reason.
- **Claims leave out all open rows**, not only the searched ones (`:326`), so an entry a new
  trade rule releases is free in the same run.

## What changed

- `src/autobook/pipeline/disposition.py`: `:174` the four steps; `:326` search; `:367`, `:383`
  rows for the pairing; `:427` pairing; `:499` screen, pending rows only; `:539` the request;
  `:98` `CLASSIFIER_VERSION` 1 to 2. The request leaves out configured spellings such as
  `"X."`, which load in the configuration but made `ExistingRequest` raise.
- `src/autobook/cli.py`: `:318` `_read_ledger` also returns the reading; `:352` `_existing`
  turns `Inexact`, `Rounded` and `TypeError` into exit 2 with the fixed text at `:107`; `:540`
  binds it.
- `src/autobook/staging.py`: `:404`, `:841`, `:1289-1300` the two match columns, read,
  compared and written; `:927` `ids_with_status`; `:386`, `:1449` the queue carries
  `matched_entry`.
- `src/autobook/pipeline/review_file.py`: `:91`, `:238`, `:515`, `:797` the fixed comment,
  interim until #299.
- `src/autobook/pipeline/correlator.py:11`: docstring only.
- Documents: ch.5 (correlator, Disposition `:1535`, review, staging, `propose`), ch.9 `:49`,
  `.oss-scanner/threat_model.md`.
- `tests/test_propose_classify.py:930`: a sibling test expected a `search` match with no
  ledger entry behind it to survive; it is now dropped and searched again.

Private names of `correlator` and `contracts._CURRENCY` are used, because making them public
would mean non-docstring edits to `correlator.py`.

## Refuting the test

**(a) Genuine red?** Yes. `run-verify.sh` reverted the production hunks: **41 of 189 failed**,
with no import errors; all pass with the fix. The rest are the sibling module's tests and
cases asserting that something does *not* happen, which the old code also satisfies.

To check those bind too, I broke `disposition.py` one place at a time, 17 ways. 14 failed a
test at once. Two did not, and I added a test for each, after which both fail: a pairing
reason being overwritten, and an approved matched row holding the other side. The last
(`|` changed to `or` at `:263`) still passes; it differs only when one run has both a trade
line and a search-queued line that something reserves.

**(b) Production path?** Yes. Every case runs `cli.main` on synthetic OFX with the real
reader and store, and reads staging back with SQL. Only `Reading.existing` is patched, and
only to raise, for criterion 14. `applied`, `unverified` and one approved match are set with
SQL, because no command writes them yet.

**(c) Fixture includes the fault?** Yes. The hand-booked and second entries, the edited
amount, the approved expense line and the later unrelated line are all really there.

## Gates

- `engine/nox.sh gate` on the final tree: fmt, lint, types, test-3.14 (3796 passed,
  15 deselected), licences, typos and docs all succeeded.
- C4 ran against a copy of the bundle and of the dependency stamp in the worktree's ignored
  `.nox/`, with `PDCA_PIP=false`, because the instance `.venv` is read-only to Do.
- For the mutation runs I called the nox session's own pytest directly, under `timeout`.

## Not done, by the brief

FX-leg gate (#128), trade screens (#127), payment providers (#233), candidate lines (#299),
non-pending rows (#279), writer (#38), search of typed-over accounts (#317).
