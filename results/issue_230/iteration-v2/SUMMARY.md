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

Review issue #230’s clarification of when users can write a split on an FX-queued row and what happens when they save it for approval.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Record the maintainer’s ruling on #230 and link it from the PR — the tracker asks for the opposite policy on splits for rows the FX gate only queued (`brief.md:71`, `docs/design/proposals/draft/0005-beancount-ledger.md:3045`). |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, R10 and C342 still referred to question 50 and §12 had no definition of an FX-gated row. The same check passed after restoring the patch (`docs/design/specs/review-file/v1.md:2914`, `docs/design/proposals/draft/0005-beancount-ledger.md:3045`). |
| C3 Change | PASS | Proposal §12, R10, C342 and chapter 5 agree on when a split can be written and when it can be approved. The patch changes four documentation and test files (`docs/design/specs/review-file/v1.md:1592`, `docs/design/specs/review-file/v1.md:2558`, `docs/design/architecture/05-building-block-view.md:1893`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Decide whether the documentation red→green and the mutation results are sufficient — the seven guards also pass against the base production code, so the behavioral verifier exited 77 (`gate-logs/C4-verify.log:10`, `tests/test_fx_gate.py:2123`). |
| C5 Causal adequacy | PASS | The clarification resolves the ambiguous policy. R10 preserves the refusal of `a` when an existing entry may match, and L1 keeps an edit with newly unknown currency pending even without `shown` (`docs/design/specs/review-file/v1.md:856`, `docs/design/specs/review-file/v1.md:1596`, `src/autobook/pipeline/review_parser.py:958`, `src/autobook/pipeline/decide.py:299`). |
| T1 Structure | PASS | The proposal defines the term, the spec gives the acceptance and staging rules, and the architecture describes current behavior. `nox` checked 231 relative links with zero broken (`docs/design/proposals/draft/0005-beancount-ledger.md:3045`, `docs/design/specs/review-file/v1.md:849`, `docs/design/architecture/05-building-block-view.md:1888`). |
| T2 Shape | PASS | The four affected paths leave the production security surfaces untouched, and the threat-model gate reports no security-relevant path touched (`gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | All 270 FX tests passed locally. The new cases check exact saved cents, atomic refusal, preservation of a pending edit alongside another approval, and refusal to approve beside a held ledger entry (`tests/test_fx_gate.py:2123`, `tests/test_fx_gate.py:2136`, `tests/test_fx_gate.py:2150`, `tests/test_fx_gate.py:2223`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The gate deferred the audit to its required publish rerun (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm the affected-path prior-art search and include written splits in #317 — the supplied history cannot establish what earlier work rejected, and users may otherwise be unable to approve an edit left pending after #299 (`brief.md:57`, `brief.md:73`, `tests/test_fx_gate.py:2167`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm that users should be able to save a split when the FX gate only queued their row, with the candidate-only `fx_confirmation` boundary and saved-posting checks in force — this determines when users can proceed with a create (`docs/design/proposals/draft/0005-beancount-ledger.md:3045`, `docs/design/specs/review-file/v1.md:1592`). |

### Evidence

- The reverse application check matched the restored patch, and `src/` matched the base. Five isolated mutations made the expected guards fail: clearing the writable offers, bypassing the saved-leg check, suppressing the search-change result, allowing the two barred offers, and ignoring the held entry. The candidate-screen case exercises the parser. The CLI still cannot record candidate lines until #299 (`tests/test_fx_gate.py:2167`, `docs/design/architecture/05-building-block-view.md:1937`).
- The frozen `nox` gate logged 4,168 passes and successful format, lint, type, licence, spelling and documentation checks (`gate-logs/C4-ci.log:137`, `gate-logs/C4-ci.log:167`). The cached-dependency rerun passed the same non-test sessions and 4,050 tests. The remaining 118 results were Paperless socket permission failures, one of which I reproduced against base source (`tests/test_paperless.py:116`).
- Local collection with runtime dependencies and no Fava collected 4,180 tests. Docker socket access was denied locally. The frozen Docker-image log shows the image build and 4,180 collected tests (`gate-logs/C4-testenv-collect.log:10`, `gate-logs/C4-testenv-collect.log:41`).
- I ran history by each of the four affected paths. The snapshot exposed one synthetic base commit and no remote or PR records. The brief records searches by path and term and identifies PRs #225, #290 and #315. The bundle could not independently establish merged history or closed and rejected work for those paths (`brief.md:57`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 230

Toolchain: I built a scratch environment and ran everything on a copy of `$PDCA_TARGET`. The six new test functions (seven cases) pass, and so does the whole suite (4168 passed, 15 deselected). There is no pre-fix red to reproduce, because the patch changes only documents and tests. C4-verify's exit 77 is therefore the expected result. I tested the guard tests by mutation instead.

## Findings

- NEEDS-HUMAN [impl] — `docs/design/specs/review-file/v1.md:1017-1019`: the patch makes G3 contradict the new definition of **Edited**. `v1.md:793` now says Edited is `yes` "too where L1 queues the row for an account typed over", and `:859` says this holds without a `shown`. G3 still says the table decides a typed-over `a` "with Edited `yes` where the edit changes them [the searches] and `no` where it changes none". Concrete case: a `pending` row with a `search` match and no `shown`, its account typed over to an asset account whose `open` names no currency. No recorded search changes, so G3 reads `no`, and the table's `create`/`no` row clears and releases the match. By `:793` it is `yes`, and the match and claim are kept. G3 needs the same clause ("or where L1 queues the row for it").

- NEEDS-HUMAN [impl] — `tests/test_fx_gate.py:2105`: half of the new rule has no guard. 0005 (`docs/design/proposals/draft/0005-beancount-ledger.md:3048-3051`) and R10 (`v1.md:1592-1596`) allow the split on a row queued as a "possible FX leg" **or** with "destination currency unknown". Every new test that accepts a split starts from `_possible_fx_leg`. The only "currency unknown" row is the refused one at `:2192`. Mutation: in `_decision` (`src/autobook/pipeline/review_parser.py`), refuse any written split on a row whose recorded gate result is "destination currency unknown". All 597 tests of `test_fx_gate.py`, `test_decide.py`, `test_review_file.py` and `test_propose_classify.py` still pass. The behaviour is right today: with a deciding rule to `LOOSE`, a split into `FOOD` and `FEES` exits 0 and is approved, and a part to `M` exits 5. One test that stages that row and saves two expense parts closes the gap. The brief's criterion 5 asked only for "possible FX leg" rows, so this gap comes from the brief.

- NEEDS-HUMAN [impl] — `tests/test_fx_gate.py:2167`: nothing holds the new sentence 'A "possible FX leg" never becomes one that way' (`0005-beancount-ledger.md:3053-3054`). The candidate in this test is not `fx_offered`, so the row's ground never meets a candidate's ground. Mutation: in `_offer` (`src/autobook/pipeline/review_file.py:366-384`), return `fx_confirmation` when `fx_ground` is set and a candidate is `fx_offered`. That would refuse the split on such a row, yet all 458 tests of `test_fx_gate.py`, `test_decide.py` and `test_review_file.py` pass. Giving this test's candidate `fx_offered=True` would catch it.

## Attempted and not refuted

- **The guard tests can fail.** On the copy, each mutation the brief names turns the expected tests red:
  - `_WRITABLE` emptied: five new tests fail, a to d among them.
  - The gate call skipped: b and c fail.
  - `searches_changed` forced false: d fails, and it is the only test in the file that does.
  - `no_create` and `fx_confirmation` added to `_WRITABLE`: both cases of e fail, and nothing else in the file does.
- **Production path.** Tests a, b, c, e and the `match_held` test save through the real `decide`. Test d stops at the parser, with facts loaded by `decide.load_facts`; the brief asks for that until #299. The reviews in a, d and e are recorded by a helper, not by `review-file`, so they do not show that production sets `fx_ground` or `fx_offered`.
- **The previous round's two findings.** `match_held` now has an exception in R10 (`v1.md:1596-1600`), and it matches the code: `a` is refused, and the same split at `?` is accepted (`tests/test_fx_gate.py:2223`). L1's third result now goes to R3's recording (`v1.md:856-862`), which matches `decide` returning `typed_over` for `unshown_currency`. Only the G3 sentence above was missed.
- **Question 50.** No reference to it remains under `docs/`, `src/` or `tests/`, and chapter 5 no longer lists it.
- **C342's refusal line.** The line named for the part into the guessed account is the row line, as test b asserts and as my run showed.

<!-- pdca:leaf-complete -->

### Advisory — security-review

**Attacker-reachable inputs this diff touches:** none in code. No file under `src/` changes. The documents and tests describe one untrusted input: the review file as handed back (threat model, *Where untrusted input enters*, item 5), and in it a split the user writes on a row the FX-leg gate only queued.

**Verdict: no finding.** The risk to rule out was that the newly documented permission lets a booking be approved that the gate should stop. I traced the code by reading it; I did not run the tests, because `beancount` is not installed here. The frozen `gate-logs/C4-ci.log` shows 4168 passed.

What I checked:

- **A written split does not skip the gate.** For a row marked `a`, `_decision` passes the saved parts to `_gate` (`src/autobook/pipeline/review_parser.py:957-966`). A leg Autobook cannot book refuses the whole file. A leg of unknown currency that the review did not show gives no approval. A written split always counts as typed over (`review_parser.py:514`), so it cannot take the "gate result changed" path. This matches the new text in `docs/design/proposals/draft/0005-beancount-ledger.md:3045-3055`.
- **An FX-gated row still takes no split.** `_written_split` refuses every offer but `full` and `no_chosen_match` (`review_parser.py:570`). `out_of_scope` gives a no-create offer, and a candidate offered only on its own ground gives `fx_confirmation` (`src/autobook/pipeline/review_file.py`, `_offer`). The documents loosen neither.
- **Double booking.** An existing entry that may be the row's line still bars `a` (`review_parser.py:959`). The new R10 text in `docs/design/specs/review-file/v1.md` states this exception, and `tests/test_fx_gate.py:2223` covers it.
- **An edit that changes the searches is not approved.** With a recorded `shown`, `searches_changed` clears the approval (`review_parser.py:950-969`). The changed R3, *Edited* and L1 texts agree with `decide`, which records `typed_over` as `pending` with the edit kept (`src/autobook/pipeline/decide.py:299`, `:444`).
- **The tests cover the hostile cases, not only the friendly one.** They cover a part to the account the gate named (exit 5, staging unchanged), a part of unknown currency, a shown candidate, both FX-gated kinds, and a waiting ledger entry (`tests/test_fx_gate.py:2123-2231`).
- **Money and privacy.** Parts stay in integer cents and are compared exactly. The new fixtures use invented memos and accounts, with no IBAN, credential or real name. No message, log or model path changes.

The threat model's description of `decide` stays accurate, so it needs no update. The brief already gives the human its open questions on the unrecorded ruling and on the second review needed from #299 on; I do not raise them again.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Record the maintainer’s ruling on #230 and link it from the PR — the tracker asks for the opposite policy on splits for rows the FX gate only queued (`brief.md:71`, `docs/design/proposals/draft/0005-beancount-ledger.md:3045`).
- [ ] C4 Verification (red→green) — Decide whether the documentation red→green and the mutation results are sufficient — the seven guards also pass against the base production code, so the behavioral verifier exited 77 (`gate-logs/C4-verify.log:10`, `tests/test_fx_gate.py:2123`).
- [ ] T5 Judgment — Confirm the affected-path prior-art search and include written splits in #317 — the supplied history cannot establish what earlier work rejected, and users may otherwise be unable to approve an edit left pending after #299 (`brief.md:57`, `brief.md:73`, `tests/test_fx_gate.py:2167`).
- [ ] Validation — fitness-to-purpose — Confirm that users should be able to save a split when the FX gate only queued their row, with the candidate-only `fx_confirmation` boundary and saved-posting checks in force — this determines when users can proceed with a create (`docs/design/proposals/draft/0005-beancount-ledger.md:3045`, `docs/design/specs/review-file/v1.md:1592`).
- [ ] `docs/design/specs/review-file/v1.md:1017-1019`: the patch makes G3 contradict the new definition of **Edited**. `v1.md:793` now says Edited is `yes` "too where L1 queues the row for an account typed over", and `:859` says this holds without a `shown`. G3 still says the table decides a typed-over `a` "with Edited `yes` where the edit changes them [the searches] and `no` where it changes none". Concrete case: a `pending` row with a `search` match and no `shown`, its account typed over to an asset account whose `open` names no currency. No recorded search changes, so G3 reads `no`, and the table's `create`/`no` row clears and releases the match. By `:793` it is `yes`, and the match and claim are kept. G3 needs the same clause ("or where L1 queues the row for it").
- [ ] `tests/test_fx_gate.py:2105`: half of the new rule has no guard. 0005 (`docs/design/proposals/draft/0005-beancount-ledger.md:3048-3051`) and R10 (`v1.md:1592-1596`) allow the split on a row queued as a "possible FX leg" **or** with "destination currency unknown". Every new test that accepts a split starts from `_possible_fx_leg`. The only "currency unknown" row is the refused one at `:2192`. Mutation: in `_decision` (`src/autobook/pipeline/review_parser.py`), refuse any written split on a row whose recorded gate result is "destination currency unknown". All 597 tests of `test_fx_gate.py`, `test_decide.py`, `test_review_file.py` and `test_propose_classify.py` still pass. The behaviour is right today: with a deciding rule to `LOOSE`, a split into `FOOD` and `FEES` exits 0 and is approved, and a part to `M` exits 5. One test that stages that row and saves two expense parts closes the gap. The brief's criterion 5 asked only for "possible FX leg" rows, so this gap comes from the brief.
- [ ] `tests/test_fx_gate.py:2167`: nothing holds the new sentence 'A "possible FX leg" never becomes one that way' (`0005-beancount-ledger.md:3053-3054`). The candidate in this test is not `fx_offered`, so the row's ground never meets a candidate's ground. Mutation: in `_offer` (`src/autobook/pipeline/review_file.py:366-384`), return `fx_confirmation` when `fx_ground` is set and a candidate is `fx_offered`. That would refuse the split on such a row, yet all 458 tests of `test_fx_gate.py`, `test_decide.py` and `test_review_file.py` pass. Giving this test's candidate `fx_offered=True` would catch it.
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — no behavioral production change to revert (test-only or docs-only patch)
- [ ] **1. Criterion 3 makes a wrong outcome normative: on the row C342 describes, the split is generally not approved.** The brief wants C342's queued variant to end in "accepted: a create of the split the user wrote". That variant has offer `full` *and a candidate line* (`v1.md:2541`, pointing at C107). C107's guess is `Aktiva:Bank:Waehrungskonto`, one of the user's own accounts (`v1.md:2429`).
- [ ] **2. The definition in criterion 1 contradicts itself for a "destination currency unknown" row that has an FX candidate.** The second bullet makes a row FX-gated if it takes `m` only because of a candidate's own ground. The next paragraph says a row queued with "destination currency unknown" "is not one: the user may write a split on it". A row can be both.
- [ ] **3. "A row the gate holds back, so `out_of_scope`" reuses a phrase that already means something wider.** In 0005 §8.2, "holds the row back" means "the gate's verdict on the postings proposed for the row". `v1.md:2699-2704` reads that as including the rows the gate **only queues** as a possible FX leg. Used in §12, the same words would cover the very rows the ruling excludes, and so recreate the ambiguity being fixed.
- [ ] **4. The guard-test fixture is described in a way that can miss the gate.** Criterion 5 asks for "a guess that points at an account in another currency". 0005 §7 queues a guess as a "possible FX leg" only where its `open` **allows the line's currency** and the gate would still exclude it (`0005:1293-1297`). A guess at an account opened only for another currency is discarded by validation instead.
- [ ] **5. C342 cannot be written as specified without a new fixture.** It builds on E7 through C318. E7's ledger "opens the accounts the file shows and no other, each … for EUR" (`v1.md:2285` ff.). It therefore has no foreign-currency account "the gate named" and no asset or liability account whose `open` names no currency. In E7, `KHPV4Y` is also decided by a rule, which the gate would put out of scope rather than queue.
- [ ] **6. The ruling that reverses the issue is not in the tracker record.** The issue title is "Reject user-written splits on FX-gated rows", and its body asks to "reject the split as required by proposal 0005 §12". `notes.json` has `"comments":[]`. The brief cites a "maintainer, 2026-12-26" ruling with no link, so neither Do nor a reviewer can verify the premise of the whole change.
- [ ] T5 Judgment — Confirm that #317 will re-propose saved split postings when #299 starts recording candidate searches. A split can invalidate the shown search and stay pending, and #317's current scope describes re-proposing a single typed account. `tests/test_fx_gate.py:2957`, `src/autobook/pipeline/decide.py:299`

## 7. Proven / not proven
- Proven by which oracle: gates overall = unverifiable; passed: C4-ci (./engine/nox.sh gate), C4-testenv-collect (./engine/scripts/check-testenv-collect.sh).
- Unproven / needs manual run: C4-verify (unverifiable), T4-contribution (deferred); and anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: iterated-to-Do
- Iteration delta (if iterating): Auto-iterate (round 2): rebuilding for the implementation-level findings — C4 Verification (red→green) — Decide whether the documentation red→green and the mutation results are sufficient — the seven guards also pass against the base production code, so the behavioral verifier exited 77 (`gate-logs/C4-verify.log:10`, `tests/test_fx_gate.py:2123`).; `docs/design/specs/review-file/v1.md:1017-1019`: the patch makes G3 contradict the new definition of **Edited**. `v1.md:793` now says Edited is `yes` "too where L1 queues the row for an account typed over", and `:859` says this holds without a `shown`. G3 still says the table decides a typed-over `a` "with Edited `yes` where the edit changes them [the searches] and `no` where it changes none". Concrete case: a `pending` row with a `search` match and no `shown`, its account typed over to an asset account whose `open` names no currency. No recorded search changes, so G3 reads `no`, and the table's `create`/`no` row clears and releases the match. By `:793` it is `yes`, and the match and claim are kept. G3 needs the same clause ("or where L1 queues the row for it").; `tests/test_fx_gate.py:2105`: half of the new rule has no guard. 0005 (`docs/design/proposals/draft/0005-beancount-ledger.md:3048-3051`) and R10 (`v1.md:1592-1596`) allow the split on a row queued as a "possible FX leg" **or** with "destination currency unknown". Every new test that accepts a split starts from `_possible_fx_leg`. The only "currency unknown" row is the refused one at `:2192`. Mutation: in `_decision` (`src/autobook/pipeline/review_parser.py`), refuse any written split on a row whose recorded gate result is "destination currency unknown". All 597 tests of `test_fx_gate.py`, `test_decide.py`, `test_review_file.py` and `test_propose_classify.py` still pass. The behaviour is right today: with a deciding rule to `LOOSE`, a split into `FOOD` and `FEES` exits 0 and is approved, and a part to `M` exits 5. One test that stages that row and saves two expense parts closes the gap. The brief's criterion 5 asked only for "possible FX leg" rows, so this gap comes from the brief.; `tests/test_fx_gate.py:2167`: nothing holds the new sentence 'A "possible FX leg" never becomes one that way' (`0005-beancount-ledger.md:3053-3054`). The candidate in this test is not `fx_offered`, so the row's ground never meets a candidate's ground. Mutation: in `_offer` (`src/autobook/pipeline/review_file.py:366-384`), return `fx_confirmation` when `fx_ground` is set and a candidate is `fx_offered`. That would refuse the split on such a row, yet all 458 tests of `test_fx_gate.py`, `test_decide.py` and `test_review_file.py` pass. Giving this test's candidate `fx_offered=True` would catch it.. Deferred, not addressed here: 8 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-26

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 6 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
