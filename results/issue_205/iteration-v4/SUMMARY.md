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

Review #205’s review-file specification for staging-only decisions on unverified rows, atomic S2 group rejection, and fresh reapproval.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm the combined scope at sign-off and verify the prior-art search for the affected file — the brief leaves the split decision open and refers to #203 for prior art, while the supplied Git history contains only the folded-base snapshot (`brief.md:219`, `brief.md:237`, `docs/design/specs/review-file/v1.md:1270`). |
| C2 Reproduction (red pre-fix) | PASS | Stashing the patch exposed 448 interim cells and five of nine failing pins on the accepted folded base, with the 112 inherited unreachable cells accounted for separately (`brief.md:256`, `docs/design/specs/review-file/v1.md:840`). |
| C3 Change | PASS | The patch stays in the review-file specification, preserves all outcomes and case references outside the owned status, and confines the G2 status and Edited changes to the ratified extensions (`docs/design/specs/review-file/v1.md:781`, `docs/design/specs/review-file/v1.md:958`, `brief.md:253`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Obtain the exact binding checker runs for sign-off — the four scripts and their output are absent from this bundle, so the 9/9 pins, zero interim cells, unchanged unowned cells and 14 resolved proposal anchors were verified with independent checks (`brief.md:13`, `brief.md:122`, `brief.md:200`, `docs/design/specs/review-file/v1.md:805`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Preserve the user's approval boundary when settlement evidence changes — a saved default `m` can replace the approved evidence while the revision and selected match stay unchanged, and C195 expects a pre-mark even with settlement evidence present (`docs/design/specs/review-file/v1.md:641`, `docs/design/specs/review-file/v1.md:1076`, `docs/design/specs/review-file/v1.md:1964`, `docs/design/proposals/draft/0005-beancount-ledger.md:3225`). |
| T1 Structure | PASS | All 3,360 table cells map to exactly one outcome, every table case reference resolves, and the conformance index includes the new cases (`docs/design/specs/review-file/v1.md:805`, `docs/design/specs/review-file/v1.md:1336`). |
| T2 Shape | PASS | The single Markdown change adds no executable or dependency surface, the examples use synthetic data, and the threat-model gate found no relevant path (`docs/design/specs/review-file/v1.md:149`, `docs/design/specs/review-file/v1.md:1571`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | This is a specification change. The target's review-file entry point is still a stub, so the conformance cases describe future CLI behavior (`src/autobook/pipeline/review_file.py:16`). |
| T4 Contribution | N/A | The contribution gate found the PR description absent by design. Its substantive audit runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Make the unchanged-save expectations in C191 and C192 agree with R5 — W retains coverage, but its legal judgement line still triggers R5's mandatory move of the stored judgement to the new review, although both cases expect nothing to be recorded (`docs/design/specs/review-file/v1.md:636`, `docs/design/specs/review-file/v1.md:1235`, `docs/design/specs/review-file/v1.md:1960`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm that a single rejection may release the claims of every unresolved member, including members absent from the review — this is the recovery decision the specification delegates to the group rule while preserving ledger bytes (`docs/design/specs/review-file/v1.md:927`, `docs/design/specs/review-file/v1.md:1963`). |

### Evidence

- The target's base and patched blobs matched the diff. I restored the patch after the red run. The independent checker found complete, non-overlapping table coverage on both sides, zero forbidden-marker lines after the patch and no change to the inherited `repaired` cells. The local affected-path Git log returned only the synthetic folded-base commit. The brief records the rejected v6 work but supplies no trace of a merged-history and closed/rejected-work search by this path. (`docs/design/specs/review-file/v1.md:840`, `brief.md:38`, `brief.md:219`)
- The local `nox -s gate` run passed spelling and docs, including all six docs-check tests and the link scan. The environment could not install packages for formatting, lint, types, the main test suite and the runtime licence scan. The frozen CI run shows all eight sessions succeeding and 2,141 tests passing. The pytest verification gate found no shipped test, and the test-environment gate found no changed dependency, test module or test-environment file. (`gate-logs/C4-ci.log:94`, `gate-logs/C4-ci.log:126`, `gate-logs/C4-verify.log:10`, `gate-logs/C4-testenv-collect.log:10`)
- To trace C5, start from C192's accepted reapproval and add or edit a separate settlement entry within the match window while leaving T and the staged row unchanged. R4's revision check still permits marking T, G2 can still accept T, and R3 binds the newly rendered `shown` as the approval baseline. §18.1 expressly bars pre-marking while settlement evidence is present and binds the whole set to the approval. C195's pre-marked settlement variant exercises the conflicting expectation directly. (`docs/design/specs/review-file/v1.md:641`, `docs/design/specs/review-file/v1.md:947`, `docs/design/specs/review-file/v1.md:1076`, `docs/design/specs/review-file/v1.md:1961`, `docs/design/proposals/draft/0005-beancount-ledger.md:3225`)
- To trace T5, save C192's U1 as rendered, with `-` on W. R5 preserves W's coverage, but U1 begins with `unrelated` set to null and W remains a judgement line. The write rule therefore records W in U1 and clears the previous record. Adding T's duplicate in C191 changes the match line and leaves the same write rule for W. (`docs/design/specs/review-file/v1.md:636`, `docs/design/specs/review-file/v1.md:1205`, `docs/design/specs/review-file/v1.md:1220`, `docs/design/specs/review-file/v1.md:1235`, `docs/design/specs/review-file/v1.md:1960`)

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — issue_205 (iteration 4), `docs/design/specs/review-file/v1.md`

Scope: this diff, judged against the iteration-3 human rulings (items 1–5) and the brief's (S3). All `path:line` references point to the patched tree at `$PDCA_TARGET`.

## Attempts that did not refute the fix

- **(P) and interim.** `grep -ciE '#199|i199|#204|i204|#205|i205|next revision|later revision|interim'` on `docs/design/specs/review-file/v1.md` prints 0, and `grep -c interim` prints 0.
- **Gate.** `gate-logs/C4-ci.log` shows `nox -s gate` all green, including `docs` (179 links, 0 broken). C4-verify is UNVERIFIABLE (docs only), as the brief expects.
- **The (K) pins, checked by hand.** I checked all nine pins against the new rows at `docs/design/specs/review-file/v1.md:840-858`, and every one is covered by the kind it pins:
  - reject → `:845`;
  - (e) → `:844`;
  - skip/keep/omitted → `:840`/`:842`;
  - orphaned under `other` → `:854`;
  - `Same = no` → `:851`/`:852`;
  - reapproval → `:846`/`:847`/`:848`;
  - create with `m` → `:853`.
- **Pre-mark condition and the revision carve-out.** This was the iteration-1 finding, and it is fixed. `v1.md:1078-1086` now rules out any new revision, including the one `resolve` gives. E4/U1 (`v1.md:1555-1557`) and C188 (`v1.md:1957`) agree with that.
- **G1 internal consistency.** The iteration-2 finding is fixed. `v1.md:937-940` lists which no-ops G1 lifts, and C47, C170, C171, C172 and C193 each line up with it.

## Findings

- NEEDS-HUMAN [human] — **The binding checkers could not be re-run here (verdict provisional).** The harness scripts are absent from this bundle: `results/issue_199/check-decision-table.py` (T), `check-table-ownership.py --diff` (R), `results/issue_203/check-pinned-cells.py` (K) and `check-0005-anchors.py` (8). `brief.md:200-205` makes their pasted output binding. So the deterministic red→green for (R) and (K) is unconfirmed by this pass. My hand check of the pins and the (P) grep both pass. This is a toolchain/bundle gap, not a refutation, and it is the same gap rounds 1 and 2 flagged.

- NEEDS-HUMAN [impl] — **The new R2-shared-line paragraph is not scoped, and it contradicts R5 and R1 for an `unverified` `search` row.**
  - **What the patch says.** `v1.md:1120-1129` applies to *any* `unverified` row: "`review-file` still writes `-` on every line of the row and no `u`, and a `-` there ends no judgement … `decide` finds that line by the row's `matched_entry`". But R5's matching exception (`v1.md:1205-1211`) covers only a `chosen` or `rebound` match.
  - **Concrete failing case.** Take E4 as written: `3b5d7f` is `search` on T (`v1.md:1545-1548`, `held_match` T `search` at `:1558-1559`), with a judgement covering W as in C192. The user adds an identical copy of T before U1.
  - **What happens.** R3 makes `held_match` `null` (`v1.md:547`, "or where R2 shows its `search` match on one line with an identical entry"). R4's new paragraph then has U1 write `-` on W's line and says that `-` ends nothing. Two other rules disagree:
    - R5 `v1.md:1198-1200` says `review-file` MUST write `u` on W's line;
    - R5 `v1.md:1221-1224` makes the unedited save's `-` on W end W's coverage.
  - **Second conflict.** The "found by `matched_entry`" abort for `u` on the T+copy line contradicts R1 `v1.md:361-363`: the proposed match's line is "never one found from the row's live `matched_entry`".
  - **Why no case catches it.** C191 (`v1.md:1960`) tests only `chosen` rows (X, and T in C192's variant).
  - **Fix.** Scope `v1.md:1120` to `chosen`/`rebound`, or widen R5 and R1 to match, and add a `search` case.

- NEEDS-HUMAN [impl] — **A `u` on the line of an `unverified` create's own entry is legal, and it records the row's own booking as "unrelated" to the row.**
  - **How the line got there.** Ruling 2 now shows the entry `c2d4e6` wrote as a line of kind `m` in its own settlement evidence: `v1.md:1565`, `v1.md:1583`, C187 `v1.md:1956`.
  - **Why nothing stops `u` there.** R5 *Syntax* (`v1.md:1148-1150`) allows `u` on any settlement-evidence line with the row line `?` or `s`. The new aborts cover only the line `held_match` names with `chosen`/`rebound` (`v1.md:1110-1118`) and the R2-shared `matched_entry` line (`v1.md:1120-1129`). A create has `matched_entry` `null`, so neither applies.
  - **Concrete case.** U1 with `u` on `c2d4e6.m5d7f9b1e3a46` and `?` on `c2d4e6` is accepted and records the row's own entry under `unrelated`.
  - **Consequence.** The step-7 closing-balance deferral (0005 §10.3; `AGENTS.md`, "leaving out exactly the entries a recorded 'unrelated' judgement … covers") then leaves out that entry. Yet the entry is in the ledger while its line still counts as not applied, so the account's assertion fails where it should defer.
  - **Fix.** This is the same contradiction that ruling 1 closed for a held match. Mirror that abort for the line of the row's own created entry, and add a case.

- NEEDS-HUMAN [impl] — **C195's outcome answers an input its Setup column does not list.** In C195 (`v1.md:1964`), the setup lists `u`+`?`, `u`+`s`, `u`+`x`, and the later review with `m` cleared plus `u`. The outcome also gives "With `x` alone: accepted, `3b5d7f` `rejected` … `evidence_only`". No such input appears in the setup. Either add "U1 with `x` on `3b5d7f` alone" to the setup or drop the sentence. C195 is ruling 1's new case, so this is in scope.

- NEEDS-HUMAN [human] — **C194's S2 group membership is asserted, not sourced, and G1's S2 reach depends on it.**
  - **The setup's own premise excludes the fee.** C194 (`v1.md:1963`) books `f8a0b2` against `c2d4e6` alone ("the one cash row its review showed for it"). 0005 `:3424-3426` binds a units booking to "the cash rows the review showed for it", and that set does not include the later fee `9a0b1c`.
  - **The link is transitive and runs through an applied row.** C194 still says rejecting `9a0b1c` takes `f8a0b2` with it. That holds only through `9a0b1c` → trade `c2d4e6` (S1 settlement) → `f8a0b2` (S2 pairing), and `c2d4e6` is `applied`, outside the rejection.
  - **0005 defers the rule.** 0005 `:3492` leaves "the undo, repair and `resolve` rules for trade groups" to the S2 specification, and C194 itself says pairing "is §18.2's".
  - **This is probably the only reachable shape.** "Units only against a validated cash side" means a cash row the units were booked against is never unresolved alongside them. So G1's "rows of an S2 trade group" clause (`v1.md:927-930`) may have no other reachable instance.
  - **For the human.** Is this transitive membership intended (ruling 3), or should C194 assert less and leave group membership open?

- NEEDS-HUMAN [human] — **(low; this extends a reading #204 already made) The patch now pre-marks rows that carry settlement evidence.**
  - 0005 §18.1 `:3229-3230` says that while a row has settlement evidence, it "is never pre-marked".
  - The patch extends #204's pre-mark (`v1.md:1020-1023`, which does not exempt such rows) to `unverified` rows on settlement accounts:
    - C193 (`v1.md:1962`) has U3 pre-mark F under `9a0b1c`;
    - C195 (`v1.md:1964`) has a later review pre-mark T under `3b5d7f`, whose evidence includes W.
  - This may be the accepted reading (an `m` the user chose, shown again, is not the pipeline's pre-mark). If so, it deserves a sentence. If not, it is a gap #204 opened that this patch widens. I am not asking for an in-PR fix if the human has already ratified #204's reading.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Advisory security review: review-file-unverified-rows-and-s2-groups (#205)

**Attacker-reachable inputs this diff touches: none.** The patch only changes the design spec `docs/design/specs/review-file/v1.md`. It changes no code, test or config, and the review file it describes is still designed only (`pipeline/review_file` is a stub; `.oss-scanner/threat_model.md:401`). The T2 gate agrees ("no security-relevant path touched", `gate-logs/T2-threat-model.log`).

The spec does describe how two untrusted inputs from the threat model are handled: input 5, the review file as handed back, which echoes memo text (`.oss-scanner/threat_model.md:503-505`), and input 1, the OFX memo text it echoes. So I checked the new rules against the properties under *How we rate severity* (`.oss-scanner/threat_model.md:893`). I found nothing:

- **Ledger writes / approval.** Every new `unverified` cell, G1's group rejection and the rebind (C181) are staging-only. In the patched spec each one says "nothing is written to the ledger", and every case says the ledger stays byte-identical (C13, C44–C48, C170–C195). No new path lets an entry reach the ledger without approval. The pre-mark is restricted so it cannot turn into an approval nobody gave (R4, *Pre-marking an `unverified` row*, patch hunk at spec ~:1076). It only goes where no new revision exists since the last approval, and the spec states "never a default the user saves" (C44, C188). That keeps "an entry is written that the user did not approve" closed. A reapproval still writes nothing.
- **Forged rows from memo text (input 5).** The new `#` comment above a pre-marked `unverified` row is fixed text written by Autobook, and "the parser takes nothing from it" (C187). It holds no memo, so it gives memo text no new way to pass for structure.
- **Double-booking / claims.** G1 releases the claims of rows it rejects, including rows the review never listed (C194). A rejected row is never booked again, and the entry it wrote stays in the ledger as the user's. An `applied` row in the group is left alone along with its claim (C194). An `m` on an `unverified` create is refused, not recorded (question 34, C13), so a row cannot be both matched and created. `u` on a held-match line aborts (C195). A different candidate under a held match exits 5 (C177, C184, C185). An edit on an `unverified` row exits 5 even where no search changes (C171, C174, C175). These close off the obvious ways to shift a claim through a review-file edit.
- **G1 lifting a refusal.** G1 overrides only a `no-op` and "never lifts an `exit 5`" (C171). A `create`/`confirm`/`match` in the same group as an `x`, a pre-marked `m` left as written included, refuses the file (C170, C193). So an `x` cannot hide a contradictory decision.
- **Privacy / fixtures.** The new example E4 and cases C170–C195 use only synthetic names and memos (`MUSTERMARKT`, `ZETA MARKT`, `KAUF MUSTER ETF`, `MUSTER ENTGELT`). They contain no IBAN, credential or document content.
- **Test coverage of the hostile case.** The patch ships no code, so there is no test for the C4-verify gate to run (`unverifiable`, expected for a spec-only change). The spec's own conformance cases do cover the adversarial edits as well as the friendly path: contradictory marks in a group (C170, C193), an edit hidden under `?`/`s` (C171, C174, C175), `u` on the held line (C195), and an orphaned claim after the review was written (C180, C183).

Nothing here needs a human. The spec leaves open whether a review shows an `unverified` create's own entry in screens other than the settlement screen (*Open questions*, the new "Left open" item). That is a design question for #129, not a security finding: if those entries were shown, the worst case would be a candidate line that the decide table already refuses to act on (`m` on an `unverified` create exits 5).

No findings.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Confirm the combined scope at sign-off and verify the prior-art search for the affected file — the brief leaves the split decision open and refers to #203 for prior art, while the supplied Git history contains only the folded-base snapshot (`brief.md:219`, `brief.md:237`, `docs/design/specs/review-file/v1.md:1270`).
- [ ] C4 Verification (red→green) — Obtain the exact binding checker runs for sign-off — the four scripts and their output are absent from this bundle, so the 9/9 pins, zero interim cells, unchanged unowned cells and 14 resolved proposal anchors were verified with independent checks (`brief.md:13`, `brief.md:122`, `brief.md:200`, `docs/design/specs/review-file/v1.md:805`).
- [ ] C5 Causal adequacy — Preserve the user's approval boundary when settlement evidence changes — a saved default `m` can replace the approved evidence while the revision and selected match stay unchanged, and C195 expects a pre-mark even with settlement evidence present (`docs/design/specs/review-file/v1.md:641`, `docs/design/specs/review-file/v1.md:1076`, `docs/design/specs/review-file/v1.md:1964`, `docs/design/proposals/draft/0005-beancount-ledger.md:3225`).
- [ ] T5 Judgment — Make the unchanged-save expectations in C191 and C192 agree with R5 — W retains coverage, but its legal judgement line still triggers R5's mandatory move of the stored judgement to the new review, although both cases expect nothing to be recorded (`docs/design/specs/review-file/v1.md:636`, `docs/design/specs/review-file/v1.md:1235`, `docs/design/specs/review-file/v1.md:1960`).
- [ ] Validation — fitness-to-purpose — Confirm that a single rejection may release the claims of every unresolved member, including members absent from the review — this is the recovery decision the specification delegates to the group rule while preserving ledger bytes (`docs/design/specs/review-file/v1.md:927`, `docs/design/specs/review-file/v1.md:1963`).
- [ ] **The binding checkers could not be re-run here (verdict provisional).** The harness scripts are absent from this bundle: `results/issue_199/check-decision-table.py` (T), `check-table-ownership.py --diff` (R), `results/issue_203/check-pinned-cells.py` (K) and `check-0005-anchors.py` (8). `brief.md:200-205` makes their pasted output binding. So the deterministic red→green for (R) and (K) is unconfirmed by this pass. My hand check of the pins and the (P) grep both pass. This is a toolchain/bundle gap, not a refutation, and it is the same gap rounds 1 and 2 flagged.
- [ ] **The new R2-shared-line paragraph is not scoped, and it contradicts R5 and R1 for an `unverified` `search` row.**
- [ ] **A `u` on the line of an `unverified` create's own entry is legal, and it records the row's own booking as "unrelated" to the row.**
- [ ] **C195's outcome answers an input its Setup column does not list.** In C195 (`v1.md:1964`), the setup lists `u`+`?`, `u`+`s`, `u`+`x`, and the later review with `m` cleared plus `u`. The outcome also gives "With `x` alone: accepted, `3b5d7f` `rejected` … `evidence_only`". No such input appears in the setup. Either add "U1 with `x` on `3b5d7f` alone" to the setup or drop the sentence. C195 is ruling 1's new case, so this is in scope.
- [ ] **C194's S2 group membership is asserted, not sourced, and G1's S2 reach depends on it.**
- [ ] **(low; this extends a reading #204 already made) The patch now pre-marks rows that carry settlement evidence.**
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/specs/review-file/v1.md)
- [ ] **A prerequisite is not finished. The base the brief relies on does not exist yet.** `dependency-state.json` lists `"204": {"exists": true, "state": "PLANNED"}`. Only #203 is `COMPLETE`. Every gate in the brief runs against "#204's accepted tree" or `$PDCA_VERIFY_BASE` "that carries #203's and #204's accepted patches" (brief :12, :17-19). That includes (R), (K), the red→green claim (:122-126) and the (P) BASE line numbers (:92-95). If this bundle runs now, the precondition at :20-23 stops it with no patch. The brief does handle that case cleanly, but the bundle should not start until #204 is accepted. Two more consequences: the (K) dry-run (:38) ran against the *rejected v6 table*, not against BASE, so nobody has observed the claimed red (K exits 1 on #204's tree). The BASE-only citations (`:775` on #203's base, and `:41-42`, `:809-811` "on BASE") also cannot be checked yet.
- [ ] **The K4 "create with `m` → exit 5" cell rests on a premise that 0005 §10.3 contradicts, and a pin locks it in.** The brief says (:49-55): "`decide` cannot hold a decision while it waits, so the file is refused". But 0005 says `decide` *does* hold staging-only decisions on `unverified` rows until `resolve` acts. At `0005-beancount-ledger.md:1648-1659`, "any decision (`a`, `m`, `x` …) on an `unverified` row, which is staging-only … recorded before batch selection and never part of the write batch (after an `a` or `m` the row stays `unverified` until `resolve` passes)". So there is another reading of §18.1 `:3097-3098` ("an `m` on an `unverified` create waits until its write is verifiably gone"): record the `m` staging-only and let it wait. That reading is at least as well supported as "refuse with exit 5". The pin at :36 (`Match=none; … Decision=match … => exit 5`) makes the exit-5 reading binding, and Do "never edits a pin" (:183-185). The human should settle this reading at sign-off rather than leave it to Do's report.
- [ ] **I could not check the tracker record from this sandbox.** The brief says it carries `notes.json` and `sources/`, but neither is in this run's inputs. Only `brief.md` and `dependency-state.json` are. Revision note (1) (:203) says #205 and #199 have no comments. I could not confirm that, or confirm that no maintainer constraint or failed prior attempt is being ignored. The brief's binding inputs are all harness files I cannot see: `results/issue_199/brief.md`, the v5/v6 sign-offs, `iteration-v6/patch.diff`, and the three checker scripts. So I could not check the "Settled decisions as amended by v5/v6" basis of (S3) either.
- [ ] **(P) has a small factual error and may conflict with (O).** (P) says "every match is a deferral (`v1.md:42, 360, 639, 747, 810, 1196, 1308, 1333`)". But `v1.md:1333` is the `[i199]:` link definition, not a deferral. The count of 8 is right (verified by grep on the target). Separately, (P) forbids any `#204` or `i204` in `v1.md`, while (O) (:99-101) requires the table to cite every #203/#204 rule. If #204's accepted text or the table cites #204 by issue number, the two criteria cannot both pass. The brief should say that (O) cites rules by rule ID, not by issue number.
- [ ] **The scope is two changes in one bundle (raised again for sign-off).** Beyond deciding the `unverified` cells, the brief also changes how `unverified` rows are rendered:
- [ ] size backstop — this slice is behaving oversized: 3 round(s) already spent (threshold 2). Recommend answering `iterate-plan` at sign-off and authoring the split in the re-plan (`pdca split`), rather than `iterate-do`: a slice that is too big yields implementation-shaped findings every round, and splitting authors briefs, which is Plan's beat.
- [ ] C1 Spec — Confirm prior art by file path before sign-off. The affected-path Git query yielded only the synthetic base commit, and the brief refers to #203 without supplying merged or closed/rejected search results (`brief.md:219`).
- [ ] C3 Change — Decide whether to authorize the G2 eligibility change needed for pre-marked reapprovals and the new question about showing a create's own entry. The brief freezes G2 and enumerates the permitted Open questions amendments (`docs/design/specs/review-file/v1.md:952`, `docs/design/specs/review-file/v1.md:2251`, `brief.md:127`).
- [ ] **(C) is breached in two places the brief does not allow, and the patch needs both.**
- [ ] **The brief's precondition fails as written on BASE.**
- [ ] **Rated below Low (no ledger write; nothing on the threat model's scale applies). Where: `docs/design/specs/review-file/v1.md:1069-1084` (*Pre-marking an `unverified` row*), and E4 at `:1525-1529`.** The new rule pre-marks `m` on an `unverified` `chosen`/`rebound` row whenever "a review record holds the approval". It also says that the new revision `resolve` gives a row "is no re-proposal" (`:1082-1084`). The brief allows the pre-mark only for rows "not re-proposed since their last approval (**no memo or revision change**)". 0005 §10.4 increments every `unverified` row's revision "so no old review can book it". So the patch treats a revision bump that the brief's wording excludes as harmless.
- [ ] external dependency: PDCA_VERIFY_BASE — unset in the Do leaf, and the brief's precondition command cannot exit 0 on BASE; Do used stack-base-tip 956a92c as BASE and built despite the stop rule. Accept the departure or iterate-plan.
- [ ] C1 Spec — Confirm the combined scope for group rejection and reapproval. Both use the same unverified cells, and splitting the work would reopen Plan at depth two (`brief.md:229`, `brief.md:237`, `docs/design/specs/review-file/v1.md:927`, `docs/design/specs/review-file/v1.md:1069`).
- [ ] C3 Change — Confirm the exception to the G2 freeze. Allowing G2 to revalidate an unverified row is needed for C45 and C190, and the brief expressly protects G2 (`brief.md:127`, `docs/design/specs/review-file/v1.md:951`, `docs/design/specs/review-file/v1.md:1090`).
- [ ] **The patch edits R4 prose that brief (C) freezes. G2 is named outright.**
- [ ] external dependency: PDCA_VERIFY_BASE — unset in the Do leaf, and the brief's precondition command cannot exit 0 on BASE (112 `Match=repaired` cells #204 made `unreachable`); Do used stack-base-tip 956a92c as BASE and built despite the stop rule. Accept the departure or iterate-plan.

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass (stub oracles).
- Unproven / needs manual run: anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: iterated-to-Plan
- Iteration delta (if iterating): Slice too big: 3 rounds spent (size backstop tripped), and each round fixes its list but turns up new contradictions, all where pre-marking/fresh reapproval of `unverified` rows meets R5's judgement lines. Split it in Plan (`autobook-pdca split 205`, --force at depth 2): - Child A: decide the `unverified` cells, G1 group rejection, and E4. Mechanically green as of v4: (T) 0, (R) 0 problems, (K) 9/9, (8) 0 unresolved, (P) 0 (see checker-outputs.txt). Keep the v3 rulings: K4 create+`m` stays exit 5; BASE = stack-base-tip 956a92c (112 repaired cells are not a stop); G2/(C) exceptions ratified; G1 cascade accepted. - Child B: pre-marking `unverified` rows + C145 fresh reapproval + the R4/R5 rendering prose. Its brief must resolve the v4 findings up front: 1. 0005 §18.1 :3229 says a row with settlement evidence "is never pre-marked", but C193/C195 pre-mark such rows, and a saved default `m` can swap in new evidence without fresh consent. 2. C191/C192: an unchanged save still triggers R5's mandatory judgement move, but both cases expect nothing recorded. 3. The R2-shared-line paragraph covers any `unverified` row but contradicts R5/R1 for `search` rows. Scope it to chosen/rebound or widen R5/R1, and add a `search` case. 4. `u` on the line of an `unverified` create's own entry is legal and records the row's own booking as unrelated. Mirror the held-match abort and add a case. 5. C195's outcome covers an `x`-alone input its setup never lists. 6. C194's S2 group membership runs transitively through an `applied` row while 0005 :3492 defers S2 group rules. Decide whether to assert it or leave it open.
- By / date: Eduard Ralph / 2026-12-13

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 5 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
