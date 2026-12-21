# Result — issue 204 / review-file-applied-rows-repair-and-premark

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: After #203, the decide table's `applied` cells and every Match `repaired`
  cell are interim. `exit 5 — interim` refuses even §8.2's retry of an applied row and
  §8.2's applied-orphan repair. Open question 12 (pre-marking on a re-review) is still
  deferred, so a re-review of an `approved` row with a chosen or rebound match is written
  without its `m`. Saved unchanged, that review withdraws the match.
  - **Goal:** decide every `applied` and `repaired` cell, and specify the `review-file`
    side of re-reviewing decided rows: pre-marking `approved` rows and the pause comment.
- Success criterion: In the patched tree (#203's accepted tree plus this patch):
  - **(T)** The #203 command for `check-decision-table.py` exits 0.
  - **(R) Ownership.** From the harness root, with `BASE` = `v1.md` at the commit this
    patch is built on:
    `python3 -I results/issue_199/check-table-ownership.py --diff BASE <target>/docs/design/specs/review-file/v1.md --own Status=applied --own Match=repaired`
    exits 0. No cell outside `applied`/`repaired` changes its outcome, and no owned cell
    is still interim.
    - `BASE` is `v1.md` at `$PDCA_VERIFY_BASE`, the folded tree that carries #203's
      accepted patch. There is no fallback to `HEAD` or `main`: `main` has no decide table.
    - **Precondition, checked before any edit:** `$PDCA_VERIFY_BASE` is set, and on BASE
      `check-table-ownership.py --interim BASE --own Status=unverified,applied --own Match=repaired`
      exits 0 (#203's (I)). If either fails, #203 is not folded in. Do stops, writes
      that in `build-notes.md`, and produces no patch.
  - **(K) Pinned cells.** From the harness root,
    `python3 -I results/issue_203/check-pinned-cells.py --pins-from results/issue_204/brief.md <target>/docs/design/specs/review-file/v1.md`
    exits 0. The script is #203's. It checks that every cell a pin names is covered by a
    row whose Outcome starts with the pinned kind; an axis a pin leaves out means every
    value. The pins are:
    - K3 retry (create): `pin: Status=applied; Match=none; Offer=other; Decision=create; Same=yes; Edited=no => no-op`
    - K3 retry (confirm): `pin: Status=applied; Match=search; Offer=other; Decision=confirm; Same=yes; Edited=no => no-op`
    - K3 retry (match): `pin: Status=applied; Match=search,chosen,rebound; Offer=other; Decision=match; Same=yes; Edited=no => no-op`
    - K3 withdrawal: `pin: Status=applied; Match=none,search,chosen,rebound; Decision=keep,omitted; Edited=no => no-op`
    - (a): `pin: Status=applied; Match=search; Orphaned=no; Offer=other; Decision=create; Same=no; Edited=no => exit 5`
    - K3, `reject` outside the repair: `pin: Status=applied; Match=search,chosen,rebound; Offer=other; Decision=reject; Edited=no => exit 5`
    - K3, a different entry: `pin: Status=applied; Match=search,chosen,rebound; Orphaned=no; Offer=other; Decision=confirm,match; Same=no; Edited=no => exit 5`
    - point 7, rebind: `pin: Status=applied; Match=search,chosen,rebound; Orphaned=yes; Offer=orphan; Decision=match; Same=no; Edited=no => record`
    - point 7, reject: `pin: Status=applied; Match=search,chosen,rebound; Orphaned=yes; Offer=orphan; Decision=reject; Edited=no => record`
    - v5 decision 7, orphaned: `pin: Status=approved; Match=repaired; Orphaned=yes; Decision=keep,omitted; Edited=no => exit 5`
    - v5 decision 7, not orphaned: `pin: Status=approved; Match=repaired; Orphaned=no; Decision=keep,omitted; Edited=no => record`
    - other `repaired`: `pin: Status=pending,skipped,rejected,unverified,applied; Match=repaired => unreachable`
    - Dry-run on 2026-12-13 against the rejected v6 table: all twelve pass. v6's failures
      here were elsewhere (the parent's findings (1) and (3)). The pins guard the settled
      cells against regression; they do not judge the rest.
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
      - The rewrite of Open question 12 states how this relates to its current text
        (`v1.md:1190-1193` on `main`: a withdrawn rebind "for a rebound orphan restores
        the orphaned claim and pauses matching in the account again"). That sentence
        still holds for Match `rebound` (an orphan rebind never applied; parent point 5).
        For Match `repaired`, point 7 and v5 decision 7 replace it: restore the pre-repair
        `applied` state, or exit 5 when the current claim is orphaned. The rewrite names
        this as a deliberate narrowing, citing v5 decision 7 and §8.2 ("The claim is
        **not** dropped"), so a reviewer does not read it as drift.
    - **Other `repaired` cells:** every non-`approved` `repaired` cell is
      `unreachable — <reason>` (parent *Table format*). The `approved`/`repaired` cells are
      decided.
    - **Point 5, pre-marking `approved` rows** (a `review-file` rule):
      - `m` on the recorded chosen or rebound match's line, `?` on the row line, and the
        line recorded in `held_match` `chosen`/`rebound`;
      - nothing pre-marked where no line stands for that entry alone (R2);
      - no pre-marking of `search` matches or `applied` rows, with Open question 24;
      - saved unchanged, it decodes to #203's `match`/`Same = yes` row; with the `m`
        removed, to `keep`;
      - cases as in the parent brief's point 5 for `approved` rows.
    - **Point 6 / (f), the pause:**
      - a `#` comment naming the pause above each listed row of the account, except the rows
        whose own claim causes it;
      - the pause changes no stage 1 or stage 2 outcome;
      - apply's queueing gets one sentence and a pointer to #129;
      - the parent brief's point 6 cases are **new cases in this child's range
        C150–C169**, not edits to existing ones: (i) on the multi-currency source
        `Aktiva:Bank:Waehrungskonto`, an orphan rebound with `m` plus another line of that
        account with `m` in one file → exit 0, both recorded; (ii) an orphan rebound plus
        another row of the account decided `a` → exit 0; (iii) two orphans of one account,
        both rebound → exit 0. Each names the row kind that makes the second `m` legal
        (§8.2's exceptions). On `main`, C58 (`v1.md:1092`) is the only case on that
        account, and it is R6's, outside this child;
      - (iv) a case for the comment, also in C150–C169.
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
    - `grep -c "#199\|i199\|#204\|i204" docs/design/specs/review-file/v1.md` prints `0`.
      On BASE, #203's A5 left exactly one deferral to this issue: Open question 12
      (`:1196` on `main`, re-review pre-marking). #203 closed the "proposed automatic
      trade match" question (`:1300-1311` on `main`) with A1, so it is not this child's.
      The `[i204]` link definition goes once nothing cites it.
    - The interim Open question no longer lists `applied`/`repaired` cells.
    - Open question 12 is closed.
  - **(O)** No sentence this patch adds or amends states an outcome the table covers. The
    table agrees with every unamended #198 or #203 rule and cites it. The only overrides
    allowed are the file-level rules of precedence step 4.
  - **(6)** `nox -s gate` passes, including `nox -s docs`. Links stay links.
  - **(7)** Every fixture is visibly synthetic.
  - **(8)**
    `python3 -I results/issue_198/check-0005-anchors.py <target>/docs/design/specs/review-file/v1.md <target>/docs/design/proposals/draft/0005-beancount-ledger.md`
    exits 0. 0005 is cited by section anchor only.
  - **(C)** R1, R2, R3, R5, R6, *Conventions*, every case on BASE except C14, #203's
    table rows outside (R) and the file-level rules G2/G3 are unchanged except by (A).
    C24–C34 are a numbering gap on `main` (`v1.md:1073-1074` jumps from C23 to C35), so
    this child adds them rather than rewriting them. (R) checks the table rows
    mechanically. No R4 text restates the row format, split lines, the header or the
    stale-review refusal.
- Repo + branch target: Ralphovi/autobook @ main (built on the base that folds
  #203's accepted result)
- Scope (one logical fix) / out of scope: 
  - **In scope:** `v1.md` only:
    - the `applied` and `repaired` table rows;
    - the R4 pre-marking rule and the pause comment;
    - amendments A1 (widened), A2 (pre-mark part), A3 and A7;
    - cases C150–C169, C24–C34 and C14;
    - Open questions 12 (close), 24 and 25, plus the interim question's update.
  - **Out of scope:**
    - any cell outside (R);
    - `unverified` rows and pre-marking them (#205);
    - the writer part's queueing beyond one sentence and a pointer to #129;
    - 0005, 0004 and the checker scripts;
    - code or tests in the target.

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: new-feature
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

Review issue #204’s draft specification for applied-row retries, applied-orphan repair, and regenerated review files that preserve recorded matches and show matching pauses.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief identifies the folded #203 base, limits table ownership to applied and repaired cells, and pins the retry, repair, and withdrawal outcomes (`brief.md:13`, `brief.md:26`). |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, the matching #203 base left all 1,120 owned cells interim and passed only 5 of 12 pins, reproducing the refusal of an orphaned applied match retry (`brief.md:131`, `docs/design/specs/review-file/v1.md:790`). |
| C3 Change | NEEDS-HUMAN | Decide whether to authorize the C138 fixture rewrite and the R5 rule that keeps existing unrelated judgements when marks are suppressed. The brief protects existing cases and authorizes suppressing the printed `u`. The R5 addition also changes what a saved `-` can withdraw (`brief.md:100`, `brief.md:125`, `docs/design/specs/review-file/v1.md:1520`, `docs/design/specs/review-file/v1.md:960`). |
| C4 Verification (red→green) | PASS | The restored patch leaves zero owned cells interim and passes all 12 pins. The local docs and typo sessions passed, and the frozen CI log records all eight sessions succeeding (`docs/design/specs/review-file/v1.md:789`, `gate-logs/C4-ci.log:150`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Qualify question 12’s withdrawal rule. An orphaned ordinary `approved` chosen or rebound match regenerates without `m` and decodes as `keep`, but the table retains its approval and claim. Implementers following the prose could release a claim the table preserves (`docs/design/specs/review-file/v1.md:871`, `docs/design/specs/review-file/v1.md:756`, `docs/design/specs/review-file/v1.md:1600`). |
| T1 Structure | PASS | All 3,360 combinations have exactly one outcome, and every outcome outside the applied or repaired cells is unchanged. The remaining interim cells belong to #205 (`docs/design/specs/review-file/v1.md:750`, `docs/design/specs/review-file/v1.md:785`). |
| T2 Shape | PASS | The documentation-only change leaves dependencies, test collection and the threat model’s tracked surfaces untouched (`gate-logs/C4-testenv-collect.log:10`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | This patch specifies behavior in a draft document. Runtime conformance belongs to the renderer and parser implementations (`docs/design/specs/review-file/v1.md:1058`, `gate-logs/C4-verify.log:10`). |
| T4 Contribution | N/A | The PR description is drafted after Check, and the contribution audit runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm the rejected rounds were checked for this exact file. The path search confirmed merged PR #201, while the brief refers to #203 for the rejected v4–v6 evidence (`brief.md:190`). [Merged PR #201](https://github.com/Ralphovi/autobook/pull/201) |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether an unchanged review may withdraw a match when duplicate candidates prevent pre-marking, and whether a still-current file for an earlier orphan may rebind or reject a later orphan. These choices determine when users lose an approval or release a claim (`docs/design/specs/review-file/v1.md:1419`, `docs/design/specs/review-file/v1.md:1772`). |

### Evidence and limits

- The base and restored file match the patch’s before and after Git blob IDs. Independent checks exited 1 with the patch stashed and 0 after restoration. They expanded the full decision table, checked all brief pins and case references, confirmed 13 valid proposal 0005 section anchors, and found zero remaining #199 or #204 references. The binding harness checker scripts and their output were absent from the review bundle. The local run used independent equivalents for those document checks.
- Local `nox -s docs` passed all six checks in its unittest run and reported 178 relative links with zero broken. The local full `nox -s gate` could not install Ruff, mypy, pytest or hatchling in fresh environments. The frozen run completed the full gate with 2,141 tests passing. The separate pytest red-to-green wrapper reports that the patch ships no runtime test (`gate-logs/C4-ci.log:120`, `gate-logs/C4-ci.log:137`, `gate-logs/C4-verify.log:10`).
- I traced the stale-file scenario by using F8 to rebind Q to Q′ as in C153, then applying C159’s edit of Q′. The table still records a rebind to the unchanged R from F8 if it passes G2, or a rejection if F8 carries `x`. The ordinary rebound case C140 refuses the comparable stale-file rebind (`docs/design/specs/review-file/v1.md:810`, `docs/design/specs/review-file/v1.md:811`, `docs/design/specs/review-file/v1.md:1522`, `docs/design/specs/review-file/v1.md:1541`).
- Prior-art lookup searched merged and closed unmerged PRs by the affected path and confirmed the path in PR #201’s changed files. The closed unmerged path search returned no results. The working snapshot has one synthetic base commit. The brief identifies the rejected patterns, and the exhaustive table scan found no recurrence of their overlapping outcomes. The rejected drafts and sign-offs themselves were unavailable for comparison. [Merged PR #201](https://github.com/Ralphovi/autobook/pull/201)

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — issue #204 (review-file: applied rows, the applied-orphan repair, pre-marking on re-review)

**Evidence re-run (red → green reproduced).** On the pre-fix base (`git show HEAD:…/v1.md`), (R) `check-table-ownership.py --diff` exits 1 (1120 owned cells still interim) and (K) `check-pinned-cells.py` exits 1 (7 of 12 pins fail). On the patched `$PDCA_TARGET`: (T) exits 0 (60 rows, 3360 cells, 0 uncovered or doubled), (R) exits 0 (1120 owned cells changed, 0 problems), (K) exits 0 (12/12), (8) `check-0005-anchors.py` exits 0, and the (P) grep `#199|i199|#204|i204` returns 0. These checkers read the real `v1.md`, not a copy, so they cannot pass by mirroring it. The gate log `gate-logs/C4-ci.log` shows `nox -s gate`, including docs, passing. C4-verify is UNVERIFIABLE, as the brief expects for a docs-only change. The mechanical claims in `check-gates.json` hold. My objections below are about meaning, which the checkers cannot judge.

## Findings

- NEEDS-HUMAN [human] — `docs/design/specs/review-file/v1.md:803`: an `approved`/`repaired` row whose claim on the repair's entry is orphaned, decided `keep`/`omitted`, gives **exit 5 for the whole file**. This hits the rubric's *Failure granularity* class (a per-row problem halts the batch). **Concrete failing case:** after C153, the user edits Q′ into Q″. `review-file` writes a fresh F9 (the row gets offer `orphan` and `held_match` `null`, so nothing is pre-marked). The user marks `a` on unrelated rows and leaves `c9e2d5` at `?`. The whole file is refused, and so is every other current review that lists the row, until the user marks `m` or `x` on it. This conflicts with 0005 §8.2 (`0005-beancount-ledger.md:1483-1484`: "Leaving the row at `?` keeps the orphan, and matching in that account stays paused"). It also departs from the table's own per-row rule for the same orphan-keeping situation, `v1.md:756`: an `approved` `chosen`/`rebound` row that is orphaned gets `no-op` with a report. Brief pin "v5 decision 7, orphaned" requires this outcome, and Q30 (`v1.md:1758`ff) acknowledges it. A human should confirm that whole-file refusal is meant, and that a per-row no-op plus report (as at :756) was considered and rejected.
- NEEDS-HUMAN [human] — `v1.md:810` (and `:795` for `rebound`) against `v1.md:772`: a stale `orphan` review is handled in opposite ways. Row :772 refuses a different `m` under a rebound row that is orphaned again, because "the offer `orphan` does not record which orphaned claim the review showed" (shown by C140, `v1.md:1522`, last step). Rows :810 and :795 *record* the same kind of input. **Concrete case:** after C153, the user edits Q′ into Q″. F8, written before the repair and showing the orphan on Q with lines Q′ and R, is still current. F8 saved with `m` on `c9e2d5.m8a1d6c3f5e20` (R) reaches :810 and records a re-rebind to R, although F8 never showed that Q′ had been edited. No case shows this. C160 (`:1542`) and C169 use fresh reviews only. Q30 mentions the hazard in general terms ("a review of an earlier orphan that is still current can rebind, or reject, such a row too"). The point-7 pin forces the :795 outcome. Still, the reason :772 refuses applies equally to :810, which is not pinned. A human should decide whether :810 should refuse as :772 does, or whether the asymmetry should be shown by a case.
- NEEDS-HUMAN [impl] — C159/C160 (`v1.md:1541-1542`) never show the most common path into :803: a review written *after* the edit of Q′ (F9), saved as written. C159 uses only F8 and C156's review, both written before the edit. C160 goes straight to `m` on Q″. Add "F9 saved as written → exit 5" (or whatever the human settles on above), so that the refusal of an untouched fresh review is visible in *Conformance*.
- NEEDS-HUMAN [impl] — `v1.md:960-963`, R5's new sentence "Where the review record names a line in `held_match` with `chosen` or `rebound` … a `-` ends no coverage" has no case. It also has an effect the text does not state. The rule depends on the review *record*, not on whether the file still carries the `m`. So once the user clears the pre-marked `m` (decoded `keep`, a withdrawal), a `-` still cannot end an existing "unrelated" judgement through that review. **Case to add:** a row with a judgement covering E, then a chosen match recorded; the re-review pre-marks `m` and writes `-` on E. Saved with the `m` cleared, E stays covered. Either add that case or state the behaviour.
- NEEDS-HUMAN [impl] — `v1.md:785`: when the old combined `unverified`, `applied` keep/omitted row was split, the reason text was left unchanged. The row now covers `unverified` only but still says "…and an `applied` row is never booked again". Drop that clause, since the `applied` reasoning now lives at :789.
- NEEDS-HUMAN [human] — C32 (`v1.md:1419`): a re-review saved **unchanged** withdraws a recorded `chosen` match (`pending`, Q released) when R2 merges Q with an identical copy. That breaks the brief's own *Invariant to restore* ("A re-review of a decided row, saved unchanged, never withdraws or changes what was decided"). The brief's (S2) also says "nothing pre-marked where no line stands for that entry alone (R2)". The builder followed (S2), so the brief contradicts itself. A human should choose between this withdrawal and some other outcome, such as a refusal or a no-op with a report like :756.

## Attempted and not refuted

- **The K3 retry cells (`:790`, `:791`) and (a) (`:793`, C150):** an `applied`/`search` row decided `a` under a `held_match` of `null` decodes as `create`, so Same is `no` and the file exits 5. C151 correctly separates the create retry from the confirm. I found no input that reaches `no-op` wrongly.
- **The G3 widening from `null` to "not `search`" (`:855`, C168):** this closes the case where a pre-marked `chosen` review is used for `a` after a confirm. I found no create-over-search that gets past it.
- **Pre-marking legality in stage 1 (`:322-328`, `:141-142`):** `m` is legal only on the `held_match` line. Under `no_chosen_match`, an `m` moved to another line still aborts (C30). An `m` together with `a` or `u` still aborts.
- **The `repaired` definition:** marking every non-`approved` `repaired` cell `unreachable` is consistent with the definition at `:710-713`.
- **The pause comment (`:885-890`, C167):** it is grounded in 0005 §10.3 `:1673-1674`, including the pause for a rebind not yet validated. The parser takes nothing from the comment.
- **Open-question numbering:** the brief's "Open question 24/25" became Q29/Q30. That is justified, because 24–28 already exist on BASE (`v1.md:1692-1732`).
- **Rows `:795` and `:810` against §8.2's "A different candidate under a rebound row aborts the parse" (`0005:1480`):** they override it, but the brief's point-7 pin requires this and Q30 discloses it.
- **`Match` = `none` with Same = `yes` or Orphaned = `yes` (`:789-791`):** these cells are unreachable but given a `no-op` outcome. That is harmless, and I am not filing it.
- **Rubric classes Money, Ledger writes, Boundary, Privacy and Licence:** not touched. All fixtures are visibly synthetic (Zeta Markt, Mustermarkt, `AB-`-free IDs).
<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review: issue_204 (review-file spec: applied rows, the applied-orphan repair, pre-marking on re-review)

**Attacker-reachable inputs this diff touches:** the review file as handed back (threat model, *Where untrusted input enters*, item 5). It is touched only as a **design** change. The patch edits `docs/design/specs/review-file/v1.md` and nothing else: no code, test, fixture or dependency. It changes how `decide` decodes a saved file (stage 1), what it records (the stage 2 table), and what `review-file` writes back (a pre-marked `m` and the pause comment). Memo text reaches the file only as an echoed column. No new path carries it into structure. Rated against the threat model's scale. The findings are design findings, as *Known gaps* prescribes for parts that are not built yet.

## Findings

None at any severity. Each property below was checked against the patched spec (line numbers are from `$PDCA_TARGET`, which already carries the patch):

- **No booking without approval / what is approved is what is written.** The new outcomes are the K3 retry no-ops, the repair rebind or reject, the withdrawal back to `applied`, and the pre-marked `m` re-approval (`docs/design/specs/review-file/v1.md:789-811`, R4 *Pre-marking on a re-review* `:866-878`). Each one either records a match, which writes nothing to the ledger, or states "the ledger stays byte-identical". No new cell turns a non-`a` row into a create. A changed decision on an `applied` row other than §8.2's repair exits 5 (`:793`, `:794`). The (a) pin covers this: an `applied`/`search` row whose file has `held_match` `null` decodes `a` as a create, which exits 5 (C150). So a replayed file can't reinterpret an `a` as a confirm it never showed.
- **A pre-marked `m` is not an abstention bypass.** `review-file` pre-marks `m` only on an `approved` row's own recorded `chosen`/`rebound` match. That is the user's earlier decision, not a classifier tier. It never pre-marks `search` matches or `applied` rows (`:866-876`, question 29 at `:1753`), and never pre-marks where no line stands for the entry alone (R2; C32). Saved unchanged, the `m` still passes G2's live predicate, claim and fingerprint check (C136, C156), so a stale pre-mark can't validate an entry that has since changed. Under `no_chosen_match` and `fx_confirmation` the parser accepts `m` only on the line the **review record** names in `held_match`, never on a line taken from the file (`:325-343`, C30). Writing a forged `m` into a file can't widen this.
- **`fx_confirmation` relaxation (C31).** A `rebound` line whose `fx_offered` is `false` may now carry the pre-marked `m`. That re-states a rebind the user already made under `orphan`, where the full predicate ran again. It creates nothing, and it cannot make a claim in one currency stand in for another's movement, because the match predicate is still per account and currency. No finding.
- **Withdrawing a repair restores `applied` without a read-back** (`:802`, question 30 at `:1758`). This only restores the row's own validated state from before the repair (`human_correction` now keeps the `matched_entry`, `match_source` and `applied_entry`, `:710-713`). Nothing new is reported applied, and an orphaned claim on the repair's entry refuses the file (C159) instead of dropping the claim. This does not reach the High item "reported applied without the read-back". No finding.
- **The claim is never silently dropped.** `x` releases an orphaned claim only under a review that showed the orphan (`:794`, `:796`, `:798`, C152, C162). A withdrawal restores the orphaned claim (C29, C158).
- **Pause comment.** A `#` line that `review-file` writes, and from which "the parser takes nothing" (`:880-886`). It is informational only. A memo stays an echoed column, so it can't add or suppress this line. No finding.
- **Fixtures (7).** The new examples F7/F8 and cases C24–C34 and C150–C169 use visibly synthetic data: `Zeta Markt`, made-up ULIDs and hash prefixes, no IBANs, no real counterparties.
- **Test of the attacker-reachable case.** Docs only, so C4-verify is UNVERIFIABLE, as the brief expects. The spec's own conformance cases do cover the hostile or stale paths, not only the friendly one: C30 (`m` moved off the pre-marked line), C150 (a replay with `held_match` `null`), C152/C162 (`x` without, or after, the orphan), C157/C159 (a different candidate, or an orphaned repair entry).

## Note (informational, no finding; already open for confirmation in the spec)

Question 30 (`:1772-1776`) admits that the offer `orphan` doesn't record *which* orphaned claim a review showed. So an older review that is still current can rebind or reject an `applied` row that has been repaired and then orphaned again (C163/C169). Any effect is confined to staging: G2 checks the rebind live, and the `x` is the user's explicit decision on a row that really is orphaned. The ledger stays byte-identical in every case. The spec already lists this for maintainer confirmation, so it isn't raised again here.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C3 Change — Decide whether to authorize the C138 fixture rewrite and the R5 rule that keeps existing unrelated judgements when marks are suppressed. The brief protects existing cases and authorizes suppressing the printed `u`. The R5 addition also changes what a saved `-` can withdraw (`brief.md:100`, `brief.md:125`, `docs/design/specs/review-file/v1.md:1520`, `docs/design/specs/review-file/v1.md:960`).
- [ ] C5 Causal adequacy — Qualify question 12’s withdrawal rule. An orphaned ordinary `approved` chosen or rebound match regenerates without `m` and decodes as `keep`, but the table retains its approval and claim. Implementers following the prose could release a claim the table preserves (`docs/design/specs/review-file/v1.md:871`, `docs/design/specs/review-file/v1.md:756`, `docs/design/specs/review-file/v1.md:1600`).
- [ ] T5 Judgment — Confirm the rejected rounds were checked for this exact file. The path search confirmed merged PR #201, while the brief refers to #203 for the rejected v4–v6 evidence (`brief.md:190`). [Merged PR #201](https://github.com/Ralphovi/autobook/pull/201)
- [ ] Validation — fitness-to-purpose — Decide whether an unchanged review may withdraw a match when duplicate candidates prevent pre-marking, and whether a still-current file for an earlier orphan may rebind or reject a later orphan. These choices determine when users lose an approval or release a claim (`docs/design/specs/review-file/v1.md:1419`, `docs/design/specs/review-file/v1.md:1772`).
- [ ] `docs/design/specs/review-file/v1.md:803`: an `approved`/`repaired` row whose claim on the repair's entry is orphaned, decided `keep`/`omitted`, gives **exit 5 for the whole file**. This hits the rubric's *Failure granularity* class (a per-row problem halts the batch). **Concrete failing case:** after C153, the user edits Q′ into Q″. `review-file` writes a fresh F9 (the row gets offer `orphan` and `held_match` `null`, so nothing is pre-marked). The user marks `a` on unrelated rows and leaves `c9e2d5` at `?`. The whole file is refused, and so is every other current review that lists the row, until the user marks `m` or `x` on it. This conflicts with 0005 §8.2 (`0005-beancount-ledger.md:1483-1484`: "Leaving the row at `?` keeps the orphan, and matching in that account stays paused"). It also departs from the table's own per-row rule for the same orphan-keeping situation, `v1.md:756`: an `approved` `chosen`/`rebound` row that is orphaned gets `no-op` with a report. Brief pin "v5 decision 7, orphaned" requires this outcome, and Q30 (`v1.md:1758`ff) acknowledges it. A human should confirm that whole-file refusal is meant, and that a per-row no-op plus report (as at :756) was considered and rejected.
- [ ] `v1.md:810` (and `:795` for `rebound`) against `v1.md:772`: a stale `orphan` review is handled in opposite ways. Row :772 refuses a different `m` under a rebound row that is orphaned again, because "the offer `orphan` does not record which orphaned claim the review showed" (shown by C140, `v1.md:1522`, last step). Rows :810 and :795 *record* the same kind of input. **Concrete case:** after C153, the user edits Q′ into Q″. F8, written before the repair and showing the orphan on Q with lines Q′ and R, is still current. F8 saved with `m` on `c9e2d5.m8a1d6c3f5e20` (R) reaches :810 and records a re-rebind to R, although F8 never showed that Q′ had been edited. No case shows this. C160 (`:1542`) and C169 use fresh reviews only. Q30 mentions the hazard in general terms ("a review of an earlier orphan that is still current can rebind, or reject, such a row too"). The point-7 pin forces the :795 outcome. Still, the reason :772 refuses applies equally to :810, which is not pinned. A human should decide whether :810 should refuse as :772 does, or whether the asymmetry should be shown by a case.
- [ ] C159/C160 (`v1.md:1541-1542`) never show the most common path into :803: a review written *after* the edit of Q′ (F9), saved as written. C159 uses only F8 and C156's review, both written before the edit. C160 goes straight to `m` on Q″. Add "F9 saved as written → exit 5" (or whatever the human settles on above), so that the refusal of an untouched fresh review is visible in *Conformance*.
- [ ] `v1.md:960-963`, R5's new sentence "Where the review record names a line in `held_match` with `chosen` or `rebound` … a `-` ends no coverage" has no case. It also has an effect the text does not state. The rule depends on the review *record*, not on whether the file still carries the `m`. So once the user clears the pre-marked `m` (decoded `keep`, a withdrawal), a `-` still cannot end an existing "unrelated" judgement through that review. **Case to add:** a row with a judgement covering E, then a chosen match recorded; the re-review pre-marks `m` and writes `-` on E. Saved with the `m` cleared, E stays covered. Either add that case or state the behaviour.
- [ ] `v1.md:785`: when the old combined `unverified`, `applied` keep/omitted row was split, the reason text was left unchanged. The row now covers `unverified` only but still says "…and an `applied` row is never booked again". Drop that clause, since the `applied` reasoning now lives at :789.
- [ ] C32 (`v1.md:1419`): a re-review saved **unchanged** withdraws a recorded `chosen` match (`pending`, Q released) when R2 merges Q with an identical copy. That breaks the brief's own *Invariant to restore* ("A re-review of a decided row, saved unchanged, never withdraws or changes what was decided"). The brief's (S2) also says "nothing pre-marked where no line stands for that entry alone (R2)". The builder followed (S2), so the brief contradicts itself. A human should choose between this withdrawal and some other outcome, such as a refusal or a no-op with a report like :756.
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/specs/review-file/v1.md)
- [ ] **The prerequisite isn't met, and the target tree doesn't have what the brief builds on.** `dependency-state.json` lists `"203": {"exists": true, "state": "PLANNED"}`. #203 is planned, not accepted. But the brief targets "Ralphovi/autobook @ main (built on the base that folds #203's accepted result)" and says "BASE ... `git show HEAD:…` before your change". On the target as it stands, `docs/design/specs/review-file/v1.md` has no decide table, no `interim` cells, no `held_match` (grep finds 0 hits for each) and no A1/A2/A3/A7 to widen. R4 is still a stub: `v1.md:639` "Specified in the next revision (#199)". If Do starts before #203's accepted tree is the base, the (R) red→green is meaningless: `check-table-ownership.py` has no owned cells to find interim. The brief's `HEAD:` fallback would also take a BASE that lacks #203. Hold this bundle until #203 is ACCEPTED, and make `$PDCA_VERIFY_BASE` (not `HEAD`) mandatory.
- [ ] **I couldn't check the defect against the tracker thread.** My inputs had no `notes.json` and no `sources/`, only `brief.md` and `dependency-state.json`. The problem statement rests on the parent brief `results/issue_199/brief.md` and its v5/v6 sign-offs. Those are in the harness, not in this bundle. The brief makes the parent binding ("Where this brief and the parent differ, this brief wins"). Nobody at this stage can confirm that the #204 issue thread actually asks for the pause comment and the Open question 24/25 additions. A human should confirm the #204 thread before sign-off.
- [ ] **(P) `grep -c "#199\|i199"` = 0 pulls in a deferral the brief doesn't assign.** On the target, `v1.md:1300-1311` (Left open: "The proposed automatic trade match is not in the review record") ends with "Both halves go to the next revision ([#199][i199]), with R4: the record must say which line was the proposed match, and the revision must say what a changed answer means when the file is read again". That question is about re-reading a decided row, which is this child's subject. The brief's In-scope list (Open questions 12, 24, 25 and the interim question) doesn't name it, and neither does #205's. If #203 doesn't re-point it, Do has to change it to reach (P)=0, which is an unplanned decision about `reviews.baselines`. Otherwise (P) fails. Assign it explicitly to #203, #204 or #205. The same check applies to `v1.md:42`, `:360`, `:639`, `:747`, `:810` and `:1196`: confirm that #203 re-points each one.
- [ ] **Three changes are bundled as one.** The brief carries (1) deciding the `applied`/`repaired` cells (K3 and the Point 7 repair), (2) the pre-marking rule that closes Open question 12, with amendments A1, A2, A3 and A7 reaching *Conventions*, R3 `fx_offered`, *Fields* and *Scope*, and (3) Point 6/(f), the pause comment. The pause comment is a separate `review-file` output rule, and the brief itself says it "changes no stage 1 or stage 2 outcome". So (R) can't check it, and a reviewer has to judge it alone. The brief already rates difficulty as high. Point 6 could move to #205 or to its own child, which would shrink what Do has to get right.
- [ ] **The scope list doesn't match the success criterion.** (S2) Point 6 requires that "the parent brief's exit-0 cases on `Aktiva:Bank:Waehrungskonto` each name the row kind that makes the second `m` legal". Those cases are edits to existing cases, presumably #203's or the parent's. But the In-scope case list is only "C150–C169, C24–C34 and C14", and Out-of-scope says "any cell outside (R)". If those cases fall outside that range, Do either breaks the scope or fails the criterion. List their case numbers.
- [ ] **Some criteria can't be checked from this brief.** "(O), (6), (7), (8), (C): as in #203" points to gates defined only in #203's brief, which isn't in this bundle. Under "Left to judgement", every owned cell's outcome is checked by hand against 0005 §8.2 and §18.1. The only mechanical check is (R), and it only proves that the owned cells are no longer `interim` and that other cells didn't change. It doesn't prove they're right. Paste the (O) through (C) definitions in, and add at least one case per K3 branch with an expected exit code (accepted / exit 5), so a reviewer can check cells against cases rather than against prose.
- [ ] **The withdrawal rule may conflict with the current Open question 12.** `v1.md:1190-1193` says that a withdrawn rebind "for a rebound orphan restores the orphaned claim and pauses matching in the account again". The brief's withdrawal rule makes `keep`/`omitted` on an orphaned `approved`/`repaired` row exit 5 instead. That reverses what the spec currently says. The brief records it as "v5 decision 7" plus a new Open question 25, but it doesn't say the closed Open question 12's text is being contradicted. The rewrite of Open question 12 should state the reversal and cite v5 decision 7, so the reviewer doesn't treat it as drift.

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass (stub oracles).
- Unproven / needs manual run: anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: iterated-to-Do
- Iteration delta (if iterating): Auto-iterate (round 1): rebuilding for the implementation-level findings — C5 Causal adequacy — Qualify question 12’s withdrawal rule. An orphaned ordinary `approved` chosen or rebound match regenerates without `m` and decodes as `keep`, but the table retains its approval and claim. Implementers following the prose could release a claim the table preserves (`docs/design/specs/review-file/v1.md:871`, `docs/design/specs/review-file/v1.md:756`, `docs/design/specs/review-file/v1.md:1600`).; C159/C160 (`v1.md:1541-1542`) never show the most common path into :803: a review written *after* the edit of Q′ (F9), saved as written. C159 uses only F8 and C156's review, both written before the edit. C160 goes straight to `m` on Q″. Add "F9 saved as written → exit 5" (or whatever the human settles on above), so that the refusal of an untouched fresh review is visible in *Conformance*.; `v1.md:960-963`, R5's new sentence "Where the review record names a line in `held_match` with `chosen` or `rebound` … a `-` ends no coverage" has no case. It also has an effect the text does not state. The rule depends on the review *record*, not on whether the file still carries the `m`. So once the user clears the pre-marked `m` (decoded `keep`, a withdrawal), a `-` still cannot end an existing "unrelated" judgement through that review. **Case to add:** a row with a judgement covering E, then a chosen match recorded; the re-review pre-marks `m` and writes `-` on E. Saved with the `m` cleared, E stays covered. Either add that case or state the behaviour.; `v1.md:785`: when the old combined `unverified`, `applied` keep/omitted row was split, the reason text was left unchanged. The row now covers `unverified` only but still says "…and an `applied` row is never booked again". Drop that clause, since the `applied` reasoning now lives at :789.. Deferred, not addressed here: 12 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-13

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 7 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
