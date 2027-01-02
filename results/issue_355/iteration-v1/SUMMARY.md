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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (488 of 1009 failed), green with it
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

Review of issue #355, which adds an opening-balance check to `autobook propose` so the first comparable statement is rejected whole when it disagrees with the ledger.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines when comparison is due, which prior ledger entries can adjust it, and what a refusal leaves in staging. `brief.md:9–23`, `docs/design/proposals/draft/0005-beancount-ledger.md:854`. |
| C2 Reproduction (red pre-fix) | PASS | With production changes stashed, the CLI mismatch test failed because a statement implying a €1,000 opening was admitted over an empty account. `tests/test_opening_balance.py:138`, `gate-logs/C4-verify.log:28207`. |
| C3 Change | PASS | The change stays within first-statement admission and its reader contract, so the existing staging transaction still owns the admission decision. `src/autobook/cli.py:556`, `src/autobook/pipeline/admission.py:447`. |
| C4 Verification (red→green) | PASS | Independent bundle rerun reproduced 488 failures before the fix and 1,009 passes after it. The frozen full suite passed 4,928 tests, and both local and container collection found 4,940 tests. `gate-logs/C4-verify.log:29417`, `gate-logs/C4-ci.log:153`, `gate-logs/C4-testenv-collect.log:41`. |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Make the adjustment respect payments reclaimed by earlier pending lines outside the coverage run. The CLI admitted a €983 closing balance that should fail and rejected the correct €968 closing balance while the earlier line kept the payment. `src/autobook/pipeline/admission.py:1479`, `src/autobook/pipeline/disposition.py:795`. |
| T1 Structure | PASS | The ledger package still owns exact account-and-currency arithmetic, and the typed answer carries fractional-cent failure across the boundary. `src/autobook/book/reader.py:1325`, `src/autobook/book/reader.py:1361`, `src/autobook/contracts.py:649`. |
| T2 Shape | PASS | The approved stderr exception is documented, and CLI tests confirmed that staging and JSON carry the fixed reason without the account or amounts. `.oss-scanner/threat_model.md:216`, `tests/test_opening_balance.py:84`, `gate-logs/T2-threat-model.log:10`. |
| T3 Runtime | PASS | The CLI tests confirmed no staging on a failed periodless first call and successful re-handover of a rejected file after correction. `tests/test_opening_balance.py:382`, `tests/test_opening_balance.py:413`. |
| T4 Contribution | N/A | Contribution artifacts are drafted after Check. The substantive gate reruns at publish. `gate-logs/T4-contribution.log:10`. |
| T5 Judgment | PASS | The prior-art check traced affected paths through merged history and checked closed work. The original chain decision and the later bookmark contract leave the opening comparison for this issue. `brief.md:36`, `docs/design/proposals/draft/0005-beancount-ledger.md:871`. |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm the rollout can accept the `existing` version 5 compatibility break and that the approved stderr detail fits the intended driver setup. Consumers must upgrade together, and drivers that retain stderr will retain balances. `src/autobook/contracts.py:122`, `docs/design/architecture/05-building-block-view.md:134`, `brief.md:70`. |

### C5 reproduction

On a synthetic ledger, book €1,000 on December 1 and a −€15 payment on December 31. Through `autobook propose`, admit January 3–4 with a −€2 line on January 4 and no closing balance. Then admit January 1 with a −€15 line and no closing balance. Confirm that January 1 matches the December payment. In separate runs from that state, submit January 5 with a −€15 line. The €968 close should pass (€985 ledger opening less €17 in the covered run), but it exits 7. The €983 close exits 0 and stages the January 5 line without a match. The existing test exercises the opposite ordering, where the pending line outside the run is later. `tests/test_opening_balance.py:365`.

### Gate and prior-art evidence

- Local format, lint, type, licence, spelling, and docs checks passed. The local full run passed 4,810 tests. All 118 remaining selected tests hit the sandbox’s loopback socket restriction in the Paperless module. The sandbox also denied Docker access. The frozen host log supplies the full-suite result, and the frozen container log supplies in-image collection. `tests/test_paperless.py:116`, `gate-logs/C4-ci.log:153`, `gate-logs/C4-testenv-collect.log:10`.
- Reviewed history by all 22 changed paths at the target base and confirmed the chain and bookmark predecessors. GitHub returned zero closed unmerged PRs. Open PR #376 shares two files with the patch and changes separate review-file instructions. [Admission core #160](https://github.com/Ralphovi/autobook/issues/160), [Balance chain #161](https://github.com/Ralphovi/autobook/issues/161), [Bookmark contract #238](https://github.com/Ralphovi/autobook/issues/238), [Review-file PR #376](https://github.com/Ralphovi/autobook/pull/376).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — issue 355

**Verdict: refuted in one path.** The claims input of the adjustment gives a wrong verdict in both
directions (first finding). The red→green evidence itself holds. I re-ran it in a scratch copy
(beancount 3.x, pytest, no Docker).

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/admission.py:1479-1482`: `_booked_before` drops the
  claims of **every** open row (`again`), but then searches only the lines of the judged run. An
  open row *outside* the run therefore loses its entry to a line inside it. `propose` searches all
  open rows together, oldest first (`src/autobook/pipeline/disposition.py:749-830`), and gives the
  entry to that older row.
  Reproduced through `autobook propose`. The ledger holds +1000.00 on 2025-12-01 and one -15.00
  dated 2025-12-30. Two statements without a closing balance are admitted in this order:
  1 to 5 January with a -15.00 line on 2 January, then 28 to 30 December with a -15.00 line on
  29 December. Staging then has the 29 December row as `match_existing` on that entry and the
  2 January row unmatched. Next comes 1 to 31 January, holding the same 2 January line:
  - closing **970.00** (opens with 985.00, and the ledger has 985.00): **rejected**, with "the
    ledger has 985.00 EUR (1000.00 EUR without the earlier entries that its lines book) … difference
    -15.00 EUR". The ledger is right, and the user is told to correct it.
  - closing **985.00** (opens with 1000.00, and the ledger has 985.00): **admitted**. This breaks
    the brief's invariant that no statement is admitted that disagrees with its ledger.

  The brief asks to leave out "the claims of the rows whose match this run finds again", but here
  that match is never found again. One fix: search the source's other open rows along with the
  run's lines, in the same order, and count only the run's lines in the adjustment.
  `test_a_pending_match_of_a_line_outside_the_run_does_not_hold_the_entry`
  (`tests/test_opening_balance.py:365`) covers only an outside row *later* than the line. It needs
  a twin with an earlier one, in both directions.

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/admission.py:1486`: nothing tests the "dated before
  `coverage_start`" half of criterion 5. With `and entry.entry.date < first` deleted, all 32 tests of
  `tests/test_opening_balance.py` still pass, and so does the rest of the suite (the one failure
  is explained under *Evidence*). The code is right, but a regression would refuse the most
  ordinary case: a payment the user has already booked *inside* the period. With the mutant, a
  ledger of 1000.00 plus -15.00 on 2026-01-05 rejects January closing at 985.00; the patch admits
  it. The `on-the-first-day` case (`tests/test_opening_balance.py:178`) misses it, because its -7.00
  entry matches no line. Add a test with an in-period entry of the line's own amount.

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/admission.py:1435`: the guard `if line.amount_cents`
  is untested. Without it, a judged statement with a 0.00 line raises an uncaught `ContractError`
  ("amount_cents: must be non-zero") out of `propose`, and the suite stays green. The patch handles
  such a statement correctly today. One test with a zero line pins it.

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/admission.py:1480`: nothing shows that the *remaining*
  claims count. With `claims = []`, `tests/test_opening_balance.py`, `tests/test_admission.py` and
  `tests/test_balance_chain.py` all pass (412). The brief requires that "the other claims … count as
  they do there". Add a case where an **approved** row outside the run holds the entry, so that a line
  inside it must not take the entry out.

## Evidence

- **The red→green is real, but the gate's headline number overstates it.** `check-gates.json` says
  "488 of 1009 failed". In `gate-logs/C4-verify.log`, 466 of those are in the five edited contract and
  correlator test modules, nearly all with `TypeError: ExistingRequest.__init__() got an unexpected
  keyword argument 'balance_queries'`. They show a changed signature, not the defect. The proof is the
  22 failures in `tests/test_opening_balance.py`. I got the same 22 failed / 10 passed without the
  fix, and 32 passed with it. 21 of the 22 go through `cli propose`, the production path; the other
  (`test_the_balance_crosses_the_boundary_as_a_contract`) fails only on the missing name.
- In my copy `tests/test_review_file_cases.py` has one failure, also on the unmodified patch. Its
  nested `pytest --collect-only` cannot import the package in my environment. The gate's run is
  green, so I do not count it.

## Attempted and not refuted

- A balance dated before its period is rejected earlier (`admission.py:1052-1053`), so the
  "every day covered" test cannot pass vacuously.
- Judging a rejected file again in `_scan_rejected` keeps the mismatch's reason and its values on
  standard error: only `DOES_NOT_RECONCILE` has its detail replaced.
- An entry fitting several lines, two candidates for one line, a pad, a sub-account, another currency,
  an invalid bookmark and a periodless first call all behave as the brief says.
- Neither the stored reason nor `--json` carries an account or an amount.

<!-- pdca:leaf-complete -->

### Advisory — security-review

**Attacker-reachable inputs this diff touches:** OFX contents (item 1: line dates and amounts, `CURDEF`, `LEDGERBAL`/`DTASOF`, period) and the FITID as line key (item 3), both supplied by driver and converter; and ledger entries as other writers and plugins leave them at load (item 4). No memo, payee, review-file, paperless, model or pack input is read by the changed code.

## Findings

- NEEDS-HUMAN [human] — **High by the letter of the scale ("a statement is admitted whose opening balance disagrees with the ledger"), low likelihood; the usual effect is a false refusal, not a bad admission.** `src/autobook/pipeline/admission.py:1428` (`view.lines(start, through)`).
  - **Input:** how the driver splits the statements, and the order in which it hands them over. No attacker is needed.
  - **What goes wrong:** only lines dated up to the closing balance's day are searched for an entry the user dated before the period. The ledger's balance the day before still includes such an entry when the line it belongs to is dated just after that day, in the next statement. The ±5-day match window makes this reachable when the balance falls within about four days of the first day, as with daily or very short exports.
  - **Shown** with a synthetic probe through `propose`. Ledger entry: -15.00 on 2025-12-30. Statement A: 1–2 January, one line of -4.00, balance 996.00, so it opens at 1000.00. Statement B: 3–31 January, one line of -15.00 on the 3rd, no closing balance.
    1. *Right ledger refused.* The ledger opens with 1000.00 on 1 December, so it is right once the early payment is allowed for. With B already admitted, A is rejected: "the ledger has 985.00 EUR, the statement opens with 1000.00 EUR, difference 15.00 EUR". Handing A and B over in one call also rejects A. The message sends the user to correct a ledger that is right.
    2. *Wrong ledger admitted.* The ledger opens with 1015.00, 15.00 too much, and B is already admitted. A is admitted, because the error equals the early entry.
  - **Why a human:** proposal 0005 §5 limits the adjustment to "a line of the statement", which the code follows, and B's line cannot be known when A is judged first. Options are to accept and document the limit, to defer the check when the balance lies within the match window of `coverage_start`, or to also search lines already staged after the balance's day (this fixes only the case where B came first). `tests/test_opening_balance.py` has no case where the early entry belongs to a line after the balance's day.

## Checked, no finding

- **Whole or not at all:** `_opening` runs before anything is staged (`admission.py:881`, `:891`), and `_scan_rejected` only re-judges. A rejection stages nothing and raises no hold of its own. A periodless first call is withdrawn whole, and the tests cover it.
- **Bypasses:** a statement without a closing balance, or with one dated after its period, does not switch the check off, because neither counts as an anchor. An invalid bookmark, or one in another currency, does not exempt. All are tested.
- **Money:** integer cents and `Decimal` under the exact-sum context. A sub-cent, non-finite or oversized ledger sum gives `None` and is rejected. `_money` uses integer arithmetic only. No float.
- **Privacy:** account, day and amounts go only into `Outcome.detail`, shown on standard error. This is the exception the brief records as human-confirmed, and the threat model now states it. The stored reason and `--json` keep the fixed text, and tests assert this. No memo, name, institution ID or path is added.
- **Output forging:** the only file-supplied text in the new message is the currency, and `_ledger` (`admission.py:985-999`) has already required it to be declared by the account's `open` and by the configuration.
- **Claims:** the search is `match_existing`'s own, a row's own claim does not hide its entry, each entry is taken out once, and nothing is claimed or written.
- **Boundary:** `beancount` stays inside the ledger package. The balance crosses as a typed, validated contract.
- **Resource use:** the check adds a ledger pass for each judged statement, and a second for each rejected one. A synthetic first statement of 1,500 lines was judged and rejected in about 0.2 s.
- **Test coverage:** apart from the case above, the bundle's tests cover the refusing paths and not only the friendly one. C4-verify is red without the fix and green with it. I ran only my four probes, not the full suite.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C5 Causal adequacy — Make the adjustment respect payments reclaimed by earlier pending lines outside the coverage run. The CLI admitted a €983 closing balance that should fail and rejected the correct €968 closing balance while the earlier line kept the payment. `src/autobook/pipeline/admission.py:1479`, `src/autobook/pipeline/disposition.py:795`.
- [ ] Validation — fitness-to-purpose — Confirm the rollout can accept the `existing` version 5 compatibility break and that the approved stderr detail fits the intended driver setup. Consumers must upgrade together, and drivers that retain stderr will retain balances. `src/autobook/contracts.py:122`, `docs/design/architecture/05-building-block-view.md:134`, `brief.md:70`.
- [ ] `src/autobook/pipeline/admission.py:1479-1482`: `_booked_before` drops the claims of **every** open row (`again`), but then searches only the lines of the judged run. An open row *outside* the run therefore loses its entry to a line inside it. `propose` searches all open rows together, oldest first (`src/autobook/pipeline/disposition.py:749-830`), and gives the entry to that older row. Reproduced through `autobook propose`. The ledger holds +1000.00 on 2025-12-01 and one -15.00 dated 2025-12-30. Two statements without a closing balance are admitted in this order: 1 to 5 January with a -15.00 line on 2 January, then 28 to 30 December with a -15.00 line on 29 December. Staging then has the 29 December row as `match_existing` on that entry and the 2 January row unmatched. Next comes 1 to 31 January, holding the same 2 January line:
- [ ] `src/autobook/pipeline/admission.py:1486`: nothing tests the "dated before `coverage_start`" half of criterion 5. With `and entry.entry.date < first` deleted, all 32 tests of `tests/test_opening_balance.py` still pass, and so does the rest of the suite (the one failure is explained under *Evidence*). The code is right, but a regression would refuse the most ordinary case: a payment the user has already booked *inside* the period. With the mutant, a ledger of 1000.00 plus -15.00 on 2026-01-05 rejects January closing at 985.00; the patch admits it. The `on-the-first-day` case (`tests/test_opening_balance.py:178`) misses it, because its -7.00 entry matches no line. Add a test with an in-period entry of the line's own amount.
- [ ] `src/autobook/pipeline/admission.py:1435`: the guard `if line.amount_cents` is untested. Without it, a judged statement with a 0.00 line raises an uncaught `ContractError` ("amount_cents: must be non-zero") out of `propose`, and the suite stays green. The patch handles such a statement correctly today. One test with a zero line pins it.
- [ ] `src/autobook/pipeline/admission.py:1480`: nothing shows that the *remaining* claims count. With `claims = []`, `tests/test_opening_balance.py`, `tests/test_admission.py` and `tests/test_balance_chain.py` all pass (412). The brief requires that "the other claims … count as they do there". Add a case where an **approved** row outside the run holds the entry, so that a line inside it must not take the entry out.
- [ ] **High by the letter of the scale ("a statement is admitted whose opening balance disagrees with the ledger"), low likelihood; the usual effect is a false refusal, not a bad admission.** `src/autobook/pipeline/admission.py:1428` (`view.lines(start, through)`).
- [ ] **The brief quotes half of the rule that its own message design breaks.** *Reason and message* cites the threat model's "A reason is fixed text" to keep amounts out of the *recorded reason*, then puts account, day, both balances and difference on standard error (criterion 1). The same sentence (`.oss-scanner/threat_model.md:212-216`) goes on: "and so is **every line of standard error `propose` writes about a statement** … a memo, name, account or institution ID, **amount** or path never reaches either". Ch.5 repeats it for the report: "the argument position and the fixed reason only" (`05-building-block-view.md:3176-3177`). A test is named for it, `test_nothing_private_reaches_standard_error_or_a_stored_reason` (`tests/test_admission.py:2613`). The brief says the human confirmed "values on standard error only", but does not say this breaks a stated privacy invariant, so that confirmation may have been uninformed. Neither passage is in the *Documents* list. Revise: state the conflict, ask the human to confirm it explicitly, and add `threat_model.md:212-216` and ch.5 `:3176` to the edits.
- [ ] **Criterion 4 leaves a permanent bypass, the one the brief rejects under *Alternatives*.** Across calls: (1) February is admitted with no closing balance, so unjudged (case 6). (2) January arrives later with a dated closing balance; it "ends before the first admitted statement", so it is not judged (case 4). (3) March arrives with a closing balance; `_check` anchors it on January (`admission.py:749-760`), so it is never `no_predecessor` and never judged. The ledger is never compared for that account. *Alternatives* refuses another design because it "would then switch the check off for good". The stated justification, "the pair rule already compares it with its neighbour", also fails here: February has no balance to pair with. It fails too when a gap separates the older statement from the admitted ones. `tests/test_balance_chain.py:196-205` already admits statements in this order (`tail` without a balance, then `JAN`). This contradicts 0005 `:871-873` ("a statement that disagrees with it is never admitted") and the brief's *Invariant to restore*. Revise: exempt an older statement only where an already-judged balance vouches for it through the pair rule, or narrow the invariant and have the human accept the hole knowingly.
- [ ] **A closing balance dated after the period end is not handled, and the rule as written can falsely reject.** `_period` allows `DTASOF` later than `DTEND` and says the days between are not covered (`admission.py:969-995`); lines there are refused (`:1002`). For a first statement `_check` returns `no_predecessor` *before* it tests coverage (`:749-754`). The brief's trigger ("`_check` returns `no_predecessor`") therefore fires, and its formula ("C minus every line … from `coverage_start` through E") treats unseen days as having no movement. A period of 1 to 10 February with a balance dated the 20th and one unseen payment on the 15th would be rejected as "opening balance does not match the ledger" although the ledger is right. The normal chain records `uncovered_day` for this. Revise: say what happens when a day through E is uncovered, and add a criterion.
- [ ] **The *Design* trigger and criterion 4 disagree for the same balances.** Criterion 4 does not judge when there is "an earlier admitted statement that has a dated closing balance". *Design / Where* judges whenever `_check` finds no anchor. A balance dated after its own statement's period is dated but never anchors (`admission.py:673-675`), so the statement after it is judged by *Design* and exempt by criterion 4. An older statement that *overlaps* the first admitted one has the same problem: criterion 4 exempts only one that "ends before" it starts, while *Design* exempts one that "arrives before all admitted ones". Do and Check could each pick a different reading. Revise: give one predicate and use it in both places.
- [ ] **The adjustment does not say how claims are treated, and case 6 depends on it.** The search excludes entries claimed by *other* proposal IDs (`correlator.py`, `_search`: `claim[3] != line.proposal_id`). In case 6 the first statement's lines are already staged and `propose` has classified them, so one may already claim the pre-period entry. If admission searches with temporary IDs, or passes `store.claims()` without the rows' real IDs, that entry looks taken, no adjustment is made, and the later statement is falsely rejected. The brief covers `multi_currency_sources` but not `claims` or `unverified`. Case 5 is tested only for a first statement. Revise: state the claims input, and add a case 5 + 6 test where the first statement's line already claims the entry.
- [ ] **Merging this leaves the governing design contradicting the code.** The brief departs from 0005 on where the amounts go, but its *Documents* list omits 0005 and mentions the departure only in the PR description. Left stale: 0005 `:860-861` ("with both amounts and the difference in its reason") and `:3019-3020`. The issue's "Done when" also asks for "the account, the date and both balances in the reason", so its literal criterion will not be met. The human's confirmation is not in `notes.json`; the only comment there is the triage bot's. Revise: add 0005 to the document edits, and have the decision recorded on the issue.
- [ ] **Promised behaviour has no criterion.** *What the ledger gives* adds a second rejection, with "a fixed reason of its own", when the balance cannot be given in exact cents. None of the eight cases tests it, and the brief gives no wording. `_moved_cents` returns None for a posting without a finite number, an inexact sum or a sub-cent total (`reader.py:1322-1355`), so an old sub-cent posting in the account would block every first statement. Revise: add the red→green case and the reason text.
- [ ] **"The threat model" is ambiguous.** The cited lines (`:212`, `:271-337`, `:1424`) fit `.oss-scanner/threat_model.md` (1,499 lines). The repo also has `docs/design/architecture/14-threat-model.md`, which has only 261 lines, and Do reads only this brief. Revise: give the full path.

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
- Iteration delta (if iterating): Auto-iterate (round 1): rebuilding for the implementation-level findings — C5 Causal adequacy — Make the adjustment respect payments reclaimed by earlier pending lines outside the coverage run. The CLI admitted a €983 closing balance that should fail and rejected the correct €968 closing balance while the earlier line kept the payment. `src/autobook/pipeline/admission.py:1479`, `src/autobook/pipeline/disposition.py:795`.; `src/autobook/pipeline/admission.py:1479-1482`: `_booked_before` drops the claims of **every** open row (`again`), but then searches only the lines of the judged run. An open row *outside* the run therefore loses its entry to a line inside it. `propose` searches all open rows together, oldest first (`src/autobook/pipeline/disposition.py:749-830`), and gives the entry to that older row. Reproduced through `autobook propose`. The ledger holds +1000.00 on 2025-12-01 and one -15.00 dated 2025-12-30. Two statements without a closing balance are admitted in this order: 1 to 5 January with a -15.00 line on 2 January, then 28 to 30 December with a -15.00 line on 29 December. Staging then has the 29 December row as `match_existing` on that entry and the 2 January row unmatched. Next comes 1 to 31 January, holding the same 2 January line:; `src/autobook/pipeline/admission.py:1486`: nothing tests the "dated before `coverage_start`" half of criterion 5. With `and entry.entry.date < first` deleted, all 32 tests of `tests/test_opening_balance.py` still pass, and so does the rest of the suite (the one failure is explained under *Evidence*). The code is right, but a regression would refuse the most ordinary case: a payment the user has already booked *inside* the period. With the mutant, a ledger of 1000.00 plus -15.00 on 2026-01-05 rejects January closing at 985.00; the patch admits it. The `on-the-first-day` case (`tests/test_opening_balance.py:178`) misses it, because its -7.00 entry matches no line. Add a test with an in-period entry of the line's own amount.; `src/autobook/pipeline/admission.py:1435`: the guard `if line.amount_cents` is untested. Without it, a judged statement with a 0.00 line raises an uncaught `ContractError` ("amount_cents: must be non-zero") out of `propose`, and the suite stays green. The patch handles such a statement correctly today. One test with a zero line pins it.; `src/autobook/pipeline/admission.py:1480`: nothing shows that the *remaining* claims count. With `claims = []`, `tests/test_opening_balance.py`, `tests/test_admission.py` and `tests/test_balance_chain.py` all pass (412). The brief requires that "the other claims … count as they do there". Add a case where an **approved** row outside the run holds the entry, so that a line inside it must not take the entry out.. Deferred, not addressed here: 9 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-31

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 8 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
