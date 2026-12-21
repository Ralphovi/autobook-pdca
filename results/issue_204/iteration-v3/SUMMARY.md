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

Review #204’s draft specification for applied-row retries, orphan repairs, and how re-reviews show recorded matches and paused accounts.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Decide which exceptions to the unchanged-review guarantee are intentional. The draft withdraws a chosen match when identical entries share a line, withdraws some approved creates or confirms, and refuses the whole file when the repaired match is orphaned again (`brief.md:140`, `docs/design/specs/review-file/v1.md:1430`, `docs/design/specs/review-file/v1.md:1612`, `docs/design/specs/review-file/v1.md:1553`). |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, the folded base had 1,120 interim owned cells and passed 5 of 12 pins and failed all three retry pins (`brief.md:132`). |
| C3 Change | NEEDS-HUMAN | Confirm that #204 may amend #203’s C138 and extend G3 to a review carrying a chosen or rebound match. The changes affect the contract for the existing cases even though every unowned table outcome is unchanged (`brief.md:125`, `docs/design/specs/review-file/v1.md:852`, `docs/design/specs/review-file/v1.md:1531`, `docs/design/specs/review-file/v1.md:1561`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Obtain the binding T/R/K and anchor checker results on the folded base. Those scripts and outputs were absent from the review bundle. Independent red→green, docs, and spelling checks passed, and the frozen CI log records the full gate passing (`brief.md:122`, `brief.md:174`, `gate-logs/C4-ci.log:126`, `gate-logs/C4-verify.log:10`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Make the restored claim’s state depend on the live ledger. If the user restores the original entry before withdrawing the repair, the unconditional “orphaned claim restored” can keep the account paused despite a resolvable claim (`docs/design/specs/review-file/v1.md:802`, `docs/design/specs/review-file/v1.md:844`, `docs/design/specs/review-file/v1.md:884`, `docs/design/proposals/draft/0005-beancount-ledger.md:1420`). |
| T1 Structure | PASS | Expansion found one outcome for every one of 3,360 table combinations and zero unresolved case references (`docs/design/specs/review-file/v1.md:701`, `docs/design/specs/review-file/v1.md:750`). |
| T2 Shape | PASS | The widened review record preserves the distinction between an offered search match and a saved user choice, so an `a` with a cleared pre-mark still decodes from the review record. The patch changes only the draft spec, and the threat-model gate found no security-relevant path touched (`docs/design/specs/review-file/v1.md:549`, `docs/design/specs/review-file/v1.md:690`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | This is a draft specification. The renderer entry point is a stub, and the patch changes no runtime file (`src/autobook/pipeline/review_file.py:16`, `gate-logs/C4-testenv-collect.log:10`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check, and the substantive audit runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Give C34 a fixture that allows both marks and remove the applied-row rationale from the split unverified cell as directed by the previous sign-off. C34 currently fails before it can test preservation of an unrelated judgement (`docs/design/specs/review-file/v1.md:1250`, `docs/design/specs/review-file/v1.md:1432`, `docs/design/specs/review-file/v1.md:785`, `brief.md:210`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm that a current file showing an earlier orphan may rebind or reject its replacement, and that #129 will preserve an approved repair when apply queues it. Those choices govern whether the user can resolve the current claim and whether withdrawal can still recover the previous applied state (`docs/design/specs/review-file/v1.md:710`, `docs/design/specs/review-file/v1.md:1787`, `docs/design/specs/review-file/v1.md:1793`). |

## Independent evidence

- The target’s base and working file matched both blob IDs in the patch. I stashed the patch, checked the base’s interim precondition, then restored the patch and checked its bytes. The ownership and pins went from 1,120 interim owned cells and 5/12 pins passing to zero interim owned cells and 12/12 pins passing. The comparison found zero changed unowned table outcomes, zero retired issue markers, and 13 references to proposal 0005, all by section anchor. These were independent checks of the available artifacts.
- Local `nox -s gate` completed spelling and docs, including 178 relative links with zero broken. Its formatting, lint, type, test, and licence sessions stopped at package installation because the runner could not resolve the requested distributions. The frozen run completed those sessions with 2,141 tests passing. The bundle pytest gate exited 77 because the patch ships only the spec. The test-environment gate found no changed dependency or test path (`gate-logs/C4-ci.log:95`, `gate-logs/C4-ci.log:134`, `gate-logs/C4-verify.log:10`, `gate-logs/C4-testenv-collect.log:10`).
- Prior art was checked by `docs/design/specs/review-file/v1.md` in the local folded history and in GitHub’s closed PRs and issues. Merged PR #201 was the only matching file among the closed review-file PRs checked. The supplied brief records the rejected v4–v6 attempts, and the expanded table has neither overlapping outcomes nor gaps. The rejected diffs were outside the review bundle, so their disposition still relies on the brief’s carry-forward (`brief.md:190`). [Merged PR #201](https://github.com/Ralphovi/autobook/pull/201), [parent issue #199](https://github.com/Ralphovi/autobook/issues/199).

## Findings and sign-off decisions

- **C5.** Extend C158 with a distinct sequence: after the repair from Q to Q′, restore Q while Q′ remains eligible and identifiable, then clear the repair’s `m`. The table and G2 allow restoration if Q is unclaimed. Specify that Q’s claim is live when it resolves and that the pause clears if no other claim or provisional rebind causes it. The original C158 still covers a missing Q (`docs/design/specs/review-file/v1.md:802`, `docs/design/specs/review-file/v1.md:844`, `docs/design/specs/review-file/v1.md:1551`).
- **T5.** Tracing C34 against stage 1 gives exit 5 on its first save. E3’s second file offers `no_chosen_match` and carries no pre-mark, so its initial `m` is refused. That offer also forbids the later `u` if G uses the same setup. Use a fixture such as E3’s first, single-currency `no_create` review, with the no-create offer retained and separate candidate lines for `m` and `u`. Check that clearing the pre-mark preserves coverage, then that an unmarked review with a judgement-eligible line can end it. Separately, drop the stale applied-row clause and its accompanying explanation while retaining the `unverified` no-op (`docs/design/specs/review-file/v1.md:334`, `docs/design/specs/review-file/v1.md:914`, `docs/design/specs/review-file/v1.md:967`, `docs/design/specs/review-file/v1.md:1233`, `docs/design/specs/review-file/v1.md:1432`, `docs/design/specs/review-file/v1.md:1833`).
- **Human sign-off.** Settle the unchanged-review exceptions and the authority of a current review that showed a previous orphan before #32 and #194 adopt the contract. In C160, saving untouched also blocks other decisions in the file. The GBP variant in C167 does pin the account-wide pause comment, and the plan-review response in the brief leaves moving the pause to another cycle to the maintainer (`docs/design/specs/review-file/v1.md:1553`, `docs/design/specs/review-file/v1.md:1560`, `docs/design/specs/review-file/v1.md:1785`, `brief.md:199`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — issue #204 (review-file: applied rows, the applied-orphan repair, pre-marking on re-review)

Scope: `patch.diff` against `$PDCA_TARGET/docs/design/specs/review-file/v1.md`. BASE is `v1.md` at the target's HEAD (`73656a9`, the pre-fix base that folds in #203). I re-ran the brief's checkers read-only from the harness `results/` tree.

## The evidence (red → green): reproduced, and it is not a tautology

- `check-gates.json` does not carry the brief's binding proof. Its only gating rows are `nox -s gate` (pass) and C4-verify (`unverifiable`, docs-only). (T), (R) and (K) do not appear there, so I re-ran them myself:
  - **Precondition:** `--interim BASE --own Status=unverified,applied --own Match=repaired` exits 0, so #203 is folded in.
  - **(R) red:** `--diff BASE BASE` exits 1, with 1,099 "owned cell still interim" lines. On the old table these point at `v1.md:789-791`.
  - **(R) green:** `--diff BASE PATCHED` exits 0, reporting "1120 owned (1120 changed), 0 problems".
  - **(K) red:** on BASE it exits 1 with 7 of 12 pins failing.
  - **(K) green:** on the patched tree all 12 pins pass, exit 0.
  - **(T):** exits 0 on the patched tree: 60 rows, 3360 cells, none uncovered or with two outcomes.
  - **(8):** exits 0 (13 fragments, 0 unresolved).
  - **(P):** `grep -c "#199\|i199\|#204\|i204"` prints 0 (17 on BASE). Every reference-style link in `v1.md` has a definition.
- The checkers parse the real table at `v1.md:750-811`, not a copy of it, and the (K) pins name specific outcome kinds. A blanket `exit 5` or `no-op` could not pass all twelve. I found no way for the proof to pass for the wrong reason.
- (R) has teeth outside the owned cells. As a probe, I deleted the carried-over clause "and an `applied` row is never booked again" from the `unverified` row at `v1.md:785`. (R) then exits 1 ("was … / now …"). So the two earlier sign-offs asked to drop that clause, and (R) forbids it. The builder kept it word for word and explains why at `v1.md:1832-1838`. That is the right call under (R), and I do not count it as a refutation.

## The fix: refutation attempts

- **Attempted and failed:**
  - **K3 retry and withdrawal** (`v1.md:789-794`). The rows are mutually exclusive. They match §8.2's "a no-op and the rest of the file is processed" and §18.1's "changes only through `autobook undo` (except §8.2's orphan repair)" (`0005-beancount-ledger.md:3354-3355`).
  - **(a)** (`v1.md:793`, C150). Correct.
  - **Point 7's rebind and reject** (`v1.md:795-796`). Correct.
  - **Re-rebind keeping `human_correction` whole** (`v1.md:810`). Correct.
  - **v5 decision 7** (`v1.md:802-803`). Correct.
  - **`applied`/Offer `orphan`/`match`/Same `yes` → no-op** (`v1.md:791`) against `approved`'s exit 5 at `v1.md:773`. This asymmetry is safe: the no-op records nothing, and the orphan stays (C163).

- NEEDS-HUMAN [human] — The patch does not fully restore the brief's invariant: "A re-review of a decided row, saved unchanged, never withdraws or changes what was decided". It restores it only for a `chosen` or `rebound` match that stands alone on its line. Two cases break it:
  - **Rows decided with `a`.** `v1.md:1613-1616` (question 12) states that an `approved` create or confirm not pre-marked by §12 is written `?`. Saved unchanged, the row is withdrawn to `pending` by `v1.md:754`.
  - **Identical copies (R2).** Where an identical copy has joined the entry, `review-file` writes no `m` (`v1.md:870-873`). Saved unchanged, the row decodes as `keep`. C32 (`v1.md:1430`) shows this for a `chosen` match: `pending`, with Q released.
  - **Concrete case with no conformance case:** a `repaired` row with a copy of Q′.
    1. After C153, the user adds an identical copy of Q′.
    2. The next review shows Q′×2 on one line, `-`, `held_match` `null`.
    3. Saved unchanged, the row decodes as `keep` with Orphaned `no`. Row `v1.md:802` silently withdraws the repair: the row is `applied` again, Q's orphaned claim is restored, and the account is paused again.
    4. `m` on a line with a count aborts (question 9), so the user cannot keep the repair from any review while the copy exists.
  - All of this follows 0005 §10.3's implicit withdrawal, and the brief itself asks for "nothing pre-marked where no line stands for that entry alone". The overclaim is in the brief's invariant, not in the table.
  - **For the human:** either accept that an unchanged save withdraws in the R2 case, and add the `repaired`+R2 case so it is visible in *Conformance*, or ask for a refusal or keep-and-report outcome like question 28's. Changing the outcome is a design decision, not a builder fix.

- The patch changes the BASE case C138 (`v1.md:1448`; the setup becomes "its `m` on R pre-marked … with that `m` cleared"). Read literally, brief (C) forbids this: "every case on BASE except C14 … unchanged except by (A)". The edit is a consequence of A3/point 5: under the new pre-marking rule, the old setup ("`held_match` `null`" for an `approved` `rebound` row) can no longer occur. C138's outcome (exit 5) is unchanged. I raise it for completeness. It is not a defect.

## The verdict: where a confirming reviewer might rationalize

- `check-gates.json` reports `"overall": "pass"`, but none of its gating rows checks the brief's success criterion. `nox -s gate` only proves the Markdown lints and the links resolve. If someone reads that as "(R)/(K)/(T) green", the reasoning is unsupported by `check-gates.json` itself. My independent re-run above confirms they are green, so the verdict holds, but on that re-run, not on the gate file.
- (O), "no added sentence states an outcome the table covers", is only partly respected. Question 12 (`v1.md:1616-1627`), question 30 (`v1.md:1783-1786`) and the pre-marking paragraph (`v1.md:878-881`, "they drop no claim") restate outcomes the table owns, for example "the file is refused". I checked each against rows 754-756 and 802-803, and they agree today. That makes them a drift risk, not a present contradiction, so I raise no finding.

Bottom line: I tried to refute the evidence (red→green, tautology, parallel copy), the K3 / point 7 / v5-decision-7 cells, the `applied`-row asymmetries and the link and grep criteria, and could not. The one substantive gap is the R2 identical-copy withdrawal on unchanged save, including the untested `repaired` case. That is a decision for the human. Everything else holds.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Advisory security review — issue_204 (review-file: applied rows, applied-orphan repair, pre-marking on re-review)

**Attacker-reachable inputs this diff touches:** only through design text. The patch is docs-only (`docs/design/specs/review-file/v1.md`; T2 gate: "no security-relevant path touched"). It specifies how `decide` and `review-file` treat two inputs the threat model calls untrusted: **the review file as handed back** (threat model, *Where untrusted input enters*, item 5: it echoes memo text, so its structure must come from the parser) and **the ledger's other writers** (item 4: the user or an editor changing a matched entry, which orphans a claim). No code, fixture, dependency or model path changes.

## What I checked (no finding)

- **Can an unchanged re-review write an entry the user did not approve? (Critical class.)** No. Pre-marking (`v1.md:866-882`) writes only `m` on an already-recorded `chosen`/`rebound` match, with `?` on the row line. It never writes `a` (`v1.md:1605-1612`, question 12), and it marks no `search` match and no `applied` row (question 29, C33). A matched row writes nothing to the ledger. The repair and its withdrawal are both "nothing is written to the ledger" / "byte-identical" (`v1.md:795-796`, C153, C154, C158, C161). Pre-marking an `m` the user chose before does not erode abstention: it proposes nothing the user did not decide, and G2 re-runs the predicate and the fingerprint check (C136, C156, C159).
- **Can memo text forge structure?** The new `#` pause comment (`v1.md:884-893`) is written by `review-file` from staging state, not from memo text. The parser "takes nothing from it", and the existing R1 rule says structure comes from the review record (`held_match`, `fx_offered`), never from the file (`v1.md:147`, `:196-197`, C60, C103). The widened legality of `m` (`v1.md:325-345`, `:573-578`) depends only on the record's `held_match`, never on file text, so memo text cannot make a line pre-markable.
- **Double booking / an `applied` row changed:** every non-repair change to an `applied` row is `exit 5` (`v1.md:790-794`, C14, C150, C151, C152). C150 covers the sharp case: a review with `held_match` `null` decodes `a` as a create on an applied `search` row, and that create is refused rather than replayed. The withdrawal of a repair whose claim is orphaned is refused instead of dropping the claim (`v1.md:803`, C159, C160).
- **Privacy / fixtures:** the new fixtures (F7, F8, C24–C34, C150–C169) use synthetic merchants ("ZETA MARKT"), synthetic hex IDs and the ULID-shaped header from the existing examples. They contain no IBAN, credential, document or correspondent name. The pause comment carries no account name or memo, and the file stays local in any case.

## Findings

- NEEDS-HUMAN [human] — **Rating: none of the threat model's listed outcomes. Matched rows only, no ledger write, so at most Low.** `v1.md:795-796` and `:810` versus `#203`'s `:772`. **Input:** a still-current review file, which the user controls, saved against a claim that was orphaned again after the user's own later repair. The offer `orphan` does not record *which* orphaned claim the review showed. The patch's question 30 admits this (`v1.md` question 30: "a review of an earlier orphan that is still current can rebind, or reject, such a row too"). The `applied` and `repaired` rows therefore accept a decision from a file that showed a different state. **Reproducer, all synthetic, from E6:**
  1. Run C153 (repair `c9e2d5` to Q' via F8) and C162 (`apply` validates it).
  2. The user edits Q' to Q'' (C163).
  3. Save F8, which was written before the repair and showed the orphan on Q, with `x` on `c9e2d5`. Under `:796` this records `rejected` and releases the claim: a validated `applied` row is undone by a file that predates the user's own repair. With `m` on R instead, `:795` records a repair to R.

  For `pending`/`approved` `rebound` rows, `#203`'s `:772` refuses exactly this case for this reason (C140). The two treatments of the same hazard are now inconsistent. Nothing reaches the ledger, and G2 still checks the predicate and the claims, so this is a staging-integrity concern ("one decision per row", §18.1), not a booking one. The fix is a design choice (record the shown orphaned identity in the review record, or refuse as `:772` does), and question 30 already flags it "to confirm". It is the human's call, not a rebuild.
- Observation, not a NEEDS-HUMAN item: C164–C167 show where the pause comment appears, but no case deletes or edits it and checks that nothing changes, the way C60 does for the no-create comment. The general rule (`v1.md:893`, `:196-197`) already covers this, and the comment's text is not attacker-supplied, so I'm not raising it.

No other finding: none of the patch's changes gives an attacker-controlled input (memo text, a ledger edit) a path to a ledger write, a forged row, a float, a privacy leak or a double booking that the table does not refuse.
<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Decide which exceptions to the unchanged-review guarantee are intentional. The draft withdraws a chosen match when identical entries share a line, withdraws some approved creates or confirms, and refuses the whole file when the repaired match is orphaned again (`brief.md:140`, `docs/design/specs/review-file/v1.md:1430`, `docs/design/specs/review-file/v1.md:1612`, `docs/design/specs/review-file/v1.md:1553`).
- [ ] C3 Change — Confirm that #204 may amend #203’s C138 and extend G3 to a review carrying a chosen or rebound match. The changes affect the contract for the existing cases even though every unowned table outcome is unchanged (`brief.md:125`, `docs/design/specs/review-file/v1.md:852`, `docs/design/specs/review-file/v1.md:1531`, `docs/design/specs/review-file/v1.md:1561`).
- [ ] C4 Verification (red→green) — Obtain the binding T/R/K and anchor checker results on the folded base. Those scripts and outputs were absent from the review bundle. Independent red→green, docs, and spelling checks passed, and the frozen CI log records the full gate passing (`brief.md:122`, `brief.md:174`, `gate-logs/C4-ci.log:126`, `gate-logs/C4-verify.log:10`).
- [ ] C5 Causal adequacy — Make the restored claim’s state depend on the live ledger. If the user restores the original entry before withdrawing the repair, the unconditional “orphaned claim restored” can keep the account paused despite a resolvable claim (`docs/design/specs/review-file/v1.md:802`, `docs/design/specs/review-file/v1.md:844`, `docs/design/specs/review-file/v1.md:884`, `docs/design/proposals/draft/0005-beancount-ledger.md:1420`).
- [ ] T5 Judgment — Give C34 a fixture that allows both marks and remove the applied-row rationale from the split unverified cell as directed by the previous sign-off. C34 currently fails before it can test preservation of an unrelated judgement (`docs/design/specs/review-file/v1.md:1250`, `docs/design/specs/review-file/v1.md:1432`, `docs/design/specs/review-file/v1.md:785`, `brief.md:210`).
- [ ] Validation — fitness-to-purpose — Confirm that a current file showing an earlier orphan may rebind or reject its replacement, and that #129 will preserve an approved repair when apply queues it. Those choices govern whether the user can resolve the current claim and whether withdrawal can still recover the previous applied state (`docs/design/specs/review-file/v1.md:710`, `docs/design/specs/review-file/v1.md:1787`, `docs/design/specs/review-file/v1.md:1793`).
- [ ] The patch does not fully restore the brief's invariant: "A re-review of a decided row, saved unchanged, never withdraws or changes what was decided". It restores it only for a `chosen` or `rebound` match that stands alone on its line. Two cases break it:
- [ ] **Rating: none of the threat model's listed outcomes. Matched rows only, no ledger write, so at most Low.** `v1.md:795-796` and `:810` versus `#203`'s `:772`. **Input:** a still-current review file, which the user controls, saved against a claim that was orphaned again after the user's own later repair. The offer `orphan` does not record *which* orphaned claim the review showed. The patch's question 30 admits this (`v1.md` question 30: "a review of an earlier orphan that is still current can rebind, or reject, such a row too"). The `applied` and `repaired` rows therefore accept a decision from a file that showed a different state. **Reproducer, all synthetic, from E6:**
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/specs/review-file/v1.md)
- [ ] **The prerequisite isn't met, and the target tree doesn't have what the brief builds on.** `dependency-state.json` lists `"203": {"exists": true, "state": "PLANNED"}`. #203 is planned, not accepted. But the brief targets "Ralphovi/autobook @ main (built on the base that folds #203's accepted result)" and says "BASE ... `git show HEAD:…` before your change". On the target as it stands, `docs/design/specs/review-file/v1.md` has no decide table, no `interim` cells, no `held_match` (grep finds 0 hits for each) and no A1/A2/A3/A7 to widen. R4 is still a stub: `v1.md:639` "Specified in the next revision (#199)". If Do starts before #203's accepted tree is the base, the (R) red→green is meaningless: `check-table-ownership.py` has no owned cells to find interim. The brief's `HEAD:` fallback would also take a BASE that lacks #203. Hold this bundle until #203 is ACCEPTED, and make `$PDCA_VERIFY_BASE` (not `HEAD`) mandatory.
- [ ] **I couldn't check the defect against the tracker thread.** My inputs had no `notes.json` and no `sources/`, only `brief.md` and `dependency-state.json`. The problem statement rests on the parent brief `results/issue_199/brief.md` and its v5/v6 sign-offs. Those are in the harness, not in this bundle. The brief makes the parent binding ("Where this brief and the parent differ, this brief wins"). Nobody at this stage can confirm that the #204 issue thread actually asks for the pause comment and the Open question 24/25 additions. A human should confirm the #204 thread before sign-off.
- [ ] **(P) `grep -c "#199\|i199"` = 0 pulls in a deferral the brief doesn't assign.** On the target, `v1.md:1300-1311` (Left open: "The proposed automatic trade match is not in the review record") ends with "Both halves go to the next revision ([#199][i199]), with R4: the record must say which line was the proposed match, and the revision must say what a changed answer means when the file is read again". That question is about re-reading a decided row, which is this child's subject. The brief's In-scope list (Open questions 12, 24, 25 and the interim question) doesn't name it, and neither does #205's. If #203 doesn't re-point it, Do has to change it to reach (P)=0, which is an unplanned decision about `reviews.baselines`. Otherwise (P) fails. Assign it explicitly to #203, #204 or #205. The same check applies to `v1.md:42`, `:360`, `:639`, `:747`, `:810` and `:1196`: confirm that #203 re-points each one.
- [ ] **Three changes are bundled as one.** The brief carries (1) deciding the `applied`/`repaired` cells (K3 and the Point 7 repair), (2) the pre-marking rule that closes Open question 12, with amendments A1, A2, A3 and A7 reaching *Conventions*, R3 `fx_offered`, *Fields* and *Scope*, and (3) Point 6/(f), the pause comment. The pause comment is a separate `review-file` output rule, and the brief itself says it "changes no stage 1 or stage 2 outcome". So (R) can't check it, and a reviewer has to judge it alone. The brief already rates difficulty as high. Point 6 could move to #205 or to its own child, which would shrink what Do has to get right.
- [ ] **The scope list doesn't match the success criterion.** (S2) Point 6 requires that "the parent brief's exit-0 cases on `Aktiva:Bank:Waehrungskonto` each name the row kind that makes the second `m` legal". Those cases are edits to existing cases, presumably #203's or the parent's. But the In-scope case list is only "C150–C169, C24–C34 and C14", and Out-of-scope says "any cell outside (R)". If those cases fall outside that range, Do either breaks the scope or fails the criterion. List their case numbers.
- [ ] **Some criteria can't be checked from this brief.** "(O), (6), (7), (8), (C): as in #203" points to gates defined only in #203's brief, which isn't in this bundle. Under "Left to judgement", every owned cell's outcome is checked by hand against 0005 §8.2 and §18.1. The only mechanical check is (R), and it only proves that the owned cells are no longer `interim` and that other cells didn't change. It doesn't prove they're right. Paste the (O) through (C) definitions in, and add at least one case per K3 branch with an expected exit code (accepted / exit 5), so a reviewer can check cells against cases rather than against prose.
- [ ] **The withdrawal rule may conflict with the current Open question 12.** `v1.md:1190-1193` says that a withdrawn rebind "for a rebound orphan restores the orphaned claim and pauses matching in the account again". The brief's withdrawal rule makes `keep`/`omitted` on an orphaned `approved`/`repaired` row exit 5 instead. That reverses what the spec currently says. The brief records it as "v5 decision 7" plus a new Open question 25, but it doesn't say the closed Open question 12's text is being contradicted. The rewrite of Open question 12 should state the reversal and cite v5 decision 7, so the reviewer doesn't treat it as drift.
- [ ] size backstop — this slice is behaving oversized: 2 round(s) already spent (threshold 2). Recommend answering `iterate-plan` at sign-off and authoring the split in the re-plan (`pdca split`), rather than `iterate-do`: a slice that is too big yields implementation-shaped findings every round, and splitting authors briefs, which is Plan's beat.
- [ ] C3 Change — Decide whether to authorize the C138 fixture rewrite and the R5 rule that keeps existing unrelated judgements when marks are suppressed. The brief protects existing cases and authorizes suppressing the printed `u`. The R5 addition also changes what a saved `-` can withdraw (`brief.md:100`, `brief.md:125`, `docs/design/specs/review-file/v1.md:1520`, `docs/design/specs/review-file/v1.md:960`).
- [ ] T5 Judgment — Confirm the rejected rounds were checked for this exact file. The path search confirmed merged PR #201, while the brief refers to #203 for the rejected v4–v6 evidence (`brief.md:190`). [Merged PR #201](https://github.com/Ralphovi/autobook/pull/201)
- [ ] `docs/design/specs/review-file/v1.md:803`: an `approved`/`repaired` row whose claim on the repair's entry is orphaned, decided `keep`/`omitted`, gives **exit 5 for the whole file**. This hits the rubric's *Failure granularity* class (a per-row problem halts the batch). **Concrete failing case:** after C153, the user edits Q′ into Q″. `review-file` writes a fresh F9 (the row gets offer `orphan` and `held_match` `null`, so nothing is pre-marked). The user marks `a` on unrelated rows and leaves `c9e2d5` at `?`. The whole file is refused, and so is every other current review that lists the row, until the user marks `m` or `x` on it. This conflicts with 0005 §8.2 (`0005-beancount-ledger.md:1483-1484`: "Leaving the row at `?` keeps the orphan, and matching in that account stays paused"). It also departs from the table's own per-row rule for the same orphan-keeping situation, `v1.md:756`: an `approved` `chosen`/`rebound` row that is orphaned gets `no-op` with a report. Brief pin "v5 decision 7, orphaned" requires this outcome, and Q30 (`v1.md:1758`ff) acknowledges it. A human should confirm that whole-file refusal is meant, and that a per-row no-op plus report (as at :756) was considered and rejected.
- [ ] `v1.md:810` (and `:795` for `rebound`) against `v1.md:772`: a stale `orphan` review is handled in opposite ways. Row :772 refuses a different `m` under a rebound row that is orphaned again, because "the offer `orphan` does not record which orphaned claim the review showed" (shown by C140, `v1.md:1522`, last step). Rows :810 and :795 *record* the same kind of input. **Concrete case:** after C153, the user edits Q′ into Q″. F8, written before the repair and showing the orphan on Q with lines Q′ and R, is still current. F8 saved with `m` on `c9e2d5.m8a1d6c3f5e20` (R) reaches :810 and records a re-rebind to R, although F8 never showed that Q′ had been edited. No case shows this. C160 (`:1542`) and C169 use fresh reviews only. Q30 mentions the hazard in general terms ("a review of an earlier orphan that is still current can rebind, or reject, such a row too"). The point-7 pin forces the :795 outcome. Still, the reason :772 refuses applies equally to :810, which is not pinned. A human should decide whether :810 should refuse as :772 does, or whether the asymmetry should be shown by a case.
- [ ] C32 (`v1.md:1419`): a re-review saved **unchanged** withdraws a recorded `chosen` match (`pending`, Q released) when R2 merges Q with an identical copy. That breaks the brief's own *Invariant to restore* ("A re-review of a decided row, saved unchanged, never withdraws or changes what was decided"). The brief's (S2) also says "nothing pre-marked where no line stands for that entry alone (R2)". The builder followed (S2), so the brief contradicts itself. A human should choose between this withdrawal and some other outcome, such as a refusal or a no-op with a report like :756.
- [ ] C1 Spec — Decide whether an unchanged review may withdraw a chosen match when identical entries prevent pre-marking. C32 withdraws the approval and releases the claim, which conflicts with the brief’s unchanged-review invariant (`docs/design/specs/review-file/v1.md:754`, `docs/design/specs/review-file/v1.md:1426`).
- [ ] C3 Change — Confirm prior art by the changed spec’s file path before sign-off. The target exposes one synthetic base commit, and the brief names rejected parent rounds without a check of merged and closed work by path (`docs/design/specs/review-file/v1.md:750`).
- [ ] C5 Causal adequacy — Decide whether an earlier review may authorize changes to a different orphan. After F8 repairs Q to Q′ and Q′ is edited again, F8 can reject the new orphan or rebind it to R even though it only showed the orphan on Q (`docs/design/specs/review-file/v1.md:810`, `docs/design/specs/review-file/v1.md:811`, `docs/design/specs/review-file/v1.md:1781`).
- [ ] An R5 amendment falls outside the brief's permitted list. The brief's (C) says R5 is unchanged except by (A). A3 permits only "no `u` under a pre-marked row, and `-` on every other line" (`v1.md:950-952` here). The patch also changes R5's replacement semantics (`v1.md:964-970`): under a review whose `held_match` is `chosen`/`rebound`, a `-` no longer ends coverage, even after the user clears the `m`. The user must then wait for a review that does not pre-mark the row (C34). The change is defensible, because without it pre-marking would silently erase judgements, and it answers iteration 1's finding. But it is a behavioural change to R5 that (A) does not list, and (R)/(K) cannot see it. The human should accept it as an amendment or move it to #205/a follow-up.
- [ ] Iteration 1's finding on `v1.md:785` cannot be fixed under the brief's own gate. The carry-forward asked Do to drop "…and an `applied` row is never booked again" from the now `unverified`-only row (still present at `v1.md:785`). I applied exactly that edit to a scratch copy and re-ran (R): **128 problems** ("cell outside this child changed", `unverified` cells). The binding checker compares outcome text, so Do correctly left the clause. This is not a builder defect. Route it to #205, which owns those cells, or let the human waive (R) for a wording-only change.
- [ ] Low (no ledger change; a decision is lost without any visible sign). `v1.md:1426` (C32) and `v1.md:1606-1608` (question 12). **Input:** another ledger writer (threat model item 4). For example, the user's editor or Fava saves an identical copy of an entry the user already chose as a match. **What goes wrong:** R2 then shows the entry and its copy on one line, so `review-file` writes no `m` and `held_match` `null`. The user saves the re-review **unchanged**, and the row's approved chosen match is silently withdrawn: `pending`, match cleared, claim released. The brief's invariant to restore says that "a re-review of a decided row, saved unchanged, never withdraws or changes what was decided". The file gives no sign that saving it as written drops a recorded decision. Unlike the pause, no comment marks the row. Nothing reaches the ledger: the duplicated entry makes the next search ambiguous, so the row is queued (`?`), not pre-marked `a`. That keeps this Low. **Shows it:** C32 as written. E6, F1 saved with `m` on `c9e2d5.m2c8f4a6e1b97` and recorded; add a byte-identical copy of Q to the ledger; write a review; save it unchanged. Result: `c9e2d5` is `pending` with Q released. The behaviour is disclosed and follows the brief's point 5 rule ("nothing pre-marked where no line stands for that entry alone (R2)"). The human should decide whether that is acceptable, or whether `review-file` should add a `#` comment above such a row (as it does for the pause) or refuse the unchanged save, as question 28 does for orphans. Changing this moves a settled rule, so it is not an `[impl]` fix.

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
- Iteration delta (if iterating): Rejected: brief-level contradictions a rebuild cannot resolve; two pinned outcomes and the review record must change. Human decisions to fold into the re-plan: 1. Identical copy (R2) — keep the decision, never withdraw on an unchanged save. When R2 suppresses the `m` on an approved row with a recorded chosen/rebound/repaired match, the review record notes "recorded match held, not marked"; review-file writes a `#` comment above the row saying the match is kept and why it is not marked; `?` on that row decodes as no-op (approval and claim kept). Withdrawal requires removing the duplicate first, or `x`. Rewrite C32 accordingly and add the `repaired` + identical-copy-of-Q′ case. Restates the invariant without the R2 exception. 2. `v1.md:803` (v5 decision 7, orphaned) — split the pin by what the review showed: review shows the current orphan (Offer=orphan) and row left at `?`/keep → no-op + report, orphan kept, account stays paused (0005 §8.2 :1483, consistent with `:756`); review predates the orphan (Offer=other) with keep/omitted → exit 5 as now. 3. Stale orphan (`:795`/`:810`) — record the shown orphaned claim's identity in the review record whenever Offer=orphan; for applied/repaired rows, `m`/`x` is accepted only if that identity is the current orphan, otherwise exit 5. Fresh reviews still resolve; stale ones cannot. Leave #203's `:772` untouched (follow-up in §10). 4. Authorize both amendments: the C138 fixture rewrite and the R5 rule (a `-` under a review whose held_match is chosen/rebound ends no coverage). Add them to the permitted-amendment list. 5. Drop the `:785` "an applied row is never booked again" clause instruction from #204; route it to #205, which owns the unverified cells. Also carry into the rebuild: C5 — withdrawing a repair takes the restored claim's state from the live ledger (restore Q while Q′ eligible → claim live, pause clears if nothing else causes it; extend C158). T5 — give C34 a fixture allowing both marks (e.g. E3's first single-currency no_create review). Keep the pause comment in #204 (no split needed for it).
- By / date: Eduard Ralph / 2026-12-13

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 7 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
- Revisit #203's `v1.md:772` (stale-orphan refusal on pending/approved rebound rows) to use #204's recorded shown-orphan identity, so fresh reviews can resolve it and stale ones are refused consistently.
