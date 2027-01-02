# Build notes: issue 370 (iteration 3)

"base" lines are the worktree base `97494d5` (`main` with 355, 361 and 364 folded in), so they
differ a little from the brief's `7d10819`. "new" lines are after the patch. I started from the
patch of iteration 2 and read that attempt's findings; what its review accepted is unchanged.

## For sign-off: one design decision to confirm

`propose` now records one more fact, which the brief did not ask for. For a kept edit into an
account that is not open, `propose` lets the gate pass the account by and queues the row
`account-not-open`. It now also stores the leg the gate would hold there, marked
`"passed_over": true`, in `proposals.fx_gate`.

- **Why.** Without it, two histories leave the same staging: a part that was closed and of another
  currency at `propose` (case 6: the review must not change) and one that became so afterwards
  (cases 3 and 4: `full` and exit 5). Iteration 2 had to guess and got the second one wrong.
- **The open question it settles.** The sign-off list still asks whether to keep this fact or to
  relax case 6. I kept the fact, because then both cases hold. Going the other way means removing
  the record (about 50 changed lines in `staging.py` and 25 in `disposition.py`) and accepting that
  an unchanged review of such a row changes.
- **Scope.** The brief leaves out "storing a new gate result (only `propose` writes staging's)".
  I read that as: `review-file` must not write one, and it does not. Please check that reading.
- **Effects.** No schema change, no queue reason and no disposition changes. Such a row's revision
  goes up once, at the first `propose` after the upgrade. Until that `propose`, a review of a row
  staged by the old version shows the leg and refuses `a`, which is the safe side.

## What changed and why

Cause: `_from_staging` (base `review_file.py:1142`) took the gate's legs from staging, and the
comment, the offer (`fx_ground`, base `:1403`), the marks and `gate_results` (base `:1107`) read them.

- `_held_now` (new `review_file.py:1354`, used at `:1449`) runs the gate under the loaded chart, the
  configuration and staging's currencies, and its result replaces the stored legs. Comment, offer
  and record all read that one result.
- A row without a proposal is gated on the accounts and currencies of its stored legs (cases 6, 7).
- A leg `propose` passed over is left out only while it is the same leg and its account still not
  open. Written at `disposition.py:820` and `:726`, stored and read at `staging.py:577`, `:607`, `:616`.
- `_may_be` (new `review_file.py:771`): where neither the row nor the entry is held any more, the
  comment sends the user to `autobook propose` (case 8), or to the configuration first.
- `Confirming.stale` and its sentence are gone (base `:307`, `:727`): it could never be true now.
- `may_be_in_ledger` still follows the stored legs (base `:1191`), so the row of case 8 does not fall
  to `_booked_beside`.
- Docs: ch.5 (*FX-leg gate*, *Review file*, the schema) and the threat model.
- `STORED_GATE` is removed, its four C231 parts name the new test, `OPEN_PARTS` is 373 (was 377).

## The carry-forward of iteration 2

1. **Kept split, one part closed at `propose`, another closed and ineligible since.** Now `full`, the
   comment and exit 5: `test_a_closed_part_of_a_kept_split_hides_no_other`. The single-account
   variant (closed at `propose`, currency changed since) is fixed too:
   `test_a_closed_account_of_a_kept_edit_is_judged_once_its_currencies_change`.
2. **Docs claimed too much.** Ch.5, the threat model and the module docstring of `review_file.py`
   are rewritten to what the code does.
3. **Two untested conditions.** That filter is gone. Its two cases are in the split test above
   ("closed": held at `propose`, then closed; "another currency": still open).
4. **Case 8 with the source no longer configured.** The comment now says to configure the source,
   run `propose` and review again. The test follows the advice and ends in the match.

## What stays as it was

An unchanged `a` on a row whose passed-over leg is still the same exits 0 with "left as it was". That is
today's behaviour: `decide` judges the leg and finds it was not shown. Nothing is approved. Changing
it means changing an unchanged review (case 6) or `decide` (out of scope).

## Changed existing test

`test_the_comment_of_an_offered_match_says_what_a_does`, row "proposed to an account of any currency
since", pinned the removed sentence and "left as it was". It now expects "a books the line again"
and an accepted `a`, as the brief decided.

## Ruled out

- **Guessing which part was closed at `propose`** (if one closed part explains the code, judge the
  others). No storage needed, but it changes the unchanged review of a split with two closed parts.
- **Keeping the fact in `human_correction`.** `decide` rebuilds and compares that record, and tests
  pin its exact content.
- **A new column.** It needs schema version 8 and an upgrade step; a marked leg needs neither.
- **`_confirming`'s computation as it was:** empty for a row without a proposal (the brief).

## Refuting the test

- **(a) Genuine red? Yes.** With the three `src` files reverted, 26 of the 186 tests in
  `tests/test_review_candidates.py` fail on assertions, none on import; all pass with the fix. Of the
  new cases two also pass without it, as guards: "unchanged" in
  `test_a_row_without_a_proposal_is_gated_on_its_stored_legs`, and "closed" in the kept-split test,
  where the base shows the stored leg. I also broke single conditions of the fix: the reopened account,
  the changed currency, the use of the record, the unconfigured source and the entry that still takes
  `m`. Each turned at least one test red.
- **(b) Production path? Yes.** The tests run `propose`, `review-file` and `decide` through the CLI on a
  real Beancount file and staging store. SQL sets only a matched row's proposal (case 5 allows it) and
  the record of a kept edit, which `propose` then reads.
- **(c) Fixture includes the fault? Yes.** Each test changes the real `open`, `close` or configuration
  between `propose` and `review-file`, and the main ones assert the stored state first.

## Runs

- `engine/nox.sh gate`: success (fmt, lint, types, 5048 tests on Python 3.14, licences, typos, docs).
  Afterwards I only rewrapped two documentation paragraphs and ran typos and docs again.
- Four affected test modules also pass on Python 3.11 (606 tests). 3.12 and 3.13 were not run.
- The `live_paperless` tests (15) were deselected, as in the gate.
- The repository's commit hooks (gitleaks, machine-local files) were not run, as nothing is committed.
- `nox.sh` printed that it could not mark new files as tracked: it met the sandbox's `.claude/*`
  placeholders. The patch adds no file, so the docs link check is not affected.
