## Summary

**User impact:** Autobook can write its booking proposals to a file for you to review, but it cannot take that file back. Whatever you mark or correct in it goes nowhere.

This PR adds `autobook decide`, which reads the saved file and records your approvals, skips, rejections and account corrections. A file with any mistake is refused as a whole, so nothing is half-recorded. The ledger is not touched.

Reported in [#194](https://github.com/Ralphovi/autobook/issues/194).

## Motivation

In the review interface, saving the file is the approval. Without a way to read it back, the review loop stops after its first half, and corrections cannot be kept for later proposals to learn from.

## What to look at

To try it on a staging store that holds proposals:

1. Run `autobook review-file` and open the file it writes.
2. Mark a row `a`, another `x`, and type a different account over a third marked `a`.
3. Run `autobook decide --from FILE --check`, which validates and records nothing. Then run it without `--check`.
4. Mistype an account or change an amount. The whole file is refused with a line number.

Behaviour you might not expect:

- A row that was approved earlier and is now deleted or unmarked goes back to pending.
- Very long descriptions in the review file are now cut short with `…`, and `review-file` refuses to write a file too large to be read back.
- `decide` is a second scoped exception to the "no command writes before the ledger writer" rule in `AGENTS.md`. It writes staging only.

## Root cause

This is missing functionality rather than a defect. There was a renderer for the review file, but no parser for it, no command to read it and no exit code for a file that does not parse.

## Fix

- `pipeline/review_parser.py`: a pure function from the file's bytes, plus typed facts from staging and the chart of accounts, to one decision per listed row, or the first error.
- `pipeline/decide.py`: applies the specification's decide table, plans every row before writing any, and offers the corrected rows as kNN index rows. Nothing feeds an index with them yet.
- `cli.py`: `autobook decide --from FILE [--check] [--config PATH]`. It reads and writes staging inside one `BEGIN IMMEDIATE` transaction. Exit 3 means the file is not of a current review, and exit 5 means it does not parse or a decision is refused.
- `staging.py`: decision writes on existing columns (no schema change), and an opener that neither creates nor upgrades a store.
- `pipeline/review_file.py`: bounded line and file size, and stored splits are shown as split rows.
- Docs: chapters 5 and 14, both threat models, `AGENTS.md` and the review-file specification.

**Choices this PR makes that neither proposal 0005 nor the specification fixes** (documented in chapter 5, please check them):

- UTF-8 without a byte order mark, and LF line endings only, including the last line. CRLF is refused.
- At most 4 MiB per file and 8192 bytes per line. The writer keeps its lines within 4096 bytes so there is room to type over an account.
- Control, format (bidi included), surrogate and line or paragraph separator characters are refused anywhere in the file.
- Accounts, IDs, dates and amounts are compared byte for byte, with no Unicode normalisation.

**One specification change, please confirm:** `docs/design/specs/review-file/v1.md` now says that `a` on a typed-over account is recorded as usual when the review holds no record of a transfer search for that row. As a result, a transfer to your own account can be approved without any search having run. The later `apply` step is designed to search again, but it is not built.

**Open point:** replacing an orphaned match also writes the former match into `human_correction`, as the specification says, even when the destination is unchanged. Code that counts corrections should test for the `saved` key, not for a non-NULL value. The command cannot reach this case yet.

## Not in this PR, and known limits

- The version gate is not built (#46). The review records no version tuple, so `decide` compares none. A review is stale only by its header and row revisions.
- Candidate (match) lines are parsed, but the command refuses them with exit 5, because no review can show one yet. Approved candidate sets and "unrelated" judgements are not stored.
- The trade step (S2) still has to add rejecting a trade group's unresolved rows together.
- Checks that need the ledger's entries or the batch journal are not made (#38). The privacy check of the handed-back file is not built either.
- If a trade line's clearing account no longer allows the row's currency, `decide` queues that row and still records the others. It should probably refuse the file; only an open or close date change is meant to queue.
- The check that typed decisions obey the rules for `u` does not yet cover a match that became orphaned after the review. This must be fixed before matching is built.

## Verification

Line numbers are those of this branch.

| Claim | Where | Test in `tests/test_decide.py` |
|---|---|---|
| Rows are matched by ID; omitted or unmarked approvals are withdrawn, and other rows are untouched | `src/autobook/pipeline/decide.py:218`, `:355` | `:388`, `:421`, `:452`, `:469`, `:493` |
| Parse errors exit 5 with a line number and record nothing | `src/autobook/pipeline/review_parser.py:342`, `:857`; `src/autobook/cli.py:447` | `:627`, `:681`, `:1445`, `:1457` |
| Stale or unknown reviews exit 3 | `src/autobook/pipeline/review_parser.py:249` | `:706`, `:724` |
| Refusals and `--check` leave the store byte-identical, a version 1 store included | `src/autobook/cli.py:484`, `src/autobook/staging.py:393` | `:777`, `:809`, `:883` |
| An untouched account records the staged account; a typed-over `a` never confirms the old match | `src/autobook/pipeline/review_parser.py:434`, `:723` | `:895`, `:1217` |
| An older review cannot restore a match a later decision ended | `src/autobook/pipeline/decide.py:500` | `:1272` |
| Memo text cannot forge a row, and long descriptions round-trip | `src/autobook/pipeline/review_file.py:631` | `:1469`, `:1487`, `:1504` |

- With the production change reverted, 95 of the 99 tests in the verification run fail; with it, all 99 pass.
- `nox -s gate` passed (2315 passed, 1 skipped). It ran on `main` plus the review-file renderer, before the latest changes to `main`, so CI on this PR is the check against current `main`.
- All test data is synthetic.

Fixes #194
