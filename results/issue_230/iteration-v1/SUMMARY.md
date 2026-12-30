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

Issue #230 clarifies when a user may write a split on a row queued by the FX-leg gate and when the saved split can be approved.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines which queued rows accept a split, which offers bar it, and four distinct saved-file outcomes. The proposal's existing rules give each outcome a basis in the staged review. `docs/design/proposals/draft/0005-beancount-ledger.md:1237`, `:1269`, `:1293`, `:1557` |
| C2 Reproduction (red pre-fix) | PASS | Stashing the patch reproduced the documentation defect. The base used “FX-gated row” without a definition and explicitly left the queued-row outcome open in R10 and C342. `docs/design/proposals/draft/0005-beancount-ledger.md:3033`, `docs/design/specs/review-file/v1.md:1582`, `:2547` |
| C3 Change | FAIL | Remove question 50 from the Open questions introduction. It still lists 50 as undecided, so readers get conflicting guidance even though the numbered entry says it was withdrawn and chapter 5 drops it. `docs/design/specs/review-file/v1.md:2836`, `:2902`, `docs/design/architecture/05-building-block-view.md:1830` |
| C4 Verification (red→green) | N/A | A production red→green does not apply to this docs-and-tests change. All six guards passed with and without the patch and failed under targeted regressions. The verifier exited 77 for that scope. `tests/test_fx_gate.py:2908`, `gate-logs/C4-verify.log:10` |
| C5 Causal adequacy | PASS | The definition resolves the ambiguity at its source in §12. Approval still depends on the saved postings and on whether the edit invalidates searches the review showed. `docs/design/proposals/draft/0005-beancount-ledger.md:3045`, `src/autobook/pipeline/review_parser.py:949` |
| T1 Structure | PASS | The policy sits in the ledger proposal, the offer and outcomes sit in the review-file spec, and the guards use the existing FX-gate fixture. `docs/design/proposals/draft/0005-beancount-ledger.md:3045`, `docs/design/specs/review-file/v1.md:1582`, `tests/test_fx_gate.py:2836` |
| T2 Shape | PASS | The patch touches three design documents and one synthetic test file. The threat-model gate found no security-relevant path touched, and a local Gitleaks scan of the diff found no leaks. `tests/test_fx_gate.py:2836`, `gate-logs/T2-threat-model.log:10` |
| T3 Runtime | PASS | All 269 FX-gate tests passed locally. The CLI-backed tests check that an excluded posting leaves staging unchanged, while an unknown-currency edit leaves only its own row pending and preserves the other decision. `tests/test_fx_gate.py:214`, `:2922`, `:2937` |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The gate recorded the expected deferral and runs the substantive audit at publish. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN | Confirm that #317 will re-propose saved split postings when #299 starts recording candidate searches. A split can invalidate the shown search and stay pending, and #317's current scope describes re-proposing a single typed account. `tests/test_fx_gate.py:2957`, `src/autobook/pipeline/decide.py:299` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Record the ruling on #230 and confirm that users may submit a split on a merely queued row while the candidate-only `fx_confirmation` boundary still bars it. The tracker currently asks for rejection and has no comment recording the reversal. `docs/design/specs/review-file/v1.md:1582` |

### Evidence

- The literal search for `question 50` found two hits with the patch stashed and none after restoration. A search for the plural form still finds `Questions 37 to 43 and 50` at `docs/design/specs/review-file/v1.md:2836`. The target has the #128 gate and the restored patch matches the supplied diff.
- The guard rerun used the real parser and ledger dependencies on Python 3.13. The base run loaded the six added cases in memory while the patch was stashed. Denying writable offers failed the expense-split approval case. Skipping the saved-posting gate failed both destination cases. Ignoring changed searches failed the shown-candidate case. Allowing the two barred offers failed both refusal cases. `tests/test_fx_gate.py:2908`, `:2922`, `:2937`, `:2957`, `:2976`
- In proposal 0005, §7 preserves an edit with newly unknown currency, refuses an excluded saved leg, and queues a possible FX leg so the user can correct a guess. §8.2 supplies the candidate-only ground. C342 reflects those outcomes, including the row-line diagnostic for the excluded posting. `docs/design/proposals/draft/0005-beancount-ledger.md:1237`, `:1269`, `:1293`, `:1557`, `docs/design/specs/review-file/v1.md:2547`, `tests/test_fx_gate.py:2934`
- The current `decide` command refuses files with candidate lines before recording. The shown-candidate checks therefore ran at the renderer/parser boundary as planned. Once #299 and #317 land, exercise `propose`, `review-file`, and `decide` with a possible FX leg, leave the candidate at `-`, and save `a` with two expense parts. Check that the edit is kept pending, then that the next `propose` and `review-file` show the saved parts and a second `decide` can approve them. `src/autobook/pipeline/decide.py:708`, `tests/test_fx_gate.py:2957` [#299](https://github.com/Ralphovi/autobook/issues/299) [#317](https://github.com/Ralphovi/autobook/issues/317)
- The brief records searches by affected path and term. I checked the relevant PR file lists and GitHub closed-work results. #225 and #290 touch chapter 5 and the review-file spec, #290 leaves the question open, and #315 changes the candidate rule in proposal 0005. #329 is open and owns the prerequisite FX tests. The base's written-split tests cover a different starting row. The closed-unmerged search returned no PRs and the related closed work did not settle this case. `tests/test_fx_gate.py:1894`, `:2008`, `:2836` [#225](https://github.com/Ralphovi/autobook/pull/225) [#290](https://github.com/Ralphovi/autobook/pull/290) [#315](https://github.com/Ralphovi/autobook/pull/315) [#329](https://github.com/Ralphovi/autobook/pull/329)
- I checked #230 directly. Its issue text still asks to reject the split and its comment list is empty. The eventual contribution can cite the maintainer's ruling there. [#230](https://github.com/Ralphovi/autobook/issues/230)
- I reran `nox -s gate` on a scratch copy of the patched tree using cached wheels. Formatting, lint, types, licences, spelling, and docs passed, including 230 relative links with zero broken. The local suite passed 4,049 tests and reported 118 Paperless failures or setup errors from the sandbox denying loopback sockets. The frozen run completed all 4,167 selected tests and all eight sessions successfully. `tests/test_paperless.py:116`, `gate-logs/C4-ci.log:137`, `gate-logs/C4-ci.log:163`, `gate-logs/C4-ci.log:167`
- Local collection found 4,179 tests. Docker access was unavailable locally. The frozen container log shows collection of the same 4,179 tests from the image built for the changed worktree. `gate-logs/C4-testenv-collect.log:10`, `gate-logs/C4-testenv-collect.log:41`

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 230

I ran the six new guard tests and the brief's mutations in a scratch copy of the target, then drove the new spec text against the real code. The tests hold. Two sentences the patch adds to `v1.md` do not match what `decide` does.

- NEEDS-HUMAN [impl] — `docs/design/specs/review-file/v1.md:1583`: the new "the parser MUST accept such a split there where the row's offer is `full` or `no_chosen_match`" is false for a row that has `match_held`.
  - **Failing case**, run through `propose`, `review-file` and `decide`: a rule with `auto = false` proposes `Assets:Multi` (statements in EUR and GBP), and the ledger holds a hand-written entry `Assets:Checking -10.00 EUR` / `Assets:Multi 8.00 GBP @@ 10.00 EUR`. Staging queues the row as "possible FX leg", with `match_held` = 1, and the parser takes the offer as `no_chosen_match` (the review records none, `review_parser.py:932`).
  - Writing the split 4,00 `Expenses:Food` + 6,00 `Expenses:Fees` with `a` gives **exit 5**: "the entry in the ledger has to be confirmed first" (`src/autobook/pipeline/review_parser.py:960`).
  - The refusal itself is intended and documented (`docs/design/architecture/05-building-block-view.md:1910`). The new MUST has no room for it. `05-building-block-view.md:1830`, which this patch edits, still says the code differs from the specification only in questions 37 to 43 and "two things".
  - Fix in the documents: except such a row in R10 until #299, or list it in chapter 5 as a further interim difference. The sentence in 0005 (`docs/design/proposals/draft/0005-beancount-ledger.md:3052`) says only "may write", so check whether it needs the same clause.

- NEEDS-HUMAN [impl] — `docs/design/specs/review-file/v1.md:851-858`: L1's new third result ("destination currency unknown" from an edit) is sent to the wrong recording rule.
  - L1 still ends "The table's `create` rows say what such a row records". For a row L1 queues, those rows (`v1.md:812`) and question 27 (`v1.md:2719`) say that the match the row holds is **cleared and released**.
  - **Failing case**, run through the commands: a row matched to an existing entry (`match_source` `search`), its review without a `shown`, the account typed over to `Assets:Loose` (no currency in its `open`), and `a`. `decide` exits 0 and leaves the row `pending` with the edit, but `matched_entry` and `match_source = search` are **kept**. The code gives this result the outcome `typed_over`, not `queued` (`src/autobook/pipeline/decide.py:299`, `:450`).
  - The R4 table's Edited `yes` row does not cover it: without a `shown` there is no search that could change (R3).
  - Before the patch L1 did not list this result, so the contradiction is new. Fix: have L1 say that this result records what R3's *A destination typed over* records (the edit kept, a `search` match and its claim kept), and leave the `create` rows to the other two.

- Coverage note, no action required by the brief: C342 also requires exit 5 under `no_create_multi`, and 0005's first bullet covers such rows. The test at `tests/test_fx_gate.py:2975` checks only `no_create` and `fx_confirmation`. With `no_create_multi` added to `_WRITABLE`, all of `test_fx_gate.py`, `test_decide.py` and `test_review_file.py` still pass (457). Criterion 5e does not ask for this case.

## Attempted to refute, could not

- **The tests can fail, and on the production path.** All six pass unmodified.
  - `_WRITABLE` emptied: a, b, c and d fail.
  - `no_create` and `fx_confirmation` added to `_WRITABLE`: both cases of e fail.
  - The gate call skipped: b and c fail. b then exits 0, so its exit 5 is the gate's own.
  - `searches_changed` forced to false: d fails.
  - The `shown` condition removed: a fails.
- **C4-verify "unverifiable"** is warranted: the patch has no hunk under `src/`, and the brief expects this result.
- **The other queued ground.** A row queued only for "destination currency unknown", with a split into two expense accounts, is approved with exit 0, as the 0005 text says. No new test covers it.
- **Question 50.** It is withdrawn in the usual form, nothing under `docs/` refers to it any more, and chapter 5 no longer lists it.

Not checked: whether the ruling is recorded on #230 (the brief's open question 1). I had no tracker access here.

<!-- pdca:leaf-complete -->

### Advisory — security-review

**Attacker-reachable inputs this diff touches: none in code.** The patch changes three documents and `tests/test_fx_gate.py`; nothing under `src/` changes. The documents make one existing behaviour normative for the review file as handed back (threat model, *Where untrusted input enters*, item 5): a split the user writes on a row the FX-leg gate only queued. The guess that queued the row can come from the kNN tier, which counterparty memo text influences.

## Findings

No finding.

## What I checked

The question was whether the newly normative "MUST accept" lets a booking through that the user did not approve, or puts an amount into an account of another currency. I read this from the source:

- **The offer still limits it.** Only `full` and `no_chosen_match` allow a written split (`src/autobook/pipeline/review_parser.py:93`, `:570`). An `out_of_scope` row gets `no_create` or `no_create_multi` before any other offer is considered, and a row that takes `m` only for its candidate gets `fx_confirmation` (`_offer` in `src/autobook/pipeline/review_file.py`). The two cases in the 0005 definition match this.
- **The gate sees every saved part.** `_decision` passes all written parts to `_gate`, which refuses the file for an excluded leg. A part of unknown currency that the review did not show gives no approval. The comparison is by account, currency and result, so a warning shown for one account does not cover another.
- **No create beside a held entry.** `row.match_held` refuses the file before the gate runs, for a written split too.
- **The amounts and accounts stay strict.** Parts are integer cents, must sum exactly, and cannot go to the source account, an Equity account or an account outside the chart (`_written_split`). No float is involved.
- **The unsafe paths are tested, not only the friendly one.** The new tests cover a part into the account the gate named (exit 5, staging unchanged), a part of unknown currency (pending, edit kept), a shown candidate (no approval), and both refused offers.
- **Privacy.** The new fixtures use synthetic names and accounts. No memo, IBAN or credential reaches a new place.

## Limits of this review

- I could not run the new tests: `beancount` is not installed in this sandbox. The frozen gate log shows the whole suite passing, `tests/test_fx_gate.py` included (`gate-logs/C4-ci.log:75`, `:137`), so nothing here rests on an unconfirmed result.
- Not raised, because the threat model already records them and this patch does not widen them: a row with several candidates can be created beside them until #299, and apply does not run the gate yet (#38).

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] T5 Judgment — Confirm that #317 will re-propose saved split postings when #299 starts recording candidate searches. A split can invalidate the shown search and stay pending, and #317's current scope describes re-proposing a single typed account. `tests/test_fx_gate.py:2957`, `src/autobook/pipeline/decide.py:299`
- [ ] Validation — fitness-to-purpose — Record the ruling on #230 and confirm that users may submit a split on a merely queued row while the candidate-only `fx_confirmation` boundary still bars it. The tracker currently asks for rejection and has no comment recording the reversal. `docs/design/specs/review-file/v1.md:1582`
- [ ] `docs/design/specs/review-file/v1.md:1583`: the new "the parser MUST accept such a split there where the row's offer is `full` or `no_chosen_match`" is false for a row that has `match_held`.
- [ ] `docs/design/specs/review-file/v1.md:851-858`: L1's new third result ("destination currency unknown" from an edit) is sent to the wrong recording rule.
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — no behavioral production change to revert (test-only or docs-only patch)
- [ ] **1. Criterion 3 makes a wrong outcome normative: on the row C342 describes, the split is generally not approved.** The brief wants C342's queued variant to end in "accepted: a create of the split the user wrote". That variant has offer `full` *and a candidate line* (`v1.md:2541`, pointing at C107). C107's guess is `Aktiva:Bank:Waehrungskonto`, one of the user's own accounts (`v1.md:2429`).
- [ ] **2. The definition in criterion 1 contradicts itself for a "destination currency unknown" row that has an FX candidate.** The second bullet makes a row FX-gated if it takes `m` only because of a candidate's own ground. The next paragraph says a row queued with "destination currency unknown" "is not one: the user may write a split on it". A row can be both.
- [ ] **3. "A row the gate holds back, so `out_of_scope`" reuses a phrase that already means something wider.** In 0005 §8.2, "holds the row back" means "the gate's verdict on the postings proposed for the row". `v1.md:2699-2704` reads that as including the rows the gate **only queues** as a possible FX leg. Used in §12, the same words would cover the very rows the ruling excludes, and so recreate the ambiguity being fixed.
- [ ] **4. The guard-test fixture is described in a way that can miss the gate.** Criterion 5 asks for "a guess that points at an account in another currency". 0005 §7 queues a guess as a "possible FX leg" only where its `open` **allows the line's currency** and the gate would still exclude it (`0005:1293-1297`). A guess at an account opened only for another currency is discarded by validation instead.
- [ ] **5. C342 cannot be written as specified without a new fixture.** It builds on E7 through C318. E7's ledger "opens the accounts the file shows and no other, each … for EUR" (`v1.md:2285` ff.). It therefore has no foreign-currency account "the gate named" and no asset or liability account whose `open` names no currency. In E7, `KHPV4Y` is also decided by a rule, which the gate would put out of scope rather than queue.
- [ ] **6. The ruling that reverses the issue is not in the tracker record.** The issue title is "Reject user-written splits on FX-gated rows", and its body asks to "reject the split as required by proposal 0005 §12". `notes.json` has `"comments":[]`. The brief cites a "maintainer, 2026-12-26" ruling with no link, so neither Do nor a reviewer can verify the premise of the whole change.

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
- Iteration delta (if iterating): Auto-iterate (round 1): rebuilding for the implementation-level findings — `docs/design/specs/review-file/v1.md:1583`: the new "the parser MUST accept such a split there where the row's offer is `full` or `no_chosen_match`" is false for a row that has `match_held`.; `docs/design/specs/review-file/v1.md:851-858`: L1's new third result ("destination currency unknown" from an edit) is sent to the wrong recording rule.. Deferred, not addressed here: 7 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-26

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 6 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
