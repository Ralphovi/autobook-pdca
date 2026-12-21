# Adversarial review: issue 246, rules-accept-writer (iteration 7)

Scope: this iteration's two carry-forward items. (1) `_got_in` needs the `\n[[rule]]` header before a suffix match counts when the write count is unknown. (2) `STAGING_OVERTAKEN` is used when `_settle` leaves the block because another run recorded some of its rules. I also took a short pass over the rest of the writer. I worked on a copy of `$PDCA_TARGET` inside my sandbox (`work/tree`, run with the instance venv's interpreter and `PYTHONPATH` set to the copy). The target itself was not changed.

## Evidence: re-run, then attacked with mutants

- Not a finding. I re-ran `tests/test_rules_accept.py` on the copy: **242 passed**. The C4-verify red leg (`gate-logs/C4-verify.log`, 241 of 696 failed) compares against the folded base, where `rules accept` does not exist. So it does not show that this iteration's new rows would fail against iteration 6. I checked that myself with mutants of `src/autobook/pipeline/rule_accept.py`:
  - M1, the iteration-6 adversary's `mutant_plugin2` (`held` forced true whenever `_written is None` and F does not load, `:691`): **8 failed**.
  - M2, the old leading-`\n`-only rule (`least = 1` at `:714`): **8 failed**.
  - M3, `overtaken` always False (`:459`): **3 failed**.
  - M4, the `STAGING_OVERTAKEN` branch in `_told` dropped (`:477`): **2 failed**.

  The new rows exercise the production path, through `cli.main` and the real `SQLITE_FULL` two-run test at `tests/test_rules_accept.py:1830-1901`. They are not a parallel re-implementation. The gate logs show every nox session green, with no skips.

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/rule_accept.py:459` and `:477-481`. `overtaken` only compares `plan.appended`, the rules this run appends, with the records read under the lock again. It never looks at this run's **record-only** `a` lines (`_plan`, `:296-299`). **Concrete failing case, reproduced** (sandbox probe built from the existing `_full_last_page` fixture):
  1. F already holds POWER's rule with no record, as a kill before COMMIT leaves it.
  2. Run 1 is given the THREE file. It decides POWER as record-only and appends KAPPA and ZETA.
  3. `SQLITE_FULL` ends run 1's transaction.
  4. In the gap, run 2 accepts a file that marks only POWER `a`, and records it.
  5. Run 1's `_settle` finds `{KAPPA, ZETA}` disjoint from the records. It cuts the block and exits 2 with `STAGING`: "…nothing was changed or recorded: run the same command again".
  6. Running the same file again exits **5**: `candidate file line 6: the rule is already accepted`.

  This is the defect class iteration 6's item 2 fixed, wrong advice after an overtaken staging failure, reached through a line that is in the file but not in B. The state stays consistent and the exit-5 message names the line, so the impact is low. A narrow fix keeps the cut decision on `plan.appended` and picks the message from every accepted line's rule ID. The human scoped item 2 to "some of B's rules", so declining this with a recorded reason is also fair.

## The fix: attempts that did not land

- Not a finding: the residual the human accepted at iteration 6. `_got_in` (`:711-722`) now treats a write of unknown count that stopped inside `\n[[rule]]` behind a W4 save as having got nothing in. In that case the user gets `CHANGED`, and a re-run gives `INVALID` with no "fix or remove the end" hint. The docstring (`:703-707`) states this, and the W4 matrix rows stop after `id = ` (`tests/test_rules_accept.py:1594`), so they still get `CHANGED_UNLOADABLE` as A7 requires. I am not raising it.
- Not a finding: the header rule applies only when `_written is None` (`:708-709`). With a returned count of 1 (only the leading `\n` got in), a renamed non-loading save that ends in `\n` is still told `CHANGED_UNLOADABLE` (`:689`). That matches the brief's wording ("ends with `B[:w]` (w > 0)"), and a 1-byte short write is not realistic. Noted for completeness only.
- I tried to get `take_back` (`:652-663`) to cut wrongly after a W4 save that changes the length, followed by a write-then-`ENOSPC`, where `written` comes from the offset and is therefore off. A cut needs `S + B[:w] == before + B[:w']`, which means B would have to repeat itself. The only small case, S = `before` minus its trailing `\n` with w = 1, gives `written = 0`, so nothing is cut. **Could not refute.**
- I tried to slip a signal in after `signals.committing = True` with COMMIT then failing (`:400-405`), and after `SQLITE_FULL` had ended the transaction (`_handle` drops it at `:531`). In both, the take-back runs before any re-raise. **Could not refute.** The one bytecode between the end of the inner `try` and `signals.committing = True` (`:398-400`) is covered by `_settle` taking the lock again. A gap that small is not worth a row.

## The verdict

- `STAGING_OVERTAKEN` (`:154-159`) still says "the others may have been left…" in the `another-run-records-all` row (`tests/test_rules_accept.py:1888`), where there are no others. The advice still works (mark nothing `a`, run again), so this is wording only. No other claim in `check-gates.json` looks unwarranted: every gating row's log shows what its row claims.

<!-- pdca:leaf-complete -->
