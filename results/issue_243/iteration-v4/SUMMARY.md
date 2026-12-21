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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (55 of 666 failed), green with it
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

# Advisory review — NOT COMPLETED

The reviewer did not produce a verdict table (reviewer leaf failed: Command '['systemd-run', '--user', '--scope', '--quiet', '--collect', '--property', 'MemoryMax=16G', '--property', 'MemorySwapMax=0', '--property', 'ManagedOOMMemoryPressure=kill', '--', 'codex', 'exec', '--sandbox', 'workspace-write', '--skip-git-repo-check', '-c', 'model_reasoning_effort=high', '--json']' returned non-zero exit status 1.).

<!-- pdca:leaf-status human-empty -->

Failure class: **substantive — needs a human.** The leaf ran but did not yield a usable verdict; do not assume an infra blip. See `check-review.error.log` in this bundle for the captured error.

- NEEDS-HUMAN — re-run the Check reviewer; this bundle has no advisory review and must not be accepted until one exists.

### Advisory — adversary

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

### Advisory — security-review

# Security review (advisory) — issue 243 / mined-rule-staleness

**Attacker-reachable inputs this diff touches:** counterparty memo text (threat-model entry 1), which now also reaches the rule candidate file from **staging's `raw_memo`** (`Store.rule_corrected`, `src/autobook/staging.py:765-776` → `rule_staleness.corrected`, `src/autobook/pipeline/rule_staleness.py:287-305` → `rule_candidates._disagrees`, `src/autobook/pipeline/rule_candidates.py:1043-1045` in the diff), and not only from the corpus export. Also the review file handed back (entry 5), whose typed-over accounts `decide` now counts against a rule. The candidate file handed back to `rules accept` and the rules file are the user's own trusted input. Their *structure* still matters, because a rule must not be lifted on numbers that never saw a correction.

## Findings

- NEEDS-HUMAN [impl] — **Low** (test gap on a newly attacker-reachable path) — `src/autobook/pipeline/rule_staleness.py:303-304` together with `src/autobook/pipeline/rule_candidates.py` `_disagrees`. A counterparty's memo stored in staging is normalised and written into the candidate file as a `#     disagrees` comment under a stale rule's line. The writer escapes it through the same `_quoted` helper as the corpus rows. That helper is tested with hostile memos in `tests/test_rule_candidates.py:636-709`, but only for **corpus** rows (`held_out_disagreeing`). Every staging-sourced row in `tests/test_rule_staleness.py` uses the friendly `MEMO = f"CRED+{CREDITOR} SVWZ+ABSCHLAG"` (patch.diff:1901). I found no defect: escaping is centralised and `render` round-trips through `parse`. What is missing is a test that holds this property on the new path, in case `_disagrees` or the staging path later stops sharing the helper. Suggested test: seed a pending `method = 'rule'` row whose `raw_memo` is `'EVIL" }\n[[rule]]\nid = "x\u2028\u202e\x7f'` (synthetic), correct it through `review-file` / `decide --from`, run `trial mine`, then reuse `_one_line_each` and `_round_trip` from `test_rule_candidates.py`. The file must keep one line per candidate and contain none of `\x7f\x85\u2028\u202e\r\t`.
- NEEDS-HUMAN [impl] — **Low** (rubric drift, docs) — `.oss-scanner/threat_model.md:599-600`. "Where untrusted input enters", item 1, still says memo text reaches "the rule candidate file (through a corpus export)". After this patch it also gets there from staging's raw memo, through a stale rule's `disagrees` comments (`threat_model.md:388-391` describes the numbers but not that the memo-derived token is shown). The fix is to add "and, for a stale rule's line, from staging's corrected rows" to item 1, so later reviewers see that staging memos now leave staging for this one `0600` file. That is still not a log, pack or model, so *What must hold* is not broken.

## Checked, no finding

- **Lifting a suspension on numbers that never saw a correction.**
  - A flagged line is bound to N and C. `_check_offer` (`src/autobook/pipeline/rule_accept.py:765-790` in the diff) compares both with the counts read again under the `BEGIN IMMEDIATE` lock in `_commit`. A correction after the offer refuses with CORRECTED_AGAIN, an acceptance after it with ACCEPTED_SINCE, a deleted accepted rule with DELETED, and a field edit with RULE_CHANGED.
  - The iteration-3 bypass (delete the `[[rule]]` block, then replay the unflagged `a`) is closed: `_plan` refuses any unflagged line with `corrections > 0` before it looks up `existing`.
  - `stale:0:C` appends only where the file lacks the rule and no acceptance exists. The appended text's `auto` and the record's `suspended` both come from `_meets` on the line's combined numbers.
  - Because the check value covers the flag, removing, adding or editing a flag fails as EDITED. `_aligned` stops a column split from turning into a flag column.
  - The new optional regex group in `_LINE` is bounded by space separators: no catastrophic backtracking on a line of at most 8192 bytes.
- **A correction recorded uncounted.**
  - `_counted` runs in `decide` and in `record`, on the facts read in the same transaction, before `_write`, and also under `--check`. A store below v4 raises `StoreError` before anything is written.
  - `ProposalRecord.rule_id` is set only where `method = 'rule'` (staging.py `CASE WHEN`), and `rule_corrected` filters on the same condition.
  - `human_correction.saved` (`decide._plain`: a list of account components, or a list of split dicts) is compared like for like on both sides. A split is never equal to the target, so it counts as a miss and renders as `-`.
  - `count_corrections` only ever adds.
- **Standard-error notes (personal data).**
  - `trial mine` names a stale rule only when `is_rule_id` fullmatches `mined-` plus a 16-hex hash. Any other ID is reported as a count only (`trial.py` `_not_offered`).
  - The `auto = false` note from `rules accept` names `rule.id` built from the checked candidate ID (`_own_id(line) == line.candidate`). It never shows a token, creditor ID or account.
  - No refusal reason quotes a value.
- **Schema step.** `_upgrade` returns early at v4 and adds `_SCHEMA_3` only below v3. `open_current` accepts v2 to v4 without writing. `rules accept` refusals and `--check` happen before `store.upgrade()` inside the transaction, so the store stays byte-identical.
- **Untouched invariants.**
  - No ledger file is written, so the boundary holds: no `beancount` import outside the ledger package.
  - Money is unaffected: the counts are integers, and the precision comparison uses `Fraction`.
  - No model, network or new writer is involved. `trial mine` stays read-only on staging.
- **Not a security finding, noted for the human's awareness only.** A stale line the user rejected (`x`) is dropped on a later `trial mine` at the same shown numbers, without the stderr note (`trial.py` rejection filter after `offers`). The failure direction is safe: the rule stays suspended.

The gates (`check-gates.json`: C4-ci, C4-verify, C4-testenv-collect and T2 all pass) do not contradict any of the above.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] leaf produced no usable verdict (needs a human) — re-run the Check reviewer; this bundle has no advisory review and must not be accepted until one exists.
- [ ] **The lift bar is whatever the user mines with, not the bar the rule was first accepted at.** `src/autobook/pipeline/rule_accept.py:547` sets `suspended = not _meets(line, saved.bars)`. `saved.bars` is the header of the new candidate file, and `parse_bars` (`src/autobook/pipeline/rule_candidates.py:202-207`) accepts `--min-precision 0 --min-held-out 1`.
- [ ] **An `x` on a stale offer hides that suspended rule from every later `trial mine`, with no note.**
- [ ] **Low** (test gap on a newly attacker-reachable path) — `src/autobook/pipeline/rule_staleness.py:303-304` together with `src/autobook/pipeline/rule_candidates.py` `_disagrees`. A counterparty's memo stored in staging is normalised and written into the candidate file as a `#     disagrees` comment under a stale rule's line. The writer escapes it through the same `_quoted` helper as the corpus rows. That helper is tested with hostile memos in `tests/test_rule_candidates.py:636-709`, but only for **corpus** rows (`held_out_disagreeing`). Every staging-sourced row in `tests/test_rule_staleness.py` uses the friendly `MEMO = f"CRED+{CREDITOR} SVWZ+ABSCHLAG"` (patch.diff:1901). I found no defect: escaping is centralised and `render` round-trips through `parse`. What is missing is a test that holds this property on the new path, in case `_disagrees` or the staging path later stops sharing the helper. Suggested test: seed a pending `method = 'rule'` row whose `raw_memo` is `'EVIL" }\n[[rule]]\nid = "x\u2028\u202e\x7f'` (synthetic), correct it through `review-file` / `decide --from`, run `trial mine`, then reuse `_one_line_each` and `_round_trip` from `test_rule_candidates.py`. The file must keep one line per candidate and contain none of `\x7f\x85\u2028\u202e\r\t`.
- [ ] **Low** (rubric drift, docs) — `.oss-scanner/threat_model.md:599-600`. "Where untrusted input enters", item 1, still says memo text reaches "the rule candidate file (through a corpus export)". After this patch it also gets there from staging's raw memo, through a stale rule's `disagrees` comments (`threat_model.md:388-391` describes the numbers but not that the memo-derived token is shown). The fix is to add "and, for a stale rule's line, from staging's corrected rows" to item 1, so later reviewers see that staging memos now leave staging for this one `0600` file. That is still not a log, pack or model, so *What must hold* is not broken.
- [x] Scope is far larger than "one logical fix". The brief bundles five changes: (1) a decide-time correction counter, (2) a staging v4 schema step with a mixed decide/propose/accept upgrade matrix, (3) a re-measurement path in `trial mine` that pulls in staging rows, (4) re-acceptance in `rules accept` with six refusal classes, and (5) two docs. It admits about 8 production files and "high" difficulty. The 100 KB size backstop is "noted, not acted on". Each refusal class (TARGET_CHANGED, RULE_CHANGED, CORRECTED_SINCE, older offer, deleted rule, count mismatch) is its own review surface. Consider an explicit human re-confirmation of the unsplit scope, or a seam: count and stale set first, then re-measure and re-accept.
- [x] The success criterion is mostly testable, but it leans on a harness claim the plan reviewer cannot check from the inputs. The brief says v2 "proved this harness: 51 of 667 red" and cites `iteration-v2/gate-logs/C4-verify.log`, which is not in the inputs. The criterion also depends on `$PDCA_VERIFY_BASE` at `40cbe9c`. The target checkout I can read still has `SCHEMA_VERSION = 3` (`staging.py:75`) and an `open_current` at `:448`, so it is consistent with the folded base. It cannot confirm the 245, 246 and #195 fold itself. Treat "RED because the function does not exist" as unverified until C4 runs.
- [x] B1's counting rule is intricate and rests on hidden state. A write counts when its `saved` differs from the `saved` in the row's held `human_correction`. The "typed-over reject to X, then `decide` `a` to X, counts once" case needs `decide` to read the pre-write value inside the same transaction. The brief also mixes two notions of "correction": counted-at-write (monotonic, B1) and live-state "disagrees" (B3(ii), which can be withdrawn). `stale:N:C` uses the live count C, yet B1 says "withdrawing never lowers the count". Pin down whether C is the monotonic count or the live count. B3(iv) "live correction count that differs from C" and the "next flag `stale:2:2`" test both read as the monotonic count, and the word "live" invites an implementer to compute the other one.
- [x] The brief itself concedes a double-count: a corrected row that is later booked by hand and re-exported counts twice. That "only keeps a rule suspended longer", so it is a known false-stale state. There is also no path to lift it besides adding corpus rows. This is a signed-off choice, but the success criterion has no test for it, and "lifts only when evidence meets bars" is therefore not strictly falsifiable for that case.
- [x] B4 puts a behavioural fork into `decide`. On a v2 or v3 store, a decision that would record a rule correction is refused (exit 2, also under `--check`). Any other decision proceeds. This changes `decide`'s refusal surface, and the brief admits that no command writes `method = 'rule'` rows before #232. So the refusal is unreachable in production and covered only by sqlite-seeded fixtures. The "invariant restored" therefore cannot be observed end-to-end. Every acceptance test is on synthetic seeded rows. Confirm this is acceptable for a bundle whose goal says "loses `auto` without anyone editing the file".
- [x] B3(vi) leaves a real gap in the user-facing goal. A rule with `auto = false` in its file is never re-raised, and the only guidance is a stderr note. The stale-set function has no production caller until #232 (Ordering note). In production, nothing yet consumes `not_auto`, so the stated goal ("loses `auto`") is delivered only as a library function. The goal wording over-promises relative to what ships. Reword it to "the stale set is computed and exposed", or tie it explicitly to #232.
- [x] The target is "Ralphovi/autobook @ main", but the brief also says 245 and 246 are unmerged stacked draft PRs (#248, #249) and the real base is `pdca-integration/main-rd25cefd884af` at `40cbe9c`. `dependency-state.json` shows 246 as `exists: true, COMPLETE`, so the declared dependency resolves. But 245 is only an implicit transitive dependency ("one edge folds both"), and the branch target names `main`. If the publisher targets `main`, the PR will be unreviewable or not mergeable until 248 and 249 land. State the actual base branch and the merge-order constraint in the `Repo + branch target` field.
- [ ] The brief's line citations (for example `rule_accept.py:282-284`, `:296-305`, `staging.py:75`, `:448`) match the target checkout where I spot-checked them (`rule_accept.py:284` "the rule is already accepted"; `staging.py:75`, `:406`, `:448`, `:729`, `:934`, `:965`). I could not fault the problem statement's root cause: no correction counting exists at that base. The attack surface is scope and the semantics ambiguity above, not a wrong diagnosis.
- [x] size backstop — this slice is behaving oversized: patch is 154 KB (threshold 100 KB). Recommend answering `iterate-plan` at sign-off and authoring the split in the re-plan (`pdca split`), rather than `iterate-do`: a slice that is too big yields implementation-shaped findings every round, and splitting authors briefs, which is Plan's beat.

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
- Iteration delta (if iterating): Rejected for two gaps the brief left open. (a) Re-approval lifts a suspension against the re-mine's header bars, which the user can lower after seeing the miss (`rule_accept.py`, `suspended = not _meets(line, saved.bars)`). Require bars at least as strict as those in the rule's latest approval record (`rule_acceptances.min_precision/min_held_out`). Test: re-mine at 0/1 after a correction does not lift. (b) Rejecting (`x`) a stale offer hides the rule from later `trial mine` runs with no message (`trial.py` rejection filter; the note covers only `stale - found`). Keep hiding it, but print a stderr note naming the rule ID only. (c) Add a hostile staging-memo test for the stale line's `# disagrees` comments, and say in `.oss-scanner/threat_model.md` item 1 that staging memos now reach the candidate file. Size is fine (53 KB production code); do not split. Fix the Check reviewer's codex approval setting before the next run.
- By / date: Eduard Ralph / 2026-12-14

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 8 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
