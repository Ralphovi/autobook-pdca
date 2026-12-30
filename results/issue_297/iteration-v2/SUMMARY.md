# Result — issue 297 / correlator-pair-staged-transfers

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: 
- Success criterion: A new test module proves the following through `autobook.pipeline.correlator.correlate_transfers`, given its real signature here. Rows are built directly (no classifier), with a staging store under `tmp_path`:
  1. Two pending lines, A −100 EUR and B +100 EUR, within ±5 days, each proposed to the other's account → exactly one is create-eligible: the source listed first. The other is queued "pending transfer", and the kept side holds a reservation for B.
  2. A −105 proposed as +100 to B plus 5 to fees, with B +100 proposed to A → the fee-bearing A side is kept even when B is listed first. With A −100 and B +100, each proposed to the other, both sides represent both: B is kept when B is listed first, A when A is.
  3. A −105 proposed as +105 to B, and B +98 proposed as −98 to A: neither represents both → both queued "transfer amounts disagree".
  4. One line with two possible counterparts → the whole group is queued "ambiguous transfer", also when one of the counterparts is ineligible. The group is the connected component. Tested with two debits A1, A2 and two credits B1, B2 whose dates let A1 pair only with B1, but A2 with both: all four are queued, and none holds a reservation.
  5. Two debits, A→B and B→A, are not a pair. Lines in two currencies are never paired.
  6. Across batches: A's row is pending from an earlier batch and holds a reservation for B. A later B line of that amount and currency in the window, whose own proposal does **not** post into A (so the pairing cannot catch it), is queued "pending transfer". The same number in another currency is not, and neither is a line already resolved as `match_existing`. The result is the same where both rows come in one call, and where the B line has no proposed postings at all.
  7. A row given as ineligible (the FX-gate input) is never kept and holds no reservation, and its same-currency counterpart is queued "counterpart not bookable". So is the counterpart of a line from an account that staging holds admitted statements for but the configuration no longer maps. In both, a counterpart is the other side of a pair, or a line the row would have reserved. The B line is tested once with a proposal into A and once without.
  8. Projection: over a three-account synthetic import of transfers (equal amounts, a fee, a second side already matched) and ordinary lines, the create-eligible rows' postings plus the matched entries move each source account by exactly the sum of its staged lines. Nothing is counted twice.
  9. Reservations are recomputed, not patched. Run the equal-amount pair of case 2 on one store with A listed first: exactly one reservation, held by A's proposal ID for B. Run it again on the same store with B listed first: exactly one, held by B's proposal ID for A, and none for A's. Running the pass twice with nothing changed leaves the reservation set identical.
  10. **Approved rows.** An `approved` row whose postings go to B holds a reservation for B, and B's matching line is queued "pending transfer". The status plays no part in the side choice: with A `approved`, B `pending`, both sides representing both movements and B listed first, B is kept with the reservation, and A's result is "pending transfer".
  11. **Reservations do not depend on the input order.** A −100 → B, B +100 → C, C −100 → an expense, no two of them reciprocal: in every input order A and C are create-eligible, B is queued "pending transfer", and the only reservation is A's. In a ring of four such rows, each matched by the reservation of the one before, all four are queued "pending transfer" and none is stored.
  12. **Rows the pass does not decide.** An ineligible row, a row of an unmapped account, a `match_existing` row, and a row with no postings that nothing reserves each come back as "not decided here", with no reason. Where both sides of a pair are ineligible, both do.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: 

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: new-feature
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (52 of 154 failed), green with it
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — security-relevant paths touched and the threat model updated: src/autobook/pipeline/correlator.py src/autobook/staging.p
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review of #297’s staged transfer pairing and reservation rebuild, so two unbooked sides of an internal transfer yield a single proposed booking when the pairing rules identify them.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The twelve cases define one bounded staging pass, with a fee-aware choice of side, explicit ambiguity handling, and a clear integration handoff (`brief.md:7`, `brief.md:28`, `AGENTS.md:374`). |
| C2 Reproduction (red pre-fix) | PASS | With the production hunks stashed, all 52 new cases failed inside their test bodies at the missing `TransferRow`, and all 102 existing search cases passed (`tests/test_correlator.py:63`, `gate-logs/C4-verify.log:2715`). |
| C3 Change | PASS | The patch implements the staging-only slice layered on #36, replaces the obsolete stub assertion with behavior tests, and identifies the integration work in the roadmap (`src/autobook/pipeline/correlator.py:291`, `tests/test_skeleton.py:27`, `docs/design/architecture/09-build-order-and-roadmap.md:49`). |
| C4 Verification (red→green) | PASS | The independent stash/pop run went from 52 failed and 102 passed to 154 passed. The frozen logs show the full CI gate and container collection passing (`gate-logs/C4-verify.log:14`, `gate-logs/C4-ci.log:154`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Handle out-of-range reservation amounts so a valid debit cannot abort its batch. An OFX-accepted −2⁶³-cent debit produces a +2⁶³-cent reservation that raises `OverflowError` during SQLite insertion, leaving an unrelated row undecided (`src/autobook/pipeline/statement_source.py:1456`, `src/autobook/pipeline/correlator.py:359`, `src/autobook/staging.py:1159`). |
| T1 Structure | PASS | The correlator delegates persistence to `Store`, and the repository-wide import-boundary test passed (`src/autobook/pipeline/correlator.py:24`, `src/autobook/staging.py:1154`, `tests/test_import_boundary.py:46`). |
| T2 Shape | FAIL | Correct the threat model’s claim that unequal statement totals and a one-way proposal always leave both rows create-eligible. A direct run queued the +100.00 credit via the reservation from a −105.00 debit split into +100.00 to the receiving account and +5.00 in fees (`.oss-scanner/threat_model.md:398`, `src/autobook/pipeline/correlator.py:439`). |
| T3 Runtime | PASS | Re-pairing, replay, and rollback tests show that the reservation set follows the selected side and that a failed caller transaction restores the previous set (`tests/test_correlator.py:440`, `tests/test_correlator.py:456`, `src/autobook/staging.py:668`). |
| T4 Contribution | N/A | Check ran before contribution drafting. The mandatory publish gate audits the PR description and commit message when those artifacts exist (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm the merged-history and closed or rejected work searches by affected path before sign-off. The brief records searches for the two implementation files and identifies #36. The disposable target has one base commit and no remote, so it cannot establish that coverage (`brief.md:50`, `src/autobook/pipeline/correlator.py:291`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether the staged pairing and its conservative queueing satisfy this milestone of the booked-once rule, with `propose` integration assigned to #232 and the apply-time check assigned to #38 (`AGENTS.md:374`, `brief.md:36`, `brief.md:89`). |

## Evidence notes

- The SQLite amount probe used the real staging store. The parser accepted `-92233720368547758.08`, and reservation insertion raised `OverflowError: Python int too large to convert to SQLite INTEGER`. The prior reservation survived rollback. Cover the amount endpoint alongside an ordinary row in the same pass (`src/autobook/pipeline/statement_source.py:1436`, `src/autobook/staging.py:1154`).
- The prior iteration’s date endpoint cases passed. Removing the ineligible-counterpart branch in memory made all four new fee cases fail. The projection now counts both legs of the already-booked entry and includes its first statement line in the expected totals (`tests/test_correlator.py:180`, `src/autobook/pipeline/correlator.py:426`, `tests/test_correlator.py:334`, `tests/test_correlator.py:395`).
- The local broad run passed 3,322 tests. All 118 unsuccessful outcomes were socket permission errors in the unchanged Paperless tests, and Fava was unavailable. The Docker API also denied access in this sandbox. The frozen CI log records 3,443 passes and successful format, lint, type, licence, spelling, and docs sessions. The frozen container log records 3,455 collected tests (`tests/test_paperless.py:116`, `tests/ledger/test_fava.py:43`, `gate-logs/C4-ci.log:124`, `gate-logs/C4-ci.log:154`, `gate-logs/C4-testenv-collect.log:41`).
- Local collection also found 3,455 tests. Docs validation, spelling, licence-checker unit tests, the import-boundary scan, and the patch secret scan passed. Local Ruff 0.15.0 passed formatting and lint for all four touched Python files. The full-tree run with that version flagged two untouched tests, and the pinned Ruff 0.14.2 checks passed in the frozen log. The threat-model gate confirms the document was touched (`gate-logs/C4-ci.log:14`, `gate-logs/C4-ci.log:20`, `gate-logs/T2-threat-model.log:10`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: correlator-pair-staged-transfers (round 2)

**Verdict: not refuted.** The pass does what the brief says on every input I tried, and I found no defect for the builder. One finding is for the human: a case where the brief's own rules leave its stated invariant unmet.

## For the human

- NEEDS-HUMAN [human] — **A side queued as "ambiguous transfer" or "transfer amounts disagree" reserves nothing, so a misclassified second side stays create-eligible** (`src/autobook/pipeline/correlator.py:357`). Concrete case, run against the patch: two identical transfers in one week, with one credit misclassified. `a1` and `a2` = A −100 → B, `b1` = B +100 → A, `b2` = B +100 → `Income:Pay`.
  - Result: `a1`, `a2` and `b1` are queued "ambiguous transfer". `b2` comes back as `create`, and there are no reservations.
  - `b2` is the other side of a staged transfer, and its entry does not represent both movements. The brief's *Invariant to restore* says that the create-eligible side must.
  - With only one A row and no `b1`, the same `b2` is queued "pending transfer". A second transfer therefore removes the protection. An ineligible A row also protects it ("counterpart not bookable", `correlator.py:350-355`).
  - The patch follows the brief here ("A queued row holds none, and a line is queued only by a reservation that stands at the end"), so this is a design decision and not a builder error.
  - To decide: accept it, or also queue the lines that such rows would have reserved. If accepted, the known gaps in `.oss-scanner/threat_model.md:399-402` should name it. They cover only sides whose amounts differ, and here the amounts are equal. Nothing calls the pass yet, so no booking is affected before #232.

## What I tried and could not refute

- **Red to green.** Reproduced in a scratch copy: 52 of 52 cases in `tests/test_correlator.py` fail on the base and pass with the patch. They call the production function, most with a real SQLite store. The red is weak evidence, though: all 52 fail with the same `AttributeError` on `TransferRow` in the `row()` helper (`tests/test_correlator.py:63`), before `correlate_transfers` is called. The brief allows this, but "52 of 154 failed" in `check-gates.json` shows only that the name was missing. The mutants below are the real evidence.
- **Mutants.** I ran 19 changes to `correlator.py`, one of which (the "ring" one) changed nothing by design. Of the 18 real ones, 15 were caught and 3 survived.
  - Two survivors look equivalent: dropping `not mine` at `:434`, where the kept side's reservation queues the row anyway, and testing only waiting rows in `_settle`.
  - The third is a small test gap: no test covers `account != row.source_account` at `:391`. It matters only for a row that posts back into its own source account, which the design refuses elsewhere. It is not worth a round.
- **Round 1 findings.** All three are fixed.
  - Edge dates: the first and last calendar days are tested, and the window is cut to the calendar (`:374`).
  - The "counterpart not bookable" branch: removing it now fails 2 tests.
  - The projection test: it now counts both legs of the matched entry, and it fails if matched rows are treated as unresolved.
- **Fuzzing.** 30,000 random sets of 2 to 6 rows, with an in-memory stand-in for the store: fees, two currencies, ineligible, unmapped and matched rows. There was no violation of any of these:
  - the result does not depend on the input order;
  - two sides of a pair are never both `create`;
  - a kept side always represents its counterpart's amount;
  - a line that a kept row reserves is never `create`;
  - no ineligible, unmapped or matched row is `create`;
  - every reservation belongs to a `create` row.
- **Cost.** A chain of 800 reservations took 0.02 s, and 3,000 mixed rows took 0.1 s.

## Minor, no action requested

- A row whose postings into another account add up to zero (B +50, B −50) stores a reservation with amount 0, and a zero-amount line of B is then queued "pending transfer" (`correlator.py:340-343`). The error is on the safe side, and the input is contrived.
- Two input rows with the same `proposal_id` collapse into the last one without an error (`correlator.py:329`). Proposal IDs are meant to be unique, so only a caller error could cause it.

<!-- pdca:leaf-complete -->

### Advisory — security-review

Attacker-reachable inputs this diff touches: **OFX line date, amount and currency** (threat model, *Where untrusted input enters*, item 1: bank or converter, possibly plain wrong) and the **proposed destination postings** of a row (derived from memo text through rules, later kNN or the LLM: items 1, 7 and 8). Both reach `correlate_transfers`. No memo, payee, IBAN or document data does. Nothing calls the pass yet, so no finding here can reach a ledger today.

## Findings

- NEEDS-HUMAN [human] — **A queued transfer side does not protect its possible second side, so that line stays create-eligible.** Potentially High on the threat model's scale ("a transfer from both statements"), but not reachable today: no command calls the pass and no writer exists. `src/autobook/pipeline/correlator.py:357` settles only the rows the pairing has not queued, so a row queued "ambiguous transfer" reserves nothing. Input: ordinary statement lines plus one wrong proposal (accident, or a memo that steers a rule). I ran `a1` and `a2` = A −1.00 → B, `b` = B +1.00 → A, `b2` = B +1.00 → an account that is not a source, all on one day. Result: `a1`, `a2` and `b` are queued, and `b2` is `create`. `b2` may be the second side of `a1` or `a2`, so approving it could book a transfer as income, and resolving the queued side by hand could then book it again. The brief asks for this ("A queued row holds none"), so it is not a builder defect. It is less careful than two neighbouring cases, though: an ineligible row's expected line is queued (`correlator.py:351-355`), and so is a line only a ring reserves. Decide whether to accept it and leave the case to apply's duplicate screen (#38, proposal 0005 §10.3 step 3), or to queue such lines too. If accepted, the limits listed in `.oss-scanner/threat_model.md:398-402` should name it; they do not now.

No implementation defect found.

## What I checked

- **Double-booking.** I fuzzed 4,000 synthetic batches of 2 to 5 rows over three accounts, with equal and fee amounts, one-way and reciprocal proposals, dates 0, 3 or 6 days apart, and ineligible rows. No reciprocal pair, and no row with the line it exactly reserves, came back as two creates. No ineligible row was decided. One random reordering of each batch gave the same result.
- **Hostile dates.** The first and last calendar day no longer raise in this pass (`correlator.py:374`), and `tests/test_correlator.py` covers both ends together with an unrelated row.
- **Resource use.** Many same-day, same-amount lines cost quadratic time: 8,000 rows took about 3 s in the ambiguous case and 2 s in the one-sided case. A 2,000-row reservation chain took 0.2 s. I do not rate this as a finding at those sizes.
- **Money.** The pass uses integer cents only, and nets split postings per account before comparing.
- **Privacy and injection.** Queue reasons are fixed text. The `ValueError` names no account. The SQL is parameterised.
- **Crash safety.** `replace_reservations` (`src/autobook/staging.py:1154`) deletes and inserts in the caller's transaction, and a test proves the rollback. It relies on the caller to open that transaction, as its docstring says.
- **Test coverage of the harmful cases.** The unequal-amount pair with an ineligible or unmapped side is now tested, as are rings, chains and ambiguous groups.

## Noted, not raised against this diff

- A one-sided proposal with a fee (A −1.05 → B +1.05, and B +1.00 proposed elsewhere) leaves both rows as `create`. I confirmed it, but the threat model at `:398-402` already records it as a limit.
- `match_existing` still raises `OverflowError` for a line dated `0001-01-01` (`correlator.py:218`, confirmed by a direct call). That code predates this patch and nothing calls it yet. It is the same fault this patch fixes for the pairing, so it deserves its own issue before #232 connects the search.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C5 Causal adequacy — Handle out-of-range reservation amounts so a valid debit cannot abort its batch. An OFX-accepted −2⁶³-cent debit produces a +2⁶³-cent reservation that raises `OverflowError` during SQLite insertion, leaving an unrelated row undecided (`src/autobook/pipeline/statement_source.py:1456`, `src/autobook/pipeline/correlator.py:359`, `src/autobook/staging.py:1159`).
- [ ] T5 Judgment — Confirm the merged-history and closed or rejected work searches by affected path before sign-off. The brief records searches for the two implementation files and identifies #36. The disposable target has one base commit and no remote, so it cannot establish that coverage (`brief.md:50`, `src/autobook/pipeline/correlator.py:291`).
- [ ] Validation — fitness-to-purpose — Decide whether the staged pairing and its conservative queueing satisfy this milestone of the booked-once rule, with `propose` integration assigned to #232 and the apply-time check assigned to #38 (`AGENTS.md:374`, `brief.md:36`, `brief.md:89`).
- [ ] **A side queued as "ambiguous transfer" or "transfer amounts disagree" reserves nothing, so a misclassified second side stays create-eligible** (`src/autobook/pipeline/correlator.py:357`). Concrete case, run against the patch: two identical transfers in one week, with one credit misclassified. `a1` and `a2` = A −100 → B, `b1` = B +100 → A, `b2` = B +100 → `Income:Pay`.
- [ ] **A queued transfer side does not protect its possible second side, so that line stays create-eligible.** Potentially High on the threat model's scale ("a transfer from both statements"), but not reachable today: no command calls the pass and no writer exists. `src/autobook/pipeline/correlator.py:357` settles only the rows the pairing has not queued, so a row queued "ambiguous transfer" reserves nothing. Input: ordinary statement lines plus one wrong proposal (accident, or a memo that steers a rule). I ran `a1` and `a2` = A −1.00 → B, `b` = B +1.00 → A, `b2` = B +1.00 → an account that is not a source, all on one day. Result: `a1`, `a2` and `b` are queued, and `b2` is `create`. `b2` may be the second side of `a1` or `a2`, so approving it could book a transfer as income, and resolving the queued side by hand could then book it again. The brief asks for this ("A queued row holds none"), so it is not a builder defect. It is less careful than two neighbouring cases, though: an ineligible row's expected line is queued (`correlator.py:351-355`), and so is a line only a ring reserves. Decide whether to accept it and leave the case to apply's duplicate screen (#38, proposal 0005 §10.3 step 3), or to queue such lines too. If accepted, the limits listed in `.oss-scanner/threat_model.md:398-402` should name it; they do not now.
- [ ] **The ambiguous-group reason is already fixed by the design; the brief tells Do to invent one.** Brief, *Pairing*: "The parent brief fixes no reason text for this case; choose one fixed text and name it in `build-notes.md`." P5 §10.3 step 3 fixes it: a row with more than one counterpart "queues the whole group ("ambiguous transfer")" (`P5:1906-1912`). An invented text would make propose and apply give different reasons for the same case. Revise: name "ambiguous transfer" and assert it in case 4, which currently checks no reason. The ch.5 docs item ("Add the two others this pass gives") then undercounts: there are three new reasons besides "pending transfer" (amounts disagree, counterpart not bookable, ambiguous transfer).
- [ ] **Approved rows are paired on the wrong postings.** The input includes `approved` rows but carries only "proposed postings", and pairing and reservations are defined on those. Review can change the destination, stored separately in `approved_account` / `approved_splits` (`src/autobook/staging.py:382-394`). P5 §10.3 requires "the staged row's proposed or approved postings" (`P5:1937-1943`), and §7 counts postings "as proposed and as saved" (`P5:1202-1205`). As briefed, a row the user re-pointed to B holds no reservation for B, so B's line can stay create-eligible: the double booking this pass must prevent. A row re-pointed away from B keeps blocking B's line. Revise: use the saved postings for an approved row, and add a case for each direction. No success case has an approved row at all.
- [ ] **The outcome for an approved row that loses the pairing is undefined.** If A is `approved` and a later B line is listed first with both sides representing both movements, the rules keep B and queue A, against the user's recorded decision. The brief does not say whether that is intended, or whether the output may queue an approved row. State the rule and test it.
- [ ] **Reservations are circular, and the result depends on evaluation order.** A kept row holds a reservation; a line that matches one is queued; "a queued row holds none". Example, three source accounts, each row proposing only the next account: A −100 → B, B +100 → C, C −100 → an expense. No two are reciprocal, so nothing pairs. A reserves B's +100, so B is queued and must drop its reservation on C's −100. If C was checked first it is queued "pending transfer" with no reservation behind it; if checked after, it is kept. A ring of four such rows has no starting point. Criterion 9 (same rows, same result) does not catch this, since one fixed order is repeatable. Revise: specify the processing order or fixpoint and the tie-break, and add the three-row chain given in different input orders.
- [ ] **The output contract does not cover every input row.** *Output* allows only "kept as create-eligible, or queued with one fixed reason". An ineligible row, a row of an unmapped account and a `match_existing` row are none of these: the brief says the first two are "never kept" but gives them no reason, and says the third is "never queued by a reservation" and not paired. §7 makes some gated rows `out_of_scope`, not queued (`P5:1206-1217`), so queueing them all would be wrong. Revise: define a pass-through result for these rows, and what happens when both sides of a pair are ineligible. Case 7 asserts only the counterpart's reason.
- [ ] **"The whole group" is not defined.** Case 4 covers one line with two counterparts. With debits A1, A2 and credits B1, B2 where the date windows let A1 pair only with B1 but A2 with both, B1 and A2 are ambiguous while A1 and B2 each have one counterpart. The brief does not say whether the group is the connected component or only the direct counterparts. P5 says "only one-to-one pairs go on" (`P5:1911-1912`). Revise: say "connected component" (or not) and test a chain. It also leaves open whether an ambiguous group's rows reserve anything.
- [ ] **The base this depends on cannot be confirmed from here.** `dependency-state.json` gives #36 as `AWAITING_SIGNOFF`, and the target at `main` lacks it: `autobook.pipeline.correlator` is not in `IMPLEMENTED` (`tests/test_skeleton.py:22-43`). The brief puts that file out of scope, so on a base without #36 a non-stub `correlate_transfers` breaks `test_every_block_has_one_entry_point_that_is_not_implemented`. The falsifiability claim rests on "#36's criterion 9", which this bundle does not contain. If #36 is revised at sign-off, or its search needs a different `correlate_transfers`, this brief must be re-checked. Also confirm that #36 does not already add `tests/test_correlator.py`, which the brief calls "a new test module".
- [ ] **Two ch.5 line citations miss their targets on this base.** *Correlator* is cited at `:794-798`, which is normaliser-profile text; the "account listed first" statement is at `ch.5:826-835`. "Correlation is not built" is cited at `:1399-1402`, which is review-file permission text; it is at `ch.5:1436`. The other ch.5 citations (`:1343-1347`, `:2191-2192`) resolve. Correct them, or cite the sentence.
- [ ] **The tracker record was not available, so the problem statement is unchecked against the thread.** This review's inputs held only `brief.md` and `dependency-state.json`; there was no `notes.json` or `sources/`. I could not check for an ignored maintainer comment or failed prior attempt, nor the brief's "settled at Plan, 2026-12-15" claim that `pending` and `approved` rows hold reservations. A human should compare the brief with #7 and its sub-issue.
- [ ] T5 Judgment — Confirm prior art in merged history and closed or rejected work for the affected paths — the brief records a search for the two implementation files, and the supplied single-commit snapshot cannot establish that coverage (brief.md:50).
- [ ] **Low (nearest label; the scale does not name a crash), `src/autobook/pipeline/correlator.py:344-345`.** One line dated within five days of the end of the calendar makes the whole pairing pass raise.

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
- Iteration delta (if iterating): Auto-iterate (round 2): rebuilding for the implementation-level findings — C5 Causal adequacy — Handle out-of-range reservation amounts so a valid debit cannot abort its batch. An OFX-accepted −2⁶³-cent debit produces a +2⁶³-cent reservation that raises `OverflowError` during SQLite insertion, leaving an unrelated row undecided (`src/autobook/pipeline/statement_source.py:1456`, `src/autobook/pipeline/correlator.py:359`, `src/autobook/staging.py:1159`).. Deferred, not addressed here: 12 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-24

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 9 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
