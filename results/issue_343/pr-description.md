## Summary

**User impact:** Autobook behaves as before. Until now nobody could tell whether
it does what the review-file rules promise for the file you edit to approve
bookings. This audit shows that in some situations it does not, and that many
other promises have no test yet.

This PR records, promise by promise, what is tested and what is not, keeps that
record honest with a test, and adds tests where a wrong result would book,
approve, release or withdraw something.

Reported in [#343](https://github.com/Ralphovi/autobook/issues/343).

## Motivation

The review-file specification (`docs/design/specs/review-file/v1.md`) says that
an implementation conforms when its tests cover every case in its *Conformance*
table. A wrong case, or a place where the code disagrees, has to be found before
version 1 is frozen and can no longer be edited.

## What to look at

- `tests/review_file_cases.py` is the list. Each case is split into parts, and
  each part names its tests or says why it has none.
- `tests/test_review_file_cases.py` checks the list against the specification
  and against the tests that exist.
- Run `pytest tests/test_review_file_cases.py`. Then delete a case from the
  list, or misspell a test name, and run it again: it fails and says what
  disagrees.

The result of the audit, for 260 cases in 834 parts:

| Parts | State |
|---|---|
| 343 | covered by a named test |
| 335 | no test yet |
| 114 | need a feature that is not built |
| 42 | the code contradicts the specification |

The contradictions concern:

- the `m` mark, the comments and the recorded match of rows in the `unverified`
  state;
- `s` on a `pending` row whose chosen match is lost;
- a trade line shown without a destination account, where `decide` accepts an
  account typed over it;
- an outdated FX-leg check result shown after the configuration or an account
  declaration changed.

**None of these is fixed here**, and follow-up issues for them, for the untested
parts and for the unbuilt "previous split" are not filed yet.

## Root cause

The specification asks for full case coverage, but nothing connected its cases
to the tests. Few cases were named in any test, and a case often holds several
files or outcomes, so a test that mentions it need not cover all of it.

## Fix

Only files under `tests/` change. There is no change under `src/` or `docs/`,
and no case of the specification is corrected.

- The list of cases and parts, and its comparison with the specification and
  with the names pytest collects. It fails for a missing or unknown case, a case
  without parts, a test that does not exist, and a reason that is not allowed or
  is incomplete.
- A part recorded as contradicted or as waiting for a feature cannot be
  relabelled without also editing that record. The number of parts left open is
  exact.
- New tests, mostly in `tests/test_review_file_examples.py`, and stricter
  assertions or closer fixtures in existing review, decide and FX-gate tests.
  All data is synthetic.

This audits the rules as they stand after the changes for #341 and #342.

### Known limits

- The comparison cannot tell whether a named test really covers its part. That
  was judged by reading, and is what to spot-check.
- Three entries claim more than their tests show: C54 needs a EUR/GBP
  candidate, C96 a split of two parts rather than three, and C222 an assertion
  of the kind of both candidate lines.
- The test collection inherits `PYTEST_ADDOPTS` and `--basetemp` from the outer
  pytest run. An outer `-k` makes the audit report tests as missing.
- One difference is not in the list. `propose` queues a line of a
  multi-currency account where the specification treats it as one that takes no
  create. `a` as shown is refused, but with an expense account typed over it the
  edit is kept, and `a` approves it after the next `propose`.

## Verification

- **Claim:** every case is listed, and each part has tests or a stated reason.
- **Checked:** `tests/test_review_file_cases.py:384` (the comparison) and `:428`
  (run on the real specification and list).
- **Claim:** each way the list can disagree makes the test fail.
- **Checked:** `tests/test_review_file_cases.py:532-575`, on small invented
  input.
- **Claim:** a recorded contradiction cannot quietly become "untested".
- **Checked:** `tests/test_review_file_cases.py:231` (the record), `:453` and
  `:611-649`.
- **Claim:** the whole suite and the project checks pass.
- **Checked:** `nox -s gate` passed, with 4886 tests.
- **Test:** `tests/test_review_file_cases.py`. There is no production fix, so
  there is no failing-before, passing-after run of the code.

Fixes #343
