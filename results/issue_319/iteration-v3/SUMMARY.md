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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (81 of 157 failed), green with it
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

`autobook propose` should classify pending OFX rows after admission using rules and optional kNN, and invalidate reviews when a proposal changes.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines the behavior an operator can check in staging and in the saved review, including the boundary of this rollout (`brief.md:9`, `brief.md:27`, `brief.md:32`). |
| C2 Reproduction (red pre-fix) | PASS | With the fix stashed, statement admission succeeded and the matching row still had no method or rule ID. The bundle ran and 81 of 157 tests failed (`tests/test_propose_classify.py:346`, `gate-logs/C4-verify.log:2087`). |
| C3 Change | PASS | Repeat runs refresh eligible pending rows, keep decisions and chosen or rebound matches intact, and refuse invalid inputs before opening or upgrading staging (`src/autobook/cli.py:461`, `src/autobook/staging.py:829`, `tests/test_propose_classify.py:687`, `tests/test_propose_classify.py:996`). |
| C4 Verification (red→green) | PASS | All 157 bundle tests passed after restoring the patch. Frozen CI reports 3,601 tests passed and the container log records 3,613 collected (`gate-logs/C4-verify.log:14`, `gate-logs/C4-ci.log:128`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | PASS | Refreshing a row now invalidates an approval of the old account, split, rule ID, queue reason or first proposal. Each refusal left staging intact in the rerun (`tests/test_propose_classify.py:649`, `tests/test_propose_classify.py:671`). |
| T1 Structure | PASS | Admission and classification share one ledger load and transaction. The classifier uses ledger contracts, and the staging write stays at the caller boundary (`src/autobook/cli.py:502`, `src/autobook/pipeline/disposition.py:138`). |
| T2 Shape | PASS | The threat model covers staging and revision rules, including the confidence exception. The import boundary and redacted patch scan passed (`.oss-scanner/threat_model.md:593`, `gate-logs/T2-threat-model.log:10`, `tests/test_import_boundary.py:33`). |
| T3 Runtime | PASS | A simulated failure on the second classification write rolled back the first write and the new admission. With stderr closed, the CLI still emitted the complete report on stdout (`src/autobook/staging.py:702`, `tests/test_propose_classify.py:1068`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution gate runs the substantive audit at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Decide whether to ship before #232 supplies matching and transfer screening. I confirmed that an already-booked line and both transfer legs could be approved and stayed approved after rerunning `propose`. Confirm merged and closed or rejected prior art by affected path, since the bundle has only the base snapshot (`.oss-scanner/threat_model.md:612`, `brief.md:41`, `brief.md:90`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether the suggested accounts, visible holds and stale-review refusals fit the operator’s attended review workflow. The CLI rerun verified those behaviors on synthetic statements and a synthetic ledger (`tests/test_propose_classify.py:649`, `tests/test_propose_classify.py:1024`). |

I stashed the production changes while keeping the tests in place and reran the three bundle modules with Python 3.13 and the cached Beancount and scikit-learn distributions. The red assertion at `tests/test_propose_classify.py:346` compared `(None, None)` with `("rule", "grocer")`. The patch was restored and matched the supplied diff. The docs validators, import-boundary tests, licence checker tests, spelling check, and Ruff 0.15.0 on changed Python files passed. Frozen CI records Ruff 0.14.2, mypy, and the installed dependency licence check (`gate-logs/C4-ci.log:13`, `gate-logs/C4-ci.log:26`, `gate-logs/C4-ci.log:138`). Docker access was denied in the review sandbox. The frozen container log records the image build and collection (`gate-logs/C4-testenv-collect.log:10`).

The synthetic handover produced three `create` proposals, all displayed as `?`. Saving `a` on them and running `decide` succeeded, and a repeat `propose` kept them approved with the ledger byte-identical. The brief calls for this interim risk to be stated in the PR body (`brief.md:90`).

I checked local history for all 13 affected paths. The target contains one synthetic base commit and no remotes. The brief records a caller search and an open-PR check. The artifacts provide no merged-history or closed/rejected search by file path (`brief.md:41`).

The broader local suite passed 3,480 tests. The sandbox denied loopback binds on all 118 unsuccessful Paperless cases, and Fava was unavailable locally. Frozen CI exercised both modules successfully (`tests/test_paperless.py:237`, `tests/test_paperless.py:789`, `tests/ledger/test_fava.py:43`, `gate-logs/C4-ci.log:54`, `gate-logs/C4-ci.log:95`, `gate-logs/C4-ci.log:128`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: propose-classifies-pending-rows

**Result: the fix is not refuted. There is one low-severity regression in an edge case, and one gap in the tests.**
I ran everything on scratch copies of `$PDCA_TARGET`, with a fresh environment (Python 3.13, beancount 3.x, scikit-learn 1.10). `$PDCA_TARGET` was not changed.

## Findings

- NEEDS-HUMAN [impl] — **Low (regression, edge case).** `src/autobook/cli.py:466`: `propose` with standard output closed (`>&-`) now fails if a ledger plugin writes to descriptor 1 itself.
  - Case: a ledger whose plugin calls `os.write(1, …)`, run as `autobook propose … FILE >&-`. The base exits 0 and admits the statement. The patched code exits 2 with "the ledger has 1 load error(s) … Bad file descriptor", and nothing is recorded.
  - Cause (confirmed): `staging.open_store()` moved inside `_stdout_kept()` (`src/autobook/cli.py:457`). On entry descriptor 1 is still closed, so nothing is set aside. Opening the store then leaves a read-only `/dev/null` at descriptor 1, and the plugin's write fails. On the base the store was opened first, so that descriptor was pointed at standard error.
  - Without such a plugin, `>&-` behaves as on the base. `export >&-` with the same plugin still exits 0.
  - Possible fix: when descriptor 1 is closed, point it at `os.devnull` for writing before the store is opened. Keep the store opened after `load_inputs`, which iteration 1 asked for. Case 13 covers only `2>&-`.

- NEEDS-HUMAN [impl] — **Low (weak tests; the shipped code is right in all three).** Three clauses of the brief can each be broken with the whole suite still passing (3598 passed, 16 skipped, for each change alone):
  - `src/autobook/pipeline/disposition.py:255`, hold 4 for a **kNN** proposal. I limited this branch to `method == "rule"`. Case: three `KAPPA SEND` lines corrected in review to `Assets:Pound` (GBP), then a new EUR `KAPPA SEND` line. It became `create` into the GBP account; the shipped code queues it with "account has another currency". `tests/test_propose_classify.py:831` uses rules only.
  - `src/autobook/pipeline/disposition.py:237`, "`confidence` is NULL for a rule". I dropped the `result.method == "knn"` condition. Case: `[knn]` set, and a rule decides `ALPHA BAKERY`, which kNN also knows. The rule's row then got `confidence = 1.0`. The assertion at `tests/test_propose_classify.py:348` runs without `[knn]`, so it cannot see this.
  - `src/autobook/pipeline/disposition.py:209`, `normaliser_version` after a changed profile. I kept the first stored version for good. The shipped code does update it (`1-4a4ac827dc25` to `1-61c8eb955251`, revision unchanged), but no test changes a profile.

## Attempted to refute; could not

- **Red→green evidence.** Reproduced: 157 passed with the fix, and 81 failed / 76 passed with `src/` reverted, the same as `gate-logs/C4-verify.log`. The tests go through `cli.main` and read staging with plain SQL, so they exercise the production path.
- **The holds, by mutation.** The tests catch each of these changes: the multi-currency hold skipping trade lines, "several" and "other" currency mixed up, a subset instead of an exact currency match, a removed source classified again, line currencies left out, and the corpus left out of the index.
- **The balance-currency filter** (`src/autobook/staging.py:862`), which iteration 2 left untested. Removing its `status = 'admitted'` still passes the tests. In the rejected statement I tried (EUR, with a USD balance), `balance_currency` was stored as NULL, so the filter made no difference there. I do not ask for a test.
- **Other surviving changes that need no test.**
  - Comparing `disposition` or `method` for a revision (`src/autobook/staging.py:1245`) is redundant today, because another compared column changes with it.
  - `not_auto` (`src/autobook/pipeline/disposition.py:201`) has no effect that staging holds, as the brief says.
  - The half-life in the digest (`src/autobook/pipeline/disposition.py:130`) is a constant.
- **Inputs meant to crash the batch.** Memos that are only digits or punctuation, a 300-character memo, a 0.00 line, corrections of such rows fed back into the index, and a ledger with no history under `[knn]` all exit 0.
- **Refusals.** An unreadable rules directory, a file in place of the configuration directory, a 401-digit `min_margin`, a date as a threshold, and `knn = 3` all exit 2 without quoting the value.
- **A removed source.** Its rows keep their proposal when a rule changes, repeated runs do not raise the revision, and the rows are decided again once the source is back.

The brief already puts one point to the human at sign-off: until the next child lands, a line already in the ledger and both sides of a transfer can get `create`. I do not file it again.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory)

**Attacker-reachable inputs this diff touches:** OFX memo text, line amounts, line signs and currencies (threat model, *Where untrusted input enters*, item 1). `propose` now feeds them to the normaliser, the creditor-ID reader, the rule engine and the kNN index. The rules file, `config.toml` and the ledger are trusted input.

**Result: no finding, and no NEEDS-HUMAN item.**

## What I checked

I ran the shipped code with `beancount`, `scikit-learn` and `pytest` in a scratch environment. The new module passes there (81 passed). The probes below used synthetic data only.

- **A booking without approval.** The step writes only classification columns (`src/autobook/staging.py:1245`). It writes no decision column and nothing to the ledger. A row is pre-marked only if every gate is recorded as passed (`may_premark`, `src/autobook/pipeline/review_file.py`), and no gate result is staged, so every row stays `?`. The probe's review file showed only `?`.
- **A review that shows something other than what is approved.** A change to the disposition, reason, account, splits, method or rule ID raises `revision`, with NULLs compared by `IS NOT` (`src/autobook/staging.py:1265`). The tests refuse a stale review (exit 3) for a changed account, split, rule ID and queue reason, and for a row's first proposal. `confidence` is the documented exception.
- **A memo that forges a review row or crashes the run.** I ran 12 hostile memos through `propose` and `review-file`: an embedded newline with a fake row, a bidi override, U+2028, control-only and blank text, characters that change length in upper case, a known token repeated 2,000 times, and two `CRED+` tags. All exited 0, none added a row, and the double `CRED+` memo gave no creditor ID.
- **Money.** Splits stay in integer cents. Amounts at both ends of SQLite's 64-bit range split exactly. Lines of 0.00, 0.01 and exactly the fixed part queue as `split-mismatch` and never get a 0-cent posting. `confidence` is the only float, and it is not on a monetary path.
- **Resource exhaustion.** I ran 13 repeated-text shapes under each of the three package profiles, at 50,000 and 200,000 characters. The slowest run took 0.14 s, with no super-linear growth. A run that added 4,000 lines to about 1,000 pending ones, against 5,000 ledger entries, took about 1 s. User-written profiles are trusted and were not probed.
- **Accounts outside the live tree, or a kNN split.** Rule and kNN destinations go through the engine's check for open date, currency and source account (`src/autobook/pipeline/rules.py`, `_unusable`). Only rules produce splits. Both kNN gates are applied by the index, and the thresholds have no default.
- **Personal data in messages.** A queue reason is fixed text, or an engine code with rule IDs. A refused normaliser profile is not quoted (`src/autobook/pipeline/disposition.py`, `load_inputs`). A `[knn]` fault names the key and not the value.
- **A refusal that changes staging.** The rules file, profiles and thresholds are read before the store is opened. The tests cover an older store left byte-identical and a missing store not created.
- **Test coverage of the reachable path.** The module covers incoming lines, currency holds, rejected statements that must not add a currency, and stale reviews. The hostile-memo cases above are not in it. They exercise the normaliser and the review writer, which this patch does not change, so I do not count that as a finding.

## Note for later work (not a finding, unrated)

- `src/autobook/pipeline/disposition.py`, `_columns`: when kNN or a memo-pattern rule decides an ambiguity-flagged line, the engine returns `pre_markable = False`, but staging gets a plain `create` with no trace of the flag. The brief accepts that `pre_markable` has no column, and today every row is `?`, so nothing breaks. The documents mention this only for stale rules. The pre-marking work (#46) must recompute or store the flag. If it relies on `disposition` and `method` alone, it would pre-mark a flagged merchant, which the threat model rates Medium.

The missing ledger search, transfer pairing and screen are already stated in the brief and the threat model, so I do not raise them again.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] T5 Judgment — Decide whether to ship before #232 supplies matching and transfer screening. I confirmed that an already-booked line and both transfer legs could be approved and stayed approved after rerunning `propose`. Confirm merged and closed or rejected prior art by affected path, since the bundle has only the base snapshot (`.oss-scanner/threat_model.md:612`, `brief.md:41`, `brief.md:90`).
- [ ] Validation — fitness-to-purpose — Decide whether the suggested accounts, visible holds and stale-review refusals fit the operator’s attended review workflow. The CLI rerun verified those behaviors on synthetic statements and a synthetic ledger (`tests/test_propose_classify.py:649`, `tests/test_propose_classify.py:1024`).
- [ ] **Low (regression, edge case).** `src/autobook/cli.py:466`: `propose` with standard output closed (`>&-`) now fails if a ledger plugin writes to descriptor 1 itself.
- [ ] **Low (weak tests; the shipped code is right in all three).** Three clauses of the brief can each be broken with the whole suite still passing (3598 passed, 16 skipped, for each change alone):
- [ ] T5 Judgment — Decide whether users may approve proposals before #232 lands and state that decision in the PR body. An already-booked line can be offered as a create, and both sides of a transfer can be approved and carry those approvals forward (`.oss-scanner/threat_model.md:609`, `src/autobook/staging.py:837`).
- [ ] **High on the threat model's scale (a transfer from both statements, a row booked twice), latent until the writer (#38) exists.** `src/autobook/pipeline/disposition.py:200` (engine called with no search or pairing) and `src/autobook/pipeline/disposition.py:163` (index input). No attacker is needed; ordinary statement lines do it. The brief already asks for sign-off on this gap, and the patch's threat model documents it. Two facts for that decision:
- [ ] T5 Judgment — Confirm prior art by affected file path against merged history and closed or rejected work — the target contains one base snapshot and the brief records a caller/stub check and a no-open-PR check, leaving earlier implementations or rejections unverified (`brief.md:41`, `src/autobook/pipeline/disposition.py:138`).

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
- Iteration delta (if iterating): Auto-iterate (round 3): rebuilding for the implementation-level findings — **Low (regression, edge case).** `src/autobook/cli.py:466`: `propose` with standard output closed (`>&-`) now fails if a ledger plugin writes to descriptor 1 itself.; **Low (weak tests; the shipped code is right in all three).** Three clauses of the brief can each be broken with the whole suite still passing (3598 passed, 16 skipped, for each change alone):. Deferred, not addressed here: 1 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-26

## 10. Act candidates (hints for the next Act review)
- (empty is the common case)
