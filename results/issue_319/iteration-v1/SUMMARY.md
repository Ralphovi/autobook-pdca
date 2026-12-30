# Result — issue 319 / propose-classifies-pending-rows

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: 
- Success criterion: A new test module runs `autobook propose` (through `cli.main`) on synthetic OFX statements, against a synthetic ledger, rules file and configuration under `tmp_path`, and reads staging back with plain SQL:
  1. A line one rule decides has `method = rule`, that `rule_id`, `proposed_account` = the rule's target and `disposition = create`. A line a split rule decides has `disposition = create_split`, and `proposed_splits` holds the destination postings in the form `staging.load_splits` reads, summing to minus the line's amount.
  2. With thresholds configured, a residual line close to the ledger's history has `method = knn`, the voted account and a `confidence`. One far from it is queued with nothing proposed. With no thresholds, both are queued, and `propose` still exits 0.
  3. With thresholds configured, several lines of one token are booked in the review to an expense account the ledger's history never used for it, and are approved. A new line of that token gets that account with `method = knn`.
  4. `classifier_version` and `normaliser_version` are set on every classified row. `classifier_version` differs after a rule is added and after a threshold changes.
  5. A second `propose` with nothing changed (the same files handed over again) changes no column of any proposal except, where Do has a reason to write it, `ts`. After the deciding rule's target changes, the row has the new account and a higher `revision`.
  6. A review written before a run that changed a listed row cannot approve it: `decide` on that file exits 3 and records nothing. This covers a row staged with no proposal by an older `propose` (revision 0, disposition NULL) that now gets its first one.
  7. Rows that are not `pending` are unchanged in every column. So are a pending row's decision columns (`approved_account`, `approved_splits`, `human_correction`), and all columns of a pending row whose `match_source` is `chosen` or `rebound`.
  8. With a `kind: trade` rule for the source, a line it matches is `queue` with `queue_reason` "no-clearing-account: " and the trade rule's ID.
  9. M is a source with two currencies. The first point is tested both ways: configured with two, and configured with one while staging holds an admitted statement of another.
     - Every line **of** M is `queue`, a purchase that a rule decides and a line a trade rule matches included, with "the source account has more than one currency". `proposed_account` stays, so the review shows it.
     - A line of another source that a rule books **into** M is `queue` with "account has more than one currency".
     - A EUR line that a rule books into a source whose only currency is GBP, with an `open` that names no currency, is `queue` with "account has another currency".
  10. The pending rows of a source that left the configuration are `queue` with "the source account is not configured" and keep the proposal. Once it is configured again, the next `propose` decides them like any other.
  11. An invalid rules file, an invalid normaliser profile, and an invalid `[knn]` table (each of: one key alone, a wrong type, a value out of range) exit 2 before the ledger loads and leave every staging table as it was. For `[knn]` the message names `max_distance` or `min_margin`. No message quotes a memo, a name, an account or an amount of a row.
  12. `autobook review-file` lists every pending row afterwards, with its proposed account, all marked `?`.
  13. `autobook propose` started as a subprocess with `2>&-` still writes its complete report to standard output, and nothing else.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: 

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: new-feature
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (33 of 109 failed), green with it
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — security-relevant paths touched and the threat model updated: src/autobook/config.py src/autobook/pipeline/disposition.p
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review of `autobook propose` classifying pending OFX rows with rules and optional kNN so the review shows proposals bound to the current row revisions.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines the approval invariant and gives observable success and refusal criteria, including first classification of legacy rows (`brief.md:9`, `brief.md:23`, `brief.md:27`). |
| C2 Reproduction (red pre-fix) | PASS | With the production patch stashed, the matching OFX line staged successfully and its method and rule ID were both NULL at the first assertion (`tests/test_propose_classify.py:311`). |
| C3 Change | PASS | The patch delivers the scoped classification step, with approval-visible changes carried into staging revisions and transfer handling reserved for #232 (`src/autobook/cli.py:501`, `src/autobook/staging.py:1245`, `docs/design/architecture/05-building-block-view.md:1522`). |
| C4 Verification (red→green) | PASS | The independent bundle run had 33 failures and 76 passes before the fix and 109 passes after restoration. The frozen CI and image collection logs also show successful runs (`gate-logs/C4-verify.log:1016`, `gate-logs/C4-ci.log:157`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Make bad rules and normaliser inputs leave legacy staging intact. Both returned exit 2 after committing a schema upgrade from v1 to v5, violating the refusal contract (`src/autobook/cli.py:454`, `src/autobook/cli.py:487`, `src/autobook/staging.py:655`). |
| T1 Structure | PASS | The classifier consumes ledger contracts and shares the successful admission transaction, preserving the ledger reader boundary (`src/autobook/pipeline/disposition.py:137`, `src/autobook/cli.py:494`, `src/autobook/cli.py:501`). |
| T2 Shape | PASS | The threat model covers staging writes, revision binding, and the interim duplicate-proposal risk. I independently checked the documented touch against the changed paths (`.oss-scanner/threat_model.md:593`, `.oss-scanner/threat_model.md:609`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | The patched command passed the closed-stderr subprocess test and rejected a saved approval after a proposal changed (`tests/test_propose_classify.py:731`, `tests/test_propose_classify.py:442`). |
| T4 Contribution | N/A | The PR description is drafted after Check. The contribution gate defers the substantive audit to its required publish rerun (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Decide whether users may approve proposals before #232 lands and state that decision in the PR body. An already-booked line can be offered as a create, and both sides of a transfer can be approved and carry those approvals forward (`.oss-scanner/threat_model.md:609`, `src/autobook/staging.py:837`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm that rule and kNN suggestions with explicit review are useful in the intended workflow, including abstentions and the extra checking needed for transfers during this slice (`tests/test_propose_classify.py:346`, `tests/test_propose_classify.py:688`, `.oss-scanner/threat_model.md:609`). |

**Legacy-store refusal.** I used the synthetic version-1 store fixture and invoked `propose` separately with bad rules, a bad normaliser profile, and an incomplete `[knn]` table. All three returned exit 2. The rules and profile cases committed the schema upgrade. The `[knn]` case kept schema version 1. The existing refusal test snapshots the store after a successful `propose`, so it misses the legacy migration (`tests/test_staging.py:791`, `tests/test_propose_classify.py:667`). The import placement delays the heavy modules until stdout is secured. The rules-file absence check implements the specified cold start. Neither creates a symptom-guard finding (`src/autobook/cli.py:482`, `src/autobook/pipeline/disposition.py:111`).

**Interim approval risk.** On a synthetic ledger I ran `propose` and `review-file` for an already-booked line with the same account, date and amount. It appeared as a `?` create suggestion. In a separate synthetic two-account transfer, opposite postings on the same day both appeared as `?` create suggestions. I marked both `a`, ran `decide`, and reran `propose`. Both rows retained `approved` status, and the owned ledger file was absent throughout (`.oss-scanner/threat_model.md:609`, `src/autobook/pipeline/review_file.py:756`).

**Prior art.** I queried merged history at the brief's base for all 13 affected paths and searched closed issues and unmerged pull requests by affected filename. The disposition history was the module skeleton and design documentation. Relevant merged work covers admission, rule staleness, and the separate correlator. The closed searches surfaced prior related work but no rejected implementation of this classification step. [Disposition history](https://github.com/Ralphovi/autobook/commits/57a9443feb308e7a5d73c5fc960ada214d25fade/src/autobook/pipeline/disposition.py), [staleness PR](https://github.com/Ralphovi/autobook/pull/251), [transfer pairing PR](https://github.com/Ralphovi/autobook/pull/312), [transfer screen PR](https://github.com/Ralphovi/autobook/pull/314).

**Gate environment.** The disposable target matched the brief's base and the patch was restored after the red run. Local docs checks and spelling passed. Host collection found 3,565 tests with the optional Fava module skipped. The local full suite had 3,432 passes and 118 Paperless failures or setup errors, all with loopback `PermissionError` (`tests/test_paperless.py:73`, `tests/test_paperless.py:781`). Docker access was also denied. The available Ruff 0.17.7 reported diagnostics on unchanged lines, and the frozen gate used 0.14.2. For the pinned CI sessions and Docker collection I used the frozen logs, which show 3,553 CI tests passed and 3,565 tests collected in the rebuilt image (`gate-logs/C4-ci.log:127`, `gate-logs/C4-ci.log:157`, `gate-logs/C4-testenv-collect.log:10`, `gate-logs/C4-testenv-collect.log:41`). The brief names no new external dependency (`brief.md:33`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — propose-classifies-pending-rows (issue 319)

**Verdict: I could not refute the fix's behaviour.** I found no input that makes the
production code wrong against the brief. What does not hold up is the strength of part of
the evidence: several behaviours the brief names can be removed from the production code
and the new test module stays green.

## How it was checked

- I re-ran C4 on scratch copies in a fresh virtualenv (beancount 3.2.3, scikit-learn
  1.10.0). With the fix: 109 passed. With `src/` reverted: 33 failed, 76 passed. This
  matches `gate-logs/C4-verify.log`.
- The red is genuine. The tests call `cli.main` and read staging with plain SQL. The kNN
  cases go red on the exit code (`unknown key knn`), as the brief says they will.
- I then broke the production code one line at a time and re-ran
  `tests/test_propose_classify.py` (33 tests). The findings below are breakages that still
  gave 33 passed.

## Findings

- NEEDS-HUMAN [impl] — `src/autobook/staging.py:1263`: the brief's invariant ("any change of
  a row's disposition, reason or proposal raises its `revision`") is tested for a changed
  account, but not for a changed split. With the `proposed_splits` comparison disabled in
  `classify_row`, all 33 tests pass. With the `method` and `rule_id` comparisons disabled,
  they also pass. Concrete case: `bundle`'s fixed part goes from 1250 to 1300 cents between
  two runs. Without that comparison, a review showing the old split could still approve the
  new one. The shipped code is right (I probed it: the revision rises by 1).
  `tests/test_propose_classify.py:421` only checks that an unchanged split keeps its
  revision. Add a changed-split case, ideally through `decide` with exit 3, and a case where
  only the deciding rule's ID changes.
- NEEDS-HUMAN [impl] — `src/autobook/staging.py:859`: the brief requires the currencies of an
  account to include the **declared and balance** currencies of admitted statements, not
  only line currencies. With both `statements` arms of the `held_currencies` union deleted,
  all 33 tests pass, because `tests/test_propose_classify.py:537` stages a USD statement
  that has a USD line. Concrete case: an admitted USD statement with no lines, then the list
  narrowed to EUR. The shipped code holds both the source's own rows and a row booked into
  it (probed). Add that case.
- NEEDS-HUMAN [impl] — `src/autobook/pipeline/disposition.py:202`: three parts of the holds
  are untested, and each can be broken with all 33 tests passing:
  (a) hold 1 before hold 2, for a removed source that also has two currencies;
  (b) hold 1 for a row that has no proposal yet, such as one staged by an older `propose`
  whose source has since left the configuration;
  (c) hold 4 at `disposition.py:255`, for a target source known only from staging.
  The shipped code is right in all three (probed).
- NEEDS-HUMAN [impl] — `src/autobook/pipeline/disposition.py:236`: `confidence` must be the
  vote share, but replacing `knn.share` with `knn.margin` passes all 33 tests. The only
  assertion on its value, `tests/test_propose_classify.py:353`, uses a history with one
  destination per memo, where both are 1.0. Likewise, a fixed `as_of` at
  `disposition.py:196` in place of the row's own post date passes. A history with two
  destinations for one token, one of them dated after the line, would cover both.

## Notes, no action asked

- `tests/test_staging.py:867` and the `disposition = NULL` update in
  `test_out_of_scope_rows_are_in_neither_the_queue_nor_the_counts` are edits the brief does
  not list (it names only `tests/test_skeleton.py`). Both follow from `propose` now
  classifying rows, and neither hides a regression that I can see.
- Two more breakages survive, and I do not count them as gaps: not passing the stale-rule set
  (it only affects `pre_markable`, which no column holds) and leaving the constant half-life
  out of the version digest.
- The brief's own sign-off item stands: until the next child lands, a line already in the
  ledger, or both sides of a transfer, can be proposed as `create`. Chapter 5 and the threat
  model say so. The PR body is not drafted yet (T4 is deferred), so it still has to.

## Attempted and not refuted

- Zero-amount lines, a memo of non-Latin whitespace and text, and re-runs over them: no
  crash, and the second run changes no column.
- Importing `disposition` at the top of `cli.py`: the closed-standard-error test catches it.
- Leaving the corrected rows out of the index: the test for criterion 3 catches it.
- Money: amounts stay integer cents, and the source posting is left out of
  `proposed_splits`.
- Boundary and privacy: `disposition.py` does not import `beancount`, a normaliser error's
  text is not passed on, and queue reasons are fixed text or rule IDs.

<!-- pdca:leaf-complete -->

### Advisory — security-review

Attacker-reachable inputs this diff touches: **the raw memo, amount, currency and date of every staged OFX line** (payee or bank controlled). They now reach the normaliser, the rule engine and the kNN index on each `propose`. Local, user-controlled inputs also touched: `rules.toml`, the normaliser profiles, the `[knn]` table, ledger narrations (as the corpus), and earlier review corrections (as index rows).

## Findings

- NEEDS-HUMAN [human] — **High on the threat model's scale (a transfer from both statements, a row booked twice), latent until the writer (#38) exists.** `src/autobook/pipeline/disposition.py:200` (engine called with no search or pairing) and `src/autobook/pipeline/disposition.py:163` (index input). No attacker is needed; ordinary statement lines do it. The brief already asks for sign-off on this gap, and the patch's threat model documents it. Two facts for that decision:
  - **Confirmed through the CLI.** `TO SAVINGS -20.00` on Checking and `FROM CHECKING 20.00` on Savings, each with a rule naming the other account, both got `create`. So did `ALPHA BAKERY -4.00`, already in the ledger on that date. One review marking all three `a` with nothing typed over recorded all three as `approved`. `propose` never revisits approved rows, so the next child's pairing and screen will not correct them unless it, or the writer, checks them again.
  - **kNN also learns transfers, which the brief and the documents do not mention.** The `corpus` contract leaves out transfers between configured sources, but `decide.corrected_rows` does not. With `[knn]` set, three `UMBUCHUNG TAGESGELD` lines approved to `Assets:Savings` made the next such line a `create` to `Assets:Savings` with `method = knn`. Decide whether to accept this until pairing lands, or to leave corrected rows whose destination is a source account out of the index.

- NEEDS-HUMAN [impl] — **Low (inaccurate security documentation; no wrong booking).** `.oss-scanner/threat_model.md:597` says a change of "anything a review shows of the proposal" raises `revision`, and the docstring at `src/autobook/staging.py:1251` says the compared columns "are what a review shows". Both are untrue for `confidence`, which the review prints (`src/autobook/pipeline/review_file.py:766`). Confirmed: with `min_margin = 0.1`, a review showed `# knn: Expenses:Food 1.00`. One more ledger entry for the same memo, booked to `Expenses:Fun`, moved the score to `.74` on the next `propose`. `revision` stayed 1, and `decide` accepted the old review with exit 0. The behaviour is what the brief asks for; only the claim is wrong. State the exception in both places, as ch.5 *Revisions* already does.

## Checked, no finding

- **Approval binding:** `classify_row` compares all six bound columns with `IS NOT`, NULL included, in one UPDATE. It touches no decision column. The tests cover a stale review of a changed target and of a first proposal.
- **Hostile memos:** embedded newline, bidi override, U+2028, `#`, blank, `İ`, repeated `ß` and a creditor-ID-like string. `propose` and `review-file` both exited 0, and no queue reason contained memo text. Queue reasons are fixed text or engine codes with rule IDs.
- **Resource use:** 1 MB memos (random, digits, punctuation, repeated words, many words) took at most about 0.6 s with kNN on. 15,000 extra ledger entries with 27 lines took about 0.9 s. No disproportionate growth seen.
- **Money:** amounts stay integer cents. Splits sum to minus the line's amount in both directions, and zero or too-small lines queue as `split-mismatch`. The only new float is `confidence`, besides the thresholds.
- **Refusals:** the rules file is read once through the private-file check, and the same bytes are parsed and hashed. A refused profile is not quoted, and `[knn]` errors name the key only. These run before the ledger loads and before the transaction begins.
- **kNN gates:** both are still enforced by the index. NaN, booleans and out-of-range thresholds are refused.
- **Currency holds:** a held row keeps its proposed account and can still be approved with `a`, with the queue reason shown above it. That is an explicit user decision, and the FX-leg gate is #128, so it is not raised.
- **Boundary:** nothing goes to a model backend or the network, and `disposition.py` does not import `beancount`.

The probes ran the real CLI on synthetic data, in a scratch environment with Python 3.14, beancount 3.2.3 and scikit-learn 1.10.0. I did not re-run the project's own gates; their frozen logs show a pass.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C5 Causal adequacy — Make bad rules and normaliser inputs leave legacy staging intact. Both returned exit 2 after committing a schema upgrade from v1 to v5, violating the refusal contract (`src/autobook/cli.py:454`, `src/autobook/cli.py:487`, `src/autobook/staging.py:655`).
- [ ] T5 Judgment — Decide whether users may approve proposals before #232 lands and state that decision in the PR body. An already-booked line can be offered as a create, and both sides of a transfer can be approved and carry those approvals forward (`.oss-scanner/threat_model.md:609`, `src/autobook/staging.py:837`).
- [ ] Validation — fitness-to-purpose — Confirm that rule and kNN suggestions with explicit review are useful in the intended workflow, including abstentions and the extra checking needed for transfers during this slice (`tests/test_propose_classify.py:346`, `tests/test_propose_classify.py:688`, `.oss-scanner/threat_model.md:609`).
- [ ] `src/autobook/staging.py:1263`: the brief's invariant ("any change of a row's disposition, reason or proposal raises its `revision`") is tested for a changed account, but not for a changed split. With the `proposed_splits` comparison disabled in `classify_row`, all 33 tests pass. With the `method` and `rule_id` comparisons disabled, they also pass. Concrete case: `bundle`'s fixed part goes from 1250 to 1300 cents between two runs. Without that comparison, a review showing the old split could still approve the new one. The shipped code is right (I probed it: the revision rises by 1). `tests/test_propose_classify.py:421` only checks that an unchanged split keeps its revision. Add a changed-split case, ideally through `decide` with exit 3, and a case where only the deciding rule's ID changes.
- [ ] `src/autobook/staging.py:859`: the brief requires the currencies of an account to include the **declared and balance** currencies of admitted statements, not only line currencies. With both `statements` arms of the `held_currencies` union deleted, all 33 tests pass, because `tests/test_propose_classify.py:537` stages a USD statement that has a USD line. Concrete case: an admitted USD statement with no lines, then the list narrowed to EUR. The shipped code holds both the source's own rows and a row booked into it (probed). Add that case.
- [ ] `src/autobook/pipeline/disposition.py:202`: three parts of the holds are untested, and each can be broken with all 33 tests passing: (a) hold 1 before hold 2, for a removed source that also has two currencies; (b) hold 1 for a row that has no proposal yet, such as one staged by an older `propose` whose source has since left the configuration; (c) hold 4 at `disposition.py:255`, for a target source known only from staging. The shipped code is right in all three (probed).
- [ ] `src/autobook/pipeline/disposition.py:236`: `confidence` must be the vote share, but replacing `knn.share` with `knn.margin` passes all 33 tests. The only assertion on its value, `tests/test_propose_classify.py:353`, uses a history with one destination per memo, where both are 1.0. Likewise, a fixed `as_of` at `disposition.py:196` in place of the row's own post date passes. A history with two destinations for one token, one of them dated after the line, would cover both.
- [ ] **High on the threat model's scale (a transfer from both statements, a row booked twice), latent until the writer (#38) exists.** `src/autobook/pipeline/disposition.py:200` (engine called with no search or pairing) and `src/autobook/pipeline/disposition.py:163` (index input). No attacker is needed; ordinary statement lines do it. The brief already asks for sign-off on this gap, and the patch's threat model documents it. Two facts for that decision:
- [ ] **Low (inaccurate security documentation; no wrong booking).** `.oss-scanner/threat_model.md:597` says a change of "anything a review shows of the proposal" raises `revision`, and the docstring at `src/autobook/staging.py:1251` says the compared columns "are what a review shows". Both are untrue for `confidence`, which the review prints (`src/autobook/pipeline/review_file.py:766`). Confirmed: with `min_margin = 0.1`, a review showed `# knn: Expenses:Food 1.00`. One more ledger entry for the same memo, booked to `Expenses:Fun`, moved the score to `.74` on the next `propose`. `revision` stayed 1, and `decide` accepted the old review with exit 0. The behaviour is what the brief asks for; only the claim is wrong. State the exception in both places, as ch.5 *Revisions* already does.

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass; passed: C4-ci (./engine/nox.sh gate), C4-verify (./engine/scripts/run-verify.sh), C4-testenv-collect (./engine/scripts/check-testenv-collect.sh).
- Unproven / needs manual run: T4-contribution (deferred); and anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: iterated-to-Do
- Iteration delta (if iterating): Auto-iterate (round 1): rebuilding for the implementation-level findings — C5 Causal adequacy — Make bad rules and normaliser inputs leave legacy staging intact. Both returned exit 2 after committing a schema upgrade from v1 to v5, violating the refusal contract (`src/autobook/cli.py:454`, `src/autobook/cli.py:487`, `src/autobook/staging.py:655`).; `src/autobook/staging.py:1263`: the brief's invariant ("any change of a row's disposition, reason or proposal raises its `revision`") is tested for a changed account, but not for a changed split. With the `proposed_splits` comparison disabled in `classify_row`, all 33 tests pass. With the `method` and `rule_id` comparisons disabled, they also pass. Concrete case: `bundle`'s fixed part goes from 1250 to 1300 cents between two runs. Without that comparison, a review showing the old split could still approve the new one. The shipped code is right (I probed it: the revision rises by 1). `tests/test_propose_classify.py:421` only checks that an unchanged split keeps its revision. Add a changed-split case, ideally through `decide` with exit 3, and a case where only the deciding rule's ID changes.; `src/autobook/staging.py:859`: the brief requires the currencies of an account to include the **declared and balance** currencies of admitted statements, not only line currencies. With both `statements` arms of the `held_currencies` union deleted, all 33 tests pass, because `tests/test_propose_classify.py:537` stages a USD statement that has a USD line. Concrete case: an admitted USD statement with no lines, then the list narrowed to EUR. The shipped code holds both the source's own rows and a row booked into it (probed). Add that case.; `src/autobook/pipeline/disposition.py:202`: three parts of the holds are untested, and each can be broken with all 33 tests passing: (a) hold 1 before hold 2, for a removed source that also has two currencies; (b) hold 1 for a row that has no proposal yet, such as one staged by an older `propose` whose source has since left the configuration; (c) hold 4 at `disposition.py:255`, for a target source known only from staging. The shipped code is right in all three (probed).; `src/autobook/pipeline/disposition.py:236`: `confidence` must be the vote share, but replacing `knn.share` with `knn.margin` passes all 33 tests. The only assertion on its value, `tests/test_propose_classify.py:353`, uses a history with one destination per memo, where both are 1.0. Likewise, a fixed `as_of` at `disposition.py:196` in place of the row's own post date passes. A history with two destinations for one token, one of them dated after the line, would cover both.; **Low (inaccurate security documentation; no wrong booking).** `.oss-scanner/threat_model.md:597` says a change of "anything a review shows of the proposal" raises `revision`, and the docstring at `src/autobook/staging.py:1251` says the compared columns "are what a review shows". Both are untrue for `confidence`, which the review prints (`src/autobook/pipeline/review_file.py:766`). Confirmed: with `min_margin = 0.1`, a review showed `# knn: Expenses:Food 1.00`. One more ledger entry for the same memo, booked to `Expenses:Fun`, moved the score to `.74` on the next `propose`. `revision` stayed 1, and `decide` accepted the old review with exit 0. The behaviour is what the brief asks for; only the claim is wrong. State the exception in both places, as ch.5 *Revisions* already does.. Deferred, not addressed here: 2 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-26

## 10. Act candidates (hints for the next Act review)
- (empty is the common case)
