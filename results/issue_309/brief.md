# Brief — issue 309 / own-entry-dash-keeps-judgement

> Plan artifact. Do reads only this file. Line numbers are on `origin/main` at `57a9443`;
> where they have moved, the quoted text is the anchor. `v1.md` means
> `docs/design/specs/review-file/v1.md`, `0005` means
> `docs/design/proposals/draft/0005-beancount-ledger.md`.

- **Slug:** own-entry-dash-keeps-judgement
- **Defect:** The review-file specification lets a review file that is saved unchanged end an "unrelated" judgement. Under an `unverified` row, `review-file` writes `-` on a line that holds the row's own entry even where the judgement in force covers that line, because `u` aborts there. R5 promises "Such a `-` ends no coverage" (`v1.md:1260`), but then has `decide` pick out these lines by "the own entry the row has under the writer lock, as L4 does (C212)" (`v1.md:1260-1262`). If that entry can no longer be located when the file is saved, no line is picked out. The `-` falls under R5's ordinary replacement ("the judgement then covers an entry on a judgement line exactly where its line is marked `u` in this file", `v1.md:1224-1228`) and ends the coverage. L4 does not stop it, because the line carries no `u`. Example: the last review of C212 (`v1.md:2491`), saved as written after the user has deleted T and its copy. The rule below also decides a second file, on purpose: C192's last file with its `u` cleared, saved after the loss (*Notes for Do*). Only a `null` `held_match` is affected: where it names a line with `chosen`, R5 already goes by the review record (`v1.md:1228-1234`).
- **Success criterion:** `v1.md` states the rule below, two new cases show it, and the checks give the stated results.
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
- **Falsifiability:** Red on the base, in the plain checkout: (a) prints 0, and `v1.md:1260-1262` contains "goes by the own entry the row has under the writer lock, as L4 does (C212)" (the sentence wraps, so read it rather than grep it). By R5 as it stands, C213's and C214's files saved as written end the coverage of T and its copy. (b) to (e) are green on both sides. They show that the table's outcomes, L4's wording and the text outside the freeze's gaps did not move; they do not judge the new text in R5 or a sentence added to L4. No command can prove that the rule is right; the reviewer and the human judge that. C4-verify reports UNVERIFIABLE (exit 77) into §6, because the patch changes `docs/` only. That is expected.
- **Invariant to restore:** Under a row that is `unverified` under the writer lock, a `-` on a line whose recorded `entries` hold the row's own entry ends no coverage, whatever has happened to that entry in the ledger since the review was written. Source: R5's own guarantee for these lines (`v1.md:1251-1260`). The invariant goes no further: on other lines an unchanged `-` may end coverage by design, as on a line the judgement covers only in part (`v1.md:1207-1210`, `1224-1228`).
- **Repo + branch target:** Ralphovi/autobook @ main
- **Conflicts with:** 292, 293, 294, 303
- **Ordering note:** All five edit `v1.md`, so no two share a wave. This one has no prerequisite. #197 freezes the text and already declares `Depends on: 309`. The follow-up of #302 will revise L4, C195, C196 and C220, which is a further reason to leave L4's refusals alone here.
- **Surfaces:** data
- **Difficulty:** medium
- **Scope:** Which `-` marks under an `unverified` row end the coverage of an "unrelated" judgement, once the row's own entry can no longer be located. This includes, as a deliberate extension of the issue, a `-` the user made by clearing a `u` on that line: C212 already ignores it while the entry is there. / out of scope: when `u` is refused (L4's outcomes); the other gap PR #306 lists, that L4 can accept `u` on the own entry after it is edited, or after its `autobook-id` or an edit is restored; `search` matches, which are not an own entry (question 53); a new member in the review record or any other change to R3's shape; the accepted limit of question 54; code (`decide` refuses every file with a `u` today, `src/autobook/pipeline/decide.py:641`); proposal 0005.
- **Repro instruction:** Read C212 (`v1.md:2491`) up to its last review, assume that T and its copy are deleted, and apply `v1.md:1251-1268` and then `v1.md:1224-1228` to that review saved as written.
- **External dependencies:** `nox` `typos`
- **Test file:** none (docs only; the checks are criteria 1 to 7 and `nox -s gate`)
- **Citations expected:** `path:line` on the target branch for each changed passage. Mirror how R5 already treats `held_match` `chosen` (`v1.md:1228-1234`): the protection rests on what the review recorded, not on the ledger. Mirror C212 and C195 for the form of the cases.
- **Prior-art check (triage cycles):** Searched by path. `v1.md` was last changed by PR #306 (`a857a6b`, for #211), which added this rule, L4 and C212, and lists this gap as known. No open pull request, and none closed unmerged, touches the file. C213 and C214 are unused; #292 has C227 to C229, #293 C230 to C239, #303 C240 and up, #294 C347.
- **Disposition hint:** likely-fix

## Notes for Do

- **Why nothing new has to be recorded.** The review record keeps the `identity` of every entry on a line (R3), and staging keeps `matched_entry` and the proposal ID while the row is `unverified`. Comparing the two needs no ledger, so a lost entry changes nothing. Where another file has rejected the row since, it has a new revision, and the file exits 3 (R9, C48).
- **Do not protect every `-` once the entry is lost.** That would also satisfy C213, but it would break C195's U7 and the second half of C214.
- **A review written after the loss** shows an edited entry under its new identity, so no line holds the own one and R5's ordinary rules apply. That is right: `review-file` writes `u` on such a line where the judgement covers it.
- **C192's last file, `u` cleared.** `review-file` wrote that `u` while T was a `search` match, so here the user did change the file. C212 already says that this `-` ends nothing while T is there; C213 keeps the same answer after T is gone. This goes beyond the issue, which asks only for a `-` that `review-file` wrote, and it means that this clearing withdraws nothing. The two cannot be told apart: the review record holds no marks (R3), so this file and C212's last review give `decide` the same line, the same `-` and the same `held_match` `null`. Separating them would need a new member in the record, which is out of scope. The user can still end the judgement once the row is no longer `unverified` (C191). Name this extension in `build-notes.md`, so that sign-off decides it knowingly.
- **How T can be an entry Autobook created (C213's variant).** T moves the clearing account, which is never a source account (`0005:1175-1177`), so no other account's statement can have created it. It can come from another purchase line of the same account and amount: that row wrote T, `resolve` left it `unverified`, and the user rejected it. T then stays as the user's, with its `autobook-id`, and its claim is released (`0005:1494-1501`; C193), so `3b5d7f` finds it as its `search` match. State this in one clause. If a rule turns out to forbid it, say so in `build-notes.md` and do not invent another route.
- **No case for the row's own create.** The rule covers it through L4's definition, but no case shows it. L4 refuses `u` on that entry while the row is `unverified` (C194), and before the write it does not exist. The only route Plan found takes several steps by hand: after an undo, the user puts the removed entry back, judges it with `u`, removes it again and approves the create, which writes the same `autobook-id` once more. Repeat this limit in `build-notes.md` for sign-off.
- **C214's order matters.** The fee is booked after the reapproval. Before it, its `u` would stand beside the `m` the user types, and that aborts (R1).
- All data in the cases stays visibly synthetic. No block is added to E4; the cases describe the files.
- The freeze, for `bash`. It leaves out L4, R5's *Under an `unverified` row* up to "v1 accepts one limit here", the two new cases and the three lists of criterion 6:

  ```
  fz() { awk '/^- \*\*L4, /{s=1} /^\*\*File-level rules\.\*\*/{s=0} /^\*\*Under an `unverified` row\.\*\*/{s=1} /^v1 accepts one limit here\./{s=0} !s&&NF' "$1" | sed -E '/^\| C21[34] \|/d; s/C210 to C21[0-9] and C220/C210 to C21x and C220/; /^\| `unverified` .*\| (`keep`, `omitted`|`reject`) \|/s/, C21[34]//g'; }
  diff <(fz B) <(fz V)
  ```

  If a passage outside the freeze's gaps has to change for the text to agree with itself, change it, and list it with its reason in `build-notes.md`.

- The L4 check, for `bash`. It compares L4 word by word, so a new line break does not matter, and prints every word of the base that is gone:

  ```
  l4() { awk '/^- \*\*L4, /{s=1} /^\*\*File-level rules\.\*\*/{s=0} s' "$1" | tr -s ' \n' '\n\n'; }
  diff <(l4 B) <(l4 V) | grep '^<'
  ```

## STOP discipline

Draft only until Check sign-off. Pushing to a feature/draft branch and opening a
draft PR MAY happen during the cycle (useful for CI feedback). The PR MUST NOT be
marked ready before sign-off accepts.

Plan-review response: the brief was revised on all five findings of `plan-advisory-plan-reviewer.md`.

- Invariant too wide: accepted. It is narrowed to the lines that hold the row's own entry, and the citation of 0005 is dropped.
- C213's cleared `u`: kept, and now stated in Defect, Scope and Notes as a deliberate extension. The review record cannot tell this file from the one the issue describes.
- Branches without a case: C213 gains a variant with an `autobook-id`. The create has no case; Notes say why. For sign-off: accept that limit, or ask for a case.
- L4 unchecked: accepted. L4's words are frozen, only a pointer may be added, and check (d) tests it.
- Why the judgement matters: accepted. C213 names the record it compares, and a new step restores the entries and shows the `u` in the next review.

## Iteration 1 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 1): rebuilding for the implementation-level findings — C4 Verification (red→green) — Decide whether the specification trace is sufficient for sign-off. The count went 0→2 and the frozen CI gate passed, while the behavioral gate exited 77 for a docs-only patch and the named table validators were unavailable. `gate-logs/C4-ci.log:177`, `gate-logs/C4-verify.log:10`, `brief.md:26`; `docs/design/specs/review-file/v1.md:2836` (C213, the `autobook-id` variant): the stated route to the variant does not always lead there. The case says `resolve --reject` released the other purchase line's claim on T, "so that `3b5d7f` found T as its `search` match". But `propose` searches again for a `rejected` row too, and where it finds exactly one candidate it brings the row back with that entry as its match (`docs/design/proposals/draft/0005-beancount-ledger.md:2877-2880`, `:2920-2924`). Lines are searched by post date, then proposal ID, and the first match claims the entry (`src/autobook/pipeline/correlator.py:158-162`, `:169`). **Failing case:** the rejected line has the same date as `3b5d7f` (2026-09-08, T's date in E4) and a proposal ID that sorts before it. The next `propose` gives T back to the rejected line, and `3b5d7f` never holds T, so the variant's setup does not exist. One clause fixes it, for example that the rejected line's proposal ID sorts after `3b5d7f`'s, so `3b5d7f` is searched first. The rule itself is not affected.. Deferred, not addressed here: 9 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v1/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 2 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 2): rebuilding for the implementation-level findings — C4 Verification (red→green) — Decide whether the specification trace and independent table comparison suffice for sign-off. The case count went 0→2 and the frozen CI gate passed, while the behavioral gate exited 77 and the two named table validators were absent from the bundle. `docs/design/specs/review-file/v1.md:2836`, `gate-logs/C4-ci.log:177`, `gate-logs/C4-verify.log:10`, `brief.md:26`. Deferred, not addressed here: 8 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v2/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 3 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 3): rebuilding for the implementation-level findings — C4 Verification (red→green) — Decide whether the specification trace and independent table comparison suffice for sign-off. The case count went 0→2 and the frozen CI gate passed. The two named table validators were absent, and the behavioral gate exited 77 because the patch ships no executable test. `brief.md:26`, `gate-logs/C4-ci.log:177`, `gate-logs/C4-verify.log:10`. Deferred, not addressed here: 8 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v3/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).
