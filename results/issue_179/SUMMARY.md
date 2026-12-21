# Result — issue 179 / rule-candidates-trial-mine

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: Mined rules reach the user's rules file only through a human accept, measured on a held-out period (child A); a mined rule that review corrects loses `auto` without anyone editing the file (child B).
- Success criterion: On synthetic corpora, coa contracts, rules files and staging stores in `tmp_path`, the child test files show:
  - **A1 Round-trip.** `autobook trial mine` writes a candidate file (`--out FILE`, mode `0600`) with one line per candidate: id, status, tier, match, target, held-out coverage and precision; every disagreeing held-out row is a comment line under it. Marking one `a` and running `autobook rules accept --from FILE` appends exactly one rule to the rules file; #42's `rules.load` loads it unchanged, with `created-by = "mined"`, `mined_cutoff` and `held_out`. A synthetic row it matches is classified by `rules.classify` with `method = rule` and that `rule_id`, and #32's renderer shows it as `rule <rule_id>`.
  - **A2 Rejection.** `x` records the rejection in staging; a second `trial mine` with equal held-out numbers does not offer the candidate; one whose coverage or correct count differs offers it again. An already-accepted candidate is not offered again either.
  - **A3 Strict, all or nothing.** An unknown id, a bad status character, a duplicated id, an edited target that is not an open account of `--coa`, or an edited score / cutoff / header bar (a per-line check value over the measured fields and the header's bars) aborts the whole file: exit 5 with the line number, the rules file **byte-identical**, nothing recorded. #195's hand-back check refuses a group-readable candidate file the same way.
  - **A4 Unproven ⇒ `auto = false`.** A candidate with no held-out rows, or below either bar, is accepted with `auto = false`; one meeting both gets `auto = true`.
  - **A5 Privacy.** Nothing either command writes to standard error contains a token, memo, creditor ID or account; `trial mine` writes no standard output.
  - **A6 Concurrency.** A second `rules accept` while the first holds the staging transaction is refused (exit 4, nothing appended or recorded); a rules file changed between read and append is refused the same way, byte-identical. (Code 4 is 0005 §4.3's "another run holds the lock / a file changed during the run", `0005-beancount-ledger.md:288`; `cli.py:52-78` has no constant for it yet, so A adds one beside `_EXIT_REVIEW_FILE`.)
  - **B1 Staleness (count, not date).** A correction (`method = 'rule'`, that `rule_id`, `human_correction` set) recorded after acceptance makes the rule stale — including on a row staged before acceptance; one recorded before acceptance does not; withdrawing a correction never lowers the count (a later correction still counts). A mined rule with no acceptance record is stale.
  - **B2 Effect.** The stale-rule set, passed as `rules.classify(..., not_auto=…)`, makes the row not pre-markable while the rules file stays byte-identical.
  - **B3 Re-mining.** The next `trial mine` flags a stale rule for re-acceptance; re-accepting records a new count and lifts the suspension when the new numbers meet both bars. A rule whose file line says `auto = false` is never raised by Autobook (decided with the human 2026-12-15, option a; supersedes v1 sign-off item 2): `rules accept` only notes, by rule id, that it may now be set by hand. A saved offer older than the current acceptance, or for a rule the user deleted, never restores `auto = true` (the v3 T5 finding).
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: A — `trial mine`, the candidate file and its strict parser, `rules accept` (append; record acceptances and rejections in an additive staging v3), AGENTS.md writer-rule amendment, 0005 §4.2 row amended to `rules accept --from FILE`, ch.5 docs. B — the monotonic per-rule correction count, the stale-rule set for `not_auto`, the re-mining flag in `trial mine`, re-acceptance semantics, ch.5 docs. / out of scope: LLM-drafted candidates (#45); `kind: trade` candidates (#127); the GTK rule builder (#12); `rules cluster|test`; wiring the cascade into `propose` (#232); refusing ledger-included output paths (#110); changing any threshold or algorithm in `mining.py`; packs/export; re-mining on a schedule.

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: likely-fix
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
- By / date: Eduard Ralph / 2026-12-14

## 10. Act candidates (hints for the next Act review)
- (empty is the common case)
