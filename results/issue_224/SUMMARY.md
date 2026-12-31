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

Review issue #224’s update to chapter 9 so the Status cells for orders 5 and 6 show what Autobook can do today and what remains pending.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | Issue #224 limits the update to two Status cells and gives readers a clear distinction between delivered work and pending dependencies (`docs/design/architecture/09-build-order-and-roadmap.md:47`, `docs/design/architecture/09-build-order-and-roadmap.md:48`). |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, the brief’s command printed `5 : planned` and `6 : planned`. The two-cell assertion exited 1 (`docs/design/architecture/09-build-order-and-roadmap.md:47`, `docs/design/architecture/09-build-order-and-roadmap.md:48`). |
| C3 Change | PASS | The restored diff matched the supplied patch, and a field-by-field comparison confirmed that the two replacements affect only the requested Status cells (`docs/design/architecture/09-build-order-and-roadmap.md:47`, `docs/design/architecture/09-build-order-and-roadmap.md:48`). |
| C4 Verification (red→green) | PASS | With the patch restored, the roadmap assertion exited 0 and local docs and spelling checks passed. The frozen full gate passed, and the pytest verification oracle recorded exit 77 because the docs patch ships no test (`docs/design/architecture/09-build-order-and-roadmap.md:47`, `gate-logs/C4-ci.log:148`, `gate-logs/C4-verify.log:10`). |
| C5 Causal adequacy | PASS | Readers can distinguish statement chaining from the pending opening-balance and bookmark checks, and can see that counting rule corrections is already available while enforcement during proposal generation awaits #232 (`docs/design/architecture/05-building-block-view.md:567`, `docs/design/architecture/05-building-block-view.md:2196`, `src/autobook/pipeline/decide.py:567`, `src/autobook/pipeline/rule_staleness.py:18`). |
| T1 Structure | PASS | Both rows retain all five columns and place the status verdict first, matching the surrounding roadmap entries (`docs/design/architecture/09-build-order-and-roadmap.md:43`, `docs/design/architecture/09-build-order-and-roadmap.md:46`). |
| T2 Shape | PASS | The two cells use issue references to make the delivered and pending work traceable, and the threat-model scan reports that no security-relevant path changed (`docs/design/architecture/09-build-order-and-roadmap.md:47`, `docs/design/architecture/09-build-order-and-roadmap.md:48`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | Only roadmap prose changed. The collection gate reported that there were no dependency, test-module or test-environment changes to check (`docs/design/architecture/09-build-order-and-roadmap.md:47`, `gate-logs/C4-testenv-collect.log:10`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution gate deferred its substantive audit to the required publish rerun (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Decide whether to track the order 3 correction separately — its existing status still calls #179’s trial miner and candidate file unbuilt, which conflicts with order 6 and can mislead readers (`docs/design/architecture/09-build-order-and-roadmap.md:45`, `docs/design/architecture/09-build-order-and-roadmap.md:48`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm the two entries give roadmap readers enough detail to plan around the missing first-statement check, writer-dependent bookmark work, and production classification (`docs/design/architecture/09-build-order-and-roadmap.md:47`, `docs/design/architecture/09-build-order-and-roadmap.md:48`). |

The local full gate stopped during dependency installation in the format, lint, type, test and licence sessions. Its docs and spelling sessions completed successfully. The frozen full gate records eight successful sessions, including 3,192 passing tests and zero broken links. The docs-only red→green above comes from the roadmap assertion run independently in the disposable target. The patch was restored and matched the input diff byte for byte. `gate-logs/C4-ci.log:118`, `gate-logs/C4-ci.log:144`, `gate-logs/C4-ci.log:148`

The production-path check found that `propose` passes the chart of accounts to admission, where the balance chain has a `no_predecessor` result. `trial mine` reads the saved correction counts and uses them in deciding which stale candidates to offer. The production search found no caller passing the stale set to classification. The review-file specification is marked draft. `src/autobook/cli.py:486`, `src/autobook/pipeline/admission.py:751`, `src/autobook/pipeline/trial.py:1230`, `src/autobook/pipeline/rule_staleness.py:18`, `docs/design/specs/review-file/v1.md:4`

The prior-art check queried merged history for the exact roadmap path at the brief’s base and inspected its latest change, `2d0c81d`. That change dropped B1 and left orders 5 and 6 marked planned. Closed tracker searches for the same path found three merged PRs covering earlier orders and no closed issues matching the path. The repository-wide closed-unmerged PR search returned zero. The tracker confirmed the closed issues cited for delivered work and the open follow-ups #173, #274, #232, #126 and #197. [File history](https://github.com/Ralphovi/autobook/commits/3e75efa/docs/design/architecture/09-build-order-and-roadmap.md), [Latest path change](https://github.com/Ralphovi/autobook/commit/2d0c81d18f93acb984ded62940044fb83326f278), [Issue #224](https://github.com/Ralphovi/autobook/issues/224), [Issue #179](https://github.com/Ralphovi/autobook/issues/179)

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 224, build status of orders 5 and 6

**Result: attempted to refute the patch; could not.** No finding needs a rebuild or a human decision.

## Evidence

- **Criterion 1 goes red to green.** On the base commit the brief's `awk` command prints `planned` for both orders. On the patched tree it prints two full cells (`docs/design/architecture/09-build-order-and-roadmap.md:47`, `:48`).
- **Criterion 5 holds.** `git diff --numstat` gives `2 2` for one file, and the word diff removes only the two `planned` cells. Both rows still have the table's 7 `|`-separated fields, so no stray `|` breaks them.
- **C4-verify "unverifiable" is correct, not a hidden failure.** The patch ships no test, as the brief predicted. `gate-logs/C4-ci.log` shows the full gate green (3192 passed, `docs` and `typos` included). A green gate says nothing about whether the cells are true, so that was checked against the source below.
- **Not re-run here:** the Python tests that load the ledger, because `beancount` is not installed in this sandbox. The frozen gate log covers them, and nothing in this diff depends on them. `docs/tools/lint_docs.py` was re-run and passes.

## Attempts to refute the cells

- **Order 5, "a first statement that disagrees with the ledger is not rejected for it"** (`09-build-order-and-roadmap.md:47`): holds. `_admit` passes only the chart of accounts to `admit_statements` and discards the reader's other result (`src/autobook/cli.py:441-508`). The module states "no ledger seeding" (`src/autobook/pipeline/admission.py:57`). The rule the cell cites is in proposal 0005 §5, *Opening against the ledger*.
- **Order 5, "full balance chain"**: not an overclaim. Chaining, the pair rule, the rechecks and periodless chains are all described as built in chapter 5, and the cell names the ledger comparison as missing.
- **Order 6, the finding from round 1**: fixed. The cell no longer says that no correction is counted. It credits `decide` with the count, which `_counted` in `src/autobook/pipeline/decide.py` does for rows that carry a `rule_id`.
- **Order 6, "`propose` does not run the rules"**: holds. `rules.classify` has no caller in `src/`; the only other `classify(` call is the token-Bayes control (`src/autobook/pipeline/trial.py:370`).
- **Order 6, "every row is shown as `?` without an account"**: tried to break it with a row approved in an earlier `decide`. It does not reappear, because `pending_queue` selects only `status = 'pending'` (`src/autobook/staging.py:1215-1225`). No gate result is recorded, so the row cannot be pre-marked (`src/autobook/pipeline/review_file.py:550`).
- **Order 6, "loss of its `auto` does not take effect yet (#232)"**: holds. No production code passes `not_auto` (`src/autobook/pipeline/rule_staleness.py:18-20`).
- **Order 6, R2 listed as built**: tried to refute it with `rules cluster` and `rules test`, which are not built. They belong to the rule builder, not to R2's "Done when" list in proposal 0004, so leaving them out is not an error.

## Observations, no action asked

- `decide` still refuses any file with a candidate line, so no `m` or `u` can be recorded (`src/autobook/pipeline/decide.py:15`). Order 6's cell does not say so. The cell is not false: no review file can show such a line until correlation exists (order 7), and the brief does not list it among the facts to name.
- Order 3's cell (`09-build-order-and-roadmap.md:45`) still calls `autobook trial mine` and the candidate file not built, which now contradicts order 6. The brief puts that cell out of scope by the maintainer's decision and asks for a follow-up issue, so it is not raised here.
- Whether the named issues are open or closed was not checked against the tracker. The cells agree with the brief's *Facts* on every one, and they name neither #196 nor #237.

<!-- pdca:leaf-complete -->

### Advisory — security-review

Attacker-reachable inputs this diff touches: none.

**No attacker-reachable input touched:** the patch changes only the Status cells of orders 5 and 6 in `docs/design/architecture/09-build-order-and-roadmap.md:47-48`. It changes no code, test, parser, configuration or any of the untrusted inputs in `.oss-scanner/threat_model.md`. No findings.

This verdict does not check whether the new status text is accurate.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] T5 Judgment — Decide whether to track the order 3 correction separately — its existing status still calls #179’s trial miner and candidate file unbuilt, which conflicts with order 6 and can mislead readers (`docs/design/architecture/09-build-order-and-roadmap.md:45`, `docs/design/architecture/09-build-order-and-roadmap.md:48`).
- [x] Validation — fitness-to-purpose — Confirm the two entries give roadmap readers enough detail to plan around the missing first-statement check, writer-dependent bookmark work, and production classification (`docs/design/architecture/09-build-order-and-roadmap.md:47`, `docs/design/architecture/09-build-order-and-roadmap.md:48`).
- [x] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/architecture/09-build-order-and-roadmap.md)
- [x] **The proposed order 6 cell says something is built that does not take effect.** It lists "the loss of `auto` for a mined rule that review corrects (#179)" under *Built*, and *Facts* repeats it. The code and chapter 5 say otherwise. `stale_rules` only returns a set for `rules.classify(..., not_auto=…)`, and "No production caller passes it yet (#232)" (`src/autobook/pipeline/rule_staleness.py:18-19`; `05-building-block-view.md:1605`, `:1710-1711`). `propose` writes no classification, so review has no rule-proposed row to correct; the tests seed such rows by hand (`tests/test_rule_staleness.py:7`). What is built is the correction count and the stale set, plus `trial mine` / `rules accept` re-offering stale rules. Chapter 5 credits this to #243 (`:1604`), not #179. Revise *Facts* and the cell to say that `propose` does not yet apply the suspension (#232), and check the attribution.
- [x] **The order 5 "Not yet built" list is missing an admission check.** Proposal 0005 §5, *Opening against the ledger* (`0005-beancount-ledger.md:854-870`), requires a bookmark-less account's first statement to have its derived opening balance match the ledger, "or the statement is rejected whole". It says this supersedes D3 of #160's "the ledger seeds nothing" for the comparison. It is not built: `admit_statements` takes only `store, config, coa, files`, with no ledger balances (`src/autobook/pipeline/admission.py:189-191`), and chapter 5 says "There is no ledger seeding … a source's first statement records `no_predecessor`" (`05-building-block-view.md:568-570`). So a wrong first statement is admitted today. The proposed cell ("admission with the full balance chain … Not yet built: completing a statement, and admission against the bookmark") reads as if this were the only gap, and so does the brief's *Defect* line ("built apart from what waits for the ledger writer"). Add the opening check to *Facts*, the cell and criterion 2. Find which issue owns it (I could not tell from the inputs whether #274 does; it also depends on `match_existing`, order 7).
- [x] **The success criteria would pass both errors above.** Criterion 1 accepts any text other than `planned`. Criteria 2 and 3 check that issue numbers and fixed items are named, and criterion 3 effectively requires the #179 staleness claim. Criterion 4 measures the cells only against the brief's own *Facts*, not against the tree, so a wrong or incomplete Fact cannot fail it. Make criterion 4 "no cell contradicts *Facts*, chapter 5's as-built text or the source at `3e75efa`", and correct criteria 2 and 3 to match the two points above.
- [x] **After the patch the table will contradict itself (for sign-off, not a reason to widen scope).** `09-build-order-and-roadmap.md:45` will still say "Not yet built: `autobook trial mine` and the candidate file (R2, #179)", while `:48` will say they are built. The issue says "no other row changes", so leaving it is defensible. The maintainer confirmation of 2026-12-23 that the brief cites is not in `notes.json`, which holds only the triage comment. A note in `build-notes.md` is easy to lose, so consider asking for a follow-up issue.
- [x] T5 Judgment — Confirm the closed or rejected work search for the affected path before sign-off — Plan records merged #223 and an open-PR check, and the path-specific Git log here returned only the synthetic base commit `brief.md:25`.
- [x] `docs/design/architecture/09-build-order-and-roadmap.md:47`: the leading verdict "built" is generous, and the gap behind it has no tracking issue. The row's milestone is "a bad statement is rejected whole", and proposal 0005 §5 says a first statement that disagrees with the ledger "is never admitted" (`docs/design/proposals/draft/0005-beancount-ledger.md:854-872`). Concrete case: an account's first statement whose derived opening balance differs from the ledger's is admitted today, because `admit_statements` receives only the store, the configuration, `coa` and the files (`src/autobook/pipeline/admission.py:189-191`). The cell says so openly, but order 3 (`:45`) is called "partly built" with only one item missing. The brief's criterion 2 prescribes "built", so the builder followed it. Decide whether "partly built" is the more consistent word, and whether to file an issue for the opening check: the brief says no open issue covers it, and the cell gives neither an issue nor an order for it.
- [x] `docs/design/architecture/09-build-order-and-roadmap.md:45` against `:48`: after this patch the table contradicts itself. Order 3 still says "Not yet built: `autobook trial mine` and the candidate file (R2, #179)", and order 6 now lists both as built under #179. The source agrees with order 6 (`src/autobook/cli.py:275`). The brief puts order 3's cell out of scope, so this is not a builder defect, but the follow-up issue has to be filed. `docs/design/architecture/05-building-block-view.md:1069` ("Nothing writes the file yet", of the rules file) is out of date in the same way, since `autobook rules accept` appends to it, and could go into that issue.
- [x] `docs/design/architecture/09-build-order-and-roadmap.md:47-48`: the issue states are provisional from this review. `gh` has no login in this sandbox, so I could not confirm that #173, #232, #274, #126 and #197 are open, or what #173 covers ("one refusal gives the wrong reason"). They rest on the brief's *Facts* of 2026-12-23. This is a missing tool, not a sign of an error.

## 7. Proven / not proven
- Proven by which oracle: gates overall = unverifiable; passed: C4-ci (./engine/nox.sh gate), C4-testenv-collect (./engine/scripts/check-testenv-collect.sh).
- Unproven / needs manual run: C4-verify (unverifiable), T4-contribution (deferred); and anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: merged-wider
- Iteration delta (if iterating):
- By / date: Eduard Ralph / 2026-12-23

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 4 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
- Follow-up issue (issue_224): correct order 3's Status cell (`09-build-order-and-roadmap.md:45`), which still calls `autobook trial mine` and the candidate file (#179) not yet built, contradicting order 6; also fix the stale `05-building-block-view.md:1069` ("Nothing writes the file yet").
- Follow-up issue (issue_224): file an issue for the first-statement opening check against the ledger (proposal 0005 §5), so order 5's cell can point to it.
