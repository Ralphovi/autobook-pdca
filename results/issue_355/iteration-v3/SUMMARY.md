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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (502 of 1025 failed), green with it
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

Review of #355, which makes `autobook propose` reject an eligible first statement as a whole when its opening balance disagrees with the ledger.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The rejection, eligibility, and retry rules give a falsifiable CLI outcome from synthetic OFX and ledger inputs, including the later-anchor and bookmark exemptions (`docs/design/architecture/05-building-block-view.md:678`, `tests/test_opening_balance.py:250`). |
| C2 Reproduction (red pre-fix) | PASS | With the production patch stashed, the CLI admitted the statement that implied a €1,000 opening over an empty account and returned a null rejection reason (`tests/test_opening_balance.py:169`). |
| C3 Change | PASS | The check sits at the planned admission boundary, where the CLI can reject the whole statement before staging its lines and the user can retry after correcting the ledger (`src/autobook/pipeline/admission.py:457`, `tests/test_opening_balance.py:633`). |
| C4 Verification (red→green) | PASS | The ten changed test modules reproduced 502 failures on the pre-fix tree and all 1,025 tests passed after patch restoration, including the whole-statement rejection and fixed-reason assertions (`tests/test_opening_balance.py:115`, `tests/test_opening_balance.py:169`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | An older multi-currency row that `propose` queues without searching can reserve January’s only candidate during admission. The CLI rejected the €981 close and admitted €966 even though December held no match (`src/autobook/pipeline/admission.py:1508`, `src/autobook/pipeline/correlator.py:170`). |
| T1 Structure | PASS | The typed reader boundary carries the exact account-and-currency balance, including loader padding, so admission can compare integer cents without parsing ledger text (`src/autobook/book/reader.py:1325`, `src/autobook/book/reader.py:1361`). |
| T2 Shape | FAIL | The glossary tells users to expect a ledger comparison whenever there is no earlier balance, which misstates the approved exemption when a later same-currency statement can anchor the chain (`docs/design/architecture/10-quality-risks-glossary.md:96`, `docs/design/architecture/05-building-block-view.md:678`). |
| T3 Runtime | FAIL | An exempt bookmarked statement can now abort the call with exit 2 before the bookmark is checked. The same OFX, valid bookmark, and loadable plugin ledger admitted with exit 0 on the base (`src/autobook/pipeline/admission.py:1448`, `src/autobook/pipeline/admission.py:1461`, `src/autobook/cli.py:369`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The gate recorded the expected absence, and the substantive audit runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm the rollout of `existing` v5 and the prior art for the remaining changed paths — consumers need the new wire shape together, and the supplied history cannot establish merged and closed or rejected work for every path (`src/autobook/contracts.py:122`, `src/autobook/contracts.py:1353`, `brief.md:36`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether the refusal and the approved stderr diagnostic fit the handover workflow — operators must correct the opening ledger before import, and captured stderr can retain the account and balances (`tests/test_opening_balance.py:633`, `.oss-scanner/threat_model.md:216`). |

### Additional CLI evidence

- For `Assets:Multi` configured with two currencies, the ledger held €1,000 plus a €15 debit dated December 30. I admitted two files without balances, January 1–2 with a €4 debit and December 28–30 with a €15 debit dated December 29. The December row was queued with `matched_entry = NULL`. The January close included the €4 debit and another €15 debit dated January 3. That January line had the December 30 entry as its unique candidate under the opening adjustment, so the expected close was €981. The CLI rejected €981 with a €15 opening difference, admitted €966, and left both €15 lines queued without matches. The existing earlier-row test exercises a single-currency source, and the multi-currency test exercises a single run (`tests/test_opening_balance.py:380`, `tests/test_opening_balance.py:480`, `src/autobook/pipeline/admission.py:1435`).
- For a separate `Assets:Multi` ledger, I verified that the reader loaded an EUR bookmark and a plugin transaction whose €15 movement matched the January line, with an unbooked cost on the other posting. The same dated-balance file admitted on the base and refused on the patch with “the ledger cannot be searched” and no JSON outcome. The variant without a closing balance admitted on the patch. The bookmark exemption needs to apply before candidate materialization can fail (`tests/ledger/test_existing.py:578`, `src/autobook/book/reader.py:1044`, `src/autobook/pipeline/admission.py:1448`).

### Gate evidence and prior art

- The frozen verify log records 1,025 green tests and 502 assertion or test-body failures out of 1,025 on red, with zero setup or collection errors. Local Python 3.13 reproduced those totals. Ruff, mypy, typos, docs checks, and the runtime-only licence scan passed locally (`gate-logs/C4-verify.log:26`, `gate-logs/C4-verify.log:29981`, `gate-logs/C4-ci.log:186`).
- Local collection found 4,959 tests. The broader local run passed 4,826 tests, with one failure and 117 setup errors attributable to socket permission denials in `tests/test_paperless.py`. Docker access was also denied locally. The frozen Python 3.14 CI log shows 4,944 tests passed and 15 deselected, and the container log shows the image was rebuilt and collected 4,956 tests (`gate-logs/C4-ci.log:155`, `gate-logs/C4-testenv-collect.log:10`, `gate-logs/C4-testenv-collect.log:41`).
- The threat-model gate log and the local changed-path check agree that the threat model was updated. The diagnostic assertions cover fixed stored and JSON reasons and the separate stderr detail (`gate-logs/T2-threat-model.log:10`, `tests/test_opening_balance.py:115`, `.oss-scanner/threat_model.md:212`).
- The brief records path-based review of `admission.py`, `contracts.py`, `reader.py`, and `cli.py`, tracing #160, #161, #238, and #224, and records the closed-unmerged search. I queried Git history for every path in the diff. Each existing path resolved to the same synthetic base commit, and the new test had no history. The scratch target has no remote or PR records, which leaves the remaining path-specific prior art for sign-off (`brief.md:36`, `docs/design/proposals/draft/0005-beancount-ledger.md:871`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 355, opening against the ledger

Two concrete cases break the rule. I reproduced both through `autobook propose` (and `decide`) on a scratch copy of the target. The red→green evidence itself holds.

## Findings

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/admission.py:1433`: **a wrong first balance is admitted, and the right one refused, when the line that books the early entry is already staged but dated after the judged balance.** `_opening` searches only `view.lines(start, through)`, so an admitted line of the same unbroken run that lies after the closing balance's date never takes its entry out of the ledger's balance.
  - Setup: the ledger holds +1000.00 on 2025-12-01 and -15.00 on 2025-12-30. A statement of 3 to 5 January without a closing balance, with a -15.00 line on the 3rd, is admitted. `propose` stages that line as `match_existing` on the December entry.
  - Next comes the statement of 1 to 2 January with a -4.00 line on the 2nd. The bank books the 15.00 only on the 3rd, so the right closing balance is **996.00**.
  - 996.00 is **rejected** ("the ledger has 985.00 EUR, the statement opens with 1000.00 EUR"). The ledger is right, so the user has nothing to correct, and handing the file over again cannot help.
  - **981.00**, wrong by 15.00, is **admitted**. It becomes the anchor, so the ledger is not compared again: a statement of 6 to 31 January closing at 965.00 is then admitted too.
  - One statement of 1 to 5 January with the same two lines, closing at 981.00, is judged correctly. Only the split breaks it.
  - Criterion 5 says "a line whose only `match_existing` candidate is dated before `coverage_start`", and criterion 6 runs the check "with both statements' lines". Neither limits the adjustment to lines up to the balance's date. That limit belongs to the derived opening, which `view.total` already sums separately.
  - Searching the staged lines after `through` as well, for the adjustment only, fixes both directions. With that change the 511 tests of `test_opening_balance.py`, `test_admission.py`, `test_balance_chain.py` and `test_staging.py` still pass, so no test covers this today. Please add both the 996.00 and the 981.00 case.

- NEEDS-HUMAN [human] — `src/autobook/pipeline/admission.py:1503-1504` (also `docs/design/architecture/05-building-block-view.md:696-697`): **the check overrides a user who has already said that the entry is not the line's.** An approved row with a typed account still has the early entry taken out for it.
  - Setup: the same ledger. January, with a -15.00 line on the 3rd and no closing balance, is admitted. In the review file the user types `Expenses:Rent` on that row and approves it. Staging then has it `approved` with `matched_entry` NULL, so the December entry is another payment, and the bank's balance on 31 December is 985.00.
  - February (-20.00) closing at the right **950.00** is **rejected**. **965.00**, wrong by 15.00, is **admitted** and becomes the anchor.
  - The patch documents this choice, and it follows the letter of 0005 (`0005-beancount-ledger.md:865`) and of the brief ("search each line that is already staged under its own proposal ID"). Neither text discusses a row the user has decided otherwise. The decision: should an approved row that is matched to nothing still adjust the balance? Leaving such rows out of the adjustment would be a small change.

## The evidence

- I re-ran it. With the fix, `test_opening_balance.py`, `test_admission.py`, `test_balance_chain.py` and `test_match_existing.py` pass (532). With `src/` reverted, 36 of the 48 tests in `test_opening_balance.py` fail; 35 of them go through `autobook propose`.
- The "502 of 1025 failed" in `check-gates.json` overstates the proof. Most of those failures lie outside `test_opening_balance.py`, in modules that now pass the new required `balance_queries` argument (`tests/test_transfer_screen.py:123`, for example), which the old contract refuses. The behavioural proof is the 36 above.

## Attempted and not refuted

- Mutants that a test catches: the uncovered-day guard, the start of the run, the bookmark exemption, the anchoring rule, the zero-line guard, the "not whole cents" rejection, ignoring or keeping all claims, a line's own proposal ID, currencies held in staging, sources with several currencies, taking an entry out once, and judging only the first periodless statement.
- Mutants that survive without a behaviour I could show to differ: `<=` for `<` in the `earlier` filter, dropping its date condition, either half of the entry key, and the `unverified` set (no row can have that status before #38). I do not raise these.
- By reading, I found no fault in the exact cents arithmetic, the order after the chain rules, the retry and the rescan of rejected files, or the move of `return_skipped()` before admission inside the one transaction.
- Not re-run: the full `nox` gate, for which I rely on `gate-logs/C4-ci.log`.

<!-- pdca:leaf-complete -->

### Advisory — security-review

**Attacker-reachable inputs this diff touches:** the OFX file's lines, period and closing balance (threat model, *Where untrusted input enters*, item 1). They now decide a comparison with the ledger, and two reasons print values on standard error. The ledger is read for its balance only (item 4; trusted once the load guards pass). Memos and names reach none of the new code.

## Findings

- NEEDS-HUMAN [human] — **A statement rejected for its opening balance is admitted on the next handover, with the ledger unchanged, once a later month was admitted.** No severity: the threat model's High item covers only the cases its admission bullet compares, and that bullet exempts this one. `src/autobook/pipeline/admission.py:1412` skips the check as soon as any admitted statement states a balance that can anchor.
  - **Input and who controls it:** two ordinary OFX files from the driver, and a driver or user who hands a rejected file over again. No attacker is needed.
  - **Shown by:** I ran this through `autobook propose` on synthetic data. The ledger holds only an opening entry of 985.00 EUR, dated 2026-01-10. Hand over January (one line of -15.00, closing 985.00) and February (one line of -20.00, closing 965.00) in one call. January is rejected ("the ledger has 0.00 EUR, the statement opens with 1000.00 EUR") and February is admitted. Hand the same January file over again without touching the ledger: exit 0, admitted.
  - **What goes wrong:** January's -15.00 is then proposed on top of an opening entry that already includes it. If the user approves it, the ledger is 15.00 off the bank, which is what the check exists to stop. The refusal is lost without a message.
  - **Why a human:** the code does what the brief says, and the human confirmed that an older statement arriving later is not judged (*Open questions*, 2). The brief does not say that this also lets through a file the check has just refused. Either accept that and write it down as a known gap, or judge again a file whose recorded rejection is this reason. If this is already among the deferred findings, it needs no second decision.

No implementation defect found for the builder.

## What I checked, without a finding

- **Private data:** the values go only into `Outcome.detail`. `_describe` (`src/autobook/cli.py:798`) leaves it out of `--json`, and only `exc.reason` is stored. A mismatching statement with a marked FITID, name and memo showed none of them on standard error. The account, day and amounts shown there are the exception the human confirmed, and the threat model now states it. The second judging in `_scan_rejected` cannot attach these values to another reason: it takes a detail only with failing balance pairs, which the new rejections never carry.
- **Whole or nothing:** `_opening` runs before anything is staged and only reads. A periodless first call is still rejected whole on a mismatch. Moving `return_skipped` ahead of admission stays inside the one transaction, so a refused run rolls it back.
- **Money:** integer cents and exact `Decimal` sums throughout, no float. A balance that is not whole cents rejects the statement.
- **Extreme input:** lines and a closing balance at the 64-bit limits, and a period ending 9999-12-31, are rejected cleanly with correct figures. A period from 0001-01-01 is covered by the patch's own test, which passes.
- **Taking an entry out of the balance:** each entry is taken out once, and claims of other rows count. A payment that recurs at the same amount just before the period can make a right ledger be refused (985.00 in the ledger and in the statement, rejected). That follows from the rule in proposal 0005, fails closed, and the message shows the adjusted balance. Booking the January payment resolved it in my run.
- **Resource use:** one mismatching file took 0.30 s with 2,000 lines and 1.01 s with 4,000; without a closing balance, so not judged, 0.31 s and 0.81 s. 48 mismatching files over a ledger of 10,000 entries took 1.12 s. I have no timings of the unpatched code.
- **Tests:** `tests/test_opening_balance.py` passes here (48 tests). It covers the rejecting cases as well as the friendly ones: claims, currencies, coverage gaps, bookmarks and re-handover after a correction. It has no case for the finding above.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C5 Causal adequacy — An older multi-currency row that `propose` queues without searching can reserve January’s only candidate during admission. The CLI rejected the €981 close and admitted €966 even though December held no match (`src/autobook/pipeline/admission.py:1508`, `src/autobook/pipeline/correlator.py:170`).
- [ ] T5 Judgment — Confirm the rollout of `existing` v5 and the prior art for the remaining changed paths — consumers need the new wire shape together, and the supplied history cannot establish merged and closed or rejected work for every path (`src/autobook/contracts.py:122`, `src/autobook/contracts.py:1353`, `brief.md:36`).
- [ ] Validation — fitness-to-purpose — Decide whether the refusal and the approved stderr diagnostic fit the handover workflow — operators must correct the opening ledger before import, and captured stderr can retain the account and balances (`tests/test_opening_balance.py:633`, `.oss-scanner/threat_model.md:216`).
- [ ] `src/autobook/pipeline/admission.py:1433`: **a wrong first balance is admitted, and the right one refused, when the line that books the early entry is already staged but dated after the judged balance.** `_opening` searches only `view.lines(start, through)`, so an admitted line of the same unbroken run that lies after the closing balance's date never takes its entry out of the ledger's balance.
- [ ] `src/autobook/pipeline/admission.py:1503-1504` (also `docs/design/architecture/05-building-block-view.md:696-697`): **the check overrides a user who has already said that the entry is not the line's.** An approved row with a typed account still has the early entry taken out for it.
- [ ] **A statement rejected for its opening balance is admitted on the next handover, with the ledger unchanged, once a later month was admitted.** No severity: the threat model's High item covers only the cases its admission bullet compares, and that bullet exempts this one. `src/autobook/pipeline/admission.py:1412` skips the check as soon as any admitted statement states a balance that can anchor.
- [ ] **The brief quotes half of the rule that its own message design breaks.** *Reason and message* cites the threat model's "A reason is fixed text" to keep amounts out of the *recorded reason*, then puts account, day, both balances and difference on standard error (criterion 1). The same sentence (`.oss-scanner/threat_model.md:212-216`) goes on: "and so is **every line of standard error `propose` writes about a statement** … a memo, name, account or institution ID, **amount** or path never reaches either". Ch.5 repeats it for the report: "the argument position and the fixed reason only" (`05-building-block-view.md:3176-3177`). A test is named for it, `test_nothing_private_reaches_standard_error_or_a_stored_reason` (`tests/test_admission.py:2613`). The brief says the human confirmed "values on standard error only", but does not say this breaks a stated privacy invariant, so that confirmation may have been uninformed. Neither passage is in the *Documents* list. Revise: state the conflict, ask the human to confirm it explicitly, and add `threat_model.md:212-216` and ch.5 `:3176` to the edits.
- [ ] **Criterion 4 leaves a permanent bypass, the one the brief rejects under *Alternatives*.** Across calls: (1) February is admitted with no closing balance, so unjudged (case 6). (2) January arrives later with a dated closing balance; it "ends before the first admitted statement", so it is not judged (case 4). (3) March arrives with a closing balance; `_check` anchors it on January (`admission.py:749-760`), so it is never `no_predecessor` and never judged. The ledger is never compared for that account. *Alternatives* refuses another design because it "would then switch the check off for good". The stated justification, "the pair rule already compares it with its neighbour", also fails here: February has no balance to pair with. It fails too when a gap separates the older statement from the admitted ones. `tests/test_balance_chain.py:196-205` already admits statements in this order (`tail` without a balance, then `JAN`). This contradicts 0005 `:871-873` ("a statement that disagrees with it is never admitted") and the brief's *Invariant to restore*. Revise: exempt an older statement only where an already-judged balance vouches for it through the pair rule, or narrow the invariant and have the human accept the hole knowingly.
- [ ] **A closing balance dated after the period end is not handled, and the rule as written can falsely reject.** `_period` allows `DTASOF` later than `DTEND` and says the days between are not covered (`admission.py:969-995`); lines there are refused (`:1002`). For a first statement `_check` returns `no_predecessor` *before* it tests coverage (`:749-754`). The brief's trigger ("`_check` returns `no_predecessor`") therefore fires, and its formula ("C minus every line … from `coverage_start` through E") treats unseen days as having no movement. A period of 1 to 10 February with a balance dated the 20th and one unseen payment on the 15th would be rejected as "opening balance does not match the ledger" although the ledger is right. The normal chain records `uncovered_day` for this. Revise: say what happens when a day through E is uncovered, and add a criterion.
- [ ] **The *Design* trigger and criterion 4 disagree for the same balances.** Criterion 4 does not judge when there is "an earlier admitted statement that has a dated closing balance". *Design / Where* judges whenever `_check` finds no anchor. A balance dated after its own statement's period is dated but never anchors (`admission.py:673-675`), so the statement after it is judged by *Design* and exempt by criterion 4. An older statement that *overlaps* the first admitted one has the same problem: criterion 4 exempts only one that "ends before" it starts, while *Design* exempts one that "arrives before all admitted ones". Do and Check could each pick a different reading. Revise: give one predicate and use it in both places.
- [ ] **The adjustment does not say how claims are treated, and case 6 depends on it.** The search excludes entries claimed by *other* proposal IDs (`correlator.py`, `_search`: `claim[3] != line.proposal_id`). In case 6 the first statement's lines are already staged and `propose` has classified them, so one may already claim the pre-period entry. If admission searches with temporary IDs, or passes `store.claims()` without the rows' real IDs, that entry looks taken, no adjustment is made, and the later statement is falsely rejected. The brief covers `multi_currency_sources` but not `claims` or `unverified`. Case 5 is tested only for a first statement. Revise: state the claims input, and add a case 5 + 6 test where the first statement's line already claims the entry.
- [ ] **Merging this leaves the governing design contradicting the code.** The brief departs from 0005 on where the amounts go, but its *Documents* list omits 0005 and mentions the departure only in the PR description. Left stale: 0005 `:860-861` ("with both amounts and the difference in its reason") and `:3019-3020`. The issue's "Done when" also asks for "the account, the date and both balances in the reason", so its literal criterion will not be met. The human's confirmation is not in `notes.json`; the only comment there is the triage bot's. Revise: add 0005 to the document edits, and have the decision recorded on the issue.
- [ ] **Promised behaviour has no criterion.** *What the ledger gives* adds a second rejection, with "a fixed reason of its own", when the balance cannot be given in exact cents. None of the eight cases tests it, and the brief gives no wording. `_moved_cents` returns None for a posting without a finite number, an inexact sum or a sub-cent total (`reader.py:1322-1355`), so an old sub-cent posting in the account would block every first statement. Revise: add the red→green case and the reason text.
- [ ] **"The threat model" is ambiguous.** The cited lines (`:212`, `:271-337`, `:1424`) fit `.oss-scanner/threat_model.md` (1,499 lines). The repo also has `docs/design/architecture/14-threat-model.md`, which has only 261 lines, and Do reads only this brief. Revise: give the full path.
- [ ] **High by the letter of the scale ("a statement is admitted whose opening balance disagrees with the ledger"), low likelihood; the usual effect is a false refusal, not a bad admission.** `src/autobook/pipeline/admission.py:1428` (`view.lines(start, through)`).
- [ ] C1 Spec — Confirm prior art by affected path before sign-off. The brief records searches for four files, and the target documents the earlier chain work. The supplied single-commit target has no remote or closed/rejected PR records to verify full path coverage. `brief.md:36`, `docs/design/architecture/09-build-order-and-roadmap.md:47`.
- [ ] T5 Judgment — Approve the `existing` v5 cutover at sign-off. Check whether any consumers or saved payloads still use v4, because the parser now accepts only v5. `brief.md:87`, `src/autobook/contracts.py:122`, `src/autobook/contracts.py:1351`.
- [ ] `src/autobook/pipeline/admission.py:1428`: **a line dated after the balance's date never adjusts the ledger, even when Autobook has already matched it to the early entry.** A correct statement is refused and a wrong one admitted.
- [ ] **High** (threat model, High list: "a statement is admitted whose opening balance disagrees with the ledger", `.oss-scanner/threat_model.md:1439`), `src/autobook/pipeline/admission.py:1479-1506` (the docstring accepts it at `:1494-1495`). **The adjustment ignores a decision the user has already made, so the check gives the opposite answer.** No attacker is needed: two payments of the same amount within five days are enough.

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
- Iteration delta (if iterating): Auto-iterate (round 3): rebuilding for the implementation-level findings — C5 Causal adequacy — An older multi-currency row that `propose` queues without searching can reserve January’s only candidate during admission. The CLI rejected the €981 close and admitted €966 even though December held no match (`src/autobook/pipeline/admission.py:1508`, `src/autobook/pipeline/correlator.py:170`).; `src/autobook/pipeline/admission.py:1433`: **a wrong first balance is admitted, and the right one refused, when the line that books the early entry is already staged but dated after the judged balance.** `_opening` searches only `view.lines(start, through)`, so an admitted line of the same unbroken run that lies after the closing balance's date never takes its entry out of the ledger's balance.. Deferred, not addressed here: 11 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-31

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 8 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
