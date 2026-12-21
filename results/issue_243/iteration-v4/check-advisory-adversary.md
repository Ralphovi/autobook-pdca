# Adversarial review: issue 243 / mined-rule-staleness (iteration 4)

**Summary:** I could not break the briefed red→green proof or the carry-forward fixes. Two concrete cases get through. Both follow from the brief as written, so both need a human decision.

## Evidence (re-run)

- **C4-verify holds up.** `gate-logs/C4-verify.log` shows 55 of 666 tests red with the production hunks reverted and 666 of 666 green with them. With the patch applied at `$PDCA_TARGET`, I re-ran `tests/test_rule_staleness.py` myself in a scratch venv: 43 passed.
- **The tests drive the production path, not a copy.**
  - Every B3 test goes through `cli.main` for `trial mine`, `rules accept`, `review-file` and `decide --from` (`tests/test_rule_staleness.py:203-226`, `:251-258`).
  - Only the pending `method = 'rule'` rows are seeded with sqlite (`:240-249`). The brief allows this until #232.
  - One test hand-inserts a count, `test_a_saved_split_and_another_rules_correction_are_told_apart` (`:636-638`). It tests the evidence side, not the counting.
- **The decisive 3/4 vs 9/10 pair asserts the right things.** It checks the line's numbers, the acceptance record, the baseline, the `suspended` flag and the effect through `classify` (`:526-581`). It does not re-assert v2's lift at 3/3.

## What I tried and could not break

- **B1 counting** (`src/autobook/pipeline/decide.py:567-590`).
  - The count is keyed on the `load_facts` row, after `_plan`'s changed-columns filter. So a correction saved again unchanged, a rebind (`replaced` has no `saved` key) and a reject without a typed-over account do not count.
  - Withdraw then redo counts twice: the held value is None, so it counts as different.
  - `--check` on v4 counts but does not write. On v2/v3 it refuses (exit 2) before any write.
- **Races** between `trial mine` and `decide`. `trial mine` reads the counts (`trial.py` `_decisions`) before the corrected rows. A correction that lands in between therefore only adds misses to the line. `rules accept` then refuses the line with CORRECTED_AGAIN, because C no longer matches (`rule_accept.py:391-421`, re-read under `BEGIN IMMEDIATE`).
- **The CORRECTED_SINCE bypass** carried over from iteration 3.
  - An unflagged line of a rule with any counted correction is refused whether or not the file holds it (`rule_accept.py:346-353`).
  - A rule that was accepted and then deleted is refused as DELETED and never re-offered (`rule_staleness.py:73-95`).
  - A rule that was never accepted, was corrected and was then deleted comes back only flagged `stale:0:C`, on numbers that include the misses.
- **Forged or edited flags.** An added, removed or edited flag fails the check value. A moved column fails `_aligned` (`rule_candidates.py` `_parse_line`/`_aligned`).
- **Schema upgrade.** `_upgrade` runs `_SCHEMA_3` only below v3 and `_SCHEMA_4` once. `rule_records` and `rule_corrections` return nothing on older stores, so `rules accept` reads safely before `store.upgrade()`.
- **The stderr note names only `mined-<hex>` IDs** (`trial.py` `_not_offered`). The `auto = false` note names `rule_id(line.candidate)`, which is always a hash ID.

## Findings

- NEEDS-HUMAN [human] — **The lift bar is whatever the user mines with, not the bar the rule was first accepted at.** `src/autobook/pipeline/rule_accept.py:547` sets `suspended = not _meets(line, saved.bars)`. `saved.bars` is the header of the new candidate file, and `parse_bars` (`src/autobook/pipeline/rule_candidates.py:202-207`) accepts `--min-precision 0 --min-held-out 1`.
  - **Reproduced** in a scratch test on the `World` fixture: accept at 0.9/3, record one correction, re-run `trial mine --min-precision 0 --min-held-out 1`, and get `stale:1:1` at 4/3. An `a` on that line records `suspended = 0` and `baseline = 1`. `stale_rules()` returns an empty set and `classify(...).pre_markable` is True.
  - With those bars a line with 0 correct rows and the one miss would also lift.
  - This matches the letter of B3(iii) ("the bars in the candidate file's header"). The correction is "measured", but against a bar the user picks after seeing the miss, which weakens the invariant "lifted only on held-out evidence that includes each counted correction" in practice.
  - The human should decide whether a re-acceptance must meet at least the bars stored in the rule's latest acceptance record (`rule_acceptances.min_precision/min_held_out`).
- NEEDS-HUMAN [human] — **An `x` on a stale offer hides that suspended rule from every later `trial mine`, with no note.**
  - The rejection filter at `src/autobook/pipeline/trial.py:1294-1301` also drops stale lines, keyed on the shown numbers.
  - The note at `:1303` covers only `decisions.stale - found`, and `found` (`:1273`) still holds the rule, so nothing is printed.
  - **Reproduced:** accept, record one correction, mine (`stale:1:1`), save `x`. The next `trial mine` writes no candidate line, prints nothing on stderr, and `stale_rules()` still returns the rule.
  - The rule stays suspended and is never offered again until another correction or new corpus rows change its numbers.
  - The brief does not cover `x` on a stale line. B3(v) only says a stale rule mining cannot re-measure is "never dropped silently". The human should decide whether a rejected stale offer should still be re-offered or at least reported. A suppressed-by-rejection note is a small change once that is decided.

<!-- pdca:leaf-complete -->
