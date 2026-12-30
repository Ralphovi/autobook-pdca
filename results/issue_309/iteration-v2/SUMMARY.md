# Result — issue 309 / own-entry-dash-keeps-judgement

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: The review-file specification lets a review file that is saved unchanged end an "unrelated" judgement. Under an `unverified` row, `review-file` writes `-` on a line that holds the row's own entry even where the judgement in force covers that line, because `u` aborts there. R5 promises "Such a `-` ends no coverage" (`v1.md:1260`), but then has `decide` pick out these lines by "the own entry the row has under the writer lock, as L4 does (C212)" (`v1.md:1260-1262`). If that entry can no longer be located when the file is saved, no line is picked out. The `-` falls under R5's ordinary replacement ("the judgement then covers an entry on a judgement line exactly where its line is marked `u` in this file", `v1.md:1224-1228`) and ends the coverage. L4 does not stop it, because the line carries no `u`. Example: the last review of C212 (`v1.md:2491`), saved as written after the user has deleted T and its copy. The rule below also decides a second file, on purpose: C192's last file with its `u` cleared, saved after the loss (*Notes for Do*). Only a `null` `held_match` is affected: where it names a line with `chosen`, R5 already goes by the review record (`v1.md:1228-1234`).
- Success criterion: `v1.md` states the rule below, two new cases show it, and the checks give the stated results.
  1. **The rule, in R5 (*Under an `unverified` row*).** Under a row that is `unverified` under the writer lock, a `-` ends no coverage on a line whose recorded `entries` (R3) hold the identity of the row's own entry, **whether or not that entry can still be located in the loaded ledger**. That identity comes from staging: `matched_entry` where `match_source` is `chosen`, the row's proposal ID for a create (L4's definition, `v1.md:856-860`). `decide` compares it with the review record the file's header names. The rule holds however the entry was lost: deleted, edited (hand-written), or its `autobook-id` removed or changed.
  2. **Nothing else is protected.** Every other line of such a row keeps R5's rules, also after the own entry is lost. A `u` that `review-file` wrote on another line and the user clears still ends that coverage (C195, U7).
  3. **L4 refuses exactly the files it refuses today.** Where the own entry is lost, `u` still aborts on every line the judgement does not cover entirely (C195, C196). No word of L4 is removed or changed. L4 may gain one sentence that points to R5 and states no rule of its own; R5 no longer says that `decide` finds these lines "as L4 does". Check (d) shows the first part; the reviewer reads the added sentence.
  4. **Case C213** (R5), continuing C212 after its last review was written (one line for T and its copy, `-`, `held_match` `null`, the judgement covering both):
     - the user deletes T and the copy, and that review is saved as written: accepted, nothing is recorded, the judgement still covers both and stays in the review record that holds it;
     - then the user puts both back unchanged. A review written now shows `-` on their line, as in C212. Saved with `x` on `3b5d7f`: accepted, `rejected`, and the judgement still covers both, now in that review's record. The next review has the offer `evidence_only` and `u` on their line. This step shows why the rule matters: without it the judgement would be gone, and that line would read `-`;
     - instead of the deletion, the user edits the narration of both: accepted, nothing is recorded, the judgement stays as it is;
     - instead, in a variant in which Autobook created T, so that `3b5d7f`'s `matched_entry` is T's `autobook-id` and the copy carries it too: the user takes the `autobook-id` off both: the same outcome. For how T can be such an entry, see *Notes for Do*;
     - instead, after the deletion, C192's last file with its `u` cleared: accepted, nothing is recorded, as in C212 while T was there.

     The case names what is compared: the row's `unrelated` in the review record that holds it, unchanged with both entries and their count. While the entries are gone, the judgement defers or permits nothing, so nothing else shows the difference. The case also says why losing only one of the two shows nothing: T and its copy share one identity, which the other still resolves.
  5. **Case C214** (R5), the same loss in a file that also carries a `u`, so that `decide` does write a judgement. A variant of C212: after T is reapproved, the user adds the copy again and books by hand a small fee from the row's settlement account, in its window (kind `e`, settlement evidence). A review written then, with `u` on the fee's line, is recorded. The next review shows `-` on the line of T and its copy, and `u` on the fee's. The user then deletes T and the copy. That review saved as written: accepted, the judgement still covers T, the copy and the fee, now in that review's record. Instead, with the fee's `u` cleared: accepted, the judgement covers T and the copy only.
  6. **The lists.** The decide table's row for `unverified` with `keep`, `omitted` (`v1.md:823`) names C213 and C214 among its cases, its row for `unverified` with `reject` (`v1.md:827`) names C213, and *Conformance* reads "C210 to C214" (`v1.md:1866`).
  7. **Checks.** `B` is the base's `v1.md`, `V` the patched one. Run (a) to (d) from the harness root and put their output in `build-notes.md`:
     - (a) `grep -cE '^\| C21[34] \| R5 \|' V` prints 2.
     - (b) `python3 -I results/issue_199/check-decision-table.py V`, and `python3 -I results/issue_199/check-table-ownership.py --diff B V --own Status=unverified`, and the same with `--own Status=pending`, all exit 0: no outcome of the table changes.
     - (c) The freeze below (*Notes for Do*) prints nothing.
     - (d) The L4 check (*Notes for Do*) prints nothing.
     - (e) `nox -s gate` passes. The patch changes `v1.md` and no other file.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: Which `-` marks under an `unverified` row end the coverage of an "unrelated" judgement, once the row's own entry can no longer be located. This includes, as a deliberate extension of the issue, a `-` the user made by clearing a `u` on that line: C212 already ignores it while the entry is there. / out of scope: when `u` is refused (L4's outcomes); the other gap PR #306 lists, that L4 can accept `u` on the own entry after it is edited, or after its `autobook-id` or an edit is restored; `search` matches, which are not an own entry (question 53); a new member in the review record or any other change to R3's shape; the accepted limit of question 54; code (`decide` refuses every file with a `u` today, `src/autobook/pipeline/decide.py:641`); proposal 0005.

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

Review of issue #309, which fixes the review-file specification so saving a dash on an unverified row’s own-entry line preserves the existing unrelated judgement after that entry is lost.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Approve the `s`-and-record-readback criterion for C213 and the corresponding freeze exception. The brief calls for `x` followed by an `evidence_only` review. This base reserves rejection for `resolve --reject` and has withdrawn that offer. `docs/design/specs/review-file/v1.md:159`, `docs/design/specs/review-file/v1.md:1545`, `docs/design/specs/review-file/v1.md:2836` |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, deleting both copies in C212 removes the live identity used by the exception. The ordinary replacement rule then ends coverage on the saved dash. The pre-fix case count was 0. Base `docs/design/specs/review-file/v1.md:1494`; `docs/design/specs/review-file/v1.md:1459` |
| C3 Change | PASS | The patch confines the new protection to the draft specification and preserves the ability to withdraw unrelated coverage on other lines. The exact L4 comparison was clean, and the sole freeze difference was the C213 reference on the existing skip row. `docs/design/specs/review-file/v1.md:859`, `docs/design/specs/review-file/v1.md:894`, `docs/design/specs/review-file/v1.md:1504` |
| C4 Verification (red→green) | NEEDS-HUMAN | Decide whether the specification trace and independent table comparison suffice for sign-off. The case count went 0→2 and the frozen CI gate passed, while the behavioral gate exited 77 and the two named table validators were absent from the bundle. `docs/design/specs/review-file/v1.md:2836`, `gate-logs/C4-ci.log:177`, `gate-logs/C4-verify.log:10`, `brief.md:26` |
| C5 Causal adequacy | PASS | A saved review retains the identity that establishes which dash was forced even after the ledger stops resolving it. C213 preserves the covered multiset, and C214 distinguishes that preservation from clearing the fee’s judgement. `docs/design/specs/review-file/v1.md:626`, `docs/design/specs/review-file/v1.md:1494`, `docs/design/specs/review-file/v1.md:2837` |
| T1 Structure | PASS | R5 governs judgement replacement and L4 governs refusal. All 29 decision-table selectors and outcomes matched the base, and the retained L4 rules still account for C195 and C196. `docs/design/specs/review-file/v1.md:843`, `docs/design/specs/review-file/v1.md:894`, `docs/design/specs/review-file/v1.md:2823` |
| T2 Shape | PASS | The existing identity, fingerprint and count fields suffice for the rule and both synthetic cases. The threat-model gate found no security-relevant path touched. `docs/design/specs/review-file/v1.md:584`, `docs/design/specs/review-file/v1.md:626`, `gate-logs/T2-threat-model.log:10` |
| T3 Runtime | N/A | This is a draft-specification change. The runtime still defers recording `u` to #127, and the test-environment gate found no dependency or test file change to collect. `src/autobook/pipeline/decide.py:1009`, `gate-logs/C4-testenv-collect.log:10` |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The substantive audit runs at publish. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN | Confirm the affected-path prior-art search is current before sign-off. The brief records PR #306 and a search of closed-unmerged work. The supplied target has one synthetic commit and no remote to verify the merge history or closed work. `brief.md:42`, `docs/design/specs/review-file/v1.md:2835` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether clearing a previously written `u` should preserve coverage on the own-entry line while the row is unverified, and whether the rule may cover the row’s own create without a dedicated case. The saved marks cannot distinguish that edit from a generated dash, and C213’s ID-removal variant exercises a chosen match. `docs/design/specs/review-file/v1.md:1499`, `docs/design/specs/review-file/v1.md:2836`, `brief.md:50` |

### Independent checks and evidence

- The target carried the patch on source snapshot `66bd794`, while the brief’s line references start from `57a9443`. I stashed the patch, checked the base rule and counted cases, then restored it and confirmed the working diff matched the supplied patch. The literal freeze exited 1 solely because it excludes a `reject` case reference and the current table adds C213 to `skip`. L4 was identical in full. An independent comparison found 29 unique selector tuples with identical outcomes and two case-reference changes. Both named issue #199 validator scripts were absent from the supplied inputs.
- `nox -s typos docs` passed on both sides. The full local gate passed both sessions and reported failures in sessions whose dependencies pip could not obtain, including Ruff, mypy, pytest and hatchling. The frozen full gate ran all eight sessions and reported 4,676 tests passed with 15 deselected. The frozen behavioral gate reported exit 77 for a docs-only patch, and the test-environment row reported a path-based skip. `gate-logs/C4-ci.log:147`, `gate-logs/C4-ci.log:177`, `gate-logs/C4-verify.log:10`, `gate-logs/C4-testenv-collect.log:10`
- The specification trace gives C213’s two covered occurrences on one recorded line. After deletion, the base drops both. Patched R5 keeps both in the original record. After restoration, the displayed dash looks the same either way, so the distinguishing check is to save `s` and inspect the new record for the same identity, fingerprint and count of 2. C191 supplies the precedent for recording the retained judgement on `s`. For C214, with the fee’s `u` kept, all three occurrences are covered in the new record. With that `u` cleared, only the two own-entry occurrences remain covered. L4 still admits the kept `u` because the fee line is entirely covered. The Autobook-ID variant orders the same-date rows so `3b5d7f` gets the released claim first. `docs/design/specs/review-file/v1.md:899`, `docs/design/specs/review-file/v1.md:2819`, `docs/design/specs/review-file/v1.md:2836`, `docs/design/specs/review-file/v1.md:2837`, `src/autobook/pipeline/correlator.py:158`

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 309 / own-entry-dash-keeps-judgement

**Result: I could not refute the rule or the outcomes of C213 and C214.** One point needs a human. The patch departs from the letter of the brief, because the base has changed since the brief was written.

`V` is the patched `docs/design/specs/review-file/v1.md` at `$PDCA_TARGET`. `B` is the same file at the target's `HEAD`. The evidence below is a reading of the text plus text comparisons, because no executable test exists for this patch.

## For the human

- NEEDS-HUMAN [human] — `docs/design/specs/review-file/v1.md:859`, `:2836` (C213): success criteria 4, 6 and 7(c) are not met as written, and the brief was not updated.
  - **Criterion 4** asks for `x` on `3b5d7f`, the outcome `rejected`, then a review with the offer `evidence_only` and a visible `u`. The base has withdrawn both `x` on a row line (`v1.md:1735`) and `evidence_only` (`v1.md:159`), so C213 uses `s` instead.
  - **Criterion 6** asks for C213 on the `unverified` / `reject` row. That row no longer exists, so C213 is on the `skip` row (`:859`).
  - **Check (c)** should print nothing. I ran it, and it prints that one `skip` row. Only its case list differs.
  - **What is lost:** the brief wanted a later review to show the kept judgement as a `u`. With `s`, the difference shows only in the row's `unrelated` in the review record. The substitution looks forced and correct to me. Please accept the weaker demonstration, or amend the brief.

## Notes, no action needed

- `docs/design/specs/review-file/v1.md:2836` (C213, `autobook-id` variant): the failing case from iteration 1 is closed, since the other line's proposal ID now sorts after `3b5d7f`'s.
  - The case cites §11.2 for the search and then gives the order "by post date and then proposal ID". §11.2 does not state that order (`docs/design/proposals/draft/0005-beancount-ledger.md:2876-2884`). It comes from `src/autobook/pipeline/correlator.py:158` and `:169`.
  - Today's `propose` leaves trade lines out of that search (`src/autobook/pipeline/disposition.py`, `to_search`), so the code cannot confirm the order for these two rows. This affects only how the variant is set up, not the rule or its outcome.
- `gate-logs/C4-verify.log`: exit 77 is expected for a docs-only patch and is not evidence either way. The green `C4-ci` row shows that formatting, typos and docs checks pass. It does not show that the rule is right.
- Check (b) was not run. Its scripts, under `results/issue_199/`, are not in my inputs. In their place I compared the decision-table rows of `B` and `V` without their case column, and they are identical. So no outcome cell changed, but the ownership script itself is unconfirmed here.

## What I tried to refute, and could not

- **Red on the base.** The base has `decide` find these lines by the own entry "as L4 does". L4 defines that entry as one present in the ledger (`v1.md:894-898`). After the loss no line is picked out, and the ordinary replacement rule ends the coverage. The defect is real on the base text. Check (a) gives 0 on `B` and 2 on `V`.
- **L4 changed by accident.** The brief's L4 check prints nothing, so no word of L4 was removed.
- **Too much protected.** A `-` on a line without the own entry still ends coverage after the loss (`v1.md:1504`). C195's U7 and the second half of C214 keep their outcomes.
- **A `search` match wrongly protected.** The identity is taken from `matched_entry` only where `match_source` is `chosen`, so C192's row before the reapproval is not reached.
- **A stale review misusing the rule.** `resolve` gives a rejected row a new revision, so an older file exits 3 (C48) before R5 applies.
- **C214 refused by L4.** After the deletion L4 aborts `u` on every line except those the judgement covers entirely. The fee's line is covered, so the file is accepted as the case says.
- **The C213 variant defeated by the settlement-screen exemption.** 0005 leaves an Autobook-created trade entry out of settlement evidence only if it still has its `applied_hash` and its `autobook-id` resolves to one entry (`0005-beancount-ledger.md:3698-3707`). When C192's judgement is made, the copy carries the same ID, so T is evidence and `u` is legal on its line.
- **Other cases changed.** Comparing all case rows of `B` and `V` shows only C213 and C214 added.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory): issue 309

**Attacker-reachable inputs touched:** two, in specification text only: the review file as handed back (threat model, *Where untrusted input enters*, item 5) and saves by the ledger's other writers (item 4). The patch changes only `docs/design/specs/review-file/v1.md`. No code, parser, writer, model adapter or paperless path changes.

**No finding.** This is a review by reading. The rule is not built, so there was nothing to run.

What I checked, against the threat model's severity scale:

- **Unapproved, wrong or double booking.** `docs/design/specs/review-file/v1.md:1494-1505` only decides whether a `-` ends an existing "unrelated" judgement. It approves nothing, and changes no status, match or claim. In the decision table only the case lists of two rows change (`v1.md:857`, `v1.md:859`), both still no-ops. L4 is not in the diff, so every `u` it refuses today is still refused.
- **Text or a file steering the rule.** The own entry's identity comes from staging, and the line's `entries` from the review record the header names (`v1.md:1499-1502`). Neither comes from memo text or from anything echoed in the file. A counterparty's memo cannot make a line count as the own entry.
- **A kept judgement hiding a wrong closing balance.** This is the one harmful direction, since a judgement ends a deferral.
  - It covers only the exact identity, fingerprint and count the user saw (`v1.md:1437-1440`; `docs/design/proposals/draft/0005-beancount-ledger.md:2053-2060`). An edited or replaced entry, or an extra copy, defers the assertion again. While the entries are gone, it permits nothing.
  - If the kept judgement is wrong and the entry really is the line's own, the line is subtracted as unapplied while its posting is in the ledger. By my reading the assertion then fails, which is loud, not a silent pass.
- **The protection reaching too far.** It is limited to lines that hold the own entry's identity. Clearing a `u` on any other line still ends that coverage, also after the loss (`v1.md:1504-1505`; C195, and C214 at `v1.md:2837`). If such a line also holds another entry, a review written after the loss no longer shows the own identity there, so the user can clear that entry's `u` as usual.
- **A cleared `u` on the own entry's line that withdraws nothing** (`v1.md:1502-1503`, C213). The brief states this extension and sends it to sign-off. It writes nothing to the ledger and has the limited effect described above, so I raise no separate security item.
- **Case coverage.** C213 and C214 cover the unfriendly paths: deletion, a narration edit, a removed `autobook-id`, restored entries, a cleared `u`, and a file that also carries a live `u`.
- **Privacy.** The new cases use synthetic accounts, amounts and IDs. No memo, IBAN, document or correspondent name is added.

C4-verify is unverifiable because the patch ships no test, as expected for a docs-only change. That is not a security finding.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Approve the `s`-and-record-readback criterion for C213 and the corresponding freeze exception. The brief calls for `x` followed by an `evidence_only` review. This base reserves rejection for `resolve --reject` and has withdrawn that offer. `docs/design/specs/review-file/v1.md:159`, `docs/design/specs/review-file/v1.md:1545`, `docs/design/specs/review-file/v1.md:2836`
- [ ] C4 Verification (red→green) — Decide whether the specification trace and independent table comparison suffice for sign-off. The case count went 0→2 and the frozen CI gate passed, while the behavioral gate exited 77 and the two named table validators were absent from the bundle. `docs/design/specs/review-file/v1.md:2836`, `gate-logs/C4-ci.log:177`, `gate-logs/C4-verify.log:10`, `brief.md:26`
- [ ] T5 Judgment — Confirm the affected-path prior-art search is current before sign-off. The brief records PR #306 and a search of closed-unmerged work. The supplied target has one synthetic commit and no remote to verify the merge history or closed work. `brief.md:42`, `docs/design/specs/review-file/v1.md:2835`
- [ ] Validation — fitness-to-purpose — Decide whether clearing a previously written `u` should preserve coverage on the own-entry line while the row is unverified, and whether the rule may cover the row’s own create without a dedicated case. The saved marks cannot distinguish that edit from a generated dash, and C213’s ID-removal variant exercises a chosen match. `docs/design/specs/review-file/v1.md:1499`, `docs/design/specs/review-file/v1.md:2836`, `brief.md:50`
- [ ] `docs/design/specs/review-file/v1.md:859`, `:2836` (C213): success criteria 4, 6 and 7(c) are not met as written, and the brief was not updated.
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/specs/review-file/v1.md)
- [ ] **The invariant is false as written, and the patch cannot restore it.** The brief says: "A mark that `review-file` wrote, saved unchanged, never ends a judgement; what happens to the ledger between writing and saving a review does not change that." R5 contradicts this by design. `review-file` writes `-` on any line the judgement does not cover *entirely* (`v1.md:1207-1210`), and `decide` then keeps coverage "exactly where its line is marked `u`" (`v1.md:1224-1228`). So an untouched `-` ends coverage on a partly covered line (an identical copy raised the count), and also where another file recorded the judgement after this review was written. Neither quoted source supports the wide form: `v1.md:1260` speaks only of "Such a `-`" (the two listed items), and `0005:3781-3785` says what ends a *deferral*. A reviewer who checks the patch against this invariant must fail it, and a builder may widen R5 to meet it, against criterion 2. Narrow it to: a `-` on a line whose recorded `entries` hold the `unverified` row's own entry ends no coverage, whatever happens to that entry in the ledger.
- [ ] **C213's third bullet goes beyond the issue: it discards a mark the user changed.** The issue asks to protect "a `-` which `review-file` wrote on the own-entry line". Codex asks to "preserve the suppression recorded at rendering time". In C192's last file `review-file` wrote `u`, not `-`, and the user cleared it. The brief's Notes concede this ("here the user did change the file"). Under today's R5, once T is gone, that clearing ends the judgement. Under criterion 1 it is accepted and nothing is recorded, so an explicit withdrawal becomes a silent no-op. C212 already does this while T is located (`v1.md:2491`), so extending it may be right, but it is a second behaviour decision presented as part of the fix. State it in the Defect and Scope as a deliberate extension, with its reason (one ledger-independent rule, matching C212), so that sign-off decides it knowingly.
- [ ] **Two branches of the rule have no conformance case.** Criterion 1 covers a create (identity = proposal ID) and an entry whose "`autobook-id` [was] removed or changed". C213 and C214 use only `3b5d7f` with hand-written T, deleted or edited. *Conformance* defines conforming as covering "every case below" (`v1.md:1853-1856`), so an implementation that handles only hand-written `chosen` matches would pass both cases. Add a variant with a `chosen` match on an entry Autobook created, whose `autobook-id` the user removes (C199's variant, `v1.md:2483`, is a model for such a match). For the create branch, either add a case or say why none is possible: L4 refuses `u` on that entry while the row is `unverified` (C194), so the brief should show how a judgement could come to cover it at all.
- [ ] **Criterion 3 ("L4 refuses exactly the files it refuses today") has no check, and the brief does not say so for L4.** The freeze in 7(c) skips the whole L4 bullet and the whole R5 *Under an `unverified` row* passage, which are the only passages the patch should edit. The commands in 7(b) check the decide table, which does not state L4's refusals. Meanwhile criterion 3 lets Do add to L4 "a clause that separates the two rules". The falsifiability note says (b) to (d) "only show that nothing else moved", but they cannot show that L4 did not move. Either forbid editing L4's two "where…" items (`v1.md:862-867`) and freeze them, allowing only an added pointer sentence, or name the L4 diff as an explicit reviewer check.
- [ ] **The cases never show why the preserved judgement matters.** A judgement covers an exact multiset, and "a changed entry … is not covered" (`v1.md:1203-1205`). So after T and its copy are deleted or edited, coverage of them defers or permits nothing: in C213 the only difference between red and green is the stored `unrelated` value. The practical harm appears when the same entries come back, for example when a deletion is reverted: the judgement is then either still in force or silently gone. The brief mentions restoration only as out of scope for `u` under L4. Either say in the case that the check is on `reviews.baselines[…].unrelated`, or add a last step to C213 in which the user restores T and the copy and the next review still finds both covered (its line is `-` either way, so the case must name the record).
- [ ] C1 Spec — Agree on an observable C213 outcome for the supplied base. The brief requires rejection via `x` followed by an `evidence_only` review, but R10 refuses `x` and that offer has been withdrawn. `docs/design/specs/review-file/v1.md:1735`, `docs/design/specs/review-file/v1.md:159`
- [ ] T5 Judgment — Accept the brief’s path-based prior-art search or require corroboration before sign-off. The supplied base contains neither case ID, and its single local commit and lack of a remote leave merged and closed-unmerged PR history unavailable for independent confirmation. `brief.md:42`, `docs/design/specs/review-file/v1.md:2835`
- [ ] `docs/design/specs/review-file/v1.md:2836`, `:859`: the patch departs from criteria 4 and 6 of the brief, and the brief looks out of date rather than the patch wrong. The brief wants C213 to save `x` on `3b5d7f`, get `rejected`, and then show `u` on the line in the next review. On this base no review file can reject a row (`v1.md:856`), so C213 uses `s` instead, and C213 is listed in the `skip` row of the decide table. The `s` outcome agrees with C191 (`v1.md:2819`). Two things follow. The case no longer shows a visible `u`, only the content of the review record. And check (c), the freeze, is not empty as the brief requires: it prints the changed `skip` row, and nothing else. Please confirm the substitution.
- [ ] `docs/design/specs/review-file/v1.md:1502-1503`: two limits that the brief leaves to sign-off. (1) A user who clears a `u` on the own entry's line gets exit 0 and the judgement stays, with nothing in the specification telling them so. R5 still says "v1 accepts **one** limit here" (`v1.md:1514`), and question 54 (`v1.md:3246-3251`) covers only a `held_match` with `chosen`, so this second limit is not listed as one. (2) The rule also covers a create through its proposal ID (`v1.md:1500-1501`), but no case shows that branch. Accept both, or ask for an open question and a case.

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
- Iteration delta (if iterating): Auto-iterate (round 2): rebuilding for the implementation-level findings — C4 Verification (red→green) — Decide whether the specification trace and independent table comparison suffice for sign-off. The case count went 0→2 and the frozen CI gate passed, while the behavioral gate exited 77 and the two named table validators were absent from the bundle. `docs/design/specs/review-file/v1.md:2836`, `gate-logs/C4-ci.log:177`, `gate-logs/C4-verify.log:10`, `brief.md:26`. Deferred, not addressed here: 8 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-26

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 5 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
