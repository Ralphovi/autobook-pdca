# Result — issue 293 / decline-displayed-fx-confirmation

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: The review-file specification refuses a decision that proposal 0005 gives the user. `propose` matched a row to an entry (`match_source` `search`). Later that entry becomes one §7 never matches automatically: it gains a second currency, or its counterpart account becomes one with several. A review written then shows it as a candidate §7 offers (`fx_offered` `true`), so `held_match` is `null`. 0005 says: "The user may instead decline it: `a` on the line is then a create bound to exactly the candidates shown" (`0005:1309-1313`). But rule G3 (`v1.md:1000-1013`) reads this `a` as a create over a match the review did not show, and exits 5 for the whole file, unrelated decisions included. `v1.md:2970-2985` (*Left open*) records the conflict as open and calls settling it a follow-up. This is that follow-up.
- Success criterion: `v1.md` follows 0005 §7 here, in one rule that every passage and case agrees with:
  1. **G3 has one exception.** It does not refuse the create where the review record itself shows the row's recorded match as a §7 offer: at least one line of kind `m` holds the identity of the row's `matched_entry` in its `entries`, and every line that does has `fx_offered` `true`. The review record and the row's state in staging decide this; nothing is read from the file. The rule says explicitly that it holds also where such a line stands for several identical entries, and where several lines hold the identity, all offered. Where one of them is not offered, G3 still refuses.
  2. **The outcome is the table's ordinary one:** `approved`, a create bound to every candidate shown (R3), the `search` match cleared and its claim released. It is the same for a `pending` and an `approved` row. L1 still applies, and so does §7's bar on a possible FX leg: `a` with the account unchanged on such a row still aborts (C107), and a no-create offer still takes no `a` (R6). R1's and R3's rule for a typed-over account is unchanged too.
     - **An older review.** The review shows the offer; the user then undoes the edit, takes a new review and confirms the match; the older review is saved with `a`. That is **accepted**: a later `a` replaces an earlier decision, as in C126. It books nothing twice, because the create is bound to the fingerprints the older review showed, so `apply` queues it where the ledger no longer has them (`0005:1887`). G3 says so, and why C168 differs: there no line said that §7 only offers the match.
  3. **G3 is otherwise unchanged:** C127, C129, C168 and C225 keep their outcomes, word for word. In particular, a hand-written entry the user **edited** has a new identity, so no line shows the recorded one, and `a` exits 5 until a `propose` has searched again, although the edited entry's line may have `fx_offered` `true`.
  4. **The row is still written `?`,** never pre-marked `a`. R4, *A `search` match not shown as the proposal* (`v1.md:1130` on), gives the reason per status for this ground: on a `pending` or `approved` row an `a` would now create a booking the user did not ask for; on an `applied` row it still exits 5, because a create is another decision than the one the row was applied with (C150), and that sentence stays. Saved unchanged, the row keeps its match and claim, as today.
  5. **New cases**, each with setup, file and outcome. In every one the row proposes a named expense account that passes the FX-leg gate, so that `a` needs no edit:
     - **C230**: a row whose `search` match is an entry Autobook created from another account's line, edited so that it gains a second currency and keeps its `autobook-id`. What the review shows and records: the offer, `fx_offered`, `held_match` `null`, `?`, and the entry in `shown.exact` **and** in `shown.transfer`, since §7's transfer screen finds it too (`v1.md:569`, C10). Saved with `a`: accepted, the approved create with that `shown`, the match cleared, the claim released, **and another row's decision in the same file recorded**; the same from an `approved` row; saved as written, from both statuses; with `m` on the line: a chosen match.
     - **C231**: a hand-written entry left as it is, whose counterpart is another source account of the user's with one currency; the user then adds a second currency to that source in the configuration, and no `propose` runs. The gate would now hold back the entry's postings (`0005:1212-1220`), and the ledger still loads. `a`: accepted.
     - **C232**: the hand-written entry itself edited to gain a second currency: `a` exits 5 (G3).
     - **C233**: several entries with the recorded identity, by a copied `autobook-id`: identical ones on one line with `fx_offered` `true`: `a` accepted, all of them in `shown`; two that differ, both moving two currencies, on two lines: accepted; two that differ, one of them moving one currency only (`fx_offered` `false`): exit 5 (G3).
     - **C234**: the older review of criterion 2.
  6. **Every passage that says otherwise is changed:** R1 (`v1.md:382-392`, "G3 refuses that create … whether it should is open"); R3, *The match §7 offers* (`v1.md:587-597`, "Only under the offer `fx_confirmation` does it decide anything", which `held_match` already contradicts); G3's text and its pointer to *Left open*; open question 12, where it says that an `a` "refuses the whole file"; the *Left open* bullet, which goes; the case lists of the table's cells for `create`, for `keep` and `omitted` (`v1.md:809`, `:810`) and for `match` (`:817`); and the case ranges in *Conformance*.
     - **The code lags, and the text says so.** `src/autobook/pipeline/decide.py:266-268` has G3 without the exception. `decide` refuses every file with a decision on a candidate line today (`:638-646`), so nobody meets it. *Open questions*, under what the code does today, gets one entry that names #299, and `build-notes.md` hands the lines over to #299.
  7. `nox -s gate` passes, and every relative link and link reference in the changed text resolves.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: What `a` does on a row whose recorded `search` match the review shows as a §7 offer. / out of scope: a match hidden for another reason (an identical copy, an edit, a deletion: C127, C225); `chosen` matches; what `m` does there (accepted already); when `review-file` or `propose` find that an entry moves two currencies; the FX-leg gate (#128); code (`decide` refuses every file with a decision on a candidate line today; #299 builds this rule); any edit to proposal 0005, which already says it.

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: likely-fix
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): unverifiable — patch ships no test (changed: docs/design/specs/review-file/v1.md)
- C4 test environment imports every test module (pytest --collect-only): pass — the patch changes no dependency, test module or testenv/ file — nothing to check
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

Review issue #293’s specification change allowing an explicit `a` to decline a displayed §7 FX offer for the row’s recorded search match.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | Proposal 0005 gives the user a way to decline a visible FX candidate and approve a create over the shown set, so that one row can be decided without refusing the rest of the file (`docs/design/proposals/draft/0005-beancount-ledger.md:1298`, `docs/design/proposals/draft/0005-beancount-ledger.md:1309`). |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, the specification check exited 1 on the open conflict and the base had zero C230–C236 cases. Restoring the patch made the check pass with all seven cases (`docs/design/specs/review-file/v1.md:1051`, `docs/design/specs/review-file/v1.md:2692`). |
| C3 Change | PASS | The amendment stays within review-file decision rules. C127, C129, C168 and C225 are byte-identical to the base, and the change to the booking workflow is tracked in #299 (`docs/design/specs/review-file/v1.md:1035`, `docs/design/specs/review-file/v1.md:3188`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Decide whether specification evidence is sufficient for sign-off. The local text check went red→green, spelling and docs passed, and the frozen suite passed. The bundle verifier exited 77 and the review-to-apply behavior still depends on #299 and #46 (`gate-logs/C4-ci.log:137`, `gate-logs/C4-verify.log:10`, `docs/design/specs/review-file/v1.md:3188`). |
| C5 Causal adequacy | PASS | The exception resolves the rule conflict at the decision boundary. A candidate of a different identity cannot authorize clearing an unseen match, and G4 still refuses a lost one (`docs/design/specs/review-file/v1.md:1054`, `docs/design/specs/review-file/v1.md:1071`, `docs/design/specs/review-file/v1.md:2697`). |
| T1 Structure | PASS | G3 defines the exception and uses the existing decision table, so either eligible starting status has the same approval and claim outcome (`docs/design/specs/review-file/v1.md:841`, `docs/design/specs/review-file/v1.md:1051`). |
| T2 Shape | PASS | The saved review record supplies the identity and offer flag, so the file cannot manufacture eligibility. The threat-model gate found no security-relevant path touched (`docs/design/specs/review-file/v1.md:601`, `docs/design/specs/review-file/v1.md:1054`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | This is a specification amendment. The executable command still refuses candidate-line decisions (`src/autobook/pipeline/decide.py:710`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check and the substantive audit runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Add a positive case with the recorded identity FX-offered and a different identity on a plain EUR candidate line. C233’s mixed case shares the recorded identity, so the suite would miss an implementation that wrongly refuses a valid decline whenever any candidate on the row is unoffered (`docs/design/specs/review-file/v1.md:1054`, `docs/design/specs/review-file/v1.md:2692`, `docs/design/specs/review-file/v1.md:2695`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm that an explicit decline should release the match and let the file proceed, and that saving an older current review may replace a later confirmation. In C234, apply must queue after the fingerprint changes. In C236, the entry is unchanged and the version gate must refuse the old review before any decision is recorded (`docs/design/specs/review-file/v1.md:1063`, `docs/design/specs/review-file/v1.md:1080`, `docs/design/specs/review-file/v1.md:2698`). |

## Evidence

- The local `nox -s typos docs` run passed, including six docs-check tests and 232 relative links. I also resolved the changed link references and checked their local heading anchors. The full local `nox -s gate` hit PyPI DNS failures during dependency installation. Two focused parser tests passed with the installed pytest, and the broader test run hit a missing Beancount dependency. The frozen gate records 4,179 passing tests, 15 deselected, and all eight sessions successful. Its test-environment gate took the unchanged-input path, with no collection run (`gate-logs/C4-ci.log:137`, `gate-logs/C4-ci.log:167`, `gate-logs/C4-testenv-collect.log:10`).
- The prior-art check covered the affected file path. Merged PR #291 records the exact conflict as open. The closed-unmerged search returned no matches. The path also appears in open PRs #335 and #331. Their changes address lost matches and typed-over FX splits, respectively. Neither supplies the displayed-offer exception, and G3 explicitly preserves both rules (`docs/design/specs/review-file/v1.md:1071`). [PR #291](https://github.com/Ralphovi/autobook/pull/291), [PR #335](https://github.com/Ralphovi/autobook/pull/335), [PR #331](https://github.com/Ralphovi/autobook/pull/331).
- For the missing T5 case, extend C230 by adding a hand-written EUR-only expense entry after `propose`, dated 2026-10-12 with the same −200,00 EUR movement in Girokonto. Leave its `autobook-id` absent. The review should show that entry with `fx_offered` false and G with `fx_offered` true. Save `a` on Q7M2XB. Expect the approved create to bind both candidates in `shown.exact` and G in `shown.transfer`, with the search match cleared and its claim released. Comparing the predicates on these records gives acceptance under G3 and refusal under the all-candidate check (`docs/design/specs/review-file/v1.md:1054`, `docs/design/specs/review-file/v1.md:2692`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 293, iteration 2

**Result: one claim refuted.** G3's reason why an older review books nothing twice misses a third cause of a §7 offer, a changed `open` directive. The exception rule itself and C230 to C236 held up.

## Findings

- NEEDS-HUMAN [impl] — `docs/design/specs/review-file/v1.md:1080-1092`: "nothing is booked twice" is argued for two causes of an offer: an edit of the entry (the fingerprint changes) and the source configuration (version gate, exit 3). A third cause has neither protection: the `open` directive of an account that is **not** an imported source.
  - **Failing case.**
    1. `Q7M2XB` is matched (`search`) to a hand-written H, `-200,00 EUR` Girokonto and `200,00 EUR` `Aktiva:Bank:Sparbuch`. Sparbuch is not a source, and its `open` names EUR only.
    2. The user changes that `open` to `EUR, GBP`, or to no currency. The ledger still loads. Review A shows H with `fx_offered` `true`.
    3. The user undoes the `open` change, confirms H from a new review B, then saves A with `a`.
    4. G3's exception accepts it, and the confirm becomes a create.
    5. H kept its fingerprint, so the candidate set at `apply` equals the one shown (0005 §10.3 step 3). `open` directives are in the ledger and are not listed in the version tuple (`docs/design/proposals/draft/0005-beancount-ledger.md:1645-1649`), so the version gate passes too. The line is booked beside H.
  - **Evidence that the gate holds such an entry.** `src/autobook/pipeline/fx_gate.py:110` returns "destination currency unknown" for it. `src/autobook/pipeline/disposition.py:311-319` counts any held leg as holding the candidate back. `tests/test_fx_gate.py:1791`, parameter `unknown`, pins that the row then gets no automatic match. I ran `held_legs` on these postings: no leg with `open` EUR, one held leg with `EUR, GBP` and with no currency.
  - **Fix.** Name this cause in the paragraph, say that neither the fingerprint nor the version gate covers it, and limit "nothing is booked twice" to the causes that are covered. Add a case for it (C237 to C239 are reserved). Open question 57 (`v1.md:3188-3194`) has the same gap: it ties the double booking only to the missing version gate, so building #46 would not close it.

- NEEDS-HUMAN [human] — `docs/design/specs/review-file/v1.md:1080-1092`, C234 (`v1.md:2696`): the brief's open question 2, whether an older review may replace a later confirm, was put to sign-off on a premise the code contradicts. The brief says an `open` that adds a currency "only queues", so it does not hold the postings back. As built, it does withhold the match (finding above). Please decide between two options: accept the remaining double booking, which needs the user to type `a` on an old review after confirming in a newer one, or make G3 refuse the `a` where the row was decided after that review. If "destination currency unknown" is not meant to count as "hold back" for a candidate, then the code and its test are wrong and 0005 §7 should say so.

- NEEDS-HUMAN [human] — `gate-logs/C4-verify.log`: there is no executable red→green proof. The gate exited 77 because the patch ships no test, as the brief expected. C4-ci passing shows only that existing tests, spelling and links are intact. It does not show that C230 to C236 are right, because `decide` refuses every file with a candidate line today (`src/autobook/pipeline/decide.py:710-719`). The cases stay unproven until #299, and C236 until #46.

## Attempted, could not refute

- **Red on the base, by reading:** the base has no `C230` and still has the *Left open* bullet. Both are changed in the patched file.
- **Missing first condition of the exception** (last round's finding): C235 now isolates it. G's `autobook-id` still resolves, so G4 does not apply, and the variant with J fails an implementation that only checks "some line is offered" or "all lines holding the identity are offered".
- **C231 against the version gate** (last round's finding): the accepted trial is now in the setup, so the review carries the validated tuple. C236 covers the undone configuration change.
- **C230's `shown.transfer`:** 0005 §7's screen finds entries Autobook created from another account's line, with the same sign and in the window. G qualifies. H and J are hand-written, so listing them only in `shown.exact` is right.
- **C233's three variants:** each agrees with R2, with the two conditions of the exception and with `_held_match` in `src/autobook/pipeline/review_file.py`.
- **Code-lag note, open question 57:** as built, G3 has no exception and candidate-line files are refused before it is reached. Both statements are accurate.
- **References:** no undefined link references and no duplicate case IDs in `v1.md`. C127, C129, C168 and C225 are not touched by the diff.

Not run here: `tests/test_fx_gate.py`, because `beancount` is not installed in this sandbox. The frozen C4-ci log shows the full suite passing. This is not counted against the patch.

<!-- pdca:leaf-complete -->

### Advisory — security-review

Attacker-reachable inputs this diff touches: **the review file as handed back** (threat model, *Where untrusted input enters*, item 5: the user's `a`, and which review the header names) and **ledger edits by other writers** (item 4: an entry edited or copied with its `autobook-id`). The patch changes the specification only; no code runs differently today.

## Findings

- NEEDS-HUMAN [human] — **Low** (the outcome, a line booked twice, is on the High scale; rated down because the user must save the `a` themselves on a review that shows the entry, and neither the exception nor the writer is built). `docs/design/specs/review-file/v1.md:3186-3194`, with the rule at `:1086-1092`: G3's exception is safe for an offer that came from the *configuration* only once the version gate (#46) exists, but nothing orders #299, which builds the exception, after #46.
  - **Input and who controls it:** an older saved review file, handed back by the user or the driver.
  - **What shows it:** C236 (`v1.md:2698`) run without the version gate. GBP is added to the statement currencies of `Aktiva:Bank:Tagesgeld`, and a review is written that offers H. GBP is taken out again, and H is confirmed from a new review. Then the older review is saved with `a`. H's fingerprint never changed, so the candidate set at apply equals the one shown, and the create is booked beside H. Without the exception, G3 refuses the same file with exit 5.
  - **Already in the text:** question 57 states this consequence plainly, so the specification hides nothing. What is left is a sequencing decision: have #299 wait for #46, or have it refuse the exception while a review's `version_tuple` is `NULL`. It belongs on #299 and needs no rebuild of this patch.

No other finding.

## What I checked

- **Can file text trigger the exception?** No. Both conditions read the review record and the row's staged `matched_entry` (G3 at `v1.md:1051-1069`, and R3 at `:601-622`), never the file. An echoed memo or an edited read-only column cannot set `fx_offered`.
- **Can the exception clear a match the user was not shown?** No. It needs at least one line of kind `m` holding the recorded identity, and every such line offered. C235 now tests the first condition alone: G is moved out of the window but still resolves, so G4 does not apply. It also covers a different offered entry, J. C233 tests a copy that is not offered.
- **Double booking through an undone edit (C234).** The create is bound to pairs of identity and review fingerprint. The fingerprint covers date, flag, payee, narration, tags, links and postings (proposal 0005 §18.1, `0005-beancount-ledger.md:3575-3583`), so undoing an edit that added postings changes the set, and apply queues the row. The argument holds, and the patch now limits it to edits of the entry.
- **Double booking through an undone configuration change (C231, C236).** Statement currencies are in the version tuple (0005 §9.3), and `decide` and `apply` refuse a review whose tuple is no longer the validated one (0005 §10.3). R8 has the gate treat a review with a `NULL` tuple as stale (`v1.md:1585-1589`), so reviews written before #46 cannot pass once it exists.
- **Unapproved booking from a file saved unchanged.** The row line stays `?` and is decoded `keep`. R4 now gives the right reason: a pre-marked `a` would create a booking the user did not ask for.
- **Other refusals.** G4 (a lost match), L1, the abort on a possible FX leg, and R6's no-create offers are all stated as unaffected.
- **Privacy and test data.** The new cases use invented accounts, amounts and IDs, with no memo, IBAN or credential.
- **Tests.** The patch ships none, as the brief expects, and `C4-verify` is unverifiable for that reason (`gate-logs/C4-verify.log`). The unfriendly paths are specified as cases C232, C233, C235 and C236 for #299 to implement. I ran no reproducer, because the rule has no code yet; everything above is from reading the texts.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C4 Verification (red→green) — Decide whether specification evidence is sufficient for sign-off. The local text check went red→green, spelling and docs passed, and the frozen suite passed. The bundle verifier exited 77 and the review-to-apply behavior still depends on #299 and #46 (`gate-logs/C4-ci.log:137`, `gate-logs/C4-verify.log:10`, `docs/design/specs/review-file/v1.md:3188`).
- [ ] T5 Judgment — Add a positive case with the recorded identity FX-offered and a different identity on a plain EUR candidate line. C233’s mixed case shares the recorded identity, so the suite would miss an implementation that wrongly refuses a valid decline whenever any candidate on the row is unoffered (`docs/design/specs/review-file/v1.md:1054`, `docs/design/specs/review-file/v1.md:2692`, `docs/design/specs/review-file/v1.md:2695`).
- [ ] Validation — fitness-to-purpose — Confirm that an explicit decline should release the match and let the file proceed, and that saving an older current review may replace a later confirmation. In C234, apply must queue after the fingerprint changes. In C236, the entry is unchanged and the version gate must refuse the old review before any decision is recorded (`docs/design/specs/review-file/v1.md:1063`, `docs/design/specs/review-file/v1.md:1080`, `docs/design/specs/review-file/v1.md:2698`).
- [ ] `docs/design/specs/review-file/v1.md:1080-1092`: "nothing is booked twice" is argued for two causes of an offer: an edit of the entry (the fingerprint changes) and the source configuration (version gate, exit 3). A third cause has neither protection: the `open` directive of an account that is **not** an imported source.
- [ ] `docs/design/specs/review-file/v1.md:1080-1092`, C234 (`v1.md:2696`): the brief's open question 2, whether an older review may replace a later confirm, was put to sign-off on a premise the code contradicts. The brief says an `open` that adds a currency "only queues", so it does not hold the postings back. As built, it does withhold the match (finding above). Please decide between two options: accept the remaining double booking, which needs the user to type `a` on an old review after confirming in a newer one, or make G3 refuse the `a` where the row was decided after that review. If "destination currency unknown" is not meant to count as "hold back" for a candidate, then the code and its test are wrong and 0005 §7 should say so.
- [ ] `gate-logs/C4-verify.log`: there is no executable red→green proof. The gate exited 77 because the patch ships no test, as the brief expected. C4-ci passing shows only that existing tests, spelling and links are intact. It does not show that C230 to C236 are right, because `decide` refuses every file with a candidate line today (`src/autobook/pipeline/decide.py:710-719`). The cases stay unproven until #299, and C236 until #46.
- [ ] **Low** (the outcome, a line booked twice, is on the High scale; rated down because the user must save the `a` themselves on a review that shows the entry, and neither the exception nor the writer is built). `docs/design/specs/review-file/v1.md:3186-3194`, with the rule at `:1086-1092`: G3's exception is safe for an offer that came from the *configuration* only once the version gate (#46) exists, but nothing orders #299, which builds the exception, after #46.
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/specs/review-file/v1.md)
- [ ] **Criterion 4 gives a reason that is false for `applied` rows.** It has R4, *A `search` match not shown as the proposal*, say that an `a` "would now create a booking the user did not ask for". That passage covers `pending`, `approved` **or `applied`** rows (`v1.md:1130-1137`). On an `applied` row, `a` as a create still exits 5 through the decide table, not G3 (`v1.md:836`, C150, C152), with or without the new exception. The brief should limit the new reason to `pending` and `approved` rows and keep the `applied` reason for this ground too. Otherwise Do is told to write a contradiction into R4.
- [ ] **Two branches of the new rule have no case.** Criterion 1 fixes the outcome where an offered line "stands for several identical entries", and "every line that does" fixes it where several lines hold the recorded identity. Criterion 5 (a) to (c) covers neither. Both are reachable: C127 is the identical-copy situation and C226 the copied-`autobook-id` one, each with `fx_offered` `false`. An implementation conforms when its tests cover every case (`v1.md:1854-1855`), so #299 could get either branch wrong and still conform. The mixed situation (one line with the identity offered, another not), where G3 must still refuse, has no case either. Add cases, or say why none is needed. The brief reserves only C230 to C232, so check that the ID range is wide enough.
- [ ] **The rule does not say what a stale review does to a later confirm.** Criterion 1 decides from "the review record itself" plus the row's state in staging. Suppose review F shows the entry as offered. The user then undoes the edit, takes a new review and confirms the match with `a`, so the row is `approved` with a `search` match of the same identity. Saving F with `a` now passes the exception and clears that confirm; today G3 refuses it. C168 (`v1.md:2460`) refuses a comparable older review over a later confirm. The table does let a later `a` replace other decisions (C122, C126), so accepting may be right, but it is a behaviour change the brief neither names nor covers. State the intended outcome.
- [ ] **Case (b) is under-specified and can yield a different outcome than "accepted".** It changes the `open` of the entry's counterpart so that the gate would hold the entry's postings, but never says what destination is proposed for the row itself. If the row proposes that same account, the gate also applies to the row's own postings. The row is then a no-create row, where `a` aborts (R6), or a queued one under `full`, where `a` with the account unchanged can abort (C107, `v1.md:2429`). The case must name a different proposed destination that passes the gate. It should also say which `open` it means: with none of the currencies the line's, the gate holds the row back, while "several including the line's" only queues it (`0005:1227-1236`).
- [ ] **Case (a) does not mention the second screen.** The entry is one Autobook created from another account's line, with a posting in this account in the line's currency and of the same sign. §7's amount-independent transfer screen therefore finds it too (`0005:1376-1403`), and an entry two screens found is recorded in both members of `shown` (`v1.md:569`, C10). "The approved create with its `shown` set" should require the entry in `shown.transfer` as well as `shown.exact`. C106, which the brief tells Do to mirror, uses a hand-written entry and lists only `shown.exact`, so copying its form would give a wrong expected record.
- [ ] **Criterion 6 misses the case lists of other table cells.** It names only the `create` cell. Criterion 5 also asks for "saved as written" from a `pending` and an `approved` row, and for `m` as a chosen match. Those outcomes belong to the two `keep`/`omitted` cells and the `match` cell (`v1.md:809-810` and the `pending`, `approved`, `skipped`, `rejected` / `match` row), whose lists already carry the sibling cases C127 and C225, and C223 and C224. As the brief claims to list every passage, Do can meet it literally and leave those lists incomplete.
- [ ] **The patch creates a spec/code divergence that nothing records.** The brief says code is out of scope because `decide` refuses files with candidate lines. But `src/autobook/pipeline/decide.py:266-268` already implements G3 without the exception ("a create over a match the review did not show as proposed"), and `docs/design/architecture/05-building-block-view.md` says that where the code differs from the specification, its *Open questions* say so. Removing the *Left open* bullet removes the only text on this point. The blanket refusal (`decide.py:636-648`) hides the difference today, so this is not a live bug. The brief should still have Do record that the code lags until #299, or name `decide.py:266-268` in the hand-over to #299.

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
- Iteration delta (if iterating): Auto-iterate (round 2): rebuilding for the implementation-level findings — C4 Verification (red→green) — Decide whether specification evidence is sufficient for sign-off. The local text check went red→green, spelling and docs passed, and the frozen suite passed. The bundle verifier exited 77 and the review-to-apply behavior still depends on #299 and #46 (`gate-logs/C4-ci.log:137`, `gate-logs/C4-verify.log:10`, `docs/design/specs/review-file/v1.md:3188`).; T5 Judgment — Add a positive case with the recorded identity FX-offered and a different identity on a plain EUR candidate line. C233’s mixed case shares the recorded identity, so the suite would miss an implementation that wrongly refuses a valid decline whenever any candidate on the row is unoffered (`docs/design/specs/review-file/v1.md:1054`, `docs/design/specs/review-file/v1.md:2692`, `docs/design/specs/review-file/v1.md:2695`).; `docs/design/specs/review-file/v1.md:1080-1092`: "nothing is booked twice" is argued for two causes of an offer: an edit of the entry (the fingerprint changes) and the source configuration (version gate, exit 3). A third cause has neither protection: the `open` directive of an account that is **not** an imported source.. Deferred, not addressed here: 10 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-26

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 7 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
