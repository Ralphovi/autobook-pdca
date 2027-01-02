# Result — issue 364 / hold-the-other-currency-side-of-an-fx-leg

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: When the FX-leg gate holds a line because it moves money into another imported account in another currency, the line on that other account stays an ordinary `create`. Reproduced on `main`: a rule books a -100.00 EUR line into a GBP source, which makes it `out_of_scope`; the +85.00 GBP line there is `create` to `Income:Salary`, and an `a` approves it. The user is told to book the EUR line by hand, that booking covers both sides, and the GBP line is then booked a second time as income. The pairing looks only for lines of the same currency and the exact amount (`src/autobook/pipeline/correlator.py:514-576`).
- Success criterion: Through `autobook propose`, on synthetic statements of a EUR source A and a GBP source G:
  1. A line of A that a deciding rule leads into G (`out_of_scope`), and an opposite-signed GBP line of G within ±5 days that a rule books to an income account: the GBP line is `queue`, "counterpart not bookable", and keeps its proposed account. So is one that no rule proposes anything for, in place of "no-match".
  2. The same where only a guess leads the line of A into G ("possible FX leg"), and where validation discarded G as its destination because G's `open` names GBP only.
  3. **Every** opposite-signed line of G in the window is queued, not only one, but for the rows under *Which lines stay as they are*.
  4. The held line may itself belong to a source with several currencies: a GBP line of such a source that a rule leads into the EUR source B holds the opposite-signed EUR lines of B in the same way. So does a EUR line of that source led into B, at any amount: -100.00 holds a +98.00 of B.
  5. Not queued: a line of G with the same sign, one 6 days away, and one of another imported account that no held leg names. For a split of A into the EUR source B (not held) and G (held), a line of B at another amount than its part stays `create`, and one of exactly that amount is queued as today.
  6. The GBP line is staged first as `create` and the EUR statement comes later: the next `propose` queues it under a new revision. Once the rule no longer leads into G, the next `propose` makes it `create` again.
  7. No pair is made and no amount is compared across currencies: neither row gets a reservation in `transfers_pending`, and the line of A keeps the disposition and reason it has today.
  8. Both sides ruled: a line of A into G and an opposite-signed line of G into A are both `out_of_scope` today, and both stay so and stay counted.
  9. A line of G that is half of a same-currency transfer with a third source B2 (GBP): neither side's reason changes where the pairing has queued the line of G ("pending transfer"), and its other side in B2 stays `create`. Where the line of G is the side the pairing would keep, it is "counterpart not bookable" and reserves nothing, and its other side stays "pending transfer".
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: Queue the lines of an imported account that may be the other side of a line the FX-leg gate holds, in the same currency or another, when `propose` runs. / out of scope: pairing or booking a transfer of two currencies; queueing the lines **of** a source with several currencies, which are all queued already (as the held side they count, case 4); approved rows, which no run changes; the check that an approval saved earlier fails at apply (#38, #348); the review of `out_of_scope` rows (#375); a new queue reason or comment.

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: likely-fix
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (17 of 302 failed), green with it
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

Review issue #364, which queues possible counterparts of held FX legs during `autobook propose` so they stay out of automatic booking.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief turns proposal 0005’s double-booking rule into observable outcomes, with a five-day window, mixed-sign splits, and a later arrival that must revise the earlier proposal. `docs/design/proposals/draft/0005-beancount-ledger.md:1261`, `brief.md:7` |
| C2 Reproduction (red pre-fix) | PASS | With the production change stashed and the regression tests retained, the £85 receipt was proposed as income beside the held €100 debit. Seventeen of the 302 tests failed. `tests/test_fx_gate.py:3175`, `review-red.log:521` |
| C3 Change | PASS | The new disposition applies to eligible pending proposals and keeps the proposed account visible with the established queue reason. `src/autobook/pipeline/disposition.py:1503`, `tests/test_fx_gate.py:3175`, `tests/test_fx_gate.py:3331` |
| C4 Verification (red→green) | PASS | All 302 FX tests passed after restoring the patch. Frozen CI records 5,019 passing tests and the container gate collected 5,031 tests. `review-green.log:6`, `gate-logs/C4-ci.log:154`, `gate-logs/C4-testenv-collect.log:41` |
| C5 Causal adequacy | PASS | A held leg’s net direction catches the true candidate in a mixed-sign split, and applying the hold after pairing keeps one-way same-currency counterparts queued even when the affected reservation is dropped. `tests/test_fx_gate.py:3248`, `tests/test_fx_gate.py:3390`, `src/autobook/pipeline/disposition.py:1531` |
| T1 Structure | PASS | Proposal disposition is where the held-leg evidence and the completed pairing are both available, so the booking decision can be made in the same staging transaction. `src/autobook/pipeline/disposition.py:502`, `src/autobook/pipeline/disposition.py:570`, `src/autobook/pipeline/disposition.py:1531` |
| T2 Shape | PASS | The transfer integrity threat and scanner model both document the new hold, including its effect on the risk of a second create. The frozen path check passed and I confirmed the touched files locally. `docs/design/architecture/14-threat-model.md:90`, `.oss-scanner/threat_model.md:710`, `gate-logs/T2-threat-model.log:10` |
| T3 Runtime | PASS | A statement arriving later gives the pending receipt a new revision, and the next proposal run releases it once the rule leads elsewhere. `tests/test_fx_gate.py:3283`, `src/autobook/cli.py:588` |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution gate deferred its substantive audit to the required publish rerun. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN | Confirm merged and closed or rejected work for the affected paths — the brief records a path-based search and cites #128 and #335, and the disposable target supplies only one synthetic commit for corroboration. `brief.md:29` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether showing “counterpart not bookable” on every eligible receipt in the five-day window gives reviewers enough information to handle unrelated receipts alongside the manual transfer. I observed the £85 receipt marked `?` with its proposed account and that reason. `tests/test_fx_gate.py:3181`, `docs/design/architecture/05-building-block-view.md:1017` |

### Gate and review evidence

- The direct red and green runs used Python 3.13 with cached project dependencies. I restored the production change and compared the target diff byte-for-byte with `patch.diff`. The failing assertions and test counts agreed with the frozen verification run. `gate-logs/C4-verify.log:16`, `gate-logs/C4-verify.log:539`
- The local Ruff format and lint checks, mypy, typos, documentation checks, and 52 licence-checker unit tests passed. The frozen nox gate also inspected 14 installed runtime distributions and reported zero licence problems. `gate-logs/C4-ci.log:165`, `gate-logs/C4-ci.log:184`
- The broader local test run passed 4,898 tests. All 118 unsuccessful results came from the sandbox denying socket creation in the Paperless tests. These tests passed in the frozen CI run. `tests/test_paperless.py:116`, `tests/test_paperless.py:788`, `review-suite.log:4442`, `gate-logs/C4-ci.log:103`
- Local pytest collection found 5,031 tests and skipped the optional Fava module. Docker access was denied in the review sandbox. The frozen container log records its image build and collection over the whole suite. `tests/ledger/test_fava.py:43`, `gate-logs/C4-testenv-collect.log:10`
- In a second synthetic proposal I observed that a held ledger candidate on its own left the £85 receipt eligible to create. The row with the candidate waited for confirmation. `src/autobook/pipeline/disposition.py:537`, `src/autobook/pipeline/disposition.py:1413`

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — issue 364

**Result: I could not refute the fix.** One scope question for the human. No implementation defect found.

## For the human

- NEEDS-HUMAN [human] — `src/autobook/pipeline/disposition.py:572`: **an *approved* FX leg does not hold its other side, so that line is still a plain `create`.** `_other_sides` only gets rows from `gate_held`, which is built from the open (pending) rows.
  - Case I ran: G's `open` names `EUR,GBP` and G is not configured. A's -100.00 EUR line to G is queued as "destination currency unknown", and `a` approves it (allowed today). G is then configured and its +85.00 GBP statement arrives. `INCOMING ONE` is `create` to `Income:Salary`.
  - The result is the same with and without the patch, so this is not a regression. The brief's scope covers lines "the FX-leg gate holds", and an approved row is not held.
  - Its *Invariant to restore* is wider, though ("no line is proposed as a create while the evidence at hand says…"). `.oss-scanner/threat_model.md:720-721` says such a row "stays approved", but not that its other side stays a create.
  - Decision: accept this as a limit and track it (for example with #38), or widen the scope. I suggest a follow-up issue, not another round on this patch.

## Attempted and not refuted

- **Red→green evidence.** I re-ran `tests/test_fx_gate.py` in scratch copies of the target with beancount 3.2.3. With the fix, 302 passed. With only `disposition.py` reverted, 17 failed and 285 passed, the same 17 tests as in `gate-logs/C4-verify.log`. The tests call the real `autobook propose` and `decide` commands and read staging with SQL; nothing is mocked.
- **The iteration 2 finding (direction of the leg), `src/autobook/pipeline/disposition.py:1419-1420`.** Fixed. The requested case is there (15.00 food / -5.00 G, with -4.00 and +4.00 GBP), plus a split with two parts into G and the fallback for a kept leg without postings. Going back to the row's sign, removing the fallback, or summing all postings each makes a test fail.
- **The iteration 1 finding (the hold releases a reserved line), `src/autobook/pipeline/disposition.py:1531-1535`.** Fixed. The hold runs after the pairing has settled, and the one-way shape is tested with an income rule and with no rule.
- **Random comparison with the hold on and off.** 400 generated worlds (A, B, G, M; random order, currencies, rules, guesses and splits; no approved rows, kept edits or ledger entries). 535 rows changed, in 297 worlds. Every changed row was in a held leg's account with the right direction, had been a create or had no proposal, and became "counterpart not bookable". No such line stayed a `create`, no other row changed, and the only reservations lost were those of newly held rows.
- **Mutations of the new code.** 9 of 12 made a test fail. The three that survived:
  - Dropping the `excludes` filter (`:1414`) and dropping `- approved` (`:1532`) look equivalent: a source account always has a known currency, and a reason for an approved row is never written.
  - Computing `kept` after the hold instead of before it (`:1531`) is a small test gap. By reading, it only matters for a row with a kept edit that already has another pairing reason, which would lose the extra "pending transfer" text. Not worth a round.

## Observation, no action asked

- `src/autobook/pipeline/disposition.py:1421-1426`: the hold does not end once the user has booked the transfer by hand. With the hand-written entry in the ledger, A's line stays `out_of_scope`, and an unrelated +40.00 GBP line of G in the window stays "counterpart not bookable" on the next `propose` (it was `create` before the patch). This is the safe direction and follows the brief's "every" line; `a` still approves the line. It may matter for #375, which is to review `out_of_scope` rows.

<!-- pdca:leaf-complete -->

### Advisory — security-review

**Attacker-reachable inputs this diff touches:** OFX line amount, date, currency and source account (threat model input 1), directly in `_other_sides`. The memo is touched only indirectly: it picks the rule or guess, so it decides which rows the FX-leg gate holds. Model output (input 7) can do the same through a guess.

**Result: no finding.**

What I checked, all in `src/autobook/pipeline/disposition.py` unless noted:

- **Booking without approval, or a hold lifted: none found.** The new step only turns a row that has no reason into `queue` (`:1532-1535`). It never creates a proposal, removes a reason, or changes an approved or matched row. A crafted memo that lands on a rule into G can therefore only send more of G's lines to review. That is a nuisance, and it fails safe.
- **Transfer booked from both statements (High class): closed for the reported case.** The iteration 1 regression does not return. The hold comes after the pairing has settled, so the same-currency line that a newly queued row would have reserved stays "pending transfer", although the reservation itself is dropped (`:1532-1542`). `tests/test_fx_gate.py:3373` covers the one-way shape, with an income rule and with no rule.
- **Direction of the leg (iteration 2 defect): fixed.** The sign now comes from the net amount posted into the leg's account, with the opposite of the line's sign as fallback where a kept leg has no postings (`:1418-1420`). Tests are at `tests/test_fx_gate.py:3231` and `:3252`.
- **User skips the held line.** `_other_sides` reads only pending and approved rows, so a skipped held row could have released its other side. It does not: by the documented design, `propose` returns skipped rows to `pending` before it decides anything.
- **Old review files.** `CLASSIFIER_VERSION` is raised (`:172`), and a changed row gets a new revision, asserted at `tests/test_fx_gate.py:3283`.
- **Money and currency.** The comparison uses integer cents and only their sign. There is no float, no rate and no cross-currency amount comparison.
- **Privacy.** No memo, IBAN or account name reaches a new log, error, model call or stored field. The reason is an existing fixed text. The test data is invented.
- **Crash or exhaustion from a statement.** The window test subtracts two dates, so it cannot overflow near the calendar limits. Cost grows as held rows times lines of the target account: 4,000 by 4,000 took about 1.4 s in my probe, which is not disproportionate.
- **Attacker-reachable test coverage.** The tests cover the hostile or accidental shapes as well as the friendly path: lines in either order, same sign, outside the window, mixed-sign splits, and an already approved other side.

Remaining limits are documented in the patch's threat-model text and are not findings: a row approved before the held line arrived stays approved, and apply does not run the gate yet (#38).

**Basis.** I did not re-run the test suite, because `beancount` is not installed here. Test results are from the frozen logs: `C4-verify` is red without the fix (17 of 302 failed) and green with it, and `C4-ci` shows 5019 passed. I ran `_other_sides` alone on synthetic rows, with the missing third-party imports stubbed. It returned the expected lines for a whole payment, a negative split part, a leg without postings, a line 6 days away and a leg of unknown currency.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] T5 Judgment — Confirm merged and closed or rejected work for the affected paths — the brief records a path-based search and cites #128 and #335, and the disposable target supplies only one synthetic commit for corroboration. `brief.md:29`
- [x] Validation — fitness-to-purpose — Decide whether showing “counterpart not bookable” on every eligible receipt in the five-day window gives reviewers enough information to handle unrelated receipts alongside the manual transfer. I observed the £85 receipt marked `?` with its proposed account and that reason. `tests/test_fx_gate.py:3181`, `docs/design/architecture/05-building-block-view.md:1017`
- [x] `src/autobook/pipeline/disposition.py:572`: **an *approved* FX leg does not hold its other side, so that line is still a plain `create`.** `_other_sides` only gets rows from `gate_held`, which is built from the open (pending) rows.
- [x] **Criteria 3 and 7 contradict each other when both sides of the conversion are held.** Criterion 3 says "**Every** opposite-signed line of G in the window is queued"; criterion 7 says the line of A "keeps the disposition and reason it has today". Probe: `OVER` (A, -100.00 EUR) rules into G and `BACK` (G, +85.00 GBP) rules into A. Today both are `out_of_scope`. Each is the held line of the other, so criterion 3 makes both `queue` and criterion 7 makes both stay. This is the ordinary well-ruled conversion, not a corner. The result depends on where Do puts the hold: any reason returned from `_transfer_reasons` turns an `out_of_scope` row into `queue` (`src/autobook/pipeline/disposition.py:475-490`), which also puts it in the review and lowers the "book them by hand" count. State that a row the gate itself holds keeps its result, and add this as a case.
- [x] **The same-currency half of the rule is neither in the criterion nor declared out of scope.** 0005 §7 and the issue say "in any currency", and the brief's invariant says "whatever the two currencies". Case 4 tests only a GBP line of the multi-currency source against EUR lines of B. Probe: a EUR line of M, -100.00, ruled into B (held, "two currencies"); in B, +100.00 to income is `queue`, "counterpart not bookable", but +98.00 to income is still `create`. That is the issue's defect with a fee instead of a rate, and an implementation that tests `currency != currency` passes all seven cases. Either add a case (held line and other line in one currency, amounts differ) or put it out of scope and narrow the invariant.
- [x] **What happens to a line of G that already has its other side is undecided.** The brief names the same-currency rule as the peer, and that rule exempts such a row: "Not where the row has its other side in that account" (`src/autobook/pipeline/correlator.py:554-562`). Criterion 3 says "every", with no exemption. Probe: with B as a GBP source, `SAVE` (B, -85.00 GBP, into G) is `create` with a reservation, and `INB` (G, +85.00 GBP, into B) is "pending transfer"; an unrelated held EUR line of A leads into G. The brief does not say whether `INB` changes its reason to "counterpart not bookable", or whether `SAVE` stays `create`. If the hold makes `INB` ineligible before the pairing, `SAVE` becomes "counterpart not bookable" too (`correlator.py:544-545`); if it is applied after the pairing, `SAVE` stays. If `INB` is instead the kept side, holding it must also settle its reservation and its partner. Decide this under *Decided at Plan* and add a case.
- [x] **One guard in case 5 cannot be built as written.** "One of an account that is held only as 'destination currency unknown'" asks for a staged line of such an account. An account with staged lines is a source, and the gate gives that result only to accounts that are not sources: `accounts_of` leaves sources out of `others` (`src/autobook/pipeline/fx_gate.py:86-93`), a source with several currencies gives "two currencies" (`fx_gate.py:110-111`), and a configured source must list at least one currency (`src/autobook/config.py:219-227`). So there is no line whose disposition the test could check. Drop the guard, or say what it means, for example a row held only for an unknown leg that also has a split part into imported account B. That case is real, and the brief does not decide whether B's lines are then held.
- [x] **"That account" is not defined for a held split.** 0005 §7 speaks of a held-back leg that "identifies another imported account — by its postings". `gate_held` carries **all** postings of the row (`disposition.py:432-436`), not only the held legs. For a split of A into B (EUR, not held) and G (held), the brief does not say whether opposite-signed lines of B are queued at any amount too. Case 5's "one of another imported account" can be read either way. Say whether the hold covers only accounts with a held leg or every imported account the row posts into.
- [x] **The reason of a line of G that is already queued is not specified.** Every positive case uses a line "that a rule books to an income account". Probe: with no rule for it, the GBP line is `queue`, "no-match", with no account. The invariant covers only creates, but the user can still type an income account on that row and approve it, with nothing saying it may be the held conversion. The existing reservation rule does tell unproposed rows ("also without a proposal", ch.5 *Correlator*). State whether such a row gets "counterpart not bookable" in place of its reason or keeps "no-match"; the choice changes revisions and is visible in the review.
- [x] **Two references do not resolve for Do, which reads only this file.** (1) "catalogue C5 and C7" is cited as a source of the invariant, but neither `sources/` nor the target has such a catalogue; the `C5` in `docs/design/specs/apply-in/v1.md:1828` is "A trade create with an empty evidence set", which is unrelated. Quote the two entries or drop them. (2) "the threat model where it describes the gate": `docs/design/architecture/14-threat-model.md` does not mention the FX-leg gate. The nearest row is line 90, "A transfer booked twice across two batches". Name that row or drop the instruction.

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
- File a follow-up (with #38/#348): an approved FX leg does not hold its other side, so that line is still proposed as a create.
