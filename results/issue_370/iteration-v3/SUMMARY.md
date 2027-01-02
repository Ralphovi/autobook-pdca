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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (28 of 304 failed), green with it
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — security-relevant paths touched and the threat model updated: src/autobook/pipeline/disposition.py src/autobook/pipeline
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review issue #370, which makes the current ledger and configuration determine a review row’s FX warning, match offer, and saved gate result.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines when a live FX change permits `m`, when it must refuse unchanged `a`, and what a reviewer should see in each case. `brief.md:9`, `docs/design/specs/review-file/v1.md:3073` |
| C2 Reproduction (red pre-fix) | PASS | With the production patch stashed, adding EUR to the destination left a stale FX warning and removing EUR left out the newly required warning. Both failures reproduced with two ordinary candidates. `tests/test_review_candidates.py:2243`, `tests/test_review_candidates.py:2276` |
| C3 Change | PASS | The review uses live FX eligibility to present and record its choices, and uses the staged queue reason to explain the last proposal. The matched account and split cases exercise all four corrected C231 assertions. `src/autobook/pipeline/review_file.py:1180`, `src/autobook/pipeline/review_file.py:1449`, `tests/review_file_cases.py:1032` |
| C4 Verification (red→green) | PASS | The independent Python 3.13 replay reproduced 28 failures in the 304-test bundle and passed 695 tests after restoration, including the review-file and FX suites. The frozen Python 3.14 gate passed and the container collected 5,060 tests. `gate-logs/C4-verify.log:1158`, `gate-logs/C4-ci.log:155`, `gate-logs/C4-testenv-collect.log:41` |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Make the new split exclusion enforceable when another part already had a passed-over FX leg. I staged a kept split with `Assets:Savings` closed and configured for EUR and GBP, then closed `Assets:Deposit` and switched it to GBP. The fresh review showed the Deposit FX leg and offered `full`, but unchanged `a` exited 0 and left the row pending. Case 4 requires exit 5. `brief.md:12`, `src/autobook/pipeline/review_file.py:1380`, `src/autobook/pipeline/review_parser.py:954` |
| T1 Structure | PASS | Review and handback use the same FX-leg evaluator, so the eligibility rules have one source and the ledger-package boundary is intact. `src/autobook/pipeline/review_file.py:1374`, `src/autobook/pipeline/review_parser.py:944` |
| T2 Shape | PASS | The threat model identifies the review-time baseline and the handback-time recheck. The changed-path check confirmed the model was updated with the pipeline and staging changes, and the staging tests exercise the added field’s validation. `.oss-scanner/threat_model.md:846`, `gate-logs/T2-threat-model.log:10`, `tests/test_staging.py:961` |
| T3 Runtime | PASS | The changed CLI flows ran with real Beancount, synthetic statements and file-backed staging for chart changes, source-currency changes and handback. `tests/test_review_candidates.py:2312`, `tests/test_review_candidates.py:2553` |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution gate owes its substantive audit at publish. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN [impl] | Preserve the no-change review for an already-staged kept edit and cover it with an upgrade test. On the same database, chart and configuration, upgrading changed a closed GBP destination from an empty gate, `no_chosen_match` and exit 0 on unchanged `a` to an FX warning, `full` and exit 5. The existing test stages the edit with the new code. `brief.md:15`, `src/autobook/staging.py:607`, `tests/test_review_candidates.py:2455` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm that sending users back to `propose` is acceptable when one ordinary candidate becomes eligible. The replay confirmed that both `a` and `m` are refused in the fresh review and the next proposal run matches the entry. `tests/test_review_candidates.py:2553` |

Formatting, lint, types, spelling, docs and the runtime licence scan passed independently. The broader local run passed 4,930 tests. All 118 remaining outcomes came from the sandbox denying loopback sockets in `tests/test_paperless.py:116`. Docker access was also denied locally, so the container import result comes from `gate-logs/C4-testenv-collect.log:41`. The frozen full gate ran the Paperless tests successfully. `gate-logs/C4-ci.log:155`

The prior-art check covered the affected file paths against merged PR file lists and searched closed unmerged PRs and rejected issues. It found the original FX and review work and the C231 audit, with no closed alternative for this fix. The open overlaps for #355, #361 and #364 correspond to the ordering conflicts in the brief. [Merged FX work](https://github.com/Ralphovi/autobook/pull/329), [merged review work](https://github.com/Ralphovi/autobook/pull/338), [C231 audit](https://github.com/Ralphovi/autobook/pull/347), [stale-gate follow-up](https://github.com/Ralphovi/autobook/issues/350), [#355 PR](https://github.com/Ralphovi/autobook/pull/377), [#361 PR](https://github.com/Ralphovi/autobook/pull/378), [#364 PR](https://github.com/Ralphovi/autobook/pull/379).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 370

One regression found, with a concrete failing case. The red→green evidence holds.

## Findings

- NEEDS-HUMAN [impl] — **A `propose` that changes nothing the review shows now makes `decide` refuse the whole file (exit 3); before the fix it exited 0.** `src/autobook/pipeline/disposition.py:726` puts the new `passed_over` legs into `proposals.fx_gate`. `classify_row` raises `revision` on any difference in that text (`src/autobook/staging.py:1537`), and `src/autobook/pipeline/review_parser.py:382` then refuses the file as stale. Reproduced in two ways on a pending row with a kept edit into a closed `Assets:Deposit`; the `review-file` output was saved with `a` and `Expenses:Food`:
  - *Currency changed while the account is closed.* Its `open` names EUR at `propose` and at `review-file`, then GBP, then `propose` runs again. Disposition, queue reason and held legs are the same, and a new review would show the same row. The revision still goes from 2 to 3, and `decide` says "the row was proposed again since this review; nothing was recorded". On the pre-fix source the revision stays 2 and `decide` exits 0 with the edit kept.
  - *First `propose` after the upgrade.* The stored value is `[]` from the old code and the ledger is unchanged. The result is the same: revision 2 to 3, exit 3. This breaks the contract in the `classify_row` docstring (`src/autobook/staging.py:1515`): "a row first gated after an upgrade, with nothing held, stays as it was".

  Every other decision in that file is lost with it. The patch itself says these legs "hold nothing and change no reason" (`docs/design/architecture/05-building-block-view.md:1923`), so they should not count for the revision: compare the held legs only. No test covers the revision here.

- NEEDS-HUMAN [human] — **Is the `passed_over` exception wanted?** The brief's invariant is that the comment, the offer and the record are the result in force. `src/autobook/pipeline/review_file.py:1383` leaves out a leg that the gate does hold now, if the last `propose` passed over it. For a kept edit into a closed GBP account the review shows no `FX gate:` comment and offers `no_chosen_match`. An unchanged `a` then exits 0 with "the FX-leg gate's result is not the one the review showed; review it again after `autobook propose`", and following that advice changes nothing while the account stays closed. `tests/test_review_candidates.py:2473` pins this. It is today's behaviour, and case 6 ("byte for byte") asks for it. But it costs a new marker in the stored format and a change to what `propose` writes, while the brief's scope is which result `review-file` uses. The alternative is to judge every proposed account, which gives the comment and exit 5, and to accept that one difference from case 6. That would also remove the cause of the first finding.

- Minor, no action required: dropping `not row.fx_legs` from the condition at `src/autobook/pipeline/review_file.py:778`, or the `gates=` update at `:1459`, leaves `test_review_candidates`, `test_review_file`, `test_fx_gate` and `test_staging` green (662 tests). I found no wrong outcome from either line as written.

## Attempted, could not refute

- **Red→green.** Re-run on a scratch copy with Python 3.14: 28 tests of `test_review_candidates.py` and `test_staging.py` fail on the pre-fix source, the same number as in `gate-logs/C4-verify.log`, and both files pass with the fix. The tests go through the real `propose`, `review-file` and `decide` commands. One test of `test_review_file_cases.py` failed in my copy only, because the copy lacked modules its collection step needs; the gate log shows that file green.
- **The findings of rounds 1 and 2.** An account closed and FX-ineligible since `propose`, the kept split with one part already closed, and case 8 with an unconfigured source all behave as asked. Mutating the new filter's conditions, or the `configured` condition, now fails tests.
- **Other states tried.** One entry booked since `propose` with the gate now holding the row; case 8 with a second entry added and with the entry deleted; a kept edit whose one entry does and does not move the typed account; a discarded destination closed since; a row with a NULL `fx_gate`; a kept edit on an unconfigured source. None gave a wrong offer or accepted an excluded leg, apart from the `passed_over` behaviour above.

<!-- pdca:leaf-complete -->

### Advisory — security-review

Attacker-reachable inputs this diff touches: none directly from a counterparty (no memo, FITID, IBAN, document or model text enters a changed line). It does touch ledger and configuration changes made between `propose`, `review-file` and `decide` (the accident and "other writers" causes), and the handed-back review file, through the recorded baseline `decide` compares with.

**No finding.** Nothing here needs a human decision.

What I checked, by reading the source and the frozen gate logs:

- **Approval without the user seeing the result: not reachable.** `review-file` now records the legs it computes (`src/autobook/pipeline/review_file.py:1446-1459`), and the `FX gate:` comment and the record are both written from that one `row.fx_legs` (`:872`, `:1115`). `decide` still runs the gate itself on the saved postings under its own ledger load (`src/autobook/pipeline/review_parser.py:944`) and refuses an excluded leg (`:956`). A wrong baseline can therefore turn a refusal into "left as it was", or the reverse, but cannot approve an excluded leg. The one newly accepted `a` is into a "destination currency unknown" account, which the file now shows.
- **Same inputs on both sides.** `review-file` and `decide` build the gate's accounts the same way: staging's held currencies, plus the configured ones, plus the chart (`src/autobook/pipeline/review_file.py:1421-1424`; `load_facts` in `src/autobook/pipeline/decide.py`).
- **Legs left out of the baseline.** A passed-over leg is hidden only while account, currency and result are identical and the account is still not open (`src/autobook/pipeline/review_file.py:1381-1386`). `decide` then finds a difference and leaves the row pending. Each account of a split is filtered separately, so a closed part does not hide another. A kept edit staged before this patch has no marker, so its leg is shown and `a` is refused: the safe direction.
- **Double booking beside a possible match.** `match_held` still refuses every create in `decide`, whatever the new legs say. Where the gate no longer holds the row, `m` is withdrawn and the comment points to `propose`, or to the configuration first (`src/autobook/pipeline/review_file.py:771-782`).
- **Pre-marking.** `gates.fx_leg` is recomputed with the legs, and stays unset where staging has no result (`:1451`). `may_premark` also bars any row with a leg (`:432`), so the change cannot pre-mark a row the gate holds.
- **Stored value.** `passed_over` must be a real boolean, and any other value is an error, not "no leg held" (`src/autobook/staging.py:616-635`). `load_fx_gate` excludes the marked legs, so its callers in `disposition.py` do not take them for held ones.
- **Row forgery, privacy, money.** Account, currency and result still pass through the existing escaping when written. No new log, model or network path. Amounts stay integer cents; the placeholder amount `1` (`src/autobook/pipeline/review_file.py:1373`) only makes the gate judge the account and is never booked.
- **Tests cover the harmful cases, not only the friendly path.** They include `a` into an account excluded since, closed since, or given two currencies; the same for a split part; a kept split with one closed part; `a` and `m` refused with one unconfirmed entry; and a malformed `passed_over`.

Evidence limits: I could not run the ledger-backed tests, because `beancount` is not installed in this sandbox. For test results I rely on `gate-logs/C4-ci.log` (5048 passed) and `gate-logs/C4-verify.log` (28 of 304 red without the fix, all 304 green with it). No suspected finding is left unconfirmed by this.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C5 Causal adequacy — Make the new split exclusion enforceable when another part already had a passed-over FX leg. I staged a kept split with `Assets:Savings` closed and configured for EUR and GBP, then closed `Assets:Deposit` and switched it to GBP. The fresh review showed the Deposit FX leg and offered `full`, but unchanged `a` exited 0 and left the row pending. Case 4 requires exit 5. `brief.md:12`, `src/autobook/pipeline/review_file.py:1380`, `src/autobook/pipeline/review_parser.py:954`
- [ ] T5 Judgment — Preserve the no-change review for an already-staged kept edit and cover it with an upgrade test. On the same database, chart and configuration, upgrading changed a closed GBP destination from an empty gate, `no_chosen_match` and exit 0 on unchanged `a` to an FX warning, `full` and exit 5. The existing test stages the edit with the new code. `brief.md:15`, `src/autobook/staging.py:607`, `tests/test_review_candidates.py:2455`
- [ ] Validation — fitness-to-purpose — Confirm that sending users back to `propose` is acceptable when one ordinary candidate becomes eligible. The replay confirmed that both `a` and `m` are refused in the fresh review and the next proposal run matches the entry. `tests/test_review_candidates.py:2553`
- [ ] **A `propose` that changes nothing the review shows now makes `decide` refuse the whole file (exit 3); before the fix it exited 0.** `src/autobook/pipeline/disposition.py:726` puts the new `passed_over` legs into `proposals.fx_gate`. `classify_row` raises `revision` on any difference in that text (`src/autobook/staging.py:1537`), and `src/autobook/pipeline/review_parser.py:382` then refuses the file as stale. Reproduced in two ways on a pending row with a kept edit into a closed `Assets:Deposit`; the `review-file` output was saved with `a` and `Expenses:Food`:
- [ ] **Is the `passed_over` exception wanted?** The brief's invariant is that the comment, the offer and the record are the result in force. `src/autobook/pipeline/review_file.py:1383` leaves out a leg that the gate does hold now, if the last `propose` passed over it. For a kept edit into a closed GBP account the review shows no `FX gate:` comment and offers `no_chosen_match`. An unchanged `a` then exits 0 with "the FX-leg gate's result is not the one the review showed; review it again after `autobook propose`", and following that advice changes nothing while the account stays closed. `tests/test_review_candidates.py:2473` pins this. It is today's behaviour, and case 6 ("byte for byte") asks for it. But it costs a new marker in the stored format and a change to what `propose` writes, while the brief's scope is which result `review-file` uses. The alternative is to judge every proposed account, which gives the comment and exit 5, and to accept that one difference from case 6. That would also remove the cause of the first finding.
- [ ] **The computation the brief points Do to breaks criterion 6 on rows whose destination was discarded.** The brief says `_confirming` "already computes the current result". It computes it from `row.splits` / `row.destination` only (`review_file.py:1340-1344`).
- [ ] **Direction 1 with ONE ordinary candidate is not covered, and there the fix leaves neither `a` nor `m`.** Every criterion uses two candidates. With one, `propose` stores `match_held = 1` (probe: "destination currency unknown", `match_held` 1), and `decide` refuses any create on such a row whatever the gate says (`review_parser.py:997-998`).
- [ ] **The first defect bullet names a symptom that the scope then keeps.** The defect is that the review "still says 'destination currency unknown'". Scope puts "the queue reason in the review, which stays staging's" out of scope.
- [ ] **Criterion 5 cannot be met by the route the criterion prescribes.** The header requires all cases "Through `autobook propose`, a change of the chart or the configuration, `review-file` and `decide`".
- [ ] `src/autobook/pipeline/review_file.py:1371`: where the destination's currencies change **and** the account is no longer open on the row's date, the review still shows no gate result, and `a` is left out with exit 0. That is the symptom of the second direction, and criterion 3 asks for exit 5.
- [ ] T5 Judgment — Decide whether to retain proposal-time availability per split part or relax byte-for-byte compatibility for already-closed kept parts. Both histories produced the same staged split, reason, FX result and revision, so the review lacks the historical fact needed to satisfy both outcomes. `src/autobook/pipeline/disposition.py:755`, `src/autobook/pipeline/disposition.py:800`, `src/autobook/pipeline/review_file.py:1370`
- [ ] **The round-1 defect (exit 0 where case 3 wants exit 5) remains for a row with a kept edit that `propose` queued as `account-not-open`.** `src/autobook/pipeline/review_file.py:1370-1377` leaves out every account that is closed now and has no stored leg. Staging records only the code `account-not-open`, not which account it was about. Two cases reproduced, each with two ordinary candidates:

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
- Iteration delta (if iterating): Auto-iterate (round 3): rebuilding for the implementation-level findings — C5 Causal adequacy — Make the new split exclusion enforceable when another part already had a passed-over FX leg. I staged a kept split with `Assets:Savings` closed and configured for EUR and GBP, then closed `Assets:Deposit` and switched it to GBP. The fresh review showed the Deposit FX leg and offered `full`, but unchanged `a` exited 0 and left the row pending. Case 4 requires exit 5. `brief.md:12`, `src/autobook/pipeline/review_file.py:1380`, `src/autobook/pipeline/review_parser.py:954`; T5 Judgment — Preserve the no-change review for an already-staged kept edit and cover it with an upgrade test. On the same database, chart and configuration, upgrading changed a closed GBP destination from an empty gate, `no_chosen_match` and exit 0 on unchanged `a` to an FX warning, `full` and exit 5. The existing test stages the edit with the new code. `brief.md:15`, `src/autobook/staging.py:607`, `tests/test_review_candidates.py:2455`; **A `propose` that changes nothing the review shows now makes `decide` refuse the whole file (exit 3); before the fix it exited 0.** `src/autobook/pipeline/disposition.py:726` puts the new `passed_over` legs into `proposals.fx_gate`. `classify_row` raises `revision` on any difference in that text (`src/autobook/staging.py:1537`), and `src/autobook/pipeline/review_parser.py:382` then refuses the file as stale. Reproduced in two ways on a pending row with a kept edit into a closed `Assets:Deposit`; the `review-file` output was saved with `a` and `Expenses:Food`:. Deferred, not addressed here: 5 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-31

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 4 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
