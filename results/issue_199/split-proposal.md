<!-- pdca:split-proposal v1 -->
# Split proposal — issue 199

<!-- Each child is a COMPLETE brief, not a sketch. A filled Slug alone makes `state.state`
     classify the materialised file as PLANNED, so `pdca flow` skips Plan and sends it
     straight to Do — a child missing `Repo + branch target` then builds successfully and
     has nowhere to publish. Fill every field. -->

<!-- Delimiters are HTML comments, not headings, DELIBERATELY: each child body is a full
     draft brief and may contain arbitrary headings and fenced code blocks, so anything
     that could also appear inside a child cannot be its boundary. `pdca split --accept`
     parses these markers; keep them exactly as written. -->

## Why this slice is oversized

The split comes from this brief's own scope, not from size inherited from #126. #199's
sibling #198 has merged (PR #201). The human ruled on it at the v6 sign-off
(`iteration-v6/SUMMARY.md` §9, 2026-12-12): "The slice is too big — split it in Plan".
That supersedes the earlier "split declined" note. Six builds did not converge: open items
went 18→18→18→27→32→32, and the patch grew from 45 KB to 70 KB.

The **shape** works: the two-stage model, the pinned decide-table format,
`check-decision-table.py` and the precedence order. What failed every round was **cell
semantics against 0005**. One cycle asked a reviewer to judge all 3 360 cells across six
statuses, and each pass found a fresh handful of wrong outcomes.

## The seam: the table's Status axis (plus the Match value `repaired`)

| Child | Owns these cells | The rest of its scope |
|---|---|---|
| child-1 | Status `pending`, `approved`, `skipped`, `rejected`, except Match `repaired` | The two-stage model, stage 1 decoding and `held_match` (`search`), the precedence order with step 0, the table, G2, G3, A1/A2/A4/A5/A6 |
| child-2 | Status `applied`, plus every cell with Match `repaired` | K3 and (a), the applied-orphan repair (point 7), pre-marking of `approved` rows (point 5), the pause comment (point 6/f), A1 widened, A2's pre-mark part, A3, A7 |
| child-3 | Status `unverified` | K4, (e), point 8 and G1, E4, R6-`unverified`, pre-marking `unverified` rows with the fresh reapproval, C145 |

This differs from the splitter's first draft: child-2 owns **every** `applied` cell, not
just the repair cells. In v6, K3 (applied replays) and point 7 (the repair) fought over
the same cells, and that clash produced findings. Keeping both in one child stops the
conflict from crossing children, and it lightens child-1, which carries most of v6's
open findings.

**Interim rows.** The pinned checker, which is unchanged, needs all 3 360 cells covered
in every tree. So child-1 covers the cells owned by child-2 and child-3 with **interim
rows**:

- Each interim Outcome contains the word `interim`.
- `keep`/`omitted` → `no-op — interim …`; any other Decision → `exit 5 — interim …`;
  Match `repaired` → `unreachable — interim …`.
- Interim rows never share a row with a cell child-1 decides.

A later child **replaces** its interim rows and changes no other cell.

A new bundle script, `results/issue_199/check-table-ownership.py`, enforces this
mechanically. It sits beside the pinned checker and imports its domains.

- `--interim` mode (child-1): every deferred cell is interim, and no other cell is.
- `--diff BASE PATCHED` mode (child-2, child-3): every cell outside the child's ownership
  keeps its outcome, and no owned cell is still interim.

Tested at Plan on v6's table: identity, interim→decided and a mutated non-owned row each
behave as expected, and mixed interim/decided rows are caught.

**Cost of interim rows.** If the children are merged one at a time, `main` carries interim
`exit 5` rows until child-3 lands. For example, the §8.2 applied-orphan repair reads
`exit 5` until child-2. The spec stays `status: draft`, and nothing implements it until
#194. The human accepted this on 2026-12-12; holding the merges until all three are done
is the alternative.

## Wave sketch

The waves are **strictly serial: child-1 → child-2 → child-3**, one child per wave. The
gain from the split is a review surface of about a third per sign-off, not parallelism.
All three edit one file and one table, and the `Depends on:` chain keeps them in separate
waves.

If a human ever drops child-3's dependency on child-2, they **must** add `Conflicts with:`
between child-2 and child-3.

## Shared contract (every child)

- **Base design is binding.** These sections of the parent brief are binding input for
  every child: *Two stages*, *Precedence*, *Table format*, *Settled decisions*,
  *File-level rules* and *Permitted amendments*. The parent brief is
  `results/issue_199/brief.md` in the autobook-pdca harness. The v5 and v6 sign-off
  carry-forwards at its end amend those sections and are binding too.
  - Do reads the sections its child cites.
  - The v6 table (`results/issue_199/iteration-v6/patch.diff`) is input to **re-check**
    cell by cell against 0005, never to paste.
- **No deferral to #199 survives any child.** After each child,
  `grep -c "#199\|i199" docs/design/specs/review-file/v1.md` prints `0`. Every deferral
  that remains points at the child issue that owns it, never at #199 or a "next revision".
- **Numbering.**

  | Child | New cases | Free slots | Interim case it rewrites |
  |---|---|---|---|
  | child-1 | C116–C149 | — | creates C13 (`unverified` interim) and C14 (`applied`/`repaired` interim) |
  | child-2 | C150–C169 | C24–C34 | C14 |
  | child-3 | C170 onwards | C44–C48 | C13 |

  Open questions are appended in child order.

<!-- pdca:child child-1 -->
# docs(review-file): decide table and decisions over time for pending, approved, skipped and rejected rows

- **Slug:** review-file-decide-table-decided-rows
- **Kind:** enhancement (design proposal content), documentation only
- **Defect:** On `main`, `docs/design/specs/review-file/v1.md` (#198, PR #201) leaves R4
  *Replacement and withdrawal* as a placeholder ("Specified in the next revision (#199)",
  `v1.md:639`). It also defers to #199 the reading of `a` (with or without `u` on the
  proposed match) when the same saved file is read again (`v1.md:357-360`; Open questions
  `:1300-1311`). Without these, #32 (renderer) and #194 (parser) cannot tell what a later
  `decide` does to an earlier decision.
  - **Goal:** specify R4 as the two-stage decision model with one decide table, as in the
    parent brief's *Design*, kept verbatim. Fully decide every cell whose Status is
    `pending`, `approved`, `skipped` or `rejected` and whose Match is not `repaired`.
    Cover every other cell with interim rows.
- **Success criterion:** In the patched tree:
  - **(T)** From the autobook-pdca harness root,
    `python3 -I results/issue_199/check-decision-table.py <target>/docs/design/specs/review-file/v1.md`
    exits 0: one table, 3 360 cells, a full partition, every named case present.
  - **(I) Interim rows.**
    `python3 -I results/issue_199/check-table-ownership.py --interim <target>/docs/design/specs/review-file/v1.md --own Status=unverified,applied --own Match=repaired`
    exits 0.
    - Every cell with Status `unverified` or `applied`, or with Match `repaired`, has an
      `interim` outcome.
    - No other cell does.
    - Interim outcomes: `keep`/`omitted` → `no-op — interim …`; any other Decision →
      `exit 5 — interim …`; Match `repaired` → `unreachable — interim …`.
    - Interim rows for `unverified` name case **C13**; those for `applied` name **C14**.
    - Where an unamended #198 rule states an outcome for such a cell (for example R5
      `v1.md:718-719`), the interim row carries that outcome and cites it.
    - One new Open question lists the interim cells and the issue that will decide them,
      including the §8.2 applied-orphan repair gap.
  - **(S1) Settled cells owned here.** Each is a table row, a stage 1 entry or a file-level
    rule, and each has a case. They follow the parent brief's *Settled decisions* as amended
    by the v5/v6 sign-offs.
    - **Stage 1 / `held_match`.**
      - `held_match` `search` is recorded for **every** `match_existing`/`search` match,
        trade or not. Otherwise every saved review listing an ordinary matched row decodes
        its pre-marked `a` as a create and aborts.
      - R1's automatic-match paragraph says so (v6 sign-off (b)).
    - **K1, K2.**
    - **(c)**, `approved` rows only.
    - **(d)** and amendment A4.
    - **(b) for `approved` rows:** the same rebind seen again is that row's approval, and
      `human_correction` and the pause are untouched.
    - **G2:** exact-one live resolution at `decide`, per §8.2 and §18.1. An identical entry
      added after the review was written makes the file exit 5, with nothing recorded. Add
      a case (v6 C5).
    - **G3 (v5 decision 6):**
      - `a` with `held_match` `null` on a row holding a live `search` match → exit 5, never
        a create that clears the match;
      - limited to `pending`/`approved` with `Edited = no`;
      - a `skipped`/`rejected` row and a typed-over create are not exit 5 (R3 "refuses no
        file");
      - one case each (v6 sign-off (b)).
    - **A `chosen` match whose orphan has gone** (the edit was reverted, so `Orphaned = no`
      under `Offer = orphan`) → exit 5 ("the review's orphan no longer exists; take a new
      review"), per §8.2's "an `m` under a row that is not orphaned aborts". If 0005 does
      not decide a sub-case, it becomes an Open question (v6 sign-off (a)). Add a case.
    - **v5 decision 3:** `approved`/`search` + `match` with `Same = yes` → the `chosen`
      outcome.
    - **v5 decision 9 (first part):** a replay after the claim became orphaned is refused.
  - **(Pr) Precedence**, stated once in R4, normatively.
    - **Step 0** points to 0005's own order: 0005 §12's checks of the handed-back file
      **before** the writer lock (`lstat`, `fstat`, `fstatfs` → exit 5), then the lock,
      then what §12 and §10.3 do under it. That is the re-check of the file (exit 5), the
      live batch journal (exit 4) and the version gate (exit 3), in the order 0005 states.
    - Restate nothing. Where 0005 leaves an order open, add an Open question.
    - Steps 1–5 follow the parent brief's *Precedence*.
  - **(O)** No sentence this patch adds or amends states an outcome the table covers. The
    table agrees with every unamended #198 rule and cites it. The only overrides allowed
    are the file-level rules of precedence step 4.
  - **(A) Amendments.** Only these, each listed in `build-notes.md` with its `v1.md` line
    on `main`:
    - **A1:** `held_match` = `null` | `{"line", "match_source": "search"}` only.
    - **A2:** only the automatic-match paragraph, and the row-state abort bullets
      (`:338-342`) turned into one pointer to stage 2. The pre-mark `m` legality is
      child-2's.
    - **A4.**
    - **A5:** the deferrals at `:41-42`, `:357-360`, `:639`, `:809-811` and `:1300-1311`.
    - **A6, wide (v5 decision 5):** R3's typed-over-destination rule (`:614-617`) is
      exempt for `unverified` and `applied` rows, and for `pending`/`approved` rows with a
      rebind or an orphaned claim. For those rows R4 decides. For the rest, the table agrees
      with R3 and cites it.
  - **(P)**
    - `grep -c "#199\|i199" docs/design/specs/review-file/v1.md` prints `0`. On `main` it
      prints 8.
    - The deferrals that remain point at child-2's issue (Open question 12, pre-marking)
      or child-3's issue (`:747`, R6-`unverified`; the `:810` Conformance sentence, E4).
    - The `[i199]` link definition goes, and is replaced by link definitions for those
      issues.
  - **(6)** `nox -s gate` passes, including `nox -s docs`. Links stay links.
  - **(7)** Every fixture is visibly synthetic.
  - **(8)**
    `python3 -I results/issue_198/check-0005-anchors.py <target>/docs/design/specs/review-file/v1.md <target>/docs/design/proposals/draft/0005-beancount-ledger.md`
    exits 0. 0005 is cited by section anchor only.
  - **(C)**
    - R1, R2, R3, R5, R6-FX/no-create, *Conventions* and C1–C115 are unchanged except by
      (A).
    - No R4 text restates the row format, split lines, the header or the stale-review
      refusal.
- **Falsifiability:** C4-verify cannot give red→green. The patch is `docs/*` only, so the
  harness's `engine/scripts/run-verify.sh` (autobook-pdca, not the target) reports
  UNVERIFIABLE into §6.
  - **Deterministic red → green, on `main`:**
    - (T) exits 1 ("found 0");
    - (I) exits 1 ("expected exactly one decide table, found 0");
    - (P) prints 8.
    - All three must turn green.
  - **Green-only:** (8) and `nox -s docs`.
  - **Left to judgement:** whether each decided cell is *right* against 0005. The human
    judges this at sign-off, with the reviewers' help. Only about a third of the cells are
    judged here.
- **Invariant to restore:** For every listed row, the file and its review record decode to
  exactly one decision without reading live row state. Every (row state under the writer
  lock, decoded decision) pair has exactly one outcome, and one stated precedence order
  decides between checks that could both apply. Sources: 0005 §12, §8.2 and §10.3. This is
  a property of R1, R3, R4 and R5 together, not of one subsection.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Ordering note:**
  - First of three serial children of #199. child-2 depends on this.
  - Closing: closes its own issue; `Refs #199`, `Refs #126`.
- **Surfaces:** data
- **Difficulty:** high. One file, but the change reaches R1, R3, R4, *Conventions*,
  *Conformance* and *Open questions*.
- **Scope:**
  - **In scope:** `docs/design/specs/review-file/v1.md` only:
    - R4: the stage 1 mapping, the precedence order with step 0, the decide table (decided
      rows and interim rows) and the file-level rules G2 and G3;
    - amendments A1, A2 (part), A4, A5 and A6 (wide);
    - cases C116–C149, plus C13 and C14;
    - Open questions: close the "proposed automatic trade match" one, and add the
      interim-cells question and any precedence-order question;
    - a row edit in `docs/design/specs/README.md`, only if the status text changes.
  - **Out of scope:**
    - deciding any `unverified`, `applied` or `repaired` cell;
    - pre-marking, `held_match` `chosen`/`rebound`, the pause comment (child-2);
    - G1, E4, R6-`unverified` (child-3);
    - the writer part (#129);
    - framing and encoding (#32, #194, #196);
    - any edit to 0005, 0004 or either checker script;
    - code or tests in the target;
    - editing tracker issues.
- **Repro instruction:** `git -C <target> show origin/main:docs/design/specs/review-file/v1.md > v1.md`.
  On that file:
  - `check-decision-table.py v1.md` exits 1 ("found 0");
  - `check-table-ownership.py --interim v1.md --own Status=unverified,applied --own Match=repaired`
    exits 1;
  - `grep -c "#199\|i199" v1.md` prints 8.
- **External dependencies:** none. The base toolchain suffices: python3 and nox, and both
  checkers are stdlib-only.
- **Test file:** none in the target. This is a docs-only patch, and C4-verify is
  UNVERIFIABLE.
  - The binding deterministic checks are the bundle scripts
    `results/issue_199/check-decision-table.py` (T) and
    `results/issue_199/check-table-ownership.py` (I).
  - Both live in the autobook-pdca harness and are never copied into the target.
  - Do runs them on the patched tree and pastes their output into `build-notes.md`.
- **Citations expected:**
  - In the spec: section anchors only.
  - In `build-notes.md`: `path:line` on `main`, where `v1.md` and 0005 are byte-identical
    to the old base `2fc4ad5`. 0005 lines are in
    `docs/design/proposals/draft/0005-beancount-ledger.md`:
    - §8.2: orphan and pause `:1420-1427`; rebind, chosen match, same rebind seen again
      `:1441-1479`; `x` and `?` on an orphan `:1480-1484`;
    - §10.3: `decide` semantics and implicit withdrawal `:1640-1676`;
    - §12: handed-back-file checks `:2671-2700`;
    - §18.1: *One decision per row* `:3354-3362`;
    - staging schema: `:2495-2524`.
  - **Peer pattern:** #198's R1 *Offer* list (`v1.md:101-145`) and its *Cases* table
    (`:1047` ff.).
- **Prior-art check (triage cycles):**
  - On 2026-12-12, `gh pr list --state all --search review-file` and
    `git log --all -- docs/design/specs/review-file/v1.md` show only #201 (#198, merged,
    `aa45ca3`).
  - #199 and #126 have no tracker comments.
  - Rejected work: #126 v1–v3 and #199 v1–v6 (`results/issue_199/iteration-v*`). v4–v6
    used this table shape, and their cell semantics were rejected at sign-off (see the
    parent brief's carry-forwards).
- **Disposition hint:** new-feature
<!-- pdca:end child-1 -->

<!-- pdca:child child-2 -->
# docs(review-file): applied rows, the applied-orphan repair and pre-marking on re-review

- **Slug:** review-file-applied-rows-repair-and-premark
- **Kind:** enhancement (design proposal content), documentation only
- **Defect:** After child-1, the decide table's `applied` cells and every Match `repaired`
  cell are interim. `exit 5 — interim` refuses even §8.2's retry of an applied row and
  §8.2's applied-orphan repair. Open question 12 (pre-marking on a re-review) is still
  deferred, so a re-review of an `approved` row with a chosen or rebound match is written
  without its `m`. Saved unchanged, that review withdraws the match.
  - **Goal:** decide every `applied` and `repaired` cell, and specify the `review-file`
    side of re-reviewing decided rows: pre-marking `approved` rows and the pause comment.
- **Success criterion:** In the patched tree (child-1's accepted tree plus this patch):
  - **(T)** The child-1 command for `check-decision-table.py` exits 0.
  - **(R) Ownership.** From the harness root, with `BASE` = `v1.md` at the commit this
    patch is built on:
    `python3 -I results/issue_199/check-table-ownership.py --diff BASE <target>/docs/design/specs/review-file/v1.md --own Status=applied --own Match=repaired`
    exits 0. No cell outside `applied`/`repaired` changes its outcome, and no owned cell
    is still interim. `BASE` is `$PDCA_VERIFY_BASE` when the driver sets it, else
    `git show HEAD:…` before your change.
  - **(S2) Settled cells and rules owned here**, each with a case. They follow the parent
    brief's *Settled decisions* as amended by the v5/v6 sign-offs.
    - **K3:**
      - `Same = yes` → `no-op` (§8.2's retry, also while orphaned);
      - `keep`/`omitted` → `no-op`;
      - the repair where `Orphaned = yes` and `Offer = orphan`;
      - anything else → exit 5, including `reject` under `Offer = other`. K3 owns every
        `applied` cell.
    - **(a):** on an `applied`/`search` row, a file whose `held_match` is `null` decodes
      `a` to `create`, which is exit 5. Only a decoded `confirm` is the replay `no-op`.
    - **Point 7, the applied-orphan repair:**
      - `match` → the rebind record (`human_correction` keeps the old `matched_entry`,
        `match_source` and `applied_entry`; `match_source` becomes `rebound`;
        `applied_entry` is cleared; the status becomes `approved`; nothing is written to the
        ledger);
      - `reject` → `rejected`, with the claim released and the ledger byte-identical;
      - a re-rebind before apply keeps `human_correction` whole.
    - **Withdrawing a repair** (`keep`/`omitted` on `approved`/`repaired`, v5 decision 7):
      - restore the pre-repair `applied` state only when the current claim is **not**
        orphaned; when it is orphaned → exit 5;
      - add a case with `Orphaned = yes`;
      - add Open question 25 (§10.3's "returns to `pending`").
    - **Other `repaired` cells:** every non-`approved` `repaired` cell is
      `unreachable — <reason>` (parent *Table format*). The `approved`/`repaired` cells are
      decided.
    - **Point 5, pre-marking `approved` rows** (a `review-file` rule):
      - `m` on the recorded chosen or rebound match's line, `?` on the row line, and the
        line recorded in `held_match` `chosen`/`rebound`;
      - nothing pre-marked where no line stands for that entry alone (R2);
      - no pre-marking of `search` matches or `applied` rows, with Open question 24;
      - saved unchanged, it decodes to child-1's `match`/`Same = yes` row; with the `m`
        removed, to `keep`;
      - cases as in the parent brief's point 5 for `approved` rows.
    - **Point 6 / (f), the pause:**
      - a `#` comment naming the pause above each listed row of the account, except the rows
        whose own claim causes it;
      - the pause changes no stage 1 or stage 2 outcome;
      - apply's queueing gets one sentence and a pointer to #129;
      - the parent brief's exit-0 cases on `Aktiva:Bank:Waehrungskonto` each name the row
        kind that makes the second `m` legal (§8.2's exceptions);
      - a case for the comment.
  - **(A) Amendments.** Only these, listed in `build-notes.md` with lines on the base tree:
    - **A1 widened** to `"chosen"` | `"rebound"`;
    - **A2's pre-mark part:** `m` is legal on the `held_match` line under
      `no_chosen_match`/`fx_confirmation`, mirrored in *Conventions*' `fx_confirmation`
      item, R3's `fx_offered` paragraph and the *Fields* status-column note;
    - **A3:** no `u` under a pre-marked row, and `-` on every **other** line (v5 decision
      1, which removes the R4/R5 contradiction);
    - **A7:** the *Scope* "Not defined here" pre-marking row;
    - **C14** rewritten from the interim case into a real case.
  - **(P)**
    - `grep -c "#199\|i199"` prints `0`.
    - No deferral to child-2's own issue remains, and the interim Open question no longer
      lists `applied`/`repaired` cells.
    - Open question 12 is closed.
  - **(O), (6), (7), (8), (C):** as in child-1. (C) now also freezes child-1's rows outside
    (R), and (R) checks that mechanically.
- **Falsifiability:**
  - **Deterministic red → green:** (R) run on child-1's accepted tree as both BASE and
    PATCHED exits 1, because every owned cell is still interim. The patch must turn it to
    0. On the same tree, `grep -n "interim"` shows the `applied`/`repaired` rows.
  - **Green-only:** (T), (8) and `nox -s docs`.
  - **Left to judgement:** each owned cell's outcome against 0005 §8.2 and §18.1.
  - C4-verify is UNVERIFIABLE (docs only).
- **Invariant to restore:** An `applied` row's decision changes only through
  `autobook undo` or §8.2's orphan repair (§18.1 *One decision per row*). A re-review of a
  decided row, saved unchanged, never withdraws or changes what was decided (§8.2, "the
  candidate line stays in the review file regenerated from it"). Every cell outside
  `applied`/`repaired` keeps child-1's outcome.
- **Repo + branch target:** Ralphovi/autobook @ main (built on the base that folds
  child-1's accepted result)
- **Depends on:** child-1
- **Ordering note:**
  - Second of three serial children of #199. It edits child-1's table, and child-3 depends
    on it.
  - Closing: closes its own issue; `Refs #199`.
- **Surfaces:** data
- **Difficulty:** high. One file, but the change reaches R1, R2/R3 (`held_match`,
  `fx_offered`), R4, R5, *Conventions*, *Scope* and *Conformance*.
- **Scope:**
  - **In scope:** `v1.md` only:
    - the `applied` and `repaired` table rows;
    - the R4 pre-marking rule and the pause comment;
    - amendments A1 (widened), A2 (pre-mark part), A3 and A7;
    - cases C150–C169, C24–C34 and C14;
    - Open questions 12 (close), 24 and 25, plus the interim question's update.
  - **Out of scope:**
    - any cell outside (R);
    - `unverified` rows and pre-marking them (child-3);
    - the writer part's queueing beyond one sentence and a pointer to #129;
    - 0005, 0004 and the checker scripts;
    - code or tests in the target.
- **Repro instruction:** On child-1's accepted tree:
  - `check-table-ownership.py --diff v1.md v1.md --own Status=applied --own Match=repaired`
    exits 1 ("owned cell still interim");
  - Open question 12 defers pre-marking to this issue.
- **External dependencies:** none (python3 and nox; both checkers are stdlib-only)
- **Test file:** none in the target (docs only; C4-verify UNVERIFIABLE).
  - Binding: `results/issue_199/check-decision-table.py` (T) and
    `results/issue_199/check-table-ownership.py --diff` (R), in the harness.
  - Do pastes both outputs into `build-notes.md`.
- **Citations expected:** 0005 lines on `main`:
  - §8.2: `:1420-1427`, `:1441-1484` (rebind; the candidate line stays; the same choice
    seen again; a different one on an applied row needs `autobook undo`);
  - §10.3: `:1663-1676`;
  - §12: pre-marking `:2637`;
  - §18.1: `:3354-3362`;
  - staging: `:2495-2524`.
  - The table's own rows from child-1, by `v1.md` line on the base tree.
- **Prior-art check (triage cycles):** As in child-1. Of the rejected v4–v6 cells, the
  K3/(c) overlap and the points 5/7 two-outcome cell are this child's to avoid (parent
  brief, plan-review findings (1) and (3)).
- **Disposition hint:** new-feature
<!-- pdca:end child-2 -->

<!-- pdca:child child-3 -->
# docs(review-file): unverified rows, S2 group rejection and reapproval

- **Slug:** review-file-unverified-rows-and-s2-groups
- **Kind:** enhancement (design proposal content), documentation only
- **Defect:** After child-1 and child-2, every `unverified` cell of the decide table is
  interim. R6's `unverified` part is still a deferral (`v1.md:747` on `main`), and so are
  E4 and the S2 group rejection (`:810`). #32 and #194 cannot tell what `a`, `m`, `s` or
  `x` does to an `unverified` row or its S2 group.
  - **Goal:** decide every `unverified` cell (every decision on one is staging-only), the
    group-aware rejection, E4, and pre-marking with a fresh reapproval for `unverified`
    rows.
- **Success criterion:** In the patched tree (child-2's accepted tree plus this patch):
  - **(T)** The child-1 command for `check-decision-table.py` exits 0.
  - **(R) Ownership.**
    `python3 -I results/issue_199/check-table-ownership.py --diff BASE <target>/docs/design/specs/review-file/v1.md --own Status=unverified`
    exits 0. `BASE` is as in child-2. After this, `grep -c interim` on the table rows
    prints 0.
  - **(S3) Settled cells and rules owned here**, each with a case. They follow the parent
    brief's *Settled decisions* as amended by the v5/v6 sign-offs.
    - **K4 in full:**
      - a reapproval with `Same = yes` on a row that is not orphaned (it stays
        `unverified`);
      - orphaned under `Offer = other`: `confirm`/`match` → exit 5;
      - `reject` → G1;
      - `skip` → `no-op`;
      - `keep`/`omitted` → `no-op`, the match kept (§10.3), with Open question 26;
      - a create with `m` → exit 5 (`0005:2237-2240`);
      - `match`/`confirm` with `Same = no` on a row holding a match → exit 5;
      - the orphan rebind mirrors child-2's repair record but keeps the row `unverified`.
    - **(e), `Edited = yes`:** `reject` records; everything else is exit 5, including an
      expense-to-expense destination edit with `s` (v4 carry-forward).
    - **Point 8 + G1:**
      - the group-aware rejection extends to every unresolved member, an omitted member
        included;
      - G1 is the step-4 override that (O) exempts, and R4 says so where it states G1;
      - a `create`/`confirm`/`match` on a member in the same file → exit 5;
      - cases F1 (exit 0, every member `rejected` with a new revision and its claim
        released) and F2 (exit 3), with the ledger byte-identical throughout.
    - **E4, inline:**
      - a reachable setup for `unverified`, modelled on the failed checks of
        `resolve --keep-current` (`0005:2213`), not on apply read-back (v5 decision 2);
      - its C141 analogue starts past a successful parse: one member `reject`, another
        `keep` with `Edited = yes` → exit 5, no staging change.
    - **Pre-marking `unverified` rows (v5 decision 8, v6 T5):**
      - extend child-2's pre-mark only to rows **not re-proposed** since their last
        approval (no memo or revision change); otherwise leave the line unmarked, so the
        reapproval is fresh (0005 §18.1 `:3093-3098`, §12 `:2637`);
      - a variant that is re-proposed before the review;
      - a `#` comment on each pre-marked `unverified` row saying that clearing the `m`
        records nothing;
      - **make C145's fresh reapproval reachable:** R4 states when the held line stays in
        `held_match` without a pre-mark, so that a hand-entered `m` decodes to the
        reapproval, and R5 states what the renderer writes there.
  - **(A) Amendments:**
    - A6's pointer: on an `unverified` row, R4 decides;
    - C13 rewritten from the interim case into a real case;
    - the interim Open question removed.
    - List each in `build-notes.md`.
  - **(P)**
    - `grep -c "#199\|i199"` prints `0`.
    - No deferral to this issue, "next revision", "later revision" or `interim` remains
      anywhere in `v1.md`. A reviewer confirms this.
  - **(5)** No R6 text restates the row format, statuses in general, the header or the
    stale-review refusal. R6-`unverified` is at most one introductory paragraph that points
    to the rows.
  - **(O), (6), (7), (8), (C):** as in child-1. (C) also freezes child-1's and child-2's
    rows outside (R).
- **Falsifiability:**
  - **Deterministic red → green:** (R) run on child-2's accepted tree as both BASE and
    PATCHED exits 1, because the `unverified` cells are interim. `grep -c interim` on
    `v1.md` is positive there, and the patch must take both to 0.
  - **Green-only:** (T), (8) and `nox -s docs`.
  - **Left to judgement:** each owned cell against 0005 §10.3, §10.4, §18.1 and §18.2.
  - C4-verify is UNVERIFIABLE (docs only).
- **Invariant to restore:** Every decision on an `unverified` row is staging-only and is
  never part of the write batch. An `x` rejects its S2 group's unresolved rows together,
  never one alone. A reapproval after a re-proposal is always a fresh act of the user,
  never a pre-filled default (0005 §10.3, §18.1, §18.2). Every cell outside `unverified`
  keeps its outcome.
- **Repo + branch target:** Ralphovi/autobook @ main (built on the base that folds
  child-1's and child-2's accepted results)
- **Depends on:** child-2
- **Ordering note:**
  - Last of three serial children of #199. Its pre-mark extension builds on child-2's
    pre-mark, and its orphan rebind mirrors child-2's repair.
  - Closing: closes its own issue; `Refs #199`, `Refs #126`. The harness closes #199 at
    cleanup once all children are closed.
  - Human follow-up, not Do's: re-point #32's and #197's dependency from #199 to this
    issue.
- **Surfaces:** data
- **Difficulty:** high. One file, but the change reaches R4, R5, R6, *Conformance* (E4)
  and *Open questions*.
- **Scope:**
  - **In scope:** `v1.md` only:
    - the `unverified` table rows;
    - G1 in the file-level rules;
    - R6's `unverified` paragraph;
    - E4;
    - the `unverified` pre-mark extension, its comment and C145's reachability;
    - A6's pointer;
    - cases C170 onwards, C44–C48 and C13;
    - Open question 26, and the removal of the interim question;
    - a `docs/design/specs/README.md` row edit, only if the status text changes.
  - **Out of scope:**
    - any cell outside (R);
    - `resolve`'s own semantics (0005 §10.4);
    - the writer part (#129);
    - `stable` (#197);
    - 0005, 0004 and the checker scripts;
    - code or tests in the target;
    - editing tracker issues.
- **Repro instruction:** On child-2's accepted tree:
  - `check-table-ownership.py --diff v1.md v1.md --own Status=unverified` exits 1;
  - R6-`unverified` and E4 are deferrals to this issue.
- **External dependencies:** none (python3 and nox; both checkers are stdlib-only)
- **Test file:** none in the target (docs only; C4-verify UNVERIFIABLE).
  - Binding: `results/issue_199/check-decision-table.py` (T) and
    `results/issue_199/check-table-ownership.py --diff` (R), in the harness.
  - Do pastes both outputs and the (P) grep into `build-notes.md`.
- **Citations expected:** 0005 lines on `main`:
  - §10.3: `:1640-1676` (the `unverified` staging-only decisions, the group-aware `x`,
    implicit withdrawal for `approved` rows only);
  - §10.4: `:2213` (`resolve --keep-current`) and `:2237-2240` (undo of a created row);
  - §12: `:2637`;
  - §18.1: `:3093-3098`;
  - §18.2: S2 groups.
  - The parent's v3 input material: `results/issue_199/sources/v1-draft-iteration-v3.md`
    (R6, E4).
- **Prior-art check (triage cycles):** As in child-1. The v6 open items on pre-marking an
  `unverified` row (security advisory "medium", T5 C145) are this child's to close.
- **Disposition hint:** new-feature
<!-- pdca:end child-3 -->
