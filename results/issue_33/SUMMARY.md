# Result — issue 33 / review-file-parse-and-decide

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: `autobook decide --from FILE` checks that the handed-back review file is private, parses it strictly by ID against the review it names and against staging, validates every edited destination account against the live chart of accounts, and records the decisions to staging in one transaction. On any error it aborts with a line number or reason and records nothing. `--check` parses only. Nothing is written to the ledger.
- Success criterion: Together, the two children's test files show all of the following on synthetic data:
  - (A1) Reordered rows and deleted rows parse to the same decisions by ID. An implicit withdrawal (a row the file omits) applies only to `approved` rows.
  - (A2) A typo'd account aborts with exit 5 and its line number. So do: an unknown ID, a duplicate ID or posting line, an unknown status, a date, amount or currency differing from staging, a split posting line whose amount or source account differs, a posting line with no parent or a parent missing a posting, an edit of a trade line's clearing destination, and two `m` on one entry in one account and currency. On every abort, staging is byte-identical (no decision recorded).
  - (A3) A file naming an unknown or stale review, listing a re-proposed row, or containing a row not in its review exits 3 and records nothing.
  - (A4) `a` records `approved` with `approved_account`, and `approved_splits` for a split. `s` records `skipped`. `x` records `rejected`. The difference between proposed and saved is recorded per row (`human_correction`). A decision on an `unverified` row follows the spec (staging-only reapproval or group-aware rejection; `s` a no-op). The corrected rows are readable back as `corrected` index rows.
  - (A5) The threat model's parser abuse cases each abort with exit 5 and record nothing: an oversized file, a malformed ID, a posting number out of range, an account not in the chart, invalid UTF-8, a NUL or control character, and the spec's encoding tricks. No error message quotes a memo, description or account typed.
  - (B1) `decide` refuses with exit 5, recording no decision and naming the reason: a review file of mode `0640`; one owned by another user (injected, see B's falsifiability); a `0600` file carrying a named-user POSIX ACL entry, including one the mask disables; a symbolic link to a `0600` file; a FIFO, which must not block; a file on a file-system type outside the list; and a file changed or replaced between the first check and the read. It accepts a `0600` regular file owned by the user with no ACL on an accepted file system. One synthetic test per case.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: The strict review-file parser, `autobook decide` with `--check`, recording decisions to staging, and the hand-back privacy check of 0005 §12 for `decide`. / out of scope: `autobook apply` (the writer, order 8); the writer lock (#38; where 0005 §12 says "under the lock", this slice runs the second check directly after the first, before parsing); the version gate (§9.3) beyond what the spec's header binding requires; producing candidates or evidence (order 7); `resolve`; the rule-candidate file (#179, which reuses the strictness rules).

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: new-feature
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — N/A — close disposition (no patch to verify)
- C3 Change: none — patch.diff
- C4 Verification (red→green): none — N/A — close disposition (no patch to verify)
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — N/A — close disposition (no patch to verify)
- T2 Shape: none — N/A — close disposition (no patch to verify)
- T3 Runtime: none — N/A — close disposition (no patch to verify)
- T4 Contribution: none — N/A — close disposition (no patch to verify)
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

# Advisory review — SKIPPED (close disposition)

The reviewer leaf was skipped: this bundle's Plan concluded a close / no-fix disposition (split), so there is no patch to review.

- NEEDS-HUMAN — Confirm the close disposition 'split' (no patch was built). Override to a fix path (iterate-to-Do) if the close is wrong.


## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] Confirm the close disposition 'split' (no patch was built). Override to a fix path (iterate-to-Do) if the close is wrong. — Confirmed 2026-12-21: both children are COMPLETE and merged (issue_194 → Ralphovi/autobook#225, issue_195 → Ralphovi/autobook#241); Ralphovi/autobook#33 is closed.

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass (stub oracles).
- Unproven / needs manual run: anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: merged-wider
- Iteration delta (if iterating):
- By / date: Eduard R. / 2026-12-21

## 10. Act candidates (hints for the next Act review)
- (empty is the common case)
