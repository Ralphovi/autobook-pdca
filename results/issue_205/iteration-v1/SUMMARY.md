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

Review #205 settles staging-only decisions for `unverified` rows, atomic S2 group rejection, and fresh reapproval after re-proposal.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm prior art by file path before sign-off. The affected-path Git query yielded only the synthetic base commit, and the brief refers to #203 without supplying merged or closed/rejected search results (`brief.md:219`). |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, the folded-base table still had 448 interim cells, all owned by `unverified`, and failed five of nine pins (pre-fix `docs/design/specs/review-file/v1.md:844`). |
| C3 Change | NEEDS-HUMAN | Decide whether to authorize the G2 eligibility change needed for pre-marked reapprovals and the new question about showing a create's own entry. The brief freezes G2 and enumerates the permitted Open questions amendments (`docs/design/specs/review-file/v1.md:952`, `docs/design/specs/review-file/v1.md:2251`, `brief.md:127`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Obtain the exact binding checker runs for downstream sign-off. The independent re-run passed all nine pins and found zero interim cells, but the named harness checkers and their outputs were absent (`brief.md:200`, `docs/design/specs/review-file/v1.md:840`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Require fresh consent after a gate-result re-proposal as well as a memo-driven one. The renderer trusts a surviving approval, and §7 can re-propose a row with a new revision without a memo change (`docs/design/specs/review-file/v1.md:1069`, `docs/design/specs/review-file/v1.md:1080`, `docs/design/proposals/draft/0005-beancount-ledger.md:1153`). |
| T1 Structure | PASS | The table still has exactly one outcome per cell, and all referenced case IDs resolve. G1 spells out where group rejection can override a row outcome (`docs/design/specs/review-file/v1.md:805`, `docs/design/specs/review-file/v1.md:934`). |
| T2 Shape | PASS | The review examples use synthetic data, the patch touches only the design spec, and the threat-model gate found no relevant path (`docs/design/specs/review-file/v1.md:1498`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | This is a specification change, and the review-file entry point is still a stub. There is no changed runtime path to exercise (`src/autobook/pipeline/review_file.py:16`). |
| T4 Contribution | N/A | The contribution artifacts are absent by design at Check. The substantive audit runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Make the conformance evidence reachable. C173 leaves `m` beside `x` and aborts in stage 1, and E4 puts an S2 units row in the same interrupted batch as the cash rows whose validation is a prerequisite (`docs/design/specs/review-file/v1.md:1874`, `docs/design/specs/review-file/v1.md:1489`, `docs/design/proposals/draft/0005-beancount-ledger.md:3424`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm that exit 5 is the right user outcome for an `m` on an `unverified` create. If users should be able to record the match and wait for removal of the write, return to Plan to settle how that intent is stored and how the claim stays protected (`docs/design/specs/review-file/v1.md:2210`, `docs/design/proposals/draft/0005-beancount-ledger.md:1648`, `docs/design/proposals/draft/0005-beancount-ledger.md:3097`). |

The supplied file matched both blob IDs in the patch. I stashed the patch, checked the base, and restored the patch before checking the result. Across 3,360 table cells, none was added or lost and every non-owned outcome and case reference stayed the same. The independently expanded table counted 448 interim cells on the base, compared with 536 reported in the brief. The forbidden-marker scan went from 16 matching lines to zero, and all 14 proposal links resolved to named section headings. `brief.md:138`

Documentation and spelling passed locally. The offline full-gate run could not install Ruff, mypy, pytest or Hatchling. The frozen run completed all eight sessions and records 2,141 passing tests. The pytest red→green wrapper exited 77 because the patch ships no test, and the test-environment collection wrapper found no changed dependency, test or test-environment file. `gate-logs/C4-ci.log:94`, `gate-logs/C4-ci.log:126`, `gate-logs/C4-verify.log:10`, `gate-logs/C4-testenv-collect.log:10`

- The requested A6 pointer still sends readers to R6 for an `unverified` match under R1's general `approved` rule. Point it directly at R4, where the status and decision are specified. `docs/design/specs/review-file/v1.md:348`, `brief.md:92`
- Applying C173's stated edits to E4 leaves candidate `1c3e5a.m2a4c6e8b0d13` marked `m` below the new `x`. Explicitly clear that mark to reach the rejection. For E4's group cases, supply a sequence that first validates the two cash rows, then explains how the units operation and later conflict make all three unresolved together. `docs/design/specs/review-file/v1.md:339`, `docs/design/specs/review-file/v1.md:1529`, `docs/design/specs/review-file/v1.md:1512`, `docs/design/proposals/draft/0005-beancount-ledger.md:3476`

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue #205 (unverified rows, G1, E4, pre-marking)

I re-ran the red→green proof against the patched `v1.md` and against BASE (`git show HEAD:…/v1.md` in the target). I used the harness checkers read-only.

- **(T)** `check-decision-table.py`: green on both. BASE gives 63 rows, the patch gives 78 rows. Both have 3360 cells, 0 uncovered and 0 with more than one outcome.
- **(R)** `--diff BASE PATCHED --own Status=unverified`: exit 0. 560 cells are owned, 448 of them changed, with 0 problems.
- **(K)** BASE: exit 1, 5 of 9 pins fail. Patched: exit 0, 9 of 9 pass. This is a real red→green on the production artefact. The pins only guard the cells they name.
- **(P)** The grep prints 16 on BASE and 0 on the patch.
- **(8)** 0 unresolved anchors.
- **C4-ci** is green (`docs_links` reports 0 broken). C4-verify is UNVERIFIABLE because the patch only changes docs, which is legitimate.

The gates hold. The findings below are about how the judgement-only parts are read and about fixture consistency.

- NEEDS-HUMAN [impl] — **The pre-mark condition contradicts the brief, and the unedited E4 reapproves.** The brief's (S3) says: extend the pre-mark "only to rows **not re-proposed** since their last approval (**no memo or revision change**)". The patch carves revisions out instead, at `target/docs/design/specs/review-file/v1.md:1082-1084`: "The new revision that `resolve` gives a row it leaves `unverified` is no re-proposal". 0005 §10.4 increments the revision of every row it leaves `unverified` "so no old review can book it" (`0005:2229`). So on the brief's literal condition, no row coming straight out of a failed `resolve` is pre-marked. Only a row reapproved since that `resolve` would be.
  - **Concrete failing case:** E4 saved as written, C44 at `v1.md:1745`. `5e6f70` and `1c3e5a` are reapproved although the user marked nothing. Each row's last approval comes before `resolve`'s revision change, so under the brief both lines should be `-` and C44 should record nothing.
  - **Where this goes beyond the brief:** §10.4 also says that "a changed trade recognition, a correction hold or a changed gate result invalidates the approval" (`0005:2222-2223`). Nothing in the patch takes `approved` away in that case. Only a memo re-proposal does (`v1.md:1081-1082`, "`propose` MUST then set the row's `approved` to `null`"). So `review-file` still pre-marks `m` on a row whose approval 0005 has declared invalid, and an unedited save reapproves it. That is the "pre-filled default" the brief's invariant forbids.
  - **Fix:** apply the brief's condition as written. E4, C44, C46 and C187 would change to match. Alternatively, the human explicitly signs off on the carve-out.
- NEEDS-HUMAN [human] — **(C) is breached in two places the brief does not allow, and the patch needs both.**
  - **G2 changed.** (C) says "the file-level rules G2/G3 are unchanged", but the patch amends G2 at `v1.md:952` ("still `approved` or `unverified`"). Without that change, G2 refuses every re-asserted `match` on an `unverified` row, and pin 7 (`Same=yes => record` for `match`), C44 and C190 become exit 5 at file level. So the brief's (C) conflicts with its own K4 pin.
  - **Edited column redefined.** The patch redefines R4's **Edited** column for `unverified` rows at `v1.md:783-784` ("whether or not a search changes"). That definition is R4 prose and is not on (C)'s list of allowed sentences. It is needed for the (e) carry-forward (an expense-to-expense edit with `s` → exit 5).
  - Both changes look necessary. The human should accept them as scope exceptions, not leave them as unlisted drift.
- NEEDS-HUMAN [human] — **The brief's precondition fails as written on BASE.**
  - Running `check-table-ownership.py --interim base-v1.md --own Status=unverified` exits 1 with 112 problems. These are all `unverified × Match=repaired` cells at BASE line 860, which #204 made `unreachable` rather than interim.
  - This is an overlap between the `--own Status=unverified` predicate and #204's `--own Match=repaired`, not a missing fold. BASE does carry #204: C200–C209 and the `repaired` rows are present.
  - Still, the brief says "If either fails, Do stops … and produces no patch". Do went ahead. Confirm the waiver, and fix the predicate (exclude `Match=repaired`) for later children.
- NEEDS-HUMAN [impl] — **E4's group fixture contradicts itself.**
  - E4 is introduced as "As `review-file` writes it" (`v1.md:1520`), yet the block "leaves out" `f8a0b2` (`v1.md:1516-1517`).
  - C47 (`v1.md:1748`) deletes "the lines of `9a0b1c` and `f8a0b2`", but `f8a0b2` has no lines to delete.
  - C187 (`v1.md:1888`) answers "what `review-file` writes and records" with "as in E4's block", which says nothing about `f8a0b2`'s record.
  - Decide whether E4's review lists `f8a0b2`, then make the block and C47/C187 agree. G1 explicitly covers "one its review does not list", so either way works, but the fixture must pick one.
- NEEDS-HUMAN [impl] — **The new R5 sentence conflicts with C188.** `v1.md:1173-1174` says that on an unverified row left unmarked, "the row is otherwise written as a pre-marked one". R4 (`v1.md:1074-1075`) makes the "clearing this m records nothing" comment part of writing a pre-marked `unverified` row. C188 (`v1.md:1889`) expects "no comment on clearing an `m`". Narrow the R5 sentence to the candidate-line marks (no `u`, `-` everywhere) so it cannot be read as requiring that comment.
- **Fixture nit, not tagged:** `3b5d7f` is a trade line on `Aktiva:Zweitbroker:Verrechnung`, the second broker's settlement account. The E4 block shows it with the first broker's clearing account, `Aktiva:Broker:Clearing`. Cosmetic.

**Attempted to refute and could not:**
- G1 against C170/C171/C172. G1 never lifts an `exit 5`, and every outcome change it makes is a rejection.
- K4 `create`+`m` → exit 5. The reading is contested, but it is surfaced honestly in Open question 34, as the brief requires.
- The orphan rebind keeping the row `unverified` (C181–C184) against the approved-row precedents C135/C140.
- The `unreachable` claim for `search`/`chosen` × `Offer=orphan` × `match` × `Same=yes`. Under `unverified`, only a rebind changes the entry, so no line can stand for the orphaned `matched_entry`.
- (R) passing for the wrong reason. Every non-owned cell's outcome is byte-identical after normalisation. The (P) grep is 0, and the `[i205]` definition is gone.
<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory): issue_205, review-file v1, `unverified` rows

**Attacker-reachable inputs this diff touches:** the patch changes only a design spec (`docs/design/specs/review-file/v1.md`) and ships no code. The rules it specifies cover four inputs from the threat model: the review file as handed back (item 5), OFX memo text that re-proposes a row (item 1), hand edits to matched entries that orphan a claim (item 4, other writers), and `resolve --keep-current`. Following *Known gaps*, every finding below is a finding against the design.

## Findings

- NEEDS-HUMAN [human] — **Rated below Low (no ledger write; nothing on the threat model's scale applies). Where: `docs/design/specs/review-file/v1.md:1069-1084` (*Pre-marking an `unverified` row*), and E4 at `:1525-1529`.** The new rule pre-marks `m` on an `unverified` `chosen`/`rebound` row whenever "a review record holds the approval". It also says that the new revision `resolve` gives a row "is no re-proposal" (`:1082-1084`). The brief allows the pre-mark only for rows "not re-proposed since their last approval (**no memo or revision change**)". 0005 §10.4 increments every `unverified` row's revision "so no old review can book it". So the patch treats a revision bump that the brief's wording excludes as harmless.
  - **Concrete case:** E4 as written. `resolve` has bumped every row's revision, yet `5e6f70` and `1c3e5a` are pre-marked. Saving the file unchanged (C44) records a reapproval of both, and the user typed nothing.
  - **What limits the harm:**
    - the decision is staging-only and never enters the write batch (0005 §10.3, `0005:1648-1659`);
    - G2 re-checks the review fingerprint and the claim (`v1.md:940-953`);
    - a memo re-proposal still nulls the approval and removes the pre-mark (C188, `:1889`);
    - an orphaned claim is never pre-marked.
  - **What remains:** a default the user did not set can feed the reapproval that a later attended `resolve` validates against. The patch reads 0005 consistently: only a re-proposal invalidates the approval (§18.1, `0005:3093-3096`). The brief's parenthetical reads otherwise. Under the brief's literal wording E4/C44/C187 would pre-mark nothing. Which reading the human wants is a scope decision on the v6 "medium" pre-mark advisory, so this is not something the builder should iterate on.

## Checked, no finding

- **Review-file structure (item 5).** The new `#` comment's text is fixed by Autobook, carries no memo text, and "the parser takes nothing from it" (`:1076-1077`). Row structure still comes from the parser alone. Parser abuse cases are an existing *Known gap*, and this diff does not widen them.
- **Edits on `unverified` rows.** The *Edited* column now counts every typed-over account on an `unverified` row as an edit, even where no search changes (`:783-785`). Every such decision except `x` exits 5 (table row at `:844`; C174, C175). This is stricter than before, so an edit can never pass as a reapproval.
- **Unapproved or duplicate writes.** I looked for a table cell for `unverified` that produces a write and found none. Every `record` outcome is staging-only, and every case says the ledger is byte-identical. An `m` on an `unverified` create exits 5 (`:853`), so a row cannot be both matched and created, and no double booking is introduced.
- **G1 group rejection (`:927-939`).**
  - It only rejects: no write, claims released, the entries left as the user's. That is the safe direction (a relinquished entry is then never removed by undo).
  - It never lifts an `exit 5` (C171). A `create`/`confirm`/`match` on a group member in the same file refuses the file (C170).
  - Each rejected row gets a new revision, so a stale review's `a` on a member exits 3 (C48, `:1749`).
  - It reaches rows the review does not list (`f8a0b2`). 0005 §10.3 requires this ("group-aware … never one alone").
- **Chosen and rebound matches.** G2's widened clause accepts a re-asserted match on an `unverified` row only where the row still holds the held entry with the same `match_source`, and the fingerprint check stays in place (`:940-953`). Re-binding an `unverified` row records staging only, under G2 (C181). A second rebind exits 5 (C184).
- **Fixtures.** E4 and the new cases use visibly synthetic data: `Muster…`, `Zeta Markt`, a placeholder ULID, and made-up account names. They contain no IBANs or real memos.
- **Gates.** T2 (threat-model touch) passes with "no security-relevant path touched", which is correct for a docs-only change to a designed-only component. C4-verify is UNVERIFIABLE because the patch is docs only, as the brief expects.

No other security finding.
<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Confirm prior art by file path before sign-off. The affected-path Git query yielded only the synthetic base commit, and the brief refers to #203 without supplying merged or closed/rejected search results (`brief.md:219`).
- [ ] C3 Change — Decide whether to authorize the G2 eligibility change needed for pre-marked reapprovals and the new question about showing a create's own entry. The brief freezes G2 and enumerates the permitted Open questions amendments (`docs/design/specs/review-file/v1.md:952`, `docs/design/specs/review-file/v1.md:2251`, `brief.md:127`).
- [ ] C4 Verification (red→green) — Obtain the exact binding checker runs for downstream sign-off. The independent re-run passed all nine pins and found zero interim cells, but the named harness checkers and their outputs were absent (`brief.md:200`, `docs/design/specs/review-file/v1.md:840`).
- [ ] C5 Causal adequacy — Require fresh consent after a gate-result re-proposal as well as a memo-driven one. The renderer trusts a surviving approval, and §7 can re-propose a row with a new revision without a memo change (`docs/design/specs/review-file/v1.md:1069`, `docs/design/specs/review-file/v1.md:1080`, `docs/design/proposals/draft/0005-beancount-ledger.md:1153`).
- [ ] T5 Judgment — Make the conformance evidence reachable. C173 leaves `m` beside `x` and aborts in stage 1, and E4 puts an S2 units row in the same interrupted batch as the cash rows whose validation is a prerequisite (`docs/design/specs/review-file/v1.md:1874`, `docs/design/specs/review-file/v1.md:1489`, `docs/design/proposals/draft/0005-beancount-ledger.md:3424`).
- [ ] Validation — fitness-to-purpose — Confirm that exit 5 is the right user outcome for an `m` on an `unverified` create. If users should be able to record the match and wait for removal of the write, return to Plan to settle how that intent is stored and how the claim stays protected (`docs/design/specs/review-file/v1.md:2210`, `docs/design/proposals/draft/0005-beancount-ledger.md:1648`, `docs/design/proposals/draft/0005-beancount-ledger.md:3097`).
- [ ] **The pre-mark condition contradicts the brief, and the unedited E4 reapproves.** The brief's (S3) says: extend the pre-mark "only to rows **not re-proposed** since their last approval (**no memo or revision change**)". The patch carves revisions out instead, at `target/docs/design/specs/review-file/v1.md:1082-1084`: "The new revision that `resolve` gives a row it leaves `unverified` is no re-proposal". 0005 §10.4 increments the revision of every row it leaves `unverified` "so no old review can book it" (`0005:2229`). So on the brief's literal condition, no row coming straight out of a failed `resolve` is pre-marked. Only a row reapproved since that `resolve` would be.
- [ ] **(C) is breached in two places the brief does not allow, and the patch needs both.**
- [ ] **The brief's precondition fails as written on BASE.**
- [ ] **E4's group fixture contradicts itself.**
- [ ] **The new R5 sentence conflicts with C188.** `v1.md:1173-1174` says that on an unverified row left unmarked, "the row is otherwise written as a pre-marked one". R4 (`v1.md:1074-1075`) makes the "clearing this m records nothing" comment part of writing a pre-marked `unverified` row. C188 (`v1.md:1889`) expects "no comment on clearing an `m`". Narrow the R5 sentence to the candidate-line marks (no `u`, `-` everywhere) so it cannot be read as requiring that comment.
- [ ] **Rated below Low (no ledger write; nothing on the threat model's scale applies). Where: `docs/design/specs/review-file/v1.md:1069-1084` (*Pre-marking an `unverified` row*), and E4 at `:1525-1529`.** The new rule pre-marks `m` on an `unverified` `chosen`/`rebound` row whenever "a review record holds the approval". It also says that the new revision `resolve` gives a row "is no re-proposal" (`:1082-1084`). The brief allows the pre-mark only for rows "not re-proposed since their last approval (**no memo or revision change**)". 0005 §10.4 increments every `unverified` row's revision "so no old review can book it". So the patch treats a revision bump that the brief's wording excludes as harmless.
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/specs/review-file/v1.md)
- [ ] external dependency: PDCA_VERIFY_BASE — unset in the Do leaf, and the brief's precondition command cannot exit 0 on BASE; Do used stack-base-tip 956a92c as BASE and built despite the stop rule. Accept the departure or iterate-plan.
- [ ] **A prerequisite is not finished. The base the brief relies on does not exist yet.** `dependency-state.json` lists `"204": {"exists": true, "state": "PLANNED"}`. Only #203 is `COMPLETE`. Every gate in the brief runs against "#204's accepted tree" or `$PDCA_VERIFY_BASE` "that carries #203's and #204's accepted patches" (brief :12, :17-19). That includes (R), (K), the red→green claim (:122-126) and the (P) BASE line numbers (:92-95). If this bundle runs now, the precondition at :20-23 stops it with no patch. The brief does handle that case cleanly, but the bundle should not start until #204 is accepted. Two more consequences: the (K) dry-run (:38) ran against the *rejected v6 table*, not against BASE, so nobody has observed the claimed red (K exits 1 on #204's tree). The BASE-only citations (`:775` on #203's base, and `:41-42`, `:809-811` "on BASE") also cannot be checked yet.
- [ ] **The K4 "create with `m` → exit 5" cell rests on a premise that 0005 §10.3 contradicts, and a pin locks it in.** The brief says (:49-55): "`decide` cannot hold a decision while it waits, so the file is refused". But 0005 says `decide` *does* hold staging-only decisions on `unverified` rows until `resolve` acts. At `0005-beancount-ledger.md:1648-1659`, "any decision (`a`, `m`, `x` …) on an `unverified` row, which is staging-only … recorded before batch selection and never part of the write batch (after an `a` or `m` the row stays `unverified` until `resolve` passes)". So there is another reading of §18.1 `:3097-3098` ("an `m` on an `unverified` create waits until its write is verifiably gone"): record the `m` staging-only and let it wait. That reading is at least as well supported as "refuse with exit 5". The pin at :36 (`Match=none; … Decision=match … => exit 5`) makes the exit-5 reading binding, and Do "never edits a pin" (:183-185). The human should settle this reading at sign-off rather than leave it to Do's report.
- [ ] **I could not check the tracker record from this sandbox.** The brief says it carries `notes.json` and `sources/`, but neither is in this run's inputs. Only `brief.md` and `dependency-state.json` are. Revision note (1) (:203) says #205 and #199 have no comments. I could not confirm that, or confirm that no maintainer constraint or failed prior attempt is being ignored. The brief's binding inputs are all harness files I cannot see: `results/issue_199/brief.md`, the v5/v6 sign-offs, `iteration-v6/patch.diff`, and the three checker scripts. So I could not check the "Settled decisions as amended by v5/v6" basis of (S3) either.
- [ ] **(P) has a small factual error and may conflict with (O).** (P) says "every match is a deferral (`v1.md:42, 360, 639, 747, 810, 1196, 1308, 1333`)". But `v1.md:1333` is the `[i199]:` link definition, not a deferral. The count of 8 is right (verified by grep on the target). Separately, (P) forbids any `#204` or `i204` in `v1.md`, while (O) (:99-101) requires the table to cite every #203/#204 rule. If #204's accepted text or the table cites #204 by issue number, the two criteria cannot both pass. The brief should say that (O) cites rules by rule ID, not by issue number.
- [ ] **The scope is two changes in one bundle (raised again for sign-off).** Beyond deciding the `unverified` cells, the brief also changes how `unverified` rows are rendered:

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
- Iteration delta (if iterating): Auto-iterate (round 1): rebuilding for the implementation-level findings — C4 Verification (red→green) — Obtain the exact binding checker runs for downstream sign-off. The independent re-run passed all nine pins and found zero interim cells, but the named harness checkers and their outputs were absent (`brief.md:200`, `docs/design/specs/review-file/v1.md:840`).; C5 Causal adequacy — Require fresh consent after a gate-result re-proposal as well as a memo-driven one. The renderer trusts a surviving approval, and §7 can re-propose a row with a new revision without a memo change (`docs/design/specs/review-file/v1.md:1069`, `docs/design/specs/review-file/v1.md:1080`, `docs/design/proposals/draft/0005-beancount-ledger.md:1153`).; T5 Judgment — Make the conformance evidence reachable. C173 leaves `m` beside `x` and aborts in stage 1, and E4 puts an S2 units row in the same interrupted batch as the cash rows whose validation is a prerequisite (`docs/design/specs/review-file/v1.md:1874`, `docs/design/specs/review-file/v1.md:1489`, `docs/design/proposals/draft/0005-beancount-ledger.md:3424`).; **The pre-mark condition contradicts the brief, and the unedited E4 reapproves.** The brief's (S3) says: extend the pre-mark "only to rows **not re-proposed** since their last approval (**no memo or revision change**)". The patch carves revisions out instead, at `target/docs/design/specs/review-file/v1.md:1082-1084`: "The new revision that `resolve` gives a row it leaves `unverified` is no re-proposal". 0005 §10.4 increments the revision of every row it leaves `unverified` "so no old review can book it" (`0005:2229`). So on the brief's literal condition, no row coming straight out of a failed `resolve` is pre-marked. Only a row reapproved since that `resolve` would be.; **E4's group fixture contradicts itself.**; **The new R5 sentence conflicts with C188.** `v1.md:1173-1174` says that on an unverified row left unmarked, "the row is otherwise written as a pre-marked one". R4 (`v1.md:1074-1075`) makes the "clearing this m records nothing" comment part of writing a pre-marked `unverified` row. C188 (`v1.md:1889`) expects "no comment on clearing an `m`". Narrow the R5 sentence to the candidate-line marks (no `u`, `-` everywhere) so it cannot be read as requiring that comment.. Deferred, not addressed here: 11 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-13

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 5 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
