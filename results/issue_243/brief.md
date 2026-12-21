# Brief — issue 243 / mined-rule-staleness

- **Slug:** mined-rule-staleness
- **Defect / goal:** On the folded result of 245 (`trial mine`, candidate file) and 246 (`rules accept`, staging v3, acceptance records), an accepted mined rule keeps `auto = true` however often review corrects it. Nothing counts corrections against a `rule_id`, so a rule that has gone bad keeps pre-marking rows until someone edits the rules file by hand. Goal: a mined rule that review corrects is placed in a computed stale set, so that it loses `auto` **without anyone editing the file**. This bundle computes the stale set and exposes it as a library function that `rules.classify(..., not_auto=…)` honours (B2). No production caller passes it until #232 wires it into `propose`, so "loses `auto`" is observable here at the `classify` level, not end to end. `trial mine` flags it for re-acceptance and re-measures it **on evidence that includes the corrections**. Re-acceptance lifts the suspension only when that evidence meets both bars. Design: proposal 0004 §4 ("Rules go stale"), R2 ("per-rule correction counts are recorded"), graduation criterion 4.
- **Success criterion:** In `tests/test_rule_staleness.py`, on synthetic rules files and staging stores in `tmp_path`, with bars `--min-precision 0.9 --min-held-out 3` throughout. Pass/miss is by `rule_accept._rule_text`'s rule, `coverage >= 3 and correct >= 0.9 * coverage`. B3 defines which rows count, and they include staging's corrections. So 3 correct corpus rows plus 1 correction (3/4) **misses**, and 9 correct corpus rows plus 1 correction (9/10) **meets**.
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
- **Falsifiability:** RED on the host by C4-verify (pytest on `tests/test_rule_staleness.py`, synthetic data, no container). It applies the patch to the wave's folded base (`$PDCA_VERIFY_BASE`, which folds 245, 246 and #195 at `40cbe9c`), reverts this bundle's production hunks and keeps the test. v2 proved this harness on this file: 51 of 667 red and all green (`iteration-v2/gate-logs/C4-verify.log`). Reverted, the stale-set function does not exist (imported inside test bodies only, so the failure is red, not a collection error). Corrections are not counted, `trial mine` writes no flag, and no line's numbers include staging rows. The decisive new reds are the B3(ii)/(iii) pair: v2's patch would *lift* on 3/3 where this criterion requires *suspended* at 3/4. Fixtures seed **pending** `method = 'rule'` rows (`method`, `rule_id`) with `sqlite3`, because no command writes `method = 'rule'` yet (#232). They record corrections through the real path (`review-file`, an edited copy, then `decide --from`) and write rules files and corpora as literal synthetic data.
- **Invariant to restore:**
  - A mined rule's `auto` is in force only while every correction review recorded against it since its last acceptance has been measured by that acceptance's numbers. Restated: a suspension is lifted only on held-out evidence that includes each counted correction, and a correction against a rule is never recorded uncounted.
  - Sources: proposal 0004 §4 ("its `auto` drops to `false` until it is re-accepted"), graduation criterion 4, and Risks ("per-rule correction counts catch the rest"). The human's sign-off decisions: iteration 1 (option A, `stale:N:C`), iteration 2 ("lifting a suspension on numbers that never saw the correction"), 2026-12-20 (option d).
  - This is not a load/lifecycle defect, so the Plan-exit gate's category does not apply. No mechanism is named here.
- **Repo + branch target:** Ralphovi/autobook @ main (built on the wave's integration base that folds 246's accepted result, and with it 245's and #195's: `pdca-integration/main-rd25cefd884af` at `40cbe9c`, `$PDCA_VERIFY_BASE`). **Merge order:** `main` is the final target, not the base this PR can merge onto today. It is published stacked on 246's draft PR #249, which is itself stacked on 245's #248. It is mergeable only after #248 and then #249 have landed on `main`. Until then it stays a draft whose diff is reviewed against #249's head.
- **Reproduction:** n/a, new functionality. Steps on `40cbe9c`:
  1. Accept a proven candidate.
  2. Record a typed-over correction through `decide` on a `method = 'rule'` row with its `rule_id`.
  3. `classify` still returns the row pre-markable.
  4. Re-mining over the unchanged corpus offers nothing that reflects the correction.
- **Scope (one logical fix) / out of scope:** In scope:
  - A monotonic per-rule correction count, counted in the `decide` transaction where B1's correction is written (`decide.py:550-558` → `Store.decide_row`, `staging.py:934-941`; `decide` is the only writer of `human_correction`). Withdrawing does not decrement it.
  - B4's v4 step, and a correction-count baseline stored with each acceptance.
  - The stale-set library function.
  - In `trial mine`: the stale flag, the re-measurement that includes staging's corrected rows, and the stderr note for a rule it cannot re-measure.
  - Re-acceptance through `rules accept` of an already-present rule: it records a new baseline and never appends. Plus B3(iv)'s refusals.
  - Ch.5 and threat-model docs.

  Out of scope:
  - Everything 245 and 246 own: the candidate-file format beyond the stale flag and the added rows, admission, rejection records, the append mechanism.
  - Feeding staging's corrected rows into the corpus contract or `export`. That is option (a), the provenance-tagging route in AGENTS.md, and it was not chosen.
  - Wiring the stale set into `propose` (#232; decided with the human 2026-12-15).
  - Changing the suspension threshold: one correction suspends, revisited on shadow evidence (#10).
  - Rewriting or editing the rules file in any way, including honouring an edited target on a stale offer.
  - Re-mining on a schedule.
  - A same-creditor candidate with another destination that conflicts with a stale rule (`rules-disagree`). That is a follow-up for 245's admission (decided with the human 2026-12-20).
- **Writer rule:** Counting a correction happens inside the `decide` transaction that already writes it. Re-acceptance stays inside `rules accept`'s transaction. Both are scoped exceptions already in AGENTS.md on the folded base (`AGENTS.md:206-216`, 246's amendment). `trial mine` stays read-only (`open_current`). This brief adds no writer and does not amend AGENTS.md.
- **Citations expected:** `path:line` on `40cbe9c` for every change.
  - Staging:
    - `SCHEMA_VERSION` `src/autobook/staging.py:75`
    - `human_correction` column `:162`
    - `_SCHEMA_3` `:206-225`
    - `open_store` `:390`, `open_as_is` `:406`, `open_current` `:448`
    - `_check_schema` `:513`, `_upgrade` `:531-545`
    - `Store.transaction` `:565-577`, `upgrade` `:585`
    - `corrected` `:729-740`, `accepted_rules` `:742-747`, `rule_rejections` `:749-758`
    - `decide_row` `:934-941`, `record_acceptance` `:965-983`
  - Decide:
    - `_correction` `src/autobook/pipeline/decide.py:347-353`
    - `_changes` `:355-452`
    - the changed-columns filter in `_plan` `:531-535`
    - `_write` `:550-558`
    - `decide` `:575-602`
  - Rules accept:
    - `accept` `src/autobook/pipeline/rule_accept.py:193-215`
    - `_recorded_as_is` `:257-264`
    - `_plan` `:267-313` (accepted refusal `:282-284`, record-only path `:296-305`)
    - `_rule_text` bars `:337-342`
    - `_commit` `:363-415`, `_record` `:418-433`
  - Trial mine: `_decisions` `src/autobook/pipeline/trial.py:1195-1203`, `_run_mine` `:1206-1259` (suppression `:1238-1245`, rejection filter `:1252-1258`).
  - Candidate file: `standalone`/`_alone` `src/autobook/pipeline/rule_candidates.py:186-231`, `_check` `:258-262`, `render` `:283`.
  - Rules: `classify` `src/autobook/pipeline/rules.py:630-637`, `_auto` `:709-710`, duplicate-ID refusal `:350-355`.
  - **Peer callsite for B3(ii):** read staging's corrected rows and normalise their memos into held-out rows the way `decide.corrected_rows` does (`decide.py:605-628`, over `Store.corrected`, `staging.py:729-740`). That reads `raw_memo`, source, amount, saved account and `post_date`, then normalises with the run's normaliser. Mirror it for one rule's rows, keyed on `rule_id` and including split corrections, rather than re-deriving how a staging row becomes a scored row.
- **Ordering note:**
  - Depends on bundle 246 (the child of #242 that carries `rules accept`, staging v3 and the acceptance records). 246 itself depends on 245, so this one edge folds both (`issue_242/split-lineage.json`). Both are published as stacked draft PRs (#248, #249) and are not yet on `main`, so this bundle builds on the folded integration base, not on `main`.
  - It reads 246's acceptance records, extends 245's `trial mine` and 246's `rules accept`, and edits the same files.
  - No production caller of the stale set exists until #232.
  - Sibling 242 is split and closed into 245/246; there is no other conflict.
- **Prior-art check (triage cycles):**
  - Searched by path (`src/autobook/pipeline/{rule_staleness,rule_accept,trial,rule_candidates,decide}.py`, `src/autobook/staging.py`, `tests/test_rule_staleness.py`) across `git log --all`: no history for the staleness files on any branch, and the other paths lead only to 245/246's own commits.
  - `gh pr list --state all` and `gh issue list --state all` for stale/staleness/re-accept: no merged or closed PR implements staleness. Open: #179 (parent), #242/#245/#246 (prerequisites), #215 (a docs proposal to drop the orphan offer and rebind, unmerged; it does not change this base's `decide`).
  - Rejected approaches, all as PDCA bundles rather than PRs:
    - parent 179 `iteration-v3`: counted any `human_correction` change, and lost to the saved-offer replay T5;
    - 243 `iteration-v1`: lifted on unbound numbers, rejected, giving `stale:N:C`;
    - 243 `iteration-v2`: lifted on a corpus that never saw the correction (`test_accepting_a_stale_rule_again_records_a_new_baseline_and_lifts_the_suspension` asserted the lift at 3/3), rejected, giving option d.
  - Do must not re-assert v2's lift-at-3/3.
- **Surfaces:** data
- **External dependencies:** none
- **Test file:** `tests/test_rule_staleness.py` (new). Updating 246's `tests/test_rules_accept.py`, `tests/test_staging.py` and the other suites for v4 and the new refusals is allowed; the briefed red→green is carried by the new file.
- **Difficulty:** high (about 8 production files across staging, `decide`, `rules accept`, `trial mine` and the candidate file, plus a schema step and two docs; v2's patch was 123 KB including tests, 53 KB production)
- **Depends on:** 246
- **Disposition hint:** likely-fix

## Re-plan record (iteration 3, 2026-12-20)

How each sign-off carry-forward is settled in the fields above:

- **Iteration 1** (option A, `stale:N:C`; RULE_CHANGED; a target-edited stale line still written; the unchanged-`saved` guard test; threat-model lines). These are B3(i), (iv) and B5, and B1's last test.
- **Iteration 2, the main item** (a lift on numbers that never saw the correction). The human chose **option d**: the re-measure includes staging's corrected rows as misses, in B3(ii) and (iii). Options a (corpus contract), b (refuse while unapplied: no `apply` before #38, so it never lifts) and c (document) were not chosen.
- **Iteration 2, other items.** The kill-left record-only path is refused with CORRECTED_SINCE (B3(iv)). The human confirmed the stderr note for an unmeasurable stale rule (B3(v)) and that `rules-disagree` is out of scope (Scope). The ch.5 store-version wording is fixed (B5).
- **Size.** The human decided twice not to split (53 KB production, under the limit). The 100 KB size backstop counts tests; it is noted, not acted on.

## Plan-review response (revision pass, issue #301)

- Plan-review response: **Scope (finding 1)**, brief stands. The human decided twice not to split this bundle (see Size above). The suggested seam (count and stale set first, then re-measure and re-accept) would ship a counter that nothing reads. It would also reopen the v2 failure: a lift whose numbers never saw the correction. This is flagged again for the human at sign-off; it is not re-decided here.
- Plan-review response: **Harness claim (finding 2)**, verified. `iteration-v2/gate-logs/C4-verify.log:1682-1684` reads "51 failed, 616 passed" and "C4 PASS — red without the fix (51 of 667 failed), green with it". `stack-base` and `stack-base-tip` name `pdca-integration/main-rd25cefd884af` at `40cbe9cf80d4…`. The reviewer could not open them because it had no Bash.
- Plan-review response: **C, monotonic or live (finding 3)**, revised. B3(i) and B3(iv) now define C as B1's monotonic count, separate from B3(ii)'s count of rows that disagree now. B1 now pins "held before the write" to the row `load_facts` read in the same transaction.
- Plan-review response: **Double count (finding 4)**, brief stands. The double count was signed off as accepted. The lift rule is still exact: a lift happens when the combined numbers the line renders meet both bars. The double count changes those numbers; it does not stop the rule being falsifiable. The only way out is more correct corpus evidence, and that is the design. Ch.5 documents it. A test pinning a known wart is not required.
- Plan-review response: **`decide` refusal on v2/v3 (finding 5)**, brief stands. The refusal is what keeps the invariant clause "a correction against a rule is never recorded uncounted" true. Without it, a v3 store could record a correction with nowhere to count it. Production cannot reach it until #232. Synthetic sqlite-seeded `method = 'rule'` rows are the stated test seam (Falsifiability). Corrections still go through the real `review-file` → `decide --from` path.
- Plan-review response: **Goal over-promises (finding 6)**, revised. The goal now says the stale set is computed and exposed through `classify(not_auto=…)`, with the end-to-end effect left to #232.
- Plan-review response: **Branch target (finding 7)**, revised. The field keeps `@ main`, because the driver parses that token as the final base. Its prose now states the stack (#248 → #249 → this PR) and that the PR can merge only after both land.
- Plan-review response: **Citations (finding 8)**, no action. The reviewer confirmed them.

## Iteration 3 — carry-forward (from the previous attempt)
- Sign-off rationale: Human keeps the no-split decision (iterate-do, not iterate-plan). Fix the confirmed defects from iteration 3's review: - CORRECTED_SINCE bypass: deleting the rule from the rules file and replaying the saved unflagged `a` line re-appends it with auto=true and baseline=corrections, which lifts a suspension on numbers that never saw the correction (rule_accept.py:359/366-367/531-532). Close it. Add the reproducer from the security review (extend test_a_rule_a_kill_left_is_not_recorded_once_review_corrected_it: remove the [[rule]] block after world.correct, then world.accepted(offer) must exit 5 with both files byte-identical). Human decision (option A): drop B1's "One [correction] recorded before acceptance does not [make it stale]" clause. A rule with any counted correction is never (re)accepted from an unflagged `a` line, whether or not it is still in the rules file: refuse with CORRECTED_SINCE, exit 5, both files byte-identical. The user's recovery is to re-run `trial mine`, which must offer such a rule flagged (`stale:0:C`), measured on evidence that includes its corrections, so it can come back only through the existing flagged path. Rewrite test_a_correction_before_acceptance_does_not_make_the_rule_stale to expect the refusal plus the flagged re-offer. 246's record-only recovery without corrections stays unchanged. - The trial mine stderr note "stale rule <id> is not offered" must name only IDs that fullmatch `mined-<candidate hash>`. Report any other stale IDs as a count with no IDs (trial.py:1302, :1429). Add a test. - A hand-edited stale flag prefix must be refused as EDITED, not "columns do not parse" (rule_candidates.py:103, :429/:451). Add a test. - Update .oss-scanner/threat_model.md for: schema v4 (:51), the stderr note (:368), stale rules re-offered flagged (:376), the rules-accept auto=false note naming an ID (:383). Make chapter 14 match the ID-printing fix.
- Sign-off session carry-forward (captured live, before §9 flattened it):
  Human keeps the no-split decision (iterate-do, not iterate-plan). Fix the confirmed defects from iteration 3's review:
  - CORRECTED_SINCE bypass: deleting the rule from the rules file and replaying the saved unflagged `a` line re-appends it with auto=true and baseline=corrections, which lifts a suspension on numbers that never saw the correction (rule_accept.py:359/366-367/531-532). Close it. Add the reproducer from the security review (extend test_a_rule_a_kill_left_is_not_recorded_once_review_corrected_it: remove the [[rule]] block after world.correct, then world.accepted(offer) must exit 5 with both files byte-identical). Human decision (option A): drop B1's "One [correction] recorded before acceptance does not [make it stale]" clause. A rule with any counted correction is never (re)accepted from an unflagged `a` line, whether or not it is still in the rules file: refuse with CORRECTED_SINCE, exit 5, both files byte-identical. The user's recovery is to re-run `trial mine`, which must offer such a rule flagged (`stale:0:C`), measured on evidence that includes its corrections, so it can come back only through the existing flagged path. Rewrite test_a_correction_before_acceptance_does_not_make_the_rule_stale to expect the refusal plus the flagged re-offer. 246's record-only recovery without corrections stays unchanged.
  - The trial mine stderr note "stale rule <id> is not offered" must name only IDs that fullmatch `mined-<candidate hash>`. Report any other stale IDs as a count with no IDs (trial.py:1302, :1429). Add a test.
  - A hand-edited stale flag prefix must be refused as EDITED, not "columns do not parse" (rule_candidates.py:103, :429/:451). Add a test.
  - Update .oss-scanner/threat_model.md for: schema v4 (:51), the stderr note (:368), stale rules re-offered flagged (:376), the rules-accept auto=false note naming an ID (:383). Make chapter 14 match the ID-printing fix.
- Full previous attempt preserved in `iteration-v3/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 4 — carry-forward (from the previous attempt)
- Sign-off rationale: Rejected for two gaps the brief left open. (a) Re-approval lifts a suspension against the re-mine's header bars, which the user can lower after seeing the miss (`rule_accept.py`, `suspended = not _meets(line, saved.bars)`). Require bars at least as strict as those in the rule's latest approval record (`rule_acceptances.min_precision/min_held_out`). Test: re-mine at 0/1 after a correction does not lift. (b) Rejecting (`x`) a stale offer hides the rule from later `trial mine` runs with no message (`trial.py` rejection filter; the note covers only `stale - found`). Keep hiding it, but print a stderr note naming the rule ID only. (c) Add a hostile staging-memo test for the stale line's `# disagrees` comments, and say in `.oss-scanner/threat_model.md` item 1 that staging memos now reach the candidate file. Size is fine (53 KB production code); do not split. Fix the Check reviewer's codex approval setting before the next run.
- Sign-off session carry-forward (captured live, before §9 flattened it):
  Rejected for two gaps the brief left open. (a) Re-approval lifts a suspension against the re-mine's header bars, which the user can lower after seeing the miss (`rule_accept.py`, `suspended = not _meets(line, saved.bars)`). Require bars at least as strict as those in the rule's latest approval record (`rule_acceptances.min_precision/min_held_out`). Test: re-mine at 0/1 after a correction does not lift.
  (b) Rejecting (`x`) a stale offer hides the rule from later `trial mine` runs with no message (`trial.py` rejection filter; the note covers only `stale - found`). Keep hiding it, but print a stderr note naming the rule ID only.
  (c) Add a hostile staging-memo test for the stale line's `# disagrees` comments, and say in `.oss-scanner/threat_model.md` item 1 that staging memos now reach the candidate file.
  Size is fine (53 KB production code); do not split. Fix the Check reviewer's codex approval setting before the next run.
- Full previous attempt preserved in `iteration-v4/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 5 — carry-forward (from the previous attempt)
- Sign-off rationale: Human keeps the no-split decision (iterate-do, not iterate-plan). Fix the implementation issues from iteration 5's review; the rest of the design stands. - Bars gap on the stale:0:C path (killed run: rule appended, acceptance record lost). rule_accept.py:432-433 checks the bars only when an acceptance record exists, so re-mining at --min-precision 0 --min-held-out 1 after a correction lifts the suspension (the adversary's probe: stale:0:1, 4/3, accept exits 0, stale_rules() is empty, classify pre-marks again). Close it: a flagged stale:0:C line with C > 0 never lifts the suspension (the acceptance is recorded, the rule stays stale). Fix the docstring at :421. Test: the adversary's probe, plus the "taken out" variant (rule block removed before re-mining), must not lift and must not append auto = true. - A rejected (x) stale:0:C recovery offer is hidden from later trial mine runs with no message (rule_staleness.py:91, trial.py:1308). Keep hiding it, but print the same rule-ID-only stderr note as for other rejected stale offers. Add a test. - Weak test: tests/test_rule_staleness.py:697-710 injects the split correction with a hand INSERT INTO rule_corrections. Route a typed-over split correction through decide --from (or decide.record) and assert that decide._counted counts it.
- Sign-off session carry-forward (captured live, before §9 flattened it):
  Human keeps the no-split decision (iterate-do, not iterate-plan). Fix the implementation issues from iteration 5's review; the rest of the design stands.
  - Bars gap on the stale:0:C path (killed run: rule appended, acceptance record lost). rule_accept.py:432-433 checks the bars only when an acceptance record exists, so re-mining at --min-precision 0 --min-held-out 1 after a correction lifts the suspension (the adversary's probe: stale:0:1, 4/3, accept exits 0, stale_rules() is empty, classify pre-marks again). Close it: a flagged stale:0:C line with C > 0 never lifts the suspension (the acceptance is recorded, the rule stays stale). Fix the docstring at :421. Test: the adversary's probe, plus the "taken out" variant (rule block removed before re-mining), must not lift and must not append auto = true.
  - A rejected (x) stale:0:C recovery offer is hidden from later trial mine runs with no message (rule_staleness.py:91, trial.py:1308). Keep hiding it, but print the same rule-ID-only stderr note as for other rejected stale offers. Add a test.
  - Weak test: tests/test_rule_staleness.py:697-710 injects the split correction with a hand INSERT INTO rule_corrections. Route a typed-over split correction through decide --from (or decide.record) and assert that decide._counted counts it.
- Full previous attempt preserved in `iteration-v5/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).
