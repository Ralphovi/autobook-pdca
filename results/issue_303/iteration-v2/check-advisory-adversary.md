# Adversarial review: issue 303, drop `x` for bank lines

**Result: I tried to refute the evidence, the fix and the verdict, and could not.** No
finding needs a rebuild or a human decision beyond those the brief already puts to the
human, so there is no NEEDS-HUMAN bullet.

## What I attacked

- **The red→green evidence holds.** In my own virtualenv, the 12 changed or new test files
  give 1671 passed with the fix, as in `gate-logs/C4-verify.log`. The new
  `tests/test_review_no_reject.py` alone, over the unfixed base, gives 52 failed and 13
  passed. The 13 are guards for C4 and similar, not proof of the fix. The refusal and upgrade
  tests run the real commands and `open_store` over a real SQLite file
  (`tests/test_review_no_reject.py:121`, `:341`). I did not re-run `nox -s gate`; for it I
  rely on `gate-logs/C4-ci.log`.
- **A store that a real `x` left behind.** I ran the base code to `decide` an `x`, which left
  a version 6 store with a `rejected` row, then ran the fixed code on that store. `propose`
  upgraded it to version 7, the row came back with a higher revision, and a new review
  approved it. This does not depend on the test's `UPDATE ... SET status = 'rejected'`
  shortcut.
- **Weak assertions.** Six mutations each turned a test red: not clearing `matched_entry` of a
  `chosen` match, running the version 6 step again on a version 6 store, upgrading `approved`
  rows too (`src/autobook/staging.py`, `_SCHEMA_7` and `_upgrade`), allowing `s` under
  `orphan` and under `evidence_only` (`src/autobook/pipeline/review_parser.py:82`), and
  dropping the renderer's refusal of a `rejected` row
  (`src/autobook/pipeline/review_file.py:495`).
- **Side effects of removing the `reject` branches.** By reading `applied()`, `repaired()`,
  `unapplied()`, `_carried()` and `_decoded()` in `decide.py` and `review_parser.py`, I found
  no remaining decision whose outcome changes. The parser's fall-through to `skip` is
  reachable only for `s`, since `_check_status` refuses every other mark first
  (`src/autobook/pipeline/review_parser.py:348`).
- **The findings carried forward from iteration 1.**
  - The blocked-undo text now covers the row that takes no `s`
    (`docs/design/proposals/draft/0005-beancount-ledger.md:2490`), and a test covers its
    `approved` case (`tests/test_review_no_reject.py:215`).
  - The Correlator section now says `propose` leaves a `rejected` row alone
    (`docs/design/architecture/05-building-block-view.md:896`), which matches the code: only
    `skipped` rows are returned (`src/autobook/staging.py:1449`).
  - The threat model describes the row-changing upgrade and the refusal of `x`
    (`.oss-scanner/threat_model.md:66`, `:784`, `:971`).
- **Specification consistency.** Every withdrawn case ID in
  `docs/design/specs/review-file/v1.md` is now named only in the list of withdrawn IDs
  (`:2196-2205`). No reference link in the changed documents is newly undefined or unused.
  Outside that specification, no document still cites G1 or `evidence_only`.

## Observations (no action required for this diff)

- `src/autobook/pipeline/correlator.py:160`: the docstring still says a `rejected` row's match
  "is proposed as the row's next revision". Nothing passes such a row today
  (`src/autobook/staging.py:960` selects `pending` only), and the corrected chapter 5 text
  says so. The patch does not touch this file, and the sentence describes the design that
  comes with #38, so it can be reworded there.
- `docs/design/proposals/draft/0003-windowed-interface-and-command-line.md:171` also offers
  "reject" in the review. The brief puts proposal 0003 out of scope but names only `:218` and
  `:234`, so the follow-up should include `:171`.
- `src/autobook/staging.py:803`: the version 7 step has no version guard, unlike the
  steps before it. That is correct while 7 is the newest version. Whoever adds version 8 must
  guard it, or rows that `resolve --reject` left would become `skipped`. The comment above
  `_SCHEMA_7` says this, but no test can catch it yet.

<!-- pdca:leaf-complete -->
