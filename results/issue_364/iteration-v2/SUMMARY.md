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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (14 of 299 failed), green with it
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

Review of #364 — queue possible counterparts of held FX legs during `autobook propose` so a manually booked transfer is entered only once.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines which pending counterparts to hold, which outcomes to preserve, and when the hold is lifted, so both a duplicate proposal and a hold on the wrong account are testable (`brief.md:7`, `brief.md:36`). |
| C2 Reproduction (red pre-fix) | PASS | With the production change stashed and the regression tests retained, the £85 receipt was still proposed as a create and 14 of 299 FX tests failed on assertions (`tests/test_fx_gate.py:3175`, `gate-logs/C4-verify.log:51`). |
| C3 Change | PASS | The patch stays within proposal-time eligibility and covers the previous round's one-way transfer case: the third account's line stays pending even after the FX hold removes the would-be creator's reservation (`src/autobook/pipeline/disposition.py:1523`, `tests/test_fx_gate.py:3347`). |
| C4 Verification (red→green) | PASS | The same 299 FX tests passed after restoring the stash, reproducing the frozen red→green result. The frozen CI run passed 5,016 tests and the container collected 5,028 (`gate-logs/C4-verify.log:443`, `gate-logs/C4-ci.log:154`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | PASS | The held leg's own destination, the opposite sign, and the five-day window supply the missing evidence for withholding a duplicate proposal. Cross-currency amounts supply no rate or booking evidence (`src/autobook/pipeline/disposition.py:572`, `src/autobook/pipeline/disposition.py:1413`). |
| T1 Structure | PASS | The existing `propose` transaction continues to update decisions and reservations together, and the classifier version advances with the change in staged outcomes (`src/autobook/cli.py:588`, `src/autobook/pipeline/disposition.py:172`). |
| T2 Shape | PASS | Both threat models cover double-booking from a held FX leg, and the architecture records which existing outcomes take priority. The changed paths agree with the threat-model gate log (`docs/design/architecture/14-threat-model.md:90`, `.oss-scanner/threat_model.md:710`, `docs/design/architecture/05-building-block-view.md:1025`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | A held leg arriving in a later run queues the staged counterpart under a new revision, and changing the rule restores create eligibility. The rendered review showed `?` and `counterpart not bookable` with the original income account (`tests/test_fx_gate.py:3240`, `src/autobook/pipeline/review_file.py:419`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution gate runs the substantive audit at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm the affected paths have no overlapping merged or rejected work before landing. The brief records the prior-art search on three pipeline paths and identifies #128 and #335. The review copy contains one base commit, and GitHub was unreachable for independent path-history confirmation (`brief.md:29`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether reviewing every otherwise eligible opposite-signed line within five days is an acceptable cost of preventing duplicate FX bookings. The same window can also catch unrelated receipts with valid income proposals (`tests/test_fx_gate.py:3181`, `docs/design/proposals/draft/0005-beancount-ledger.md:1265`). |

The independent Python 3.13 run passed Ruff formatting and lint, strict mypy, the spelling and documentation checks, and the licence scanner. In the broader local test run, 4,895 tests passed. All 118 unsuccessful cases were Paperless tests encountering socket permission errors, and Fava integration tests were skipped. The Docker socket was also inaccessible locally. The frozen Python 3.14 CI and container collection logs provide the corresponding host evidence (`tests/test_paperless.py:116`, `tests/ledger/test_fava.py:43`, `gate-logs/C4-ci.log:184`, `gate-logs/C4-testenv-collect.log:41`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 364

**Attempted to refute the evidence, the fix and the verdict; could not.** No NEEDS-HUMAN findings. I ran everything in scratch copies with a fresh environment, not from the gate logs alone.

## Evidence

- **Red→green reproduced.** `tests/test_fx_gate.py` gives 299 passed with the patch. With `src/autobook/pipeline/disposition.py` put back to the base it gives 14 failed and 285 passed. These are the same 14 tests as in `gate-logs/C4-verify.log`. They fail on assertions, not on imports or setup. They run the real `autobook propose` and read staging with SQL, so nothing is mocked away.
- **The guards are honest about being guards.** The tests for cases 5, 7, 8 and the first half of 9 pass on both legs, as the brief says. They are not evidence for the fix. The one exception is the split of case 5 (`test_of_a_held_split_only_a_held_parts_account_is_held_at_any_amount`), which also goes red because it asserts that G's line is held.

## Fix

- **The iteration-1 defect is gone.** The old hold released the same-currency line that a held row was reserving. At `src/autobook/pipeline/disposition.py:1522-1526` the hold now comes after the pairing has settled, so that line stays "pending transfer". The one-way shapes (ruled to income, and no rule) are tested, and the held variants are red before the fix.
- **Differential fuzz found no collateral change.** I ran 400 random worlds through `propose` on both versions, with four sources, mixed currencies, deciding rules and guesses, splits and random configuration order. I compared them with a separately written model of the brief's rule.
  - 2103 rows were newly told "counterpart not bookable". All of them were opposite-signed, within ±5 days, and in an account that an *FX leg* or *two currencies* leg names.
  - None of the other 5753 rows changed disposition, reason, proposal or legs. No such line was left as `create`.
  - The only reservations dropped were those of newly held rows (244).
  - Not covered by the fuzz: kept edits, approved rows and ledger entries. I probed the last two by hand, and read the code for kept edits.
- **Skipping the held line does not release the other side.** The gate tells the user to mark such a line `s` and book it by hand. I tried this for a guess and for a source with two currencies. The next `propose` reopens the skipped row, and the other side stays queued.
- **Signs of a split cannot mislead the rule.** `_other_sides` (`src/autobook/pipeline/disposition.py:1399`) compares the line with the row's sign, not the leg's. A rule split whose remainder would be negative is queued as `split-mismatch` and has no leg, so I found no rule that reaches the difference.
- **Other probes that held:** a second `propose` raises no revision; A's account taken out of the configuration still holds G's line; an approved line of G keeps its reservation when the held line arrives later; `a` on a newly held line is still accepted, so the user is not locked out.

## Observations, no action asked

- `src/autobook/pipeline/disposition.py:1525`: for a row without a proposal, the new reason replaces any engine reason, not only "no-match". For example `rules-disagree: x, y` and `account-not-open: gone` become "counterpart not bookable", and the rule IDs are no longer shown while the hold lasts. The brief decides this ("includes a row without a proposal, as a reservation already tells one today"), and a reservation does the same. Only "no-match" is tested.
- `src/autobook/pipeline/disposition.py:572`: the hold does not end when the user has booked the line by hand. With an entry of -100.00 EUR / 85.00 GBP in the ledger, A's line stays `out_of_scope`, and an unrelated +2000.00 GBP line of G in the window stays queued. This follows criterion 3 and errs on the safe side, and the user can still approve the line. Releasing it belongs to the review of `out_of_scope` rows (#375), which the brief puts out of scope.

## Verdict

- I found no unwarranted claim in `check-gates.json`. I did not re-run the full `nox -s gate`; for C4-ci I rely on its frozen log.

<!-- pdca:leaf-complete -->

### Advisory — security-review

**Attacker-reachable inputs this diff touches:** amount, sign, date and currency of OFX lines (converter or bank), and the memo only through the rule or kNN guess it triggers (counterparty). A split the user typed and `decide` kept also reaches the new code; that is trusted intent, but it matters below.

One finding. It is a case the new hold does not cover, not a regression: before the patch the same line was a `create` too.

- NEEDS-HUMAN [human] — **High by class (a transfer booked from both statements); narrow reach.** `src/autobook/pipeline/disposition.py:1416`. **The hold uses the sign of the whole held line, not the direction of the leg into the other account.** When a split part runs against its line, the real other side stays a `create` and an unrelated line is held instead.
  - **Input and who controls it:** a split the user typed with parts of mixed sign, kept by `decide`, on a row the gate later holds. No attacker is needed. Rules cannot produce it, because their fixed parts must be positive.
  - **Reproduced** in a scratch copy, synthetic data: G's `open` names `EUR,GBP` and G is not configured yet. A has a -10.00 EUR line. The user types the split `15,00 Expenses:Food` / `-5,00 Assets:Pound` and marks it `a`; `decide` keeps the edit and leaves the row pending. G is then configured as a source, and its GBP statement has -4.00 and +4.00 lines that a rule books to income.
  - **Result:** the row of A is `queue`, "possible FX leg", with an *FX leg* into G. Money leaves G, so the -4.00 line is the possible other side, yet it is `('create', None)`. The +4.00 line is queued as "counterpart not bookable". If the user books A by hand and also approves the -4.00 line, G's movement is booked twice.
  - **Limits:** if G is already configured, `decide` refuses the split (exit 5), so this needs a source added after the edit was kept. The row still shows `?`, and no writer exists yet (#38).
  - **Decision needed:** the brief and proposal 0005 §7 (`docs/design/proposals/draft/0005-beancount-ledger.md:1265`) say "every opposite-signed line", which the code follows literally. Either take the direction from the leg's net amount (`gated(pid).postings` has it, `fx_gate.Leg` does not) and add this case as a test, or record it as a limit beside those in `.oss-scanner/threat_model.md`.

**Checked, no finding**

- **The High finding of round 1 is fixed.** `kept` is computed before the new hold, and a line the held row would have reserved stays "pending transfer". `tests/test_fx_gate.py:3330` covers the one-way shape, both with B's line ruled to an income account and with no rule for it.
- **An outdated review cannot approve a newly held line.** I took a review, staged the EUR statement, then ran `decide` with the old file: exit 3, nothing recorded, row still pending. `CLASSIFIER_VERSION` is raised as well.
- **The review shows the reason.** The held line appears as `?` with "queued: counterpart not bookable". The user can still mark it `a`, as with the existing queue reason of that name.
- **Edited rows are still warned.** A pending row with a typed account keeps its proposal and is told the new reason.
- **Booking by hand works as intended.** With an entry moving -100.00 EUR and 85.00 GBP in the ledger, A's line is counted as "may be in the ledger already" and G's line is queued for confirmation. Neither becomes a `create`.
- **A hostile memo fails safe.** A memo that triggers a rule into G can only move G's nearby lines from `create` to `queue`. It approves nothing and changes no amount or account.
- **Resource use is in proportion.** The new scan compares held lines with lines of the other account. Called directly, it took 0.3 s for 2,000 × 2,000 lines and 1.3 s for 4,000 × 4,000, all in one window.
- **Money and privacy.** Only integer signs and dates are compared. No float, rate or cross-currency amount comparison is added. The queue reason is fixed text, nothing new is logged or sent, and the fixtures are synthetic.
- **Attacker-reachable test coverage.** The tests cover the window edges, same-sign lines, other accounts, either staging order, guesses, discarded destinations, and matched or already queued lines. Only the mixed-sign split above is missing.

**Limits that are already settled, not raised:** a line of G approved before the EUR line arrives stays approved (out of scope in the brief, now stated in the threat model), and a row held only for its candidate entry's postings holds no line of G (decided at Plan).

**How this was checked:** I ran targeted probes in a scratch copy of the target. I did not re-run the full gate; its result is taken from `gate-logs/`.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] T5 Judgment — Confirm the affected paths have no overlapping merged or rejected work before landing. The brief records the prior-art search on three pipeline paths and identifies #128 and #335. The review copy contains one base commit, and GitHub was unreachable for independent path-history confirmation (`brief.md:29`).
- [ ] Validation — fitness-to-purpose — Decide whether reviewing every otherwise eligible opposite-signed line within five days is an acceptable cost of preventing duplicate FX bookings. The same window can also catch unrelated receipts with valid income proposals (`tests/test_fx_gate.py:3181`, `docs/design/proposals/draft/0005-beancount-ledger.md:1265`).
- [ ] **High by class (a transfer booked from both statements); narrow reach.** `src/autobook/pipeline/disposition.py:1416`. **The hold uses the sign of the whole held line, not the direction of the leg into the other account.** When a split part runs against its line, the real other side stays a `create` and an unrelated line is held instead.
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
- Iteration delta (if iterating): Keep attempt 2's approach: the hold as the last step of `_pair`, after the pairing has settled. One thing is wrong: `_other_sides` (`src/autobook/pipeline/disposition.py:1416`) compares a line with the sign of the whole held row, not with the direction of the leg into the other account. With a typed split of mixed signs, the real other side stays a `create` and an unrelated line is held. Use the net amount the row posts into that account instead: a line there may be the other side when its sign equals that net amount's sign. Where a kept row has a stored leg but no postings (`_kept`), fall back to the opposite of the row's sign. Add a test: G's `open` names EUR,GBP and G is not configured; a -10.00 EUR line of A gets the typed split 15.00 food / -5.00 G; G is then configured with -4.00 and +4.00 GBP lines ruled to income. The -4.00 line must be queued as "counterpart not bookable", and the +4.00 line must stay `create`.
- By / date: Eduard Ralph / 2026-12-31

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 7 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
