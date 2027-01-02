# Security review (advisory): issue 373

**Attacker-reachable inputs touched:** the OFX line's date, currency and amount (bank or converter), and the ledger as it loads now (`open`/`close` directives and hand-written entries; the user or any tool that edits the ledger). The patch feeds both into the decision whether a row may match and claim an entry. It adds no new input, parser, output channel, file write or network path.

## Findings

No Critical, High, Medium or Low finding. One documentation defect:

- NEEDS-HUMAN [impl] — **Unrated (documentation)**, `.oss-scanner/threat_model.md:700` and `:726`: the threat model no longer describes the code. It says `propose` queues, whatever was decided, a row of a source account "that is not configured or has more than one currency", and names only the unconfigured source as never matched. After `src/autobook/pipeline/disposition.py:482`, a row whose source account is not open on the line's date, or does not declare its currency, is also matched with nothing and claims nothing. The file requires each change that lands code to update it. What shows it: the `closed` and `no-currency` cases of `test_a_source_account_that_cannot_book_the_line_takes_no_match`. Fix: name both holds in the two bullets. This also answers the unverifiable T2 gate; no trust boundary or must-hold property moves.

## What was checked

- **Claims (double booking, High if broken).** Only `matchable` rows enter the matching loop and the claims list, so a held row cannot take an entry from a later line. The claims that admission compares against (`claims_before`) go through the same `_run_search`, so admission and `propose` agree on who holds an entry.
- **Same predicate for both steps.** `matchable` and the stored result both use `_hold`, with the same configuration, currencies and chart. A row cannot be matched under one and held under the other.
- **Approving a held row.** With the account still closed, `a` leaves the row `pending`, with the proposed account or with another one typed over it ("its source or clearing account cannot book it").
- **Ledger restored after `propose` but before the review.** Here `a` on the held row is approved as a create beside the existing entry; on `main` the row would have been a match. This is not raised as a finding: the review lists the entry under the row and warns "an entry already in the ledger may be this line, and creating the row books it again", the same treatment as an entry booked after `propose`. The search again at apply is tracked for the writer (#38).
- **Losing "ambiguous match" on a held row.** With two fitting entries, both still appear under the row, with the same warning, so nothing relevant to a second booking is hidden.
- **Stale reviews.** `CLASSIFIER_VERSION` is raised, and the change from match to queue changes `disposition` and `queue_reason`, which raises the row's `revision`. A review written before it cannot approve the row.
- **Privacy and money.** The reasons are existing fixed texts; no memo, account or amount newly reaches a reason or a log. No monetary arithmetic changes. The new test data is synthetic.
- **Test coverage.** The patch's tests cover the harmful paths: both holds, the claim left to a later line, `a` not approving, a kept edit, two entries, and the closing-day boundary. C4-verify is red without the fix (5 of 159 failed) and green with it.

**How it was run:** the approval and review-text cases above were run with synthetic data on a scratch copy of the target (Beancount 3.2.3, Python 3.13), using a virtual environment that already existed in the shared temporary directory, not one built for this review. The stale-review point and the statement about `main` come from reading the code and the brief, not from a run.

<!-- pdca:leaf-complete -->
