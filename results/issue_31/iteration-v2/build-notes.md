# Build notes: issue 31 / staging-dedup-and-overlap (iteration 2)

Base: the wave's folded base `13e8831` (`pdca-integration/main-ra9a0e7eafcd7`).
`patch.diff` applies to it. Nothing was committed or pushed. This iteration starts from
`iteration-v1/patch.diff` unchanged and adds only the carry-forward's fix (C5 and
adversary #4). Everything else is as built in v1, as the sign-off asked: dedup, bank
IDs, memo format, balance once-counting, schema v2.

## Iteration 2: what changed and why

The sign-off decided: in a currency **neither** statement carries (synthesised IDs),
**any** line in that currency, in either of the two overlapping statements, rejects the
incoming one. This follows 0005 §5 literally
(`docs/design/proposals/draft/0005-beancount-ledger.md:780-791`, not amended). It makes
both `one-observes` and `nothing-on-the-shared-days` rejections.

- `src/autobook/pipeline/admission.py:1066-1083` (`_matched`):
  - **Loop.** It now runs over every currency either statement has a line in
    (`:1068`), not only the currencies with lines on the shared days. v1 used
    `mine.keys() | theirs.keys()`, so a currency with no line on a shared day was never
    judged at all.
  - **Neither carries it.** The branch is now `agreed = identified` (`:1080`). v1
    admitted when only one of the two had a line in the currency, which was C5's
    `one-observes` hole.
  - **Carried currencies.** Nothing changes for a currency at least one statement
    carries. Off the shared days, both `Counter`s are empty, so `==` and `<=` hold.
- `src/autobook/pipeline/admission.py:41-46`: module docstring reworded to the
  "neither carries" rule.
- `docs/design/architecture/05-building-block-view.md:457-464` (ch.5 *Admission and
  dedup*) is aligned to 0005 §5. Two changes:
  - "on those days" is added to the carrier containment.
  - The "where one of them has none … it is admitted" exception is replaced by "any
    line in it in either statement, on a shared day or not, rejects".
- `.oss-scanner/threat_model.md:293-296`: "where both only observe it" is now "where
  neither carries it … any line in it, in either statement". The old phrase could be
  read as requiring a line in each statement.
- `tests/test_staging.py`:
  - **Rejections, both orders.** `:321` `usd_proposals`, and `:325-355`
    `test_where_neither_carries_a_currency_any_line_of_it_rejects`, which now has five
    cases × two arrival orders. `one-observes` and `nothing-on-the-shared-days` moved in
    from the deleted admit test (`test_observed_lines_that_cannot_be_confused_are_admitted`).
    Each case asserts:
    - the reason is "overlap with an admitted statement is incomplete";
    - the USD-proposal count is unchanged, so no USD proposal is staged from the
      rejected file. When the EUR-only file comes first, that count is 0.
    - The helper `propose` (`:126-149`) also asserts that the rejected file stages
      nothing at all and exits 7.
  - **Bank IDs, both orders.** `:459-471`
    `test_with_bank_ids_observed_lines_neither_carries_are_told_apart` pins the
    bank-ID exemption: two overlapping EUR statements each observe a *different* USD
    bank ID, and both are admitted. It sits beside the existing
    `test_bank_ids_tell_observed_lines_apart`, which only re-exports one ID.

### For you to decide or know at sign-off (iteration 2)

1. **The rule is pairwise, as 0005 §5 is.** Take an incoming EUR statement A with an
   observed USD line, and two admitted statements: a USD-carrying C that holds the line,
   and a EUR-only B, both overlapping A.
   - A **is rejected**, because of the pair (A, B): neither carries USD.
   - Your carry-forward's first sentence ("if no overlapping statement carries it, fail
     closed") could be read as any-of rather than pairwise, and under that reading A
     would be admitted.
   - I followed the second decision ("follow the literal 0005 §5 rule … do not amend
     0005"), which is pairwise. Changing this would mean a cross-statement pass in
     `_overlap` (`:1021-1053`), not a change to `_matched`.
2. **Consequence, wider than in v1.** With synthesised IDs, a statement that only
   observes a foreign currency can **never** be overlapped by another statement of that
   source unless every such pair has a carrier of the currency. It does not matter
   whether the other statement has a line in that currency, or whether the line is on a
   shared day. That covers a re-export, a mid-month re-download, and a statement
   overlapping the next by a few days. The user's way out is bank-supplied IDs, or a
   statement in that currency. This fails closed, as decided; it is listed so it is not
   a surprise.
3. **Bank IDs stay exempt** in a currency neither carries (`identified`). 0005 `:789`
   limits the "any line rejects" rule to synthesised IDs. Such lines are still deduped
   by ID (`_dedup`), and a changed fact is still "conflicting line for a known bank ID".
4. **A flaky test that predates this patch:**
   `tests/test_balance_chain.py::test_every_admitted_statement_whose_recheck_fails_is_named`
   (`:300-323`, #161's test; this patch does not touch it).
   - **When it fails.** It fails for some `PYTHONHASHSEED` values, for example 29. It
     sorts holds by `str` of a tuple that holds a `set`, and a set's printed order
     depends on the hash seed.
   - **Not this patch.** I reproduced it at seed 29 on the base's own files (a temporary
     local commit, then `git checkout HEAD~1 -- .`, then undone; nothing pushed).
   - **What to expect.** It turned up as 1 failure in one of my full `nox -s test` runs.
     Three later full runs passed. CI may hit it at random.
   - **Not fixed here** (out of scope). It is worth an issue: sort on
     `sorted(set)`, not on `str`.

## Carried over from v1 (unchanged decisions; see `iteration-v1/build-notes.md`)

1. A different memo for a known bank ID is recorded in new `statement_lines.name` and
   `statement_lines.raw_memo`, never by overwriting the proposal.
2. *(Superseded by iteration 2, above. v1 admitted where one of the two had no line in
   the currency.)*
3. The missing-statement rule counts from the first day not already covered.
4. Criterion 5 needs a third statement, because an anchor must be dated before the
   period.
5. The memo-format version is kept as digits, so the reason carries the two numbers.
6. `proposals.status` has no CHECK (that would not be additive). The 0002 document
   columns are not created; ch.5 records them as not built.
7. The upgrade is committed when the store is opened.

## For the PR body

- **Driver-contract requirement:** the driver must put the memo-format version **last**
  in the producer string, space-separated, as a non-negative integer (0005 §4.1).
- **Existing tests rewritten** (unchanged from v1):
  - `tests/test_admission.py`:
    - parametrised cases `overlap` → `overlap-incomplete` and `bank-id-staged` →
      `bank-id-conflicting`;
    - `test_a_closing_balance_without_an_amount_does_not_move_its_file_ahead`;
    - unknown versions `[0, 3, 99]`;
    - `test_a_new_store_has_schema_version_2`.
  - `tests/test_balance_chain.py`:
    - `test_a_missing_statement_rejection_is_tried_again_after_the_others` (A is now
      admitted on the retry);
    - `test_a_rejected_file_is_compared_over_admitted_coverage` (the rejected file now
      lacks the line of the 5th).
- **Overlap per currency:** in a currency neither statement carries, with synthesised
  IDs, any line in it in either statement rejects the incoming one (0005 §5, literal).

## What the folded base held (brief: "Do confirms each")

These are unchanged from v1:

- The base has four tables at `user_version = 1` (base `staging.py:48-103`).
- It has D1's two reasons (base `admission.py:91-92`), plus a third, non-D1 reason,
  `line key already staged`, which is kept.
- The OFX builder is `tests/fixtures/synthetic/ofx_builder.py`.
- **Difference:** there is no `config.toml` or ledger fixture under
  `tests/fixtures/synthetic/`. Both are inline in `tests/test_admission.py` (`World`),
  which the new module reuses.

## Changes (path:line on the patched tree)

v1's list (`iteration-v1/build-notes.md`, "Changes") still holds. The functions after
`_matched` moved by about 1 line: `_on` `:1086`, `_memo_format` `:1100`, `_missing`
`:1112`, `_periodless_link` `:1191`. These did not move: `_dedup` `:955`, `_part`
`:1002`, `_overlap` `:1021`, `_matched` `:1056`. The iteration-2 hunks are listed above.

## Refuting the test

**(a) Genuine red? Yes, at two levels.**
- **Whole patch.** `engine/scripts/run-verify.sh`, with `PDCA_BUNDLE` and
  `PDCA_WORKTREE` set and the production hunks reverted to #30's admission:
  - green: 430 of 430 passed;
  - red: 77 of 430 failed, with no collection or setup errors;
  - verdict: "C4 PASS — red without the fix (77 of 430 failed), green with it".
- **This iteration's fix alone.** I put back only v1's `_matched` loop and branch (all
  else patched) and ran `-k neither_carries`. 4 of 12 cases failed:
  `one-observes` and `nothing-on-the-shared-days`, in both arrival orders. With the
  fix restored, all 12 passed.
  - The bank-ID test passes on both v1 and v2. It pins behaviour that is kept on
    purpose, and it is not part of the red.
  - The restored `admission.py` is byte-identical to the one in `patch.diff` (`cmp`).

**(b) Production path? Yes.** The tests drive `autobook.cli.main(["propose", …])` with
the real config loader, the real ledger reader and the real SQLite store, and read
the store back with `sqlite3`. There is no mock.

**(c) Fixture includes the fault? Yes.** The `one-observes` files are exactly C5's
reported probe: two EUR exports for 1–31 March with `CURDEF` EUR, no USD balance, and
one of them carrying a USD `CURRENCY` override. Both arrival orders are run.
`nothing-on-the-shared-days` puts a USD line in each statement, both off the shared
days.

## What ran, and what did not

- `engine/scripts/run-verify.sh`: C4 PASS, as above.
- `nox -R -s fmt lint types typos docs`: all passed.
- `nox -R -s test-3.14`: three full runs gave 1521 passed, 1 skipped and 15 deselected
  each. One earlier run hit the hash-seed flake (sign-off item 4).
- Target pre-commit hooks: `pre-commit run --files <changed files>` passed.
  - The hooks: forbid machine-local files, gitleaks, and gitleaks on staged blobs.
  - They also ran on the temporary local commit, which was undone.
- `ruff format` is clean over `src tests tools noxfile.py`.
- **Not run:**
  - Python 3.11 to 3.13;
  - the testenv collection gate (Docker);
  - the live and applier tests;
  - a Codex review of the branch, which is due before any push.

**Housekeeping.** Scratch files were left outside the patch. I do not delete files.
- `src/autobook/pipeline/admission.py.v1` and `.py.v2` in the worktree: untracked,
  and not in `patch.diff`.
- `/tmp/admission.v2.py`: a copy I wrote outside the harness roots by mistake.

The harness reclaims the worktree. The `/tmp` file is yours to remove.
