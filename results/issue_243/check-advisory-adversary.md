# Adversarial review — issue 243 / mined-rule-staleness (iteration 6)

Scope: `patch.diff`, `brief.md` and `check-gates.json`, checked against the target source at `$PDCA_TARGET`. Probes ran on a copy of the target inside this sandbox (`work/src-copy`, `uv run --offline`). The target itself was not written to.

## The evidence: attempted to refute it, could not

- `gate-logs/C4-verify.log` shows the red→green: with the production hunks reverted, 68 of 679 fail (the new file, plus v4 expectations in `test_staging.py`, `test_rules_accept.py`, `test_skeleton.py` and `test_admission.py`), and with the fix all pass. I re-ran `tests/test_rule_staleness.py` on the patched copy: 56 passed.
- The tests run the production path, not a mirror of it:
  - corrections go through `review-file` → edited copy → `decide --from`;
  - re-mining goes through `cli.main(["trial","mine",…])`, and acceptance through `cli.main(["rules","accept",…])`;
  - the stale set comes from the real `rule_staleness.stale_rules`, and the effect is checked by the real `rules.classify(not_auto=…)` (`tests/test_rule_staleness.py:225-248`, `:292-297`, `:336-348`).
- The only hand-written state is the seeded `method='rule'` rows and the "killed run" `DELETE FROM rule_acceptances`. The brief allows both.
- Iteration 5's weak split test is fixed: it now goes through `decide --from` and wraps the real `decide._counted` (`tests/test_rule_staleness.py:718-773`).
- The decisive pair is not tautological. 3/4 stays suspended and 9/10 lifts (`:552-607`), and both assert the record, the stale set and `classify`.
- The C4-ci log shows every gate session ran and passed (fmt/lint/types/test/licences/typos/docs). Nothing was skipped.

## The fix: what I attacked and could not break

- **B1 counting.** I checked each outcome of `_changes` (`src/autobook/pipeline/decide.py:398-458`) against `_counted` (`:567-590`): rebind, reject that keeps only a rebind, re-saving unchanged, withdraw then redo, and saved X → saved Y. Each counts or does not count exactly as B1 says. The `_plan` changed-columns filter (`:540-544`) makes a re-saved correction invisible, so it is not counted again.
- **Races in `trial mine`.** `_decisions` makes several separate reads with no transaction around them (`src/autobook/pipeline/trial.py:1222-1232`): the counts are read before the rows. A new correction can only show up in the evidence if a `decide` commits between those reads. That `decide` raises the count above the C on the line, so accepting the line is refused CORRECTED_AGAIN (`rule_accept.py:467-468`). A correction withdrawn in between only drops a miss from the evidence. Neither order lets a lift through.
- **Replay and bypass routes.** I tried a saved offer after the rule was deleted, an older N, lowered bars, the unflagged record-only replay, and the unflagged replay after taking the rule out. Each is refused before anything is written (`rule_accept.py:369-375`, `:440-475`).
- **Refusal on a v3 store.** Probe: a v3 store, then the original unflagged `a` replayed. It exits 5 ("already accepted") and the store is byte-identical and still at v3. The behaviour is correct.
- **Upgrade from a v4 store.** `_upgrade` returns early at `SCHEMA_VERSION` (`src/autobook/staging.py:574-575`), so the `ALTER TABLE` in `_SCHEMA_4` never runs twice.

## Findings

- NEEDS-HUMAN [human] — **A rule review corrected before its first acceptance can never come back, and `trial mine` keeps offering a line that can never lift it.** The iteration-5 instruction was narrow: "a flagged stale:0:C line with C > 0 never lifts the suspension." `_lifts` goes further and blocks every later acceptance of that rule too (`src/autobook/pipeline/rule_accept.py:478-488`, through `corrected_first` at `:265`).
  - Probe on the `kept` variant: accept `stale:0:1` at 4/3 (suspended, as asked). Then grow the corpus to 12 correct held-out rows. The next line is `stale:1:1` at 13/12, which meets 0.9 and 3. `rules accept` exits 0 with "meets both bars but stays suspended", and the rule stays in the stale set.
  - `stale_from` keeps it stale because the record is suspended (`src/autobook/pipeline/rule_staleness.py:76`), so every `trial mine` offers the line again, and accepting it can never do anything.
  - The user has no way out: an unflagged line is refused as already accepted, and taking the rule out of the file means it is never offered again.
  - The builder's reason is sound: no original bars survive to hold later acceptances to. But making the rule's ID unusable forever, and offering a line that can never lift it, is a design decision the human did not make. Options: keep it as is; hold later acceptances to a fixed minimum instead; or stop offering such a rule and say so on standard error.

- NEEDS-HUMAN [human] — **The option-(d) evidence depends on corrected rows staying in staging, and statement completion (#38) will remove them.** `trial mine` builds the misses from `Store.rule_corrected` (`src/autobook/staging.py:840-851`, used in `rule_staleness.corrected`, `:136-154`). The C that binds the offer is monotonic and kept separately (`rule_corrections`, `staging.py:1091-1100`).
  - AGENTS.md:323 ("In the same staging transaction its rows are removed") says a completed statement's rows are deleted.
  - After #38, the sequence would be: correction, statement completes, re-mine. The line shows `stale:1:1` at 3/3 and lifts. The miss survives only if the hand-booked entry is re-exported inside the moving held-out window. That is the v2 failure ("lift on numbers that never saw the correction") coming back by another route.
  - It cannot happen today: the only `DELETE FROM proposals` is `withdraw` (`staging.py:996-1001`), which runs inside the admitting transaction. It needs a decision now, though: either #38 must keep per-rule miss evidence when a statement completes, or the brief accepts this risk in ch.5 next to the double-count note.

- Informational, not routed: **the recovery offer of a rule the file lacks disappears without a note when mining no longer finds it.** `flagged` offers a corrected, unrecorded rule that the rules file does not hold (`rule_staleness.py:97-99`). The not-found note only covers `decisions.stale - found` (`trial.py:1308`), and `decisions.stale` only holds rules the file holds.
  - Probe: `_corrected_unmeasured(world, "taken out")`, then `history(3, mined=5)`. The candidate file has no lines and standard error is empty.
  - No rule pre-marks because of this, since the rule is not in the file. But iteration 5 asked for a note when the same recovery offer is *rejected*, and this not-found case is the matching gap. It could be fixed in the same place if another iteration happens; it does not justify one on its own.

- Informational, not routed: **B4's "a refusal on v3 that stays v3" test uses a refusal that never opens the store.** At `tests/test_rule_staleness.py:1217` the refusal is "unknown status", raised while the file is parsed, before any staging read. A refusal decided from the records (for example "already accepted") on a v3 store would actually test the claim. My probe of that case passed, so only the test is weaker than the brief's wording; the behaviour is correct.

## Verdict on the reviewer's claims

`check-gates.json` makes no claim I think is unwarranted: C4-verify, C4-ci and testenv-collect are green with real evidence, T2 passes and T4 is deferred to publish. I could not find an input that lifts a suspension on numbers that never saw a counted correction through any route that exists today. The two `[human]` items are about fitness of the design, not defects in the brief's success criterion.

<!-- pdca:leaf-complete -->
