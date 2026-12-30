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

Issue #309 updates the review-file specification so saving `-` on an unverified row’s own-entry line preserves the unrelated judgement after the ledger entry is lost.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Agree on an observable C213 outcome for the supplied base. The brief requires rejection via `x` followed by an `evidence_only` review, but R10 refuses `x` and that offer has been withdrawn. `docs/design/specs/review-file/v1.md:1735`, `docs/design/specs/review-file/v1.md:159` |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, the case count was 0. Tracing C212’s last file after both copies are deleted, the live lookup supplies no protected line, so ordinary replacement removes coverage of both entries. `docs/design/specs/review-file/v1.md:1494` (base), `docs/design/specs/review-file/v1.md:1458` |
| C3 Change | FAIL | C213’s `s` is legal and demonstrates retention in the review record, but it leaves the row unverified and drops the required next-review `u` observation. The `skip` cross-reference is the sole difference reported by the brief’s freeze. `docs/design/specs/review-file/v1.md:2836`, `docs/design/specs/review-file/v1.md:859` |
| C4 Verification (red→green) | NEEDS-HUMAN | Decide whether the specification trace is sufficient for sign-off. The count went 0→2 and the frozen CI gate passed, while the behavioral gate exited 77 for a docs-only patch and the named table validators were unavailable. `gate-logs/C4-ci.log:177`, `gate-logs/C4-verify.log:10`, `brief.md:26` |
| C5 Causal adequacy | PASS | The staged identity and saved line still identify the entries covered by the judgement after ledger loss, while C214 shows that clearing a separate fee’s `u` still withdraws that fee’s coverage. `docs/design/specs/review-file/v1.md:1494`, `docs/design/specs/review-file/v1.md:2837` |
| T1 Structure | PASS | The draft spec contains the rule, conformance cases, and their references together. The L4 block is word-for-word identical on both sides, so the existing refusal rule remains intact. `docs/design/specs/review-file/v1.md:894`, `docs/design/specs/review-file/v1.md:2228` |
| T2 Shape | PASS | Existing review records already carry identity, fingerprint, and count, so files written before ledger loss have the data this rule needs. The threat-model gate found no security-relevant path touched. `docs/design/specs/review-file/v1.md:626`, `gate-logs/T2-threat-model.log:10` |
| T3 Runtime | N/A | This is a specification change. The current CLI still refuses to record `u` under tracked deferral #127, so it cannot exercise these conformance cases. `src/autobook/pipeline/decide.py:1009` |
| T4 Contribution | N/A | Contribution artifacts are drafted after Check. The contribution gate deferred its substantive audit to publish. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN | Accept the brief’s path-based prior-art search or require corroboration before sign-off. The supplied base contains neither case ID, and its single local commit and lack of a remote leave merged and closed-unmerged PR history unavailable for independent confirmation. `brief.md:42`, `docs/design/specs/review-file/v1.md:2835` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether preserving coverage even when the user explicitly clears an old `u` is acceptable, and whether the own-create branch needs its own case. Saved records cannot distinguish those two origins of `-`, and the ID-removal variant exercises a chosen match. `docs/design/specs/review-file/v1.md:1499`, `docs/design/specs/review-file/v1.md:2836`, `brief.md:50` |

### Replay notes

- I stashed and restored the patch in the disposable target. The restored diff exactly matched `patch.diff` and passed `git diff --check`. The two planned case IDs were absent on the base and present after restoration. The L4 comparison printed nothing. Comparing the complete decision table with the Cases column omitted showed identical outcomes. The two issue #199 validator scripts were absent from the review bundle, so this comparison is the independent evidence for table stability. The brief’s freeze printed only the C213 addition to the `unverified`/`skip` case list, because its exceptions name `reject`. `brief.md:23`, `brief.md:58`, `docs/design/specs/review-file/v1.md:859`
- The local `nox` docs and typos sessions passed on both trees. The full local run could not install packages including `ruff==0.14.2`, `mypy==1.18.2`, and `hatchling`. The frozen run completed all eight sessions and shows 4,676 tests passed with 15 deselected. The frozen testenv gate reports that no dependency, test module, or testenv file changed, so collection was unnecessary. `gate-logs/C4-ci.log:147`, `gate-logs/C4-ci.log:177`, `gate-logs/C4-testenv-collect.log:10`
- For a manual spec check, start from C212’s final review with a single `-` line for T and its copy. Delete both in the scenario and trace that saved file through R5 on each tree. The base drops coverage under ordinary replacement. The patched text retains the original record’s identity, fingerprint, and count of two. Restore T and its copy and trace the file with `s` in C213. The line still displays `-` regardless of whether coverage survived, so compare the saved record to see the difference. Then trace the two C214 saves after deletion. Saving the fee’s `u` retains all three entries, and clearing it retains only T and its copy. `docs/design/specs/review-file/v1.md:1458`, `docs/design/specs/review-file/v1.md:1485`, `docs/design/specs/review-file/v1.md:2835`

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 309, own-entry-dash-keeps-judgement

The core rule in R5 held up: I found no input that breaks it. I found one gap in a new case, and two points for sign-off.

## Findings

- NEEDS-HUMAN [impl] — `docs/design/specs/review-file/v1.md:2836` (C213, the `autobook-id` variant): the stated route to the variant does not always lead there. The case says `resolve --reject` released the other purchase line's claim on T, "so that `3b5d7f` found T as its `search` match". But `propose` searches again for a `rejected` row too, and where it finds exactly one candidate it brings the row back with that entry as its match (`docs/design/proposals/draft/0005-beancount-ledger.md:2877-2880`, `:2920-2924`). Lines are searched by post date, then proposal ID, and the first match claims the entry (`src/autobook/pipeline/correlator.py:158-162`, `:169`). **Failing case:** the rejected line has the same date as `3b5d7f` (2026-09-08, T's date in E4) and a proposal ID that sorts before it. The next `propose` gives T back to the rejected line, and `3b5d7f` never holds T, so the variant's setup does not exist. One clause fixes it, for example that the rejected line's proposal ID sorts after `3b5d7f`'s, so `3b5d7f` is searched first. The rule itself is not affected.
- NEEDS-HUMAN [human] — `docs/design/specs/review-file/v1.md:2836`, `:859`: the patch departs from criteria 4 and 6 of the brief, and the brief looks out of date rather than the patch wrong. The brief wants C213 to save `x` on `3b5d7f`, get `rejected`, and then show `u` on the line in the next review. On this base no review file can reject a row (`v1.md:856`), so C213 uses `s` instead, and C213 is listed in the `skip` row of the decide table. The `s` outcome agrees with C191 (`v1.md:2819`). Two things follow. The case no longer shows a visible `u`, only the content of the review record. And check (c), the freeze, is not empty as the brief requires: it prints the changed `skip` row, and nothing else. Please confirm the substitution.
- NEEDS-HUMAN [human] — `docs/design/specs/review-file/v1.md:1502-1503`: two limits that the brief leaves to sign-off. (1) A user who clears a `u` on the own entry's line gets exit 0 and the judgement stays, with nothing in the specification telling them so. R5 still says "v1 accepts **one** limit here" (`v1.md:1514`), and question 54 (`v1.md:3246-3251`) covers only a `held_match` with `chosen`, so this second limit is not listed as one. (2) The rule also covers a create through its proposal ID (`v1.md:1500-1501`), but no case shows that branch. Accept both, or ask for an open question and a case.

## Evidence

- Re-run here: check (a) gives 0 on the base and 2 on the patched file. Check (d) prints nothing, and L4 is word for word unchanged. Every row of the decide table is the same apart from its case list.
- Not re-run: check (b), because its two scripts under `results/issue_199/` are not in my inputs. My own comparison of the table rows covers the same claim that no outcome changed, but not the scripts' other checks.
- `C4-ci` is green (`gate-logs/C4-ci.log`), but for a change to one Markdown file that says nothing about whether the rule is right. `C4-verify` is unverifiable, as the brief expects. There is no executable red→green proof: the "red" is a reading of the old R5 text, and I agree with that reading.

## Attempted to refute, could not

- **Own entry deleted, edited, or its `autobook-id` removed:** the rule compares staging with the recorded `entries` (`v1.md:1495-1502`). Neither depends on the loaded ledger, so the loss changes nothing.
- **Protecting too much:** C195's U7, and C214 with the fee's `u` cleared, still end the coverage of the other line (`v1.md:1504-1511`, `:2823`, `:2837`).
- **C214 against L4:** the first `u` on the fee is allowed, since the own entry is still in the ledger and on another line. After the deletion, L4 leaves out the fee's line because the judgement covers it (`v1.md:902-911`).
- **C214's fee as evidence:** it is in the row's settlement account and one day from the row, so it is settlement evidence at any amount (0005 §18.1, *The settlement screen*).
- **C213 with C192's last file:** a reapproval gives the row no new revision (C179), so that file is still current and is not refused with exit 3.

<!-- pdca:leaf-complete -->

### Advisory — security-review

Attacker-reachable inputs this diff touches: the **review file as handed back** (threat model, *Where untrusted input enters*, item 5) and, less directly, the ledger's **other writers** (item 4: an editor or Fava deletes or edits an entry between review and save). The patch changes specification text only (`docs/design/specs/review-file/v1.md`). No code path changes.

## Findings

**None.** Nothing here needs a human decision on security grounds.

## What was checked

This was a reading of the specification. There is no implementation to run it against: `decide` still refuses every file with a `u`, deferred to #127 (`src/autobook/pipeline/decide.py:1009-1016`). C4-verify is "unverifiable" for the same reason (no test shipped), and the brief expects that.

- **Who controls the comparison.** The new rule (`docs/design/specs/review-file/v1.md:1494-1505`) compares the row's `matched_entry` or proposal ID, from staging, with the `entries` of the review record. Neither is read from the text of the saved file, so memo text echoed there cannot make a line look like the row's own entry. A counterparty gains no influence.
- **Suppressing a balance check with a kept judgement.** A judgement that outlives its entry could matter if it hid a later entry from the closing-balance deferral. It cannot: coverage stays bound to identity, fingerprint and count (`docs/design/specs/review-file/v1.md:1437-1439`; proposal 0005 §10.3 step 7). While T and its copy are gone, the judgement matches nothing. An edited, additional or replacement entry is new evidence and defers again. Only the same entries put back are covered, as if they had never left.
- **Protecting too much.** Protection is limited to lines whose recorded `entries` hold the row's own identity. Clearing a `u` on any other line still ends that coverage, also after the loss (`:1504-1505`, `:1507-1512`). C195's U7 and the second half of C214 (`:2837`) cover this negative case.
- **`u` on the row's own entry.** The diff does not touch L4 (`:894-924`). After the loss, `u` still aborts on every line the judgement does not already cover entirely. C214's saved-as-written file passes only through that existing exception.
- **Unapproved or double booking.** The rule changes only the `unrelated` member of review records. It creates no approval, releases no claim, changes no `matched_entry`, and writes nothing to the ledger. The decide table's outcomes are unchanged; only case references were added (`:857`, `:859`).
- **Stale files.** A row rejected since the review, or proposed again with a changed memo, has a new revision, so the old file exits 3 before this rule applies. The rule is also conditioned on the row being `unverified` under the writer lock.
- **Privacy.** The new cases C213 and C214 (`:2836-2837`) use the specification's existing synthetic accounts and IDs. No real memo, IBAN or name appears.

## Note for sign-off (not a finding)

- `docs/design/specs/review-file/v1.md:1503`: where the user clears a `u` on the own entry's line, the file is accepted and the judgement is silently kept, now also after the entry is lost. The brief chooses this deliberately. C212 already does it while the entry is present, and the review record cannot tell this file from an unchanged one. The kept judgement has no effect until the identical entries return, so it does not reach any outcome on the threat model's severity scale.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Agree on an observable C213 outcome for the supplied base. The brief requires rejection via `x` followed by an `evidence_only` review, but R10 refuses `x` and that offer has been withdrawn. `docs/design/specs/review-file/v1.md:1735`, `docs/design/specs/review-file/v1.md:159`
- [ ] C4 Verification (red→green) — Decide whether the specification trace is sufficient for sign-off. The count went 0→2 and the frozen CI gate passed, while the behavioral gate exited 77 for a docs-only patch and the named table validators were unavailable. `gate-logs/C4-ci.log:177`, `gate-logs/C4-verify.log:10`, `brief.md:26`
- [ ] T5 Judgment — Accept the brief’s path-based prior-art search or require corroboration before sign-off. The supplied base contains neither case ID, and its single local commit and lack of a remote leave merged and closed-unmerged PR history unavailable for independent confirmation. `brief.md:42`, `docs/design/specs/review-file/v1.md:2835`
- [ ] Validation — fitness-to-purpose — Decide whether preserving coverage even when the user explicitly clears an old `u` is acceptable, and whether the own-create branch needs its own case. Saved records cannot distinguish those two origins of `-`, and the ID-removal variant exercises a chosen match. `docs/design/specs/review-file/v1.md:1499`, `docs/design/specs/review-file/v1.md:2836`, `brief.md:50`
- [ ] `docs/design/specs/review-file/v1.md:2836` (C213, the `autobook-id` variant): the stated route to the variant does not always lead there. The case says `resolve --reject` released the other purchase line's claim on T, "so that `3b5d7f` found T as its `search` match". But `propose` searches again for a `rejected` row too, and where it finds exactly one candidate it brings the row back with that entry as its match (`docs/design/proposals/draft/0005-beancount-ledger.md:2877-2880`, `:2920-2924`). Lines are searched by post date, then proposal ID, and the first match claims the entry (`src/autobook/pipeline/correlator.py:158-162`, `:169`). **Failing case:** the rejected line has the same date as `3b5d7f` (2026-09-08, T's date in E4) and a proposal ID that sorts before it. The next `propose` gives T back to the rejected line, and `3b5d7f` never holds T, so the variant's setup does not exist. One clause fixes it, for example that the rejected line's proposal ID sorts after `3b5d7f`'s, so `3b5d7f` is searched first. The rule itself is not affected.
- [ ] `docs/design/specs/review-file/v1.md:2836`, `:859`: the patch departs from criteria 4 and 6 of the brief, and the brief looks out of date rather than the patch wrong. The brief wants C213 to save `x` on `3b5d7f`, get `rejected`, and then show `u` on the line in the next review. On this base no review file can reject a row (`v1.md:856`), so C213 uses `s` instead, and C213 is listed in the `skip` row of the decide table. The `s` outcome agrees with C191 (`v1.md:2819`). Two things follow. The case no longer shows a visible `u`, only the content of the review record. And check (c), the freeze, is not empty as the brief requires: it prints the changed `skip` row, and nothing else. Please confirm the substitution.
- [ ] `docs/design/specs/review-file/v1.md:1502-1503`: two limits that the brief leaves to sign-off. (1) A user who clears a `u` on the own entry's line gets exit 0 and the judgement stays, with nothing in the specification telling them so. R5 still says "v1 accepts **one** limit here" (`v1.md:1514`), and question 54 (`v1.md:3246-3251`) covers only a `held_match` with `chosen`, so this second limit is not listed as one. (2) The rule also covers a create through its proposal ID (`v1.md:1500-1501`), but no case shows that branch. Accept both, or ask for an open question and a case.
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/specs/review-file/v1.md)
- [ ] **The invariant is false as written, and the patch cannot restore it.** The brief says: "A mark that `review-file` wrote, saved unchanged, never ends a judgement; what happens to the ledger between writing and saving a review does not change that." R5 contradicts this by design. `review-file` writes `-` on any line the judgement does not cover *entirely* (`v1.md:1207-1210`), and `decide` then keeps coverage "exactly where its line is marked `u`" (`v1.md:1224-1228`). So an untouched `-` ends coverage on a partly covered line (an identical copy raised the count), and also where another file recorded the judgement after this review was written. Neither quoted source supports the wide form: `v1.md:1260` speaks only of "Such a `-`" (the two listed items), and `0005:3781-3785` says what ends a *deferral*. A reviewer who checks the patch against this invariant must fail it, and a builder may widen R5 to meet it, against criterion 2. Narrow it to: a `-` on a line whose recorded `entries` hold the `unverified` row's own entry ends no coverage, whatever happens to that entry in the ledger.
- [ ] **C213's third bullet goes beyond the issue: it discards a mark the user changed.** The issue asks to protect "a `-` which `review-file` wrote on the own-entry line". Codex asks to "preserve the suppression recorded at rendering time". In C192's last file `review-file` wrote `u`, not `-`, and the user cleared it. The brief's Notes concede this ("here the user did change the file"). Under today's R5, once T is gone, that clearing ends the judgement. Under criterion 1 it is accepted and nothing is recorded, so an explicit withdrawal becomes a silent no-op. C212 already does this while T is located (`v1.md:2491`), so extending it may be right, but it is a second behaviour decision presented as part of the fix. State it in the Defect and Scope as a deliberate extension, with its reason (one ledger-independent rule, matching C212), so that sign-off decides it knowingly.
- [ ] **Two branches of the rule have no conformance case.** Criterion 1 covers a create (identity = proposal ID) and an entry whose "`autobook-id` [was] removed or changed". C213 and C214 use only `3b5d7f` with hand-written T, deleted or edited. *Conformance* defines conforming as covering "every case below" (`v1.md:1853-1856`), so an implementation that handles only hand-written `chosen` matches would pass both cases. Add a variant with a `chosen` match on an entry Autobook created, whose `autobook-id` the user removes (C199's variant, `v1.md:2483`, is a model for such a match). For the create branch, either add a case or say why none is possible: L4 refuses `u` on that entry while the row is `unverified` (C194), so the brief should show how a judgement could come to cover it at all.
- [ ] **Criterion 3 ("L4 refuses exactly the files it refuses today") has no check, and the brief does not say so for L4.** The freeze in 7(c) skips the whole L4 bullet and the whole R5 *Under an `unverified` row* passage, which are the only passages the patch should edit. The commands in 7(b) check the decide table, which does not state L4's refusals. Meanwhile criterion 3 lets Do add to L4 "a clause that separates the two rules". The falsifiability note says (b) to (d) "only show that nothing else moved", but they cannot show that L4 did not move. Either forbid editing L4's two "where…" items (`v1.md:862-867`) and freeze them, allowing only an added pointer sentence, or name the L4 diff as an explicit reviewer check.
- [ ] **The cases never show why the preserved judgement matters.** A judgement covers an exact multiset, and "a changed entry … is not covered" (`v1.md:1203-1205`). So after T and its copy are deleted or edited, coverage of them defers or permits nothing: in C213 the only difference between red and green is the stored `unrelated` value. The practical harm appears when the same entries come back, for example when a deletion is reverted: the judgement is then either still in force or silently gone. The brief mentions restoration only as out of scope for `u` under L4. Either say in the case that the check is on `reviews.baselines[…].unrelated`, or add a last step to C213 in which the user restores T and the copy and the next review still finds both covered (its line is `-` either way, so the case must name the record).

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
- Iteration delta (if iterating): Auto-iterate (round 1): rebuilding for the implementation-level findings — C4 Verification (red→green) — Decide whether the specification trace is sufficient for sign-off. The count went 0→2 and the frozen CI gate passed, while the behavioral gate exited 77 for a docs-only patch and the named table validators were unavailable. `gate-logs/C4-ci.log:177`, `gate-logs/C4-verify.log:10`, `brief.md:26`; `docs/design/specs/review-file/v1.md:2836` (C213, the `autobook-id` variant): the stated route to the variant does not always lead there. The case says `resolve --reject` released the other purchase line's claim on T, "so that `3b5d7f` found T as its `search` match". But `propose` searches again for a `rejected` row too, and where it finds exactly one candidate it brings the row back with that entry as its match (`docs/design/proposals/draft/0005-beancount-ledger.md:2877-2880`, `:2920-2924`). Lines are searched by post date, then proposal ID, and the first match claims the entry (`src/autobook/pipeline/correlator.py:158-162`, `:169`). **Failing case:** the rejected line has the same date as `3b5d7f` (2026-09-08, T's date in E4) and a proposal ID that sorts before it. The next `propose` gives T back to the rejected line, and `3b5d7f` never holds T, so the variant's setup does not exist. One clause fixes it, for example that the rejected line's proposal ID sorts after `3b5d7f`'s, so `3b5d7f` is searched first. The rule itself is not affected.. Deferred, not addressed here: 9 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-26

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 5 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
