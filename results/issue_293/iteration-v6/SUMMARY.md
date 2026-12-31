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

Review of #293, which specifies when `a` declines a displayed §7 FX match and creates a booking over the candidates shown.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | Proposal 0005 gives the user a way to decline a displayed FX candidate and approve a create over the shown set. The brief defines which recorded matches qualify and retains the stale-review safeguards (docs/design/proposals/draft/0005-beancount-ledger.md:1298, docs/design/specs/review-file/v1.md:1056). |
| C2 Reproduction (red pre-fix) | PASS | Stashing the patch reproduced the conflict: base G3 refused the §7 decline, the issue was explicitly left open, and C230 was absent (base docs/design/specs/review-file/v1.md:1022 and :3140, docs/design/proposals/draft/0005-beancount-ledger.md:1309). |
| C3 Change | NEEDS-HUMAN | Confirm merged and closed or rejected work was checked for the architecture file as well. The brief records the path search for the specification, including merged PR #291 and no overlapping unmerged work, and the disposable copy has only one synthetic commit (brief.md:36, docs/design/architecture/05-building-block-view.md:1830). |
| C4 Verification (red→green) | NEEDS-HUMAN | Decide whether specification evidence suffices for sign-off. The stashed text probe went red→green, spelling and docs passed locally, and frozen CI reports 4,179 passing tests. The bundle verifier exited 77 as expected for this docs-only change, and executable review-to-apply coverage awaits #299 and #46 (gate-logs/C4-ci.log:137, gate-logs/C4-verify.log:10, docs/design/specs/review-file/v1.md:3321). |
| C5 Causal adequacy | NEEDS-HUMAN | Decide whether explicit decline may release a provisional match while the documented typed-over-account and post-`decide` paths can still book beside an existing entry. G3 addresses the whole-file refusal at the decision point, including stale offers for unchanged entries (docs/design/specs/review-file/v1.md:1078 and :3281). |
| T1 Structure | PASS | C230–C239 are unique and indexed under R4. C107, C127, C129, C150, C168 and C225 are byte-identical to the base, so the existing boundary cases remain available as conformance checks (docs/design/specs/review-file/v1.md:2136 and :2782). |
| T2 Shape | PASS | The rule uses the existing identity, fingerprint and offer fields, and the comment is advisory text. The threat-model gate found no security-relevant path touched (docs/design/specs/review-file/v1.md:1059 and :1409, gate-logs/T2-threat-model.log:10). |
| T3 Runtime | N/A | The patch only changes documentation. The test-environment gate found no dependency, test module or test environment change, and question 58 records the future runtime work (gate-logs/C4-testenv-collect.log:10, docs/design/specs/review-file/v1.md:3321). |
| T4 Contribution | N/A | The contribution gate deferred because the PR description was absent by design. Its substantive audit runs at publish (gate-logs/T4-contribution.log:10). |
| T5 Judgment | NEEDS-HUMAN [impl] | Make the new warning usable with a pre-marked `u` on settlement evidence. Following either advertised action as written aborts the whole review unless the user clears that mark (docs/design/specs/review-file/v1.md:1385, :1399 and :1468, src/autobook/pipeline/review_parser.py:789 and :812). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether the approval workflow should let a deliberate decline supersede a later confirmation when a changed fingerprint will queue the create, as in C234, and whether the warning makes the distinction between `a` and `m` clear enough for users (brief.md:47, docs/design/specs/review-file/v1.md:2786 and :1999). |

### Warning and conformance case

Use an offered `search` match under `full` with settlement evidence, as in C239 with the separate evidence entry and retained judgment from C108. R5 pre-marks that entry `u` on the next review. In the target parser, keeping `?` with that `u` decoded as keep. Changing the row to `a` returned “`a` with `u`”, and marking the offered match `m` returned “`m` goes with no other decision”. With the `u` cleared, the parser decoded create and match respectively. Have the warning tell the user to clear pre-marked `u` before using either action, and add this variant to an existing conformance case (docs/design/specs/review-file/v1.md:2710 and :2791, src/autobook/pipeline/review_parser.py:778).

### Verification details

- The stash probe found the old open question and no C230 or G3 exception on the base, then C230 and the exception with the old question removed after stash pop. The restored tracked diff matched exactly. The checkout accepted the reverse applicability check for the supplied patch.
- Local `nox -s typos docs` passed. The docs scan reported 232 relative links across 46 files with zero broken, and a separate probe resolved all seven relative reference labels added in the diff to their heading fragments. Full local `nox -s gate` could not install its dependencies in the offline sandbox, and the local CLI tests stopped at the missing Beancount import. The frozen run completed all eight sessions, including spelling and docs (gate-logs/C4-ci.log:150 and :167).
- The FX-gate probe held C231/C236's unchanged H when the source listed EUR and GBP, and passed it with EUR alone. It held C238's unchanged H with either a multi-currency or unrestricted `open` and passed it with EUR alone. That exercises the existing gate in isolation. Current `decide` refuses candidate-bearing input before it can record these decisions (src/autobook/pipeline/fx_gate.py:94, src/autobook/pipeline/decide.py:710).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 293, iteration 5 patch

Paths are in the target. `v1.md` is `docs/design/specs/review-file/v1.md` and `0005` is
`docs/design/proposals/draft/0005-beancount-ledger.md`.

**Result:** the core rule (G3's exception with its three conditions) was not refuted. I found
two narrow false statements in the new text, one question about its practical effect, and one
nit.

## Findings

- NEEDS-HUMAN [human] — **With `propose` as built, the exception and its third condition almost
  never apply, and the known gap is the normal path.** `v1.md:3332-3335` says that `propose`
  stores no account for a row it matches, so the row shows `(none)`. The source agrees:
  `src/autobook/pipeline/disposition.py:399-407` sets `matched_entry` and `match_source`, and no
  account.
  - On such a row, `a` as written aborts (R11). `a` with an account typed in is "typed over",
    so G3 does not reach it, with or without this patch (C129, C231).
  - So the double booking that round 4 decided to refuse in C238 is accepted. The older review
    shows `(none)`, the user has to type `Ausgaben:Sonstiges`, G3 is skipped, and `apply` can
    book the line beside H.
  - Question 57 (`v1.md:3302-3312`) presents this only as a user changing one expense account to
    another. Question 58 states the `(none)` fact but does not connect it to that gap. It also
    says #299 "builds both", meaning the comment and the exception, not the stored account.
  - To decide: should #299, or a prerequisite of it, make `propose` store the classified account
    on a matched row? If not, is the typed-over gap still acceptable as a follow-up?
- NEEDS-HUMAN [impl] — **"G3 refuses an `a` with the account unchanged, and the confirm stays"
  is false where the user confirmed with `m`** (`v1.md:1121-1126`; also `v1.md:3284-3287`). Low
  severity: only the text is wrong, and `chosen` matches are out of the brief's scope. G3 judges
  only a row whose match is `search` (`v1.md:1040-1046`). Failing case, from C238's setup:
  1. While the directive names EUR and GBP, save the first review with `m` on H. The row is then
     `approved` with a `chosen` match.
  2. Change the directive back to EUR alone. A new review pre-marks that `m`; save it as written.
  3. Save the first review with `a`, the account unchanged.

  G3 does not reach the row, so the table records a create that replaces the match, as in C126.
  H still has the fingerprint shown, so `apply` can book the line beside it. Question 57 names
  only the typed-over account as a gap. Fix: limit the sentence to a match that is still
  `search`, and name this second route in question 57. No rule needs to change.
- NEEDS-HUMAN [impl] — **On a trade line without an account, the required comment recommends an
  edit the parser always refuses** (`v1.md:1395-1397`; example wording in R12's table, "`a needs
  an account first and then books the line again`"). Low severity: it needs a rare combination.
  - A trade line whose active clearing account is not open on the line's date shows `(none)`,
    and `a` on it aborts (`0005:3527-3530`). If its `search` match is an offered one, for example
    because the entry gained GBP, it is an "other such row" here. The comment MUST then say that
    `a` works once an account is given.
  - A trade line's account is fixed, and typing one over it exits 5 at every status
    (`v1.md:1906`, C344 at `v1.md:2835`). No `a` can succeed on that row.
  - This is the same class of error as point 2 of the last sign-off. Fix: except a recognised
    trade line, where the comment should say only that the row cannot be created, and how `m`
    confirms the entry.
- Nit, not worth a rebuild alone: the decide table's *Cases* column is incomplete for the new
  cases. The `confirm` cell (`v1.md:850`) omits C234, C236 and C238, each of which records a
  confirm. The `applied` cell for another decision omits C230, whose `applied` variant exits 5.
  The brief's criterion 6 named only the `create`, `keep`/`omitted` and `match` cells.

## Evidence re-checked

- **Red→green by text holds.** On the base, `grep -c C230` prints 0 and the *Left open* bullet is
  present. With the patch, C230 is present and the bullet is gone. The target's diff is identical
  to `patch.diff`.
- **Docs checks re-run here:** `lint_docs` OK, `docs_links` 0 broken of 232, `typos` clean on both
  changed files, and every link reference in `v1.md` is defined. I did not re-run the full
  `nox -s gate`; `gate-logs/C4-ci.log` shows it passing (4179 tests).
- **What the green gate proves:** only that the docs are well formed and nothing else broke. No
  test exercises C230 to C239. C4-verify's exit 77 is expected for a docs-only patch, so it is not
  a finding.

## Attempted to refute, could not

- **C234, an undone edit of the entry.** The fingerprint covers date, flag, payee, narration,
  tags, links and postings (`0005:3575` on), so `apply` sees a changed candidate set and queues
  the row.
- **C233's seven copies,** against R2, G2 and the three conditions, including the copy of kind `e`
  and the one outside the match window. The outcomes are consistent.
- **C231 with a possible FX leg.** Typing over the account removes a destination search, so
  Edited is `yes` and nothing is created. That agrees with R3 and `0005:1294-1297`.
- **C239 and R1's `u` wording.** `v1.md:401-406` agrees with stage 1 and with R5's "`a` with `u`
  MUST abort, except in R1's case".
- **R12's claim that the offered-match comment never stands with items 6 or 8.** A held match is
  always `chosen`, and the no-create and evidence-only offers take no `a`.
- **C127, C129, C168 and C225.** The patch does not change their text.

<!-- pdca:leaf-complete -->

### Advisory — security-review

Attacker-reachable inputs this diff touches: the review file as handed back (threat model, *Where untrusted input enters*, 5), and the ledger's other writers and the source configuration (item 4), whose changes decide when G3's exception applies. The patch changes specification text only. No code path changes, so the findings are against the design that #299 will build.

## Findings

- NEEDS-HUMAN [human] — **High by outcome (a row is booked twice); the gap is disclosed, its reach is understated.** `docs/design/specs/review-file/v1.md:3302-3313` (question 57), `:3333-3336` (question 58), `:1133-1137` (G3).
  - **Input and who controls it:** an older review file, saved by the user after an `open` directive was changed and changed back. No attacker is needed.
  - **What goes wrong:** question 57 describes the `a` with a typed-over account as one route around G3's third condition. As built it is the only route to a create on such a row. `propose` stores no account for a row it matches (`src/autobook/pipeline/disposition.py:398-407`), so the row shows `(none)`, an untouched `a` aborts (R11), and every `a` that creates has a typed account, which G3 does not reach. The third condition, added to stop C238's double booking, therefore stops nothing until `propose` stores an account for matched rows. Question 58 gives the pieces, but does not draw this conclusion.
  - **Concrete input:** C238's setup with the account as `propose` leaves it, `(none)`. Write the first review while `Aktiva:Bank:Sparbuch` names EUR and GBP. Change the directive back to EUR alone, take a new review and confirm H. Then save the first review with `a` on `Q7M2XB` and `Ausgaben:Sonstiges` typed over `(none)`. By C129 and C231 this is an approved create that replaces the confirm. H still has the fingerprint shown, so `apply` books the line beside it. The version gate does not help, since an `open` directive is not in the version tuple.
  - **Decision:** the last sign-off chose to state this gap and not to close it here, and the patch does that. What is left to decide is whether the follow-up (G3 reaching a typed-over account, or `propose` storing the account) must land before or with #299. Mitigation: the user types both the `a` and the account, under a comment that says `a` then books the line again.

- **Low (completeness of a disclosed gap; no decision needed).** `docs/design/specs/review-file/v1.md:3294-3300`.
  - **Input and who controls it:** the user's own change of the source configuration, undone between `decide` and `apply`.
  - **What goes wrong:** question 57 says a *hand-written* entry left without its line is later reported as unevidenced. It does not say what happens to an entry Autobook created from the other account's line, which is C230's G. 0005 §10.3 step 7 excludes such a counterpart posting from "unevidenced", and adds it to the expected balance where the days are covered and no line accounts for it. By my reading the closing-balance assertion can then pass with the transfer booked twice.
  - **Concrete input:** C231's configuration change, with C230's unedited G in place of H. Record the `a`, undo the change, then `apply`. The version gate (#46) should narrow this once built. One sentence in question 57 would make the statement complete.

## Checked, no finding

- **Forged or shifted rows.** The new comment (R4, *An offered match*; R12) has to carry only a line ID and fixed text. Neither the requirement nor the example wordings echo a memo, payee or account name. The parser takes nothing from it, and C230 tests the file with the comments deleted.
- **Trust in the file.** All three conditions of the exception use the review record, staging and the loaded ledger. `fx_offered` never comes from the file (C103).
- **Unapproved booking.** The row stays `?`, so a file saved unchanged creates nothing, from `pending` or from `approved` (C230). A create needs an `a` the user typed.
- **Double booking with the account unchanged.** Undoing an outside change is refused by G3 without relying on the version gate (C236, C238). Undoing an edit of the entry changes the fingerprint, so `apply` queues the create (C234). A deleted entry is refused by G4 (C234).
- **Copies that share an `autobook-id`.** C233 covers identical, differing, unoffered, kind `e`, no-longer-offered and out-of-window copies. The comment does not recommend an `m` that G2 would refuse.
- **Possible FX leg.** The comment does not say that `a` books the line where it aborts, and an account typed over there only queues the row (C231).
- **Coverage of the hostile path.** C232, C233, C235, C236 and C238 are refusal cases, so the cases are not limited to the friendly path. They are prose: C4-verify is unverifiable (exit 77), which the brief expects, and nothing here was confirmed by running it.
- **Privacy, money, ledger writes.** No new data leaves the machine, no float is introduced, and no write path changes. The case data is synthetic.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C3 Change — Confirm merged and closed or rejected work was checked for the architecture file as well. The brief records the path search for the specification, including merged PR #291 and no overlapping unmerged work, and the disposable copy has only one synthetic commit (brief.md:36, docs/design/architecture/05-building-block-view.md:1830).
- [ ] C4 Verification (red→green) — Decide whether specification evidence suffices for sign-off. The stashed text probe went red→green, spelling and docs passed locally, and frozen CI reports 4,179 passing tests. The bundle verifier exited 77 as expected for this docs-only change, and executable review-to-apply coverage awaits #299 and #46 (gate-logs/C4-ci.log:137, gate-logs/C4-verify.log:10, docs/design/specs/review-file/v1.md:3321).
- [ ] C5 Causal adequacy — Decide whether explicit decline may release a provisional match while the documented typed-over-account and post-`decide` paths can still book beside an existing entry. G3 addresses the whole-file refusal at the decision point, including stale offers for unchanged entries (docs/design/specs/review-file/v1.md:1078 and :3281).
- [ ] T5 Judgment — Make the new warning usable with a pre-marked `u` on settlement evidence. Following either advertised action as written aborts the whole review unless the user clears that mark (docs/design/specs/review-file/v1.md:1385, :1399 and :1468, src/autobook/pipeline/review_parser.py:789 and :812).
- [ ] Validation — fitness-to-purpose — Decide whether the approval workflow should let a deliberate decline supersede a later confirmation when a changed fingerprint will queue the create, as in C234, and whether the warning makes the distinction between `a` and `m` clear enough for users (brief.md:47, docs/design/specs/review-file/v1.md:2786 and :1999).
- [ ] **With `propose` as built, the exception and its third condition almost never apply, and the known gap is the normal path.** `v1.md:3332-3335` says that `propose` stores no account for a row it matches, so the row shows `(none)`. The source agrees: `src/autobook/pipeline/disposition.py:399-407` sets `matched_entry` and `match_source`, and no account.
- [ ] **"G3 refuses an `a` with the account unchanged, and the confirm stays" is false where the user confirmed with `m`** (`v1.md:1121-1126`; also `v1.md:3284-3287`). Low severity: only the text is wrong, and `chosen` matches are out of the brief's scope. G3 judges only a row whose match is `search` (`v1.md:1040-1046`). Failing case, from C238's setup:
- [ ] **On a trade line without an account, the required comment recommends an edit the parser always refuses** (`v1.md:1395-1397`; example wording in R12's table, "`a needs an account first and then books the line again`"). Low severity: it needs a rare combination.
- [ ] **High by outcome (a row is booked twice); the gap is disclosed, its reach is understated.** `docs/design/specs/review-file/v1.md:3302-3313` (question 57), `:3333-3336` (question 58), `:1133-1137` (G3).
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
- Iteration delta (if iterating): Keep G3's exception, its three conditions and cases C230 to C239: the core rule was not refuted. Start from this attempt's patch.diff and change only the points below. Do not redesign the rest. The ID range C230 to C239 is used up, so put new outcomes into the existing cases. 1. The comment of an offered match (R4, v1.md:1385-1402, and R12's example wordings) was fixed one case at a time and still recommends edits that are refused. State the general rule: the comment must never recommend an edit that `decide` refuses. Two instances to cover: - Where the review pre-marks a `u` on the row (R5), both `a` and `m` are refused while it stands (review_parser.py, `_check_u` and `_check_m`). The comment says to clear that `u` first. Add the variant to C239. - On a recognised trade line that shows `(none)`, the account is fixed and typing one over it exits 5 (v1.md:1906, C344). The comment says that the row cannot be created as shown, and how `m` confirms the entry; it does not say that `a` works once an account is given. Add it to an existing case. 2. G3's "An older review" (v1.md:1121-1137) and question 57: limit "G3 refuses the `a`, and the confirm stays" to a match that is still `search`. Where the user confirmed the entry with `m`, the match is `chosen`, G3 does not reach the row, and the older review's `a` can book the line beside the entry. Name this in question 57 as a second known gap. Change no rule. 3. Questions 57 and 58: say plainly that `propose` stores no account on a row it matches (disposition.py:399-407), so the row shows `(none)`, the user has to type an account, and the typed-over gap is the usual route today, not a corner case. It stays open here, for a follow-up before or with #299. Name that in the hand-over to #299 in build-notes.md. 4. Complete the Cases column of the decide table: the `confirm` cell lacks C234, C236 and C238; the `applied` cell for another decision lacks C230. Docs only, with no executable test, is not a reason to rebuild: C4-verify exit 77 is expected, and #299 builds and tests the cases.
- By / date: Eduard Ralph / 2026-12-26

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 7 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
