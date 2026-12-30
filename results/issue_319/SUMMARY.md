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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (140 of 215 failed), green with it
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

Review `autobook propose` classifying pending statement rows with rules and optional kNN, and rejecting approvals from stale saved reviews when a proposal changes.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines observable staging, refusal, and stale-review outcomes and bounds the change to classification before the matching work in #232 (`brief.md:9`, `brief.md:29`). |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, the rule test reached staging and found `(None, None)` for method and rule ID, reproducing the missing proposal (`tests/test_propose_classify.py:375`, `gate-logs/C4-verify.log:29`). |
| C3 Change | PASS | Eligible pending rows are classified against the same ledger load used for admission, with decided rows and human-selected matches protected (`src/autobook/cli.py:502`, `src/autobook/staging.py:829`, `tests/test_propose_classify.py:903`). |
| C4 Verification (red→green) | PASS | The independent run reproduced 140 failures of 215 before the fix and all 215 passing with the patch restored. Frozen CI and image collection both passed (`gate-logs/C4-verify.log:4400`, `gate-logs/C4-ci.log:159`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | PASS | The change fills the previously missing proposals, and end-to-end tests show that an older review cannot approve a changed account, split, rule ID, queue reason, or first proposal (`src/autobook/staging.py:1264`, `tests/test_propose_classify.py:818`, `tests/test_propose_classify.py:887`). |
| T1 Structure | PASS | The pipeline consumes the reader's contracts, and the staging write preserves decision columns, keeping classification within the existing ledger and approval boundaries (`src/autobook/pipeline/disposition.py:138`, `src/autobook/staging.py:1245`). |
| T2 Shape | PASS | The threat model records the approval fields, the confidence exception, and the input-refusal boundary. The local diff check confirmed the paths named by the gate (`.oss-scanner/threat_model.md:593`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | A forced staging write failure rolled admission back, invalid inputs left legacy stores untouched, and the closed-stderr subprocess produced the complete report (`tests/test_propose_classify.py:874`, `tests/test_propose_classify.py:1323`, `tests/test_propose_classify.py:1406`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The gate deferred the audit to its required rerun at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm prior art by affected file path before sign-off — the supplied target has one synthetic base commit, and the brief's no-open-PR note leaves merged and closed or rejected work unverified (`brief.md:41`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether to accept the interim approval workflow before #232 supplies ledger matching and transfer pairing — an already-booked line appeared as an open `create`, and its approval survived another `propose` run (`.oss-scanner/threat_model.md:612`). |

### Evidence and sign-off context

- The target matched the supplied patch and passed a reverse-apply check after stash restoration. Local Python 3.13 collection found 3,671 tests with the optional Fava module skipped. Docker socket access was denied locally. The frozen Docker-image log shows the image build and 3,671 tests collected (`gate-logs/C4-testenv-collect.log:10`, `gate-logs/C4-testenv-collect.log:41`).
- The broader local run passed 3,538 tests. The one failure and 117 setup errors were in Paperless tests denied loopback sockets. Two targeted controls reproduced both forms of denial on the base (`tests/test_paperless.py:116`, `tests/test_paperless.py:788`). Frozen CI passed 3,659 tests (`gate-logs/C4-ci.log:129`).
- Locally, the repository's docs, spelling, and licence checks passed. The locally available Ruff was newer than the CI pin and reported diagnostics on existing code. The pinned formatting and lint checks and the type check passed in frozen CI (`gate-logs/C4-ci.log:12`, `gate-logs/C4-ci.log:18`, `gate-logs/C4-ci.log:24`).
- I queried local Git history for all 13 affected paths. It returned only the synthetic base commit, with no configured remote. The artifact bundle carries no affected-path evidence for closed or rejected work.
- In a synthetic ledger I booked the same dated payment in advance, ran `propose`, saw `? Expenses:Food` in `review-file`, and marked it `a`. `decide` returned 0. Another `propose` after changing the rule target preserved the approved row, and the ledger bytes stayed identical. The publish description should disclose the interim risk for existing bookings and both sides of own-account transfers, as the brief requires (`brief.md:90`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: propose-classifies-pending-rows

**Result:** I could not refute the shipped code. One hold is under-tested: a wrong version of it passes the whole suite.

## Finding

- NEEDS-HUMAN [impl] — **Low (weak test; the shipped code is right).** `src/autobook/pipeline/disposition.py:258`: hold 4 must compare the target source's currencies with **the line's** currency. With `{row.currency}` replaced by the constant `{"EUR"}`, the whole suite still passes (3659 passed, 15 skipped). The tests of this hold (`tests/test_propose_classify.py:1087` and the kNN, two-source and staging-only cases around it) only book EUR lines. Concrete case, probed: `Assets:Pound` is opened with GBP and configured GBP, and `Assets:Savings` is configured EUR with an `open` that names no currency. A rule books a GBP line of `Assets:Pound` into `Assets:Savings`. The shipped code gives `queue`, "account has another currency"; the changed code gives `create`, so a GBP amount is proposed into a EUR account. The reverse also goes unnoticed: with `Assets:Savings` configured GBP, the shipped code gives `create` and the changed code queues the row. Add both cases.

## Evidence re-run

- I ran the proof in my own environment (Python 3.14, dependencies from PyPI). On the base (`src/` at HEAD, the patch's tests), 140 of the 215 tests in the three changed test modules fail, the same count as `gate-logs/C4-verify.log`. With the fix the full suite gives 3659 passed, 15 skipped (all shown are live paperless tests).
- The red is for the right reason. The failures I sampled are missing classifications (`None == 'grocer'`), inputs that are not refused (`0 == 2`), and the unknown `[knn]` key the brief predicted. None is an import or collection error. The tests go through `cli.main` or a subprocess and read staging with plain SQL.

## Attempted and not refuted

- **34 single mutations**, run against the classification, staging and admission tests. 29 are caught. They cover sign, split postings, hold order, vote share, version digest, transaction scope, rejected statements, the `chosen`/`rebound` filter, `not_auto`, and the import order for `2>&-`. Of the 5 that survive, one is the finding above. The other four are not defects:
  - Dropping the admitted-only filter for `balance_currency` (`src/autobook/staging.py:861`), which round 2 left untested, changes nothing reachable: `_record_rejection` (`src/autobook/pipeline/admission.py:469`) never records a balance currency for a rejected statement.
  - The order in which rows are read (`src/autobook/staging.py:829`) does not affect any result.
  - A missing rules file and one holding only `version = 1` could share a digest; both mean no rules.
  - For a removed source, whether a queued row with no proposal is classified again (`src/autobook/pipeline/disposition.py:176`) is not specified by the brief.
- **Edge inputs:** empty, blank and digits-only memos, a history with only a blank narration, a split whose fixed part equals or exceeds the amount, and a line of 0.00 are all queued without an error.
- **Configuration changes:** a removed source whose proposed account was also renamed in the ledger stays `queue` and keeps its proposal, as the brief asks. An approved row is unchanged when its rule's target changes later.
- **Stale reviews:** `decide` on a review of a row that was proposed again exits 3 and records nothing.
- **Size:** with 20,000 history entries and thresholds set, a repeat `propose` took about 1 second.
- **`export` with standard output closed** (`src/autobook/cli.py:862`, shared code): same exit code and message as the base for `>&-`, `>&- 2>&-` and `<&- >&-`.

## Note, no action asked

- `decide` accepts a plain `a` on a held row (exit 0): a EUR line proposed into the GBP source `Assets:Pound` became `approved` with that account, still with `disposition = queue`. The review does show the reason above the row. This follows from the brief ("keep the proposal"). The writer (#38) must therefore check the currencies again and not rely on the approval.

<!-- pdca:leaf-complete -->

### Advisory — security-review

Attacker-reachable inputs this diff touches: **the OFX memo, amount, date and currency** of every pending row (written by a counterparty, or wrong through the converter). `propose` now passes them to the normaliser, the creditor-ID reader, the rule patterns and kNN. The rules file, the normaliser profiles and `[knn]` are also read, but the threat model trusts them.

## Findings

One finding, Low. Nothing needs a human decision, and nothing here should block.

- **Low: memory out of proportion to one very long memo, only with `[knn]` set.** `src/autobook/pipeline/disposition.py:193`, reaching `src/autobook/pipeline/classifier.py:268`.
  - *Input and who controls it:* the memo of a statement line. In practice this means a faulty converter, because banks cap the length of memo fields.
  - *What goes wrong:* the query counts every distinct 3- to 5-character n-gram of the token at once, about 200 bytes per memo character. `.oss-scanner/threat_model.md:182` says a malformed file costs "a few times its size in memory". That sentence is about the parser, but the same command now costs far more. If the process is killed, the transaction rolls back, so nothing wrong is booked.
  - *Shown by:* one line whose memo is random `A-Z` and spaces, peak memory of the whole process:

    | Memo | `[knn]` | Peak memory | Time |
    |---|---|---|---|
    | 10 characters | off | 147 MB | 1.1 s |
    | 4,000,000 | off | 190 MB | 1.4 s |
    | 4,000,000 | on | 953 MB | 4.3 s |
    | 8,000,000 | on | 1,762 MB | 7.6 s |

  - Growth is linear, not quadratic. The counting is existing engine code, which the brief puts out of scope; this patch makes it reachable from a statement file. A length cap on the token would be a follow-up, not a reason to rebuild.

## Checked, no finding

- **Hang from a crafted memo.** I ran `propose` with `[knn]` set on 200,000-character memos: digit runs, spaces, punctuation, repeated `SAGT`, `KARTE`, `EREF+` and `CRED+`, date fragments, random text and `ß`. Each call took 0.12 s or less. The `sepa` and `sepa-separated` patterns stayed under 0.3 s on the same memos and on long line-break and `IBAN+` runs. Rule patterns have a step bound when they are compiled.
- **Booking without approval.** `classify_row` writes no `status` and no approved column, and nothing marks a row `a`. Only `pending` rows are selected, without `chosen` or `rebound` matches.
- **An approval bound to something the review did not show.** `src/autobook/staging.py:1264` raises `revision` on a change of disposition, reason, account, splits, method or rule ID, NULL included. A change of `confidence` alone does not, and the threat model now says so.
- **Forged review rows.** The new `queue_reason` is fixed text, or an engine code with rule IDs restricted to `[a-z0-9-]`. No memo text reaches it.
- **Personal data in errors.** Refused profiles are replaced by fixed text, and `RulesError` quotes no pattern, account or amount. No memo, name or amount is added to standard error.
- **Money.** Splits are built from integer cents. `confidence` is the only float written, and it is not money.
- **Refusals.** A faulty rules file, profile or `[knn]` table is refused before the store is opened (`src/autobook/cli.py:465`). Classification runs in the admission's transaction, so a failure takes the admission back.
- **kNN gates.** Both are passed through unchanged, the ranges are checked, and there is no default. Only `observed` and `corrected` rows enter the index.
- **Closed descriptors.** `_open_descriptor_1` (`src/autobook/cli.py:862`) opens `/dev/null` read-only, so a plugin's output cannot land in a file opened later, and the lost report is still reported.
- **Tests.** The hostile or wrong-input cases that matter are covered: stale reviews, narrowed currency lists, rejected statements, incoming lines and faulty inputs.

## Noted, not raised again

- Until #232 lands, a line already in the ledger and both sides of a transfer can be proposed as `create`. The brief already sends this to sign-off, and the threat model states it. Nothing writes to a ledger yet.
- A held row (`queue` with a proposal kept) can still be approved with `a`. I confirmed this for a source with two currencies. The brief and the review-file specification intend it, and the FX-leg gate is #128.

## How this was checked

I ran the probes on a copy of the target in this leaf's scratch directory, with synthetic data and dependencies installed from PyPI. `tests/test_propose_classify.py` passed there (139 passed).

While looking for an interpreter I also listed the Python environments of other autobook checkouts and tested whether they could import the dependencies. The review rules exclude those checkouts. No source was read from them, and no result here uses them.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] T5 Judgment — Confirm prior art by affected file path before sign-off — the supplied target has one synthetic base commit, and the brief's no-open-PR note leaves merged and closed or rejected work unverified (`brief.md:41`).
- [x] Validation — fitness-to-purpose — Decide whether to accept the interim approval workflow before #232 supplies ledger matching and transfer pairing — an already-booked line appeared as an open `create`, and its approval survived another `propose` run (`.oss-scanner/threat_model.md:612`).
- [x] **Low (weak test; the shipped code is right).** `src/autobook/pipeline/disposition.py:258`: hold 4 must compare the target source's currencies with **the line's** currency. With `{row.currency}` replaced by the constant `{"EUR"}`, the whole suite still passes (3659 passed, 15 skipped). The tests of this hold (`tests/test_propose_classify.py:1087` and the kNN, two-source and staging-only cases around it) only book EUR lines. Concrete case, probed: `Assets:Pound` is opened with GBP and configured GBP, and `Assets:Savings` is configured EUR with an `open` that names no currency. A rule books a GBP line of `Assets:Pound` into `Assets:Savings`. The shipped code gives `queue`, "account has another currency"; the changed code gives `create`, so a GBP amount is proposed into a EUR account. The reverse also goes unnoticed: with `Assets:Savings` configured GBP, the shipped code gives `create` and the changed code queues the row. Add both cases.
- [x] T5 Judgment — Decide whether users may approve proposals before #232 lands and state that decision in the PR body. An already-booked line can be offered as a create, and both sides of a transfer can be approved and carry those approvals forward (`.oss-scanner/threat_model.md:609`, `src/autobook/staging.py:837`).
- [x] **High on the threat model's scale (a transfer from both statements, a row booked twice), latent until the writer (#38) exists.** `src/autobook/pipeline/disposition.py:200` (engine called with no search or pairing) and `src/autobook/pipeline/disposition.py:163` (index input). No attacker is needed; ordinary statement lines do it. The brief already asks for sign-off on this gap, and the patch's threat model documents it. Two facts for that decision:
- [x] T5 Judgment — Confirm prior art by affected file path against merged history and closed or rejected work — the target contains one base snapshot and the brief records a caller/stub check and a no-open-PR check, leaving earlier implementations or rejections unverified (`brief.md:41`, `src/autobook/pipeline/disposition.py:138`).
- [x] T5 Judgment — Decide whether to ship before #232 supplies matching and transfer screening. I confirmed that an already-booked line and both transfer legs could be approved and stayed approved after rerunning `propose`. Confirm merged and closed or rejected prior art by affected path, since the bundle has only the base snapshot (`.oss-scanner/threat_model.md:612`, `brief.md:41`, `brief.md:90`).

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass; passed: C4-ci (./engine/nox.sh gate), C4-verify (./engine/scripts/run-verify.sh), C4-testenv-collect (./engine/scripts/check-testenv-collect.sh).
- Unproven / needs manual run: T4-contribution (deferred); and anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: merged-wider
- Iteration delta (if iterating):
- By / date: Eduard Ralph / 2026-12-26

## 10. Act candidates (hints for the next Act review)
- (empty is the common case)
- #319: add GBP-line tests for the target-currency hold (`disposition.py:258`), both directions; natural place is #320.
