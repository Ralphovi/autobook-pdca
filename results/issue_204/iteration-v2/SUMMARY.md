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

Review #204’s review-file specification for applied-row retries, orphan repair, approved-match pre-marking, and account pause comments.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Decide whether an unchanged review may withdraw a chosen match when identical entries prevent pre-marking. C32 withdraws the approval and releases the claim, which conflicts with the brief’s unchanged-review invariant (`docs/design/specs/review-file/v1.md:754`, `docs/design/specs/review-file/v1.md:1426`). |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, all 1,120 owned cells were interim and seven of the twelve decision pins failed, including the applied create retry now settled in `docs/design/specs/review-file/v1.md:790`. |
| C3 Change | NEEDS-HUMAN | Confirm prior art by the changed spec’s file path before sign-off. The target exposes one synthetic base commit, and the brief names rejected parent rounds without a check of merged and closed work by path (`docs/design/specs/review-file/v1.md:750`). |
| C4 Verification (red→green) | PASS | Restoring the patch cleared all 1,120 owned interim outcomes, passed all twelve pins, and preserved all 2,240 unowned outcomes. Docs and typos passed locally, and frozen CI passed (`docs/design/specs/review-file/v1.md:789`, `gate-logs/C4-ci.log:125`). |
| C5 Causal adequacy | NEEDS-HUMAN | Decide whether an earlier review may authorize changes to a different orphan. After F8 repairs Q to Q′ and Q′ is edited again, F8 can reject the new orphan or rebind it to R even though it only showed the orphan on Q (`docs/design/specs/review-file/v1.md:810`, `docs/design/specs/review-file/v1.md:811`, `docs/design/specs/review-file/v1.md:1781`). |
| T1 Structure | PASS | All 3,360 table cells resolve exactly once, every cited case ID exists, and all 13 proposal 0005 links resolve to section headings (`docs/design/specs/review-file/v1.md:750`, `docs/design/specs/review-file/v1.md:1834`). |
| T2 Shape | PASS | The patch stays in the design spec, uses synthetic conformance data, and touches no path requiring a threat-model update (`docs/design/specs/review-file/v1.md:1068`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | This is a specification change. The conformance cases describe future CLI behavior and the patch changes no executable path or test environment (`docs/design/specs/review-file/v1.md:1063`, `gate-logs/C4-testenv-collect.log:10`). |
| T4 Contribution | N/A | The PR description is drafted after Check. The contribution gate runs its substantive audit at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Add a GBP row in C167 so a pause comment limited to EUR cannot pass an account-wide case. Also remove the carried-over applied-row rationale from the split unverified cell so #205’s interim rule has a clear basis (`docs/design/specs/review-file/v1.md:1556`, `docs/design/specs/review-file/v1.md:785`, `docs/design/proposals/draft/0005-beancount-ledger.md:1423`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm the whole-file refusal when a fresh review of a repair whose target is now orphaned is saved untouched or omits that row. The rule retains the claim and prevents the same save from recording any other decisions (`docs/design/specs/review-file/v1.md:803`, `docs/design/specs/review-file/v1.md:1549`, `docs/design/specs/review-file/v1.md:1776`). |

## Verification evidence

- The target’s base and working file match the patch’s two blobs. The stashed base had interim outcomes for all `unverified`, `applied`, and `repaired` cells. Independent table expansion covered both states, and a separate scan resolved the proposal 0005 anchors. The named harness checker scripts and their output were absent from the review bundle, so these results come from independent Python checks. `git diff --check` passed, and the patch was restored.
- The local `nox -s gate` run passed docs and spelling. Its fresh environments could not obtain the required Ruff, mypy, pytest, and hatchling packages. The frozen run completed all eight sessions and recorded 2,141 passing tests. The pytest red→green wrapper exited 77 because the documentation patch ships no test. The test-environment wrapper exited successfully on its changed-path check. (`gate-logs/C4-ci.log:94`, `gate-logs/C4-ci.log:126`, `gate-logs/C4-verify.log:10`, `gate-logs/C4-testenv-collect.log:10`).
- The independent comparison found that C14 and C138 are the only existing cases edited. C138 clears the new pre-marked `m` to reach the original stage 2 refusal. The case retains its expected result. The revised question 12 now preserves the claim for an ordinary orphaned chosen or rebound match, C160 covers F9 saved unchanged, and C34 covers keeping an unrelated judgement after clearing the pre-mark. The previous round’s rationale issue remains in the unverified cell (`docs/design/specs/review-file/v1.md:1527`, `docs/design/specs/review-file/v1.md:1609`, `docs/design/specs/review-file/v1.md:1549`, `docs/design/specs/review-file/v1.md:1428`, `docs/design/specs/review-file/v1.md:785`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — issue #204 (review-file: applied rows, the applied-orphan repair, pre-marking)

## The evidence: I re-ran it, and it holds

I ran the brief's binding checkers myself against `target/docs/design/specs/review-file/v1.md`. BASE is that file at `HEAD` (the folded #203 tree).

- **(T)** `check-decision-table.py`: 60 rows, 3360 cells, 0 uncovered, 0 with more than one outcome.
- **(R)** `--diff BASE PATCHED --own Status=applied --own Match=repaired`: 1120 owned cells, all changed, 0 problems.
  - Red side: `--diff BASE BASE` lists more than 1000 "owned cell still interim" problems.
  - Precondition (I) on BASE: 0 problems.
- **(K)** `check-pinned-cells.py`: 12/12 pins pass on the patched tree, and 7/12 fail on BASE. So the red→green is real.
  - The pins run against the production table, not a copy of it.
- **(8)** anchors: 13 fragments, 0 unresolved.
- **(P)** `grep -c "#199\|i199\|#204\|i204"` prints 0. `[i204]` is gone.
- **(6)** `gate-logs/C4-ci.log` shows `nox -s gate` green, including `docs` (0 broken links).
- **C4-verify** is UNVERIFIABLE (exit 77). That is legitimate: the patch is docs only. It is not a refutation.

I could not refute the deterministic evidence.

## Table cells: refutation attempts that failed

I walked every case below through the patched table and each landed on the row the brief requires:

- C14, C150–C163, C169
- the K3 retry and withdrawal cells
- (a)
- point 7's rebind and reject
- v5 decision 7 with the claim orphaned and not orphaned
- the `repaired` unreachable rows

I also tried these scenarios, and found no input that gives a wrong outcome against 0005 §8.2/§10.3/§18.1:

- a stale pre-marked review saved after the row was withdrawn, rejected or re-confirmed in another review (`v1.md:766`, `:767`, `:770`, G3 at `:852-858`);
- `a` after clearing a pre-marked `m` (stage 1 at `v1.md:690`, row `:757`/`:769`);
- C163's retry against an edited Q′ (`v1.md:791`).

## Findings

- NEEDS-HUMAN [impl] — The new rule contradicts the unamended text of E6 and of 0005 §7. `v1.md:1323-1324` (E6) still says "No line of such an account is matched automatically or pre-marked ([§7])". 0005 §7 (`0005-beancount-ledger.md:1252-1253`) says the same: "no line is pre-marked" on a multi-currency source. Yet F7 (`v1.md:1372-1376`, C24) pre-marks `m` on `c9e2d5`, a line of `Aktiva:Bank:Waehrungskonto`, a few lines further down that same example. The Scope row (`v1.md:52`) narrows 0005 §12's "pre-marking" to `a`. Question 12 (`v1.md:1599-1618`) justifies re-writing `m` from §8.2 only, and never addresses §7's multi-currency prohibition. An implementer of #32 who reads §7 can refuse to write C24's `m`. Fix: qualify E6's sentence ("…pre-marked `a`…"), and in question 12 state that §7's "no line is pre-marked" is read as `a` only, so re-writing a recorded `m` is not pre-marking in §7's sense.
- NEEDS-HUMAN [impl] — The pause comment's granularity is ambiguous on a multi-currency source. The new rule (`v1.md:884-890`) puts the comment above "each listed row of that account". E6 says the orphan on Q pauses matching "in `Aktiva:Bank:Waehrungskonto` in EUR" (`v1.md:1354`), i.e. per account and currency. 0005 §8.2 (`:1423`) says "that whole source account". Concrete case: F3 also listing a GBP line of `Waehrungskonto`. Under R4's rule it gets the comment; under E6 its matching is not paused. No case pins this (C164–C167 use EUR rows only). Either state the granularity in the rule and make E6 agree, or add a GBP-row case to C167.
- NEEDS-HUMAN [human] — An R5 amendment falls outside the brief's permitted list. The brief's (C) says R5 is unchanged except by (A). A3 permits only "no `u` under a pre-marked row, and `-` on every other line" (`v1.md:950-952` here). The patch also changes R5's replacement semantics (`v1.md:964-970`): under a review whose `held_match` is `chosen`/`rebound`, a `-` no longer ends coverage, even after the user clears the `m`. The user must then wait for a review that does not pre-mark the row (C34). The change is defensible, because without it pre-marking would silently erase judgements, and it answers iteration 1's finding. But it is a behavioural change to R5 that (A) does not list, and (R)/(K) cannot see it. The human should accept it as an amendment or move it to #205/a follow-up.
- NEEDS-HUMAN [human] — Iteration 1's finding on `v1.md:785` cannot be fixed under the brief's own gate. The carry-forward asked Do to drop "…and an `applied` row is never booked again" from the now `unverified`-only row (still present at `v1.md:785`). I applied exactly that edit to a scratch copy and re-ran (R): **128 problems** ("cell outside this child changed", `unverified` cells). The binding checker compares outcome text, so Do correctly left the clause. This is not a builder defect. Route it to #205, which owns those cells, or let the human waive (R) for a wording-only change.
- Over-covered cells, not a refutation: `v1.md:790-791` give `no-op` to `applied`/`none` with `confirm`/`match` and Same `yes`. By the Same definition (`v1.md:719-722`) those cells are unreachable: a `none` row has no `matched_entry` or `search` match to be "the same". They should read `unreachable — …`. The (T) and (K) checkers accept them as written, and no input reaches them, so this is a conformance nit only.

## Where the reviewer could have rationalized

- "Docs only, so C4-verify UNVERIFIABLE" is warranted. The deterministic proof is (R)/(K), and both reproduce.
- The claim that all carry-forward items were addressed is only partly true. Items 1–3 are addressed: question 12 is qualified (`v1.md:1607-1611`), C160 now has "F9 saved as written → exit 5" (`v1.md:1549`), and C34 was added. Item 4 (`v1.md:785`) is not, and cannot be under (R); see above.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Advisory security review — issue_204 (review-file: applied rows, the applied-orphan repair, pre-marking on a re-review)

**Attacker-reachable inputs this diff touches:** the review file as handed back (threat model, *Where untrusted input enters*, item 5), by design only. The diff changes one spec, `docs/design/specs/review-file/v1.md`, and no code (`pipeline/review_file` is still a stub). Its rules decide how a saved file's marks turn into recorded decisions on `applied` and `repaired` rows, and what `review-file` writes on a re-review. A ledger change made by another writer, such as an editor adding or editing an entry (item 4), reaches those rules through the Orphaned column and R2's identical-entry rule. No OFX parsing, model adapter, paperless, writer or credential path is touched. The `T2-threat-model` gate log reports "no security-relevant path touched", which agrees with this.

## What I checked (no finding)

- **The file cannot forge or move a pre-mark.** The new legality of `m` under `no_chosen_match` and `fx_confirmation` depends on `held_match` with `chosen` or `rebound`. That value comes from the review record and never from the file (`v1.md:134-137`, `v1.md:325-341`, R3 *Fields* `held_match` row). Memo text echoed in the file cannot widen where `m` is legal. Moving the `m` to another line still aborts (C30, `v1.md:1424`).
- **The pause comment cannot carry decisions** (`v1.md:884-890`). It is a `#` line the parser takes nothing from. It follows the existing no-create, count and destination comment rules (`v1.md:192-197`, `:408-409`), and its fixed example text echoes no memo. Stage 1 and stage 2 outcomes are unchanged (`v1.md:744-746`).
- **An `applied` row cannot be booked again or lose its decision through a re-review.** Every `applied` cell is a `no-op`, exit 5, or the orphan repair under a review whose offer is `orphan`. The repair writes nothing to the ledger; `reject` leaves it byte-identical. No `applied` cell produces a create (`v1.md:789-800`). G3 is tightened from "`held_match` `null`" to "not `search`" (C168), so it refuses in more cases, not fewer.
- **Withdrawing a repair restores `applied` without a fresh read-back** (`v1.md:802`). The row goes back to the state apply had already validated, with the orphaned claim restored, and nothing is written. When the repair's own claim is orphaned, the file is refused instead (`v1.md:803`). This is v5 decision 7, which the brief settles. It is not the High-rated "reported applied without the read-back".
- **Fixtures are synthetic.** They use German placeholder accounts, `ZETA MARKT` and placeholder IDs, and contain no IBANs, credentials or real counterparties. Criterion (7) holds.
- **Money:** no amounts are introduced except fixture strings (`-18,50 EUR`, `15,80 GBP @@ 18,50 EUR`, C31), and no float path is involved.

## Findings

- NEEDS-HUMAN [human] — Low (no ledger change; a decision is lost without any visible sign). `v1.md:1426` (C32) and `v1.md:1606-1608` (question 12). **Input:** another ledger writer (threat model item 4). For example, the user's editor or Fava saves an identical copy of an entry the user already chose as a match. **What goes wrong:** R2 then shows the entry and its copy on one line, so `review-file` writes no `m` and `held_match` `null`. The user saves the re-review **unchanged**, and the row's approved chosen match is silently withdrawn: `pending`, match cleared, claim released. The brief's invariant to restore says that "a re-review of a decided row, saved unchanged, never withdraws or changes what was decided". The file gives no sign that saving it as written drops a recorded decision. Unlike the pause, no comment marks the row. Nothing reaches the ledger: the duplicated entry makes the next search ambiguous, so the row is queued (`?`), not pre-marked `a`. That keeps this Low. **Shows it:** C32 as written. E6, F1 saved with `m` on `c9e2d5.m2c8f4a6e1b97` and recorded; add a byte-identical copy of Q to the ledger; write a review; save it unchanged. Result: `c9e2d5` is `pending` with Q released. The behaviour is disclosed and follows the brief's point 5 rule ("nothing pre-marked where no line stands for that entry alone (R2)"). The human should decide whether that is acceptable, or whether `review-file` should add a `#` comment above such a row (as it does for the pause) or refuse the unchanged save, as question 28 does for orphans. Changing this moves a settled rule, so it is not an `[impl]` fix.

No finding at High or Critical. The diff is design text with no code: nothing in it lets a file, a memo or a ledger edit cause a booking, a double booking, a non-transaction write, or data leaving the machine.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Decide whether an unchanged review may withdraw a chosen match when identical entries prevent pre-marking. C32 withdraws the approval and releases the claim, which conflicts with the brief’s unchanged-review invariant (`docs/design/specs/review-file/v1.md:754`, `docs/design/specs/review-file/v1.md:1426`).
- [ ] C3 Change — Confirm prior art by the changed spec’s file path before sign-off. The target exposes one synthetic base commit, and the brief names rejected parent rounds without a check of merged and closed work by path (`docs/design/specs/review-file/v1.md:750`).
- [ ] C5 Causal adequacy — Decide whether an earlier review may authorize changes to a different orphan. After F8 repairs Q to Q′ and Q′ is edited again, F8 can reject the new orphan or rebind it to R even though it only showed the orphan on Q (`docs/design/specs/review-file/v1.md:810`, `docs/design/specs/review-file/v1.md:811`, `docs/design/specs/review-file/v1.md:1781`).
- [ ] T5 Judgment — Add a GBP row in C167 so a pause comment limited to EUR cannot pass an account-wide case. Also remove the carried-over applied-row rationale from the split unverified cell so #205’s interim rule has a clear basis (`docs/design/specs/review-file/v1.md:1556`, `docs/design/specs/review-file/v1.md:785`, `docs/design/proposals/draft/0005-beancount-ledger.md:1423`).
- [ ] Validation — fitness-to-purpose — Confirm the whole-file refusal when a fresh review of a repair whose target is now orphaned is saved untouched or omits that row. The rule retains the claim and prevents the same save from recording any other decisions (`docs/design/specs/review-file/v1.md:803`, `docs/design/specs/review-file/v1.md:1549`, `docs/design/specs/review-file/v1.md:1776`).
- [ ] The new rule contradicts the unamended text of E6 and of 0005 §7. `v1.md:1323-1324` (E6) still says "No line of such an account is matched automatically or pre-marked ([§7])". 0005 §7 (`0005-beancount-ledger.md:1252-1253`) says the same: "no line is pre-marked" on a multi-currency source. Yet F7 (`v1.md:1372-1376`, C24) pre-marks `m` on `c9e2d5`, a line of `Aktiva:Bank:Waehrungskonto`, a few lines further down that same example. The Scope row (`v1.md:52`) narrows 0005 §12's "pre-marking" to `a`. Question 12 (`v1.md:1599-1618`) justifies re-writing `m` from §8.2 only, and never addresses §7's multi-currency prohibition. An implementer of #32 who reads §7 can refuse to write C24's `m`. Fix: qualify E6's sentence ("…pre-marked `a`…"), and in question 12 state that §7's "no line is pre-marked" is read as `a` only, so re-writing a recorded `m` is not pre-marking in §7's sense.
- [ ] The pause comment's granularity is ambiguous on a multi-currency source. The new rule (`v1.md:884-890`) puts the comment above "each listed row of that account". E6 says the orphan on Q pauses matching "in `Aktiva:Bank:Waehrungskonto` in EUR" (`v1.md:1354`), i.e. per account and currency. 0005 §8.2 (`:1423`) says "that whole source account". Concrete case: F3 also listing a GBP line of `Waehrungskonto`. Under R4's rule it gets the comment; under E6 its matching is not paused. No case pins this (C164–C167 use EUR rows only). Either state the granularity in the rule and make E6 agree, or add a GBP-row case to C167.
- [ ] An R5 amendment falls outside the brief's permitted list. The brief's (C) says R5 is unchanged except by (A). A3 permits only "no `u` under a pre-marked row, and `-` on every other line" (`v1.md:950-952` here). The patch also changes R5's replacement semantics (`v1.md:964-970`): under a review whose `held_match` is `chosen`/`rebound`, a `-` no longer ends coverage, even after the user clears the `m`. The user must then wait for a review that does not pre-mark the row (C34). The change is defensible, because without it pre-marking would silently erase judgements, and it answers iteration 1's finding. But it is a behavioural change to R5 that (A) does not list, and (R)/(K) cannot see it. The human should accept it as an amendment or move it to #205/a follow-up.
- [ ] Iteration 1's finding on `v1.md:785` cannot be fixed under the brief's own gate. The carry-forward asked Do to drop "…and an `applied` row is never booked again" from the now `unverified`-only row (still present at `v1.md:785`). I applied exactly that edit to a scratch copy and re-ran (R): **128 problems** ("cell outside this child changed", `unverified` cells). The binding checker compares outcome text, so Do correctly left the clause. This is not a builder defect. Route it to #205, which owns those cells, or let the human waive (R) for a wording-only change.
- [ ] Low (no ledger change; a decision is lost without any visible sign). `v1.md:1426` (C32) and `v1.md:1606-1608` (question 12). **Input:** another ledger writer (threat model item 4). For example, the user's editor or Fava saves an identical copy of an entry the user already chose as a match. **What goes wrong:** R2 then shows the entry and its copy on one line, so `review-file` writes no `m` and `held_match` `null`. The user saves the re-review **unchanged**, and the row's approved chosen match is silently withdrawn: `pending`, match cleared, claim released. The brief's invariant to restore says that "a re-review of a decided row, saved unchanged, never withdraws or changes what was decided". The file gives no sign that saving it as written drops a recorded decision. Unlike the pause, no comment marks the row. Nothing reaches the ledger: the duplicated entry makes the next search ambiguous, so the row is queued (`?`), not pre-marked `a`. That keeps this Low. **Shows it:** C32 as written. E6, F1 saved with `m` on `c9e2d5.m2c8f4a6e1b97` and recorded; add a byte-identical copy of Q to the ledger; write a review; save it unchanged. Result: `c9e2d5` is `pending` with Q released. The behaviour is disclosed and follows the brief's point 5 rule ("nothing pre-marked where no line stands for that entry alone (R2)"). The human should decide whether that is acceptable, or whether `review-file` should add a `#` comment above such a row (as it does for the pause) or refuse the unchanged save, as question 28 does for orphans. Changing this moves a settled rule, so it is not an `[impl]` fix.
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/specs/review-file/v1.md)
- [ ] **The prerequisite isn't met, and the target tree doesn't have what the brief builds on.** `dependency-state.json` lists `"203": {"exists": true, "state": "PLANNED"}`. #203 is planned, not accepted. But the brief targets "Ralphovi/autobook @ main (built on the base that folds #203's accepted result)" and says "BASE ... `git show HEAD:…` before your change". On the target as it stands, `docs/design/specs/review-file/v1.md` has no decide table, no `interim` cells, no `held_match` (grep finds 0 hits for each) and no A1/A2/A3/A7 to widen. R4 is still a stub: `v1.md:639` "Specified in the next revision (#199)". If Do starts before #203's accepted tree is the base, the (R) red→green is meaningless: `check-table-ownership.py` has no owned cells to find interim. The brief's `HEAD:` fallback would also take a BASE that lacks #203. Hold this bundle until #203 is ACCEPTED, and make `$PDCA_VERIFY_BASE` (not `HEAD`) mandatory.
- [ ] **I couldn't check the defect against the tracker thread.** My inputs had no `notes.json` and no `sources/`, only `brief.md` and `dependency-state.json`. The problem statement rests on the parent brief `results/issue_199/brief.md` and its v5/v6 sign-offs. Those are in the harness, not in this bundle. The brief makes the parent binding ("Where this brief and the parent differ, this brief wins"). Nobody at this stage can confirm that the #204 issue thread actually asks for the pause comment and the Open question 24/25 additions. A human should confirm the #204 thread before sign-off.
- [ ] **(P) `grep -c "#199\|i199"` = 0 pulls in a deferral the brief doesn't assign.** On the target, `v1.md:1300-1311` (Left open: "The proposed automatic trade match is not in the review record") ends with "Both halves go to the next revision ([#199][i199]), with R4: the record must say which line was the proposed match, and the revision must say what a changed answer means when the file is read again". That question is about re-reading a decided row, which is this child's subject. The brief's In-scope list (Open questions 12, 24, 25 and the interim question) doesn't name it, and neither does #205's. If #203 doesn't re-point it, Do has to change it to reach (P)=0, which is an unplanned decision about `reviews.baselines`. Otherwise (P) fails. Assign it explicitly to #203, #204 or #205. The same check applies to `v1.md:42`, `:360`, `:639`, `:747`, `:810` and `:1196`: confirm that #203 re-points each one.
- [ ] **Three changes are bundled as one.** The brief carries (1) deciding the `applied`/`repaired` cells (K3 and the Point 7 repair), (2) the pre-marking rule that closes Open question 12, with amendments A1, A2, A3 and A7 reaching *Conventions*, R3 `fx_offered`, *Fields* and *Scope*, and (3) Point 6/(f), the pause comment. The pause comment is a separate `review-file` output rule, and the brief itself says it "changes no stage 1 or stage 2 outcome". So (R) can't check it, and a reviewer has to judge it alone. The brief already rates difficulty as high. Point 6 could move to #205 or to its own child, which would shrink what Do has to get right.
- [ ] **The scope list doesn't match the success criterion.** (S2) Point 6 requires that "the parent brief's exit-0 cases on `Aktiva:Bank:Waehrungskonto` each name the row kind that makes the second `m` legal". Those cases are edits to existing cases, presumably #203's or the parent's. But the In-scope case list is only "C150–C169, C24–C34 and C14", and Out-of-scope says "any cell outside (R)". If those cases fall outside that range, Do either breaks the scope or fails the criterion. List their case numbers.
- [ ] **Some criteria can't be checked from this brief.** "(O), (6), (7), (8), (C): as in #203" points to gates defined only in #203's brief, which isn't in this bundle. Under "Left to judgement", every owned cell's outcome is checked by hand against 0005 §8.2 and §18.1. The only mechanical check is (R), and it only proves that the owned cells are no longer `interim` and that other cells didn't change. It doesn't prove they're right. Paste the (O) through (C) definitions in, and add at least one case per K3 branch with an expected exit code (accepted / exit 5), so a reviewer can check cells against cases rather than against prose.
- [ ] **The withdrawal rule may conflict with the current Open question 12.** `v1.md:1190-1193` says that a withdrawn rebind "for a rebound orphan restores the orphaned claim and pauses matching in the account again". The brief's withdrawal rule makes `keep`/`omitted` on an orphaned `approved`/`repaired` row exit 5 instead. That reverses what the spec currently says. The brief records it as "v5 decision 7" plus a new Open question 25, but it doesn't say the closed Open question 12's text is being contradicted. The rewrite of Open question 12 should state the reversal and cite v5 decision 7, so the reviewer doesn't treat it as drift.
- [ ] C3 Change — Decide whether to authorize the C138 fixture rewrite and the R5 rule that keeps existing unrelated judgements when marks are suppressed. The brief protects existing cases and authorizes suppressing the printed `u`. The R5 addition also changes what a saved `-` can withdraw (`brief.md:100`, `brief.md:125`, `docs/design/specs/review-file/v1.md:1520`, `docs/design/specs/review-file/v1.md:960`).
- [ ] T5 Judgment — Confirm the rejected rounds were checked for this exact file. The path search confirmed merged PR #201, while the brief refers to #203 for the rejected v4–v6 evidence (`brief.md:190`). [Merged PR #201](https://github.com/Ralphovi/autobook/pull/201)
- [ ] `docs/design/specs/review-file/v1.md:803`: an `approved`/`repaired` row whose claim on the repair's entry is orphaned, decided `keep`/`omitted`, gives **exit 5 for the whole file**. This hits the rubric's *Failure granularity* class (a per-row problem halts the batch). **Concrete failing case:** after C153, the user edits Q′ into Q″. `review-file` writes a fresh F9 (the row gets offer `orphan` and `held_match` `null`, so nothing is pre-marked). The user marks `a` on unrelated rows and leaves `c9e2d5` at `?`. The whole file is refused, and so is every other current review that lists the row, until the user marks `m` or `x` on it. This conflicts with 0005 §8.2 (`0005-beancount-ledger.md:1483-1484`: "Leaving the row at `?` keeps the orphan, and matching in that account stays paused"). It also departs from the table's own per-row rule for the same orphan-keeping situation, `v1.md:756`: an `approved` `chosen`/`rebound` row that is orphaned gets `no-op` with a report. Brief pin "v5 decision 7, orphaned" requires this outcome, and Q30 (`v1.md:1758`ff) acknowledges it. A human should confirm that whole-file refusal is meant, and that a per-row no-op plus report (as at :756) was considered and rejected.
- [ ] `v1.md:810` (and `:795` for `rebound`) against `v1.md:772`: a stale `orphan` review is handled in opposite ways. Row :772 refuses a different `m` under a rebound row that is orphaned again, because "the offer `orphan` does not record which orphaned claim the review showed" (shown by C140, `v1.md:1522`, last step). Rows :810 and :795 *record* the same kind of input. **Concrete case:** after C153, the user edits Q′ into Q″. F8, written before the repair and showing the orphan on Q with lines Q′ and R, is still current. F8 saved with `m` on `c9e2d5.m8a1d6c3f5e20` (R) reaches :810 and records a re-rebind to R, although F8 never showed that Q′ had been edited. No case shows this. C160 (`:1542`) and C169 use fresh reviews only. Q30 mentions the hazard in general terms ("a review of an earlier orphan that is still current can rebind, or reject, such a row too"). The point-7 pin forces the :795 outcome. Still, the reason :772 refuses applies equally to :810, which is not pinned. A human should decide whether :810 should refuse as :772 does, or whether the asymmetry should be shown by a case.
- [ ] C32 (`v1.md:1419`): a re-review saved **unchanged** withdraws a recorded `chosen` match (`pending`, Q released) when R2 merges Q with an identical copy. That breaks the brief's own *Invariant to restore* ("A re-review of a decided row, saved unchanged, never withdraws or changes what was decided"). The brief's (S2) also says "nothing pre-marked where no line stands for that entry alone (R2)". The builder followed (S2), so the brief contradicts itself. A human should choose between this withdrawal and some other outcome, such as a refusal or a no-op with a report like :756.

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
- Iteration delta (if iterating): Auto-iterate (round 2): rebuilding for the implementation-level findings — T5 Judgment — Add a GBP row in C167 so a pause comment limited to EUR cannot pass an account-wide case. Also remove the carried-over applied-row rationale from the split unverified cell so #205’s interim rule has a clear basis (`docs/design/specs/review-file/v1.md:1556`, `docs/design/specs/review-file/v1.md:785`, `docs/design/proposals/draft/0005-beancount-ledger.md:1423`).; The new rule contradicts the unamended text of E6 and of 0005 §7. `v1.md:1323-1324` (E6) still says "No line of such an account is matched automatically or pre-marked ([§7])". 0005 §7 (`0005-beancount-ledger.md:1252-1253`) says the same: "no line is pre-marked" on a multi-currency source. Yet F7 (`v1.md:1372-1376`, C24) pre-marks `m` on `c9e2d5`, a line of `Aktiva:Bank:Waehrungskonto`, a few lines further down that same example. The Scope row (`v1.md:52`) narrows 0005 §12's "pre-marking" to `a`. Question 12 (`v1.md:1599-1618`) justifies re-writing `m` from §8.2 only, and never addresses §7's multi-currency prohibition. An implementer of #32 who reads §7 can refuse to write C24's `m`. Fix: qualify E6's sentence ("…pre-marked `a`…"), and in question 12 state that §7's "no line is pre-marked" is read as `a` only, so re-writing a recorded `m` is not pre-marking in §7's sense.; The pause comment's granularity is ambiguous on a multi-currency source. The new rule (`v1.md:884-890`) puts the comment above "each listed row of that account". E6 says the orphan on Q pauses matching "in `Aktiva:Bank:Waehrungskonto` in EUR" (`v1.md:1354`), i.e. per account and currency. 0005 §8.2 (`:1423`) says "that whole source account". Concrete case: F3 also listing a GBP line of `Waehrungskonto`. Under R4's rule it gets the comment; under E6 its matching is not paused. No case pins this (C164–C167 use EUR rows only). Either state the granularity in the rule and make E6 agree, or add a GBP-row case to C167.. Deferred, not addressed here: 13 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-13

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 7 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
