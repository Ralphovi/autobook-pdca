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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (12 of 386 failed), green with it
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

Issue #364 prevents duplicate FX bookings by queueing eligible statement lines that may be the other side of a transfer Autobook leaves for manual booking.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines a falsifiable duplicate-booking case and gives the ±5-day review boundary, including the precedence for lines already resolved by another decision. `brief.md:6`, `brief.md:36`, `docs/design/proposals/draft/0005-beancount-ledger.md:1261`. |
| C2 Reproduction (red pre-fix) | PASS | With the production changes stashed, the +85 GBP line was still `create` even though the −100 EUR leg was excluded. Twelve tests reproduced the defect or a missing queue reason. `tests/test_fx_gate.py:3175`, `gate-logs/C4-verify.log:52`. |
| C3 Change | PASS | The hold is confined to the pending proposal decision. The split and third-account cases preserve valid existing decisions, and an approved booking that already accounts for the held leg does not suppress other lines. `tests/test_fx_gate.py:3234`, `tests/test_fx_gate.py:3316`, `tests/test_fx_gate.py:3322`. |
| C4 Verification (red→green) | PASS | The independent Python 3.13 rerun went from 12 assertion failures to 386 passes. The full local run passed 4,890 tests and encountered 118 socket permission errors in Paperless tests. Frozen Python 3.14 CI passed 5,008 tests including Paperless, and frozen Docker collection succeeded with 5,020 tests. Docker access was unavailable locally. `tests/test_fx_gate.py:3175`, `tests/test_paperless.py:116`, `gate-logs/C4-ci.log:103`, `gate-logs/C4-ci.log:155`, `gate-logs/C4-verify.log:387`, `gate-logs/C4-testenv-collect.log:41`. |
| C5 Causal adequacy | PASS | Same-currency, equal-amount evidence missed the converted line. The excluded destination now supplies the missing evidence before the counterpart can become an independent income create, with sign and date sufficient to keep it for review. `src/autobook/pipeline/disposition.py:546`, `src/autobook/pipeline/correlator.py:579`, `src/autobook/pipeline/correlator.py:589`. |
| T1 Structure | PASS | The existing proposal transaction owns the queue decision and reservation rebuild, so a held line cannot leave a reservation behind. `src/autobook/pipeline/disposition.py:503`, `src/autobook/pipeline/correlator.py:487`, `src/autobook/pipeline/correlator.py:494`. |
| T2 Shape | PASS | Both threat models cover the duplicate-booking exposure. The changed-file secret scan, lint and format checks, type check, documentation checks, and dependency licence check passed. `docs/design/architecture/14-threat-model.md:90`, `.oss-scanner/threat_model.md:710`, `gate-logs/T2-threat-model.log:10`. |
| T3 Runtime | PASS | A reverse-sign CLI exercise rendered the counterpart with `?` and the queue reason. Submitting the earlier saved approval returned exit 3 before recording it. `src/autobook/pipeline/review_file.py:418`, `src/autobook/pipeline/review_parser.py:382`, `src/autobook/cli.py:720`. |
| T4 Contribution | N/A | The contribution gate deferred because the PR description and commit message are drafted after Check. The contribution audit reruns at publish. `gate-logs/T4-contribution.log:10`. |
| T5 Judgment | PASS | The affected-file history confirms the original FX-gate work deferred this case and a later review raised it on `correlator.py`. The repository search returned zero closed unmerged PRs. `brief.md:29`. [FX gate PR #329](https://github.com/Ralphovi/autobook/pull/329), [review on PR #335](https://github.com/Ralphovi/autobook/pull/335#discussion_r5071963630). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether reviewing every eligible opposite-signed line across the ±5-day window is acceptable — unrelated deposits or withdrawals can lose their pre-marked `a` so a manually booked conversion is less likely to be booked twice. `docs/design/architecture/05-building-block-view.md:1007`, `tests/test_fx_gate.py:3181`. |

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 364

One concrete refutation: the fix turns a queued line back into a plain `create` (first bullet). The red→green evidence itself holds.

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/correlator.py:579-580` with `:494`: **the new hold un-queues the other side of a same-currency transfer, so that line becomes a `create`.** A line of G that gets the new reason drops out of `_settle(decidable - reasons.keys(), …)`, so its reservation disappears. If its other side in a third account does not post back to G (only one side is ruled), nothing else queues that side.
  - **Failing case**, run through `autobook propose` with sources A (EUR), B (GBP) and G (GBP). Rules: `OVER`→G, `MOVE`→B, `INCOMING`→`Income:Salary`. Lines: A `OVER` -100.00 EUR, G `MOVE` +85.00 GBP, B `INCOMING` -85.00 GBP.
  - **Before the patch:** G's line is `create` to B and reserves -85.00 there; B's line is `queue`, "pending transfer".
  - **After the patch:** G's line is `queue`, "counterpart not bookable"; `transfers_pending` is empty; B's line is **`create` to `Income:Salary`**.
  - **Why it matters:** this breaks the brief's invariant ("No line is proposed as a create while the evidence at hand says that it may be the other side of a transfer"), and it is a regression the patch introduces. The hold covers every opposite-signed line of G within ±5 days, so one EUR line can release several such counterparts. In the same case, approving both rows with `a` is accepted by `decide` (exit 0), which books the movement twice.
  - **Why the tests miss it:** `tests/test_fx_gate.py:3303` (case 9) rules both sides (`MOVE`→B and `BACK`→G), so the pair reason protects B's line. No test has a one-sided rule.
  - **Possible fix, tried on a scratch copy:** also give "counterpart not bookable", by `setdefault`, to the decidable rows that a newly held row `expects`. B's line is then queued, and `test_fx_gate.py`, `test_correlator.py` and `test_propose_classify.py` all still pass.

- `src/autobook/pipeline/correlator.py:579` (minor, no double booking): a line of G that was "pending transfer" only through a reservation now reads "counterpart not bookable". I saw this where B's row is ruled into G, and also where B's row is already **approved** into G. In the approved case the user is no longer told that an approved row books this line. The brief says a row the pairing already gives a reason keeps it, but it also fixes the place of the hold before the kept sides are settled, and that placement causes the change. The sentence at `docs/design/architecture/05-building-block-view.md:1012` ("gives no reason of its own") does not say that reservation reasons are replaced.

- `src/autobook/pipeline/correlator.py:585-596` (minor test gap): removing the `row.gate_held` condition from `_held_into_account_of` leaves all tests in the three modules above green. The condition appears to matter only for `_if_let_in`, which clears `gate_held` but leaves `held_into` set. Nothing pins it.

**Attempted and could not refute**

- **Red→green:** re-run in my own virtualenv. With `src/` reverted, 12 of 386 fail, the same 12 as in `gate-logs/C4-verify.log`; with the fix, 386 pass. The tests go through `autobook propose`, not a re-implementation.
- **A no longer configured:** its held line still queues G's line.
- **A row held only for its one ledger candidate:** it does not spread the hold to other lines of G, as the brief asks.
- **Not re-run:** the full `nox -s gate`. I relied on the C4-ci row for it.

<!-- pdca:leaf-complete -->

### Advisory — security-review

Attacker-reachable inputs this diff touches: **statement lines** (amount sign, posting date, currency and source account of each admitted OFX line, controlled by the bank or whoever can cause a payment), and **which account a rule or guess proposes**. They now decide which other rows are queued. Memo text, review-file parsing, paperless data and the model adapter are not touched.

- NEEDS-HUMAN [impl] — **High** (a transfer booked from both statements). `src/autobook/pipeline/correlator.py:578-580`, with the loop that should cover it at `:490-492`. **Queueing a line for a held FX leg releases the same-currency line it was reserving, which becomes a plain `create`.**
  - **Input and who controls it:** ordinary statement lines on three of the user's accounts. No attacker is needed.
  - **What goes wrong:** the new hold gives a decidable row a reason, so it is not kept and reserves nothing. The loop that queues "the lines it expects" runs only over `unresolved.keys() - decidable`, so it skips this row. If the third-account line is not itself ruled back into G, it is not a pair partner and nothing queues it. Before the patch it was "pending transfer".
  - **Concrete input**, run through `propose`, `review` and `decide` in the `tests/test_fx_gate.py` world. A is EUR; B and G are GBP sources, configured in the order A, B, G. Rules: `OVER` to G, `MOVE` to B, `SHOP` to `Expenses:Food`. Lines, all on one day: A `OVER ONE` -100.00 EUR, G `MOVE ONE` +85.00 GBP, B `SHOP ONE` -85.00 GBP.

    | | MOVE ONE (G) | SHOP ONE (B) | reservations |
    |---|---|---|---|
    | production change reverted | `create` | `queue`, "pending transfer" | 1 |
    | with the patch | `queue`, "counterpart not bookable" | **`create`, no reason** | 0 |

    With the patch, `a` on both rows in the same review is accepted (exit 0) and both become `approved`. The -85.00 GBP leaving B is then approved twice: once as the transfer, once as food. The review gives no warning on the SHOP row. `a` on both was also accepted before the patch, but the SHOP row then said "pending transfer".
  - **Why it is in scope:** the patch creates this case. It is the harm the brief's invariant forbids, moved to a third account. Chapter 5 already admits that a second side can stay create-eligible where the first is queued, but this line was caught before. Apply's planned check for two sides of one transfer (#38) is not there yet.
  - **Suggested fix:** have the `:490-492` loop also cover rows queued by `_held_into_account_of`. `setdefault` keeps "pending transfer" for case 9. A scratch version of this queued the SHOP row, and the existing correlator and FX-gate tests still passed.

- NEEDS-HUMAN [impl] — **High** (test gap for the finding above). `tests/test_fx_gate.py:3303-3321`. `test_a_line_that_is_half_of_a_transfer_in_its_own_currency` covers only the friendly shape, where B's line is ruled back into G and so is a pair partner. Add the one-way shape: B's line ruled to an expense, and one with no rule. Assert that neither is `create` and that neither loses its transfer reason.

Checked, no finding:

- **Hold condition:** `_held_into_account_of` requires opposite signs, a date within five days, and an account named by an *FX leg* or *two currencies* leg. *Unknown* currency is left out through `fx_gate.excludes`. No amount or rate is compared across currencies, and no float is introduced.
- **Stale approval:** the GBP line's disposition and reason change, so its revision rises and an older review cannot approve it. The patch's staged-first test covers this.
- **Approved and taken rows:** an approved row keeps its standing reservations in `_pair`. A held line that an approved row books is `matched`, so it holds nothing.
- **Kept edits:** `_if_let_in` clears `gate_held`, which disables `held_into` for the row being asked about. `_beside` reports the new reason.
- **Resource use:** the new scan is held rows times decidable rows. 3,000 by 3,000 with no early hit took 0.33 s, against 0.01 s before. That is not out of proportion.
- **Privacy:** queue reasons stay fixed text. No memo, account or amount reaches a log or model request, and the fixtures are synthetic.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] Validation — fitness-to-purpose — Decide whether reviewing every eligible opposite-signed line across the ±5-day window is acceptable — unrelated deposits or withdrawals can lose their pre-marked `a` so a manually booked conversion is less likely to be booked twice. `docs/design/architecture/05-building-block-view.md:1007`, `tests/test_fx_gate.py:3181`.
- [ ] `src/autobook/pipeline/correlator.py:579-580` with `:494`: **the new hold un-queues the other side of a same-currency transfer, so that line becomes a `create`.** A line of G that gets the new reason drops out of `_settle(decidable - reasons.keys(), …)`, so its reservation disappears. If its other side in a third account does not post back to G (only one side is ruled), nothing else queues that side.
- [ ] **High** (a transfer booked from both statements). `src/autobook/pipeline/correlator.py:578-580`, with the loop that should cover it at `:490-492`. **Queueing a line for a held FX leg releases the same-currency line it was reserving, which becomes a plain `create`.**
- [ ] **High** (test gap for the finding above). `tests/test_fx_gate.py:3303-3321`. `test_a_line_that_is_half_of_a_transfer_in_its_own_currency` covers only the friendly shape, where B's line is ruled back into G and so is a pair partner. Add the one-way shape: B's line ruled to an expense, and one with no rule. Assert that neither is `create` and that neither loses its transfer reason.
- [ ] **Criteria 3 and 7 contradict each other when both sides of the conversion are held.** Criterion 3 says "**Every** opposite-signed line of G in the window is queued"; criterion 7 says the line of A "keeps the disposition and reason it has today". Probe: `OVER` (A, -100.00 EUR) rules into G and `BACK` (G, +85.00 GBP) rules into A. Today both are `out_of_scope`. Each is the held line of the other, so criterion 3 makes both `queue` and criterion 7 makes both stay. This is the ordinary well-ruled conversion, not a corner. The result depends on where Do puts the hold: any reason returned from `_transfer_reasons` turns an `out_of_scope` row into `queue` (`src/autobook/pipeline/disposition.py:475-490`), which also puts it in the review and lowers the "book them by hand" count. State that a row the gate itself holds keeps its result, and add this as a case.
- [ ] **The same-currency half of the rule is neither in the criterion nor declared out of scope.** 0005 §7 and the issue say "in any currency", and the brief's invariant says "whatever the two currencies". Case 4 tests only a GBP line of the multi-currency source against EUR lines of B. Probe: a EUR line of M, -100.00, ruled into B (held, "two currencies"); in B, +100.00 to income is `queue`, "counterpart not bookable", but +98.00 to income is still `create`. That is the issue's defect with a fee instead of a rate, and an implementation that tests `currency != currency` passes all seven cases. Either add a case (held line and other line in one currency, amounts differ) or put it out of scope and narrow the invariant.
- [ ] **What happens to a line of G that already has its other side is undecided.** The brief names the same-currency rule as the peer, and that rule exempts such a row: "Not where the row has its other side in that account" (`src/autobook/pipeline/correlator.py:554-562`). Criterion 3 says "every", with no exemption. Probe: with B as a GBP source, `SAVE` (B, -85.00 GBP, into G) is `create` with a reservation, and `INB` (G, +85.00 GBP, into B) is "pending transfer"; an unrelated held EUR line of A leads into G. The brief does not say whether `INB` changes its reason to "counterpart not bookable", or whether `SAVE` stays `create`. If the hold makes `INB` ineligible before the pairing, `SAVE` becomes "counterpart not bookable" too (`correlator.py:544-545`); if it is applied after the pairing, `SAVE` stays. If `INB` is instead the kept side, holding it must also settle its reservation and its partner. Decide this under *Decided at Plan* and add a case.
- [ ] **One guard in case 5 cannot be built as written.** "One of an account that is held only as 'destination currency unknown'" asks for a staged line of such an account. An account with staged lines is a source, and the gate gives that result only to accounts that are not sources: `accounts_of` leaves sources out of `others` (`src/autobook/pipeline/fx_gate.py:86-93`), a source with several currencies gives "two currencies" (`fx_gate.py:110-111`), and a configured source must list at least one currency (`src/autobook/config.py:219-227`). So there is no line whose disposition the test could check. Drop the guard, or say what it means, for example a row held only for an unknown leg that also has a split part into imported account B. That case is real, and the brief does not decide whether B's lines are then held.
- [ ] **"That account" is not defined for a held split.** 0005 §7 speaks of a held-back leg that "identifies another imported account — by its postings". `gate_held` carries **all** postings of the row (`disposition.py:432-436`), not only the held legs. For a split of A into B (EUR, not held) and G (held), the brief does not say whether opposite-signed lines of B are queued at any amount too. Case 5's "one of another imported account" can be read either way. Say whether the hold covers only accounts with a held leg or every imported account the row posts into.
- [ ] **The reason of a line of G that is already queued is not specified.** Every positive case uses a line "that a rule books to an income account". Probe: with no rule for it, the GBP line is `queue`, "no-match", with no account. The invariant covers only creates, but the user can still type an income account on that row and approve it, with nothing saying it may be the held conversion. The existing reservation rule does tell unproposed rows ("also without a proposal", ch.5 *Correlator*). State whether such a row gets "counterpart not bookable" in place of its reason or keeps "no-match"; the choice changes revisions and is visible in the review.
- [ ] **Two references do not resolve for Do, which reads only this file.** (1) "catalogue C5 and C7" is cited as a source of the invariant, but neither `sources/` nor the target has such a catalogue; the `C5` in `docs/design/specs/apply-in/v1.md:1828` is "A trade create with an empty evidence set", which is unrelated. Quote the two entries or drop them. (2) "the threat model where it describes the gate": `docs/design/architecture/14-threat-model.md` does not mention the FX-leg gate. The nearest row is line 90, "A transfer booked twice across two batches". Name that row or drop the instruction.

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
- Iteration delta (if iterating): Auto-iterate (round 1): rebuilding for the implementation-level findings — `src/autobook/pipeline/correlator.py:579-580` with `:494`: **the new hold un-queues the other side of a same-currency transfer, so that line becomes a `create`.** A line of G that gets the new reason drops out of `_settle(decidable - reasons.keys(), …)`, so its reservation disappears. If its other side in a third account does not post back to G (only one side is ruled), nothing else queues that side.; **High** (a transfer booked from both statements). `src/autobook/pipeline/correlator.py:578-580`, with the loop that should cover it at `:490-492`. **Queueing a line for a held FX leg releases the same-currency line it was reserving, which becomes a plain `create`.**; **High** (test gap for the finding above). `tests/test_fx_gate.py:3303-3321`. `test_a_line_that_is_half_of_a_transfer_in_its_own_currency` covers only the friendly shape, where B's line is ruled back into G and so is a pair partner. Add the one-way shape: B's line ruled to an expense, and one with no rule. Assert that neither is `create` and that neither loses its transfer reason.. Deferred, not addressed here: 7 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-31

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 7 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
