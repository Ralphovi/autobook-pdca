# Result — issue 211 / review-file-unverified-rendering-and-premark

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: 
- Success criterion: In the patched tree (BASE plus this patch):
  - **Precondition.**
    - BASE is `origin/main` (`3e067b0` or later). It carries #210, #216, #215 (PR #291) and #196 (PR #290).
    - On BASE, all of these hold (checked on `3e067b0`, 2026-12-24):
      - (T) exits 0;
      - (K) exits 0 with `11 pins, 0 failing`;
      - `check-table-ownership.py --diff BASE BASE --own Status=unverified` exits 0;
      - #215's (P) command prints at most 3 (it prints 3), and its (P2) command prints 0;
      - the (P) deferral grep below prints 4.
    - If any of these fails, Do stops, reports and produces no patch.
  - **(T)** `python3 -I results/issue_199/check-decision-table.py <v1.md>` exits 0.
  - **(K)** `python3 -I results/issue_203/check-pinned-cells.py --pins-from results/issue_211/brief.md <v1.md>` exits 0 with `11 pins, 0 failing`. The pins:
    - `pin: Status=unverified; Match=none,search,chosen; Orphaned=no; Offer=other; Edited=yes; Decision=reject => record`
    - `pin: Status=unverified; Match=none,search,chosen; Orphaned=no; Offer=other; Edited=yes; Decision=create,confirm,match,skip,keep => exit 5`
    - `pin: Status=unverified; Match=none,search,chosen; Orphaned=no; Offer=other; Edited=no; Decision=skip,keep,omitted => no-op`
    - `pin: Status=unverified; Match=none,search,chosen; Orphaned=no; Offer=other; Edited=no; Decision=reject => record`
    - `pin: Status=unverified; Match=search,chosen; Orphaned=no; Offer=other; Decision=confirm,match; Same=no; Edited=no => exit 5`
    - `pin: Status=unverified; Match=search,chosen; Orphaned=no; Offer=other; Decision=confirm,match; Same=yes; Edited=no => record`
    - `pin: Status=unverified; Match=none; Orphaned=no; Offer=other; Decision=match; Same=no; Edited=no => exit 5`
    - `pin: Status=unverified; Match=none; Orphaned=no; Offer=other; Decision=create; Same=yes; Edited=no => record`
    - `pin: Match=rebound,repaired => unreachable`
    - `pin: Orphaned=yes => unreachable`
    - `pin: Offer=orphan => unreachable`
  - **(R) No outcome changes (mechanical freeze).** Both of these exit 0:
    - `python3 -I results/issue_199/check-table-ownership.py --diff BASE <v1.md> --own Status=unverified`
    - the same command with `--own Status=pending`

    In `--diff` mode the script requires every cell that is **not** owned to keep its *Outcome* (`results/issue_199/check-table-ownership.py:15`, `:121`). So the `unverified` run freezes every cell of every other status, and the `pending` run freezes every `unverified` cell. Together they freeze every cell's *Outcome*. Only the *Cases* column may gain case IDs. `build-notes.md` lists each row touched.
  - **(S) Settled rules**, each with a case:
    - **The pre-mark condition.** These clauses are **added to** every exclusion that already stops a pre-mark, and replace none of them:
      - R4's own exclusions: a `search` match, and an `applied` row (`v1.md:1030-1031`);
      - 0005's never-pre-mark rules: `0005:1226-1228`, `:1259-1260`, `:1295`, `:1332-1333`, `:1374-1375`, `:1436-1437`, `:3057-3058`, `:3434-3439`, `:3516-3517`, `:3537-3538`, `:3541`, `:3886-3887`.

      R4 says so in one sentence. An `m` is pre-marked on an `unverified` row only where all of these hold:
      - R4's *Pre-marked* branch holds for the row (*What #291 changed*, item 1);
      - the row has not been re-proposed since its last approval, meaning it has the same revision as the review record holding the approval (`0005:1732-1741`, `0005:3465-3470`);
      - its settlement evidence set is empty (resolution 1).
    - The `#` comment above a pre-marked row says that clearing the `m` records nothing. It has a place in R12's list and a row in R12's wording table.
    - **Without a pre-mark:**
      - `held_match` names the match line with `chosen`;
      - `-` is written on every line, with no `u`;
      - a hand-typed `m` there decodes as a `match` with `Same = yes`: the fresh reapproval, shown on the E4 row `5e6f70` (offer `no_chosen_match`), which this patch adds;
      - R5 states what the renderer writes on that line.

      The render rule (R4), the record contract (R3, `held_match`) and the decode rule (R1, where `m` is legal) must agree. An unchanged save and a typed `m` on U1's held line must each decode one way only.
    - **G2** accepts a re-asserted `match` on a row still `approved` **or `unverified`**.
    - **`u` aborts:**
      - on the held line (stage 2);
      - on the R2 shared line for `chosen` (resolution 3);
      - on the create's own entry (resolution 4).
    - **E4's U2:**
      - U2 is written after U1 is saved with `m` typed on M's and X's lines;
      - a re-proposed variant leaves its row unmarked;
      - a variant with settlement evidence leaves its row unmarked.
    - The cases #210 left: C45's and C177's `5e6f70` halves, and C46's U2 half. Add a case that tells an illegal `a` on `5e6f70` from its legal typed `m`.
    - Finding 6 is settled per resolution 6.
  - **(P)** All of these hold:
    - `grep -ciE '#199|i199|#204|i204|#205|i205|#211|i211|next revision|later revision|interim' docs/design/specs/review-file/v1.md` prints `0` (it prints 4 on BASE). No deferral to this issue survives, and its link definition goes.
    - #215's (P) command still prints at most 3, so this patch reintroduces no orphan, rebind, repair or pause text:

      ```
      grep -iE 'orphan|rebound|rebind|repair|paus' <v1.md> | grep -vE '^\| Status \| Match \| Orphaned \|' | grep -vE '^\|[^|]*\|[^|]*\|[^|]*\|[^|]*\|[^|]*\|[^|]*\|[^|]*\| unreachable' | wc -l
      ```
    - #215's (P2) command still prints `0`:

      ```
      awk -F'|' '/^\|/ && $9 ~ /^ *unreachable/ && tolower($9) ~ /orphan|rebound|rebind|repair|paus/' <v1.md> | wc -l
      ```
    - No withdrawn case ID comes back: none of C145 to C148, C178, C181 to C186 (or any other ID the *Conformance* withdrawn lists name) has a table row.
  - **(D) The new cases exist (mechanical).** This command prints at least `6`:

    ```
    grep -cE '^\| C(18[7-9]|19[0-9]|21[0-9]) \|' <v1.md>
    ```

    It prints `0` on BASE. `build-notes.md` maps each new case ID to the (S) bullet or resolution it covers. These must each have their own case:
    - the not-re-proposed row with settlement evidence left unmarked (resolution 1);
    - the `search` shared-line row (resolution 3);
    - `u` on the create's own entry (resolution 4);
    - the fresh reapproval: a typed `m` on `5e6f70`'s held line, decoded `match` with `Same = yes`;
    - the `5e6f70` illegal `a` against the legal typed `m`;
    - C191/C192 as an unchanged save (resolution 2);
    - C195's `x`-alone input (resolution 5).
  - **(O)** No sentence this patch adds states an outcome the table covers. Rules are cited by rule ID. No file-level override is added.
  - **(C) Unchanged:**
    - These stay as they are on BASE:
      - R1, R3, R6 and *Conventions*, except the R3 `held_match` sentence that (S) requires;
      - R7 to R11 and R13; R12 except the new comment's list entry and wording row;
      - G1 and G3, and L1;
      - every table *Outcome*;
      - every BASE case, C13 and C220 to C226 included, except where (S) re-sets a v4-derived case or adds to C45, C46 and C177.
    - The prose that changes is limited to:
      - R4 *Pre-marking an `unverified` row* (new, beside *Pre-marking on a re-review*), the new live check under *Live check*, and its entry in *Order of the checks* (resolution 4);
      - G2's re-assertion sentence;
      - the R5 sentences on `-`/`u` under an `unverified` row, and resolution 2's sentence;
      - the R2 shared-line rule for `unverified` rows, as an extension of *A match held, not marked*;
      - R12's list entry and wording row for the new comment;
      - the removal of the #211 deferral sentences and of the `[i211]` link;
      - E4's U2 block;
      - *Conformance*'s case-range sentence;
      - the Open questions: v4's question 33, the "own entry outside the settlement screen" item, and resolution 6's question.
    - `build-notes.md` lists each changed sentence with its BASE line.
  - **(6)** `nox -s gate` passes, including `nox -s docs`.
  - **(7)** Every fixture is visibly synthetic.
  - **(8)** `python3 -I results/issue_198/check-0005-anchors.py <v1.md> <0005>` exits 0.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: 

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

Issue #211 specifies how review files display and record reapproval of `unverified` rows, including when a match must be typed and when `u` must abort.

| Item | Verdict | Basis |
|---|---|---|
| C1 Spec | PASS | The brief defines a falsifiable documentation gap, requires typed reapproval after re-proposal or with settlement evidence, and keeps every `unverified` decision out of the write batch (`brief.md:172`, `docs/design/proposals/draft/0005-beancount-ledger.md:1742`). |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, the supplied base had four #211 deferrals, zero reserved conformance cases, and no E4 row `5e6f70` for exercising a typed `m` under `no_chosen_match` (`docs/design/specs/review-file/v1.md:2093`). |
| C3 Change | NEEDS-HUMAN | Decide whether an inapplicable settlement screen may satisfy the pre-mark condition — R4 permits it for U2's `5e6f70`, while the ratified wording requires a screen that ran and recorded an empty set (`docs/design/specs/review-file/v1.md:1080`, `docs/design/specs/review-file/v1.md:2136`, `brief.md:55`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Confirm the named acceptance checkers on the harness — the independent rerun got the expected red→green counts, all 11 pins, unchanged outcomes and valid anchors, but the canonical (T), (K), (R) and (8) runs have no scripts or captured output in the bundle (`docs/design/specs/review-file/v1.md:807`, `brief.md:226`). |
| C5 Causal adequacy | NEEDS-HUMAN | Decide whether saving a pre-marked `m` may refresh the candidate set after an edit to a different ordinary candidate — N can change while M's fingerprint and the row's revision stay fixed, and saving U2 then makes the newly shown set the basis for validation (`docs/design/specs/review-file/v1.md:650`, `docs/design/specs/review-file/v1.md:1072`, `docs/design/specs/review-file/v1.md:2471`). |
| T1 Structure | PASS | The single draft spec keeps rendering, decoding and the writer-lock check in their respective rules, and the scoped table comparison found changes confined to case references (`docs/design/specs/review-file/v1.md:731`, `docs/design/specs/review-file/v1.md:807`, `docs/design/specs/review-file/v1.md:856`). |
| T2 Shape | PASS | The file format can distinguish an unmarked named choice from an ambiguous shared line without changing the saved record schema, and the patch touches no path requiring a threat-model refresh (`docs/design/specs/review-file/v1.md:437`, `docs/design/specs/review-file/v1.md:567`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | This cycle changes the draft spec and its synthetic examples. The renderer and decoder changes belong to follow-up work (`docs/design/specs/review-file/v1.md:1732`, `brief.md:197`). |
| T4 Contribution | N/A | The contribution gate found the PR description absent at Check as designed. The substantive audit runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm prior art by affected path — `git log --all -- docs/design/specs/review-file/v1.md` returned only the synthetic base commit, and the brief and frozen logs do not establish a path-based search of merged and closed or rejected work (`docs/design/specs/review-file/v1.md:2074`, `brief.md:190`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Choose whether the saved `m` should show the user which match already stands approved — always rendering it unmarked would preserve the approval on an unchanged save and would leave every reapproval to an explicit edit (`docs/design/specs/review-file/v1.md:2749`). |

### Evidence

- Stash and restore reproduced the deferral count of 4 → 0, the reserved case count of 0 → 13, and the absence then presence of E4's `5e6f70`. The #215 scans stayed at 3 and 0. The independent table check found exactly one outcome for each of 3,360 combinations on both trees, all 32 rules with identical selectors and outcomes, and all 11 pins matched. All 15 proposal anchors resolved, and none of the 48 withdrawn IDs had a conformance row. The patched E4 excerpts showed U1 unmarked, U2 with M marked and the clearing comment, and U3 with both settlement candidates unmarked. The restored patch matched the supplied diff.
- `nox -s docs` passed locally. The local full gate stopped individual sessions during dependency installation. The frozen host gate completed all eight sessions and reported 3,196 passing tests. The pytest red→green wrapper reported no shipped test, and the test-environment collection wrapper reported no changed file that triggered collection (`gate-logs/C4-ci.log:117`, `gate-logs/C4-ci.log:148`, `gate-logs/C4-verify.log:10`, `gate-logs/C4-testenv-collect.log:10`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue #211 (advisory)

**Result:** the mechanical evidence holds. I refute parts of the new text on three points, each with a concrete failing case. One question is left for the human.

`v1.md` is `docs/design/specs/review-file/v1.md` in the patched tree; `0005` is `docs/design/proposals/draft/0005-beancount-ledger.md`.

## Findings

- NEEDS-HUMAN [impl] — **A saved default can approve a candidate set the user never approved** (`v1.md:1055-1091`, the pre-mark conditions).
  - The conditions check the row's revision, the matched entry's fingerprint and the settlement evidence. They do not check that this review's `shown` sets equal the approved ones.
  - Failing case: U1 is saved with `m` on M, so `5e6f70` is approved over {M, N}. The user then books P by hand: −19,99 EUR, in the window, a different narration. No `resolve` or `propose` runs, so the revision is unchanged. The next review shows {M, N, P} and every condition holds, so it writes `m` on M. Saved unchanged, that moves the approval to {M, N, P}.
  - 0005 binds the approval to those sets and compares them in every `resolve`, where a difference leaves the row `unverified` (`0005:3648-3674`). If `resolve` runs before the review, the row gets a new revision and needs a typed `m`. If the review runs first, an untouched default hides the difference.
  - Question 33 says the `m` is written only where the approval on record "still covers the row" (`v1.md:2749-2752`). It also rejects a held match because that would reapprove "over a candidate set with the copy in it" (`v1.md:2762-2766`). The same objection applies here.
  - Fix: add the condition that the review's baselines equal the approved ones, and a case with P.

- NEEDS-HUMAN [impl] — **C196 requires a row's own write to be its own settlement evidence, which 0005 rules out** (`v1.md:2478`; also question 51, `v1.md:2909-2917`).
  - C196 puts `9a0b1c.m9d1f3b5e7a68`, the unedited entry that `9a0b1c` wrote, in that row's `shown.settlement`. Question 51 states as fact that the settlement screen holds it.
  - 0005 says a row's own uniquely verified created entry is left out of "every screen" searched for that row, the settlement screen included (`0005:3690-3694`), and that "a row's own verified write is never evidence for that row" (`0005:3700-3701`).
  - Consequence: `a` on `9a0b1c` in U1 would approve the evidence set {own entry, fee}. `resolve` checks rows "as the read-back would", so it computes {fee}. The sets differ and the row stays `unverified`, however often it is reapproved this way.
  - If the author reads "verified" as excluding an `unverified` row's write, the spec must say so and leave it open. It must not pin the answer in a required case.
  - Fix: keep L4 conditional ("where a review lists it"), and set C196 up with an own entry that 0005 does count, for example one edited since. Extend question 51 to the settlement screen.

- NEEDS-HUMAN [impl] — **The settlement-evidence case does not test the rule, and its setup suggests the wrong reading** (`v1.md:2150-2154`, U3; C193, `v1.md:2475`).
  - The settlement screen holds every entry in the window, whatever its claim (`0005:3573-3580`), and a matched entry stays in its own row's baselines (`0005:3695-3696`). So T alone already bars the pre-mark on `3b5d7f`.
  - U3 is introduced as the "variant with settlement evidence" and adds Z, which reads as if Z creates the evidence. No case covers `3b5d7f` with a `chosen` match on T and no Z.
  - A renderer that wrongly leaves the row's own match out of its evidence passes C187 to C199, yet pre-marks T once Z is absent. That breaks the "over settlement evidence" half of the brief's invariant.
  - Fix: say in the condition that the matched entry itself counts, and add the case with T alone.

- NEEDS-HUMAN [human] — **Is the `m` pre-mark worth its cost, given how few rows it can reach?** (`v1.md:1055-1091`; question 33, `v1.md:2749`).
  - It is barred on every multi-currency source row (C187). It is also barred on settlement-account rows whenever the match is in the evidence, as above. That leaves `chosen` matches on single-currency accounts that are not settlement accounts.
  - The spec's one worked example, `5e6f70`, needs a third entry that queued the row and was later removed.
  - Question 33 itself says that pre-marking no `unverified` row "would lose nothing", and that no 0005 rule grants this `m`.
  - The brief's "unmarked path only" fallback would remove the first finding, the R12 comment and several cases. This is a design choice, not a builder defect.

## Minor, no action required

- `v1.md:1273-1278`: the new R5 sentence covers a row with no decision, and names `m` and `x` as keeping their outcomes. It does not mention `s`. With a judgement on Z in force and `s` on `3b5d7f`, the general R5 rule moves the judgement to the new record, while the decide table calls `skip` a no-op. Coverage is the same either way; only the record that holds it differs. No case shows it.

## Attempted and not refuted

- **Mechanical checks, re-run on the patched tree:** (T), (K) with 11 pins, both (R) runs and (8) exit 0. The deferral grep goes from 4 on BASE to 0, and the new-case count from 0 to 13. `5e6f70` is absent on BASE. The orphan/repair greps print 3 and 0, and the withdrawn IDs I searched for (C145 to C148, C178, C181 to C186) have no table row.
- **Limit of that evidence:** these checks show that text and case IDs exist and that no table outcome changed. They do not show that a rule is right, so they cannot catch the findings above. C4-verify is unverifiable because the patch is docs only.
- **`nox -s gate`:** not re-run. I relied on `gate-logs/C4-ci.log`, which reports success.
- **Decoding on the held line:** `m`, `a`, `a` with `m`, `?` and an omitted row each decode one way across R1, R3, R4 and G2 (C188, C197, C198).
- **Edited or copied matched entry:** C191 and C199 agree with G2 and L4, including the variant where Autobook created M.
- **L4 against a review written before the match became `chosen`:** L4 reads the live row under the lock, so the stale `u` is refused.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory): issue_211, `unverified` rows in the review-file spec

Attacker-reachable inputs this diff touches: **the review file as handed back** (threat model, untrusted input 5) and **the ledger's other writers** (input 4: the user or an editor adds, copies or edits an entry between two reviews). The patch is documentation only. The rules bind the renderer and `decide`, so I rated them as design. No new echoed text, no model, pack, paperless or OFX input, and no ledger write.

## Findings

- NEEDS-HUMAN [human] — **Medium (closest fit; the scale lists no staging-only reapproval), `docs/design/specs/review-file/v1.md:1069-1091` (*Pre-marked* conditions), `:2749-2752` (question 33).** An unchanged save can renew an approval over candidates the user has not approved.
  - **Input, and who controls it:** a new, non-identical ledger entry, added by the user or another ledger writer after the approval.
  - **What goes wrong:** the conditions compare the row's revision, the matched entry's fingerprint and the settlement evidence. They do not compare the candidates now shown with the approved candidate set. R3 (`:654-658`) says that set is the review record's `shown`, and C189 moves the approval to the new record on an unchanged save. So the saved default replaces the approved set with a larger one. 0005 §18.1 (`0005-beancount-ledger.md:3648-3654`) keeps such baselines on `unverified` rows and compares them "in every `resolve`", so this can remove the difference `resolve` would have reported.
  - **Input that shows it:** save U1 with `m` on M's line of `5e6f70`. The user then books P by hand: −19,99 EUR from `Aktiva:Bank:Girokonto`, dated 2026-09-03, with another narration. Revision, M's fingerprint and settlement evidence are unchanged, so the next review MUST pre-mark M. Saved unchanged, it approves M over {M, N, P}; U1's approval was over {M, N}. No case covers this: C191 adds only an identical copy, C199 only edits M, and U2 is written "with the ledger unchanged".
  - **Why it needs a decision:** question 33 rejects a held match because it would reapprove "over a candidate set with the copy in it", and says the approval must still cover "the row and the entry as they stand". The same objection applies here. Against it: 0005 §8.2 lets other candidates remain beside a chosen match, P is visible in the review, `approved` rows already behave this way, and the brief fixed the conditions. Nothing is written to the ledger by this path.
  - **Choice:** either add a condition that `shown` equals the approving record's `shown`, with a case, or state in question 33 that a changed candidate set is deliberately accepted.

- **Low, `docs/design/specs/review-file/v1.md:1732` and `:2144` (example wording; no action required).** The comment says that clearing the `m` "records nothing" and that the row "keeps its match". It does not say that the earlier **approval** also stays, which C46 requires. A user who clears the `m` of `5e6f70` in U2 to take the approval back leaves U1's approval in force for a later `resolve`. The comment also does not name `x`, the mark that does end it. Suggested wording: "the row keeps its match and approval; x rejects it".

## Checked, no finding

- **Booking without approval.** Decisions on `unverified` rows stay out of the write batch, also through `apply --from` (C189). The row line is always `?`, never `a`.
- **Reapproval after a re-proposal or over settlement evidence.** Both leave the row unmarked, so a typed `m` is needed (C188, C190, C193). A `resolve` that leaves a row `unverified` increments its revision (0005 §10.4), so an old file with a pre-marked `m` ends with exit 3.
- **Edited or copied match.** An edited hand-written entry fails G2. An edited entry that Autobook created is not pre-marked, because its fingerprint is compared (C199). An identical copy gives `held_match` `null`, and `m` there aborts (C191).
- **G2 widened to `unverified`.** It still requires that the row holds the same entry with the same `match_source`, so a stale review cannot choose the match again after a later decision.
- **L4.** `u` on the row's own entry refuses the file whatever the row line says (C191, C195, C196). The marks `review-file` writes there are `-`, so an unedited file does not abort. The `search` exception (C194) is what the brief's resolution 3 asks for.
- **Forged structure.** The new comment is fixed text with no memo or account in it, and R12 has the parser ignore annotation lines. `held_match` comes from the review record, never from the file.
- **Privacy and money.** The new fixtures are visibly synthetic, and no amount rule changes.
- **Gates.** `C4-ci` passes. `C4-verify` is unverifiable because the patch ships no test, as expected for a docs-only change. I ran no reproducer: the findings come from reading the rules, not from running code.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C3 Change — Decide whether an inapplicable settlement screen may satisfy the pre-mark condition — R4 permits it for U2's `5e6f70`, while the ratified wording requires a screen that ran and recorded an empty set (`docs/design/specs/review-file/v1.md:1080`, `docs/design/specs/review-file/v1.md:2136`, `brief.md:55`).
- [ ] C4 Verification (red→green) — Confirm the named acceptance checkers on the harness — the independent rerun got the expected red→green counts, all 11 pins, unchanged outcomes and valid anchors, but the canonical (T), (K), (R) and (8) runs have no scripts or captured output in the bundle (`docs/design/specs/review-file/v1.md:807`, `brief.md:226`).
- [ ] C5 Causal adequacy — Decide whether saving a pre-marked `m` may refresh the candidate set after an edit to a different ordinary candidate — N can change while M's fingerprint and the row's revision stay fixed, and saving U2 then makes the newly shown set the basis for validation (`docs/design/specs/review-file/v1.md:650`, `docs/design/specs/review-file/v1.md:1072`, `docs/design/specs/review-file/v1.md:2471`).
- [ ] T5 Judgment — Confirm prior art by affected path — `git log --all -- docs/design/specs/review-file/v1.md` returned only the synthetic base commit, and the brief and frozen logs do not establish a path-based search of merged and closed or rejected work (`docs/design/specs/review-file/v1.md:2074`, `brief.md:190`).
- [ ] Validation — fitness-to-purpose — Choose whether the saved `m` should show the user which match already stands approved — always rendering it unmarked would preserve the approval on an unchanged save and would leave every reapproval to an explicit edit (`docs/design/specs/review-file/v1.md:2749`).
- [ ] **A saved default can approve a candidate set the user never approved** (`v1.md:1055-1091`, the pre-mark conditions).
- [ ] **C196 requires a row's own write to be its own settlement evidence, which 0005 rules out** (`v1.md:2478`; also question 51, `v1.md:2909-2917`).
- [ ] **The settlement-evidence case does not test the rule, and its setup suggests the wrong reading** (`v1.md:2150-2154`, U3; C193, `v1.md:2475`).
- [ ] **Is the `m` pre-mark worth its cost, given how few rows it can reach?** (`v1.md:1055-1091`; question 33, `v1.md:2749`).
- [ ] **Medium (closest fit; the scale lists no staging-only reapproval), `docs/design/specs/review-file/v1.md:1069-1091` (*Pre-marked* conditions), `:2749-2752` (question 33).** An unchanged save can renew an approval over candidates the user has not approved.
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/specs/review-file/v1.md)
- [ ] T5 Judgment — Confirm merged and closed or rejected work by the affected path — local Git returned only the disposable base snapshot, so the bundle cannot establish whether a prior decision on this file was superseded (`docs/design/specs/review-file/v1.md:1071`, `brief.md:187`).
- [ ] C194 (v1.md:2033), with v1.md:1176-1177, accepts `u` on the line holding `3b5d7f`'s **own kept `search` match** T and its identical copy. It records T (count 2) as "unrelated" to a row that keeps T as its match until `resolve`.
- [ ] **The prerequisite is not met, and the target cannot ground the brief.** `dependency-state.json` lists `"210": {"declared": "Depends on", "exists": true, "state": "PLANNED"}`. #210 has been planned but not accepted. The brief, however, is written against "#210's accepted tree" (brief:56, :124-125, :126), and every rule it names is assumed to exist there. `$PDCA_TARGET` does not contain that structure:
- [ ] **The tracker record is missing.** There is no `notes.json` or `sources/` in the bundle, so the problem statement cannot be checked against the #211/#205 thread. The brief's main authority is "proposed by the splitter, *to ratify* by the human before `--accept`" (brief:26-27). Even so, the resolutions are labelled "binding for Do", and resolution 2 leaves its outcome open: "If the human prefers that the move is mandatory, the cases must expect it instead, and the human edits this bullet" (brief:39-41). Until the human ratifies them, the expected results for C191/C192 are undefined, so this part of (S) cannot be falsified. Ratify all six resolutions, especially 2, before Do starts.
- [ ] **The only red→green check depends on a definition outside the bundle.** The success criterion relies on "The (P) grep of #210, extended with `#211` and `i211`" (brief:94), but #210's grep is not stated anywhere in this brief. On the actual target, `#211`/`i211` already has 0 hits in `v1.md`, so the red half (brief:112-113) only exists on a tree that is not present. The other red claim, that "`5e6f70`'s reapproval has no specified rendering … has no decoding" (brief:114-116), is not mechanical. Also, the brief's own "Left to judgement" line (brief:118-119) covers the core deliverable (the pre-mark condition, all six resolutions and the `u`-aborts). So apart from the freeze checks (T)/(K)/(R), the goal is checked by judgement only. Write the literal (P) command into this brief.
- [ ] **The (R) freeze rests on an unproven claim.** The brief asserts that "The owned sets are disjoint, so together they freeze every cell's *Outcome*" (brief:65-66). For that to hold, `--own Status=unverified` and `--own Status=pending` together must cover every row. Rows whose status is something else (`approved`, `applied`, `rejected`, …) would sit outside both sets. Whether those rows are frozen depends on `results/issue_199/check-table-ownership.py` semantics, which are neither in the target nor in this bundle. The dry-run evidence ("448 changed cells" in the `pending` run) only shows that the `pending` freeze fires. It does not show coverage of the other statuses. State the script's `--own` semantics, or add a run that proves full coverage.
- [ ] **The pre-mark condition is presented as complete, but 0005 has more never-pre-mark rules.** (S) lists three clauses (brief:71-75) and cites only §10.3/§18.1/§7/§10.4. 0005 has several other "never pre-marked" rules that can apply to the same row:
- [ ] **One cited support does not support the change.** The brief cites §12 `:2637` (brief:25, :158) for its invariant. That line says "Rows that passed the gates are pre-marked `a`; everything else is `?`". It says nothing about pre-marking an `m` on a candidate line. Pre-marking `m` on an `unverified` row is therefore new behaviour, not supported by that citation; within 0005, only §18.1's negative rule at `:3229-3230` touches it. Either cite where 0005 permits an `m` pre-mark, or list the pre-mark itself (not just its conditions) as a judgement item that needs the human's sign-off.
- [ ] **"One logical fix" holds about seven changes, and two of them reach into #210's text.** The in-scope list (brief:129-137) covers R4, G2, R5, R2, E4 with its variants, two case ranges, and three Open-question items. Two items go beyond rendering:
- [ ] C1 Spec — Confirm prior art by affected path in merged and closed or rejected work. The supplied Git history contains only the synthetic base, so overlap with earlier work on the review-file spec remains unverified (`docs/design/specs/review-file/v1.md:1132`).
- [ ] **The multi-currency exclusion contradicts the spec's own reading of §7 (question 12).**
- [ ] **The `u`-abort protects a `chosen`/`rebound` match but not a `search` match, though the stated reason covers both.**
- [ ] **Prose changed outside the brief's (C) list.**

## 7. Proven / not proven
- Proven by which oracle: gates overall = unverifiable; passed: C4-ci (./engine/nox.sh gate), C4-testenv-collect (./engine/scripts/check-testenv-collect.sh).
- Unproven / needs manual run: C4-verify (unverifiable), T4-contribution (deferred); and anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: iterated-to-Do
- Iteration delta (if iterating): Auto-iterate (round 3): rebuilding for the implementation-level findings — C4 Verification (red→green) — Confirm the named acceptance checkers on the harness — the independent rerun got the expected red→green counts, all 11 pins, unchanged outcomes and valid anchors, but the canonical (T), (K), (R) and (8) runs have no scripts or captured output in the bundle (`docs/design/specs/review-file/v1.md:807`, `brief.md:226`).; **A saved default can approve a candidate set the user never approved** (`v1.md:1055-1091`, the pre-mark conditions).; **C196 requires a row's own write to be its own settlement evidence, which 0005 rules out** (`v1.md:2478`; also question 51, `v1.md:2909-2917`).; **The settlement-evidence case does not test the rule, and its setup suggests the wrong reading** (`v1.md:2150-2154`, U3; C193, `v1.md:2475`).. Deferred, not addressed here: 5 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-24

## 10. Act candidates (hints for the next Act review)
- (empty is the common case)
