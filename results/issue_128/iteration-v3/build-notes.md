# Build notes: issue 128, FX-leg gate at proposal and `decide` (iteration 3)

Design: proposal 0005 §7 and §12. `path:line` is on the target branch with the patch applied
(worktree base `35f2f3c`, "pdca-integrate: issue_320").

This iteration starts from iteration 2's patch, which applied cleanly to the same base. Its
design was not rejected. I read its patch, notes and reviews because the carry-forward
shortens the findings and points there.

## Result

- `engine/nox.sh gate`: exit 0, every session green: 3963 tests passed, 15 deselected.
- `engine/scripts/run-verify.sh`: **C4 PASS**. 1148 tests pass with the fix; 161 of them fail
  with the production hunks reverted; no collection or setup errors.
- The brief's precondition holds: `correlate_transfers` takes eligibility and says
  "counterpart not bookable", and `match_existing` can be called again in one run.

## What this iteration fixes

1. **A source removed from the configuration.** Its rows were not searched, and an
   `out_of_scope` row kept its old proposal, so `propose` said "book them by hand" for a
   booked line, and a corrected rule left the row hidden.
   - Such rows are now searched, but only to learn whether an entry may be their line. They
     are never matched and claim nothing (`src/autobook/pipeline/disposition.py:515`
     `_search`, `:153` `_Searched`). `existing` answers for any account, so no contract
     changes.
   - An `out_of_scope` one is classified again (`:220`, inner `gated`). It stays out while the
     gate excludes it (`:454`), otherwise it is queued with what the rules say now. 0005 §7
     asks for this on every run. The reason to keep old proposals (the ledger's history of a
     removed source is not read) concerns kNN; a rule decided these rows.
   - Other rows of a removed source keep their proposal as before (`:483` `_kept`), but
     `match_held` now follows the ledger instead of keeping the last value.
2. **A guess beside a conversion says "possible FX leg".** The gate's reason now goes before
   the search's (`:437` `_disposed`).
3. **The review says that a held row may already be in the ledger.** `match_held` reaches the
   renderer (`src/autobook/staging.py:401`, `:1518`), which writes one fixed comment
   (`src/autobook/pipeline/review_file.py:99`, `:529`, `:820`). It appears where the queue
   reason does not speak of the entry: on a row the gate holds and on one of a removed source.
   Elsewhere it would change the review of one-currency books (case 12).
4. **Untested behaviour.** Each line the adversary named now fails a test when broken, or is
   gone (the split-to-account step in the old `_kept`).

## Mutants

I made 26 mutants, one at a time. Six survived at first; five of them led to a change:

| Survivor | What I did |
| --- | --- |
| the new review comment shown on every held row | added an assertion: where the reason tells of the entry, there is none |
| clearing accounts held | added a direct test of the gate (no command can name one before #127) |
| a held row left eligible for pairing | added a test: excluded by an account that is not a source |
| a held row's postings hidden from pairing | added a test: a guess that validation discarded |
| skip for a removed source of several currencies | removed the guard; no state reaches it |

The sixth still survives: `Gates.fx_leg` in `_from_staging` (`review_file.py`) has no visible effect
until the other gates are recorded (#46). `may_premark` checks the held legs itself, tested.

## The rest of the change

- **Gate:** `src/autobook/pipeline/fx_gate.py:94`, `:113`, `:142`: pure and callable with
  plain values, so #38 can use it. `decide` cannot import `disposition` (numpy, scikit-learn).
- **`propose`:** `disposition.py:412` `_gated`, `:329` `_results`, `:590` `_transfer_rows`,
  `:819` `_hold`.
- **Search:** `src/autobook/pipeline/correlator.py:92` (the one free candidate, not compared),
  `:188`; `:53` holds the "not configured" text, which the renderer needs without numpy.
- **Engine:** `src/autobook/pipeline/rules.py:650`, `:702`, `:805`: the discarded destination,
  as evidence only.
- **Staging:** `src/autobook/staging.py:293` (version 6), `:541`, `:956`, `:1361`, `:1529`.
- **`decide`:** `src/autobook/pipeline/review_parser.py:886`, `:959`;
  `src/autobook/pipeline/decide.py:242`, `:286`, `:550`, `:596`; `src/autobook/cli.py:511`,
  `:693`.
- **Documents:** ch.5 (*Disposition*, *FX-leg gate*, *Review file*, the `proposals` table),
  ch.9 order 7, `.oss-scanner/threat_model.md`.

## Choices worth a look

- **"possible FX leg; ambiguous match".** Where the gate holds a row and the search found
  several entries, the reason names both. Several entries do not bar `a` (#299), so with the
  gate's reason alone nothing would warn the user.
- **An excluded row of a removed source is listed or not depending on when it was excluded.**
  One that was `out_of_scope` before stays so. One first seen after the removal is queued as
  "the source account is not configured", with the gate's result barring `a`.
- **Two notes on standard error, not one number:** lines to book by hand, and lines an entry
  may already cover. To drop the second, delete the `if may_be_booked` block in `cli.py`.
- **A payment abroad booked by hand bars `a`** in one-currency books too: 0005 §7 says any
  candidate that moves more than one currency.
- **`match_held` is its own column**, because another reason can stand in `queue_reason`.

## Existing tests changed

Schema 5 to 6 and the two columns: `test_admission.py`, `test_staging.py`,
`test_store_binding.py`, `test_rule_staleness.py`, `test_rules_accept.py`. `fx_gate` listed in
`test_skeleton.py`. `test_review_file.py`: a held leg alone bars `a`.
`test_propose_classify.py`, `test_propose_correlate.py`: rows #232 queued for a destination's
currencies are now `out_of_scope` or "possible FX leg", and approvals `decide` now refuses are
set with SQL. This iteration changed none of these files further.

## Refuting my own test

**(a) Genuine red? Yes.** With the production hunks reverted, 99 of the 108 tests in
`tests/test_fx_gate.py` fail. The other nine are guards against a gate that is too strict,
which the base cannot be:
- `test_books_of_one_currency_are_as_before` (case 12, green on both legs by design)
- `test_typing_over_to_an_expense_is_accepted`
- `test_a_split_part_typed_over_to_an_expense_is_accepted`
- `test_a_result_that_was_shown_does_not_hold_an_edit_of_another_part`
- `test_propose_says_nothing_of_lines_it_can_book`
- `test_an_ordinary_entry_that_is_trade_evidence_does_not_bar_a_create`
- `test_postings_that_cancel_out_in_an_account_are_no_leg`
- `test_split_parts_that_cancel_out_do_not_hold_the_row`
- `test_a_result_that_changed_since_the_last_run_is_a_new_revision[possible]` (the base's
  currency check already changes the row)

Some of the 99 fail only because a column or the new module is missing. The mutants above are
the stronger evidence for this iteration's fixes.

**(b) Production path? Yes.** `propose`, `review-file` and `decide` run through `cli.main`, and
staging is read with SQL. Nothing of the gate is mocked. The one test that calls the gate
directly is the clearing-account one. SQL writes only set up earlier state.

**(c) Fixture includes the fault? Yes.** The books hold a GBP source, a source of two
currencies, accounts opened GBP only, with no currency and with several, real conversions as
match candidates, and sources that leave the configuration before and after an entry turns up.

## Limits

- **Several candidates** still take `a` on a queued row, conversions among them or not. Case 7
  covers exactly one candidate; deferred to the human.
- **A held row the user skipped** keeps `match_held`, since `propose` reads `pending` rows
  only; deferred to the human.
- An ordinary entry beside a row of a removed source does not bar `a`, as on the base.
- Apply does not run the gate (#38). Approvals made before this change stay approved.
- The repeated search can grow about cubically with many same-amount lines held by the gate
  (the security review measured 36 s for 800, rated Low). Not changed.

## For sign-off

- **NEEDS-HUMAN** (brief, *Open questions*): candidate lines are #299; the apply-time gate moves
  to #38, whose text should name it; an edit to an account of unknown currency is kept but not
  proposed again; the reading of the deferred "counterpart screening".
- **NEEDS-HUMAN** (brief, *Impact*; INTEGRATION §4): what may be approved changes in
  one-currency books too. This includes transfers already booked by hand to an account whose
  `open` names no currency: they are no longer matched automatically. Case 7 requires it, but
  *Impact* does not mention it, and the PR should. Naming the currency in the `open` clears it.
- Follow-ups for the review-file specification: R3 approves an `a` with no `shown` "as usual"
  (`:688-691`), which holds for searches only (#197); L1 does not name the unchanged "possible
  FX leg" refusal (#219).
- The PR should say `Refs #128` and `Refs #260`, not `Closes`, unless you agree that the two
  parts left have moved to #38 and #299.

## Environment

- `run-verify.sh` ran with `PDCA_DEPS_STAMP` pointed at a copy of the instance's record in
  `$TMPDIR`, since the instance `.venv` is read-only to me.
- The nox sessions fetched packages from PyPI.
- Helper scripts are in `$TMPDIR`. Each mutant was reverted, and the worktree is identical to
  `patch.diff`.
- Nothing was committed, pushed or opened. The two new files are marked intent-to-add in the
  worktree index, so that `git diff` includes them.
