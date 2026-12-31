# Result — issue 215 / review-file-drop-orphan-and-rebind

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: Proposal 0005 now makes the ledger lead (#214, merged as PR #216). Orphaned claims, rebinding, the orphan *repair* and the pause of matching in an account are all gone from it.
  - `match_source` is `search | chosen` only (`0005:2673-2674`).
  - A matched entry the user edits sends its row back to `pending` with a new revision, and the next `propose` searches again (`0005:1496-1515`, *A matched entry that changes*).
  - On `main`, 0005 has 0 occurrences of `orphan`, `rebound` or `rebind`.

  The review-file spec still defines all of it, with 329 matching lines (`grep -ciE 'orphan|rebound|rebind|repair|paus'`):
  - the offer `orphan` and the `(orphaned match)` rendering (`v1.md:94`, `:101`, `:165`, `:172`, `:196`, `:317`);
  - the review-record fields `orphaned_claim` and `held_match` with `rebound` (`v1.md:549-551`);
  - R4's rebind and repair decisions and the `repaired` match source (`v1.md:771-775`);
  - the `Orphaned` axis of the decide table (`v1.md:776-779`), and the pause paragraph (`v1.md:807-811`);
  - *The pause in a review* (`v1.md:1129`);
  - the examples E1 and E6, 57 of the 196 cases, and the Open questions built on them.

  So an implementer reading the spec builds states that 0005 no longer has. #211 is blocked behind this change, because its rules would otherwise have to be written against `rebound` and orphaned claims.
- Success criterion: Two trees: the patched tree, and BASE = `origin/main`, the base the driver resets to. Wave 0 sets no `$PDCA_VERIFY_BASE`. Every command runs from the harness root with `python3 -I`, and Do pastes each command and its output into `build-notes.md`.
  - **Precondition.** On BASE:
    - (T) exits 0;
    - (R) shows 0 problems against itself;
    - the six live-cell pins below pass;
    - the three removal pins fail;
    - (P) prints 319 and (P2) prints 5.

    If any of these does not hold, Do stops and reports.
  - **(T)** `results/issue_199/check-decision-table.py <patched v1.md>` exits 0. The table keeps its header and axes **unchanged**, because the checker pins them (`check-decision-table.py:17-26`). It stays a partition: every live (non-`unreachable`) row names at least one existing case.
  - **(K)** `results/issue_203/check-pinned-cells.py --pins-from results/issue_215/brief.md <patched v1.md>` exits 0 with `9 pins, 0 failing`.
    - **The removal pins.** Every cell carrying a value that 0005 no longer has becomes `unreachable`, and the reason names 0005 §8.2, *A matched entry that changes*:
      - `pin: Match=rebound,repaired => unreachable`
      - `pin: Orphaned=yes => unreachable`
      - `pin: Offer=orphan => unreachable`
    - **The live-cell pins.** These are the six live rows whose Outcome text mentions orphans, rebinds or repair today. Their wording changes, but their outcome kind does not:
      - `pin: Status=approved; Match=none,search,chosen; Orphaned=no; Offer=other; Decision=keep,omitted => record`
      - `pin: Status=unverified; Match=none,search,chosen; Orphaned=no; Offer=other; Decision=reject => record`
      - `pin: Status=unverified; Match=chosen; Orphaned=no; Offer=other; Decision=match; Same=yes; Edited=no => record`
      - `pin: Status=applied; Match=none,search,chosen; Orphaned=no; Offer=other; Decision=keep,omitted => no-op`
      - `pin: Status=applied; Match=none,search,chosen; Orphaned=no; Offer=other; Decision=create,confirm,match; Same=yes => no-op`
      - `pin: Status=applied; Match=none,search,chosen; Orphaned=no; Offer=other; Decision=skip,reject => exit 5`
  - **(R) No live outcome changes except the rewording (mechanical freeze).** `results/issue_199/check-table-ownership.py --diff BASE PATCHED --own Match=rebound,repaired --own Orphaned=yes --own Offer=orphan` prints `diff: 3360 cells, 2856 owned (…), 103 problems`. It must print exactly **103**, no more and no fewer.
    - Those 103 are the live cells of the six rows pinned above: BASE lines 816, 852, 855, 864, 865 and 869 contribute 24 + 12 + 1 + 24 + 18 + 24.
    - (P) forces every one of those cells to change, because each row's BASE text contains a removed term.
    - So exactly 103 means that no other live cell's Outcome changed. The other 401 of the 504 live cells keep their Outcome text, normalised.
    - Dry-run of BASE against itself: `2856 owned (0 changed), 0 problems`.
    - If Do finds a live cell whose outcome 0005 now contradicts on substance, not just in wording, it does **not** change it. It stops and reports, because that is a design decision.
  - **(P) Nothing left to reach.** This command prints at most `3`:

    ```
    grep -iE 'orphan|rebound|rebind|repair|paus' <v1.md> | grep -vE '^\| Status \| Match \| Orphaned \|' | grep -vE '^\|[^|]*\|[^|]*\|[^|]*\|[^|]*\|[^|]*\|[^|]*\|[^|]*\| unreachable' | wc -l
    ```

    The only lines it may still match are the first lines of the legend items **Match**, **Orphaned** and **Offer** (`v1.md:770-779` on BASE). Each of those items says, in one line, that the value or axis is kept only so the checked table keeps its format, and that every cell carrying it is `unreachable` (0005 §8.2). Do lists the surviving lines in `build-notes.md`. On BASE the command prints `319`.

    **(P2) The `unreachable` reasons do not re-explain the removed states.** (P) exempts every `unreachable` row whole, so this closes that gap. It looks only at the Outcome column (field 9), not the axis columns that must still carry `rebound`, `repaired`, `yes` and `orphan`. This command prints `0`:

    ```
    awk -F'|' '/^\|/ && $9 ~ /^ *unreachable/ && tolower($9) ~ /orphan|rebound|rebind|repair|paus/' <v1.md> | wc -l
    ```

    On BASE it prints `5` (rows `v1.md:844`, `:860`, `:874`, `:875` and `:876`, dry-run 2026-12-21). A reason for a removed value names 0005 §8.2, *A matched entry that changes*, and says that 0005 has no such state. It does not use the removed terms.
  - **(A)** `results/issue_198/check-0005-anchors.py <patched v1.md> <0005 on main>` exits 0. On BASE it reports 14 fragments and 0 unresolved.
  - **(6)** `nox -s gate` passes (C4-ci), including `nox -s docs` and typos.
  - **(C) Unchanged, checked by judgement:**
    - the rules for live states;
    - the `search` and `chosen` paths, which are now the only match sources;
    - the trade-screen, §7 FX-confirmation and multi-currency chosen matches (`0005:1530-1533`);
    - R5's evidence-only decision;
    - G1, G2 and G3;
    - #211's deferral sentences (`v1.md:1082-1083`, `:1550`, C13's parenthetical). Those belong to #211 and stay as they are.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: `docs/design/specs/review-file/v1.md` only. Remove every rule, record field, offer, rendering, example passage, case and Open question that exists only for orphaned claims, rebinding, orphan repair or the pause. Specifically:
  - R1's `orphan` offer and `(orphaned match)`. Candidate lines remain for chosen matches only: trade screens, §7 FX confirmations and multi-currency sources.
  - R3's `orphaned_claim` field and the `rebound` value of `held_match`, plus the review-record text that serves them.
  - R4's rebind, the repair, the `repaired` source, the restore from `human_correction`, and *The pause in a review*.
  - The decide table:
    - The axes stay. Every cell whose Match is `rebound` or `repaired`, whose Orphaned is `yes` or whose Offer is `orphan` becomes `unreachable — …`. Collapsing them into as few rows as the partition allows is preferred.
    - A straddling row is split so that its live cells keep their Outcome.
    - The six pinned rows lose their orphan/rebind wording and keep their kind.
    - The legend says why the dead values remain.
    - The pause paragraph goes.
  - The examples E1 and E6, and every case:
    - A case whose setup or expected result depends on a removed state is **withdrawn**. Its ID is not reused.
    - A case that only mentions one in passing is **reworded**, and its expected result stays the same. The rewording keeps **none** of the terms `orphan`, `rebound`, `rebind`, `repair` or `paus…`, because (P) counts every case row. A case that cannot be stated without them is withdrawn instead.
    - If a live row loses its last case, Do rewords a remaining case to cover it or adds one numbered **C220 onwards**. C187–C199 and C210–C219 are reserved for #211.
    - *Conformance*'s case-range sentences (`v1.md:1327-1330`) are updated to match, in this form:
      - The ranges keep their spans (for example "C116 to C169"), so that they keep reading as the IDs each rule owns.
      - Each rule's sentence is followed by one sentence that lists the withdrawn IDs inside its ranges: "Within these, C…, C… are withdrawn (0005 §8.2) and their IDs are not reused."
      - A range whose IDs are all withdrawn is dropped from the sentence and listed as withdrawn.
      - So no sentence claims that a withdrawn case exists.
  - The Open questions that only concern removed states are removed. Numbering is renumbered only if the spec's convention requires it, and `build-notes.md` maps old numbers to new.
  - `build-notes.md` lists each withdrawn case, each reworded case and each removed Open question, each with its BASE line.

  **Out of scope:**
  - any change to 0005, 0004 or the harness checker scripts;
  - the table's header and axes;
  - any live cell's outcome;
  - #211's `unverified` rendering and pre-mark (#211);
  - 0005 §12 *A split the user writes* (a separate issue, see *Ordering note*);
  - **the code**: `src/autobook/pipeline/review_file.py`, `review_parser.py`, `decide.py`, `staging.py` and their tests still implement orphan, rebind and repair (`grep -rli 'orphan\|rebound' src` on `main`). Removing that is a follow-up implementation issue (#32/#194 follow-up) for the human to file;
  - tracker edits.

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: likely-fix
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

Align the draft review-file v1 spec with proposal 0005 after #216 by retiring orphaned claims, rebinding, repair and the matching pause while preserving live decide-table outcomes.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm the prior-art search for the affected file before closing #215. The brief records merged PRs by path and an issue search by keyword. The supplied one-commit snapshot cannot establish the history of merged, closed or rejected work by path (`brief.md:144`). |
| C2 Reproduction (red pre-fix) | PASS | The exact pre-fix blob reproduced the obsolete states. The three removal pins found 658, 808 and 1,090 wrong cells, the six live pins passed, and the two scans returned 319 and 5 (`patch.diff:2`, `brief.md:77`). |
| C3 Change | PASS | The patch stays within the draft spec and preserves the decide-table header, axes and live outcome kinds, so the removal stays within the scope of #215 (`docs/design/specs/review-file/v1.md:782`, `docs/design/specs/review-file/v1.md:1234`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Decide whether to accept the independent red→green replay for the documents. The named issue-specific checkers were outside the bundle, the frozen pytest wrapper exited 77 before running tests, and both local docs checks and the captured CI gate passed (`brief.md:82`, `gate-logs/C4-verify.log:10`, `gate-logs/C4-ci.log:148`). |
| C5 Causal adequacy | PASS | The removal addresses the source of the mismatch. Proposal 0005 assigns ordinary stale matches to apply and reproposal, and the spec preserves the recovery hold for an unverified row (`docs/design/specs/review-file/v1.md:691`, `docs/design/specs/review-file/v1.md:814`, `docs/design/proposals/draft/0005-beancount-ledger.md:1516`, `docs/design/proposals/draft/0005-beancount-ledger.md:2347`). |
| T1 Structure | PASS | All 3,360 table cells have exactly one outcome, and every live table row cites at least one extant case, so an implementer can derive an unambiguous table result (`docs/design/specs/review-file/v1.md:744`, `docs/design/specs/review-file/v1.md:782`). |
| T2 Shape | PASS | The draft record permits only the surviving match sources, and the affected-path check agrees with the frozen scanner that the patch requires no threat-model update (`docs/design/specs/review-file/v1.md:539`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | This is a draft-spec change. The frozen testenv gate found no dependency, test module or testenv changes and skipped collection (`patch.diff:1`, `gate-logs/C4-testenv-collect.log:10`). |
| T4 Contribution | N/A | The PR body and commit message are drafted after Check. The contribution gate reports that its substantive audit runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Make the effect of `fx_offered` on a `full` offer explicit so an implementation uses the correct saved decision. R3 says the flag only affects `fx_confirmation`, but R1 and R4 use it to suppress a `search` proposal under any offer, including an automatic trade match (`docs/design/specs/review-file/v1.md:102`, `docs/design/specs/review-file/v1.md:361`, `docs/design/specs/review-file/v1.md:568`, `docs/design/specs/review-file/v1.md:1044`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether the draft can guide #211 while the FX create refusal and the hard-hold footprint remain open. Those decisions affect whether a user can decline an FX candidate and which rows recovery must resolve together (`docs/design/specs/review-file/v1.md:1763`, `docs/design/specs/review-file/v1.md:2069`, `brief.md:193`). |

### Independent replay

I read the pre-fix document with `git show HEAD:<path>` and the patched document from the supplied target. Both blobs match the patch's index line. A reverse-apply check and `git diff --check` passed. This exercised both states without changing the target.

- **Table, pins and ownership.** Both tables covered all 3,360 cells without overlap or missing case references. After the patch all nine pins passed and all 2,856 owned cells were unreachable. Of the 504 live cells, exactly 103 changed wording and kept their outcome kind. The changes were confined to the six pinned base rows, with counts of 24, 12, 1, 24, 18 and 24. A base self-comparison had zero differences. (`brief.md:34`, `brief.md:47`, `docs/design/specs/review-file/v1.md:782`)
- **Scans and links.** P/P2 went from 319/5 to 3/0. The three remaining mentions are the table legend. All 14 proposal fragments resolved in both states. The local docs linter, six docs-check unit tests, relative-link and ADR checks, and spelling scan passed. Frozen CI also records 3,192 tests passed and success across all eight nox sessions. (`docs/design/specs/review-file/v1.md:753`, `docs/design/specs/review-file/v1.md:2086`, `gate-logs/C4-ci.log:118`, `gate-logs/C4-ci.log:148`)
- **Carry-forward.** C226 distinguishes two visible lines with the same identity from one visible line plus an out-of-window copy. The former withdraws the match on an unchanged save and the latter exits 5 at G2. C220 leaves the lone-row outcome to recovery, and the FX/G3 conflict is recorded as an open question. The brief conditions `Fixes #215` on filing and linking the separate split-edit issue and otherwise calls for `Refs #215`. (`docs/design/specs/review-file/v1.md:1769`, `docs/design/specs/review-file/v1.md:1763`, `docs/design/specs/review-file/v1.md:2069`, `brief.md:96`)

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 215, iteration 6

I tried to refute the evidence, the three sign-off edits and the removal itself. I found no defect the builder needs to iterate on. Two points need a human decision. All `v1.md` lines are `docs/design/specs/review-file/v1.md` in the patched target.

## Needs a decision

- NEEDS-HUMAN [human] — **The spec still fixes a minimum hard-hold footprint, although it says it does not.** `v1.md:868-870` says the footprint belongs to the recovery specification, "so this specification does not fix it". `v1.md:880-882` then has G1 count an entry that can no longer be located as holding "at least every `unverified` row" of the accounts it posted to. C220's second-row case (`v1.md:1763`) makes that a required exit 5. Proposal 0005 leaves these footprints to the recovery specification (`docs/design/proposals/draft/0005-beancount-ledger.md:2367-2375`). Concrete case: X is edited, `5e7a9c` is in the batch, and `x` is saved on `1c3e5a`. A recovery specification with a narrower footprint would allow the rejection, but v1 requires the file to be refused. The sign-off edit is met as worded: rejecting the lone row is no longer required. The two-row exit 5 is carried over from BASE's C184. Decide whether that fail-closed minimum may stay, or whether the second-row case should be non-normative too.
- NEEDS-HUMAN [human] — **Follow-ups that the spec text or the brief relies on have no issue number in the spec.** The new FX open question ends "Settling it is a follow-up" (`v1.md:2084`) and cites no issue, while the repo rubric settles a deferral with "tracked in #N". Until that issue exists, v1 knowingly refuses a whole file on an `a` that 0005 allows (`0005:1309-1312`). Before publish, file it, and file the issue for #215's second comment or use `Refs #215`. The code follow-up should also cover `docs/design/architecture/05-building-block-view.md:1445`, which cites "the specification's `(orphaned match)`", and the citations of withdrawn C207 at `src/autobook/pipeline/decide.py:514` and `tests/test_decide.py:1281`. All three are outside this patch's one-file scope.

## Observation, no action asked

- **The out-of-window copy trap that edit 1 documents for `chosen` matches also exists for `search` matches, and the spec does not say so** (`v1.md:355-359`, `v1.md:900-904`; compare `v1.md:974-979`). Example: the second side of a transfer holds a `search` match on an entry Autobook created. The user copies that entry with its `autobook-id` and moves the copy's date outside the match window. One line still shows the identity, so `held_match` is `search`, and a pre-marked `a` decodes as `confirm`. G2 then finds two entries and the unchanged file exits 5. BASE behaves the same way, and refusing is the safe result, so this is a documentation gap and not a regression.

## Attempted and could not refute

- **Red to green.** The four named harness checkers are not in this bundle, so I did not run them. I wrote an independent parser for the decide table and ran it on BASE and on the patched file:
  - (P) gives 319 on BASE and 3 patched. (P2) gives 5 and 0.
  - Both tables cover all 3360 cells with no overlap. Every live row names at least one existing case.
  - Every cell with `rebound`, `repaired`, Orphaned `yes` or Offer `orphan` is `unreachable`.
  - Exactly 103 of the 504 live cells changed Outcome text: 24, 12, 1, 24, 18 and 24, from BASE lines 816, 852, 855, 864, 865 and 869. None changed its outcome kind.
  - All 14 fragments linked into 0005 resolve, and no link label is undefined or unused.
- **`C4-verify` is unverifiable** because the patch ships no test (`gate-logs/C4-verify.log`). That is expected for a docs-only change and is not evidence against it. `C4-ci` passed, but it only checks links, spelling and formatting here, so it says nothing about whether the rules are right.
- **Sign-off edit 1 (R4).** I looked for a state outside *Pre-marked*, *Held* and *Not shown*, or in two of them (`v1.md:962-1006`), and found none: an identical copy, a changed copy in or out of the window, both kinds of copy together, an entry of another identity sharing the line, and an entry edited out of the predicate. The rule matches `_held_match` (`src/autobook/pipeline/review_file.py:365`), and C226 (`v1.md:1769`) follows from G2 in both variants.
- **Sign-off edit 3 (FX and G3).** The open question (`v1.md:2069-2084`) describes what the rules do today, for a hand-written entry as well as one Autobook created. No live cell changed.
- **Lost coverage.** For the 49 withdrawn cases I looked for live behaviour left without a case. The live parts are covered by C221 to C226, C180 and C220. The withdrawn IDs listed in *Conformance* (`v1.md:1253` onwards) match the IDs actually removed.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory) — issue 215, `docs/design/specs/review-file/v1.md`

**Attacker-reachable inputs touched (in the spec only; no code changes):** the saved review file as `decide` reads it (threat model input 5), and ledger edits by the user or another writer between review and `decide`/`apply` (input 4). The patch changes no memo, OFX, paperless, model or pack handling.

**No security finding in this diff.** I found no path where the new text books something without an `a` in the file, books it twice, or writes anything other than what was shown. This is a reading of the spec against proposal 0005; nothing was executed, and I did not replay the decide table mechanically.

What I checked:

- **Entry edited or deleted, old file saved again** (`v1.md:900`, C221, C225). A confirm or match no longer resolves and G2 exits 5. A held match now also needs at least one entry, so deleting both copies refuses (C200).
- **`a` over a chosen match whose entry was edited** (C122, `v1.md:810` onward for the `applied` rows). `decide` now accepts it where BASE refused it. C122's claim that `apply` then queues it matches 0005 §10.3 step 3: a create on a multi-currency source, or one approved over shown candidates, is queued on any difference from the set the review showed. That covers a deleted entry too. An `applied` row still refuses every changed decision.
- **Copy of an entry that keeps its `autobook-id`** (`v1.md:962`, C226). With both copies shown, nothing is pre-marked. With one shown, G2 refuses the unchanged file (exit 5). Neither books anything. The second case blocks the whole file until the user clears that `m`, which is loud and recoverable.
- **Unchanged save where no line shows the match** (C222, C226). The match and approval are withdrawn and the claim released. This books nothing, and the row returns to `pending`.
- **Removal of the orphan pause, L2 and L3** (`v1.md:813-815`). This follows 0005 §8.2, *A matched entry that changes*. The `unverified` hard hold is still stated, and `x` stays the only decision that releases it.
- **C220 and G1** (`v1.md:833-890`, C220). For a lone row whose entry cannot be located, v1 now requires neither rejecting it nor refusing the file. An implementation could therefore release that hard hold. Sign-off directed this and left it to the recovery specification, so I do not raise it. That specification has to settle it before `decide` implements G1.
- **G3 and the FX confirmation** (`v1.md:2069`). Refusing `a` there fails closed (nothing is recorded). It is already recorded as an open question.
- **Fixtures.** The examples and cases I read use synthetic names and amounts, with no IBAN or real memo.

Note for the human, outside this diff and not a finding against it: `.oss-scanner/threat_model.md` still describes the orphan rebind and the account pause (around lines 861, 880-881 and 1034-1036). Proposal 0005 and `AGENTS.md` no longer have them. Until the threat model is updated, a later review of the code follow-up could rate the removal of the pause as a broken property. It may be worth including in the follow-up issue for the code.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] C1 Spec — Confirm the prior-art search for the affected file before closing #215. The brief records merged PRs by path and an issue search by keyword. The supplied one-commit snapshot cannot establish the history of merged, closed or rejected work by path (`brief.md:144`).
- [x] C4 Verification (red→green) — Decide whether to accept the independent red→green replay for the documents. The named issue-specific checkers were outside the bundle, the frozen pytest wrapper exited 77 before running tests, and both local docs checks and the captured CI gate passed (`brief.md:82`, `gate-logs/C4-verify.log:10`, `gate-logs/C4-ci.log:148`).
- [x] T5 Judgment — Make the effect of `fx_offered` on a `full` offer explicit so an implementation uses the correct saved decision. R3 says the flag only affects `fx_confirmation`, but R1 and R4 use it to suppress a `search` proposal under any offer, including an automatic trade match (`docs/design/specs/review-file/v1.md:102`, `docs/design/specs/review-file/v1.md:361`, `docs/design/specs/review-file/v1.md:568`, `docs/design/specs/review-file/v1.md:1044`).
- [x] Validation — fitness-to-purpose — Decide whether the draft can guide #211 while the FX create refusal and the hard-hold footprint remain open. Those decisions affect whether a user can decline an FX candidate and which rows recovery must resolve together (`docs/design/specs/review-file/v1.md:1763`, `docs/design/specs/review-file/v1.md:2069`, `brief.md:193`).
- [x] **The spec still fixes a minimum hard-hold footprint, although it says it does not.** `v1.md:868-870` says the footprint belongs to the recovery specification, "so this specification does not fix it". `v1.md:880-882` then has G1 count an entry that can no longer be located as holding "at least every `unverified` row" of the accounts it posted to. C220's second-row case (`v1.md:1763`) makes that a required exit 5. Proposal 0005 leaves these footprints to the recovery specification (`docs/design/proposals/draft/0005-beancount-ledger.md:2367-2375`). Concrete case: X is edited, `5e7a9c` is in the batch, and `x` is saved on `1c3e5a`. A recovery specification with a narrower footprint would allow the rejection, but v1 requires the file to be refused. The sign-off edit is met as worded: rejecting the lone row is no longer required. The two-row exit 5 is carried over from BASE's C184. Decide whether that fail-closed minimum may stay, or whether the second-row case should be non-normative too.
- [x] **Follow-ups that the spec text or the brief relies on have no issue number in the spec.** The new FX open question ends "Settling it is a follow-up" (`v1.md:2084`) and cites no issue, while the repo rubric settles a deferral with "tracked in #N". Until that issue exists, v1 knowingly refuses a whole file on an `a` that 0005 allows (`0005:1309-1312`). Before publish, file it, and file the issue for #215's second comment or use `Refs #215`. The code follow-up should also cover `docs/design/architecture/05-building-block-view.md:1445`, which cites "the specification's `(orphaned match)`", and the citations of withdrawn C207 at `src/autobook/pipeline/decide.py:514` and `tests/test_decide.py:1281`. All three are outside this patch's one-file scope.
- [x] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/specs/review-file/v1.md)
- [x] The root cause holds. On `12f1bee`, `v1.md` has 329 lines matching `orphan|rebound|rebind|repair|paus` and 113 matching `rebound`. 0005 has 0 matches for `orphan|rebound|rebind`. `0005:2673-2674` reads `search | chosen`. `0005:1496` is the start of *A matched entry that changes*. The `v1.md:94` citation (`(orphaned match)`) also matches.
- [x] Criterion (R) is exact but fragile. It requires exactly 103 problems, which is the sum 24 + 12 + 1 + 24 + 18 + 24 over six BASE rows. Splitting straddling rows may legitimately alter cell counts or normalised text of live cells that were not pinned. Examples are the `unverified` rows 847, 849 and 852, whose Match lists contain `rebound`, and the row-856/859 style rows that mix live and dead values. The brief says the live cell's Outcome text must stay the same. Rows 847, 849 and 852 mention "claim" and "pause" wording only inside rows that do or do not contain a removed term. If (P) forces rewording of cells the brief did not pin, (R) is not 103. The brief tells Do to stop and report on any mismatch. So the plan has no route for "103 is wrong, but the substance is right", and the human will probably have to adjudicate. I could not run (R) because the checkers are not in the target.
- [x] Criterion (P) has a gap. It prints at most 3 and ignores any line that has `unreachable` in column 8 or that starts with the table header. The `|[^|]*...| unreachable` filter exempts every row that is `unreachable` and mentions the terms, however long its reason text. A rewritten reason that re-explains the removed states would pass (P). The hit count of 3 also relies on prose lines that sit outside tables. C-case rows (`| C178 | R6 | … rebind …`) match the grep, so withdrawn cases must be fully deleted. Rewording a case cannot keep any of these words. That is stricter than the "mentions in passing" wording in Scope. For example, a reworded case that still says "orphan" is allowed by Scope but fails (P).
- [x] The case-range bookkeeping carries a risk. `v1.md:1327-1330` currently lists R4 as "C13, C14, C24 to C33, C116 to C169 and C200 to C209" and R6/G1 as "C13, C44 to C48 and C170 to C186". The last case on BASE is C209. The brief reserves C187-C199 and C210-C219 for #211 and starts new cases at C220. A withdrawn ID leaves a gap in the range sentences, which are written as contiguous ranges. The brief does not say whether the sentence should list the gaps or keep the ranges. Please state which. Otherwise a checker or reviewer can read the sentence as a false claim.
- [x] Scope is large for one patch. The brief's own difficulty note says 47 of 76 rows, 57 cases, E1, E6, R1-R4 and the Open questions change. It also bundles a judgement call: "reword remaining case to cover a live row or add C220+". The mechanical gates cannot check whether that judgement is right. The brief says so, but it is a risk. Consider whether the Open-question removals and the example rewrites should be reviewed in a separate pass from the decide-table work. This is advisory only, since it is still one logical fix.
- [x] The dependency declarations are inconsistent. The brief has `Conflicts with: 211`, yet the Ordering note says "#211 depends on this issue" and "#211's (K) pins are restated for the tree this patch leaves". Both edit only `v1.md`. If #211 rebases onto this patch, the conflict is intended and sequential, and the declaration reads oddly. No `Depends on` is declared for #215 itself, which is fine because #216 is merged. I could not check `dependency-state.json` because it is absent. Please confirm that Conflicts-with, rather than a Stacks-on, is what the harness needs to serialise the two.
- [x] Comment 2 on #215 asks for "the spec's rule that amounts are never edited" to be narrowed, with conformance cases. The brief defers this to a new issue the human files before publish. That is a deliberate scope cut, but the issue says "Fixes #215" would close it while the second comment's work stays undone. Please do not close #215 with `Fixes` until that follow-up exists, or use `Refs`. The brief's `Closing: Fixes #215` conflicts with its own "Not closed by this PR" note.
- [x] Criterion (6), `nox -s gate`, is hard to check from the brief. The brief says C4-verify gives UNVERIFIABLE for docs-only patches. So the binding check is the host harness scripts, which are outside the target repo. Their paths are `results/issue_199/...`, `results/issue_203/...` and `results/issue_198/...`, and `results/` does not exist in the target checkout. Do must run them from the harness root as stated. If a Do sandbox lacks those checkers, the red→green is unverifiable. The brief addresses this only by saying "Do stops and reports" on the Precondition.
- [x] C1 Spec — Confirm prior art for the affected spec path before sign-off. The brief records merged work by path and a keyword search for removal attempts, but the single-commit snapshot cannot establish whether a closed or rejected attempt touched this path (`brief.md:144`).
- [x] T5 Judgment — Confirm whether C220 should normatively allow rejecting the lone row after its matched entry disappears. The case uses source accounts from journal evidence to decide which rows might still be held, and the recovery spec owns that footprint (`docs/design/specs/review-file/v1.md:1682`, `docs/design/specs/review-file/v1.md:1885`, `docs/design/proposals/draft/0005-beancount-ledger.md:1485`).
- [x] T5 Judgment — Confirm the closed or rejected work search against the affected file path — the brief records merged prior art by path and a tracker search by keyword, while the disposable history contains only the synthetic base. A prior rejection could affect the proposed retirement. (`docs/design/specs/review-file/v1.md:28`, `brief.md:144`)
- [x] **No frozen gate log shows the brief's binding checks.** `C4-verify` is `unverifiable` with exit 77 (`gate-logs/C4-verify.log`), and `C4-ci` covers only the general gate, docs lint and typos. The harness scripts for (T), (K), (R) and (A) are not in this bundle, so I could not run them. My own re-implementation agrees with the expected numbers (below), but it is not the named oracle. Confirm the scripts' output at sign-off.
- [x] C1 Spec — Confirm the prior-art search covered closed and rejected PRs by affected file path. The brief records merged history for `docs/design/specs/review-file/v1.md` and an issue search for “orphan”, and the supplied checkout has only the snapshot commit (`brief.md:144`).
- [x] C3 Change — Confirm whether the new pre-marking rule should also cover existing duplicate and FX cases. The new rule forces `?` for every pending or approved search match with a null `held_match`, which can change what saving an untouched review does even without an edited or deleted entry (`docs/design/specs/review-file/v1.md:359`, `docs/design/specs/review-file/v1.md:999`, `docs/design/specs/review-file/v1.md:1679`, `brief.md:70`).
- [x] T5 Judgment — Confirm whether G1 may reject the C220 row on its own using the original posting accounts as the hard-hold footprint. The recovery specification still owns that footprint, which determines which counterpart rows must wait or be resolved together (`docs/design/specs/review-file/v1.md:1708`, `docs/design/specs/review-file/v1.md:1921`, `docs/design/specs/review-file/v1.md:1935`, `docs/design/proposals/draft/0005-beancount-ledger.md:1478`).
- [x] same-wave conflict: issue_215's change conflicts with issue_196's, accepted in its own wave, in docs/design/specs/review-file/v1.md — not accepted, so it is not published. Either declare `Conflicts with: 196` in its brief and iterate-plan it (`pdca signoff 215 --iterate-plan`, or in its sign-off session): the next `pdca flow` run re-plans it, so start that run once issue_196's change is on your base; or tick this row and accept it again to publish it anyway, and the fold holds one of them out of its line

## 7. Proven / not proven
- Proven by which oracle: gates overall = unverifiable; passed: C4-ci (./engine/nox.sh gate), C4-testenv-collect (./engine/scripts/check-testenv-collect.sh).
- Unproven / needs manual run: C4-verify (unverifiable), T4-contribution (deferred); and anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: merged-wider
- Iteration delta (if iterating):
- By / date: Eduard Ralph / 2026-12-23

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 8 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
- issue_215 follow-up: R3 says `fx_offered` affects only `fx_confirmation`, but R1/R4 use it to suppress `search` under a `full` offer — align the wording
- issue_215 follow-up: G1/C220 second-row exit 5 still fixes a minimum hard-hold footprint (from BASE C184) though the recovery spec owns it — decide keep or make non-normative
- issue_215 follow-up: file issues before publish — FX/G3 open question (v1.md:2084), #215 comment 2 (else `Refs #215`), code removal of orphan/rebind incl. ch.5:1445, decide.py:514 + tests/test_decide.py:1281 (C207), threat-model pause/rebind text
- issue_215 follow-up: conflicts with issue_196 (same v1.md base blob ae25c7b; 196 adds 14 orphan-term lines e.g. C343) — whichever merges second must rebase and re-run (P)
