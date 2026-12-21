# Ralphovi/autobook#33 — 6b — Review file: strict parser and decisions to staging (OPEN)

> Fetched from the tracker 2026-12-10 for the #126 plan revision (issue body and human comments; bot triage comments omitted).

**Goal.** Saving the file is the approval; parse it so nothing is misread.

## Scope
- Parse by ID, never by position; unknown ID, status or account aborts the batch with a line number.
- Accounts validated against the live CoA at parse time.
- Decisions go to staging; corrections become `corrected` corpus rows. Nothing is written to the ledger (`autobook decide`).

## Done when (red→green)
Reordered and deleted rows parse correctly; a typo'd account aborts with its line number; nothing is recorded on abort.

Synthetic data only: no real statement, memo, IBAN, document or correspondent name in any fixture.

**Depends on:** #32

**Design:** [proposal 0005](https://github.com/Ralphovi/autobook/blob/main/docs/design/proposals/draft/0005-beancount-ledger.md) (*Review interface*), [AGENTS.md](https://github.com/Ralphovi/autobook/blob/main/AGENTS.md) (*Review interface rules*)


**Added after review of PR #101:** the parser also rejects a currency that differs from staging.


**Added after the local review rounds on PR #101:** split posting lines are parsed by ID; amounts and the source account must match staging, edited destination accounts are checked against the live chart of accounts; the saved postings go to `approved_splits`. `s` sets the new status `skipped`.

**Added after #120 and #123 (§10.3, §12, §18.1):** an edit of a trade line's
clearing destination aborts the parse (exit 5). `decide` checks a file's
chosen matches together: two `m` on one entry in one account and currency
abort. A decision on an `unverified` row is staging-only: `a` is a
reapproval, `x` the same group-aware rejection as `resolve --reject`, `s` a
no-op. An implicit withdrawal (a row the file omits) applies only to
`approved` rows. The syntax comes from the review-file specification (#126).



**Added after the gap review of 2026-12-09 (0005 *Graduation criteria* 4, step 6):** `decide` and `apply` refuse with exit 5, recording no decision, a review file of mode `0640`, one owned by another user, a `0600` file carrying a named-user POSIX ACL entry (even one the mask disables), and a symbolic link to a `0600` file; they accept a `0600` regular file owned by the user without an ACL. One synthetic test per case.


## Comment — eduralph, 2026-11-21T11:51:30Z

From the threat model (chapter 14 §14.5), still open: abuse-case tests for the review-file parser (oversized files, malformed or duplicated row IDs, posting numbers out of range, accounts not in the chart, encoding tricks). Write them alongside this parser.
