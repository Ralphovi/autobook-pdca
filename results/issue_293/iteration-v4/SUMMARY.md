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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): unverifiable — patch ships no test (changed: docs/design/architecture/05-building-block-view.md docs/design/specs/review-file/v1.md)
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

Review of issue #293, which specifies when a saved review can decline a recorded search match that was shown as an FX offer and approve a new booking.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | Proposal 0005 gives the user a meaningful way to decline a coincidental FX candidate, while base G3 refused the whole file and discarded its other decisions. `docs/design/proposals/draft/0005-beancount-ledger.md:1309`, `docs/design/specs/review-file/v1.md:1038` |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, the specification probe exited 1, found the explicit deferral and found zero C230–C239 case rows. `docs/design/specs/review-file/v1.md:3157` at target HEAD |
| C3 Change | PASS | The patch stays within the draft review contract and its architecture pointer. C127, C129, C168 and C225 are byte-identical to base, and the decision table keeps its existing inputs and outcomes. `docs/design/specs/review-file/v1.md:839`, `docs/design/architecture/05-building-block-view.md:1830` |
| C4 Verification (red→green) | NEEDS-HUMAN | Decide whether specification evidence suffices for sign-off. The stashed text probe went 1→0, spelling and docs passed locally, and frozen CI ran 4,179 tests. The bundle verifier exited 77 because the patch ships no test, and executable evidence for the new path depends on #299 and #46. `gate-logs/C4-ci.log:137`, `gate-logs/C4-verify.log:10`, `docs/design/specs/review-file/v1.md:3233` |
| C5 Causal adequacy | NEEDS-HUMAN | Confirm that showing the recorded identity as an FX offer gives the user enough information to release its claim without a fresh search. This restores §7's decline decision while a still-hidden identity continues to protect against clearing an unseen match. `docs/design/specs/review-file/v1.md:1054`, `docs/design/specs/review-file/v1.md:2720` |
| T1 Structure | PASS | The exception sits with the file-level rule it overrides, and G4 still independently refuses a create if the identity has vanished. `docs/design/specs/review-file/v1.md:1079`, `docs/design/specs/review-file/v1.md:1135` |
| T2 Shape | PASS | The decision continues to use the stored identity and FX flag, preserving the trust boundary for editable review text. The threat-model gate found no security-relevant path touched. `docs/design/specs/review-file/v1.md:1065`, `gate-logs/T2-threat-model.log:10` |
| T3 Runtime | N/A | The patch changes documentation only. Runtime support is tracked by #299 and #46. `docs/design/specs/review-file/v1.md:3233` |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check, and publish reruns the substantive contribution audit. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN [impl] | Make the required marks for the `full` offer unambiguous. R1 says the FX decline takes `a` alone, then says “The create takes exactly one `u`.” Qualify the latter sentence as the automatic-trade case so readers have one rule for C239. `docs/design/specs/review-file/v1.md:392`, `docs/design/specs/review-file/v1.md:404`, `docs/design/specs/review-file/v1.md:2724` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether an older review should be allowed to replace a later confirmation when restoring an unimported account’s currency list leaves the entry’s fingerprint and version tuple intact. In C238, apply can create a second booking beside the one the user just confirmed. `docs/design/specs/review-file/v1.md:2723`, `docs/design/specs/review-file/v1.md:3214` |

- Restoring the patch removed the legacy deferral and added all ten case rows. The target matched the supplied patch, and `git diff --check` passed. The capability-probe check found no probe or fallback added.
- The local full gate reached all eight sessions. Its dependency installs could not resolve Ruff, mypy, pytest or hatchling. Spelling and docs ran successfully, including six docs-check tests and 232 relative links with zero broken. Frozen CI records successful formatting, lint, types, tests, licences, spelling and docs. The frozen test-environment gate took its no-change path because no dependency, test module or testenv file changed. `gate-logs/C4-ci.log:167`, `gate-logs/C4-testenv-collect.log:10`
- The prior-art search used both affected file paths and checked merged, closed-unmerged and open PRs. Merged #291 explicitly left this FX decline unresolved. No closed-unmerged PR was returned. Open drafts #335 and #331 overlap the affected docs and cover lost matches and user-written splits, respectively. [PR #291](https://github.com/Ralphovi/autobook/pull/291), [PR #335](https://github.com/Ralphovi/autobook/pull/335), [PR #331](https://github.com/Ralphovi/autobook/pull/331)

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 293, decline-displayed-fx-confirmation

**Result: attempted to refute the fix; could not.** I found no builder-fixable defect. Two points need a human decision. Two further notes are not blocking.

Paths are on `$PDCA_TARGET`; `v1.md` is `docs/design/specs/review-file/v1.md`, `0005` is `docs/design/proposals/draft/0005-beancount-ledger.md`.

## For the human

- NEEDS-HUMAN [human] — **v1 knowingly accepts a possible double booking** (`v1.md:1104-1112`, C238 at `v1.md:2723`, question 57 at `v1.md:3214-3229`). Failing sequence: the `open` directive of an unimported account is widened to EUR and GBP, a review is written, the directive is changed back, the match on H is confirmed from a new review, and the older review is then saved with `a`. The create replaces the confirm. H's fingerprint and the version tuple are unchanged, so apply's shown-set check (`docs/design/specs/apply-in/v1.md`, W31) passes and the create is booked beside H. The text states this correctly, and the user does type the `a`. But "Double-booking" is a rubric class, and the brief's open question 2 argued only that an older review "books nothing twice". Decide whether to accept it, or to require one of the two checks question 57 describes.
- NEEDS-HUMAN [human] — **No executable proof exists for this rule.** `gate-logs/C4-verify.log` ends with exit 77 ("patch ships no test"), as the brief expects. The green `C4-ci` row shows that formatting, links, spelling and the existing tests pass. It does not show that the new rule is right. As built, `src/autobook/pipeline/decide.py:303-305` still refuses the `a`, and `decide.py:713` refuses any file with a candidate line before that. The behaviour rests on reading until #299 (and #46 for C236).

## What I attacked

- **Red to green, text only: reproduced.** On the base, `grep -c C230` gives 0 and the *Left open* bullet is present once. On the target it gives 25 and the bullet is gone. The rows of C127, C129, C168 and C225 are byte-identical to the base. I re-ran `docs_links.py` (0 broken) and `typos` on both changed files (clean). `v1.md` has no undefined link reference and no duplicate case ID. I did not re-run the full `nox -s gate`; for that I rely on `gate-logs/C4-ci.log`.
- **The rule's two conditions (`v1.md:1054-1070`).** I looked for a wrong implementation that would still pass the cases, and each one I tried is caught:
  - "all offered" read as true when no line holds the identity: C235;
  - any unoffered line blocks the exception: C237;
  - lines of kind `e` counted: C233, fourth copy;
  - exception limited to the offer `fx_confirmation`: C239;
  - `fx_offered` taken from the live ledger instead of the record: C234, C238.
- **The case setups against 0005 and the code.**
  - C231 and C238: the held results follow from `0005:1212-1231` and `src/autobook/pipeline/fx_gate.py:94-110`.
  - C239: the offer `full` follows from the trade-evidence rule (`0005:3598-3618`).
  - C230: G is in `shown.transfer` because only a validated claim hides an entry there (`0005:1380-1392`).
  - C236: exit 3 follows from `0005:1647-1650`.
- **The causes of an undone offer (`v1.md:1096-1112`).** I looked for a fourth cause beside the entry, the configuration and an unimported account's `open` directive. I found none that can be undone.
- **Question 58 (`v1.md:3233-3239`).** "`decide` refuses every file that holds a candidate line" is accurate: `review_parser.py:985` fills `candidate_lines` from every shown candidate, not only marked ones.

## Not blocking

- `v1.md:1079-1082` says "L1 still applies" under the exception, but no new case combines the two. Example: a trade line whose `search` match has gained a second currency, saved with `a` after its clearing account was closed. The table cell at `v1.md:844` does settle it (`pending`, no approval, match cleared), so this is thin coverage, not an ambiguity. It could go into #299's tests.
- `v1.md:3219-3222` says that a doubled entry Autobook created "is not reported that way", and stops there. Under `0005:2154-2156` a balance difference that unevidenced postings do not explain still fails the closing assertion, so such a duplicate is not silent. One more clause would keep question 57 from sounding worse than it is.

<!-- pdca:leaf-complete -->

### Advisory — security-review

Attacker-reachable inputs this diff touches: **the review file as handed back** (threat model, input 5) and **saves by the ledger's other writers** (input 4, here the user's own edits to an entry, an `open` or the configuration). The patch changes the specification only, so each finding is about the design. No memo text, OFX field, model output or paperless data reaches the new rule. It reads the review record and staging, never the file.

## Findings

- NEEDS-HUMAN [impl] — **High** (outcome: a line booked twice). `docs/design/specs/review-file/v1.md:1071-1073`, with R12's list at `:1894` and case C231 at `:2716`. **The file never tells the user that `a` on this row creates a second booking.**
  - **Input, and who controls it:** the row mark, typed by the user. No attacker is needed.
  - **What goes wrong:** G3's exception rests on "the review has shown the user the match the create gives up, on a line its record marks as one §7 only offers". That mark, `fx_offered`, is only in staging. On an ordinary matched row with one candidate, `a` **confirms** the match and books nothing (E6, `b8d1c4`). On this row the same `a` **creates** a booking beside the entry. The visible difference is `?` instead of the pre-marked `a`. Until now G3 stopped a mistaken `a` with exit 5; the exception removes that stop. `apply` does not catch it either, because the create is bound to exactly the entry shown.
  - **Why the existing warning does not help:** the code writes "already in the ledger: typing an account and marking it a would book it twice" above a matched row (`src/autobook/pipeline/review_file.py:95-97`). That comment is interim until #299 shows the candidate line (`review_file.py:527`; `docs/design/architecture/05-building-block-view.md:1832-1833`), and R12 does not list it. #299 also builds this exception, so the warning can go in the same change that makes the `a` legal.
  - **Input that shows it:** C231. H is unchanged, and adding GBP to the configuration turns the row from `a` to `?`. The file shows `Q7M2XB ? … -200,00 EUR Ausgaben:Sonstiges` above `Q7M2XB.m… - … -200,00 EUR Aktiva:Bank:Tagesgeld`. There are no posting lines, and C231 expects no comment. A user who types `a` to accept the match again, as in earlier reviews, gets a second −200,00 EUR booking. A configuration change can do this to many rows at once.
  - **Fix:** have R12 require an annotation above a row whose recorded `search` match is shown only as a §7 offer. It should say that `m` on the line below confirms the entry and `a` books the line again. Expect it in C230, C231 and C238, and correct the sentence at `:1071`.

- NEEDS-HUMAN [human] — **High** outcome (a line booked twice), unlikely in practice. `docs/design/specs/review-file/v1.md:1104-1112`, C238 at `:2723`, question 57 at `:3214`. **An older review can turn a confirmed match into a second booking, and nothing refuses it.**
  - **Input, and who controls it:** an older review file, saved again by the user or handed back by the driver (`apply --from`).
  - **What goes wrong:** after an `open` directive is changed and changed back, the entry's fingerprint and the version tuple are both unchanged. The older file's `a` therefore replaces the later confirm, and `apply` can book beside H. The text states this openly and accepts it. For an entry Autobook created, question 57 says that step 7 does not report the duplicate either.
  - **Input that shows it:** C238 as written.
  - **Decision needed:** accept this for v1, or adopt one of the two checks question 57 describes. The second (at `decide`, does §7 still only offer the unchanged entry?) refuses C238 and still accepts C234. It departs from the brief's criterion 1, under which the review record and staging alone decide, so the builder cannot choose it.

- NEEDS-HUMAN [human] — **High** outcome (a review from before a version change is booked), only if the build order allows it. `docs/design/specs/review-file/v1.md:3233-3239` (question 58), C236 at `:2721`. **The exception is safe for a configuration change only once the version gate exists.**
  - **What goes wrong:** question 58 says that without #46, `decide` accepts C236's older review and `apply` can book beside the entry. It does not require #46 to land first. If #299 and the writer (#38) are built before #46, C231's review replaces the confirm and the line is booked twice.
  - **Input that shows it:** C236, run on a build without the version gate.
  - **Decision needed:** make #46 a prerequisite of the first release in which `apply` writes, or of #299's exception. Today nothing can reach this: `decide` refuses every file that holds a candidate line, and the writer is a stub.

## Checked, no finding

- **A forged offer:** `fx_offered`, `held_match` and the identities come from the review record, so editing, moving or deleting candidate lines or comments cannot trigger the exception.
- **"Every line is offered" when no line holds the identity:** the first condition closes this. C235 tests it with G4 out of the way, with and without another offered entry.
- **Copies of an `autobook-id`:** C233 covers identical copies, differing copies, a copy that is not offered, and a copy of kind `e`. C237 covers an unrelated entry that is not offered.
- **A deleted or edited entry:** G4 still refuses the `a` (C232, C234). For an undone edit, the no-double-booking argument holds, because 0005 §18.1's review fingerprint covers the postings.
- **Rows the FX-leg gate bars, no-create offers and typed-over accounts:** the exception lifts G3 only. L1, C107 and R6 still apply.
- **The offer `full`:** C239 covers it, and refuses `a` with `u`.
- **Saving unchanged:** the row stays `?`, so an untouched file creates nothing (C230).
- **Money, privacy, model and paperless surfaces:** not touched. The case data looks synthetic.

## Evidence limits

This review is by reading only. The patch ships no executable test, and `gate-logs/C4-verify.log` ends with exit 77, as the brief expects. The cases above cannot run until #299, #46 and the writer exist.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C4 Verification (red→green) — Decide whether specification evidence suffices for sign-off. The stashed text probe went 1→0, spelling and docs passed locally, and frozen CI ran 4,179 tests. The bundle verifier exited 77 because the patch ships no test, and executable evidence for the new path depends on #299 and #46. `gate-logs/C4-ci.log:137`, `gate-logs/C4-verify.log:10`, `docs/design/specs/review-file/v1.md:3233`
- [ ] C5 Causal adequacy — Confirm that showing the recorded identity as an FX offer gives the user enough information to release its claim without a fresh search. This restores §7's decline decision while a still-hidden identity continues to protect against clearing an unseen match. `docs/design/specs/review-file/v1.md:1054`, `docs/design/specs/review-file/v1.md:2720`
- [ ] T5 Judgment — Make the required marks for the `full` offer unambiguous. R1 says the FX decline takes `a` alone, then says “The create takes exactly one `u`.” Qualify the latter sentence as the automatic-trade case so readers have one rule for C239. `docs/design/specs/review-file/v1.md:392`, `docs/design/specs/review-file/v1.md:404`, `docs/design/specs/review-file/v1.md:2724`
- [ ] Validation — fitness-to-purpose — Decide whether an older review should be allowed to replace a later confirmation when restoring an unimported account’s currency list leaves the entry’s fingerprint and version tuple intact. In C238, apply can create a second booking beside the one the user just confirmed. `docs/design/specs/review-file/v1.md:2723`, `docs/design/specs/review-file/v1.md:3214`
- [ ] **v1 knowingly accepts a possible double booking** (`v1.md:1104-1112`, C238 at `v1.md:2723`, question 57 at `v1.md:3214-3229`). Failing sequence: the `open` directive of an unimported account is widened to EUR and GBP, a review is written, the directive is changed back, the match on H is confirmed from a new review, and the older review is then saved with `a`. The create replaces the confirm. H's fingerprint and the version tuple are unchanged, so apply's shown-set check (`docs/design/specs/apply-in/v1.md`, W31) passes and the create is booked beside H. The text states this correctly, and the user does type the `a`. But "Double-booking" is a rubric class, and the brief's open question 2 argued only that an older review "books nothing twice". Decide whether to accept it, or to require one of the two checks question 57 describes.
- [ ] **No executable proof exists for this rule.** `gate-logs/C4-verify.log` ends with exit 77 ("patch ships no test"), as the brief expects. The green `C4-ci` row shows that formatting, links, spelling and the existing tests pass. It does not show that the new rule is right. As built, `src/autobook/pipeline/decide.py:303-305` still refuses the `a`, and `decide.py:713` refuses any file with a candidate line before that. The behaviour rests on reading until #299 (and #46 for C236).
- [ ] **High** (outcome: a line booked twice). `docs/design/specs/review-file/v1.md:1071-1073`, with R12's list at `:1894` and case C231 at `:2716`. **The file never tells the user that `a` on this row creates a second booking.**
- [ ] **High** outcome (a line booked twice), unlikely in practice. `docs/design/specs/review-file/v1.md:1104-1112`, C238 at `:2723`, question 57 at `:3214`. **An older review can turn a confirmed match into a second booking, and nothing refuses it.**
- [ ] **High** outcome (a review from before a version change is booked), only if the build order allows it. `docs/design/specs/review-file/v1.md:3233-3239` (question 58), C236 at `:2721`. **The exception is safe for a configuration change only once the version gate exists.**
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/architecture/05-building-block-view.md docs/design/specs/review-file/v1.md)
- [ ] **Criterion 4 gives a reason that is false for `applied` rows.** It has R4, *A `search` match not shown as the proposal*, say that an `a` "would now create a booking the user did not ask for". That passage covers `pending`, `approved` **or `applied`** rows (`v1.md:1130-1137`). On an `applied` row, `a` as a create still exits 5 through the decide table, not G3 (`v1.md:836`, C150, C152), with or without the new exception. The brief should limit the new reason to `pending` and `approved` rows and keep the `applied` reason for this ground too. Otherwise Do is told to write a contradiction into R4.
- [ ] **Two branches of the new rule have no case.** Criterion 1 fixes the outcome where an offered line "stands for several identical entries", and "every line that does" fixes it where several lines hold the recorded identity. Criterion 5 (a) to (c) covers neither. Both are reachable: C127 is the identical-copy situation and C226 the copied-`autobook-id` one, each with `fx_offered` `false`. An implementation conforms when its tests cover every case (`v1.md:1854-1855`), so #299 could get either branch wrong and still conform. The mixed situation (one line with the identity offered, another not), where G3 must still refuse, has no case either. Add cases, or say why none is needed. The brief reserves only C230 to C232, so check that the ID range is wide enough.
- [ ] **The rule does not say what a stale review does to a later confirm.** Criterion 1 decides from "the review record itself" plus the row's state in staging. Suppose review F shows the entry as offered. The user then undoes the edit, takes a new review and confirms the match with `a`, so the row is `approved` with a `search` match of the same identity. Saving F with `a` now passes the exception and clears that confirm; today G3 refuses it. C168 (`v1.md:2460`) refuses a comparable older review over a later confirm. The table does let a later `a` replace other decisions (C122, C126), so accepting may be right, but it is a behaviour change the brief neither names nor covers. State the intended outcome.
- [ ] **Case (b) is under-specified and can yield a different outcome than "accepted".** It changes the `open` of the entry's counterpart so that the gate would hold the entry's postings, but never says what destination is proposed for the row itself. If the row proposes that same account, the gate also applies to the row's own postings. The row is then a no-create row, where `a` aborts (R6), or a queued one under `full`, where `a` with the account unchanged can abort (C107, `v1.md:2429`). The case must name a different proposed destination that passes the gate. It should also say which `open` it means: with none of the currencies the line's, the gate holds the row back, while "several including the line's" only queues it (`0005:1227-1236`).
- [ ] **Case (a) does not mention the second screen.** The entry is one Autobook created from another account's line, with a posting in this account in the line's currency and of the same sign. §7's amount-independent transfer screen therefore finds it too (`0005:1376-1403`), and an entry two screens found is recorded in both members of `shown` (`v1.md:569`, C10). "The approved create with its `shown` set" should require the entry in `shown.transfer` as well as `shown.exact`. C106, which the brief tells Do to mirror, uses a hand-written entry and lists only `shown.exact`, so copying its form would give a wrong expected record.
- [ ] **Criterion 6 misses the case lists of other table cells.** It names only the `create` cell. Criterion 5 also asks for "saved as written" from a `pending` and an `approved` row, and for `m` as a chosen match. Those outcomes belong to the two `keep`/`omitted` cells and the `match` cell (`v1.md:809-810` and the `pending`, `approved`, `skipped`, `rejected` / `match` row), whose lists already carry the sibling cases C127 and C225, and C223 and C224. As the brief claims to list every passage, Do can meet it literally and leave those lists incomplete.
- [ ] **The patch creates a spec/code divergence that nothing records.** The brief says code is out of scope because `decide` refuses files with candidate lines. But `src/autobook/pipeline/decide.py:266-268` already implements G3 without the exception ("a create over a match the review did not show as proposed"), and `docs/design/architecture/05-building-block-view.md` says that where the code differs from the specification, its *Open questions* say so. Removing the *Left open* bullet removes the only text on this point. The blanket refusal (`decide.py:636-648`) hides the difference today, so this is not a live bug. The brief should still have Do record that the code lags until #299, or name `decide.py:266-268` in the hand-over to #299.
- [ ] `docs/design/specs/review-file/v1.md:1080-1092`, C234 (`v1.md:2696`): the brief's open question 2, whether an older review may replace a later confirm, was put to sign-off on a premise the code contradicts. The brief says an `open` that adds a currency "only queues", so it does not hold the postings back. As built, it does withhold the match (finding above). Please decide between two options: accept the remaining double booking, which needs the user to type `a` on an old review after confirming in a newer one, or make G3 refuse the `a` where the row was decided after that review. If "destination currency unknown" is not meant to count as "hold back" for a candidate, then the code and its test are wrong and 0005 §7 should say so.
- [ ] `gate-logs/C4-verify.log`: there is no executable red→green proof. The gate exited 77 because the patch ships no test, as the brief expected. C4-ci passing shows only that existing tests, spelling and links are intact. It does not show that C230 to C236 are right, because `decide` refuses every file with a candidate line today (`src/autobook/pipeline/decide.py:710-719`). The cases stay unproven until #299, and C236 until #46.
- [ ] **Low** (the outcome, a line booked twice, is on the High scale; rated down because the user must save the `a` themselves on a review that shows the entry, and neither the exception nor the writer is built). `docs/design/specs/review-file/v1.md:3186-3194`, with the rule at `:1086-1092`: G3's exception is safe for an offer that came from the *configuration* only once the version gate (#46) exists, but nothing orders #299, which builds the exception, after #46.
- [ ] C5 Causal adequacy — Decide whether an older review may replace a later confirmation when restoring a non-source account’s `open` directive leaves both the candidate fingerprint and version tuple unchanged. C238 can then book a second entry for the same movement (`docs/design/specs/review-file/v1.md:1097`, `docs/design/specs/review-file/v1.md:2715`).
- [ ] T5 Judgment — Confirm the affected path has no competing merged or rejected work before landing. The brief records a path search, names merged PR #291, and reports no open or closed-unmerged overlap on this point. The target contains only the synthetic base commit, so the search results could not be independently confirmed (`brief.md:36`).
- [ ] **C238 accepts a path that books the line beside its entry, which the brief's criterion 2 did not foresee** (`v1.md:1095-1103`, `v1.md:2715`, `v1.md:3205-3214`). Criterion 2 accepts an older review because "It books nothing twice". The patch shows that this fails where the offer came from the `open` directive of an unimported account and that change was undone. It then accepts the outcome.
- [ ] **Accept or refuse a later double booking from an older review (outcome on the High scale, "a row is booked twice"; I rate it Low because the user must type the `a` on a line that shows the entry).** `docs/design/specs/review-file/v1.md:1097`, `:2715` (C238), `:3205` (question 57).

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
- Iteration delta (if iterating): Keep the G3 exception and cases C230 to C239: the core rule was not refuted. Start from this attempt's patch.diff and fix three points. Do not redesign the rest. The ID range C230 to C239 is used up, so put new outcomes into the existing cases. 1. Warn the user in the file (R12). On a row whose recorded `search` match is shown only as a §7 offer, `a` creates a second booking, while on an ordinary matched row `a` confirms. Nothing in the file says so, and the exception removes the exit 5 that used to stop a mistaken `a`. Have R12 require an annotation above such a row, with its place in R12's order: `m` on the entry's line confirms the entry, `a` books the line again. Expect it in the cases that show such a row (at least C230, C231 and C238), and correct G3's sentence that the review "has shown the user the match the create gives up" to rely on it. Name the annotation in the hand-over to #299. 2. Do not accept C238's double booking. This decision amends criterion 1 ("The review record and the row's state in staging decide this") and criterion 2 ("It books nothing twice"). Adopt the second check of question 57: G3 also refuses the `a` where, when `decide` runs, the entry is unchanged since the review and §7 no longer only offers it. C238's older review then exits 5 with nothing recorded, and the confirm stays. C234 stays accepted. C236 must be refused also without the version gate: #46 is in milestone 12 and nothing orders #299 after it, so do not rely on it alone. Still nothing is read from the review file. Update G3, C236, C238, questions 57 and 58, and every passage that says the review record and the row's state alone decide. Do not take the other check (row decided after the review was written): it would refuse C234. 3. R1 wording. "The create takes exactly one `u`" follows the text that says §7's create is the `a` alone. Limit that sentence, and the parser rule after it, to the create over an automatic trade match that `held_match` names, so that C239 has one rule. Docs only, with no executable test, is not a reason to rebuild: C4-verify exit 77 is expected, and #299 builds and tests the cases.
- By / date: Eduard Ralph / 2026-12-26

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 7 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
