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

Review #211’s render and decode rules for `unverified` rows, including when a saved review must carry a fresh, typed reapproval.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm prior art for `docs/design/specs/review-file/v1.md` before settling the design. The path-scoped history contains only the supplied synthetic base commit, and the bundle has no merged-history or closed/rejected-work search record (`brief.md:154`, `docs/design/specs/review-file/v1.md:2391`). |
| C2 Reproduction (red pre-fix) | PASS | Stashing the patch exposed four deferral markers on the folded base, including R4’s outstanding rendering rule. With no held line for an unmarked `no_chosen_match` rebind, the parser had no legal line for the typed `m` (`docs/design/specs/review-file/v1.md:1081` on the base, `docs/design/specs/review-file/v1.md:322` in the patched target). |
| C3 Change | PASS | The patch stays in the review-file spec. All 3,360 table outcomes and G1 are preserved, and C13’s only edit removes its resolved deferral. The S2 question stays with §18.2 (`docs/design/specs/review-file/v1.md:810`, `docs/design/specs/review-file/v1.md:1000`, `docs/design/specs/review-file/v1.md:1887`, `docs/design/specs/review-file/v1.md:2489`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Obtain the required nine-pin (K) results for the folded base and patched spec. The bundle contains neither the check’s definitions nor its output. The deferral scan went 4→0, all 3,360 table outcomes matched, and the frozen pytest oracle reports that the patch ships no test (`brief.md:71`, `gate-logs/C4-verify.log:10`, `gate-logs/C4-ci.log:136`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Make the shared-line rule explicit in R2 and align the R3 record contract with it. R3 still prescribes the held form for a shared chosen/rebound match, which decodes an unchanged save as a match, while R4 and C191 require null and a no-op. A decoder following R3 reaches G2’s refusal on that same file (`docs/design/specs/review-file/v1.md:404`, `docs/design/specs/review-file/v1.md:550`, `docs/design/specs/review-file/v1.md:748`, `docs/design/specs/review-file/v1.md:1019`, `docs/design/specs/review-file/v1.md:1188`, `docs/design/specs/review-file/v1.md:2065`). |
| T1 Structure | PASS | The spec names the renderer, stored review data, decode stage and writer-locked live check needed to keep decisions on these rows in staging (`docs/design/specs/review-file/v1.md:718`, `docs/design/specs/review-file/v1.md:927`, `docs/design/proposals/draft/0005-beancount-ledger.md:1648`). |
| T2 Shape | PASS | The spec reuses the established line and entry identity fields. The single changed path is the spec, consistent with the threat-model gate’s path check (`docs/design/specs/review-file/v1.md:552`, `docs/design/specs/review-file/v1.md:927`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | This is a specification change. The supplied CLI exposes `review-file` for pending rows and has no `decide` command for exercising U1 or U2 (`src/autobook/cli.py:6`, `src/autobook/cli.py:670`). |
| T4 Contribution | N/A | The gate ran before `pr-description.md` was drafted. Publish reruns the substantive audit of the contribution artifacts (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Extend C194 through a second render and unchanged save after its valid `u`. Without that case, the all-`-` instruction for a shared line can suppress the mark that R5 would render for the stored search-row judgement, and the next save can end that coverage (`docs/design/specs/review-file/v1.md:1188`, `docs/design/specs/review-file/v1.md:1287`, `docs/design/specs/review-file/v1.md:1307`, `docs/design/specs/review-file/v1.md:2068`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether an unchanged save may repeat a same-revision match approval on an `unverified` row, and whether the `u` refusals give users the right controls while recovery is outstanding. These choices determine when users must act explicitly and what they can clear before `resolve` (`docs/design/specs/review-file/v1.md:1202`, `docs/design/specs/review-file/v1.md:2391`, `docs/design/proposals/draft/0005-beancount-ledger.md:3093`, `docs/design/proposals/draft/0005-beancount-ledger.md:3229`). |

## Evidence

- Stashed the single modified file, ran the deferral scan against the folded base, and popped the stash. The restored target diff matched `patch.diff` byte for byte and `git diff --check` passed. Independently expanded all 76 decision-table rows over the seven input domains. The 3,360 cells were covered exactly once in each tree, with identical outcomes. Six table rows gained case references, all of which resolve. All 14 proposal 0005 heading anchors resolved uniquely in both trees (`docs/design/specs/review-file/v1.md:810`, `docs/design/specs/review-file/v1.md:2534`).
- The local nox run passed docs and spelling. Its remaining sessions could not install packages in this sandbox. The frozen run completed all eight sessions and records 2,221 passing tests, one skip and 15 deselections. The bundle-specific pytest oracle reported no changed test, and the collect-only gate reported no dependency, test or test-environment changes to trigger collection. The named harness table and anchor scripts were outside the bundle, so the checks above are independent comparisons of the supplied trees. The nine-pin check remains unevidenced (`gate-logs/C4-ci.log:98`, `gate-logs/C4-ci.log:128`, `gate-logs/C4-verify.log:10`, `gate-logs/C4-testenv-collect.log:10`).
- The R2 section is byte-identical to the base. For C191, the distinction between the held form and literal `null` matters at stage 1: the held form submits a match even without a mark. For C194, after the first `u` is saved, R5’s renderer would write `u` on the shared line because the judgement covers both entries and the mark is legal there. R4’s shared-line paragraph needs to scope its all-`-` rendering to chosen/rebound matches so a search row follows R5 through both rendering and saving (`docs/design/specs/review-file/v1.md:406`, `docs/design/specs/review-file/v1.md:735`, `docs/design/specs/review-file/v1.md:1188`, `docs/design/specs/review-file/v1.md:1287`, `docs/design/specs/review-file/v1.md:2068`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — issue #211 (review-file: `unverified` rendering, pre-mark, `held_match`)

Inputs: patch.diff, brief.md, check-gates.json, gate-logs/. I read the patched tree at
`$PDCA_TARGET` (working copy) and BASE via `git show HEAD:` into this sandbox. Line
numbers below are in the patched `docs/design/specs/review-file/v1.md`.

## Evidence re-run (all mechanical claims hold)

- I re-ran the (P) grep: it finds 4 on BASE and 0 on PATCHED. This is the only red→green
  the brief promises, and it is real.
- (R) `check-table-ownership.py --diff BASE PATCHED`, run with `--own Status=unverified`
  and with `--own Status=pending`: each reports 3360 cells and 0 problems. Both freezes
  hold.
- (T) `check-decision-table.py`: 3360 cells, 0 uncovered, 0 with more than one outcome.
- (K) `check-pinned-cells.py --pins-from k-pins.md`: 9 pins, 0 failing on both BASE and
  PATCHED. This closes the carry-forward gap that said (K) was never shown.
- (8) `check-0005-anchors.py`: 14 fragments, 0 unresolved.
- C4-verify is `unverifiable` because the patch is docs only. That is expected and is not
  counted against the patch.

## Findings

- NEEDS-HUMAN [impl] — **The new R5 "no judgement move" rule checks the row's live
  state, but the reason it gives assumes the review was written while the row was in
  that state. The two can differ.**
  - Where: `v1.md:1318-1322` and `v1.md:1334-1336`. Under a row that `decide` finds
    `unverified` with a `chosen` or `rebound` match, a file that marks no `u` "makes no
    judgement move", and a `-` "ends no coverage".
  - The reason given at `:1320` is "R4 wrote `-` on every line of such a row but a
    pre-marked one".
  - That reason is false when the review was written while the row's match was still
    `search`. An `unverified` `search` row becomes `chosen` with **no new revision**:
    C179 says so at `v1.md:2053` ("the reapproval gives `3b5d7f` no new revision, so W1
    is still current"). Search rows get the normal rendering, so `review-file` wrote `u`
    on covered lines in such a review.
  - Concrete failing case:
    1. Take C194's variant without the copy of T. A closing balance is pending and
       deferred by `3b5d7f`'s evidence, and a prior judgement covers an evidence entry Z2.
    2. U1 and W1 are both written. W1 shows `u` on Z2's line, because the row is `search`
       and R5 *Keeping and replacing it* applies.
    3. U1 is saved with `m` on T and recorded, so `match_source` becomes `chosen`
       (C179).
    4. The user clears the `u` on Z2 in W1, to say Z2 is related after all, and saves W1
       with the row line `?`.
  - What happens: `decide` finds the row `unverified`/`chosen`, so it makes "no judgement
    move". Z2 stays judged unrelated, the command exits 0, and the user's explicit
    withdrawal is silently dropped.
  - What the base rule would do: it decides what `-` means from the review record
    (`v1.md:1308-1312`, "Where the review record's `held_match` is …"), and under that
    rule the cleared `u` would end Z2's coverage. In the same way, keeping `u` on one line
    and clearing it on another turns into "add" instead of replace.
  - Fix options: decide this from what the review wrote (the review record's
    `held_match` being `chosen`/`rebound`, or a record of the row's `match_source` at
    write time), or refuse the file (exit 5) when the row's `match_source` has changed
    since the review was written. Add a case covering it.

- NEEDS-HUMAN [human] — **C194 lets a `search`-matched `unverified` row record its own
  kept match as "unrelated".**
  - Where: `v1.md:1197-1199` and C194 at `v1.md:2068`. With T and an identical copy on one
    line (`held_match` `null`), `u` on that line is "accepted … T is recorded under
    `unrelated` with a count of 2, and `3b5d7f` stays `unverified`". The row is still
    matched to T until `resolve`.
  - The patch's own reasoning for `chosen`/`rebound` rows says the opposite. L4
    (`v1.md:927`) and question 33 (`v1.md:2409`: "Nor can the user judge unrelated what
    such a row keeps") forbid exactly this.
  - Once the copy is removed and the confirm of T is reapproved, the row holds T as its
    match while a judgement in force says T is unrelated to it. That weakens the
    settlement deferral, which exists because "a fee may be inside a trade booked by
    hand".
  - Why this is for the human: the brief's ratified resolution 3 ("a `search` row is
    decided by R1/R5 as on any row") asks for this, so the builder followed the brief.
    Changing it is an `iterate-plan`, not a rebuild. The human should confirm that this
    asymmetry is intended, or extend L4's second bullet to `search`.

- **(C) scope wording; informational, not a defect.** The prose changes reach beyond the
  brief's (C) list. The patch also:
  - adds a live check, L4 (`v1.md:927-936`);
  - edits R4 *Order of the checks* ("L1 to L4", `v1.md:720`);
  - extends E4's batch with `5e6f70` (`v1.md:1648`) and rewrites U1's paragraph;
  - edits the *Conformance* list of case ranges.

  These follow from what the brief requires: the stage-2 `u`-abort required by (S) and by
  carry-forward 1, and the `5e6f70` setup that cases require. I checked #210's E4 cases
  (C44–C48, C170–C186) and none changes outcome because of the added row. Sign-off should
  just confirm that build-notes lists these as changed sentences.

## Attempted, could not refute

- **Settlement-evidence pre-mark clause (`v1.md:1153-1156`).** I tried "evidence appears
  after U2 is written, then U2 is saved unchanged". It is moot. A `chosen`/`rebound`
  match on a settlement account is itself in the settlement screen, so the set is never
  empty and the row is never pre-marked. A row off a settlement account has no screen.
- **Re-proposal and resolve revision bumps (C188–C190).** The revision-keyed condition
  correctly refuses the pre-mark. The stale U2 exits 3.
- **G2's widening to `unverified` (`v1.md:1020-1027`).** It applies only to an `m`
  re-assertion. A stale U1/U2 after `x` or `resolve` hits exit 3 first.
- **L4's identification of the row's own write.** It uses the line's `entries` `identity`
  equal to the proposal ID (`v1.md:935`), which is consistent with C209's identity
  convention. Ordering is now in R4's stage-2 list, which resolves the iteration-1
  finding.
- **R3 member text left unchanged.** R3's `held_match` text (`v1.md:550`) still says a
  `chosen`/`rebound` line is one `review-file` "pre-marks". R4 covers this explicitly at
  `v1.md:1180-1184`, a deliberate workaround because the brief freezes R3. A decoder
  implementer has to read R4 to learn this, but it is not a contradiction.
- **Fresh-reapproval invariant.** I found no path where a reapproval after a re-proposal,
  or over settlement evidence, comes from a saved default rather than a typed `m`/`a`.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory) — issue #211, review-file `unverified` rendering and pre-mark

**Attacker-reachable inputs this diff touches:** two, both on paper only. The patch changes the design spec `docs/design/specs/review-file/v1.md` and no code. The inputs are (a) the review file as handed back (threat model, *Where untrusted input enters*, item 5): the spec adds a `#` comment line, a new pre-marked `m` and new legal or aborting `m`/`u` positions; (b) counterparty memo text echoed into rows, which affects the new E4 example rows. No OFX parsing, ledger write, model adapter, paperless or staging-store code is touched (gate `T2-threat-model`: "no security-relevant path touched"). The threat model says the review-file reader is "designed only". So every finding below concerns a spec rule a future implementation would follow, not code an attacker can reach today.

## What I checked (no finding)

- **Can a saved default book something or reapprove it?** No. At `v1.md:1139` the spec says `?` and never `a` on an `unverified` row line. The `m` pre-mark (`v1.md:1139-1172`) applies only if all of the following hold:
  - the row is at the same revision as the review record that holds its approval (`v1.md:1145`);
  - its claim is not orphaned;
  - its settlement evidence is empty (`v1.md:1153`);
  - and it is added to every existing exclusion, replacing none.

  Counterparty text cannot turn a re-proposal into a saved default: a changed memo or a changed gate result gives the row a new revision, so the row is left unmarked (C188). An edited entry orphans the claim, so the pre-marked `m` is refused with exit 5 (C210). None of the new rows reaches the write batch, and every new case asserts the ledger is byte-identical. This holds the threat model's Critical line ("an entry is written that the user did not approve") and the brief's invariant.
- **Can memo text forge or shift a row?** No. The new `#` comment (`v1.md:1172`, example at `v1.md:1701`) has free wording and the parser takes nothing from it. It is fixed text written by Autobook and echoes no memo. Row structure still comes from IDs (input 5). The E4 memos (`ZETA MARKT`, `Zeta Markt Imbiss`) are visibly synthetic, as are the IDs and amounts. No IBAN, document or correspondent name appears.
- **`u` and judgement moves:** the new aborts (`v1.md:1202`, L4 at `v1.md:927-936`) and the new "no judgement move" rule (`v1.md:1335`) only refuse an input or record nothing. Neither can create a booking, release a claim or remove an entry, so they cannot weaken undo or double-booking.
- **G2 widening** (`v1.md:1020`): it accepts a re-asserted `match` on an `unverified` row only when the row still holds the match the review held. The match is identified by `matched_entry` and `match_source`, not by file and line. The decide table cells it reaches all record a reapproval with the row staying `unverified`, and no ledger write. Gate (R) froze the outcomes of all 3,360 cells.
- **Money, privacy, boundary, licence:** none of these surfaces is touched. Amounts appear only as example text in the spec.

## Findings

- Low (spec-level, conservative direction) — `v1.md:934`: L4 counts a line as holding "the entry the row wrote" when one of its `entries` has an `identity` equal to the row's proposal ID. That ID is the entry's `autobook-id`. Under the rubric, *Idempotency* forbids treating "a value that does not match the proposal-ID pattern … as Autobook's". The opposite mistake is also possible: a hand-written entry where the user copied a proposal ID into `autobook-id`. L4 treats it as the row's own write. The only effect is that a `u` on that line is refused (exit 5). Nothing is written or released, so this fails safe and I raise it for awareness only. It is not a NEEDS-HUMAN item. Concrete input: a synthetic hand entry `2026-09-15 * "Gebuehr"` with `autobook-id: "<9a0b1c's proposal ID>"`, shown under `9a0b1c` and marked `u`. Expected result: exit 5 at stage 2. The implementing issue (#194) should check the proposal-ID pattern before L4 compares.

No Critical, High or Medium finding. The patch's own cases test the attacker-reachable paths, not only the friendly path:
- re-proposal after a memo change (C188–C190);
- an orphaned claim under a pre-marked `m` (C210);
- `m` moved to a non-held line (C198);
- `a` on the row line (C211);
- cleared or removed pre-marks (C199, C212);
- every `u`-abort position (C191, C195, C196).

The ledger is byte-identical in each.

There are no tests to run: the patch is documentation only, and C4-verify is UNVERIFIABLE by design, as the brief states. This is not a finding.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Confirm prior art for `docs/design/specs/review-file/v1.md` before settling the design. The path-scoped history contains only the supplied synthetic base commit, and the bundle has no merged-history or closed/rejected-work search record (`brief.md:154`, `docs/design/specs/review-file/v1.md:2391`).
- [ ] C4 Verification (red→green) — Obtain the required nine-pin (K) results for the folded base and patched spec. The bundle contains neither the check’s definitions nor its output. The deferral scan went 4→0, all 3,360 table outcomes matched, and the frozen pytest oracle reports that the patch ships no test (`brief.md:71`, `gate-logs/C4-verify.log:10`, `gate-logs/C4-ci.log:136`).
- [ ] C5 Causal adequacy — Make the shared-line rule explicit in R2 and align the R3 record contract with it. R3 still prescribes the held form for a shared chosen/rebound match, which decodes an unchanged save as a match, while R4 and C191 require null and a no-op. A decoder following R3 reaches G2’s refusal on that same file (`docs/design/specs/review-file/v1.md:404`, `docs/design/specs/review-file/v1.md:550`, `docs/design/specs/review-file/v1.md:748`, `docs/design/specs/review-file/v1.md:1019`, `docs/design/specs/review-file/v1.md:1188`, `docs/design/specs/review-file/v1.md:2065`).
- [ ] T5 Judgment — Extend C194 through a second render and unchanged save after its valid `u`. Without that case, the all-`-` instruction for a shared line can suppress the mark that R5 would render for the stored search-row judgement, and the next save can end that coverage (`docs/design/specs/review-file/v1.md:1188`, `docs/design/specs/review-file/v1.md:1287`, `docs/design/specs/review-file/v1.md:1307`, `docs/design/specs/review-file/v1.md:2068`).
- [ ] Validation — fitness-to-purpose — Decide whether an unchanged save may repeat a same-revision match approval on an `unverified` row, and whether the `u` refusals give users the right controls while recovery is outstanding. These choices determine when users must act explicitly and what they can clear before `resolve` (`docs/design/specs/review-file/v1.md:1202`, `docs/design/specs/review-file/v1.md:2391`, `docs/design/proposals/draft/0005-beancount-ledger.md:3093`, `docs/design/proposals/draft/0005-beancount-ledger.md:3229`).
- [ ] **The new R5 "no judgement move" rule checks the row's live state, but the reason it gives assumes the review was written while the row was in that state. The two can differ.**
- [ ] **C194 lets a `search`-matched `unverified` row record its own kept match as "unrelated".**
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/specs/review-file/v1.md)
- [ ] **The prerequisite is not met, and the target cannot ground the brief.** `dependency-state.json` lists `"210": {"declared": "Depends on", "exists": true, "state": "PLANNED"}`. #210 has been planned but not accepted. The brief, however, is written against "#210's accepted tree" (brief:56, :124-125, :126), and every rule it names is assumed to exist there. `$PDCA_TARGET` does not contain that structure:
- [ ] **The tracker record is missing.** There is no `notes.json` or `sources/` in the bundle, so the problem statement cannot be checked against the #211/#205 thread. The brief's main authority is "proposed by the splitter, *to ratify* by the human before `--accept`" (brief:26-27). Even so, the resolutions are labelled "binding for Do", and resolution 2 leaves its outcome open: "If the human prefers that the move is mandatory, the cases must expect it instead, and the human edits this bullet" (brief:39-41). Until the human ratifies them, the expected results for C191/C192 are undefined, so this part of (S) cannot be falsified. Ratify all six resolutions, especially 2, before Do starts.
- [ ] **The only red→green check depends on a definition outside the bundle.** The success criterion relies on "The (P) grep of #210, extended with `#211` and `i211`" (brief:94), but #210's grep is not stated anywhere in this brief. On the actual target, `#211`/`i211` already has 0 hits in `v1.md`, so the red half (brief:112-113) only exists on a tree that is not present. The other red claim, that "`5e6f70`'s reapproval has no specified rendering … has no decoding" (brief:114-116), is not mechanical. Also, the brief's own "Left to judgement" line (brief:118-119) covers the core deliverable (the pre-mark condition, all six resolutions and the `u`-aborts). So apart from the freeze checks (T)/(K)/(R), the goal is checked by judgement only. Write the literal (P) command into this brief.
- [ ] **The (R) freeze rests on an unproven claim.** The brief asserts that "The owned sets are disjoint, so together they freeze every cell's *Outcome*" (brief:65-66). For that to hold, `--own Status=unverified` and `--own Status=pending` together must cover every row. Rows whose status is something else (`approved`, `applied`, `rejected`, …) would sit outside both sets. Whether those rows are frozen depends on `results/issue_199/check-table-ownership.py` semantics, which are neither in the target nor in this bundle. The dry-run evidence ("448 changed cells" in the `pending` run) only shows that the `pending` freeze fires. It does not show coverage of the other statuses. State the script's `--own` semantics, or add a run that proves full coverage.
- [ ] **The pre-mark condition is presented as complete, but 0005 has more never-pre-mark rules.** (S) lists three clauses (brief:71-75) and cites only §10.3/§18.1/§7/§10.4. 0005 has several other "never pre-marked" rules that can apply to the same row:
- [ ] **One cited support does not support the change.** The brief cites §12 `:2637` (brief:25, :158) for its invariant. That line says "Rows that passed the gates are pre-marked `a`; everything else is `?`". It says nothing about pre-marking an `m` on a candidate line. Pre-marking `m` on an `unverified` row is therefore new behaviour, not supported by that citation; within 0005, only §18.1's negative rule at `:3229-3230` touches it. Either cite where 0005 permits an `m` pre-mark, or list the pre-mark itself (not just its conditions) as a judgement item that needs the human's sign-off.
- [ ] **"One logical fix" holds about seven changes, and two of them reach into #210's text.** The in-scope list (brief:129-137) covers R4, G2, R5, R2, E4 with its variants, two case ranges, and three Open-question items. Two items go beyond rendering:
- [ ] size backstop — this slice is behaving oversized: 2 round(s) already spent (threshold 2). Recommend answering `iterate-plan` at sign-off and authoring the split in the re-plan (`pdca split`), rather than `iterate-do`: a slice that is too big yields implementation-shaped findings every round, and splitting authors briefs, which is Plan's beat.
- [ ] T5 Judgment — Confirm merged and closed or rejected work by the affected path — local Git returned only the disposable base snapshot, so the bundle cannot establish whether a prior decision on this file was superseded (`docs/design/specs/review-file/v1.md:1071`, `brief.md:187`).
- [ ] C194 (v1.md:2033), with v1.md:1176-1177, accepts `u` on the line holding `3b5d7f`'s **own kept `search` match** T and its identical copy. It records T (count 2) as "unrelated" to a row that keeps T as its match until `resolve`.
- [ ] C1 Spec — Confirm prior art by affected path in merged and closed or rejected work. The supplied Git history contains only the synthetic base, so overlap with earlier work on the review-file spec remains unverified (`docs/design/specs/review-file/v1.md:1132`).
- [ ] **The multi-currency exclusion contradicts the spec's own reading of §7 (question 12).**
- [ ] **The `u`-abort protects a `chosen`/`rebound` match but not a `search` match, though the stated reason covers both.**
- [ ] **Prose changed outside the brief's (C) list.**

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
- Iteration delta (if iterating): Replan against PR #216 (0005: the ledger leads, closes #214). #216 removes orphaned claims, rebinding (match_source = rebound) and released_entry; a matched entry the user edits sends its row back to pending, so it is never unverified. Revise the brief: (1) drop 'its claim is not orphaned' from the pre-mark condition and the orphaned-claim exclusion from R4's list; (2) replace chosen/rebound with chosen everywhere (held_match, resolution 3's R2 shared-line scope, the u-abort on the shared line); (3) re-take every 0005 line citation (1640-1676, 2637, 3093-3098, 3229-3230, 3492, 3062-3067, 1215, 1252-1253, 3144-3145, 3172) against the 0005 that carries #216 — the text is unchanged but has moved about 380-420 lines; (4) add Depends on #216 and #215 (spec drops orphan/rebind), or fold #215's v1.md cleanup into scope. Resolutions 1, 2, 4, 5 and 6 stand: #216 does not change unverified, resolve, settlement evidence or fresh reapproval.
- By / date: Eduard R. / 2026-12-14

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 7 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
