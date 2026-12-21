# Result — issue 242 / rule-candidates-mine-accept

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: 
- Success criterion: In `tests/test_rule_candidates.py`, on synthetic corpora, coa contracts, rules files and staging stores in `tmp_path` (rules file passed with `--rules`, staging located through `XDG_DATA_HOME`):
  - **A1 Round-trip.** `autobook trial mine --out FILE` writes a candidate file (mode `0600`) with one line per candidate: id, status, tier, match, target, held-out coverage and precision. Every disagreeing held-out row appears as a comment line under its candidate. Marking one `a` and running `autobook rules accept --from FILE` appends exactly one rule, with id `mined-<candidate id>`, to the rules file. #42's `rules.load` loads it unchanged, with `created-by = "mined"`, `mined_cutoff` and `held_out`. A synthetic row it matches is classified by `rules.classify` with `method = rule` and that `rule_id`, and #32's renderer shows it as `rule <rule_id>`.
  - **A2 Rejection.** `x` records the rejection in staging. A second `trial mine` with equal held-out numbers does not offer the candidate; one whose coverage or correct count differs offers it again. A candidate whose rule id `mined-<candidate id>` is already in the rules file is not offered either. **Candidate id:** a fixed-length hash over the candidate's tier, source account, sign, key and **mined** destination (`mining.Candidate`'s fields, `mining.py:331-352`), so it is the same in every run for the same mined rule and holds none of those values in clear. The target the user edits on the line is not part of the id. Test: two `trial mine` runs over the same corpus give the same ids, and a corpus that changes only the held-out rows keeps the id while changing the numbers.
  - **A3 Strict, all or nothing.** Each of the following aborts the whole file with exit 5 and the line number, leaves the rules file **byte-identical**, leaves staging **byte-identical** and records nothing: an unknown id, a bad status character, a duplicated id, an `a` on a candidate whose rule id is already in the rules file (a hand-written rule with that id included), an edited target that is not an open account of `--coa`, or an edited score, cutoff or header bar (caught by a per-line check value over the measured fields and the header's bars). #195's hand-back check refuses a group-readable candidate file the same way. Each refusal names the line number and the reason only (e.g. "line 7: target is not an open account"), never the account, token or creditor ID, so A3 and A5 hold together.
  - **A4 Unproven ⇒ `auto = false`.** A candidate with no held-out rows, or below either bar, is accepted with `auto = false`. One meeting both bars gets `auto = true`.
  - **A5 Privacy.** Nothing either command writes to standard error contains a token, memo, creditor ID or account; the test checks the stderr of every A3 refusal and of A6 against the fixture's tokens, creditor IDs and account names. `trial mine` writes no standard output.
  - **A6 Concurrency.** A second `rules accept` while the first holds the staging transaction is refused with **exit 2**, as `decide` and `review-file` refuse the same `StoreError` (`staging.py:493`; `cli.py:414-416`, `:424-425`, `:485-486`), with nothing appended or recorded. A rules file changed between read and append is refused the same way (exit 2) and stays byte-identical. Because argparse also exits 2, each A6 case then repeats the same accept with the lock released, or the file unchanged, and asserts it succeeds; the reverted tree cannot pass that. No new exit-code constant. The comment at `cli.py:58-62` already holds 0005 §4.3's code-4 cases at 2 "provisionally until the writer lock of #38 lands". Moving contention and changed files to code 4 is #38's change, made for all three writers together.
  - **A7 Schema compatibility.** On a v2 staging store (the base schema, seeded with `sqlite3`): `decide` and `decide --check` behave as on the base and leave the store at v2 (`open_current`, `staging.py:393-429`, must not refuse it for its version). `trial mine` reads it as holding no rejection, writes nothing to it and does not upgrade it. A `rules accept` that refuses (A3, A6) or runs with `--check` leaves it byte-identical, still v2. A `rules accept` that accepts upgrades it to v3 and records in the same commit as the append. `propose` and `review-file` upgrade it through `open_store` as they upgrade v1 today.
- Repo + branch target: Ralphovi/autobook @ main (built on the integration base that folds #195's accepted result, `$PDCA_VERIFY_BASE`, at the time of this revision `pdca-integration/main-rd25cefd884af` @ 2ec2ca9; plain `main` has no `src/autobook/pipeline/handback.py`)
- Scope (one logical fix) / out of scope: 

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
