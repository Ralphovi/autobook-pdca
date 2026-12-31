**Attacker-reachable inputs touched:** the review file as handed back (threat model input 5: the user's marks, plus echoed memo text). The diff also rewrites decision state in the staging store (upgrade to version 7), where the threat model's "accident" source applies (old review file, crash, re-run).

## Findings

No finding on the threat model's severity scale, and nothing that needs a human decision on security grounds.

## What was checked

- **`x` on a row line** (`src/autobook/pipeline/review_parser.py:342-351`). It is refused in the syntax check, before the row's offer or status is looked up, so no offer or status lets it through. The message is fixed text (`:93`) and quotes nothing from the file. The whole file is refused and nothing is recorded. The new test covers all seven offers against all six statuses, plus one `x` among valid rows (`tests/test_review_no_reject.py`, `test_x_is_refused_and_the_advice_of_the_refusal_holds`, `test_one_x_refuses_the_whole_file`).
- **The parser's final `return "skip"`** (`review_parser.py:849`). It used to tell `s` from `x`. Only `s` can reach it now, because `_check_status` admits only `a`, `?` and `s` on a row line. No unknown mark is silently read as a skip.
- **Wider approvals.** `_STATUSES` (`review_parser.py:82-90`) only loses `x`; no offer gains `a` or `s`. A recorded `evidence_only` review still takes no `a`.
- **A rejected row offered `a` by accident.** With the evidence-only offer gone, `_offer` raises for a `rejected` row (`src/autobook/pipeline/review_file.py:494-495`) instead of falling through to an offer with `a`. `review-file` lists `pending` rows only. Both are tested.
- **The version 7 upgrade** (`src/autobook/staging.py:312-317`, `:783-804`). It runs in the transaction already begun, re-reads the version under the lock, and returns early at version 7. A crash therefore leaves version 6 whole, and a second open changes nothing. It sets no approval and touches only `rejected` rows. Rollback inside a caller's transaction and run-once are tested.
- **An old review replayed after the upgrade.** The upgrade keeps `revision`, so a review written before the `x` can still approve the row until the next `propose`. This is not a regression: the base already lets `a` approve a `rejected` row at the same revision, it takes the user's own `a`, and `return_skipped` (`staging.py:1438`) then raises the revision. The threat model now states it.
- **Claims and double booking.** `skipped` and `rejected` are treated alike in the claim check (`src/autobook/pipeline/decide.py:758`) and in the transfer screen (`src/autobook/pipeline/disposition.py:1061`). The status change therefore neither releases nor takes a claim.
- **Privacy, money and boundaries.** The diff adds no log line, network call, model input, float or import on these paths. The new error and comment texts are fixed.

## Note for #38 (unrated; not a defect in this diff)

- `src/autobook/staging.py:306-317`: the upgrade assumes that every `rejected` row in a store below version 7 came from an `x`. `decide` opens older stores without upgrading them (`open_current`, `:700`). If the future `resolve --reject` did the same, it could write `rejected` into a version 6 store. The later upgrade would make that row `skipped`, and `propose` would offer again a line whose entry is already in the ledger, which risks a double booking. `resolve --reject` must require or perform the upgrade first, and must raise the row's revision as the specification says (`docs/design/specs/review-file/v1.md:850`), because `decide` itself treats a `rejected` row like a `skipped` one. Nothing can reach this today: `resolve` is not built.

## Limits

- I could not run the tests here: the local Python lacks a module they need. Test results are from the frozen gate logs: `gate-logs/C4-ci.log` (gate green) and `gate-logs/C4-verify.log` (red without the fix, 63 of 1671 failed; green with it). The rest is from reading the source.

<!-- pdca:leaf-complete -->
