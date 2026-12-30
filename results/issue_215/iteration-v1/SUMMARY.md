# Result — issue 215 / review-file-drop-orphan-and-rebind

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: Proposal 0005 now makes the ledger lead (#214, merged as PR #216). Orphaned claims, rebinding, the orphan *repair* and the pause of matching in an account are all gone from it.
  - `match_source` is `search | chosen` only (`0005:2673-2674`).
  - A matched entry the user edits sends its row back to `pending` with a new revision, and the next `propose` searches again (`0005:1496-1515`, *A matched entry that changes*).
  - On `main`, 0005 has 0 occurrences of `orphan`, `rebound` or `rebind`.

  The review-file spec still defines all of it, with 329 matching lines (`grep -ciE 'orphan|rebound|rebind|repair|paus'`):
  - the offer `orphan` and the `(orphaned match)` rendering (`v1.md:94`, `:101`, `:165`, `:172`, `:196`, `:317`);
  - the review-record fields `orphaned_claim` and `held_match` with `rebound` (`v1.md:549-551`);
  - R4's rebind and repair decisions and the `repaired` match source (`v1.md:771-775`);
  - the `Orphaned` axis of the decide table (`v1.md:776-779`), and the pause paragraph (`v1.md:807-811`);
  - *The pause in a review* (`v1.md:1129`);
  - the examples E1 and E6, 57 of the 196 cases, and the Open questions built on them.

  So an implementer reading the spec builds states that 0005 no longer has. #211 is blocked behind this change, because its rules would otherwise have to be written against `rebound` and orphaned claims.
- Success criterion: Two trees: the patched tree, and BASE = `origin/main`, the base the driver resets to. Wave 0 sets no `$PDCA_VERIFY_BASE`. Every command runs from the harness root with `python3 -I`, and Do pastes each command and its output into `build-notes.md`.
  - **Precondition.** On BASE:
    - (T) exits 0;
    - (R) shows 0 problems against itself;
    - the six live-cell pins below pass;
    - the three removal pins fail;
    - (P) prints 319 and (P2) prints 5.

    If any of these does not hold, Do stops and reports.
  - **(T)** `results/issue_199/check-decision-table.py <patched v1.md>` exits 0. The table keeps its header and axes **unchanged**, because the checker pins them (`check-decision-table.py:17-26`). It stays a partition: every live (non-`unreachable`) row names at least one existing case.
  - **(K)** `results/issue_203/check-pinned-cells.py --pins-from results/issue_215/brief.md <patched v1.md>` exits 0 with `9 pins, 0 failing`.
    - **The removal pins.** Every cell carrying a value that 0005 no longer has becomes `unreachable`, and the reason names 0005 §8.2, *A matched entry that changes*:
      - `pin: Match=rebound,repaired => unreachable`
      - `pin: Orphaned=yes => unreachable`
      - `pin: Offer=orphan => unreachable`
    - **The live-cell pins.** These are the six live rows whose Outcome text mentions orphans, rebinds or repair today. Their wording changes, but their outcome kind does not:
      - `pin: Status=approved; Match=none,search,chosen; Orphaned=no; Offer=other; Decision=keep,omitted => record`
      - `pin: Status=unverified; Match=none,search,chosen; Orphaned=no; Offer=other; Decision=reject => record`
      - `pin: Status=unverified; Match=chosen; Orphaned=no; Offer=other; Decision=match; Same=yes; Edited=no => record`
      - `pin: Status=applied; Match=none,search,chosen; Orphaned=no; Offer=other; Decision=keep,omitted => no-op`
      - `pin: Status=applied; Match=none,search,chosen; Orphaned=no; Offer=other; Decision=create,confirm,match; Same=yes => no-op`
      - `pin: Status=applied; Match=none,search,chosen; Orphaned=no; Offer=other; Decision=skip,reject => exit 5`
  - **(R) No live outcome changes except the rewording (mechanical freeze).** `results/issue_199/check-table-ownership.py --diff BASE PATCHED --own Match=rebound,repaired --own Orphaned=yes --own Offer=orphan` prints `diff: 3360 cells, 2856 owned (…), 103 problems`. It must print exactly **103**, no more and no fewer.
    - Those 103 are the live cells of the six rows pinned above: BASE lines 816, 852, 855, 864, 865 and 869 contribute 24 + 12 + 1 + 24 + 18 + 24.
    - (P) forces every one of those cells to change, because each row's BASE text contains a removed term.
    - So exactly 103 means that no other live cell's Outcome changed. The other 401 of the 504 live cells keep their Outcome text, normalised.
    - Dry-run of BASE against itself: `2856 owned (0 changed), 0 problems`.
    - If Do finds a live cell whose outcome 0005 now contradicts on substance, not just in wording, it does **not** change it. It stops and reports, because that is a design decision.
  - **(P) Nothing left to reach.** This command prints at most `3`:

    ```
    grep -iE 'orphan|rebound|rebind|repair|paus' <v1.md> | grep -vE '^\| Status \| Match \| Orphaned \|' | grep -vE '^\|[^|]*\|[^|]*\|[^|]*\|[^|]*\|[^|]*\|[^|]*\|[^|]*\| unreachable' | wc -l
    ```

    The only lines it may still match are the first lines of the legend items **Match**, **Orphaned** and **Offer** (`v1.md:770-779` on BASE). Each of those items says, in one line, that the value or axis is kept only so the checked table keeps its format, and that every cell carrying it is `unreachable` (0005 §8.2). Do lists the surviving lines in `build-notes.md`. On BASE the command prints `319`.

    **(P2) The `unreachable` reasons do not re-explain the removed states.** (P) exempts every `unreachable` row whole, so this closes that gap. It looks only at the Outcome column (field 9), not the axis columns that must still carry `rebound`, `repaired`, `yes` and `orphan`. This command prints `0`:

    ```
    awk -F'|' '/^\|/ && $9 ~ /^ *unreachable/ && tolower($9) ~ /orphan|rebound|rebind|repair|paus/' <v1.md> | wc -l
    ```

    On BASE it prints `5` (rows `v1.md:844`, `:860`, `:874`, `:875` and `:876`, dry-run 2026-12-21). A reason for a removed value names 0005 §8.2, *A matched entry that changes*, and says that 0005 has no such state. It does not use the removed terms.
  - **(A)** `results/issue_198/check-0005-anchors.py <patched v1.md> <0005 on main>` exits 0. On BASE it reports 14 fragments and 0 unresolved.
  - **(6)** `nox -s gate` passes (C4-ci), including `nox -s docs` and typos.
  - **(C) Unchanged, checked by judgement:**
    - the rules for live states;
    - the `search` and `chosen` paths, which are now the only match sources;
    - the trade-screen, §7 FX-confirmation and multi-currency chosen matches (`0005:1530-1533`);
    - R5's evidence-only decision;
    - G1, G2 and G3;
    - #211's deferral sentences (`v1.md:1082-1083`, `:1550`, C13's parenthetical). Those belong to #211 and stay as they are.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: `docs/design/specs/review-file/v1.md` only. Remove every rule, record field, offer, rendering, example passage, case and Open question that exists only for orphaned claims, rebinding, orphan repair or the pause. Specifically:
  - R1's `orphan` offer and `(orphaned match)`. Candidate lines remain for chosen matches only: trade screens, §7 FX confirmations and multi-currency sources.
  - R3's `orphaned_claim` field and the `rebound` value of `held_match`, plus the review-record text that serves them.
  - R4's rebind, the repair, the `repaired` source, the restore from `human_correction`, and *The pause in a review*.
  - The decide table:
    - The axes stay. Every cell whose Match is `rebound` or `repaired`, whose Orphaned is `yes` or whose Offer is `orphan` becomes `unreachable — …`. Collapsing them into as few rows as the partition allows is preferred.
    - A straddling row is split so that its live cells keep their Outcome.
    - The six pinned rows lose their orphan/rebind wording and keep their kind.
    - The legend says why the dead values remain.
    - The pause paragraph goes.
  - The examples E1 and E6, and every case:
    - A case whose setup or expected result depends on a removed state is **withdrawn**. Its ID is not reused.
    - A case that only mentions one in passing is **reworded**, and its expected result stays the same. The rewording keeps **none** of the terms `orphan`, `rebound`, `rebind`, `repair` or `paus…`, because (P) counts every case row. A case that cannot be stated without them is withdrawn instead.
    - If a live row loses its last case, Do rewords a remaining case to cover it or adds one numbered **C220 onwards**. C187–C199 and C210–C219 are reserved for #211.
    - *Conformance*'s case-range sentences (`v1.md:1327-1330`) are updated to match, in this form:
      - The ranges keep their spans (for example "C116 to C169"), so that they keep reading as the IDs each rule owns.
      - Each rule's sentence is followed by one sentence that lists the withdrawn IDs inside its ranges: "Within these, C…, C… are withdrawn (0005 §8.2) and their IDs are not reused."
      - A range whose IDs are all withdrawn is dropped from the sentence and listed as withdrawn.
      - So no sentence claims that a withdrawn case exists.
  - The Open questions that only concern removed states are removed. Numbering is renumbered only if the spec's convention requires it, and `build-notes.md` maps old numbers to new.
  - `build-notes.md` lists each withdrawn case, each reworded case and each removed Open question, each with its BASE line.

  **Out of scope:**
  - any change to 0005, 0004 or the harness checker scripts;
  - the table's header and axes;
  - any live cell's outcome;
  - #211's `unverified` rendering and pre-mark (#211);
  - 0005 §12 *A split the user writes* (a separate issue, see *Ordering note*);
  - **the code**: `src/autobook/pipeline/review_file.py`, `review_parser.py`, `decide.py`, `staging.py` and their tests still implement orphan, rebind and repair (`grep -rli 'orphan\|rebound' src` on `main`). Removing that is a follow-up implementation issue (#32/#194 follow-up) for the human to file;
  - tracker edits.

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

Review #215 aligns the draft review-file v1 spec with proposal 0005 by retiring orphaned claims, rebinding, repair, and account-wide pauses while preserving reachable decisions.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm prior art for the affected spec path before sign-off. The brief records merged work by path and a keyword search for removal attempts, but the single-commit snapshot cannot establish whether a closed or rejected attempt touched this path (`brief.md:144`). |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, the two brief scans returned 319 and 5, and an independent table expansion found 658, 808, and 1,090 mismatches on the removal pins while all six live pins held (`brief.md:83`). |
| C3 Change | PASS | The patch stays within the draft spec and preserves the three #211 deferrals, keeping the implementation and the later rendering decision outside #215 (`docs/design/specs/review-file/v1.md:951`, `docs/design/specs/review-file/v1.md:1399`, `docs/design/specs/review-file/v1.md:1549`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Decide whether the independent document checks suffice or obtain the named harness checker results. After restoration the scans returned 3 and 0, all nine independently evaluated pins passed, and local docs and spelling passed. The bundle lacks the issue-specific checker scripts, and pytest verification exited 77 for this docs-only change (`gate-logs/C4-verify.log:10`, `gate-logs/C4-ci.log:148`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Qualify the reset explanation so an edited match cannot be read as releasing an `unverified` row's hard hold. The reason applies across every status, whereas proposal 0005 keeps that hold across identity loss and limits automatic reset to the ordinary apply path (`docs/design/specs/review-file/v1.md:805`, `docs/design/proposals/draft/0005-beancount-ledger.md:1478`, `docs/design/proposals/draft/0005-beancount-ledger.md:2350`). |
| T1 Structure | FAIL | Preserve the visible Open question identifiers so readers can resolve the citations. Rendering displays source questions 27, 29, 31, and 32 as 24, 25, 26, and 27, leaving references such as question 31 without a visible target (`docs/design/specs/review-file/v1.md:922`, `docs/design/specs/review-file/v1.md:1827`). |
| T2 Shape | PASS | The unchanged axes expand to 3,360 cells with no gaps or overlaps. All 2,856 owned cells are unreachable, and exactly the six pinned rows account for all 103 live-cell wording changes with their outcome kinds preserved (`docs/design/specs/review-file/v1.md:773`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | This round changes one Markdown spec and leaves runtime code, dependency declarations, and test discovery inputs untouched. The test-environment gate took its no-change path (`gate-logs/C4-testenv-collect.log:10`). |
| T4 Contribution | N/A | The contribution gate deferred because the PR description and commit message are drafted after Check. The substantive audit runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm whether C220 should normatively allow rejecting the lone row after its matched entry disappears. The case uses source accounts from journal evidence to decide which rows might still be held, and the recovery spec owns that footprint (`docs/design/specs/review-file/v1.md:1682`, `docs/design/specs/review-file/v1.md:1885`, `docs/design/proposals/draft/0005-beancount-ledger.md:1485`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm that the retained examples and cases give #211 an adequate review-file contract while the runtime alignment and user-written split work proceed separately (`docs/design/specs/review-file/v1.md:1170`, `brief.md:124`). |

The disposable target matched the patch, and the patch was restored after the baseline run. The independent table check found an existing case for every non-unreachable row and resolved all 14 proposal fragments. The full local Nox run reached dependency installation but the offline environment lacked the required packages. The frozen CI run completed all eight sessions and reported 3,192 tests passed and 15 deselected (`gate-logs/C4-ci.log:118`, `gate-logs/C4-ci.log:148`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 215

All line numbers are in `docs/design/specs/review-file/v1.md` on the patched tree, unless they start with `BASE` or `0005`.

## Findings

- NEEDS-HUMAN [impl] — **Pre-marking no longer covers an `approved` `chosen` row whose matched entry was edited or deleted.** `v1.md:943-949` says `review-file` MUST write `m` on the line "that stands for the recorded entry alone", and names one exception: R2 shows the entry on one line with an identical one.
  - *Failing case:* save F1 with `m` on Q for `c9e2d5` and record it. The user edits Q's narration. Run `review-file` before the next `apply`. No line stands for Q and no identical entry shares one, so the MUST cannot be met and the held form does not apply.
  - *The state is reachable:* 0005 returns such a row to `pending` only at apply (`0005:1520-1522`). Until then staging still holds `approved` / `chosen`.
  - *BASE covered it:* the row was shown orphaned, with no `m` and `held_match` `null`. C200's last step tested the review written then. The patch deleted both with no replacement.
  - *Fix:* say that where the recorded entry no longer resolves, `review-file` writes no `m` and records `held_match` `null`, as R3's "`null` where the row has none of these" (`v1.md:539`) already implies. Add a case numbered C221 or later.

- NEEDS-HUMAN [impl] — **G2's held-match exception, read literally, accepts an entry that no longer exists.** `v1.md:913-919` replaces "resolves to exactly one entry" with "may resolve to **at most** the held `count` entries … and each must still have the held `fingerprint`".
  - *Failing case:* from F10's state, the user deletes both Q and its copy, and F10 is saved as written. Q's identity resolves to 0 entries, which is at most 2, and the fingerprint check is vacuous. The decide table then records the `match` on a missing entry.
  - *BASE covered it:* the `Orphaned=yes`, `Offer=other`, `match` cell gave exit 5 before G2 mattered. That cell is now `unreachable`, so G2 is the only guard.
  - *The text covers only part of it:* the following sentence refuses "a further copy … or an edit", not a deletion. C200 (`v1.md:1677`) tests only a copy and an edit.
  - *Fix:* require at least one and at most `count` entries, and add the deletion to C200.

- NEEDS-HUMAN [impl] — **The basic stale-match refusal lost its test cases, although the behaviour is still live.** No remaining case covers a hand-written matched entry that is edited after the decision, on a `pending` or `approved` row, when the same `a` or `m` file is saved again.
  - *What was withdrawn:* BASE C121 (first step: `m` on Q, Q edited, same file again) and BASE C133 (F1's confirm of P, P edited, F1 again). Their result, exit 5, still follows from G2, because the identity no longer resolves.
  - *What is left:* C136 edits an entry Autobook created, which still resolves by `autobook-id`. C179 is an `unverified` row. C200 is a held match. C124 is a duplicate, not an edit.
  - *Consequence:* a `decide` that skips the resolve check for an ordinary confirm or `m` passes every listed case, and *Conformance* (`v1.md:1169`) defines conformance by those cases. This is the state 0005 describes in *A matched entry that changes*.
  - *Fix:* add a case (C221 or later) for both the confirm and the chosen match, and cite it in G2.

- NEEDS-HUMAN [impl] — **The Open questions now render with numbers that do not match the references to them.** The source numbers of the first list jump from 23 to 27, 29, 31 and 32 (`v1.md:1827`, `:1835`, `:1839`, `:1860`). CommonMark uses only the first number of an ordered list, so these render as **24, 25, 26 and 27**.
  - *Checked:* rendered with `markdown-it`. BASE has no mismatch.
  - *Failing case:* "question 29" (`v1.md:950`, C33 at `:1565`) and "question 31" (`:922`, `:1742`) point to numbers the rendered page does not show. Questions 34 to 36 are a separate list and still render correctly.
  - *Fix:* renumber and update the references, or keep a one-line "withdrawn" item at 24, 25, 26, 28 and 30. The placeholders must not use the terms that check (P) counts.

## Attempted and not refuted

- **Decide table.** I rebuilt the check independently from the patched file and the target's `HEAD`. All 3360 cells are covered exactly once in both trees. Of the 504 live cells, exactly 103 change, all from BASE rows 816, 852, 855, 864, 865 and 869. All 2856 removed cells are `unreachable`. This matches (R) and (K) in substance. The harness checker scripts are not among my inputs, so I did not run them.
- **(P) and (P2).** (P) prints 319 on BASE and 3 on the patched tree, and the 3 are the legend lines the brief allows. (P2) prints 0.
- **Case bookkeeping.** 52 cases are withdrawn and C220 is added. The withdrawn-ID sentences (`v1.md:1175-1182`) list exactly those 52. No other text cites a withdrawn case, and every live table row names an existing case.
- **Dangling references.** None found to K1, L2, L3, F2, F3, F8, F9 or the removed questions. No link definition is unused.
- **0005 quotations.** The reworded quotations in questions 12 and 23 are in the current 0005.

## On the gate evidence

- `C4-ci` passing says nothing about this change's meaning: it runs code tests, typos and link checks, and none of them reads the decide table or the cases. `C4-verify` is UNVERIFIABLE by design for a docs-only patch.
- The brief's checks (T), (K), (R), (P) and (P2) test the table and the vocabulary only. The first three findings are in prose rules and case coverage, which those checks cannot see.

<!-- pdca:leaf-complete -->

### Advisory — security-review

Attacker-reachable inputs touched: none. No attacker-reachable input touched: the patch changes only `docs/design/specs/review-file/v1.md`, so no parser, ledger writer, model adapter or other runtime path changes.

No findings.

What I checked, because the spec governs how a user-edited review file is decided:

- With the orphan exit-5 cells gone, a saved review can record a create over a `chosen` match whose entry was edited afterwards. This needs the user's own `a`, and nothing is written at `decide`. It is consistent with 0005 §8.2, *A matched entry that changes* (`docs/design/proposals/draft/0005-beancount-ledger.md:1516`). I found no new route to a booking without approval. This was a reading of the spec, not a run, and I did not read the whole diff, including most of the case table.
- `src/autobook/pipeline/decide.py:160` and `:201` still implement the rebind and orphan states that the spec now calls unreachable. The brief puts that code out of scope as a follow-up for the human to file, so it is not a finding against this diff.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Confirm prior art for the affected spec path before sign-off. The brief records merged work by path and a keyword search for removal attempts, but the single-commit snapshot cannot establish whether a closed or rejected attempt touched this path (`brief.md:144`).
- [ ] C4 Verification (red→green) — Decide whether the independent document checks suffice or obtain the named harness checker results. After restoration the scans returned 3 and 0, all nine independently evaluated pins passed, and local docs and spelling passed. The bundle lacks the issue-specific checker scripts, and pytest verification exited 77 for this docs-only change (`gate-logs/C4-verify.log:10`, `gate-logs/C4-ci.log:148`).
- [ ] C5 Causal adequacy — Qualify the reset explanation so an edited match cannot be read as releasing an `unverified` row's hard hold. The reason applies across every status, whereas proposal 0005 keeps that hold across identity loss and limits automatic reset to the ordinary apply path (`docs/design/specs/review-file/v1.md:805`, `docs/design/proposals/draft/0005-beancount-ledger.md:1478`, `docs/design/proposals/draft/0005-beancount-ledger.md:2350`).
- [ ] T5 Judgment — Confirm whether C220 should normatively allow rejecting the lone row after its matched entry disappears. The case uses source accounts from journal evidence to decide which rows might still be held, and the recovery spec owns that footprint (`docs/design/specs/review-file/v1.md:1682`, `docs/design/specs/review-file/v1.md:1885`, `docs/design/proposals/draft/0005-beancount-ledger.md:1485`).
- [ ] Validation — fitness-to-purpose — Confirm that the retained examples and cases give #211 an adequate review-file contract while the runtime alignment and user-written split work proceed separately (`docs/design/specs/review-file/v1.md:1170`, `brief.md:124`).
- [ ] **Pre-marking no longer covers an `approved` `chosen` row whose matched entry was edited or deleted.** `v1.md:943-949` says `review-file` MUST write `m` on the line "that stands for the recorded entry alone", and names one exception: R2 shows the entry on one line with an identical one.
- [ ] **G2's held-match exception, read literally, accepts an entry that no longer exists.** `v1.md:913-919` replaces "resolves to exactly one entry" with "may resolve to **at most** the held `count` entries … and each must still have the held `fingerprint`".
- [ ] **The basic stale-match refusal lost its test cases, although the behaviour is still live.** No remaining case covers a hand-written matched entry that is edited after the decision, on a `pending` or `approved` row, when the same `a` or `m` file is saved again.
- [ ] **The Open questions now render with numbers that do not match the references to them.** The source numbers of the first list jump from 23 to 27, 29, 31 and 32 (`v1.md:1827`, `:1835`, `:1839`, `:1860`). CommonMark uses only the first number of an ordered list, so these render as **24, 25, 26 and 27**.
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/specs/review-file/v1.md)
- [ ] The root cause holds. On `12f1bee`, `v1.md` has 329 lines matching `orphan|rebound|rebind|repair|paus` and 113 matching `rebound`. 0005 has 0 matches for `orphan|rebound|rebind`. `0005:2673-2674` reads `search | chosen`. `0005:1496` is the start of *A matched entry that changes*. The `v1.md:94` citation (`(orphaned match)`) also matches.
- [ ] Criterion (R) is exact but fragile. It requires exactly 103 problems, which is the sum 24 + 12 + 1 + 24 + 18 + 24 over six BASE rows. Splitting straddling rows may legitimately alter cell counts or normalised text of live cells that were not pinned. Examples are the `unverified` rows 847, 849 and 852, whose Match lists contain `rebound`, and the row-856/859 style rows that mix live and dead values. The brief says the live cell's Outcome text must stay the same. Rows 847, 849 and 852 mention "claim" and "pause" wording only inside rows that do or do not contain a removed term. If (P) forces rewording of cells the brief did not pin, (R) is not 103. The brief tells Do to stop and report on any mismatch. So the plan has no route for "103 is wrong, but the substance is right", and the human will probably have to adjudicate. I could not run (R) because the checkers are not in the target.
- [ ] Criterion (P) has a gap. It prints at most 3 and ignores any line that has `unreachable` in column 8 or that starts with the table header. The `|[^|]*...| unreachable` filter exempts every row that is `unreachable` and mentions the terms, however long its reason text. A rewritten reason that re-explains the removed states would pass (P). The hit count of 3 also relies on prose lines that sit outside tables. C-case rows (`| C178 | R6 | … rebind …`) match the grep, so withdrawn cases must be fully deleted. Rewording a case cannot keep any of these words. That is stricter than the "mentions in passing" wording in Scope. For example, a reworded case that still says "orphan" is allowed by Scope but fails (P).
- [ ] The case-range bookkeeping carries a risk. `v1.md:1327-1330` currently lists R4 as "C13, C14, C24 to C33, C116 to C169 and C200 to C209" and R6/G1 as "C13, C44 to C48 and C170 to C186". The last case on BASE is C209. The brief reserves C187-C199 and C210-C219 for #211 and starts new cases at C220. A withdrawn ID leaves a gap in the range sentences, which are written as contiguous ranges. The brief does not say whether the sentence should list the gaps or keep the ranges. Please state which. Otherwise a checker or reviewer can read the sentence as a false claim.
- [ ] Scope is large for one patch. The brief's own difficulty note says 47 of 76 rows, 57 cases, E1, E6, R1-R4 and the Open questions change. It also bundles a judgement call: "reword remaining case to cover a live row or add C220+". The mechanical gates cannot check whether that judgement is right. The brief says so, but it is a risk. Consider whether the Open-question removals and the example rewrites should be reviewed in a separate pass from the decide-table work. This is advisory only, since it is still one logical fix.
- [ ] The dependency declarations are inconsistent. The brief has `Conflicts with: 211`, yet the Ordering note says "#211 depends on this issue" and "#211's (K) pins are restated for the tree this patch leaves". Both edit only `v1.md`. If #211 rebases onto this patch, the conflict is intended and sequential, and the declaration reads oddly. No `Depends on` is declared for #215 itself, which is fine because #216 is merged. I could not check `dependency-state.json` because it is absent. Please confirm that Conflicts-with, rather than a Stacks-on, is what the harness needs to serialise the two.
- [ ] Comment 2 on #215 asks for "the spec's rule that amounts are never edited" to be narrowed, with conformance cases. The brief defers this to a new issue the human files before publish. That is a deliberate scope cut, but the issue says "Fixes #215" would close it while the second comment's work stays undone. Please do not close #215 with `Fixes` until that follow-up exists, or use `Refs`. The brief's `Closing: Fixes #215` conflicts with its own "Not closed by this PR" note.
- [ ] Criterion (6), `nox -s gate`, is hard to check from the brief. The brief says C4-verify gives UNVERIFIABLE for docs-only patches. So the binding check is the host harness scripts, which are outside the target repo. Their paths are `results/issue_199/...`, `results/issue_203/...` and `results/issue_198/...`, and `results/` does not exist in the target checkout. Do must run them from the harness root as stated. If a Do sandbox lacks those checkers, the red→green is unverifiable. The brief addresses this only by saying "Do stops and reports" on the Precondition.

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
- Iteration delta (if iterating): Auto-iterate (round 1): rebuilding for the implementation-level findings — C4 Verification (red→green) — Decide whether the independent document checks suffice or obtain the named harness checker results. After restoration the scans returned 3 and 0, all nine independently evaluated pins passed, and local docs and spelling passed. The bundle lacks the issue-specific checker scripts, and pytest verification exited 77 for this docs-only change (`gate-logs/C4-verify.log:10`, `gate-logs/C4-ci.log:148`).; C5 Causal adequacy — Qualify the reset explanation so an edited match cannot be read as releasing an `unverified` row's hard hold. The reason applies across every status, whereas proposal 0005 keeps that hold across identity loss and limits automatic reset to the ordinary apply path (`docs/design/specs/review-file/v1.md:805`, `docs/design/proposals/draft/0005-beancount-ledger.md:1478`, `docs/design/proposals/draft/0005-beancount-ledger.md:2350`).; **Pre-marking no longer covers an `approved` `chosen` row whose matched entry was edited or deleted.** `v1.md:943-949` says `review-file` MUST write `m` on the line "that stands for the recorded entry alone", and names one exception: R2 shows the entry on one line with an identical one.; **G2's held-match exception, read literally, accepts an entry that no longer exists.** `v1.md:913-919` replaces "resolves to exactly one entry" with "may resolve to **at most** the held `count` entries … and each must still have the held `fingerprint`".; **The basic stale-match refusal lost its test cases, although the behaviour is still live.** No remaining case covers a hand-written matched entry that is edited after the decision, on a `pending` or `approved` row, when the same `a` or `m` file is saved again.; **The Open questions now render with numbers that do not match the references to them.** The source numbers of the first list jump from 23 to 27, 29, 31 and 32 (`v1.md:1827`, `:1835`, `:1839`, `:1860`). CommonMark uses only the first number of an ordered list, so these render as **24, 25, 26 and 27**.. Deferred, not addressed here: 10 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-23

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 8 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
