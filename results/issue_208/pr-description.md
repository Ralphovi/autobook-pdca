## Summary
**User impact:** You choose which existing ledger entry matches a statement line. Then an identical copy of that entry appears, and the next review shows both on one line, so you cannot mark your choice again. As the design proposal was written, saving that review unchanged would either drop your choice or refuse the whole file, because of a copy the review itself showed.

This PR amends proposal 0005 and the threat model so that such a choice is kept, which is what the review-file specification already says. Documentation only; no code changes.

Reported in [#208](https://github.com/Ralphovi/autobook/issues/208).

## Motivation
The review-file specification already relies on this "held match" and records that it departs from proposal 0005 (its open question 31). The two documents need to agree before the behaviour is built from them.

## What to look at
The main change is the new paragraph *A held match* in §8.2 of proposal 0005. The rule it describes:

- Save the review unchanged, or without that row, and your choice stays.
- The file is refused if there are now more copies than the review showed, if the entry was changed in a way the review would show, if no entry of your choice is left, or if a later decision changed the row.
- Booking still needs exactly one matching entry. While the copy exists, the line is queued and not booked.

To see the problem, read §8.2, the batch paragraph of §10.3 and *How a queued row is decided* in §18.1 on `main`, next to *A match held, not marked* in the review-file specification.

Two points are still open and are left for follow-up:

- The new text keeps the match when the row is left "as written". The specification also keeps it when only the account on the row has been typed over, with the row still at `?` and no `m`.
- In §10.3, "while an identical copy exists" means a copy of the same entry identity. A look-alike entry with another identity should not by itself queue the match.

## Root cause
Proposal 0005 required a chosen match to resolve to exactly one entry at `decide` as well as later, and withdrew an approval whose file no longer carries `a` or `m`. A held match has neither mark, and its identity can resolve to more than one entry.

## Fix
- §8.2 names the exception at `decide` and says when a match is held, what keeps it and what refuses it. It also states that entries with the same review fingerprint share one line.
- §10.3 puts a kept held match in the apply batch and exempts it from both withdrawal rules.
- §18.1 says an identical second entry queues the row at apply, and lets `decide` allow the held match.
- The threat model carries the same exception in one sentence.

Apply, the read-back, recovery and `autobook resolve` are not relaxed. The review-file specification is not edited; its open question 31 stays to be closed separately (#197).

## Verification
Paths are relative to the repository root; line numbers are with this change applied. `0005` is `docs/design/proposals/draft/0005-beancount-ledger.md`, `v1.md` is `docs/design/specs/review-file/v1.md`.

- **Claim:** the exception is stated once, at `decide` only, and everything else still needs exactly one entry.
  **Checked:** `0005:1566-1567` and `0005:1574-1590`, against `v1.md:952-964` and `v1.md:1008-1013`.
- **Claim:** a kept held match is in the batch and is not withdrawn.
  **Checked:** `0005:1776-1794`, against `v1.md:756-764`.
- **Claim:** §18.1 no longer contradicts §8.2.
  **Checked:** `0005:3660-3672`.
- **Claim:** the threat model agrees with the proposal.
  **Checked:** `.oss-scanner/threat_model.md:870-873`.
- **Test:** none, since this changes design text only. `grep -c 'identical copies'` on 0005 goes from 0 to 1, which shows the text is there, not that it is right. `nox -s gate` passes. A one-off comparison of the row states and file edits against the current parser and decision table agreed with the text; it is not part of this PR, and it did not cover the ledger-side entry counts and fingerprints, which were checked by reading.

Fixes #208
