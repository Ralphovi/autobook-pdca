## Summary
**User impact:** after you hand your bank statements to `autobook propose`, the review shows no suggestion on any line, so you have to decide where every single one belongs by hand.

With this PR, `propose` suggests an account or a split for the lines your rules cover and, if you turn it on, for lines that resemble your earlier bookings.

**Read before approving:** `propose` does not yet check whether a line is already in your books, or whether two lines are the two sides of one transfer. Such lines can be suggested as new entries. Nothing writes to your ledger yet, but an approval you give now stays.

Reported in [#319](https://github.com/Ralphovi/autobook/issues/319). Refs #232.

## Motivation
Proposing where each line belongs is the point of `propose`. The rule engine and the kNN tier already exist, but no command called them.

## What to look at
- **Which lines get a suggestion.** A rule decides first. kNN is asked only for what no rule covers, and only when both thresholds are set in the new optional `[knn]` table. No values are recommended; they should come from backtesting on your own history.
- **Which lines are held back.** A held line is queued with a reason but still shows its suggestion, and you can still approve it. This covers several-currency and unconfigured accounts, among others.
- **Old review files.** If a suggestion changes, a review file written earlier can no longer approve that line. Open reviews become stale for lines that now get their first suggestion; this is intended.

**Interim approval (#320, part of #232).** This ships ahead of the ledger search, transfer pairing and booked-transfer check. Approval is not blocked in the meantime, so an already-booked line, or both sides of a transfer, can be approved and will remain approved on later runs. Check such lines against your books before approving them.

To try it: add a rule that matches a statement line, run `autobook propose`, then `autobook review-file`. The line now shows the rule's target. `pytest tests/test_propose_classify.py` runs the same path on synthetic data.

## Root cause
`propose` stopped after admitting statements. `pipeline/disposition.py` was a stub, and nothing wrote a proposal's classification columns.

## Fix
- **Classification:** `pipeline/disposition.py` decides each pending row with `rules.classify`, in the same transaction and on the same ledger load as admission. Rows that are not pending, or whose match the user chose or rebound, are not touched.
- **Holds:** unconfigured source, several-currency source, and a posting into another source with different currencies. A trade line stays queued for want of a clearing account.
- **Staging:** the result is written without touching decision columns. `revision` rises when the disposition, reason, account, splits, method or rule changes. A change of `confidence` alone does not raise it, although the review shows that value. No schema change.
- **Configuration:** the optional `[knn]` table. A `config.toml` holding an overlong number or too deeply nested values now exits 2 instead of ending in a traceback.
- **Inputs:** a faulty rules file, profile or `[knn]` table exits 2 before the store is opened.
- **Closed standard output:** `_stdout_kept` now opens descriptor 1 if it is closed. Without this, a ledger plugin writing to it could break the load. The helper is shared, so `export`, `review-file` and `decide` get the change too.
- **Docs:** architecture chapters 5, 8 and 9, the threat model and docstrings.

## Verification
Source paths are under `src/autobook/`; test lines are in `tests/test_propose_classify.py`.

| Claim | Code | Test |
|---|---|---|
| Rules give an account or a split, for outgoing and incoming lines | `pipeline/disposition.py:214-238` | `:371`, `:391` |
| kNN proposes a close line, abstains on a far one and learns from review | `pipeline/disposition.py:138-211` | `:495`, `:514`, `:616` |
| A second run changes nothing; a changed target raises `revision` | `staging.py:1245` | `:764`, `:860` |
| A stale review cannot approve a changed or first proposal | `staging.py:1245` | `:818`, `:887` |
| Decided rows and chosen matches are left alone | `staging.py:829` | `:903` |
| Currency and unconfigured-source holds | `pipeline/disposition.py:241-262`, `staging.py:854` | `:985-1191` |
| A failed classification rolls the admission back | `cli.py:490-519` | `:874` |
| Faulty inputs leave staging as it was | `cli.py:465`, `config.py:179` | `:1302-1340` |
| Every row appears in the review, marked `?` | `cli.py:490-519` | `:1351` |
| Closed standard descriptors still classify the rows | `cli.py:862` | `:1406` |

The new tests and one updated staging test fail without the production change (140 of the 215 tests in the three changed test modules) and all pass with it. The full `nox -s gate` run is green.

Known limits:

- The hold that compares another source's currencies with the line's is only tested with EUR lines. The GBP cases, in both directions, are still to be added.
- `decide` accepts an approval of a held line, so the future ledger writer (#38) has to check currencies itself.
- With `[knn]` set, memory use grows with memo length. A memo of millions of characters, which would most likely mean a faulty converter, can take gigabytes.

Fixes #319
