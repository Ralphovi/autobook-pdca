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

Review of #293, which aligns the Autobook review-file specification with proposal 0005 so a user can decline a displayed FX confirmation with `a`.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | Proposal 0005 gives the user a create bound to the displayed candidates when the FX gate permits the create. That defines the exception and the scope of this specification change (`docs/design/proposals/draft/0005-beancount-ledger.md:1309`). |
| C2 Reproduction (red pre-fix) | PASS | The stashed base still refused the decline in G3, called the conflict open, and had zero C230 rows, while §7 expressly allowed it. The specification probe exited 1 (`docs/design/proposals/draft/0005-beancount-ledger.md:1309`). |
| C3 Change | PASS | The exception requires a displayed candidate with the recorded identity and requires every line showing that identity to be FX-offered. The existing refusal and account-edit cases C127, C129, C168 and C225 are byte-identical (`docs/design/specs/review-file/v1.md:1035`, `docs/design/specs/review-file/v1.md:1051`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Decide whether specification-only verification is sufficient for sign-off. The stashed text probe went 1→0, spelling and docs passed locally, and frozen CI passed. The bundle verifier exited 77 and executable review-to-apply evidence awaits #299 and #46 (`gate-logs/C4-ci.log:137`, `gate-logs/C4-verify.log:10`, `docs/design/specs/review-file/v1.md:3218`). |
| C5 Causal adequacy | NEEDS-HUMAN | Decide whether an older review may replace a later confirmation when restoring a non-source account’s `open` directive leaves both the candidate fingerprint and version tuple unchanged. C238 can then book a second entry for the same movement (`docs/design/specs/review-file/v1.md:1097`, `docs/design/specs/review-file/v1.md:2715`). |
| T1 Structure | PASS | The decision table retains the ordinary create and withdrawal outcomes, and the conformance list includes C230–C238, so the file-level exception has one authoritative rule (`docs/design/specs/review-file/v1.md:838`, `docs/design/specs/review-file/v1.md:1051`, `docs/design/specs/review-file/v1.md:2062`). |
| T2 Shape | PASS | The saved review record supplies candidate identities and offer flags, so editing the file cannot manufacture eligibility. The threat-model scan found no security-relevant path touched (`docs/design/specs/review-file/v1.md:1062`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | This is a specification change. The source still refuses files with candidate lines, and the collection gate found no dependency, test module or test environment changes (`src/autobook/pipeline/decide.py:710`, `gate-logs/C4-testenv-collect.log:10`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The gate records the deferral and audits them at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm the affected path has no competing merged or rejected work before landing. The brief records a path search, names merged PR #291, and reports no open or closed-unmerged overlap on this point. The target contains only the synthetic base commit, so the search results could not be independently confirmed (`brief.md:36`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm that marking `a` on a row with a displayed FX offer should record a new booking and preserve unrelated decisions in the same file. The unchanged `?` protects against recording a create without the user's decision (`docs/design/specs/review-file/v1.md:1305`, `docs/design/specs/review-file/v1.md:2707`). |

### Evidence

- The base named the conflict as open. After restoring the patch, the probe found the identity and offer conditions in G3, one C230 row, and no open-conflict bullet. The restored target passes `git diff --check` and the reverse-apply check against `patch.diff`.
- R1 and R2 agree with G3 for single and grouped candidates. R3 ties the approval to the saved screen results. R4 retains the `?` default, the withdrawal behavior for an already-approved row, the FX-leg prohibition and the no-create offer. Open question 12 now covers both refusal and an unintended create if the row were pre-marked (`docs/design/specs/review-file/v1.md:384`, `docs/design/specs/review-file/v1.md:433`, `docs/design/specs/review-file/v1.md:668`, `docs/design/specs/review-file/v1.md:1073`, `docs/design/specs/review-file/v1.md:1305`, `docs/design/specs/review-file/v1.md:2838`).
- C235 isolates the missing-identity refusal with G4 inapplicable because the recorded ID still resolves. C237 exercises an unoffered candidate of a different identity. C231 validates the revised source configuration before saving, and C236 checks the stale tuple after its reversal (`docs/design/specs/review-file/v1.md:2708`, `docs/design/specs/review-file/v1.md:2712`, `docs/design/specs/review-file/v1.md:2713`, `docs/design/specs/review-file/v1.md:2714`).
- I exercised the existing FX-leg function with C238's postings. For the unimported counterpart, EUR alone passed, EUR plus GBP and an empty currency list each returned `destination currency unknown`, and restoring EUR alone passed again. The proposed expense posting passed throughout. The older-review booking outcome follows from the unchanged candidate fingerprint and version tuple under the specified apply checks. The current program cannot run the complete case (`src/autobook/pipeline/fx_gate.py:94`, `docs/design/proposals/draft/0005-beancount-ledger.md:1767`, `docs/design/proposals/draft/0005-beancount-ledger.md:1879`, `src/autobook/pipeline/decide.py:710`).
- Local `nox -s typos docs` passed, including all 232 relative links. The added reference uses resolve to existing definitions and their relative anchors match headings. The full local gate stopped in dependency installation in the affected sessions, with missing distributions including Ruff, mypy and Hatchling. Frozen CI completed all eight sessions and reported 4,179 tests passed. The frozen test-environment and threat-model logs report path-based skips, consistent with the sole changed Markdown file (`gate-logs/C4-ci.log:137`, `gate-logs/C4-ci.log:167`, `gate-logs/C4-testenv-collect.log:10`, `gate-logs/T2-threat-model.log:10`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 293, iteration 3

Line numbers without a file name are in `docs/design/specs/review-file/v1.md` at the patched target. `0005` is `docs/design/proposals/draft/0005-beancount-ledger.md`.

## Findings

- NEEDS-HUMAN [impl] — **No case tests G3's exception under the offer `full`** (`v1.md:1051-1056`, cases `v1.md:2707-2715`). `v1.md:613-615` says `fx_offered` decides whether G3 lets the `a` through "under every offer". But every new case that accepts the `a` has the offer `fx_confirmation`. An implementation that applies the exception only where the offer is `fx_confirmation` passes C230 to C238 and still refuses a valid decline.
  - Failing input: C230's edit of G, plus `5,00 EUR` to `Aktiva:Broker:Clearing` and `-5,00 EUR` to `Einnahmen:Erstattungen`. G now moves a clearing account, so the trade screens queue the row and its offer is `full` (`v1.md:115-119`, as in C223, `v1.md:2700`). G also moves two currencies, so its line has `fx_offered` `true` and `held_match` is `null` (`v1.md:581`). By the text, `a` is accepted. The faulty implementation exits 5 for the whole file, which is the defect this issue is about.
  - `full` is also where a plain `a` is easiest to misread: on an automatic trade match it confirms, and a create needs the extra `u` (`v1.md:368-372`). With `held_match` `null` it is a create without `u`.
  - Fix: add this as C239, the last ID reserved for this bundle.

- NEEDS-HUMAN [human] — **C238 accepts a path that books the line beside its entry, which the brief's criterion 2 did not foresee** (`v1.md:1095-1103`, `v1.md:2715`, `v1.md:3205-3214`). Criterion 2 accepts an older review because "It books nothing twice". The patch shows that this fails where the offer came from the `open` directive of an unimported account and that change was undone. It then accepts the outcome.
  - I tried to find a check that stops it and could not. H keeps its fingerprint, the version tuple does not include the directive (`0005:1643-1650`), and the gate baseline carried to `apply` covers only the row's proposed postings (`docs/design/specs/apply-in/v1.md:214`, W27 at `:633`), not H's.
  - The reason question 57 gives for not refusing is too strong. It says a refusal "would need G3 to know that the row was decided after that review was written". A live check would also do: `decide` already reads the loaded ledger for G4, so it could run the gate again on the recorded entry and refuse where §7 would no longer only offer it. 0005 asks for that same re-run for ordinary matches at `apply` (`0005:1323-1330`). The cost is that it departs from criterion 1 ("the review record and the row's state in staging decide this"), and applied generally it would also refuse C234, which the brief wants accepted.
  - To decide: accept the double booking as written, or allow a live check for this ground. If it is accepted, question 57 should name the live check as the alternative not chosen.

## Evidence

- **Red to green holds, but only as text.** On the base, `C230` occurs on 0 lines and the *Left open* bullet is present. On the target, `C230` occurs on 23 lines and the bullet is gone. I re-ran `lint_docs.py` and `docs_links.py`: both pass, with 0 broken links of 232.
- **No behaviour is proven.** `gate-logs/C4-verify.log` exits 77 because the patch ships no test. The brief expects that. The green suite in `gate-logs/C4-ci.log` says nothing about this rule: `src/autobook/pipeline/decide.py` still has G3 without the exception, and `decide.py:713` refuses any decision on a row with candidate lines first. Question 58 (`v1.md:3218-3225`) states this correctly.

## Attempted to refute; could not

- **Unchanged cases.** C127, C129, C168 and C225 are byte-identical to the base.
- **The exception's first condition.** C235 (`v1.md:2712`) now isolates G3 from G4: G's `autobook-id` still resolves, and no line holds it.
- **An unoffered line of another entry.** C237 (`v1.md:2714`) covers the gap from iteration 2.
- **`shown.transfer`.** It holds G and leaves out the hand-written H, J and K. That matches §7's screen, which looks only at entries Autobook created from another account's line (`0005:1385-1387`).
- **The undone edit (C234).** The review fingerprint covers all postings (`0005:3575-3578`), so an edit that adds a currency always changes it, and `apply` queues the older create.
- **The undone configuration change (C236).** The statement currencies are in the version tuple (`0005:1643-1650`), so exit 3 follows once #46 is built.
- **Question 57's report of a hand-written entry as unevidenced.** It matches `0005:2139-2152`.

<!-- pdca:leaf-complete -->

### Advisory — security-review

**Attacker-reachable inputs touched:** the review file as handed back (threat model, *Where untrusted input enters*, item 5), and ledger edits made between two reviews (item 4). The patch changes only `docs/design/specs/review-file/v1.md`, so this is a review of the design. No running code changes.

No new implementation defect found. One point needs a decision at sign-off.

## Findings

- NEEDS-HUMAN [human] — **Accept or refuse a later double booking from an older review (outcome on the High scale, "a row is booked twice"; I rate it Low because the user must type the `a` on a line that shows the entry).** `docs/design/specs/review-file/v1.md:1097`, `:2715` (C238), `:3205` (question 57).
  - **Input and who controls it:** the user's own older review file, plus an `open` directive the user changed and then changed back. A counterparty cannot cause it. `review-file` must write `?` on such a row, so saving the file unchanged never triggers it (`v1.md:1307`).
  - **What goes wrong:** the older review's `a` replaces a later confirm. The entry's fingerprint and the version tuple are both unchanged, so neither the version gate nor the check of shown candidates at apply (0005 §10.3 step 3) stops the create. It can be booked beside the entry that already represents the line.
  - **Input that shows it:** C238 as written. Widen the `open` of `Aktiva:Bank:Sparbuch` to EUR and GBP, write review 1, and restore the directive. Confirm the match from review 2, then save review 1 with `a`.
  - **Why a human decides:** the text discloses this and accepts it. But the brief justified accepting older reviews by saying it "books nothing twice" (criterion 2, C234), and that does not hold here. Question 57 also says that a duplicate of an entry Autobook created from another account's line is not reported as unevidenced, so that variant could go unnoticed. The alternative is to refuse an older review once the row has been decided after it was written, which needs a rule R4 does not have.

## Checked, no finding

- **Booking without approval:** the exception applies only to a typed `a`. The `?` rule stays a MUST and now gives this as its reason (`v1.md:1305-1319`). C230 covers the file saved unchanged from both `pending` and `approved`.
- **A forged review file:** the exception is decided from the review record and staging, never from the file (`v1.md:1063`, `:617`). Memo text or an edited candidate line cannot turn on `fx_offered`.
- **Clearing a match the user was not shown:** the "at least one line holds the identity" condition is explicit (`v1.md:1054`). C235 tests it where G4 does not apply, with and without another offered entry. C233 covers a copy that is not offered, and C237 an unrelated candidate that is not offered.
- **Other guards:** G4, L1, the bar on a possible FX leg (C107) and R6 are stated as unchanged (`v1.md:1073-1080`).
- **The other two causes of an offer in an older review:** an undone edit of the entry changes the fingerprint, so apply queues the row (C234). An undone source configuration changes the version tuple, so the file exits 3 (C236). Both agree with 0005 §9.3 and §10.3.
- **Order of building, already tracked:** C236's exit 3 depends on the version gate (#46). Question 58 (`v1.md:3218`) says that without it C236 behaves like C238. #299 should take that into account. Today `decide` refuses every decision on a candidate line, so the exception cannot be reached yet.
- **Privacy and money:** the new cases use synthetic data. The patch adds no float, no model or paperless path, and no logging.
- **Tests:** the patch has no executable test, as the brief expects (C4-verify exits 77). The hostile and faulty paths are specified as cases C232 to C238. I checked them by reading only, against 0005 §7, §9.3 and §10.3.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C4 Verification (red→green) — Decide whether specification-only verification is sufficient for sign-off. The stashed text probe went 1→0, spelling and docs passed locally, and frozen CI passed. The bundle verifier exited 77 and executable review-to-apply evidence awaits #299 and #46 (`gate-logs/C4-ci.log:137`, `gate-logs/C4-verify.log:10`, `docs/design/specs/review-file/v1.md:3218`).
- [ ] C5 Causal adequacy — Decide whether an older review may replace a later confirmation when restoring a non-source account’s `open` directive leaves both the candidate fingerprint and version tuple unchanged. C238 can then book a second entry for the same movement (`docs/design/specs/review-file/v1.md:1097`, `docs/design/specs/review-file/v1.md:2715`).
- [ ] T5 Judgment — Confirm the affected path has no competing merged or rejected work before landing. The brief records a path search, names merged PR #291, and reports no open or closed-unmerged overlap on this point. The target contains only the synthetic base commit, so the search results could not be independently confirmed (`brief.md:36`).
- [ ] Validation — fitness-to-purpose — Confirm that marking `a` on a row with a displayed FX offer should record a new booking and preserve unrelated decisions in the same file. The unchanged `?` protects against recording a create without the user's decision (`docs/design/specs/review-file/v1.md:1305`, `docs/design/specs/review-file/v1.md:2707`).
- [ ] **No case tests G3's exception under the offer `full`** (`v1.md:1051-1056`, cases `v1.md:2707-2715`). `v1.md:613-615` says `fx_offered` decides whether G3 lets the `a` through "under every offer". But every new case that accepts the `a` has the offer `fx_confirmation`. An implementation that applies the exception only where the offer is `fx_confirmation` passes C230 to C238 and still refuses a valid decline.
- [ ] **C238 accepts a path that books the line beside its entry, which the brief's criterion 2 did not foresee** (`v1.md:1095-1103`, `v1.md:2715`, `v1.md:3205-3214`). Criterion 2 accepts an older review because "It books nothing twice". The patch shows that this fails where the offer came from the `open` directive of an unimported account and that change was undone. It then accepts the outcome.
- [ ] **Accept or refuse a later double booking from an older review (outcome on the High scale, "a row is booked twice"; I rate it Low because the user must type the `a` on a line that shows the entry).** `docs/design/specs/review-file/v1.md:1097`, `:2715` (C238), `:3205` (question 57).
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/specs/review-file/v1.md)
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
- Iteration delta (if iterating): Auto-iterate (round 3): rebuilding for the implementation-level findings — C4 Verification (red→green) — Decide whether specification-only verification is sufficient for sign-off. The stashed text probe went 1→0, spelling and docs passed locally, and frozen CI passed. The bundle verifier exited 77 and executable review-to-apply evidence awaits #299 and #46 (`gate-logs/C4-ci.log:137`, `gate-logs/C4-verify.log:10`, `docs/design/specs/review-file/v1.md:3218`).; **No case tests G3's exception under the offer `full`** (`v1.md:1051-1056`, cases `v1.md:2707-2715`). `v1.md:613-615` says `fx_offered` decides whether G3 lets the `a` through "under every offer". But every new case that accepts the `a` has the offer `fx_confirmation`. An implementation that applies the exception only where the offer is `fx_confirmation` passes C230 to C238 and still refuses a valid decline.. Deferred, not addressed here: 11 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-26

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 7 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
