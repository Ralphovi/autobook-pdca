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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (80 of 182 failed), green with it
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

Review #297’s transfer pairing pass, which keeps one booking proposal for the unbooked sides of a transfer and maintains its staging reservations across batches.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines which side may create, when neither side can create, and how reservations change across batches. The supplied base contains the prerequisite search from #36 (`brief.md:8`, `src/autobook/pipeline/correlator.py:77`). |
| C2 Reproduction (red pre-fix) | PASS | Stashing both production changes made all 80 pairing cases fail in their test bodies at the missing `TransferRow`, with 102 existing-match cases passing (`tests/test_correlator.py:63`, `replay-bundle-red.log`). |
| C3 Change | PASS | Pairing and reservation storage fit the child issue’s scope. The rollback test protects other staging writes in the same transaction, and command integration remains tracked in #232 (`tests/test_correlator.py:669`, `docs/design/architecture/09-build-order-and-roadmap.md:49`). |
| C4 Verification (red→green) | PASS | Restoring the patch passed all 273 pairing, existing-match, staging, and import-boundary tests. The frozen CI and container logs supply the checks this sandbox could not complete (`replay-bundle-green.log`, `gate-logs/C4-ci.log:124`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | PASS | Exact net movement selects a side that represents both lines, and recomputing reservations prevents an old side from blocking a new choice. An in-memory change that dropped all but the first destination failed 11 focused tests (`src/autobook/pipeline/correlator.py:426`, `tests/test_correlator.py:301`, `tests/test_correlator.py:653`). |
| T1 Structure | PASS | The write stays in the staging store under the caller’s transaction, so a failed batch can roll back the entire reservation replacement (`src/autobook/staging.py:669`, `src/autobook/staging.py:1154`, `tests/test_correlator.py:669`). |
| T2 Shape | PASS | Fixed queue reasons keep statement details out of the result text, while the threat model records the staging write and the pairing coverage limits. The patch also passed a redacted Gitleaks scan (`src/autobook/pipeline/correlator.py:38`, `.oss-scanner/threat_model.md:392`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | The date and integer boundary cases passed, and a synthetic SQLite run of 20,000 rows with one distinct reservation amount per pair completed in 3.75 seconds. Cost grows with each account and currency bucket scanned (`tests/test_correlator.py:185`, `tests/test_correlator.py:212`, `src/autobook/pipeline/correlator.py:436`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution gate runs the substantive audit at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm whether closed or rejected work on `correlator.py` or `staging.py` constrains this scope. The brief records a search by file path and the supplied base confirms #36, while its single-commit history cannot corroborate older merged or closed work (`brief.md:50`, `src/autobook/pipeline/correlator.py:77`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Sign off that the transfer-once rule is adequately covered at this stage, given the pass relies on classified postings and ledger-wide enforcement depends on the later proposal integration, booked-entry screen, and apply checks (`AGENTS.md:374`, `docs/design/architecture/05-building-block-view.md:923`). |

The local Nox run passed format, lint, types, licences, spelling, and docs. Its test session passed 3,353 cases and hit 118 Paperless loopback permission failures. The frozen CI run passed all 3,471 selected tests. Host collection found 3,486 tests. Docker access was denied locally, and the frozen test-environment gate built the book image and collected 3,483 tests there (`replay-ci-final.log:4485`, `replay-host-collect.log:3488`, `gate-logs/C4-ci.log:124`, `gate-logs/C4-testenv-collect.log:10`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: correlator-pair-staged-transfers

**Verdict: attempted to refute, could not.** No NEEDS-HUMAN finding. The notes below are for information and do not ask for another round.

## The evidence

- **Red and green reproduce, but the red proves little.** I ran `tests/test_correlator.py` in a scratch copy: 80 passed with the patch, 80 failed with `correlator.py` and `staging.py` reverted. All 80 failures are the same `AttributeError` for the missing `TransferRow`, raised in the helper at `tests/test_correlator.py:63`. So "80 of 182 failed" (C4-verify) shows that the API is new, not that each behaviour is tested. The brief allows this. The proof of behaviour comes from the mutations below.
- **The tests do pin the behaviour.** They call the production `correlate_transfers` with a real SQLite store and no mocks. I made about 48 single changes to `src/autobook/pipeline/correlator.py:325-458` and to the reservation write in `src/autobook/staging.py:1158`. The changes covered the window edges, currency, component size, tie-break, ineligible and unmapped rows, several legs, the rounds, the ring, the 64-bit limits and the `DELETE`. The tests caught all but three: one is equivalent code, and the other two are the note below. The findings carried forward from iterations 1 to 3 are now covered.
- **Note, optional: the sign of "represents both movements" is untested.** This is a test gap, and the shipped code is correct. If both comparisons at `src/autobook/pipeline/correlator.py:426-427` use `abs(...)`, all 80 cases still pass. Case: A −100.00 → (B, −100.00), (F, +200.00), and B +100.00 → (A, −100.00), with A listed first. The patch rightly keeps B; the changed version keeps A, whose entry moves B the wrong way. It takes a split leg with the wrong sign to reach this, so I do not think it is worth a rebuild on its own.
- **Not re-run here:** `tests/test_match_existing.py`, because `beancount` is not installed in this sandbox. The frozen C4-verify and C4-ci logs show it green. The patch only removes the obsolete stub test from it.

## The fix

- **Random inputs found no difference.** I wrote a second model from the brief alone, using explicit connected components and direct rounds. I compared it with `src/autobook/pipeline/correlator.py:290-373` on 8,448 random sets of 2 to 7 rows, each in three input orders with a shuffled configuration order. The sets mixed currencies, fees, several legs, zero amounts, and ineligible, unmapped, matched and approved rows. Outcomes, reasons and the holders and accounts of the reservations were always equal. The model shares my reading of the brief, so it cannot show that the brief itself is wrong.
- **Two sides can still both be create-eligible, as the patch documents.** A −105.00 → (B, +105.00) with B +100.00 → (Income, −100.00) gives `create` for both, because the pair test at `src/autobook/pipeline/correlator.py:408` needs each row to post into the other's account and the reservation needs an exact amount. The brief defines a pair this way and leaves the amount-independent screen to #298. `.oss-scanner/threat_model.md` and chapter 5 (*Correlator*) both state the limit, so I do not raise it as a defect. The brief's invariant ("at most one is create-eligible") therefore holds only for the transfers this pass can recognise.
- **Note: the running time grows with the square of the rows.** `src/autobook/pipeline/correlator.py:407` and `:441` scan every line of the other account and currency. I measured 0.7 s for 4,000 rows and 11 s for 16,000 rows in two accounts. Only `pending` and `approved` rows count, and no command calls the pass yet. It could matter for a large first import once #232 calls it.

## The verdict

- I found no unwarranted claim in `check-gates.json` beyond the weak red described above. The T4 row is deferred, not passed.
- The documentation changes agree with the code. The remaining "`match_existing` search only" at `docs/design/architecture/05-building-block-view.md:204` is about narrowing by bookmark and is still true.

<!-- pdca:leaf-complete -->

### Advisory — security-review

**Attacker-reachable inputs this diff touches:** statement-line date, amount and currency (from the OFX file: bank, converter, or anyone who pays the user), and the proposed destination postings (steered indirectly by counterparty memo text through classification). Both reach `correlate_transfers` (`src/autobook/pipeline/correlator.py:290`) and, from there, `transfers_pending`. No memo, name, IBAN, document or credential enters the new code. No command calls the pass yet, and it writes nothing to a ledger.

## Findings

**No finding on the threat model's severity scale, and nothing needs human adjudication from this lens.** One observation, outside the scale and not worth a rebuild on its own:

- **Observation (unrated: the scale has no resource-exhaustion entry)**: `src/autobook/pipeline/correlator.py:403-414` and `:436-444`. Input: many lines within one ±5-day window in two of the user's accounts, each proposed into the other account. The bank or converter controls the lines; a payer controls only incoming ones. `partners` keeps every possible counterpart of every row, although only "none, one or more than one" is used. `_expected` also builds one ID set per row. Time and memory therefore grow with the square of the group.
  - **Reproducer:** n rows A −1.00 → B and n rows B +1.00 → A, all on one date. 4,000 rows took 0.9 s and about 0.6 GB peak; 8,000 rows took 3.5 s and about 1.3 GB peak.
  - **Why it is not raised:** it needs thousands of mutually proposed own-account transfers within days. The outcome is a slow or failed run, not a wrong booking. 4,000 rows made of one transfer every 11 days took 0.6 s.
  - **If this code is touched again:** `partners` can stop at two counterparts per row, but `_expected` would still be quadratic for equal amounts.

## What was checked

I ran the patched module on synthetic rows in the scratch directory. The probe covered 60,000 random groups of 2 to 6 rows with fees, splits, two currencies, and ineligible, unmapped and matched rows. It found no violation of the properties marked (probe).

- **Double booking:**
  - Two rows that post into each other's accounts, with opposite signs, one currency and dates within the window, are never both `create` (probe).
  - No `create` row is a line that a stored reservation expects (probe).
  - Ineligible, unmapped and matched rows are never kept or queued (probe).
- **Input order:** shuffling the rows changes neither the results nor the reservations (probe).
- **Hostile payment:** a payer who sends B 0.01, with a memo that gets it proposed as coming from A, inside the window of a real A→B transfer, turns all three rows into "ambiguous transfer". This fails safe: it costs a manual step, books nothing, and is the behaviour the brief specifies.
- **Malformed extremes:**
  - Dates at either end of the calendar are cut at `correlator.py:376-381`.
  - Amounts outside 64-bit cents are not reserved (`:346`).
  - Each has a test showing that an unrelated row is still decided, so one line cannot halt the batch.
- **Money:** integer cents throughout, with no float. Legs are summed in Python per account, and the currency is part of every lookup.
- **Text leakage:** queue reasons are four fixed strings (`:45-48`), and the `ValueError` at `:328` names no account.
- **Staging write:** the SQL at `src/autobook/staging.py:1154` is parameterised. The delete and insert run in the caller's `BEGIN IMMEDIATE` transaction, and the rollback is tested.
- **Test coverage of hostile and accidental cases:** present for the fee-bearing ineligible side, two destination accounts, ambiguous groups, rings, extreme dates and extreme amounts. The C4-verify log shows 80 tests red without the fix and green with it.

## Known limits, not raised

- **Two staged sides that both stay `create`:** confirmed with A −105.00 → B +105.00, and B +100.00 → an unrelated account. The patch neither introduces nor hides this. The threat model text states it and points to #298 and to apply's second check (#38), and nothing can be booked before #38. It would be a High (a transfer booked from both statements) if apply shipped without those screens.
- **A row that posts back into its own source account** comes back as `create`. That means only that the pairing does not object. The rule engine and the review parser are where such a row is refused, and apply repeats the check by design.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] T5 Judgment — Confirm whether closed or rejected work on `correlator.py` or `staging.py` constrains this scope. The brief records a search by file path and the supplied base confirms #36, while its single-commit history cannot corroborate older merged or closed work (`brief.md:50`, `src/autobook/pipeline/correlator.py:77`).
- [x] Validation — fitness-to-purpose — Sign off that the transfer-once rule is adequately covered at this stage, given the pass relies on classified postings and ledger-wide enforcement depends on the later proposal integration, booked-entry screen, and apply checks (`AGENTS.md:374`, `docs/design/architecture/05-building-block-view.md:923`).
- [x] **The ambiguous-group reason is already fixed by the design; the brief tells Do to invent one.** Brief, *Pairing*: "The parent brief fixes no reason text for this case; choose one fixed text and name it in `build-notes.md`." P5 §10.3 step 3 fixes it: a row with more than one counterpart "queues the whole group ("ambiguous transfer")" (`P5:1906-1912`). An invented text would make propose and apply give different reasons for the same case. Revise: name "ambiguous transfer" and assert it in case 4, which currently checks no reason. The ch.5 docs item ("Add the two others this pass gives") then undercounts: there are three new reasons besides "pending transfer" (amounts disagree, counterpart not bookable, ambiguous transfer).
- [x] **Approved rows are paired on the wrong postings.** The input includes `approved` rows but carries only "proposed postings", and pairing and reservations are defined on those. Review can change the destination, stored separately in `approved_account` / `approved_splits` (`src/autobook/staging.py:382-394`). P5 §10.3 requires "the staged row's proposed or approved postings" (`P5:1937-1943`), and §7 counts postings "as proposed and as saved" (`P5:1202-1205`). As briefed, a row the user re-pointed to B holds no reservation for B, so B's line can stay create-eligible: the double booking this pass must prevent. A row re-pointed away from B keeps blocking B's line. Revise: use the saved postings for an approved row, and add a case for each direction. No success case has an approved row at all.
- [x] **The outcome for an approved row that loses the pairing is undefined.** If A is `approved` and a later B line is listed first with both sides representing both movements, the rules keep B and queue A, against the user's recorded decision. The brief does not say whether that is intended, or whether the output may queue an approved row. State the rule and test it.
- [x] **Reservations are circular, and the result depends on evaluation order.** A kept row holds a reservation; a line that matches one is queued; "a queued row holds none". Example, three source accounts, each row proposing only the next account: A −100 → B, B +100 → C, C −100 → an expense. No two are reciprocal, so nothing pairs. A reserves B's +100, so B is queued and must drop its reservation on C's −100. If C was checked first it is queued "pending transfer" with no reservation behind it; if checked after, it is kept. A ring of four such rows has no starting point. Criterion 9 (same rows, same result) does not catch this, since one fixed order is repeatable. Revise: specify the processing order or fixpoint and the tie-break, and add the three-row chain given in different input orders.
- [x] **The output contract does not cover every input row.** *Output* allows only "kept as create-eligible, or queued with one fixed reason". An ineligible row, a row of an unmapped account and a `match_existing` row are none of these: the brief says the first two are "never kept" but gives them no reason, and says the third is "never queued by a reservation" and not paired. §7 makes some gated rows `out_of_scope`, not queued (`P5:1206-1217`), so queueing them all would be wrong. Revise: define a pass-through result for these rows, and what happens when both sides of a pair are ineligible. Case 7 asserts only the counterpart's reason.
- [x] **"The whole group" is not defined.** Case 4 covers one line with two counterparts. With debits A1, A2 and credits B1, B2 where the date windows let A1 pair only with B1 but A2 with both, B1 and A2 are ambiguous while A1 and B2 each have one counterpart. The brief does not say whether the group is the connected component or only the direct counterparts. P5 says "only one-to-one pairs go on" (`P5:1911-1912`). Revise: say "connected component" (or not) and test a chain. It also leaves open whether an ambiguous group's rows reserve anything.
- [x] **The base this depends on cannot be confirmed from here.** `dependency-state.json` gives #36 as `AWAITING_SIGNOFF`, and the target at `main` lacks it: `autobook.pipeline.correlator` is not in `IMPLEMENTED` (`tests/test_skeleton.py:22-43`). The brief puts that file out of scope, so on a base without #36 a non-stub `correlate_transfers` breaks `test_every_block_has_one_entry_point_that_is_not_implemented`. The falsifiability claim rests on "#36's criterion 9", which this bundle does not contain. If #36 is revised at sign-off, or its search needs a different `correlate_transfers`, this brief must be re-checked. Also confirm that #36 does not already add `tests/test_correlator.py`, which the brief calls "a new test module".
- [x] **Two ch.5 line citations miss their targets on this base.** *Correlator* is cited at `:794-798`, which is normaliser-profile text; the "account listed first" statement is at `ch.5:826-835`. "Correlation is not built" is cited at `:1399-1402`, which is review-file permission text; it is at `ch.5:1436`. The other ch.5 citations (`:1343-1347`, `:2191-2192`) resolve. Correct them, or cite the sentence.
- [x] **The tracker record was not available, so the problem statement is unchecked against the thread.** This review's inputs held only `brief.md` and `dependency-state.json`; there was no `notes.json` or `sources/`. I could not check for an ignored maintainer comment or failed prior attempt, nor the brief's "settled at Plan, 2026-12-15" claim that `pending` and `approved` rows hold reservations. A human should compare the brief with #7 and its sub-issue.
- [x] T5 Judgment — Confirm prior art in merged history and closed or rejected work for the affected paths — the brief records a search for the two implementation files, and the supplied single-commit snapshot cannot establish that coverage (brief.md:50).
- [x] **Low (nearest label; the scale does not name a crash), `src/autobook/pipeline/correlator.py:344-345`.** One line dated within five days of the end of the calendar makes the whole pairing pass raise.
- [x] T5 Judgment — Confirm the merged-history and closed or rejected work searches by affected path before sign-off. The brief records searches for the two implementation files and identifies #36. The disposable target has one base commit and no remote, so it cannot establish that coverage (`brief.md:50`, `src/autobook/pipeline/correlator.py:291`).
- [x] **A side queued as "ambiguous transfer" or "transfer amounts disagree" reserves nothing, so a misclassified second side stays create-eligible** (`src/autobook/pipeline/correlator.py:357`). Concrete case, run against the patch: two identical transfers in one week, with one credit misclassified. `a1` and `a2` = A −100 → B, `b1` = B +100 → A, `b2` = B +100 → `Income:Pay`.
- [x] **A queued transfer side does not protect its possible second side, so that line stays create-eligible.** Potentially High on the threat model's scale ("a transfer from both statements"), but not reachable today: no command calls the pass and no writer exists. `src/autobook/pipeline/correlator.py:357` settles only the rows the pairing has not queued, so a row queued "ambiguous transfer" reserves nothing. Input: ordinary statement lines plus one wrong proposal (accident, or a memo that steers a rule). I ran `a1` and `a2` = A −1.00 → B, `b` = B +1.00 → A, `b2` = B +1.00 → an account that is not a source, all on one day. Result: `a1`, `a2` and `b` are queued, and `b2` is `create`. `b2` may be the second side of `a1` or `a2`, so approving it could book a transfer as income, and resolving the queued side by hand could then book it again. The brief asks for this ("A queued row holds none"), so it is not a builder defect. It is less careful than two neighbouring cases, though: an ineligible row's expected line is queued (`correlator.py:351-355`), and so is a line only a ring reserves. Decide whether to accept it and leave the case to apply's duplicate screen (#38, proposal 0005 §10.3 step 3), or to queue such lines too. If accepted, the limits listed in `.oss-scanner/threat_model.md:398-402` should name it; they do not now.
- [x] T5 Judgment — Confirm the affected-path search includes merged history and closed or rejected work — the brief records the `correlator.py` and `staging.py` search and names #36, but the one-commit target and supplied records cannot establish coverage of closed or rejected work (`brief.md:50`).
- [x] **A line that the `match_existing` search *queued* has no defined place in this pass's input.** `MatchResult.disposition` can be `"queue"`, for example for an ambiguous match (`src/autobook/pipeline/correlator.py:70-76`). `TransferRow` has only `matched` ("resolved as `match_existing`") and `eligible` ("the FX-leg gate's result") (`:263-267`). By those definitions such a row is passed as `eligible=True, matched=False`. It can then come back as `create` and hold a reservation that queues its counterpart, although the ledger may already hold its entry. Passing it as `eligible=False` avoids that, but stretches the documented meaning and queues the counterpart as "counterpart not bookable". The brief fixes the field names and does not mention this case. Nothing calls the pass yet, so nothing is wrong today. Decide which way #232 must pass these rows, and record it there or in the docstring.
- [x] **High once wired (a transfer booked from both statements); latent today.** `src/autobook/pipeline/correlator.py:408-420` (pair needs both sides to post into each other's account) and `:443-450` (a reservation matches only the exact amount). **Input:** two honest statements plus one wrong proposal for the second side (a rule, kNN or model that calls a credit income); no attacker needed. **What goes wrong:** if the first side also carries an unsplit fee, neither mechanism fires and both rows come back `create`. **Shown by running the patched code:** `a` = A −105.00 → (B, +105.00) and `b` = B +100.00 → (Income:X, −100.00), same day, EUR, gives `a: create`, `b: create`, with one reservation for B +105.00. This follows the brief, and `.oss-scanner/threat_model.md:398-406` discloses it, so it is not a builder defect. The open point is who closes it. That text says "Until then", pointing at the amount-independent screen and apply's second check (#38). As written in proposal 0005, the §7 screen compares with *booked* entries, and the §10.3 step 3 comparison with other created rows needs either reciprocal postings or an exact amount. Neither covers these two rows when they are approved in one batch. Decide whether #38 or #298 must also screen unbooked rows amount-independently, or whether user review plus the balance assertions is the accepted defence. I did not establish whether the closing-balance assertion would always catch it; it can be deferred.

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
- By / date: Eduard Ralph / 2026-12-24

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 9 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
- #38/#298: decide who screens two unbooked sides when one has an unsplit fee and the other is misclassified; must be settled before apply ships.
- #232: define how a line queued by match_existing is passed to correlate_transfers, and pass an approved row's saved postings.
