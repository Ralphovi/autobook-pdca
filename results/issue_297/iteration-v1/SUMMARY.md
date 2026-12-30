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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (45 of 147 failed), green with it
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

Review #297’s staged-transfer pairing and reservation rewrite so two unbooked sides of one transfer yield a single booking proposal across batches.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines when a transfer can be proposed, how ties and ambiguous cases are resolved, and which rows stay under the caller’s disposition authority (brief.md:57, brief.md:64, brief.md:78). |
| C2 Reproduction (red pre-fix) | PASS | With the two production files stashed, 45 correlator cases failed inside the test bodies on the missing `TransferRow` and 102 prerequisite cases passed. The pre-fix tree therefore isolated the new behavior (tests/test_correlator.py:63, review-bundle-red.log:45, review-bundle-red.log:2276). |
| C3 Change | PASS | The patch stays within the staged pairing pass, its reservation store, and the coverage and documentation for that behavior. Removing the obsolete stub assertion leaves the existing match-search suite green (src/autobook/pipeline/correlator.py:289, src/autobook/staging.py:1154, docs/design/architecture/09-build-order-and-roadmap.md:49). |
| C4 Verification (red→green) | PASS | Restoring the production files yielded 147 of 147 bundle cases passing locally, matching the verification log. The other frozen logs show the full nox gate passing and the test-environment image collecting 3,448 cases (review-bundle-green.log:4, gate-logs/C4-verify.log:14, gate-logs/C4-ci.log:153, gate-logs/C4-testenv-collect.log:41). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Make the reservation window safe over the date range accepted by OFX — a direct run with either `0001-01-01` or `9999-12-31` raised `OverflowError` before an unrelated staged row could be decided (src/autobook/pipeline/statement_source.py:1425, src/autobook/pipeline/correlator.py:344). |
| T1 Structure | PASS | The pipeline owns the pairing decision and delegates its sole mutation to staging, so it can be exercised independently of the ledger (src/autobook/pipeline/correlator.py:353, src/autobook/staging.py:1154, tests/test_import_boundary.py:1). |
| T2 Shape | PASS | Signed integer cents and the statement currency govern reservation lookup, and fixed reasons keep transaction details out of the result. The threat model covers the staging write (src/autobook/pipeline/correlator.py:44, src/autobook/pipeline/correlator.py:433, .oss-scanner/threat_model.md:392, gate-logs/T2-threat-model.log:10). |
| T3 Runtime | PASS | The caller’s transaction rolls back the full replacement on failure, and the local suite confirmed stable reservations after retries and identical results across chain and ring permutations (tests/test_correlator.py:379, tests/test_correlator.py:395, tests/test_correlator.py:437). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution gate runs its substantive audit at publish (gate-logs/T4-contribution.log:10). |
| T5 Judgment | NEEDS-HUMAN | Confirm prior art in merged history and closed or rejected work for the affected paths — the brief records a search for the two implementation files, and the supplied single-commit snapshot cannot establish that coverage (brief.md:50). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Sign off on the transfer-once rule and the hold when reservations collide — with B preferred in an A↔B pair, an independent same-amount C→B reservation left C eligible and queued both A and B, so the original pair needs later resolution (AGENTS.md:374, src/autobook/pipeline/correlator.py:362, brief.md:74). |

The local bundle run used Python 3.13 with cached dependencies. Local docs, typos, import-boundary, skeleton, licence-checker unit tests, and Ruff 0.17.7 checks on changed Python files passed. The frozen nox log records the pinned Ruff and mypy runs and the full runtime licence audit. Docker socket access was denied locally. Host collection gave 3,448 tests with the expected Fava skip, and the frozen collection log records the same count from the book image.

The local date probe combined an ordinary row with a transfer row at each valid date boundary, opening a real staging database and calling the pairing API inside its transaction. The OFX date parser accepted both values. The pairing failed while building the reservation window in each run. The separate collision probe used three same-day EUR rows and returned `pending transfer` for A and B, with one stored reservation held by C.

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: correlator-pair-staged-transfers (#297)

**Outcome:** I could not refute the production code against the brief. The evidence has two
gaps: one branch that prevents a wrong booking is untested, and part of the projection test
cannot fail.

## Findings

- NEEDS-HUMAN [impl] — **The "counterpart not bookable" branch of the pairing is untested, and removing it books a line that must be queued.** The branch is `src/autobook/pipeline/correlator.py:420-421`. I replaced its body with `pass` in a scratch copy, and all 45 cases in `tests/test_correlator.py` still passed. Every row in the case-7 test (`tests/test_correlator.py:267-284`) has equal amounts, so the reservation loop at `correlator.py:356-360` gives the same reason and hides the branch. The branch matters when the amounts differ by a fee. Concrete case: `x` = A −105.00 → (B, +105.00), `eligible=False`; `b` = B +100.00 → (A, −100.00). The patch queues `b` as "counterpart not bookable". The mutant returns `create` for `b` and stores a reservation for it. The result is the same with `x` in an unmapped account. This is the harm proposal 0005 §7 names ("rather than booked alone, since it may not represent both movements"). Brief case 7 defines a counterpart as "the other side of a pair, **or** a line the row would have reserved", and only the second half is proven. Fix: add the unequal-amount pair for both the ineligible and the unmapped kind.
- NEEDS-HUMAN [impl] — **The matched part of the projection test (brief case 8) is true by construction.** At `tests/test_correlator.py:348` and `:368`, the test adds a hand-written `(A, 5000)` for `t3a`, which is `t3a`'s own line amount (`:342`), so that term cancels whatever the pass does. The comment above the row says the booked entry is "C -50.00, A +50.00", but the C leg is left out. Counting the whole entry, as case 8 asks ("the matched entries move each source account by exactly the sum of its staged lines"), would leave C off by −50.00, because no C line for the first side is in the sums. Fix: count both legs of the entry, and include the already-applied C line in C's expected sum. The equal-amount and fee parts of the test are sound.

## Notes (no action required)

- **The red run shows only that the names are missing.** I reproduced it: 45 of 45 fail on the base, all with `AttributeError: ... no attribute 'TransferRow'` from the `row` helper (`tests/test_correlator.py:63`). The brief allows any kind of failure. But "45 of 147 failed" in `check-gates.json` does not show that each case detects its own defect, which is how the first finding got through.
- **Rows downstream of a ring are queued too.** In the case-11 ring, if `d` also posts +50 to a fifth account E, E's +50 line comes back "pending transfer" with no reservation stored. This follows the brief's "what is left then is queued as a whole" and is the safe direction. The wording at `correlator.py:450-451` and `docs/design/architecture/05-building-block-view.md:916-917` mentions only the ring itself.
- **An ineligible or unmapped line that does not post into B does not queue B's line.** With `x` = A −100, ineligible and no postings, and `b` = B +100 → A, `b` is `create`. This matches the brief's definition of a counterpart, and `x` can never be created, so nothing is booked twice.

## Attempted and not refuted

- **Red→green:** 45 failed on the base source and 45 passed with the patch, run on the host's Python 3.14 against the production `correlate_transfers` and a real SQLite store. `tests/test_match_existing.py` could not be collected here because `beancount` is not installed; for that file I rely on `gate-logs/C4-ci.log` (3436 passed).
- **Invariants:** 3000 random sets of 2 to 6 rows over four accounts, with fees, two currencies, and ineligible, matched, unmapped and unproposed rows. There were no violations of: at most one `create` per pair; a kept side of a pair represents the other's amount; no line exactly reserved by a kept row is created; only created rows hold reservations; no dependence on input order.
- **Mutations:** about 20 single edits to the pass. The tests caught those to the netting of legs, the ambiguity count on either side, eligibility, the unmapped exclusion, both window bounds, the reason order, the settling rounds and the status independence. Other than the first finding, the survivors were equivalent, touched zero-amount or self-posting rows, or concerned reservations and postings into an unmapped account.
- **Boundary:** importing the correlator, which now imports `autobook.staging`, does not load `beancount`.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory): correlator-pair-staged-transfers

Attacker-reachable inputs this diff touches: **statement post dates, amounts and currencies** (driver, converter, bank), and **proposed postings**, which counterparty memo text can steer through the classifier. They reach `correlate_transfers` only through staged rows its caller supplies. No command calls it yet (#232), so nothing below is live today.

## Findings

- NEEDS-HUMAN [human] — **Low (nearest label; the scale does not name a crash), `src/autobook/pipeline/correlator.py:344-345`.** One line dated within five days of the end of the calendar makes the whole pairing pass raise.
  - **Input:** the post date of a statement line, controlled by the driver or converter. `9999-12-31` is a common "no date" placeholder.
  - **What goes wrong:** `row.post_date + _WINDOW` raises `OverflowError: date value out of range` for a row that posts into another of the user's accounts. It fails closed: the transaction rolls back and nothing is booked. But the row stays `pending`, so once #232 calls the pass, every later run fails on it, for all accounts.
  - **Shown by:** `TransferRow("a", "Assets:A", date(9999, 12, 30), -100, "EUR", "pending", ((("Assets", "B"), 100),))` raises. A synthetic statement for 9999-12-01 to 9999-12-31 with a line on 9999-12-30 is admitted by `autobook propose` (exit 0) and staged `pending`. The low end (`0001-01-03`) also raises when called directly, but the statement I tried was rejected because the ledger account was not open.
  - **Why a human:** the search that runs first has the same overflow already (`correlator.py:216`, not touched here), so clamping only the new site does not unblock a run. Decide whether admission should bound dates or both sites should clamp, and whether that belongs here, in #232 or in its own issue.

## Note for #232 (not a defect in this diff)

- `create` from this pass is not leave to book. With A −105.00 proposed as +105.00 to B, and B +98.00 proposed to income, the two are not reciprocal and the amounts differ, so both come back `create`. This follows the brief and proposal 0005 §7, which leave the case to the amount-independent screen (#298) and apply's checks (#38). `.oss-scanner/threat_model.md:398-400` states the gap only for a first side already *booked* with another amount; two staged sides have it too. Booking both would be **High**, so #232 should not pre-mark on this result alone before #298 lands.

## Checked, no finding

- **A transfer booked from both statements (High).** 30,000 random row sets (2 to 6 rows, fees, two currencies, unmapped, ineligible, matched and approved rows) ran against an in-memory stand-in for the store. No reciprocal pair had both sides kept, no kept side failed to represent both movements, no reserved line was kept, and no result changed with the input order. The same check reported 665 violations on a scratch copy with the side choice removed, so it can fail.
- **Rows that must not be decided.** Ineligible, unmapped and `match_existing` rows never came back `create` and never held a reservation.
- **Memo-steered postings.** A wrong proposal into another of the user's accounts can only queue extra rows, through a reservation or an ambiguous group. It cannot release a line that a kept row reserves.
- **Reservations.** `Store.replace_reservations` (`src/autobook/staging.py:1154`) uses bound parameters and runs in the caller's transaction, and a test covers rollback. It writes `transfers_pending` only.
- **Money and privacy.** Amounts stay integer cents, with no float. Queue reasons and the `ValueError` are fixed text, with no memo, account or amount.
- **Resource use.** Matching is quadratic in the unapplied rows of an account and currency: 8,000 fully reciprocal rows took about 3 s. That needs thousands of unapplied transfer rows, so I do not raise it.
- **Tests.** `tests/test_correlator.py` covers the hostile shapes (rings, chains, ambiguous groups, ineligible sides, currency mismatch), not only the friendly path. The date limit above is the one gap I found.
- **Not run:** the target's full test suite. I relied on the frozen `C4-verify` log (45 of 147 red without the fix, green with it).

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C5 Causal adequacy — Make the reservation window safe over the date range accepted by OFX — a direct run with either `0001-01-01` or `9999-12-31` raised `OverflowError` before an unrelated staged row could be decided (src/autobook/pipeline/statement_source.py:1425, src/autobook/pipeline/correlator.py:344).
- [ ] T5 Judgment — Confirm prior art in merged history and closed or rejected work for the affected paths — the brief records a search for the two implementation files, and the supplied single-commit snapshot cannot establish that coverage (brief.md:50).
- [ ] Validation — fitness-to-purpose — Sign off on the transfer-once rule and the hold when reservations collide — with B preferred in an A↔B pair, an independent same-amount C→B reservation left C eligible and queued both A and B, so the original pair needs later resolution (AGENTS.md:374, src/autobook/pipeline/correlator.py:362, brief.md:74).
- [ ] **The "counterpart not bookable" branch of the pairing is untested, and removing it books a line that must be queued.** The branch is `src/autobook/pipeline/correlator.py:420-421`. I replaced its body with `pass` in a scratch copy, and all 45 cases in `tests/test_correlator.py` still passed. Every row in the case-7 test (`tests/test_correlator.py:267-284`) has equal amounts, so the reservation loop at `correlator.py:356-360` gives the same reason and hides the branch. The branch matters when the amounts differ by a fee. Concrete case: `x` = A −105.00 → (B, +105.00), `eligible=False`; `b` = B +100.00 → (A, −100.00). The patch queues `b` as "counterpart not bookable". The mutant returns `create` for `b` and stores a reservation for it. The result is the same with `x` in an unmapped account. This is the harm proposal 0005 §7 names ("rather than booked alone, since it may not represent both movements"). Brief case 7 defines a counterpart as "the other side of a pair, **or** a line the row would have reserved", and only the second half is proven. Fix: add the unequal-amount pair for both the ineligible and the unmapped kind.
- [ ] **The matched part of the projection test (brief case 8) is true by construction.** At `tests/test_correlator.py:348` and `:368`, the test adds a hand-written `(A, 5000)` for `t3a`, which is `t3a`'s own line amount (`:342`), so that term cancels whatever the pass does. The comment above the row says the booked entry is "C -50.00, A +50.00", but the C leg is left out. Counting the whole entry, as case 8 asks ("the matched entries move each source account by exactly the sum of its staged lines"), would leave C off by −50.00, because no C line for the first side is in the sums. Fix: count both legs of the entry, and include the already-applied C line in C's expected sum. The equal-amount and fee parts of the test are sound.
- [ ] **Low (nearest label; the scale does not name a crash), `src/autobook/pipeline/correlator.py:344-345`.** One line dated within five days of the end of the calendar makes the whole pairing pass raise.
- [ ] **The ambiguous-group reason is already fixed by the design; the brief tells Do to invent one.** Brief, *Pairing*: "The parent brief fixes no reason text for this case; choose one fixed text and name it in `build-notes.md`." P5 §10.3 step 3 fixes it: a row with more than one counterpart "queues the whole group ("ambiguous transfer")" (`P5:1906-1912`). An invented text would make propose and apply give different reasons for the same case. Revise: name "ambiguous transfer" and assert it in case 4, which currently checks no reason. The ch.5 docs item ("Add the two others this pass gives") then undercounts: there are three new reasons besides "pending transfer" (amounts disagree, counterpart not bookable, ambiguous transfer).
- [ ] **Approved rows are paired on the wrong postings.** The input includes `approved` rows but carries only "proposed postings", and pairing and reservations are defined on those. Review can change the destination, stored separately in `approved_account` / `approved_splits` (`src/autobook/staging.py:382-394`). P5 §10.3 requires "the staged row's proposed or approved postings" (`P5:1937-1943`), and §7 counts postings "as proposed and as saved" (`P5:1202-1205`). As briefed, a row the user re-pointed to B holds no reservation for B, so B's line can stay create-eligible: the double booking this pass must prevent. A row re-pointed away from B keeps blocking B's line. Revise: use the saved postings for an approved row, and add a case for each direction. No success case has an approved row at all.
- [ ] **The outcome for an approved row that loses the pairing is undefined.** If A is `approved` and a later B line is listed first with both sides representing both movements, the rules keep B and queue A, against the user's recorded decision. The brief does not say whether that is intended, or whether the output may queue an approved row. State the rule and test it.
- [ ] **Reservations are circular, and the result depends on evaluation order.** A kept row holds a reservation; a line that matches one is queued; "a queued row holds none". Example, three source accounts, each row proposing only the next account: A −100 → B, B +100 → C, C −100 → an expense. No two are reciprocal, so nothing pairs. A reserves B's +100, so B is queued and must drop its reservation on C's −100. If C was checked first it is queued "pending transfer" with no reservation behind it; if checked after, it is kept. A ring of four such rows has no starting point. Criterion 9 (same rows, same result) does not catch this, since one fixed order is repeatable. Revise: specify the processing order or fixpoint and the tie-break, and add the three-row chain given in different input orders.
- [ ] **The output contract does not cover every input row.** *Output* allows only "kept as create-eligible, or queued with one fixed reason". An ineligible row, a row of an unmapped account and a `match_existing` row are none of these: the brief says the first two are "never kept" but gives them no reason, and says the third is "never queued by a reservation" and not paired. §7 makes some gated rows `out_of_scope`, not queued (`P5:1206-1217`), so queueing them all would be wrong. Revise: define a pass-through result for these rows, and what happens when both sides of a pair are ineligible. Case 7 asserts only the counterpart's reason.
- [ ] **"The whole group" is not defined.** Case 4 covers one line with two counterparts. With debits A1, A2 and credits B1, B2 where the date windows let A1 pair only with B1 but A2 with both, B1 and A2 are ambiguous while A1 and B2 each have one counterpart. The brief does not say whether the group is the connected component or only the direct counterparts. P5 says "only one-to-one pairs go on" (`P5:1911-1912`). Revise: say "connected component" (or not) and test a chain. It also leaves open whether an ambiguous group's rows reserve anything.
- [ ] **The base this depends on cannot be confirmed from here.** `dependency-state.json` gives #36 as `AWAITING_SIGNOFF`, and the target at `main` lacks it: `autobook.pipeline.correlator` is not in `IMPLEMENTED` (`tests/test_skeleton.py:22-43`). The brief puts that file out of scope, so on a base without #36 a non-stub `correlate_transfers` breaks `test_every_block_has_one_entry_point_that_is_not_implemented`. The falsifiability claim rests on "#36's criterion 9", which this bundle does not contain. If #36 is revised at sign-off, or its search needs a different `correlate_transfers`, this brief must be re-checked. Also confirm that #36 does not already add `tests/test_correlator.py`, which the brief calls "a new test module".
- [ ] **Two ch.5 line citations miss their targets on this base.** *Correlator* is cited at `:794-798`, which is normaliser-profile text; the "account listed first" statement is at `ch.5:826-835`. "Correlation is not built" is cited at `:1399-1402`, which is review-file permission text; it is at `ch.5:1436`. The other ch.5 citations (`:1343-1347`, `:2191-2192`) resolve. Correct them, or cite the sentence.
- [ ] **The tracker record was not available, so the problem statement is unchecked against the thread.** This review's inputs held only `brief.md` and `dependency-state.json`; there was no `notes.json` or `sources/`. I could not check for an ignored maintainer comment or failed prior attempt, nor the brief's "settled at Plan, 2026-12-15" claim that `pending` and `approved` rows hold reservations. A human should compare the brief with #7 and its sub-issue.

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
- Iteration delta (if iterating): Auto-iterate (round 1): rebuilding for the implementation-level findings — C5 Causal adequacy — Make the reservation window safe over the date range accepted by OFX — a direct run with either `0001-01-01` or `9999-12-31` raised `OverflowError` before an unrelated staged row could be decided (src/autobook/pipeline/statement_source.py:1425, src/autobook/pipeline/correlator.py:344).; **The "counterpart not bookable" branch of the pairing is untested, and removing it books a line that must be queued.** The branch is `src/autobook/pipeline/correlator.py:420-421`. I replaced its body with `pass` in a scratch copy, and all 45 cases in `tests/test_correlator.py` still passed. Every row in the case-7 test (`tests/test_correlator.py:267-284`) has equal amounts, so the reservation loop at `correlator.py:356-360` gives the same reason and hides the branch. The branch matters when the amounts differ by a fee. Concrete case: `x` = A −105.00 → (B, +105.00), `eligible=False`; `b` = B +100.00 → (A, −100.00). The patch queues `b` as "counterpart not bookable". The mutant returns `create` for `b` and stores a reservation for it. The result is the same with `x` in an unmapped account. This is the harm proposal 0005 §7 names ("rather than booked alone, since it may not represent both movements"). Brief case 7 defines a counterpart as "the other side of a pair, **or** a line the row would have reserved", and only the second half is proven. Fix: add the unequal-amount pair for both the ineligible and the unmapped kind.; **The matched part of the projection test (brief case 8) is true by construction.** At `tests/test_correlator.py:348` and `:368`, the test adds a hand-written `(A, 5000)` for `t3a`, which is `t3a`'s own line amount (`:342`), so that term cancels whatever the pass does. The comment above the row says the booked entry is "C -50.00, A +50.00", but the C leg is left out. Counting the whole entry, as case 8 asks ("the matched entries move each source account by exactly the sum of its staged lines"), would leave C off by −50.00, because no C line for the first side is in the sums. Fix: count both legs of the entry, and include the already-applied C line in C's expected sum. The equal-amount and fee parts of the test are sound.. Deferred, not addressed here: 11 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-24

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 9 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
