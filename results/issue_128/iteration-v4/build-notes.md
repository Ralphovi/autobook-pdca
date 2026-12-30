# Build notes: issue 128, FX-leg gate at proposal and `decide` (iteration 4)

Design: proposal 0005 §7 and §12. `path:line` is on the target branch with the patch applied
(worktree base `35f2f3c`, "pdca-integrate: issue_320"). This iteration builds on iteration
3's patch, whose design was not rejected. I read its patch, notes and reviews, because the
carry-forward shortens the findings.

## Result

- `engine/nox.sh gate`: exit 0, every session green: 4065 tests passed, 15 deselected.
- `engine/scripts/run-verify.sh`: **C4 PASS**. 1503 tests pass with the fix; 264 of
  them fail with the production hunks reverted; no collection or setup errors.
- The commit hook's secret scan (gitleaks) finds nothing in the changed files.

## What this iteration fixes

1. **A review saved before the upgrade could still approve a second booking beside a
   conversion.** `match_held` is empty until the next `propose`. `decide` now also reads the
   queue reason that the old search left, "the entry moves more than one currency"
   (`src/autobook/pipeline/decide.py:110`). It works on a version 5 store and after
   `review-file` upgraded one. A create approved before the upgrade can be withdrawn with `?`.
2. **A held line that is the other side of a transfer was hidden, and the user was told to
   book it by hand.** Two cases:
   - The transfer is still pending: it is queued "counterpart not bookable"
     (`src/autobook/pipeline/correlator.py:495`), so nothing books the held line.
   - The transfer is approved: the held line is no longer `out_of_scope` and not counted. It
     is queued "pending transfer" and listed (`src/autobook/pipeline/disposition.py:622`,
     `:463`).
3. **The three untested behaviours now have tests**, and each mutant the adversary named
   fails: the worst leg decides (`src/autobook/pipeline/fx_gate.py:137`), `decide` reads the
   currencies staging holds (`decide.py:153`), a liability account is held (`fx_gate.py:89`).
4. **The slow search** (security review, Low). After a match is dropped, only lines of the
   same account, currency and amount are searched again (`disposition.py:583`). With 200 held
   lines of one amount and 2,000 others, `propose` takes 0.7 s instead of 20 s.

I also found and fixed three things on the way:

- **A hole in my first version of fix 2.** A split into two of the user's accounts was
  created if one of them had its other side, even where the line in the other was held. The
  check is now per account.
- **A damaged `fx_gate` value was read as "nothing is held".** It is now an error
  (`src/autobook/staging.py:553`).
- **The gate's inputs had defaults**, so a caller that forgot one would have switched the gate
  off in silence. They are required now (`fx_gate.py:60`,
  `src/autobook/pipeline/review_parser.py:190`).

## For sign-off

- **NEEDS-HUMAN** (brief, *Open questions*): candidate lines are #299, so until then the user
  sees only the number of held-back lines; the apply-time gate moves to #38, whose text should
  name it; an edit to an account of unknown currency is kept but not proposed again; the
  reading of the deferred "counterpart screening".
- **NEEDS-HUMAN** (brief, *Impact*; INTEGRATION §4): the effect on one-currency books is wider
  than the brief says. An entry booked by hand to an account whose `open` names no currency is
  no longer matched automatically, and a transfer whose other line is held for that reason is
  queued too. Naming the currency in the `open` clears both. The PR should say so.
- **Deferred by the driver, not changed:** a row that fits several hand-booked conversions
  still takes `a`; a held row the user skipped keeps `match_held`; the record of the prior-art
  search.
- **Two things that are new in this round and stricter than the brief's text:** a transfer
  waits for the user where the line it would book is held, whatever the held row's rule says;
  and an excluded line is listed, not `out_of_scope`, while an approved row books it.
- Follow-ups for the review-file specification: R3 approves an `a` with no `shown` "as usual"
  (`:688-691`), which holds for searches only (#197); L1 does not name the unchanged "possible
  FX leg" refusal (#219).
- The PR should say `Refs #128` and `Refs #260`, not `Closes`, unless you agree that the two
  parts left have moved to #38 and #299.

## Choices, and what I ruled out

| Choice | Ruled out | Why |
| --- | --- | --- |
| Read the old queue reason in `decide` (1 line, and 3 in `staging.py` to read the column) | Fill `match_held` in the schema step (one `UPDATE`) | `decide` opens a version 5 store without upgrading it, so the gap would stay there; and case 12 wants no row changed |
| | Refuse stores older than version 6 (about 5 lines, like the version 4 check) | Case 12 wants a review written before the upgrade to be accepted |
| List a held line that an approved row books | Keep it `out_of_scope` and only leave it out of the count (no less code: the count reads staging, so such a row would need a mark there) | It would be hidden without a word |
| Queue the pending transfer (8 lines in the pairing) | Queue the held line instead (about as many) | 0005 `:1251` makes the held row a counterpart, and its other side "counterpart not bookable" |
| Search again only lines of the same amount (about 10 lines) | Assign the entries in one pass, without the loop (about 10 lines less) | A row that fits two entries would end differently (`test_a_held_row_that_fits_two_entries_in_the_end_still_waits`) |

A transfer that has its own other side in that account is not queued for a held line of the
same amount beside it. Otherwise the result would depend on the order of the sources in the
configuration.

Unchanged from iteration 3: two notes on standard error instead of one number; both reasons
where several entries fit ("possible FX leg; ambiguous match"); `match_held` as its own
column; a payment abroad booked by hand bars `a` in one-currency books too (0005 §7).

## Other evidence

- **Mutants.** 787 single changes to the changed production lines; 726 fail a test and 61
  survive. I looked at each survivor. They change nothing a user or a caller can see
  (`frozen` and `repr` flags, defaults, conversions that only the type checker needs, a sign
  where only "not zero" counts, a character added to the end of a text, speed), or sit on
  paths no command reaches yet (`shown` #299, `unverified` #38, pre-marking #46).
- **Random books** through the three commands: 1,100 with several currencies (5,422 states).
  None broke a rule: no create with a held leg or beside a waiting entry, no hidden line that
  another row books, the counts match staging, a second run changes nothing, and a new store
  gives the same result (apart from edits the user saved).
- **One-currency books against the base:** 400 books, 1,955 states. 1,953 are identical apart
  from the two new columns. In the other two `decide` refuses `a` beside a payment abroad, as
  intended.

## Where the rest of the change is

- **Gate:** `src/autobook/pipeline/fx_gate.py:84`, `:113`, `:142`; pure, callable with plain
  values, so #38 can use it. `decide` cannot import `disposition` (numpy, scikit-learn).
- **`propose`:** `src/autobook/pipeline/disposition.py:276` and `:286` (what the gate looks
  at), `:335`, `:420`, `:445`, `:494` (a removed source), `:526` (search), `:636` (pairing),
  `:873` (holds).
- **Search and pairing:** `src/autobook/pipeline/correlator.py:92`, `:188`, `:333`.
- **Engine:** `src/autobook/pipeline/rules.py:616`, `:703`, `:806`: the discarded destination,
  as evidence only.
- **Staging:** `src/autobook/staging.py:293` (version 6), `:542`, `:957`, `:1333`, `:1534`.
- **`decide`:** `src/autobook/pipeline/review_parser.py:892`, `:959`;
  `src/autobook/pipeline/decide.py:166`, `:247`, `:291`, `:555`, `:601`;
  `src/autobook/cli.py:511`, `:693`.
- **Review file:** `src/autobook/pipeline/review_file.py:99`, `:321`, `:817`.
- **Documents:** ch.5 (*Disposition*, *FX-leg gate* at
  `docs/design/architecture/05-building-block-view.md:1634`, *Review file*, the `proposals`
  table, *Staging store*), ch.9 order 7, `.oss-scanner/threat_model.md`.

## Existing tests changed

- Schema 5 to 6 and the two columns: `test_admission.py`, `test_staging.py`,
  `test_store_binding.py`, `test_rule_staleness.py`, `test_rules_accept.py`. `fx_gate` listed
  in `test_skeleton.py`. `test_review_file.py`: a held leg alone bars `a`.
- `test_propose_classify.py`, `test_propose_correlate.py`: rows #232 queued for a
  destination's currencies are now `out_of_scope` or "possible FX leg". Approvals that `decide`
  now refuses are set with SQL.
- New in this round, additions only: `test_correlator.py` (a held line as the other side),
  `test_rules.py` (the discarded destination), `test_staging.py` (reading `fx_gate`).

## Refuting my own test

**(a) Genuine red? Yes.** With the production hunks reverted, 161 of the 170 tests in
`tests/test_fx_gate.py` fail, none at collection. Against iteration 3's source 27 fail, so the
new tests bind this round's fixes too. The nine that pass on the base are guards against a
gate that is too strict, which the base cannot be:
- `test_books_of_one_currency_are_as_before` (case 12, green on both legs by design)
- `test_a_payment_abroad_does_not_stop_a_transfer_in_books_of_one_currency`
- `test_typing_over_to_an_expense_is_accepted`
- `test_a_split_part_typed_over_to_an_expense_is_accepted`
- `test_a_result_that_was_shown_does_not_hold_an_edit_of_another_part`
- `test_propose_says_nothing_of_lines_it_can_book`
- `test_an_ordinary_entry_that_is_trade_evidence_does_not_bar_a_create`
- `test_split_parts_that_cancel_out_do_not_hold_the_row`
- `test_a_result_that_changed_since_the_last_run_is_a_new_revision[possible]` (the base's
  currency check already changes the row)

Some of the 161 fail on the base only because a column or the new module is missing. The
mutants are the stronger evidence.

**(b) Production path? Yes.** `propose`, `review-file` and `decide` run through `cli.main`, and
staging is read with SQL. Nothing of the gate is mocked. Five tests call the production
functions directly, because no command can reach the state yet: clearing accounts (#127),
whole entries (#38), the table of proposal 0005 §7, the recorded gate (#46) and the approval
`decide` does not store yet (#299). SQL writes only set up earlier state.

**(c) Fixture includes the fault? Yes.** The books hold a GBP source, a source of two
currencies, accounts opened GBP only, with no currency and with several, a liability of each
kind, real conversions as match candidates, version 5 stores with a review saved before the
upgrade, both sides of a transfer with one of them held, and sources that leave the
configuration.

## Limits

- A held line counts as the other side of a transfer only if the amount is exact. The pairing
  has this limit for every line, so a transfer with a fee taken out is not recognised.
- An ordinary entry beside a row of a removed source does not bar `a`, as on the base.
- Apply does not run the gate (#38). Approvals made before this change stay approved.

## Environment

- `run-verify.sh` ran with `PDCA_DEPS_STAMP` pointed at a copy of the instance's record, since
  the instance `.venv` is read-only to me. The nox sessions fetched packages from PyPI.
- My helper scripts, mutants and random books are in the worktree under `build/work` (1.9 GB,
  ignored by git, not in the patch), and one old diff is in `$TMPDIR/v3check`. All of it can
  be deleted.
- Nothing was committed, staged, pushed or opened. `patch.diff` was built with an index of its
  own; applied to `35f2f3c` it gives exactly the files in the worktree.
