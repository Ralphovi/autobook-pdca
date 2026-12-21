# Result — issue 243 / mined-rule-staleness

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: 
- Success criterion: In `tests/test_rule_staleness.py`, on synthetic rules files and staging stores in `tmp_path`, with bars `--min-precision 0.9 --min-held-out 3` throughout. Pass/miss is by `rule_accept._rule_text`'s rule, `coverage >= 3 and correct >= 0.9 * coverage`. B3 defines which rows count, and they include staging's corrections. So 3 correct corpus rows plus 1 correction (3/4) **misses**, and 9 correct corpus rows plus 1 correction (9/10) **meets**.
  - **B1 Staleness (count, not date).**
    - **What counts as a correction against a rule.** It is a `decide` that writes, on a row with `method = 'rule'` and that `rule_id`, a `human_correction` carrying a `saved` key from a non-null `decide._correction` (`decide.py:347-353`; non-null only when `decision.typed_over`). That happens for the outcomes `create`/`queued` (`:386-397`), `typed_over` (`:398-406`), `skip` (`:425-432`) and `reject` (`:433-441`, stored as `{**kept, **_correction}`).
    - **What is compared.** Only the `saved` account. The write counts when its `saved` differs from the `saved` in the `human_correction` the row held before the write. "Held before the write" means the row as `load_facts` read it (`load_facts` `decide.py:109`; `facts.staged` in `_plan` `:526`). That read happens in the same store transaction as `_write`: the caller holds it (module docstring `:10`, and the docstrings of `record` `:565` and `decide` `:579`). Do does not re-read the row. A held value with no `saved` key counts as different: null, a rebind's `replaced` match record (`:416-422`, `:448-449`), or a reject that kept only a rebind. The correction is counted where it is written, in the same `decide` transaction.
    - **What is not a correction.** A `rebind`, a `rebind_unverified`, and a reject that replaces a match without a typed-over account. Re-saving an unchanged correction is not one either: `typed_over` followed by `create` with the same account counts once.
    - **Recounting.** Re-correcting the same row to a different account counts again. A correction withdrawn and later made again counts again. Withdrawing never lowers the count.
    - **When a rule is stale.** A correction recorded after acceptance makes the rule stale, including on a row staged before acceptance. One recorded before acceptance does not. A mined rule (`created-by = "mined"`) with no acceptance record is stale. One correction suspends: `auto` drops after the first correction beyond the baseline recorded at acceptance.
    - **Tests.** They include:
      - a rebind and a reject without a typed-over account, which leave the rule not stale;
      - a typed-over `skip`, which counts;
      - a typed-over `reject` on a rebound row, which counts once;
      - a second typed-over reject to the same account on that row, which does not count again;
      - a typed-over reject to X on a rebound row followed by `decide` `a` to X, which counts once, not twice.
  - **B2 Effect.** A library function returns the stale-rule set. Passed as `rules.classify(..., not_auto=…)` (`rules.py:630-637`, `_auto` `:709-710`), it makes the row not pre-markable, while the rules file stays byte-identical.
  - **B3 Re-mining and re-acceptance.**
    - **(i) Flagging.** The next `trial mine` writes a line for each stale rule, flagged `stale:N:C`. N is the rule's acceptance count. C is the rule's B1 correction count at mining time: the monotonic counter, which withdrawing never lowers. It is **not** B3(ii)'s set of rows that disagree now. The two are independent: C binds the offer, and B3(ii) supplies the numbers. The check value covers the flag. That line is exempt from 245's already-present suppression (`trial.py:1238-1245`). An `a` on it is exempt from 246's refusal "the rule is already accepted" (`rule_accept.py:282-284`). An unflagged `a` on an accepted rule keeps that refusal (exit 5). Removing or hand-editing a flag fails the check (exit 5, the file's existing EDITED reason).
    - **(ii) The evidence that lifts a suspension (decided with the human 2026-12-20, option d).** A flagged line's held-out numbers are the corpus's held-out result (`rule_candidates.standalone`, `rule_candidates.py:186-231`) plus that rule's corrected staging rows.
      - A corrected staging row is one with `method = 'rule'`, this `rule_id`, and a `human_correction` whose current `saved` differs from the rule's target, whatever the row's status or date. Each adds one to coverage and nothing to correct.
      - Each such row is listed under the line as a `# disagrees` comment, the same as a disagreeing corpus row (`rule_candidates.py:304-307`). A saved split, which has no one account, still counts as a miss.
      - A withdrawn correction (`human_correction` cleared, or `saved` back to the rule's target) is not a miss. A correction on another rule's row does not count.
      - The combined coverage and correct go in the line's columns. They are what `rules accept` records, what it compares with the bars, and what a rejection record is keyed on.
      - Known and accepted: a corrected row the user later books into the ledger by hand and re-exports can count twice, once from staging and once from the corpus. That only keeps a rule suspended longer, and ch.5 states it.
    - **(iii) Lifting.** Re-accepting a flagged line records a new correction-count baseline at C. It lifts the suspension when the line's combined numbers meet both bars (the bars in the candidate file's header, which 245 binds by the check value and 246 stores in the acceptance record). It keeps the suspension when they miss.
      - Required tests:
        - one correction plus 3 correct corpus rows: the line shows coverage 4 and correct 3, the re-acceptance is recorded, and the rule stays in the stale set (suspended);
        - one correction plus 9 correct corpus rows: 9/10, the suspension lifts;
        - a withdrawn correction plus 3 correct corpus rows: 3/3, it lifts;
        - lifting then a further correction: suspended again, next flag `stale:2:2`.
    - **(iv) Refusals.** Each aborts the whole file with exit 5, the line number and a fixed reason that names no account, token, memo or creditor ID. Each leaves the rules file and staging byte-identical, never lifts a suspension, and never appends a rule.
      - A saved offer whose N is not the current acceptance count (older offer).
      - A rule the user has deleted from the file. This is the v3 T5 finding: a `stale:1` offer replayed after deletion and a second correction must not recreate the rule with `auto = true` or mark both corrections as seen.
      - A current B1 (monotonic) correction count that differs from C: a correction made after the offer was saved. A withdrawal after the offer was saved does not change the count, so it is not refused here. Test: offer saved, a further correction, accept refused.
      - A stale line whose target the user edited (TARGET_CHANGED). `trial mine` still writes such a line, so that it is refused rather than dropped silently.
      - A rule whose rules-file entry differs from the mined candidate in any field except `auto`, `held_out` and `mined_cutoff` (RULE_CHANGED). An edited creditor ID or pattern is never re-accepted on the original numbers.
      - **The unflagged record-only path** (`rule_accept.py:296-305`, 246's recovery of a rule a killed run appended without its record), when that rule has any counted correction (CORRECTED_SINCE). Test: killed run, a correction, the same file re-run is refused, both files byte-identical. Without corrections, 246's recovery stands unchanged.
    - **(v) A stale rule that cannot be re-measured (decided with the human 2026-12-20).** When mining no longer produces a stale rule's candidate, `trial mine` names it on standard error by rule ID only and exits as usual. It is never dropped silently, and it stays suspended. Test: a stale rule whose history falls below mining's minimum rows gets no line and the stderr note, and the store and rules file are byte-identical.
    - **(vi) Never raised (decided with the human 2026-12-15, option a).** Re-acceptance never raises a rule whose file line says `auto = false` (`rules.load` refuses duplicate IDs, `rules.py:350-355`; `not_auto` only lowers; the rules file is append-only). When such a rule's numbers meet both bars, `rules accept` writes a note to standard error that its `auto` may now be set by hand, naming the rule ID only. A test asserts the note and that the rules file stays byte-identical.
  - **B4 Schema step.** The count and the baseline are an additive staging step v4 on top of 246's v3 (`SCHEMA_VERSION` `staging.py:75`, `_upgrade` `:531-545`).
    - `propose` and `review-file` upgrade a v2 or v3 store through `open_store` (`:390`).
    - `decide` (`open_current`, `:448`, which upgrades nothing) on a v2 or v3 store:
      - a decision that would record a correction against a rule is refused with exit 2, also under `--check`, and leaves the store byte-identical;
      - one that records no rule correction behaves as on 246's result.
    - `rules accept` on a missing, empty, v1, v2 or v3 store upgrades it to v4 **in the same commit as the record**. This extends 246's in-transaction open path (`open_as_is` `:406`, `store.upgrade()` in `_commit`, `rule_accept.py:363-380`). Its refusals and `--check` leave the store byte-identical, at its old version.
    - `trial mine` and the stale-set function read a v2 or v3 store as it is (`trial.py:1195-1203`), without upgrading or writing:
      - on v2, which holds no acceptance record, every `created-by = "mined"` rule is stale;
      - on v3, which holds acceptance records, every correction count is 0, because no command writes a `method = 'rule'` row before #232.
    - Tests: `rules accept` v2 → v4 and v3 → v4, plus a refusal on v3 that stays v3. `trial mine` on v2 and v3 flags as stated, store byte-identical.
  - **B5 Docs.**
    - Ch.5 (`05-building-block-view.md` `:1617-1622`, `:1698`, `:1968`, `:2013`) describes v4, the correction count, the baseline, the stale flag, the evidence rule of B3(ii) and its double-count note. Store versions are worded correctly: v3 **does** hold acceptance and rejection records; only v2 and older hold none.
    - The threat model (`docs/design/architecture/14-threat-model.md`) updates its lines on re-offers after acceptance and on rule IDs in acceptance messages.
- Repo + branch target: Ralphovi/autobook @ main (built on the wave's integration base that folds 246's accepted result, and with it 245's and #195's: `pdca-integration/main-rd25cefd884af` at `40cbe9c`, `$PDCA_VERIFY_BASE`). **Merge order:** `main` is the final target, not the base this PR can merge onto today. It is published stacked on 246's draft PR #249, which is itself stacked on 245's #248. It is mergeable only after #248 and then #249 have landed on `main`. Until then it stays a draft whose diff is reviewed against #249's head.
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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (62 of 673 failed), green with it
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — security-relevant paths touched and the threat model updated: docs/design/architecture/14-threat-model.md src/autobook/p
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review issue #243, which suspends mined rules after a review correction and requires correction-inclusive evidence before restoring automatic pre-marking.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm prior-art coverage for the changed paths — the brief records seven path searches and a keyword search of closed work, and the supplied history contains one synthetic commit (`brief.md:114`). |
| C2 Reproduction (red pre-fix) | PASS | With the production patch stashed, 62 tests failed during execution, including the case where re-mining returned no offer after the accepted rule was corrected (`tests/test_rule_staleness.py:540`, `gate-logs/C4-verify.log:2225`). |
| C3 Change | PASS | The fitted scope covers correction counting, suspension, remeasurement, re-acceptance, and the v4 migration. The `classify` behavior is exercised here and #232 owns the `propose` integration (`tests/test_rule_staleness.py:509`, `src/autobook/pipeline/rule_staleness.py:16`). |
| C4 Verification (red→green) | PASS | Restoring the patch yielded 673 bundle passes. The frozen full gate shows 2,905 passes and the frozen Docker gate collected 2,917 tests (`gate-logs/C4-verify.log:21`, `gate-logs/C4-ci.log:113`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | PASS | The rerun confirmed that 3/4 leaves pre-marking suspended, 9/10 restores it, and reducing either prior bar cannot clear it (`tests/test_rule_staleness.py:531`, `tests/test_rule_staleness.py:568`, `tests/test_rule_staleness.py:635`). |
| T1 Structure | PASS | A saved correction and its count commit together, so a failed decision cannot advance the baseline evidence independently of the review (`src/autobook/cli.py:564`, `src/autobook/pipeline/decide.py:604`). |
| T2 Shape | PASS | Both threat models cover the new staging-memo output, and the rerun confirmed the memo stayed within a single candidate-file comment (`.oss-scanner/threat_model.md:605`, `docs/design/architecture/14-threat-model.md:76`, `tests/test_rule_staleness.py:724`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | The compatibility tests exercised read-only mining on v2/v3, refusal that preserves the older store, and upgrade committed with acceptance (`tests/test_rule_staleness.py:1060`, `tests/test_rule_staleness.py:1079`, `tests/test_rule_staleness.py:1105`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution gate runs the substantive audit at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Give users the rejection reason for a `stale:0:C` recovery offer after they remove a corrected rule left by an interrupted append — after marking the offer `x`, I observed zero candidate rows and empty stderr on re-mining at identical scores (`brief.md:164`, `src/autobook/pipeline/rule_staleness.py:91`, `src/autobook/pipeline/trial.py:1308`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm that one saved correction should suspend automatic pre-marking and that correction-inclusive re-approval fits the review workflow — this is the policy #232 will put into production (`src/autobook/pipeline/rule_staleness.py:6`, `src/autobook/pipeline/rule_staleness.py:16`). |

The local `nox -s gate` rerun passed formatting, lint, types, licences, spelling, and docs. Its test session passed 2,805 tests and hit socket permission errors in 100 Paperless tests (`tests/test_paperless.py:115`, `.review-nox.log:3808`). Host collection found 2,920 tests. Docker socket access was denied locally, so the container verdict comes from the frozen build and collection log (`gate-logs/C4-testenv-collect.log:10`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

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

### Advisory — security-review

# Security review (advisory): issue 243 / mined-rule-staleness

**Attacker-reachable inputs this diff touches:** counterparty memo text (threat model *Where untrusted input enters* item 1). It now reaches the candidate file from a second place: staging's `raw_memo`, through `Store.rule_corrected` → `rule_staleness.corrected` → `rule_candidates._disagrees`. Inputs that are trusted or local also pass through the diff: the review file handed back (item 5, the user's own intent), the candidate file handed back (the user's own edits, bound by a check value) and the user's rules file. **No ledger write path is touched.** No `book/` code changes, the writer is not built, and nothing here reaches a model backend, paperless or the network.

## Findings

No security finding.

## What I checked

- **Memo → candidate file (item 1).** `src/autobook/pipeline/rule_candidates.py:350` writes the staging token through the same `_quoted` (`:293-298`) as the corpus rows. That is JSON with every `_UNSHOWABLE` character escaped, and the token is cut to `_SHOWN_TOKEN` = 500 (`:94`).
  - Worst case is 500 unshowable non-BMP characters, written as about 12 bytes each, so about 6 KB. That is under the 8192-byte line limit, so a memo cannot make `render`'s self-parse (`:397`) refuse the run.
  - Comment lines are skipped by `parse` (`:433`), so a memo cannot add a line, a column or a candidate.
  - The patch's own test covers the hostile case: `tests/test_rule_staleness.py:724` puts a quote, `\n[[rule]]`, U+2028, CR, NEL, tab, RLO and DEL in the memo, and asserts one comment line and exactly one candidate.
  - The `saved` account shown there comes from a typed correction the parser already checked against the chart of accounts (trusted).
- **Privacy of the stderr notes.**
  - `trial.py` `_not_offered` names only IDs that pass `is_rule_id` (`rule_candidates.py:235-240`, a `mined-` prefix followed by a full hex match) and counts the rest. Test: `:975`.
  - `_rejected` names only IDs built by `_rule_of(candidate)`, which are always hashes.
  - The `auto = false` note in `rule_accept.py` `_plan` names `rule.id` built from the candidate ID, so it is a hash too.
  - No note includes a memo, token, account or creditor ID. The staging rows `trial mine` reads stay in memory, and only the normalised token reaches the 0600 candidate file.
- **A suspension lifted on evidence that never saw the correction (the invariant).** I checked whether an edit to the review file or the candidate file, or a crash, could get around it:
  - **Unflagged line.** It is refused on any counted correction, whether or not the file holds the rule (`rule_accept.py` `_plan`, `CORRECTED_SINCE`). The plan is decided again under `BEGIN IMMEDIATE` from `_Records.read(store)` (`_commit`). The kill-left and deleted-rule replays are tested (`:868`, `:895`, `:805`).
  - **Flagged line.** `_check_offer` binds N and C to the current counts. C is the monotonic counter, so a correction made after the offer refuses it. It also refuses a deleted rule, a rule changed in the file, an edited target (`_check_lines`) and bars lower than the latest acceptance's (`_as_strict`, compared as `Fraction`).
  - **Editing the flag.** Removing or editing the flag fails the check value, and `_aligned` keeps a split column from parsing as a flag (tests `:763`, `:775`).
- **Counting in `decide`.**
  - `_counted` (`decide.py:567-590`) compares the new `saved` value with the one `load_facts` read, inside the same transaction. Both sides are JSON lists (`_plain` `:349-353`, `_current` `:464-466`), so an unchanged re-save is not counted twice. The changed-columns filter drops it anyway.
  - `rule_id` comes only from staging (`CASE WHEN method = 'rule'`, `staging.py` `proposals`), never from the review file, so a memo or an edit to the review file cannot steer a count onto another rule.
  - On a store older than v4 it is refused before any write, under `--check` too (test `:1079`).
  - `count_corrections` uses an upsert that only adds.
- **Money, ledger writes, admission, double-booking, the import boundary, the model adapter.** The diff touches none of them. `Fraction` is used only for the precision bar, never on a monetary path, and amounts read from staging stay integer cents and are not used.
- **Trust assumption, not a finding.** `rules accept` takes the coverage and correct columns from the candidate file as written. The check value catches an editor's slip but is not a signature; that is 245/246's design and the threat model says so. The user who edits the file is trusted, and no untrusted party writes it.
- **Gates.** C4-ci, C4-verify (62 of 673 red before the fix, all green after) and C4-testenv-collect pass. T2 confirms both threat-model files were updated, and the `.oss-scanner/threat_model.md` text matches the code I read (schema v4, the stderr notes, staging memos reaching the candidate file).

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Confirm prior-art coverage for the changed paths — the brief records seven path searches and a keyword search of closed work, and the supplied history contains one synthetic commit (`brief.md:114`).
- [ ] T5 Judgment — Give users the rejection reason for a `stale:0:C` recovery offer after they remove a corrected rule left by an interrupted append — after marking the offer `x`, I observed zero candidate rows and empty stderr on re-mining at identical scores (`brief.md:164`, `src/autobook/pipeline/rule_staleness.py:91`, `src/autobook/pipeline/trial.py:1308`).
- [ ] Validation — fitness-to-purpose — Confirm that one saved correction should suspend automatic pre-marking and that correction-inclusive re-approval fits the review workflow — this is the policy #232 will put into production (`src/autobook/pipeline/rule_staleness.py:6`, `src/autobook/pipeline/rule_staleness.py:16`).
- [ ] **The iteration-4 bars fix does not cover the `stale:0:C` path, so a suspension can still be lifted after lowering the bars.** `src/autobook/pipeline/rule_accept.py:432-433` checks the bars only where the rule has an acceptance record (`latest is not None`). The docstring at `:421` says such a rule "has no bars to be held to but the file's, as a candidate never offered before". That does not hold for the killed-run case that iteration 3 sent through this path (`rule_staleness.py:75-93`, `offered[rule] = (0, count)`). That rule *was* offered and appended with `auto = true`, at the header bars of its candidate file. The kill only lost its record.
- [ ] **Weak test: the split-correction test bypasses the production counter.** At `tests/test_rule_staleness.py:697-710` the split correction is injected with `world.update(..., human_correction=…)` and a hand `INSERT INTO rule_corrections` ("as `decide` would have counted the split"). This proves the `trial mine` side (the `-` account, a miss), but not that `decide._counted` (`src/autobook/pipeline/decide.py:567`) counts a typed-over *split* correction. By reading, the code would count it: `_saved` compares any `saved` value with `==`. Still, no test goes red if a split were skipped. Route one split correction through `decide --from` (or `decide.record`, as the rebind tests do) and assert the count.
- [ ] Scope is far larger than "one logical fix". The brief bundles five changes: (1) a decide-time correction counter, (2) a staging v4 schema step with a mixed decide/propose/accept upgrade matrix, (3) a re-measurement path in `trial mine` that pulls in staging rows, (4) re-acceptance in `rules accept` with six refusal classes, and (5) two docs. It admits about 8 production files and "high" difficulty. The 100 KB size backstop is "noted, not acted on". Each refusal class (TARGET_CHANGED, RULE_CHANGED, CORRECTED_SINCE, older offer, deleted rule, count mismatch) is its own review surface. Consider an explicit human re-confirmation of the unsplit scope, or a seam: count and stale set first, then re-measure and re-accept.
- [ ] The success criterion is mostly testable, but it leans on a harness claim the plan reviewer cannot check from the inputs. The brief says v2 "proved this harness: 51 of 667 red" and cites `iteration-v2/gate-logs/C4-verify.log`, which is not in the inputs. The criterion also depends on `$PDCA_VERIFY_BASE` at `40cbe9c`. The target checkout I can read still has `SCHEMA_VERSION = 3` (`staging.py:75`) and an `open_current` at `:448`, so it is consistent with the folded base. It cannot confirm the 245, 246 and #195 fold itself. Treat "RED because the function does not exist" as unverified until C4 runs.
- [ ] B1's counting rule is intricate and rests on hidden state. A write counts when its `saved` differs from the `saved` in the row's held `human_correction`. The "typed-over reject to X, then `decide` `a` to X, counts once" case needs `decide` to read the pre-write value inside the same transaction. The brief also mixes two notions of "correction": counted-at-write (monotonic, B1) and live-state "disagrees" (B3(ii), which can be withdrawn). `stale:N:C` uses the live count C, yet B1 says "withdrawing never lowers the count". Pin down whether C is the monotonic count or the live count. B3(iv) "live correction count that differs from C" and the "next flag `stale:2:2`" test both read as the monotonic count, and the word "live" invites an implementer to compute the other one.
- [ ] The brief itself concedes a double-count: a corrected row that is later booked by hand and re-exported counts twice. That "only keeps a rule suspended longer", so it is a known false-stale state. There is also no path to lift it besides adding corpus rows. This is a signed-off choice, but the success criterion has no test for it, and "lifts only when evidence meets bars" is therefore not strictly falsifiable for that case.
- [ ] B4 puts a behavioural fork into `decide`. On a v2 or v3 store, a decision that would record a rule correction is refused (exit 2, also under `--check`). Any other decision proceeds. This changes `decide`'s refusal surface, and the brief admits that no command writes `method = 'rule'` rows before #232. So the refusal is unreachable in production and covered only by sqlite-seeded fixtures. The "invariant restored" therefore cannot be observed end-to-end. Every acceptance test is on synthetic seeded rows. Confirm this is acceptable for a bundle whose goal says "loses `auto` without anyone editing the file".
- [ ] B3(vi) leaves a real gap in the user-facing goal. A rule with `auto = false` in its file is never re-raised, and the only guidance is a stderr note. The stale-set function has no production caller until #232 (Ordering note). In production, nothing yet consumes `not_auto`, so the stated goal ("loses `auto`") is delivered only as a library function. The goal wording over-promises relative to what ships. Reword it to "the stale set is computed and exposed", or tie it explicitly to #232.
- [ ] The target is "Ralphovi/autobook @ main", but the brief also says 245 and 246 are unmerged stacked draft PRs (#248, #249) and the real base is `pdca-integration/main-rd25cefd884af` at `40cbe9c`. `dependency-state.json` shows 246 as `exists: true, COMPLETE`, so the declared dependency resolves. But 245 is only an implicit transitive dependency ("one edge folds both"), and the branch target names `main`. If the publisher targets `main`, the PR will be unreviewable or not mergeable until 248 and 249 land. State the actual base branch and the merge-order constraint in the `Repo + branch target` field.
- [ ] The brief's line citations (for example `rule_accept.py:282-284`, `:296-305`, `staging.py:75`, `:448`) match the target checkout where I spot-checked them (`rule_accept.py:284` "the rule is already accepted"; `staging.py:75`, `:406`, `:448`, `:729`, `:934`, `:965`). I could not fault the problem statement's root cause: no correction counting exists at that base. The attack surface is scope and the semantics ambiguity above, not a wrong diagnosis.
- [ ] size backstop — this slice is behaving oversized: patch is 167 KB (threshold 100 KB); 2 round(s) already spent (threshold 2). Recommend answering `iterate-plan` at sign-off and authoring the split in the re-plan (`pdca split`), rather than `iterate-do`: a slice that is too big yields implementation-shaped findings every round, and splitting authors briefs, which is Plan's beat.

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
- Iteration delta (if iterating): Human keeps the no-split decision (iterate-do, not iterate-plan). Fix the implementation issues from iteration 5's review; the rest of the design stands. - Bars gap on the stale:0:C path (killed run: rule appended, acceptance record lost). rule_accept.py:432-433 checks the bars only when an acceptance record exists, so re-mining at --min-precision 0 --min-held-out 1 after a correction lifts the suspension (the adversary's probe: stale:0:1, 4/3, accept exits 0, stale_rules() is empty, classify pre-marks again). Close it: a flagged stale:0:C line with C > 0 never lifts the suspension (the acceptance is recorded, the rule stays stale). Fix the docstring at :421. Test: the adversary's probe, plus the "taken out" variant (rule block removed before re-mining), must not lift and must not append auto = true. - A rejected (x) stale:0:C recovery offer is hidden from later trial mine runs with no message (rule_staleness.py:91, trial.py:1308). Keep hiding it, but print the same rule-ID-only stderr note as for other rejected stale offers. Add a test. - Weak test: tests/test_rule_staleness.py:697-710 injects the split correction with a hand INSERT INTO rule_corrections. Route a typed-over split correction through decide --from (or decide.record) and assert that decide._counted counts it.
- By / date: Eduard Ralph / 2026-12-14

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 8 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
