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

Issue #215 aligns the review-file v1 specification with proposal 0005 by removing orphaned claims, rebinding, repair and the matching pause.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm the prior-art search covered closed and rejected PRs by affected file path. The brief records merged history for `docs/design/specs/review-file/v1.md` and an issue search for “orphan”, and the supplied checkout has only the snapshot commit (`brief.md:144`). |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, the three removal pins failed in 658, 808 and 1,090 cells, all six live pins passed, and the term scans returned 319 and 5 (`brief.md:26`, `brief.md:78`). |
| C3 Change | NEEDS-HUMAN | Confirm whether the new pre-marking rule should also cover existing duplicate and FX cases. The new rule forces `?` for every pending or approved search match with a null `held_match`, which can change what saving an untouched review does even without an edited or deleted entry (`docs/design/specs/review-file/v1.md:359`, `docs/design/specs/review-file/v1.md:999`, `docs/design/specs/review-file/v1.md:1679`, `brief.md:70`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Decide whether to accept the independent document replay or require the named harness checker results. All nine pins passed after restoration and the scans returned 3 and 0, but the four named checkers were absent and the pytest wrapper exited 77 before running tests on this docs-only change (`brief.md:82`, `gate-logs/C4-verify.log:10`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Make the saved-file outcome explicit for each kind of chosen re-review. R4 uses “Saved unchanged, such a row” for both withdrawing a missing match and reasserting a visible match, so an implementer can read incompatible outcomes for the same unchanged file (`docs/design/specs/review-file/v1.md:951`, `docs/design/specs/review-file/v1.md:962`, `docs/design/specs/review-file/v1.md:1710`). |
| T1 Structure | PASS | Every live table row cites an existing case, all 50 withdrawn case IDs are listed, and the six new IDs use the permitted range. Numbered withdrawal entries preserve the open-question references (`docs/design/specs/review-file/v1.md:1199`, `docs/design/specs/review-file/v1.md:1865`). |
| T2 Shape | PASS | The existing axes still partition all 3,360 cells, all 2,856 owned cells are unreachable, and the 103 other wording changes land on exactly the six pinned base rows. The frozen threat-model check found no security-relevant path touched (`docs/design/specs/review-file/v1.md:773`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | The patch changes only the draft specification and adds no executable path or dependency. The test-environment gate took its no-change path without running collection (`docs/design/specs/review-file/v1.md:1180`, `gate-logs/C4-testenv-collect.log:10`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check and the substantive audit runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm whether G1 may reject the C220 row on its own using the original posting accounts as the hard-hold footprint. The recovery specification still owns that footprint, which determines which counterpart rows must wait or be resolved together (`docs/design/specs/review-file/v1.md:1708`, `docs/design/specs/review-file/v1.md:1921`, `docs/design/specs/review-file/v1.md:1935`, `docs/design/proposals/draft/0005-beancount-ledger.md:1478`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether the revised draft is ready to serve as #211’s input while runtime alignment remains follow-up work. At publish, confirm whether the separate split-syntax issue has been filed and linked before closing #215 (`brief.md:90`, `brief.md:97`, `brief.md:128`). |

The disposable checkout matched the supplied patch byte for byte before and after the stash replay. An independent Python check expanded the table, evaluated each pin, checked live case references and resolved all 14 proposal fragments. Comparing normalized outcomes found 103 unowned wording changes at pre-fix lines 816, 852, 855, 864, 865 and 869, with no change in outcome kind. The brief’s grep and awk scans left only the three live-table legend lines (`docs/design/specs/review-file/v1.md:744`).

Local `nox -s gate` completed docs and spelling. Its fresh environments could not install the pinned tool and build dependencies. The frozen gate log records all eight sessions passing on the gate host, including 3,192 tests, the licence check, spelling and docs (`gate-logs/C4-ci.log:118`, `gate-logs/C4-ci.log:148`). The independent table, pin, ownership and anchor checks stand in for the absent `check-decision-table.py`, `check-pinned-cells.py`, `check-table-ownership.py` and `check-0005-anchors.py` (`brief.md:162`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — issue 215, iteration 3

**Result:** I could not refute the removal itself. Two findings remain, both for the builder. One is live behaviour that lost its only test. The other is a sentence that contradicts the new R4 rule.

## Findings

- NEEDS-HUMAN [impl] — **An `applied` row whose matched entry the user has edited no longer has a case, although the decide table still decides it.** (`docs/design/specs/review-file/v1.md:1574`, table rows `:800-803`)
  - BASE C14 ended with "the first file again after the user has edited P": accepted, nothing changes. BASE C152 added `?` and an omitted row (accepted, the row stays `applied`) and `x` (exit 5).
  - The patch cuts that clause from C14 and withdraws C152. None of these results depends on a removed state. Only the words "stays orphaned" did, so the brief asks for rewording, not removal.
  - Every remaining case with an edited matched entry has a `pending`, `approved` or `unverified` row (C122, C136, C179, C180, C200, C220 to C222, C225). C206 and C151 repeat a decision on an `applied` row, but with the entry unchanged.
  - Failing case: F1 with `a` on `b8d1c4` is applied, the user edits P, and F1 goes to `decide` again. The table says no-op. An implementer can instead refuse it through G2, because P's identity no longer resolves (as in C221). They can also reset the row in `decide`, because `:800` says an applied decision changes "when its matched entry changes". Proposal 0005 gives that reset to `apply` (`0005-beancount-ledger.md:1524`, §10.3 step 2). Both wrong implementations pass every remaining case.
  - Fix: put the clause back in C14 without the removed terms. Cover the repeated file, `?` and `x`, and say that `decide` leaves the row `applied` until `apply` returns it to `pending`.

- NEEDS-HUMAN [impl] — **Open question 12 gives a false reason for the new `search`-match rule, and the identical-copy half of that rule has no case.** (`docs/design/specs/review-file/v1.md:1769-1777`, `:999-1012`, C127 at `:1679`)
  - Question 12 says "R2 never makes a file saved unchanged withdraw a recorded match". The next sentence then says "For the same reason `review-file` writes `?`" on a `search` match that no line shows as the proposal. For an `approved` row, that `?` does the opposite: `:1010-1012` decodes it as `keep`, and the row returns to `pending` without its approval.
  - Concrete case, C127's second state: F1 saved as written leaves `b8d1c4` `approved`, the user adds an identical copy of P, and F4 is written. Under the new rule F4 has `?`. Saved unchanged, it withdraws the approval, and only because R2 merged the two lines. The match and its claim stay, but the confirmation is lost. Question 31 (`:1895-1896`) makes the same general claim, "a recorded match is never withdrawn because R2 keeps it from being marked".
  - C127 tests only `a` on F4. It never states that F4's row line is `?`, or what F4 saved as written does in either state. C225 covers only an edited or deleted entry. So a `review-file` that still writes `a` on F4 passes every case, and its unchanged file is refused by G3, which is the defect the new rule was added to prevent.
  - Fix: limit both statements to `chosen` matches and give the real reason for the `?` (the unchanged file is accepted, at the cost of the approval). Add to C127 the row line `?` and the result of F4 saved as written, for both the `pending` and the `approved` row.

## What I tried to refute and could not

- **Evidence.** The harness checker scripts are not in my inputs, so I did not run them. I wrote my own versions and ran them on BASE (the target's `HEAD`) and the patched file:
  - The table still covers 3360 cells, with no gap and no overlap. All 2856 cells with a removed value are `unreachable`.
  - Exactly 103 live cells changed, all in the six pinned rows (24 + 12 + 1 + 24 + 18 + 24), and the outcome kinds are the same.
  - (P) goes from 319 to 3 and (P2) from 5 to 0.
  - Every live table row names an existing case.
  - All 0005 anchors in the file resolve.
- **C4-verify "unverifiable".** This is expected for a docs-only patch (`gate-logs/C4-verify.log`) and does not count against the fix. `gate-logs/C4-ci.log` shows the full gate passing.
- **Dangling references.** No live text cites a withdrawn case; they appear only in the *Conformance* lists (`v1.md:1199-1207`), which match the cases actually removed. No use of L2, L3, K1, F2, F3, F8, F9, `orphaned_claim` or `human_correction` remains.
- **Findings from earlier rounds.** C221 to C225 cover the stale-match refusal, the re-review after an edit, and the pre-marked line under `no_chosen_match` and `fx_confirmation`. C180 is back. G2 now needs at least one entry for a held match. The withdrawn Open questions keep placeholder numbers, so the references to the others are right when rendered.
- **Hard hold.** The `unreachable` reason for `Orphaned` = `yes` now says that an `unverified` row keeps its claim until `resolve` or a rejection, which agrees with 0005 §8.2 and §10.4.

<!-- pdca:leaf-complete -->

### Advisory — security-review

Attacker-reachable inputs touched: no code. The patch changes only a spec (`docs/design/specs/review-file/v1.md`), but its rules govern two untrusted inputs: the review file as handed back (threat model, input 5) and ledger edits by other writers (input 4).

**No security finding.** I rated this as design text for a component that is not built. I ran no reproducer, since there is no code to run. I checked the changed rules in `patch.diff` against proposal 0005 (`docs/design/proposals/draft/0005-beancount-ledger.md:1516-1538` and the apply filter and row checks in §10.3); I did not re-read the unchanged parts of the spec.

- **Stale file that confirms or matches an edited or deleted entry** (`docs/design/specs/review-file/v1.md`, R4 *G2* and *A match held, not marked*; C200, C221, C180). The orphan cells that refused these are gone. G2 still refuses them, because it requires the identity to resolve and the review fingerprint to be unchanged. The held-match form now also requires at least one resolving entry. No path was found that records a match on an entry other than the one shown.
- **`a` on a row whose `search` match is no longer shown** (*A `search` match not shown as the proposal*, G3; C225). The review writes `?` rather than `a`, and a typed `a` exits 5. Saving the file unchanged books nothing.
- **Cleared or vanished `chosen` match** (*Pre-marking on a re-review*; C222). `held_match` is `null`, no `m` is written, and saving unchanged withdraws the approval. This fails towards not booking.
- **Stale file with an explicit `a` over an edited `chosen` match** (formerly C121, exit 5). `decide` can now record the create. It is the user's own mark, bound to the candidates the file showed, and `apply` checks the create again (§10.3 step 3). This follows 0005 §8.2, which removes the orphan state, so I don't count it as a finding.
- **Removal of the pause and of rebind and repair** (decide table, L2, L3). This follows 0005. The backstop against a doubled or missing booking is the statement's closing-balance assertion (`0005-beancount-ledger.md:1531-1534`). `unverified` rows still keep their claim as a hard hold, and G1 still covers entries that can no longer be located.

The C4 fix-verification gate is `unverifiable` only because the patch ships no test, which is expected for a documentation change. That is not a security finding.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Confirm the prior-art search covered closed and rejected PRs by affected file path. The brief records merged history for `docs/design/specs/review-file/v1.md` and an issue search for “orphan”, and the supplied checkout has only the snapshot commit (`brief.md:144`).
- [ ] C3 Change — Confirm whether the new pre-marking rule should also cover existing duplicate and FX cases. The new rule forces `?` for every pending or approved search match with a null `held_match`, which can change what saving an untouched review does even without an edited or deleted entry (`docs/design/specs/review-file/v1.md:359`, `docs/design/specs/review-file/v1.md:999`, `docs/design/specs/review-file/v1.md:1679`, `brief.md:70`).
- [ ] C4 Verification (red→green) — Decide whether to accept the independent document replay or require the named harness checker results. All nine pins passed after restoration and the scans returned 3 and 0, but the four named checkers were absent and the pytest wrapper exited 77 before running tests on this docs-only change (`brief.md:82`, `gate-logs/C4-verify.log:10`).
- [ ] C5 Causal adequacy — Make the saved-file outcome explicit for each kind of chosen re-review. R4 uses “Saved unchanged, such a row” for both withdrawing a missing match and reasserting a visible match, so an implementer can read incompatible outcomes for the same unchanged file (`docs/design/specs/review-file/v1.md:951`, `docs/design/specs/review-file/v1.md:962`, `docs/design/specs/review-file/v1.md:1710`).
- [ ] T5 Judgment — Confirm whether G1 may reject the C220 row on its own using the original posting accounts as the hard-hold footprint. The recovery specification still owns that footprint, which determines which counterpart rows must wait or be resolved together (`docs/design/specs/review-file/v1.md:1708`, `docs/design/specs/review-file/v1.md:1921`, `docs/design/specs/review-file/v1.md:1935`, `docs/design/proposals/draft/0005-beancount-ledger.md:1478`).
- [ ] Validation — fitness-to-purpose — Decide whether the revised draft is ready to serve as #211’s input while runtime alignment remains follow-up work. At publish, confirm whether the separate split-syntax issue has been filed and linked before closing #215 (`brief.md:90`, `brief.md:97`, `brief.md:128`).
- [ ] **An `applied` row whose matched entry the user has edited no longer has a case, although the decide table still decides it.** (`docs/design/specs/review-file/v1.md:1574`, table rows `:800-803`)
- [ ] **Open question 12 gives a false reason for the new `search`-match rule, and the identical-copy half of that rule has no case.** (`docs/design/specs/review-file/v1.md:1769-1777`, `:999-1012`, C127 at `:1679`)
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
- Iteration delta (if iterating): Auto-iterate (round 3): rebuilding for the implementation-level findings — C4 Verification (red→green) — Decide whether to accept the independent document replay or require the named harness checker results. All nine pins passed after restoration and the scans returned 3 and 0, but the four named checkers were absent and the pytest wrapper exited 77 before running tests on this docs-only change (`brief.md:82`, `gate-logs/C4-verify.log:10`).; C5 Causal adequacy — Make the saved-file outcome explicit for each kind of chosen re-review. R4 uses “Saved unchanged, such a row” for both withdrawing a missing match and reasserting a visible match, so an implementer can read incompatible outcomes for the same unchanged file (`docs/design/specs/review-file/v1.md:951`, `docs/design/specs/review-file/v1.md:962`, `docs/design/specs/review-file/v1.md:1710`).; **An `applied` row whose matched entry the user has edited no longer has a case, although the decide table still decides it.** (`docs/design/specs/review-file/v1.md:1574`, table rows `:800-803`); **Open question 12 gives a false reason for the new `search`-match rule, and the identical-copy half of that rule has no case.** (`docs/design/specs/review-file/v1.md:1769-1777`, `:999-1012`, C127 at `:1679`). Deferred, not addressed here: 11 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-23

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 8 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
