# Result — issue 224 / build-order-status-orders-5-6

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: Architecture chapter 9 is the living record of build status, but the Status cells of orders 5 and 6 in its execution-order table still say only `planned` (`docs/design/architecture/09-build-order-and-roadmap.md:47` and `:48`). Order 5 (OFX input, admission, staging, dedup) is built apart from the check of an account's first statement against the ledger and from what waits for the ledger writer. Order 6 (review file, rules file, rule candidates) is built apart from what *Facts* lists.
- Success criterion: In the patched tree:
  1. The command `awk -F'|' '$2==" 5 "||$2==" 6 "{print $2 ":" $(NF-1)}' docs/design/architecture/09-build-order-and-roadmap.md` prints two cells, neither of which is `planned`.
  2. Order 5's cell says the step is built, not "done" without qualification. It names what is built with #30 (#160, #161) and #31, says that the check of an account's first statement against the ledger's balance is not yet built, says that completing a statement and admission against the bookmark are not yet built and come with the writer (#274), and names #173 as the open follow-up.
  3. Order 6's cell says the step is partly built, names what is built with #32, #33 (#194, #195), #42 and #179, and names what is not yet built with #232, #126 and #197. It does not say that a corrected mined rule already loses its `auto`: it says that this does not take effect yet (#232).
  4. No cell states anything that *Facts* below, chapter 5's as-built text or the source at `3e75efa` contradicts. Where *Facts* and the source differ, the source wins, and `build-notes.md` says so. In particular, neither calls a closed issue open.
  5. `git diff --numstat` shows one file with 2 lines added and 2 deleted: only those two rows, and in them only the Status cell.
  6. `nox -s gate` passes (it includes `docs` and `typos`).
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: The Status cells of orders 5 and 6. / out of scope: every other row and cell, the prose around the table, chapter 5, and any tracker edit. Order 3's cell (`:45`) still says that `autobook trial mine` and the candidate file (#179) are not yet built, which is no longer true. The issue says "no other row changes", and the maintainer confirmed that on 2026-12-23, so leave that cell alone. Until it is corrected, the table contradicts itself on #179, so `build-notes.md` must name this as a follow-up issue to file, for the sign-off to decide.

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: likely-fix
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): unverifiable — patch ships no test (changed: docs/design/architecture/09-build-order-and-roadmap.md)
- C4 test environment imports every test module (pytest --collect-only): pass — the patch changes no dependency, test module or testenv/ file — nothing to check
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — no security-relevant path touched
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review of #224, which updates the roadmap’s order 5 and 6 Status cells to show what shipped and what work is still pending.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines a falsifiable status change, the facts each cell must convey, and a two-cell scope `brief.md:7`, `brief.md:20`. |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, the brief’s `awk` command printed `5 : planned` and `6 : planned` `docs/design/architecture/09-build-order-and-roadmap.md:47`. |
| C3 Change | PASS | The restored diff matched the supplied patch byte for byte. It changes one file by two removed and two added lines, confined to the two Status cells `docs/design/architecture/09-build-order-and-roadmap.md:47`, `docs/design/architecture/09-build-order-and-roadmap.md:48`. |
| C4 Verification (red→green) | PASS | After stash pop the same command returned `built` and `partly built`, and the local docs and spelling sessions passed. Frozen CI completed all eight sessions with 3,192 tests passed `docs/design/architecture/09-build-order-and-roadmap.md:47`, `gate-logs/C4-ci.log:118`, `gate-logs/C4-ci.log:148`. |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Qualify order 6’s “no correction is counted yet” — `decide` already counts corrections on rule-tagged proposals under #179, while #232 still owes production rule proposals and the use of staleness during classification `docs/design/architecture/09-build-order-and-roadmap.md:48`, `src/autobook/pipeline/decide.py:567`, `src/autobook/pipeline/rule_staleness.py:18`. |
| T1 Structure | PASS | Both rows retain their five columns and all non-Status fields. The local docs check passed, including six checker tests and 180 links checked `docs/design/architecture/09-build-order-and-roadmap.md:42`, `gate-logs/C4-ci.log:134`. |
| T2 Shape | PASS | The only changed path is the living roadmap, and the threat-model gate found no security-relevant path touched `docs/design/architecture/09-build-order-and-roadmap.md:47`, `gate-logs/T2-threat-model.log:10`. |
| T3 Runtime | N/A | Both edits are prose in the roadmap and leave executable behavior and dependencies unchanged `docs/design/architecture/09-build-order-and-roadmap.md:47`. |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check and the substantive audit runs again at publish `gate-logs/T4-contribution.log:10`. |
| T5 Judgment | NEEDS-HUMAN | Confirm the closed or rejected work search for the affected path before sign-off — Plan records merged #223 and an open-PR check, and the path-specific Git log here returned only the synthetic base commit `brief.md:25`. |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm that maintainers can plan the remaining work from these two cells, particularly the opening-balance check, the writer’s bookmark work and the production review loop `docs/design/architecture/09-build-order-and-roadmap.md:47`, `docs/design/architecture/09-build-order-and-roadmap.md:48`. |

- The first-statement caveat in order 5 agrees with the admission documentation, which records `no_predecessor` for the first statement. The completion and bookmark work is still listed as unbuilt `docs/design/architecture/05-building-block-view.md:568`, `docs/design/architecture/05-building-block-view.md:2196`.
- On the restored tree, a direct check of the counting code and staging store recorded one correction for a synthetic rule-tagged row and computed zero for a row without a rule ID. This exercised the counting path. The frozen suite also passed the rule-staleness tests, which include an assertion of the count through `decide` on a seeded rule proposal `tests/test_rule_staleness.py:354`, `gate-logs/C4-ci.log:102`.
- The local nox rerun could not install packages for formatting, lint, types, tests or licence checking. The targeted CLI tests also lacked Beancount here. The frozen CI log records successful runs for those sessions. The separate bundle verifier exited 77 because the docs patch ships no pytest regression, and the test-environment gate took its no-change path because no dependency, test module or test-environment file changed `gate-logs/C4-ci.log:148`, `gate-logs/C4-verify.log:10`, `gate-logs/C4-testenv-collect.log:10`.
- Order 3’s claim that R2 is unbuilt predates this patch and conflicts with the as-built account. Sign-off should decide the follow-up issue requested in #224’s brief for that out-of-scope row `docs/design/architecture/09-build-order-and-roadmap.md:45`, `docs/design/architecture/05-building-block-view.md:1603`, `brief.md:20`.

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 224, Status cells of orders 5 and 6

No false statement found in either cell, and nothing for the builder to iterate on. Three points are for the human.

## For the human

- NEEDS-HUMAN [human] — `docs/design/architecture/09-build-order-and-roadmap.md:47`: the leading verdict "built" is generous, and the gap behind it has no tracking issue. The row's milestone is "a bad statement is rejected whole", and proposal 0005 §5 says a first statement that disagrees with the ledger "is never admitted" (`docs/design/proposals/draft/0005-beancount-ledger.md:854-872`). Concrete case: an account's first statement whose derived opening balance differs from the ledger's is admitted today, because `admit_statements` receives only the store, the configuration, `coa` and the files (`src/autobook/pipeline/admission.py:189-191`). The cell says so openly, but order 3 (`:45`) is called "partly built" with only one item missing. The brief's criterion 2 prescribes "built", so the builder followed it. Decide whether "partly built" is the more consistent word, and whether to file an issue for the opening check: the brief says no open issue covers it, and the cell gives neither an issue nor an order for it.
- NEEDS-HUMAN [human] — `docs/design/architecture/09-build-order-and-roadmap.md:45` against `:48`: after this patch the table contradicts itself. Order 3 still says "Not yet built: `autobook trial mine` and the candidate file (R2, #179)", and order 6 now lists both as built under #179. The source agrees with order 6 (`src/autobook/cli.py:275`). The brief puts order 3's cell out of scope, so this is not a builder defect, but the follow-up issue has to be filed. `docs/design/architecture/05-building-block-view.md:1069` ("Nothing writes the file yet", of the rules file) is out of date in the same way, since `autobook rules accept` appends to it, and could go into that issue.
- NEEDS-HUMAN [human] — `docs/design/architecture/09-build-order-and-roadmap.md:47-48`: the issue states are provisional from this review. `gh` has no login in this sandbox, so I could not confirm that #173, #232, #274, #126 and #197 are open, or what #173 covers ("one refusal gives the wrong reason"). They rest on the brief's *Facts* of 2026-12-23. This is a missing tool, not a sign of an error.

## Noted, no action asked

- `docs/design/architecture/09-build-order-and-roadmap.md:48`: "the precedence order (#42)" is listed as built without a qualifier, but the engine has no tier 2 (document-keyed rules) and no tier 6 (LLM), by its own comments in `rules.classify` (`src/autobook/pipeline/rules.py:632`ff). Both belong to other orders (12 and 13), and proposal 0004 limits R2 to tiers 1, 3 and 4, so this is an imprecision and not a false claim.

## Attempted to refute, could not

- **Red to green.** I re-ran the command of criterion 1. The base prints `planned` for both rows; the patched tree prints two other cells. This shows only that the text changed, not that it is true. C4-verify is UNVERIFIABLE because the patch ships no test, as the brief expects, and the pass of `nox -s gate` (`gate-logs/C4-ci.log`) says nothing about the truth of the cells.
- **Diff scope.** `git diff --numstat` gives 2 added and 2 deleted in one file. The diff changes only the last cell of each row, and both rows still have the same number of columns as the others.
- **"no correction is counted yet"** (`:48`, wording that is not in the brief's proposal). It holds: a correction is counted only for a row with a rule ID (`src/autobook/pipeline/decide.py`, `_counted`), and the only insert into `proposals` sets neither `method` nor `rule_id` (`src/autobook/staging.py:1029`).
- **"correcting a mined rule does not yet cost it its `auto`"** (`:48`). It holds: no production caller passes `not_auto` (`src/autobook/pipeline/rule_staleness.py:18-20`), and `rules.classify` has no caller outside its module.
- **"every row is shown as `?` without an account"** (`:48`). It agrees with `docs/design/architecture/05-building-block-view.md:1401-1403`.
- **"refuses a file that is not private"** (`:48`). It agrees with the hand-back check described at `docs/design/architecture/05-building-block-view.md:1468`ff.
- **Completion and the bookmark not built** (`:47`). It holds: nothing under `src/autobook` implements either, and `docs/design/architecture/05-building-block-view.md:2196-2199` lists them as not built.
- **Other ledger checks of admission missing from the cell** (`:47`). None found: the open-account and declared-currency checks are built (`src/autobook/pipeline/admission.py:926`ff).
- **The specification is still a draft** (`:48`). It holds: `docs/design/specs/review-file/v1.md:4` says `status: draft`, tracking issue 126.

<!-- pdca:leaf-complete -->

### Advisory — security-review

Attacker-reachable inputs this diff touches: none.

**No attacker-reachable input touched:** the patch changes only the Status cells of orders 5 and 6 in `docs/design/architecture/09-build-order-and-roadmap.md:47-48`, with no code, rules, fixtures or threat-model text, so there are no security findings. The new cells contain no memo, IBAN, document, correspondent or credential data.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C5 Causal adequacy — Qualify order 6’s “no correction is counted yet” — `decide` already counts corrections on rule-tagged proposals under #179, while #232 still owes production rule proposals and the use of staleness during classification `docs/design/architecture/09-build-order-and-roadmap.md:48`, `src/autobook/pipeline/decide.py:567`, `src/autobook/pipeline/rule_staleness.py:18`.
- [ ] T5 Judgment — Confirm the closed or rejected work search for the affected path before sign-off — Plan records merged #223 and an open-PR check, and the path-specific Git log here returned only the synthetic base commit `brief.md:25`.
- [ ] Validation — fitness-to-purpose — Confirm that maintainers can plan the remaining work from these two cells, particularly the opening-balance check, the writer’s bookmark work and the production review loop `docs/design/architecture/09-build-order-and-roadmap.md:47`, `docs/design/architecture/09-build-order-and-roadmap.md:48`.
- [ ] `docs/design/architecture/09-build-order-and-roadmap.md:47`: the leading verdict "built" is generous, and the gap behind it has no tracking issue. The row's milestone is "a bad statement is rejected whole", and proposal 0005 §5 says a first statement that disagrees with the ledger "is never admitted" (`docs/design/proposals/draft/0005-beancount-ledger.md:854-872`). Concrete case: an account's first statement whose derived opening balance differs from the ledger's is admitted today, because `admit_statements` receives only the store, the configuration, `coa` and the files (`src/autobook/pipeline/admission.py:189-191`). The cell says so openly, but order 3 (`:45`) is called "partly built" with only one item missing. The brief's criterion 2 prescribes "built", so the builder followed it. Decide whether "partly built" is the more consistent word, and whether to file an issue for the opening check: the brief says no open issue covers it, and the cell gives neither an issue nor an order for it.
- [ ] `docs/design/architecture/09-build-order-and-roadmap.md:45` against `:48`: after this patch the table contradicts itself. Order 3 still says "Not yet built: `autobook trial mine` and the candidate file (R2, #179)", and order 6 now lists both as built under #179. The source agrees with order 6 (`src/autobook/cli.py:275`). The brief puts order 3's cell out of scope, so this is not a builder defect, but the follow-up issue has to be filed. `docs/design/architecture/05-building-block-view.md:1069` ("Nothing writes the file yet", of the rules file) is out of date in the same way, since `autobook rules accept` appends to it, and could go into that issue.
- [ ] `docs/design/architecture/09-build-order-and-roadmap.md:47-48`: the issue states are provisional from this review. `gh` has no login in this sandbox, so I could not confirm that #173, #232, #274, #126 and #197 are open, or what #173 covers ("one refusal gives the wrong reason"). They rest on the brief's *Facts* of 2026-12-23. This is a missing tool, not a sign of an error.
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/architecture/09-build-order-and-roadmap.md)
- [ ] **The proposed order 6 cell says something is built that does not take effect.** It lists "the loss of `auto` for a mined rule that review corrects (#179)" under *Built*, and *Facts* repeats it. The code and chapter 5 say otherwise. `stale_rules` only returns a set for `rules.classify(..., not_auto=…)`, and "No production caller passes it yet (#232)" (`src/autobook/pipeline/rule_staleness.py:18-19`; `05-building-block-view.md:1605`, `:1710-1711`). `propose` writes no classification, so review has no rule-proposed row to correct; the tests seed such rows by hand (`tests/test_rule_staleness.py:7`). What is built is the correction count and the stale set, plus `trial mine` / `rules accept` re-offering stale rules. Chapter 5 credits this to #243 (`:1604`), not #179. Revise *Facts* and the cell to say that `propose` does not yet apply the suspension (#232), and check the attribution.
- [ ] **The order 5 "Not yet built" list is missing an admission check.** Proposal 0005 §5, *Opening against the ledger* (`0005-beancount-ledger.md:854-870`), requires a bookmark-less account's first statement to have its derived opening balance match the ledger, "or the statement is rejected whole". It says this supersedes D3 of #160's "the ledger seeds nothing" for the comparison. It is not built: `admit_statements` takes only `store, config, coa, files`, with no ledger balances (`src/autobook/pipeline/admission.py:189-191`), and chapter 5 says "There is no ledger seeding … a source's first statement records `no_predecessor`" (`05-building-block-view.md:568-570`). So a wrong first statement is admitted today. The proposed cell ("admission with the full balance chain … Not yet built: completing a statement, and admission against the bookmark") reads as if this were the only gap, and so does the brief's *Defect* line ("built apart from what waits for the ledger writer"). Add the opening check to *Facts*, the cell and criterion 2. Find which issue owns it (I could not tell from the inputs whether #274 does; it also depends on `match_existing`, order 7).
- [ ] **The success criteria would pass both errors above.** Criterion 1 accepts any text other than `planned`. Criteria 2 and 3 check that issue numbers and fixed items are named, and criterion 3 effectively requires the #179 staleness claim. Criterion 4 measures the cells only against the brief's own *Facts*, not against the tree, so a wrong or incomplete Fact cannot fail it. Make criterion 4 "no cell contradicts *Facts*, chapter 5's as-built text or the source at `3e75efa`", and correct criteria 2 and 3 to match the two points above.
- [ ] **After the patch the table will contradict itself (for sign-off, not a reason to widen scope).** `09-build-order-and-roadmap.md:45` will still say "Not yet built: `autobook trial mine` and the candidate file (R2, #179)", while `:48` will say they are built. The issue says "no other row changes", so leaving it is defensible. The maintainer confirmation of 2026-12-23 that the brief cites is not in `notes.json`, which holds only the triage comment. A note in `build-notes.md` is easy to lose, so consider asking for a follow-up issue.

## 7. Proven / not proven
- Proven by which oracle: gates overall = unverifiable; passed: C4-ci (./engine/nox.sh gate), C4-testenv-collect (./engine/scripts/check-testenv-collect.sh).
- Unproven / needs manual run: C4-verify (unverifiable), T4-contribution (deferred); and anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: iterated-to-Do
- Iteration delta (if iterating): Auto-iterate (round 1): rebuilding for the implementation-level findings — C5 Causal adequacy — Qualify order 6’s “no correction is counted yet” — `decide` already counts corrections on rule-tagged proposals under #179, while #232 still owes production rule proposals and the use of staleness during classification `docs/design/architecture/09-build-order-and-roadmap.md:48`, `src/autobook/pipeline/decide.py:567`, `src/autobook/pipeline/rule_staleness.py:18`.. Deferred, not addressed here: 8 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-23

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 4 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
