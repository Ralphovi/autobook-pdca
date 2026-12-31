# Result — issue 230 / written-split-on-possible-fx-leg

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: The design does not say whether the user may write a split on a row the FX-leg gate only queued. `0005:3033-3034` allows one "On a row that is not a match, a trade line or an FX-gated row", and nothing defines "FX-gated row". It can mean only the rows the gate holds back, or also a row it queues as a "possible FX leg" because a guess pointed at an account in another currency. The parser accepts the split on the queued row, because it goes by the offer (`_WRITABLE`, `src/autobook/pipeline/review_parser.py:90`, `:551`). The specification records that as undecided (`v1.md:1579-1581`; C342, `v1.md:2541`; open question 50, `v1.md:2896-2904`), and no test holds the behaviour.
- Success criterion: One rule, stated in 0005 and followed by the specification, chapter 5 and tests:
  1. **0005 §12 defines the term** next to the sentence at `:3033`. For a split the user writes, an FX-gated row is:
     - a row that is `out_of_scope`, with create barred (§7); or
     - a row that takes `m` only because of a candidate's own ground (§8.2, "Where §7 offers a candidate only because of the candidate itself").

     Any other row the gate only **queued**, as a "possible FX leg" or with "destination currency unknown", is not one, and the user may write a split on it. **The second bullet wins** where both fit: a row with "destination currency unknown" that also has a candidate on its own ground is FX-gated. A "possible FX leg" never falls under it, since that is a ground of the row itself. Do not write "holds the row back" for the first bullet: in §8.2 those words also cover rows the gate only queues (`v1.md:2699-2704`).

     The text gives the reason in one sentence: the guess may be wrong, §7 already lets the user type over the account, and the gate runs on the saved parts. It says "may write", never "is approved", and refers to §7 for what follows from the saved parts. No other rule of 0005 changes.
  2. **R10 of `v1.md` follows it** (`:1577-1581`). "Whether it may be accepted … is open" is replaced by the rule: on a row the gate only queued, the parser MUST accept such a split where the row's offer is `full` or `no_chosen_match`, and MUST refuse it under `fx_confirmation`, as on any row. Accepting it approves nothing by itself: R3 (*A destination typed over*) and §7's checks on the saved parts (L1) decide that. The offers that allow a split stay `full` and `no_chosen_match`.
  3. **C342 is normative for the queued row.** "As built", "not normative" and the pointer to question 50 are gone. Its last variant is replaced, because C318's `KHPV4Y` is decided by a rule and E7's ledger has no fitting account. The new one says what it adds, as C335 does for `Eigenkapital:Anfangsbestand`:
     - the kNN, not a rule, proposes `Aktiva:Bank:Waehrungskonto` for `KHPV4Y`, and the gate queued the row as a possible FX leg;
     - the loaded ledger also opens `Aktiva:Bank:Waehrungskonto` for EUR and GBP, a source account whose admitted statements carry both, and one asset account whose `open` names no currency and which is no source.

     Its outcomes, each with `a` on the row:
     | The saved split | Outcome |
     |---|---|
     | C318's parts, two expense accounts; no candidate line, the record holds no `shown` | accepted: an approved create of the split the user wrote |
     | the same parts, with a candidate line left `-` and a `shown` | accepted, but `approved` stays `null`: the row stays `pending` with the edit kept, since the search in the guessed account falls away (R3) |
     | one part to `Aktiva:Bank:Waehrungskonto` | exit 5 (§7, L1), at the line `decide` names on the base |
     | one part to the account without a currency; no candidate line, no `shown` | accepted, not approved: the row stays `pending` with the edit kept, and the file's other decisions are recorded (§7) |

     The last outcome is the gate's, not R3's, so two sentences of `v1.md` that leave no room for it get one clause each: R3 on a row without `shown` (`:688-691`, "`a` is recorded as usual"), and L1 ("Two of their results refuse no file", in `:847-858`). Leave them alone if the base already says it. No new case ID is used: #292, #293, #294 and #303 have reserved ranges.
  4. **Open question 50 is closed** in the form the withdrawn ones have (`v1.md:2707-2709`): withdrawn, pointing at 0005 §12, its number not reused. `grep -n "question 50" -r docs/` finds nothing, and ch.5 no longer lists 50 among the points the specification leaves undecided (`:1572`, "(37 to 43, 50)").
  5. **Guard tests** in `tests/test_fx_gate.py` hold the boundary. The guess is a rule with `auto = false` that proposes M, a source with EUR and GBP statements whose `open` allows **both**. An account opened for GBP only would not do: the parser already refuses a part there on the base ("the account does not allow the row's currency"), without the gate. Every test first asserts that staging holds the row as `queue` with "possible FX leg".
     - **a. Approved.** Two expense parts: exit 0, the row `approved`, `approved_splits` exactly the saved parts, `approved_account` NULL. The row comes from `autobook propose`; the review is recorded as `World.record` in `tests/test_decide.py:175` does it, with `fx_ground=True`, the `FxLeg` that staging holds and **no screens**, so the record holds no `shown`; the file is saved through `decide`. `review-file` is not used here: from #299 on it records a `shown`, and R3 then gives the outcome of d.
     - **b. The account the gate named.** Through `propose`, `review-file` and `decide` (`cli.main`), with one part to M: exit 5, staging unchanged, and the message holds **the gate's own reason**.
     - **c. Currency unknown.** The same way, with one part to an asset account that is no source and whose `open` names no currency: exit 0, the row `pending`, no approval, the edit in `human_correction`, and another row's decision in the same file recorded.
     - **d. A candidate was shown.** At the parser, as `_parse` in `tests/test_decide.py:307` does it, because `decide` records no file with a candidate line until #299 (`src/autobook/pipeline/decide.py:643`). The row has `fx_ground=True`, the guess M and one candidate with its screen; two expense parts, the candidate line left `-`. The decision is a create with the saved parts, `searches_changed` true and `approval` None.
     - **e. No split offered.** At the renderer and parser: on a row with the offer `no_create`, and on one with `fx_confirmation`, a written split is refused with "the review did not offer a split on this row". The second row has an `FxLeg` with "destination currency unknown" and a candidate with `fx_offered=True`, which is the overlap of criterion 1.

     `_written` (`tests/test_decide.py:1474`) drops the row's candidate lines, and the parser then refuses the file for that. So d and e need the split added with the candidate line kept.
  6. `nox -s gate` passes, and every relative link and link reference in the changed text resolves.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: What "FX-gated row" means for a split the user writes, in the documents and in guard tests. / out of scope: **any file under `src/`**, comments included (a production hunk would make C4-verify fail, since reverting it turns nothing red); the gate itself and what it does with an account typed over (#128); L1's missing refusal of an unchanged possible FX leg (#219); the `previous_split` offer and where it is shown (#294); candidate lines and `m` (#299); the gate at apply (#38); proposing the row again with the split the user wrote (#317); any other rule of 0005, and any other rule of `v1.md` beyond the two clauses of criterion 3.

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: likely-fix
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): unverifiable — no behavioral production change to revert (test-only or docs-only patch)
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — no security-relevant path touched
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review of #230, which defines when a user may write a split on an FX-queued review row and adds guards for acceptance, approval, and refusal.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Record the maintainer’s ruling on #230 and confirm that it stops at `fx_confirmation` — the planned permission reverses the issue’s stated request and changes what users can submit (`brief.md:9`, `brief.md:71`, `docs/design/specs/review-file/v1.md:1593`). |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, the disposable base failed all three documentation checks — §12 had no split-specific FX definition, Q50 was open, and chapter 5 still listed it (`docs/design/proposals/draft/0005-beancount-ledger.md:3045`, `docs/design/specs/review-file/v1.md:2917`, `docs/design/architecture/05-building-block-view.md:1830`). |
| C3 Change | PASS | The four affected files stay within the docs-and-tests scope, and the chapter 5 caveat makes the current candidate-line limit visible to readers of the normative rule (`brief.md:52`, `docs/design/architecture/05-building-block-view.md:1937`, `tests/test_fx_gate.py:2105`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Decide whether documentation red→green and mutation-tested guards suffice for this clarification — the prerequisite supplies the behavior, and the behavioral verifier reported exit 77 with no production change to revert (`brief.md:45`, `gate-logs/C4-verify.log:10`, `gate-logs/C4-ci.log:137`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Qualify L1’s promise to keep a split that introduces an unknown-currency part — R4 still refuses an edited `a` on an `unverified` row, so the file and its other decisions are refused there (`docs/design/specs/review-file/v1.md:856`, `docs/design/specs/review-file/v1.md:828`, `src/autobook/pipeline/decide.py:312`). |
| T1 Structure | PASS | The proposal owns the split eligibility rule and the spec points readers to the saved-posting checks, keeping the definition and its conformance case traceable (`docs/design/proposals/draft/0005-beancount-ledger.md:3045`, `docs/design/specs/review-file/v1.md:1593`, `docs/design/specs/review-file/v1.md:2561`). |
| T2 Shape | PASS | Synthetic ledger cases preserve integer-cent postings and check whole-file refusal, and the threat-model scan reports no security-relevant path touched (`tests/test_fx_gate.py:125`, `tests/test_fx_gate.py:296`, `tests/test_fx_gate.py:2141`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | This is a specification and test change. The revised tests exercise the base runtime through its existing review entry points (`tests/test_fx_gate.py:2194`, `src/autobook/pipeline/review_parser.py:958`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check and the substantive audit reruns at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm the affected-path history covers merged and closed or rejected work before declaring #230 novel — the brief records the path search and identifies #225, #290, and #315, while the disposable history contains only its synthetic base commit (`brief.md:57`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm the two-review workflow is acceptable and that #317 covers re-proposing a saved split after #299 — otherwise a user can submit a split whose edit is kept but never offered for approval (`brief.md:73`, `tests/test_fx_gate.py:2223`, `src/autobook/pipeline/decide.py:713`). |

### Evidence

- **L1 and R4.** I staged a EUR row proposed to an expense account, rendered its review, then saved `a` with expense and unknown-currency asset parts and marked a second row `a`. The parser identified the first split as a typed-over edit with `unshown_currency`. With the first row in `unverified` state, `decide` exited 5 with ``only `x` goes with an edit on an unverified row``, left staging unchanged, and kept the second row pending. Limit L1’s new recording promise to rows eligible for R3’s typed-over disposition and retain R4’s rule for `unverified` rows. The R3 exception is already explicit. `docs/design/specs/review-file/v1.md:684`, `docs/design/specs/review-file/v1.md:856`, `src/autobook/pipeline/decide.py:308`.
- **Independent reruns.** Restoring the patch turned all three documentation checks green, and the docs scan found 231 relative links with zero broken. All 13 new guard cases passed. In-memory mutations independently made the expected tests fail when split permission was removed, saved-part gating was bypassed, search-change detection was disabled, barred offers were made writable, the row’s own FX ground was ignored, or independent deferring evidence was ignored. A separate synthetic CLI probe approved the expense split with a kNN guess and EUR/GBP statements admitted for the proposed destination. A second probe confirmed that one FX-offered candidate blocked `a`, while two such candidates left an ambiguous match and the split could be approved in the current CLI. `tests/test_fx_gate.py:2173`, `tests/test_fx_gate.py:2189`, `tests/test_fx_gate.py:2206`, `tests/test_fx_gate.py:2223`, `tests/test_fx_gate.py:2242`, `tests/test_fx_gate.py:2260`, `docs/design/architecture/05-building-block-view.md:1941`.
- **Host and frozen evidence.** The offline `nox -s gate` rerun passed formatting, lint, types, licensing, spelling, and docs. Pytest had 4,056 passes and all 118 failures or errors were in Paperless tests when this sandbox denied socket creation. The frozen run passed all 4,174 selected tests. Local collection found 4,189 tests. The sandbox denied access to the Docker socket, and the frozen test-environment gate built the book image and collected 4,186 tests. `tests/test_paperless.py:116`, `gate-logs/C4-ci.log:137`, `gate-logs/C4-ci.log:148`, `gate-logs/C4-ci.log:163`, `gate-logs/C4-testenv-collect.log:10`, `gate-logs/C4-testenv-collect.log:41`.
- **Two-review acceptance check.** The current renderer and parser guard confirms that a shown candidate’s search falling away leaves the split unapproved. Once #299 and #317 are available together, use a synthetic EUR statement whose queued guess points into a EUR/GBP source. Generate a review that records `shown`, save the row with `a` and two expense parts, then run `decide`. Check that it stays pending with those exact parts kept. Re-propose, generate a fresh review, and save `a` again. Check that the fresh review shows the same split and can approve those exact parts. `tests/test_fx_gate.py:2223`, `src/autobook/pipeline/decide.py:713`, `brief.md:73`.

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 230, written-split-on-possible-fx-leg

Result: I could not refute the change. One gap between the new 0005 definition and the code needs a human decision. The other bullets need no action.

I ran everything in a scratch copy of the target, in a virtualenv with beancount, scikit-learn and pytest. `tests/test_fx_gate.py` gives 276 passed.

## Findings

- NEEDS-HUMAN [human] — `docs/design/proposals/draft/0005-beancount-ledger.md:3045-3057`: a row the new definition calls FX-gated can still get a user-written split approved today.
  - **Failing case (run):** the ledger holds two entries of -10,00 EUR in the source account, each converted to GBP in a second account. A deciding rule proposes `Expenses:Food` for the matching line. The row is queued as "ambiguous match", with `match_held` NULL and no held leg. A split into two expense parts, saved with `a`, exits 0. The row is `approved` with those parts.
  - **Why the definition covers it:** both candidates move more than one currency, so the row's only ground for `m` is a candidate's own (0005 §8.2). With one such entry, `decide` refuses the `a` through `match_held`, as documented.
  - **What the patch does about it:** `docs/design/architecture/05-building-block-view.md:1941-1946` states the gap correctly. R10 (`docs/design/specs/review-file/v1.md:1601-1605`) says only that an "ambiguous match" row's `a` is not refused. No test holds this case: `tests/test_fx_gate.py:2282` uses single-currency entries to expense accounts.
  - **To decide:** whether this may stand until #299 shows candidates, and whether #299 should name it. The code is out of scope here, so rebuilding this patch cannot close it. The design has `apply` search again before a create, but `apply` is not built.
- Observation, not worth a round — `docs/design/architecture/05-building-block-view.md:1829-1830`: the patch edits the sentence saying that code differences are in the specification's *Open questions* "(37 to 43), but for two things". R10 now records another difference outside both places: `decide` refuses `a` on a `match_held` row, although R10's conditions for a split hold (`docs/design/specs/review-file/v1.md:1601-1604`). The count was already loose on the base, where the #219 difference is described only in chapter 5.

## The evidence

- C4-verify is UNVERIFIABLE (exit 77), as the brief expects. The patch has no production hunk, so there is **no behavioural red→green**. The new tests are guards for behaviour #128 already has, and no verdict should call them a reproduced defect.
- The guards run production code: `cli.main` for `propose` and `decide`, the real renderer, `decide.load_facts` and `parse_review_file`. The candidate cases stop at the parser, because `decide` records no file with a candidate line until #299.
- I applied 13 single mutations to `review_parser.py` and `review_file.py`. At least one split test failed for each:

  | Mutation | Split test that fails |
  | --- | --- |
  | `_WRITABLE` emptied | `:2173` and others |
  | `full` removed from `_WRITABLE` | `:2223`, `:2260` |
  | `fx_confirmation` or `no_create` added to `_WRITABLE` | `:2242` |
  | `searches_changed` ignored or forced to false | `:2223` |
  | the gate skipped in the parser | `:2189`, `:2206` |
  | an unshown "currency unknown" approved | `:2206` |
  | every "currency unknown" treated as unshown | none of the new tests; an older test of a proposed split fails |
  | the `match_held` refusal removed | `:2270` |
  | `fx_confirmation` ranked before the row's own grounds | `:2223`, `:2260` |
  | `fx_ground` dropped from `_offer` | `:2223` |
  | a split refused where the review showed "currency unknown" | `:2173`, `:2260` and others |

  The last mutation and the `fx_confirmation` ranking are the two gaps iteration 2 reported. Both are closed.

## Attempted and not refuted

- **The overlap sentence (iteration 3).** 0005 `:3051-3054` now says "only because", which matches the order in `src/autobook/pipeline/review_file.py:366-386`. A row that is no trade line can be queued by the trade screens, so its example is possible.
- **The `match_held` exception (iteration 3).** R10 now limits it to rows marked `match_held`. That matches `src/autobook/pipeline/review_parser.py:959` and `src/autobook/pipeline/disposition.py:526-533`.
- **R3, Edited, L1, G3 and question 27.** Together they match `decide`: an unshown "currency unknown" from an edit gives `typed_over`, which keeps a `search` match on a `pending` row and clears it on a `skipped` or `rejected` one.
- **A part into the account whose unknown currency the review showed.** It is approved (run). That follows §7, which compares per account and currency.
- **Question 50.** No reference to it is left under `docs/`, its number is marked withdrawn, and the frozen gate log shows 0 broken relative links.
- **Scope.** No file under `src/` changed, and the target's diff is identical to `patch.diff`.

<!-- pdca:leaf-complete -->

### Advisory — security-review

Attacker-reachable inputs this diff touches: **none in code**. The patch changes three design documents and `tests/test_fx_gate.py`; nothing under `src/` changes. The rule it writes down governs one untrusted input, the review file as handed back (threat model, *Where untrusted input enters*, item 5), so I checked that rule against the code already on the base.

**No finding.** No severity is assigned, and nothing needs a human decision from this lens.

What I checked, by reading the source:

- **A split cannot carry money past the FX-leg gate.** `decide` runs the gate on the saved parts of every create not yet applied, whatever account was proposed (`src/autobook/pipeline/review_parser.py:963`, `:918`, `:922`). A part into an account of another currency, or of two, refuses the whole file. A part of unknown currency that the review did not show leaves the row pending. This matches the new text in 0005 section 12, R10, L1 and C342.
- **The other checks on a written split still apply under the wider wording.** `_written_split` (`src/autobook/pipeline/review_parser.py:570-592`) requires the offer `full` or `no_chosen_match`, the source posting exactly as staged, at least two non-zero parts in integer cents that sum exactly, and accounts of the live chart that are neither the source account nor under Equity. The documents loosen none of these.
- **Double booking.** Where one entry may already be the line, `match_held` refuses the `a`, split or not (`src/autobook/pipeline/review_parser.py:959`). Where several may be, a split can be approved beside them without the review listing them. The patch documents this (`docs/design/architecture/05-building-block-view.md:1944`) and tests it but does not cause it: a single account behaves the same way, and the threat model already lists it as a limit of the FX-leg gate (`.oss-scanner/threat_model.md:644-645`, #299). Nothing can write to the ledger yet, and 0005 section 10.3 step 3 has `apply` search again for every such create and queue the row.
- **The tests cover the hostile cases, not only the friendly one.** They include a part into the account the gate named (file refused, staging unchanged), a part of unknown currency (not approved, edit kept), a split beside a shown candidate (not approved), both kinds of FX-gated row (refused) and a row waiting for its entry (refused).
- **Privacy.** The new fixtures use invented memos, accounts and amounts. No real statement data, IBAN or credential appears, and no new log or message is added.

Evidence: I could not run the tests here, because `beancount` is not installed in this sandbox. I relied on `gate-logs/C4-ci.log`, which shows 4174 passed, `tests/test_fx_gate.py` included. No finding depends on a local run.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] C1 Spec — Record the maintainer’s ruling on #230 and confirm that it stops at `fx_confirmation` — the planned permission reverses the issue’s stated request and changes what users can submit (`brief.md:9`, `brief.md:71`, `docs/design/specs/review-file/v1.md:1593`).
- [x] C4 Verification (red→green) — Decide whether documentation red→green and mutation-tested guards suffice for this clarification — the prerequisite supplies the behavior, and the behavioral verifier reported exit 77 with no production change to revert (`brief.md:45`, `gate-logs/C4-verify.log:10`, `gate-logs/C4-ci.log:137`).
- [x] C5 Causal adequacy — Qualify L1’s promise to keep a split that introduces an unknown-currency part — R4 still refuses an edited `a` on an `unverified` row, so the file and its other decisions are refused there (`docs/design/specs/review-file/v1.md:856`, `docs/design/specs/review-file/v1.md:828`, `src/autobook/pipeline/decide.py:312`).
- [x] T5 Judgment — Confirm the affected-path history covers merged and closed or rejected work before declaring #230 novel — the brief records the path search and identifies #225, #290, and #315, while the disposable history contains only its synthetic base commit (`brief.md:57`).
- [x] Validation — fitness-to-purpose — Confirm the two-review workflow is acceptable and that #317 covers re-proposing a saved split after #299 — otherwise a user can submit a split whose edit is kept but never offered for approval (`brief.md:73`, `tests/test_fx_gate.py:2223`, `src/autobook/pipeline/decide.py:713`).
- [x] `docs/design/proposals/draft/0005-beancount-ledger.md:3045-3057`: a row the new definition calls FX-gated can still get a user-written split approved today.
- [x] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — no behavioral production change to revert (test-only or docs-only patch)
- [x] **1. Criterion 3 makes a wrong outcome normative: on the row C342 describes, the split is generally not approved.** The brief wants C342's queued variant to end in "accepted: a create of the split the user wrote". That variant has offer `full` *and a candidate line* (`v1.md:2541`, pointing at C107). C107's guess is `Aktiva:Bank:Waehrungskonto`, one of the user's own accounts (`v1.md:2429`).
- [x] **2. The definition in criterion 1 contradicts itself for a "destination currency unknown" row that has an FX candidate.** The second bullet makes a row FX-gated if it takes `m` only because of a candidate's own ground. The next paragraph says a row queued with "destination currency unknown" "is not one: the user may write a split on it". A row can be both.
- [x] **3. "A row the gate holds back, so `out_of_scope`" reuses a phrase that already means something wider.** In 0005 §8.2, "holds the row back" means "the gate's verdict on the postings proposed for the row". `v1.md:2699-2704` reads that as including the rows the gate **only queues** as a possible FX leg. Used in §12, the same words would cover the very rows the ruling excludes, and so recreate the ambiguity being fixed.
- [x] **4. The guard-test fixture is described in a way that can miss the gate.** Criterion 5 asks for "a guess that points at an account in another currency". 0005 §7 queues a guess as a "possible FX leg" only where its `open` **allows the line's currency** and the gate would still exclude it (`0005:1293-1297`). A guess at an account opened only for another currency is discarded by validation instead.
- [x] **5. C342 cannot be written as specified without a new fixture.** It builds on E7 through C318. E7's ledger "opens the accounts the file shows and no other, each … for EUR" (`v1.md:2285` ff.). It therefore has no foreign-currency account "the gate named" and no asset or liability account whose `open` names no currency. In E7, `KHPV4Y` is also decided by a rule, which the gate would put out of scope rather than queue.
- [x] **6. The ruling that reverses the issue is not in the tracker record.** The issue title is "Reject user-written splits on FX-gated rows", and its body asks to "reject the split as required by proposal 0005 §12". `notes.json` has `"comments":[]`. The brief cites a "maintainer, 2026-12-26" ruling with no link, so neither Do nor a reviewer can verify the premise of the whole change.
- [x] T5 Judgment — Confirm that #317 will re-propose saved split postings when #299 starts recording candidate searches. A split can invalidate the shown search and stay pending, and #317's current scope describes re-proposing a single typed account. `tests/test_fx_gate.py:2957`, `src/autobook/pipeline/decide.py:299`
- [x] C1 Spec — Record the maintainer’s ruling on #230 and link it from the PR — the tracker asks for the opposite policy on splits for rows the FX gate only queued (`brief.md:71`, `docs/design/proposals/draft/0005-beancount-ledger.md:3045`).
- [x] T5 Judgment — Confirm the affected-path prior-art search and include written splits in #317 — the supplied history cannot establish what earlier work rejected, and users may otherwise be unable to approve an edit left pending after #299 (`brief.md:57`, `brief.md:73`, `tests/test_fx_gate.py:2167`).
- [x] C1 Spec — Confirm the maintainer’s ruling on #230 and the prior-art search across the four affected paths, including closed work — the ruling reverses the issue’s stated request, and the brief is the available record of the path search (`brief.md:9`, `brief.md:57`, `brief.md:71`).
- [x] T5 Judgment — Confirm that #317 covers written splits after #299 — an edit that takes away a shown search stays pending and needs a later review that presents the saved split for approval (`brief.md:73`, `tests/test_fx_gate.py:2219`, `src/autobook/pipeline/decide.py:444`).

## 7. Proven / not proven
- Proven by which oracle: gates overall = unverifiable; passed: C4-ci (./engine/nox.sh gate), C4-testenv-collect (./engine/scripts/check-testenv-collect.sh).
- Unproven / needs manual run: C4-verify (unverifiable), T4-contribution (deferred); and anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: merged-wider
- Iteration delta (if iterating):
- By / date: Eduard Ralph / 2026-12-26

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 6 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
- Follow-up issue: review-file spec: limit L1's unknown-currency result to rows R3 covers; R4 refuses an edited `a` on an `unverified` row (`docs/design/specs/review-file/v1.md:856`)
- Follow-up issue: ch. 5: correct the list of differences from the review-file spec; R10's `match_held` note is outside "but for two things" (`docs/design/architecture/05-building-block-view.md:1830`)
