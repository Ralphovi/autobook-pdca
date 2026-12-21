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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (68 of 679 failed), green with it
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

Issue #243 suspends mined rules after review corrects them and lets users reassess them using held-out evidence that includes the corrections.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm prior-art coverage for the affected paths before sign-off. The brief records a core-path history search and separate closed-work searches, but the disposable target has one synthetic commit and the remote file-by-file audit was unavailable (`brief.md:114`). |
| C2 Reproduction (red pre-fix) | PASS | With the five test files retained and the production fix stashed, 68 of 679 tests failed, including the case requiring a correction to turn 3/3 into 3/4 (`tests/test_rule_staleness.py:552`, `gate-logs/C4-verify.log:2322`). |
| C3 Change | PASS | The bundle delivers and tests the library-level loss of pre-marking with an unchanged rules file. Production `propose` integration is deferred to #232 (`tests/test_rule_staleness.py:530`, `docs/design/architecture/05-building-block-view.md:1642`). |
| C4 Verification (red→green) | PASS | Restoring the patch took the same 679 tests from 68 failures to all passing. The frozen full gate and container collection passed, including the Paperless tests the review sandbox could not exercise (`gate-logs/C4-verify.log:2382`, `gate-logs/C4-ci.log:148`, `gate-logs/C4-testenv-collect.log:42`). |
| C5 Causal adequacy | PASS | The acceptance baseline addresses corrections occurring after acceptance, even on previously staged rows. The paired CLI tests keep 3/4 suspended and lift at 9/10, so a recorded correction affects the decision (`src/autobook/pipeline/rule_staleness.py:76`, `tests/test_rule_staleness.py:552`, `tests/test_rule_staleness.py:589`). |
| T1 Structure | PASS | The v4 migration preserves v3 approvals and their bars, and the decision and acceptance writes use the existing staging transactions (`src/autobook/staging.py:233`, `src/autobook/staging.py:806`, `src/autobook/cli.py:564`, `src/autobook/pipeline/rule_accept.py:576`). |
| T2 Shape | PASS | The memo regression keeps staging-derived evidence in a single quoted comment, and both threat models account for changes to candidate output and re-acceptance (`tests/test_rule_staleness.py:776`, `.oss-scanner/threat_model.md:616`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | Runtime tests show changed correction counts invalidate saved offers and older stores refuse counted corrections without writes. The split regression records both increments via `decide --from` (`tests/test_rule_staleness.py:874`, `tests/test_rule_staleness.py:1228`, `tests/test_rule_staleness.py:753`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution gate runs its substantive audit at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Report an unmeasurable `stale:0:C` recovery offer when the rule block is absent. The CLI emitted a flag before history fell below mining’s minimum, then returned an empty offer and empty stderr, leaving the user without an explanation for why recovery is unavailable (`src/autobook/pipeline/rule_staleness.py:96`, `src/autobook/pipeline/trial.py:1308`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm that a correction made before the first recorded acceptance should disable automatic marking indefinitely. A later offer at 9/10 against stricter bars still stayed suspended, so improved evidence cannot restore pre-marking on that path (`src/autobook/pipeline/rule_accept.py:478`, `docs/design/architecture/05-building-block-view.md:1780`). |

- The affected-path `git log --all` in the disposable target returned only the synthetic folded base, and the two new files had no history. Closed PR searches for staleness and the key filenames returned no matches. The direct GitHub query for merged and closed PR file lists could not connect, and its escalation request was rejected. The brief remains the evidence for the earlier rejected approaches and the #248 → #249 stack order (`brief.md:109`, `brief.md:114`).
- I reran `nox -s gate` using cached dependencies. Formatting, lint, types, licences, spelling and docs passed. The full local test run passed 2,811 tests and hit socket permission errors in 100 Paperless cases. Local collection found 2,923 tests, with the expected Fava import skip in the runtime-only environment. Docker access was unavailable locally. The frozen logs show 2,911 passing in the full gate and 2,923 collected in the container (`gate-logs/C4-ci.log:113`, `gate-logs/C4-testenv-collect.log:41`).
- Chapter 5 still says a candidate already in the rules file is suppressed and that its score is corpus-only. Qualify those statements for stale offers so the command reference agrees with the re-offer and scoring rules (`docs/design/architecture/05-building-block-view.md:1645`, `docs/design/architecture/05-building-block-view.md:1670`, `docs/design/architecture/05-building-block-view.md:1676`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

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

### Advisory — security-review

# Security review (advisory): issue 243 / mined-rule-staleness

**Attacker-reachable inputs this diff touches:** one. Counterparty memo text (threat model *Where untrusted input enters*, item 1) now travels a second way into the rule candidate file. It goes from staging's `raw_memo` through the normaliser into the `# disagrees` comments under a stale rule's line (`src/autobook/pipeline/rule_staleness.py:139-149`, `src/autobook/pipeline/rule_candidates.py:350-352`, `:391-394`). The other inputs the diff reads are trusted under the threat model:
- the user's review decisions (`decide` correction counting);
- the user's candidate file and rules file (`rules accept`);
- the private staging store.

They matter only for the accident class: a bad acceptance or a crash lifting a suspension on numbers that never saw a correction.

## Findings

No findings on this diff. Each item below names what I checked and where.

- **The memo reaching the candidate file (input 1, controlled by the counterparty).** The token is cut to `_SHOWN_TOKEN` (500), then written by the existing `_quoted` (`rule_candidates.py:295-300`). That is a JSON string with every unshowable character escaped, the same path the corpus's `disagrees` rows already use. A line of 500 characters at about 6 bytes per escape stays under the parser's 8192-byte line limit.
  - `render` reads its own output back (`rule_candidates.py:399`). A memo therefore cannot add a line, a column, a candidate or a `[[rule]]`.
  - The test is adversarial, not friendly-path: `tests/test_rule_staleness.py::test_a_hostile_memo_from_staging_stays_one_comment_line` (patch.diff:2869). It feeds `"`, a newline, a fake `[[rule]]`, U+2028, CR, U+0085, tab, U+202E and DEL. It asserts there is one line and one comment, that no raw control character is present, and that the file round-trips. No finding.
- **The privacy of messages naming a rule.** `trial mine` stderr notes name only IDs that fullmatch `mined-<16 hex>` (`is_rule_id`, `rule_candidates.py:237-241`; `_not_offered`, `trial.py`). All other stale IDs are reported as a count. `_rejected` names only IDs derived from `candidate_id`, which are always hashes. The `rules accept` notes (`rule_accept.py` `_notes`) use `rule_id(line.candidate)`, which is also a hash. Every refusal text is a fixed constant with a line number. No memo, account, token or creditor ID reaches stderr. No finding.
- **Lifting a suspension without measuring the correction (accident class; the invariant of this brief).** I walked each path back to auto-in-force. Each is closed:
  - An unflagged `a` with any counted correction is refused before the rules file is consulted (`rule_accept.py` `_plan`, CORRECTED_SINCE), so deleting the rule and replaying is closed.
  - A flagged line is refused when N or C is no longer current, the rule was deleted after acceptance, a rule field changed, the target was edited, or the bars are below the latest acceptance's (`_check_offer`, compared as `Fraction`).
  - `stale:0:C` with C > 0 never lifts, and appends `auto = false` (`_lifts`, and `corrected_first` from `first_baseline`).
  - All of these are decided again under the `BEGIN IMMEDIATE` lock (`_commit` → `_plan(..., _Records.read(store))`), so a `decide` that lands between `trial mine` and `rules accept` is caught as CORRECTED_AGAIN.
  - `candidate_id` hashes the mined destination (`rule_candidates.py:218-229`), so "disagrees with target" in `rule_staleness.corrected` is measured against the rule's own target.
- **Recording a correction without counting it.** `decide._counted` runs before `_write` and also under `--check`. On a store below v4 it raises a fixed-text `StoreError`, which `cli.py:537-538` maps to exit 2 before any write. The count is incremented in the same transaction as `decide_row` (`staging.py:1091-1100`, an upsert that only grows). The `before == saved` comparison uses the same list form on both sides (`decide._plain`, `decide.py:349-353`, and `json.loads`), so an unchanged re-save is not double-counted and a changed correction is never missed. No finding.
- **Read-only claims.** `trial mine` and `stale_rules` open the store with `open_current` and only `SELECT` (`rule_records`, `rule_corrections`, `rule_corrected`). The `rules accept` upgrade to v4 happens inside its record transaction. No ledger file is touched by any changed path, and no money path, `beancount` import or new process start is introduced. No finding.
- **Out of scope / known:**
  - A same-key candidate with a new destination gets a new ID and is offered unflagged with fresh numbers. The brief places this (`rules-disagree`) out of scope.
  - Renaming a rule, or removing `created-by = "mined"`, escapes staleness only by the user's own trusted edit of the rules file.
  - The check value is unkeyed. The threat model says it "catches an editor's slip; it is not a signature", and the candidate file is the user's.
  
  None of these is raised.

Gate evidence: `check-gates.json` shows C4-ci, C4-verify (68 of 679 failed without the fix, green with it), C4-testenv-collect and T2-threat-model all passing. `.oss-scanner/threat_model.md` and chapter 14 are updated for schema v4, the stderr notes, the flagged re-offer and staging memos reaching the candidate file (item 1). I read the patched `threat_model.md`, and its text matches the code paths above.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] C1 Spec — Confirm prior-art coverage for the affected paths before sign-off. The brief records a core-path history search and separate closed-work searches, but the disposable target has one synthetic commit and the remote file-by-file audit was unavailable (`brief.md:114`).
- [x] T5 Judgment — Report an unmeasurable `stale:0:C` recovery offer when the rule block is absent. The CLI emitted a flag before history fell below mining’s minimum, then returned an empty offer and empty stderr, leaving the user without an explanation for why recovery is unavailable (`src/autobook/pipeline/rule_staleness.py:96`, `src/autobook/pipeline/trial.py:1308`).
- [x] Validation — fitness-to-purpose — Confirm that a correction made before the first recorded acceptance should disable automatic marking indefinitely. A later offer at 9/10 against stricter bars still stayed suspended, so improved evidence cannot restore pre-marking on that path (`src/autobook/pipeline/rule_accept.py:478`, `docs/design/architecture/05-building-block-view.md:1780`).
- [x] **A rule review corrected before its first acceptance can never come back, and `trial mine` keeps offering a line that can never lift it.** The iteration-5 instruction was narrow: "a flagged stale:0:C line with C > 0 never lifts the suspension." `_lifts` goes further and blocks every later acceptance of that rule too (`src/autobook/pipeline/rule_accept.py:478-488`, through `corrected_first` at `:265`).
- [x] **The option-(d) evidence depends on corrected rows staying in staging, and statement completion (#38) will remove them.** `trial mine` builds the misses from `Store.rule_corrected` (`src/autobook/staging.py:840-851`, used in `rule_staleness.corrected`, `:136-154`). The C that binds the offer is monotonic and kept separately (`rule_corrections`, `staging.py:1091-1100`).
- [x] Scope is far larger than "one logical fix". The brief bundles five changes: (1) a decide-time correction counter, (2) a staging v4 schema step with a mixed decide/propose/accept upgrade matrix, (3) a re-measurement path in `trial mine` that pulls in staging rows, (4) re-acceptance in `rules accept` with six refusal classes, and (5) two docs. It admits about 8 production files and "high" difficulty. The 100 KB size backstop is "noted, not acted on". Each refusal class (TARGET_CHANGED, RULE_CHANGED, CORRECTED_SINCE, older offer, deleted rule, count mismatch) is its own review surface. Consider an explicit human re-confirmation of the unsplit scope, or a seam: count and stale set first, then re-measure and re-accept.
- [x] The success criterion is mostly testable, but it leans on a harness claim the plan reviewer cannot check from the inputs. The brief says v2 "proved this harness: 51 of 667 red" and cites `iteration-v2/gate-logs/C4-verify.log`, which is not in the inputs. The criterion also depends on `$PDCA_VERIFY_BASE` at `40cbe9c`. The target checkout I can read still has `SCHEMA_VERSION = 3` (`staging.py:75`) and an `open_current` at `:448`, so it is consistent with the folded base. It cannot confirm the 245, 246 and #195 fold itself. Treat "RED because the function does not exist" as unverified until C4 runs.
- [x] B1's counting rule is intricate and rests on hidden state. A write counts when its `saved` differs from the `saved` in the row's held `human_correction`. The "typed-over reject to X, then `decide` `a` to X, counts once" case needs `decide` to read the pre-write value inside the same transaction. The brief also mixes two notions of "correction": counted-at-write (monotonic, B1) and live-state "disagrees" (B3(ii), which can be withdrawn). `stale:N:C` uses the live count C, yet B1 says "withdrawing never lowers the count". Pin down whether C is the monotonic count or the live count. B3(iv) "live correction count that differs from C" and the "next flag `stale:2:2`" test both read as the monotonic count, and the word "live" invites an implementer to compute the other one.
- [x] The brief itself concedes a double-count: a corrected row that is later booked by hand and re-exported counts twice. That "only keeps a rule suspended longer", so it is a known false-stale state. There is also no path to lift it besides adding corpus rows. This is a signed-off choice, but the success criterion has no test for it, and "lifts only when evidence meets bars" is therefore not strictly falsifiable for that case.
- [x] B4 puts a behavioural fork into `decide`. On a v2 or v3 store, a decision that would record a rule correction is refused (exit 2, also under `--check`). Any other decision proceeds. This changes `decide`'s refusal surface, and the brief admits that no command writes `method = 'rule'` rows before #232. So the refusal is unreachable in production and covered only by sqlite-seeded fixtures. The "invariant restored" therefore cannot be observed end-to-end. Every acceptance test is on synthetic seeded rows. Confirm this is acceptable for a bundle whose goal says "loses `auto` without anyone editing the file".
- [x] B3(vi) leaves a real gap in the user-facing goal. A rule with `auto = false` in its file is never re-raised, and the only guidance is a stderr note. The stale-set function has no production caller until #232 (Ordering note). In production, nothing yet consumes `not_auto`, so the stated goal ("loses `auto`") is delivered only as a library function. The goal wording over-promises relative to what ships. Reword it to "the stale set is computed and exposed", or tie it explicitly to #232.
- [x] The target is "Ralphovi/autobook @ main", but the brief also says 245 and 246 are unmerged stacked draft PRs (#248, #249) and the real base is `pdca-integration/main-rd25cefd884af` at `40cbe9c`. `dependency-state.json` shows 246 as `exists: true, COMPLETE`, so the declared dependency resolves. But 245 is only an implicit transitive dependency ("one edge folds both"), and the branch target names `main`. If the publisher targets `main`, the PR will be unreviewable or not mergeable until 248 and 249 land. State the actual base branch and the merge-order constraint in the `Repo + branch target` field.
- [x] The brief's line citations (for example `rule_accept.py:282-284`, `:296-305`, `staging.py:75`, `:448`) match the target checkout where I spot-checked them (`rule_accept.py:284` "the rule is already accepted"; `staging.py:75`, `:406`, `:448`, `:729`, `:934`, `:965`). I could not fault the problem statement's root cause: no correction counting exists at that base. The attack surface is scope and the semantics ambiguity above, not a wrong diagnosis.
- [x] size backstop — this slice is behaving oversized: patch is 183 KB (threshold 100 KB); 3 round(s) already spent (threshold 2). Recommend answering `iterate-plan` at sign-off and authoring the split in the re-plan (`pdca split`), rather than `iterate-do`: a slice that is too big yields implementation-shaped findings every round, and splitting authors briefs, which is Plan's beat.

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass (stub oracles).
- Unproven / needs manual run: anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: merged-wider
- Iteration delta (if iterating):
- By / date: Eduard Ralph / 2026-12-14

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 8 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
- issue_243 follow-up: trial mine should stop re-offering a rule corrected before its first acceptance (it can never lift; `_lifts` rule_accept.py:478-488) and say so on stderr by rule ID only.
- issue_243 follow-up: #38 (statement completion) must keep per-rule miss evidence (`Store.rule_corrected`) or a suspension can lift on numbers that lost the correction.
- issue_243 follow-up: trial mine should note when a stale:0:C recovery offer for a rule not in the file is no longer found (rule_staleness.py:97-99, trial.py:1308).
- issue_243 follow-up: docs ch.5 — qualify "already in the rules file is suppressed" / "corpus-only score" for stale re-offers (05-building-block-view.md:1645,1670,1676).
- issue_243 follow-up: strengthen the v3-stays-v3 refusal test to use a records-decided refusal (tests/test_rule_staleness.py:1217).
- Process hint: size backstop overridden by the human a 5th time (183 KB, 6 iterations); consider whether the backstop threshold or the no-split pattern needs Act review.
