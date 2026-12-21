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
      must report only the 112 `Status=unverified, Match=repaired` cells
      (`interim: 3360 cells, 560 deferred to later children, 112 problems`, re-run at Plan
      2026-12-14). Those are not a stop (the human's ruling at #205's v3 sign-off,
      `results/issue_205/iteration-v3/SUMMARY.md:331`).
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
        rejected", `results/issue_205/iteration-v3/SUMMARY.md:331`, unchanged at #210's v3
        and v4 sign-offs). 0005's own text says that such an `m` "waits"
        (`0005:3097-3098`), so Do does not derive the ruling from it. R4 states the ruling
        as the §18.1-over-§10.3 reading, and Open question 34 records the rejected "record
        and wait" alternative for 0005's author. It does not leave the cell open. The exit
        5 records nothing, so the invariant below holds;
      - `match`/`confirm` with `Same = no` on a row holding a match → exit 5;
      - the orphan rebind mirrors #204's repair, but the row stays `unverified`.
    - **(e), `Edited = yes`:** `reject` records; everything else is exit 5, including an
      expense-to-expense edit with `s`. The *Edited* column definition is widened for
      `unverified` rows, as ratified at #205's v3.
    - **G1:**
      - The rejection reaches every unresolved row that `resolve` decides with it, an
        omitted one included. The S2 group is stated in §10.3's own words
        (`0005:1654-1656`). This child adds **no** S2 case (#211, finding 6).
      - G1 is the step-4 override that (O) exempts, and both the precedence sentence and
        G1 say so.
      - A `create`/`confirm`/`match` on a group member in the same file → exit 5. G1
        never lifts an `exit 5`.
      - Cases:
        - F1: exit 0, every member `rejected` with a new revision and its claim
          released;
        - F2: exit 3.
        - The ledger stays byte-identical in both.
    - **(G1-R) G1's reach through an entry that can no longer be located (D1, settled at
      this re-plan).** v4's G1 says such an entry "holds every `unverified` row", across
      every account (v4 `v1.md:953-955`). That contradicts v4's own C184. Replace it as
      follows:
      - **Which entries are "no longer located".** An entry that can no longer be located
        is one whose identity no longer resolves in the loaded ledger:
        - a hand-written matched entry whose claim is orphaned, because an edit changed
          its content hash. 0005: "Autobook cannot tell which entry the edited one is"
          (`0005:1420-1422`);
        - an entry Autobook wrote whose `autobook-id` was removed or changed;
        - a deleted entry.
      - **The edited class is narrower.** It is only an entry Autobook wrote that is still
        found by its `autobook-id` but differs from what staging recorded. v4's
        parenthetical that lists "a matched entry whose claim is orphaned" as edited
        (v4 `v1.md:948-949`) moves to the unlocatable class.
      - **Reach.** An entry that can no longer be located holds every `unverified` row
        whose source account is an account the entry posted to when its row wrote or
        matched it, as the row's kept check inputs record it (`0005:2219-2221`; question
        35's assumption). It does not hold every `unverified` row of the book.
      - **Sources for the reach**, each cited where G1 states it:
        - claims are per source account (`0005:1400-1416`);
        - a transfer's first side posts in A and in B, and the second side in B waits on
          it (`0005:1390-1393`, `0005:1413-1416`). So B is in the reach;
        - an orphan pauses matching in **its source account** (`0005:1420-1424`,
          `0005:1489-1490`).
      - **Open question 36 records the reach** as v1's reading of §8.2's "every possible
        counterpart waits" (`0005:1396-1398`), which leaves the footprint to the recovery
        specification. The recovery specification can widen it.
      - **E4** names the account of X's and Y's other posting. It is an account that is no
        source of any E4 row (for example an expense account).
      - **C184** keeps its outcome: `x` on `1c3e5a` → `rejected`, its claims on Y' and X'
        released, and matching in `Aktiva:Bank:Waehrungskonto` resumes. Its expected
        column says why G1 takes `1c3e5a` alone: X' and Y' can no longer be located, and
        no other `unverified` row of E4 has `Aktiva:Bank:Waehrungskonto` or that other
        account as its source account.
        - **The expected column also says that this exit 0 rests on question 36's
          reading of the footprint.** The recovery specification owns that footprint
          (`0005:2254-2255`). If it widens the footprint, C184's exit 0 is revised with
          it. This is the plan review's option (a). It follows the human's re-plan ruling
          (D1 → reach A′), which made the reach v1's reading rather than leaving it
          unsettled. Question 36 cross-references C184 by number.
      - **A new variant inside C184's row tests the reach in the other direction.** It is
        named "C184, with a second row". E4's batch also holds a second `unverified` row of
        `Aktiva:Bank:Waehrungskonto`, a create in X's currency that holds no match, and H is saved with `x` on
        `1c3e5a`. Expected: exit 5 (G1), with nothing recorded.
        - **The reason, as the expected column states it.** The second create does
          not belong to `1c3e5a`'s group. 0005 makes rows a group only where they hold
          each other (`0005:2234-2235`). X' (claimed by `1c3e5a`, no longer located)
          holds the second create, but the create does not hold `1c3e5a`. The link runs
          in one direction only. That is v4's G1 refusal clause "by a hard hold in one
          direction only" (v4 `v1.md:945-946`), kept unchanged.
        - 0005 does not say whether rejecting `1c3e5a` may release that hold while the
          create stays `unverified`. So G1 refuses rather than guesses. It does not take
          the create, and it does not reject `1c3e5a` alone. The anchors cited where G1
          states this:
          - a hard hold lasts "until its conflict is resolved", and while the entry
            cannot be located "every possible counterpart waits for an attended
            resolution" (`0005:1390-1398`);
          - 0005's general rule "Ambiguous or absent → queue. Never guess."
            (`0005:1370`).
        - The variant tests the refusal, not group membership.
    - **(D3) C172's both-edited variant: confirmed as v4 wrote it.** The user edits the
      entries of both `0b1c2d` and `2d4f6a`, so that, as they stand, neither holds the
      other. Then `x` on `0b1c2d` → exit 5 (G1), and nothing is recorded.
      - The reason: an edit never releases a hard hold (`0005:1395-1396`). Only an entry
        unedited since its row wrote it pairs two rows, so G1 neither takes the second row
        nor rejects the first alone.
      - Question 36 names this case explicitly, beside the one-way variant (one entry
        edited), which also stays exit 5.
      - G1 still does not pair rows through an edited entry. Neither variant is exit 0.
    - **(G1-P) One principle for (D3) and (G1-R).** G1 and question 36 both state it in
      one sentence: *an entry that was edited, or can no longer be located, never pairs
      two rows into a group; where it links a row G1 takes to an `unverified` row G1
      does not take, it only makes G1 refuse the file (exit 5).*
      - (D3) applies the principle to edited entries, and (G1-R)'s reach defines which
        rows an unlocatable entry links. Neither adds a row to G1's group.
      - Only an entry unedited since its row wrote or matched it pairs rows (v4
        `v1.md:936`).
      - The principle changes no outcome in v4 or in this brief. It is wording that
        G1's refusal clause and question 36 share.
    - **(T5) Two named variants**, written inside the existing rows: C187 onwards is #211's,
      and C44–C48 and C170–C186 are all in use. Each variant is named in its row ("C179,
      stale confirm"; "C172, chain"). E4's case-range sentence needs no change **beyond
      v4's result**. On BASE (`v1.md:1241-1243`) it still names #205 and "C170 to C199".
      v4 already rewrote it (v4 `v1.md:1295`) to "C13, C44 to C48 and C170 to C186",
      with no #205 reference and C187 onwards left to #211. Do keeps v4's wording, and
      (P) and the C187+ split still require it:
      - **C179, stale confirm.**
        1. A review W1 of E4's rows is written while T is still `3b5d7f`'s `search`
           match. Its review record holds for `3b5d7f` the `held_match`
           `{"line": "m4c6e8a0d2f35", "match_source": "search"}`.
        2. U1 is then saved with `m` on T, and that is recorded. `match_source` is now
           `chosen`.
        3. W1 is saved with `a` on `3b5d7f`, while T is unchanged.
        - Expected: W1's `a` decodes as `confirm` of T (R4, stage 1). The live
          `match_source` is `chosen`, so `Same = no` → exit 5, staging unchanged, and the
          ledger byte-identical. The variant shows the `confirm` half of `Same = no`
          without relying on an orphan.
      - **C172, chain.** A variant setup of E4 in which three rows replace `0b1c2d` and
        `2d4f6a`:
        - the setup: three unchanged creates of `Aktiva:Bank:Haushaltskonto` in one batch,
          each −64,30 EUR to `Ausgaben:Lebensmittel`, dated 2026-09-01, 2026-09-05 and
          2026-09-09;
        - why they form a chain: a create's candidate screen is the source-account
          search "within ±5 days" (`0005:1361-1365`), and it uses the evidence claim
          filter. Only a validated claim hides an entry there, and an `unverified` claim
          is a hard hold (`0005:1383-1388`, `0005:1764-1769`). So the entry each row
          wrote (−64,30 EUR in `Aktiva:Bank:Haushaltskonto`) enters the screen of every
          row within 5 days of it. 09-01 and 09-05 hold each other, and so do 09-05 and
          09-09 (4 days apart). 09-01 and 09-09 do not, because they are 8 days apart.
          BASE `v1.md:1238` (*Conformance*) restates the ±5-day window;
        - the input: a review of that batch, its rows at `?`, saved with `x` on the 09-01
          row only. As BASE `v1.md:1239-1240` requires, every entry a row's screens find
          is shown under that row as a candidate line marked `-`, as in U1:
          - under 09-01: the entry 09-05 wrote;
          - under 09-05: the entries 09-01 and 09-09 wrote;
          - under 09-09: the entry 09-05 wrote;
        - expected: exit 0, all three rows `rejected` with a new revision and their claims
          released, in one staging transaction. `decide` reports the two rows the file did
          not mark `x`, and the ledger is byte-identical. The variant shows that G1 follows
          pairs from row to row (transitively), not just to the immediate peer.
    - **E4, U1 only:**
      - The reachable setup is the failed checks of `resolve --keep-current`: "If they
        fail, every row of the batch becomes `unverified`" (`0005:2226-2227`; the command
        is introduced at `:2213`). This is v5 decision 2 of #205's tracker body
        (`results/issue_205/notes.json`).
      - U1 is given as written: every row line `?` and every candidate line `-` (no
        judgement is recorded, so R5 writes no `u`). That no row of U1 is pre-marked
        follows from #211's rule (a row that `resolve` has just left `unverified` is not
        pre-marked). #210 states it as the shown fixture, not as a rule, and records no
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
      (found on BASE by its text; it is only at BASE `:844`, the `keep`/`omitted`
      interim row, which (R) covers. Earlier briefs said "`:775` region", which was
      wrong).
    - `build-notes.md` lists each amendment.
  - **(Q) Open questions.** This child's questions are **34, 35 and 36**. Question 33 is
    #211's, so #210 leaves that number unused (as v4 did). After this re-plan:
    - 34 records the create-plus-`m` ruling;
    - 35 records the claim that an `unverified` row keeps;
    - 36 records G1's reading, including (G1-R)'s reach and (D3)'s both-edited case.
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
      `git -C ../autobook show 956a92c:docs/design/specs/review-file/v1.md`) are:
      - `:42` (R6 intro);
      - `:794` (*Table format* interim note);
      - the four interim rows `:844-847`;
      - `:999` (pre-mark; re-pointed);
      - `:1177` (R6);
      - `:1242` (*Conformance* case ranges);
      - C13 `:1601` (re-pointed parenthetical);
      - the interim Open question `:2096-2101`;
      - the `[i205]` definition `:2134`.
    - Do finds them by text. If BASE has any other deferral to #205, Do stops and reports
      it.
  - **(O)** No sentence this patch adds states an outcome the table covers. Every
    unamended #198, #203 or #204 rule is cited by rule ID, never by issue number. The only
    override is the step-4 file-level rule G1.
  - **(C) Unchanged:**
    - R1, R2, R3, R5, R6-FX/no-create, *Conventions*, G2, G3, every BASE case except C13,
      and every table row outside (R).
    - The R4 prose changes only in:
      - the G1 statement;
      - the precedence sentence naming G1;
      - the *Edited* definition;
      - the *Table format* interim note;
      - the re-pointed `:999` deferral.
    - `build-notes.md` lists each changed sentence with its BASE line.
    - `docs/design/specs/README.md` is byte-identical to BASE. Its row for this spec
      (`| Review file | v1 | draft | … |`, BASE `:20`) has no text this child changes.
  - **(6)** `nox -s gate` passes, including `nox -s docs`.
  - **(7)** Every fixture is visibly synthetic.
  - **(8)** `python3 -I results/issue_198/check-0005-anchors.py <target>/docs/design/specs/review-file/v1.md <target>/docs/design/proposals/draft/0005-beancount-ledger.md`
    exits 0.
  - **(5)** R6-`unverified` is at most one introductory paragraph that points to the rows.
  - **(E) Recorded evidence.** Do writes `checker-outputs.txt` in the bundle directory,
    beside `build-notes.md`, replacing the file that is there.
    - Each block of the file holds the exact command, its full stdout, and `exit N`.
    - It holds:
      - the precondition on BASE;
      - (T), (R), (K) and (8) on BASE plus the patch;
      - (R) and (K) on BASE against itself (the red);
      - the (P) grep on both trees;
      - `grep -c interim` on the table rows;
      - the #211-reference listing.
    - The file is evidence, never edited by hand.
- Repo + branch target: Ralphovi/autobook @ main (built on `stack-base-tip` 956a92c,
  which folds #203's and #204's accepted patches).
  - `956a92c` resolves in `../autobook` on `pdca-integration/main-r746277a58d04`
    (re-checked 2026-12-14). `main` (`d67b8f3`) does not have R4 yet, so Do never builds
    on `main`.
  - The PR targets `main` and is stacked the way #209 is. It carries #207's and #209's
    commits under this child's own, and its body says they merge first: #207, then #209,
    then this one. It never merges ahead of them.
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

Settle the review-file v1 decisions for `unverified` rows, define G1 group rejection, and cover both with the synthetic E4 review and conformance cases.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines a staging-only decision contract for #32 and #194 and leaves the remaining rendering rules to #211. It records a prior-art search by the affected path across merged history and closed work. `docs/design/specs/review-file/v1.md:1251`, `brief.md:427`. |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, the stacked base expanded to 448 interim `unverified` cells and 32 matches for retired references. The other 112 owned cells were the pre-existing unreachable `repaired` combinations. `docs/design/specs/review-file/v1.md:842`, `docs/design/specs/review-file/v1.md:871`. |
| C3 Change | PASS | The patch stays in v1, changes no out-of-slice table outcome, changes only C13 among existing cases, and uses the assigned case numbers and #211 deferral sites. `docs/design/specs/review-file/v1.md:1073`, `docs/design/specs/review-file/v1.md:1317`, `docs/design/specs/review-file/v1.md:1728`. |
| C4 Verification (red→green) | NEEDS-HUMAN | Confirm the prescribed checker results at sign-off, especially the nine issue #205 pins. The checker scripts and `checker-outputs.txt` were absent from the review bundle, so the independent red→green covers table ownership and retired references and the frozen nox gate covers repository checks. `brief.md:269`, `brief.md:305`, `gate-logs/C4-ci.log:125`. |
| C5 Causal adequacy | NEEDS-HUMAN | Confirm the recovery contract retains both the original claim and the original posting accounts after a rebind. That evidence determines whether G1 can release both claims safely and whether C184 may reject one row by itself. `docs/design/specs/review-file/v1.md:856`, `docs/design/specs/review-file/v1.md:973`, `docs/design/specs/review-file/v1.md:1899`, `docs/design/proposals/draft/0005-beancount-ledger.md:2248`. |
| T1 Structure | PASS | The decide table remains exhaustive with 3,360 cells, no gaps and no overlaps. G1 is the sole file-level outcome override, and all 14 proposal section anchors resolve. `docs/design/specs/review-file/v1.md:720`, `docs/design/specs/review-file/v1.md:807`, `docs/design/specs/review-file/v1.md:2318`. |
| T2 Shape | PASS | The change is confined to the specification and synthetic examples. The threat-model scanner reports no security-relevant path touched. `docs/design/specs/review-file/v1.md:1314`, `gate-logs/T2-threat-model.log:10`. |
| T3 Runtime | N/A | This is a specification change, with implementation and runtime conformance tests assigned to later work. `docs/design/specs/review-file/v1.md:1311`, `gate-logs/C4-verify.log:10`. |
| T4 Contribution | N/A | The PR description is drafted after Check. The contribution gate re-runs its substantive audit at publish. `gate-logs/T4-contribution.log:10`. |
| T5 Judgment | PASS | C179 reaches exit 5 after W1 still decodes a confirm against a live chosen match. C172's four-day links require transitive rejection, and its both-edited variant preserves the old holds and refuses. `docs/design/specs/review-file/v1.md:852`, `docs/design/specs/review-file/v1.md:964`, `docs/design/specs/review-file/v1.md:1887`, `docs/design/specs/review-file/v1.md:1894`. |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm this draft is ready to guide the renderer and parser: an `x` may reject omitted rows in a known group, and an uncertain link refuses the whole file for attended resolution. `docs/design/specs/review-file/v1.md:927`, `docs/design/specs/review-file/v1.md:943`, `docs/design/specs/review-file/v1.md:1762`. |

After restoring the patch, the independent table expansion found 448 changed outcomes, zero interim cells, zero changes outside the owned slice, and zero retired references. A separate anchor scan found all 14 proposal headings. The patched target passed `nox -s docs` and `typos` locally. Package installation stopped the local full-gate rerun at setup. The frozen run completed all eight sessions and reports 2,141 passing tests, one GnuCash import skip and 15 deselections. The bundle pytest gate is inapplicable to this docs-only change, and test-environment collection was inapplicable because no dependency, test module or test-environment file changed. `gate-logs/C4-ci.log:94`, `gate-logs/C4-ci.log:126`, `gate-logs/C4-verify.log:10`, `gate-logs/C4-testenv-collect.log:10`.

The local path history contains the synthetic snapshot of stacked base `956a92c`. The round brief supplies the record of merged and closed work for that path and the prerequisite merge order. `brief.md:317`, `brief.md:427`.

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue_210 (unverified cells, G1, E4)

Lens: try to show that the red→green evidence is wrong and that the reviewer was misled. All `path:line` citations are against the patched target at `$PDCA_TARGET` (`docs/design/specs/review-file/v1.md`, shortened to `v1.md`; 0005 is `docs/design/proposals/draft/0005-beancount-ledger.md`).

## Evidence

- NEEDS-HUMAN [human] — **The binding red→green proof could not be reproduced here, so this verdict is provisional.** The fix is docs-only. `gate-logs/C4-verify.log` is `exit 77 / unverifiable` because the patch ships no test. `gate-logs/C4-ci.log` shows only that `nox -s gate` passed, `docs` included. The checks that actually bind the outcome are (T), (R), (K) and (8). They are harness scripts, and neither they nor `checker-outputs.txt` are in this sandbox. So the claims "(T) 3360 cells, 0 uncovered" and "(K) 9/9" cannot be checked here. That a gate is missing is not evidence that the fix is wrong. The human's deterministic re-run at sign-off is the only proof. What I could re-run on the patched tree passed:
  - the (P) grep prints `0`;
  - `#211`/`i211` appears only at `v1.md:1073`, `v1.md:1538`, `v1.md:1728` and the link definition `v1.md:2342`, which is the brief's allowed set;
  - the `[s182]` anchor resolves to the heading at 0005:3402.

## Fix: concrete cases tried

- NEEDS-HUMAN [impl] — **Nothing the spec names records the posting accounts of Y, so C184's exit 0 lacks a source.**
  - **What G1 promises.** G1's reach for an entry that can no longer be located (`v1.md:973-976`) is every row whose source account is one the entry posted to "when its row wrote or matched it, as the approval evidence and check inputs that staging keeps with that row record it ([§10.4])". In 0005 those are the evidence and inputs "the journal held" (0005:2219-2221), recorded when the batch was applied.
  - **Where that fails.** In C184 (`v1.md:1899`), `1c3e5a`'s claim on Y comes from C181's **staging-only rebind**, recorded *after* `resolve` left the row `unverified`. The journal never held Y. The rebind cell (`v1.md:856`) records only `matched_entry`, `match_source`, `human_correction` and the approval, not Y's postings. Question 35 (`v1.md:2226-2237`) assumes only that the *claim* survives.
  - **Failing case.** Take C184, but at the time of the rebind Y's other posting is to `Aktiva:Bank:Haushaltskonto` rather than `Ausgaben:Lebensmittel`. Y' then reaches `0b1c2d` and `2d4f6a`, and `x` must exit 5. As written, the spec cannot tell this case apart from C184, because the data that decides it is recorded nowhere the spec names. Under the spec's own "never guess" rule (0005:1370), the result should be a refusal, not the exit 0 C184 gives.
  - **Fix.** Make question 35 (or the rebind cell) state that the evidence kept with an `unverified` row also records the posting accounts of an entry rebound while the row is `unverified`, as a v1 assumption the recovery specification can revise. Alternatively, have G1's reach cite the review record that showed Y's line. This is a wording fix and changes no outcome.

- NEEDS-HUMAN [impl] — **U1 drops candidate lines that both the *Conformance* rule and the C172 chain variant require.**
  - **The rule.** *Conformance* says "within an example, every entry a row's screens find is shown under that row" (`v1.md:1316-1317`). E4 itself says that the entry each of `0b1c2d` and `2d4f6a` wrote "is a candidate of the other" (`v1.md:1521`).
  - **The gap.** U1 (`v1.md:1535-1538` and its block) shows no candidate line under either row. It says it shows "only the candidate lines the cases mark".
  - **The contradiction.** The C172 chain variant (`v1.md:1887`) uses a review "written as U1 is" that *does* show the unmarked `-` lines of the same kind. C13 (`v1.md:1728`) also shows R under an `unverified` row. So, within one example, the spec both shows and hides these lines, and the chain and C13 make claims about rendering an `unverified` row, which U1 calls #211's.
  - **Effect.** No `decide` outcome changes, because G1 judges the live ledger (`v1.md:936-938`).
  - **Fix.** Either add the two mutual candidate lines to U1, or narrow the *Conformance* sentence for `unverified` rows and phrase the chain's and C13's lines as case data.

## Refutations tried that did not hold

- **C179, stale confirm (`v1.md:1894`).** I tried to make W1 exit 3 instead of 5. That would need U1's reapproval to bump the row's revision. In 0005 the revision moves only on a re-proposal, a rejection or `resolve` (0005:1640-1641, 2229-2232), so W1 stays current. The cell for `chosen` / `confirm` / `Same = no` (`v1.md:852`) then gives exit 5. **Holds.**
- **C172's one-way and both-edited variants against G1's edited-entry rule (`v1.md:960-963`).**
  - "An edit never releases a hard hold" means the edited entries still hold each other.
  - The pairing clause (`v1.md:935-936`) excludes edited entries from pairing.
  - Refusal bullet 2 (`v1.md:944-945`) then gives exit 5.

  The variants are consistent, and so is removing an `autobook-id` instead of editing (the unlocatable class gives exit 5 the same way). **Holds.**
- **C184 with a second row (`v1.md:1899`).** `5e7a9c` (−12,00 EUR, 2026-09-20) is held by X' and Y' only through the unlocatable reach. Its own entry is no hard hold on `1c3e5a`, which is a match row and does not screen it. So the one-way refusal applies, and it does not overreach. **Holds.**
- **Trade-with-settlement groups.** I asked whether C173's `x` on `3b5d7f` alone breaks §10.4's "a trade with its settlement rows" (0005:2234). Trade groups are S2 (0005:3476-3479), and E4 has no S2 row. **Not a defect** within this scope.
- **Table spot-checks.** I walked the cells for the orphan offer, `Same` and `Edited` (`v1.md:842-858`) through C13, C171, C175, C180, C183, C185 and C186. Each case lands on exactly one cell, and the outcomes match. I found no overlap or gap by hand (full coverage is (T)'s job; see the first bullet).
- **Rubric surfaces.** No decision on an `unverified` row reaches the write batch. Every case leaves the ledger byte-identical or "as the user left it". No refusal records anything. No write, ID or document surface is touched. **Nothing found.**
- **Minor, not escalated.** The brief asks that G1 and the precedence sentence call G1 the "step-4" override. The spec has no step numbering: it places G1 in stage 2 and calls it "the one rule here that overrides an outcome of the decide table" (`v1.md:719-722`), which carries the same meaning.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Advisory security review — review-file-unverified-decide-and-g1 (#210)

Attacker-reachable inputs this diff touches: **none in code**. The patch changes only `docs/design/specs/review-file/v1.md`. It is design text for the review file, which the threat model lists as "designed only; `pipeline/review_file` is a stub" (`.oss-scanner/threat_model.md:401`). No parser, decoder or writer changes, so nothing an attacker controls reaches new code. The T2 gate agrees (`gate-logs/T2-threat-model.log`: "no security-relevant path touched").

The spec does set future behaviour for an untrusted input, though: the review file as handed back (threat model, *Where untrusted input enters*, item 5). So I checked the design against the threat model's *What must hold* list and severity scale.

What I checked, and why none of it is a finding:

- **No ledger write from any `unverified` decision.** Every new `unverified` cell in the decide table records only to staging, or ends in exit 5 or a no-op. Each one says "nothing is written to the ledger" (`docs/design/specs/review-file/v1.md:846-859`; R6 at `:1251-1255`: "staging-only and never part of the write batch"). The cases say "the ledger is byte-identical" (C44–C48, C170–C186). No path writes an entry the user did not approve, so the Critical "entry written that the user did not approve" does not apply.
- **G1 rejects rows the file does not mark `x`** (`:927-989`; C47 at `:1762`). This follows 0005 §10.3 ("rejects the group's unresolved rows together, never one alone"). It changes staging only, `decide` reports each extra rejection, and the entry is "left as the user's". Effect on undo: a relinquished entry is one undo must *not* remove, and the threat model's High is undo removing such an entry. G1 makes undo more conservative, not less. Every case the spec leaves undecided (a one-way hold, an edited or unlocatable entry, a hold across batches) refuses the file with exit 5 rather than guess (`:944-960`; question 36 at `:2238`). That is a fail-closed default.
- **Memo text forging or shifting a row (item 5).** The new cells decide by row ID and decoded decision. G1 finds its group "under the writer lock, in the loaded ledger" from claims and hard holds, never from row text (`:937-940`). Nothing in the diff lets text in the file choose a row or a group.
- **Editing an `unverified` row is tightened.** Every typed-over account on an `unverified` row is now Edited=`yes` (`docs/design/specs/review-file/v1.md:785-789`). Every decision other than `x` that comes with an edit exits 5 (`:846`). That closes a way for a "no search changes" edit to ride a reapproval.
- **Claims and double-booking.** A rebind on an `unverified` row keeps the old claim as a hard hold beside the new one (C181; decide table `v1.md:856`). A rejection releases claims through the same path as any other rejection, and G2 still checks every `match` and `confirm` claim. A claim cannot be dropped early enough to let one entry be matched twice.
- **Privacy and fixtures.** E4 and the new cases use only synthetic data: `MUSTERMARKT`, `Zeta Markt`, `Muster ETF`, fake account names and hex IDs. There is no IBAN, no real memo, no document or correspondent name, and no credential. Amounts are shown as decimal-comma display text only; there is no float or rules-file `value:`.
- **The patch's own test.** C4-verify is `unverifiable` because the patch ships no test (`gate-logs/C4-verify.log`). For a design-only change that is expected. The hostile cases a future implementation must cover are already written into the spec as conformance cases: forged or omitted rows (C47), an `x` contradicted by `a` (C170), an edit alongside `x` (C171, C176), and stale reviews (C48, C179). That is no gap for this diff.

**No findings.**

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C4 Verification (red→green) — Confirm the prescribed checker results at sign-off, especially the nine issue #205 pins. The checker scripts and `checker-outputs.txt` were absent from the review bundle, so the independent red→green covers table ownership and retired references and the frozen nox gate covers repository checks. `brief.md:269`, `brief.md:305`, `gate-logs/C4-ci.log:125`.
- [ ] C5 Causal adequacy — Confirm the recovery contract retains both the original claim and the original posting accounts after a rebind. That evidence determines whether G1 can release both claims safely and whether C184 may reject one row by itself. `docs/design/specs/review-file/v1.md:856`, `docs/design/specs/review-file/v1.md:973`, `docs/design/specs/review-file/v1.md:1899`, `docs/design/proposals/draft/0005-beancount-ledger.md:2248`.
- [ ] Validation — fitness-to-purpose — Confirm this draft is ready to guide the renderer and parser: an `x` may reject omitted rows in a known group, and an uncertain link refuses the whole file for attended resolution. `docs/design/specs/review-file/v1.md:927`, `docs/design/specs/review-file/v1.md:943`, `docs/design/specs/review-file/v1.md:1762`.
- [ ] **The binding red→green proof could not be reproduced here, so this verdict is provisional.** The fix is docs-only. `gate-logs/C4-verify.log` is `exit 77 / unverifiable` because the patch ships no test. `gate-logs/C4-ci.log` shows only that `nox -s gate` passed, `docs` included. The checks that actually bind the outcome are (T), (R), (K) and (8). They are harness scripts, and neither they nor `checker-outputs.txt` are in this sandbox. So the claims "(T) 3360 cells, 0 uncovered" and "(K) 9/9" cannot be checked here. That a gate is missing is not evidence that the fix is wrong. The human's deterministic re-run at sign-off is the only proof. What I could re-run on the patched tree passed:
- [ ] **Nothing the spec names records the posting accounts of Y, so C184's exit 0 lacks a source.**
- [ ] **U1 drops candidate lines that both the *Conformance* rule and the C172 chain variant require.**
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/specs/review-file/v1.md)
- [ ] **(G1-R) settles, in a conformance case, something 0005 gives to another spec.** 0005 leaves "the footprints a hard hold covers when a write or a match is edited or can no longer be located" to the recovery specification (`0005:2254-2255`; also `0005:1396-1398`: "every possible counterpart waits … (the footprints it covers: the recovery specification, §10.4)"). The brief narrows that footprint to "the accounts the entry posted to". It then ties two outcomes to this reading: C184 gives exit 0, and "C184, with a second row" gives exit 5. It also says "The recovery specification can widen it" (brief l.103). If that spec widens the footprint, C184's exit 0 becomes wrong. The conformance suite would then pin a result that 0005 says is not this spec's to decide, and Question 36 only records it. The human should rule on one of two options. (a) Accept that a conformance case can depend on an open question, and have C184's expected column say so. (b) Keep C184 limited to what holds under any footprint, i.e. the second-row variant giving exit 5 (refuse), and do not assert exit 0 for a reach 0005 has not fixed.
- [ ] **The exit 5 in "C184, with a second row" treats a one-way hold as group membership, and the brief cites no 0005 text for that.** 0005 makes rows a must-move-together group only when they "hold each other" (`0005:2234-2235`). §10.3 makes `x` group-aware only for S2 trade groups (`0005:1654-1656`). In the variant, X' (claimed by `1c3e5a`) holds the second create, but the create does not hold `1c3e5a`. Rejecting `1c3e5a` would release that hold, not split a pair. The brief's falsifiability line (l.249-251: "one that is too narrow fails the second") assumes this exit 5 is right, so the variant cannot catch a G1 that is too wide in this direction. The brief should give the reason directly: G1 refuses because it cannot tell the group (the Invariant's "refused rather than guessed"), not because the create belongs to the group. It should also cite where 0005 supports refusing. Otherwise the reviewer has to judge the case with no anchor.
- [ ] **(D3) and (G1-R) use opposite rules for whether a changed entry can link rows, and Question 36 has to explain both.** (D3) says "Only an entry unedited since its row wrote it pairs two rows" (l.118-120). (G1-R) has an entry that can no longer be located, which may be an edited hand-written match (l.82-84), reach other rows through account footprints (l.91-94). Both give exit 5, so the cases agree. But the brief does not state the common principle, which seems to be: a changed or unlocatable entry never pairs rows and only makes G1 refuse. Without it, Do has to work out how to reconcile the two in Q36, and Do has rediscovered this point three times already (l.16-19). The brief should give the one-sentence principle for G1 and Q36 to state.
- [ ] **(T5) says "E4's case-range sentence needs no change" (l.126), but on BASE that sentence must change.** BASE `v1.md:1241-1243` reads "…come with [#205][i205]; the gaps C44 to C48 and C170 to C199 … are theirs". (P) needs the `#205` reference gone, and the scope gives C187 onwards to #211, so the sentence cannot stay as on BASE. The brief presumably means "no change relative to v4's result". It should say so. A Do that reads it against BASE would break (P) or the C187+ split.
- [ ] **The line cited for the dropped clause is wrong.** "And an `applied` row is never booked again" is only at BASE `v1.md:844`, in an interim table row. It is not in the "`:775` region" (brief l.170). Do finds it by text, so this costs nothing at build time. But the line is in a row covered by (R), and `build-notes.md` must list "each changed sentence with its BASE line" (l.212). The brief should give `:844` so the reviewer's cross-check matches.
- [ ] **The C172 chain setup does not say which candidate lines the review shows.** The input is "a review of that batch, its rows at `?`" (l.145). BASE `v1.md:1239-1240` says "within an example, every entry a row's screens find is shown under that row". So each adjacent row's entry must appear under its neighbour as a candidate line, and the brief should say how it is marked (`-`, as for U1). The chain also assumes a create's duplicate screen uses the ±5-day match window (citing `v1.md:1238`, the *match* window). The brief should cite the 0005 text for the create screen's window, or state the assumption. Otherwise "09-01 and 09-09 do not hold each other" is unsupported.
- [ ] C1 Spec — Confirm prior art by affected path — the path-scoped history exposes only the harness snapshot, and the bundle has no record of a search of merged history and closed or rejected work for `docs/design/specs/review-file/v1.md:698`.
- [ ] C3 Change — Resolve the question numbering before stacking #211 — the brief identifies the create-plus-`m` ruling as question 34 and reserves question 33 for #211, while the patch assigns that ruling to 33 (`docs/design/specs/review-file/v1.md:854`, `docs/design/specs/review-file/v1.md:2161`).
- [ ] The binding checks are not part of the gate evidence. Re-run them before sign-off. The brief makes (T) `check-decision-table.py`, (R) `check-table-ownership.py --diff`, (K) `check-pinned-cells.py` and (8) `check-0005-anchors.py` the binding checks. None of them is a row in `check-gates.json`. Their only record is the builder's paste into `build-notes.md`, which I am not given. The scripts (`results/issue_199/…`, `results/issue_203/…`, `results/issue_198/…`) are not in this sandbox, so I could not reproduce the red on BASE (448 problems, five of nine pins failing) or the green. C4-verify is `unverifiable` (`gate-logs/C4-verify.log`, exit 77, no test shipped). `nox -s gate`/`docs` is green (`gate-logs/C4-ci.log`: 179 links, 0 broken), but it only checks links and the ADR index, not table ownership or pins. This is a missing toolchain, not a refutation, so this verdict is provisional. A sign-off that relies on (R)/(K) is relying on the builder's own report.
- [ ] **There is no tracker record to check the brief against.** The bundle has only `brief.md` and `dependency-state.json`. `notes.json` and `sources/` are not there. So the problem statement ("R4's `unverified` cells are interim; R6/E4/G1 are deferred to #205") and the rulings it relies on ("v3 ruling", "ratified at v3", "v4's question 34", "v5 decision 2", "#211, finding 6") cannot be traced to any thread comment. All of these rulings are presented as settled, and the brief treats several of them as binding (for example the 112 `Match=repaired` cells being "not a stop"). A human should confirm that they come from #205/#210, or the planner should attach the thread.
- [ ] **The target source given for grounding is not the BASE the brief is written against.** `$PDCA_TARGET/docs/design/specs/review-file/v1.md` is 1333 lines long (the last link definition, `[i199]`, is at `:1333`). It still defers R4 completely: `:41-42` "This revision does not yet specify R4 … Both come with the next revision ([#199][i199])", `:639` "Specified in the next revision (#199)." It has **no** `#205`/`i205`/`interim` text at all. Every BASE line the brief cites (`:42`, `:775`, `:794`, `:844-847`, `:999`, `:1177`, `:1242`, `:1601`, `:2096-2101`, `:2134`) is therefore unverifiable from the source supplied. Two of them, `:2096-2101` and `:2134`, lie past the end of this file. The brief does say "Do finds them by text" and pins BASE to `956a92c`, which limits the damage. But the plan's line map was never checked against a tree a reviewer can see, so a human should confirm that `956a92c` resolves in the checkout Do will get.
- [ ] **The repo and branch target is inconsistent with the base.** The brief gives `Ralphovi/autobook @ main`, but the work is "built on `stack-base-tip` 956a92c, which folds #203's and #204's accepted patches", and the ordering note says "their PRs #207/#209 are open". `main` (the supplied target, above) does not contain R4 at all. A PR opened against `main` from this base will carry #203's and #204's unmerged diffs, or will not apply. `dependency-state.json` says 203 and 204 are `COMPLETE` as bundles, but that is not the same as merged to `main`. The brief should say whether the deliverable stacks on the #209 branch or waits for #207/#209 to merge.
- [ ] **The K4 "create with `m` → exit 5" ruling is attributed to §18.1, but §18.1's own text says the opposite.** 0005 §18.1 at `0005-beancount-ledger.md:3097-3098` reads: "an `m` on an `unverified` create **waits** until its write is verifiably gone". That is the "record and wait" reading. §10.3 at `:1648-1651` says any decision (`a`, `m`, `x`) on an `unverified` row "is staging-only … recorded before batch selection". Neither passage says "refuse with exit 5". The brief makes exit 5 normative and pushes the reading the text actually supports into an Open question ("R4 states the §18.1-over-§10.3 reading and opens an Open question naming the 'record and wait' alternative"). This conflicts with (O) ("no sentence … states an outcome the table covers"). It also conflicts with the brief's own invariant ("Every decision on an `unverified` row is staging-only"), because exit 5 records nothing. A human should confirm that v4's question 34 really settled this ruling against the plain text.
- [ ] **The scope claims one file but allows a second one.** In-scope says "(`v1.md` only)", yet the same list includes "a `docs/design/specs/README.md` row only if the status text changes". (C) lists no unchanged-guard for `README.md`, and none of the success criteria checks it. Either drop the conditional or add it to (C)/(P) with a concrete trigger. As written, whether a second file changes is left to Do's judgement.
- [ ] **Several of the success criteria are left to judgement.** The brief itself puts "the owned cells the pins do not name, G1 and E4" under "Left to judgement". The red→green checks (R), (K) and (P) only show that the interim markers are gone and that nine pins hold. They do not show that the rest of the 448 newly decided cells are correct. (7) "visibly synthetic" and (5) "at most one introductory paragraph" are also reviewer calls. This is acceptable for a docs-only change, but the human should know that most of the outcome-bearing content has no gate behind it.
- [ ] **The E4 setup cites the wrong line of §10.4.** The brief says the reachable setup is "the failed checks of `resolve --keep-current` (`0005:2213`…)". `:2213` only introduces `--keep-current`. The sentence that makes rows `unverified` on failed checks is at `0005-beancount-ledger.md:2226-2229` ("If they fail, every row of the batch becomes `unverified`"). That sentence is also missing from "Citations expected". The (8) anchor checker may accept either line, but the citation should point at the rule. The other 0005 anchors resolve: §10.3 `:1640-1676` and the S2 group text `:1654-1656`, §10.4 `:2237-2240`, and §18.1 `:3093-3098`.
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
- Iteration delta (if iterating): Auto-iterate (round 3): rebuilding for the implementation-level findings — C4 Verification (red→green) — Confirm the prescribed checker results at sign-off, especially the nine issue #205 pins. The checker scripts and `checker-outputs.txt` were absent from the review bundle, so the independent red→green covers table ownership and retired references and the frozen nox gate covers repository checks. `brief.md:269`, `brief.md:305`, `gate-logs/C4-ci.log:125`.; **Nothing the spec names records the posting accounts of Y, so C184's exit 0 lacks a source.**; **U1 drops candidate lines that both the *Conformance* rule and the C172 chain variant require.**. Deferred, not addressed here: 8 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-13

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 6 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
