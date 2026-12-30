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

Issue #215 aligns the draft review-file spec with proposal 0005 by retiring orphaned claims, rebinding, repair and account-wide pauses while preserving reachable decision-table outcomes.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief identifies the upstream state change and sets measurable limits on the removal and on changes to reachable decisions (`brief.md:25`, `docs/design/proposals/draft/0005-beancount-ledger.md:1516`). |
| C2 Reproduction (red pre-fix) | PASS | Stashing the patch reproduced both forbidden-term scan counts (319 and 5) and the three removal pins failed at 658, 808 and 1,090 cells. All six live pins passed on the base (`brief.md:26`, `docs/design/specs/review-file/v1.md:749`). |
| C3 Change | PASS | The diff is confined to the draft spec and the six live pinned rows account for all 103 changes outside the removed cells. The FX interaction requires a separate design decision described under C5 (`docs/design/specs/review-file/v1.md:779`, `docs/design/specs/review-file/v1.md:1208`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Decide whether to accept the independent document replay in place of the four named harness checkers, which were absent. All nine pins passed and the scans returned 3 and 0. The frozen CI passed, and the pytest verification wrapper exited 77 before running tests because this is a docs-only patch (`brief.md:135`, `gate-logs/C4-ci.log:148`, `gate-logs/C4-verify.log:10`). |
| C5 Causal adequacy | NEEDS-HUMAN | Decide how the existing G3 refusal should apply when a staged `search` match becomes an FX offer before re-review. The new rendering lets an unchanged file through, but G3 still aborts the whole file on an explicit `a` that 0005 allows for an otherwise valid create (`docs/design/specs/review-file/v1.md:938`, `docs/design/specs/review-file/v1.md:1018`, `docs/design/proposals/draft/0005-beancount-ledger.md:1309`). |
| T1 Structure | PASS | The table still partitions all 3,360 cells under the same header. Every reachable table row cites a defined case, and the withdrawal list accounts for all 49 removed case IDs (`docs/design/specs/review-file/v1.md:779`, `docs/design/specs/review-file/v1.md:1225`). |
| T2 Shape | PASS | The draft retains its review-record and table conventions, all 14 proposal fragments resolve, and the threat-model gate found no security-relevant path touched (`docs/design/specs/review-file/v1.md:536`, `docs/design/specs/review-file/v1.md:1208`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | This patch changes the draft specification only. The test-environment gate found no dependency, test module or test environment file to check (`docs/design/specs/review-file/v1.md:1208`, `gate-logs/C4-testenv-collect.log:10`). |
| T4 Contribution | N/A | The PR description is drafted after Check and the substantive contribution audit runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm prior art by the affected path across merged and closed or rejected work before relying on the brief's search. It records a merged path check (#207, #209 and #212), but the closed-work evidence is a keyword search and the disposable target has only its synthetic base commit (`brief.md:144`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm the spec's intended handoff to #211 and recovery, especially whether C220's permitted rejection is acceptable while the recovery spec still owns the reach of a lost-entry hard hold (`docs/design/specs/review-file/v1.md:983`, `docs/design/specs/review-file/v1.md:1735`, `docs/design/specs/review-file/v1.md:1988`). |

The independent replay expanded both decision tables, evaluated the brief's pins and compared normalized outcome text. It found 2,856 owned cells and changes to the expected 103 outside them. Only the three legend lines survive the first scan, and the second scan is clear. The restored target diff matched the supplied patch byte for byte. Local `nox -s docs typos` passed. The full local gate reached dependency setup but could not install ruff, mypy, pytest or hatchling. The frozen gate recorded all eight sessions passing, including 3,192 tests. The test-environment log records a no-change shortcut. (`docs/design/specs/review-file/v1.md:750`, `gate-logs/C4-ci.log:118`, `gate-logs/C4-ci.log:148`, `gate-logs/C4-testenv-collect.log:10`)

For the FX case, proposal 0005 describes an edit that adds a currency while retaining the entry's `autobook-id` and source movement. Before another proposal refreshes an ordinary `pending` or `approved` search row, its re-review can show that entry with `fx_offered` true and `held_match` null. Stage 1 then decodes an explicit `a` as a create. With the destination unchanged and otherwise valid, the table would record it and G3 refuses the file. The brief freezes live outcomes, so resolving this interaction requires a scope decision. (`docs/design/proposals/draft/0005-beancount-ledger.md:1323`, `docs/design/specs/review-file/v1.md:359`, `docs/design/specs/review-file/v1.md:721`, `docs/design/specs/review-file/v1.md:783`, `docs/design/specs/review-file/v1.md:938`)

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 215, iteration 5

One refutation succeeded. It is an edge case in a paragraph this diff rewrote. The removal itself held up against every mechanical check.

## Findings

- NEEDS-HUMAN [impl] — **R4 now says "Exactly one of these holds", and that a pre-marked file "Saved unchanged … is kept and approved again". Both are false when the user has copied an Autobook-created entry with its `autobook-id` intact and changed the copy** (`docs/design/specs/review-file/v1.md:952-978`, against G2 at `:893-899`). An entry's identity is then its `autobook-id`, so two entries share one identity but have different fingerprints. 0005 treats such copies as real (`docs/design/proposals/draft/0005-beancount-ledger.md:1853`, `:3591`). Start from C136's E2 variant (`v1.md:1710`): `c5d6e7` is `approved`, with a `chosen` match on Autobook's entry A.
  - **The copy has another narration and the same amount.** The review shows two lines of kind `m`, and each stands for the recorded identity alone. *Pre-marked* then applies to both lines, and "that line" names neither. Two `m` abort (R1), and one `m` is refused by G2. The shipped code records `held_match` `null` here (`src/autobook/pipeline/review_file.py:383`, `len(holding) != 1`), which is the *Not shown* result. The spec allows that result only where **no** line stands for the entry.
  - **The copy has another amount, or lies outside the match window.** Only A's line is shown, so the row is *Pre-marked*. Saved unchanged, the file exits 5, because G2 needs the identity to resolve to exactly one entry in the whole ledger. Every other decision in the file is lost with it, although `v1.md:960-962` promises that the match is kept.
  - No case covers either variant: C209 (`v1.md:1734`) adds only a verbatim copy. BASE had the same gap in behaviour, but it claimed neither exhaustiveness nor acceptance; this diff adds both claims. A wording fix is enough: give the two-line situation an outcome (the code's `null` is available), qualify "kept and approved again" with G2's one-entry condition, and add one case. No decide-table cell needs to change.

## Attempted and not refuted

- **Red→green evidence.** `C4-verify` is unverifiable because the patch ships no test (`gate-logs/C4-verify.log:10`), and the harness checkers are not in this bundle. I therefore wrote my own expander for the decide table and ran it on BASE and on the patched file. This replaces the named scripts' output for my purposes; it is not that output.
  - (T): 32 rows cover all 3360 cells with no overlap, and every case the table cites exists.
  - (K): all cells with `rebound`, `repaired`, Orphaned `yes` or Offer `orphan` are `unreachable`. No live cell changed its outcome kind.
  - (R): exactly 103 of the 504 live cells changed, all from BASE lines 816, 852, 855, 864, 865 and 869.
  - (P) went from 319 to 3, and (P2) from 5 to 0. The 3 surviving lines are the allowed legend items (`v1.md:750-752`).
  - (A): 14 fragments, 0 unresolved.
  - `patch.diff` matches the tree at `$PDCA_TARGET`, and `C4-ci` shows the `docs` session passing, which failed in iteration 4.
- **Dangling references.** 49 cases are withdrawn and 6 added (C220 to C225). Withdrawn IDs appear only in *Conformance* (`v1.md:1225-1233`). No reference to K1, L2, L3, F2, F3, F8, F9, `4b7a10` or `human_correction` is left. The withdrawn Open questions keep numbered stubs, so the rendered numbers match the references; the missing 33 is already missing on BASE.
- **The new or rewritten cases.** I traced C14, C122, C127, C134, C136, C152, C180, C200, C205, C206 and C220 to C225 through stage 1, the decide table and G1 to G3. Each stated result follows from the rules.
- **The new `search`-match rule** (`v1.md:1018-1037`). I looked for a conflict with 0005 or with the code and found none: `may_premark` already refuses `a` where no line confirms the match (`src/autobook/pipeline/review_file.py:321-322`). Its cost, that an unchanged file withdraws an `approved` row's approval, is stated in Open question 12 (`v1.md:1812-1815`).

<!-- pdca:leaf-complete -->

### Advisory — security-review

Attacker-reachable inputs touched: no code. The diff is one spec file whose rules govern how the handed-back review file (threat model, *Where untrusted input enters*, item 5) and user-edited ledger entries (item 4) are to be handled.

**No security finding.**

- Checked, unchanged-save on an edited or deleted match (no severity, no finding): a `search` match that no line shows as the proposal gets `?`, not `a` (`docs/design/specs/review-file/v1.md:1018`). A typed `a` on such a `pending` or `approved` row is refused by G3 (`v1.md:938`; C127, C225). A `chosen` match that no line shows is not marked, and an unchanged save withdraws it without booking (`v1.md:973`; C222).
- Checked, stale review files (no finding): G2 (`v1.md:892`) still refuses a `confirm` or `match` whose entry was edited, deleted or joined by another copy after the review was written (C136, C200, C221), and refuses to re-assert a match that a later decision replaced (C205, C206).
- Checked, removed guards (no finding): the `orphan` offer, rebind and pause states are gone, in line with 0005 §8.2, *A matched entry that changes*. The `unreachable` reason keeps the `unverified` row's hard hold until `resolve` or a rejection (`v1.md:811`), so the removal does not read as releasing it.
- Checked, privacy (no finding): the diff changes only the spec, and a pattern search of its added lines found no IBAN-shaped string.
- Not raised: the built code still implements the orphan and rebind states, and the threat model still mentions them (`.oss-scanner/threat_model.md`, *Known gaps*, "A matched entry edited afterwards"). The brief puts the code removal out of scope as a follow-up. This docs-only patch changes no runtime behaviour, so whoever makes that code change should update the threat model with it.

Limits: this is a reading of the spec text. There is no code or test in the patch to exercise, and I did not rerun the gates or the harness checkers.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C4 Verification (red→green) — Decide whether to accept the independent document replay in place of the four named harness checkers, which were absent. All nine pins passed and the scans returned 3 and 0. The frozen CI passed, and the pytest verification wrapper exited 77 before running tests because this is a docs-only patch (`brief.md:135`, `gate-logs/C4-ci.log:148`, `gate-logs/C4-verify.log:10`).
- [ ] C5 Causal adequacy — Decide how the existing G3 refusal should apply when a staged `search` match becomes an FX offer before re-review. The new rendering lets an unchanged file through, but G3 still aborts the whole file on an explicit `a` that 0005 allows for an otherwise valid create (`docs/design/specs/review-file/v1.md:938`, `docs/design/specs/review-file/v1.md:1018`, `docs/design/proposals/draft/0005-beancount-ledger.md:1309`).
- [ ] T5 Judgment — Confirm prior art by the affected path across merged and closed or rejected work before relying on the brief's search. It records a merged path check (#207, #209 and #212), but the closed-work evidence is a keyword search and the disposable target has only its synthetic base commit (`brief.md:144`).
- [ ] Validation — fitness-to-purpose — Confirm the spec's intended handoff to #211 and recovery, especially whether C220's permitted rejection is acceptable while the recovery spec still owns the reach of a lost-entry hard hold (`docs/design/specs/review-file/v1.md:983`, `docs/design/specs/review-file/v1.md:1735`, `docs/design/specs/review-file/v1.md:1988`).
- [ ] **R4 now says "Exactly one of these holds", and that a pre-marked file "Saved unchanged … is kept and approved again". Both are false when the user has copied an Autobook-created entry with its `autobook-id` intact and changed the copy** (`docs/design/specs/review-file/v1.md:952-978`, against G2 at `:893-899`). An entry's identity is then its `autobook-id`, so two entries share one identity but have different fingerprints. 0005 treats such copies as real (`docs/design/proposals/draft/0005-beancount-ledger.md:1853`, `:3591`). Start from C136's E2 variant (`v1.md:1710`): `c5d6e7` is `approved`, with a `chosen` match on Autobook's entry A.
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/specs/review-file/v1.md)
- [ ] The root cause holds. On `12f1bee`, `v1.md` has 329 lines matching `orphan|rebound|rebind|repair|paus` and 113 matching `rebound`. 0005 has 0 matches for `orphan|rebound|rebind`. `0005:2673-2674` reads `search | chosen`. `0005:1496` is the start of *A matched entry that changes*. The `v1.md:94` citation (`(orphaned match)`) also matches.
- [ ] Criterion (R) is exact but fragile. It requires exactly 103 problems, which is the sum 24 + 12 + 1 + 24 + 18 + 24 over six BASE rows. Splitting straddling rows may legitimately alter cell counts or normalised text of live cells that were not pinned. Examples are the `unverified` rows 847, 849 and 852, whose Match lists contain `rebound`, and the row-856/859 style rows that mix live and dead values. The brief says the live cell's Outcome text must stay the same. Rows 847, 849 and 852 mention "claim" and "pause" wording only inside rows that do or do not contain a removed term. If (P) forces rewording of cells the brief did not pin, (R) is not 103. The brief tells Do to stop and report on any mismatch. So the plan has no route for "103 is wrong, but the substance is right", and the human will probably have to adjudicate. I could not run (R) because the checkers are not in the target.
- [ ] Criterion (P) has a gap. It prints at most 3 and ignores any line that has `unreachable` in column 8 or that starts with the table header. The `|[^|]*...| unreachable` filter exempts every row that is `unreachable` and mentions the terms, however long its reason text. A rewritten reason that re-explains the removed states would pass (P). The hit count of 3 also relies on prose lines that sit outside tables. C-case rows (`| C178 | R6 | … rebind …`) match the grep, so withdrawn cases must be fully deleted. Rewording a case cannot keep any of these words. That is stricter than the "mentions in passing" wording in Scope. For example, a reworded case that still says "orphan" is allowed by Scope but fails (P).
- [ ] The case-range bookkeeping carries a risk. `v1.md:1327-1330` currently lists R4 as "C13, C14, C24 to C33, C116 to C169 and C200 to C209" and R6/G1 as "C13, C44 to C48 and C170 to C186". The last case on BASE is C209. The brief reserves C187-C199 and C210-C219 for #211 and starts new cases at C220. A withdrawn ID leaves a gap in the range sentences, which are written as contiguous ranges. The brief does not say whether the sentence should list the gaps or keep the ranges. Please state which. Otherwise a checker or reviewer can read the sentence as a false claim.
- [ ] Scope is large for one patch. The brief's own difficulty note says 47 of 76 rows, 57 cases, E1, E6, R1-R4 and the Open questions change. It also bundles a judgement call: "reword remaining case to cover a live row or add C220+". The mechanical gates cannot check whether that judgement is right. The brief says so, but it is a risk. Consider whether the Open-question removals and the example rewrites should be reviewed in a separate pass from the decide-table work. This is advisory only, since it is still one logical fix.
- [ ] The dependency declarations are inconsistent. The brief has `Conflicts with: 211`, yet the Ordering note says "#211 depends on this issue" and "#211's (K) pins are restated for the tree this patch leaves". Both edit only `v1.md`. If #211 rebases onto this patch, the conflict is intended and sequential, and the declaration reads oddly. No `Depends on` is declared for #215 itself, which is fine because #216 is merged. I could not check `dependency-state.json` because it is absent. Please confirm that Conflicts-with, rather than a Stacks-on, is what the harness needs to serialise the two.
- [ ] Comment 2 on #215 asks for "the spec's rule that amounts are never edited" to be narrowed, with conformance cases. The brief defers this to a new issue the human files before publish. That is a deliberate scope cut, but the issue says "Fixes #215" would close it while the second comment's work stays undone. Please do not close #215 with `Fixes` until that follow-up exists, or use `Refs`. The brief's `Closing: Fixes #215` conflicts with its own "Not closed by this PR" note.
- [ ] Criterion (6), `nox -s gate`, is hard to check from the brief. The brief says C4-verify gives UNVERIFIABLE for docs-only patches. So the binding check is the host harness scripts, which are outside the target repo. Their paths are `results/issue_199/...`, `results/issue_203/...` and `results/issue_198/...`, and `results/` does not exist in the target checkout. Do must run them from the harness root as stated. If a Do sandbox lacks those checkers, the red→green is unverifiable. The brief addresses this only by saying "Do stops and reports" on the Precondition.
- [ ] C1 Spec — Confirm prior art for the affected spec path before sign-off. The brief records merged work by path and a keyword search for removal attempts, but the single-commit snapshot cannot establish whether a closed or rejected attempt touched this path (`brief.md:144`).
- [ ] T5 Judgment — Confirm whether C220 should normatively allow rejecting the lone row after its matched entry disappears. The case uses source accounts from journal evidence to decide which rows might still be held, and the recovery spec owns that footprint (`docs/design/specs/review-file/v1.md:1682`, `docs/design/specs/review-file/v1.md:1885`, `docs/design/proposals/draft/0005-beancount-ledger.md:1485`).
- [ ] T5 Judgment — Confirm the closed or rejected work search against the affected file path — the brief records merged prior art by path and a tracker search by keyword, while the disposable history contains only the synthetic base. A prior rejection could affect the proposed retirement. (`docs/design/specs/review-file/v1.md:28`, `brief.md:144`)
- [ ] **No frozen gate log shows the brief's binding checks.** `C4-verify` is `unverifiable` with exit 77 (`gate-logs/C4-verify.log`), and `C4-ci` covers only the general gate, docs lint and typos. The harness scripts for (T), (K), (R) and (A) are not in this bundle, so I could not run them. My own re-implementation agrees with the expected numbers (below), but it is not the named oracle. Confirm the scripts' output at sign-off.
- [ ] C1 Spec — Confirm the prior-art search covered closed and rejected PRs by affected file path. The brief records merged history for `docs/design/specs/review-file/v1.md` and an issue search for “orphan”, and the supplied checkout has only the snapshot commit (`brief.md:144`).
- [ ] C3 Change — Confirm whether the new pre-marking rule should also cover existing duplicate and FX cases. The new rule forces `?` for every pending or approved search match with a null `held_match`, which can change what saving an untouched review does even without an edited or deleted entry (`docs/design/specs/review-file/v1.md:359`, `docs/design/specs/review-file/v1.md:999`, `docs/design/specs/review-file/v1.md:1679`, `brief.md:70`).
- [ ] T5 Judgment — Confirm whether G1 may reject the C220 row on its own using the original posting accounts as the hard-hold footprint. The recovery specification still owns that footprint, which determines which counterpart rows must wait or be resolved together (`docs/design/specs/review-file/v1.md:1708`, `docs/design/specs/review-file/v1.md:1921`, `docs/design/specs/review-file/v1.md:1935`, `docs/design/proposals/draft/0005-beancount-ledger.md:1478`).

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
- Iteration delta (if iterating): The removal itself is right and must stay as it is: the harness checks all pass as the brief requires ((T) 0 uncovered; (K) 9 pins, 0 failing; (R) exactly 103 problems; (A) 14 fragments, 0 unresolved; (P) 3; (P2) 0). Do not rework the decision table or redo the removal. Make only these three edits, then re-run the same checks with the same expected numbers: 1. R4 (v1.md ~:952-978): the claims "Exactly one of these holds" and "Saved unchanged … is kept and approved again" are false when the user has copied an Autobook-created entry with its `autobook-id` intact and changed the copy (two entries, one identity, different fingerprints; 0005:1853, :3591). Give the two-lines-shown case an outcome (the code's `held_match` null, i.e. *Not shown*: review_file.py:383, `len(holding) != 1`). Limit "kept and approved again" to when G2's one-entry condition holds; otherwise an unchanged save exits 5. Add one case (from C136's E2 variant) for the changed copy. No decide-table cell changes. 2. C220: do not make rejecting the lone row a requirement after its matched entry disappears. The hard-hold footprint (which rows must wait or be resolved together) belongs to the recovery spec. Make C220 non-normative there, or point to the recovery spec, so that this spec does not fix the footprint. 3. FX/G3: a staged `search` match whose entry gained a currency becomes an FX offer before re-review, and G3 then aborts the whole file on an explicit `a` that 0005 allows. Do NOT change any live outcome (the brief freezes them). Record it as an open question that says what the spec does today and that the decision is open; the real fix is a follow-up issue. Docs only, one file, the spec stays draft. Before publish: file the follow-up issue for #215's second comment, or use `Refs #215`.
- By / date: Eduard Ralph / 2026-12-23

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 8 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
