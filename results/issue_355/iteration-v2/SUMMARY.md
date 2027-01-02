# Result — issue 355 / first-statement-against-the-ledger

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: `autobook propose` rejects an account's first statement, whole, when the opening balance derived from it differs from the ledger's balance at the end of the day before it starts. Today it is admitted with `not_possible`/`no_predecessor` and its lines are proposed on top of a ledger that disagrees with the bank.
- Success criterion: Through `autobook propose`, on synthetic ledgers and statements:
  1. **Mismatch.** A first statement whose closing balance minus its lines differs from the ledger's balance of that account and currency at the end of the day before `coverage_start` is rejected: exit 7, no line staged. The recorded reason (also in `--json`) is "opening balance does not match the ledger". Standard error names the account, that day, both balances and the difference.
  2. **Match.** The same statement over a ledger that agrees is admitted, with `not_possible`/`no_predecessor` as today. An account without postings has the balance 0.00.
  3. **What counts in the ledger.** An entry dated on `coverage_start` does not count, one dated the day before does. Neither a posting in another currency nor one to a sub-account counts. An amount a `pad` directive filled in does.
  4. **Not judged.** A statement where an admitted statement of the source, wherever it lies in time, already states a balance in that currency that can anchor a check (*Which statement*), and one of an account and currency with a valid bookmark in the ledger. An older month handed over after such a statement is therefore not judged. It is judged where the admitted ones state no such balance: February without a closing balance is admitted, then January with a wrong one is rejected.
  5. **The one adjustment.** A line whose only `match_existing` candidate is dated before `coverage_start` has the candidate's amount taken out of the ledger's balance: a statement that agrees only with that is admitted. A line with two such candidates adjusts nothing. An entry is taken out once, however many lines fit it. The same holds for a source with several currencies, in the statement's balance currency.
  6. **No closing balance.** A first statement without a dated closing balance is admitted as today. When a later statement's closing balance first chains back over it, the check runs with both statements' lines against the day before the first one starts, and it is the later statement that is rejected if it fails.
  7. **Periodless source.** Its first statement is judged by the same rule, and a mismatch rejects every file of its first call (`_all_or_none`).
  8. **Again after a correction.** The rejected file is admitted when handed over again once the ledger agrees.
  9. **A balance dated after the period.** A first statement of 1 to 10 February whose balance is dated the 20th is admitted as today while a day from the 11th to the 20th is not covered, also where the sums do not fit. The next statement whose closing balance can be judged is judged over the whole unbroken run, from 1 February.
  10. **No balance in cents.** Where the ledger's balance is not a whole number of cents (one old posting of 10.005 EUR in the account), a statement that would be judged is rejected: exit 7, no line staged, reason "the ledger's balance is not a whole number of cents". Standard error names the account and the day.
  11. **A claim does not hide its own entry.** Cases 5 and 6 together: the first statement has no closing balance, and an earlier `propose` has already matched its line to the entry dated before the period. The later statement, right only with that entry taken out, is admitted.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: The check at admission, the ledger balance it needs through the reader's contract, its reason and message, and the documents that call it unbuilt. / out of scope: writing a bookmark, and admission against one (#274); the check again when a statement completes (§10.3 step 7); a declared gap or a chain restart; investment statements (#127); proposing an opening entry or any other repair; new staging columns.

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: new-feature
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (496 of 1017 failed), green with it
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — security-relevant paths touched and the threat model updated: src/autobook/book/reader.py src/autobook/pipeline/admissio
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review of Autobook #355, which checks a source’s first comparable OFX opening balance against the ledger before staging the statement.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm prior art by affected path before sign-off. The brief records searches for four files, and the target documents the earlier chain work. The supplied single-commit target has no remote or closed/rejected PR records to verify full path coverage. `brief.md:36`, `docs/design/architecture/09-build-order-and-roadmap.md:47`. |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, the CLI admitted an opening of €1,000 against an empty ledger. It also admitted the later chained mismatch and both files of the mismatched periodless first call. The agreeing control passed. `tests/test_opening_balance.py:168`, `tests/test_opening_balance.py:361`, `tests/test_opening_balance.py:465`. |
| C3 Change | PASS | The change belongs at admission, where the statement can be refused whole and retried after a ledger correction. The comparison uses the exact balance for the account and currency and includes loader padding. `src/autobook/pipeline/admission.py:447`, `src/autobook/book/reader.py:1325`, `src/autobook/book/reader.py:1361`. |
| C4 Verification (red→green) | PASS | The independent bundle rerun gave 496 failures and 521 passes before the fix, then 1,017 passes with the fix. The frozen logs also show the full gate and container collection passing. `tests/test_opening_balance.py:168`, `gate-logs/C4-verify.log:29696`, `gate-logs/C4-ci.log:183`, `gate-logs/C4-testenv-collect.log:41`. |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Preserve the earlier row’s claim on a payment priced in another known currency. The CLI admitted a €981 close and rejected the correct €966 close even though disposition kept the €15 payment matched to the December row. `src/autobook/pipeline/admission.py:1439`, `src/autobook/pipeline/disposition.py:793`, `src/autobook/book/reader.py:1002`. |
| T1 Structure | PASS | The ledger package owns the balance calculation. The typed boundary preserves the account, currency, cutoff and exact-or-unavailable amount through a wire round trip. `src/autobook/book/reader.py:1361`, `src/autobook/contracts.py:649`, `tests/test_opening_balance.py:570`. |
| T2 Shape | PASS | The threat model covers the approved stderr exception. The privacy and CLI tests passed, including the fixed reasons in staging and JSON. `.oss-scanner/threat_model.md:212`, `tests/test_admission.py:2650`, `tests/test_opening_balance.py:114`, `gate-logs/T2-threat-model.log:10`. |
| T3 Runtime | PASS | The transactional refusal tests leave no staged rows for the refused periodless first call. The same file can be admitted once the ledger agrees. `src/autobook/cli.py:557`, `tests/test_opening_balance.py:465`, `tests/test_opening_balance.py:496`. |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution gate runs its substantive audit at publish. `gate-logs/T4-contribution.log:10`. |
| T5 Judgment | NEEDS-HUMAN | Approve the `existing` v5 cutover at sign-off. Check whether any consumers or saved payloads still use v4, because the parser now accepts only v5. `brief.md:87`, `src/autobook/contracts.py:122`, `src/autobook/contracts.py:1351`. |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm that the opening-balance workflow gives operators enough information to correct the ledger and retry, including when a previously booked payment falls outside the statement dates. `docs/design/proposals/draft/0005-beancount-ledger.md:854`, `tests/test_opening_balance.py:289`, `tests/test_opening_balance.py:496`. |

### Priced payment reproduction

I repeated the older-row scenario through `autobook propose` with €1,000 booked on December 1 and a €15 EUR payment dated December 30. Both postings of the payment are in EUR and quoted at 1.10 USD. The configuration already knows USD through other sources. I staged a December 29 line and then offered a January statement with a January 3 line that also fit the payment. Disposition kept the match on the December row. A January close of €981 was admitted. In a fresh store, €966 was refused with a €15 mismatch. Passing EUR and USD to the opening query in the control run made both cases behave as expected. Use the same known currencies for claim replay and disposition, and cover the priced payment in the earlier-row regression. `tests/test_opening_balance.py:420`, `src/autobook/pipeline/admission.py:1439`, `src/autobook/pipeline/correlator.py:228`, `src/autobook/pipeline/disposition.py:793`.

### Gate evidence

Ruff format and lint, mypy, typos, documentation checks, and the licence scanner passed locally. The local Python 3.13 run collected 4,951 tests. In the full run, 4,818 passed and 15 were deselected. The 117 errors and one failure were all in the Paperless tests, where the sandbox refused socket creation. The sandbox also denied Docker access. The frozen container log records 4,948 collected tests and successful collection. The frozen CI log records 4,936 passing tests with 15 deselected. `gate-logs/C4-testenv-collect.log:10`, `gate-logs/C4-testenv-collect.log:41`, `gate-logs/C4-ci.log:153`.

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 355, iteration 2

**Verdict: the red→green evidence stands. I found no input that breaks the patch under the literal text of the brief.** One case needs a human ruling on the rule itself, and three required behaviours have no test.

All probes ran in a scratch copy of the target (Python 3.14, beancount 3.2.3), through `autobook propose`.

## Findings

- NEEDS-HUMAN [human] — `src/autobook/pipeline/admission.py:1428`: **a line dated after the balance's date never adjusts the ledger, even when Autobook has already matched it to the early entry.** A correct statement is refused and a wrong one admitted.
  - Setup: the ledger holds +1000.00 on 2025-12-01 and one -15.00 dated 2025-12-30. A statement of 3 to 10 January without a balance, holding the -15.00 line of 3 January, is admitted first. Then comes 1 to 2 January with a -4.00 line.
  - The bank had 1000.00 at the end of the year, so the true closing balance is 996.00. The patch refuses 996.00 and admits 981.00.
  - Cause: only lines from `coverage_start` through the balance's date are searched, although the 3 January line lies in the same unbroken run.
  - Why a human: 0005 §5 says "a line of the statement", which supports the code. Criterion 6 says "both statements' lines", which can be read the other way. Searching the whole run instead turned my probe green, and the four related test files (524 tests) still passed, so nothing pins either reading. The case needs an older, short statement handed over after a later one without a balance, so accepting it as a known limit is reasonable.

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/admission.py:1407`: **no test shows that the exemption is per currency**, which criterion 4 ("in that currency") and the invariant ("once per account and currency") require. I changed the test to "any admitted statement states an anchoring balance, in whatever currency", and all 524 tests of `test_opening_balance.py`, `test_admission.py`, `test_balance_chain.py` and `test_match_existing.py` still passed.
  - The patch itself is right. With `Assets:Multi`, an EUR January closing at 985.00 over a ledger of 1000.00 EUR is admitted. A USD January closing at 500.00 over no USD postings is then rejected. The mutant admits it. That pair is the missing test.

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/admission.py:1436`: **the source and currency filter on `earlier`, new in this round, is untested.** Dropping either half leaves the same 524 tests green, and each half prevents a correct statement from being refused. Both cases below are admitted by the patch and refused by the matching mutant (ledger 985.00, opening 1000.00):
  - Source: ledger 1000.00 and an early -15.00 in `Assets:Checking`; a card statement of 28 to 30 December with a pending -15.00 on the 29th; then the Checking January closing at 985.00.
  - Currency: the same in `Assets:Multi`, where the older pending -15.00 is in USD and January is in EUR.

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/admission.py:889-891`: **the order "chain first, then ledger" is untested**, though the comment there and `docs/design/architecture/05-building-block-view.md:678-679` promise that a statement failing an earlier rule keeps its reason and holds. Swapping the two calls leaves the 524 tests green.
  - Case: over an empty ledger, admit the suite's `AFTER` (975.00 dated 20 February), then hand over 11 to 28 February closing at 900.00. The patch says "does not reconcile with an admitted statement" and records one row in `correction_holds`. With the calls swapped, the reason is the ledger mismatch and **no hold is recorded**.

## Attempted and not refuted

- **Red→green.** With `src` at the pre-fix base, 30 of the 40 tests in `tests/test_opening_balance.py` fail; with the fix all 40 pass. They drive the real command line, apart from one contract test. The gate's "496 of 1017 failed" overstates the proof, because much of it comes from the changed request signature and contract version. The 30 are the evidence that counts.
- **The four findings of round 1.** Each now has a test that fails when I put the defect back: older pending lines outside the run, the "dated before `coverage_start`" condition, the zero-amount guard, and the claims of approved rows.
- **Other mutations that were caught:** the bookmark exemption, the covered-days condition, the start of the run, a line's own claim, taking an entry out once, queued candidates, the periodless first statement only, and returning skipped rows before admission.
- **Existing tests.** The changes to `test_admission.py`, `test_balance_chain.py` and `test_staging.py` add opening entries to the ledgers. I saw no loosened assertion and no balance removed from a statement.
- **Two early entries of the same amount for two lines** are refused even when the statement is right. That follows the settled rule "a line with several such candidates adjusts nothing", so it is not a finding.
- **Not re-run:** the full `nox -s gate`. I relied on `gate-logs/C4-ci.log` (4936 passed).

<!-- pdca:leaf-complete -->

### Advisory — security-review

Attacker-reachable inputs this diff touches: the OFX statement's closing balance, dates, line amounts and bank IDs (bank, payer or converter), now used in a new admission check and printed on standard error. It also reads the loaded ledger (trusted, but it may be wrong), and the user's review decisions reach the check through staging.

## Findings

- NEEDS-HUMAN [human] — **High** (threat model, High list: "a statement is admitted whose opening balance disagrees with the ledger", `.oss-scanner/threat_model.md:1439`), `src/autobook/pipeline/admission.py:1479-1506` (the docstring accepts it at `:1494-1495`). **The adjustment ignores a decision the user has already made, so the check gives the opposite answer.** No attacker is needed: two payments of the same amount within five days are enough.
  - **What goes wrong:** a staged line is searched again as if nobody had decided it. If the user has said that the line is *not* the earlier entry, by typing another account and approving, the entry is still taken out of the ledger's balance. The threat model trusts the user's review decisions.
  - **Reproduced** through `propose`, `review-file` and `decide`, with synthetic data:
    1. The ledger holds +1000.00 on 2025-12-01 and -15.00 to `Expenses:Food` on 2025-12-30, so it has 985.00 at year end.
    2. January is admitted without a closing balance, with a -15.00 line on 3 January. The line is matched to the 30 December entry.
    3. In the review file the user sets that row to `a` with account `Expenses:Books`. Staging then holds `approved`, `approved_account=Expenses:Books`, `matched_entry=NULL`: a separate payment.
    4. February (one line of -20.00) closing at **950.00** is right (985 - 15 - 20) and is **rejected**. February closing at **965.00** is 15.00 off and is **admitted**.
  - **Consequence:** the user cannot get the right file admitted without making a correct ledger wrong. The wrong one becomes the anchor, so the ledger is not compared again. Nothing is booked without approval, which limits the harm.
  - **Why a human:** the brief and proposal 0005 §5 say only "a line whose only `match_existing` candidate", so the code follows their letter. Decide whether a line approved with no `matched_entry` should adjust nothing. If so, the change is small, and the reproducer above is the missing test: `tests/test_opening_balance.py:393` covers only a match the user *approved*.

## Checked, no finding

- **Values on standard error:** only the ledger account, day, currency and amounts appear (`admission.py:1458`, `:1472`). No memo, name, bank ID or path does. The stored reason and `--json` keep the fixed text (`src/autobook/cli.py:798-803`), and the new tests assert it. The human has confirmed this exception, and the threat model records it.
- **Money:** `Decimal` under the exact context in the reader, integer cents in the pipeline, and integer formatting in `_money`. A balance that is not whole cents, not finite or too large rejects the statement.
- **Crashes from a statement file:** by reading, a zero line, an amount of -(2**63), a period starting on the first calendar day and an unusual currency spelling are each handled or refused earlier. The zero line is also tested.
- **Atomicity:** `return_skipped()` now runs before admission (`cli.py:565`), but in the same transaction. A gate refusal or a ledger that cannot be searched still rolls it back.
- **Resource use:** each judged file asks the ledger again, and a rejected file can be judged twice. Over a ledger of 20,000 entries, with 60 lines per file and every file rejected, `propose` took 1.0 s for 1 file, 2.0 s for 12 and 7.7 s for 72. Growth is about linear and in proportion to the input.
- **Claims of older rows:** pending, approved, skipped and same-call rows outside the run keep their entry. Tests cover the hostile direction (wrong balance rejected) as well as the friendly one.

Evidence: `tests/test_opening_balance.py` passes here (40 tests) in a scratch environment. The reproducer and the timings ran against `$PDCA_TARGET` from the scratch directory (`test_probe.py`). I did not re-run the full gate; its logged result is a pass.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Confirm prior art by affected path before sign-off. The brief records searches for four files, and the target documents the earlier chain work. The supplied single-commit target has no remote or closed/rejected PR records to verify full path coverage. `brief.md:36`, `docs/design/architecture/09-build-order-and-roadmap.md:47`.
- [ ] C5 Causal adequacy — Preserve the earlier row’s claim on a payment priced in another known currency. The CLI admitted a €981 close and rejected the correct €966 close even though disposition kept the €15 payment matched to the December row. `src/autobook/pipeline/admission.py:1439`, `src/autobook/pipeline/disposition.py:793`, `src/autobook/book/reader.py:1002`.
- [ ] T5 Judgment — Approve the `existing` v5 cutover at sign-off. Check whether any consumers or saved payloads still use v4, because the parser now accepts only v5. `brief.md:87`, `src/autobook/contracts.py:122`, `src/autobook/contracts.py:1351`.
- [ ] Validation — fitness-to-purpose — Confirm that the opening-balance workflow gives operators enough information to correct the ledger and retry, including when a previously booked payment falls outside the statement dates. `docs/design/proposals/draft/0005-beancount-ledger.md:854`, `tests/test_opening_balance.py:289`, `tests/test_opening_balance.py:496`.
- [ ] `src/autobook/pipeline/admission.py:1428`: **a line dated after the balance's date never adjusts the ledger, even when Autobook has already matched it to the early entry.** A correct statement is refused and a wrong one admitted.
- [ ] `src/autobook/pipeline/admission.py:1407`: **no test shows that the exemption is per currency**, which criterion 4 ("in that currency") and the invariant ("once per account and currency") require. I changed the test to "any admitted statement states an anchoring balance, in whatever currency", and all 524 tests of `test_opening_balance.py`, `test_admission.py`, `test_balance_chain.py` and `test_match_existing.py` still passed.
- [ ] `src/autobook/pipeline/admission.py:1436`: **the source and currency filter on `earlier`, new in this round, is untested.** Dropping either half leaves the same 524 tests green, and each half prevents a correct statement from being refused. Both cases below are admitted by the patch and refused by the matching mutant (ledger 985.00, opening 1000.00):
- [ ] `src/autobook/pipeline/admission.py:889-891`: **the order "chain first, then ledger" is untested**, though the comment there and `docs/design/architecture/05-building-block-view.md:678-679` promise that a statement failing an earlier rule keeps its reason and holds. Swapping the two calls leaves the 524 tests green.
- [ ] **High** (threat model, High list: "a statement is admitted whose opening balance disagrees with the ledger", `.oss-scanner/threat_model.md:1439`), `src/autobook/pipeline/admission.py:1479-1506` (the docstring accepts it at `:1494-1495`). **The adjustment ignores a decision the user has already made, so the check gives the opposite answer.** No attacker is needed: two payments of the same amount within five days are enough.
- [ ] **The brief quotes half of the rule that its own message design breaks.** *Reason and message* cites the threat model's "A reason is fixed text" to keep amounts out of the *recorded reason*, then puts account, day, both balances and difference on standard error (criterion 1). The same sentence (`.oss-scanner/threat_model.md:212-216`) goes on: "and so is **every line of standard error `propose` writes about a statement** … a memo, name, account or institution ID, **amount** or path never reaches either". Ch.5 repeats it for the report: "the argument position and the fixed reason only" (`05-building-block-view.md:3176-3177`). A test is named for it, `test_nothing_private_reaches_standard_error_or_a_stored_reason` (`tests/test_admission.py:2613`). The brief says the human confirmed "values on standard error only", but does not say this breaks a stated privacy invariant, so that confirmation may have been uninformed. Neither passage is in the *Documents* list. Revise: state the conflict, ask the human to confirm it explicitly, and add `threat_model.md:212-216` and ch.5 `:3176` to the edits.
- [ ] **Criterion 4 leaves a permanent bypass, the one the brief rejects under *Alternatives*.** Across calls: (1) February is admitted with no closing balance, so unjudged (case 6). (2) January arrives later with a dated closing balance; it "ends before the first admitted statement", so it is not judged (case 4). (3) March arrives with a closing balance; `_check` anchors it on January (`admission.py:749-760`), so it is never `no_predecessor` and never judged. The ledger is never compared for that account. *Alternatives* refuses another design because it "would then switch the check off for good". The stated justification, "the pair rule already compares it with its neighbour", also fails here: February has no balance to pair with. It fails too when a gap separates the older statement from the admitted ones. `tests/test_balance_chain.py:196-205` already admits statements in this order (`tail` without a balance, then `JAN`). This contradicts 0005 `:871-873` ("a statement that disagrees with it is never admitted") and the brief's *Invariant to restore*. Revise: exempt an older statement only where an already-judged balance vouches for it through the pair rule, or narrow the invariant and have the human accept the hole knowingly.
- [ ] **A closing balance dated after the period end is not handled, and the rule as written can falsely reject.** `_period` allows `DTASOF` later than `DTEND` and says the days between are not covered (`admission.py:969-995`); lines there are refused (`:1002`). For a first statement `_check` returns `no_predecessor` *before* it tests coverage (`:749-754`). The brief's trigger ("`_check` returns `no_predecessor`") therefore fires, and its formula ("C minus every line … from `coverage_start` through E") treats unseen days as having no movement. A period of 1 to 10 February with a balance dated the 20th and one unseen payment on the 15th would be rejected as "opening balance does not match the ledger" although the ledger is right. The normal chain records `uncovered_day` for this. Revise: say what happens when a day through E is uncovered, and add a criterion.
- [ ] **The *Design* trigger and criterion 4 disagree for the same balances.** Criterion 4 does not judge when there is "an earlier admitted statement that has a dated closing balance". *Design / Where* judges whenever `_check` finds no anchor. A balance dated after its own statement's period is dated but never anchors (`admission.py:673-675`), so the statement after it is judged by *Design* and exempt by criterion 4. An older statement that *overlaps* the first admitted one has the same problem: criterion 4 exempts only one that "ends before" it starts, while *Design* exempts one that "arrives before all admitted ones". Do and Check could each pick a different reading. Revise: give one predicate and use it in both places.
- [ ] **The adjustment does not say how claims are treated, and case 6 depends on it.** The search excludes entries claimed by *other* proposal IDs (`correlator.py`, `_search`: `claim[3] != line.proposal_id`). In case 6 the first statement's lines are already staged and `propose` has classified them, so one may already claim the pre-period entry. If admission searches with temporary IDs, or passes `store.claims()` without the rows' real IDs, that entry looks taken, no adjustment is made, and the later statement is falsely rejected. The brief covers `multi_currency_sources` but not `claims` or `unverified`. Case 5 is tested only for a first statement. Revise: state the claims input, and add a case 5 + 6 test where the first statement's line already claims the entry.
- [ ] **Merging this leaves the governing design contradicting the code.** The brief departs from 0005 on where the amounts go, but its *Documents* list omits 0005 and mentions the departure only in the PR description. Left stale: 0005 `:860-861` ("with both amounts and the difference in its reason") and `:3019-3020`. The issue's "Done when" also asks for "the account, the date and both balances in the reason", so its literal criterion will not be met. The human's confirmation is not in `notes.json`; the only comment there is the triage bot's. Revise: add 0005 to the document edits, and have the decision recorded on the issue.
- [ ] **Promised behaviour has no criterion.** *What the ledger gives* adds a second rejection, with "a fixed reason of its own", when the balance cannot be given in exact cents. None of the eight cases tests it, and the brief gives no wording. `_moved_cents` returns None for a posting without a finite number, an inexact sum or a sub-cent total (`reader.py:1322-1355`), so an old sub-cent posting in the account would block every first statement. Revise: add the red→green case and the reason text.
- [ ] **"The threat model" is ambiguous.** The cited lines (`:212`, `:271-337`, `:1424`) fit `.oss-scanner/threat_model.md` (1,499 lines). The repo also has `docs/design/architecture/14-threat-model.md`, which has only 261 lines, and Do reads only this brief. Revise: give the full path.
- [ ] **High by the letter of the scale ("a statement is admitted whose opening balance disagrees with the ledger"), low likelihood; the usual effect is a false refusal, not a bad admission.** `src/autobook/pipeline/admission.py:1428` (`view.lines(start, through)`).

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
- Iteration delta (if iterating): Auto-iterate (round 2): rebuilding for the implementation-level findings — C5 Causal adequacy — Preserve the earlier row’s claim on a payment priced in another known currency. The CLI admitted a €981 close and rejected the correct €966 close even though disposition kept the €15 payment matched to the December row. `src/autobook/pipeline/admission.py:1439`, `src/autobook/pipeline/disposition.py:793`, `src/autobook/book/reader.py:1002`.; `src/autobook/pipeline/admission.py:1407`: **no test shows that the exemption is per currency**, which criterion 4 ("in that currency") and the invariant ("once per account and currency") require. I changed the test to "any admitted statement states an anchoring balance, in whatever currency", and all 524 tests of `test_opening_balance.py`, `test_admission.py`, `test_balance_chain.py` and `test_match_existing.py` still passed.; `src/autobook/pipeline/admission.py:1436`: **the source and currency filter on `earlier`, new in this round, is untested.** Dropping either half leaves the same 524 tests green, and each half prevents a correct statement from being refused. Both cases below are admitted by the patch and refused by the matching mutant (ledger 985.00, opening 1000.00):; `src/autobook/pipeline/admission.py:889-891`: **the order "chain first, then ledger" is untested**, though the comment there and `docs/design/architecture/05-building-block-view.md:678-679` promise that a statement failing an earlier rule keeps its reason and holds. Swapping the two calls leaves the 524 tests green.. Deferred, not addressed here: 12 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-31

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 8 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
