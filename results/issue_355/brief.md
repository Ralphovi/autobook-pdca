# Design proposal — issue 355 / first-statement-against-the-ledger

> The Plan artifact (design-proposal form). Do reads ONLY this file. The rule is proposal 0005
> §5, *Opening against the ledger* (`docs/design/proposals/draft/0005-beancount-ledger.md:854-873`),
> already merged. Line numbers are on `main` at `7d10819`.

- **Slug:** first-statement-against-the-ledger
- **Kind:** enhancement (design proposal)
- **Goal:** `autobook propose` rejects an account's first statement, whole, when the opening balance derived from it differs from the ledger's balance at the end of the day before it starts. Today it is admitted with `not_possible`/`no_predecessor` and its lines are proposed on top of a ledger that disagrees with the bank.
- **Success criterion:** Through `autobook propose`, on synthetic ledgers and statements:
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
- **Falsifiability:** Red on the host under C4-verify (pytest, no Docker). Case 1 was run on `main`: a statement with a derived opening of 1,000.00 over an empty ledger account is admitted with exit 0. Cases 1, 6 (rejection), 7, 10, the rejections inside 3, 4 and 5, and the later rejection in 9 fail without the change (a ledger with the 10.005 posting loads, and its statement is admitted on `main`). Case 2, the rest of 4 and 9, and case 11 are guards. A test must import new names inside its body: if the module fails to import on the red leg, C4-verify can prove nothing.
- **Invariant to restore:** No statement is admitted that disagrees with the ledger it starts from, and a refused one leaves nothing staged. Sources: proposal 0005 §5 (`:854-873`) and §11.3 (`:3017-3020`); AGENTS.md:339-342; and three rules of the harness's catalogue, given here in full because Do cannot open it: a statement is admitted whole or not at all, and is never repaired; money is never held in binary floating point; it is `Decimal` or integer cents, added under an explicit context. "Disagrees" is judged once per account and currency, at the first closing balance that can be compared; statements after that are held to it by the chain and the pair rule.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Conflicts with:** 289, 361, 364, 370, 373, 375
- **Ordering note:** Shares `cli.py` with 289, 361 and 375, `correlator.py` with 364, and ch.5 with all but 289. Nothing here builds on another bundle.
- **Surfaces:** data
- **Scope:** The check at admission, the ledger balance it needs through the reader's contract, its reason and message, and the documents that call it unbuilt. / out of scope: writing a bookmark, and admission against one (#274); the check again when a statement completes (§10.3 step 7); a declared gap or a chain restart; investment statements (#127); proposing an opening entry or any other repair; new staging columns.
- **Difficulty:** high
- **External dependencies:** none
- **Test file:** tests/test_opening_balance.py
- **Citations expected:** Do must cite path:line on the target branch for every change. Callsites to use:
  - `_moved_cents` (`src/autobook/book/reader.py:1322-1355`): how a bookmark's ledger balance is summed exactly, in cents, for the account itself.
  - `disposition_rows(..., existing=functools.partial(_existing, reading))` (`src/autobook/cli.py:566-574`): how the pipeline is handed the loaded ledger without importing `beancount`.
  - `correlator.match_existing` (`src/autobook/pipeline/correlator.py:141`), `search_of` and `ledger_request` (`:762`): the one search for candidates.
- **Prior-art check (triage cycles):** Searched by path (`admission.py`, `contracts.py`, `reader.py`, `cli.py`): #160 and #161 built the chain and decided "the ledger seeds nothing" (D3), which 0005 has since superseded for this comparison only; #238 added the bookmarks to the contract; #224 named the gap. No open PR and no closed unmerged PR in the repository.
- **Disposition hint:** new-feature

## Motivation

If the ledger lacks a payment made before the first statement, or holds one twice, every later balance is off by that amount. Autobook would notice only when a statement completes, after its lines have been booked. At admission the user can still correct the ledger and hand the file over again.

## Design

**Where.** In admission, per account and balance currency, beside the statement's own check (`_check`, `admission.py:736-760`; `_periodless_link`, `:1293`). The ledger is no anchor: the recorded check stays `not_possible`/`no_predecessor`, and `balance_anchor` stays empty.

**Which statement.** One rule, used here and in criterion 4. A statement is judged when all of these hold:

- it states a dated closing balance;
- no admitted statement of the source has a balance in that currency that can anchor, that is, one dated on a day its own statement covers (`_View._anchors`, `:673-676`), before or after this one;
- the account and currency have no valid bookmark;
- every day from `coverage_start` through the balance's date is covered in that currency, by this statement or an admitted one.

`no_predecessor` alone is not the rule: `_check` returns it before it looks at coverage (`:749-754`), and also for an older statement. With an uncovered day the sum would miss lines nobody has seen, and a right ledger would be refused.

**Which day.** Follow the admitted coverage of that source and currency back from the statement without a gap; its first day is `coverage_start`. For a first statement that is its own first day. That one rule covers case 6 too: with the closing balance C of the statement dated E, the derived opening is C minus every line in the balance currency from `coverage_start` through E, each counted once.

**When a statement arrives before all admitted ones** (an older month handed over later), this check does not judge it, provided one of those states a balance that can anchor. The pair rule compares the two balances once every day between them is covered; until then nothing compares the older one, as today. Where none of them states such a balance, the older statement is the first that can be compared, and it is judged. Otherwise it would become the anchor of every later one, and the ledger would never be compared.

**Several files in one call** are judged in the fixed order. If January is rejected, February becomes the first statement and is judged by the same rule.

**What the ledger gives.** The balance of an account and currency through a day, in cents, exact, over the account itself. It crosses the boundary as a typed contract (ch.5 §5.1), so the `existing` request and answer grow a section for it, and the document's version follows the contract's own rule. A balance that cannot be given exactly in cents rejects the statement (fail closed), with a fixed reason of its own.

**The adjustment** uses the correlator's search, never a second one. A line counts if the search finds exactly one candidate, whether it would match it or queue it for confirmation. 0005 makes no exception for a source with several currencies, so its lines count too, each currency on its own. `match_existing` queues every line of such a source without searching (`multi_currency_sources`), so for this comparison the lines have to be searched like any others; nothing is matched or claimed by it.

**Claims.** The search leaves out entries that *other* proposal IDs claim (`correlator._search`), so its input decides the result. Search each line that is already staged under its own proposal ID, and a line of the new statement under one that no staged row has. As `propose` does for its own search (`disposition._search`, `rechosen`), leave out the claims of the rows whose match this run finds again. The other claims and the `unverified` rows count as they do there.

**Reason and message.** The documents disagree. 0005 (`:860-861`, `:3019-3020`) and the issue want both balances and the difference "in the reason". The threat model (`.oss-scanner/threat_model.md:212-216`, "A reason is fixed text"), ch.5 (*Admission*: the memo-format numbers "are the only part of any reason that comes from the input") and `admission.py:59-61` rule that out for the recorded reason, which staging and `--json` carry. So the recorded reason is the fixed sentence of 0005, and the values go into the detail that `propose` prints in brackets on standard error for the user who ran it (`cli.py:586`). `_describe` (`cli.py:793`) does not export the detail; keep it so. Update the comment on `Outcome.detail` (`admission.py:157`), which rules values out.

This breaks a second written rule, not only the wording of 0005. The same sentence of the threat model goes on: "and so is every line of standard error `propose` writes about a statement", and an "account … amount or path never reaches either". Ch.5 (`05-building-block-view.md:3176-3177`) says the line carries "the argument position and the fixed reason only". The change makes one exception to both, for this reason and the one of case 10, and writes it down in both places: standard error goes to the user who ran the command, but a driver or a service that keeps it keeps the balances too. No other reason gets values, and no memo, name, institution ID or path is shown. `test_nothing_private_reaches_standard_error_or_a_stored_reason` (`tests/test_admission.py:2613`) stays as it is and green. The new tests also assert that neither the stored reason nor `--json` holds an account or an amount.

**Documents.** ch.5 (*Admission*: its list of reasons and `:639-641`, and the contract, `:90-130`), ch.6 §6.2 (`:197-209`), ch.5's line on standard error (`:3176-3177`), ch.9 order 5 (`:47`), the module docstring of `admission.py` (`:57-61`), and the threat model, always `.oss-scanner/threat_model.md` and not ch.14 (`:212-216`, `:271-337`, `:1424`). Proposal 0005 too, at `:860-861` and `:3019-3020`: the reason is the fixed sentence, and the account, the day, both amounts and the difference stand on standard error. `:871-873` keeps its rule.

**Existing tests.** Many statements in `tests/test_admission.py` and `tests/test_balance_chain.py` state a balance that their empty ledgers contradict. Give those worlds the opening entry they imply. Do not loosen the check and do not take the balances out of the statements.

## Alternatives considered

- **Amounts in the recorded reason.** It is what the issue's words say. Not taken: it would put balances into staging and `--json`, against a rule admission states for every reason.
- **Admit with a warning.** 0005 rejects; a warning is missed exactly when it matters.
- **A reader method outside the contract.** Shorter, but the contracts are the only way to the ledger for the pipeline, and a test could no longer hand admission a ledger's answer.
- **Judge only a source without any admitted statement.** A first statement without a closing balance would then switch the check off for good.

## Impact & compatibility

- A user who starts with an account whose opening balance is not booked gets exit 7 where the statement was admitted before. That is the purpose; the message says what to correct.
- Sources that already have an admitted statement with a closing balance are not judged again. No migration.
- The contract changes, which INTEGRATION §4 leaves to the human at sign-off.

## Open questions

None. The human confirmed both points below on 2026-12-31, after the plan review.

1. **Values on standard error.** The recorded reason stays fixed text, with the values on standard error only. This is confirmed as an exception to the threat model and ch.5, which forbid values there as well (*Reason and message*).
2. **An older statement that arrives later** is not judged, except where no admitted statement states a balance that can anchor.

The PR description names the first as a departure from the wording of the issue and of 0005. The decision is not recorded on the issue yet; that is the human's to post.

Plan-review response: all eight findings accepted. The clash with the threat model and ch.5 over standard error is stated, and the human has confirmed the exception (*Open questions*, 1), and both passages are on the edit list. One rule now says which statement is judged, in *Which statement* and criterion 4; it closes the bypass, and the human has confirmed it (*Open questions*, 2). Uncovered days, the balance that is not whole cents, and claims have cases 9 to 11. 0005 is on the document list, and the threat model has its full path.

## STOP discipline

Draft only until Check sign-off. Pushing to a feature/draft branch and opening a draft PR
MAY happen during the cycle (useful for CI feedback). The PR MUST NOT be marked ready before
sign-off accepts.

## Iteration 1 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 1): rebuilding for the implementation-level findings — C5 Causal adequacy — Make the adjustment respect payments reclaimed by earlier pending lines outside the coverage run. The CLI admitted a €983 closing balance that should fail and rejected the correct €968 closing balance while the earlier line kept the payment. `src/autobook/pipeline/admission.py:1479`, `src/autobook/pipeline/disposition.py:795`.; `src/autobook/pipeline/admission.py:1479-1482`: `_booked_before` drops the claims of **every** open row (`again`), but then searches only the lines of the judged run. An open row *outside* the run therefore loses its entry to a line inside it. `propose` searches all open rows together, oldest first (`src/autobook/pipeline/disposition.py:749-830`), and gives the entry to that older row. Reproduced through `autobook propose`. The ledger holds +1000.00 on 2025-12-01 and one -15.00 dated 2025-12-30. Two statements without a closing balance are admitted in this order: 1 to 5 January with a -15.00 line on 2 January, then 28 to 30 December with a -15.00 line on 29 December. Staging then has the 29 December row as `match_existing` on that entry and the 2 January row unmatched. Next comes 1 to 31 January, holding the same 2 January line:; `src/autobook/pipeline/admission.py:1486`: nothing tests the "dated before `coverage_start`" half of criterion 5. With `and entry.entry.date < first` deleted, all 32 tests of `tests/test_opening_balance.py` still pass, and so does the rest of the suite (the one failure is explained under *Evidence*). The code is right, but a regression would refuse the most ordinary case: a payment the user has already booked *inside* the period. With the mutant, a ledger of 1000.00 plus -15.00 on 2026-01-05 rejects January closing at 985.00; the patch admits it. The `on-the-first-day` case (`tests/test_opening_balance.py:178`) misses it, because its -7.00 entry matches no line. Add a test with an in-period entry of the line's own amount.; `src/autobook/pipeline/admission.py:1435`: the guard `if line.amount_cents` is untested. Without it, a judged statement with a 0.00 line raises an uncaught `ContractError` ("amount_cents: must be non-zero") out of `propose`, and the suite stays green. The patch handles such a statement correctly today. One test with a zero line pins it.; `src/autobook/pipeline/admission.py:1480`: nothing shows that the *remaining* claims count. With `claims = []`, `tests/test_opening_balance.py`, `tests/test_admission.py` and `tests/test_balance_chain.py` all pass (412). The brief requires that "the other claims … count as they do there". Add a case where an **approved** row outside the run holds the entry, so that a line inside it must not take the entry out.. Deferred, not addressed here: 9 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v1/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 2 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 2): rebuilding for the implementation-level findings — C5 Causal adequacy — Preserve the earlier row’s claim on a payment priced in another known currency. The CLI admitted a €981 close and rejected the correct €966 close even though disposition kept the €15 payment matched to the December row. `src/autobook/pipeline/admission.py:1439`, `src/autobook/pipeline/disposition.py:793`, `src/autobook/book/reader.py:1002`.; `src/autobook/pipeline/admission.py:1407`: **no test shows that the exemption is per currency**, which criterion 4 ("in that currency") and the invariant ("once per account and currency") require. I changed the test to "any admitted statement states an anchoring balance, in whatever currency", and all 524 tests of `test_opening_balance.py`, `test_admission.py`, `test_balance_chain.py` and `test_match_existing.py` still passed.; `src/autobook/pipeline/admission.py:1436`: **the source and currency filter on `earlier`, new in this round, is untested.** Dropping either half leaves the same 524 tests green, and each half prevents a correct statement from being refused. Both cases below are admitted by the patch and refused by the matching mutant (ledger 985.00, opening 1000.00):; `src/autobook/pipeline/admission.py:889-891`: **the order "chain first, then ledger" is untested**, though the comment there and `docs/design/architecture/05-building-block-view.md:678-679` promise that a statement failing an earlier rule keeps its reason and holds. Swapping the two calls leaves the 524 tests green.. Deferred, not addressed here: 12 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v2/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 3 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 3): rebuilding for the implementation-level findings — C5 Causal adequacy — An older multi-currency row that `propose` queues without searching can reserve January’s only candidate during admission. The CLI rejected the €981 close and admitted €966 even though December held no match (`src/autobook/pipeline/admission.py:1508`, `src/autobook/pipeline/correlator.py:170`).; `src/autobook/pipeline/admission.py:1433`: **a wrong first balance is admitted, and the right one refused, when the line that books the early entry is already staged but dated after the judged balance.** `_opening` searches only `view.lines(start, through)`, so an admitted line of the same unbroken run that lies after the closing balance's date never takes its entry out of the ledger's balance.. Deferred, not addressed here: 11 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v3/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 4 — carry-forward (from the previous attempt)
- Sign-off rationale: Human's decision: rebuild to remove the defect below. Keep the rest of the approach. Defect: the opening check ignores decisions the user already saved in review. `_booked_later` (src/autobook/pipeline/admission.py:1450, staged rows at :1470-1478) searches every staged row and never looks at its decision, so a line the user booked as its own entry still takes the early entry out of the ledger's balance. Reproduction: ledger +1000.00 on 2025-12-01 and -15.00 on 2025-12-30 (985.00 at year end). January has no closing balance and one -15.00 line on 3 January; in review the user types Expenses:Other over the proposed match and approves it. February (-20.00) closing at 950.00 is right but rejected; 965.00 is wrong but admitted. Change: leave out staged rows whose saved decision creates an entry (see `Store.claims`, src/autobook/staging.py, for how to recognise them), and still-pending rows whose kept edit passes the candidate over (`passed_over` in src/autobook/pipeline/disposition.py), as `propose` does. Also correct the text in 05-building-block-view.md and any docstring that says every line counts. Tests, through `autobook propose`, each with both closing balances (950.00 admitted, 965.00 rejected): the approved row above; the row approved as a create before the December entry is added to the ledger; the pending row with a kept edit. Also open from this round's Check (reviewer findings, small): - The guard `line.key not in known` (admission.py:1481) has no test. Case: ledger +1000.00 and -15.00 on 2025-12-30; a 1-5 January statement without a balance has a -15.00 line on 3 January, its match approved; a second -15.00 dated 2025-12-31 is then added. The whole of January, repeating that line, must be admitted at 955.00 and rejected at 970.00. - C3 FAIL: 06-runtime-view.md:239 and 10-quality-risks-glossary.md:96 do not state the covered-day deferral and the adjustment for payments dated before the period. Not decided by the human, so do not change: a line with two candidates where the user chose one; the strict adjustment when the unadjusted balances already agree; the exemption once a later month with a balance is admitted.
- Sign-off session carry-forward (captured live, before §9 flattened it):
  Human's decision: rebuild to remove the defect below. Keep the rest of the approach.

  Defect: the opening check ignores decisions the user already saved in review. `_booked_later` (src/autobook/pipeline/admission.py:1450, staged rows at :1470-1478) searches every staged row and never looks at its decision, so a line the user booked as its own entry still takes the early entry out of the ledger's balance.
  Reproduction: ledger +1000.00 on 2025-12-01 and -15.00 on 2025-12-30 (985.00 at year end). January has no closing balance and one -15.00 line on 3 January; in review the user types Expenses:Other over the proposed match and approves it. February (-20.00) closing at 950.00 is right but rejected; 965.00 is wrong but admitted.
  Change: leave out staged rows whose saved decision creates an entry (see `Store.claims`, src/autobook/staging.py, for how to recognise them), and still-pending rows whose kept edit passes the candidate over (`passed_over` in src/autobook/pipeline/disposition.py), as `propose` does. Also correct the text in 05-building-block-view.md and any docstring that says every line counts.
  Tests, through `autobook propose`, each with both closing balances (950.00 admitted, 965.00 rejected): the approved row above; the row approved as a create before the December entry is added to the ledger; the pending row with a kept edit.

  Also open from this round's Check (reviewer findings, small):
  - The guard `line.key not in known` (admission.py:1481) has no test. Case: ledger +1000.00 and -15.00 on 2025-12-30; a 1-5 January statement without a balance has a -15.00 line on 3 January, its match approved; a second -15.00 dated 2025-12-31 is then added. The whole of January, repeating that line, must be admitted at 955.00 and rejected at 970.00.
  - C3 FAIL: 06-runtime-view.md:239 and 10-quality-risks-glossary.md:96 do not state the covered-day deferral and the adjustment for payments dated before the period.

  Not decided by the human, so do not change: a line with two candidates where the user chose one; the strict adjustment when the unadjusted balances already agree; the exemption once a later month with a balance is admitted.
- Full previous attempt preserved in `iteration-v4/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).
