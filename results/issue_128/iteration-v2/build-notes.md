# Build notes: issue 128, FX-leg gate at proposal and `decide` (iteration 2)

Design: proposal 0005 §7 and §12. `path:line` is on the target branch with the patch applied
(worktree base `35f2f3c`, "pdca-integrate: issue_320").

This iteration starts from the first attempt's patch, which applied cleanly to the same base.
Its design was not rejected; the carry-forward lists implementation findings. I read the first
attempt's patch, notes, reviews and gate results, because the carry-forward cuts the findings
off and points there.

## Result

- `engine/nox.sh gate`: green. fmt, ruff, mypy, 3942 tests (15 deselected), licences, typos, docs.
- `engine/scripts/run-verify.sh`: **C4 PASS**. 1127 tests pass with the fix; 141 of them fail
  with the production hunks reverted; no collection or setup errors.
- The brief's precondition holds: `correlate_transfers` takes eligibility and says
  "counterpart not bookable", and `match_existing` can be called again in one run.

## What this iteration fixes

1. **`a` created beside a conversion the user had booked.** The search queues such an entry
   itself, without a claim key, so the first attempt never looked at it. `MatchResult` now
   carries the one free candidate also where the line is queued
   (`src/autobook/pipeline/correlator.py:91`, `:152`; not compared, so the search's answers
   are unchanged). `held_back` (`src/autobook/pipeline/disposition.py:256`) holds it where it
   moves more than one currency (`correlator.py:187`; 0005 §7: *any* such candidate needs
   `m`), or where the gate holds its postings or the row's own.
   Checking the "more than one currency" reason alone would have left the same hole for a
   trade-evidence entry into a held account, which can occur today (a price in a currency of
   no source). That case is tested too.
2. **Net movement.** `held_legs` (`src/autobook/pipeline/fx_gate.py:113`) sums per account and
   currency and skips a zero sum. All callers pass amounts. Tested on a match and on a split
   the user writes.
3. **The note told the user to book lines already booked.** `out_of_scope_count`
   (`src/autobook/staging.py:1528`) returns two numbers, and `src/autobook/cli.py:511` prints
   "book them by hand" only for lines the search found nothing for. Lines an entry may
   already cover get their own note: "may be in the ledger already; check before you book them
   by hand". On an `out_of_scope` row `match_held` therefore covers any search result, several
   candidates included (`disposition.py:441`).
4. **The "left as it was" notice.** `_left_out` (`src/autobook/pipeline/decide.py:550`): an
   approved row is said to be still approved, with the way to withdraw it (`?` in the same
   file). The test follows that advice through to the end. A skipped or rejected row is not
   sent to a new review either, because none lists it.
5. **Untested behaviour.** Each of the five mutants the review named now fails a test:
   `may_premark`, stale rule, kNN's discarded account, a line of M into a EUR account that is
   not a source, and `match_held` raising the revision. So do the mutants I made of this
   iteration's own changes.
6. **Minor: a removed source lost its result.** `_kept` (`disposition.py:457`, `:472`) keeps
   the stored result where staging holds no postings to gate again.

Two more, found while doing these:

- **A dropped row is searched once more by itself** at the end (`disposition.py:560`). Before,
  the code only asked whether its own entry was taken, so a row could be created beside a
  *second* fitting entry that the repeated search had freed. This replaced the bookkeeping of
  taken entries.
- **Case 12, first run after the upgrade.** With fix 1, a payment abroad (EUR paid, GBP
  expense) sets `match_held` in one-currency books too. On a row whose `fx_gate` was NULL this
  does not raise the revision (`staging.py:1359`). It is safe because `decide` reads
  `match_held` from the row, not from the review.

## The rest of the change

- **Gate:** `src/autobook/pipeline/fx_gate.py:84-150`, pure and callable with plain values, so
  #38 can use it. `decide` cannot import `disposition` (numpy, scikit-learn).
- **`propose`:** `disposition.py:112` (`CLASSIFIER_VERSION` 3), `:308` `_results`, `:397`
  `_gated`, `:422` `_disposed`, `:499` `_search`, `:566` `_transfer_rows`, `:795` `_hold`
  (only the hold for a source of several currencies is left of #232's).
- **Engine:** `src/autobook/pipeline/rules.py:616`, `:650`, `:704`, `:807`: the discarded
  destination, as evidence only.
- **Staging:** `src/autobook/staging.py:114`, `:293`, `:736` (version 6), `:540`, `:551`,
  `:939`, `:951`, `:1326`, `:1510`.
- **Review file:** `src/autobook/pipeline/review_file.py:312` (`Refs #260`), `:769`.
- **`decide`:** `src/autobook/pipeline/review_parser.py:99-103`, `:886`, `:959`;
  `src/autobook/pipeline/decide.py:128`, `:242`, `:286`, `:598`; `src/autobook/cli.py:693`.
- **Documents:** `docs/design/architecture/05-building-block-view.md:1555`, `:1627`, `:1745`,
  `:1856`, `:2426`, `:2531`, `:2840`; `09-build-order-and-roadmap.md:49`;
  `.oss-scanner/threat_model.md`.

## Choices worth a look

- **Two notes on standard error, not one number.** Saying nothing about a line that some
  entry fits would hide a line whose fitting entry belongs to another payment. The second
  note stays until the entry can be confirmed (#299). To drop it, delete the
  `if may_be_booked` block in `cli.py` (7 lines).
- **A payment abroad booked by hand now bars `a`**, in one-currency books too. 0005 §7 says
  any candidate with more than one currency, "however it balances". The row was queued before
  as well; only `a` is stricter.
- **All held matches of a round are dropped together**, so the result does not depend on the
  order of the rows.
- **`match_held` is its own column**, because another reason can stand in `queue_reason`.

## Existing tests changed

Schema 5 to 6 and the two columns: `test_admission.py`, `test_staging.py`,
`test_store_binding.py`, `test_rule_staleness.py`, `test_rules_accept.py`. `fx_gate` listed in
`test_skeleton.py`. `test_review_file.py`: a held leg alone bars `a`.
`test_propose_classify.py`, `test_propose_correlate.py`: rows #232 queued for a destination's
currencies are now `out_of_scope` or "possible FX leg", and approvals `decide` now refuses are
set with SQL.

## Refuting my own test

**(a) Genuine red? Yes.** With the production hunks reverted, 79 of the 87 tests in
`tests/test_fx_gate.py` fail. The other eight are guards:
- `test_books_of_one_currency_are_as_before` (case 12, green on both legs by design);
- `test_typing_over_to_an_expense_is_accepted`,
  `test_a_split_part_typed_over_to_an_expense_is_accepted`,
  `test_propose_says_nothing_of_lines_it_can_book`,
  `test_an_ordinary_entry_that_is_trade_evidence_does_not_bar_a_create`;
- `test_postings_that_cancel_out_in_an_account_are_no_leg` and
  `test_split_parts_that_cancel_out_do_not_hold_the_row`: the base has no gate to be too
  strict. They fail when the zero-sum rule is taken out;
- `test_a_result_that_changed_since_the_last_run_is_a_new_revision[possible]`: the base's
  currency check already changes the row, so this variant does not bind the gate.

A few of the 79, and some of the 141, fail only because the column or schema version is
missing, for example `test_an_account_of_the_lines_currency_only_is_not_held`.

**(b) Production path? Yes.** `propose`, `review-file` and `decide` run through `cli.main`,
and staging is read with SQL. Nothing of the gate is mocked. SQL writes only set up earlier
state: approvals the kNN learns from, and a version 5 store.

**(c) Fixture includes the fault? Yes.** The books hold a GBP source, a source of two
currencies, accounts opened GBP only, with no currency and with several, an admitted GBP
statement of a source later narrowed to EUR, and real conversions as match candidates.

## Limits

- **Several candidates:** an "ambiguous match" row still takes `a`, conversions among the
  candidates or not. The brief's case 7 covers exactly one candidate, and the review shows
  none before #299.
- Apply does not run the gate (#38). Approvals made before this change stay approved.
- Clearing accounts are an empty input until #127.

## For sign-off

- **NEEDS-HUMAN** (brief, *Open questions*): candidate lines are #299; the apply-time gate moves
  to #38, whose text should name it; an edit to an account of unknown currency is kept but not
  proposed again; the reading of the deferred "counterpart screening".
- **NEEDS-HUMAN** (brief, *Impact*; INTEGRATION §4): what may be approved changes in
  one-currency books too. This includes hand-booked transfers to an account whose `open` names
  no currency: they are no longer matched automatically. Case 7 and 0005 §7 require it, but
  the brief's *Impact* does not mention it. Naming the currency in the `open` clears it.
- Follow-ups for the review-file specification: R3 approves an `a` with no `shown` "as usual"
  (`:688-691`), which holds for searches only (#197); L1 does not name the unchanged "possible
  FX leg" refusal (#219).
- The PR should say `Refs #128` and `Refs #260`, not `Closes`, unless you agree that the two
  parts left have moved to #38 and #299.

## Environment

- `run-verify.sh` ran with its own `PDCA_DEPS_STAMP` setting pointed at a copy of the
  instance's record in `$TMPDIR`, since the instance `.venv` is read-only to me.
- The gate's sessions fetched packages from PyPI.
- Helper scripts for edits and mutants are in `$TMPDIR`, not in the worktree. Each mutant was
  reverted, and the final tree is identical to `patch.diff`.
- Nothing was committed, pushed or opened. Two new files are marked intent-to-add in the
  worktree index, so that `git diff` includes them.
