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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (45 of 656 failed), green with it
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: unverifiable — security-relevant paths changed without a threat-model update: docs/design/architecture/14-threat-model.md src/autobook/
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review of #243, which suspends mined-rule pre-marking after a correction and requires re-acceptance to meet both held-out bars with current staging disagreements included.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm prior art by every affected path before publishing the stack — the brief records seven path searches and a separate closed-work keyword search, and the disposable target has only the folded base commit (`brief.md:114`). |
| C2 Reproduction (red pre-fix) | PASS | With production changes stashed and all tests retained, 45 of 656 failed. The 3/4 case fails because mining emits no stale re-offer after the correction (`tests/test_rule_staleness.py:496`). |
| C3 Change | PASS | The patch stays within correction accounting, the library suspension, and re-acceptance. The `propose` connection remains tracked by #232 (`src/autobook/pipeline/rule_staleness.py:16`). |
| C4 Verification (red→green) | PASS | All 656 tests passed after restoring the patch. The frozen CI and image collection logs show 2,888 passing tests and 2,900 collected tests, respectively (`gate-logs/C4-ci.log:112`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | PASS | The same transaction records the correction and advances its count. The tests show 3/4 stays suspended and 9/10 lifts, so unchanged corpus evidence alone cannot clear the suspension (`src/autobook/pipeline/decide.py:598`, `tests/test_rule_staleness.py:487`, `tests/test_rule_staleness.py:524`). |
| T1 Structure | NEEDS-HUMAN | Confirm the recorded decision to review the 128.6 KB patch as one stacked change — correction counting and re-acceptance need joint verification across the #248 → #249 → #243 merge order (`brief.md:60`, `brief.md:140`). |
| T2 Shape | NEEDS-HUMAN | Decide whether to refresh the scanner threat model at sign-off — corrected staging evidence now reaches the private candidate file, and the scanner document still describes v3 and says accepted candidates are never re-offered (`.oss-scanner/threat_model.md:51`, `.oss-scanner/threat_model.md:376`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | The migration and refusal tests show that older stores upgrade with acceptance records and remain byte-identical on a `decide` refusal, including under `--check` (`tests/test_rule_staleness.py:766`, `tests/test_rule_staleness.py:785`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution gate runs its substantive audit at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Keep user-assigned rule labels out of the unmeasurable-rule notice and return the specified EDITED reason for a changed flag prefix — both contracts failed independent CLI checks (`src/autobook/pipeline/trial.py:1429`, `src/autobook/pipeline/rule_candidates.py:429`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm that one correction should suspend pre-marking and that counting a staged correction again after corpus export may delay restoration — #232 will bring that behavior into normal `propose` runs (`docs/design/architecture/05-building-block-view.md:1634`, `docs/design/architecture/05-building-block-view.md:1647`). |

### Builder follow-up

- The rules loader accepts user-assigned IDs on `created-by = "mined"` entries (`src/autobook/pipeline/rules.py:371`). After renaming a synthetic mined rule to `example-local-label`, `trial mine` printed that label on stderr. Preserve the unmeasurable-rule notice with a safe reference for a user-assigned ID. The architecture threat model promises only a generated ID in that notice (`docs/design/architecture/14-threat-model.md:77`).
- Editing only the stale flag prefix returned exit 5 and left both files byte-identical. The refusal was “its columns do not parse” because the line regex requires the literal prefix before the measured-column check can run. B3(i) calls for EDITED on a hand-edited flag, and the existing test edits its counters or removes the flag (`src/autobook/pipeline/rule_candidates.py:103`, `src/autobook/pipeline/rule_candidates.py:451`, `tests/test_rule_staleness.py:620`, `brief.md:20`).

### Evidence limits

- The stashed and restored runs used the disposable target derived from `40cbe9c` and reproduced the frozen 45-red / 656-green result (`gate-logs/C4-verify.log:1580`). Local documentation, spelling and collection checks completed. The full local run passed 2,785 tests, skipped the Fava module because its dependency was absent, and hit 100 socket permission errors in the unchanged Paperless tests (`tests/ledger/test_fava.py:43`, `tests/test_paperless.py:115`). The frozen CI log covers the pinned lint, type, licence and full host checks, and the frozen collection log covers the actual test image (`gate-logs/C4-ci.log:142`, `gate-logs/C4-testenv-collect.log:10`).
- A local Ruff 0.15.0 check only reported unchanged source. The frozen gate used the repository's pinned Ruff 0.14.2 and passed both formatting and lint (`noxfile.py:45`, `gate-logs/C4-ci.log:13`).
- Local history by all 15 changed paths returned only the synthetic folded-base commit. The brief identifies the three rejected attempts and the two prerequisite PRs. The artifact bundle cannot independently establish whether other merged or closed work touched those paths (`brief.md:110`, `brief.md:115`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — issue 243 / mined-rule-staleness (iteration 3)

**Evidence re-run.** `tests/test_rule_staleness.py` passes on the patched target: 33 passed. I used the instance venv's interpreter with `PYTHONPATH=$PDCA_TARGET/src`. `gate-logs/C4-verify.log` shows 32 of the 33 new tests red with the production hunks reverted. The one that stays green, `test_an_unflagged_line_of_an_accepted_rule_is_still_refused`, guards 246's existing refusal, so green before the fix is expected. The tests drive the real `cli.main` paths (`trial mine`, `rules accept`, `review-file` → `decide`) and `rule_staleness.stale_rules`. No test re-implements production logic. The decisive v2 regression (a lift at 3/3) is now asserted the other way, as suspended at 4/3: `tests/test_rule_staleness.py:487-521`.

I tried and failed to refute these:
- `_counted`'s held-vs-saved comparison, including a rebound row, a repeated reject, and reject then `a` to the same account (`src/autobook/pipeline/decide.py:567-590`).
- The v2/v3 refusal in `decide`, also under `--check` (`counted` is computed before `if not check`, `decide.py:648-650`).
- `_upgrade`, which skips `_SCHEMA_3` from v3 on and returns early at v4 (`src/autobook/staging.py:571-580`).
- The flag binding inside the check value (`src/autobook/pipeline/rule_candidates.py:327`, `:451`).
- ACCEPTED_SINCE, DELETED, CORRECTED_AGAIN and RULE_CHANGED (`src/autobook/pipeline/rule_accept.py:380-401`).
- Non-atomic reads in `trial.py` `_decisions`. A commit that lands between them only produces an offer that `rules accept` later refuses on N or C, which is safe.

## Findings

- NEEDS-HUMAN [human] — **The CORRECTED_SINCE refusal can be bypassed by deleting the rule and replaying the unflagged line.** The kill-left check only runs when the file still holds the rule (`elif recorded.corrections.get(rule.id, 0)`, `src/autobook/pipeline/rule_accept.py:366-367`). Once the user deletes the rule, `found is None` (`:359-361`) and the rule is appended again. `_record` then stores `baseline = recorded.corrections[rule]` with `suspended=False` (`rule_accept.py:531-532`), so the correction counts as already seen.
  - Concrete case (scratch test, reproduced): accept; delete the `rule_acceptances` row (the state a killed run leaves); `decide` records one typed-over correction, so `rule_corrections = 1` and the rule is stale; the user removes the rule from the rules file; the same saved unflagged candidate file is run again. Result: exit 0, the rule is appended with `auto = true`, the record is `(3, 3, baseline=1, suspended=0)`, `stale_rules()` is empty and `classify` pre-marks again.
  - That is a lift on numbers that never saw the correction. It contradicts the invariant and the threat-model claim at `docs/design/architecture/14-threat-model.md:79` that "a saved offer cannot recreate a deleted rule or lift a suspension on numbers that never saw a later correction".
  - Tagged [human] because the obvious fix (refuse when `found is None` and the rule has corrections) contradicts B1's "One [correction] recorded before acceptance does not [make it stale]", which `test_a_correction_before_acceptance_does_not_make_the_rule_stale` (`tests/test_rule_staleness.py:438-452`) pins. In production a `method = 'rule'` row can only exist while the rule is in the file, so "before acceptance" in practice means exactly the kill-left or v2 state that CORRECTED_SINCE exists for. The human has to decide which of the two clauses wins.
- NEEDS-HUMAN [impl] — **The stderr note can print a rule ID the user wrote by hand, contrary to the code's and the threat model's claim.** `trial.py` prints every stale rule mining no longer finds, with the comment "A mined rule's ID shows a hash, never a token or an account" (`src/autobook/pipeline/trial.py:1429-1435`). The threat model now says the one printed ID is "`mined-` and a hash of its candidate" (`14-threat-model.md:77`).
  - Neither claim holds. `rules.load` accepts any ID with `created-by = "mined"` (`src/autobook/pipeline/rules.py:381-383`; its own example is `id = "mined-0007"`, `:42`). `stale_from` puts every such rule without a record into the stale set (`src/autobook/pipeline/rule_staleness.py:59-62`).
  - Concrete case (reproduced): rename an accepted rule's ID to `mined-dr-mueller-therapy` in the rules file and run `trial mine`. Stderr reads `note: the stale rule mined-dr-mueller-therapy is not offered: …`.
  - This breaks the module's own convention, "A rule's ID is the user's own label" (`rule_accept.py` docstring), and the ch.8 §8.5 personal-data stance. Fix: name only IDs of the exact form `rule_candidates.rule_id(<16-hex digest>)`, and give the others an ID-free count ("N stale rules are not offered"). Then add a test.
- **A rejected stale line silently hides the rule.** After an `x` on a flagged line, `trial mine` suppresses it at the same combined numbers (`trial.py:1295-1300`). Reproduced: the next run writes no line and no stderr note, while `stale_rules()` still holds the rule, so it stays suspended with nothing to show for it on later runs. This is the user's own decision and is outside B3(v)'s wording ("mining no longer produces"), so I am not raising it as NEEDS-HUMAN. It is worth one sentence in ch.5.
- **Split corrections are never counted by `decide` in any test.** `test_a_saved_split_and_another_rules_correction_are_told_apart` writes both the split `human_correction` and its `rule_corrections` row with raw SQL (`tests/test_rule_staleness.py:591-599`). Nothing exercises `_counted` on a `saved` list of split dicts. I read the code and see no defect (list equality holds), so this is only a coverage note.
- **I wrote into `$PDCA_TARGET` by accident.** My first pytest run, before I set `PYTHONDONTWRITEBYTECODE`, left gitignored `__pycache__/*.pyc` files under `$PDCA_TARGET/src/autobook/` (mtime 13:14). No tracked file changed (`git status` shows only the patch's own files). I am disclosing this rather than removing them, since cleanup is the harness's job.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory): issue 243 / mined-rule-staleness

**Untrusted inputs this diff touches:** counterparty memo text (threat model, *Where untrusted input enters* item 1). It reaches the rule candidate file as staging's `raw_memo`, normalised into the new `# disagrees` rows. The review file as handed back (item 5) reaches it through `decide` counting corrections. The candidate file as handed back to `rules accept` (the new `stale:N:C` column) is also touched. The user's rules file and their review decisions are trusted. Both findings below come from accidents, not from an attacker. That matches the threat model's "most harm needs no attacker".

## Findings

- NEEDS-HUMAN [impl] — **Medium** (on the scale, the closest match is *abstention erosion*: pre-marking that measurement does not support. No booking is written without the user's approval). `src/autobook/pipeline/rule_accept.py:359` (append branch) and `:532` (baseline).
  - **The gap:** an unflagged `a` line can lift a rule's `auto` on numbers that never saw a counted correction. The CORRECTED_SINCE refusal (`:366`) guards only the record-only branch, where the rule is still in the file.
  - **How it is reached:** a killed run (W3) leaves a rule in the file without a record. Review corrects it (after #232). The user then removes the rule's block from the rules file. This is the recovery the threat model itself tells the user to make for W3: "fixes or removes its end and runs the same command again".
  - **What goes wrong:** re-running the same saved candidate file takes the `found is None` branch and appends the rule with `auto = true` from corpus-only numbers. `_record` stores `baseline = corrections` (`:532`), so `stale_from` (`rule_staleness.py:61`ff.) never marks it stale. A fresh `trial mine` behaves the same way: the rule is no longer in the file, so it is not in the stale set (`trial.py:1273`). It is offered unflagged, its numbers carry no staging misses, and the same lift follows.
  - **Why it matters:** this breaks the brief's invariant ("a suspension is lifted only on held-out evidence that includes each counted correction"). It is the unflagged twin of the v3 T5 replay that DELETED closes for flagged lines.
  - **Reproducer** (extend `test_a_rule_a_kill_left_is_not_recorded_once_review_corrected_it`, `tests/test_rule_staleness.py:706`): after `world.correct(proposal)`, remove the rule's `[[rule]]` block from the rules file, then `world.accepted(offer)`. Today this succeeds, and `world.stale()` no longer contains the rule. Expected: refused with exit 5, both files byte-identical.
  - **Fix:** move the `recorded.corrections.get(rule.id, 0)` refusal so it covers every unflagged `a` line, not only the `found == rule` branch. That fails closed. Whether `trial mine` should then offer such a rule flagged as `stale:0:C` is a scope question; refusing is the safe default.
- NEEDS-HUMAN [impl] — **Low** (rises to **High** on the scale, "personal data reaches … a log", wherever the driver logs standard error). `src/autobook/pipeline/trial.py:1302` and `:1429`.
  - **The gap:** the "stale rule … is not offered" note prints every stale rule ID that mining did not find. It never checks that the ID is a `mined-<hash>` ID.
  - **Why other IDs get there:** `stale_from` (`rule_staleness.py:61`) marks every rule with `created-by = "mined"` and no acceptance record as stale, and `rules.load` accepts any `[a-z0-9][a-z0-9-]*` ID for such a rule (`rules.py:160`, `:372-383`). A user who renames an accepted mined rule (its record stays under the old ID), or writes `created-by = "mined"` on a rule they labelled themselves, has that label printed. The threat model treats a rule ID as "the user's own label" and keeps it out of every message.
  - **The docs claim otherwise:** the patch's chapter-14 row states the printed ID is "`mined-` and a hash", which these cases make false.
  - **Reproducer:** a rules file with one rule `id = "synthetic-label-x"`, `created-by = "mined"`, a valid `source` and `sign`, and no store. `trial mine` writes `note: the stale rule synthetic-label-x is not offered…` to stderr.
  - **Fix:** print only IDs that fullmatch `mined-` followed by the candidate-ID pattern; report any others as a count.
- NEEDS-HUMAN [impl] — **Low** (documentation; this is what the T2 gate flagged as `unverifiable`, `gate-logs/T2-threat-model.log`). `.oss-scanner/threat_model.md` was not updated, and the patch makes these statements false:
  - `:51` still says "schema version 3";
  - `:368` says `trial mine` "prints nothing", but it now writes the stderr note above;
  - `:376` says "a candidate whose rule has an acceptance record is not offered again", but stale rules are now offered again, flagged;
  - `:383` says `rules accept` messages never name a rule ID, but the `auto = false` note now does.

  Chapter 14 was updated. The reviewer-facing summary should get the same changes in this PR, per AGENTS.md's docs-currency rule.

## Checked, no finding

- **Memo text in the candidate file.** The new `# disagrees` rows (`rule_candidates.py`, `_disagrees`) put the normalised token through `_quoted`, cut to `_SHOWN_TOKEN`. The saved account comes from a correction already checked against the chart of accounts. `render` parses its own output back, so a memo cannot add a line, column or candidate. The raw memo itself is never written.
- **Candidate-file round trip.** The `stale:N:C` flag is inside the check value (`_check(header, (*measured, flag))`), and a malformed flag is refused (`_STALE.fullmatch`). The optional column cannot be faked by text in an editable column, because the check value then fails. N and C are re-checked under the lock against the current acceptance count and the monotonic correction count (`_check_offer`). A deleted rule, a rule changed in the file, and an edited target are all refused. A stale `a` never appends to the rules file and never raises a written `auto = false`. The note in `rules accept` names `rule_id(line.candidate)`, which is always `mined-<hash>`.
- **Counting corrections in `decide`.** The count happens in the same transaction as the decision (`_write`, `count_corrections`). It is filtered to `method = 'rule'` (`staging.py`, the `CASE WHEN` in `proposals`), compared against the value `load_facts` read, and only ever grows. On v2/v3 stores a counting decision is refused before anything is written, `--check` included. So a correction is never recorded uncounted.
- **Money and privacy.** No float appears on any path: `_meets` uses `Fraction` of the precision string over integer counts, and the amount from `rule_corrected` is read but unused. Nothing new reaches a model, a pack or the ledger. `trial mine` stays read-only (`open_current`).
- **Tests.** They cover the attacker-reachable candidate-file edits: flag removed or edited, older offer, deleted rule, rule changed in the file, edited target. The gap is the friendly-path-only coverage of the deleted-then-replayed unflagged line, noted in the first finding.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Confirm prior art by every affected path before publishing the stack — the brief records seven path searches and a separate closed-work keyword search, and the disposable target has only the folded base commit (`brief.md:114`).
- [ ] T1 Structure — Confirm the recorded decision to review the 128.6 KB patch as one stacked change — correction counting and re-acceptance need joint verification across the #248 → #249 → #243 merge order (`brief.md:60`, `brief.md:140`).
- [ ] T2 Shape — Decide whether to refresh the scanner threat model at sign-off — corrected staging evidence now reaches the private candidate file, and the scanner document still describes v3 and says accepted candidates are never re-offered (`.oss-scanner/threat_model.md:51`, `.oss-scanner/threat_model.md:376`, `gate-logs/T2-threat-model.log:10`).
- [ ] T5 Judgment — Keep user-assigned rule labels out of the unmeasurable-rule notice and return the specified EDITED reason for a changed flag prefix — both contracts failed independent CLI checks (`src/autobook/pipeline/trial.py:1429`, `src/autobook/pipeline/rule_candidates.py:429`).
- [ ] Validation — fitness-to-purpose — Confirm that one correction should suspend pre-marking and that counting a staged correction again after corpus export may delay restoration — #232 will bring that behavior into normal `propose` runs (`docs/design/architecture/05-building-block-view.md:1634`, `docs/design/architecture/05-building-block-view.md:1647`).
- [ ] **The CORRECTED_SINCE refusal can be bypassed by deleting the rule and replaying the unflagged line.** The kill-left check only runs when the file still holds the rule (`elif recorded.corrections.get(rule.id, 0)`, `src/autobook/pipeline/rule_accept.py:366-367`). Once the user deletes the rule, `found is None` (`:359-361`) and the rule is appended again. `_record` then stores `baseline = recorded.corrections[rule]` with `suspended=False` (`rule_accept.py:531-532`), so the correction counts as already seen.
- [ ] **The stderr note can print a rule ID the user wrote by hand, contrary to the code's and the threat model's claim.** `trial.py` prints every stale rule mining no longer finds, with the comment "A mined rule's ID shows a hash, never a token or an account" (`src/autobook/pipeline/trial.py:1429-1435`). The threat model now says the one printed ID is "`mined-` and a hash of its candidate" (`14-threat-model.md:77`).
- [ ] **Medium** (on the scale, the closest match is *abstention erosion*: pre-marking that measurement does not support. No booking is written without the user's approval). `src/autobook/pipeline/rule_accept.py:359` (append branch) and `:532` (baseline).
- [ ] **Low** (rises to **High** on the scale, "personal data reaches … a log", wherever the driver logs standard error). `src/autobook/pipeline/trial.py:1302` and `:1429`.
- [ ] **Low** (documentation; this is what the T2 gate flagged as `unverifiable`, `gate-logs/T2-threat-model.log`). `.oss-scanner/threat_model.md` was not updated, and the patch makes these statements false:
- [ ] T2 security-relevant change also updates the threat model unverifiable — security-relevant paths changed without a threat-model update: docs/design/architecture/14-threat-model.md src/autobook/
- [ ] Scope is far larger than "one logical fix". The brief bundles five changes: (1) a decide-time correction counter, (2) a staging v4 schema step with a mixed decide/propose/accept upgrade matrix, (3) a re-measurement path in `trial mine` that pulls in staging rows, (4) re-acceptance in `rules accept` with six refusal classes, and (5) two docs. It admits about 8 production files and "high" difficulty. The 100 KB size backstop is "noted, not acted on". Each refusal class (TARGET_CHANGED, RULE_CHANGED, CORRECTED_SINCE, older offer, deleted rule, count mismatch) is its own review surface. Consider an explicit human re-confirmation of the unsplit scope, or a seam: count and stale set first, then re-measure and re-accept.
- [ ] The success criterion is mostly testable, but it leans on a harness claim the plan reviewer cannot check from the inputs. The brief says v2 "proved this harness: 51 of 667 red" and cites `iteration-v2/gate-logs/C4-verify.log`, which is not in the inputs. The criterion also depends on `$PDCA_VERIFY_BASE` at `40cbe9c`. The target checkout I can read still has `SCHEMA_VERSION = 3` (`staging.py:75`) and an `open_current` at `:448`, so it is consistent with the folded base. It cannot confirm the 245, 246 and #195 fold itself. Treat "RED because the function does not exist" as unverified until C4 runs.
- [ ] B1's counting rule is intricate and rests on hidden state. A write counts when its `saved` differs from the `saved` in the row's held `human_correction`. The "typed-over reject to X, then `decide` `a` to X, counts once" case needs `decide` to read the pre-write value inside the same transaction. The brief also mixes two notions of "correction": counted-at-write (monotonic, B1) and live-state "disagrees" (B3(ii), which can be withdrawn). `stale:N:C` uses the live count C, yet B1 says "withdrawing never lowers the count". Pin down whether C is the monotonic count or the live count. B3(iv) "live correction count that differs from C" and the "next flag `stale:2:2`" test both read as the monotonic count, and the word "live" invites an implementer to compute the other one.
- [ ] The brief itself concedes a double-count: a corrected row that is later booked by hand and re-exported counts twice. That "only keeps a rule suspended longer", so it is a known false-stale state. There is also no path to lift it besides adding corpus rows. This is a signed-off choice, but the success criterion has no test for it, and "lifts only when evidence meets bars" is therefore not strictly falsifiable for that case.
- [ ] B4 puts a behavioural fork into `decide`. On a v2 or v3 store, a decision that would record a rule correction is refused (exit 2, also under `--check`). Any other decision proceeds. This changes `decide`'s refusal surface, and the brief admits that no command writes `method = 'rule'` rows before #232. So the refusal is unreachable in production and covered only by sqlite-seeded fixtures. The "invariant restored" therefore cannot be observed end-to-end. Every acceptance test is on synthetic seeded rows. Confirm this is acceptable for a bundle whose goal says "loses `auto` without anyone editing the file".
- [ ] B3(vi) leaves a real gap in the user-facing goal. A rule with `auto = false` in its file is never re-raised, and the only guidance is a stderr note. The stale-set function has no production caller until #232 (Ordering note). In production, nothing yet consumes `not_auto`, so the stated goal ("loses `auto`") is delivered only as a library function. The goal wording over-promises relative to what ships. Reword it to "the stale set is computed and exposed", or tie it explicitly to #232.
- [ ] The target is "Ralphovi/autobook @ main", but the brief also says 245 and 246 are unmerged stacked draft PRs (#248, #249) and the real base is `pdca-integration/main-rd25cefd884af` at `40cbe9c`. `dependency-state.json` shows 246 as `exists: true, COMPLETE`, so the declared dependency resolves. But 245 is only an implicit transitive dependency ("one edge folds both"), and the branch target names `main`. If the publisher targets `main`, the PR will be unreviewable or not mergeable until 248 and 249 land. State the actual base branch and the merge-order constraint in the `Repo + branch target` field.
- [ ] The brief's line citations (for example `rule_accept.py:282-284`, `:296-305`, `staging.py:75`, `:448`) match the target checkout where I spot-checked them (`rule_accept.py:284` "the rule is already accepted"; `staging.py:75`, `:406`, `:448`, `:729`, `:934`, `:965`). I could not fault the problem statement's root cause: no correction counting exists at that base. The attack surface is scope and the semantics ambiguity above, not a wrong diagnosis.
- [ ] size backstop — this slice is behaving oversized: patch is 126 KB (threshold 100 KB). Recommend answering `iterate-plan` at sign-off and authoring the split in the re-plan (`pdca split`), rather than `iterate-do`: a slice that is too big yields implementation-shaped findings every round, and splitting authors briefs, which is Plan's beat.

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
- Iteration delta (if iterating): Human keeps the no-split decision (iterate-do, not iterate-plan). Fix the confirmed defects from iteration 3's review: - CORRECTED_SINCE bypass: deleting the rule from the rules file and replaying the saved unflagged `a` line re-appends it with auto=true and baseline=corrections, which lifts a suspension on numbers that never saw the correction (rule_accept.py:359/366-367/531-532). Close it. Add the reproducer from the security review (extend test_a_rule_a_kill_left_is_not_recorded_once_review_corrected_it: remove the [[rule]] block after world.correct, then world.accepted(offer) must exit 5 with both files byte-identical). Human decision (option A): drop B1's "One [correction] recorded before acceptance does not [make it stale]" clause. A rule with any counted correction is never (re)accepted from an unflagged `a` line, whether or not it is still in the rules file: refuse with CORRECTED_SINCE, exit 5, both files byte-identical. The user's recovery is to re-run `trial mine`, which must offer such a rule flagged (`stale:0:C`), measured on evidence that includes its corrections, so it can come back only through the existing flagged path. Rewrite test_a_correction_before_acceptance_does_not_make_the_rule_stale to expect the refusal plus the flagged re-offer. 246's record-only recovery without corrections stays unchanged. - The trial mine stderr note "stale rule <id> is not offered" must name only IDs that fullmatch `mined-<candidate hash>`. Report any other stale IDs as a count with no IDs (trial.py:1302, :1429). Add a test. - A hand-edited stale flag prefix must be refused as EDITED, not "columns do not parse" (rule_candidates.py:103, :429/:451). Add a test. - Update .oss-scanner/threat_model.md for: schema v4 (:51), the stderr note (:368), stale rules re-offered flagged (:376), the rules-accept auto=false note naming an ID (:383). Make chapter 14 match the ID-printing fix.
- By / date: Eduard Ralph / 2026-12-14

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 8 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
