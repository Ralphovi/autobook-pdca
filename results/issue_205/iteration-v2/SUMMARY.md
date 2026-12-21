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

Review #205, which specifies staging-only decisions for unverified review rows, group-wide rejection, and fresh reapproval after a revision change.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm the combined scope for group rejection and reapproval. Both use the same unverified cells, and splitting the work would reopen Plan at depth two (`brief.md:229`, `brief.md:237`, `docs/design/specs/review-file/v1.md:927`, `docs/design/specs/review-file/v1.md:1069`). |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed on the folded base, four of nine pins passed and the independent checker exited 1. Four unverified table rows still carried interim outcomes (`brief.md:139`, `docs/design/specs/review-file/v1.md:840` after restoration). |
| C3 Change | NEEDS-HUMAN | Confirm the exception to the G2 freeze. Allowing G2 to revalidate an unverified row is needed for C45 and C190, and the brief expressly protects G2 (`brief.md:127`, `docs/design/specs/review-file/v1.md:951`, `docs/design/specs/review-file/v1.md:1090`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Obtain the four binding checker results for sign-off. The scripts and their output were absent from the review bundle. Independent checks went from 4/9 to 9/9 pins with zero interim outcomes, and the CI log records a full gate pass (`brief.md:13`, `brief.md:24`, `brief.md:122`, `docs/design/specs/review-file/v1.md:840`, `gate-logs/C4-ci.log:126`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Preserve existing `unrelated` judgments when saving a fresh unmarked review. R5 forces `-` on a row with a recorded match line, then treats the same `-` as withdrawal when the row was neither pre-marked nor recorded in the line-less held form (`docs/design/specs/review-file/v1.md:1090`, `docs/design/specs/review-file/v1.md:1178`, `docs/design/specs/review-file/v1.md:1188`). |
| T1 Structure | PASS | Independent expansion found no overlapping table cells or unknown case references, and the non-unverified table rows matched the folded base byte for byte (`docs/design/specs/review-file/v1.md:805`, `docs/design/specs/review-file/v1.md:859`). |
| T2 Shape | PASS | The synthetic examples use the existing line and review-record formats. All 14 proposal references resolved to section headings, and the threat-model gate found no security-relevant path touched (`docs/design/specs/review-file/v1.md:1301`, `docs/design/specs/review-file/v1.md:1523`, `docs/design/specs/review-file/v1.md:2306`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | This patch specifies behavior for a future renderer and parser. The target's renderer is a stub, and the patch changes only the specification (`src/autobook/pipeline/review_file.py:16`, `gate-logs/C4-verify.log:10`). |
| T4 Contribution | N/A | Contribution artifacts are drafted after Check. The gate defers the substantive audit to publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Exercise G1 with an unresolved member absent from the review record. C47 deletes a line that U1 recorded, and E4 contains cash-side rows only, leaving the S2 group path unexercised (`docs/design/specs/review-file/v1.md:927`, `docs/design/specs/review-file/v1.md:1517`, `docs/design/specs/review-file/v1.md:1774`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm that `m` on an unverified create should refuse the entire file until undo is verified. Refusal protects the existing write but delays the other decisions in that file. Choosing staging-only “record and wait” sends the decision back to Plan (`docs/design/specs/review-file/v1.md:2236`, `docs/design/proposals/draft/0005-beancount-ledger.md:1648`, `docs/design/proposals/draft/0005-beancount-ledger.md:3097`). |

## Verification evidence

- The disposable target matched the base and result blob IDs from the patch. I stashed the patch, ran the independent table and pin checks, then restored it and reran them. The deferral scan went from 16 matches to zero, all nine pins passed, and `git diff --check` passed. The separate section-anchor scan resolved all 14 proposal references. The binding decision-table, ownership, pinned-cell and anchor checker scripts and outputs were unavailable in the supplied bundle.
- Local `nox -s docs` and `nox -s typos` passed. The full local gate stopped in dependency-backed sessions because pip could not obtain the required packages. The frozen full-gate log records all eight sessions passing, with 2,141 tests passed, one skipped, and 15 deselected. The collection gate reports that its trigger did not apply. The generic red-to-green pytest gate reports no bundle test, as expected for this documentation change. See `gate-logs/C4-ci.log:94`, `gate-logs/C4-ci.log:126`, `gate-logs/C4-testenv-collect.log:10`, and `gate-logs/C4-verify.log:10`.
- I checked merged history for `docs/design/specs/review-file/v1.md` on `main` and searched closed tracker work for the exact path. Both led to the original draft under #198, which left this work to #199. The repository-wide closed-unmerged PR search returned no matches. [Merged draft](https://github.com/Ralphovi/autobook/commit/aa45ca355bf1fd9bfc29d8ff7a6f23ddba29f65c) · [Closed issue #198](https://github.com/Ralphovi/autobook/issues/198)

## Judgment evidence

- **C5.** Take an unverified row with a chosen match, a current review with no pre-mark, and a separate settlement evidence line on which R5 permits `u`. Save `?` with `u` on that evidence line to record the judgment. The next review still has no pre-mark and now prints `-` even on the judgment line. On an unchanged save, R5's replacement rule drops the coverage because its preservation exception names pre-marked and line-less held matches only. That changes which evidence the user has dismissed for a closing-balance assertion. The spec needs to preserve the judgment in this case and define how the user clears it intentionally. See `docs/design/specs/review-file/v1.md:1090`, `docs/design/specs/review-file/v1.md:1118`, and `docs/design/specs/review-file/v1.md:1178`.
- **T5.** C47 and C48 establish the rejection and stale-review behavior for a cash-side fee omitted from a saved file. A case beginning with an already identified S2 group can exercise an unresolved member that was absent when the review was generated, and show that a validated cash member stays untouched. This leaves S2 pairing and recovery policy with their own specifications. See `docs/design/specs/review-file/v1.md:1774`, `docs/design/proposals/draft/0005-beancount-ledger.md:1652`, and `docs/design/proposals/draft/0005-beancount-ledger.md:3424`.
- **Validation.** Also confirm question 26's rejection-only outcome for a rebound claim orphaned a second time. Rejection releases the claim and leaves the entry as the user's. Allowing another rebind would require checking that the saved review showed the current orphan. See `docs/design/specs/review-file/v1.md:2099`.

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue_205 (review-file `unverified` rows, G1, E4, pre-mark)

## Evidence: re-run, not refuted

- Re-ran the binding checkers against `target/docs/design/specs/review-file/v1.md`, using `git show HEAD:` (the pre-fix base) as BASE:
  - **(T)** reports 78 rows, 3360 cells, 0 uncovered and 0 with more than one outcome.
  - **(R)** `--diff BASE PATCHED --own Status=unverified` reports 560 owned cells, 448 changed, 0 problems (exit 0). BASE-vs-BASE lists 425+ "owned cell still interim" lines, which is the expected red.
  - **(K)** passes 9/9 pins, against 5/9 failing on BASE, so the red→green is real.
  - **(8)** reports 14 fragments, 0 unresolved.
  - The (P) grep and `grep -c interim` both print 0.
  - The pins check the production text itself, not a copy, so I found no tautology. C4-verify is UNVERIFIABLE by design (docs only), and `gate-logs/C4-ci.log` shows `docs: success`.
  - Caveat: the pins guard only the nine K4/(e) cells. The remaining ~400 changed owned cells, G1, E4 and the pre-mark rule are judgement calls (see below).

## Refutations

- NEEDS-HUMAN [impl] — **A judged-unrelated `u` blocks the fresh reapproval that C145/C45 make reachable.** `v1.md:1178-1179` adds: "On an `unverified` row whose match line R4 records in `held_match` but leaves unmarked, that line carries `-` too, like every other line of the row." That only forces `-` on the held line. The base R5 rule at `v1.md:1170-1173` still writes `u` on any other candidate line that an unrelated judgement covers, and its `u`-suppression (`v1.md:1173-1177`) covers only rows R4 *pre-marks* or whose match it *holds* (the held form). An unverified row that is not pre-marked is neither.
  - Concrete failing case: an E4 variant with an `unverified` trade line of a settlement account (offer `full`), matched `chosen` to T. A recorded judgement covers a second settlement-window entry W (`u` legal there, `v1.md:1128-1138`).
    - U1, written right after `resolve`, does not pre-mark the row (`v1.md:1071-1078`). So it writes `-` on T's line and `u` on W's line.
    - The user does what C45 (`v1.md:1772`) prescribes and types `m` on T's line. Stage 1 aborts, because `u` beside `m` aborts (R1, restated at `v1.md:1174`).
    - The only way forward is to clear W's `u`. Under `v1.md:1193-1199` the "a `-` ends no coverage" exemption also only reaches rows "`review-file` pre-marked or whose match it holds". So that `-` **ends the judgement on W** and re-defers the closing-balance assertion. A reapproval should not have that side effect.
  - E4 has no settlement-evidence judgement, so no case catches this. Fix: make the new R5 sentence put `-` on *every* line of such a row, and extend the R5 coverage exemption (`v1.md:1193`) to "a row whose match line R4 records in `held_match`". Add a case.
- NEEDS-HUMAN [human] — **The patch edits R4 prose that brief (C) freezes. G2 is named outright.**
  - Brief (C): "the file-level rules G2/G3 are unchanged". The only R4/R5 prose exceptions it allows are the pre-mark extension, the G1-is-step-4 sentence and one R5 sentence.
  - The patch nevertheless:
    - rewrites G2's re-assert clause from "still `approved`" to "still `approved` or `unverified`" (`v1.md:952-954`);
    - redefines the **Edited** column for `unverified` rows: every type-over is `yes`, "whether or not a search changes" (`v1.md:783-787`);
    - adds G1 to the stage-2 failure list (`v1.md:717-718`).
  - Each change is arguably needed. Without the G2 edit, G2 refuses every C45/C190 reapproval by `m`. Without the Edited redefinition, the (e) pin's expense-to-expense `s` cell is `Edited=no`, so the edit would be silently dropped.
  - So the brief's (C) and (S3) contradict each other, and the builder settled that silently. Brief (C) says this is a reviewer check against `build-notes.md`, and I could not see that file. A human should confirm the G2 and Edited-column changes are accepted scope. The reviewer should not wave them through as "R4 prose for the pre-mark".
- NEEDS-HUMAN [impl] — **G1 contradicts itself on a member's `record`.**
  - `v1.md:933-935`: G1 "replaces a `record` or a `no-op`" for every group member.
  - `v1.md:937-939`: "A `create`, `confirm` or `match` on one of them in the same file refuses the file (C170)".
  - On an `unverified` row, every `record` outcome other than `reject` comes from `create`/`confirm`/`match` (rows at `v1.md:846-848, 856`). So "replaces a `record`" either does nothing or clashes with the refusal.
  - Concrete failing case: an S1 group member with a `chosen` match that a later review (U2-style) **pre-marks** (`v1.md:1081-1088`). The user saves that review with `x` on the sibling and leaves the renderer-written `m` alone. One sentence says the member's reapproval `record` is replaced by `rejected` (exit 0). The other says the `match` refuses the file (exit 5).
  - The exit-5 reading also means a pre-marked `m` the user never typed blocks `x` on the sibling. Worse, the comment `review-file` writes says "clearing this m records nothing" (`v1.md:1084-1086`), yet here clearing it is required. Fix: drop "a `record` or" (or say which `record`), and add a case with a pre-marked group member.

## Attempted refutations that did not land

- **Pre-mark condition.** It now keys on "that review recorded the row at the revision the row has now" (`v1.md:1071-1078`). A post-`resolve` revision bump (`0005:2229`), a memo re-proposal (`0005:3094-3095`) and a §7 gate re-proposal each rule the pre-mark out. A reapproval records no new revision, so U2 does pre-mark. This matches the brief's literal (S3), and the iteration-1 finding is closed.
- **E4 setup.** A load error "that the journal's first load did not report" fails the batch assertions (`0005:2224`), and 0005 lets a ledger with existing errors be booked into (`0005:3698`). So `review-file`/`decide` stay reachable. The S2-units row from iteration 1 is gone. The group is a trade with its settlement row, which `resolve` decides together (`0005:2235-2237`).
- **The U1/U2 blocks against C187/C188.** The R5 sentence now names only the candidate-line marks (`v1.md:1178-1179`), which matches C188's "no comment on clearing an `m`".
- **C13's `m` → exit 5.** The brief already flags this as the contested §18.1-vs-§10.3 reading for sign-off, and Open question 34 states it (`v1.md:2236-2244`). I raise nothing new on it.
- **Rubric classes.** The patch is docs only. No cell writes to the ledger: every `unverified` outcome says "nothing is written to the ledger". No `autobook-id` goes onto a matched entry, and there is no money, boundary or licence surface.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Advisory security review — issue 205 (`unverified` rows, G1, E4, pre-marking)

**Attacker-reachable inputs this diff touches:** the patch changes no code. It only
changes the design spec `docs/design/specs/review-file/v1.md` for a component that is
only designed so far (threat model, *Review file*: "designed only"). Read against that
design, it touches two kinds of untrusted input: the **review file as handed back**
(threat model, *Where untrusted input enters*, item 5: the user's edits are trusted
intent, but the file's structure has to come from the parser) and **ledger edits by
other writers** (item 4: the user editing entry X, M or Y, which orphans or edits a
claim). OFX memo text shows up only as synthetic fixture text in E4.

## Findings

No finding. The threat model's ratings would put nothing here at Low or above.

## What I checked

- **A booking without approval, or a write from a staging-only decision (Critical/High).**
  Every outcome in the new `unverified` table rows (`v1.md:840-858`) is one of four
  kinds: `no-op`, `exit 5`, `unreachable`, or a `record` that says "nothing is written
  to the ledger" and keeps the row `unverified`. G1 (`v1.md:927`) also records
  rejections only, and its cases (C13, C47, C173) each say the ledger is byte-identical.
  This matches 0005 §10.3 (`0005:1648-1656`). I found no cell that puts an `unverified`
  row into the write batch.
- **A reapproval the user did not make (the fresh-consent invariant, 0005 §18.1
  `:3093-3098`).** The pre-mark rule (`v1.md:1069-1102`) allows an `m` pre-mark only when
  a review record already holds the row's approval at the row's *current* revision. Any
  new revision rules the pre-mark out: a new memo, a changed gate result, or the
  increment from `resolve`. So a pre-mark can only repeat an approval the user already
  gave at this revision. It can never stand in for the fresh reapproval that a
  re-proposal requires. I checked the decoding path for the held but unmarked line, where
  the line is in `held_match` with `-` on it:
  - The `keep` and `omitted` decodings (`v1.md:730-731`) produce a `match` only for R3's
    *held* form (`line: null`).
  - The new text keeps an `unverified` row out of the held form (`v1.md:1099-1102`, C191).
  - So U1 saved as written decodes as `keep` and records nothing (C44, C189). It does not
    produce a silent reapproval.
  - An `a` on the row line of a `chosen` or `rebound` row decodes as `create`
    (`v1.md:732`), which has Same `no`, so the file exits 5 (C178's cell).
- **Rows refused or recorded on rows nobody showed the user (G1).** G1 rejects rows that
  the file omits, including rows its review does not list. This is the group-aware `x`
  that 0005 §10.3 requires ("never one alone"). Each of those rows gets a new revision,
  so an `a` saved for it in another review fails with exit 3 (C48). Nothing is removed
  from the ledger. G1 never lifts an `exit 5` (C171). A `create`, `confirm` or `match`
  on a member of the group in the same file refuses the file (C170). No ledger-write
  property is broken.
- **An entry edited after the review (orphan, rebind, fingerprint).** These cells
  refuse:
  - a claim orphaned after the review (C180);
  - an edited rebound entry (C183);
  - a different candidate (C177, C184, C185).

  G2 now accepts a re-asserted match on an `unverified` row only where the row still
  holds the match the review held (`v1.md:951-955`). So the chosen-match rule from the
  threat model's *What must hold* (same identity, same fingerprint, unclaimed) still
  applies to every recorded reapproval or rebind.
- **Edits on an `unverified` row.** The patch widens *Edited* (`v1.md:784-788`) so that
  any typed-over account on an `unverified` row counts as an edit. That row then exits 5
  unless the decision is `x` (`v1.md:844`, C174-C176). This is stricter than before, so
  no edit can ride along with a reapproval.
- **Memo text forging structure.** The new `#` comment is written by the renderer. The
  spec says "the parser takes nothing from it" (`v1.md:1086-1088`). The diff does not
  touch how R1 escapes memo text.
- **C179's search→chosen reapproval (`v1.md:847`).** An `m` that the user types on the
  line of a `search` match records `match_source` `chosen`. `resolve` then validates the
  row with chosen-match rules: the fingerprint and unique identity must hold, but the
  match need not be the only candidate. The user makes this choice explicitly, which is
  trusted intent, R1 already behaves this way on `approved` rows, and G2 checks the
  claim. **Not a finding.** I note it only because it changes how the row stands. The
  table's "reapproved only as it stands" refusals (`v1.md:852`) do not cover this case.
- **Privacy and fixtures.** The E4 rows and cases C44-C48 and C170-C191 contain only
  synthetic data: `MUSTERMARKT`, `ZETA MARKT`, `Muster ETF` and made-up ULIDs and IDs.
  They contain no IBAN, real memo or correspondent. Nothing in the patch involves a
  model, a log or paperless.
- **Patch test coverage.** Not applicable: the patch changes docs only, and C4-verify
  reports it as UNVERIFIABLE by design. `gate-logs/C4-ci.log` shows `nox -s gate`
  passing, `docs` included. The spec's own cases cover the hostile paths:
  - the file saved unchanged (C44, C189);
  - a moved `m` (C177);
  - an entry edited after the review (C180, C183);
  - an edit carried with a decision (C174, C175);
  - a group split inside one file (C170, C171).
<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Confirm the combined scope for group rejection and reapproval. Both use the same unverified cells, and splitting the work would reopen Plan at depth two (`brief.md:229`, `brief.md:237`, `docs/design/specs/review-file/v1.md:927`, `docs/design/specs/review-file/v1.md:1069`).
- [ ] C3 Change — Confirm the exception to the G2 freeze. Allowing G2 to revalidate an unverified row is needed for C45 and C190, and the brief expressly protects G2 (`brief.md:127`, `docs/design/specs/review-file/v1.md:951`, `docs/design/specs/review-file/v1.md:1090`).
- [ ] C4 Verification (red→green) — Obtain the four binding checker results for sign-off. The scripts and their output were absent from the review bundle. Independent checks went from 4/9 to 9/9 pins with zero interim outcomes, and the CI log records a full gate pass (`brief.md:13`, `brief.md:24`, `brief.md:122`, `docs/design/specs/review-file/v1.md:840`, `gate-logs/C4-ci.log:126`).
- [ ] C5 Causal adequacy — Preserve existing `unrelated` judgments when saving a fresh unmarked review. R5 forces `-` on a row with a recorded match line, then treats the same `-` as withdrawal when the row was neither pre-marked nor recorded in the line-less held form (`docs/design/specs/review-file/v1.md:1090`, `docs/design/specs/review-file/v1.md:1178`, `docs/design/specs/review-file/v1.md:1188`).
- [ ] T5 Judgment — Exercise G1 with an unresolved member absent from the review record. C47 deletes a line that U1 recorded, and E4 contains cash-side rows only, leaving the S2 group path unexercised (`docs/design/specs/review-file/v1.md:927`, `docs/design/specs/review-file/v1.md:1517`, `docs/design/specs/review-file/v1.md:1774`).
- [ ] Validation — fitness-to-purpose — Confirm that `m` on an unverified create should refuse the entire file until undo is verified. Refusal protects the existing write but delays the other decisions in that file. Choosing staging-only “record and wait” sends the decision back to Plan (`docs/design/specs/review-file/v1.md:2236`, `docs/design/proposals/draft/0005-beancount-ledger.md:1648`, `docs/design/proposals/draft/0005-beancount-ledger.md:3097`).
- [ ] **A judged-unrelated `u` blocks the fresh reapproval that C145/C45 make reachable.** `v1.md:1178-1179` adds: "On an `unverified` row whose match line R4 records in `held_match` but leaves unmarked, that line carries `-` too, like every other line of the row." That only forces `-` on the held line. The base R5 rule at `v1.md:1170-1173` still writes `u` on any other candidate line that an unrelated judgement covers, and its `u`-suppression (`v1.md:1173-1177`) covers only rows R4 *pre-marks* or whose match it *holds* (the held form). An unverified row that is not pre-marked is neither.
- [ ] **The patch edits R4 prose that brief (C) freezes. G2 is named outright.**
- [ ] **G1 contradicts itself on a member's `record`.**
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/specs/review-file/v1.md)
- [ ] external dependency: PDCA_VERIFY_BASE — unset in the Do leaf, and the brief's precondition command cannot exit 0 on BASE (112 `Match=repaired` cells #204 made `unreachable`); Do used stack-base-tip 956a92c as BASE and built despite the stop rule. Accept the departure or iterate-plan.
- [ ] **A prerequisite is not finished. The base the brief relies on does not exist yet.** `dependency-state.json` lists `"204": {"exists": true, "state": "PLANNED"}`. Only #203 is `COMPLETE`. Every gate in the brief runs against "#204's accepted tree" or `$PDCA_VERIFY_BASE` "that carries #203's and #204's accepted patches" (brief :12, :17-19). That includes (R), (K), the red→green claim (:122-126) and the (P) BASE line numbers (:92-95). If this bundle runs now, the precondition at :20-23 stops it with no patch. The brief does handle that case cleanly, but the bundle should not start until #204 is accepted. Two more consequences: the (K) dry-run (:38) ran against the *rejected v6 table*, not against BASE, so nobody has observed the claimed red (K exits 1 on #204's tree). The BASE-only citations (`:775` on #203's base, and `:41-42`, `:809-811` "on BASE") also cannot be checked yet.
- [ ] **The K4 "create with `m` → exit 5" cell rests on a premise that 0005 §10.3 contradicts, and a pin locks it in.** The brief says (:49-55): "`decide` cannot hold a decision while it waits, so the file is refused". But 0005 says `decide` *does* hold staging-only decisions on `unverified` rows until `resolve` acts. At `0005-beancount-ledger.md:1648-1659`, "any decision (`a`, `m`, `x` …) on an `unverified` row, which is staging-only … recorded before batch selection and never part of the write batch (after an `a` or `m` the row stays `unverified` until `resolve` passes)". So there is another reading of §18.1 `:3097-3098` ("an `m` on an `unverified` create waits until its write is verifiably gone"): record the `m` staging-only and let it wait. That reading is at least as well supported as "refuse with exit 5". The pin at :36 (`Match=none; … Decision=match … => exit 5`) makes the exit-5 reading binding, and Do "never edits a pin" (:183-185). The human should settle this reading at sign-off rather than leave it to Do's report.
- [ ] **I could not check the tracker record from this sandbox.** The brief says it carries `notes.json` and `sources/`, but neither is in this run's inputs. Only `brief.md` and `dependency-state.json` are. Revision note (1) (:203) says #205 and #199 have no comments. I could not confirm that, or confirm that no maintainer constraint or failed prior attempt is being ignored. The brief's binding inputs are all harness files I cannot see: `results/issue_199/brief.md`, the v5/v6 sign-offs, `iteration-v6/patch.diff`, and the three checker scripts. So I could not check the "Settled decisions as amended by v5/v6" basis of (S3) either.
- [ ] **(P) has a small factual error and may conflict with (O).** (P) says "every match is a deferral (`v1.md:42, 360, 639, 747, 810, 1196, 1308, 1333`)". But `v1.md:1333` is the `[i199]:` link definition, not a deferral. The count of 8 is right (verified by grep on the target). Separately, (P) forbids any `#204` or `i204` in `v1.md`, while (O) (:99-101) requires the table to cite every #203/#204 rule. If #204's accepted text or the table cites #204 by issue number, the two criteria cannot both pass. The brief should say that (O) cites rules by rule ID, not by issue number.
- [ ] **The scope is two changes in one bundle (raised again for sign-off).** Beyond deciding the `unverified` cells, the brief also changes how `unverified` rows are rendered:
- [ ] C1 Spec — Confirm prior art by file path before sign-off. The affected-path Git query yielded only the synthetic base commit, and the brief refers to #203 without supplying merged or closed/rejected search results (`brief.md:219`).
- [ ] C3 Change — Decide whether to authorize the G2 eligibility change needed for pre-marked reapprovals and the new question about showing a create's own entry. The brief freezes G2 and enumerates the permitted Open questions amendments (`docs/design/specs/review-file/v1.md:952`, `docs/design/specs/review-file/v1.md:2251`, `brief.md:127`).
- [ ] **(C) is breached in two places the brief does not allow, and the patch needs both.**
- [ ] **The brief's precondition fails as written on BASE.**
- [ ] **Rated below Low (no ledger write; nothing on the threat model's scale applies). Where: `docs/design/specs/review-file/v1.md:1069-1084` (*Pre-marking an `unverified` row*), and E4 at `:1525-1529`.** The new rule pre-marks `m` on an `unverified` `chosen`/`rebound` row whenever "a review record holds the approval". It also says that the new revision `resolve` gives a row "is no re-proposal" (`:1082-1084`). The brief allows the pre-mark only for rows "not re-proposed since their last approval (**no memo or revision change**)". 0005 §10.4 increments every `unverified` row's revision "so no old review can book it". So the patch treats a revision bump that the brief's wording excludes as harmless.
- [ ] external dependency: PDCA_VERIFY_BASE — unset in the Do leaf, and the brief's precondition command cannot exit 0 on BASE; Do used stack-base-tip 956a92c as BASE and built despite the stop rule. Accept the departure or iterate-plan.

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
- Iteration delta (if iterating): Auto-iterate (round 2): rebuilding for the implementation-level findings — C4 Verification (red→green) — Obtain the four binding checker results for sign-off. The scripts and their output were absent from the review bundle. Independent checks went from 4/9 to 9/9 pins with zero interim outcomes, and the CI log records a full gate pass (`brief.md:13`, `brief.md:24`, `brief.md:122`, `docs/design/specs/review-file/v1.md:840`, `gate-logs/C4-ci.log:126`).; C5 Causal adequacy — Preserve existing `unrelated` judgments when saving a fresh unmarked review. R5 forces `-` on a row with a recorded match line, then treats the same `-` as withdrawal when the row was neither pre-marked nor recorded in the line-less held form (`docs/design/specs/review-file/v1.md:1090`, `docs/design/specs/review-file/v1.md:1178`, `docs/design/specs/review-file/v1.md:1188`).; T5 Judgment — Exercise G1 with an unresolved member absent from the review record. C47 deletes a line that U1 recorded, and E4 contains cash-side rows only, leaving the S2 group path unexercised (`docs/design/specs/review-file/v1.md:927`, `docs/design/specs/review-file/v1.md:1517`, `docs/design/specs/review-file/v1.md:1774`).; **A judged-unrelated `u` blocks the fresh reapproval that C145/C45 make reachable.** `v1.md:1178-1179` adds: "On an `unverified` row whose match line R4 records in `held_match` but leaves unmarked, that line carries `-` too, like every other line of the row." That only forces `-` on the held line. The base R5 rule at `v1.md:1170-1173` still writes `u` on any other candidate line that an unrelated judgement covers, and its `u`-suppression (`v1.md:1173-1177`) covers only rows R4 *pre-marks* or whose match it *holds* (the held form). An unverified row that is not pre-marked is neither.; **G1 contradicts itself on a member's `record`.**. Deferred, not addressed here: 9 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-13

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 5 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
