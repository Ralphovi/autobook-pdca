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

Review #211’s specification for rendering `unverified` review-file rows and requiring a typed reapproval after a new proposal or when settlement evidence is present.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines when a saved default is allowed, keeps reapproval in staging and explicitly leaves S2 group reach open (`brief.md:88`, `docs/design/proposals/draft/0005-beancount-ledger.md:1648`, `docs/design/specs/review-file/v1.md:2449`). |
| C2 Reproduction (red pre-fix) | PASS | Stashing the patch reproduced three #211 deferrals and their link definition on the matching base. The base left U1 rendering deferred, so it supplied no held line for the fresh `m` that `no_chosen_match` requires (`patch.diff:47`, `patch.diff:196`, `docs/design/specs/review-file/v1.md:137`). |
| C3 Change | PASS | Changes are confined to the draft review-file spec. Every decision outcome and the existing G1 rule are preserved, so the change stays within the rendering and reapproval scope (`docs/design/specs/review-file/v1.md:810`, `docs/design/specs/review-file/v1.md:930`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Confirm the brief’s nine-pins check (K) on the folded base and patched spec — its script or definition and result were absent from the bundle. The independent deferral check went 4→0, all 3,360 outcomes matched, and the frozen pytest verification reports that the docs patch ships no test (`brief.md:71`, `gate-logs/C4-verify.log:10`, `gate-logs/C4-ci.log:114`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Make the render and decode rules agree on which mark U2 writes and whether a typed `m` on U1’s unmarked held line is legal. The current text can suppress U2’s approval or cause #194 to refuse U1’s fresh reapproval (`docs/design/specs/review-file/v1.md:330`, `docs/design/specs/review-file/v1.md:550`, `docs/design/specs/review-file/v1.md:1160`, `docs/design/specs/review-file/v1.md:1272`, `docs/design/specs/review-file/v1.md:1665`). |
| T1 Structure | PASS | The decision table retains all 3,360 cells with a single outcome each, and every case cited in its Cases column has a definition. This preserves the table as the authority for stage 2 (`docs/design/specs/review-file/v1.md:760`, `docs/design/specs/review-file/v1.md:810`). |
| T2 Shape | PASS | The only edited path is draft Markdown. The docs session and spelling check passed locally, and the frozen threat-model scan reports no security-relevant path touched (`docs/design/specs/README.md:20`, `gate-logs/C4-ci.log:111`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | This is a specification change. The test-environment gate found no dependency, test module or testenv change that calls for collection (`gate-logs/C4-testenv-collect.log:10`). |
| T4 Contribution | N/A | The PR description is drafted after Check. The contribution gate runs the substantive audit at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm merged and closed or rejected work by the affected path — local Git returned only the disposable base snapshot, so the bundle cannot establish whether a prior decision on this file was superseded (`docs/design/specs/review-file/v1.md:1071`, `brief.md:187`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether an unchanged save should reassert a same-revision match on an `unverified` row — that default is a v1 design choice and affects how deliberately users reapprove during recovery (`docs/design/specs/review-file/v1.md:2354`, `docs/design/proposals/draft/0005-beancount-ledger.md:2635`). |

### Findings

- **C5.** R5 says to write `-` on every candidate line even when R4 writes a pre-marked `m`. In E4 U2, the same line for M must carry `m` and `-`. State which mark the renderer writes on M and which marks go on the remaining lines so an unchanged U2 can exercise the expected reassertion. `docs/design/specs/review-file/v1.md:1265`, `docs/design/specs/review-file/v1.md:1272`, `docs/design/specs/review-file/v1.md:1657`, `docs/design/specs/review-file/v1.md:2036`.
- **C5.** Trace U1’s `5e6f70` under `no_chosen_match`. R4 records M’s line in `held_match` with no `m`. R3’s field definition sends this unmarked case to `null`, and the offer and R1 use an actual pre-mark to describe the exception. G2 also identifies the reasserted line as pre-marked. Make the unmarked line an explicit exception to those rules so the first typed `m` is admitted and the saved match checks still run. `docs/design/specs/review-file/v1.md:137`, `docs/design/specs/review-file/v1.md:322`, `docs/design/specs/review-file/v1.md:550`, `docs/design/specs/review-file/v1.md:1009`, `docs/design/specs/review-file/v1.md:1160`, `docs/design/specs/review-file/v1.md:1630`.
- **C5.** Exercise C46’s requested U2 omission separately. C199 clears M’s mark or clears it and sets `s`. Neither input removes the row and its lines, which is the stage-1 path that must leave the unverified rebind and approval intact when the pre-marked row is omitted. `brief.md:117`, `docs/design/specs/review-file/v1.md:729`, `docs/design/specs/review-file/v1.md:845`, `docs/design/specs/review-file/v1.md:1885`, `docs/design/specs/review-file/v1.md:2038`.

### Verification evidence

- The disposable checkout matched the patch’s pre-image and post-image blobs (`e10b9de` and `a43f5be`). I stashed the patch, ran the brief’s deferral scan on the base, popped the stash and reran the scan. The base printed four matches and the patched file printed zero. The reverse-apply and whitespace checks passed with the patch restored. `patch.diff:2`, `brief.md:119`.
- I expanded the base and patched table independently. Both had 76 table rows, 3,360 single-coverage cells, zero interim outcomes and zero unknown case references. All outcomes were byte-identical by cell, including the 560 cells for each of `unverified` and `pending`. C13 was the only edited existing case and lost only its #211 deferral. All 14 proposal 0005 anchor references matched target headings on both sides. The named instance checkers and the nine-pin definition were outside the supplied bundle, so these checks establish table coverage, outcome preservation and anchor resolution while K remains unconfirmed. `docs/design/specs/review-file/v1.md:810`, `docs/design/specs/review-file/v1.md:1852`, `docs/design/specs/review-file/v1.md:2494`.
- The local Nox rerun passed docs and spelling. PyPI name resolution blocked dependency installation for the other sessions. The frozen full-gate log records success for formatting, lint, types, 2,221 passing tests, licences, spelling and docs. Its test run excluded the applier and live-Paperless markers and skipped the GnuCash import. The separate verification wrapper exited 77 because the patch ships no test. These results cover repository checks and the mechanical deferral change. The new rendering and decision examples were reviewed as specifications. `gate-logs/C4-ci.log:35`, `gate-logs/C4-ci.log:96`, `gate-logs/C4-ci.log:128`, `gate-logs/C4-verify.log:7`.
- I checked prior art with `git log --all -- docs/design/specs/review-file/v1.md`. It returned only synthetic base commit `49e9089`. The brief gives the #204, #205 and #210 lineage. The bundle contains no by-path record of closed or rejected work. `brief.md:26`, `brief.md:187`, `brief.md:204`.

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — issue #211 (`unverified` rows: pre-mark, `held_match`, fresh reapproval)

All line numbers are in `docs/design/specs/review-file/v1.md` at `$PDCA_TARGET` (the patched tree). BASE is the target's `HEAD`.

## The evidence: I tried to refute it and could not

- I re-ran every mechanical check the brief names against BASE (`HEAD`) and the patched tree, and all of them hold:
  - (T) `check-decision-table.py` gives 76 rows, 3360 cells, 0 uncovered, 0 with more than one outcome.
  - (R) `check-table-ownership.py --diff BASE PATCHED` reports 0 problems both with `--own Status=unverified` and with `--own Status=pending`. So no *Outcome* moved.
  - (K) `check-pinned-cells.py` reports 9 pins, 0 failing.
  - (8) `check-0005-anchors.py` reports 14 fragments, 0 unresolved.
  - (P) The grep goes from 4 hits on BASE to 0 on the patched tree. That is the only mechanical red→green, and it is real.
- The table diff only adds case IDs to the *Cases* column; no *Outcome* text changes. C4-verify being UNVERIFIABLE is by design (docs only) and is not a refutation. The C4-ci log shows `nox -s gate` green, `docs` included.
- So the mechanical proof says only that the deferrals are gone and no outcome moved. Everything below is about the new prose, which the brief puts under *Left to judgement*.

## Refutations of the new prose

- NEEDS-HUMAN [impl] — v1.md:1142-1144 contradicts R3 *Empty is not none* (v1.md:687-693). The new pre-mark clause needs "its settlement evidence set is empty: the settlement screen, run for this review, holds no entry for it".
  - **Failing case.** E4's `5e6f70` is a line of `Aktiva:Bank:Girokonto`, which is "not a settlement account" (v1.md:1614-1615). No settlement screen applies to it, so R3 gives it **no set**, not an **empty set** (v1.md:692-693).
  - Read literally, the clause therefore fails for every row of an account that is not a settlement account. That contradicts U2's pre-marked `m` (v1.md:1668) and the outcomes of C187, C190 and C197.
  - Open question 33 (v1.md:2358) words the same rule differently ("has no settlement evidence").
  - **Fix:** "it has no settlement evidence: no settlement screen applies to it, or the one run for this review holds no entry".

- NEEDS-HUMAN [impl] — v1.md:1160-1164 adds a MUST that cannot always be met: "Unless the row's claim is orphaned or R2 shows the recorded entry on one line with an identical one … it MUST still record the line of the match in `held_match`". It assumes some line of kind `m` stands for the recorded entry alone.
  - **Failing case.** An `unverified` `chosen` row whose `matched_entry` is an entry Autobook created (identity = its `autobook-id`). The user then edits that entry's amount.
  - The claim is not orphaned, because the `autobook-id` still resolves (G2's own case, v1.md:1006-1008, C136).
  - The entry no longer passes the match predicate. So it is not of kind `m`: it is shown as `e` in a settlement screen, or not at all.
  - Neither exception applies, and no line exists. The MUST cannot be met, and the first `u`-abort bullet (v1.md:1183) has no line to act on.
  - The base `approved` paragraph (v1.md:1075-1077) has the same gap. This paragraph is new text, though, and needs a fallback (`held_match` `null`, as for an orphan).

- NEEDS-HUMAN [impl] — v1.md:1272-1277 and v1.md:1307-1311 disagree with the base replacement rule (v1.md:1287-1297) for the shared-line case, where `held_match` is `null`.
  - **Failing case.** In C191's C192-variant (v1.md:2030), U1 is saved with `u` typed on N's line. That `u` is legal: N is in the settlement evidence and is not the held line, the shared line or the row's own entry. A judgement recorded before the batch covers Z.
  - The base rule says the judgement covers an entry on a judgement line "exactly where its line is marked `u` in this file". Its exemption is keyed on `held_match` being `chosen`/`rebound`, which `null` is not. So it gives {N}, and Z is dropped.
  - The new sentence at v1.md:1275 ("a `-` there ends no coverage: only a `u` the user marks adds") gives {Z, N}.
  - The new sentence at v1.md:1307 covers only "a file that changes no `u` mark", so it does not settle this case. No case covers it either.
  - **Fix:** extend the exemption at v1.md:1290-1291 to the `unverified` shared-line case, or add a case.

- NEEDS-HUMAN [human] — C194 (v1.md:2033), with v1.md:1176-1177, accepts `u` on the line holding `3b5d7f`'s **own kept `search` match** T and its identical copy. It records T (count 2) as "unrelated" to a row that keeps T as its match until `resolve`.
  - That contradicts the patch's own reason for the `chosen`/`rebound` abort, "stands for the match the row keeps until `resolve`" (v1.md:1183-1184). It also contradicts Open question 33, "Nor can the user judge unrelated what such a row keeps" (v1.md:2368).
  - Without the copy, the same `u` with `?` on the row line aborts at stage 1: under `full` that line is the proposed match's line (v1.md:386-387). So adding a duplicate turns a refusal into an accepted judgement.
  - That judgement also takes the duplicate copy of T — the very double-booking signal — out of the deferral of the pending `Aktiva:Zweitbroker:Verrechnung` closing balance.
  - Resolution 3 ("a `search` row is decided by R1/R5 as on any row") mandates this, so it is a question about a ratified resolution, not a slip by the builder.

- NEEDS-HUMAN [impl] — v1.md:1191-1194 adds a stage-2 refusal ("`decide` judges it under the writer lock … as L2 judges a `u` on an orphaned row"). It is not in R4 *Order of the checks*, whose list of stage-2 checks reads as exhaustive (v1.md:719-722: "the decide table, the live checks L1, L2 and L3, and the file-level rules G1, G2 and G3"). Nor is it in *Live checks* (v1.md:889-926).
  - It overrides the `keep`/`omitted` no-op cell for `unverified` rows (v1.md:845), as C195 and C196 show.
  - An implementer who follows the stage-2 list misses it. Name it in the list, or say in v1.md:1191-1194 that it is a stage-2 live check alongside L2.

- Minor, no human action needed: v1.md:1085-1088 still says "G2 accepts it only while the row is still `approved`". G2 now accepts an `unverified` row for an `m` (v1.md:1009-1010). The sentence sits in the `approved` paragraph, and no state reaches the contradiction: `resolve` changes the revision, so a file written before it exits 3. A reader taking that sentence on its own would still be misled.

## Attacks that did not land

- **Pause comments missing from U1 and U2.** `5e6f70`'s unvalidated rebind pauses `Aktiva:Bank:Girokonto`. `0b1c2d` and `2d4f6a` are rows of `Haushaltskonto`, though, and the row's own rebind is exempt (v1.md:1202-1203). So there was no defect.
- **0005 never-pre-mark rules missing from v1.md:1146-1151.** The rules the list leaves out (0005 `:1148`, `:1295`, `:2657`, `:3523`) are about creates or `a` pre-marks, never an `m`. So there was no defect.
- **C197, C198 and C199 in place of editing C45, C46 and C177.** This matches the brief's "No accepted case of #210's is edited". So there was no defect.
- **C188, C190 and C210 outcomes.** Each matches the cell it is listed under: exit 3 on a revision change, a reapproval at the new revision, and exit 5 for an orphan the review did not show. So there was no defect.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Advisory security review: issue_211 (review-file: rendering `unverified` rows)

**Attacker-reachable inputs this diff touches:** none in code. The patch changes only the spec `docs/design/specs/review-file/v1.md`, and no source, test, fixture or dependency (the T2 gate log says "no security-relevant path touched"). At spec level the new text governs what `review-file` renders for two inputs: the review file as handed back (threat model, *Where untrusted input enters*, item 5) and, through re-proposal, OFX memo text (item 1). I checked both below and found nothing.

## What I checked (rated against `.oss-scanner/threat_model.md`, *How we rate severity*)

- **Pre-filled approval on an `unverified` row (Critical/High class: an entry written or reapproved without a fresh act of the user).**
  - At `docs/design/specs/review-file/v1.md:1128-1150`, the `m` pre-mark is allowed only where the row's current revision equals the revision in the review record that holds its approval. It is also barred when the claim is orphaned or the row has settlement evidence.
  - These conditions add to the existing exclusions (R4's own and 0005's never-pre-mark rules, `:1146-1150`) and replace none of them.
  - A counterparty who changes the memo in a later statement causes a re-proposal and a new revision (0005 `:1640-1647`). So a hostile or simply changed memo can never ride on a saved default. C188 covers this: unchanged U2 gives exit 3, and review K is not pre-marked. C189 and C190 show that only a typed `m` reapproves.
  - An edit to M after U2 is written orphans the claim, and the pre-marked `m` is then refused (C210, table row `:857`).
  - Every case says the ledger stays byte-identical, and an `unverified` decision reaches no write batch (§10.3). So the worst outcome is a staging-only reapproval at the same revision as one the user already gave. That is no escalation. No finding.
- **A review file that shows something other than what it records (Critical, "a review file that shows something other than what is written").**
  - The new `#` comment (`:1153-1158`, E4 U2 `:1666`) has free wording. The parser takes nothing from it (`:1158`), so a comment line cannot carry a decision.
  - Echoed memo and narration text already has its line and paragraph separators replaced (threat model, *Review file* bullet), so memo text cannot forge that comment or a row line.
  - A `held_match` recorded without a visible `m` (`:1160-1168`) makes a typed `m` decode as Same `yes`. The user still has to type that `m`, and C197/C198 pin that an `m` on any other line aborts (stage 1, `no_chosen_match`). No finding.
- **`u` on lines an `unverified` row keeps or wrote (wrong judgement or coverage).** The three abort cases at `:1179-1194` are covered by C191 (shared line), C195 (held line) and C196 (the row's own entry), each with "exit 5 at stage 2, nothing recorded". The default `-` ends no coverage (`:1272-1277`, `:1307-1311`; C191, C192). These cases include the hostile path (a user-typed `u`), not only the unchanged save. No finding.
- **Shared-line ambiguity (a match on an identity that resolves to more than one entry, High).** For a `chosen`/`rebound` row on a shared line, `held_match` is `null` and `m` aborts (`:1170-1177`; C191). A `search` row falls back to R1/R5 (C194). Nothing reaches a match on an ambiguous identity. No finding.
- **Privacy and fixtures (Critical/High: real data in a committed fixture).**
  - The new E4 rows and the U2 block (`:1647-1672`) use synthetic IDs (`5e6f70`, `m8d2f4b6a0c13`), invented names ("ZETA MARKT", "Zeta Markt Imbiss") and round amounts.
  - They contain no IBAN, real merchant, document content or correspondent name. No finding.
- **Out of scope:**
  - 0005 has other never-pre-mark rules: "destination currency unknown" (`0005:1148`), "pending transfer" (`0005:1295`) and a destination equal to the source account (`0005:2657`). The patch does not list them. They apply to create or queued rows, not to a held `chosen`/`rebound` match, and the catch-all "no other exclusion applies" at `:1132` covers them anyway. So their absence is no finding.
  - C4-verify is UNVERIFIABLE because the patch is docs only, as the brief expects. That is not a finding.

**Result:** no security finding and no NEEDS-HUMAN item. The patch only specifies behaviour, and the abstention invariant it sets out holds in the cases it adds: a reapproval after a re-proposal, after an orphaning, or over settlement evidence is always a typed act of the user.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C4 Verification (red→green) — Confirm the brief’s nine-pins check (K) on the folded base and patched spec — its script or definition and result were absent from the bundle. The independent deferral check went 4→0, all 3,360 outcomes matched, and the frozen pytest verification reports that the docs patch ships no test (`brief.md:71`, `gate-logs/C4-verify.log:10`, `gate-logs/C4-ci.log:114`).
- [ ] C5 Causal adequacy — Make the render and decode rules agree on which mark U2 writes and whether a typed `m` on U1’s unmarked held line is legal. The current text can suppress U2’s approval or cause #194 to refuse U1’s fresh reapproval (`docs/design/specs/review-file/v1.md:330`, `docs/design/specs/review-file/v1.md:550`, `docs/design/specs/review-file/v1.md:1160`, `docs/design/specs/review-file/v1.md:1272`, `docs/design/specs/review-file/v1.md:1665`).
- [ ] T5 Judgment — Confirm merged and closed or rejected work by the affected path — local Git returned only the disposable base snapshot, so the bundle cannot establish whether a prior decision on this file was superseded (`docs/design/specs/review-file/v1.md:1071`, `brief.md:187`).
- [ ] Validation — fitness-to-purpose — Decide whether an unchanged save should reassert a same-revision match on an `unverified` row — that default is a v1 design choice and affects how deliberately users reapprove during recovery (`docs/design/specs/review-file/v1.md:2354`, `docs/design/proposals/draft/0005-beancount-ledger.md:2635`).
- [ ] v1.md:1142-1144 contradicts R3 *Empty is not none* (v1.md:687-693). The new pre-mark clause needs "its settlement evidence set is empty: the settlement screen, run for this review, holds no entry for it".
- [ ] v1.md:1160-1164 adds a MUST that cannot always be met: "Unless the row's claim is orphaned or R2 shows the recorded entry on one line with an identical one … it MUST still record the line of the match in `held_match`". It assumes some line of kind `m` stands for the recorded entry alone.
- [ ] v1.md:1272-1277 and v1.md:1307-1311 disagree with the base replacement rule (v1.md:1287-1297) for the shared-line case, where `held_match` is `null`.
- [ ] C194 (v1.md:2033), with v1.md:1176-1177, accepts `u` on the line holding `3b5d7f`'s **own kept `search` match** T and its identical copy. It records T (count 2) as "unrelated" to a row that keeps T as its match until `resolve`.
- [ ] v1.md:1191-1194 adds a stage-2 refusal ("`decide` judges it under the writer lock … as L2 judges a `u` on an orphaned row"). It is not in R4 *Order of the checks*, whose list of stage-2 checks reads as exhaustive (v1.md:719-722: "the decide table, the live checks L1, L2 and L3, and the file-level rules G1, G2 and G3"). Nor is it in *Live checks* (v1.md:889-926).
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/specs/review-file/v1.md)
- [ ] **The prerequisite is not met, and the target cannot ground the brief.** `dependency-state.json` lists `"210": {"declared": "Depends on", "exists": true, "state": "PLANNED"}`. #210 has been planned but not accepted. The brief, however, is written against "#210's accepted tree" (brief:56, :124-125, :126), and every rule it names is assumed to exist there. `$PDCA_TARGET` does not contain that structure:
- [ ] **The tracker record is missing.** There is no `notes.json` or `sources/` in the bundle, so the problem statement cannot be checked against the #211/#205 thread. The brief's main authority is "proposed by the splitter, *to ratify* by the human before `--accept`" (brief:26-27). Even so, the resolutions are labelled "binding for Do", and resolution 2 leaves its outcome open: "If the human prefers that the move is mandatory, the cases must expect it instead, and the human edits this bullet" (brief:39-41). Until the human ratifies them, the expected results for C191/C192 are undefined, so this part of (S) cannot be falsified. Ratify all six resolutions, especially 2, before Do starts.
- [ ] **The only red→green check depends on a definition outside the bundle.** The success criterion relies on "The (P) grep of #210, extended with `#211` and `i211`" (brief:94), but #210's grep is not stated anywhere in this brief. On the actual target, `#211`/`i211` already has 0 hits in `v1.md`, so the red half (brief:112-113) only exists on a tree that is not present. The other red claim, that "`5e6f70`'s reapproval has no specified rendering … has no decoding" (brief:114-116), is not mechanical. Also, the brief's own "Left to judgement" line (brief:118-119) covers the core deliverable (the pre-mark condition, all six resolutions and the `u`-aborts). So apart from the freeze checks (T)/(K)/(R), the goal is checked by judgement only. Write the literal (P) command into this brief.
- [ ] **The (R) freeze rests on an unproven claim.** The brief asserts that "The owned sets are disjoint, so together they freeze every cell's *Outcome*" (brief:65-66). For that to hold, `--own Status=unverified` and `--own Status=pending` together must cover every row. Rows whose status is something else (`approved`, `applied`, `rejected`, …) would sit outside both sets. Whether those rows are frozen depends on `results/issue_199/check-table-ownership.py` semantics, which are neither in the target nor in this bundle. The dry-run evidence ("448 changed cells" in the `pending` run) only shows that the `pending` freeze fires. It does not show coverage of the other statuses. State the script's `--own` semantics, or add a run that proves full coverage.
- [ ] **The pre-mark condition is presented as complete, but 0005 has more never-pre-mark rules.** (S) lists three clauses (brief:71-75) and cites only §10.3/§18.1/§7/§10.4. 0005 has several other "never pre-marked" rules that can apply to the same row:
- [ ] **One cited support does not support the change.** The brief cites §12 `:2637` (brief:25, :158) for its invariant. That line says "Rows that passed the gates are pre-marked `a`; everything else is `?`". It says nothing about pre-marking an `m` on a candidate line. Pre-marking `m` on an `unverified` row is therefore new behaviour, not supported by that citation; within 0005, only §18.1's negative rule at `:3229-3230` touches it. Either cite where 0005 permits an `m` pre-mark, or list the pre-mark itself (not just its conditions) as a judgement item that needs the human's sign-off.
- [ ] **"One logical fix" holds about seven changes, and two of them reach into #210's text.** The in-scope list (brief:129-137) covers R4, G2, R5, R2, E4 with its variants, two case ranges, and three Open-question items. Two items go beyond rendering:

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
- Iteration delta (if iterating): Auto-iterate (round 1): rebuilding for the implementation-level findings — C4 Verification (red→green) — Confirm the brief’s nine-pins check (K) on the folded base and patched spec — its script or definition and result were absent from the bundle. The independent deferral check went 4→0, all 3,360 outcomes matched, and the frozen pytest verification reports that the docs patch ships no test (`brief.md:71`, `gate-logs/C4-verify.log:10`, `gate-logs/C4-ci.log:114`).; C5 Causal adequacy — Make the render and decode rules agree on which mark U2 writes and whether a typed `m` on U1’s unmarked held line is legal. The current text can suppress U2’s approval or cause #194 to refuse U1’s fresh reapproval (`docs/design/specs/review-file/v1.md:330`, `docs/design/specs/review-file/v1.md:550`, `docs/design/specs/review-file/v1.md:1160`, `docs/design/specs/review-file/v1.md:1272`, `docs/design/specs/review-file/v1.md:1665`).; v1.md:1142-1144 contradicts R3 *Empty is not none* (v1.md:687-693). The new pre-mark clause needs "its settlement evidence set is empty: the settlement screen, run for this review, holds no entry for it".; v1.md:1160-1164 adds a MUST that cannot always be met: "Unless the row's claim is orphaned or R2 shows the recorded entry on one line with an identical one … it MUST still record the line of the match in `held_match`". It assumes some line of kind `m` stands for the recorded entry alone.; v1.md:1272-1277 and v1.md:1307-1311 disagree with the base replacement rule (v1.md:1287-1297) for the shared-line case, where `held_match` is `null`.; v1.md:1191-1194 adds a stage-2 refusal ("`decide` judges it under the writer lock … as L2 judges a `u` on an orphaned row"). It is not in R4 *Order of the checks*, whose list of stage-2 checks reads as exhaustive (v1.md:719-722: "the decide table, the live checks L1, L2 and L3, and the file-level rules G1, G2 and G3"). Nor is it in *Live checks* (v1.md:889-926).. Deferred, not addressed here: 9 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-13

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 7 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
