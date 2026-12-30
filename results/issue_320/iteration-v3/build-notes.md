# Build notes: issue 320, `propose` searches and correlates (attempt 3)

Base: `main` with `pdca-integrate: issue_318` and `issue_319` (`8a1972c`); both siblings are
present. Line numbers are for the patched tree. Nothing was pushed and no PR was opened.

**This attempt changes no production code.** Round 2 found the shipped code right in every
case it probed and asked for the missing tests. I started from attempt 2's patch, added
tests, and corrected two documents.

## Decide at sign-off

The brief marks this NEEDS-HUMAN: `match_existing` with claims per account, and "a transfer
is booked once", are hard rules. Most important first.

1. **B's side can still be proposed as a second booking of A's line once A's line is in the
   ledger.** The driver deferred this finding to you, so the code is unchanged.
   - When: A's line matched an entry booked to an expense account, is ambiguous between two
     such entries, or was approved to an expense account and is now `applied`. If a rule
     books B's line to A, it is then a `create`, and A moves twice.
   - `_behind_approved` (`disposition.py:479`) holds B's line only while A's row is
     `approved`. No writer exists yet (#38), so the `applied` case cannot happen today.
   - It is now stated in ch.5 (`:967`) and the threat model (`:651`). Attempt 2 stated only
     the matched case. `test_a_matched_line_takes_no_part_in_the_pairing` pins that case.
   - Holding the matched case means dropping `and not row.matched` at `disposition.py:493`
     and including matched pending rows there, about 3 lines. The price: with two equal
     transfers within five days, B's second line waits for A's second statement. The
     `applied` case also needs `applied` rows read into the pairing; I did not size that.
2. **An approved row counts as booked** (`disposition.py:427-496`). The brief does not ask
   for this; round 1's review does. Both rules apply only to pending rows the pairing may
   decide:
   - An approved row's reservations stand even where the pairing queues it.
   - A pending row is "pending transfer" if an approved row reserves its line, or if it
     would itself reserve an approved row's line, whatever account that one is approved to.
   - Cost: a real transfer can be held because an unrelated approved line of the same amount
     lies within five days. The user can still mark it `a`.
3. **A line the search queued without a proposal keeps the search's reason**
   (`disposition.py:263`). The brief's *Pair* step reads as if only a row queued *with* a
   proposal were ineligible; its *Search* step says the reason is kept. Round 1's review
   asked for the second reading.
4. **Search time grows with the square of the pending lines** (round 2's security note:
   4000 matched lines took 6.4 s). The cause is in `correlator.py`, which is out of scope
   here beyond its docstring. It suits a follow-up issue.

## What round 2 asked, and the test for each

| Finding | Test in `tests/test_propose_correlate.py` |
|---|---|
| A booked entry visible only in an unimported destination account | `:644`, for `Assets:Deposit` |
| `"liabilities"` dropped from the screened accounts | `:644`, for `Liabilities:Card` |
| Configuration order replaced by alphabetical order | `:409`, for both pairing passes |
| An approved row's currency check weakened to "has one currency" | `:911`, for `Assets:Pound` |

Because each round had found another uncovered input, I then broke the change in 78 ways,
one at a time, and ran the two bundle modules on each. All four mutants above fail a test.
Fifteen others survived the first sweep. Eleven of them change behaviour and now fail one of
these:

- `:826` a line held for two reasons stays held when one goes. Without the
  `_PENDING_TRANSFER` test at `disposition.py:453` it became a second booking.
- `:818` and `:804` a reservation does not undo a match.
- `:844` the screen leaves an approved row alone; without the filter the call crashed.
- `:982` the smallest storable amount; without the filter the call crashed.
- `:329` `known_currencies` reaches the search.
- `:317` a change of `match_source` alone raises the revision.
- The removed-source and first-match tests check the match and version columns too.

`:519` covers the one survivor attempt 2 reported, and `:657` checks that expense accounts
are not screened.

**Four mutants still survive. By reading, none can change a result:**

- `not queued` at `:422`: every row queued with a proposal is already held, unmapped or of
  other currencies. I kept it because the brief names the condition.
- A `chosen` or `rebound` row taken as unmatched: it has no postings and is never written.
- `applied` rows added to the pairing's input: they are read as matched.
- The early return at `:510`: without it, the ledger is asked for no window.

## Documents corrected

- `.oss-scanner/threat_model.md:55-61` still said `propose` writes only the classification
  columns. It now names the two match columns and `transfers_pending`.
- The limit in item 1 above.

## Places I read the brief one way

- **Trade lines are not eligible for pairing**, or a reservation could replace their
  "no-clearing-account" reason, against criterion 6.
- **"Counterpart not bookable" (criterion 7)** can reach only an eligible counterpart. A line
  that itself posts into the account with several currencies keeps its own reason.
- **Claims leave out all open rows**, not only the searched ones (`:326`), so an entry a new
  trade rule releases is free in the same run.

## What the patch changes

- `src/autobook/pipeline/disposition.py`: `:174` the four steps; `:326` search; `:367`, `:383`
  rows for the pairing; `:427` pairing; `:499` screen, pending rows only; `:539` the request;
  `:98` `CLASSIFIER_VERSION` 1 to 2. The request leaves out configured spellings such as
  `"X."`, which the configuration accepts and `ExistingRequest` refuses.
- `src/autobook/cli.py`: `:318` `_read_ledger` also returns the reading; `:352` `_existing`
  turns `Inexact`, `Rounded` and `TypeError` into exit 2 with the fixed text at `:109`; `:540`
  binds it.
- `src/autobook/staging.py`: `:404`, `:1270-1300` the two match columns, compared and written;
  `:927` `ids_with_status`; `:386` the queue carries `matched_entry`.
- `src/autobook/pipeline/review_file.py`: `:92`, `:239`, `:516`, `:797` the fixed comment,
  interim until #299.
- `src/autobook/pipeline/correlator.py:11`: docstring only.
- Documents: ch.5 (correlator, Disposition, review, staging, `propose`), ch.9 `:49`, and the
  threat model.
- `tests/test_propose_classify.py:930`: a sibling test expected a `search` match with no
  ledger entry behind it to survive; it is now dropped and searched again.

Private names of `correlator` and `contracts._CURRENCY` are used, because making them public
would mean non-docstring edits to `correlator.py`.

**Ruled out in attempt 2:** a loop that re-pairs until nothing changes. Which rows are behind
an approved one depends on the rows alone, so one more pairing is enough.

## Refuting the test

**(a) Genuine red?** Yes. `run-verify.sh` reverted the production hunks: **52 of 203 failed**,
with no import errors, and all 203 pass with the fix. The rest are the sibling module's tests
and cases asserting that something does *not* happen, which the old code also satisfies. The
mutant sweep above is the evidence that those bind too.

**(b) Production path?** Yes. Every case runs `cli.main` on synthetic OFX with the real
reader and store, and reads staging back with SQL. Only `Reading.existing` is patched, and
only to raise, for criterion 14. `applied`, `unverified`, `chosen`, `rebound` and one approved
match are set with SQL, because no command writes them yet or the case needs none.

**(c) Fixture includes the fault?** Yes. The hand-booked and second entries, the entry in the
account without statements, the approved expense line and the edited amount are all really in
the ledger or in staging.

## Gates

- `engine/nox.sh gate` on the final tree: fmt, lint, types, test-3.14 (3810 passed,
  15 deselected), licences, typos and docs all succeeded. It needed PyPI.
- `run-verify.sh` ran against a copy of the bundle and of the dependency stamp in the
  worktree's ignored `.nox/`, with `PDCA_PIP=false`, because the instance `.venv` is
  read-only to Do.
- The mutants ran through `engine/nox.sh test-3.14`, each under `timeout`.
- Commit hooks: `gitleaks` finds nothing in the patch, and no file is machine-local.
- Not run: `check-testenv-collect.sh` (Docker). No dependency changed.

## Not done, by the brief

FX-leg gate (#128), trade screens (#127), payment providers (#233), candidate lines (#299),
non-pending rows (#279), writer (#38), search of typed-over accounts (#317).
