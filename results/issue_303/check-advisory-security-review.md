# Security review (advisory): issue 303, drop `x` for bank lines

**Untrusted or fallible inputs this diff touches:** the saved review file (its status marks and typed-over accounts), as read by `decide`; and the rows of an older staging store, which the version 7 upgrade changes. No statement, memo, model, document or credential path changes.

**Result: no finding on the threat model's scale.** There are no NEEDS-HUMAN bullets.

## What I checked

- **`x` on a row line.** `src/autobook/pipeline/review_parser.py:349` refuses it in the parser's status check, before the row's offer or status is looked at. The message is one fixed text plus the line number, so no memo, account or ID can reach stderr through it. `_STATUSES` (`review_parser.py:82`) allows no `x` under any offer, so removing the reject outcomes in `decide.py` leaves no mark that falls through. In particular, `_decoded`'s final `return "skip"` (`review_parser.py`, end of the function) is reached only by `s`. An `x` on a candidate line is still an unknown mark. One `x` refuses the whole file, including rows marked `a`.
- **Old reviews that recorded `evidence_only`.** The parser still knows that offer, with `?` alone, and still refuses `m` under it. Such a review cannot gain an `a`.
- **Can a rejected row be offered a create?** `_offer` (`src/autobook/pipeline/review_file.py:494`) now raises for a `rejected` row instead of falling through to an offer with `a`. `review-file` lists `pending` rows only, so this is a backstop and not a crash an input can reach.
- **The version 7 upgrade** (`src/autobook/staging.py:312`).
  - It runs in the same transaction as the version bump, under `BEGIN IMMEDIATE`, with the version read again under the lock. A crash leaves the old store or the new one, and a second open changes nothing.
  - It approves nothing. `skipped` and `rejected` both claim no entry (`staging.py:538`), so no claim appears or disappears.
  - It keeps the row's `revision`, so an older review can still approve the row until the next `propose`. The base allowed the same on a `rejected` row, it needs the user's own `a`, and the threat model now says so (`.oss-scanner/threat_model.md:66-74`). It is not a regression.
  - The next `propose` gives the row a new revision and clears its match before searching again (`Store.return_skipped`, `staging.py:1438`). A line the user rejected and then booked by hand returns as `?`, not as an approval.
- **`unverified` rows.** An edit there still exits 5. The new comment for a match whose line an identical entry shares (`review_file.py:850`) no longer promises a withdrawal that would be a no-op. It is fixed text.
- **The designed undo and create bars.** The undo condition moved from "the row is not `rejected`" to "`resolve --reject` has not left the entry to the user", also once the row is `pending` again. This is stricter, and `0005` §10.5 and §11.2, the recovery specification and the threat model agree on it. As the review-file rules stand, an `a` on such a returned row could still create the line a second time. That is not reachable today: nothing writes `rejected` until `resolve --reject` exists. The patch records it as something #38 must settle first (`docs/design/specs/review-file/v1.md`, open question 61), so I do not raise it.

## Tests

The hostile and mistaken cases are covered, not only the friendly path. `tests/test_review_no_reject.py:124` tries `x` under every offer and row status and checks the exact message and an unchanged store. Others cover one `x` beside an `a` (`:154`), an edit on an `unverified` row (`:206`), a `rejected` row with candidates (`:440`), an upgrade that runs once (`:511`), one rolled back with its caller's transaction (`:540`), and `decide` upgrading nothing (`:557`).

I could not re-run the suite: `beancount` is not installed here, so 67 of the 79 tests in the new file fail with that missing module, and the other 12 pass. For test results I rely on the frozen gate evidence: `gate-logs/C4-verify.log` records 68 failures without the fix and a pass with it. The conclusions above come from reading the source, and none of them is a suspected defect waiting for a reproducer.

<!-- pdca:leaf-complete -->
