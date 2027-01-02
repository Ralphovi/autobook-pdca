# Result — issue 361 / rules-read-under-the-staging-lock

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: `autobook propose` reads the rules file before it takes the staging lock (`src/autobook/cli.py:502`, the transaction begins at `:555`) and never looks at it again. `autobook rules accept` appends its rules inside its own staging transaction and takes them back if the call fails. A `propose` that read the file in between, and then waited for the lock, classifies by a rule that was never accepted. It misses in the same way a rule accepted while it waited. Reproduced on `main`: with the file changed between the read and the transaction, the row is staged `create` with the vanished rule's ID and account.
- Success criterion: Through `autobook propose`, on synthetic data:
  1. The rules file loses a rule after `propose` first read it and before its staging transaction begins. No row is staged with that rule's ID or account, and the stored `classifier_version` is that of the file as it stands under the lock.
  2. The same where the file gains a rule in that time: the row is decided by it.
  3. The file is malformed, or no longer private, when it is read under the lock: exit 2 with the reason `propose` gives for such a file today. No statement, row, hold or owned-file binding is recorded. That `open_store` has by then made or upgraded the store stands.
  4. A file that is refused at the first read still leaves the store untouched: not made, not upgraded.
  5. As 3, with a ledger that does not load either: the reason given is that of the rules file, and no load error is shown.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: Which content of the rules file a `propose` call uses, and what the call does when that content cannot be used. / out of scope: a `rules accept` that is killed and leaves its block in the file (its window W3), or an editor's save in the middle of a `propose` (no lock binds it); a `rules accept` whose transaction SQLite itself ended, on a full disk, which gives the lock up with its block still in the file until it takes the lock again for the take-back (`rule_accept.py:651-677`), so a `propose` in that gap can still read the block; the normaliser profiles, which are not read again; the order inside `rules accept`; `trial mine` and `trial backtest`; the writer lock (#38); the version gate (#46).

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: likely-fix
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (10 of 153 failed), green with it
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

Review of issue #361, where `autobook propose` can stage decisions from a stale rules file while `autobook rules accept` updates it.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines which read controls classification, which refusal takes precedence, and when creating or upgrading the store is allowed. It gives observable CLI criteria within the shared staging-lock scope (`brief.md:7`, `brief.md:20`). |
| C2 Reproduction (red pre-fix) | PASS | Stashing the production change reproduced ten failures after `BEGIN IMMEDIATE`. The removed rule still staged `create`, the added rule was missed, and bad rules either allowed admission or were masked by a ledger error (`tests/test_propose_classify.py:1452`, `gate-logs/C4-verify.log:372`). |
| C3 Change | PASS | Early refusal still leaves the store untouched. Late refusal takes precedence over binding and ledger loading. Independent CLI probes returned exit 2 with no table rows recorded in both a newly created store and a v4 store upgraded to v7 (`src/autobook/cli.py:505`, `src/autobook/cli.py:564`, `src/autobook/staging.py:650`). |
| C4 Verification (red→green) | PASS | The independent Python 3.13 rerun went from 10 failures to 153 passes. The local full suite passed 4,873 tests and hit socket permission errors in 118 Paperless cases. Docker access was unavailable locally. The frozen Python 3.14 gate passed all 4,991 selected tests and the container gate collected 5,003 (`gate-logs/C4-verify.log:14`, `gate-logs/C4-ci.log:154`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | PASS | Reading the deciding bytes after acquiring the same staging lock used for append and take-back removes the stale-read cause while the acceptance transaction holds that lock (`src/autobook/cli.py:559`, `src/autobook/pipeline/rule_accept.py:576`, `src/autobook/pipeline/rule_accept.py:594`). |
| T1 Structure | PASS | Admission checks and pending-row classification use one input snapshot. Its rules and classifier version come from the same bytes, and the normaliser remains the one loaded before opening staging (`src/autobook/cli.py:574`, `src/autobook/pipeline/disposition.py:310`). |
| T2 Shape | PASS | The exit-code documentation distinguishes early and late refusal, and both threat models describe the rule-read guarantee and the remaining windows. The frozen path check confirms the threat-model update (`docs/design/architecture/05-building-block-view.md:3257`, `docs/design/architecture/14-threat-model.md:81`, `.oss-scanner/threat_model.md:674`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | The extra read uses the existing descriptor-based private-file checks. Errors reach the existing exit-2 path after rollback, before any admission or classification can run (`src/autobook/pipeline/rules.py:316`, `src/autobook/staging.py:833`, `src/autobook/cli.py:515`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check by design. The required substantive audit runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm prior-art coverage for the affected paths so earlier work or a rejected approach is accounted for — the brief records the production-path search and names #232 and #325, but the supplied target has one synthetic commit and no remote to corroborate merged or closed work (`brief.md:25`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether serialization for commands sharing the staging store is sufficient for #361 — an editor save, a process kill, or a full-disk rollback that releases the lock can still leave rules visible outside that protection (`docs/design/architecture/05-building-block-view.md:1671`). |

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 361, rules read under the staging lock

**Result: attempted to refute the evidence, the fix and the verdict; could not.** There are no NEEDS-HUMAN findings. I re-ran everything in a private virtualenv, on scratch copies of the target.

## Evidence

- **The red→green proof reproduces.** `tests/test_propose_classify.py` gives 153 passed with the fix. With `src/` reverted it gives 10 failed, 143 passed. The ten are the new cases at `tests/test_propose_classify.py:1471` and `:1496`, the same ten as in `gate-logs/C4-verify.log`.
- **The test drives the production path.** It calls `cli.main(["propose", …])`, and the wrapper at `tests/test_propose_classify.py:1439` delegates to the real `Store.transaction`. It changes the file only after `BEGIN IMMEDIATE` has succeeded.
- **The new tests are not passing for the wrong reason.** I broke the fix in these ways, and each was caught:
  - The reload at `src/autobook/cli.py:564` moved to just before the transaction, so without the lock: 10 failed. This is the false fix the brief warns of.
  - The reload moved to after `_read_ledger`: the 4 `no-ledger` cases failed (success criterion 5).
  - New rules with the early `classifier_version`, and early rules with the new version (`src/autobook/pipeline/disposition.py:311`): 2 failed each.
  - `InputError` no longer caught at `src/autobook/cli.py:517`: 8 failed.
  - The `[knn]` settings left out of the reloaded version: 2 existing tests failed.
- **Criterion 4 is covered by existing tests.** See `tests/test_propose_classify.py:1409` (older store not upgraded) and `:1428` (no store made). Both pass with and without the fix, as the brief says they should.

## Attempts to break the fix

Each of these four probes passes with the fix and fails without it.

- **A real second process.** One connection held `BEGIN IMMEDIATE` with an unaccepted rule in the file, and a separate `autobook propose` process waited on the lock. The rule was then taken back and the lock released. The row was not staged by the vanished rule (`src/autobook/cli.py:564`).
- **The rules file deleted under the lock.** It is treated as "no rules", and the stored version equals that of a later run (`src/autobook/pipeline/disposition.py:314`).
- **Rows pending from an earlier call, when a rule vanishes under the lock.** Old and new rows are both decided by the reloaded content, with one `classifier_version` across the store.
- **A kNN row with `[knn]` set.** The stored row, version included, equals that of a later run.

By reading, I also looked for a consumer of the early rules and found none. `_admit` rebinds `inputs` at `src/autobook/cli.py:564`, before the `claims_before`, `passed_over` and `disposition_rows` calls are built from it.

## Notes, no action required

- `tests/test_propose_classify.py:1471`: no test pins the Plan decision that the normaliser profiles are not read again. Replacing the reload with a full `load_inputs` leaves all 153 tests green. The code is right and this is not a success criterion, so it does not justify another round.
- `src/autobook/cli.py:560`: the comment says `rules accept` holds the lock until its records are committed or the block is taken back, without the full-disk exception. Chapter 5 (`docs/design/architecture/05-building-block-view.md:1663`), chapter 14 and the scanner threat model all state that exception, so the documented claim is not too broad.

## Limits of this review

- I did not re-run the full `nox -s gate`. For that I rely on `gate-logs/C4-ci.log` (4991 passed, 15 deselected).
- The full-disk gap, an editor's save and a killed `rules accept` are out of scope in the brief, and I did not count them against the fix.

<!-- pdca:leaf-complete -->

### Advisory — security-review

**Attacker-reachable inputs this diff touches: none.** No attacker-reachable input touched. The only input whose handling changes is the user's own rules file, which the threat model lists as trusted. The patch changes when it is read, not how it is parsed or what it may do.

No findings.

What I checked, by reading the source. I did not re-run the tests; the results cited are those in `gate-logs/C4-verify.log`.

- **Unaccepted mined rule deciding a row.** This is the one indirect route for counterparty text: memo token, then mined rule, then rules file. The patch narrows it. `src/autobook/cli.py:564` rereads the file as the first statement inside `store.transaction()`, after `BEGIN IMMEDIATE` (`src/autobook/staging.py:836`). `rules accept` appends and takes back inside the same kind of transaction (`src/autobook/pipeline/rule_accept.py`, `_commit`). The local `inputs` is rebound before `claims_before`, `passed_over` and `disposition_rows` receive it, so none of them uses the early rules.
- **Rules and version from different reads.** `_load_rules` (`src/autobook/pipeline/disposition.py:314`) parses and digests the same bytes, so `classifier_version` names the content that decided.
- **Refusal under the lock.** `InputError` is raised before `bind_owned_file` and the ledger load. The transaction rolls back, and `_propose` now catches it and exits 2. The store may already have been made or upgraded, which the brief accepts and the documents state.
- **Hang or weaker file checks while holding the lock.** The second read uses the same `rules.read` as the first: `O_NONBLOCK`, so a FIFO cannot block it, then the regular-file, owner and mode checks on the open descriptor (`src/autobook/pipeline/rules.py:314-330`). It adds one local read and parse.
- **Leak through the new error path.** The messages are the existing `RulesError` texts. They quote no pattern, creditor ID or file text, and the `InputError` is raised `from None`.
- **Residual windows.** The full-disk gap, a block left by a kill, and editor saves are named in the threat model and chapters 5 and 14, and are out of scope in the brief. The patch does not widen them, and every staged row still needs the user's approval.
- **Test coverage.** The tests change the file after the lock is taken. They cover a lost rule, a gained rule, and four kinds of refused file, each with and without a loadable ledger. They compare the store before and after a refusal. C4-verify records 10 failures without the fix and a pass with it.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] T5 Judgment — Confirm prior-art coverage for the affected paths so earlier work or a rejected approach is accounted for — the brief records the production-path search and names #232 and #325, but the supplied target has one synthetic commit and no remote to corroborate merged or closed work (`brief.md:25`).
- [x] Validation — fitness-to-purpose — Decide whether serialization for commands sharing the staging store is sufficient for #361 — an editor save, a process kill, or a full-disk rollback that releases the lock can still leave rules visible outside that protection (`docs/design/architecture/05-building-block-view.md:1671`).
- [x] **The prescribed test cannot tell the fix from a non-fix.** *Falsifiability* changes the file "when `staging.open_store` is called". `_propose` calls that at `cli.py:503`, before `store.transaction()` at `:555`. A patch that reloads between those two points, without the lock, therefore passes criteria 1 to 3 and still has the race. The test proves "read again after the store was opened", not "read under the lock", which is the invariant. Suggested revision: also change the file once `BEGIN IMMEDIATE` has succeeded, by wrapping `staging.Store.transaction` (`src/autobook/staging.py:825-832`) and rewriting the file on entry, before the body runs. Alternatively, assert that `store.in_transaction` is true at the deciding read. This still needs only one process.
- [x] **The invariant's reason is false in one documented case.** The brief says that under the lock "can no `rules accept` be half done". When SQLite itself ends the accept's transaction (a full disk), the lock is released with the unaccepted block still in the file, and it is only taken again for the take-back (`src/autobook/pipeline/rule_accept.py:651-677`; the module docstring says "in one taken again where SQLite ended it"). `tests/test_rules_accept.py:1840` runs a second `rules accept` in exactly that gap. A `propose` there would hold the lock, reload, and classify by a rule that was never accepted, which is the issue's own failure. *Scope* excludes only a kill (W3) and an editor's save, so this case is neither fixed nor declared. Suggested revision: weaken the invariant and list this window as out of scope with a reason, or say how it is closed. The ch.14 update must not claim the race is fully closed.
- [x] **Criterion 3's "staging is as it was" is not true for an older or missing store, and the affected contract text is not in the document list.** `open_store()` creates or upgrades the store in its own committed transaction (`staging.py:642-655`, `:765-780`), before the read under the lock. A refusal under the lock therefore leaves the store made or upgraded. `docs/design/architecture/05-building-block-view.md:3190-3197` promises that an older store may have been upgraded, "but not where the configuration, the rules file or a profile is refused". That becomes false, and so does the "store untouched" wording at `:1607-1610`. The brief lists `:1607` and `:3153`, but not the exit-code paragraph. Suggested revision: limit criterion 3 to rows, statements and the owned-file binding, state that the schema creation or upgrade stands, and add that paragraph to the list. Also add the `disposition.py` module docstring (`:9-10`) and the comment at `cli.py:500-501`.
- [x] **It is undecided whether the normaliser profiles are read again too.** `load_inputs` reads the rules and the profiles together (`disposition.py:262-281`), so the obvious fix, calling it again under the lock, also reloads the profiles. That changes `normaliser_version` and adds a new refusal under the lock for a bad profile. *Scope* and all four criteria mention only the rules file, and `rules accept` never writes profiles. Do must either split the function or widen the behaviour, and the brief gives no answer. Suggested revision: choose one, and if the profiles are reloaded, add a criterion for them.
- [x] **The position of the second read inside the transaction is not stated.** `_admit` runs `bind_owned_file`, then `_read_ledger`, then admission, then classification (`cli.py:555-577`). Reading just before `disposition_rows` would satisfy criteria 1 to 3, but a bad rules file would then be reported only after the ledger had loaded and its plugins had run. Where the ledger is also broken, the ledger error would hide the rules reason. Ch.5 `:1607` heads this step "read before the staging store is opened and the ledger loads". Suggested revision: say that the read comes first in the transaction, or at least before `_read_ledger`, and test it with a broken ledger as `test_a_faulty_input_exits_2_before_the_ledger_loads` does for the first read.
- [x] **The cited peer does not do what the plan decides.** *Citations expected* names `rules accept` as the peer that "decides again under the lock". It does re-read the staging records there, but for the rules file it keeps the first read and refuses if the bytes changed (`target.check(b"")  # still the bytes that were read`, in `_commit`, `rule_accept.py:562-590`). The brief decided "Reload, do not refuse". Do could copy the wrong pattern from this citation. Suggested revision: say that the peer applies to the two-stage shape only, not to how a changed file is handled.
- [x] **"catalogue C16" cannot be resolved from the inputs or the target.** The only numbered case headed C16 that I found in the target is "The other side of an `unverified` match" (`docs/design/specs/apply-in/v1.md:3709`), which is unrelated. Suggested revision: give the file path and the principle's text, or drop the source.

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
- By / date: Eduard Ralph / 2026-12-31

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 7 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
