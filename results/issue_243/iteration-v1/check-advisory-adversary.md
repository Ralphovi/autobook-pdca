# Adversarial review: mined-rule-staleness (issue_243)

**Evidence re-run.** I installed the project into a venv in a scratch copy of `$PDCA_TARGET` and ran the tests.
- Green: `tests/test_rule_staleness.py` plus `tests/test_rules_accept.py` give 276 passed.
- Red: I reverted the production hunks (`src`, `docs`) and moved `rule_staleness.py` aside. 30 of the 34 staleness tests fail. The 4 that pass are the "unchanged behaviour" tests, as they should.
- The tests run the production path: real `review-file` → edited copy → `decide --from`, and real `trial mine` and `rules accept`.

The red leg is weaker than it looks. Most staleness tests go red only through `ModuleNotFoundError` for `rule_staleness`, so I ran mutations on the key branches to check what the tests actually pin.

**Mutations the suite catches.**
- M2: count any `human_correction` change, as v3 of the parent bundle did.
- M3: drop `OLD_OFFER`.
- M4: drop `NO_RULE`.
- M5: drop `NOT_STALE`.
- M6: drop `suspended` on a re-acceptance that misses the bars.
- M7: drop the rules-file target check in `_offered`.
- M8: drop the v2/v3 `decide` refusal.
- M9: drop the target equality in `trial mine`.

Every one of these turned the suite red.

**Attacks that found nothing.**
- Replaying a saved offer after deletion (the T5 case).
- Replaying an offer older than the latest acceptance.
- `x` on a replayed offer.
- An `a` without the flag on an accepted rule (still exit 5).
- A typed-over reject on a rebound row, applied twice.
- A rebind, and a reject without an account typed over (neither counts).
- The `auto = false` note, which names the rule ID only and leaves the file byte-identical.
- The v2/v3 `decide` refusal and `--check` parity (`decide.py:642`).
- `rules accept` upgrading the store inside the record's transaction.
- Counting inside the caller's `BEGIN IMMEDIATE`: `_corrections` reads and `_write` writes in the same transaction, so there is no concurrency gap.
- Rubric money, ledger-write, boundary and privacy classes: not touched, apart from the note text, which is the rule ID only.

## Findings

- NEEDS-HUMAN [impl] — Nothing in the suite tests the "same `saved` as before" guard at `src/autobook/pipeline/decide.py:581`.
  - **What I did:** I deleted the guard (mutation M1). All 276 bundle tests still pass.
  - **Why the tests miss it:** B1's "counts once" tests both re-save a `human_correction` that is identical byte for byte:
    - `tests/test_rule_staleness.py:308`, `typed_over` → `create` to the same account.
    - `tests/test_rule_staleness.py:398-413`, the second typed-over reject.
    
    `_plan` already drops an unchanged column (`decide.py:537`), so nothing is written and nothing is counted. The tests pass without the guard ever running.
  - **A reachable case that needs the guard:**
    1. Do a typed-over reject to `Expenses:Fun` on a rebound row. The held value is `{matched_entry…, proposed, saved: Fun}`.
    2. Decide `a` to `Expenses:Fun`. The written value is `{proposed, saved: Fun}`.
    
    The column changes but `saved` does not. The patch correctly counts 1. With M1 the count is 2. I confirmed both with a probe test in a scratch copy.
  - **Fix:** add this case as a test, so B1's "the value compared is the `saved` account only" has a test that goes red.

- NEEDS-HUMAN [human] — A valid `stale:N` offer, accepted after a further correction, clears a correction it never measured (`src/autobook/pipeline/rule_accept.py:382`, `src/autobook/staging.py` `record_acceptance`, which takes the baseline from `rule_corrections` at commit time).
  - **Failing case** (probe, synthetic fixtures):
    1. Accept the rule, then make one correction (count 1).
    2. `trial mine` writes a `stale:1` offer; mark it `a`.
    3. Make a **second** correction (count 2).
    4. Run `rules accept`. It exits 0, records baseline 2, `stale()` becomes empty, and the rule pre-marks again.
  - **Why it gets through:** the offer binds only the acceptance count, not the correction count. So "older than the current acceptance" is the only staleness check on an offer, and that matches B3 as written.
  - **Why it matters:** the brief's T5 wording is that a replay "must not … mark both corrections as seen", and that is exactly what happens here, only without the deletion.
  - **Open design question:** should the flag carry the correction count, e.g. `stale:N:C`, and refuse a stale count? This is not obviously required, because a correction still in staging may not change the held-out numbers anyway. It needs a human decision on B3's scope, not a builder iteration.

- NEEDS-HUMAN [human] — `trial mine` says nothing about a stale rule whose rules-file target differs from the mined destination (`src/autobook/pipeline/trial.py:1254`, tested as intended at `tests/test_rule_staleness.py:614-621`).
  - **What happens:**
    - 245 lets a user accept a candidate with an edited target.
    - Once such a rule is corrected, it is stale permanently.
    - `trial mine` neither flags it nor explains why. No other command shows the stale set before #232.
    
    The safety property holds: `auto` stays lowered. But the user gets no signal that the rule has stopped pre-marking.
  - **Where it departs from the brief:** B3 says "The next `trial mine` flags a stale rule for re-acceptance". It also describes a target-edited offer being refused *at accept* with a "target is changed in the rules file" reason, which implies the offer exists. The patch drops the line at mine time instead. The `TARGET_CHANGED` refusal at `rule_accept.py:389` is only reachable if the file is edited between mine and accept.
  - **Decision needed:** whether to stay silent, write the flagged line (so accept refuses it with the reason), or write a stderr note.

- T2 (`gate-logs/T2-threat-model.log`, unverifiable): this one is advisory only. `staging.py` gains a new table, and its trust boundary and inputs do not change. I see no threat-model change being needed. I'm leaving the call to sign-off as the gate asks and am not raising it as a refutation.

<!-- pdca:leaf-complete -->
