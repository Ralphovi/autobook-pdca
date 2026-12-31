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

Issue #215 aligns the draft review-file spec with proposal 0005 by retiring orphaned claims, rebinding, repair and account-wide pauses while preserving reachable decisions.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | Proposal 0005 defines two match sources and sends changed matches through apply and propose. The brief identifies which document states must disappear and pins the reachable outcomes implementers rely on. (`docs/design/proposals/draft/0005-beancount-ledger.md:1516`, `docs/design/proposals/draft/0005-beancount-ledger.md:2693`, `brief.md:34`) |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, the three removal pins failed on 658, 808 and 1,090 cells respectively, and the obsolete-term scans returned 319 and 5. All six live pins passed and the base self-comparison found zero changes. (`docs/design/specs/review-file/v1.md:773`, `brief.md:77`) |
| C3 Change | PASS | The patch stays within the draft spec and preserves the #211 deferral. The independent cell comparison found exactly the six authorized wording changes across 103 reachable cells, with all other reachable outcome text preserved. (`docs/design/specs/review-file/v1.md:773`, `docs/design/specs/review-file/v1.md:959`, `docs/design/specs/review-file/v1.md:1168`) |
| C4 Verification (red→green) | NEEDS-HUMAN | Decide whether to accept the independent document checks in place of the named harness checker results — the scripts were absent from the review bundle. All nine pins passed after restoration, scans returned 3 and 0, and the frozen pytest wrapper exited 77 before running tests because this is a docs-only patch. (`docs/design/specs/review-file/v1.md:744`, `brief.md:82`, `gate-logs/C4-verify.log:10`) |
| C5 Causal adequacy | PASS | The spec removes the obsolete states from every reachable cell and retains the distinct safeguards for stale match decisions and `unverified` hard holds. (`docs/design/specs/review-file/v1.md:804`, `docs/design/specs/review-file/v1.md:886`, `docs/design/specs/review-file/v1.md:1693`, `docs/design/proposals/draft/0005-beancount-ledger.md:1478`) |
| T1 Structure | PASS | The unchanged axes expand to 3,360 distinct cells with complete coverage and an existing case on every reachable row. All 14 proposal fragments resolve, and the withdrawal inventory keeps retired case IDs traceable. (`docs/design/specs/review-file/v1.md:773`, `docs/design/specs/review-file/v1.md:1185`, `docs/design/specs/review-file/v1.md:1976`) |
| T2 Shape | PASS | The record definitions and examples agree on the live offer and match values, including the distinction between an absent match and a held `chosen` match. The frozen threat-model check found no security-relevant path touched. (`docs/design/specs/review-file/v1.md:537`, `docs/design/specs/review-file/v1.md:585`, `gate-logs/T2-threat-model.log:10`) |
| T3 Runtime | N/A | The patch edits a draft specification. The frozen test-environment gate found no dependency, test-module or test-environment change to collect. (`docs/design/specs/review-file/v1.md:1168`, `gate-logs/C4-testenv-collect.log:10`) |
| T4 Contribution | N/A | The PR description is drafted after Check. The contribution audit was deferred by design and runs at publish. (`gate-logs/T4-contribution.log:10`) |
| T5 Judgment | NEEDS-HUMAN | Confirm the closed or rejected work search against the affected file path — the brief records merged prior art by path and a tracker search by keyword, while the disposable history contains only the synthetic base. A prior rejection could affect the proposed retirement. (`docs/design/specs/review-file/v1.md:28`, `brief.md:144`) |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm that saving an unmarked re-review should withdraw a missing chosen match and that the recovery evidence can support the account footprint assumed by C220 — these choices determine what users must explicitly reapprove and which linked rows a rejection may affect. (`docs/design/specs/review-file/v1.md:951`, `docs/design/specs/review-file/v1.md:1692`, `docs/design/specs/review-file/v1.md:1904`) |

### Evidence

- The target diff matched `patch.diff` byte for byte before stashing and after restoration. The independent table check compared every expanded cell and found changes to 2,856 owned cells and 103 live cells. The live changes were confined to rows 776, 793, 796, 800, 801 and 803, with 24, 12, 1, 24, 18 and 24 cells respectively. The three surviving scan hits were the axis legend lines. (`docs/design/specs/review-file/v1.md:744`, `docs/design/specs/review-file/v1.md:776`)
- The C4 CI log reports 3,192 tests passed and 15 deselected, with all eight sessions successful. The local run passed `docs` and `typos`. PyPI DNS prevented dependency installation for format, lint, types, tests and the licence session in this sandbox. The CI log supplies the full-suite evidence, and the stashed document comparison supplies the independent red-to-green evidence. (`gate-logs/C4-ci.log:118`, `gate-logs/C4-ci.log:148`)
- The brief records merged work on the affected path in #207, #209, #210 and #212 and identifies #216 as the proposal change. Its prior-art search for removal attempts was `gh issue list --search orphan`, and it records no rejection. A tracker search by the affected path remains unconfirmed. (`brief.md:144`)

- At publish, confirm that the separate user-written split issue has been filed and linked before using `Fixes #215`. The brief calls for `Refs #215` until then. (`brief.md:96`)

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 215 (advisory)

Line numbers are in `docs/design/specs/review-file/v1.md` (patched tree at `$PDCA_TARGET`) unless marked BASE (the same file at `HEAD`).

## Findings

- NEEDS-HUMAN [impl] — **A review saved unchanged can refuse the whole file where a `search` match's entry was edited before the review was written** (`v1.md:945-960`, `:539`, `:931-938`). The new "no line shows the recorded entry" rule covers only an `approved` row with `match_source` `chosen`. Nothing replaces the removed offer for a `search` row.
  - Failing case, from E6: `b8d1c4` is `pending`, `search`-matched to P and pre-marked `a`. The user edits P's account (P'), and `review-file` runs before the next `propose`.
  - `held_match` is now `null` (`v1.md:539`), but no rule says the row line must be `?`. Pre-marking `a` is left to 0005 §12 (`v1.md:48`), which marks every row that "passed the gates" (`0005:3037-3038`).
  - If the renderer writes that `a`, stage 1 decodes it as `create` (`v1.md:715`) and G3 exits 5 (`v1.md:931-938`). Every other decision in the file is lost.
  - BASE fixed this state explicitly: its file F2 showed `b8d1c4` as `?` (BASE `v1.md:1650-1660`), and C118 accepted F2 as written.
  - C221 (`v1.md:1693`) tests only files written before the edit, and C222 (`v1.md:1694`) only the `chosen` row. Fix: state the row line for a `search` row whose `held_match` is `null` for this reason, and add a case for a review written after P is edited or deleted, saved as written.

- NEEDS-HUMAN [impl] — **A live R1 rule lost all its cases, and the citation put in its place does not test it** (`v1.md:313-317`, also `:125-129` and `:133-134`). The spec still says that `m` is legal under `fx_confirmation` and `no_chosen_match` on the line `held_match` names with `chosen`.
  - BASE exercised this through `4b7a10` in C27/C28 (`no_chosen_match`), C31 (`fx_confirmation`, `fx_offered` `false`) and C207 (both offers). C31 and C207 are withdrawn, and `4b7a10` is gone from C27/C28.
  - The patch changes the citation from C207 to C206. C206 (`v1.md:1690`) uses F7's `c9e2d5`, whose offer is `full` (`v1.md:1494-1495`, C24 at `:1570`), where `m` is legal without the exception.
  - Concrete miss: a parser that aborts every `m` under `no_chosen_match` passes all remaining cases, although it breaks the rule. Fix: add a case with a `chosen` match under one of these offers. If no such row is reachable without a rebind, the exception is itself a leftover of the removed state and should go.

- NEEDS-HUMAN [impl] — **C180 was withdrawn although its expected results still hold, so `unverified` rows have no case for `m` on an edited match** (withdrawn list at `v1.md:1190-1192`; BASE `v1.md:1909`). The brief says a case whose result stays the same is reworded, not withdrawn.
  - C180 edits X, then saves U1 with `m` on X's line (exit 5), as written (accepted), with `s` (accepted), and with `a` (exit 5). The patched table and G2 give the same four results (`v1.md:789`, `:791`, `:796`, `:798`, `:886-896`). Only its explanation used a removed term.
  - What remains does not cover it: C221 is limited to `pending` and `approved` rows, C179 covers an `unverified` `confirm`, and C220 covers only `x`. An implementation that skips G2 for a reapproved `chosen` match on an `unverified` row would pass every case. Fix: restate C180 under a new ID, since withdrawn IDs are not reused.

- NEEDS-HUMAN [human] — **No frozen gate log shows the brief's binding checks.** `C4-verify` is `unverifiable` with exit 77 (`gate-logs/C4-verify.log`), and `C4-ci` covers only the general gate, docs lint and typos. The harness scripts for (T), (K), (R) and (A) are not in this bundle, so I could not run them. My own re-implementation agrees with the expected numbers (below), but it is not the named oracle. Confirm the scripts' output at sign-off.

## Attempted to refute, could not

- **Table partition (T).** Both trees expand to 3360 cells, each covered exactly once. Every live row names at least one existing case.
- **Outcome freeze (R).** Exactly 103 live cells changed Outcome text, all from BASE rows 816, 852, 855, 864, 865 and 869, contributing 24, 12, 1, 24, 18 and 24.
- **Removal pins (K).** Every cell with `rebound`, `repaired`, Orphaned `yes` or Offer `orphan` is `unreachable`. The six reworded live rows keep their outcome kind.
- **Leftover terms.** (P) prints 3 and (P2) prints 0. No reference to K1, L2, L3, `human_correction`, `orphaned_claim`, `4b7a10`, F2, F3, F8 or F9 remains.
- **References (A).** 14 fragments into 0005, 0 unresolved; no undefined or unused link labels. Withdrawn case IDs appear only in *Conformance*'s withdrawn lists, and those lists match the 52 cases actually removed.
- **Previous round's findings.** The `unverified` hard hold (`v1.md:805`), the edited or deleted `chosen` match (`:951-959`), G2's "at least one entry" (`:914-917`), the stale-match cases for `pending` and `approved` rows (C221) and the question numbering (`:1842-1858`) are each addressed.

<!-- pdca:leaf-complete -->

### Advisory — security-review

Attacker-reachable inputs touched: none in code. **No attacker-reachable input touched**: `patch.diff` changes only the draft spec `docs/design/specs/review-file/v1.md`, so no parser, ledger, model or paperless path behaves differently.

The spec does set the rules for the saved review file and for ledger entries the user edits, so I also checked whether removing the orphan, rebind and pause rules lets a decision through without approval. No finding. Line numbers are in the patched `docs/design/specs/review-file/v1.md`. These are readings of spec text, not tests of running code.

- **`a` after a matched entry is edited** (`:356-361`, `:931-942`): for a `search` match with no line left to hold it, `a` decodes as a create. G3 still refuses that on a `pending` or `approved` row where neither the account nor a split destination was typed over.
- **Older file saved after the edit or a deletion** (`:890-930`, C200, C221): G2 refuses a `confirm` or `match` whose identity no longer resolves. A held match now needs at least one resolving entry as well as at most `count`, so deleting every copy cannot pass an upper-bound-only check.
- **Re-review after the edit** (`:951-960`, C222): no `m` is pre-marked and the row line is `?`. Saving unchanged withdraws the match and books nothing. Taking the edited entry needs an explicit `m`, where the offer allows it.
- **Other decisions** (`:798-806`): on an `applied` row, `skip`, `reject` and a changed `create`, `confirm` or `match` still exit 5. The removed orphan repair was an exception to that, so none replaces it.
- **Note, not a finding:** the built code (`src/autobook/pipeline/decide.py:208-345`, `review_parser.py`) still carries the orphan and `rebound` states. This diff does not change it. `decide.py` reads no ledger, so the ledger half of G2 described above is not enforced there.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C4 Verification (red→green) — Decide whether to accept the independent document checks in place of the named harness checker results — the scripts were absent from the review bundle. All nine pins passed after restoration, scans returned 3 and 0, and the frozen pytest wrapper exited 77 before running tests because this is a docs-only patch. (`docs/design/specs/review-file/v1.md:744`, `brief.md:82`, `gate-logs/C4-verify.log:10`)
- [ ] T5 Judgment — Confirm the closed or rejected work search against the affected file path — the brief records merged prior art by path and a tracker search by keyword, while the disposable history contains only the synthetic base. A prior rejection could affect the proposed retirement. (`docs/design/specs/review-file/v1.md:28`, `brief.md:144`)
- [ ] Validation — fitness-to-purpose — Confirm that saving an unmarked re-review should withdraw a missing chosen match and that the recovery evidence can support the account footprint assumed by C220 — these choices determine what users must explicitly reapprove and which linked rows a rejection may affect. (`docs/design/specs/review-file/v1.md:951`, `docs/design/specs/review-file/v1.md:1692`, `docs/design/specs/review-file/v1.md:1904`)
- [ ] **A review saved unchanged can refuse the whole file where a `search` match's entry was edited before the review was written** (`v1.md:945-960`, `:539`, `:931-938`). The new "no line shows the recorded entry" rule covers only an `approved` row with `match_source` `chosen`. Nothing replaces the removed offer for a `search` row.
- [ ] **A live R1 rule lost all its cases, and the citation put in its place does not test it** (`v1.md:313-317`, also `:125-129` and `:133-134`). The spec still says that `m` is legal under `fx_confirmation` and `no_chosen_match` on the line `held_match` names with `chosen`.
- [ ] **C180 was withdrawn although its expected results still hold, so `unverified` rows have no case for `m` on an edited match** (withdrawn list at `v1.md:1190-1192`; BASE `v1.md:1909`). The brief says a case whose result stays the same is reworded, not withdrawn.
- [ ] **No frozen gate log shows the brief's binding checks.** `C4-verify` is `unverifiable` with exit 77 (`gate-logs/C4-verify.log`), and `C4-ci` covers only the general gate, docs lint and typos. The harness scripts for (T), (K), (R) and (A) are not in this bundle, so I could not run them. My own re-implementation agrees with the expected numbers (below), but it is not the named oracle. Confirm the scripts' output at sign-off.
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
- Iteration delta (if iterating): Auto-iterate (round 2): rebuilding for the implementation-level findings — C4 Verification (red→green) — Decide whether to accept the independent document checks in place of the named harness checker results — the scripts were absent from the review bundle. All nine pins passed after restoration, scans returned 3 and 0, and the frozen pytest wrapper exited 77 before running tests because this is a docs-only patch. (`docs/design/specs/review-file/v1.md:744`, `brief.md:82`, `gate-logs/C4-verify.log:10`); **A review saved unchanged can refuse the whole file where a `search` match's entry was edited before the review was written** (`v1.md:945-960`, `:539`, `:931-938`). The new "no line shows the recorded entry" rule covers only an `approved` row with `match_source` `chosen`. Nothing replaces the removed offer for a `search` row.; **A live R1 rule lost all its cases, and the citation put in its place does not test it** (`v1.md:313-317`, also `:125-129` and `:133-134`). The spec still says that `m` is legal under `fx_confirmation` and `no_chosen_match` on the line `held_match` names with `chosen`.; **C180 was withdrawn although its expected results still hold, so `unverified` rows have no case for `m` on an edited match** (withdrawn list at `v1.md:1190-1192`; BASE `v1.md:1909`). The brief says a case whose result stays the same is reworded, not withdrawn.. Deferred, not addressed here: 10 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-23

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 8 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
