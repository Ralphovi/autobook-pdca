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

Review issue #293’s specification for declining a displayed FX match, including what the review file tells the user before they mark `a`.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm prior-art coverage for both changed paths before sign-off. The brief records a by-path search identifying merged PR #291 and finding no closed-unmerged work on the disputed spec passage. The disposable checkout has one commit and no remote, and the brief gives no separate result for the architecture path (`brief.md:36`, `docs/design/architecture/05-building-block-view.md:1830`). |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, G3 refused the §7 decline and the old open question was present. The text probe exited 1, with zero C230–C239 case rows (base `docs/design/specs/review-file/v1.md:1022` and `docs/design/specs/review-file/v1.md:3140`, `docs/design/proposals/draft/0005-beancount-ledger.md:1309`). |
| C3 Change | PASS | The amendment stays within the approved specification scope. The four existing outcomes C127, C129, C168 and C225 are byte-for-byte unchanged, and the implementation and conformance handoff is documented under #299 (`brief.md:127`, `docs/design/specs/review-file/v1.md:1040`, `docs/design/specs/review-file/v1.md:3390`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Sign off on specification-level evidence for this docs cycle. Stash and restore gave text-probe exits 1→0, local spelling and docs passed, and frozen CI passed. The bundle verifier exited 77 as expected, and executable review-to-apply conformance depends on #299 and #46 (`gate-logs/C4-ci.log:137`, `gate-logs/C4-verify.log:10`, `docs/design/specs/review-file/v1.md:3390`). |
| C5 Causal adequacy | PASS | The refusal comes from G3 treating a displayed offer as an unseen match. The exception resolves that ambiguity and refuses an unchanged entry that has regained ordinary-match eligibility. C234 and C238 exercise the distinct stale-review outcomes (`docs/design/specs/review-file/v1.md:1056`, `docs/design/specs/review-file/v1.md:2826`, `docs/design/specs/review-file/v1.md:2830`). |
| T1 Structure | PASS | The three conditions are specified together in G3, R4 and R12 place the warning with the row, and questions 57 and 58 give the follow-up context for implementers (`docs/design/specs/review-file/v1.md:1056`, `docs/design/specs/review-file/v1.md:1380`, `docs/design/specs/review-file/v1.md:2011`, `docs/design/specs/review-file/v1.md:3322`). |
| T2 Shape | PASS | The decision continues to use the recorded candidate identity, fingerprint and offer flag. The warning can be removed from the review without changing the saved decision, as C230 specifies. The path scan found no security-relevant file changes (`docs/design/specs/review-file/v1.md:1059`, `docs/design/specs/review-file/v1.md:1449`, `docs/design/specs/review-file/v1.md:2822`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | Both files are documentation. Question 58 identifies the live ledger and staging inputs that #299 will need to evaluate the new rule (`docs/design/specs/review-file/v1.md:3390`). |
| T4 Contribution | N/A | The gate ran and deferred because the PR description is drafted after Check. The contribution audit reruns at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Qualify C231 and the R12 `(none)` example so the promised create or queue applies to eligible accounts. A synthetic EUR row with a typed GBP-only expense account was refused by the parser, although the example promises a booking with any account outside assets and liabilities (`docs/design/specs/review-file/v1.md:2040`, `docs/design/specs/review-file/v1.md:2823`, `src/autobook/pipeline/review_parser.py:860`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm the offered-match warning makes the user’s choice between confirming the displayed entry and creating a booking clear enough for sign-off, with the three older-review routes documented for the agreed follow-up before #299 (`docs/design/specs/review-file/v1.md:1380`, `docs/design/specs/review-file/v1.md:3345`, `brief.md:135`). |

The local full gate reached spelling and docs successfully. The sandbox package index could not supply pinned Ruff, mypy, pytest or hatchling. The frozen full gate recorded 4,179 tests passing and all eight sessions succeeding. The frozen testenv path filter found no dependency, test module or test environment changes. Local link checks found zero broken relative links and every reference label used in the added text resolved. The supplied target matched the patch, which was restored after the stash check (`gate-logs/C4-ci.log:137`, `gate-logs/C4-ci.log:167`, `gate-logs/C4-testenv-collect.log:10`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 293, iteration 8

Verdict: G3's exception and the outcomes of C230 to C239 were not refuted. One low-severity finding on the comment of an offered match.

## Finding

- NEEDS-HUMAN [impl] — **Low. In C231's own setup, the comment tells the user that typing one of their own accounts only queues the row, but the most likely account makes the whole file exit 5** (`docs/design/specs/review-file/v1.md:1428-1433`, C231 at `:2823`, example wording at `:2040`).
  - *Failing case:* C231, the variant with no account proposed. The row shows `(none)`, and the comment says that with one of the user's own accounts `a` "then at most queues the row". The user types `Aktiva:Bank:Tagesgeld`, the account shown on H's candidate line. The configuration now lists EUR and GBP for it, so the FX-leg gate holds the leg as "two currencies" and excludes it. An account typed over that the gate excludes refuses the file (`docs/design/proposals/draft/0005-beancount-ledger.md`, §7, "An account the user typed over that the gate would put out of scope aborts the parse (exit 5)"; `src/autobook/pipeline/review_parser.py:918-919`). Every other decision in the file is lost with it.
  - *Checked:* I ran `fx_gate.held_legs` and `excludes` on this row. `Tagesgeld` with EUR and GBP is excluded. `Sparbuch` with EUR alone, the only own account C231 types over `(none)`, is not, so the case misses this.
  - *Why it matters:* the section's own rule is that the comment must not recommend an edit `decide` refuses (`v1.md:1394-1395`). The text names only one such refusal, a row whose own source account is multi-currency (`:1431-1433`). It omits a typed account that is itself a multi-currency source, and one whose `open` names only other currencies. "At most queues" is a hedge, but a user cannot read "the file is refused" from it.
  - *Fix:* in the rule, name the accounts the FX-leg gate excludes as refused too, and have the comment say that such an account cannot be typed. Adjust the example wording, and add `Tagesgeld` typed over `(none)`, exit 5, to C231. No rule or outcome changes.

## Evidence

- The red→green proof is textual only, as the brief says. On the base, `v1.md` has 0 lines with "C230" and one *Left open* bullet on this conflict; patched, it has 29 and none. The target's diff is identical to `patch.diff`.
- C4-verify is unverifiable (exit 77, `gate-logs/C4-verify.log`), which the brief and the sign-offs expect. C4-ci passed, but its tests exercise none of the new rules: it shows that the documents lint and link, not that the rule is right. I did not re-run `nox`; I read its log. All reference-style links in `v1.md` resolve.

## Attempted and not refuted

- **G3's three conditions** (`v1.md:1054-1083`): tried no line with the recorded identity (C235), a second candidate that is not offered (C237), a copy on a line of kind `e` or on no line (C233), one of two copies no longer offered (C233), an entry deleted after the review (C234, G4), and the offer `full` (C239). Each has one outcome, and the text and the cases agree.
- **The older review** (`v1.md:1110-1144`, question 57): the refusal is now limited to a `pending` or `approved` row with a `search` match and the account unchanged, and three gaps are named in a list marked as incomplete. The remaining double bookings are settled at sign-off, so I do not raise them again.
- **The other comment rules** (`v1.md:1405-1449`): the `u` that has to be cleared, the fixed trade line, the posting line of a split part and the copy outside the window agree with `_check_u`, `_check_m`, `_destinations` and `_Chart.searches` in `review_parser.py`.
- **Claims about today's code** (question 58): `propose` stores no account on a matched row (`src/autobook/pipeline/disposition.py:399-407`), `decide` refuses any file with a candidate line, the parser accepts an account typed over `(none)` on a trade line (`review_parser.py:516-519`), and no clearing account can be configured before #127 (`disposition.py:454`). All four hold.

<!-- pdca:leaf-complete -->

### Advisory — security-review

Attacker-reachable inputs this diff touches: the review file as handed back (threat model, input 5), and the ledger's other writers (input 4: an edited, copied or deleted entry, a changed `open` directive). OFX text is touched only indirectly. The patch is docs only (`v1.md` and one line of chapter 5), so this is a review of the rule #299 will build; no running code changes.

**No new finding.** No NEEDS-HUMAN item from this lens.

What I checked, by input:

- **The review file cannot forge the exception.** `docs/design/specs/review-file/v1.md:1056-1088`: G3's three conditions use the review record, staging and the loaded ledger; nothing is read from the file. The comment is ignored by the parser (`v1.md:1449`), and C230 (`v1.md:2822`) saves the file with the comments deleted and expects the same outcome.
- **A match the user was not shown is not given up by an `a` with the account unchanged.** At least one line must hold the recorded identity, and every such line of kind `m` must be offered. The hostile cases are there: C232 (hand-written entry edited), C233 (seven kinds of copy, one of them outside the match window) and C235 (entry moved out of the window, another offered entry in its place).
- **A stale review saved with `a`, account unchanged, on a row still `pending` or `approved` with its `search` match.** An edited entry has another fingerprint, so `apply` queues the create (C234). An unchanged entry that §7 no longer only offers is refused by the third condition, without relying on the version gate (`v1.md:1078`; C236, C238).
- **A mistaken `a`.** The row is written `?`, never pre-marked. The comment (`v1.md:1380-1450`) must say that `a` books the line again, or what stands in its way, and must not recommend an edit that `decide` refuses. The variants cover a `u` under the row, a fixed trade line, a possible FX leg, a split and a copy (C231, C233, C239). The example wording (`v1.md:2040`) prints only row, line and posting IDs, so it adds no path for memo text into a comment.
- **Money, privacy, model output, ledger writes.** Not touched: no amount path, log, model request or write path changes.

Known and already settled, recorded here for the severity only, not raised again:

- **High once built** (the scale's "a row is booked twice"), not reachable today. `v1.md:1134` and `v1.md:3345` state three ways in which an older review's `a` can still book a line beside an unchanged entry: an account typed over, an entry confirmed with `m`, and a row marked `s` or `x`. The input is the user's own older review file, with no attacker needed; C238's first review, saved after the `open` directive is changed back, shows each. The text describes them accurately, does not call the list complete, and says the first is the usual route today (`v1.md:3410`). Sign-off sent them to a follow-up before #299. `decide` refuses every decision on a candidate line until then (`src/autobook/pipeline/decide.py:715`). The text names no issue number for that follow-up, so the order "before #299" rests on this prose and the hand-over alone.

Test coverage: the cases cover the hostile paths above, not only the friendly one. None is executable yet. C4-verify exits 77 because the patch ships no test (`gate-logs/C4-verify.log`), which sign-off accepted; I ran no reproducer, since there is no code to run it against.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] C1 Spec — Confirm prior-art coverage for both changed paths before sign-off. The brief records a by-path search identifying merged PR #291 and finding no closed-unmerged work on the disputed spec passage. The disposable checkout has one commit and no remote, and the brief gives no separate result for the architecture path (`brief.md:36`, `docs/design/architecture/05-building-block-view.md:1830`).
- [x] C4 Verification (red→green) — Sign off on specification-level evidence for this docs cycle. Stash and restore gave text-probe exits 1→0, local spelling and docs passed, and frozen CI passed. The bundle verifier exited 77 as expected, and executable review-to-apply conformance depends on #299 and #46 (`gate-logs/C4-ci.log:137`, `gate-logs/C4-verify.log:10`, `docs/design/specs/review-file/v1.md:3390`).
- [x] T5 Judgment — Qualify C231 and the R12 `(none)` example so the promised create or queue applies to eligible accounts. A synthetic EUR row with a typed GBP-only expense account was refused by the parser, although the example promises a booking with any account outside assets and liabilities (`docs/design/specs/review-file/v1.md:2040`, `docs/design/specs/review-file/v1.md:2823`, `src/autobook/pipeline/review_parser.py:860`).
- [x] Validation — fitness-to-purpose — Confirm the offered-match warning makes the user’s choice between confirming the displayed entry and creating a booking clear enough for sign-off, with the three older-review routes documented for the agreed follow-up before #299 (`docs/design/specs/review-file/v1.md:1380`, `docs/design/specs/review-file/v1.md:3345`, `brief.md:135`).
- [x] **Low. In C231's own setup, the comment tells the user that typing one of their own accounts only queues the row, but the most likely account makes the whole file exit 5** (`docs/design/specs/review-file/v1.md:1428-1433`, C231 at `:2823`, example wording at `:2040`).
- [x] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/architecture/05-building-block-view.md docs/design/specs/review-file/v1.md)
- [x] **Criterion 4 gives a reason that is false for `applied` rows.** It has R4, *A `search` match not shown as the proposal*, say that an `a` "would now create a booking the user did not ask for". That passage covers `pending`, `approved` **or `applied`** rows (`v1.md:1130-1137`). On an `applied` row, `a` as a create still exits 5 through the decide table, not G3 (`v1.md:836`, C150, C152), with or without the new exception. The brief should limit the new reason to `pending` and `approved` rows and keep the `applied` reason for this ground too. Otherwise Do is told to write a contradiction into R4.
- [x] **Two branches of the new rule have no case.** Criterion 1 fixes the outcome where an offered line "stands for several identical entries", and "every line that does" fixes it where several lines hold the recorded identity. Criterion 5 (a) to (c) covers neither. Both are reachable: C127 is the identical-copy situation and C226 the copied-`autobook-id` one, each with `fx_offered` `false`. An implementation conforms when its tests cover every case (`v1.md:1854-1855`), so #299 could get either branch wrong and still conform. The mixed situation (one line with the identity offered, another not), where G3 must still refuse, has no case either. Add cases, or say why none is needed. The brief reserves only C230 to C232, so check that the ID range is wide enough.
- [x] **The rule does not say what a stale review does to a later confirm.** Criterion 1 decides from "the review record itself" plus the row's state in staging. Suppose review F shows the entry as offered. The user then undoes the edit, takes a new review and confirms the match with `a`, so the row is `approved` with a `search` match of the same identity. Saving F with `a` now passes the exception and clears that confirm; today G3 refuses it. C168 (`v1.md:2460`) refuses a comparable older review over a later confirm. The table does let a later `a` replace other decisions (C122, C126), so accepting may be right, but it is a behaviour change the brief neither names nor covers. State the intended outcome.
- [x] **Case (b) is under-specified and can yield a different outcome than "accepted".** It changes the `open` of the entry's counterpart so that the gate would hold the entry's postings, but never says what destination is proposed for the row itself. If the row proposes that same account, the gate also applies to the row's own postings. The row is then a no-create row, where `a` aborts (R6), or a queued one under `full`, where `a` with the account unchanged can abort (C107, `v1.md:2429`). The case must name a different proposed destination that passes the gate. It should also say which `open` it means: with none of the currencies the line's, the gate holds the row back, while "several including the line's" only queues it (`0005:1227-1236`).
- [x] **Case (a) does not mention the second screen.** The entry is one Autobook created from another account's line, with a posting in this account in the line's currency and of the same sign. §7's amount-independent transfer screen therefore finds it too (`0005:1376-1403`), and an entry two screens found is recorded in both members of `shown` (`v1.md:569`, C10). "The approved create with its `shown` set" should require the entry in `shown.transfer` as well as `shown.exact`. C106, which the brief tells Do to mirror, uses a hand-written entry and lists only `shown.exact`, so copying its form would give a wrong expected record.
- [x] **Criterion 6 misses the case lists of other table cells.** It names only the `create` cell. Criterion 5 also asks for "saved as written" from a `pending` and an `approved` row, and for `m` as a chosen match. Those outcomes belong to the two `keep`/`omitted` cells and the `match` cell (`v1.md:809-810` and the `pending`, `approved`, `skipped`, `rejected` / `match` row), whose lists already carry the sibling cases C127 and C225, and C223 and C224. As the brief claims to list every passage, Do can meet it literally and leave those lists incomplete.
- [x] **The patch creates a spec/code divergence that nothing records.** The brief says code is out of scope because `decide` refuses files with candidate lines. But `src/autobook/pipeline/decide.py:266-268` already implements G3 without the exception ("a create over a match the review did not show as proposed"), and `docs/design/architecture/05-building-block-view.md` says that where the code differs from the specification, its *Open questions* say so. Removing the *Left open* bullet removes the only text on this point. The blanket refusal (`decide.py:636-648`) hides the difference today, so this is not a live bug. The brief should still have Do record that the code lags until #299, or name `decide.py:266-268` in the hand-over to #299.
- [x] `docs/design/specs/review-file/v1.md:1080-1092`, C234 (`v1.md:2696`): the brief's open question 2, whether an older review may replace a later confirm, was put to sign-off on a premise the code contradicts. The brief says an `open` that adds a currency "only queues", so it does not hold the postings back. As built, it does withhold the match (finding above). Please decide between two options: accept the remaining double booking, which needs the user to type `a` on an old review after confirming in a newer one, or make G3 refuse the `a` where the row was decided after that review. If "destination currency unknown" is not meant to count as "hold back" for a candidate, then the code and its test are wrong and 0005 §7 should say so.
- [x] `gate-logs/C4-verify.log`: there is no executable red→green proof. The gate exited 77 because the patch ships no test, as the brief expected. C4-ci passing shows only that existing tests, spelling and links are intact. It does not show that C230 to C236 are right, because `decide` refuses every file with a candidate line today (`src/autobook/pipeline/decide.py:710-719`). The cases stay unproven until #299, and C236 until #46.
- [x] **Low** (the outcome, a line booked twice, is on the High scale; rated down because the user must save the `a` themselves on a review that shows the entry, and neither the exception nor the writer is built). `docs/design/specs/review-file/v1.md:3186-3194`, with the rule at `:1086-1092`: G3's exception is safe for an offer that came from the *configuration* only once the version gate (#46) exists, but nothing orders #299, which builds the exception, after #46.
- [x] C5 Causal adequacy — Decide whether an older review may replace a later confirmation when restoring a non-source account’s `open` directive leaves both the candidate fingerprint and version tuple unchanged. C238 can then book a second entry for the same movement (`docs/design/specs/review-file/v1.md:1097`, `docs/design/specs/review-file/v1.md:2715`).
- [x] T5 Judgment — Confirm the affected path has no competing merged or rejected work before landing. The brief records a path search, names merged PR #291, and reports no open or closed-unmerged overlap on this point. The target contains only the synthetic base commit, so the search results could not be independently confirmed (`brief.md:36`).
- [x] **C238 accepts a path that books the line beside its entry, which the brief's criterion 2 did not foresee** (`v1.md:1095-1103`, `v1.md:2715`, `v1.md:3205-3214`). Criterion 2 accepts an older review because "It books nothing twice". The patch shows that this fails where the offer came from the `open` directive of an unimported account and that change was undone. It then accepts the outcome.
- [x] **Accept or refuse a later double booking from an older review (outcome on the High scale, "a row is booked twice"; I rate it Low because the user must type the `a` on a line that shows the entry).** `docs/design/specs/review-file/v1.md:1097`, `:2715` (C238), `:3205` (question 57).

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
- Plan advisory: 7 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
- #299 / v1.md R4, R12, C231: the offered-match comment must say that a typed account which doesn't allow the row's currency, or which the FX-leg gate excludes, refuses the file (exit 5).
- File the follow-up for the older-review double-booking gaps before #299: the three in question 57, plus `?` after a create or an `m`.
