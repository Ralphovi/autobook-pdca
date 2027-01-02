# Build notes: issue 370 (iteration 4)

"base" lines are on the worktree base `97494d5` (`main` with 355, 361 and 364 folded in), so they
differ a little from the brief's `7d10819`. "new" lines are after the patch. I started from the patch
of iteration 3 and replaced how it treats kept edits. The rest of it had no open finding but two
conditions without a test.

## What changed and why

Cause: `_from_staging` (base `review_file.py:1152`) took the legs the last `propose` stored, and the
comment, the offer (base `:1403`), the mark and the record (base `:1107`) all read those.

- **One result.** `_held_now` (new `review_file.py:1361`) runs the gate under the loaded chart, the
  configuration and staging's currencies. `_with_entries` puts it into the row (new `:1473-1483`), so
  comment, offer, mark and record read the same thing. A row without a proposal is judged on the
  accounts and currencies of its stored legs (cases 6 and 7).
- **Case 8.** `_may_be` (new `:773`) sends the user to `propose`, or to the configuration first where
  the source is not configured. `may_be_in_ledger` still goes by the stored legs (new `:1194`), so the
  row does not fall to `_booked_beside`.
- **`Confirming.stale` and its sentence are gone** (base `:307`, `:727`, `:1360`). They could not be
  true any more.
- **Kept edits**: next section. **Docs**: ch.5 (new `:2003-2025`, `:1923-1929`, `:1796-1804`,
  `:2111-2119`), the threat model (new `:665-672`, `:848-861`) and the two module docstrings.
- **C231**: `STORED_GATE` is removed, its four parts name the new test, `OPEN_PARTS` is 373 (was 377).

## The kept edit into an account that is not open

`propose` does not gate such an account (base `disposition.py:800-804`), but `decide` does (base
`review_parser.py:944`). So this is the one row whose stored result differs from the one in force
although nothing changed. Case 6 wants that review unchanged. Cases 3 and 4 want `full` and exit 5 as
soon as something has changed. The three rounds each got one side wrong. The rule now:

1. `propose` records each such account, marked `"not_open": true`, with the result the gate would have
   there, or `null` (new `disposition.py:822-831`, `staging.py:577`).
2. `review-file` compares all of it. If nothing changed, the stored legs stand. After **any** change it
   shows the **whole** result, so `decide` finds the same one and refuses (new `review_file.py:1400-1407`).
3. Only the legs the gate holds count for the revision (new `staging.py:652`, `:1573`).

| Finding | Now |
|---|---|
| Round 1: destination closed and excluded since `propose` | `full`, exit 5 (A) |
| Round 2: split, one part closed before, another closed and excluded since | `full`, exit 5 (B) |
| Round 2: case 8 with the source no longer configured | the comment says to configure it first (C) |
| Round 2: the docs claim more than the code does | rewritten, limits included |
| Round 3: as round 2, but the first part has a leg too (Savings with EUR and GBP) | both legs shown, exit 5 (B) |
| Round 3: the upgrade changed an unchanged review | it stays as it was (D) |
| Round 3: a `propose` that changes nothing shown made `decide` refuse the file (exit 3) | the revision stays, the file is accepted (E) |
| Rounds 2 and 3: conditions that no test covers | each has one, see the mutations under *Runs* |

Tests in `tests/test_review_candidates.py`:
A `test_a_into_an_account_the_gate_now_excludes_is_refused` (new `:2307`),
B `test_a_kept_edit_is_judged_whole_once_anything_of_it_changes` (`:2527`),
C `test_one_entry_of_a_source_not_configured_is_sent_to_the_configuration` (`:2668`),
D `test_a_kept_edit_into_an_account_not_open_is_reviewed_as_proposed` (`:2489`),
E `test_a_propose_that_holds_the_same_legs_leaves_a_review_valid` (`:2579`).

## For the human at sign-off

1. **Keep this exception at all?** I kept it, because case 6 and round 3's review ask for it. Dropping
   it means ending `_held_now` in `return legs`. That also removes the record: all changes in
   `staging.py` (+79/−24) and `disposition.py` (+24/−6) and about 30 lines of `review_file.py`. Then a
   kept edit into, say, a closed GBP account shows its leg, `full` and exit 5 at once, without any
   change.
2. **Rows an earlier version staged, until the next `propose`.** They have no record. Two changes are
   not noticed there: a part without a stored leg that was closed only since, and another currency of a
   closed account. Staging is identical to that of a row whose review must not change. An unchanged `a`
   approves nothing. `test_a_change_is_noticed_before_the_first_propose_after_an_upgrade` pins it.
3. **Rows the gate never ran on (`fx_gate` NULL, staged before schema version 6).** There is no result
   to keep, so the review shows the one in force. Such a review can differ from today's without a
   change of the chart.
4. **Case 8** sends the user back to `propose`, as the brief decided.
5. **Going back to an older Autobook on the same store.** I tried the base version: on a `null` result
   its `review-file` stops with exit 2 ("cannot be shown; nothing was recorded"), and a marked leg it
   shows as held. Its next `propose` rewrites the row. No schema version guards this.
6. **Scope.** The brief leaves out "storing a new gate result (only `propose` writes staging's)". I read
   that as: `review-file` must not write one, and it does not. `propose` now writes more.

An unchanged `a` on an unchanged kept edit into a closed account of another currency still exits 0 with
"left as it was", as today. A held row whose one entry was deleted since keeps today's comment.

## Ruled out, with the cost

- **A new column for the record** (schema version 8). It needs the version and a `_SCHEMA_8`, and a
  guard in the upgrade, because `_SCHEMA_7` runs without one and must not run twice (base
  `staging.py:306-312`, `:811`). Four tests pin version 7 (`test_store_binding.py:289`, `test_staging.py:749`,
  `test_rule_staleness.py:1192`, `test_admission.py:2699`), and five helpers that build older stores
  have to drop the column (`test_store_binding.py:79`, `test_rule_staleness.py:307`,
  `test_propose_classify.py:1415`, `test_rules_accept.py:3140`, `test_fx_gate.py:2946`). Nor could it be
  taken back if decision 1 goes the other way. It would solve point 5.
- **The record in `human_correction`.** `decide` rebuilds that value (base `decide.py:640-687`), so the
  next decision on the row would lose it, and rounds 2 and 3 return until the next `propose`.
- **No record, but a guess which part was closed before** (iteration 2). Both histories leave the same
  staging.
- **Leaving out single legs** (iteration 3). The review's record then lacks a leg that `decide` finds,
  which is the exit 0 of round 3.
- **`_confirming`'s computation as it was.** Empty for a row without a proposal, as the brief says.

## Changed existing tests

- `test_the_comment_of_an_offered_match_says_what_a_does`, row "proposed to an account of any currency
  since" (base `:1861`): it pinned the removed sentence and "left as it was". Now "a books the line
  again" and an accepted `a`, as the brief decided.
- `test_another_value_is_not_read_as_no_leg_held` (`tests/test_staging.py`) has two more values.

## Refuting the test

- **(a) Genuine red? Yes.** With only the `src/` hunks reverted, 38 of the 333 tests in the three changed
  modules fail; with them, all pass. 36 fail in `tests/test_review_candidates.py` on a wrong offer,
  comment or mark, 2 in `tests/test_staging.py` on the record's form. None fails on import. 20 of the 56
  new cases pass without the fix too: they guard what must stay (the unchanged kept edits, the
  revision, the known limit, "unchanged" of case 6). In my first version some guards were red on a
  set-up assertion; I changed them, so that red means wrong behaviour.
- **(b) Production path? Yes.** The tests run `propose`, `review-file` and `decide` through the CLI on a
  real Beancount file and staging store, and type kept edits through `decide`. SQL sets only a matched
  row's proposal (case 5 allows it), stored values of an earlier version and one that cannot be read.
  One test is different:
  `test_the_mark_goes_by_the_gates_result_in_force` takes the row the command hands to the renderer and
  adds the gates staging does not record yet (#46), because no command can mark a row `a` today.
- **(c) Fixture includes the fault? Yes.** The tests of a change make it in the real `open`, `close` or
  configuration between `propose` and `review-file`, and the main ones assert the stored state first.

## Runs (all through the project's nox sessions)

On the final source. After all but the gate, only one test docstring changed.

- `nox -s gate`: all sessions succeed (format, lint, types, 5077 tests on Python 3.14, licences, typos,
  docs).
- Python 3.11, 3.12 and 3.13: the six most affected modules pass (950 tests each).
- **Mutations:** 37 single changes to the conditions of the fix; each makes a test of the two changed
  modules fail.
- **Sweep, not in the patch:** 5,208 combinations of an account state at `propose` and one since (open,
  closed or gone; EUR, GBP, none or two currencies; one account or a split; staged now or earlier), each
  with an unchanged `a` and an `m`. Legs, comment, offer and `decide` agree with an oracle that does not
  use the gate's code.
- **Real upgrade, not in the patch:** 26 kept-edit states staged by the base version's own `propose`. Both
  versions give the same review, record and `decide` result; the next `propose` keeps the revision, and
  a review saved before the upgrade is still accepted.
- `gitleaks` on each changed file finds nothing. The commit hook itself did not run, as nothing is
  committed. Not run: the 15 `live_paperless` tests and the container gate, which need Docker.
- Six working files of mine are left in `/tmp/claude-1000`, outside the allowed folders: `edit_staging.py`,
  `after.sha`, `src.diff`, `red.txt`, `red-names.txt`, `all-names.txt`. None is part of the patch.
