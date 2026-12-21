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

Review #210 settles the staging-only decisions for `unverified` review-file rows, group rejection under G1, and the synthetic U1 conformance example.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm merged history and closed or rejected work for the affected file before sign-off — the brief identifies the stacked predecessors, but the path-scoped Git log returned only the synthetic base commit and the bundle carries no closed-work search evidence (`brief.md:143`, `docs/design/specs/review-file/v1.md:698`). |
| C2 Reproduction (red pre-fix) | PASS | Stashing on the disposable copy of `956a92c` reproduced 448 interim outcomes across the four base `unverified` table rows using independent cell expansion (`docs/design/specs/review-file/v1.md:842`, `brief.md:127`). |
| C3 Change | PASS | The amendment stays in the draft spec and preserves every unowned table row, the spec index, and each earlier conformance case except C13. The three rendering references remain with #211 (`docs/design/specs/review-file/v1.md:1049`, `docs/design/specs/review-file/v1.md:1512`, `docs/design/specs/review-file/v1.md:1702`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Confirm the authoritative ownership precondition and all nine pins — the brief's harness checkers and pin input were absent, so the independent 448→0 replay, anchor scan and local docs checks establish partial coverage, alongside the full frozen CI pass (`brief.md:16`, `brief.md:187`, `gate-logs/C4-ci.log:126`, `docs/design/specs/review-file/v1.md:842`). |
| C5 Causal adequacy | NEEDS-HUMAN | Decide whether an unlocatable claim may block rejection of unrelated groups and whether recovery must retain the original claim across reapproval — those choices determine which rows can be released without losing a hard hold (`docs/design/specs/review-file/v1.md:944`, `docs/design/specs/review-file/v1.md:2200`, `docs/design/proposals/draft/0005-beancount-ledger.md:2248`). |
| T1 Structure | PASS | One outcome per owned table cell and one file-level override give readers a usable order for single-row and group decisions. R6 supplies one paragraph directing readers to R4 (`docs/design/specs/review-file/v1.md:715`, `docs/design/specs/review-file/v1.md:842`, `docs/design/specs/review-file/v1.md:1227`). |
| T2 Shape | PASS | U1 contains synthetic review rows and candidate lines in the existing format. The frozen threat-model scan reports no security-relevant path touched (`docs/design/specs/review-file/v1.md:1287`, `docs/design/specs/review-file/v1.md:1514`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | This changes a draft contract. The target's review-file entry point is still a stub, so the new conformance cases have no runtime to exercise here (`src/autobook/pipeline/review_file.py:16`, `docs/design/specs/review-file/v1.md:1287`). |
| T4 Contribution | N/A | The contribution gate deferred because the PR description is drafted after Check. The contribution artifacts receive their substantive audit at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Add a C179 stale-confirm variant and a C172 three-row chain — the current cases can pass with a recorder that accepts a live, mismatched confirm or follows only the immediate group peer (`docs/design/specs/review-file/v1.md:852`, `docs/design/specs/review-file/v1.md:937`, `docs/design/specs/review-file/v1.md:1861`, `docs/design/specs/review-file/v1.md:1868`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Approve the attended recovery behavior for #32 and #194 — users need to know which claims a saved decision keeps, which peers a rejection reaches, and when they must use `resolve` (`docs/design/specs/review-file/v1.md:927`, `docs/design/specs/review-file/v1.md:1227`, `docs/design/specs/review-file/v1.md:2224`). |

### Verification evidence

- The target identified its original base as `956a92c`. After `git stash pop`, the spec matched the patch's expected blob and the patch was again the only tracked modification. Independent expansion counted 448 owned cells on each side with zero gaps or overlaps, and 448→0 interim outcomes. The brief's forbidden-marker scan went positive→zero. All 14 references to proposal 0005 resolved to headings, including the new §18.2 reference. The bundle and frozen logs do not include outputs for the exact brief checkers or its authoritative pin input. (`brief.md:16`, `brief.md:93`, `docs/design/specs/review-file/v1.md:2286`)
- Local `nox -s gate` completed docs and typos. Package resolution failed for Ruff, mypy, pytest in the fresh test environment, and hatchling, so the rest of the local run was limited by the host. The frozen run completed all eight sessions and shows 2,141 tests passed, one skipped, and 15 deselected. The patch-specific pytest gate reports no test for the docs-only change. The test-environment gate found no dependency, test module or test-environment change to collect. (`gate-logs/C4-ci.log:94`, `gate-logs/C4-ci.log:126`, `gate-logs/C4-verify.log:10`, `gate-logs/C4-testenv-collect.log:10`)

### Judgment details

- G1 keeps the two grocery rows together in U1 and accounts for peers absent from the review record. Its missing-entry rule treats a missing claim as holding every `unverified` row. In E4, if X disappears, an `x` on the grocery pair can therefore return exit 5 because the pair is linked to the separate multi-currency row. Proposal 0005 speaks of possible counterparts and delegates the footprint to recovery. Question 35 likewise relies on recovery preserving the original per-row claim when approval evidence changes. Both choices need sign-off before implementations depend on them. (`docs/design/specs/review-file/v1.md:944`, `docs/design/specs/review-file/v1.md:1493`, `docs/design/specs/review-file/v1.md:1500`, `docs/design/specs/review-file/v1.md:1736`, `docs/design/specs/review-file/v1.md:2200`, `docs/design/proposals/draft/0005-beancount-ledger.md:1390`, `docs/design/proposals/draft/0005-beancount-ledger.md:2248`)
- For C179, write the `search`-record review while T is still the search match, record U1's `m` on T, then save the earlier review with `a` while T is unchanged. The earlier file decodes `confirm`, but live `match_source` is now `chosen`, so the expected result is exit 5 with staging unchanged. This exercises the `confirm` half of Same = no without relying on an orphan refusal. For C172, use three unchanged same-account, same-amount creates in one batch dated September 1, 5 and 9. The ±5-day window yields mutual holds only between adjacent rows. An `x` on September 1 must reject all three and release their claims in one staging transaction, with the ledger byte-identical. (`docs/design/specs/review-file/v1.md:735`, `docs/design/specs/review-file/v1.md:776`, `docs/design/specs/review-file/v1.md:852`, `docs/design/specs/review-file/v1.md:937`, `docs/design/specs/review-file/v1.md:1290`, `docs/design/specs/review-file/v1.md:1861`, `docs/design/specs/review-file/v1.md:1868`)

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — issue_210 (review-file: `unverified` cells, G1, E4)

Scope: `docs/design/specs/review-file/v1.md` as patched at `$PDCA_TARGET` (BASE `956a92c`, + patch). Docs-only; C4-verify is UNVERIFIABLE by construction.

## What I re-checked, and could not refute

- **The (P) grep and leftover `interim`.** `grep -ciE '#199|i199|#204|i204|#205|i205|next revision|later revision|interim'` on the patched `v1.md` prints `0`. `#211` appears only at `v1.md:1049` (the re-pointed pre-mark deferral), `v1.md:1512` (E4's note), `v1.md:1702` (C13's parenthetical) and the link definition at `v1.md:2297`, which is what the brief allows. `[s182]` (`v1.md:2286`) resolves to `0005:3402` "18.2 S2: the units side". `gate-logs/C4-ci.log` ends with `docs: success`.
- **Coverage of the `unverified` rows in the table (`v1.md:842-858`).** I walked every combination of Decision × Edited × Offer × Orphaned × Match × Same by hand. Every combination lands in at least one row, and no combination gets two conflicting outcomes. Where cells overlap (for example `v1.md:842`'s `any` Orphaned on Match `none`), they give the same outcome.
- **The K4 pins against 0005.** Each matches its source:
  - `x` is group-aware and staging-only (`0005:1652-1659`);
  - `s` is a no-op (`0005:1653`);
  - an omitted row keeps its state (`0005:1669-1671`);
  - `m` on a create gives exit 5, per the human's ruling, with question 34 recording the rejected alternative (`v1.md:853`, `v1.md:2190-2199`);
  - a reapproval is staging-only (`0005:3092-3096`).
- **The E4 setup against `0005:2226-2229`.** The load error that the journal's first load did not report makes the batch assertions fail, so every row of the batch becomes `unverified`. I could not break this.

## Refutations

- NEEDS-HUMAN [impl] — **C184's `x` outcome contradicts G1's own "can no longer be located" clause.**
  - G1 (`v1.md:947-955`) makes the file exit 5 whenever a row it takes is linked to an `unverified` row it does not take, through an entry "that can no longer be located". Such an entry "holds every `unverified` row".
  - In C184 (`v1.md:1873`), `1c3e5a`'s claim on X has been orphaned since C180 (`v1.md:1869`), and its claim on Y since C183 (`v1.md:1872`). X and Y are hand-written entries, identified only by content hash. 0005 (`0005:1395-1398`) and AGENTS.md ("Autobook cannot tell which entry the edited one is") make an orphaned hand-written claim the textbook case of an identity that "cannot be located".
  - In C184's state, `0b1c2d`, `2d4f6a` and `3b5d7f` are all still `unverified`. Read literally, `x` on `1c3e5a` is therefore linked to three rows G1 does not take, and must exit 5. C184 instead says "`rejected`, its claims on Y' and X' released".
  - The only way to reach C184's outcome is to say that G1 can find X' "as it stands", which 0005 says Autobook cannot do. The parenthetical at `v1.md:948-949`, which lists "a matched entry whose claim is orphaned" as *edited* rather than *unlocatable*, presupposes exactly that.
  - Fix: either state how G1 locates an orphaned hand-written claim (and cite a source for it), or change C184's outcome, or its setup: for example, reject E4's other rows first.

- NEEDS-HUMAN [human] — **G1's unlocatable-entry clause (`v1.md:953-955`) is wider than the source it quotes.**
  - §8.2's "every possible counterpart waits" (`0005:1397`) is the reason matching pauses *per source account* (`0005:1489-1490`, AGENTS "matching is paused for that whole source account").
  - G1 reads it as "holds every `unverified` row", across all accounts and batches. So one lost `autobook-id`, or one orphaned hand-written match, on any `unverified` row makes every `x` on every other `unverified` row exit 5 until `resolve` runs. That holds even for a row in an unrelated account that `resolve` would plainly decide alone.
  - This is the widest possible reading, while question 36 (`v1.md:2212-2230`) says G1 "does not guess". C184's contradiction above is one symptom of it.
  - Narrowing the clause to the rows whose screens or matches the entry could enter is a reading choice for the human. It interacts with question 36.

- NEEDS-HUMAN [human] — **(T), (R) and (K) could not be re-run here (toolchain unavailable; verdict provisional).**
  - The harness checkers that bind this brief are not in this sandbox:
    - `results/issue_199/check-decision-table.py`;
    - `check-table-ownership.py --diff BASE … --own Status=unverified`, including the "112 `repaired` cells only" precondition;
    - `results/issue_203/check-pinned-cells.py --pins-from results/issue_205/brief.md`.
  - The red→green on 448 interim cells, the nine pins and "nothing outside (R) moved" therefore rest on Do's pasted outputs and the reviewer. They are not independently established in this check bundle.
  - My manual walk of `v1.md:842-858` (above) found no gap. That is not a substitute for (R)'s diff against BASE.

## Attempted, not refuted

- **G1 on an omitted row and on a row the review does not list** (C47, `v1.md:1736`), checked against `0005:1652-1659`.
- **G1 against a contradicting `a`, and on an edited peer** (C170 and C171, `v1.md:1859-1860`).
- **C172's one-way and both-edited variants** (`v1.md:1861`), checked against bullet 1 of `v1.md:946`.
- **The `search` → `chosen` reapproval** (`v1.md:849`, C179), checked against R1's offer `full` for a trade-screen row (`v1.md:106-109`).
- **The rebind on an `unverified` row** (`v1.md:856`), checked against the hard hold in `0005:1390-1398` and question 35.
- **C178 not regaining a claim on Q.**
- **E4's fixtures.** They are visibly synthetic: `MUSTERMARKT`, `Zeta Markt` and invented ULIDs.

E4 shows no mutual candidate lines under `0b1c2d` and `2d4f6a`, although `v1.md:1292` says every entry a row's screens find is shown. `v1.md:1510-1512` deliberately carves this out, and the brief sanctions it, so I am not raising it as a finding.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Advisory security review — issue_210 (review-file: `unverified` cells, G1, E4)

**Attacker-reachable inputs touched:** none in code. The patch changes only
`docs/design/specs/review-file/v1.md`. That spec sets the rules for the review file
as handed back (threat model, *Where untrusted input enters* item 5). The review file
is still "designed only" (`.oss-scanner/threat_model.md:401`, `pipeline/review_file` is a
stub), so no runtime path changes. I reviewed the spec text as the rule future code must
follow, checking whether any rule it adds would allow a Critical or High outcome once
built.

What I checked, with no finding:

- **Ledger writes / approval (Critical class).** Every new `unverified` cell either
  refuses the file (exit 5) or records "nothing written to the ledger"
  (`v1.md:842-858`, R6 at `v1.md:1227`, "staging-only and never part of the write
  batch"). No cell adds an `unverified` row to a write batch. Edits typed over an
  `unverified` row are refused unless the row is marked `x`, and then the edit is not
  applied (`v1.md:846`, C174–C176). An edit cannot reach the ledger through these rows.
- **G1 rejecting rows the user did not mark (`v1.md:927-965`).** This changes staging
  only: the rows become `rejected`, their claims are released, the entry is "left as the
  user's" and the ledger stays byte-identical (`v1.md:847`, C47). `decide` reports each
  row it rejects that the file does not mark `x`. A conflicting `a`/`m` in the same
  file refuses the file (C170), and G1 never lifts an exit 5 (C171). Where 0005 does
  not decide the grouping (one-way hold, edited or unlocatable entry, cross-batch), G1
  refuses rather than guessing (C172, Open question 36). Because the fallback is to
  refuse, an ambiguous group never gets a partial rejection. After a G1 rejection, an
  older review that still lists the rejected row gets exit 3 through the revision check
  (C48). Replaying a stale review cannot bring the row back.
- **Undo / relinquish (High class).** A rejected `unverified` row's entry is
  relinquished to the user. This fits the threat model's rule that undo never removes
  such an entry. The patch adds no undo path.
- **Double-booking / claims (High class).** An `m` on an `unverified` create is refused
  (`v1.md:853`, "a row is never both matched and created"). A rebind of an orphaned
  `unverified` row keeps the original claim as a hard hold beside the new one, and the
  account's match pause stays in force (`v1.md:856`, C181). This is the conservative
  reading, and it is never read from `human_correction` (Open question 35). Neither rule
  frees an entry for a second booking while the batch is unresolved. G2 still checks
  every recorded `match`/`confirm`, including a duplicated entry identity (C182).
- **Review-file structure from memo text (input 5).** The patch does not change parsing.
  E4's example rows use the existing ID/status layout.
- **Privacy / fixtures.** All E4 data is synthetic: placeholder payees (`MUSTERMARKT`,
  `ZETA MARKT`, `KAUF MUSTER ETF`), placeholder account names and a sample review ULID.
  No IBAN, real memo, document or correspondent appears.
- **Gates.** C4-ci passes. C4-verify is `unverifiable` because the patch ships no
  test. That is expected for a docs-only change and is not a security finding, since
  nothing in the patch can be exercised.

No findings: the patch touches no attacker-reachable input, and the rules it specifies
do not weaken any Critical or High property in the threat model. No NEEDS-HUMAN items.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Confirm merged history and closed or rejected work for the affected file before sign-off — the brief identifies the stacked predecessors, but the path-scoped Git log returned only the synthetic base commit and the bundle carries no closed-work search evidence (`brief.md:143`, `docs/design/specs/review-file/v1.md:698`).
- [ ] C4 Verification (red→green) — Confirm the authoritative ownership precondition and all nine pins — the brief's harness checkers and pin input were absent, so the independent 448→0 replay, anchor scan and local docs checks establish partial coverage, alongside the full frozen CI pass (`brief.md:16`, `brief.md:187`, `gate-logs/C4-ci.log:126`, `docs/design/specs/review-file/v1.md:842`).
- [ ] C5 Causal adequacy — Decide whether an unlocatable claim may block rejection of unrelated groups and whether recovery must retain the original claim across reapproval — those choices determine which rows can be released without losing a hard hold (`docs/design/specs/review-file/v1.md:944`, `docs/design/specs/review-file/v1.md:2200`, `docs/design/proposals/draft/0005-beancount-ledger.md:2248`).
- [ ] T5 Judgment — Add a C179 stale-confirm variant and a C172 three-row chain — the current cases can pass with a recorder that accepts a live, mismatched confirm or follows only the immediate group peer (`docs/design/specs/review-file/v1.md:852`, `docs/design/specs/review-file/v1.md:937`, `docs/design/specs/review-file/v1.md:1861`, `docs/design/specs/review-file/v1.md:1868`).
- [ ] Validation — fitness-to-purpose — Approve the attended recovery behavior for #32 and #194 — users need to know which claims a saved decision keeps, which peers a rejection reaches, and when they must use `resolve` (`docs/design/specs/review-file/v1.md:927`, `docs/design/specs/review-file/v1.md:1227`, `docs/design/specs/review-file/v1.md:2224`).
- [ ] **C184's `x` outcome contradicts G1's own "can no longer be located" clause.**
- [ ] **G1's unlocatable-entry clause (`v1.md:953-955`) is wider than the source it quotes.**
- [ ] **(T), (R) and (K) could not be re-run here (toolchain unavailable; verdict provisional).**
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/specs/review-file/v1.md)
- [ ] **There is no tracker record to check the brief against.** The bundle has only `brief.md` and `dependency-state.json`. `notes.json` and `sources/` are not there. So the problem statement ("R4's `unverified` cells are interim; R6/E4/G1 are deferred to #205") and the rulings it relies on ("v3 ruling", "ratified at v3", "v4's question 34", "v5 decision 2", "#211, finding 6") cannot be traced to any thread comment. All of these rulings are presented as settled, and the brief treats several of them as binding (for example the 112 `Match=repaired` cells being "not a stop"). A human should confirm that they come from #205/#210, or the planner should attach the thread.
- [ ] **The target source given for grounding is not the BASE the brief is written against.** `$PDCA_TARGET/docs/design/specs/review-file/v1.md` is 1333 lines long (the last link definition, `[i199]`, is at `:1333`). It still defers R4 completely: `:41-42` "This revision does not yet specify R4 … Both come with the next revision ([#199][i199])", `:639` "Specified in the next revision (#199)." It has **no** `#205`/`i205`/`interim` text at all. Every BASE line the brief cites (`:42`, `:775`, `:794`, `:844-847`, `:999`, `:1177`, `:1242`, `:1601`, `:2096-2101`, `:2134`) is therefore unverifiable from the source supplied. Two of them, `:2096-2101` and `:2134`, lie past the end of this file. The brief does say "Do finds them by text" and pins BASE to `956a92c`, which limits the damage. But the plan's line map was never checked against a tree a reviewer can see, so a human should confirm that `956a92c` resolves in the checkout Do will get.
- [ ] **The repo and branch target is inconsistent with the base.** The brief gives `Ralphovi/autobook @ main`, but the work is "built on `stack-base-tip` 956a92c, which folds #203's and #204's accepted patches", and the ordering note says "their PRs #207/#209 are open". `main` (the supplied target, above) does not contain R4 at all. A PR opened against `main` from this base will carry #203's and #204's unmerged diffs, or will not apply. `dependency-state.json` says 203 and 204 are `COMPLETE` as bundles, but that is not the same as merged to `main`. The brief should say whether the deliverable stacks on the #209 branch or waits for #207/#209 to merge.
- [ ] **The K4 "create with `m` → exit 5" ruling is attributed to §18.1, but §18.1's own text says the opposite.** 0005 §18.1 at `0005-beancount-ledger.md:3097-3098` reads: "an `m` on an `unverified` create **waits** until its write is verifiably gone". That is the "record and wait" reading. §10.3 at `:1648-1651` says any decision (`a`, `m`, `x`) on an `unverified` row "is staging-only … recorded before batch selection". Neither passage says "refuse with exit 5". The brief makes exit 5 normative and pushes the reading the text actually supports into an Open question ("R4 states the §18.1-over-§10.3 reading and opens an Open question naming the 'record and wait' alternative"). This conflicts with (O) ("no sentence … states an outcome the table covers"). It also conflicts with the brief's own invariant ("Every decision on an `unverified` row is staging-only"), because exit 5 records nothing. A human should confirm that v4's question 34 really settled this ruling against the plain text.
- [ ] **The scope claims one file but allows a second one.** In-scope says "(`v1.md` only)", yet the same list includes "a `docs/design/specs/README.md` row only if the status text changes". (C) lists no unchanged-guard for `README.md`, and none of the success criteria checks it. Either drop the conditional or add it to (C)/(P) with a concrete trigger. As written, whether a second file changes is left to Do's judgement.
- [ ] **Several of the success criteria are left to judgement.** The brief itself puts "the owned cells the pins do not name, G1 and E4" under "Left to judgement". The red→green checks (R), (K) and (P) only show that the interim markers are gone and that nine pins hold. They do not show that the rest of the 448 newly decided cells are correct. (7) "visibly synthetic" and (5) "at most one introductory paragraph" are also reviewer calls. This is acceptable for a docs-only change, but the human should know that most of the outcome-bearing content has no gate behind it.
- [ ] **The E4 setup cites the wrong line of §10.4.** The brief says the reachable setup is "the failed checks of `resolve --keep-current` (`0005:2213`…)". `:2213` only introduces `--keep-current`. The sentence that makes rows `unverified` on failed checks is at `0005-beancount-ledger.md:2226-2229` ("If they fail, every row of the batch becomes `unverified`"). That sentence is also missing from "Citations expected". The (8) anchor checker may accept either line, but the citation should point at the rule. The other 0005 anchors resolve: §10.3 `:1640-1676` and the S2 group text `:1654-1656`, §10.4 `:2237-2240`, and §18.1 `:3093-3098`.
- [ ] size backstop — this slice is behaving oversized: 3 round(s) already spent (threshold 2). Recommend answering `iterate-plan` at sign-off and authoring the split in the re-plan (`pdca split`), rather than `iterate-do`: a slice that is too big yields implementation-shaped findings every round, and splitting authors briefs, which is Plan's beat.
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
- Outcome: iterated-to-Plan
- Iteration delta (if iterating): Re-plan WITHOUT a split. The size backstop does not apply: the patch is docs-only (one spec file, ~42 KB, 0 bytes of production code; review_file.py is still an 18-line stub), far under the 150K production-code limit. Keep the slice whole. Keep as verified (re-run at sign-off on 956a92c+patch, all green): precondition (112 Match=repaired only), (T) 3360 cells 0 uncovered/0 double, (R) 560 owned/448 changed/0 problems, (K) 9/9 pins (5/9 fail on BASE), 0 forbidden markers, 14/14 0005 anchors, open questions 34/35/36. The K4 create+`m` exit-5 ruling and the base (956a92c, stacked on #207/#209) stay unchanged. What the re-plan must settle in the brief, so Do stops rediscovering it every round: - D1 / I1: the scope of G1's "can no longer be located" clause (today: holds every `unverified` row across all accounts; 0005 §8.2 pauses per source account), and make C184 consistent with it (or state explicitly that an orphaned matched claim counts as edited, not unlocatable). - D3: C172's third variant (edit never releases a hard hold, so G1 refuses after both entries are edited) -- confirm or change, tied to question 36. - T5: add the C179 stale-confirm variant and the C172 three-row chain (Sep 1/5/9, `x` on Sep 1 rejects all three in one staging transaction) as named cases. - Fix the brief's E4 setup citation to 0005:2226-2229; drop or concretize the conditional README.md scope; make the binding checkers (T/R/K/anchors) part of the recorded evidence.
- By / date: Eduard Ralph / 2026-12-13

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 7 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
