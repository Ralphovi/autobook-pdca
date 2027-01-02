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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (539 of 1062 failed), green with it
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

Review of issue #355, which adds a first-statement opening-balance check to `autobook propose` so a mismatch rejects the whole file before staging.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines which balance can be compared, which earlier payments can adjust it, and how the user can correct and retry a refusal. `brief.md:10`, `brief.md:47`, `docs/design/proposals/draft/0005-beancount-ledger.md:854` |
| C2 Reproduction (red pre-fix) | PASS | With the production patch stashed, the CLI admitted a statement that opened at €1,000 against a zero ledger balance. `tests/test_opening_balance.py:176`, `.review/red.log:3493` |
| C3 Change | PASS | The whole-file rejection precedes staging and follows the existing admission checks, so a mismatch leaves no new rows and uncovered days through the closing date defer the comparison. `src/autobook/pipeline/admission.py:464`, `src/autobook/pipeline/admission.py:1417`, `docs/design/architecture/06-runtime-view.md:249` |
| C4 Verification (red→green) | PASS | The independent Python 3.13 run reproduced 539 failures before the fix and all 1,062 tests passed after restoration. The frozen Python 3.14 and container logs supply the full gate and container collection results. `gate-logs/C4-verify.log:26`, `gate-logs/C4-verify.log:31504`, `gate-logs/C4-ci.log:156`, `gate-logs/C4-testenv-collect.log:41` |
| C5 Causal adequacy | PASS | The CLI rejects the €965 close and accepts the €950 close when a saved create or a kept edit makes the earlier ledger payment a separate booking. The same test distinguishes a kept edit that still agrees with the candidate. `tests/test_opening_balance.py:889`, `tests/test_opening_balance.py:918`, `tests/test_opening_balance.py:942` |
| T1 Structure | PASS | The typed answer from the same ledger load supplies exact account and currency balances while keeping ledger parsing and padding inside the ledger package. `src/autobook/cli.py:561`, `src/autobook/book/reader.py:1361` |
| T2 Shape | NEEDS-HUMAN | Confirm consumers can move to `existing` v5 — the strict parser requires the new version and balance field. The plan-approved standard-error exception is reflected in the threat model. `src/autobook/contracts.py:122`, `src/autobook/contracts.py:1353`, `.oss-scanner/threat_model.md:216`, `brief.md:87` |
| T3 Runtime | FAIL | Each candidate's kept-edit check reloads the entire pending queue inside the staging write transaction. Through `propose`, doubling matching rows from 32 to 64 increased queue rows materialized from 1,089 to 4,225. `src/autobook/pipeline/correlator.py:184`, `src/autobook/pipeline/disposition.py:381`, `src/autobook/staging.py:959` |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check, and the publish gate reruns their substantive audit. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN | Complete the prior-art search across merged and closed or rejected work for the additional changed paths — earlier decisions could constrain the matching and staging changes, and the brief records a search by only four paths. `brief.md:36`, `src/autobook/pipeline/disposition.py:329`, `src/autobook/staging.py:1081` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm that stopping the first comparable handover until the user corrects the ledger fits the catch-up workflow — a disagreement now returns exit 7 and stages none of that file's lines. `tests/test_opening_balance.py:124`, `tests/test_opening_balance.py:176`, `tests/test_opening_balance.py:1063` |

### Evidence

- The target matched the supplied patch. I stashed the production changes while keeping the round's tests, then restored the changes and reran the same ten test files against real Beancount on Python 3.13. The original CLI failure reproduced independently of the contract-constructor failures in the red leg. Formatting, lint, mypy, typo and documentation checks, and the runtime licence scan also passed locally.
- Docker socket access was denied by the review sandbox. The frozen log shows 4,993 tests collected inside the test environment. Local collection completed with 4,996. The local full suite passed 4,863 tests. The sandbox denied TCP socket creation in all 118 remaining Paperless cases (117 setup errors and one test failure), and the frozen nox gate passed all 4,981 selected tests. `.review/full.log:105`, `.review/full.log:4441`, `gate-logs/C4-ci.log:156`
- The independent changed-path check confirmed the threat-model update documented in `gate-logs/T2-threat-model.log:10`.
- For the runtime measurement, I staged a statement without a closing balance and gave each line one earlier ledger payment of a distinct amount. I counted calls and rows returned by `Store.open_proposals` while handing over the next statement with the correct close. Both handovers succeeded. With 32 and 64 staged lines the command read the queue 34 and 66 times, respectively. The repeated reads also materialized the stored columns for unrelated pending rows.
- The brief records path searches for `admission.py`, `contracts.py`, `reader.py`, and `cli.py` and cites #160, #161, #224, and #238. The supplied target contains one synthetic base commit and no remote. The bundle contains no query results for additional changed paths such as `correlator.py`, `disposition.py`, and `staging.py`. `brief.md:36`

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 355, iteration 5

Verdict: **I could not refute the fix.** I found one documentation defect and one overstated figure in the gate evidence. I ran everything on scratch copies of `$PDCA_TARGET`, with beancount 3.x in a throwaway virtualenv.

## Findings

- NEEDS-HUMAN [impl] — `docs/design/architecture/05-building-block-view.md:3205-3210`: **the description of `propose` still gives the old order.** It says `propose` "admits each `FILE` …, makes the `skipped` rows `pending` again, and then, for the pending rows, searches the ledger". The patch reversed this: `store.return_skipped()` now runs at `src/autobook/cli.py:566`, before `admission.admit_statements` at `:580`. The patch corrected the same statement at `05-building-block-view.md:1604` ("Before admission") but not here, so the chapter contradicts itself. The order matters. With `return_skipped()` removed from its new place, 4 tests fail, among them the `skipped` case of `test_an_entry_of_an_older_line_outside_the_run_stays_in_the_balance`. Fix: name the return of the skipped rows before the admission of the files.

- `check-gates.json`, row C4-verify: **"red without the fix (539 of 1062 failed)" overstates the behavioural evidence.** In `gate-logs/C4-verify.log`, about 458 of the errors are `TypeError: ExistingRequest.__init__() got an unexpected keyword argument 'balance_queries'`. Those are existing contract tests that build the new request, and they would be red for any body behind the new field. The real proof is `tests/test_opening_balance.py`. I reproduced it: 67 of 79 fail with `src/` reverted, nearly all by admitting a statement that must be rejected, and 79 of 79 pass with the fix. The verdict stands on those 67. Nothing to change.

## Attempted, could not refute

- **This round's defect** (`src/autobook/pipeline/admission.py:1450-1520`). I re-ran the human's reproduction through `autobook propose` and `decide`: 965.00 is rejected and 950.00 is admitted. A pending row with a kept edit gives the same result. So does a source with several currencies, marked `s` with another account typed, which the suite does not cover.
- **Disagreement with `propose`.** I fuzzed 1,200 random worlds through the CLI, in one single-currency account. They had early and in-period entries, older lines outside the run, and approved, skipped and typed-over rows. The amount the check takes out always equalled the early entries that `propose` itself then matched to lines of the run. It was non-zero in 234 of them. Priced entries, trade rules and ledger edits after a decision were not in the fuzz.
- **Tests that would pass without the fix.** I made 21 single mutations of the new code. 18 are caught, including the `line.key not in known` guard, each half of `Store.ids_creating`, `passed_over`, the trade-line exception and the `< first` bound. The three survivors change no result as far as I can trace:
  - `unverified` replaced by an empty set (`:1509`): the reason changes, the candidate does not.
  - `row.period_end` instead of `min(day, row.period_end)` (`:1410`): the sum and the coverage test stop at the balance's date anyway.
  - `<= first` in `disposition.claims_before`: those rows are searched under their own IDs anyway.
- **Other inputs.** These all behave as the brief says:
  - Both months in one call, handed over in reverse order.
  - One early transfer between two of the user's accounts, with both first statements in one call.
  - A rejected statement, which leaves the existing rows' status, match and approved account unchanged.
- **Regressions.** The suite without `tests/live` gave 4,980 passed and 1 failed. The failure came from my relative `PYTHONPATH`, and that module passes (33 of 33) with an absolute one.

I did not raise the three points the human left undecided: two candidates where the user chose one, the strict adjustment when the unadjusted balances already agree, and the exemption once a later month with a balance is admitted.

<!-- pdca:leaf-complete -->

### Advisory — security-review

**Attacker-reachable inputs this diff touches:** OFX file contents (threat model input 1: line dates, amounts, currencies, closing balance and, indirectly, memos through the rules that decide what an older row holds) and the loaded ledger entries (input 4). They reach the new admission check `_opening` / `_booked_later` and a new line on standard error. No model, pack, paperless or ledger-write path is touched.

## Findings

No Critical, High or Medium finding. Two Low ones. The threat model's scale names neither class. I rated them Low because both fail closed and nothing wrong is booked or leaked.

- NEEDS-HUMAN [human] — **Low, `src/autobook/pipeline/admission.py:1437`: a correct first statement over a correct ledger is rejected when an equal payment recurs across the period start.**
  - **Input:** ordinary bank lines; no attacker needed.
  - **What goes wrong:** the bank booked -15.00 on 30 December, before the period, and the user entered it on that day. A second, separate -15.00 falls on 3 January and is not in the ledger yet. The December entry is then the only `match_existing` candidate of the January line, so it is taken out of a ledger balance that was right.
  - **Shown by** (run in a scratch copy, with this patch's test helpers): `ledger(world, OPENED, EARLY)`, then `january("970.00")`. It exits 7 with "the ledger has 985.00 EUR (1000.00 EUR without the entries that the bank booked later), the statement opens with 985.00 EUR, difference -15.00 EUR".
  - **Why it matters:** the raw balances agree, yet the message states as fact that the bank booked the entry later, and the documents tell the user to correct the ledger. That invites a wrong edit to a right ledger. The user cannot overrule it in review either, because nothing is staged. Booking the 3 January payment by hand gets the statement admitted (also run).
  - **Why this is for a human:** the code follows proposal 0005 §5 as written, and `test_an_entry_dated_before_the_period_is_taken_out` pins this exact rejection. The choice is whether to keep the rule, also accept a statement that agrees without the adjustment (which weakens the check), or only word the message as a guess and name the way out.

- **Low, `src/autobook/pipeline/disposition.py:383` (called through `admission.py:1511`): quadratic work inside the store's write transaction.**
  - **Input:** the number of lines in an OFX file, controlled by the driver or converter.
  - **What goes wrong:** `passed_over` reads and rebuilds every open proposal again for each searched line that has one candidate. The cost is those lines times the open rows, all under `BEGIN IMMEDIATE`.
  - **Shown by:** n staged lines of -15.00 on 3 January, the test file's `CONVERTED` entry (which is never claimed, so every line finds it), then a one-line statement for 1 to 2 January. With a closing balance the second call took 0.7 s, 2.7 s and 10.7 s for n = 500, 1000 and 2000. Without one it took at most 0.1 s.
  - **Reach:** it needs thousands of lines with a candidate within five days of the period start, so a normal statement is not affected. Reading the open rows once per call would remove it. Not worth a rebuild on its own.

## Checked, no finding

- **Partial admission:** `_opening` runs before `store.admit` and before any recheck is written (`admission.py:456-475`), so a rejected statement stages nothing. It runs after every other rule, so their reasons and holds stand.
- **Ways round the check:** a periodless first call, a retried file, a balance dated after its period, an uncovered day, an older month handed over later, a second currency, and a bookmark that is invalid or in another currency. Each is either compared or exempt for a reason the brief and the threat model list.
- **Money:** integer cents throughout. `_money` uses `divmod`. The ledger sum reuses the exact, bounded `_moved_cents`, and a balance that is not whole cents rejects the statement.
- **Privacy:** the account, day and balances go to standard error only for the two new reasons. The stored reason and `--json` carry the fixed text (`hand_over` in the new tests asserts it). No memo, payee name, bank ID or path is in the detail. The brief decided this exception and the threat model records it, so I do not raise it, though a driver that keeps standard error will also keep balances.
- **Boundary and SQL:** `beancount` stays inside the ledger package. The new f-string SQL interpolates only the constant `_CREATES`; the values are bound.
- **Order change:** `return_skipped` now runs before admission, still in the one transaction, so a refused call rolls it back.
- **Tests:** the new tests cover rejections as well as the friendly path. `tests/test_opening_balance.py` passes in my scratch copy (79 passed), and the frozen C4 logs show red without the fix and green with it. Fixtures are synthetic.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] T2 Shape — Confirm consumers can move to `existing` v5 — the strict parser requires the new version and balance field. The plan-approved standard-error exception is reflected in the threat model. `src/autobook/contracts.py:122`, `src/autobook/contracts.py:1353`, `.oss-scanner/threat_model.md:216`, `brief.md:87`
- [x] T5 Judgment — Complete the prior-art search across merged and closed or rejected work for the additional changed paths — earlier decisions could constrain the matching and staging changes, and the brief records a search by only four paths. `brief.md:36`, `src/autobook/pipeline/disposition.py:329`, `src/autobook/staging.py:1081`
- [x] Validation — fitness-to-purpose — Confirm that stopping the first comparable handover until the user corrects the ledger fits the catch-up workflow — a disagreement now returns exit 7 and stages none of that file's lines. `tests/test_opening_balance.py:124`, `tests/test_opening_balance.py:176`, `tests/test_opening_balance.py:1063`
- [x] `docs/design/architecture/05-building-block-view.md:3205-3210`: **the description of `propose` still gives the old order.** It says `propose` "admits each `FILE` …, makes the `skipped` rows `pending` again, and then, for the pending rows, searches the ledger". The patch reversed this: `store.return_skipped()` now runs at `src/autobook/cli.py:566`, before `admission.admit_statements` at `:580`. The patch corrected the same statement at `05-building-block-view.md:1604` ("Before admission") but not here, so the chapter contradicts itself. The order matters. With `return_skipped()` removed from its new place, 4 tests fail, among them the `skipped` case of `test_an_entry_of_an_older_line_outside_the_run_stays_in_the_balance`. Fix: name the return of the skipped rows before the admission of the files.
- [x] **Low, `src/autobook/pipeline/admission.py:1437`: a correct first statement over a correct ledger is rejected when an equal payment recurs across the period start.**
- [x] **The brief quotes half of the rule that its own message design breaks.** *Reason and message* cites the threat model's "A reason is fixed text" to keep amounts out of the *recorded reason*, then puts account, day, both balances and difference on standard error (criterion 1). The same sentence (`.oss-scanner/threat_model.md:212-216`) goes on: "and so is **every line of standard error `propose` writes about a statement** … a memo, name, account or institution ID, **amount** or path never reaches either". Ch.5 repeats it for the report: "the argument position and the fixed reason only" (`05-building-block-view.md:3176-3177`). A test is named for it, `test_nothing_private_reaches_standard_error_or_a_stored_reason` (`tests/test_admission.py:2613`). The brief says the human confirmed "values on standard error only", but does not say this breaks a stated privacy invariant, so that confirmation may have been uninformed. Neither passage is in the *Documents* list. Revise: state the conflict, ask the human to confirm it explicitly, and add `threat_model.md:212-216` and ch.5 `:3176` to the edits.
- [x] **Criterion 4 leaves a permanent bypass, the one the brief rejects under *Alternatives*.** Across calls: (1) February is admitted with no closing balance, so unjudged (case 6). (2) January arrives later with a dated closing balance; it "ends before the first admitted statement", so it is not judged (case 4). (3) March arrives with a closing balance; `_check` anchors it on January (`admission.py:749-760`), so it is never `no_predecessor` and never judged. The ledger is never compared for that account. *Alternatives* refuses another design because it "would then switch the check off for good". The stated justification, "the pair rule already compares it with its neighbour", also fails here: February has no balance to pair with. It fails too when a gap separates the older statement from the admitted ones. `tests/test_balance_chain.py:196-205` already admits statements in this order (`tail` without a balance, then `JAN`). This contradicts 0005 `:871-873` ("a statement that disagrees with it is never admitted") and the brief's *Invariant to restore*. Revise: exempt an older statement only where an already-judged balance vouches for it through the pair rule, or narrow the invariant and have the human accept the hole knowingly.
- [x] **A closing balance dated after the period end is not handled, and the rule as written can falsely reject.** `_period` allows `DTASOF` later than `DTEND` and says the days between are not covered (`admission.py:969-995`); lines there are refused (`:1002`). For a first statement `_check` returns `no_predecessor` *before* it tests coverage (`:749-754`). The brief's trigger ("`_check` returns `no_predecessor`") therefore fires, and its formula ("C minus every line … from `coverage_start` through E") treats unseen days as having no movement. A period of 1 to 10 February with a balance dated the 20th and one unseen payment on the 15th would be rejected as "opening balance does not match the ledger" although the ledger is right. The normal chain records `uncovered_day` for this. Revise: say what happens when a day through E is uncovered, and add a criterion.
- [x] **The *Design* trigger and criterion 4 disagree for the same balances.** Criterion 4 does not judge when there is "an earlier admitted statement that has a dated closing balance". *Design / Where* judges whenever `_check` finds no anchor. A balance dated after its own statement's period is dated but never anchors (`admission.py:673-675`), so the statement after it is judged by *Design* and exempt by criterion 4. An older statement that *overlaps* the first admitted one has the same problem: criterion 4 exempts only one that "ends before" it starts, while *Design* exempts one that "arrives before all admitted ones". Do and Check could each pick a different reading. Revise: give one predicate and use it in both places.
- [x] **The adjustment does not say how claims are treated, and case 6 depends on it.** The search excludes entries claimed by *other* proposal IDs (`correlator.py`, `_search`: `claim[3] != line.proposal_id`). In case 6 the first statement's lines are already staged and `propose` has classified them, so one may already claim the pre-period entry. If admission searches with temporary IDs, or passes `store.claims()` without the rows' real IDs, that entry looks taken, no adjustment is made, and the later statement is falsely rejected. The brief covers `multi_currency_sources` but not `claims` or `unverified`. Case 5 is tested only for a first statement. Revise: state the claims input, and add a case 5 + 6 test where the first statement's line already claims the entry.
- [x] **Merging this leaves the governing design contradicting the code.** The brief departs from 0005 on where the amounts go, but its *Documents* list omits 0005 and mentions the departure only in the PR description. Left stale: 0005 `:860-861` ("with both amounts and the difference in its reason") and `:3019-3020`. The issue's "Done when" also asks for "the account, the date and both balances in the reason", so its literal criterion will not be met. The human's confirmation is not in `notes.json`; the only comment there is the triage bot's. Revise: add 0005 to the document edits, and have the decision recorded on the issue.
- [x] **Promised behaviour has no criterion.** *What the ledger gives* adds a second rejection, with "a fixed reason of its own", when the balance cannot be given in exact cents. None of the eight cases tests it, and the brief gives no wording. `_moved_cents` returns None for a posting without a finite number, an inexact sum or a sub-cent total (`reader.py:1322-1355`), so an old sub-cent posting in the account would block every first statement. Revise: add the red→green case and the reason text.
- [x] **"The threat model" is ambiguous.** The cited lines (`:212`, `:271-337`, `:1424`) fit `.oss-scanner/threat_model.md` (1,499 lines). The repo also has `docs/design/architecture/14-threat-model.md`, which has only 261 lines, and Do reads only this brief. Revise: give the full path.
- [x] **High by the letter of the scale ("a statement is admitted whose opening balance disagrees with the ledger"), low likelihood; the usual effect is a false refusal, not a bad admission.** `src/autobook/pipeline/admission.py:1428` (`view.lines(start, through)`).
- [x] C1 Spec — Confirm prior art by affected path before sign-off. The brief records searches for four files, and the target documents the earlier chain work. The supplied single-commit target has no remote or closed/rejected PR records to verify full path coverage. `brief.md:36`, `docs/design/architecture/09-build-order-and-roadmap.md:47`.
- [x] T5 Judgment — Approve the `existing` v5 cutover at sign-off. Check whether any consumers or saved payloads still use v4, because the parser now accepts only v5. `brief.md:87`, `src/autobook/contracts.py:122`, `src/autobook/contracts.py:1351`.
- [x] `src/autobook/pipeline/admission.py:1428`: **a line dated after the balance's date never adjusts the ledger, even when Autobook has already matched it to the early entry.** A correct statement is refused and a wrong one admitted.
- [x] **High** (threat model, High list: "a statement is admitted whose opening balance disagrees with the ledger", `.oss-scanner/threat_model.md:1439`), `src/autobook/pipeline/admission.py:1479-1506` (the docstring accepts it at `:1494-1495`). **The adjustment ignores a decision the user has already made, so the check gives the opposite answer.** No attacker is needed: two payments of the same amount within five days are enough.
- [x] T5 Judgment — Confirm the rollout of `existing` v5 and the prior art for the remaining changed paths — consumers need the new wire shape together, and the supplied history cannot establish merged and closed or rejected work for every path (`src/autobook/contracts.py:122`, `src/autobook/contracts.py:1353`, `brief.md:36`).
- [x] `src/autobook/pipeline/admission.py:1503-1504` (also `docs/design/architecture/05-building-block-view.md:696-697`): **the check overrides a user who has already said that the entry is not the line's.** An approved row with a typed account still has the early entry taken out for it.
- [x] **A statement rejected for its opening balance is admitted on the next handover, with the ledger unchanged, once a later month was admitted.** No severity: the threat model's High item covers only the cases its admission bullet compares, and that bullet exempts this one. `src/autobook/pipeline/admission.py:1412` skips the check as soon as any admitted statement states a balance that can anchor.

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
- Plan advisory: 8 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
- Opening check: word the "bank booked later" message as a guess and name the way out.
- Opening check: read the pending queue once per call, not once per line.
