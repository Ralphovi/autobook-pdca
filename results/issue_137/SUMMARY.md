# Result — issue 137 / reader-b0-review-findings

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: About 17 findings from the local Codex rounds 4–7 on PR #133 (the B0 reader, `src/autobook/book/reader.py`) were left open when the review loop stopped at a round with no P1. Several of them still hold on `origin/main` 12f1bee: include aliases are parsed twice; a main file reached through a symlink can have a plugin supplied beside the link (`insert_pythonpath`); a device file is opened before it is refused; there is an `lstat`-then-resolve race in `owned_file_problems`; and the default `repr` of `Reading` prints the chart of accounts and corpus. The others have no written decision.
- Success criterion: Every item of #137's list has a disposition that a reviewer can check: fixed with a synthetic test (split child-1: the five reader findings, `tests/ledger/test_reader.py`), recorded as accepted or owned in ch.14 §14.4 (child-2: the mixed state, plugins calling `loader.load_file`, glob over symlink cycles, root-name regexes, absolute includes, writer scratch patterns), or filed against its issue (the `coa` v2 items to #135). This is met when both children are COMPLETE.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: Split into two children (see `split-proposal.md`): child-1, reader load hardening in `src/autobook/book/reader.py`; child-2, the ch.14 §14.4 accepted-risk records. / out of scope: the writer's preflight (#38), load diagnostics and includes outside the ledger directory (#134), `coa` v2 validation (#135), and the bytecode cache (#136).

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: FIX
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
- [x] Confirm the close disposition 'split' (no patch was built). Override to a fix path (iterate-to-Do) if the close is wrong.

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
- By / date: Eduard Ralph / 2026-12-21

## 10. Act candidates (hints for the next Act review)
- (empty is the common case)
