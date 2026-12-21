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
    - `BASE` is `v1.md` on the folded tree that carries #203's and #204's accepted
      patches (resolved as the precondition says). There is no fallback to `HEAD` or
      `main`: `main` has no decide table.
    - **Precondition, checked before any edit (as amended by the v3 sign-off ruling):**
      BASE is `$PDCA_VERIFY_BASE` where the driver sets it, otherwise the bundle's
      `stack-base-tip` (`956a92c`, `pdca-integrate: issue_204`, which folds #203's and
      #204's accepted patches). On BASE
      `check-table-ownership.py --interim BASE --own Status=unverified` reports only the
      112 `Status=unverified, Match=repaired` cells that #204 made `unreachable`; those are
      **not** a stop (human ruling, v3). Any other problem stops Do, which writes that in
      `build-notes.md` and produces no patch.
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
- C2 Reproduction (red pre-fix): none — N/A — close disposition (no patch to verify)
- C3 Change: none — patch.diff
- C4 Verification (red→green): none — N/A — close disposition (no patch to verify)
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — N/A — close disposition (no patch to verify)
- T2 Shape: none — N/A — close disposition (no patch to verify)
- T3 Runtime: none — N/A — close disposition (no patch to verify)
- T4 Contribution: none — N/A — close disposition (no patch to verify)
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

# Advisory review — SKIPPED (close disposition)

The reviewer leaf was skipped: this bundle's Plan concluded a close / no-fix disposition (split), so there is no patch to review.

- NEEDS-HUMAN — Confirm the close disposition 'split' (no patch was built). Override to a fix path (iterate-to-Do) if the close is wrong.


## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] Confirm the close disposition 'split' (no patch was built). Override to a fix path (iterate-to-Do) if the close is wrong.
- [x] C1 Spec — Confirm prior art by file path before sign-off. The affected-path Git query yielded only the synthetic base commit, and the brief refers to #203 without supplying merged or closed/rejected search results (`brief.md:219`).
- [x] C3 Change — Decide whether to authorize the G2 eligibility change needed for pre-marked reapprovals and the new question about showing a create's own entry. The brief freezes G2 and enumerates the permitted Open questions amendments (`docs/design/specs/review-file/v1.md:952`, `docs/design/specs/review-file/v1.md:2251`, `brief.md:127`).
- [x] **(C) is breached in two places the brief does not allow, and the patch needs both.**
- [x] **The brief's precondition fails as written on BASE.**
- [x] **Rated below Low (no ledger write; nothing on the threat model's scale applies). Where: `docs/design/specs/review-file/v1.md:1069-1084` (*Pre-marking an `unverified` row*), and E4 at `:1525-1529`.** The new rule pre-marks `m` on an `unverified` `chosen`/`rebound` row whenever "a review record holds the approval". It also says that the new revision `resolve` gives a row "is no re-proposal" (`:1082-1084`). The brief allows the pre-mark only for rows "not re-proposed since their last approval (**no memo or revision change**)". 0005 §10.4 increments every `unverified` row's revision "so no old review can book it". So the patch treats a revision bump that the brief's wording excludes as harmless.
- [x] external dependency: PDCA_VERIFY_BASE — unset in the Do leaf, and the brief's precondition command cannot exit 0 on BASE; Do used stack-base-tip 956a92c as BASE and built despite the stop rule. Accept the departure or iterate-plan.
- [x] **A prerequisite is not finished. The base the brief relies on does not exist yet.** `dependency-state.json` lists `"204": {"exists": true, "state": "PLANNED"}`. Only #203 is `COMPLETE`. Every gate in the brief runs against "#204's accepted tree" or `$PDCA_VERIFY_BASE` "that carries #203's and #204's accepted patches" (brief :12, :17-19). That includes (R), (K), the red→green claim (:122-126) and the (P) BASE line numbers (:92-95). If this bundle runs now, the precondition at :20-23 stops it with no patch. The brief does handle that case cleanly, but the bundle should not start until #204 is accepted. Two more consequences: the (K) dry-run (:38) ran against the *rejected v6 table*, not against BASE, so nobody has observed the claimed red (K exits 1 on #204's tree). The BASE-only citations (`:775` on #203's base, and `:41-42`, `:809-811` "on BASE") also cannot be checked yet.
- [x] **The K4 "create with `m` → exit 5" cell rests on a premise that 0005 §10.3 contradicts, and a pin locks it in.** The brief says (:49-55): "`decide` cannot hold a decision while it waits, so the file is refused". But 0005 says `decide` *does* hold staging-only decisions on `unverified` rows until `resolve` acts. At `0005-beancount-ledger.md:1648-1659`, "any decision (`a`, `m`, `x` …) on an `unverified` row, which is staging-only … recorded before batch selection and never part of the write batch (after an `a` or `m` the row stays `unverified` until `resolve` passes)". So there is another reading of §18.1 `:3097-3098` ("an `m` on an `unverified` create waits until its write is verifiably gone"): record the `m` staging-only and let it wait. That reading is at least as well supported as "refuse with exit 5". The pin at :36 (`Match=none; … Decision=match … => exit 5`) makes the exit-5 reading binding, and Do "never edits a pin" (:183-185). The human should settle this reading at sign-off rather than leave it to Do's report.
- [x] **I could not check the tracker record from this sandbox.** The brief says it carries `notes.json` and `sources/`, but neither is in this run's inputs. Only `brief.md` and `dependency-state.json` are. Revision note (1) (:203) says #205 and #199 have no comments. I could not confirm that, or confirm that no maintainer constraint or failed prior attempt is being ignored. The brief's binding inputs are all harness files I cannot see: `results/issue_199/brief.md`, the v5/v6 sign-offs, `iteration-v6/patch.diff`, and the three checker scripts. So I could not check the "Settled decisions as amended by v5/v6" basis of (S3) either.
- [x] **(P) has a small factual error and may conflict with (O).** (P) says "every match is a deferral (`v1.md:42, 360, 639, 747, 810, 1196, 1308, 1333`)". But `v1.md:1333` is the `[i199]:` link definition, not a deferral. The count of 8 is right (verified by grep on the target). Separately, (P) forbids any `#204` or `i204` in `v1.md`, while (O) (:99-101) requires the table to cite every #203/#204 rule. If #204's accepted text or the table cites #204 by issue number, the two criteria cannot both pass. The brief should say that (O) cites rules by rule ID, not by issue number.
- [x] **The scope is two changes in one bundle (raised again for sign-off).** Beyond deciding the `unverified` cells, the brief also changes how `unverified` rows are rendered:
- [x] C1 Spec — Confirm the combined scope for group rejection and reapproval. Both use the same unverified cells, and splitting the work would reopen Plan at depth two (`brief.md:229`, `brief.md:237`, `docs/design/specs/review-file/v1.md:927`, `docs/design/specs/review-file/v1.md:1069`).
- [x] C3 Change — Confirm the exception to the G2 freeze. Allowing G2 to revalidate an unverified row is needed for C45 and C190, and the brief expressly protects G2 (`brief.md:127`, `docs/design/specs/review-file/v1.md:951`, `docs/design/specs/review-file/v1.md:1090`).
- [x] **The patch edits R4 prose that brief (C) freezes. G2 is named outright.**
- [x] external dependency: PDCA_VERIFY_BASE — unset in the Do leaf, and the brief's precondition command cannot exit 0 on BASE (112 `Match=repaired` cells #204 made `unreachable`); Do used stack-base-tip 956a92c as BASE and built despite the stop rule. Accept the departure or iterate-plan.

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass (stub oracles).
- Unproven / needs manual run: anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: merged-wider
- Iteration delta (if iterating):
- By / date: Eduard Ralph / 2026-12-13

## 10. Act candidates (hints for the next Act review)
- (empty is the common case)
