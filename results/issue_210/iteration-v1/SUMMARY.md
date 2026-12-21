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

Settle the review-file decisions for `unverified` rows, specify atomic group rejection, and add U1 as the conformance example for staging-only decisions.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm prior art by affected path — the path-scoped history exposes only the harness snapshot, and the bundle has no record of a search of merged history and closed or rejected work for `docs/design/specs/review-file/v1.md:698`. |
| C2 Reproduction (red pre-fix) | PASS | Stashing exposed four interim rows covering 448 cells on the exact base blob, so the existing specification leaves reapproval and group rejection unresolved (`docs/design/specs/review-file/v1.md:844` on the base). |
| C3 Change | NEEDS-HUMAN | Resolve the question numbering before stacking #211 — the brief identifies the create-plus-`m` ruling as question 34 and reserves question 33 for #211, while the patch assigns that ruling to 33 (`docs/design/specs/review-file/v1.md:854`, `docs/design/specs/review-file/v1.md:2161`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Confirm the nine pinned outcomes and ownership precondition — the harness scripts and pin input were absent, so the independent red→green establishes 448→0 interim cells, scope preservation and heading resolution, with CI support from `gate-logs/C4-ci.log:112`. |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Make the C182 replay a staging-only reapproval with G2 validation — the no-op lets a repeated `m` bypass the live claim check even though §8.2 counts a repeated rebind as approval before application (`docs/design/specs/review-file/v1.md:851`, `docs/design/specs/review-file/v1.md:1845`, `docs/design/proposals/draft/0005-beancount-ledger.md:1473`). |
| T1 Structure | PASS | The row decision, file-level override and single staging transaction have explicit precedence, giving implementers a way to preserve any row refusal before rejection can release claims (`docs/design/specs/review-file/v1.md:715`, `docs/design/specs/review-file/v1.md:928`). |
| T2 Shape | PASS | Every owned input combination selects one decision row, the non-owned table rows and specs index match the base, and the sole draft-doc path agrees with the threat-model gate (`docs/design/specs/review-file/v1.md:807`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | This is draft specification text with synthetic conformance examples and no executable change (`docs/design/specs/review-file/v1.md:1265`, `docs/design/specs/review-file/v1.md:1456`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check, with the substantive audit owed at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Add a C47 variant with the peer absent from the review record — C47 leaves the peer in the review record, so a recorder that only visits listed rows could pass while leaving an unlisted peer's claim held (`docs/design/specs/review-file/v1.md:933`, `docs/design/specs/review-file/v1.md:1710`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm that a saved `x` may release claims for unresolved peers the user never saw in that review — the choice affects the reach of rejection and the revisions that invalidate older approvals (`docs/design/specs/review-file/v1.md:928`, `docs/design/proposals/draft/0005-beancount-ledger.md:1651`). |

The disposable checkout matched the patch's base and patched blobs. The independent table check found 448 singly covered owned cells on each side, with 448 interim cells on the base and zero after restoring the patch. It also checked that every non-owned table row and the specs index matched the base, that every cited table case existed, and that all 14 proposal heading anchors resolved. The prohibited-reference scan went from 16 matching lines to zero. The bundle lacks the original (T), (R), (K) and proposal-anchor checker scripts and #205's pin source. The independent checks therefore establish those specific results only.

The local `nox -s gate` rerun passed spelling and docs, including six docs-check tests and 179 relative links with zero broken. The local package installer could not supply `ruff`, `mypy`, `pytest` or `hatchling`. The frozen run completed all eight sessions and records 2,141 passing tests (`gate-logs/C4-ci.log:96`, `gate-logs/C4-ci.log:126`). The dedicated pytest verification recorded exit 77 because the patch ships no test, and the collection gate took its unchanged-input path (`gate-logs/C4-verify.log:10`, `gate-logs/C4-testenv-collect.log:10`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue_210 (docs: decide every `unverified` cell, G1, E4)

Lens: try to refute the red→green evidence and the fix. Only one file changed, `docs/design/specs/review-file/v1.md`. Line numbers below are from the patched target at `$PDCA_TARGET`.

## Evidence

- NEEDS-HUMAN [human] — The binding checks are not part of the gate evidence. Re-run them before sign-off. The brief makes (T) `check-decision-table.py`, (R) `check-table-ownership.py --diff`, (K) `check-pinned-cells.py` and (8) `check-0005-anchors.py` the binding checks. None of them is a row in `check-gates.json`. Their only record is the builder's paste into `build-notes.md`, which I am not given. The scripts (`results/issue_199/…`, `results/issue_203/…`, `results/issue_198/…`) are not in this sandbox, so I could not reproduce the red on BASE (448 problems, five of nine pins failing) or the green. C4-verify is `unverifiable` (`gate-logs/C4-verify.log`, exit 77, no test shipped). `nox -s gate`/`docs` is green (`gate-logs/C4-ci.log`: 179 links, 0 broken), but it only checks links and the ADR index, not table ownership or pins. This is a missing toolchain, not a refutation, so this verdict is provisional. A sign-off that relies on (R)/(K) is relying on the builder's own report.
  - What I could reproduce:
    - the (P) grep prints `0`;
    - `#211` appears only at `v1.md:1024`, `:1486`, `:1676` (C13) and the link definition `:2237`;
    - `git diff --stat` touches only `v1.md`, so the README is byte-identical;
    - the "never booked again" clause is gone (on BASE it was in the interim row at `:844`, not at the brief's `:775`, but it was found by text as the brief allows);
    - `[s182]` resolves to `0005:3402` (`#### 18.2 S2: the units side`).

## The fix

- NEEDS-HUMAN [impl] — The unverified rebind at `v1.md:857` (C181, `v1.md:1844`) moves the claim off the orphaned entry X' through a staging-only `decide`, and says nothing about X''s hard hold or the account's pause. 0005 `:1390-1398` says an entry claimed by an `unverified` row is a **hard hold**. "No approval over shown candidates … overrides it, until its conflict is resolved", and "an edit … never releases it".
  - After C181, `1c3e5a` claims Y. X' is only in `human_correction`, so G2 (`:941`ff., "a claim it releases is free") treats it as unclaimed.
  - **Concrete failing case:** after C181, a new −30,00 EUR line on `Aktiva:Bank:Waehrungskonto` whose create screen X' enters. 0005 requires it to queue on X''s hard hold, but the spec no longer names any `unverified` claim on X'.
  - The pause has the same gap. For an `approved` rebind it lasts "until a rebind passes apply or the row is rejected" (0005 `:1672-1673`). An `unverified` rebind never enters the write batch, so it never passes apply. C182's cell (`:851`) says "the pause stay[s]", but C181's cell, the one that creates the state, doesn't say how long the pause or the hold on X' lasts.
  - Fix: say in `:857` that the pause, and the hold on the former entry, last until `resolve` validates the row or it is rejected. Otherwise, justify releasing the hold.
- NEEDS-HUMAN [impl] — G1 (`v1.md:928-940`) doesn't say when "every unresolved row that `resolve` would decide together with it" is decided. G2 says it judges "under the writer lock … in the loaded ledger" (`:942-945`); G1 doesn't. No case covers a group that has changed since the review.
  - **Concrete case:** after U1 is written, the user edits the entry `2d4f6a` wrote to −64,40 EUR. Now only `0b1c2d`'s entry still enters `2d4f6a`'s screen: a one-way hold, not "rows that hold each other". U1 is then saved with `x` on `0b1c2d`.
  - The spec doesn't decide whether `2d4f6a` is rejected (exit 0 with both rows `rejected`, or only `0b1c2d`).
  - G1 also rejects "a row its review does not list" (`:933-934`), but nothing requires `decide` to report the rows G1 rejected that the file didn't mark `x`. Compare R4's "`decide` reports that the `?` … did not clear its match" (`:813`). The user can't see from the file which rows the `x` took.
  - Fix: add "under the writer lock, on the loaded ledger", a report line, and a case. Leave `resolve`'s grouping itself to 0005.
- NEEDS-HUMAN [impl] — C45's second half (`v1.md:1708`, "a reapproval … of the confirm of T") and C179 rely on a `held_match` that E4 (`:1456-1490`) never states.
  - Stage 1 decodes `a` as `confirm` only "where the row's `held_match` is `search`" (`:734-735`). Otherwise it is a `create` with Same `no`, which `:853` makes exit 5. So whether C45 accepts or refuses depends on `3b5d7f`'s `held_match` naming T's line with `search`.
  - That follows from R1's general rule (`:365-368`: MUST record `held_match` for every `search` match that a line stands for alone). But E4 doesn't cite it, while C13 states its row's `held_match` explicitly (`:1676`).
  - The brief says #210 "records no `held_match` claim for U1's rows", and what `review-file` records for an `unverified` row is #211's, so a reader can't tell whether C45 is safe from #211.
  - Fix: one clause in E4: "`3b5d7f`'s `held_match` names T's line with `search` (R1)", as C116 does for `b8d1c4`. If #211 is meant to own that too, C45's second half belongs to #211.
- Note, not a NEEDS-HUMAN item: the new Open question is numbered **33** (`v1.md:2161`, cited at `:854`). The brief calls it "v4's question 34" and lists "question 33" as #211's. Taking the next free number, as this patch does, is what the brief's scope list says. But #211's inputs use v4's numbering, and in that numbering "question 33" is a different question. #211's builder should renumber.

## Refutation attempts that failed

- **Table coverage.** I listed every `Status=unverified` cell: decision × Orphaned × Offer × Same × Edited, against the 18 new rows at `v1.md:844-861`. Every reachable cell has exactly one outcome. No reachable cell is missing, and no two rows overlap.
  - The `none`/Orphaned `yes` cells are either `unreachable` (`:856`) or absorbed by `any`, the same way the existing `pending`/`approved` rows handle them.
- **Brief's (S3) cells.** All present with the outcomes the brief rules:
  - K4: reapproval with Same `yes`; orphaned under Offer `other` → exit 5; `reject` → G1; `skip` → `no-op`; `keep`/`omitted` cites §10.3 only; create + `m` → exit 5 with question 33.
  - (e): only `x` goes with an edit (`:848`).
  - G1 F1/F2: C47 and C48.
  - The C141 analogue: C171.
- **Widened *Edited* vs the unchanged R3.** R3's "recorded as usual" (`:681`) sits in a rule that "does not apply to an `unverified` … row" (`:676-678`), so the two don't contradict each other.
- **C46 variant.** Leaving the row out is grounded in 0005 `:1195-1197` (the `open` directive of an unimported destination changed → left out and reported).
- **Invariant.** No new `unverified` cell sends anything to the write batch, and every recording cell says "nothing written to the ledger" or keeps the row `unverified`.
- **Fixtures.** The fixture is synthetic: the ULID is valid Crockford base32, the candidate IDs have consistent widths, and the merchant names are fictitious.
- **Rubric surfaces** (ledger writes, idempotency, double-booking, boundary, privacy): no new violation. `x` leaves the entry "as the user's" with nothing written, as 0005 `:2231-2233` says.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Advisory security review: issue_210 (review-file `unverified` rows, G1, E4)

Attacker-reachable inputs touched: none at the code level, because the patch only changes the design spec `docs/design/specs/review-file/v1.md`. `pipeline/review_file` is still a stub, so no parser, writer or staging code changes. As design text, the patch specifies how decisions in **the review file as handed back** (threat model, *Where untrusted input enters*, item 5) are decoded on `unverified` rows. Its cases also cover hand edits to matched entries (item 4, a save by the ledger's other writers). I reviewed that design for the threat model's properties.

## What I checked (no finding)

- **Nothing reaches the ledger from an `unverified` row.**
  - Every new `unverified` table row has one of these outcomes: `no-op`, `exit 5`, `unreachable`, a staging-only reapproval or rebind ("nothing is written to the ledger"), or `rejected` (`target/docs/design/specs/review-file/v1.md:842-859`).
  - R6 states the invariant outright: staging-only, never part of the write batch (`v1.md` R6 paragraph, citing 0005 §10.3 at `0005-beancount-ledger.md:1648-1660`).
  - Every case that touches the ledger requires it to stay byte-identical (C13, C44, C45, C47, C48, C181).
  - Result: no path to the Critical item "an entry is written that the user did not approve".
- **G1 group rejection (`v1.md:928-940`).**
  - Rejecting a member the review did not list is staging-only. It releases the claim and leaves the entry as the user's, so the ledger is unchanged.
  - Relinquishing the entry *narrows* what a later undo may remove. The High item "undo removes an entry relinquished to the user" is not reached.
  - G1 never lifts an `exit 5` (C171), and a `create`/`confirm`/`match` on a member refuses the whole file (C170). So one `x` cannot be combined with an approval of a group member, and no edit is half-applied.
  - The grouping follows 0005 §10.3 ("together, never one alone") and §10.4 (`0005:2235`). This is a 0005 design choice, not something the patch adds.
- **Orphaned and edited entries (item 4).**
  - A claim orphaned after the review was written refuses `a`/`m` (`v1.md` table row "the claim was orphaned after the review was written"; C180).
  - A rebind onto an entry edited since the review refuses the file (C183).
  - A different candidate under a held match refuses the file (C177, C184, C185).
  - This matches the High item "a chosen match is accepted although its entry no longer has the review fingerprint".
- **Edits on `unverified` rows.**
  - The widened *Edited* definition makes every typed-over account an edit on an `unverified` row. Only `x` may go with it, and the edit is not applied (C174-C176).
  - A typed-over destination therefore can never be recorded as an approval the review did not show.
- **`m` on an `unverified` create.** It exits 5 and records nothing (C13; Open question 33, `v1.md:2161`). No row is both matched and created, so this cannot lead to a double booking.
- **Review-file structure versus memo text.**
  - The patch adds no parsing rule.
  - E4's row and candidate lines use the existing ID-keyed format. Memos such as `MUSTERMARKT`, `ZETA MARKT` and `KAUF MUSTER ETF` sit only in the free-text column.
- **Privacy and fixtures (rubric *Privacy*).**
  - All E4 data is visibly synthetic: Muster/Zeta names, the placeholder ULID `01K1A2B3C4D5E6F7G8H9J0KMNP`, and made-up hex row IDs.
  - There is no IBAN, no real memo and no credential.
  - Account names appear only in the spec, not in any model-adapter payload.
- **Money.** No float is introduced. Amounts appear only as displayed review-file text (`-64,30 EUR`).
- **Gates.**
  - `check-gates.json` overall is `pass`, and `C4-ci` (`nox -s gate`, including docs) passes.
  - `T2-threat-model` reports "no security-relevant path touched", which is correct for a docs-only change to a component that is designed only.
  - `C4-verify` is unverifiable (no code, no test). That is expected and is not a security gap, because nothing executable changed.

## Findings

None. This patch introduces no attacker-reachable defect and widens no trust boundary. Whether G1's reach and the K4 `exit 5` match what 0005 intends is a question of how closely the spec follows 0005. That belongs to the reviewer and the human at sign-off, not to this security pass.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Confirm prior art by affected path — the path-scoped history exposes only the harness snapshot, and the bundle has no record of a search of merged history and closed or rejected work for `docs/design/specs/review-file/v1.md:698`.
- [ ] C3 Change — Resolve the question numbering before stacking #211 — the brief identifies the create-plus-`m` ruling as question 34 and reserves question 33 for #211, while the patch assigns that ruling to 33 (`docs/design/specs/review-file/v1.md:854`, `docs/design/specs/review-file/v1.md:2161`).
- [ ] C4 Verification (red→green) — Confirm the nine pinned outcomes and ownership precondition — the harness scripts and pin input were absent, so the independent red→green establishes 448→0 interim cells, scope preservation and heading resolution, with CI support from `gate-logs/C4-ci.log:112`.
- [ ] C5 Causal adequacy — Make the C182 replay a staging-only reapproval with G2 validation — the no-op lets a repeated `m` bypass the live claim check even though §8.2 counts a repeated rebind as approval before application (`docs/design/specs/review-file/v1.md:851`, `docs/design/specs/review-file/v1.md:1845`, `docs/design/proposals/draft/0005-beancount-ledger.md:1473`).
- [ ] T5 Judgment — Add a C47 variant with the peer absent from the review record — C47 leaves the peer in the review record, so a recorder that only visits listed rows could pass while leaving an unlisted peer's claim held (`docs/design/specs/review-file/v1.md:933`, `docs/design/specs/review-file/v1.md:1710`).
- [ ] Validation — fitness-to-purpose — Confirm that a saved `x` may release claims for unresolved peers the user never saw in that review — the choice affects the reach of rejection and the revisions that invalidate older approvals (`docs/design/specs/review-file/v1.md:928`, `docs/design/proposals/draft/0005-beancount-ledger.md:1651`).
- [ ] The binding checks are not part of the gate evidence. Re-run them before sign-off. The brief makes (T) `check-decision-table.py`, (R) `check-table-ownership.py --diff`, (K) `check-pinned-cells.py` and (8) `check-0005-anchors.py` the binding checks. None of them is a row in `check-gates.json`. Their only record is the builder's paste into `build-notes.md`, which I am not given. The scripts (`results/issue_199/…`, `results/issue_203/…`, `results/issue_198/…`) are not in this sandbox, so I could not reproduce the red on BASE (448 problems, five of nine pins failing) or the green. C4-verify is `unverifiable` (`gate-logs/C4-verify.log`, exit 77, no test shipped). `nox -s gate`/`docs` is green (`gate-logs/C4-ci.log`: 179 links, 0 broken), but it only checks links and the ADR index, not table ownership or pins. This is a missing toolchain, not a refutation, so this verdict is provisional. A sign-off that relies on (R)/(K) is relying on the builder's own report.
- [ ] The unverified rebind at `v1.md:857` (C181, `v1.md:1844`) moves the claim off the orphaned entry X' through a staging-only `decide`, and says nothing about X''s hard hold or the account's pause. 0005 `:1390-1398` says an entry claimed by an `unverified` row is a **hard hold**. "No approval over shown candidates … overrides it, until its conflict is resolved", and "an edit … never releases it".
- [ ] G1 (`v1.md:928-940`) doesn't say when "every unresolved row that `resolve` would decide together with it" is decided. G2 says it judges "under the writer lock … in the loaded ledger" (`:942-945`); G1 doesn't. No case covers a group that has changed since the review.
- [ ] C45's second half (`v1.md:1708`, "a reapproval … of the confirm of T") and C179 rely on a `held_match` that E4 (`:1456-1490`) never states.
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/specs/review-file/v1.md)
- [ ] **There is no tracker record to check the brief against.** The bundle has only `brief.md` and `dependency-state.json`. `notes.json` and `sources/` are not there. So the problem statement ("R4's `unverified` cells are interim; R6/E4/G1 are deferred to #205") and the rulings it relies on ("v3 ruling", "ratified at v3", "v4's question 34", "v5 decision 2", "#211, finding 6") cannot be traced to any thread comment. All of these rulings are presented as settled, and the brief treats several of them as binding (for example the 112 `Match=repaired` cells being "not a stop"). A human should confirm that they come from #205/#210, or the planner should attach the thread.
- [ ] **The target source given for grounding is not the BASE the brief is written against.** `$PDCA_TARGET/docs/design/specs/review-file/v1.md` is 1333 lines long (the last link definition, `[i199]`, is at `:1333`). It still defers R4 completely: `:41-42` "This revision does not yet specify R4 … Both come with the next revision ([#199][i199])", `:639` "Specified in the next revision (#199)." It has **no** `#205`/`i205`/`interim` text at all. Every BASE line the brief cites (`:42`, `:775`, `:794`, `:844-847`, `:999`, `:1177`, `:1242`, `:1601`, `:2096-2101`, `:2134`) is therefore unverifiable from the source supplied. Two of them, `:2096-2101` and `:2134`, lie past the end of this file. The brief does say "Do finds them by text" and pins BASE to `956a92c`, which limits the damage. But the plan's line map was never checked against a tree a reviewer can see, so a human should confirm that `956a92c` resolves in the checkout Do will get.
- [ ] **The repo and branch target is inconsistent with the base.** The brief gives `Ralphovi/autobook @ main`, but the work is "built on `stack-base-tip` 956a92c, which folds #203's and #204's accepted patches", and the ordering note says "their PRs #207/#209 are open". `main` (the supplied target, above) does not contain R4 at all. A PR opened against `main` from this base will carry #203's and #204's unmerged diffs, or will not apply. `dependency-state.json` says 203 and 204 are `COMPLETE` as bundles, but that is not the same as merged to `main`. The brief should say whether the deliverable stacks on the #209 branch or waits for #207/#209 to merge.
- [ ] **The K4 "create with `m` → exit 5" ruling is attributed to §18.1, but §18.1's own text says the opposite.** 0005 §18.1 at `0005-beancount-ledger.md:3097-3098` reads: "an `m` on an `unverified` create **waits** until its write is verifiably gone". That is the "record and wait" reading. §10.3 at `:1648-1651` says any decision (`a`, `m`, `x`) on an `unverified` row "is staging-only … recorded before batch selection". Neither passage says "refuse with exit 5". The brief makes exit 5 normative and pushes the reading the text actually supports into an Open question ("R4 states the §18.1-over-§10.3 reading and opens an Open question naming the 'record and wait' alternative"). This conflicts with (O) ("no sentence … states an outcome the table covers"). It also conflicts with the brief's own invariant ("Every decision on an `unverified` row is staging-only"), because exit 5 records nothing. A human should confirm that v4's question 34 really settled this ruling against the plain text.
- [ ] **The scope claims one file but allows a second one.** In-scope says "(`v1.md` only)", yet the same list includes "a `docs/design/specs/README.md` row only if the status text changes". (C) lists no unchanged-guard for `README.md`, and none of the success criteria checks it. Either drop the conditional or add it to (C)/(P) with a concrete trigger. As written, whether a second file changes is left to Do's judgement.
- [ ] **Several of the success criteria are left to judgement.** The brief itself puts "the owned cells the pins do not name, G1 and E4" under "Left to judgement". The red→green checks (R), (K) and (P) only show that the interim markers are gone and that nine pins hold. They do not show that the rest of the 448 newly decided cells are correct. (7) "visibly synthetic" and (5) "at most one introductory paragraph" are also reviewer calls. This is acceptable for a docs-only change, but the human should know that most of the outcome-bearing content has no gate behind it.
- [ ] **The E4 setup cites the wrong line of §10.4.** The brief says the reachable setup is "the failed checks of `resolve --keep-current` (`0005:2213`…)". `:2213` only introduces `--keep-current`. The sentence that makes rows `unverified` on failed checks is at `0005-beancount-ledger.md:2226-2229` ("If they fail, every row of the batch becomes `unverified`"). That sentence is also missing from "Citations expected". The (8) anchor checker may accept either line, but the citation should point at the rule. The other 0005 anchors resolve: §10.3 `:1640-1676` and the S2 group text `:1654-1656`, §10.4 `:2237-2240`, and §18.1 `:3093-3098`.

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
- Iteration delta (if iterating): Auto-iterate (round 1): rebuilding for the implementation-level findings — C4 Verification (red→green) — Confirm the nine pinned outcomes and ownership precondition — the harness scripts and pin input were absent, so the independent red→green establishes 448→0 interim cells, scope preservation and heading resolution, with CI support from `gate-logs/C4-ci.log:112`.; C5 Causal adequacy — Make the C182 replay a staging-only reapproval with G2 validation — the no-op lets a repeated `m` bypass the live claim check even though §8.2 counts a repeated rebind as approval before application (`docs/design/specs/review-file/v1.md:851`, `docs/design/specs/review-file/v1.md:1845`, `docs/design/proposals/draft/0005-beancount-ledger.md:1473`).; T5 Judgment — Add a C47 variant with the peer absent from the review record — C47 leaves the peer in the review record, so a recorder that only visits listed rows could pass while leaving an unlisted peer's claim held (`docs/design/specs/review-file/v1.md:933`, `docs/design/specs/review-file/v1.md:1710`).; The unverified rebind at `v1.md:857` (C181, `v1.md:1844`) moves the claim off the orphaned entry X' through a staging-only `decide`, and says nothing about X''s hard hold or the account's pause. 0005 `:1390-1398` says an entry claimed by an `unverified` row is a **hard hold**. "No approval over shown candidates … overrides it, until its conflict is resolved", and "an edit … never releases it".; G1 (`v1.md:928-940`) doesn't say when "every unresolved row that `resolve` would decide together with it" is decided. G2 says it judges "under the writer lock … in the loaded ledger" (`:942-945`); G1 doesn't. No case covers a group that has changed since the review.; C45's second half (`v1.md:1708`, "a reapproval … of the confirm of T") and C179 rely on a `held_match` that E4 (`:1456-1490`) never states.. Deferred, not addressed here: 10 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-13

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 7 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
