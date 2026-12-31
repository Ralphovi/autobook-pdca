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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (64 of 140 failed), green with it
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

Review of #319, which makes `autobook propose` classify pending statement rows for review after admission, using rules and optional kNN.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines observable staging, review, and refusal outcomes and limits this change to proposal classification before the matching work (`brief.md:9`, `brief.md:32`, `docs/design/architecture/05-building-block-view.md:1479`). |
| C2 Reproduction (red pre-fix) | PASS | With the production patch stashed, the rule-matched OFX line was admitted but had NULL method and rule ID. The test reached its assertion and the bundle had 64 failures across 140 cases (`tests/test_propose_classify.py:337`, `gate-logs/C4-verify.log:27`). |
| C3 Change | PASS | Pending rows receive proposals on the same ledger load and in the same transaction as admission. The row selection preserves decided rows and user-chosen or rebound matches (`src/autobook/cli.py:502`, `src/autobook/staging.py:829`). |
| C4 Verification (red→green) | PASS | The independent stash/pop run went from 64 failures to 140 passing tests. The frozen CI and container logs show 3,584 passing tests and 3,596 collected tests, respectively (`gate-logs/C4-verify.log:13`, `gate-logs/C4-ci.log:128`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | PASS | The patch restores the missing classification step and binds approvals to proposal changes. Old reviews of a changed split, rule ID, queue reason or first proposal are refused without staging changes (`src/autobook/cli.py:506`, `src/autobook/staging.py:1245`, `tests/test_propose_classify.py:498`). |
| T1 Structure | PASS | Classification can be called for a selected set of rows without writing, which lets the later matching step order its work around the existing classifier and transactional staging write (`src/autobook/pipeline/disposition.py:138`, `src/autobook/cli.py:509`). |
| T2 Shape | PASS | The threat model matches the staging write boundary and the confidence-only revision exception. The import boundary, exact-cent split, and currency-hold checks passed (`.oss-scanner/threat_model.md:593`, `tests/test_propose_classify.py:345`, `tests/test_propose_classify.py:653`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | A refused rules file, profile or threshold leaves a missing or legacy store untouched. With stderr closed, the subprocess emitted the complete admission report and redirected ledger plugin output to `/dev/null` (`src/autobook/cli.py:455`, `tests/test_propose_classify.py:847`, `tests/test_propose_classify.py:919`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The required `contribcheck` audit runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm prior art by affected file path against merged history and closed or rejected work — the target contains one base snapshot and the brief records a caller/stub check and a no-open-PR check, leaving earlier implementations or rejections unverified (`brief.md:41`, `src/autobook/pipeline/disposition.py:138`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether to accept the interim approval behavior and state it in the PR body — I reproduced `create` proposals for an already-booked line and both sides of one transfer, each marked `?`. After marking all three `a`, `decide` exited 0 and all stayed approved after another `propose`. The ledger stayed byte-identical (`brief.md:90`, `.oss-scanner/threat_model.md:612`). |

### Verification evidence

- The independent bundle used Python 3.13 and the cached Beancount and scikit-learn distributions. The patch was restored and passed the reverse-applicability check. Documentation and link checks, spelling, all 19 import-boundary tests, and all 52 licence-checker tests passed locally.
- The broader local run had 3,463 passes. All 118 unsuccessful cases were in the Paperless suite, where the sandbox refused socket creation, and the optional Fava module was skipped because Fava was absent (`reproduction-suite.log:4299`, `reproduction-suite.log:4422`, `tests/test_paperless.py:238`, `tests/ledger/test_fava.py:43`). The frozen CI run passed the broader suite, lint, formatting, strict typing and the installed-distribution licence scan (`gate-logs/C4-ci.log:128`, `gate-logs/C4-ci.log:139`, `gate-logs/C4-ci.log:158`).
- Local collection found 3,596 tests. Docker access was denied locally. The frozen test-environment gate built the book image and collected 3,596 tests inside it (`gate-logs/C4-testenv-collect.log:10`, `gate-logs/C4-testenv-collect.log:41`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: propose-classifies-pending-rows (round 2)

**I could not refute the fix: no input I tried made the shipped code do the wrong thing.** The evidence has three gaps. In each, I broke the code on purpose in a scratch copy and the full suite still passed (3153 tests, Python 3.14).

## Findings

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/disposition.py:181`: no test classifies an incoming line. Every classified line in `tests/test_propose_classify.py` has a negative amount. With `sign` fixed to `"out"`, all 3153 tests pass. With that change, a +30.00 `BUNDLE COVER` line gets splits that sum to +3000 instead of -3000, which breaks success criterion 1 ("summing to minus the line's amount"). A rule with `sign = "out"` also books a +5.00 refund, and kNN books a +4.00 line from the history of outgoing payments. The shipped code is right in all three cases (probed). Add an incoming line decided by a split rule, and one that a `sign = "out"` rule must not decide.
- NEEDS-HUMAN [impl] — `src/autobook/staging.py:860`: no test checks that only **admitted** statements add a currency, as the brief's hold 2 requires. With `status = 'admitted'` removed from the `statement_currency` query, all 3153 tests pass. Concrete case: a USD statement for the EUR account `Assets:Checking` is rejected ("currency not declared by the ledger account") and recorded with `statement_currency = USD`. With the filter removed, the EUR line `GROCER ONE` is then queued as "the source account has more than one currency". One wrong file would hold every pending row of that account. The shipped code gives `create` (probed). Add that case. The `balance_currency` query at `src/autobook/staging.py:862` has the same filter; I did not test it separately.
- NEEDS-HUMAN [impl] — `src/autobook/config.py:195`: the `[knn]` limits and the version digest are only partly tested. Each of these changes alone passes all 3153 tests: (a) accepting a negative `max_distance`; (b) refusing `min_margin = 1` at `src/autobook/config.py:197`, although it is allowed and is the documented placeholder; (c) leaving `min_margin` out of the `classifier_version` digest at `src/autobook/pipeline/disposition.py:129`, although criterion 4 says the version differs after a threshold changes. `tests/test_propose_classify.py:462` changes `max_distance` only. The shipped code is right by reading. Add a negative distance to the faulty inputs, one accepted run with `0.0` and `1.0`, and a changed `min_margin`.

## Attempted, could not refute

- **Red to green.** Reproduced: 140 passed with the fix, and 64 failed / 76 passed with `src/` reverted, the same counts as `gate-logs/C4-verify.log`. The tests run the real `cli.main` and read staging with plain SQL.
- **Round 1 findings.** The tests now cover a refused input leaving an older store byte-identical, a changed split, a changed rule ID, declared and balance currencies, the order of the holds, a target known only from staging, and vote share against margin. Replacing the share with the margin now fails a test. The `confidence` exception is stated at `src/autobook/staging.py:1251` and in the threat model.
- **Revision comparison** (`src/autobook/staging.py:1264`). Disabling the `disposition` or the `method` comparison still passes the bundle and staging tests. I do not count this as a gap: with what the engine produces today, neither changes without another compared column changing too.
- **Closed standard error** (`tests/test_propose_classify.py:919`). The guard is real on Python 3.14, the gate's version: importing `disposition` at the top of `cli.py` makes it fail. On Python 3.13 with the same change it passes, because no library is left open at descriptor 2 there. A green run on 3.13 therefore does not show that this guard holds.
- **Unusual memos with kNN on.** Digits only, punctuation only, non-ASCII, an empty narration in the history and a 0.00 line all exit 0.
- **A removed source.** Two runs with changed rules kept the old proposal, and the row's revision rose once only. A row with no proposal got its first one and stayed queued.

## Observations, no action asked

- `src/autobook/pipeline/disposition.py:220` puts every disagreeing rule ID in `queue_reason`, with no limit. With 100 matching rules whose IDs are about 200 characters long, `review-file` refuses the whole queue (exit 2, the line is over 8192 bytes). This is far from a realistic rules file.
- `tests/test_staging.py:865` and `tests/test_staging.py:895` were changed, although the brief lists only `tests/test_skeleton.py` under "Tests also changed". Both edits follow from the required behaviour (a first classification raises the revision, and `propose` now sets a disposition). They do not hide a regression.

<!-- pdca:leaf-complete -->

### Advisory — security-review

**Attacker-reachable inputs this diff touches:** the raw memo of every pending OFX line (threat model, *Where untrusted input enters*, item 1; written by any counterparty). `propose` now runs it through the normaliser, the creditor-ID reader, the rule engine and the kNN index. The memos in the ledger's corpus and in corrected staging rows reach the index too. The rules file, the profiles and `[knn]` are the user's own configuration, so trusted.

## Findings

No security finding.

## What was checked

I ran the patched source at `$PDCA_TARGET` with synthetic data. The probes were throwaway tests and are not part of the patch.

- **Memo text forging or leaking into the review.** The only new free text staged for the review is `queue_reason`: fixed strings, or an engine code with rule IDs (`src/autobook/pipeline/disposition.py:220`, `:241`). I admitted 13 hostile memos: one with a newline and a fake review row, a bidi override, U+2028, an emoji, blank and digits-only memos, and an instruction to a model. `propose` exited 0, and `review-file` showed one `?` row per line with no memo text in it.
- **Hang or resource exhaustion from a memo.** I timed the three shipped profiles and the creditor-ID reader on 21 repeated-unit memos of 20,000 and 80,000 characters, and `default` on 7 more long runs. All took 16 ms or less, growing about linearly. A re-run of `propose` over a statement with a 1 MB memo, against 5,000 booked entries with `[knn]` set, took 0.69 s. Rule patterns keep their existing step bound (`src/autobook/pipeline/rule_pattern.py:220`).
- **A stale review approving a changed proposal.** `classify_row` compares all six bound columns, NULL included, and only ever raises `revision` (`src/autobook/staging.py:1245`). I marked a row `a`, removed its source, ran `propose`, then restored the source so the proposal was identical again. `decide` refused the old review with exit 3 both times. A changed `confidence` alone does not raise it; the brief asks for that and the threat model now says so.
- **Approval bypass.** Classification writes no decision column, skips rows that are not pending and `chosen` or `rebound` matches (`src/autobook/staging.py:829`), and nothing here writes to the ledger. Nothing sets the `batch`, `fx_leg`, `auto` or `unambiguous` gate, so no row can be pre-marked, ambiguity-flagged merchants included.
- **Held rows.** A row queued by a hold keeps its proposed account, and a plain `a` approves it (tried: a EUR line into a GBP source, exit 0). This is not a finding: the review shows the account and the hold's reason, the brief asks for the proposal to be kept, and the approval is the user's.
- **kNN gates and accounts.** An account is used only if both gates passed. It is then checked against the live tree, the open dates, the currency and the source account (`src/autobook/pipeline/rules.py:641`). The index takes only `observed` and `corrected` rows.
- **Money.** Amounts stay integer cents. In a split of an incoming 20.00 the destination postings summed exactly to minus the line's amount, and a 0.00 line under the split rule was queued. The only float stored is `confidence`.
- **Privacy of errors.** A refused profile is replaced by fixed text, and a refused rules file is told in the engine's own words, which quote no pattern, account or amount. No model backend or network is involved.
- **Refusal and crash.** The rules file, profiles and `[knn]` are read before the store is opened, so a refusal neither creates nor upgrades it. Admission and classification share one transaction, so a crash leaves neither.
- **Tests.** `tests/test_propose_classify.py` and `tests/test_import_boundary.py` pass here (83 tests). The new module covers the security-relevant cases: stale reviews of a changed account, split, rule ID, reason and first proposal; refusals that leave the store as it was; and error text that quotes no row data. It has no hostile-memo case. I do not raise that as a finding, since no memo text reaches the new output.

## Already with the human

Until #232 lands, a line the ledger already holds, or either side of a transfer, can be proposed as `create`, and a row approved meanwhile stays approved. The brief already puts this to sign-off and `.oss-scanner/threat_model.md` states it under *Classification cascade*. Nothing writes to a ledger yet (#38), so I do not raise it again.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] T5 Judgment — Confirm prior art by affected file path against merged history and closed or rejected work — the target contains one base snapshot and the brief records a caller/stub check and a no-open-PR check, leaving earlier implementations or rejections unverified (`brief.md:41`, `src/autobook/pipeline/disposition.py:138`).
- [ ] Validation — fitness-to-purpose — Decide whether to accept the interim approval behavior and state it in the PR body — I reproduced `create` proposals for an already-booked line and both sides of one transfer, each marked `?`. After marking all three `a`, `decide` exited 0 and all stayed approved after another `propose`. The ledger stayed byte-identical (`brief.md:90`, `.oss-scanner/threat_model.md:612`).
- [ ] `src/autobook/pipeline/disposition.py:181`: no test classifies an incoming line. Every classified line in `tests/test_propose_classify.py` has a negative amount. With `sign` fixed to `"out"`, all 3153 tests pass. With that change, a +30.00 `BUNDLE COVER` line gets splits that sum to +3000 instead of -3000, which breaks success criterion 1 ("summing to minus the line's amount"). A rule with `sign = "out"` also books a +5.00 refund, and kNN books a +4.00 line from the history of outgoing payments. The shipped code is right in all three cases (probed). Add an incoming line decided by a split rule, and one that a `sign = "out"` rule must not decide.
- [ ] `src/autobook/staging.py:860`: no test checks that only **admitted** statements add a currency, as the brief's hold 2 requires. With `status = 'admitted'` removed from the `statement_currency` query, all 3153 tests pass. Concrete case: a USD statement for the EUR account `Assets:Checking` is rejected ("currency not declared by the ledger account") and recorded with `statement_currency = USD`. With the filter removed, the EUR line `GROCER ONE` is then queued as "the source account has more than one currency". One wrong file would hold every pending row of that account. The shipped code gives `create` (probed). Add that case. The `balance_currency` query at `src/autobook/staging.py:862` has the same filter; I did not test it separately.
- [ ] `src/autobook/config.py:195`: the `[knn]` limits and the version digest are only partly tested. Each of these changes alone passes all 3153 tests: (a) accepting a negative `max_distance`; (b) refusing `min_margin = 1` at `src/autobook/config.py:197`, although it is allowed and is the documented placeholder; (c) leaving `min_margin` out of the `classifier_version` digest at `src/autobook/pipeline/disposition.py:129`, although criterion 4 says the version differs after a threshold changes. `tests/test_propose_classify.py:462` changes `max_distance` only. The shipped code is right by reading. Add a negative distance to the faulty inputs, one accepted run with `0.0` and `1.0`, and a changed `min_margin`.
- [ ] T5 Judgment — Decide whether users may approve proposals before #232 lands and state that decision in the PR body. An already-booked line can be offered as a create, and both sides of a transfer can be approved and carry those approvals forward (`.oss-scanner/threat_model.md:609`, `src/autobook/staging.py:837`).
- [ ] **High on the threat model's scale (a transfer from both statements, a row booked twice), latent until the writer (#38) exists.** `src/autobook/pipeline/disposition.py:200` (engine called with no search or pairing) and `src/autobook/pipeline/disposition.py:163` (index input). No attacker is needed; ordinary statement lines do it. The brief already asks for sign-off on this gap, and the patch's threat model documents it. Two facts for that decision:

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
- Iteration delta (if iterating): Auto-iterate (round 2): rebuilding for the implementation-level findings — `src/autobook/pipeline/disposition.py:181`: no test classifies an incoming line. Every classified line in `tests/test_propose_classify.py` has a negative amount. With `sign` fixed to `"out"`, all 3153 tests pass. With that change, a +30.00 `BUNDLE COVER` line gets splits that sum to +3000 instead of -3000, which breaks success criterion 1 ("summing to minus the line's amount"). A rule with `sign = "out"` also books a +5.00 refund, and kNN books a +4.00 line from the history of outgoing payments. The shipped code is right in all three cases (probed). Add an incoming line decided by a split rule, and one that a `sign = "out"` rule must not decide.; `src/autobook/staging.py:860`: no test checks that only **admitted** statements add a currency, as the brief's hold 2 requires. With `status = 'admitted'` removed from the `statement_currency` query, all 3153 tests pass. Concrete case: a USD statement for the EUR account `Assets:Checking` is rejected ("currency not declared by the ledger account") and recorded with `statement_currency = USD`. With the filter removed, the EUR line `GROCER ONE` is then queued as "the source account has more than one currency". One wrong file would hold every pending row of that account. The shipped code gives `create` (probed). Add that case. The `balance_currency` query at `src/autobook/staging.py:862` has the same filter; I did not test it separately.; `src/autobook/config.py:195`: the `[knn]` limits and the version digest are only partly tested. Each of these changes alone passes all 3153 tests: (a) accepting a negative `max_distance`; (b) refusing `min_margin = 1` at `src/autobook/config.py:197`, although it is allowed and is the documented placeholder; (c) leaving `min_margin` out of the `classifier_version` digest at `src/autobook/pipeline/disposition.py:129`, although criterion 4 says the version differs after a threshold changes. `tests/test_propose_classify.py:462` changes `max_distance` only. The shipped code is right by reading. Add a negative distance to the faulty inputs, one accepted run with `0.0` and `1.0`, and a changed `min_margin`.. Deferred, not addressed here: 1 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-26

## 10. Act candidates (hints for the next Act review)
- (empty is the common case)
