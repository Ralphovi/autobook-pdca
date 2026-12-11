## Summary

**User impact:** Anyone checking the design documents to see whether Autobook will use paperless bills is told that this is still undecided. In fact the checks have been run on real data and the decision has been made.

This documentation-only change records the results and the decision: **keep bill linking (D3), and defer booking rules based on bills (D4)** until there is meaningful demand for them.

Reported in [#182](https://github.com/Ralphovi/autobook/issues/182).

## Motivation

Whether to build D3 and D4 depended on one question: do linked bills help with the transactions Autobook cannot classify from history? Without a written answer, a contributor cannot tell whether either is still worth working on, or why.

The answer is that they help with few of them: 163 of 13,438 such rows (1.2 %) gain a linked bill, or 3.2 % counting 2024 to 2026 only. Linking a booking to its bill is still useful on its own. Rules built on bills would reach too little to justify them now.

## What to look at

- The new **D2 result** section in proposal 0002, especially its closing **Decision** paragraph. The proposal's own rule says that a small share means it stops at D1 and is revised. D1 has already left the build order, and the paragraph explains the revision that keeps D3.
- The two updated rows in the build order (architecture chapter 9).

The figures are the author's counts-only report from a private paperless instance and ledger history, so they cannot be reproduced from this repository. They include no document content, correspondent names or bill amounts.

For planning: #41 (D3) stays planned and #10 (D4) is deferred. Proposal 0002 stays a draft, and accepting it is a separate step.

## Root cause

Build-order step 4 ends in a decision based on checks and a report that only the author can run, on private data. The tooling was in the repository, but the results were not: `docs/design/architecture/09-build-order-and-roadmap.md:47` still said "the decision is open", and proposal 0002 still listed the D0 checks as pending.

## Fix

In `docs/design/proposals/draft/0002-document-driven-booking-via-paperless.md`:

- add `## D2 result`: the D0 answers, the linkage counts with a split by period, their limits, and the decision;
- mark D4 as deferred;
- update three open questions: tag provenance is open again, because the audit-log test in §5.2 does not work on the instance checked; the date window now has supporting data; paperless permissions are answered.

In `docs/design/architecture/09-build-order-and-roadmap.md`, step 4 becomes done, with the result and decision, and step 12 notes that D4 is deferred.

Not changed here:

- Architecture chapters 7 (`07-deployment-view.md:81-84`) and 14 (`14-threat-model.md:108`, `:149-153`) still describe these paperless checks as pending, or tag provenance as answered. They need a follow-up.
- Two D0 points remain for D3: whether requesting a document version returns an older file, and which Python bindings call sets a transaction's document link.

## Verification

Line numbers are for the two files with this change applied on `main`, unless marked otherwise.

- **Claim:** proposal 0002 records the checks, the counts and the decision.
  **Checked:** `0002-document-driven-booking-via-paperless.md:653-735`; the decision starts at `:725`.
- **Claim:** the rest of the proposal agrees with that result where it reports D4's status and D0's open questions.
  **Checked:** same file, `:601-603` (D4 status) and `:803-813` (open questions).
- **Claim:** the build order states the same decision, and its links point to the new section.
  **Checked:** `09-build-order-and-roadmap.md:47` and `:55`. The `#d2-result` anchors were checked by hand, since the link checker skips anchors.
- **Claim:** the counts are consistent with each other.
  **Checked:** the period rows add up to the totals, and the matching counts add up to 21,328 rows. This does not check them against the private reports.
- **Test:** none, as only documentation changes. Searches for the new heading and decision find nothing before the change and find them after it; the outdated "decision is open" sentence is gone. `nox -s gate` passes, including the documentation link and typo checks.

Fixes #182
