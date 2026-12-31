# Build notes: issue 128, FX-leg gate at proposal and `decide` (iteration 5)

Design: proposal 0005 §7 and §12. `path:line` is on the target branch with the patch applied
(worktree base `35f2f3c`, "pdca-integrate: issue_320"). This round keeps iteration 4's design
and patch and fixes the four points of its sign-off. What that sign-off left open is
untouched.

A *held line* below is a bank line that the gate does not let Autobook book, because the money
would go into an account in another or an unknown currency.

## Result

- `engine/nox.sh gate`: exit 0. 4161 tests passed, 15 deselected.
- `engine/scripts/run-verify.sh`: **C4 PASS**. 1599 tests pass with the fix, and 346 of them
  fail with the production hunks reverted. No collection or setup errors.
- The full suite also passes on Python 3.12 and 3.13. On 3.11 two tests fail, and they fail on
  the base too (*Environment*).
- gitleaks finds nothing in the patch (8.21.2 here; the commit hook pins 8.30.1).

## The four points

### 1. One approval books one line

For each approved row, `propose` now picks the one line of the other account that the row
books (`src/autobook/pipeline/disposition.py:680`). Iteration 4 took every held line of that
amount. The order of choice (`:797`):

1. A line that leads back to the approved row's account. The two are the sides of one
   transfer, so it does not matter which of them the user approved.
2. An ordinary line of that amount that nothing else books.
3. A held line of that amount.

Between equals the nearest day counts, then the earliest. Several approved rows each take a
line of their own (`:838`, `:851`). Every other held line stays as the gate has it, so one
that a deciding rule leads to G stays `out_of_scope` and in the number of lines to book by
hand. The choice is used at `:508`, `:528` and `:897`; the lines come from one new query
(`src/autobook/staging.py:999`).

A matched or approved line already has an entry of its own. It is another approved row's line
only where the two are one transfer entered twice (`:734`, `:769`, `:777`). A matched line
leads where its entry goes, not where its rule would send it (`:673`).

In `tests/test_fx_gate.py`, your three cases are at `:1061`, `:1116` and `:1139`, the last two
with either side approved. Iteration 4's correct case is at `:927` and `:1440`.

### 2. A replaced approval is withdrawn

Where the gate leaves an approved row out, `decide` compares the postings the file saves with
the approved ones (`src/autobook/pipeline/decide.py:257`). If they differ, the row becomes
`pending`, its approval is cleared (`:248`) and standard error says so (`:563`, `:614`). If
they are the same, it stays approved as before. Your case is at `tests/test_fx_gate.py:2098`,
with the `open` changed to GBP and to no currency.

### 3. A split is gated whatever is wrong with another part

The engine now reports a split that it queues for any unusable part, and names the parts that
no currency would make usable (`src/autobook/pipeline/rules.py:627`, `:807`). The gate looks at
all the others (`src/autobook/pipeline/disposition.py:481`). Tests:
`tests/test_fx_gate.py:584`, `:613`.

### 4. The five untested behaviours

Each mutant you named, put into iteration 4's source, makes only these tests fail in addition:

| Mutant (line in iteration 4) | Test in `tests/test_fx_gate.py` |
| --- | --- |
| `review_parser.py:916`, `found != shown` to `not found <= shown` | `:2059`, a held leg that is gone since the review |
| `review_parser.py:922` (the sign-off's `:925`), to `typed_over and found != shown` | `:1959`, an edit that takes one of two shown results away |
| `rules.py:806`, `in problems` to `problem ==` | `:584`, `[rule-last-gbp-only]` and `[guess-last-gbp-only]` |
| `correlator.py:175`, no candidate with the duplicate-ID reason | `:1788`, `[_written_twice]` |
| `correlator.py:180`, no candidate with the unverified reason | `:1788`, `[_unverified_elsewhere]` |
| `decide.py:92`, `left_out` removed from `_RECORDS_NOTHING` | `:2244` |

## For sign-off

- **NEEDS-HUMAN**, left open at iteration 4 and not changed here:
  - An entry booked by hand into an account whose `open` names no currency is no longer
    matched automatically, in books of one currency too. That is wider than the brief's
    *Impact* says. Naming the currency in the `open` clears it. The PR should say so.
  - Until #299 the user sees only the number of held-back lines.
  - Parts of the issue are delivered by #38, #299 and #317.
- **NEEDS-HUMAN** (brief, *Open questions*): candidate lines are #299; the apply-time gate moves
  to #38, whose text should name it; an edit to an account of unknown currency is kept but not
  proposed again; the reading of the deferred "counterpart screening".
- **A rule of this round to check.** Where an ordinary line and a held one fit an approval, the
  ordinary one counts as booked. The pairing already queues it as "pending transfer" behind
  that approval, so taking the held one too would count one approval twice. The held line
  stays in the number to book by hand until the user decides the ordinary one.
- **Deferred by the driver, not changed:** a row that fits several hand-booked conversions still
  takes `a`; a held row the user skipped keeps `match_held`; the record of the prior-art search.
- Follow-ups for the review-file specification: R3 approves an `a` with no `shown` "as usual"
  (`:688-691`), which holds for searches only (#197); L1 does not name the unchanged "possible
  FX leg" refusal (#219).
- The PR should say `Refs #128` and `Refs #260`, not `Closes`, unless you agree that the parts
  left have moved to #38 and #299.

## Choices, and what I ruled out

| Choice | Ruled out | Cost, and why |
| --- | --- | --- |
| Assign lines to approvals (`_Fit`, `_assigned`, `_place`: 43 lines) | Where more lines fit than there are approvals, call no held line booked (those 43 lines less) | Of two equal held lines both would be counted, and the user would book the approved one again |
| A line can move to another approval (`_place`, 21 lines) | The nearest takes it for good (about 18 lines less) | Two approvals that can book two lines could leave one counted (`tests/test_fx_gate.py:1595`) |
| `_place` as a loop | Recursion (8 lines instead of 21) | Its depth grows with chains of approved rows, which pile up until #38; a `RecursionError` would end the whole call |
| A line with an entry of its own counts only where both are one transfer (`_settled`, `_unsettled` and the step at `:731`: 29 lines) | Never count it (29 lines less) | With both sides of one transfer approved, a separate FX line would become "pending transfer" (`:1116`, `[…-both]`) |
| | Always count it (29 lines less) | The second of two equal transfers would leave its line to be booked by hand, which iteration 4 had right (`:1440`) |
| One query by account and days (13 lines) | Read the rows by status (no new query) | Every run would read every row of every account, the applied ones too |
| Compare with the approval in one place (`replaces_approval`, 6 lines) | Judge "typed over" against the approval everywhere | `typed_over` is on 16 lines of `review_parser.py` and 6 of `decide.py`, and also decides what counts as a correction of a rule |
| Name the parts no currency would make usable (`barred`, 5 lines) | Give the gate every part | A row into an account that is not open would no longer say "account-not-open" (4 of the 6 cases at `:613` fail) |

## Other evidence

The choice in point 1 is the part to look at. My first version of it got a case wrong that
iteration 4 had right (`:1440`), although the whole suite was green. So the final version was
also checked like this:

- **Against a brute force.** 9,000 random books went through `propose`, `review-file` and
  `decide` with random approvals and entries booked by hand (27,000 states). A separate
  program tried every way to pair A's lines with B's. The two differ in 4 books, all of which
  can be paired in two ways (*Limits*).
- **From either side.** 140 random transfers, each approved once from A and once from B: no
  held line changes.
- **Twice.** 300 random books, each run twice with other random IDs: the same result, and a
  second `propose` changes nothing.
- **Mutants.** 63 single changes to this round's lines, the named ones included. Each fails a
  test.
- **Speed.** With 1,500 approved transfers and 10,000 other lines, the choice takes 0.3 s.

## Where the rest of the change is

These parts are iteration 4's.

- **Gate:** `src/autobook/pipeline/fx_gate.py:84`, `:113`, `:142`. It is pure and takes plain
  values, so #38 can use it.
- **`propose`:** `src/autobook/pipeline/disposition.py:301` and `:311` (what the gate looks at),
  `:384`, `:464`, `:490`, `:539` (a removed source), `:577` (search), `:874` and `:943`
  (pairing), `:1106` (holds).
- **Search and pairing:** `src/autobook/pipeline/correlator.py:92`, `:188`, `:333`, `:500`.
- **Staging:** `src/autobook/staging.py:294` (version 6), `:542`, `:553`, `:957`, `:1346`,
  `:1547`.
- **`decide`:** `src/autobook/pipeline/review_parser.py:892`, `:963`;
  `src/autobook/pipeline/decide.py:111`, `:167`; `src/autobook/cli.py:514`, `:560`, `:693`.
- **Review file:** `src/autobook/pipeline/review_file.py:99`, `:321`, `:529`, `:817`.
- **Documents:** ch.5, *FX-leg gate*
  (`docs/design/architecture/05-building-block-view.md:1634`; new in this round `:1687`,
  changed `:1665` and `:1909`), and its sections on the review file, the `proposals` table and
  the staging store; ch.9, order 7 (`docs/design/architecture/09-build-order-and-roadmap.md:49`);
  `.oss-scanner/threat_model.md:631`, `:741`.

## Existing tests changed

- `tests/test_rules.py:780`, `:815` (this round): a split with an unusable part is now reported
  to the gate, with the parts that are barred.
- Schema 5 to 6 and the two new columns: `test_admission.py`, `test_staging.py`,
  `test_store_binding.py`, `test_rule_staleness.py`, `test_rules_accept.py`. `fx_gate` is listed
  in `test_skeleton.py`. `test_review_file.py`: a held leg alone bars `a`.
- `test_propose_classify.py`, `test_propose_correlate.py`: rows that #232 queued for a
  destination's currencies are now `out_of_scope` or "possible FX leg". Approvals that `decide`
  now refuses are set with SQL.
- Additions only: `test_correlator.py`, `test_staging.py`.

## Refuting my own test

**(a) Genuine red? Yes.** With the production hunks reverted, 240 of the 263 tests in
`tests/test_fx_gate.py` fail, none at collection. On iteration 4's source 47 fail: 36 for point
1, 5 for point 2 and 6 for point 3. The tests of point 4 pass there, because that behaviour was
right and only untested; the mutants show that they bind.

The 23 that pass on the base are guards against a gate that holds or counts too much, which the
base cannot do:

- A held line that an approval really books, or an ordinary line, is not counted:
  `test_the_second_of_two_transfers_books_the_held_line` (4 cases),
  `test_an_approved_row_books_a_held_line_up_to_five_days_away` (2),
  `test_a_line_that_the_approved_row_does_not_book_is_not_the_other_side` (2),
  `test_a_line_is_the_other_side_of_the_nearest_approved_row[between-them]`,
  `test_the_approved_account_says_which_line_is_the_other_side[approved-elsewhere]`,
  `test_a_line_whose_entry_is_in_the_ledger_is_not_the_other_side[proposed]`,
  `test_a_trade_line_is_not_the_other_side`,
  `test_two_approved_rows_book_two_lines_where_they_can`,
  `test_propose_says_nothing_of_lines_it_can_book`.
- Books of one currency stay as they are: `test_books_of_one_currency_are_as_before` (case 12),
  `test_a_payment_abroad_does_not_stop_a_transfer_in_books_of_one_currency`.
- `decide` still accepts what it should: `test_typing_over_to_an_expense_is_accepted`,
  `test_a_split_part_typed_over_to_an_expense_is_accepted`,
  `test_a_result_that_was_shown_does_not_hold_an_edit_of_another_part`,
  `test_an_edit_that_takes_one_of_two_shown_results_away_is_accepted`,
  `test_split_parts_that_cancel_out_do_not_hold_the_row`,
  `test_an_ordinary_entry_that_is_trade_evidence_does_not_bar_a_create`.
- `test_a_result_that_changed_since_the_last_run_is_a_new_revision[possible]`: the base's own
  currency check already changes the row.

Some of the 240 fail on the base only because a column or the new module is missing. The counts
on iteration 4's source and the mutants are the stronger evidence.

**(b) Production path? Yes.** `propose`, `review-file` and `decide` run through `cli.main`, and
staging is read with SQL. Nothing of the gate is mocked. Six tests call production functions
directly, because no command reaches the state yet: clearing accounts (#127), whole entries
(#38), the table of proposal 0005 §7, the recorded gate (#46), and an approval and a re-asserted
match that `decide` does not store yet (#299). SQL writes only set up earlier state.

**(c) Fixture includes the fault? Yes.** The books hold a GBP source, a source of two
currencies, accounts opened GBP only, with no currency and with several, and a liability of each
kind. For this round they also hold two held lines beside one approval, both sides of a transfer
beside a held line, two equal transfers of which one is complete, an approval that the file
replaces after the `open` changed, a split with a part that has no `open`, one ID on two
entries, and an entry that an unverified row may have written.

## Limits

- Where approvals and lines of nearly the same amount lie within five days and can be paired in
  two ways, the choice is a guess and the number to book by hand can be off by one. That is the
  case in the 4 books above. In two of them a held split fits one approval by its part and
  another by its total, and is counted although an approval could book it.
- A held split whose part is what the approved row books, but whose total is another (-11.00 as
  1.00 to G and 10.00 to B), is still counted: the approval books only 10.00 of it.
- An approved *match* that the file replaces stays approved, and the user is told so. A match
  books nothing, and no review can approve one before #299.
- A deciding split into G beside an account that is not open is `out_of_scope` and in no review,
  so the user is not told of that account.
- The pairing (#297, #320) still queues every waiting ordinary line behind one approval, as on
  the base.
- From iteration 4: the pairing compares exact amounts only; an ordinary entry beside a row of a
  removed source does not bar `a`; apply does not run the gate (#38); approvals made before this
  change stay approved.

## Environment

- **Python 3.11, not part of this change.** On this host's 3.11.15 (uv's build)
  `tests/ledger/test_export.py::test_with_standard_error_closed_what_a_plugin_writes_stays_off_standard_output[exported]`
  and
  `tests/test_propose_classify.py::test_with_a_standard_descriptor_closed_the_rows_are_classified[error]`
  fail. They fail in the same way on a clean export of the base. With standard error closed at
  the start, `import random` in that build leaves `/dev/urandom` open on descriptor 2, the ledger
  load points standard output at it, and a plugin's write fails. I could not check whether CI's
  3.11 does the same.
- `run-verify.sh` ran with `PDCA_DEPS_STAMP` pointed at a copy of the instance's record, since
  the instance `.venv` is read-only to me. The nox sessions fetched packages from PyPI.
- My helper scripts, mutants and random books are in the worktree under `build/work`, ignored by
  git and not in the patch. They can be deleted.
- Nothing was committed, staged, pushed or opened. `patch.diff` was built with an index of its
  own; applied to `35f2f3c` it gives exactly the 24 files in the worktree.
