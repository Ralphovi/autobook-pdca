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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (15 of 209 failed), green with it
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: unverifiable — security-relevant paths changed without a threat-model update: src/autobook/pipeline/review_file.py — decide at sign-off
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Issue #370 makes the current ledger and configuration determine the FX-leg comment, offer and gate result recorded by `review-file`.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | Both directions of the stale-gate defect have observable acceptance criteria, including the approved pause for a released single candidate and the continued use of staging's queue reason. `brief.md:9`, `brief.md:25`, `brief.md:39` |
| C2 Reproduction (red pre-fix) | PASS | With the production changes stashed and the bundle tests retained, 15 of 209 tests failed on review output and decision behavior, including stale offers in both directions. `tests/test_review_candidates.py:2697`, `tests/test_review_candidates.py:2718`, `gate-logs/C4-verify.log:562` |
| C3 Change | PASS | The patch stays within review-time FX decisions and their conformance coverage. Review persistence still writes the review record, so proposal and queue state remain under `propose`. `src/autobook/pipeline/review_file.py:1186`, `src/autobook/pipeline/review_file.py:1511` |
| C4 Verification (red→green) | PASS | The same bundle went from 15 failures to 209 passes locally after restoring the fix. The frozen logs show successful full CI and test-environment collection. `gate-logs/C4-verify.log:582`, `gate-logs/C4-ci.log:184`, `gate-logs/C4-testenv-collect.log:41` |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Cover a destination that closes and becomes FX-ineligible after `propose`. A fresh review omits the excluded leg and returns `no_chosen_match`, so unchanged `a` exits 0 and leaves the row pending where the live exclusion calls for exit 5. `src/autobook/pipeline/review_file.py:1371`, `src/autobook/pipeline/review_parser.py:944`, `src/autobook/pipeline/review_parser.py:954` |
| T1 Structure | PASS | The review consumes the existing FX gate and ledger contracts through the normal staging and renderer entry point, keeping the currency rules in one place. `src/autobook/pipeline/review_file.py:1379`, `src/autobook/pipeline/review_file.py:1418`, `src/autobook/pipeline/review_file.py:1506` |
| T2 Shape | NEEDS-HUMAN | Decide whether the threat model should document the review-time chart and configuration as the source of the saved FX baseline. That baseline determines whether an unchanged approval is refused or left pending. `.oss-scanner/threat_model.md:837`, `gate-logs/T2-threat-model.log:10` |
| T3 Runtime | PASS | A CLI review reuses the already-loaded chart and currency facts, with gate work bounded by the proposed postings or stored legs of each listed row. `src/autobook/pipeline/review_file.py:1365`, `src/autobook/pipeline/review_file.py:1415`, `src/autobook/pipeline/review_file.py:1440` |
| T4 Contribution | N/A | The PR description is drafted after Check. The contribution check audits the commit message and PR description at publish. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | PASS | C231 exercises genuinely matched rows with both proposed shapes, and the released single-candidate test checks the refusal of both marks and the next automatic match. `tests/test_review_candidates.py:2789`, `tests/test_review_candidates.py:2854`, `tests/review_file_cases.py:1032` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm that the review-time FX offer and the instruction to rerun `propose` for a released single candidate fit the operator's workflow. Until that rerun, neither `a` nor `m` can resolve the row. `tests/test_review_candidates.py:2854`, `tests/test_review_candidates.py:2876` |

### Evidence

- **Remaining case.** Start with the two-candidate synthetic setup and an EUR-only destination in `tests/test_review_candidates.py:2668`. After `propose` records an empty gate, change that destination's `open` to GBP only and close it before the statement line's date. Run `review-file`, then mark the row `a` with its proposed destination unchanged and run `decide --from` on the saved file. On the patched target, the review recorded an empty gate and `no_chosen_match`. Both normal `decide` and `decide --check` exited 0 with a changed-gate notice. The saved decision run left staging and the ledger unchanged. The existing closure test starts with a stored FX leg, which bypasses the condition that drops the newly excluded destination in this case. `tests/test_review_candidates.py:2888`, `src/autobook/pipeline/review_file.py:1367`
- **Verification environment.** The disposable target matched the supplied patch, and the red/green rerun used Python 3.13 with cached project dependencies. Ruff format and lint, targeted mypy, docs, spelling and the runtime licence scan passed. The broader local suite passed 4,915 tests. Its 118 Paperless failures and setup errors all came from denied socket operations, and Docker socket access was denied as well. Host collection found 5,048 tests with the optional Fava module skipped, and the frozen test-environment log independently confirms 5,048 collected. The frozen Python 3.14 CI run included Fava and passed 5,036 tests. The bundle's frozen red and green runs were on the host. `gate-logs/C4-testenv-collect.log:41`, `gate-logs/C4-ci.log:154`, `gate-logs/C4-verify.log:18`
- **Prior art.** Checked main's merged history for all six changed paths and for `review_parser.py`. The repository search returned zero closed unmerged PRs. Open PRs #377–#379 share the architecture chapter and edit different hunks. The known review work is merged in #338, and #350 still tracks the C231 defect. [Merged PR #338](https://github.com/Ralphovi/autobook/pull/338), [tracker #350](https://github.com/Ralphovi/autobook/issues/350), [open PR #377](https://github.com/Ralphovi/autobook/pull/377), [open PR #378](https://github.com/Ralphovi/autobook/pull/378), [open PR #379](https://github.com/Ralphovi/autobook/pull/379)

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — issue 370

Result: the red→green evidence holds, and the fix holds for the eight cases of the brief. One narrow input still gives the old behaviour. All runs were on a scratch copy of the target (beancount 3.2.3); "pre-fix" is the base `review_file.py` under the new tests.

## Finding

- NEEDS-HUMAN [human] — `src/autobook/pipeline/review_file.py:1371`: where the destination's currencies change **and** the account is no longer open on the row's date, the review still shows no gate result, and `a` is left out with exit 0. That is the symptom of the second direction, and criterion 3 asks for exit 5.
  - **Failing case (run):** a rule with `auto = false` into `Assets:Deposit` (`open … EUR`), two ordinary entries, one line of 5 January; `propose` stores `[]`. Then the `open` names `GBP` (or no currency) and `2026-01-01 close Assets:Deposit` is added. `review-file` shows no `FX gate:` comment and offers `no_chosen_match`. `a` gives exit 0 and "left as it was, the FX-leg gate's result is not the one the review showed". The same happens with `Assets:Savings`, closed, once the configuration lists GBP for it.
  - **Cause:** `_legs_now` leaves out an account that is not open unless a stored leg names it, but `decide` gates it anyway and compares the results first (`src/autobook/pipeline/review_parser.py:954`).
  - **Impact is low:** nothing is booked, pre-fix code does the same, and ch.5 states the rule (`docs/design/architecture/05-building-block-view.md:2009`).
  - **Why a human decides:** the filter is there for case 6. A kept edit into an account closed before `propose` must keep its review unchanged. That row has the same mismatch with no change at all: `a` gives exit 0 and advises another `propose`, which changes nothing (also on pre-fix code). So the brief's "`decide` no longer finds a difference" is not true of accounts that are not open. Accept this as a known limit, or open a follow-up that has `decide` check "not open" before it compares the gate results.

## Attempted and not refuted

- **Red→green evidence.** Reproduced: 15 tests of `tests/test_review_candidates.py` fail on pre-fix code, the same 15 as in `gate-logs/C4-verify.log`, and pass with the fix. They run the real `propose`, `review-file` and `decide` commands. Only the C231 test sets staging with SQL, as the brief allows. `test_an_account_closed_since_propose_is_still_gated` (`tests/test_review_candidates.py:2888`) and `test_an_account_propose_left_out_of_the_gate_stays_out` (`:2900`) pass before the fix too: they are guards, not evidence. The second does not mark the row `a`, so it does not show the mismatch above.
- **Case 6, no change since `propose`.** I logged every call in which `_legs_now` differs from the stored legs, order included, over the whole suite (5033 passed, 16 skipped). It differed in 15 tests, each of which changes the chart or configuration after `propose`, or sets a proposal with SQL.
- **One candidate that section 7 only offers** (an entry that also moves GBP, or one into an account with two currencies), gate released (`review_file.py:782`). The offer becomes `fx_confirmation`, the comment names the `m` line, `m` is accepted and `a` refused. No dead end.
- **One candidate, gate released, then the entry deleted or a second one booked** (`review_file.py:782`). The comment sends the user to `propose`. With a second entry, the next `propose` stores an ordinary ambiguous row.
- **A destination typed over and kept, then a review without `propose`.** The result is the same as on pre-fix code.

## Known limit, no action asked

- `src/autobook/pipeline/review_file.py:1375`: a discarded split is gated again only on the accounts its stored legs name. With a split into `Assets:Savings` and `Assets:Deposit`, where `Deposit` gains EUR and `Savings` gains GBP after `propose`, the review shows no gate result, while the next `propose` holds `Savings`. Staging does not keep the discarded parts, the brief decided on this rule, and the row shows `(none)`, so it cannot be approved without typing an account.

<!-- pdca:leaf-complete -->

### Advisory — security-review

**Attacker-reachable inputs this diff touches:** none directly. The gate reads the chart of accounts from the loaded ledger (trusted after the load guards, but it can be saved at any time: threat model, entry point 4), the configuration, and the currencies staging holds from admitted OFX statements (entry point 1). No memo, payee, paperless or model text reaches a changed line.

## Findings

**No security finding.** Nothing needs a human decision from this lens.

## What was checked

I ran the patched code in a scratch copy with Beancount 3.2.3 and synthetic data: six probes of my own, plus the review-candidate, gate and review-file tests. 599 passed and 1 failed. The failure is `test_every_case_of_the_specification_is_tested_or_on_record_why_not`, whose inner collection of all tests hit 24 errors in my partial copy. It is not evidence against the patch: the full run in `gate-logs/C4-ci.log` has 5036 passed.

- **Booking without approval, or a stale gate result trusted:** not reachable. `review-file` only chooses what to show and record. `decide` gates the saved postings again on its own ledger load (`src/autobook/pipeline/review_parser.py:944`).
  - Changing `open` from EUR to GBP, or to no currency, after the review leaves an unchanged `a` pending.
  - So does the reverse change, from no currency to EUR.
- **Double-booking when the gate lets a row go:** with `match_held` set, `a` is still refused with exit 5, also with an expense account typed over it (`review_parser.py:997`). That holds if the entry was deleted, or a second one added, before the review. The new comment (`src/autobook/pipeline/review_file.py:782`) offers no create.
- **`m` or `a` newly accepted when the gate now holds the row:** `m` still needs the user's mark on a shown entry. An unchanged `a` on "destination currency unknown" is accepted only with the `FX gate:` comment above the row, as the brief decided. An excluded leg is refused with exit 5.
- **Shown against recorded:** the comment and `gate_results` are both written from the one replaced `fx_legs` (`review_file.py:1444`), and account names still go through the existing escaping.
- **Pre-marking:** `gates.fx_leg` is still computed from the stored result (`review_file.py:1188`), but this fails safe. A newly held row is barred by `bool(row.fx_legs)` (`review_file.py:435`), and a released row stays unmarked until the next `propose`.
- **Money, privacy, resources:** amounts stay integer cents. The literal `1` for a row without a proposal (`review_file.py:1375`) only makes the leg non-zero and is never shown or stored. There is no new log, network or model path, and the added work is one pass over each row's postings.
- **Tests:** they cover the harmful cases, not only the friendly path: refused `m`, refused `a` on both excluded results, splits, a matched row, one waiting candidate, and a source that is not configured.

## Notes, no action asked

- `review_file.py:1371`: if an account with no stored leg has since been closed before the row's date **and** its `open` no longer names a currency, the review records no gate result while `decide` finds one. An unchanged `a` is then left pending with exit 0, not refused as "not open". Nothing is approved, so this is a question of message accuracy, not security.
- T2 (threat model not updated): I found no sentence in `.oss-scanner/threat_model.md` that this patch makes false, and no trust boundary or must-hold property moves. Its *Review file* entry could say that `review-file` now runs the gate too, but that is optional.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C5 Causal adequacy — Cover a destination that closes and becomes FX-ineligible after `propose`. A fresh review omits the excluded leg and returns `no_chosen_match`, so unchanged `a` exits 0 and leaves the row pending where the live exclusion calls for exit 5. `src/autobook/pipeline/review_file.py:1371`, `src/autobook/pipeline/review_parser.py:944`, `src/autobook/pipeline/review_parser.py:954`
- [ ] T2 Shape — Decide whether the threat model should document the review-time chart and configuration as the source of the saved FX baseline. That baseline determines whether an unchanged approval is refused or left pending. `.oss-scanner/threat_model.md:837`, `gate-logs/T2-threat-model.log:10`
- [ ] Validation — fitness-to-purpose — Confirm that the review-time FX offer and the instruction to rerun `propose` for a released single candidate fit the operator's workflow. Until that rerun, neither `a` nor `m` can resolve the row. `tests/test_review_candidates.py:2854`, `tests/test_review_candidates.py:2876`
- [ ] `src/autobook/pipeline/review_file.py:1371`: where the destination's currencies change **and** the account is no longer open on the row's date, the review still shows no gate result, and `a` is left out with exit 0. That is the symptom of the second direction, and criterion 3 asks for exit 5.
- [ ] T2 security-relevant change also updates the threat model unverifiable — security-relevant paths changed without a threat-model update: src/autobook/pipeline/review_file.py — decide at sign-off
- [ ] **The computation the brief points Do to breaks criterion 6 on rows whose destination was discarded.** The brief says `_confirming` "already computes the current result". It computes it from `row.splits` / `row.destination` only (`review_file.py:1340-1344`).
- [ ] **Direction 1 with ONE ordinary candidate is not covered, and there the fix leaves neither `a` nor `m`.** Every criterion uses two candidates. With one, `propose` stores `match_held = 1` (probe: "destination currency unknown", `match_held` 1), and `decide` refuses any create on such a row whatever the gate says (`review_parser.py:997-998`).
- [ ] **The first defect bullet names a symptom that the scope then keeps.** The defect is that the review "still says 'destination currency unknown'". Scope puts "the queue reason in the review, which stays staging's" out of scope.
- [ ] **Criterion 5 cannot be met by the route the criterion prescribes.** The header requires all cases "Through `autobook propose`, a change of the chart or the configuration, `review-file` and `decide`".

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
- Iteration delta (if iterating): Auto-iterate (round 1): rebuilding for the implementation-level findings — C5 Causal adequacy — Cover a destination that closes and becomes FX-ineligible after `propose`. A fresh review omits the excluded leg and returns `no_chosen_match`, so unchanged `a` exits 0 and leaves the row pending where the live exclusion calls for exit 5. `src/autobook/pipeline/review_file.py:1371`, `src/autobook/pipeline/review_parser.py:944`, `src/autobook/pipeline/review_parser.py:954`; T2 Shape — Decide whether the threat model should document the review-time chart and configuration as the source of the saved FX baseline. That baseline determines whether an unchanged approval is refused or left pending. `.oss-scanner/threat_model.md:837`, `gate-logs/T2-threat-model.log:10`. Deferred, not addressed here: 5 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-31

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 4 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
