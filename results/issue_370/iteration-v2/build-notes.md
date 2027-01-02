# Build notes: issue 370

Line numbers "base" are the worktree base `97494d5` (`main` with 355, 361 and 364 folded in), so
they differ a little from the brief's `7d10819`. Numbers "new" are after the patch.

## What changed and why

Cause: `_from_staging` (base `review_file.py:1149-1153`) took the gate's legs from staging, and the
comments, the offer (`fx_ground`, base `:1403`), the marks and `gate_results` (base `:1107-1114`)
all read them.

- `_held_now` (new `review_file.py:1358`) computes the gate's result under the loaded chart, the
  configuration and staging's currencies. `_with_entries` (new `:1446`) puts it in `fx_legs` in place
  of the stored one. Everything downstream already read `fx_legs`, so comment, offer and record are
  one result. `gates.fx_leg` follows it, and stays unset where staging recorded nothing.
- A row without a proposal is gated on the accounts and currencies of its stored legs (cases 6, 7).
- `Confirming.stale` and its sentence are gone (base `:307`, `:727`): the record now holds the
  current result, so the sentence could never be true.
- `may_be_in_ledger` still goes by the *stored* legs (base `:1191`), because it is about what
  staging's queue reason tells. `_may_be` (new `:773`) has a new way out for case 8: run
  `autobook propose` and review again. So the row does not fall to `_booked_beside`.
- Docs: ch.5 *Review file*; `.oss-scanner/threat_model.md`, *Review file*.
- `STORED_GATE` is removed, its four C231 parts name the new test, and `OPEN_PARTS` is 373 (was 377).

## The carry-forward of iteration 1

I worked from the brief's text only and did not open `iteration-v1/`.

1. **Destination closed and FX-ineligible since `propose`.** It is now judged: offer `full`, the
   comment and the record name it, and an unchanged `a` exits 5. Tests: the `closed too` cases of
   `test_a_into_an_account_the_gate_now_excludes_is_refused` and `test_a_part_the_gate_now_holds_is_named`,
   and `test_a_into_an_account_closed_since_is_refused_for_that`.
2. **Threat model.** It now says that the chart and configuration loaded at review time are the
   source of the saved baseline, and what that means for an unchanged `a` before and after.

### The one exception: a kept edit that `propose` already queued as `account-not-open`

`propose` (`disposition.py:783`, `_edited`) has the gate pass such an account by and stores no leg.
Judging it in the review would change that review without any change since, against case 6. So
`_held_now` leaves the account out where the queue reason has that code and no leg is stored for it.
Guard: `test_a_kept_edit_into_an_account_not_open_is_reviewed_as_proposed` (green before and after).

What remains, for the human to know:

- If that account also excludes the line's currency, an unchanged `a` is left out with exit 0, as on
  the base: `decide` does judge it and finds a difference. Nothing is approved. Changing it means
  changing the review (case 6) or `decide` (out of scope).
- In a split with one part queued so, a *second* part that closes later is left out too, because
  the code does not say which part it was for. Same harmless result.

## Changed existing test

`test_the_comment_of_an_offered_match_says_what_a_does`, row "proposed to an account of any currency
since": it pinned the removed sentence and "left as it was". It now expects "a books the line again"
and an accepted `a`, as the brief decided for a result of unknown currency that was shown.

## Ruled out

- Reusing `_confirming`'s computation as it was: empty for a row without a proposal (the brief).
- Having `propose`'s result refreshed in staging: only `propose` writes it (*Scope*).
- Leaving out every account that is not open: that is the defect the carry-forward names.

## Refuting the test

- **(a) Genuine red? Yes.** With only the `src` hunks reverted, 16 of the 176 tests in
  `tests/test_review_candidates.py` fail, each on an assertion and none on import; all pass with the
  fix. The two new tests that stay green are guards of case 6: the `unchanged` case of
  `test_a_row_without_a_proposal_is_gated_on_its_stored_legs` and the kept-edit test above.
- **(b) Production path? Yes.** The tests call `autobook propose`, `review-file` and `decide` through
  `cli.main`, over a real Beancount file and staging store. SQL sets a proposal only on the matched
  rows of C231, as the brief allows, and the saved edit in the kept-edit guard.
- **(c) Fixture includes the fault? Yes.** Each test changes the real `open`/`close` or the
  configuration between `propose` and `review-file`, and asserts the stored state before it.

Case 6 over the whole suite: I temporarily logged every reviewed row whose current result differed
from the stored one. In 5019 tests it was one, the existing test above that reopens the account.
That run was before I added the new tests, and the logging is not in the patch.

## Runs

- `engine/nox.sh gate`: success (fmt, lint, types, tests on 3.14, licences, typos, docs). After it
  only one code comment changed; fmt, lint, types and the four affected test modules were run again,
  the modules on Python 3.11 to 3.14.
- The repository's pre-commit hooks (gitleaks, machine-local files) were not run, as nothing is
  committed. The patch adds no file and no credential.
- `nox.sh` printed that it could not mark new files as tracked: it met the sandbox's `.claude/*`
  placeholders. The patch has no new file, so the docs link check is not affected.
