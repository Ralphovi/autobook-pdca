# Adversarial review — issue 243 / mined-rule-staleness (iteration 5)

**Evidence re-run.** I ran `tests/test_rule_staleness.py` on a sandbox copy of `$PDCA_TARGET` using the host's autobook-pdca venv: **50 passed**. The frozen `gate-logs/C4-verify.log` shows 49 of those 50 red with the production hunks reverted (62 of 673 across the bundle suites) and all green with them. The tests drive the production CLI (`trial mine`, `rules accept`, `review-file` → `decide --from`), not a copy of it. The only shortcut is that `method = 'rule'` rows are seeded with sqlite, which the brief allows. The red→green evidence holds.

- NEEDS-HUMAN [human] — **The iteration-4 bars fix does not cover the `stale:0:C` path, so a suspension can still be lifted after lowering the bars.** `src/autobook/pipeline/rule_accept.py:432-433` checks the bars only where the rule has an acceptance record (`latest is not None`). The docstring at `:421` says such a rule "has no bars to be held to but the file's, as a candidate never offered before". That does not hold for the killed-run case that iteration 3 sent through this path (`rule_staleness.py:75-93`, `offered[rule] = (0, count)`). That rule *was* offered and appended with `auto = true`, at the header bars of its candidate file. The kill only lost its record.
  - **Concrete failing case (run as a probe in my sandbox):**
    1. Mine at 0.9/3 and accept. Delete the `rule_acceptances` row, as the existing kill tests do.
    2. Record one typed-over correction through `decide`.
    3. Run `trial mine --min-precision 0 --min-held-out 1`. The line is `stale:0:1`, 4/3.
    4. `rules accept` with `a` exits 0 and records `corrections_baseline=1, suspended=0`.
    5. `stale_rules()` returns `frozenset()` and `classify` pre-marks again at 75%.
  - **"Taken out" variant:** the same steps with the rule's block removed from the rules file before re-mining *append* it with `auto = true` and `held_out = { coverage = 4, correct = 3 }`.
  - This is exactly what iteration 4's rejection named: bars the user lowers after seeing the miss. The original bars are not recorded anywhere for a no-record rule, so any fix needs a design choice. Options: refuse a flagged `stale:0:C` line whose bars are below some floor (defaults? the bars of the rule's `held_out`?), never lift a `stale:0:C` with C>0, or persist the bars in the appended rule text. So this is tagged `[human]`, not `[impl]`. Fairly rare in practice (it needs a SIGKILL between append and commit), but it is the one remaining lift-on-lowered-bars route.
- NEEDS-HUMAN [impl] — **Weak test: the split-correction test bypasses the production counter.** At `tests/test_rule_staleness.py:697-710` the split correction is injected with `world.update(..., human_correction=…)` and a hand `INSERT INTO rule_corrections` ("as `decide` would have counted the split"). This proves the `trial mine` side (the `-` account, a miss), but not that `decide._counted` (`src/autobook/pipeline/decide.py:567`) counts a typed-over *split* correction. By reading, the code would count it: `_saved` compares any `saved` value with `==`. Still, no test goes red if a split were skipped. Route one split correction through `decide --from` (or `decide.record`, as the rebind tests do) and assert the count.
- **Observation, not a finding: the bars ratchet only tightens.** `rule_accept.py:432-433` holds each acceptance to the latest record's bars. One exploratory re-acceptance at, say, 0.99/10, even a lifting one, therefore binds the rule to ≥0.99/10 for good (`test_the_bars_of_the_latest_acceptance_are_the_ones_held_to`). That follows the human's iteration-4 wording ("at least as strict as … the rule's latest approval record"), so it is not raised. It is flagged in case the intended baseline was the *first* or a *lifting* acceptance, not the latest.

**Attempted to refute, could not:**
- `decide` counting:
  - an unchanged re-save is held in `facts` and compared by `saved` value;
  - withdraw-then-remake counts again;
  - a rebind or a match-only reject (no `saved` key) is not counted;
  - a v2/v3 store refuses with exit 2 before any write, also under `--check`.
- The B3(ii) evidence:
  - in `rule_staleness.corrected`, `saved` single accounts are `list[str]`, so `== list(target)` treats a correction saved back to the target as no miss;
  - splits become `None` and count as misses.
- `standalone` maps candidates 1:1, so a stale rule cannot vanish between `mined` and `scored` without hitting the `_not_offered`/`_rejected` notes.
- Count and row reads in `trial mine` happen outside one snapshot, but a correction that lands in between raises C, and `CORRECTED_AGAIN` then refuses.
- The unflagged-line `CORRECTED_SINCE` check runs before the file lookup, both as-is and under the lock (`_plan`), so deleting the block no longer bypasses it.
- An edited flag prefix fails the check value, so it is EDITED (`_aligned` only rejects a moved sign or check column).
- The stderr notes name only `mined-<hex>` IDs.
- No Money, Ledger-write or Boundary surface is touched: `trial mine` stays on `open_current`, and the only writers are `decide`'s and `rules accept`'s existing transactions.
<!-- pdca:leaf-complete -->
