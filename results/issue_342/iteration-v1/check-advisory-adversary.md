# Adversarial review — review-file refused unchanged, and double booking

Verdict: the core of the fix was **not refuted**. Two findings, both reproduced against the pre-fix and post-fix source. The first is a comment that breaks a MUST of `v1`; the second is a cost of behaviour 4 that the brief does not mention.

## Findings

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/review_file.py:708`: the renderer changed the account column to `(none)` but not the comment above it. `_creates` still decides between "an account" and "another account" from the raw staged value (`none = not (row.destination or row.splits)`). `v1` R4 (`docs/design/specs/review-file/v1.md:1516-1518`) says `a` "needs another account, or one at all where the row shows `(none)`. The comment MUST say so".
  - **Failing case:** a row with `proposed_account="(split)"`, matched (`search`) to an entry section 7 only offers. `review-file` now writes `(none)` in the column and, above it, "a needs **another account** first". The same row with no staged account gets "a needs **an account** first".
  - Before the patch the column read `(split)`, so the comment was consistent; the patch introduces the mismatch. C360 (`tests/test_review_refusals.py:263`) checks the column only, so no test sees it. Only the text is wrong; no decision changes.
- NEEDS-HUMAN [human] — `src/autobook/pipeline/decide.py:362` (raised at `:537`): G5 does not ask whether **another row already has the entry**, so it refuses a legitimate second payment, with a reason that is not true for that row. `_booked_beside` (`src/autobook/pipeline/review_file.py:766`) states the opposite principle: an entry another row claims "is that row's line, so this one is a second payment".
  - **Failing case:** two bank lines ONE and TWO of -10,00 EUR and one ledger entry H, shown as offered under both. The user saves `m` on ONE and `a` on TWO, `decide` accepts and records both, then the `open` directive goes back to EUR alone. Saving the same file again, for example to decide a further row, now exits 5 for the whole file, saying `a` "cannot book the line beside it". H is ONE's approved match. The pre-fix code accepts this.
  - It also happens where ONE is approved and TWO still pending, and where both marks are in one file recorded for the first time. In the pending cases a new review then accepts the very same `a` on TWO with the ledger unchanged, so the refusal prevented no double booking there.
  - This follows the brief's conditions and `v1` G5 ("nothing else is asked") literally, so it is not a coding slip. The ruling accepted that the user "sometimes has to take a new review", but neither the brief nor C364 to C370 mentions a claimed entry. Decide whether to accept this and add a case for it, or to exempt an entry another row claims.

## Evidence

- **Red→green reproduced** in a scratch copy: 206 passed with the fix. With the three `src/` files reverted, 18 of the 47 tests in `tests/test_review_refusals.py` fail. With `test_the_exception_ends_once_section_7_no_longer_only_offers` in the other module, that is the 19 in `gate-logs/C4-verify.log`. I did not re-run the full `nox -s gate`; for that I rely on `gate-logs/C4-ci.log`.
- **The red is for the stated reasons** for all four behaviours, and the tests run the real CLI or the production parser. One qualification: C365 with `a` (`tests/test_review_refusals.py:411`) is red only because the **message** changed. The pre-fix code already refused that file (exit 5, G3), so it is not evidence of a closed double booking. C364, C365 with `m`, C366, C367, C368 and C370 are: the pre-fix code accepted each.

## Attempted and could not refute

- **G5** (`src/autobook/pipeline/decide.py:362`): four mutations are each caught by tests: dropping the fingerprint comparison, not loading the ledger lines of unmatched rows, `any` to `all`, and one message for every status.
- **The advice in the message**: also followed for a `skipped` row whose entry another row had claimed by then; `propose` and a new review list the row.
- **Untouched parts** (`src/autobook/pipeline/review_parser.py:571`): deleting and renumbering parts, parts shown alike with the same or different accounts, and a chart that also has the account as shown. Ignoring the "shown alike" rule fails C359.
- **Posting-line limit** (`src/autobook/pipeline/review_file.py:1060`): the boundary is right for a split (source posting plus 9999 parts) and for a candidate entry.
- **Withdrawn questions**: no text under `docs`, `src`, `tests` or `.oss-scanner` still points to question 38, 39, 40 or 57.

<!-- pdca:leaf-complete -->
