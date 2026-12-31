# Brief — issue 215 / review-file-drop-orphan-and-rebind

> The Plan artifact. Do reads ONLY this file. Documentation only: one file,
> `docs/design/specs/review-file/v1.md` (the review-file spec, a draft that "may change in
> place", `v1.md:1310-1311`). Line numbers are on `origin/main` at `12f1bee`.
> Unless stated otherwise, `0005:` means `docs/design/proposals/draft/0005-beancount-ledger.md`
> on the same commit.

- **Slug:** review-file-drop-orphan-and-rebind
- **Kind:** enhancement (spec alignment), documentation only
- **Defect:** Proposal 0005 now makes the ledger lead (#214, merged as PR #216). Orphaned claims, rebinding, the orphan *repair* and the pause of matching in an account are all gone from it.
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
- **Success criterion:** Two trees: the patched tree, and BASE = `origin/main`, the base the driver resets to. Wave 0 sets no `$PDCA_VERIFY_BASE`. Every command runs from the harness root with `python3 -I`, and Do pastes each command and its output into `build-notes.md`.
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
- **Falsifiability:**
  - **Red on BASE, mechanical:** the three removal pins fail (658, 808 and 1090 wrong cells; dry-run 2026-12-21), (P) prints 319, and (P2) prints 5.
  - **Green-only:** (T), (A), the six live-cell pins and `nox -s docs`.
  - **The freeze is mechanical:** (R) must report exactly 103 problems.
  - **Left to judgement:** whether each withdrawn or reworded case, and each removed or kept Open question, is the right call against 0005 after #216.
  - **C4-verify** reports UNVERIFIABLE for a docs-only patch (`engine/scripts/run-verify.sh` classifies a patch that only touches docs before running anything). That lands as a §6 item for the human. The binding red→green is the harness scripts above, which run on the host with no other environment.
- **Invariant to restore:** The review-file spec describes only states that proposal 0005 can reach.
  - A row's match source is `search` or `chosen` (`0005:2673-2674`).
  - No rule, record field, offer, rendering, example or case depends on an orphaned claim, a rebind, an orphan repair or a paused account.
  - A matched entry that changes is apply's and propose's concern (`0005:1496-1515`), not a review-file state.
  - No outcome of a reachable decide-table cell changes.

  Source: 0005 §8.2 after PR #216, and the spec's own rule that it follows 0005 (`v1.md` *Scope*).
- **Repo + branch target:** Ralphovi/autobook @ main
- **Ordering note:**
  - **Wave 0.**
  - **#211 depends on this issue** (`Depends on: 215` in #211's brief). #211's next brief was told to "add Depends on #216 and #215" (iterate-plan, `results/issue_211`, iteration 3). #216 is merged. Both issues edit only `v1.md`, and #211's (K) pins are restated for the tree this patch leaves.
  - **No `Conflicts with:` is declared.** #211's `Depends on: 215` already puts #211 in a later wave and builds it on this patch's folded result. `Conflicts with` is for two issues that share a file but have no dependency, so declaring it here as well would be redundant.
  - **#238 shares no file**, so it runs in parallel.
  - **Closing:** `Fixes #215`, **only if** the follow-up issue for the second comment's item (below) has been filed and is linked in the PR body at publish. Otherwise the PR uses `Refs #215`, and #215 stays open. The PR also resolves the P2 Codex finding on #207 (r4905591510, the orphan identity not recorded), by removing the case, as #215's third comment anticipates.
  - **Not closed by this PR: the second comment's item** (0005 §12 *A split the user writes*, `0005:2971-…`, which narrows the spec's "amounts are never edited" rule, plus the parse-failure cases in `0005:4014-4019`). That is a new feature in the review-file syntax, not a removal, and it is out of scope here. The human files it as its own issue before publish.
- **Surfaces:** data
- **Difficulty:** high. It is a single file, but 47 of the 76 decide-table rows and 2856 of the 3360 cells are affected. Another 24 rows straddle live and removed cells and must be split. 57 cases, the examples E1 and E6, R1 to R4 and the Open questions are touched.
- **Scope:** `docs/design/specs/review-file/v1.md` only. Remove every rule, record field, offer, rendering, example passage, case and Open question that exists only for orphaned claims, rebinding, orphan repair or the pause. Specifically:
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
- **Repro instruction:**
  - `git -C ../autobook show origin/main:docs/design/specs/review-file/v1.md > /tmp/v1.md`
  - Run the (P) command on it: it prints `319`.
  - Run (K) on it: the three removal pins fail.
  - `grep -c 'rebound' /tmp/v1.md` prints 113. In 0005 on `main` the same grep prints 0.
- **External dependencies:** `nox` `autobook-checkout`
- **Test file:** none in the target (docs only; C4-verify UNVERIFIABLE). The binding checks are the harness scripts (T), (K), (R), (P) and (A) above. Do pastes their output into `build-notes.md`.
- **Citations expected:**
  - **0005 (`docs/design/proposals/draft/0005-beancount-ledger.md` on `main`):**
    - §8.2 *A matched entry that changes* (`0005:1496-1515`);
    - *Choosing between candidates*, which gives the remaining chosen-match cases (`0005:1517-1549`);
    - the staging `match_source` comment (`0005:2673-2674`).
  - **v1.md on BASE:** each passage removed or reworded, with its line.
  - **Peer for the table shape:** the existing `unreachable — <reason>` rows (`v1.md:830`, `:843`, `:876`).
- **Prior-art check (triage cycles):**
  - **Merged history:** by path `docs/design/specs/review-file/v1.md`:
    - PR #209 (merged, "decide applied rows, orphan repair and re-review", commit `f6ea027`) added the repair this removes;
    - PR #207 and PR #212 (merged) built R4 and the `unverified` rows on the orphan and rebind states;
    - `d7d05f5` (#210) is the latest spec commit.
  - **0005:** PR #216 (merged) removed the states from 0005.
  - **Open or closed attempts at this removal:** none found (`gh issue list --search orphan` lists only #215 as the removal).
  - **Rejected work:** none.
- **Disposition hint:** likely-fix

Plan-review response (one pass, 2026-12-21, findings in `plan-advisory-plan-reviewer.md`):
- **Root cause (1):** the reviewer confirms it. Nothing to change.
- **(R) is exactly 103 (2):** the brief stands, and the derivation is re-checked on BASE. Live cells are those with Match `none`/`search`/`chosen`, Orphaned `no` and Offer `other`. Only six non-`unreachable` rows have a live cell **and** a removed term in their *Outcome* column: 816, 852, 855, 864, 865 and 869, the pinned six. Every other row with a removed term carries it in an axis column only. That includes 847, 849, 851, 853, 856, 857 and 868, whose *Outcome* has none of the terms. So splitting those rows leaves the live half's *Outcome* text as it is, and (P) forces no other live cell to change. "Claim" is not a removed term, because 0005 still has claims. A count other than 103 therefore means a live outcome moved, which is a design decision. Stop-and-report is the intended route for "the number is wrong but the substance is right": the human adjudicates it.
- **(P) gap (3):** fixed. **(P2)** makes the `unreachable` reasons free of the removed terms, and Scope now says that a reworded case keeps none of them.
- **Case-range gaps (4):** fixed. Scope now fixes the convention: the ranges keep their spans, plus one sentence per rule listing the withdrawn IDs.
- **Scope size (5):** the brief stands. Removing a state from a spec is one logical change: the table, the rules, the cases and the Open questions must agree in one tree, or (T), (K) and (P) cannot all pass. A separate pass for the Open questions would leave a tree that cites removed states.
- **Conflicts with (6):** fixed. The line is dropped, and #211's `Depends on: 215` alone serialises the two (see *Ordering note*).
- **`Fixes` vs the second comment (7):** fixed. `Fixes #215` now applies only once the follow-up issue is filed and linked. Otherwise the PR uses `Refs #215`.
- **Checkers outside the target (8):** the brief stands. The checkers exist in the harness at `results/issue_199/check-decision-table.py`, `check-table-ownership.py`, `results/issue_203/check-pinned-cells.py` and `results/issue_198/check-0005-anchors.py`, all present on 2026-12-21. Do runs them from the harness root, as stated. They read only the `v1.md` and 0005 paths they are given, so they do not need to be in the target.

## STOP discipline

Draft only until Check sign-off. Pushing to a feature/draft branch and opening a
draft PR MAY happen during the cycle (useful for CI feedback). The PR MUST NOT be
marked ready before sign-off accepts.

## Iteration 1 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 1): rebuilding for the implementation-level findings — C4 Verification (red→green) — Decide whether the independent document checks suffice or obtain the named harness checker results. After restoration the scans returned 3 and 0, all nine independently evaluated pins passed, and local docs and spelling passed. The bundle lacks the issue-specific checker scripts, and pytest verification exited 77 for this docs-only change (`gate-logs/C4-verify.log:10`, `gate-logs/C4-ci.log:148`).; C5 Causal adequacy — Qualify the reset explanation so an edited match cannot be read as releasing an `unverified` row's hard hold. The reason applies across every status, whereas proposal 0005 keeps that hold across identity loss and limits automatic reset to the ordinary apply path (`docs/design/specs/review-file/v1.md:805`, `docs/design/proposals/draft/0005-beancount-ledger.md:1478`, `docs/design/proposals/draft/0005-beancount-ledger.md:2350`).; **Pre-marking no longer covers an `approved` `chosen` row whose matched entry was edited or deleted.** `v1.md:943-949` says `review-file` MUST write `m` on the line "that stands for the recorded entry alone", and names one exception: R2 shows the entry on one line with an identical one.; **G2's held-match exception, read literally, accepts an entry that no longer exists.** `v1.md:913-919` replaces "resolves to exactly one entry" with "may resolve to **at most** the held `count` entries … and each must still have the held `fingerprint`".; **The basic stale-match refusal lost its test cases, although the behaviour is still live.** No remaining case covers a hand-written matched entry that is edited after the decision, on a `pending` or `approved` row, when the same `a` or `m` file is saved again.; **The Open questions now render with numbers that do not match the references to them.** The source numbers of the first list jump from 23 to 27, 29, 31 and 32 (`v1.md:1827`, `:1835`, `:1839`, `:1860`). CommonMark uses only the first number of an ordered list, so these render as **24, 25, 26 and 27**.. Deferred, not addressed here: 10 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v1/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 2 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 2): rebuilding for the implementation-level findings — C4 Verification (red→green) — Decide whether to accept the independent document checks in place of the named harness checker results — the scripts were absent from the review bundle. All nine pins passed after restoration, scans returned 3 and 0, and the frozen pytest wrapper exited 77 before running tests because this is a docs-only patch. (`docs/design/specs/review-file/v1.md:744`, `brief.md:82`, `gate-logs/C4-verify.log:10`); **A review saved unchanged can refuse the whole file where a `search` match's entry was edited before the review was written** (`v1.md:945-960`, `:539`, `:931-938`). The new "no line shows the recorded entry" rule covers only an `approved` row with `match_source` `chosen`. Nothing replaces the removed offer for a `search` row.; **A live R1 rule lost all its cases, and the citation put in its place does not test it** (`v1.md:313-317`, also `:125-129` and `:133-134`). The spec still says that `m` is legal under `fx_confirmation` and `no_chosen_match` on the line `held_match` names with `chosen`.; **C180 was withdrawn although its expected results still hold, so `unverified` rows have no case for `m` on an edited match** (withdrawn list at `v1.md:1190-1192`; BASE `v1.md:1909`). The brief says a case whose result stays the same is reworded, not withdrawn.. Deferred, not addressed here: 10 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v2/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 3 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 3): rebuilding for the implementation-level findings — C4 Verification (red→green) — Decide whether to accept the independent document replay or require the named harness checker results. All nine pins passed after restoration and the scans returned 3 and 0, but the four named checkers were absent and the pytest wrapper exited 77 before running tests on this docs-only change (`brief.md:82`, `gate-logs/C4-verify.log:10`).; C5 Causal adequacy — Make the saved-file outcome explicit for each kind of chosen re-review. R4 uses “Saved unchanged, such a row” for both withdrawing a missing match and reasserting a visible match, so an implementer can read incompatible outcomes for the same unchanged file (`docs/design/specs/review-file/v1.md:951`, `docs/design/specs/review-file/v1.md:962`, `docs/design/specs/review-file/v1.md:1710`).; **An `applied` row whose matched entry the user has edited no longer has a case, although the decide table still decides it.** (`docs/design/specs/review-file/v1.md:1574`, table rows `:800-803`); **Open question 12 gives a false reason for the new `search`-match rule, and the identical-copy half of that rule has no case.** (`docs/design/specs/review-file/v1.md:1769-1777`, `:999-1012`, C127 at `:1679`). Deferred, not addressed here: 11 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v3/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 4 — carry-forward (from the previous attempt)
- Failing gate: C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs) — nox > * docs: failed
- Full previous attempt preserved in `iteration-v4/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 5 — carry-forward (from the previous attempt)
- Sign-off rationale: The removal itself is right and must stay as it is: the harness checks all pass as the brief requires ((T) 0 uncovered; (K) 9 pins, 0 failing; (R) exactly 103 problems; (A) 14 fragments, 0 unresolved; (P) 3; (P2) 0). Do not rework the decision table or redo the removal. Make only these three edits, then re-run the same checks with the same expected numbers: 1. R4 (v1.md ~:952-978): the claims "Exactly one of these holds" and "Saved unchanged … is kept and approved again" are false when the user has copied an Autobook-created entry with its `autobook-id` intact and changed the copy (two entries, one identity, different fingerprints; 0005:1853, :3591). Give the two-lines-shown case an outcome (the code's `held_match` null, i.e. *Not shown*: review_file.py:383, `len(holding) != 1`). Limit "kept and approved again" to when G2's one-entry condition holds; otherwise an unchanged save exits 5. Add one case (from C136's E2 variant) for the changed copy. No decide-table cell changes. 2. C220: do not make rejecting the lone row a requirement after its matched entry disappears. The hard-hold footprint (which rows must wait or be resolved together) belongs to the recovery spec. Make C220 non-normative there, or point to the recovery spec, so that this spec does not fix the footprint. 3. FX/G3: a staged `search` match whose entry gained a currency becomes an FX offer before re-review, and G3 then aborts the whole file on an explicit `a` that 0005 allows. Do NOT change any live outcome (the brief freezes them). Record it as an open question that says what the spec does today and that the decision is open; the real fix is a follow-up issue. Docs only, one file, the spec stays draft. Before publish: file the follow-up issue for #215's second comment, or use `Refs #215`.
- Sign-off session carry-forward (captured live, before §9 flattened it):
  The removal itself is right and must stay as it is: the harness checks all pass as the brief requires ((T) 0 uncovered; (K) 9 pins, 0 failing; (R) exactly 103 problems; (A) 14 fragments, 0 unresolved; (P) 3; (P2) 0). Do not rework the decision table or redo the removal. Make only these three edits, then re-run the same checks with the same expected numbers:
  1. R4 (v1.md ~:952-978): the claims "Exactly one of these holds" and "Saved unchanged … is kept and approved again" are false when the user has copied an Autobook-created entry with its `autobook-id` intact and changed the copy (two entries, one identity, different fingerprints; 0005:1853, :3591). Give the two-lines-shown case an outcome (the code's `held_match` null, i.e. *Not shown*: review_file.py:383, `len(holding) != 1`). Limit "kept and approved again" to when G2's one-entry condition holds; otherwise an unchanged save exits 5. Add one case (from C136's E2 variant) for the changed copy. No decide-table cell changes.
  2. C220: do not make rejecting the lone row a requirement after its matched entry disappears. The hard-hold footprint (which rows must wait or be resolved together) belongs to the recovery spec. Make C220 non-normative there, or point to the recovery spec, so that this spec does not fix the footprint.
  3. FX/G3: a staged `search` match whose entry gained a currency becomes an FX offer before re-review, and G3 then aborts the whole file on an explicit `a` that 0005 allows. Do NOT change any live outcome (the brief freezes them). Record it as an open question that says what the spec does today and that the decision is open; the real fix is a follow-up issue.
  Docs only, one file, the spec stays draft. Before publish: file the follow-up issue for #215's second comment, or use `Refs #215`.
- Full previous attempt preserved in `iteration-v5/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).
