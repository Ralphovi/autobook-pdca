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

Review #210 settles the review-file decisions for `unverified` rows, defines G1 group rejection, and adds the E4/U1 conformance fixture.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm which child owns Open question 33 before stacking #211. The brief asks for the next free number here and explicitly assigns question 33 to #211. This patch takes the first free slot (`docs/design/specs/review-file/v1.md:2164`). |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed on the expected stacked base, independent table expansion found 448 interim outcomes and the reproduction exited 1. Those outcomes left all in-scope `unverified` decisions provisional (`docs/design/specs/review-file/v1.md:842`). |
| C3 Change | NEEDS-HUMAN | Confirm path-scoped prior art before accepting the change. The diff stays in `docs/design/specs/review-file/v1.md`, but the disposable repository exposes one synthetic base commit and the bundle carries no merged-history or closed/rejected-work search for that path. |
| C4 Verification (red→green) | NEEDS-HUMAN | Confirm the nine authoritative pins and exact ownership precondition. Independent replay found zero interim cells and the frozen CI gate passed, but the brief's harness checkers and pin input were absent from the review bundle (`docs/design/specs/review-file/v1.md:842`, `gate-logs/C4-ci.log:126`). |
| C5 Causal adequacy | PASS | The staging-only boundary keeps reapprovals out of the write batch and retains the old hard hold after a rebind. Group rejection commits together and preserves any whole-file refusal (`docs/design/specs/review-file/v1.md:856`, `docs/design/specs/review-file/v1.md:927`, `docs/design/specs/review-file/v1.md:1205`). |
| T1 Structure | PASS | The 17 owned rows assign one outcome per combination across 448 cells, with the 112 agreed `repaired` combinations excluded and all 59 non-owned rows byte-identical (`docs/design/specs/review-file/v1.md:807`, `docs/design/specs/review-file/v1.md:842`). |
| T2 Shape | PASS | U1 uses explicitly synthetic data with signed EUR amounts and leaves additional rendering to #211. The file-scope scan found no security-relevant path touched (`docs/design/specs/review-file/v1.md:1268`, `docs/design/specs/review-file/v1.md:1486`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | This is a draft specification change. The bundle adds no runtime implementation or executable conformance test (`docs/design/specs/review-file/v1.md:1459`, `gate-logs/C4-verify.log:10`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The gate recorded the expected deferral and the substantive audit runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Add a C182 replay with an identical second copy of Y and assert exit 5 with staging unchanged. C182 currently succeeds with one Y, and C183 already refuses on the orphaned-row cell after an edit, so both can pass while G2 is skipped on replay (`docs/design/specs/review-file/v1.md:946`, `docs/design/specs/review-file/v1.md:1848`, `docs/design/specs/review-file/v1.md:1850`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Approve the operator contract for #32 and #194, especially whether one `x` may reject unresolved peers absent from the review. Those peers release claims and advance revisions even though the operator did not see them in that file (`docs/design/specs/review-file/v1.md:927`, `docs/design/specs/review-file/v1.md:1713`). |

## Evidence

- The disposable `HEAD` identifies stacked base `956a92c09d5bf5385349429f160af652dd01b4a0`. After restoring the patch, independent checks found 448 covered cells with no overlaps, zero obsolete-reference lines, and 14 proposal heading references that resolved. The four #211 references were in the allowed locations including its definition. The specs index was byte-identical and `git diff --check` passed. The independent lookup exercised the K4 outcomes from the brief. The original decision-table, ownership, pin and anchor scripts and the exact pin data were absent. (`docs/design/specs/review-file/v1.md:842`, `docs/design/specs/review-file/v1.md:2240`)
- `nox -s docs typos` passed locally, including six docs-check tests and 179 relative links with zero broken. The full local gate stopped when the environment could not supply `ruff==0.14.2`. The frozen full run completed eight sessions, including 2,141 passing tests. The test-environment scan skipped collection because no dependency, test module or testenv file changed. The dedicated pytest red→green gate returned exit 77 as expected for this documentation patch. (`gate-logs/C4-ci.log:94`, `gate-logs/C4-ci.log:112`, `gate-logs/C4-testenv-collect.log:10`, `gate-logs/C4-verify.log:7`)
- C47 covers both deleting a peer line and using a review whose record never listed the peer. The two E4 creates meet each other's date, amount and currency conditions before the C172 edits. They miss each other's amount afterward, so the variant distinguishes current-ledger group membership from a group frozen at review time. (`docs/design/specs/review-file/v1.md:1470`, `docs/design/specs/review-file/v1.md:1713`, `docs/design/specs/review-file/v1.md:1838`)

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — issue #210 (`unverified` cells, G1, E4)

## Evidence re-run (red → green)

I re-ran the harness checkers on BASE (`git show HEAD:` of the target, `f6100df` = `956a92c`) and on the patched `target/docs/design/specs/review-file/v1.md`:

- **Precondition:** `--interim BASE --own Status=unverified` reports 112 problems. Every one is a `Match=repaired` cell, as the brief requires.
- **(R):** BASE→BASE reports 448 "owned cell still interim". BASE→patched reports `3360 cells, 560 owned (448 changed), 0 problems`.
- **(K):** BASE fails 5 of 9 pins. The patched tree passes all 9 (`9 pins, 0 failing`).
- **(T):** `76 rows, 3360 cells: 0 uncovered, 0 with more than one outcome`. **(8):** `14 fragments, 0 unresolved`.
- **(P):** the grep prints `0`. `#211` appears only at `v1.md:1027`, `:1489`, `:1679` and the link definition `:2240`.
- **C4-ci:** `gate-logs/C4-ci.log:112-134`. `nox -s docs` passes and `docs_links` reports 0 broken links.

The red→green is real and runs against the production document, not a copy. As the brief says, it only proves that the table is a partition, that no owned cell is interim and that 9 cells are pinned. Everything else below is judged by reading the text.

## Refutation attempts

- NEEDS-HUMAN [impl] — The new `m` sub-case in C13 (`v1.md:1679`) can pass for the wrong reason. It marks "`m` on a candidate line of kind `m` under" `d3f1a8` in F6. But the same case says that whatever else F6 shows under an `unverified` row "is [#211][i211]'s", and E6 (`v1.md:1557-1590`) only shows `d3f1a8`'s candidate lines (Q, R) in F1, not in F6.
  - **Failing case:** #211 decides that an `unverified` create shows no candidate lines. The marked line then names no candidate in F6's review record, and stage 1 refuses it (exit 5, unknown line). C13 still "passes", but it never reaches the decide-table cell it claims to show (`v1.md:853`, "a row is never both matched and created").
  - This also misses the brief's (S3) rule that each case runs "on an input that decodes without #211".
  - **Fix:** name the line (for example `d3f1a8.m8a1d6c3f5e20`, R) and state that F6 shows it as the fixture, the way E4 does for U1 (`v1.md:1486-1489`).
- NEEDS-HUMAN [human] — C172's third variant (`v1.md:1838`) depends on a reading 0005 does not support. It has the user change the amounts of the two entries `0b1c2d` and `2d4f6a` wrote. It then says the rows "no longer hold each other", so `x` on `0b1c2d` rejects it alone, and G1 (`v1.md:927-935`) builds its group "as it stands then".
  - 0005 `:1389-1398` says an entry claimed by an `unverified` row is a hard hold that "follows the write …: an edit … never releases it". It leaves "the footprints it covers" to the recovery specification (§10.4). §10.3 (`0005:1653-1655`) says the `x` rejects the group "never one alone".
  - **Failing case:** the user edits an Autobook-written `unverified` entry by 0,10 EUR and so separates a row from its group with one `x`. This is exactly the way out that "an edit never releases it" is meant to close.
  - Taking the group from the live ledger (fixing a finding from the last round) is right for rows added or resolved since the review. Whether an *edit* of a held write ends "hold each other" belongs to 0005 or the recovery spec. A human should rule on it before C172 fixes it as "exit 0, one row rejected". The safe alternative is to keep the group as it was when the holds were set.
- Note, not a defect: the new Open question is numbered **33** (`v1.md:2164`), and the table cites it at `v1.md:853`. The brief calls this question "v4's question 34" and lists "question 33" under #211's out-of-scope items. 33 is the next free number in BASE (`:2149` is 32), which is what the in-scope item asks for. #211's brief will need to renumber its own question, or this one moves to 34. That is a stacking detail to settle at #211's plan, not a refutation.

## Attempted and not refuted

- **G1's override boundary.** G1 records `reject` only in place of a `no-op` (`?`, omitted, `s`). It never lifts an exit 5 (C171, row `v1.md:846`). A `create`/`confirm`/`match` on a group member exits 5 (C170). An unlisted peer is reached (C47 variant W). A stale peer revision gives exit 3 (C48). I found no member state where G1 records over an `exit 5` or `unreachable` cell.
- **The edited-row partition.** `omitted`+`Edited=yes` is unreachable (`:843`). `reject` records under any Edited value (`:847`). Every other decision with `Edited=yes` exits 5 (`:846`). This matches the pins, and the checker confirms there are no gaps or overlaps.
- **The orphan rebind on an `unverified` row** (`:856`, C181–C185). The kept claim on X′ and the pause now follow 0005 `:1389-1398`. The rebind seen again (C182, `:850`) is a reapproval with a G2 check, not a no-op, which fixes last round's C5 finding. A different candidate under a rebound row exits 5, as 0005 `:1479` requires.
- **The staging-only invariant.** Every `record` cell for `unverified` says the row stays `unverified` or becomes `rejected`, and that nothing is written to the ledger. I found no path that puts an `unverified` row into the write batch.
- **L1 against C45's create reapproval.** L1 (`v1.md:890-898`) does not include the duplicate screen, so the hard hold between `0b1c2d` and `2d4f6a` does not queue a staging-only `a`. C45's "accepted" stands.
- **Scope (C).** No BASE case other than C13 changed. `docs/design/specs/README.md` is unchanged. R4's prose changes only in the places the brief allows.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory): issue_210, review-file `unverified` cells, G1 and E4

**Attacker-reachable inputs this diff touches: none in code.** The patch only changes the design spec `docs/design/specs/review-file/v1.md`. It ships no code, no test and no dependency, and no OFX, paperless, model or rule-pack path. The spec does describe how `decide` should handle one input from the threat model: the review file as handed back (`.oss-scanner/threat_model.md:503-505`, item 5). The threat model treats the user's decisions in that file as **trusted intent once parsed by ID** (`threat_model.md:518`). It also says that a finding against a part that is only designed is a finding against the design (`threat_model.md:799-801`). So I checked the new design against *What must hold* and the severity scale (`threat_model.md:893ff`).

## Checks made (no findings)

- **No booking without approval, nothing written to the ledger.** Every `Status=unverified` row that records something only changes staging. The reapproval rows (`v1.md:848-850`), the rejection row (`v1.md:847`) and the rebind row (`v1.md:856`) each say that nothing is written to the ledger and that the row stays `unverified` until `resolve`. R6's paragraph says the same, and it matches 0005 §10.3 (`0005:1648-1659`). An `a` on an `unverified` row is never part of the write batch, and no cell lets one into it. No finding.
- **Double-booking and create/match conflict.** An `m` on an `unverified` create gives exit 5 and records nothing (`v1.md:853`, C13, Open question 33). Only `search` and `chosen` rows can be rebound (`v1.md:856`); a `none` (create) row cannot be. So a create row can never end up holding a match on top of its own written entry. A different candidate under a row that holds a match gives exit 5 (`v1.md:851`, `v1.md:858`). No finding.
- **Hard hold, and claims across currencies.** The rebind keeps the claim on the orphaned entry, and the account's pause, until `resolve` or a rejection (`v1.md:856`, C181 `v1.md:1847`). This follows the hard-hold rule in 0005 §10.4 (`0005:2230-2234`) and §8.2. The previous round's carry-forward finding on X' is answered. No finding.
- **An old approval reused after a rejection.** G1 gives every row it rejects a new revision (`v1.md:847`, `v1.md:927ff`). C48 (`v1.md:1714`) shows that a second review V that still carries an `a` for a rejected group member is refused with exit 3. This is the guard in 0005:1652-1654 ("can never become a write approval"). No finding.
- **G1 acts on rows the file does not mark `x`, including rows its review does not list** (C47 `v1.md:1713`). It also takes the group from the ledger loaded under the lock, not from the review (C172 `v1.md:1838`). So an edit by another writer (input item 4) can change which rows are rejected. I don't rate this as a finding:
  - the only effect is a rejection that stays in staging: claims are released, the entries are left as the user's, and the ledger is byte-identical;
  - 0005 §10.3 and §10.4 make the rejection group-aware, and G1 does not reach past them;
  - `decide` reports each row it rejects that the file did not mark (`v1.md:927ff`);
  - no outcome on the severity scale applies, because nothing is written, changed or booked twice.

  The cost is that a relinquished entry is never removed by a later undo (`0005:2232-2233`). The user takes that on by marking `x`. This is a design question for 0005, not for this patch.
- **G1 never lifts an exit 5** (C170, C171). A failure inside the group refuses the whole file and records nothing. That is the right granularity under the rubric's *Failure granularity* class. No finding.
- **Privacy and fixtures.** The fixture data in E4 and U1 (`v1.md:1459-1500`) is visibly synthetic: `MUSTERMARKT`, `Zeta Markt`, `Muster ETF`, and a placeholder ULID `01K1A2B3C4D5E6F7G8H9J0KMNP`. It holds no IBAN, no real memo and no credential. Amounts are written as decimal text with whole cents; no float is involved. No finding.
- **Gates.** `gate-logs/C4-ci.log` ends with every session passing, `docs` included. `T2-threat-model` reports that no security-relevant path was touched, which is correct for a change to the spec only. C4-verify is UNVERIFIABLE because the patch is docs only, as the brief expects. That leaves no attacker-reachable test that should exist and is missing.

**Verdict:** no security finding. No input the threat model calls untrusted reaches code, because the patch has none. The design it specifies keeps every decision on an `unverified` row in staging, and it adds no path that writes, double-books or reuses an approval.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Confirm which child owns Open question 33 before stacking #211. The brief asks for the next free number here and explicitly assigns question 33 to #211. This patch takes the first free slot (`docs/design/specs/review-file/v1.md:2164`).
- [ ] C3 Change — Confirm path-scoped prior art before accepting the change. The diff stays in `docs/design/specs/review-file/v1.md`, but the disposable repository exposes one synthetic base commit and the bundle carries no merged-history or closed/rejected-work search for that path.
- [ ] C4 Verification (red→green) — Confirm the nine authoritative pins and exact ownership precondition. Independent replay found zero interim cells and the frozen CI gate passed, but the brief's harness checkers and pin input were absent from the review bundle (`docs/design/specs/review-file/v1.md:842`, `gate-logs/C4-ci.log:126`).
- [ ] T5 Judgment — Add a C182 replay with an identical second copy of Y and assert exit 5 with staging unchanged. C182 currently succeeds with one Y, and C183 already refuses on the orphaned-row cell after an edit, so both can pass while G2 is skipped on replay (`docs/design/specs/review-file/v1.md:946`, `docs/design/specs/review-file/v1.md:1848`, `docs/design/specs/review-file/v1.md:1850`).
- [ ] Validation — fitness-to-purpose — Approve the operator contract for #32 and #194, especially whether one `x` may reject unresolved peers absent from the review. Those peers release claims and advance revisions even though the operator did not see them in that file (`docs/design/specs/review-file/v1.md:927`, `docs/design/specs/review-file/v1.md:1713`).
- [ ] The new `m` sub-case in C13 (`v1.md:1679`) can pass for the wrong reason. It marks "`m` on a candidate line of kind `m` under" `d3f1a8` in F6. But the same case says that whatever else F6 shows under an `unverified` row "is [#211][i211]'s", and E6 (`v1.md:1557-1590`) only shows `d3f1a8`'s candidate lines (Q, R) in F1, not in F6.
- [ ] C172's third variant (`v1.md:1838`) depends on a reading 0005 does not support. It has the user change the amounts of the two entries `0b1c2d` and `2d4f6a` wrote. It then says the rows "no longer hold each other", so `x` on `0b1c2d` rejects it alone, and G1 (`v1.md:927-935`) builds its group "as it stands then".
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/specs/review-file/v1.md)
- [ ] **There is no tracker record to check the brief against.** The bundle has only `brief.md` and `dependency-state.json`. `notes.json` and `sources/` are not there. So the problem statement ("R4's `unverified` cells are interim; R6/E4/G1 are deferred to #205") and the rulings it relies on ("v3 ruling", "ratified at v3", "v4's question 34", "v5 decision 2", "#211, finding 6") cannot be traced to any thread comment. All of these rulings are presented as settled, and the brief treats several of them as binding (for example the 112 `Match=repaired` cells being "not a stop"). A human should confirm that they come from #205/#210, or the planner should attach the thread.
- [ ] **The target source given for grounding is not the BASE the brief is written against.** `$PDCA_TARGET/docs/design/specs/review-file/v1.md` is 1333 lines long (the last link definition, `[i199]`, is at `:1333`). It still defers R4 completely: `:41-42` "This revision does not yet specify R4 … Both come with the next revision ([#199][i199])", `:639` "Specified in the next revision (#199)." It has **no** `#205`/`i205`/`interim` text at all. Every BASE line the brief cites (`:42`, `:775`, `:794`, `:844-847`, `:999`, `:1177`, `:1242`, `:1601`, `:2096-2101`, `:2134`) is therefore unverifiable from the source supplied. Two of them, `:2096-2101` and `:2134`, lie past the end of this file. The brief does say "Do finds them by text" and pins BASE to `956a92c`, which limits the damage. But the plan's line map was never checked against a tree a reviewer can see, so a human should confirm that `956a92c` resolves in the checkout Do will get.
- [ ] **The repo and branch target is inconsistent with the base.** The brief gives `Ralphovi/autobook @ main`, but the work is "built on `stack-base-tip` 956a92c, which folds #203's and #204's accepted patches", and the ordering note says "their PRs #207/#209 are open". `main` (the supplied target, above) does not contain R4 at all. A PR opened against `main` from this base will carry #203's and #204's unmerged diffs, or will not apply. `dependency-state.json` says 203 and 204 are `COMPLETE` as bundles, but that is not the same as merged to `main`. The brief should say whether the deliverable stacks on the #209 branch or waits for #207/#209 to merge.
- [ ] **The K4 "create with `m` → exit 5" ruling is attributed to §18.1, but §18.1's own text says the opposite.** 0005 §18.1 at `0005-beancount-ledger.md:3097-3098` reads: "an `m` on an `unverified` create **waits** until its write is verifiably gone". That is the "record and wait" reading. §10.3 at `:1648-1651` says any decision (`a`, `m`, `x`) on an `unverified` row "is staging-only … recorded before batch selection". Neither passage says "refuse with exit 5". The brief makes exit 5 normative and pushes the reading the text actually supports into an Open question ("R4 states the §18.1-over-§10.3 reading and opens an Open question naming the 'record and wait' alternative"). This conflicts with (O) ("no sentence … states an outcome the table covers"). It also conflicts with the brief's own invariant ("Every decision on an `unverified` row is staging-only"), because exit 5 records nothing. A human should confirm that v4's question 34 really settled this ruling against the plain text.
- [ ] **The scope claims one file but allows a second one.** In-scope says "(`v1.md` only)", yet the same list includes "a `docs/design/specs/README.md` row only if the status text changes". (C) lists no unchanged-guard for `README.md`, and none of the success criteria checks it. Either drop the conditional or add it to (C)/(P) with a concrete trigger. As written, whether a second file changes is left to Do's judgement.
- [ ] **Several of the success criteria are left to judgement.** The brief itself puts "the owned cells the pins do not name, G1 and E4" under "Left to judgement". The red→green checks (R), (K) and (P) only show that the interim markers are gone and that nine pins hold. They do not show that the rest of the 448 newly decided cells are correct. (7) "visibly synthetic" and (5) "at most one introductory paragraph" are also reviewer calls. This is acceptable for a docs-only change, but the human should know that most of the outcome-bearing content has no gate behind it.
- [ ] **The E4 setup cites the wrong line of §10.4.** The brief says the reachable setup is "the failed checks of `resolve --keep-current` (`0005:2213`…)". `:2213` only introduces `--keep-current`. The sentence that makes rows `unverified` on failed checks is at `0005-beancount-ledger.md:2226-2229` ("If they fail, every row of the batch becomes `unverified`"). That sentence is also missing from "Citations expected". The (8) anchor checker may accept either line, but the citation should point at the rule. The other 0005 anchors resolve: §10.3 `:1640-1676` and the S2 group text `:1654-1656`, §10.4 `:2237-2240`, and §18.1 `:3093-3098`.
- [ ] C1 Spec — Confirm prior art by affected path — the path-scoped history exposes only the harness snapshot, and the bundle has no record of a search of merged history and closed or rejected work for `docs/design/specs/review-file/v1.md:698`.
- [ ] C3 Change — Resolve the question numbering before stacking #211 — the brief identifies the create-plus-`m` ruling as question 34 and reserves question 33 for #211, while the patch assigns that ruling to 33 (`docs/design/specs/review-file/v1.md:854`, `docs/design/specs/review-file/v1.md:2161`).
- [ ] The binding checks are not part of the gate evidence. Re-run them before sign-off. The brief makes (T) `check-decision-table.py`, (R) `check-table-ownership.py --diff`, (K) `check-pinned-cells.py` and (8) `check-0005-anchors.py` the binding checks. None of them is a row in `check-gates.json`. Their only record is the builder's paste into `build-notes.md`, which I am not given. The scripts (`results/issue_199/…`, `results/issue_203/…`, `results/issue_198/…`) are not in this sandbox, so I could not reproduce the red on BASE (448 problems, five of nine pins failing) or the green. C4-verify is `unverifiable` (`gate-logs/C4-verify.log`, exit 77, no test shipped). `nox -s gate`/`docs` is green (`gate-logs/C4-ci.log`: 179 links, 0 broken), but it only checks links and the ADR index, not table ownership or pins. This is a missing toolchain, not a refutation, so this verdict is provisional. A sign-off that relies on (R)/(K) is relying on the builder's own report.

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
- Iteration delta (if iterating): Auto-iterate (round 2): rebuilding for the implementation-level findings — C4 Verification (red→green) — Confirm the nine authoritative pins and exact ownership precondition. Independent replay found zero interim cells and the frozen CI gate passed, but the brief's harness checkers and pin input were absent from the review bundle (`docs/design/specs/review-file/v1.md:842`, `gate-logs/C4-ci.log:126`).; T5 Judgment — Add a C182 replay with an identical second copy of Y and assert exit 5 with staging unchanged. C182 currently succeeds with one Y, and C183 already refuses on the orphaned-row cell after an edit, so both can pass while G2 is skipped on replay (`docs/design/specs/review-file/v1.md:946`, `docs/design/specs/review-file/v1.md:1848`, `docs/design/specs/review-file/v1.md:1850`).; The new `m` sub-case in C13 (`v1.md:1679`) can pass for the wrong reason. It marks "`m` on a candidate line of kind `m` under" `d3f1a8` in F6. But the same case says that whatever else F6 shows under an `unverified` row "is [#211][i211]'s", and E6 (`v1.md:1557-1590`) only shows `d3f1a8`'s candidate lines (Q, R) in F1, not in F6.. Deferred, not addressed here: 10 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-13

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 7 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
