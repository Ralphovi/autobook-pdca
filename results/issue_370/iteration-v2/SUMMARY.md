# Result — issue 370 / the-current-gate-decides-the-offer

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: `review-file` loads the current ledger and configuration, but shows and records the FX-leg gate's result that the last `propose` stored, and takes the offer from it (`src/autobook/pipeline/review_file.py:1403`, legs from `:1142-1185`). After the user changes an `open` directive or a source's currencies, and before the next `propose`, the review is wrong in both directions. Both were reproduced on `main` with an ambiguous row that two ordinary entries fit:
  - **The gate no longer holds the row** (its destination has been given the line's currency): the review still writes the comment `FX gate: … destination currency unknown` and offers `full`, and `decide` accepts `m` on either entry, although nothing is left to confirm.
  - **The gate now holds the row** (its destination no longer names the currency): the review shows no gate result and offers `no_chosen_match`, and an `a` is left out with exit 0.
- Success criterion: Through `autobook propose`, a change of the chart or the configuration, `review-file` and `decide`, with no second `propose` unless a case names one, on synthetic data (case 5 has its own set-up):
  1. A row stored as "destination currency unknown" with two ordinary candidates, whose destination's `open` then names the line's currency: the recorded offer is `no_chosen_match`, there is no `FX gate:` comment, the recorded gate result is empty, and `m` on a candidate is refused with exit 5 and nothing recorded. The line `queued: destination currency unknown; ambiguous match` stays until the next `propose`: it is staging's reason (*Scope*).
  2. A row stored with an empty gate result and two ordinary candidates, whose proposed destination the gate would now hold: the recorded offer is `full`, the `FX gate:` comment and the recorded gate result name the account, currency and result in force, and `m` on a candidate is recorded as the chosen match.
  3. As 2, where the gate would now exclude the destination (an FX leg or two currencies): `a` with the account unchanged is refused with exit 5 and nothing recorded.
  4. Cases 2 and 3 for a proposed split, where the comment names the part's account.
  5. The four parts of case C231 marked `STORED_GATE` in `tests/review_file_cases.py` (`:1035`, `:1037`, `:1044`, `:1046`) are covered by tests and no longer a defect. They are about a row that is matched (`search`) **and** has a proposed account or split. `propose` writes no proposal on a matched row, so these tests set it with SQL, as `test_the_comment_of_an_offered_match_says_what_a_does` does (`tests/test_review_candidates.py:1880-1886`). A test of an unmatched row does not cover them.
  6. Without a change since `propose`, every review is byte for byte what it is today, apart from its IDs. That includes a row with gate legs and no proposed account (a guess into an account that is not imported and whose `open` names GBP only, `STERLING` in `tests/test_fx_gate.py`, which validation discarded): it keeps its `FX gate:` comment and the offer `full`.
  7. The row of case 6 without a proposed account, once the `open` of that account names EUR only: no `FX gate:` comment, an empty recorded gate result, and the offer `no_chosen_match` with two ordinary candidates.
  8. As case 1 with **one** ordinary candidate (`match_held` is set): the recorded offer is `no_chosen_match` and the gate result is empty; `m` and `a` are both refused with exit 5 and nothing recorded; the comment says that an entry may be this line and to run `autobook propose` again, and offers neither `a`, `m` nor a create. The next `propose` makes the row `match_existing` with that entry.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: Which gate result `review-file` uses for the comments, the offer, the marks and the review record of a listed row. / out of scope: the other items of #350; the queue reason in the review, which stays staging's; `unverified` rows (#38); the version gate that will refuse such a review (#46); storing a new gate result (only `propose` writes staging's); what `decide` does when the chart changes after the review; listing `out_of_scope` rows (#375).

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: likely-fix
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (16 of 209 failed), green with it
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — security-relevant paths touched and the threat model updated: src/autobook/pipeline/review_file.py
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review of #370, which makes the current ledger and configuration determine the FX-leg comment, offer and saved result in `autobook review-file`.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | Both directions of chart or configuration drift have observable offer, comment, record and `decide` outcomes. C231 also specifies the matched-row case for both a destination and a split. `docs/design/specs/review-file/v1.md:3073`, `brief.md:9` |
| C2 Reproduction (red pre-fix) | PASS | With the production change stashed and the bundle tests retained, 16 of 209 tests failed on assertions, including the stale offer in each direction and the closed-destination case. `tests/test_review_candidates.py:2243`, `tests/test_review_candidates.py:2276`, `gate-logs/C4-verify.log:681` |
| C3 Change | PASS | The patch stays within the review-time offer and saved baseline. The review record binds the operator’s decisions to the FX result that accompanied the file. `src/autobook/pipeline/review_file.py:1109`, `src/autobook/pipeline/review_file.py:1519` |
| C4 Verification (red→green) | PASS | The 209 bundle tests passed after restoring the patch. Frozen evidence records 5,036 CI passes and 5,048 Docker collections. The distinct kept-split regression is recorded in C5. `tests/test_review_candidates.py:2367`, `gate-logs/C4-verify.log:696`, `gate-logs/C4-ci.log:154`, `gate-logs/C4-testenv-collect.log:41` |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Cover a kept split with one part already closed at `propose` and a second part that closes and becomes FX-ineligible afterward. I reproduced an empty gate result, `no_chosen_match` and exit 0 with the row pending, where the fresh review owes an FX warning, `full` and exit 5 for unchanged `a`. `src/autobook/pipeline/review_file.py:1370`, `src/autobook/pipeline/review_parser.py:954` |
| T1 Structure | PASS | The review and parser share the same gate over integer-cent postings. Rendering and recording use the same review row, which keeps the approval baseline tied to what the operator saw. `src/autobook/pipeline/review_file.py:1351`, `src/autobook/pipeline/review_file.py:1111`, `src/autobook/pipeline/review_parser.py:944` |
| T2 Shape | PASS | The threat model identifies the review-time ledger and configuration as the saved baseline and explains why timing matters for refusal. The closed-split exception to that behavior is tracked in C5. `.oss-scanner/threat_model.md:846`, `gate-logs/T2-threat-model.log:10` |
| T3 Runtime | PASS | Review-time FX evaluation uses the chart and source currencies already loaded for the review. The date, amount and candidate lookup stay on the existing ledger path. `src/autobook/pipeline/review_file.py:1422`, `src/autobook/pipeline/review_file.py:1446` |
| T4 Contribution | N/A | The PR description and commit message are drafted after Check. The contribution gate runs the substantive audit at publish. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN | Decide whether to retain proposal-time availability per split part or relax byte-for-byte compatibility for already-closed kept parts. Both histories produced the same staged split, reason, FX result and revision, so the review lacks the historical fact needed to satisfy both outcomes. `src/autobook/pipeline/disposition.py:755`, `src/autobook/pipeline/disposition.py:800`, `src/autobook/pipeline/review_file.py:1370` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm that the review gives the operator clear next steps when the FX hold clears but the single candidate still bars creation. I exercised both refused marks and observed the next `propose` record `match_existing`. `tests/test_review_candidates.py:2453` |

### Independent evidence

- The mixed split used a synthetic EUR line and two ordinary candidates. I saved a kept split to `Liabilities:Card` and `Assets:Deposit`, closed the card, ran `propose`, then closed the deposit and changed its `open` currency to GBP before taking the review. The file had zero FX comments and saved `[]`. An unchanged `a` exited 0 with the gate-change notice and the row stayed pending. I repeated the sequence with the deposit already closed at `propose`. Both runs staged `account-not-open; ambiguous match`, an empty FX result, the same parts, and revision 2. `src/autobook/pipeline/disposition.py:762`, `src/autobook/pipeline/disposition.py:803`, `src/autobook/pipeline/decide.py:885`, `docs/design/architecture/05-building-block-view.md:2001`
- The supplied target accepted a reverse apply check after the patch was restored. I ran the bundle with Python 3.13 and collected 5,051 tests locally. Formatting, lint, type checks, licence checks, spelling and docs passed independently. I confirmed the code and threat-model paths both changed. The broader local suite passed 4,918 tests. The sandbox denied loopback sockets in 118 Paperless tests and denied Docker access. The frozen CI log shows the Paperless module passed, the frozen Docker log shows image build and collection, and the frozen verification log shows the bundle tests ran on the host. `gate-logs/C4-testenv-collect.log:10`, `gate-logs/C4-verify.log:15`, `gate-logs/C4-ci.log:103`, `gate-logs/C4-ci.log:185`
- I checked merged PR file lists against all six changed paths and the related parser and gate paths. The merged work covers the FX gate, saved edits, candidate decisions and C231’s case audit. The closed-unmerged PR search returned zero. The open PRs overlap in the architecture and threat model docs. #350 records the outstanding C231 behavior. [FX gate #329](https://github.com/Ralphovi/autobook/pull/329), [saved edits #332](https://github.com/Ralphovi/autobook/pull/332), [candidate decisions #338](https://github.com/Ralphovi/autobook/pull/338), [case audit #347](https://github.com/Ralphovi/autobook/pull/347), [issue #350](https://github.com/Ralphovi/autobook/issues/350)

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 370, iteration 2

**Verdict: not refuted for the brief's own scenarios. One narrow state, rows with a kept edit, still shows the round-1 defect, and two guards of the fix have no test.**

I ran everything in scratch copies of `$PDCA_TARGET`, with synthetic data and the suite's own `Books` world.

## Findings

- NEEDS-HUMAN [human] — **The round-1 defect (exit 0 where case 3 wants exit 5) remains for a row with a kept edit that `propose` queued as `account-not-open`.** `src/autobook/pipeline/review_file.py:1370-1377` leaves out every account that is closed now and has no stored leg. Staging records only the code `account-not-open`, not which account it was about. Two cases reproduced, each with two ordinary candidates:
  - *Split:* the kept edit is 7.00 to `Expenses:Nowhere` (no such account) and 3.00 to `Assets:Deposit` (open, EUR). After `propose`, `Assets:Deposit` is changed to `GBP` and closed on 2026-01-04. The review records `[]`, has no `FX gate:` comment and offers `no_chosen_match`. An unchanged `a` exits 0 with "left as it was, the FX-leg gate's result is not the one the review showed". With `GBP` but no close, the same row is correctly offered `full` and refused with exit 5.
  - *Single account:* the kept edit goes to `Assets:Deposit`, already closed at `propose`. An unchanged `a` exits 5 ("not open"). Change its `open` to `GBP`, review again, and the same `a` exits 0 with that message. The message misleads, since nothing changed after the review.
  - No wrong booking follows: the row stays pending. The pre-fix code gives the same exit 0, so this is a gap and not a regression.
  - It needs a decision because cases 3 and 6 conflict here. With `fx_gate = []` stored, the review cannot tell "changed since" from "closed and GBP at `propose`", which case 6 wants unchanged. Either accept the gap, or relax case 6 for such rows and always judge the account.
- NEEDS-HUMAN [impl] — **The documentation claims more than the code does.** `docs/design/architecture/05-building-block-view.md:2000-2004` says an account "that was closed only since is judged, so that an `a` into it is refused". The split case above contradicts this. `.oss-scanner/threat_model.md:845-855` has the same gap: its exception names only an account that `propose` queued as not open, and in the split case `Assets:Deposit` was open then. The module docstring at `src/autobook/pipeline/review_file.py:11-12` is also out of date: it still says staging records the gate's result "and the file shows it".
- NEEDS-HUMAN [impl] — **Two conditions of the new kept-edit filter are untested.** Each mutation below leaves all 600 tests green (`test_review_candidates`, `test_review_file_cases`, `test_fx_gate`, `test_review_file`), yet each brings back the wrong offer and the exit 0. The only test of this branch, `tests/test_review_candidates.py:2434`, covers a single account that is left out. Both cases use the split above:
  - `posting[0] in stored` replaced by `False` (`src/autobook/pipeline/review_file.py:1375`): `Assets:Deposit` is `GBP` at `propose`, so its leg is stored, and closes afterwards. The correct result is `full` and exit 5; the mutant gives `no_chosen_match` and exit 0.
  - The `_is_open(...)` alternative replaced by `False` (`src/autobook/pipeline/review_file.py:1376`): `Assets:Deposit` stays open and becomes `GBP` after `propose`. The correct result is `full` and exit 5; the mutant gives `no_chosen_match` and exit 0.
- NEEDS-HUMAN [impl] — **Case 8 is a dead end when the source account is no longer configured (minor).** The set-up is one candidate and a stored "destination currency unknown"; the source is then removed from the configuration and the destination's `open` names EUR. The `row.configured` condition at `src/autobook/pipeline/review_file.py:779-785` falls through to "a is refused, whatever the account: mark it s, or leave it at ?". The pre-fix code offered `m` here. Now `a` and `m` are both unavailable and the comment names no way to confirm the entry, although `_CONFIGURE` (`:168`) already has the wording. `docs/design/architecture/05-building-block-view.md:2095-2098` promises the `propose` way out without this exception. Removing the `row.configured` condition also leaves all 600 tests green, so no test covers this state.

## Attempted and not refuted

- **Red→green evidence.** With only `review_file.py` reverted, the same 16 tests fail as in `gate-logs/C4-verify.log`. With the fix, the four test files pass (600). The tests run the real `propose`, `review-file` and `decide` commands. SQL is used only to set a matched row's proposal (which case 5 allows) and a kept edit.
- **Cases 1 to 5, 7 and 8.** The tests assert the offer, the comment, the recorded result and the exit codes. I found no tautology or mocked-away defect.
- **Other states tried:**
  - a row without a proposal whose account closes (the result is kept);
  - a row without a proposal and with one candidate, once the account names EUR (`m` and `a` are refused, and the next `propose` matches it);
  - a candidate deleted or duplicated since `propose`;
  - a kept edit the gate no longer holds (`a` is accepted);
  - an unconfigured source with two candidates.
- **Pre-marking.** I found no way for the fresh gate result to turn a row into `a`: a held leg still bars it (`src/autobook/pipeline/review_file.py:434`), and the batch gate is never recorded.

<!-- pdca:leaf-complete -->

### Advisory — security-review

Attacker-reachable inputs this diff touches: the review file as handed back, but only indirectly (the patch changes the recorded baseline and the offer that `decide` judges it against). The new inputs to the FX-leg result are the loaded ledger's `open`/`close` directives, the configured source currencies and the legs held in staging. The user controls all three. No new statement-file, memo, paperless or model input is read.

**No finding.** No severity is assigned.

What I checked, by reading the source. I did not run the tests: `beancount` and `scikit-learn` are not available in this sandbox. Test results are those of `gate-logs/C4-verify.log` (16 of 209 fail without the fix, green with it).

- **An excluded leg approved because the baseline is now live: not possible.** `decide` computes the legs again from the saved postings and its own load of the chart (`src/autobook/pipeline/review_parser.py:944`). An unedited row whose result differs from the record is left as it was (`:954`); otherwise an excluded leg refuses the file (`:956`). The record only chooses between those two outcomes. `test_a_into_an_account_the_gate_now_excludes_is_refused` and `test_a_part_the_gate_now_holds_is_named` cover the refusal for an account and for a split.
- **"destination currency unknown" approved without being shown: not possible.** The comment and `gate_results` are both written from the same `row.fx_legs` (`src/autobook/pipeline/review_file.py:877`, `:1120`), which `_with_entries` sets to the live result (`:1455`). An unchanged `a` is now accepted where the old review left the row pending, but the review shows that result, and the threat-model text in this patch says so.
- **A row pre-marked `a` because its stored legs disappear: not possible here.** `may_premark` also needs every gate recorded as passed and no queue reason. Staging records no batch gate, and the `queued:` reason of the last `propose` stays. A row that gains a leg is barred by `row.fx_legs` (`:434`). Where staging holds no gate result, the gate stays unset, not passed (`:1448`).
- **A leg hidden by the `account-not-open` exception (`:1370`): fails safe.** If an account is left out of the review and the gate would hold it at `decide`, the results differ and an unchanged `a` records no approval. If the gate would not hold it, `_checked_create` refuses an account that is not open. This also holds for a kept split with one part closed before `propose` and another closed and made ineligible after it: the row is left pending, not approved.
- **Double booking where the gate no longer holds the row: still barred.** With one candidate, `match_held` makes `decide` refuse every create (`review_parser.py:997`), and `m` is no longer offered. `test_one_entry_the_gate_no_longer_keeps_apart_waits_for_propose` covers both refusals and the match by the next `propose`. With several candidates, the entries stay listed under the row and the queue reason still says "ambiguous match".
- **Forged rows or leaked data: no change.** Account, currency and result still pass through `_column` and `_shown` in the comment and the record. The patch adds no log line, error text, model call or float; amounts stay integer cents, and the `1` used for stored legs is only a non-zero marker for the gate and is never written. The new fixtures use synthetic names.
- **Ledger and staging writes: none added.** `review-file` still records only the review, and the live result is not written back to `proposals.fx_gate`.

The threat-model paragraph added at `.oss-scanner/threat_model.md:846` matches the code on these paths.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C5 Causal adequacy — Cover a kept split with one part already closed at `propose` and a second part that closes and becomes FX-ineligible afterward. I reproduced an empty gate result, `no_chosen_match` and exit 0 with the row pending, where the fresh review owes an FX warning, `full` and exit 5 for unchanged `a`. `src/autobook/pipeline/review_file.py:1370`, `src/autobook/pipeline/review_parser.py:954`
- [ ] T5 Judgment — Decide whether to retain proposal-time availability per split part or relax byte-for-byte compatibility for already-closed kept parts. Both histories produced the same staged split, reason, FX result and revision, so the review lacks the historical fact needed to satisfy both outcomes. `src/autobook/pipeline/disposition.py:755`, `src/autobook/pipeline/disposition.py:800`, `src/autobook/pipeline/review_file.py:1370`
- [ ] Validation — fitness-to-purpose — Confirm that the review gives the operator clear next steps when the FX hold clears but the single candidate still bars creation. I exercised both refused marks and observed the next `propose` record `match_existing`. `tests/test_review_candidates.py:2453`
- [ ] **The round-1 defect (exit 0 where case 3 wants exit 5) remains for a row with a kept edit that `propose` queued as `account-not-open`.** `src/autobook/pipeline/review_file.py:1370-1377` leaves out every account that is closed now and has no stored leg. Staging records only the code `account-not-open`, not which account it was about. Two cases reproduced, each with two ordinary candidates:
- [ ] **The documentation claims more than the code does.** `docs/design/architecture/05-building-block-view.md:2000-2004` says an account "that was closed only since is judged, so that an `a` into it is refused". The split case above contradicts this. `.oss-scanner/threat_model.md:845-855` has the same gap: its exception names only an account that `propose` queued as not open, and in the split case `Assets:Deposit` was open then. The module docstring at `src/autobook/pipeline/review_file.py:11-12` is also out of date: it still says staging records the gate's result "and the file shows it".
- [ ] **Two conditions of the new kept-edit filter are untested.** Each mutation below leaves all 600 tests green (`test_review_candidates`, `test_review_file_cases`, `test_fx_gate`, `test_review_file`), yet each brings back the wrong offer and the exit 0. The only test of this branch, `tests/test_review_candidates.py:2434`, covers a single account that is left out. Both cases use the split above:
- [ ] **Case 8 is a dead end when the source account is no longer configured (minor).** The set-up is one candidate and a stored "destination currency unknown"; the source is then removed from the configuration and the destination's `open` names EUR. The `row.configured` condition at `src/autobook/pipeline/review_file.py:779-785` falls through to "a is refused, whatever the account: mark it s, or leave it at ?". The pre-fix code offered `m` here. Now `a` and `m` are both unavailable and the comment names no way to confirm the entry, although `_CONFIGURE` (`:168`) already has the wording. `docs/design/architecture/05-building-block-view.md:2095-2098` promises the `propose` way out without this exception. Removing the `row.configured` condition also leaves all 600 tests green, so no test covers this state.
- [ ] **The computation the brief points Do to breaks criterion 6 on rows whose destination was discarded.** The brief says `_confirming` "already computes the current result". It computes it from `row.splits` / `row.destination` only (`review_file.py:1340-1344`).
- [ ] **Direction 1 with ONE ordinary candidate is not covered, and there the fix leaves neither `a` nor `m`.** Every criterion uses two candidates. With one, `propose` stores `match_held = 1` (probe: "destination currency unknown", `match_held` 1), and `decide` refuses any create on such a row whatever the gate says (`review_parser.py:997-998`).
- [ ] **The first defect bullet names a symptom that the scope then keeps.** The defect is that the review "still says 'destination currency unknown'". Scope puts "the queue reason in the review, which stays staging's" out of scope.
- [ ] **Criterion 5 cannot be met by the route the criterion prescribes.** The header requires all cases "Through `autobook propose`, a change of the chart or the configuration, `review-file` and `decide`".
- [ ] `src/autobook/pipeline/review_file.py:1371`: where the destination's currencies change **and** the account is no longer open on the row's date, the review still shows no gate result, and `a` is left out with exit 0. That is the symptom of the second direction, and criterion 3 asks for exit 5.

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
- Iteration delta (if iterating): Auto-iterate (round 2): rebuilding for the implementation-level findings — C5 Causal adequacy — Cover a kept split with one part already closed at `propose` and a second part that closes and becomes FX-ineligible afterward. I reproduced an empty gate result, `no_chosen_match` and exit 0 with the row pending, where the fresh review owes an FX warning, `full` and exit 5 for unchanged `a`. `src/autobook/pipeline/review_file.py:1370`, `src/autobook/pipeline/review_parser.py:954`; **The documentation claims more than the code does.** `docs/design/architecture/05-building-block-view.md:2000-2004` says an account "that was closed only since is judged, so that an `a` into it is refused". The split case above contradicts this. `.oss-scanner/threat_model.md:845-855` has the same gap: its exception names only an account that `propose` queued as not open, and in the split case `Assets:Deposit` was open then. The module docstring at `src/autobook/pipeline/review_file.py:11-12` is also out of date: it still says staging records the gate's result "and the file shows it".; **Two conditions of the new kept-edit filter are untested.** Each mutation below leaves all 600 tests green (`test_review_candidates`, `test_review_file_cases`, `test_fx_gate`, `test_review_file`), yet each brings back the wrong offer and the exit 0. The only test of this branch, `tests/test_review_candidates.py:2434`, covers a single account that is left out. Both cases use the split above:; **Case 8 is a dead end when the source account is no longer configured (minor).** The set-up is one candidate and a stored "destination currency unknown"; the source is then removed from the configuration and the destination's `open` names EUR. The `row.configured` condition at `src/autobook/pipeline/review_file.py:779-785` falls through to "a is refused, whatever the account: mark it s, or leave it at ?". The pre-fix code offered `m` here. Now `a` and `m` are both unavailable and the comment names no way to confirm the entry, although `_CONFIGURE` (`:168`) already has the wording. `docs/design/architecture/05-building-block-view.md:2095-2098` promises the `propose` way out without this exception. Removing the `row.configured` condition also leaves all 600 tests green, so no test covers this state.. Deferred, not addressed here: 6 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-31

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 4 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
