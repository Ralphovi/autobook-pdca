# Build notes: issue 320, `propose` searches and correlates

Base: `main` with `pdca-integrate: issue_318` and `issue_319` (`8a1972c`). Line numbers are
for the patched tree. Nothing was pushed and no PR was opened.

## Read this first at sign-off

The brief marks this NEEDS-HUMAN: `match_existing` with claims per account, and "a
transfer is booked once", are hard rules. Please check these, most important first.

### 1. I added a hold the brief does not ask for

`disposition.py:410-463` (`_pair`, `_behind_approved`, `_two_sides`).

- **Problem.** `correlate_transfers` gives a row's status no part (`correlator.py:307`).
  Where configuration order or the fee rule keeps a *pending* side over an *approved* one,
  the approved row cannot be written. So both would be created, which breaks the brief's
  invariant.
- **What it does.** It leaves that pending row out of the pairing (re-run with
  `matched=True`), so the approved row keeps its reservation, and queues the pending row
  "pending transfer".
- **Termination.** A matched row gets no outcome (`correlator.py:371`, `:411-414`), so every
  pass marks at least one new row.
- **Your decision.** Proposal 0005 section 7 says the fee-bearing side is kept. The other
  choice is to keep it pending-side-first and have `apply` queue the approved one. That
  depends on the writer (#38), which does not exist yet.
- **Cost.** About 55 lines. `_two_sides` also repeats the pairing's partner predicate
  (`correlator.py:448-453`), so the two can drift apart.
- **Ruled out.** Teaching `correlate_transfers` about status: the brief limits
  `correlator.py` to docstring changes.
- Test: `test_an_approved_side_is_not_booked_again_from_the_side_listed_first`.

### 2. Where I read the brief one way

- **Trade lines are not eligible for pairing** (`disposition.py:404-405`), although they are
  queued without a proposal. By the brief's letter, a reservation could replace their
  "no-clearing-account" reason, against criterion 6 and hold 3.
- **Criterion 7, "same-currency counterpart is counterpart not bookable".** This can only
  reach an eligible counterpart (a split leg, or a line without a proposal of a
  single-currency account). A line of a two-currency source is ineligible itself and keeps
  its own reason.
- **Claims leave out all open rows** (`disposition.py:339-343`), not only the searched
  ones. So claims of trade lines and removed-source rows drop too.
- **Reservation only.** B posts into A, and A is approved as an expense: B stays `create`,
  as criterion 11 says.

## What changed

- `src/autobook/pipeline/disposition.py`
  - `:168-251`: search, classify, pair, screen, in the brief's order, with one `existing`
    callable asked at most twice.
  - `:213-221`: a removed-source row keeps its proposal and loses its match.
  - `:293-346`: search results. A queued search keeps its reason over the proposal.
  - `:466-503`: the screen, on pending rows only.
  - `:92`: `CLASSIFIER_VERSION` 1 to 2, because what is decided for a row changed.
  - `:512-518`: `known_currencies` is filtered through `contracts._CURRENCY`. A configured
    spelling such as `"X."` loads in config but made `ExistingRequest` raise a
    `ContractError` traceback (reproduced by test before the fix). Rejecting it in
    `config.py` would break configs that load today, and is out of scope.
- `src/autobook/cli.py`
  - `:318`: `_read_ledger` also returns the `Reading`.
  - `:352-358`: `_existing` turns `decimal.Inexact`, `decimal.Rounded` and `TypeError` into
    exit 2 with the fixed message at `:109`. Other exceptions stay tracebacks.
  - `:540`: binds it with `functools.partial`.
- `src/autobook/staging.py`
  - `:390-405`, `:834-844`, `:1270-1300`: `matched_entry` and `match_source` are read,
    written and compared for the revision.
  - `:927`: new `ids_with_status`.
  - `:386`, `:1449`: the pending queue carries `matched_entry`.
- `src/autobook/pipeline/review_file.py:92`, `:239`, `:515-516`, `:797`: the fixed comment
  on a matched row, marked interim until #299. It names no entry. I used a separate
  `in_ledger` field, not `ReviewRow.match`, so the review records stay as they were.
- `src/autobook/pipeline/correlator.py:11`: docstring only.
- Documents: ch.5 (correlator, Disposition, review, staging, `propose`, exit codes),
  ch.9 `:49`, `.oss-scanner/threat_model.md` (`:371-424`, `:628-647`). The spec is not
  edited.
- `tests/test_propose_classify.py:930-934`: a sibling test expected a `search` match with
  no ledger entry behind it to survive. It is now dropped and searched again.

`_window`, `_WINDOW`, `_PENDING_TRANSFER` and `_MULTI_CURRENCY_SOURCE` are used from
`correlator`, and `_CURRENCY` from `contracts`, although they are private names. Making
them public would have meant non-docstring edits to `correlator.py`.

## Refuting the test

**(a) Genuine red?** Yes. `run-verify.sh` (C4) reverted the production hunks and re-ran both
test files in the patch: **27 of 174 failed**, with no import or collection errors. With
the fix they pass, and the script reported `C4 PASS` (exit 0). 26 failures are in
`test_propose_correlate.py` and 1 is the changed sibling test.

Nine of the 35 new cases also pass without the fix. They assert that something does *not*
happen (a second run changes nothing, no reservation for two currencies, no crash on an odd
currency or on 9999-12-31), which is true of the old code too. To check the guards bind, I
broke each in the source in turn and restored it:

| Removed | Tests failing |
|---|---|
| approved-side hold | 1 |
| trade lines ineligible | 1 |
| claims of open rows left out | 2 |
| screen | 6 |
| currency eligibility | 1 |
| "queued with a proposal is ineligible" | 0 at first; 1 after adding `test_an_ambiguous_side_holds_no_reservation` |

**(b) Production path?** Yes. Every case runs `autobook propose` through `cli.main` on
synthetic OFX, with a real ledger read by the real reader and the real staging store, read
back with plain SQL. The only patching makes `Reading.existing` raise, for the exit 2 cases
(both the search call and the screen call) and the other-exception case.

**(c) Fixture includes the fault?** Yes. The hand-booked entry, the second identical entry,
the amount edit, both sides of the transfer and the already-booked side with a different
amount are all really in the synthetic ledger or statements.

## Gates

- `./engine/nox.sh gate` after the last source edit: fmt, lint, types, test-3.14
  (3781 passed, 15 deselected), licences, typos and docs all succeeded.
- C4 ran with `PDCA_DEPS_STAMP` pointing to a copy of the instance's stamp in the
  worktree's ignored `.nox/`, and with `PDCA_PIP=false`. As shipped, `sync_deps.py` writes a
  lock next to the stamp in the instance `.venv`, which is read-only to Do, and crashes
  before either leg. `pyproject.toml` is unchanged, so nothing needed installing. This is a
  harness matter, not a defect in the patch.

## Not done, by the brief

FX-leg gate (#128), trade screens (#127), payment providers (#233), candidate lines (#299),
non-pending rows (#279), writer (#38), search of typed-over accounts (#317). A matched row
is not classified; #128 has to add that.
