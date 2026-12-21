# Result — issue 243 / mined-rule-staleness

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: 
- Success criterion: In `tests/test_rule_staleness.py`, on synthetic rules files and staging stores in `tmp_path`, with bars `--min-precision 0.9 --min-held-out 3` throughout (fixtures "meet both bars" with ≥3 held-out rows at ≥90 % correct and "miss" with fewer rows or lower precision):
  - **B1 Staleness (count, not date).** **A correction against a rule** is a `decide` that writes, on a row with `method = 'rule'` and that `rule_id`, a `human_correction` carrying a `saved` key from a non-null `decide._correction` (`decide.py:347-352`, only when `decision.typed_over`). That happens for the outcomes `create`/`queued`, `typed_over`, `skip` and `reject` (`decide.py:389-403`, `:425-440`). **The value compared is the `saved` account only:** the write counts when its `saved` differs from the `saved` in the `human_correction` the row held before the write. A held value with no `saved` key counts as different: null, a rebind's `replaced` match record (`:416-422`, `:448-449`), or a reject that kept only a rebind. It is counted where it is written, in the same transaction. A rebind, a `rebind_unverified` or a reject that replaces a match without a typed-over account (`decide.py:416-422`, `:433-440`, `:448-449`) is **not** a correction. Neither is re-saving an unchanged correction (`typed_over` followed by `create` with the same account counts once). Re-correcting the same row to a different account counts again. A correction withdrawn and later made again counts again. Withdrawing never lowers the count. A correction recorded after acceptance makes the rule stale, including on a row staged before acceptance. One recorded before acceptance does not. A mined rule (`created-by = "mined"`) with no acceptance record is stale. One correction suspends: `auto` drops after the first correction beyond the baseline recorded at acceptance. Tests include a rebind and a reject without a typed-over account that leave the rule not stale. They also cover: a typed-over `skip`, which counts; a typed-over `reject` on a rebound row, which counts once (its stored value is `{**kept, **_correction}`); and a second typed-over reject to the same account on that row, which does not count again.
  - **B2 Effect.** The stale-rule set, returned by a library function and passed as `rules.classify(..., not_auto=…)`, makes the row not pre-markable, while the rules file stays byte-identical.
  - **B3 Re-mining.** The next `trial mine` flags a stale rule for re-acceptance. That flagged line is exempt from 245's B3 already-present suppression, and an `a` on it is exempt from 246's A8 refusal ("already has an acceptance record"). An unflagged `a` on an accepted rule keeps 246's refusal (exit 5). Re-accepting records a new correction-count baseline, which lifts the suspension when the new held-out numbers meet both bars (the bars in the candidate file's header, which 245 binds by the check value and 246 stores in the acceptance record) and keeps it when they do not. A saved offer older than the current acceptance, or for a rule the user has deleted from the file, aborts the whole file with exit 5 and the line number. It never lifts the suspension, never re-appends the rule, and leaves the rules file and staging byte-identical. This is the v3 T5 finding: a `stale:1` offer replayed after deletion and a second correction must not recreate the rule with `auto = true` or mark both corrections as seen. A stale offer whose target the user edited aborts the same way (exit 5, line number, a reason saying a rule's target is changed in the rules file; no account named), because re-acceptance never appends. **Decided with the human (2026-12-15, option a):** re-acceptance never raises a rule whose file line says `auto = false` (`rules.load` refuses duplicate ids, `rules.py:332`; `not_auto` only lowers, `rules.py:688-689`; the rules file is append-only). When such a rule's new numbers meet both bars, `rules accept` writes a note to standard error that its `auto` may now be set by hand, naming the rule id only (no token, memo, creditor ID or account); a test asserts the note and that the rules file stays byte-identical. This supersedes v1 sign-off item 2.
  - **B4 Schema step.** The count and the baseline are an additive staging step on top of 246's v3 (v4). `propose` and `review-file` upgrade a v2 or v3 store through `open_store`. A `decide` on a v2 or v3 store (`open_current` upgrades nothing) that would record a correction against a rule is refused with exit 2 and leaves the store byte-identical, so a correction is never recorded uncounted. A `decide` on such a store that records no rule correction behaves as on 246's result. **The two commands this brief extends:**
    - `rules accept` on a missing, empty, v1, v2 or v3 store upgrades it to v4 **in the same commit as the record**. It extends 246's in-transaction open path (246 A9), so a baseline is never recorded nowhere. Its refusals and `--check` leave the store byte-identical, at its old version.
    - `trial mine` and the stale-set library function read a v2 or v3 store as it is, without upgrading or writing. v2 holds no acceptance record, so every `created-by = "mined"` rule is stale. On v3 every correction count is 0: no command writes a `method = 'rule'` row before #232, so no rule correction can exist there.
    - There is one test for each of `rules accept` (v2 and v3 → v4, plus a refusal on v3 that stays v3) and `trial mine` (v2, v3: flags as stated, store byte-identical).
- Repo + branch target: Ralphovi/autobook @ main (built on the integration base that folds 246's accepted result, and with it 245's and #195's, `$PDCA_VERIFY_BASE`)
- Scope (one logical fix) / out of scope: 

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: likely-fix
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (41 of 657 failed), green with it
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: unverifiable — security-relevant paths changed without a threat-model update: src/autobook/staging.py — decide at sign-off whether .oss
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review #243’s change to suspend auto-marking after a mined rule is corrected and restore eligibility through re-mining and re-acceptance.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm prior art by affected file path before sign-off. The brief records the parent iteration’s replay and target-edit decisions, but the path-history query returned only the synthetic base commit and the bundle carries no merged-history or closed/rejected-work search record. |
| C2 Reproduction (red pre-fix) | PASS | On the folded base, the independent test recorded a correction through `decide` and the next `trial mine` omitted the corrected rule, reproducing the missing re-acceptance path (`tests/test_rule_staleness.py:456`, `gate-logs/C4-verify.log:402`). |
| C3 Change | PASS | The patch stays within #243’s staging, decision, and re-acceptance scope. The stale set is available to callers, with the production `propose` integration tracked in #232 (`docs/design/architecture/05-building-block-view.md:1782`, `docs/design/architecture/05-building-block-view.md:1800`). |
| C4 Verification (red→green) | PASS | The independent run produced 41 failures out of 657 before the patch and 657 passes after it. Local collection found 2,901 tests, and frozen evidence covers the full suite and container collection (`gate-logs/C4-verify.log:1292`, `gate-logs/C4-ci.log:112`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | PASS | Counting changed saved corrections in the same transaction as the decision preserves the history needed to suspend the responsible rule, even when a correction is withdrawn. The independent suite exercised repeat saves, changed accounts, and withdrawal (`src/autobook/pipeline/decide.py:579`, `src/autobook/pipeline/decide.py:602`, `tests/test_rule_staleness.py:224`). |
| T1 Structure | PASS | Staleness can be queried through a read-only library path, and the staging migration adds tables and columns while preserving existing rows. The import-boundary tests passed (`src/autobook/pipeline/rule_staleness.py:60`, `src/autobook/staging.py:239`, `tests/test_import_boundary.py:46`). |
| T2 Shape | NEEDS-HUMAN | Reconcile the threat model at sign-off. It promises no re-offers after acceptance and no rule IDs in acceptance messages, while the stale offer and successful `auto = false` note change those documented guarantees (`.oss-scanner/threat_model.md:376`, `.oss-scanner/threat_model.md:383`, `src/autobook/pipeline/rule_accept.py:390`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | The v2/v3 exercises confirmed that readers and refusals preserve store bytes and acceptance commits v4 with the baseline. The acceptance transaction checks the rules file before commit (`tests/test_rule_staleness.py:702`, `tests/test_rule_staleness.py:722`, `tests/test_rule_staleness.py:738`, `src/autobook/pipeline/rule_accept.py:452`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The deferred result records that the substantive audit runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Require the rule being re-accepted to match the rule whose held-out results were measured. Changing only the creditor matcher, either before mining or after saving the offer, let `rules accept` exit 0 and restore pre-marking for the unmeasured creditor (`src/autobook/pipeline/trial.py:1254`, `src/autobook/pipeline/rule_accept.py:388`, `src/autobook/pipeline/rule_candidates.py:187`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm the suspension and re-acceptance workflow fits the operator’s review practice. It shifts rows back to manual review after a correction and depends on a fresh held-out evaluation before restoring eligibility (`docs/design/proposals/accepted/0004-rules-first-mined-from-history.md:169`, `docs/design/architecture/05-building-block-view.md:1796`). |

The red run used the target’s exact pre-fix commit with the patched test files retained. The green run used the same commit with the full patch applied. Both ran in scratch copies, and the patch reverse-checked against the supplied target. Local format, lint, type, licence, spelling, and docs checks passed. The full local test run hit sandbox socket restrictions in Paperless tests, and the Docker API was unavailable. The frozen host gate recorded 2,889 passing tests, and the frozen image gate recorded 2,901 collected tests. The docs scan passed when rerun against the supplied Git target after the archive copy lacked Git metadata.

In the additional synthetic probe, the saved offer showed 3/3 for the original creditor. The edited rule retained its ID and target. Both edit timings cleared the stale set and made a row for the replacement creditor pre-markable. The companion probe edited the target in the rules file after saving the offer and confirmed exit 5 with both files byte-identical.

<!-- pdca:leaf-complete -->

### Advisory — adversary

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

### Advisory — security-review

# Advisory security review: issue_243 (mined-rule staleness)

**Attacker-reachable inputs this diff touches:** counterparty text only *indirectly*, as the quoted `match` key of a candidate-file line (threat model "Where untrusted input enters" item 1: it reaches the candidate file through a corpus export). Also the saved candidate file and the rules file, which are the user's trusted intent (but must be parsed structurally), and staging `human_correction` values, which Autobook writes. The diff touches no OFX parsing, ledger write, model adapter or paperless code.

The rubric is `.oss-scanner/threat_model.md`. It rates no "mined-rule suspension" outcome by name, so I rated the findings by analogy with its *Abstention erosion* class (Medium) and the Known-gaps line "a gate that lets a low-confidence proposal through as confident". Neither finding has a production effect today: nothing passes `not_auto` until #232 (`src/autobook/pipeline/rule_staleness.py:78`). Both become live the moment #232 wires the stale set into `propose`.

## Findings

- NEEDS-HUMAN [impl] — **Medium (latent until #232): a correction made after the offer was mined is silently forgiven by re-acceptance.** At `src/autobook/pipeline/rule_accept.py:514` (`_offered`), a `stale:N` offer is bound to the rule's *acceptance count* only. `Store.record_acceptance` (`src/autobook/staging.py:1183-1185`) then takes the baseline from the *current* `rule_corrections` count, inside the commit. A correction that `decide` counts between `trial mine` and `rules accept` is therefore absorbed into the new baseline, and the user's held-out numbers never accounted for it. This is the generalisation of the brief's v3 T5 finding ("must not … mark both corrections as seen"). The patch closes T5 only when the rule was deleted or re-accepted in between (`tests/test_rule_staleness.py:544-579`), not when it is still in the file at the same acceptance count. No test covers this path. Who causes it: accident, or ordinary use (the user keeps reviewing while a saved offer sits in the editor). Reproducer, with synthetic data and the test file's helpers:
  1. `rule = env.accepted()`.
  2. `env.corrected(env.row(rule))` (count 1).
  3. `text = env.offer()`, which carries `stale:1`.
  4. `env.mining.save(_marked(text, POWER="a"))`.
  5. Record a second correction on another `method='rule'` row of `rule`, to a different account (count 2).
  6. `env.accept()` currently returns `(0, "")`, `env.baselines()[-1]` is `(rule, 1, 0)` with baseline 2, and `env.stale() == frozenset()`. The rule is pre-markable again although correction #2 was never offered.

  Fix: also bind the offer to the correction count it was mined at. Either carry it in the checked flag (e.g. `stale:N:C`) and refuse the file (exit 5, line number, `OLD_OFFER`) when the count has moved, or record that `C` as the baseline so later corrections keep the rule stale. Add the test above.
- NEEDS-HUMAN [impl] — **Low: a stale offer re-accepts a rule whose match was edited in the rules file.** `_offered` (`src/autobook/pipeline/rule_accept.py:520`) and `trial mine`'s offer filter (`src/autobook/pipeline/trial.py:925`) compare only `rule.target` with the mined destination. The non-stale path refuses a file-held rule that "differs in any field as `rules.load` reads it" (`rule_accept.py:446`), but the stale path does not apply that check. If the user hand-edits a stale mined rule's `pattern`, `creditor_id`, `source`, `sign` or `priority` but keeps its ID and target, re-accepting the offer lifts the suspension on held-out numbers measured for the *original* match. Those numbers do not describe the rule the file now holds. This is reachable only through the user's own edit of their trusted rules file, hence Low. It still lets an unmeasured rule out of suspension. Reproducer:
  1. Accept the `POWER` creditor rule.
  2. Record one correction.
  3. Replace the rule's `creditor_id` (or widen its `pattern`) in `rules.toml`, keeping `id` and `target`.
  4. Run `trial mine`: it still offers `stale:1`.
  5. Mark it `a` and run `rules accept`: exit 0, and `stale_rules_as_is` no longer contains the rule.

  Fix: on a stale line, compare the file's rule with `_rule_text(line, …)` loaded, ignoring only `auto`, `held_out` and `mined_cutoff`. Refuse a mismatch the way an edited target is refused (exit 5, without naming the account), and do not offer such a rule in `trial mine`.

## What I checked and found clean

- **Candidate-file structure against counterparty text.** The match key is written with `_quoted` (JSON-escaped, unshowable characters escaped) and parsed with `"(?:[^"\\]|\\.)*"`. A token therefore cannot close the quote or inject a `stale:N` column (`rule_candidates.py:612-617`). The flag is part of the check value (`:738`). Even a hand-forged flag with a recomputed check cannot re-accept anything that is not a genuinely stale rule held in the file at the current acceptance count (`rule_accept.py:509-517`).
- **Counting is fail-closed.**
  - `decide` computes the count in the same `BEGIN IMMEDIATE` transaction as the write (`decide.py:603`, `:641-644`).
  - On a store older than v4 it refuses before writing, also under `--check` (`decide.py:594-599`).
  - Withdrawing never decrements: only an UPSERT `+1` exists (`staging.py:1012-1021`).
  - The list/JSON comparison of `saved` is like-for-like, because `_plain` returns lists (`decide.py:343-347`).
- **The `rules accept` re-plan under the lock.** `_plan` and `_offered` run again inside the transaction against `store.rule_standings()` (`rule_accept.py:557`). Re-acceptance appends nothing, and `auto = false` is never raised: only a note naming the rule ID goes to stderr (`:522-523`). That rule ID is a hash with no token, memo or account.
- **Privacy.** None of the new messages (`NO_RULE`, `OLD_OFFER`, `NOT_STALE`, `TARGET_CHANGED`, the decide `StoreError`, the stderr note) carries a token, memo, creditor ID or account. Staging gains only rule IDs and integer counts, so it holds no new personal data.
- **No ledger surface.** No beancount import, no ledger write, no float on a money path. `Bars.met_by` uses `Fraction` on held-out counts, which is not money.
- **T2 gate (unverifiable).** `staging.py` changed without a threat-model update. The new columns hold rule IDs and counts only, and no trust boundary moves. In my judgement no threat-model change is needed beyond a "built" note for staleness, which is for the human at sign-off and is not a finding.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Confirm prior art by affected file path before sign-off. The brief records the parent iteration’s replay and target-edit decisions, but the path-history query returned only the synthetic base commit and the bundle carries no merged-history or closed/rejected-work search record.
- [ ] T2 Shape — Reconcile the threat model at sign-off. It promises no re-offers after acceptance and no rule IDs in acceptance messages, while the stale offer and successful `auto = false` note change those documented guarantees (`.oss-scanner/threat_model.md:376`, `.oss-scanner/threat_model.md:383`, `src/autobook/pipeline/rule_accept.py:390`, `gate-logs/T2-threat-model.log:10`).
- [ ] T5 Judgment — Require the rule being re-accepted to match the rule whose held-out results were measured. Changing only the creditor matcher, either before mining or after saving the offer, let `rules accept` exit 0 and restore pre-marking for the unmeasured creditor (`src/autobook/pipeline/trial.py:1254`, `src/autobook/pipeline/rule_accept.py:388`, `src/autobook/pipeline/rule_candidates.py:187`).
- [ ] Validation — fitness-to-purpose — Confirm the suspension and re-acceptance workflow fits the operator’s review practice. It shifts rows back to manual review after a correction and depends on a fresh held-out evaluation before restoring eligibility (`docs/design/proposals/accepted/0004-rules-first-mined-from-history.md:169`, `docs/design/architecture/05-building-block-view.md:1796`).
- [ ] Nothing in the suite tests the "same `saved` as before" guard at `src/autobook/pipeline/decide.py:581`.
- [ ] A valid `stale:N` offer, accepted after a further correction, clears a correction it never measured (`src/autobook/pipeline/rule_accept.py:382`, `src/autobook/staging.py` `record_acceptance`, which takes the baseline from `rule_corrections` at commit time).
- [ ] `trial mine` says nothing about a stale rule whose rules-file target differs from the mined destination (`src/autobook/pipeline/trial.py:1254`, tested as intended at `tests/test_rule_staleness.py:614-621`).
- [ ] **Medium (latent until #232): a correction made after the offer was mined is silently forgiven by re-acceptance.** At `src/autobook/pipeline/rule_accept.py:514` (`_offered`), a `stale:N` offer is bound to the rule's *acceptance count* only. `Store.record_acceptance` (`src/autobook/staging.py:1183-1185`) then takes the baseline from the *current* `rule_corrections` count, inside the commit. A correction that `decide` counts between `trial mine` and `rules accept` is therefore absorbed into the new baseline, and the user's held-out numbers never accounted for it. This is the generalisation of the brief's v3 T5 finding ("must not … mark both corrections as seen"). The patch closes T5 only when the rule was deleted or re-accepted in between (`tests/test_rule_staleness.py:544-579`), not when it is still in the file at the same acceptance count. No test covers this path. Who causes it: accident, or ordinary use (the user keeps reviewing while a saved offer sits in the editor). Reproducer, with synthetic data and the test file's helpers:
- [ ] **Low: a stale offer re-accepts a rule whose match was edited in the rules file.** `_offered` (`src/autobook/pipeline/rule_accept.py:520`) and `trial mine`'s offer filter (`src/autobook/pipeline/trial.py:925`) compare only `rule.target` with the mined destination. The non-stale path refuses a file-held rule that "differs in any field as `rules.load` reads it" (`rule_accept.py:446`), but the stale path does not apply that check. If the user hand-edits a stale mined rule's `pattern`, `creditor_id`, `source`, `sign` or `priority` but keeps its ID and target, re-accepting the offer lifts the suspension on held-out numbers measured for the *original* match. Those numbers do not describe the rule the file now holds. This is reachable only through the user's own edit of their trusted rules file, hence Low. It still lets an unmeasured rule out of suspension. Reproducer:
- [ ] T2 security-relevant change also updates the threat model unverifiable — security-relevant paths changed without a threat-model update: src/autobook/staging.py — decide at sign-off whether .oss
- [ ] **The `Depends on` id does not match the rest of the brief.** `brief.md:21` says `Depends on: 246`, and `dependency-state.json` resolves `"246": {exists: true, state: "PLANNED"}`. Everywhere else the prerequisite is #242: the target line (`brief.md:9` "folds #242's accepted result"), the ordering note (`brief.md:15` "Depends on #242"), B3 and B4. The plan-review response (`brief.md:24`) even quotes the line as "`Depends on: 242` puts this bundle in a later wave", which is not what line 21 says. There are two possible explanations. Bundle 246 may be the bundle that carries issue #242, in which case the brief should say so. Or the id is a typo, and the wave ordering and the `$PDCA_VERIFY_BASE` fold are keyed on the wrong prerequisite. Either way, the human should confirm that 246 is #242's bundle before sign-off. Also note that 246 is only `PLANNED`, so nothing in this brief that cites #242 (acceptance record, `trial mine` writer, `rules accept`) can be grounded yet. `brief.md:14` admits those citations are still to be pinned.
- [ ] **The thread record is missing, so the problem statement can't be checked against it.** No `notes.json` or `sources/` were provided. The brief rests on human decisions: "Decided with the human (2026-12-15, option a)" (`brief.md:6`), the #232 wiring split (`brief.md:11`), and the v3 T5 prior art (`brief.md:16`). The only evidence offered is pointers to `issue_179/split-proposal.md:49-58` and `issue_179/brief.md:27` (`brief.md:24`), which are not in this bundle. I could not confirm against the tracker that the defect statement or those decisions are accurate.
- [ ] **B4 covers the schema step for `propose`, `review-file` and `decide`, but not for the two commands this brief extends.** Re-acceptance "records a new correction-count baseline" (`brief.md:6`), and `trial mine` reads the count to flag stale rules (B3). The brief never says what `rules accept` or `trial mine` do on a v2 or v3 store. Options include upgrading through `open_store`, refusing like `decide`, or treating the count as 0. On this base `open_current` (`staging.py:393`) upgrades nothing, and `SCHEMA_VERSION` is 2 (`staging.py:69`). An unhandled v3 store under `rules accept` either crashes on the missing v4 column or records the baseline nowhere. A baseline recorded nowhere silently lifts the suspension, which B3's invariant forbids. B4 should cover both commands and have a test for each.
- [ ] **The writer rule depends on an exception that is not in the target.** AGENTS.md `:205-212` says `propose`, `review-file` and `decide` are the only commands that write, and "No other command may write before #38." The brief has `rules accept` write a new baseline record (`brief.md:6`, `brief.md:12` "Re-acceptance stays inside #242's `rules accept` transaction"). That is only legal if #242 (or bundle 246) adds `rules accept` as a scoped writer exception. Nothing on this base shows that it does. If #242 doesn't, this brief adds a new writer and the writer rule is wrong. The brief should cite #242's AGENTS.md amendment, or state that it is a prerequisite.
- [ ] **B1's "differs from what the row already held" can't be tested as written for `reject` and `rebind` rows.** B1 defines a correction as the non-null `_correction` value that "differs from what the row already held". But a typed-over `reject` writes `{**kept, **_correction(...)}` (`decide.py:435-439`), not the bare `_correction` value. `rebind`/`rebind_unverified` write `replaced`, which is a match record and not a `proposed`/`saved` pair (`decide.py:416-422`, `:448-449`). Take a row whose stored `human_correction` is a rebind record, then typed over to the same account. Its new `_correction` value always "differs" from that record, so the criterion counts it, even though B1's own rule (no recount for re-saving an unchanged correction) suggests it shouldn't. The brief should say which value is compared: the `_correction` dict, or the `saved` account inside it. It should also add a test for typed-over `reject` on a rebound row. The same applies to typed-over `skip` (`decide.py:425-430`): under B1 it counts as a correction, but the brief never says so and plans no test for it.
- [ ] **Scope (for the record, not new):** the brief bundles counting and suspension (B1/B2) with the re-mining flag and re-acceptance, including the exit-5 abort paths and the stderr note (B3), plus a schema migration (B4). That is three surfaces in one child. The planner explains why it kept them together (`brief.md:24`), and I don't dispute that the coupling is real. I'm flagging it only because B3's abort and note matrix is where most of the review surface is, and the human has to choose at sign-off whether to keep it in this child or split it out.
- [ ] size backstop — this slice is behaving oversized: patch is 103 KB (threshold 100 KB). Recommend answering `iterate-plan` at sign-off and authoring the split in the re-plan (`pdca split`), rather than `iterate-do`: a slice that is too big yields implementation-shaped findings every round, and splitting authors briefs, which is Plan's beat.

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass (stub oracles).
- Unproven / needs manual run: anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: iterated-to-Do
- Iteration delta (if iterating): Rejected because re-acceptance can lift a suspension on numbers that were never measured. Human decision at sign-off (option A, supplements B3): `trial mine` writes the rule's current correction count C into the stale flag (`stale:N:C`, covered by the check value); `rules accept` refuses the whole file (exit 5, line number, OLD_OFFER-style reason, no account named, both files byte-identical) when the live correction count differs from C. Add a test: offer saved, a further correction, accept refuses. On the stale path, refuse a rule whose rules-file entry differs from the mined candidate in any field except auto/held_out/mined_cutoff (today `rule_accept.py` `_offered` compares only the target; `trial.py` offer filter likewise); an edited creditor/pattern must not be re-accepted on the original numbers. Per B3, `trial mine` must still write a target-edited stale line so `rules accept` refuses it with TARGET_CHANGED, rather than silently dropping it (`trial.py:1254`, `tests/test_rule_staleness.py:614-621`). Add a test for the unchanged-`saved` guard (`decide.py:581`): typed-over reject to X on a rebound row, then decide `a` to X counts once, not twice. Update the threat model's lines on re-offers after acceptance and rule IDs in acceptance messages. Size is fine (49 KB production code, under the 150 KB limit); do not split.
- By / date: Eduard Ralph / 2026-12-14

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 6 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
