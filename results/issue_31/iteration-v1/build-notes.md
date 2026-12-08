# Build notes: issue 31 / staging-dedup-and-overlap

Base: the wave's folded base `13e8831` (`pdca-integration/main-ra9a0e7eafcd7`).
`patch.diff` applies to it. Nothing was committed or pushed.

## For you to decide or know at sign-off

1. **A different memo for a known bank ID is stored in two new `statement_lines`
   columns, `name` and `raw_memo`.** §11 had no place to record it. They are NULL
   unless the statement says something other than the proposal holds. I added them to
   0005 §11 and to ch.5. The proposal row itself is never changed.
   - Rejected: overwrite `proposals.name`/`raw_memo` (about 3 lines in `Store.admit`,
     `UPDATE proposals SET name = ?, raw_memo = ? WHERE source_account = ? AND
     line_key = ?`, no new columns). It is smaller, but it rewrites a row that may be
     approved or applied and loses what the first statement said.
2. **"Both only observe" is read as: each of the two statements has a line in that
   currency somewhere, and either has one on a shared day.** If one of them has no line
   in it at all, the statement is admitted, since there are no two lines to confuse.
   The stricter reading (any line on a shared day, even if the other has none) would be
   a change in `_matched`'s last branch.
3. **Consequence of the spec, worth seeing:** with synthesised IDs, a re-export of a
   statement holding a foreign-currency line that it only observes is always rejected
   (0005 §5, "any observed line in it rejects"). The "same statement twice" case does
   not hold for such statements.
4. **The missing-statement rule changed slightly.** #161 measured the gap from the
   statement's first day. With overlaps allowed, 0005 measures it from the first day
   *not already covered*. So if the first day is covered, an older gap no longer
   rejects; it only leaves the check not possible.
5. **Criterion 5 needs a third statement.** An opening balance must be dated before the
   newer statement's period, so with only the two overlapping statements the newer one
   records `no_predecessor`, never `passed`. The test admits a February first.
6. **Memo-format reason.** The version is kept as digits (no `int()`, which fails past
   4300 digits). So the reason is no longer purely fixed text: it carries the two
   numbers from the producer strings. Module docstring and threat model say so.
7. **Schema choices.** `proposals.status` has no CHECK, because adding one to an
   existing column means rebuilding the table, which is not additive. The three
   document columns of proposal 0002 (`doc_id`, `doc_match`, `doc_candidates`) are not
   created: the brief says "all of §11", and ch.5 now records them as not built.
8. **The upgrade is committed when the store is opened**, so it stands even if the
   call then exits 2 or 3. Rows are unchanged. ch.5 says so.

## For the PR body

- **Driver-contract requirement:** the driver must put the memo-format version **last**
  in the producer string, space-separated, as a non-negative integer (0005 §4.1).
- **Existing tests rewritten.** The brief named the first and third groups; the others
  also had to change.
  - `tests/test_admission.py`: parametrised case `overlap` is now `overlap-incomplete`,
    and `bank-id-staged` is now `bank-id-conflicting` (D1 reasons).
  - `tests/test_admission.py`:
    `test_a_closing_balance_without_an_amount_does_not_move_its_file_ahead` (3 cases).
    It asserted the D1 overlap reason; the first half now has a line the month lacks.
  - `tests/test_balance_chain.py`:
    `test_a_missing_statement_rejection_is_tried_again_after_the_others`. A is now
    admitted on the retry and reuses B's line.
  - `tests/test_balance_chain.py`:
    `test_a_rejected_file_is_compared_over_admitted_coverage` (4 cases). The rejected
    file now lacks the line of the 5th, so the real rule still rejects it. With the line
    kept, the two `earlier-*` cases would no longer be overlap rejections.
  - `tests/test_admission.py`: unknown versions are now `[0, 3, 99]` (was `[0, 2, 99]`),
    and `test_a_new_store_has_schema_version_1` is now `..._2`.

## What the folded base held (brief: "Do confirms each")

- Four tables at `user_version = 1`: confirmed (base `staging.py:48-103`).
- The two D1 reasons: confirmed (base `admission.py:91-92`). There is also a **third**,
  `line key already staged` (base `admission.py:93`), for a source whose `ids` changed.
  It is not D1's, and I kept it.
- OFX builder: `tests/fixtures/synthetic/ofx_builder.py`, confirmed.
- **Difference:** there is no `config.toml` or admission-ledger fixture under
  `tests/fixtures/synthetic/`. Both are inline in `tests/test_admission.py` (`World`),
  which the new module reuses, as `test_balance_chain.py` does, adding three accounts.
- The builder fixes `DTSERVER`, so the test rewrites those bytes for a re-export.

## Changes (path:line on the patched tree)

`src/autobook/pipeline/admission.py`
- `:110-112` new reasons replace base `:91-92`.
- `:526-562` `_Part.lines` are now `StagedLine`s with their proposal keys.
- `:580-589` `_View` counts each proposal once (criterion 5).
- `:748-762` `_statement`: dedup, then overlap, missing, chain. This extends the
  existing path; no parallel one.
- `:955` `_dedup` replaces `_new_keys` (base `:935-946`).
- `:1002` `_part`, moved out of `_chain` (base `:978-990`).
- `:1021`, `:1056`, `:1085` `_overlap`, `_matched`, `_on` replace D1's `_overlap`
  (base `:925-932`).
- `:1099` `_memo_format`.
- `:1111` `_missing` (item 4); `_carries` removed, `_Part.carries` already says it.
- `:1190` `_periodless_link` takes the lines and calls `_dedup`. A periodless source
  repeating a bank ID is now "conflicting line for a known bank ID".

`src/autobook/staging.py`
- `:57`, `:61`, `:119` version 2 as version 1 plus additive statements. A new store runs
  both, so new and upgraded stores cannot differ.
- `:315`, `:343` create or upgrade in one transaction (base `:215-236`).
- `:406` `line_facts` replaces `staged_keys` (base `:294-304`).
- `:422` `staged_lines` reads membership through `statement_lines`, not
  `proposals.statement_checksum` (base `:306-323`).
- `:517` `admit` reuses a staged proposal and records membership (base `:431-453`).
- `:252`, `:665`, `:681` `PendingProposal`, `pending_queue`, `status_counts`.

Docs
- ch.5 `:177` (producer syntax), `:393` onward (as built, D1 removed), `:1266` (the
  schema block was missing `revision`), `:1289`, `:1323` (store), `:1588`.
- 0005 `:222` (§4.1), `:409` (§4.6 rule 7), `:2433` (§11), `:3687` (open questions).
- `.oss-scanner/threat_model.md`: staging and admission bullets, and "first day it
  newly covers" in the two missing-predecessor sentences.

## Other things considered

- **Matching synthesised lines on proposals instead of per statement:** not used. The
  rule is pairwise per admitted statement (covered days and carried currencies differ
  per statement), so `_matched` compares statement against statement. `_dedup` only
  picks which proposal each line is.
- **Withdraw (periodless all-or-none):** unchanged. Periodless statements cover
  successive days and cannot share a proposal; the docstring now says so.

## Refuting the test

**(a) Genuine red? Yes.** `engine/scripts/run-verify.sh` (production hunks reverted,
tests kept) gave: green 428/428; red 75 of 428 failed, 64 of them in
`test_staging.py`, with no collection errors. In `test_staging.py`, 33 of 35 test
functions have a failing case. The two that stay green guard behaviour the base already
had (original checksum first; unknown schema version refused).

Because D1 rejects every overlap, that red says little about each rule, so I also broke
rules one at a time in the patched code and ran `test_staging.py`. Every mutant failed:

| mutant | failed |
|---|---|
| balance sum counts a line once per statement | 2 |
| match one way only | 6 |
| set match instead of count match | 4 |
| observed-only does not fail closed | 6 |
| carrier need not hold observed lines | 3 |
| missing rule without the "first day covered" skip | 3 |
| bank conflict ignored | 5 |
| no memo-format reason | 2 |

The source was restored afterwards and matches `patch.diff`.

**(b) Production path? Yes.** Admission runs through
`autobook.cli.main(["propose", …])`, the real ledger reader and the real store, read
back with `sqlite3`. `pending_queue` and `status_counts` are the real functions on a
store from `open_store()`.

**(c) Fixture includes the fault? Yes.** The files really overlap, repeat IDs, change a
line, drop a line, change memo format and observe a foreign currency. The
version-1 store is built from a literal copy of the base schema. I checked once, in
memory, that the literal equals what base `_check_schema` creates, and that a base-made
store upgraded by the new code has the same schema as a fresh one. Its rows are
hand-written, and its `ofx_identity` is a placeholder.

## What ran, and what did not

- `engine/nox.sh gate`: fmt, lint, types, tests (1519 passed, 1 skipped for missing
  `gnucash`, 15 deselected), licences, typos, docs. All passed, on Python 3.14 only.
- `gitleaks` over `patch.diff`: no leaks. `git diff --check`: clean.
- The mutant runs and the schema comparison were one-off calls into the nox venv, not
  through the project runner.
- Not run: Python 3.11 to 3.13, the testenv collection gate (Docker), live and applier
  tests. No new dependency was added.
- No Codex review of the branch yet. It is due before any push.
