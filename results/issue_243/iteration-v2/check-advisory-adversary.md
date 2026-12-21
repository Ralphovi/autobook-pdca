# Adversarial review — issue_243 (mined-rule staleness), iteration 2

Inputs: patch.diff, brief.md, check-gates.json, gate-logs/. Grounded on `$PDCA_TARGET` (patch applied).

## Refutations that land

- NEEDS-HUMAN [impl] — **An old saved file without the stale flag still lifts a suspension, with no `C` binding.** See `src/autobook/pipeline/rule_accept.py:343-358` and `:546-553`, with `src/autobook/staging.py:1075`. The unflagged path skips the "already accepted" refusal when the rule has no acceptance record (`:343`). If the rules file holds the rule equal (`:352-358`, 246's kill-left recovery), `_record` writes an acceptance whose baseline is the *live* correction count (`staging.py:1075`), with `suspended=False` (`:552`). Here is a concrete failing case:
  1. `rules accept` appends rule R and is killed before COMMIT, so R is in the file with `auto = true` and no record. That makes R stale under B1 ("no acceptance record").
  2. Review corrects a `method='rule'` row of R, so `rule_corrections[R] = 1`.
  3. The user re-runs the **same old saved candidate file** (no `stale:` column). `_offered` ignores the line because `line.stale is None`. `_plan` finds R equal and records an acceptance with baseline 1, so `is_stale` (`rule_staleness.py`) returns False and R pre-marks again.

  The held-out numbers came from before the correction, and the line carries no `C` to compare. This is the same "lift on numbers never measured" defect that the sign-off's option A closed for flagged lines (`:422`), reached through the unflagged door. B3 says a saved offer "never lifts the suspension". The fix: on the unflagged record-only branch, refuse (exit 5, line number, CORRECTED_SINCE-style reason) when `records.corrections.get(rid, 0) > 0`, or more generally when the rule is in `stale` for any reason other than the missing record. Add a test: kill-left rule, a correction, then the same file re-run is refused and both files stay byte-identical. No current test covers this. `tests/test_rules_accept.py::test_the_same_file_run_again_records_a_rule_a_kill_left` has no correction in between.

- NEEDS-HUMAN [human] — **The `stale:N:C` binding proves that no correction came *after* the offer. It does not prove that the offer's numbers *include* the corrections up to `C`.** See `src/autobook/pipeline/trial.py:1245-1262` and `rule_accept.py:422`. `trial mine` measures held-out numbers from the user-supplied `--corpus` export (`mining.mining_rows`, `mining.py:232-243`). That export has no tie to staging's correction count. A correction recorded by `decide` lives in staging (pending, not applied), so it is generally absent from the corpus. The patch's own test shows this: `tests/test_rule_staleness.py:528-543` corrects the row, re-mines over the **unchanged** corpus, gets the same 3/3, and the suspension lifts. The test asserts that as the intended behaviour. So in the brief's main flow, R goes stale after one correction, the user immediately runs `trial mine` then `a`, and the suspension lifts on numbers that never saw the correction that triggered it. Option A at sign-off was meant to stop exactly this ("lift a suspension on numbers that were never measured"). It closes only the later-correction window. Whether re-acceptance must require evidence that the measured corpus reflects the correction is a fitness-to-purpose decision for the human, not a builder slip:
  - one option is a corpus that carries staging's `corrected` rows (AGENTS.md "Provenance tagging");
  - another is to refuse while a counted correction is unapplied;
  - the third is to accept as designed and document it.

## Attempts that did not land

- **The red→green evidence holds.** Per `gate-logs/C4-verify.log`, all 30 test functions of `tests/test_rule_staleness.py` fail with the production hunks reverted (51 of 667 failures in the red leg), and all 667 pass with the fix. The tests go through the real `review-file` → `decide --from` and `rules accept` / `trial mine` CLI paths, not a copy of production logic. The stale-set module is imported inside test bodies, so the red leg is real red, not a collection error. I could not re-run it locally because the sandbox python lacks `beancount`. That is a missing toolchain, not a refutation, and the frozen gate log settles it.
- **Comparing `saved` across a JSON round-trip.** `_plain` (`decide.py:343-347`) emits lists, and `json.loads` gives lists back, so an unchanged re-save compares equal at `decide.py:581`. It does not double-count.
- **Concurrency between `decide` and `rules accept`.** Both run under `BEGIN IMMEDIATE` (`staging.py:604-616`). The live-count re-check in `_commit` runs under that lock, and the baseline subquery reads in the same transaction. I found no window for a correction to slip between the check and the insert.
- **Running the v4 upgrade twice.** `_upgrade` returns early at `SCHEMA_VERSION` (`staging.py:568-575`), so `Store.upgrade()` on a v4 store cannot re-run the `ALTER TABLE`.
- **v2/v3 reads.** `rule_standings` returns `{}` on v2, so every mined rule is stale. On v3 it gives baseline 0 and corrections 0. `decide` refuses a rule correction on v2/v3 even under `--check` (`decide.py:639-641`), via `_fail`'s default exit 2.
- **The RULE_CHANGED comparison.** `_unmeasured` (`rule_accept.py`, using `dataclasses.replace` on `auto`, `held_out` and `mined_cutoff`) compares source, sign, pattern, creditor_id, target, splits, priority and created_by. The candidate header's bars are not rule fields, so a re-mine with different bars does not cause a false RULE_CHANGED.

<!-- pdca:leaf-complete -->
