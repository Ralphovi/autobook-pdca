# Adversarial review — propose-classifies-pending-rows (issue 319)

**Verdict: I could not refute the fix's behaviour.** I found no input that makes the
production code wrong against the brief. What does not hold up is the strength of part of
the evidence: several behaviours the brief names can be removed from the production code
and the new test module stays green.

## How it was checked

- I re-ran C4 on scratch copies in a fresh virtualenv (beancount 3.2.3, scikit-learn
  1.10.0). With the fix: 109 passed. With `src/` reverted: 33 failed, 76 passed. This
  matches `gate-logs/C4-verify.log`.
- The red is genuine. The tests call `cli.main` and read staging with plain SQL. The kNN
  cases go red on the exit code (`unknown key knn`), as the brief says they will.
- I then broke the production code one line at a time and re-ran
  `tests/test_propose_classify.py` (33 tests). The findings below are breakages that still
  gave 33 passed.

## Findings

- NEEDS-HUMAN [impl] — `src/autobook/staging.py:1263`: the brief's invariant ("any change of
  a row's disposition, reason or proposal raises its `revision`") is tested for a changed
  account, but not for a changed split. With the `proposed_splits` comparison disabled in
  `classify_row`, all 33 tests pass. With the `method` and `rule_id` comparisons disabled,
  they also pass. Concrete case: `bundle`'s fixed part goes from 1250 to 1300 cents between
  two runs. Without that comparison, a review showing the old split could still approve the
  new one. The shipped code is right (I probed it: the revision rises by 1).
  `tests/test_propose_classify.py:421` only checks that an unchanged split keeps its
  revision. Add a changed-split case, ideally through `decide` with exit 3, and a case where
  only the deciding rule's ID changes.
- NEEDS-HUMAN [impl] — `src/autobook/staging.py:859`: the brief requires the currencies of an
  account to include the **declared and balance** currencies of admitted statements, not
  only line currencies. With both `statements` arms of the `held_currencies` union deleted,
  all 33 tests pass, because `tests/test_propose_classify.py:537` stages a USD statement
  that has a USD line. Concrete case: an admitted USD statement with no lines, then the list
  narrowed to EUR. The shipped code holds both the source's own rows and a row booked into
  it (probed). Add that case.
- NEEDS-HUMAN [impl] — `src/autobook/pipeline/disposition.py:202`: three parts of the holds
  are untested, and each can be broken with all 33 tests passing:
  (a) hold 1 before hold 2, for a removed source that also has two currencies;
  (b) hold 1 for a row that has no proposal yet, such as one staged by an older `propose`
  whose source has since left the configuration;
  (c) hold 4 at `disposition.py:255`, for a target source known only from staging.
  The shipped code is right in all three (probed).
- NEEDS-HUMAN [impl] — `src/autobook/pipeline/disposition.py:236`: `confidence` must be the
  vote share, but replacing `knn.share` with `knn.margin` passes all 33 tests. The only
  assertion on its value, `tests/test_propose_classify.py:353`, uses a history with one
  destination per memo, where both are 1.0. Likewise, a fixed `as_of` at
  `disposition.py:196` in place of the row's own post date passes. A history with two
  destinations for one token, one of them dated after the line, would cover both.

## Notes, no action asked

- `tests/test_staging.py:867` and the `disposition = NULL` update in
  `test_out_of_scope_rows_are_in_neither_the_queue_nor_the_counts` are edits the brief does
  not list (it names only `tests/test_skeleton.py`). Both follow from `propose` now
  classifying rows, and neither hides a regression that I can see.
- Two more breakages survive, and I do not count them as gaps: not passing the stale-rule set
  (it only affects `pre_markable`, which no column holds) and leaving the constant half-life
  out of the version digest.
- The brief's own sign-off item stands: until the next child lands, a line already in the
  ledger, or both sides of a transfer, can be proposed as `create`. Chapter 5 and the threat
  model say so. The PR body is not drafted yet (T4 is deferred), so it still has to.

## Attempted and not refuted

- Zero-amount lines, a memo of non-Latin whitespace and text, and re-runs over them: no
  crash, and the second run changes no column.
- Importing `disposition` at the top of `cli.py`: the closed-standard-error test catches it.
- Leaving the corrected rows out of the index: the test for criterion 3 catches it.
- Money: amounts stay integer cents, and the source posting is left out of
  `proposed_splits`.
- Boundary and privacy: `disposition.py` does not import `beancount`, a normaliser error's
  text is not passed on, and queue reasons are fixed text or rule IDs.

<!-- pdca:leaf-complete -->
