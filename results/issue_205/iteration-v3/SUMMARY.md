# Result — issue 205 / review-file-unverified-rows-and-s2-groups

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: After #203 and #204, every `unverified` cell of the decide table is
  interim. R6's `unverified` part is still a deferral (`v1.md:747` on `main`), and so are
  E4 and the S2 group rejection (`:810`). #32 and #194 cannot tell what `a`, `m`, `s` or
  `x` does to an `unverified` row or its S2 group.
  - **Goal:** decide every `unverified` cell (every decision on one is staging-only), the
    group-aware rejection, E4, and pre-marking with a fresh reapproval for `unverified`
    rows.
- Success criterion: In the patched tree (#204's accepted tree plus this patch):
  - **(T)** The #203 command for `check-decision-table.py` exits 0.
  - **(R) Ownership.**
    `python3 -I results/issue_199/check-table-ownership.py --diff BASE <target>/docs/design/specs/review-file/v1.md --own Status=unverified`
    exits 0. After this, `grep -c interim` on the table rows prints 0.
    - `BASE` is `v1.md` at `$PDCA_VERIFY_BASE`, the folded tree that carries #203's and
      #204's accepted patches. There is no fallback to `HEAD` or `main`: `main` has no
      decide table.
    - **Precondition, checked before any edit:** `$PDCA_VERIFY_BASE` is set, and on BASE
      `check-table-ownership.py --interim BASE --own Status=unverified` exits 0 (only the
      `unverified` cells are still interim, so #203 and #204 are both folded in). If
      either fails, Do stops, writes that in `build-notes.md`, and produces no patch.
  - **(K) Pinned cells.** From the harness root,
    `python3 -I results/issue_203/check-pinned-cells.py --pins-from results/issue_205/brief.md <target>/docs/design/specs/review-file/v1.md`
    exits 0. The script is #203's. It checks that every cell a pin names is covered by a
    row whose Outcome starts with the pinned kind; an axis a pin leaves out means every
    value. The pins are:
    - (e) `reject`: `pin: Status=unverified; Match=none,search,chosen,rebound; Edited=yes; Decision=reject => record`
    - (e) everything else: `pin: Status=unverified; Match=none,search,chosen,rebound; Offer=other; Edited=yes; Decision=create,confirm,match,skip,keep => exit 5`
    - K4 `skip`/`keep`/`omitted`: `pin: Status=unverified; Match=none,search,chosen,rebound; Offer=other; Edited=no; Decision=skip,keep,omitted => no-op`
    - K4 `reject` (G1's step-3 outcome): `pin: Status=unverified; Match=none,search,chosen,rebound; Edited=no; Decision=reject => record`
    - K4 orphaned under `Offer = other`: `pin: Status=unverified; Match=search,chosen,rebound; Orphaned=yes; Offer=other; Decision=confirm,match; Edited=no => exit 5`
    - K4 a different entry: `pin: Status=unverified; Match=search,chosen,rebound; Orphaned=no; Offer=other; Decision=confirm,match; Same=no; Edited=no => exit 5`
    - K4 reapproval (match): `pin: Status=unverified; Match=search,chosen,rebound; Orphaned=no; Offer=other; Decision=confirm,match; Same=yes; Edited=no => record`
    - K4 a create with `m`: `pin: Status=unverified; Match=none; Orphaned=no; Offer=other; Decision=match; Same=no; Edited=no => exit 5`
    - K4 reapproval (create): `pin: Status=unverified; Match=none; Orphaned=no; Offer=other; Decision=create; Same=yes; Edited=no => record`
    - Dry-run on 2026-12-13 against the rejected v6 table: all nine pass. They guard the
      settled K4/(e) cells against regression, and do not judge the rest.
  - **(S3) Settled cells and rules owned here**, each with a case. They follow the parent
    brief's *Settled decisions* as amended by the v5/v6 sign-offs.
    - **K4 in full:**
      - a reapproval with `Same = yes` on a row that is not orphaned (it stays
        `unverified`);
      - orphaned under `Offer = other`: `confirm`/`match` → exit 5;
      - `reject` → G1;
      - `skip` → `no-op`;
      - `keep`/`omitted` → `no-op`, the match kept (§10.3), with Open question 26;
      - a create with `m` → exit 5. The source is §18.1 (`0005:3097-3098`): "A row is
        never both matched and created: an `m` on an `unverified` create waits until its
        write is verifiably gone". `decide` cannot hold a decision while it waits, so the
        file is refused. **Contested reading (plan review), for the human at sign-off:**
        §10.3 (`0005:1648-1659`) says in general that any decision on an `unverified` row,
        `m` included, is recorded staging-only and the row stays `unverified` until
        `resolve` passes. That reading would record the `m` and let it wait. This brief
        keeps exit 5 because §18.1's sentence is specific to a create while §10.3's is
        general. Recording the `m` would set `matched_entry` on a row whose own entry is
        written, which makes it "both matched and created" in staging. No record member
        holds a deferred `m`, and (S3) adds none. R4 states this reading, cites §10.3 and
        §18.1 by anchor, and opens an Open question naming the alternative. The pin stays
        binding. If the human prefers the "record and wait" reading, the answer is
        `iterate-plan`, not a Do edit. The check that a write is gone is the undo of a created row
        (§10.4, `0005:2237-2240`), and a row that passes it "returns to `pending`". The
        user waits for that, and the `m` is then decided on a `pending` row (parent K4).
        R4 states this reading and cites both lines;
      - `match`/`confirm` with `Same = no` on a row holding a match → exit 5;
      - the orphan rebind mirrors #204's repair record but keeps the row `unverified`.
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
      - extend #204's pre-mark only to rows **not re-proposed** since their last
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
    - `grep -ciE '#199|i199|#204|i204|#205|i205|next revision|later revision|interim' docs/design/specs/review-file/v1.md`
      prints `0`. On `main` it prints 8: seven deferrals (`v1.md:42, 360, 639, 747, 810,
      1196, 1308`) and the `[i199]` link definition (`:1333`). `interim` occurs nowhere on
      `main`.
    - The deferrals to this issue, as they stand on #203's folded base
      (`pdca-integration/main-r746277a58d04`, checked 2026-12-13), are: `:41-42` (R6's
      `unverified` half), `:726` (*Table format*'s "interim" note), `:955-956` (R6's
      `unverified` paragraph), `:1019-1021` (E4 and R6's cases), `:1696-1697` (the
      interim Open question) and the `[i205]` definition (`:1732`). #204 shifts these
      lines and removes their #204 halves, so Do finds them on BASE by their text and
      lists their BASE lines in `build-notes.md`. The R4 items (`main` `:357-360`,
      `:639`, `:1196`, `:1300-1311`) were settled by #203 and #204, so none reaches this
      child. If BASE has any other
      deferral to #205, Do stops and reports it in `build-notes.md` instead of settling
      unscoped R4 work.
    - The `[i205]` link definition goes once nothing cites it.
  - **(O)** No sentence this patch adds or amends states an outcome the table covers. The
    table agrees with every unamended #198, #203 or #204 rule and cites it **by rule ID**
    (R4, K1–K4, G1–G3, L1–L3, A-numbers), never by issue number, so (O) and (P) cannot
    conflict. The only
    overrides allowed are the file-level rules of precedence step 4 (G1 is one).
  - **(6)** `nox -s gate` passes, including `nox -s docs`. Links stay links.
  - **(7)** Every fixture is visibly synthetic.
  - **(8)**
    `python3 -I results/issue_198/check-0005-anchors.py <target>/docs/design/specs/review-file/v1.md <target>/docs/design/proposals/draft/0005-beancount-ledger.md`
    exits 0. 0005 is cited by section anchor only.
  - **(5)** No R6 text restates the row format, statuses in general, the header or the
    stale-review refusal. R6-`unverified` is at most one introductory paragraph that points
    to the rows.
  - **(C)** R1, R2, R3, R5, R6-FX/no-create, *Conventions*, every case on BASE except
    C13, the table rows outside (R) and the file-level rules G2/G3 are unchanged, with
    two named exceptions: (A), and the R4/R5 prose that (S3)'s pre-mark item needs:
    - R4's pre-marking rule (#204's text) gains the `unverified` extension, its `#`
      comment, the not-re-proposed condition, and the sentence that keeps the held line
      in `held_match` without a pre-mark (C145's reachability);
    - R4's statement of G1 says G1 is the step-4 override;
    - R5 gains one sentence on what the renderer writes on that held, unmarked line.
    (R) checks the table rows mechanically. The prose exceptions are a reviewer check:
    `build-notes.md` lists each R4/R5 sentence changed, with its BASE line, and nothing
    else in R4/R5 changes.
- Repo + branch target: Ralphovi/autobook @ main (built on the base that folds
  #203's and #204's accepted results)
- Scope (one logical fix) / out of scope: 
  - **In scope:** `v1.md` only:
    - the `unverified` table rows;
    - G1 in the file-level rules;
    - R6's `unverified` paragraph;
    - E4;
    - the `unverified` pre-mark extension, its comment and C145's reachability, which
      includes the R4 and R5 prose sentences listed under (C);
    - A6's pointer;
    - cases C170–C199 and C210 onwards, C44–C48 and C13. C200–C209 are reserved for
      #204 (its re-plan v4, 2026-12-13);
    - the `unverified` `keep`/`omitted` row's carried-over clause "and an `applied`
      row is never booked again" (`:775` on #203's folded base; found on BASE by its text). It was written for the
      old combined `unverified`, `applied` row. Drop it when the `unverified` cells are
      rewritten (routed here by #204's v3 sign-off, decision 5);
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

Review issue #205’s documentation patch for staging-only `unverified` decisions, atomic S2 group rejection, and fresh reapproval after a revision change.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines the folded base, the owned cells, and falsifiable outcomes for downstream parser work. The affected-path prior-art search found the merged draft and its closed design issue (`brief.md:12`, `brief.md:219`). |
| C2 Reproduction (red pre-fix) | PASS | Stashing the patch exposed the intended documentation gap. Four interim decision rows remained, and only four of nine brief pins passed (`patch.diff:53`). |
| C3 Change | NEEDS-HUMAN | Decide whether to widen the brief to allow the G2 status change and R5’s change to when judgement coverage can end. The brief freezes G2 and authorizes a renderer change in R5 (`brief.md:127`, `docs/design/specs/review-file/v1.md:958`, `docs/design/specs/review-file/v1.md:1190`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Confirm the binding table, ownership, pins, and anchor checker results at sign-off. The scripts and their output were absent from the review bundle. Independent verification found nine of nine pins passing and zero interim cells, and frozen CI passed (`brief.md:13`, `brief.md:122`, `gate-logs/C4-ci.log:150`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Make the judgement rule consistent when identical candidates share the recorded match’s line. Question 33 promises protection until `resolve`. C191 uses `held_match` `null`, which bypasses R5’s protection (`docs/design/specs/review-file/v1.md:1203`, `docs/design/specs/review-file/v1.md:1932`, `docs/design/specs/review-file/v1.md:2253`). |
| T1 Structure | PASS | The expanded decision table gives each owned combination one outcome, preserves every non-owned cell and its case references, and resolves every case ID referenced by an owned row (`docs/design/specs/review-file/v1.md:799`, `docs/design/specs/review-file/v1.md:840`). |
| T2 Shape | PASS | The threat-model touch scan reports zero security-relevant paths. The diff changes only the review specification and its synthetic examples (`gate-logs/T2-threat-model.log:10`, `docs/design/specs/review-file/v1.md:149`). |
| T3 Runtime | N/A | This is a specification change. The target review-file entry point is still a stub, and the collection gate reports that no test, dependency, or test-environment input changed (`src/autobook/pipeline/review_file.py:16`, `gate-logs/C4-testenv-collect.log:10`). |
| T4 Contribution | N/A | The Check contribution audit is deferred because the PR description is drafted later. The substantive audit runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Give C194 a reachable S2 recovery setup. It makes the identified fee cash row and the units row unverified from the same booking batch, although the units booking requires its identified cash side to be validated first (`docs/design/specs/review-file/v1.md:1935`, `docs/design/proposals/draft/0005-beancount-ledger.md:3424`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm exit 5 for `m` on an `unverified` create, or choose `iterate-plan` for a staged decision that waits. This determines what #32 and #194 promise the user while the original entry is still present (`docs/design/specs/review-file/v1.md:853`, `docs/design/specs/review-file/v1.md:2258`, `docs/design/proposals/draft/0005-beancount-ledger.md:1658`, `docs/design/proposals/draft/0005-beancount-ledger.md:3097`). |

### Verification evidence

- I stashed the patch in the disposable target, checked the base, popped the stash, and verified that the restored diff matched the supplied patch. The independent Python check expanded the seven table axes, compared non-owned outcomes and case references, checked the nine pins from the brief, and counted the forbidden text. The base had 448 interim combinations under that expansion and 16 lines matching the forbidden-text check. The patched table had zero interim combinations, zero matches for the forbidden text, and zero missing or overlapping owned combinations. All 14 reference definitions targeting proposal 0005 used section anchors. These results use the independent checker’s counting rules. The brief’s named ownership checker reports a different baseline count (`brief.md:139`, `docs/design/specs/review-file/v1.md:840`, `docs/design/specs/review-file/v1.md:2325`).
- Locally, `nox -s docs typos` passed, with 179 relative links checked and zero broken. The full local `nox -s gate` could not install dependencies including `ruff`, `mypy`, `pytest`, and `hatchling`. The frozen CI run completed all eight sessions and reported 2,141 tests passed, one skipped, and 15 deselected. The separate red→green pytest wrapper reports exit 77 because the patch ships no test. Those logs establish the CI result and the pytest applicability decision. They contain no runs of the four binding documentation checkers (`gate-logs/C4-ci.log:118`, `gate-logs/C4-ci.log:136`, `gate-logs/C4-verify.log:7`).
- The prior-art search used the full affected path in merged PRs, closed unmerged PRs, and closed issues. PR #201 changed that exact path and merged into `main`. Issue #198 matched, and the closed-unmerged PR search returned no matches. [Merged PR #201](https://github.com/Ralphovi/autobook/pull/201) · [Closed issue #198](https://github.com/Ralphovi/autobook/issues/198)

### Finding details

- **C5.** Follow C191’s duplicate-match rendering with an unrelated evidence line that already carries a judgement, as in C192. R4 sets `held_match` to `null` because the duplicate shares the match line. R5 can then render `u` on the separate evidence line, and clearing that `u` can end coverage while the row is still `unverified`. Question 33 says the user can end coverage only in a review written after `resolve`. Clarify the duplicate-match exception or make the renderer and judgement rule enforce the promised coverage (`docs/design/specs/review-file/v1.md:1110`, `docs/design/specs/review-file/v1.md:1183`, `docs/design/specs/review-file/v1.md:1203`, `docs/design/specs/review-file/v1.md:1932`, `docs/design/specs/review-file/v1.md:2253`).
- **T5.** C47 removes a member already recorded in U1. C194 is the case that exercises a member absent from the review record itself. Its setup validates the purchase before the interruption but puts the purchase’s identified fee and units in the same interrupted batch. To establish reachability, the case needs a sequence that preserves the validated-cash prerequisite and still leaves one unresolved member absent from the record when G1 runs (`docs/design/specs/review-file/v1.md:1788`, `docs/design/specs/review-file/v1.md:1935`, `docs/design/proposals/draft/0005-beancount-ledger.md:3424`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — issue #205 (round 3): `unverified` rows, G1, E4, pre-marking

Scope: `patch.diff` against `$PDCA_TARGET/docs/design/specs/review-file/v1.md`, checked against
0005 §10.3, §10.4, §18.1 and §18.2. The diff changes docs only, so the money, ledger-write,
boundary, privacy and licence classes in the rubric do not apply. The relevant classes are
*Double-booking* (claims) and *Idempotency* (an `unverified` row never booked again).

## Refutations

- NEEDS-HUMAN [impl] — **A typed `u` can mark the row's own `chosen`/`rebound` match "unrelated" while the row keeps that match.** The new rule at `v1.md:1099-1107` has `review-file` record `held_match` for an unmarked `unverified` row with `chosen`/`rebound` and write `-` on that line. Nothing stops the user typing `u` there:
  - R1 bars `u` only on the line `held_match` names with `search` (`v1.md:383-384`).
  - Stage 1 bars `u` only under a held-form match (`v1.md:751`).
  - R5 *Syntax* allows `u` on any settlement-evidence line (`v1.md:1133-1135`). 0005's settlement screen is claim-blind and holds every entry in the window (`0005:3204-3210`), so T is on such a line.

  **Failing case:** C192's own variant (`v1.md:1933`), U1 saved with `u` typed on T's line and the row line left at `?`. This decodes `keep`, the table gives a no-op (`v1.md:840`), and R5 records a judgement covering T. The row is still `unverified` with T as its `matched_entry`. This state could not happen before the patch: an `approved` row with a `chosen` match is either pre-marked, where `u` beside `m` aborts, or withdrawn by the same `?`. It feeds §10.3 step 7. With W and T both judged unrelated, the deferral no longer fires, and the closing-balance assertion of `Aktiva:Zweitbroker:Verrechnung` is evaluated with T in the ledger while its line is not applied. The assertion then fails for the wrong reason.

  **Fix:** abort `u` on the line `held_match` names with `chosen`/`rebound` on an `unverified` row, the way R1 does for the `search` line. Add a case.
- NEEDS-HUMAN [impl] — **E4's U1 block leaves out settlement evidence that 0005 says the review must show.** `v1.md:1541-1542` says "The block shows no candidate line for the entry a row itself wrote", and the new Open question at `v1.md:2299-2304` says §18.1 leaves such an entry out "in the read-back and in recovery, once verified". The settlement screen leaves out only **S1 trade entries** that still have their `applied_hash`, or their rendered fingerprint in the pre-write projection, read-back and recovery (`0005:3215-3222`). Every other entry in the window is evidence, claim-blind.

  `9a0b1c`'s own created fee entry (−4,90 EUR on `Aktiva:Broker:Verrechnung`, to `Ausgaben:Gebuehren`) is an ordinary entry, so it is always in `9a0b1c`'s settlement evidence. `c2d4e6`'s created trade entry has no `applied_hash` while the row is `unverified`, so it is in `c2d4e6`'s. R1 (`v1.md:288-291`) and R3 (`v1.md:582-589`) then require a line for each.

  So C187 (`v1.md:1928`, "U1: as in its block") puts the wrong rendering into a conformance case. The Open question is a fair question only for non-settlement screens, such as `0b1c2d`'s exact search. **Fix:** show those lines in U1, or narrow the question and make C187 not depend on it.
- NEEDS-HUMAN [impl] — **The conformance index leaves out three new cases.** `v1.md:1318-1321` gives the cases as "C44 to C48 and C170 to C191". The patch also adds C192 (R5), C193 (R4) and C194 (R4), and cites them from G1 (`v1.md:933, 939, 946`), R4 (`v1.md:1095, 1107`) and R5 (`v1.md:1193`). An implementer reading the index would skip them. Correct the range.
- NEEDS-HUMAN [human] — **The patch edits R4 prose and G2, which the brief's (C) says must stay unchanged.** (C) freezes "the file-level rules G2/G3" and allows R4/R5 prose changes only for the pre-mark rule, the G1 statement and one R5 sentence. The patch also changes:
  - G2's re-assertion check, from "still `approved`" to "`approved` or `unverified`" (`v1.md:958-961`);
  - the *Edited* column definition (`v1.md:781-787`);
  - *Order of the checks* (`v1.md:717`).

  The G2 and *Edited* changes are needed. Without the first, G2 refuses every reapproval through the held line (C45, C190, C192). Without the second, the expense-to-expense `s` edit in (e) is not `Edited = yes`. So the brief contradicts itself, and the builder resolved it by breaking (C). The human should ratify these three changes as (C) exceptions, or answer `iterate-plan`. The reviewer cannot treat them as covered by the brief.
- NEEDS-HUMAN [human] — **G1 silently rejects rows the user never saw.** On an unmarked review such as U1, nothing says that an `x` will cascade. The group comment exists only above *pre-marked* rows (`v1.md:1093-1095`). In C194 (`v1.md:1935`), an `x` on the fee line `9a0b1c` rejects `f8a0b2`, a units row that U1 does not list. It gets a new revision and its entry is left as the user's. 0005 §10.3 requires the rejection to cover the whole group (`0005:1650-1657`). Whether every `unverified` group row should carry a group comment, so that the saved file shows what it rejects, is a UX and scope decision beyond (S3).

## Evidence attempt (not a refutation)

- The four binding harness checkers are absent from this bundle, and `check-gates.json` has no row for them: (T) `check-decision-table.py`, (R) `check-table-ownership.py`, (K) `check-pinned-cells.py` and (8) `check-0005-anchors.py`. C4-verify is UNVERIFIABLE by design (docs only, `gate-logs/C4-verify.log`). My own stand-in checks, run from my scratch directory on the patched `v1.md`, all pass:
  - every combination of the table's axes for Status `unverified` (448 cells, plus `repaired`): 0 gaps, 0 overlaps;
  - the nine (K) pins in `brief.md`, approximated: 9/9 pass;
  - the (P) grep: prints `0`;
  - the `[s182]` anchor resolves to `0005:3402`;
  - `nox -s gate` is green, including `docs` (`gate-logs/C4-ci.log`).

  This is provisional until the human sees the real checker outputs.
- I tried to break the table cell by cell against C13 and C44–C48, C170–C194, and could not. Each case lands on exactly one row with the stated outcome. That includes C171 (G1 does not lift `exit 5`), C180 (orphaned after the review was written), C181–C186 (rebind, the same rebind seen again, edited again), C188–C190 (re-proposal blocks the pre-mark, and a hand-typed `m` reapproves), and C193 (a pre-marked `m` blocks the group's `x`). The K4 "create with `m` → exit 5" reading (`v1.md:853`, Q34) is the brief's existing open item for sign-off, so I do not raise it again.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory): review-file-unverified-rows-and-s2-groups

**Attacker-reachable inputs this diff touches:** item 5 of the threat model (*the review file as handed back*), but only as a specification. The patch is docs-only (`docs/design/specs/review-file/v1.md`), and `pipeline/review_file` is still a stub. It defines how `decide` treats the user's marks on `unverified` rows and what `review-file` pre-marks there. It changes no code, no write path and no fixture that holds real data.

## Findings

No finding at any severity on the threat model's scale.

## What I checked (target `v1.md` as patched; 0005 §10.3 at `0005-beancount-ledger.md:1648-1676`)

- **A booking reaching the ledger without approval (Critical).** None of the new `unverified` cells (patch hunk at `v1.md:840-859`) puts a row in the write batch. Every `record` outcome says "nothing is written to the ledger" and the row stays `unverified`. That matches 0005 `:1648-1658`: decisions on these rows are staging-only and never part of the write batch. G1 (`v1.md:927-946`) moves rows to `rejected` in staging only. C13, C47, C193 and C194 each say the ledger stays byte-identical.
- **A pre-filled default standing in for consent.** The patch narrows pre-marking, which addresses the v6 "medium" item the brief carries forward. An `m` is pre-marked only where the review record that holds the approval recorded the row at its current revision (`v1.md:1076-1086`). Any revision change rules the pre-mark out: a memo change, a gate result, or `resolve`'s own increment. So a pre-marked `m` saved unchanged only re-asserts a reapproval the user typed at that same revision. C44, C188 and C189 cover the opposite cases: no reapproval happens without a mark the user typed. The unmarked held line (`v1.md:1099-1108`, R5 `:1190-1193`) only records the line. It approves nothing until the user types `m`, and that is trusted intent.
- **Memo text forging or shifting a review row.** The new `#` comment above a pre-marked `unverified` row has fixed wording and contains no memo text. The spec states that "the parser takes nothing from it" (`v1.md:1096`, C187). Stage 1 still takes row structure from the parser. A pre-marked `m` left as written decodes like a typed one (G1, C193), so G1 cannot be bypassed by an `m` the user did not see.
- **Claims and chosen matches (High, the match-check bullet).** G2 now also accepts a re-asserted match on an `unverified` row (`v1.md:959-961`). It still requires the row to hold the same `matched_entry` and `match_source` the review held, plus G2's identity and fingerprint checks. A different candidate (C177, C185) and an entry edited since the review (C180, C183) both exit 5. A rebind of an orphaned `unverified` row (C181) is staging-only and checked by G2.
- **Edits.** On an `unverified` row, "Edited" now counts every account that is typed over (`v1.md:783-787`), and every decision except `x` then exits 5. This is stricter than before. No edit can ride on a reapproval.
- **G1 reaching rows the review does not list (C194).** An `x` on one row rejects the S2 group's unresolved rows, including a row the review file does not show. Their entries are relinquished and are no longer removable by `undo` (`0005:2278`). This is 0005 §10.3's group-aware rejection (`0005:1652-1656`), not a new trust decision. Nothing is written to the ledger. A wrongly approved booking cannot result, because rejection only gives an entry up to the user's ownership. I record it as a design property for the human's awareness, not as a finding. Outside a pre-marked row, the review does not tell the user that an `x` takes a whole group with it (the group note is only in the pre-mark comment, `v1.md:1092-1094`). If the human wants the review to show group membership everywhere, that belongs to 0005 §12 or a follow-up, not to this diff.
- **Privacy / fixtures.** E4 and C170–C194 use only synthetic IDs, placeholder merchants ("MUSTERMARKT", "ZETA MARKT") and `Muster` securities. There are no IBANs, real memos, document content or correspondents.
- **Gates.** C4-ci passes. C4-verify is unverifiable (docs-only, as the brief expects). T2 reports that no security-relevant path is touched, which fits a spec-only change.

No attacker-reachable code path changed, and no NEEDS-HUMAN item comes from this lens.
<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C3 Change — Decide whether to widen the brief to allow the G2 status change and R5’s change to when judgement coverage can end. The brief freezes G2 and authorizes a renderer change in R5 (`brief.md:127`, `docs/design/specs/review-file/v1.md:958`, `docs/design/specs/review-file/v1.md:1190`).
- [ ] C4 Verification (red→green) — Confirm the binding table, ownership, pins, and anchor checker results at sign-off. The scripts and their output were absent from the review bundle. Independent verification found nine of nine pins passing and zero interim cells, and frozen CI passed (`brief.md:13`, `brief.md:122`, `gate-logs/C4-ci.log:150`).
- [ ] C5 Causal adequacy — Make the judgement rule consistent when identical candidates share the recorded match’s line. Question 33 promises protection until `resolve`. C191 uses `held_match` `null`, which bypasses R5’s protection (`docs/design/specs/review-file/v1.md:1203`, `docs/design/specs/review-file/v1.md:1932`, `docs/design/specs/review-file/v1.md:2253`).
- [ ] T5 Judgment — Give C194 a reachable S2 recovery setup. It makes the identified fee cash row and the units row unverified from the same booking batch, although the units booking requires its identified cash side to be validated first (`docs/design/specs/review-file/v1.md:1935`, `docs/design/proposals/draft/0005-beancount-ledger.md:3424`).
- [ ] Validation — fitness-to-purpose — Confirm exit 5 for `m` on an `unverified` create, or choose `iterate-plan` for a staged decision that waits. This determines what #32 and #194 promise the user while the original entry is still present (`docs/design/specs/review-file/v1.md:853`, `docs/design/specs/review-file/v1.md:2258`, `docs/design/proposals/draft/0005-beancount-ledger.md:1658`, `docs/design/proposals/draft/0005-beancount-ledger.md:3097`).
- [ ] **A typed `u` can mark the row's own `chosen`/`rebound` match "unrelated" while the row keeps that match.** The new rule at `v1.md:1099-1107` has `review-file` record `held_match` for an unmarked `unverified` row with `chosen`/`rebound` and write `-` on that line. Nothing stops the user typing `u` there:
- [ ] **E4's U1 block leaves out settlement evidence that 0005 says the review must show.** `v1.md:1541-1542` says "The block shows no candidate line for the entry a row itself wrote", and the new Open question at `v1.md:2299-2304` says §18.1 leaves such an entry out "in the read-back and in recovery, once verified". The settlement screen leaves out only **S1 trade entries** that still have their `applied_hash`, or their rendered fingerprint in the pre-write projection, read-back and recovery (`0005:3215-3222`). Every other entry in the window is evidence, claim-blind.
- [ ] **The conformance index leaves out three new cases.** `v1.md:1318-1321` gives the cases as "C44 to C48 and C170 to C191". The patch also adds C192 (R5), C193 (R4) and C194 (R4), and cites them from G1 (`v1.md:933, 939, 946`), R4 (`v1.md:1095, 1107`) and R5 (`v1.md:1193`). An implementer reading the index would skip them. Correct the range.
- [ ] **The patch edits R4 prose and G2, which the brief's (C) says must stay unchanged.** (C) freezes "the file-level rules G2/G3" and allows R4/R5 prose changes only for the pre-mark rule, the G1 statement and one R5 sentence. The patch also changes:
- [ ] **G1 silently rejects rows the user never saw.** On an unmarked review such as U1, nothing says that an `x` will cascade. The group comment exists only above *pre-marked* rows (`v1.md:1093-1095`). In C194 (`v1.md:1935`), an `x` on the fee line `9a0b1c` rejects `f8a0b2`, a units row that U1 does not list. It gets a new revision and its entry is left as the user's. 0005 §10.3 requires the rejection to cover the whole group (`0005:1650-1657`). Whether every `unverified` group row should carry a group comment, so that the saved file shows what it rejects, is a UX and scope decision beyond (S3).
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/specs/review-file/v1.md)
- [ ] external dependency: PDCA_VERIFY_BASE — unset in the Do leaf, and the brief's precondition command cannot exit 0 on BASE (112 `Match=repaired` cells #204 made `unreachable`); Do used stack-base-tip 956a92c as BASE and built despite the stop rule. Accept the departure or iterate-plan.
- [ ] **A prerequisite is not finished. The base the brief relies on does not exist yet.** `dependency-state.json` lists `"204": {"exists": true, "state": "PLANNED"}`. Only #203 is `COMPLETE`. Every gate in the brief runs against "#204's accepted tree" or `$PDCA_VERIFY_BASE` "that carries #203's and #204's accepted patches" (brief :12, :17-19). That includes (R), (K), the red→green claim (:122-126) and the (P) BASE line numbers (:92-95). If this bundle runs now, the precondition at :20-23 stops it with no patch. The brief does handle that case cleanly, but the bundle should not start until #204 is accepted. Two more consequences: the (K) dry-run (:38) ran against the *rejected v6 table*, not against BASE, so nobody has observed the claimed red (K exits 1 on #204's tree). The BASE-only citations (`:775` on #203's base, and `:41-42`, `:809-811` "on BASE") also cannot be checked yet.
- [ ] **The K4 "create with `m` → exit 5" cell rests on a premise that 0005 §10.3 contradicts, and a pin locks it in.** The brief says (:49-55): "`decide` cannot hold a decision while it waits, so the file is refused". But 0005 says `decide` *does* hold staging-only decisions on `unverified` rows until `resolve` acts. At `0005-beancount-ledger.md:1648-1659`, "any decision (`a`, `m`, `x` …) on an `unverified` row, which is staging-only … recorded before batch selection and never part of the write batch (after an `a` or `m` the row stays `unverified` until `resolve` passes)". So there is another reading of §18.1 `:3097-3098` ("an `m` on an `unverified` create waits until its write is verifiably gone"): record the `m` staging-only and let it wait. That reading is at least as well supported as "refuse with exit 5". The pin at :36 (`Match=none; … Decision=match … => exit 5`) makes the exit-5 reading binding, and Do "never edits a pin" (:183-185). The human should settle this reading at sign-off rather than leave it to Do's report.
- [ ] **I could not check the tracker record from this sandbox.** The brief says it carries `notes.json` and `sources/`, but neither is in this run's inputs. Only `brief.md` and `dependency-state.json` are. Revision note (1) (:203) says #205 and #199 have no comments. I could not confirm that, or confirm that no maintainer constraint or failed prior attempt is being ignored. The brief's binding inputs are all harness files I cannot see: `results/issue_199/brief.md`, the v5/v6 sign-offs, `iteration-v6/patch.diff`, and the three checker scripts. So I could not check the "Settled decisions as amended by v5/v6" basis of (S3) either.
- [ ] **(P) has a small factual error and may conflict with (O).** (P) says "every match is a deferral (`v1.md:42, 360, 639, 747, 810, 1196, 1308, 1333`)". But `v1.md:1333` is the `[i199]:` link definition, not a deferral. The count of 8 is right (verified by grep on the target). Separately, (P) forbids any `#204` or `i204` in `v1.md`, while (O) (:99-101) requires the table to cite every #203/#204 rule. If #204's accepted text or the table cites #204 by issue number, the two criteria cannot both pass. The brief should say that (O) cites rules by rule ID, not by issue number.
- [ ] **The scope is two changes in one bundle (raised again for sign-off).** Beyond deciding the `unverified` cells, the brief also changes how `unverified` rows are rendered:
- [ ] size backstop — this slice is behaving oversized: 2 round(s) already spent (threshold 2). Recommend answering `iterate-plan` at sign-off and authoring the split in the re-plan (`pdca split`), rather than `iterate-do`: a slice that is too big yields implementation-shaped findings every round, and splitting authors briefs, which is Plan's beat.
- [ ] C1 Spec — Confirm prior art by file path before sign-off. The affected-path Git query yielded only the synthetic base commit, and the brief refers to #203 without supplying merged or closed/rejected search results (`brief.md:219`).
- [ ] C3 Change — Decide whether to authorize the G2 eligibility change needed for pre-marked reapprovals and the new question about showing a create's own entry. The brief freezes G2 and enumerates the permitted Open questions amendments (`docs/design/specs/review-file/v1.md:952`, `docs/design/specs/review-file/v1.md:2251`, `brief.md:127`).
- [ ] **(C) is breached in two places the brief does not allow, and the patch needs both.**
- [ ] **The brief's precondition fails as written on BASE.**
- [ ] **Rated below Low (no ledger write; nothing on the threat model's scale applies). Where: `docs/design/specs/review-file/v1.md:1069-1084` (*Pre-marking an `unverified` row*), and E4 at `:1525-1529`.** The new rule pre-marks `m` on an `unverified` `chosen`/`rebound` row whenever "a review record holds the approval". It also says that the new revision `resolve` gives a row "is no re-proposal" (`:1082-1084`). The brief allows the pre-mark only for rows "not re-proposed since their last approval (**no memo or revision change**)". 0005 §10.4 increments every `unverified` row's revision "so no old review can book it". So the patch treats a revision bump that the brief's wording excludes as harmless.
- [ ] external dependency: PDCA_VERIFY_BASE — unset in the Do leaf, and the brief's precondition command cannot exit 0 on BASE; Do used stack-base-tip 956a92c as BASE and built despite the stop rule. Accept the departure or iterate-plan.
- [ ] C1 Spec — Confirm the combined scope for group rejection and reapproval. Both use the same unverified cells, and splitting the work would reopen Plan at depth two (`brief.md:229`, `brief.md:237`, `docs/design/specs/review-file/v1.md:927`, `docs/design/specs/review-file/v1.md:1069`).
- [ ] C3 Change — Confirm the exception to the G2 freeze. Allowing G2 to revalidate an unverified row is needed for C45 and C190, and the brief expressly protects G2 (`brief.md:127`, `docs/design/specs/review-file/v1.md:951`, `docs/design/specs/review-file/v1.md:1090`).
- [ ] **The patch edits R4 prose that brief (C) freezes. G2 is named outright.**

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
- Iteration delta (if iterating): Human rulings (binding for this rebuild; they supersede the brief where they conflict): - (C) exceptions ratified: G2's re-assertion check accepting `approved` or `unverified`, and the widened *Edited* definition, are allowed. - K4: `m` on an `unverified` create stays exit 5; the "record and wait" reading is rejected. - G1 cascade without a visible group note on unmarked rows: accepted as is; group visibility is out of scope. - Precondition: BASE = stack-base-tip 956a92c is accepted; the 112 `unverified x Match=repaired` cells that #204 made `unreachable` are not a stop condition. Fix exactly these, change nothing else in v1.md: 1. Abort `u` on the line `held_match` names for a `chosen`/`rebound` `unverified` row (mirror R1's rule for `search`); add a case. 2. E4/U1: show the row's own created entries as settlement evidence where 0005 §18.1 (`0005:3215-3222`) requires it; fix C187 and narrow the new Open question to non-settlement screens. 3. C194: give it a reachable setup (the units booking needs its identified cash side validated first, `0005:3424`). 4. C191: make the duplicate-match case keep Q33's coverage until `resolve` (or state the exception explicitly). 5. Conformance index: list C192-C194.
- By / date: Eduard Ralph / 2026-12-13

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 5 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
