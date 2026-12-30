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

Issue #309 fixes the review-file specification so a saved dash on an unverified row’s own-entry line preserves its unrelated judgement after the ledger entry is lost.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Approve the adapted C213 walkthrough and case index because the gate base has withdrawn the brief’s in-file `x` rejection, `evidence_only` offer, and reject decision-table row. `brief.md:16`, `brief.md:23`, `docs/design/specs/review-file/v1.md:102`, `docs/design/specs/review-file/v1.md:159`, `docs/design/specs/review-file/v1.md:2841` |
| C2 Reproduction (red pre-fix) | PASS | Tracing C212 on the stashed base, deleting both copies made the live own-entry lookup fail, so saving the recorded dash removed coverage of both occurrences under ordinary R5 replacement. `patch.diff:18`, `docs/design/specs/review-file/v1.md:1458`, `docs/design/specs/review-file/v1.md:2840` |
| C3 Change | NEEDS-HUMAN | Confirm the merge order with #303 because C213 uses its rejection flow, which is present in the reviewed gate base and still pending on published `main`. `docs/design/specs/review-file/v1.md:2239`, `docs/design/specs/review-file/v1.md:2841`. [PR #339](https://github.com/Ralphovi/autobook/pull/339) |
| C4 Verification (red→green) | NEEDS-HUMAN | Decide whether the specification trace and independent table comparison suffice because the case count went 0→2 and frozen CI passed, while the behavioral gate found no executable test and the two named table validators were unavailable. `brief.md:26`, `gate-logs/C4-ci.log:177`, `gate-logs/C4-verify.log:10` |
| C5 Causal adequacy | PASS | The review record can identify the protected line even after the ledger loses the entry, and the separate fee line still permits withdrawal while L4 continues to refuse an uncovered `u`. `docs/design/specs/review-file/v1.md:902`, `docs/design/specs/review-file/v1.md:1494`, `docs/design/specs/review-file/v1.md:2842` |
| T1 Structure | PASS | The added case references fit the existing decide table and Conformance index, with all 29 decision rows’ conditions and outcomes matching the base. `docs/design/specs/review-file/v1.md:843`, `docs/design/specs/review-file/v1.md:857`, `docs/design/specs/review-file/v1.md:2231` |
| T2 Shape | PASS | R3 already records the identity, fingerprint and count needed to distinguish the own-entry line from other evidence, so the rule works with existing review records. The threat-model gate found no security-relevant path. `docs/design/specs/review-file/v1.md:584`, `docs/design/specs/review-file/v1.md:626`, `gate-logs/T2-threat-model.log:10` |
| T3 Runtime | N/A | This is a specification change, and the current `decide` refuses to record a `u` judgement. The test-environment gate found no change to dependencies, test modules or testenv files. `src/autobook/pipeline/decide.py:1011`, `gate-logs/C4-testenv-collect.log:10` |
| T4 Contribution | N/A | The PR description is drafted after Check, and the substantive contribution audit runs at publish. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN [impl] | Qualify the new “only” as a restriction on revocation through a review file, since a changed statement memo also invalidates the judgement while the row stays unverified. `docs/design/specs/review-file/v1.md:1507`, `docs/design/specs/review-file/v1.md:2821`, `docs/design/proposals/draft/0005-beancount-ledger.md:3573` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether a deliberately cleared `u` should also preserve own-entry coverage while the row is unverified, and whether the own-create branch needs its own conformance case before sign-off. `brief.md:50`, `brief.md:52`, `docs/design/specs/review-file/v1.md:1499`, `docs/design/specs/review-file/v1.md:1505` |

### Re-run evidence

- The target’s stashed base and restored file matched the two blobs named in `patch.diff:2`. C213 and C214 went from zero to one occurrence each. The brief’s freeze comparison and an exact L4 comparison printed nothing. The two issue-199 validator invocations returned file-not-found. An independent comparison covered the full 29-row decision table, including the 6 pending and 10 unverified rows. Both versions have zero reject decisions in that table. `brief.md:25`, `brief.md:55`, `docs/design/specs/review-file/v1.md:843`, `docs/design/specs/review-file/v1.md:894`
- The C213 trace preserves the original review record’s count of two for deletion, narration edits, and removed IDs. In the alternate walkthrough, restoring T alone gives `propose` one candidate after rejection. Restoring the copy then makes `held_match` null and the preserved judgement visible as `u`. In C214 the covered fee’s `u` passes L4 after T is lost. Clearing the fee’s mark removes just the fee, and the two protected occurrences survive in either save. The stashed rule would retain only the fee in the first save and no coverage in the second. `docs/design/specs/review-file/v1.md:583`, `docs/design/specs/review-file/v1.md:902`, `docs/design/specs/review-file/v1.md:2841`, `docs/design/specs/review-file/v1.md:2842`, `docs/design/proposals/draft/0005-beancount-ledger.md:2919`
- `nox -s typos docs` passed on both versions. The local full gate reached spelling and docs, but its dependency-backed sessions could not install packages in this sandbox. Frozen CI completed all eight sessions and ran 4,676 passing tests. The behavioral wrapper exited 77 for a docs-only patch. `gate-logs/C4-ci.log:147`, `gate-logs/C4-ci.log:177`, `gate-logs/C4-verify.log:10`

### Prior art and target order

Checked `docs/design/specs/review-file/v1.md` by changed filename in merged history and all 16 open PRs returned by GitHub. Merged PR #306 touched the file. The closed-unmerged search returned zero PRs. Seven open PRs touch the path (#331, #333, #335–#339), including #339 for issue #303. The disposable target matched the patch’s base blob. Its upstream integration commit is 99 commits ahead of published `main` at the brief’s `57a9443`, so the difference concerns landing order. [Merged PR #306](https://github.com/Ralphovi/autobook/pull/306) · [Open PR #339](https://github.com/Ralphovi/autobook/pull/339) · [Main to gate base](https://github.com/Ralphovi/autobook/compare/57a9443feb308e7a5d73c5fc960ada214d25fade...66bd794b17f539b87a91af6f43f924c0fa4393fd)

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 309, own-entry-dash-keeps-judgement

Result: I could not refute the rule. No finding needs another build round. Two points are for the human at sign-off.
All paths are on the target source. `v1.md` is `docs/design/specs/review-file/v1.md`; `0005` is `docs/design/proposals/draft/0005-beancount-ledger.md`.

## For the human

- NEEDS-HUMAN [human] — `v1.md:2841` (C213) does not contain the step the brief's criterion 4 asks for ("Saved with `x` on `3b5d7f`: accepted, `rejected` … offer `evidence_only`"), and no decide-table row for `unverified` with `reject` names C213 (criterion 6). Both are impossible on this base: `x` is no status of a row line (`v1.md:1740`), `evidence_only` is withdrawn (`v1.md:159`), and the `unverified` rows (`v1.md:857-866`) have no `reject`. The patch reaches the same point through `autobook resolve --reject`, the next `propose`, and `u` in the review after it. I traced that route against 0005 §10.4 and §11.2 and it holds. The brief is out of date here, not the patch; a rebuild cannot fix it. Confirm that the substitute step is accepted.
- NEEDS-HUMAN [human] — `v1.md:1505-1507`: a `u` the user clears on purpose on the own entry's line is accepted and silently withdraws nothing, also after the entry is lost. Concrete case: C192's last file with its `u` cleared, saved after T and its copy are deleted (`v1.md:2841`). The brief chose this deliberately, beyond the issue, because the review record holds no marks. Unlike the similar limit of question 54 (`v1.md:3252`), it is not listed under *Open questions* as a v1 choice to confirm. Decide whether to accept it, and whether it should be listed there.

## Refutation attempts that failed

- **Red to green.** Re-run here: criterion (a) counts 0 cases on the base and 2 on the patch. On the base, R5 has `decide` go by "the own entry the row has under the writer lock, as L4 does". With T and its copy deleted, no line is picked out, so the `-` falls under the ordinary replacement (`v1.md:1458-1462`) and ends the coverage. The defect is real, and `v1.md:1494-1503` closes it by comparing staging with the review record, which needs no ledger lookup.
- **Side effects.** Re-run here: the brief's freeze (c) and L4 check (d) both print nothing, and L4 is word for word the base's. The two table validators of criterion (b) are not in my inputs, so I did not run them. The empty freeze diff does show that no decide-table cell changed except the case list at `v1.md:857`.
- **Gates.** `gate-logs/C4-ci.log` shows `nox -s gate` green. It checks links, typos and code, and says nothing about whether the rule is right. `gate-logs/C4-verify.log` exits 77 because the patch ships no test, which the brief expects for a docs-only change. Neither is a defect the builder can iterate on.
- **Over-protection** (`v1.md:1509-1510`). C195's U7, with the `u` cleared on Z's line after D's `autobook-id` is gone, still ends the coverage, because Z's recorded identity is not `7d9f1b`'s proposal ID. The same holds for the fee in C214's second file.
- **Identity mismatch between staging and the record.** I tried a hand-written T that is edited, one that gains an `autobook-id`, and an Autobook-created T that loses its ID. In each, a review written before the change records the identity `matched_entry` holds, so the line stays protected. A review written after it shows another identity, which the judgement does not cover.
- **C213's `autobook-id` variant** (`v1.md:2841`). The round 1 gap is closed. The other purchase line has the same date and a proposal ID that sorts after `3b5d7f`'s, so `propose` searches `3b5d7f` first and it claims T (`src/autobook/pipeline/correlator.py:159-162`). Two purchase lines of equal amount are not a "trade rule conflict", which concerns rules, not lines (0005:3546-3552).
- **C213's reject step.** Only a changed memo invalidates a judgement (0005:3567-3576), so rejection and return keep it. With the copy back, `held_match` is `null`, so T's line can carry `u`, as in C192.
- **C214** (`v1.md:2842`). After the deletion, L4 leaves out the fee's line because the judgement covers it entirely, so the file saved as written is accepted. Both counterfactuals in its last sentence are right under the base text.

## Minor, no action needed

- `v1.md:1507-1508` cites C213 for ending the coverage once the row is no longer `unverified`. C213 shows the `u` coming back in that review, but not a file that clears it. The sentence follows from R5's ordinary replacement, so this is a loose citation and not an error.

<!-- pdca:leaf-complete -->

### Advisory — security-review

Attacker-reachable inputs this diff touches: **the review file as handed back** (threat model, *Where untrusted input enters*, item 5) and **the ledger's other writers** (item 4), both only in specification text. No code changes, and no counterparty-controlled text (memo, payee, IBAN) takes part in the new rule.

**No finding on the threat model's severity scale.** Nothing here needs a human decision from the security side.

What I checked, against `docs/design/specs/review-file/v1.md`:

- **Can the rule get an unapproved or altered booking written? No.** It decides only whether a `-` ends an "unrelated" judgement (`v1.md:1497-1504`). By R5's *Effect*, a judgement creates nothing and changes no status, `matched_entry` or claim. The decide table's outcome for the row is unchanged; only case IDs are added (`v1.md:857`).
- **Can review-file text or a memo forge the protection? No.** The own identity comes from staging and is compared with the `entries` of the stored review record (`v1.md:1500-1503`), not with text echoed in the file. A counterparty controls neither.
- **Does keeping the judgement after the entry is lost let it cover something new? No.** A judgement stays bound to identity, review fingerprint and count (R5, *Where it is recorded*; proposal 0005 `:2053-2061`). An edited entry, a replacement or an extra copy is not covered and defers the closing-balance assertion again. Only putting back the same entries restores coverage, as C213 says (`v1.md:2841`).
- **Does it protect too much? No.** Only lines whose recorded `entries` hold the own identity are protected. C214's second file still ends the judgement on the fee when its `u` is cleared (`v1.md:2842`), and C195's U7 still ends the one on Z.
- **Is L4's refusal of `u` weakened? No.** The diff does not touch L4 (`v1.md:894-924`), and the new text says that L4 still depends on the loaded ledger (`v1.md:1503-1504`).
- **Is a stale file a way round it?** I found none. The rule applies only to a row that is `unverified` under the writer lock, and it does not relax R9's revision check.
- **Privacy:** the entries, amounts and accounts in C213 and C214 are synthetic.

Observation, not a finding:

- `v1.md:1506-1508`: a user who clears a `u` on the own entry's line, meaning to withdraw the judgement, gets exit 0 and nothing is recorded. The patch extends this from C212 (entry still there) to a lost entry. Concrete input: C192's last file with its `u` cleared, saved after T and its copy are deleted (C213). The effect is limited: while the entries are gone the judgement permits nothing, and if they come back it only stops them deferring the closing-balance assertion. No entry is written because of it. The brief declares this extension for sign-off, so I do not raise it again.

Test coverage: the patch ships no executable test, so `C4-verify` is unverifiable (`gate-logs/C4-verify.log`). That is not a security gap today: `decide` still refuses every file that carries a `u` (`src/autobook/pipeline/decide.py:1011-1013`), so it can record no judgement yet. I read C213 and C214 as specification; I did not run them.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] C1 Spec — Approve the adapted C213 walkthrough and case index because the gate base has withdrawn the brief’s in-file `x` rejection, `evidence_only` offer, and reject decision-table row. `brief.md:16`, `brief.md:23`, `docs/design/specs/review-file/v1.md:102`, `docs/design/specs/review-file/v1.md:159`, `docs/design/specs/review-file/v1.md:2841`
- [x] C3 Change — Confirm the merge order with #303 because C213 uses its rejection flow, which is present in the reviewed gate base and still pending on published `main`. `docs/design/specs/review-file/v1.md:2239`, `docs/design/specs/review-file/v1.md:2841`. [PR #339](https://github.com/Ralphovi/autobook/pull/339)
- [x] C4 Verification (red→green) — Decide whether the specification trace and independent table comparison suffice because the case count went 0→2 and frozen CI passed, while the behavioral gate found no executable test and the two named table validators were unavailable. `brief.md:26`, `gate-logs/C4-ci.log:177`, `gate-logs/C4-verify.log:10`
- [x] T5 Judgment — Qualify the new “only” as a restriction on revocation through a review file, since a changed statement memo also invalidates the judgement while the row stays unverified. `docs/design/specs/review-file/v1.md:1507`, `docs/design/specs/review-file/v1.md:2821`, `docs/design/proposals/draft/0005-beancount-ledger.md:3573`
- [x] Validation — fitness-to-purpose — Decide whether a deliberately cleared `u` should also preserve own-entry coverage while the row is unverified, and whether the own-create branch needs its own conformance case before sign-off. `brief.md:50`, `brief.md:52`, `docs/design/specs/review-file/v1.md:1499`, `docs/design/specs/review-file/v1.md:1505`
- [x] `v1.md:2841` (C213) does not contain the step the brief's criterion 4 asks for ("Saved with `x` on `3b5d7f`: accepted, `rejected` … offer `evidence_only`"), and no decide-table row for `unverified` with `reject` names C213 (criterion 6). Both are impossible on this base: `x` is no status of a row line (`v1.md:1740`), `evidence_only` is withdrawn (`v1.md:159`), and the `unverified` rows (`v1.md:857-866`) have no `reject`. The patch reaches the same point through `autobook resolve --reject`, the next `propose`, and `u` in the review after it. I traced that route against 0005 §10.4 and §11.2 and it holds. The brief is out of date here, not the patch; a rebuild cannot fix it. Confirm that the substitute step is accepted.
- [x] `v1.md:1505-1507`: a `u` the user clears on purpose on the own entry's line is accepted and silently withdraws nothing, also after the entry is lost. Concrete case: C192's last file with its `u` cleared, saved after T and its copy are deleted (`v1.md:2841`). The brief chose this deliberately, beyond the issue, because the review record holds no marks. Unlike the similar limit of question 54 (`v1.md:3252`), it is not listed under *Open questions* as a v1 choice to confirm. Decide whether to accept it, and whether it should be listed there.
- [x] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/specs/review-file/v1.md)
- [x] **The invariant is false as written, and the patch cannot restore it.** The brief says: "A mark that `review-file` wrote, saved unchanged, never ends a judgement; what happens to the ledger between writing and saving a review does not change that." R5 contradicts this by design. `review-file` writes `-` on any line the judgement does not cover *entirely* (`v1.md:1207-1210`), and `decide` then keeps coverage "exactly where its line is marked `u`" (`v1.md:1224-1228`). So an untouched `-` ends coverage on a partly covered line (an identical copy raised the count), and also where another file recorded the judgement after this review was written. Neither quoted source supports the wide form: `v1.md:1260` speaks only of "Such a `-`" (the two listed items), and `0005:3781-3785` says what ends a *deferral*. A reviewer who checks the patch against this invariant must fail it, and a builder may widen R5 to meet it, against criterion 2. Narrow it to: a `-` on a line whose recorded `entries` hold the `unverified` row's own entry ends no coverage, whatever happens to that entry in the ledger.
- [x] **C213's third bullet goes beyond the issue: it discards a mark the user changed.** The issue asks to protect "a `-` which `review-file` wrote on the own-entry line". Codex asks to "preserve the suppression recorded at rendering time". In C192's last file `review-file` wrote `u`, not `-`, and the user cleared it. The brief's Notes concede this ("here the user did change the file"). Under today's R5, once T is gone, that clearing ends the judgement. Under criterion 1 it is accepted and nothing is recorded, so an explicit withdrawal becomes a silent no-op. C212 already does this while T is located (`v1.md:2491`), so extending it may be right, but it is a second behaviour decision presented as part of the fix. State it in the Defect and Scope as a deliberate extension, with its reason (one ledger-independent rule, matching C212), so that sign-off decides it knowingly.
- [x] **Two branches of the rule have no conformance case.** Criterion 1 covers a create (identity = proposal ID) and an entry whose "`autobook-id` [was] removed or changed". C213 and C214 use only `3b5d7f` with hand-written T, deleted or edited. *Conformance* defines conforming as covering "every case below" (`v1.md:1853-1856`), so an implementation that handles only hand-written `chosen` matches would pass both cases. Add a variant with a `chosen` match on an entry Autobook created, whose `autobook-id` the user removes (C199's variant, `v1.md:2483`, is a model for such a match). For the create branch, either add a case or say why none is possible: L4 refuses `u` on that entry while the row is `unverified` (C194), so the brief should show how a judgement could come to cover it at all.
- [x] **Criterion 3 ("L4 refuses exactly the files it refuses today") has no check, and the brief does not say so for L4.** The freeze in 7(c) skips the whole L4 bullet and the whole R5 *Under an `unverified` row* passage, which are the only passages the patch should edit. The commands in 7(b) check the decide table, which does not state L4's refusals. Meanwhile criterion 3 lets Do add to L4 "a clause that separates the two rules". The falsifiability note says (b) to (d) "only show that nothing else moved", but they cannot show that L4 did not move. Either forbid editing L4's two "where…" items (`v1.md:862-867`) and freeze them, allowing only an added pointer sentence, or name the L4 diff as an explicit reviewer check.
- [x] **The cases never show why the preserved judgement matters.** A judgement covers an exact multiset, and "a changed entry … is not covered" (`v1.md:1203-1205`). So after T and its copy are deleted or edited, coverage of them defers or permits nothing: in C213 the only difference between red and green is the stored `unrelated` value. The practical harm appears when the same entries come back, for example when a deletion is reverted: the judgement is then either still in force or silently gone. The brief mentions restoration only as out of scope for `u` under L4. Either say in the case that the check is on `reviews.baselines[…].unrelated`, or add a last step to C213 in which the user restores T and the copy and the next review still finds both covered (its line is `-` either way, so the case must name the record).
- [x] C1 Spec — Agree on an observable C213 outcome for the supplied base. The brief requires rejection via `x` followed by an `evidence_only` review, but R10 refuses `x` and that offer has been withdrawn. `docs/design/specs/review-file/v1.md:1735`, `docs/design/specs/review-file/v1.md:159`
- [x] T5 Judgment — Accept the brief’s path-based prior-art search or require corroboration before sign-off. The supplied base contains neither case ID, and its single local commit and lack of a remote leave merged and closed-unmerged PR history unavailable for independent confirmation. `brief.md:42`, `docs/design/specs/review-file/v1.md:2835`
- [x] `docs/design/specs/review-file/v1.md:2836`, `:859`: the patch departs from criteria 4 and 6 of the brief, and the brief looks out of date rather than the patch wrong. The brief wants C213 to save `x` on `3b5d7f`, get `rejected`, and then show `u` on the line in the next review. On this base no review file can reject a row (`v1.md:856`), so C213 uses `s` instead, and C213 is listed in the `skip` row of the decide table. The `s` outcome agrees with C191 (`v1.md:2819`). Two things follow. The case no longer shows a visible `u`, only the content of the review record. And check (c), the freeze, is not empty as the brief requires: it prints the changed `skip` row, and nothing else. Please confirm the substitution.
- [x] `docs/design/specs/review-file/v1.md:1502-1503`: two limits that the brief leaves to sign-off. (1) A user who clears a `u` on the own entry's line gets exit 0 and the judgement stays, with nothing in the specification telling them so. R5 still says "v1 accepts **one** limit here" (`v1.md:1514`), and question 54 (`v1.md:3246-3251`) covers only a `held_match` with `chosen`, so this second limit is not listed as one. (2) The rule also covers a create through its proposal ID (`v1.md:1500-1501`), but no case shows that branch. Accept both, or ask for an open question and a case.
- [x] C1 Spec — Approve the `s`-and-record-readback criterion for C213 and the corresponding freeze exception. The brief calls for `x` followed by an `evidence_only` review. This base reserves rejection for `resolve --reject` and has withdrawn that offer. `docs/design/specs/review-file/v1.md:159`, `docs/design/specs/review-file/v1.md:1545`, `docs/design/specs/review-file/v1.md:2836`
- [x] T5 Judgment — Confirm the affected-path prior-art search is current before sign-off. The brief records PR #306 and a search of closed-unmerged work. The supplied target has one synthetic commit and no remote to verify the merge history or closed work. `brief.md:42`, `docs/design/specs/review-file/v1.md:2835`
- [x] `docs/design/specs/review-file/v1.md:859`, `:2836` (C213): success criteria 4, 6 and 7(c) are not met as written, and the brief was not updated.
- [x] C1 Spec — Confirm that C213’s `s` and saved-judgement check satisfy the brief on the #303 base. The brief asks for `x` followed by an `evidence_only` review, while the supplied spec reserves rejection for `resolve --reject` and treats `s` as a no-op on the row. `brief.md:16`, `docs/design/specs/review-file/v1.md:859`, `docs/design/specs/review-file/v1.md:1545`, `docs/design/specs/review-file/v1.md:2836`
- [x] T5 Judgment — Confirm integration order with #303. The frozen base already includes its removal of `x`, while the upstream PR is open and six other open PRs touch the same spec. Publishing against a different base could invalidate C213’s `skip` cross-reference. `docs/design/specs/review-file/v1.md:859`, `docs/design/specs/review-file/v1.md:1545`, [PR #339](https://github.com/Ralphovi/autobook/pull/339)
- [x] `docs/design/specs/review-file/v1.md:2836`, `:859`: criteria 4 and 6 of the brief are not met as written, and cannot be on this base. The brief wants C213 to save `x` on `3b5d7f` (row becomes `rejected`, next review has the offer `evidence_only` and shows `u`) and wants C213 in the table's `reject` row. The base has since withdrawn all of that: `x` is no status of a row line (`v1.md:1725` on the base), `evidence_only` is withdrawn (`v1.md:159`), and a rejected row is in no review. The patch uses `s` instead and lists C213 in the `skip` row. That is a sound replacement, but it loses something: the brief's step made the kept judgement visible in the next file, whereas after `s` it shows only in the review record. It also means check (c), run as the brief gives it, prints one difference (the `skip` row) instead of nothing. Decide whether to accept the departure.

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
- Plan advisory: 5 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
- Merge order: merge PR #339 (issue #303) before the PR for #309; C213 depends on its rejection flow.
