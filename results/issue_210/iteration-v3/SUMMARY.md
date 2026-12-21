# Result — issue 210 / review-file-unverified-decide-and-g1

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: decide every `unverified` cell (every decision on one is staging-only, never
  part of the write batch; 0005 §10.3). Also specify G1, the group-aware rejection, as
  the step-4 file-level rule; write R6's `unverified` paragraph; and add E4 with **one**
  review, U1.
- Success criterion: In the patched tree (BASE plus this patch):
  - **Precondition, checked before any edit.**
    - BASE is `$PDCA_VERIFY_BASE` where the driver sets it, otherwise `stack-base-tip`
      (`956a92c`, `pdca-integrate: issue_204`). There is no fallback to `HEAD` or `main`.
    - `python3 -I results/issue_199/check-table-ownership.py --interim BASE --own Status=unverified`
      must report only the 112 `Status=unverified, Match=repaired` cells. Those are not a
      stop (the human's ruling at #205's v3 sign-off,
      `results/issue_205/iteration-v3/SUMMARY.md:331`, carried at
      `results/issue_205/iteration-v4/brief.md:256`).
    - Any other problem stops Do, which writes it in `build-notes.md` and produces no
      patch.
  - **(T)** `python3 -I results/issue_199/check-decision-table.py <target>/docs/design/specs/review-file/v1.md`
    exits 0.
  - **(R)** `python3 -I results/issue_199/check-table-ownership.py --diff BASE <target>/docs/design/specs/review-file/v1.md --own Status=unverified`
    exits 0, and `grep -c interim` on the table rows prints 0.
  - **(K)** From the harness root,
    `python3 -I results/issue_203/check-pinned-cells.py --pins-from results/issue_205/brief.md <target>/docs/design/specs/review-file/v1.md`
    exits 0. These are the nine pins of #205's brief, unchanged, and all nine are this
    child's.
  - **(S3) Settled cells and rules**, each with a case on an input that decodes without
    #211. They follow #205's (S3) minus its pre-mark items:
    - **K4:**
      - a reapproval with `Same = yes` on a row that is not orphaned (it stays
        `unverified`);
      - orphaned under `Offer = other` with `confirm`/`match` → exit 5;
      - `reject` → G1;
      - `skip` → `no-op`;
      - `keep`/`omitted` → `no-op`, with the match kept (§10.3). This row cites §10.3
        only;
      - a create with `m` → exit 5. This is the human's ruling at #205's v3 sign-off
        ("`m` on an `unverified` create stays exit 5; the 'record and wait' reading is
        rejected", `results/issue_205/iteration-v3/SUMMARY.md:331`), not a reading Do
        derives from 0005's text, which says the `m` "waits" (`0005:3097-3098`). R4 states
        the ruling as the §18.1-over-§10.3 reading, and the Open question (v4's question 34)
        records the rejected "record and wait" alternative for 0005's author. It does not
        leave the cell open. The exit 5 records nothing, so it does not break the invariant
        below: no decision on the row is recorded, and none reaches the write batch;
      - `match`/`confirm` with `Same = no` on a row holding a match → exit 5;
      - the orphan rebind mirrors #204's repair, but the row stays `unverified`.
    - **(e), `Edited = yes`:** `reject` records; everything else is exit 5, including an
      expense-to-expense edit with `s`. The *Edited* column definition is widened for
      `unverified` rows, as ratified at v3.
    - **G1:**
      - The rejection reaches every unresolved row that `resolve` decides with it, an
        omitted one included. The S2 group is stated in §10.3's own words
        (`0005:1654-1656`). This child adds **no** S2 case (see #211, finding 6).
      - G1 is the step-4 override that (O) exempts, and both the precedence sentence and
        G1 say so.
      - A `create`/`confirm`/`match` on a group member in the same file → exit 5. G1
        never lifts an `exit 5`.
      - Cases:
        - F1: exit 0, every member `rejected` with a new revision and its claim
          released;
        - F2: exit 3.
        - The ledger stays byte-identical in both.
    - **E4, U1 only:**
      - The reachable setup is the failed checks of `resolve --keep-current`: "If they
        fail, every row of the batch becomes `unverified`" (`0005:2226-2229`; the command
        is introduced at `:2213`). This is v5 decision 2 of #205's tracker body
        (`results/issue_205/notes.json`).
      - U1 is given as written: every row line `?` and every candidate line `-` (no
        judgement is recorded, so R5 writes no `u`). That no row of U1 is pre-marked
        follows from #211's rule (a row `resolve` has just left `unverified` is not
        pre-marked); #210 states it as the shown fixture, not as a rule, and records no
        `held_match` claim for U1's rows.
      - The block shows row lines and the candidate lines this child's cases mark. A
        sentence says that what else a review shows under an `unverified` row is
        #211's.
      - The C141 analogue: one member `reject`, another `keep` with `Edited = yes` →
        exit 5, with no staging change.
  - **(A) Amendments:**
    - A6's pointer: on an `unverified` row, R4 decides;
    - C13 is rewritten as a real case;
    - the interim Open question is removed;
    - the carried-over clause "and an `applied` row is never booked again" is dropped
      (found on BASE by its text).
    - `build-notes.md` lists each amendment.
  - **(P)**
    `grep -ciE '#199|i199|#204|i204|#205|i205|next revision|later revision|interim' docs/design/specs/review-file/v1.md`
    prints `0`.
    - References to **#211** may appear in only three places:
      - R4's pre-mark deferral sentence (BASE `:999`, "whether it pre-marks an
        `unverified` row …"), re-pointed;
      - C13's parenthetical "what else it shows …";
      - E4's note on the block.
    - Plus its link definition.
    - `build-notes.md` lists each with its line.
    - The deferrals to #205 on BASE (`956a92c`, 2135 lines; re-checked 2026-12-14 with
      `git -C ../autobook show 956a92c:docs/design/specs/review-file/v1.md`) are `:42` (R6 intro),
      `:794` (*Table format* interim note), the four interim rows `:844-847`, `:999`
      (pre-mark; re-pointed), `:1177` (R6), `:1242` (*Conformance* case ranges), C13
      `:1601` (re-pointed parenthetical), the interim Open question `:2096-2101` and the
      `[i205]` definition `:2134`. Do finds them by text. If BASE has any other deferral
      to #205, Do stops and reports it.
  - **(O)** No sentence this patch adds states an outcome the table covers. Every
    unamended #198, #203 or #204 rule is cited by rule ID, never by issue number. The only
    override is the step-4 file-level rule G1.
  - **(C) Unchanged:**
    - R1, R2, R3, R5, R6-FX/no-create, *Conventions*, G2, G3, every BASE case except C13,
      and every table row outside (R).
    - The R4 prose changes only in the G1 statement, the precedence sentence naming G1,
      the *Edited* definition, the *Table format* interim note and the re-pointed `:999`
      deferral.
    - `docs/design/specs/README.md` is byte-identical to BASE. Its row for this spec
      (`| Review file | v1 | draft | … |`, BASE `:20`) has no text this child changes.
    - `build-notes.md` lists each changed sentence with its BASE line.
  - **(6)** `nox -s gate` passes, including `nox -s docs`.
  - **(7)** Every fixture is visibly synthetic.
  - **(8)** `python3 -I results/issue_198/check-0005-anchors.py <target>/docs/design/specs/review-file/v1.md <target>/docs/design/proposals/draft/0005-beancount-ledger.md`
    exits 0.
  - **(5)** R6-`unverified` is at most one introductory paragraph that points to the rows.
- Repo + branch target: Ralphovi/autobook @ main (built on `stack-base-tip` 956a92c,
  which folds #203's and #204's accepted patches). `956a92c` resolves in `../autobook` on
  `pdca-integration/main-r746277a58d04`. `main` itself does not have R4 yet, so Do never
  builds on `main`. The PR targets `main` and is stacked the way #209 is: it carries
  #207's and #209's commits under this child's own, and its body says they merge first
  (#207, then #209, then this one). It never merges ahead of them.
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

Settle the review-file decisions for `unverified` rows, define group rejection G1, and give implementers the staging-only R6 contract and synthetic E4/U1 cases.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines the staging-only invariant, the stacked base, and the boundary with #211, giving the renderer and parser a specific decision contract to implement (`brief.md:9`, `brief.md:140`, `brief.md:143`, `brief.md:166`). |
| C2 Reproduction (red pre-fix) | PASS | Stashing the patch reproduced four interim table rows covering 448 cells and 16 lines matching the prohibited-reference scan on the supplied 956a92c snapshot (`brief.md:127`, `docs/design/specs/review-file/v1.md:842`). |
| C3 Change | PASS | The diff is confined to the draft review-file spec. All 58 table rows without `unverified` in Status and the spec index match the base, preserving decisions outside the assigned scope (`brief.md:113`, `docs/design/specs/review-file/v1.md:807`, `docs/design/specs/README.md:20`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Confirm the nine authoritative pins and the brief's harness checks — independent replay established 448→0 interim cells and local docs passed, but the checker scripts and pin input were absent and the frozen logs do not show those checks (`brief.md:27`, `brief.md:124`, `gate-logs/C4-ci.log:112`). |
| C5 Causal adequacy | NEEDS-HUMAN | Decide whether C172 may assume that amount edits split a recovery group — §10.4 leaves the footprint of an edited hard hold open, and that choice determines whether `x` rejects one row or both (`docs/design/specs/review-file/v1.md:1838`, `docs/design/proposals/draft/0005-beancount-ledger.md:2248`). |
| T1 Structure | PASS | The table and one-paragraph R6 pointer provide a single place to resolve row decisions, with G1 explicitly taking precedence for group rejection (`docs/design/specs/review-file/v1.md:715`, `docs/design/specs/review-file/v1.md:927`, `docs/design/specs/review-file/v1.md:1205`). |
| T2 Shape | PASS | The docs lint, link and ADR checks passed locally, and the frozen threat-model scan reports that the docs-only diff touches no security-relevant path (`docs/design/specs/review-file/v1.md:1459`, `gate-logs/C4-ci.log:112`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | This draft specifies future CLI behavior and changes no executable code, test module or dependency. The test-environment gate found nothing to collect for the diff (`docs/design/specs/review-file/v1.md:1205`, `gate-logs/C4-testenv-collect.log:10`). |
| T4 Contribution | N/A | The contribution gate found the PR description absent by design. The publish gate runs the substantive audit once the contribution artifacts are drafted (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Add a parser case that supplies a `search` review-record entry as fixture data and proves `a` reapproves the unchanged match, then refuses after it is orphaned — C180 can already exit 5 as an attempted create, leaving the `confirm` path untested (`docs/design/specs/review-file/v1.md:734`, `docs/design/specs/review-file/v1.md:848`, `docs/design/specs/review-file/v1.md:1846`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm the staging-only contract is sufficient for #32 and #194, and review prior art by affected path — the supplied snapshot exposes only the synthetic base commit, and the bundle has no merged-history or closed/rejected-work search evidence (`brief.md:5`, `docs/design/specs/review-file/v1.md:1205`). |

**Verification evidence.** I restored the patch after replay and verified that it reversed cleanly against the target. An independent table expansion found 448 dedicated keys, exactly one patched outcome per key, and 112 `Match=repaired` keys covered by the unchanged shared unreachable row. The patched prohibited-reference scan returned zero and found the three #211 mentions plus their link definition. This replay covered the structure and ownership precondition by inspection of the supplied base. The exact T, R, K and proposal-anchor checker outputs remain unavailable (`docs/design/specs/review-file/v1.md:842`, `docs/design/specs/review-file/v1.md:871`, `docs/design/specs/review-file/v1.md:1027`, `docs/design/specs/review-file/v1.md:1489`, `docs/design/specs/review-file/v1.md:1679`, `docs/design/specs/review-file/v1.md:2240`).

**Gate evidence.** Local `nox -s docs` and `typos` passed. The full local `nox -s gate` could not install dependencies because `pypi.org` did not resolve in the sandbox. The frozen CI log records all eight sessions passing, including 2,141 passing tests. The frozen pytest verification gate records that this docs-only patch ships no test (`gate-logs/C4-ci.log:94`, `gate-logs/C4-ci.log:126`, `gate-logs/C4-verify.log:10`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — issue_210 (review-file: `unverified` cells, G1, E4)

Target: `$PDCA_TARGET` (working tree = BASE `956a92c` + patch; `git diff HEAD` equals `patch.diff`).
Docs-only patch; C4-verify is UNVERIFIABLE by design.

## Refutation attempts that landed

- NEEDS-HUMAN [impl] — **G1's group is undefined for a one-way hold, and C172 avoids exactly that case.** G1 (`docs/design/specs/review-file/v1.md:927-931`) takes along "rows that hold each other". E4 (`v1.md:1475`) defines the pair only as symmetric. A hard hold (0005 `:1390-1393`) is directional: it queues every create whose screen the held entry enters. **Failing case:** after U1, the user edits only `2d4f6a`'s written entry to −64,50 EUR. `0b1c2d`'s entry (−64,30 EUR, 2026-09-01) is still inside `2d4f6a`'s exact screen (−64,30 EUR, 2026-09-02, ±5 days), so `2d4f6a` is still held, but `0b1c2d` no longer is. The spec gives no outcome for U1 with `x` on `0b1c2d`, or with `x` on `2d4f6a`, under G1. The same gap exists for a transitive chain (A holds B, B holds C) and for two `unverified` rows from different batches. `resolve BATCH` (0005 `:2234-2236`) only ever decides rows of one batch together. C172 (`v1.md:1838`) edits **both** amounts, so neither row is held, and never hits these cases. One implementation could reject both rows and another could reject one, and both would pass every case. Fix: state the relation (either direction or mutual? transitive closure? same batch?) and add the one-sided C172 variant, or record it as an Open question if 0005 §10.4 does not settle it.
- NEEDS-HUMAN [human] — **No staging state records the "claim the rebind kept", but three cells depend on it.** The `unverified` rebind (`v1.md:856`, C181 `v1.md:1847`) keeps the claim on X' alongside the claim on Y. Reject (`v1.md:847`) releases "on a `rebound` row the claim its rebind kept as well", and the reapproval (`v1.md:850`) leaves "a claim a rebind kept and the pause" untouched. The only place that former entry is stored is `human_correction`. An ordinary rebind stores it there too, but **releases** that claim (`v1.md:828`). The claim comes back only on withdrawal (`v1.md:811`; 0005 `:1407-1416` looks claims up through `matched_entry` and proposal ID only). **Failing case:** `c9e2d5` after C135 then C162 (rebound to R, `human_correction` = Q, applied) is then made `unverified` by a failing `resolve --keep-current`. That row has the same Match, `match_source` and `human_correction` as `1c3e5a` after C181, yet it keeps no claim on Q. To implement `:856` as written, `decide` would have to treat `human_correction` on an `unverified` `rebound` row as a live claim. For `c9e2d5` that would bring back the orphaned claim on Q, and the pause of `Aktiva:Bank:Waehrungskonto` with it, which 0005 never imposes. Telling the two rows apart needs a recorded fact: a staging field, or a rule in the recovery specification. That is a design or scope decision, not a wording fix.
- NEEDS-HUMAN [human] — **Numbering collides with #211's reserved slots.** The new Open question is numbered 33 (`v1.md:2164`, cited at `v1.md:853`), but the brief lists "question 33" among #211's out-of-scope items and calls this question "v4's question 34". The *Conformance* intro also now says "the numbers C187 to C199 are not used" (`v1.md:1274`), while the brief assigns "C187 onwards" to #211. That gives #211 two normative sentences to reverse, and a cross-reference (`:853`) that breaks if #211 inserts its own question 33. The brief contradicts itself here ("the next free Open question" against "question 33" being #211's). A human should choose the numbering with #211 before this is accepted.

## Evidence I could not re-run

- NEEDS-HUMAN [human] — **Toolchain unavailable, verdict provisional (not a refutation).** The harness checkers named in the brief are missing from this sandbox: `results/issue_199/check-decision-table.py` (T), `check-table-ownership.py --diff` (R), `results/issue_203/check-pinned-cells.py` with #205's pins (K), and `results/issue_198/check-0005-anchors.py` (8). So I cannot confirm the nine pinned outcomes (`v1.md:842-860`). What I did instead:
  - An independent partition check of the `Status=unverified` block (`v1.md:842-860`) over Match{none,search,chosen,rebound} × Orphaned × Offer × Decision{keep,omitted,create,confirm,match,skip,reject} × Same × Edited. That is 448 cells, matching the brief's "448 problems" on BASE, and each falls in **exactly one** row: no gap and no overlap.
  - The (P) grep on `v1.md` prints `0`, and `grep -c interim` prints `0`.
  - `#211` appears only at `v1.md:1027`, `:1489`, `:1679` and its link definition `:2240`.
  - The diff touches only `v1.md`. No table row outside the `unverified` block changed.
  - The `[s182]` anchor matches 0005's heading `#### 18.2 S2: the units side`.
  - `gate-logs/C4-ci.log` shows `nox -s gate` (docs included) green.

## Attempted and could not refute

- The iteration-2 finding on C13's `m` sub-case is fixed. F6 now shows `d3f1a8.m8a1d6c3f5e20` (R) under the row (`v1.md:1679`), and `d3f1a8` is on the multi-currency `Aktiva:Bank:Waehrungskonto`, so its offer is `full`. Stage 1 therefore accepts the `m`, and the exit 5 can only come from the table cell at `v1.md:853`, which is the right reason.
- The C182 replay with a second copy of Y (`v1.md:1848`) now forces G2 to run: Same=`yes`, Orphaned=`no`, cell `v1.md:850`, exit 5 from G2. A replay path that skips G2 would fail this case.
- The C47 peer that the review does not list (`v1.md:1713`), and G1's live re-evaluation under the writer lock (`v1.md:932-934`, C172), are both covered.
- G1 never lifting an `exit 5` (C171, `v1.md:1837`), the contradiction with `a` (C170), and the revision bump that makes a stale V exit 3 (C48, `v1.md:1714`) all match 0005 §10.3 (`0005:1648-1660`).
- The E4 setup matches `0005:2226-2229`: an unbalanced hand-written entry is a load error the first load did not report, and when the batch assertions fail, every row becomes `unverified`.
- The invariant holds: every `unverified` cell's outcome is `record` (staging-only), `no-op`, `exit 5` or `unreachable`, and none adds the row to the write batch.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Advisory security review — issue_210 (review-file: `unverified` cells, G1, E4)

**Attacker-reachable inputs touched: none.** The patch changes only `docs/design/specs/review-file/v1.md`, a design spec. It changes no code, test, fixture or config. `pipeline/review_file` is still a stub (`.oss-scanner/threat_model.md:401`), so no changed line runs on an input path. Because the spec sets future behaviour for the review file as handed back (threat model *Where untrusted input enters*, item 5, `.oss-scanner/threat_model.md:503-505`), I also checked the new rules against the threat model's *What must hold* properties. I found nothing.

What I checked:

- **No booking without approval / staging-only.** Every new `unverified` cell and G1 either records to staging only ("nothing written to the ledger", reapproval keeps the row `unverified` until `resolve`) or exits 5 with nothing recorded. No cell puts an `unverified` row in the write batch. The create+`m` cell (Open question 33) exits 5 and records nothing, so no waiting `m` can later turn into a write.
- **G1 reaching rows the user did not mark.** G1 extends a user's `x` to rows that are unresolved, omitted or not listed in the review. It works out the group under the writer lock, from the loaded ledger (C172). This only turns a `no-op` into `rejected`, which is staging-only. It releases claims and leaves the entries as the user's. It never lifts an exit 5 (C171), and a contradicting `a`/`m` on a group member exits 5 (C170). It writes nothing to the ledger and never creates a booking. Ledger edits that change who is in the group come from a trusted source (item 4; the ledger is trusted once the load guards pass), and the worst result is a rejection the user is told about (C47 reports it), not a booking.
- **Review-file structure from memo text (item 5).** The patch adds no parsing rule. Rows are still keyed by ID, and the E4 block uses the existing ID / candidate-line grammar. Memo text has no new way to forge or move a row.
- **Double-booking / claims.** The rebind (C181/C182) keeps the orphaned claim alongside the new one, and G2 re-checks it on replay, including the duplicated-Y case that exits 5. Claims are not released early except by an explicit or G1 rejection.
- **Privacy / fixtures (rubric *Privacy*, brief (7)).** E4 and the new cases use clearly synthetic data: hex IDs, `MUSTERMARKT`, `ZETA MARKT`, `KAUF MUSTER ETF`, German account names in the house style, and round amounts. There is no IBAN, real memo, document or correspondent name, and no credential.
- **Money.** The fixture amounts are display strings in the review-file format. No float or rules-file amount is added.
- **Gates.** `check-gates.json` shows the `nox -s gate` row passing (`gate-logs/C4-ci.log`). C4-verify is unverifiable because the patch is docs only, so there is no test to judge for friendly-path-only coverage.

No findings.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C4 Verification (red→green) — Confirm the nine authoritative pins and the brief's harness checks — independent replay established 448→0 interim cells and local docs passed, but the checker scripts and pin input were absent and the frozen logs do not show those checks (`brief.md:27`, `brief.md:124`, `gate-logs/C4-ci.log:112`).
- [ ] C5 Causal adequacy — Decide whether C172 may assume that amount edits split a recovery group — §10.4 leaves the footprint of an edited hard hold open, and that choice determines whether `x` rejects one row or both (`docs/design/specs/review-file/v1.md:1838`, `docs/design/proposals/draft/0005-beancount-ledger.md:2248`).
- [ ] T5 Judgment — Add a parser case that supplies a `search` review-record entry as fixture data and proves `a` reapproves the unchanged match, then refuses after it is orphaned — C180 can already exit 5 as an attempted create, leaving the `confirm` path untested (`docs/design/specs/review-file/v1.md:734`, `docs/design/specs/review-file/v1.md:848`, `docs/design/specs/review-file/v1.md:1846`).
- [ ] Validation — fitness-to-purpose — Confirm the staging-only contract is sufficient for #32 and #194, and review prior art by affected path — the supplied snapshot exposes only the synthetic base commit, and the bundle has no merged-history or closed/rejected-work search evidence (`brief.md:5`, `docs/design/specs/review-file/v1.md:1205`).
- [ ] **G1's group is undefined for a one-way hold, and C172 avoids exactly that case.** G1 (`docs/design/specs/review-file/v1.md:927-931`) takes along "rows that hold each other". E4 (`v1.md:1475`) defines the pair only as symmetric. A hard hold (0005 `:1390-1393`) is directional: it queues every create whose screen the held entry enters. **Failing case:** after U1, the user edits only `2d4f6a`'s written entry to −64,50 EUR. `0b1c2d`'s entry (−64,30 EUR, 2026-09-01) is still inside `2d4f6a`'s exact screen (−64,30 EUR, 2026-09-02, ±5 days), so `2d4f6a` is still held, but `0b1c2d` no longer is. The spec gives no outcome for U1 with `x` on `0b1c2d`, or with `x` on `2d4f6a`, under G1. The same gap exists for a transitive chain (A holds B, B holds C) and for two `unverified` rows from different batches. `resolve BATCH` (0005 `:2234-2236`) only ever decides rows of one batch together. C172 (`v1.md:1838`) edits **both** amounts, so neither row is held, and never hits these cases. One implementation could reject both rows and another could reject one, and both would pass every case. Fix: state the relation (either direction or mutual? transitive closure? same batch?) and add the one-sided C172 variant, or record it as an Open question if 0005 §10.4 does not settle it.
- [ ] **No staging state records the "claim the rebind kept", but three cells depend on it.** The `unverified` rebind (`v1.md:856`, C181 `v1.md:1847`) keeps the claim on X' alongside the claim on Y. Reject (`v1.md:847`) releases "on a `rebound` row the claim its rebind kept as well", and the reapproval (`v1.md:850`) leaves "a claim a rebind kept and the pause" untouched. The only place that former entry is stored is `human_correction`. An ordinary rebind stores it there too, but **releases** that claim (`v1.md:828`). The claim comes back only on withdrawal (`v1.md:811`; 0005 `:1407-1416` looks claims up through `matched_entry` and proposal ID only). **Failing case:** `c9e2d5` after C135 then C162 (rebound to R, `human_correction` = Q, applied) is then made `unverified` by a failing `resolve --keep-current`. That row has the same Match, `match_source` and `human_correction` as `1c3e5a` after C181, yet it keeps no claim on Q. To implement `:856` as written, `decide` would have to treat `human_correction` on an `unverified` `rebound` row as a live claim. For `c9e2d5` that would bring back the orphaned claim on Q, and the pause of `Aktiva:Bank:Waehrungskonto` with it, which 0005 never imposes. Telling the two rows apart needs a recorded fact: a staging field, or a rule in the recovery specification. That is a design or scope decision, not a wording fix.
- [ ] **Numbering collides with #211's reserved slots.** The new Open question is numbered 33 (`v1.md:2164`, cited at `v1.md:853`), but the brief lists "question 33" among #211's out-of-scope items and calls this question "v4's question 34". The *Conformance* intro also now says "the numbers C187 to C199 are not used" (`v1.md:1274`), while the brief assigns "C187 onwards" to #211. That gives #211 two normative sentences to reverse, and a cross-reference (`:853`) that breaks if #211 inserts its own question 33. The brief contradicts itself here ("the next free Open question" against "question 33" being #211's). A human should choose the numbering with #211 before this is accepted.
- [ ] **Toolchain unavailable, verdict provisional (not a refutation).** The harness checkers named in the brief are missing from this sandbox: `results/issue_199/check-decision-table.py` (T), `check-table-ownership.py --diff` (R), `results/issue_203/check-pinned-cells.py` with #205's pins (K), and `results/issue_198/check-0005-anchors.py` (8). So I cannot confirm the nine pinned outcomes (`v1.md:842-860`). What I did instead:
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/specs/review-file/v1.md)
- [ ] **There is no tracker record to check the brief against.** The bundle has only `brief.md` and `dependency-state.json`. `notes.json` and `sources/` are not there. So the problem statement ("R4's `unverified` cells are interim; R6/E4/G1 are deferred to #205") and the rulings it relies on ("v3 ruling", "ratified at v3", "v4's question 34", "v5 decision 2", "#211, finding 6") cannot be traced to any thread comment. All of these rulings are presented as settled, and the brief treats several of them as binding (for example the 112 `Match=repaired` cells being "not a stop"). A human should confirm that they come from #205/#210, or the planner should attach the thread.
- [ ] **The target source given for grounding is not the BASE the brief is written against.** `$PDCA_TARGET/docs/design/specs/review-file/v1.md` is 1333 lines long (the last link definition, `[i199]`, is at `:1333`). It still defers R4 completely: `:41-42` "This revision does not yet specify R4 … Both come with the next revision ([#199][i199])", `:639` "Specified in the next revision (#199)." It has **no** `#205`/`i205`/`interim` text at all. Every BASE line the brief cites (`:42`, `:775`, `:794`, `:844-847`, `:999`, `:1177`, `:1242`, `:1601`, `:2096-2101`, `:2134`) is therefore unverifiable from the source supplied. Two of them, `:2096-2101` and `:2134`, lie past the end of this file. The brief does say "Do finds them by text" and pins BASE to `956a92c`, which limits the damage. But the plan's line map was never checked against a tree a reviewer can see, so a human should confirm that `956a92c` resolves in the checkout Do will get.
- [ ] **The repo and branch target is inconsistent with the base.** The brief gives `Ralphovi/autobook @ main`, but the work is "built on `stack-base-tip` 956a92c, which folds #203's and #204's accepted patches", and the ordering note says "their PRs #207/#209 are open". `main` (the supplied target, above) does not contain R4 at all. A PR opened against `main` from this base will carry #203's and #204's unmerged diffs, or will not apply. `dependency-state.json` says 203 and 204 are `COMPLETE` as bundles, but that is not the same as merged to `main`. The brief should say whether the deliverable stacks on the #209 branch or waits for #207/#209 to merge.
- [ ] **The K4 "create with `m` → exit 5" ruling is attributed to §18.1, but §18.1's own text says the opposite.** 0005 §18.1 at `0005-beancount-ledger.md:3097-3098` reads: "an `m` on an `unverified` create **waits** until its write is verifiably gone". That is the "record and wait" reading. §10.3 at `:1648-1651` says any decision (`a`, `m`, `x`) on an `unverified` row "is staging-only … recorded before batch selection". Neither passage says "refuse with exit 5". The brief makes exit 5 normative and pushes the reading the text actually supports into an Open question ("R4 states the §18.1-over-§10.3 reading and opens an Open question naming the 'record and wait' alternative"). This conflicts with (O) ("no sentence … states an outcome the table covers"). It also conflicts with the brief's own invariant ("Every decision on an `unverified` row is staging-only"), because exit 5 records nothing. A human should confirm that v4's question 34 really settled this ruling against the plain text.
- [ ] **The scope claims one file but allows a second one.** In-scope says "(`v1.md` only)", yet the same list includes "a `docs/design/specs/README.md` row only if the status text changes". (C) lists no unchanged-guard for `README.md`, and none of the success criteria checks it. Either drop the conditional or add it to (C)/(P) with a concrete trigger. As written, whether a second file changes is left to Do's judgement.
- [ ] **Several of the success criteria are left to judgement.** The brief itself puts "the owned cells the pins do not name, G1 and E4" under "Left to judgement". The red→green checks (R), (K) and (P) only show that the interim markers are gone and that nine pins hold. They do not show that the rest of the 448 newly decided cells are correct. (7) "visibly synthetic" and (5) "at most one introductory paragraph" are also reviewer calls. This is acceptable for a docs-only change, but the human should know that most of the outcome-bearing content has no gate behind it.
- [ ] **The E4 setup cites the wrong line of §10.4.** The brief says the reachable setup is "the failed checks of `resolve --keep-current` (`0005:2213`…)". `:2213` only introduces `--keep-current`. The sentence that makes rows `unverified` on failed checks is at `0005-beancount-ledger.md:2226-2229` ("If they fail, every row of the batch becomes `unverified`"). That sentence is also missing from "Citations expected". The (8) anchor checker may accept either line, but the citation should point at the rule. The other 0005 anchors resolve: §10.3 `:1640-1676` and the S2 group text `:1654-1656`, §10.4 `:2237-2240`, and §18.1 `:3093-3098`.
- [ ] size backstop — this slice is behaving oversized: 2 round(s) already spent (threshold 2). Recommend answering `iterate-plan` at sign-off and authoring the split in the re-plan (`pdca split`), rather than `iterate-do`: a slice that is too big yields implementation-shaped findings every round, and splitting authors briefs, which is Plan's beat.
- [ ] C1 Spec — Confirm prior art by affected path — the path-scoped history exposes only the harness snapshot, and the bundle has no record of a search of merged history and closed or rejected work for `docs/design/specs/review-file/v1.md:698`.
- [ ] C3 Change — Resolve the question numbering before stacking #211 — the brief identifies the create-plus-`m` ruling as question 34 and reserves question 33 for #211, while the patch assigns that ruling to 33 (`docs/design/specs/review-file/v1.md:854`, `docs/design/specs/review-file/v1.md:2161`).
- [ ] The binding checks are not part of the gate evidence. Re-run them before sign-off. The brief makes (T) `check-decision-table.py`, (R) `check-table-ownership.py --diff`, (K) `check-pinned-cells.py` and (8) `check-0005-anchors.py` the binding checks. None of them is a row in `check-gates.json`. Their only record is the builder's paste into `build-notes.md`, which I am not given. The scripts (`results/issue_199/…`, `results/issue_203/…`, `results/issue_198/…`) are not in this sandbox, so I could not reproduce the red on BASE (448 problems, five of nine pins failing) or the green. C4-verify is `unverifiable` (`gate-logs/C4-verify.log`, exit 77, no test shipped). `nox -s gate`/`docs` is green (`gate-logs/C4-ci.log`: 179 links, 0 broken), but it only checks links and the ADR index, not table ownership or pins. This is a missing toolchain, not a refutation, so this verdict is provisional. A sign-off that relies on (R)/(K) is relying on the builder's own report.
- [ ] C1 Spec — Confirm which child owns Open question 33 before stacking #211. The brief asks for the next free number here and explicitly assigns question 33 to #211. This patch takes the first free slot (`docs/design/specs/review-file/v1.md:2164`).
- [ ] C3 Change — Confirm path-scoped prior art before accepting the change. The diff stays in `docs/design/specs/review-file/v1.md`, but the disposable repository exposes one synthetic base commit and the bundle carries no merged-history or closed/rejected-work search for that path.
- [ ] C172's third variant (`v1.md:1838`) depends on a reading 0005 does not support. It has the user change the amounts of the two entries `0b1c2d` and `2d4f6a` wrote. It then says the rows "no longer hold each other", so `x` on `0b1c2d` rejects it alone, and G1 (`v1.md:927-935`) builds its group "as it stands then".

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
- Iteration delta (if iterating): Rebuild on the same brief to fill the spec gaps found at Check (the 448-cell table, the 9 pins and the anchors hold — keep them): - G1 group relation: say exactly which rows "hold each other" — one-way hold (A holds B but B no longer holds A), transitive chains, rows from different batches — and add the one-sided C172 variant (only 2d4f6a's amount edited) with its outcome for `x` on each row. If 0005 §10.4 doesn't settle it, record it as a numbered Open question and don't guess. - Rebind-kept claim: R6 / the cells at v1.md:847, :850 and :856 (C181) depend on "the claim the rebind kept", but staging only stores human_correction, which an ordinary rebind also sets (and releases, :828). Name the fact that tells them apart (a staging field or a recovery-spec rule) so c9e2d5 (C135→C162→failed resolve --keep-current) doesn't regain the orphaned claim on Q, and add that case. - Numbering: the new Open question is 34, not 33 (33 is #211's); don't write "C187 to C199 are not used" — C187 onwards is #211's; fix the :853 cross-reference. - T5: add a parser case with a `search` review-record entry as fixture data, showing `a` reapproves the unchanged match and is refused (exit 5) once it is orphaned. Unchanged at this sign-off: the K4 create+`m` exit-5 ruling and the base (stacked on 956a92c / #209).
- By / date: Eduard Ralph / 2026-12-13

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 7 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
