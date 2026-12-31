# Adversarial review: issue 279

**Verdict: could not refute the fix.** The red→green proof reproduces, and no input I tried breaks a success criterion. One consequence of the design needs a human decision. Two smaller points are for information only.

## For the human

- NEEDS-HUMAN [human] — `src/autobook/cli.py:550`, `src/autobook/staging.py:1420`: **one `s` in a review locks every approval made in the same review as soon as `propose` runs again.** I reproduced this through `cli.main`:
  - Save a review with X = `s` and Y = `a`, run `decide` (exit 0), then `propose` with nothing else changed.
  - Handing the same file back to `decide` now exits 3 ("the row was proposed again since this review"). With the `return_skipped()` call removed it exits 0.
  - Y stays `approved`, but the next `review-file` does not list it, because `pending_queue` selects only `pending` rows. The user then has no review file in which to withdraw or correct Y.
  - The dead end already existed for a review with a row whose proposal changes. This patch makes it certain for every review that contains an `s`.
  - The brief accepts stale reviews "on purpose", but does not mention the approved rows in them. Nothing is misbooked today, because `apply` is not built. Decide whether #38 (or an issue of its own) must cover approved rows whose only review has gone stale, since AGENTS.md has `apply --from FILE` book only the rows marked `a` in FILE.

## For information, no action required

- `tests/test_propose_again.py:365` (all three cases) and `:381` (`later`) pass with the production change reverted: they are not among the 27 failures in `gate-logs/C4-verify.log`. They never assert that the skipped row returned, so they guard the claims but do not show the return. Other tests in the module do show it, and the brief promised red only for "one of two gets it". A call to `assert_returned` in each would close the gap.
- `docs/design/architecture/05-building-block-view.md:1789` and `src/autobook/pipeline/disposition.py:1075` still treat a `skipped` line as one an approved transfer may book. `propose` no longer reaches that step with a `skipped` row, so that half of the condition is dead. It is harmless: the returned row is `pending` and is considered as such.

## What I tried

- **Evidence.** I ran the four bundle test modules in a scratch copy, with a scratch virtual environment (beancount 3.2.3, scikit-learn 1.10.0). With the fix, 510 pass. With only the `return_skipped()` call removed, 27 fail and 483 pass, and the failures are the same tests as in the gate log. The tests run the real `cli.main` path. I did not re-run `nox -s gate`; for that I rely on `gate-logs/C4-ci.log`.
- **Mutations of `return_skipped`** (`src/autobook/staging.py:1401`). Each of these made at least one test fail: no revision increase, old match kept, `kept_edit` kept, `rejected` rows returned too, `out_of_scope` rows left out.
- **Edits.** These behaved as the brief says:
  - An account typed over a match and then skipped returns as `queue` with that account and the reason.
  - Three rounds of skip and `propose` keep the typed account, and the correction count stays at 1.
  - A typed account whose matching entry is later deleted comes back as the proposal. `method` and `rule_id` are lost, which is the loss the brief accepts from #317.
- **Transfers.** With one side skipped and the other approved, the skipped side returns as "pending transfer". With the kept side skipped, the pair is formed again with one reservation. Neither case proposes the transfer twice.
- **Failure path.** A ledger that does not load makes `propose` exit 2 and leaves the skipped row unchanged in every column.
- **T2 threat-model row (`unverifiable`).** I see no new input, trust boundary or stored field in this diff. The decision remains the human's at sign-off.

<!-- pdca:leaf-complete -->
