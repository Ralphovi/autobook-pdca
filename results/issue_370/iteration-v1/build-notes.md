# Build notes: issue 370, the current gate decides the offer

Base: `$PDCA_WORKTREE` at `97494d5` (`pdca-integration/main-rd4b66dd173f6-b370`, that is
`main` plus the folded 289, 355, 361 and 364). `patch.diff` is the diff against that tip.
Line numbers below are in the patched worktree.

## The change

`review-file` now runs the FX-leg gate again over each listed row. That one result feeds the
`FX gate:` comment, the offer (`fx_ground`), the marks and `reviews.gate_results`. Nothing new
is written to `proposals`.

`src/autobook/pipeline/review_file.py`:
- `:1354` `_legs_now` (new). With proposed postings it gates those. Without any, it gates
  the accounts and currencies of the stored legs (brief, *Decided at Plan*).
- `:1347` `_parts` (new): the proposed postings, shared with `_confirming`.
- `:1324` `_open_on` (new), also used by `_unbookable` (`:1340`).
- `:1383` `_confirming` takes the excluded accounts from `row.fx_legs`, now the current result.
- `:1405-1461` `_with_entries` replaces `fx_legs`, derives `fx_ground` from it and sets
  `released`.
- `:362` `ReviewRow.released`: the gate held the row at `propose` and holds nothing now.
- `:780-783` `_may_be`: case 8. With `released` and no line that takes `m`, the comment says
  to run `propose` again (`_SEARCH_AGAIN`, or `_CONFIGURE` for an unconfigured source).
- `Confirming.stale` and "a leaves the row as it is until ..." are removed. With the record
  holding the current result, `stale` could no longer be true where `_creates` read it.
- Docstrings `:11-18` and `:1150-1151`.

`src/autobook/pipeline/fx_gate.py:11-12`: docstring names `review-file` as a caller.

`docs/design/architecture/05-building-block-view.md:1821-1823`, `:2001-2017`, `:2099-2102`.

## One rule that is not in the brief: accounts not open on the row's date

`decide` gates every saved posting. `propose` leaves a not-open part of a kept edit out of
the gate (`disposition._edited`, the `barred` set). Neither simple choice works:

- **Gate every proposed posting**: a kept edit into a closed account with no currency gains an
  `FX gate:` line without any change since `propose`. That breaks case 6.
- **Gate only open accounts**: an account closed after `propose` loses its comment, and `a` on
  it changes from exit 5 to "left out", exit 0. That is a regression.

So a not-open account is gated only where a stored leg names it (`_legs_now`). One guard test
pins each side. I ran both wrong filters as mutants, and each fails exactly its guard.

The one state left over needs two changes: an account that `propose` did not hold is later
closed **and** given currencies that would hold it. The review shows no leg for it, and `a` is
left out with exit 0, as today. The comment still asks for another account.

## Other choices

- `may_be_in_ledger` still goes by the **stored** legs (`_from_staging`). It depends on what the
  queue reason says, and that reason is staging's. Following the new legs would send the row of
  case 8 to `_booked_beside`, whose comment says creating books it again.
- `Gates.fx_leg` stays as recorded. Pre-marking already bars any row with current legs.
- A row staged before staging version 6 (`fx_gate` NULL) is now gated too. Its review can show
  an `FX gate:` line that it does not show today, without any change to the books. This follows
  the invariant, and `decide` would have left such an `a` out anyway.
- Rejected: storing the new result in `proposals.fx_gate`. It is out of scope.

## Tests changed because they contradicted the criterion

- `tests/test_review_candidates.py:1865`, "proposed to an account of any currency since": the
  comment is now "a books the line again" and `a` is approved (was "left as it was", exit 0).
- `tests/review_file_cases.py`: the four C231 parts map to
  `test_an_offered_match_shows_the_gate_on_what_is_proposed_now`, and `STORED_GATE` is gone.
- `tests/test_review_file_cases.py`: `STORED_GATE` entry removed, `OPEN_PARTS` 377 to 373.

New tests are at `tests/test_review_candidates.py:2663` to the end. The shipped
`tests/test_review_candidates.py` is also part of `patch.diff`, as are the two other test files.

## Refuting the tests

**(a) Genuine red?** Yes. I reverted the `src/` and `docs/` hunks with
`git apply -R --exclude='tests/*'` and ran `test_review_candidates.py` and
`test_review_file_cases.py`: **15 failed, 194 passed**. With the fix back: **209 passed**.
The 15 are the changed parametrized case and the new tests for cases 1-5, 7 and 8. Three new
tests pass both ways by design: the case 6 row and the two closed-account guards.

**(b) Production path?** Yes. Every new test goes through `autobook.cli.main` (`propose`,
`review-file`, `decide`) with a real Beancount ledger, configuration and staging store in
`tmp_path`. Nothing is mocked. As the brief says, case 5 and the existing offered-match test
set the proposal with SQL, because `propose` writes none on a matched row.

**(c) Fixture includes the fault?** Yes. Each test makes the change (`open` currencies, the
configured currencies, a `close`) between `propose` and `review-file`, with no second `propose`
except where case 8 asks for one.

**Case 6, checked beyond the existing tests:** I temporarily logged every listed row whose
recomputed legs differ from the stored ones across the whole suite (5036 tests), then removed
the logging. Every difference came from a test that changes the chart, the configuration or
staging after `propose`.

## How it was run

- `nox -s gate` through `engine/nox.sh`, on the final tree: all 8 sessions pass (fmt, lint,
  types, test-3.14 with 5036 passed, licences, typos, docs). I set `AUTOBOOK_REPO` in place of
  `PDCA_WORKTREE`, so the script's `git add --intent-to-add` would not pick up the sandbox's
  placeholder files.
- **`run-verify.sh` did not complete here (exit 77).** It starts the paperless test
  environment because `tests/test_review_file_cases.py:329` contains the string
  `"not live_paperless"`, which its `grep -w live_paperless` matches. Docker could not build in
  my sandbox (`~/.docker` is read-only). The red and green legs above use the project's nox
  runner instead. No test in this bundle needs paperless. If Check's environment cannot start
  the test environment either, C4-verify will read UNVERIFIABLE for that reason alone.
  (The script also writes a lock next to `.venv/.autobook-deps.json`; I pointed
  `PDCA_DEPS_STAMP` at a copy in `$TMPDIR`.)

## For the PR description

The brief asks the PR to say it also settles the #350 item "`review-file` shows a stale
FX-leg gate result" (case C231). On purpose, case 8 gives up an `m` that `main` accepts until
the next `propose`.
