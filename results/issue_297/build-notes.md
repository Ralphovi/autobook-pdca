# Build notes: issue 297, correlator-pair-staged-transfers (round 4)

The round-3 finding is closed. Rows that post into two of the user's other accounts are now
tested, and each of the three wrong versions the adversary tried now fails. The full gate is
green (3,471 passed), and C4 passes red→green. Nothing is committed, pushed or opened as a PR.

Base: `a456d54`, the integration branch with #36. Both preconditions hold: `match_existing`
is in the correlator (base `src/autobook/pipeline/correlator.py:63`), and the correlator is
in `IMPLEMENTED` (`tests/test_skeleton.py:27`). Line numbers are those of the patched tree
unless marked "base". The brief's own doc line numbers are from before #36 was folded in.

## What changed since round 3

1. **Tests: 56 → 80 cases.** Three tests answer the finding, each with the two legs in either
   order (`tests/test_correlator.py`):
   - `:301`: the row expects a line in each account, and both reservations are asserted. Also
     run with the row ineligible and with it in an unmapped account.
   - `:325`: the other side is found in either account ("transfer amounts disagree").
   - `:340`: a possible counterpart in each account makes the group ambiguous.

   I then broke the code in many other ways to look for more holes of this kind (table at
   the end). The other new cases close what that found.
2. **The correlator is shorter, with the same results.** The finding said the production code
   was right, so this was my choice. Round 3 worked out "which lines are this row's
   reservations for" in two places, and each needed its own proof. Now `_expected` (`:436`)
   does it once, and both users read its result (`:350`, `:356`, `:359`). Against round 3 that
   is 35 lines added and 56 removed.
   - It gives the same results as round 3's code, and as a second version I wrote from the
     brief alone, on all 9,108 sets of up to four rows from a pool of 22, and on 60,000 random
     sets of 3 to 10 rows.
   - **To undo it,** take round 3's `correlator.py`. All 80 tests pass on that too.
3. **Docs.** Ch.5 (`:923-928`) and the threat model (`:399-406`) now say when two staged sides
   of one transfer are *not* caught, and which of them then stays create-eligible.

## The whole patch

| File | Change |
|---|---|
| `src/autobook/pipeline/correlator.py` | Replaces the stub (base `:241-243`). `TransferRow` `:256`, `PairResult` `:279`, `correlate_transfers` `:290`, `_window` `:376`, `_movements` `:384`, `_pair_reasons` `:395`, `_expected` `:436`, `_settle` `:447`. Module docstring `:4-10`, imports `:18` and `:24`, `__all__` `:26`, constants `:36` and `:45-48`. |
| `src/autobook/staging.py` | `Reservation` `:439`, `reservations()` `:868`, `replace_reservations()` `:1154`, docstring `:21-23`, `__all__` `:88`. It writes in the caller's transaction, like `decide_row` (`:1145`). No schema change. |
| `docs/design/architecture/05-building-block-view.md` | *Correlator* `:830-838` and `:840-844`, the pairing pass `:895-928`, queue reasons `:1432-1433`, the two `transfers_pending` statements `:2206` and `:2279`. |
| `docs/design/architecture/09-build-order-and-roadmap.md` | Order 7, `:49`. |
| `tests/test_correlator.py` | New. |
| `tests/test_match_existing.py` | **Not in the brief's list.** Base `:1056-1064` asserted that pairing is still a stub, so it had to go. |
| `.oss-scanner/threat_model.md` | **Not in the brief's list.** It said pairing was not built. Now `:88`, `:366` and `:392-406`. |

I left `review_file.py:10` ("correlation is not built") alone. The brief keeps that statement
until #232.

| Criterion | Tests in `tests/test_correlator.py` |
|---|---|
| 1, 2, 3 | `:97` `:156`; `:126` `:139`; `:148` |
| 4, 5, 6 | `:258` `:276`; `:367` `:387`; `:406` `:429` |
| 7, 8, 9 | `:447` `:477` `:493`; `:600`; `:653` |
| 10, 11, 12 | `:687` `:698`; `:713` `:740`; `:769` `:784` |

## To decide at sign-off

1. **"A transfer is booked once" is a hard rule, so a human signs it off** (INTEGRATION §4).
   Nothing calls the pass yet, so how #232 fills its input is untested. The PR says
   `Refs #7`, never a closing keyword for #7.
2. **By the brief's own rules, the pass lets two kinds of second side through.** In both, the
   second side was proposed wrongly, for example as income:
   - The first side is itself queued, so it reserves nothing. A −100 → B twice and
     B +100 → A are all "ambiguous transfer", and another B +100 → income stays `create`.
   - The first side has its fee left in. A −105 → B +105 and B +100 → income both come back
     as `create`.

   As I read proposal 0005, apply stops whichever row comes second. It searches a transfer's
   destination account again (`:1889-1902`), and it runs the screen that ignores the amount
   (`:1377-1405`), also over what the batch's other rows would write (`:3686-3702`). Round
   3's security review says nothing covers the second kind within one batch; those last lines
   do. None of this is built. **Accept the gap until then, and make sure that #38 and #298
   carry both cases.**
3. **#232 needs a rule for lines that the search itself *queued*.** `TransferRow` has no field
   for them, and passed as ordinary rows they can come back as `create`. I suggest
   `eligible=False`: the row is then not decided here, and its counterpart is queued. The
   brief fixes the field names, so I added none.
4. **#36's search still fails at the ends of the calendar.** `_in_window`
   (`correlator.py:217`) raises `OverflowError` for a line on one of the first or last five
   days; I reproduced it. It is out of scope here, but #232 runs the search first, so one such
   line would stop `propose`. It needs its own issue.
5. **Prior art.** The brief records a search by path. I cannot check closed or rejected work
   from here.

These follow from the design, and may surprise:

- Two unrelated A → B transfers within five days, with all four sides staged, queue all four
  rows, because pairing ignores amounts (proposal 0005 `:1907-1912`).
- If a third row reserves the kept side of a pair, both sides of the pair stay queued.
- A line that only a ring reserves is queued with the ring (`tests/test_correlator.py:753`).

For #298 and #232: accounts in `postings` are path tuples, as `staging.load_splits` returns
them (`staging.py:459`), while `source_account` is colon-form. A row whose account is in
neither `sources` nor `unmapped` raises `ValueError` (`correlator.py:327`). That #298 is the
screen's issue is inferred from the brief and `split-lineage.json`.

## Ruled out

- **Only adding tests.** That would have closed the finding with the smallest diff. I still
  merged the doubled step, for the reason above. The cost is the 35 added and 56 removed lines.
- **Shipping the second version as a test.** It is 110 lines of rules that would have to change
  with every change to §7, and it catches nothing extra: the 80 cases already catch all 43
  hand-written breaks below.
- **Other ways to treat an amount outside 64-bit cents** (round 2). Cutting it to 2⁶³ − 1
  reserves an amount a real line can have. Catching the error loses the batch's reservations.
  Queueing the debit needs a reason the brief does not have. Storing text needs a schema
  version, for reservations nothing can match.

## Verification

- `engine/nox.sh gate` on the final tree: all 8 sessions green, 3,471 passed (Python 3.14).
- Python 3.11, 3.12 and 3.13: 277 passed on each, for the five test modules nearest the
  change. Only ch.5 and the threat model were edited after that run.
- `engine/scripts/run-verify.sh` on this `patch.diff`: **C4 PASS**, 80 of 182 red without the
  fix, all in `tests/test_correlator.py`. I pointed `PDCA_DEPS_STAMP` at a copy, because the
  instance `.venv` is read-only to me.
- The patch applies to a clean `a456d54` and gives the tested files byte for byte.
- `gitleaks` finds nothing in the patch or the seven files. I had 8.21.2, and the commit hook
  pins 8.30.1.
- Speed: a chain of 4,000 rows takes 0.42 s (round 3: 0.64 s). One ambiguous group of 2,000
  takes 0.25 s (round 3: 0.20 s).
- **Not run:** `C4-testenv-collect`, which needs Docker, and the commit hook itself.
- Round 2 saw `test_hostile_staged_text_renders_its_row_on_one_line` fail once, cause unknown.
  It passed in all three of this round's gate runs. If C4-ci fails there, look at it first.

## Refuting my own test

**(a) Genuine red? Yes.** With the production changes reverted, all 80 cases fail. They all
fail for the same reason, though: `TransferRow` does not exist. That proves only that the pass
is missing. So I also broke one rule at a time in the finished code, 43 ways by hand. Round
3's tests missed 13 of them, and this round's miss none:

| Rule broken | Failing tests, round 3 | Now |
|---|---|---|
| **reservation for the first account only** (adversary) | 0 | 7 |
| **only the first reservation of a kept row stored** (adversary) | 0 | 2 |
| **counterparts sought in the first account only** (adversary) | 0 | 5 |
| reservation / counterparts for the last account only | 0 / 0 | 6 / 5 |
| only a row's first reservation can queue a line | 0 | 7 |
| two credits count as a pair | 0 | 1 |
| losing side released when a third row reserves the kept one | 0 | 1 |
| a line that cannot be booked is queued by a reservation | 0 | 2 |
| no reservation in an account that cannot be booked | 0 | 1 |
| the write commits what the caller wrote before it | 0 | 1 |
| reservations read in no order / by proposal ID only | 0 / 0 | 1 / 1 |

The faults of rounds 1 and 2 are among the 43 and are still caught. A script made 2,919 more
changes, and 12 went unnoticed. I checked each of the 12: none changes a result or which
reservations are stored. Five, for example, swap dictionaries that have the same keys.

**(b) Production path? Yes.** Every case calls the real `correlator.correlate_transfers` with
a real SQLite store under `tmp_path`, and the reservations are read back from that store.
Nothing is mocked.

**(c) Fixture includes the fault? Yes.** The two-account rows carry both legs, with a staged
line in each account. Ineligible and unmapped rows, the −2⁶³ debit and the lines at the
calendar's ends are in the input, the last two next to an unrelated row that must still be
decided. The transaction test fails the caller after the pass has written. All data is
synthetic.
