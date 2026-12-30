# Result — issue 211 / review-file-unverified-rendering-and-premark

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: specify *Pre-marking an `unverified` row*:
  - the `?` row line;
  - the not-re-proposed condition;
  - `held_match` recorded without a pre-mark;
  - the `#` comment;
  - G2's re-assertion accepting `unverified`;
  - the R5 sentence on `-`/`u`;
  - the R2 shared-line paragraph;
  - the `u`-abort on the held line;
  - E4's U2.
- Success criterion: In the patched tree (#210's accepted tree plus this patch):
  - **Precondition.** BASE is `$PDCA_VERIFY_BASE` where the driver sets it, otherwise the
    folded tree that carries #210's accepted patch. The driver exports that branch as
    `$PDCA_VERIFY_BASE` for this wave-2 bundle. `956a92c` is **not** this BASE: it is
    #210's BASE and has no #210 text. On BASE, (T), (K) and
    `check-table-ownership.py --diff BASE BASE --own Status=unverified` all exit 0, and
    `grep -c '#211' v1.md` is positive (#210's re-pointed deferrals). Otherwise, including
    when #210 is not yet accepted, Do stops and reports and produces no patch.
  - **(T)** `check-decision-table.py` exits 0, and **(K)** the nine pins of
    `results/issue_205/brief.md` still exit 0.
  - **(R) No outcome changes (mechanical freeze).** Both
    `python3 -I results/issue_199/check-table-ownership.py --diff BASE <target>/docs/design/specs/review-file/v1.md --own Status=unverified`
    and the same command with `--own Status=pending` exit 0.
    - Why two runs cover every cell: in `--diff` mode the script requires every cell that
      is **not** owned to keep its *Outcome* from BASE to PATCHED
      (`results/issue_199/check-table-ownership.py:15`, `:121`). So the
      `Status=unverified` run freezes every cell of every other status (`pending`,
      `approved`, `applied`, `rejected`, …). The `Status=pending` run freezes every
      `unverified` cell. Between them, every cell's *Outcome* is frozen.
    - Dry-run 2026-12-14 on `956a92c` against itself: the `pending` run exits 0 (3360
      cells, 560 owned, 0 problems). The `unverified` run exits 1 with 448 "owned cell
      still interim" problems, because `956a92c` predates #210. On #210's accepted tree,
      the precondition requires it to exit 0.
    - Only the *Cases* column may gain case IDs; `build-notes.md` lists each row
      touched.
  - **(S) Settled rules**, each with a case:
    - **The pre-mark condition.** These three clauses are **added to** every exclusion that
      already stops a pre-mark. They replace none of them. Those exclusions are R4's own
      exclusions (orphaned claim, a `search` match, an `applied` row; BASE `:994-998`) and
      0005's never-pre-mark rules: a trade rule with `auto: false` (`0005:3062-3064`),
      "trade rule conflicts" (`:3065-3067`), "possible FX leg" (`:1215`), a
      multi-currency source account (`:1252-1253`) and trade-screen ambiguity (`:3144-3145`,
      `:3172`). R4 says so in one sentence. An `m` is pre-marked only where all of these
      hold:
      - the row has not been re-proposed since its last approval (same revision as the
        review record holding the approval; §10.3, §18.1, §7, §10.4);
      - its claim is not orphaned;
      - its settlement evidence set is empty (resolution 1).
    - The `#` comment above a pre-marked row says that clearing the `m` records nothing.
    - **Without a pre-mark:**
      - `held_match` names the match line with `chosen`/`rebound`;
      - `-` is written on every line, with no `u`;
      - a hand-typed `m` there decodes as a `match` with `Same = yes`, i.e. C145's fresh
        reapproval (on `5e6f70`, `no_chosen_match`);
      - R5 states what the renderer writes on that line.
    - **G2** accepts a re-asserted `match` on a row still `approved` **or `unverified`**.
    - **`u` aborts:**
      - on the held line (stage 2);
      - on the R2 shared line for `chosen`/`rebound` (resolution 3);
      - on the create's own entry (resolution 4).
    - **E4's U2:**
      - U2 is written after U1 is saved with `m` typed on M's and X's lines;
      - a re-proposed variant leaves its row unmarked;
      - a variant with settlement evidence leaves its row unmarked.
    - The cases that #210 left: C45's and C177's `5e6f70` halves, and C46's U2 half.
    - Finding 6 is settled per resolution 6.
  - **(P)**
    `grep -ciE '#199|i199|#204|i204|#205|i205|#211|i211|next revision|later revision|interim' docs/design/specs/review-file/v1.md`
    prints `0`. That is #210's (P) command with `#211|i211` added. No deferral to this
    issue survives, and its link definition goes.
  - **(O)** No sentence this patch adds states an outcome the table covers. Rules are
    cited by rule ID. No file-level override is added.
  - **(C) Unchanged:**
    - R1, R3, R6, *Conventions*, G1, G3, every table *Outcome*, and every BASE case
      (except where (S) re-sets a v4-derived case).
    - The prose that changes is limited to: R4 *Pre-marking an `unverified` row*, G2's
      re-assertion sentence, the R5 sentences on `-`/`u` under an `unverified` row and
      resolution 2's sentence, the R2 shared-line paragraph, the removal
      of #210's deferral sentences, E4's U2 block, and the Open questions (v4's
      question 33, the "own entry outside the settlement screen" item, and resolution 6's
      question).
    - `build-notes.md` lists each changed sentence with its BASE line.
  - **(6)** `nox -s gate` passes, including `nox -s docs`. **(7)** Every fixture is
    visibly synthetic. **(8)** `check-0005-anchors.py` exits 0.
- Repo + branch target: Ralphovi/autobook @ main (built on the base that folds
  #210's accepted result)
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

Review #211’s specification for rendering `unverified` rows, recording their existing matches, and requiring fresh reapproval after a re-proposal or when settlement evidence is present.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm prior art by affected path in merged and closed or rejected work. The supplied Git history contains only the synthetic base, so overlap with earlier work on the review-file spec remains unverified (`docs/design/specs/review-file/v1.md:1132`). |
| C2 Reproduction (red pre-fix) | PASS | Stashing the patch exposed four deferral references and no U2 or candidate lines for `5e6f70`, establishing the missing render path on the folded base (`patch.diff:69`, `patch.diff:237`). |
| C3 Change | PASS | The patch stays in the review-file spec, preserves G1 and all table outcomes, and leaves S2 group membership through an applied row to its owning proposal (`docs/design/specs/review-file/v1.md:934`, `docs/design/specs/review-file/v1.md:2472`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Obtain the nine-pin check (K) for the folded base and patched spec before relying on all brief invariants. The deferral count went 4→0, all 3,360 table outcomes matched, and the frozen pytest gate reports that this docs bundle ships no test (`brief.md:71`, `gate-logs/C4-verify.log:10`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Limit R5's no-recording guarantee to unrelated judgements and saves carrying no row decision. Its blanket no-`u` sentence also covers a typed `m`, an unchanged pre-marked `m`, and `x` alone, suppressing the reapproval or rejection the table requires (`docs/design/specs/review-file/v1.md:1324`, `docs/design/specs/review-file/v1.md:850`, `docs/design/specs/review-file/v1.md:853`). |
| T1 Structure | PASS | Stage 2 lists L4 as a live check under the writer lock, before the one staging transaction, giving implementers a single refusal point for prohibited `u` marks (`docs/design/specs/review-file/v1.md:711`, `docs/design/specs/review-file/v1.md:906`). |
| T2 Shape | PASS | The new rendering reuses existing marks and `held_match` fields, and the threat-model scan reports no security-relevant path touched (`docs/design/specs/review-file/v1.md:1165`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | This bundle changes the specification only. Its conformance examples describe behavior for subsequent implementation (`docs/design/specs/review-file/v1.md:1418`, `gate-logs/C4-verify.log:10`). |
| T4 Contribution | N/A | The contribution gate deferred because the PR description had yet to be drafted. It audits the contribution artifacts at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Complete the requested example coverage so decoder implementers can distinguish illegal `a` on `5e6f70` from its legal typed `m` and see C46's no-op cases with U2's pre-mark still present (`brief.md:117`, `docs/design/specs/review-file/v1.md:1905`, `docs/design/specs/review-file/v1.md:2036`, `docs/design/specs/review-file/v1.md:2056`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether an unchanged save may renew an eligible same-revision match approval while recovery is still unresolved. Proposal 0005 requires a fresh staging-only act after a re-proposal and leaves the proposed same-revision default to v1 (`docs/design/specs/review-file/v1.md:2374`, `docs/design/proposals/draft/0005-beancount-ledger.md:3093`). |

### Evidence and follow-up

- The disposable target matched the patch's base blob and included #210's deferrals. The stash replay restored the exact patched bytes. An independent expansion covered 76 table rows and all 3,360 cells with no gaps, overlaps, or outcome changes. Only the Cases column changed in the decision table. I resolved all 14 proposal section links and checked the two synthetic E4 review IDs. The harness's decision-table, ownership, anchor, and nine-pin checkers were outside the supplied bundle. The local replay covered the table and links directly. The nine pins and their results were unavailable (`brief.md:63`, `brief.md:71`, `docs/design/specs/review-file/v1.md:810`, `docs/design/specs/review-file/v1.md:2517`).
- Local `nox -s docs` and the spelling session passed. The full local gate could not install dependencies including Ruff, mypy, pytest, and hatchling. The frozen CI log records successful formatting, lint, types, tests, licences, spelling, and docs, including 2,221 passing tests. Test-environment collection was inapplicable because the patch changes no dependencies, test modules, or test-environment files (`gate-logs/C4-ci.log:98`, `gate-logs/C4-ci.log:129`, `gate-logs/C4-testenv-collect.log:10`).
- For C5, C192's untouched U1 should leave its judgement in the original review. Typing `m` on M in that same file should instead record an approval while leaving that judgement alone. In C195, `x` alone must reject. Neither deliberate decision carries `u`. L4 handles the separate held-line, shared-line, and own-write refusals under the lock. The patch adds no capability probe (`docs/design/specs/review-file/v1.md:1193`, `docs/design/specs/review-file/v1.md:2051`, `docs/design/specs/review-file/v1.md:2054`).
- For T5, C197 supplies the typed-`m` half for `5e6f70`, C198 tests the alternate candidate, and C199 tests clearing, skipping, or omitting the pre-marked row itself. The corresponding `a` refusal for `5e6f70` and the C46 checks on other rows while U2 still carries M's mark remain uncovered (`docs/design/specs/review-file/v1.md:1905`, `docs/design/specs/review-file/v1.md:2036`, `docs/design/specs/review-file/v1.md:2056`).
- For sign-off, the spec trace is U1 → type `m` on M and X → U2 pre-marks M only. In the changed-memo variant the old U2 exits 3 and the next review shows M with `-`. In the settlement-evidence variant a new review keeps M unmarked even after a same-revision approval. These are document cases. The bundle contains no implementation for exercising these transitions through the CLI (`docs/design/specs/review-file/v1.md:1677`, `docs/design/specs/review-file/v1.md:2047`, `docs/design/specs/review-file/v1.md:2052`, `gate-logs/C4-verify.log:10`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — issue_211 (docs: `unverified` rows: pre-mark, `held_match`, fresh reapproval)

All `path:line` citations are to `$PDCA_TARGET` with the patch applied (`docs/design/specs/review-file/v1.md`, shortened to `v1.md`). For 0005: `docs/design/proposals/draft/0005-beancount-ledger.md`.

## Re-running the evidence

- **(P) red→green reproduced.** The brief's grep on `v1.md` gives `4` on BASE (`git show HEAD:`) and `0` after the patch. This is the only mechanical red→green, and it is genuine.
- **(R) and (T) re-run, both green.** `check-table-ownership.py --diff BASE PATCHED --own Status=unverified` and `--own Status=pending` each report `3360 cells, 560 owned (0 changed), 0 problems`. `check-decision-table.py` reports `76 rows, 3360 cells: 0 uncovered, 0 with more than one outcome`. So no table *Outcome* moved; only the *Cases* column changed (`v1.md:845-857`). I did **not** re-run (K), the nine pins of issue_205. The carry-forward flagged that (K) was missing last round, so the reviewer should confirm `build-notes.md` now contains it.
- **C4-verify `unverifiable`** (`gate-logs/C4-verify.log`, exit 77) is correct for a docs-only patch, and the brief says so up front. It is not a refutation. `nox -s docs` passed (`gate-logs/C4-ci.log:123-136`).

## Refutation attempts that land

- NEEDS-HUMAN [human] — **The multi-currency exclusion contradicts the spec's own reading of §7 (question 12).**
  - `v1.md:1151-1156` says the new clauses are "added to every exclusion that **already stops a pre-mark**". That list includes "every line of a multi-currency source account ([§7])". Question 33 (`v1.md:2378-2383`) then "reads 0005's never-pre-marked rows as covering this `m` too".
  - But BASE question 12 (`v1.md:2112-2119`) reads the same §7 sentence (`0005:1252-1253`, "no line is pre-marked") as barring only a pre-marked `a`. It says re-writing the user's own `m` "is not pre-marking in §7's sense". On that reading BASE pre-marks `m` on the multi-currency row `c9e2d5` (C24, `v1.md:1883`).
  - So that exclusion does **not** already stop an `m` pre-mark, and the R4 sentence is false as written. The spec now reads one 0005 sentence two ways depending on the row's status. The same tension applies to the trade-line `auto: false` and "trade rule conflicts" exclusions.
  - Observable result: `1c3e5a` gets no `m` in U2 (`v1.md:1679-1681`, C187), although it would as an `approved` row.
  - The brief required this exclusion, and Q33 discloses the asymmetry. The human should decide whether the two readings are meant to differ, then fix either the "already stops" wording or Q12.
- NEEDS-HUMAN [human] — **The `u`-abort protects a `chosen`/`rebound` match but not a `search` match, though the stated reason covers both.**
  - The patch justifies aborting `u` on the held line because it "stands for the match the row keeps until `resolve`" (`v1.md:1197-1201`, L4 `v1.md:906-909`).
  - An `unverified` `search` row keeps its match until `resolve` just the same. Yet C194 (`v1.md:2053`) accepts `u` on the shared line of T and its copy under `3b5d7f`. That records T, the row's own `matched_entry`, which it still claims, as **unrelated** to that same row.
  - With the same setup on a `rebound` row, C191 (`v1.md:2050`) exits 5.
  - Concrete case: the C194 variant with `u` on the T line. Because `held_match` is `null`, R1's "proposed match's line" abort for an automatic trade match (`v1.md:361-387`) never fires. The judgement then drops T from the closing-balance deferral count for `Aktiva:Zweitbroker:Verrechnung`, while T is the entry the unresolved row stands for.
  - Resolution 3 of the brief ("a `search` row is decided by R1/R5 as on any row") orders this. But the brief's (S) also says "`u` aborts on the held line", without limiting it to `chosen`/`rebound`. A human should confirm that judging an `unverified` row's own `search` match as unrelated is intended.
- NEEDS-HUMAN [impl] — **L4 is defined on inputs that cannot identify the row's own write.**
  - `v1.md:906-909` says L4 is "judged on the row's status, `matched_entry` and `match_source`". Its third trigger (`v1.md:1202-1203`, C196) is the entry "whose `autobook-id` is the row's proposal ID", on a create. For a create, `matched_entry` is NULL and `match_source` is `none`.
  - So for C196's `9a0b1c`, the inputs L4 names cannot decide the abort. The brief's resolution 4 says the check works "by the row's `applied_entry`/own write". L4 should name the proposal ID (or `applied_entry`) and the loaded ledger as inputs.
  - Nit: L4 sits between L2 and L3 in the bullet list (`v1.md:906` vs `v1.md:910`), while `v1.md:720` now says "L1 to L4". Put it after L3.
- NEEDS-HUMAN [human] — **Prose changed outside the brief's (C) list.**
  - (C) limits changed prose to: R4 *Pre-marking an `unverified` row*, G2's sentence, the R5 sentences, the R2 shared-line paragraph, the deferral removals, E4's U2 block and the Open questions.
  - The patch also edits:
    - R4 *Order of the checks* (`v1.md:720`);
    - adds a new live check to *Live checks* (`v1.md:906-909`);
    - rewrites E4's **U1** paragraph (`v1.md:1649-1659`, beyond the U2 block);
    - changes the *Conformance* case index (`v1.md:1425-1426`).
  - On the other side, the "R2 shared-line paragraph" the brief scopes is not in R2 at all. It is folded into R4 (`v1.md:1179-1191`).
  - The L4 additions respond to last round's carry-forward finding (the stage-2 list read as exhaustive), so they look justified. But they are a deviation from a stated success criterion that the human should accept or reject explicitly.

## Attempted and could not refute

- **Pre-marking a stale (pre-`resolve`) approval.** On the batch-assertion-failure path, 0005 says "every row of the batch becomes `unverified`" (`0005:2226-2229`). That sentence does not itself say those rows get a new revision. If they kept their revision, the revision clause would pre-mark the approval that was never validated.
  - E4 says explicitly that each row "gets a new revision" (`v1.md:1621-1622`), and C13 agrees. U1 correctly pre-marks nothing (C187).
  - Not refuted. The reading still rests on the `resolve` spec (#129), which owns this.
- **Re-proposal then a saved `m`.** C188 is exit 3 on the old U2. K is left unmarked (C188), and only a typed `m` reapproves (C190). This is consistent with `0005:3093-3098`.
- **Settlement evidence appearing on a previously empty set.** The pre-mark is judged on the screen run for this review (`v1.md:1146-1149`), which matches `0005:3229-3230`. Evidence that appears later is caught at apply or `resolve`, as for `approved` rows.
- **The G2 widening (`v1.md:1013-1021`).** It applies only to a `match` decoded from `m`. A held match on an `unverified` row cannot arise without a revision change, which gives exit 3. The orphan-after-U2 path (C210) meets the existing exit-5 cell (`v1.md:855`). No outcome changed, as (R) confirms.
- **The unchanged save on the line recorded without its mark.** It decodes `keep`, and the table answers with a no-op (`v1.md:847`). R5 `v1.md:1324-1330` keeps every `unrelated` as it is, consistent with C191/C192. I found no file that withdraws the match.
<!-- pdca:leaf-complete -->

### Advisory — security-review

# Advisory security review — issue_211 (review-file v1: `unverified` rendering, pre-mark, `held_match`)

Attacker-reachable inputs this diff touches: **one, in design only.** It is the review file as handed back (threat model, *Where untrusted input enters* item 5: the file echoes memo text, so row structure must come from the parser). The patch changes only `docs/design/specs/review-file/v1.md`. No code, staging, model-adapter, paperless or ledger-writer path changes (`gate-logs/T2-threat-model.log`: "no security-relevant path touched"). OFX contents (item 1) reach the patch only as echoed memo columns in synthetic examples.

## Findings

None at any severity on the threat model's scale.

## What I checked

- **A booking reaching the ledger without the user's approval (Critical).** No new path writes to the ledger. Every `unverified` outcome the patch cites still says "nothing written to the ledger", and the patch adds only case IDs to the *Cases* column (`v1.md:845-866` region). It changes no table *Outcome*, and the (R) freeze in the brief covers this. A pre-marked `m` on an `unverified` row records at most a reapproval (`v1.md:1132-1163`). It never reaches `apply --from`, which books only rows marked `a`, and R4 forbids `a` on an `unverified` row line (`v1.md:1132-1133`).
- **A saved default standing in for a fresh approval (abstention erosion, the brief's invariant).** The pre-mark requires all three of these:
  - an approval held in a review record at the row's current revision;
  - a claim that is not orphaned;
  - no settlement evidence.

  These are added to R4's exclusions and to 0005's never-pre-mark rules (`v1.md:1139-1156`). `resolve` and a re-proposal each give the row a new revision (`v1.md:1142-1144`), so the first review after either one is unmarked (C187, C188). A stale file is still refused with exit 3 (C188). An `m` pre-marked over an edit made after the review is refused with exit 5 (C210).
- **The G2 widening** (`v1.md:1014`) accepts a re-asserted `match` on an `unverified` row only when it is decoded from `m` and the row still holds the same `matched_entry`/`match_source`. A review written while the row was `approved` cannot carry over after an interrupted apply plus `resolve`: the new revision makes that file stale (exit 3) before G2 is reached.
- **Memo text forging or shifting a review row** (input 5). The new `#` comment is fixed text that the renderer writes and the parser ignores (`v1.md:1163`, U2 at `v1.md:1686`). No new row or line structure comes from statement text. The new `u` aborts (`v1.md:1193-1206`, L4 at `v1.md:906`) are decided from staging under the writer lock, not from anything in the file.
- **Unrelated judgements and assertion deferral.** The patch keeps an existing `unrelated` coverage through an unchanged save of an `unverified` row (C191, C192). It also forbids `u` on the line of the entry the row keeps or wrote. An entry the row matched or created therefore cannot be judged "unrelated" and dropped from the closing-balance deferral, which is the safe direction. Keeping a stale judgement can only make the assertion fail (loud) instead of deferring it. It cannot make a wrong balance pass.
- **Privacy and fixtures (rubric *Privacy*).** The new E4 rows and the C187–C199/C210 cases are visibly synthetic:
  - "ZETA MARKT" / "Zeta Markt Imbiss";
  - `Aktiva:Broker:Verrechnung`, `Ausgaben:Freizeit`;
  - made-up ULID-like review IDs, round amounts and 2026 dates.

  They contain no IBANs, real counterparties or document content. Nothing is routed to a model backend, a log or a pack.
- **Patch tests.** The patch is docs-only, so C4-verify is UNVERIFIABLE (`gate-logs/C4-verify.log`) and no runtime test exists to judge. The attacker-relevant spec cases are present and not limited to the friendly path: `u` on the held line, on a shared line and on the create's own entry each abort (C191, C195, C196); an orphan edited after U2 makes the pre-mark refuse (C210); a moved `m` aborts (C198).

Pre-existing debt the diff does not touch (for example the *Known gaps* item on abuse-case tests for the review-file parser) is not raised.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Confirm prior art by affected path in merged and closed or rejected work. The supplied Git history contains only the synthetic base, so overlap with earlier work on the review-file spec remains unverified (`docs/design/specs/review-file/v1.md:1132`).
- [ ] C4 Verification (red→green) — Obtain the nine-pin check (K) for the folded base and patched spec before relying on all brief invariants. The deferral count went 4→0, all 3,360 table outcomes matched, and the frozen pytest gate reports that this docs bundle ships no test (`brief.md:71`, `gate-logs/C4-verify.log:10`).
- [ ] C5 Causal adequacy — Limit R5's no-recording guarantee to unrelated judgements and saves carrying no row decision. Its blanket no-`u` sentence also covers a typed `m`, an unchanged pre-marked `m`, and `x` alone, suppressing the reapproval or rejection the table requires (`docs/design/specs/review-file/v1.md:1324`, `docs/design/specs/review-file/v1.md:850`, `docs/design/specs/review-file/v1.md:853`).
- [ ] T5 Judgment — Complete the requested example coverage so decoder implementers can distinguish illegal `a` on `5e6f70` from its legal typed `m` and see C46's no-op cases with U2's pre-mark still present (`brief.md:117`, `docs/design/specs/review-file/v1.md:1905`, `docs/design/specs/review-file/v1.md:2036`, `docs/design/specs/review-file/v1.md:2056`).
- [ ] Validation — fitness-to-purpose — Decide whether an unchanged save may renew an eligible same-revision match approval while recovery is still unresolved. Proposal 0005 requires a fresh staging-only act after a re-proposal and leaves the proposed same-revision default to v1 (`docs/design/specs/review-file/v1.md:2374`, `docs/design/proposals/draft/0005-beancount-ledger.md:3093`).
- [ ] **The multi-currency exclusion contradicts the spec's own reading of §7 (question 12).**
- [ ] **The `u`-abort protects a `chosen`/`rebound` match but not a `search` match, though the stated reason covers both.**
- [ ] **L4 is defined on inputs that cannot identify the row's own write.**
- [ ] **Prose changed outside the brief's (C) list.**
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/specs/review-file/v1.md)
- [ ] **The prerequisite is not met, and the target cannot ground the brief.** `dependency-state.json` lists `"210": {"declared": "Depends on", "exists": true, "state": "PLANNED"}`. #210 has been planned but not accepted. The brief, however, is written against "#210's accepted tree" (brief:56, :124-125, :126), and every rule it names is assumed to exist there. `$PDCA_TARGET` does not contain that structure:
- [ ] **The tracker record is missing.** There is no `notes.json` or `sources/` in the bundle, so the problem statement cannot be checked against the #211/#205 thread. The brief's main authority is "proposed by the splitter, *to ratify* by the human before `--accept`" (brief:26-27). Even so, the resolutions are labelled "binding for Do", and resolution 2 leaves its outcome open: "If the human prefers that the move is mandatory, the cases must expect it instead, and the human edits this bullet" (brief:39-41). Until the human ratifies them, the expected results for C191/C192 are undefined, so this part of (S) cannot be falsified. Ratify all six resolutions, especially 2, before Do starts.
- [ ] **The only red→green check depends on a definition outside the bundle.** The success criterion relies on "The (P) grep of #210, extended with `#211` and `i211`" (brief:94), but #210's grep is not stated anywhere in this brief. On the actual target, `#211`/`i211` already has 0 hits in `v1.md`, so the red half (brief:112-113) only exists on a tree that is not present. The other red claim, that "`5e6f70`'s reapproval has no specified rendering … has no decoding" (brief:114-116), is not mechanical. Also, the brief's own "Left to judgement" line (brief:118-119) covers the core deliverable (the pre-mark condition, all six resolutions and the `u`-aborts). So apart from the freeze checks (T)/(K)/(R), the goal is checked by judgement only. Write the literal (P) command into this brief.
- [ ] **The (R) freeze rests on an unproven claim.** The brief asserts that "The owned sets are disjoint, so together they freeze every cell's *Outcome*" (brief:65-66). For that to hold, `--own Status=unverified` and `--own Status=pending` together must cover every row. Rows whose status is something else (`approved`, `applied`, `rejected`, …) would sit outside both sets. Whether those rows are frozen depends on `results/issue_199/check-table-ownership.py` semantics, which are neither in the target nor in this bundle. The dry-run evidence ("448 changed cells" in the `pending` run) only shows that the `pending` freeze fires. It does not show coverage of the other statuses. State the script's `--own` semantics, or add a run that proves full coverage.
- [ ] **The pre-mark condition is presented as complete, but 0005 has more never-pre-mark rules.** (S) lists three clauses (brief:71-75) and cites only §10.3/§18.1/§7/§10.4. 0005 has several other "never pre-marked" rules that can apply to the same row:
- [ ] **One cited support does not support the change.** The brief cites §12 `:2637` (brief:25, :158) for its invariant. That line says "Rows that passed the gates are pre-marked `a`; everything else is `?`". It says nothing about pre-marking an `m` on a candidate line. Pre-marking `m` on an `unverified` row is therefore new behaviour, not supported by that citation; within 0005, only §18.1's negative rule at `:3229-3230` touches it. Either cite where 0005 permits an `m` pre-mark, or list the pre-mark itself (not just its conditions) as a judgement item that needs the human's sign-off.
- [ ] **"One logical fix" holds about seven changes, and two of them reach into #210's text.** The in-scope list (brief:129-137) covers R4, G2, R5, R2, E4 with its variants, two case ranges, and three Open-question items. Two items go beyond rendering:
- [ ] T5 Judgment — Confirm merged and closed or rejected work by the affected path — local Git returned only the disposable base snapshot, so the bundle cannot establish whether a prior decision on this file was superseded (`docs/design/specs/review-file/v1.md:1071`, `brief.md:187`).
- [ ] C194 (v1.md:2033), with v1.md:1176-1177, accepts `u` on the line holding `3b5d7f`'s **own kept `search` match** T and its identical copy. It records T (count 2) as "unrelated" to a row that keeps T as its match until `resolve`.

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
- Iteration delta (if iterating): Auto-iterate (round 2): rebuilding for the implementation-level findings — C4 Verification (red→green) — Obtain the nine-pin check (K) for the folded base and patched spec before relying on all brief invariants. The deferral count went 4→0, all 3,360 table outcomes matched, and the frozen pytest gate reports that this docs bundle ships no test (`brief.md:71`, `gate-logs/C4-verify.log:10`).; C5 Causal adequacy — Limit R5's no-recording guarantee to unrelated judgements and saves carrying no row decision. Its blanket no-`u` sentence also covers a typed `m`, an unchanged pre-marked `m`, and `x` alone, suppressing the reapproval or rejection the table requires (`docs/design/specs/review-file/v1.md:1324`, `docs/design/specs/review-file/v1.md:850`, `docs/design/specs/review-file/v1.md:853`).; T5 Judgment — Complete the requested example coverage so decoder implementers can distinguish illegal `a` on `5e6f70` from its legal typed `m` and see C46's no-op cases with U2's pre-mark still present (`brief.md:117`, `docs/design/specs/review-file/v1.md:1905`, `docs/design/specs/review-file/v1.md:2036`, `docs/design/specs/review-file/v1.md:2056`).; **L4 is defined on inputs that cannot identify the row's own write.**. Deferred, not addressed here: 11 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-13

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 7 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
