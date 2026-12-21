# docs(review-file): decide every `unverified` cell, G1 group rejection and E4

- **Slug:** review-file-unverified-decide-and-g1
- **Kind:** enhancement (design proposal content), documentation only
- **Defect / goal:** On #204's accepted tree, every `Status=unverified` cell of R4's decide
  table is interim. R6's `unverified` part, E4 and the S2 group rejection are deferrals to
  #205. #32 and #194 cannot tell what `a`, `m`, `s` or `x` does to an `unverified` row or
  its group.
  - **Goal:** decide every `unverified` cell (every decision on one is staging-only, never
    part of the write batch; 0005 §10.3). Also specify G1, the group-aware rejection, as
    the step-4 file-level rule; write R6's `unverified` paragraph; and add E4 with **one**
    review, U1.
  - What `review-file` writes and records on an `unverified` row's lines beyond the row
    line is **#211's**. This child re-points the existing deferral of it to #211's
    issue and does not settle it.
- **Success criterion:** In the patched tree (BASE plus this patch):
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
- **Falsifiability:**
  - **Red on BASE:**
    - (R) `--diff BASE BASE --own Status=unverified` exits 1 with "owned cell still
      interim" (448 problems, `checker-outputs.txt`);
    - (K) fails five of nine pins;
    - the (P) grep is positive.
  - **Green-only:** (T), (8) and `nox -s docs`.
  - **Left to judgement:** the owned cells the pins do not name, G1 and E4, against 0005
    §10.3, §10.4, §18.1 and §18.2. Also (5) and (7). This is most of the outcome-bearing
    content: (R) only proves that no owned cell is still interim and that nothing outside
    (R) moved, and (K) proves nine cells. The reviewer and the human at sign-off carry
    the rest.
  - C4-verify is UNVERIFIABLE (docs only).
- **Invariant to restore:** Every decision on an `unverified` row is staging-only and is
  never part of the write batch. An `x` rejects its group's unresolved rows together,
  never one alone. Every cell outside `unverified` keeps its outcome.
- **Repo + branch target:** Ralphovi/autobook @ main (built on `stack-base-tip` 956a92c,
  which folds #203's and #204's accepted patches). `956a92c` resolves in `../autobook` on
  `pdca-integration/main-r746277a58d04`. `main` itself does not have R4 yet, so Do never
  builds on `main`. The PR targets `main` and is stacked the way #209 is: it carries
  #207's and #209's commits under this child's own, and its body says they merge first
  (#207, then #209, then this one). It never merges ahead of them.
- **Reproduction:** On #204's accepted tree:
  - `python3 -I results/issue_199/check-table-ownership.py --diff v1.md v1.md --own Status=unverified`
    exits 1 (owned cells still interim);
  - R6-`unverified` and E4 are deferrals to #205.
- **Scope (one logical fix) / out of scope:**
  - **In scope** (`v1.md` only):
    - the `Status=unverified` table rows;
    - the *Edited* definition;
    - G1 and the precedence sentence;
    - R6's `unverified` paragraph;
    - E4 (U1);
    - A6's pointer;
    - C13, C44–C48 and C170–C186;
    - the next free Open question (create + `m`);
    - removal of the interim question, the `:775` clause and every `interim`;
    - re-pointing the rendering deferrals to #211;
    - the `[s182]` link if G1 cites §18.2.
  - **Out of scope:**
    - Everything #211 owns:
      - the pre-mark of an `unverified` row;
      - `held_match` for one;
      - G2's re-assertion for `unverified`;
      - R5's `-`/`u` sentence;
      - the R2 shared-line paragraph;
      - U2;
      - C187 onwards;
      - question 33;
      - the "own entry outside the settlement screen" item;
      - any S2 group case.
    - Also out:
      - any cell outside (R);
      - `resolve`'s semantics (0005 §10.4);
      - #129, #197;
      - 0005, 0004 and the checker scripts;
      - `docs/design/specs/README.md` (the status stays `draft`);
      - code or tests in the target;
      - tracker edits.
- **External dependencies:** `nox`, `autobook-checkout`
- **Test file:** none in the target (docs only; C4-verify UNVERIFIABLE). The binding
  checks are in the harness:
  - `results/issue_199/check-decision-table.py` (T);
  - `results/issue_199/check-table-ownership.py --diff` (R);
  - `results/issue_203/check-pinned-cells.py --pins-from results/issue_205/brief.md` (K).
  - Do pastes all three outputs and the (P) grep into `build-notes.md`. Do never edits a
    pin or a script.
- **Input material:** `results/issue_205/iteration-v4/patch.diff`, the hunks this split
  proposal's table assigns to child-1 (#210), re-checked against 0005, never pasted;
  `results/issue_205/checker-outputs.txt`. The rulings this brief treats as settled come
  from: #205's tracker body (`results/issue_205/notes.json`, the v5 decisions); the
  human's sign-off rulings at #205's v3 (`results/issue_205/iteration-v3/SUMMARY.md:331`,
  repeated at `iteration-v4/brief.md:250-256`: the K4 exit 5, the widened *Edited*
  definition, the 112 `repaired` cells); and #205's split proposal
  (`results/issue_205/split-proposal.md`, child-1's table and #211's finding 6).
- **Citations expected:** 0005 §10.3 `:1640-1676`; §10.4 `:2226-2229` (rows become
  `unverified` when `resolve --keep-current`'s checks fail), `:2237-2240`; §18.1
  `:3093-3098`; §18.2 (S2 groups). The 0005 lines are those at BASE `956a92c`.
- **Surfaces:** data
- **Difficulty:** high. One file, but it reaches R4, R6, *Conformance* (E4) and *Open
  questions*.
- **Disposition hint:** new-feature
- **Depends on:** 203, 204
- **Ordering note:** Wave 1 of #205's split. Builds on #203's and #204's accepted results (their PRs #207/#209 are open, folded at `956a92c`); #211 depends on this. Closing: closes #210; `Refs #205`, `Refs #199`, `Refs #126`.

- **Plan-review response:**
  - (1) Tracker record: the bundle is a split child and has no thread of its own. The
    rulings are traced to #205's sources, now named under *Input material*.
  - (2) Target source: the reviewer read `main`, not BASE. `956a92c` resolves in
    `../autobook`, and every BASE line cited (`:42`, `:775`, `:794`, `:844-847`, `:999`,
    `:1177`, `:1242`, `:1601`, `:2096-2101`, `:2134`) was re-checked there on 2026-12-14.
  - (3) Branch target: revised. The PR stacks on #207/#209 as #209 stacks on #207.
  - (4) K4 create with `m`: the brief stands. The human ruled exit 5 at #205's v3 sign-off
    and rejected "record and wait". The brief now cites that ruling, and says that exit 5
    records nothing, so the invariant holds.
  - (5) README: revised. It is now out of scope and frozen in (C).
  - (6) Judgement: stands, because this is a docs-only change. *Falsifiability* now says
    plainly that most outcome-bearing content is checked by review only.
  - (7) E4 citation: revised to `0005:2226-2229`, also under *Citations expected*.

## Iteration 1 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 1): rebuilding for the implementation-level findings — C4 Verification (red→green) — Confirm the nine pinned outcomes and ownership precondition — the harness scripts and pin input were absent, so the independent red→green establishes 448→0 interim cells, scope preservation and heading resolution, with CI support from `gate-logs/C4-ci.log:112`.; C5 Causal adequacy — Make the C182 replay a staging-only reapproval with G2 validation — the no-op lets a repeated `m` bypass the live claim check even though §8.2 counts a repeated rebind as approval before application (`docs/design/specs/review-file/v1.md:851`, `docs/design/specs/review-file/v1.md:1845`, `docs/design/proposals/draft/0005-beancount-ledger.md:1473`).; T5 Judgment — Add a C47 variant with the peer absent from the review record — C47 leaves the peer in the review record, so a recorder that only visits listed rows could pass while leaving an unlisted peer's claim held (`docs/design/specs/review-file/v1.md:933`, `docs/design/specs/review-file/v1.md:1710`).; The unverified rebind at `v1.md:857` (C181, `v1.md:1844`) moves the claim off the orphaned entry X' through a staging-only `decide`, and says nothing about X''s hard hold or the account's pause. 0005 `:1390-1398` says an entry claimed by an `unverified` row is a **hard hold**. "No approval over shown candidates … overrides it, until its conflict is resolved", and "an edit … never releases it".; G1 (`v1.md:928-940`) doesn't say when "every unresolved row that `resolve` would decide together with it" is decided. G2 says it judges "under the writer lock … in the loaded ledger" (`:942-945`); G1 doesn't. No case covers a group that has changed since the review.; C45's second half (`v1.md:1708`, "a reapproval … of the confirm of T") and C179 rely on a `held_match` that E4 (`:1456-1490`) never states.. Deferred, not addressed here: 10 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v1/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 2 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 2): rebuilding for the implementation-level findings — C4 Verification (red→green) — Confirm the nine authoritative pins and exact ownership precondition. Independent replay found zero interim cells and the frozen CI gate passed, but the brief's harness checkers and pin input were absent from the review bundle (`docs/design/specs/review-file/v1.md:842`, `gate-logs/C4-ci.log:126`).; T5 Judgment — Add a C182 replay with an identical second copy of Y and assert exit 5 with staging unchanged. C182 currently succeeds with one Y, and C183 already refuses on the orphaned-row cell after an edit, so both can pass while G2 is skipped on replay (`docs/design/specs/review-file/v1.md:946`, `docs/design/specs/review-file/v1.md:1848`, `docs/design/specs/review-file/v1.md:1850`).; The new `m` sub-case in C13 (`v1.md:1679`) can pass for the wrong reason. It marks "`m` on a candidate line of kind `m` under" `d3f1a8` in F6. But the same case says that whatever else F6 shows under an `unverified` row "is [#211][i211]'s", and E6 (`v1.md:1557-1590`) only shows `d3f1a8`'s candidate lines (Q, R) in F1, not in F6.. Deferred, not addressed here: 10 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v2/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 3 — carry-forward (from the previous attempt)
- Sign-off rationale: Rebuild on the same brief to fill the spec gaps found at Check (the 448-cell table, the 9 pins and the anchors hold — keep them): - G1 group relation: say exactly which rows "hold each other" — one-way hold (A holds B but B no longer holds A), transitive chains, rows from different batches — and add the one-sided C172 variant (only 2d4f6a's amount edited) with its outcome for `x` on each row. If 0005 §10.4 doesn't settle it, record it as a numbered Open question and don't guess. - Rebind-kept claim: R6 / the cells at v1.md:847, :850 and :856 (C181) depend on "the claim the rebind kept", but staging only stores human_correction, which an ordinary rebind also sets (and releases, :828). Name the fact that tells them apart (a staging field or a recovery-spec rule) so c9e2d5 (C135→C162→failed resolve --keep-current) doesn't regain the orphaned claim on Q, and add that case. - Numbering: the new Open question is 34, not 33 (33 is #211's); don't write "C187 to C199 are not used" — C187 onwards is #211's; fix the :853 cross-reference. - T5: add a parser case with a `search` review-record entry as fixture data, showing `a` reapproves the unchanged match and is refused (exit 5) once it is orphaned. Unchanged at this sign-off: the K4 create+`m` exit-5 ruling and the base (stacked on 956a92c / #209).
- Sign-off session carry-forward (captured live, before §9 flattened it):
  Rebuild on the same brief to fill the spec gaps found at Check (the 448-cell table, the 9 pins and the anchors hold — keep them):
  - G1 group relation: say exactly which rows "hold each other" — one-way hold (A holds B but B no longer holds A), transitive chains, rows from different batches — and add the one-sided C172 variant (only 2d4f6a's amount edited) with its outcome for `x` on each row. If 0005 §10.4 doesn't settle it, record it as a numbered Open question and don't guess.
  - Rebind-kept claim: R6 / the cells at v1.md:847, :850 and :856 (C181) depend on "the claim the rebind kept", but staging only stores human_correction, which an ordinary rebind also sets (and releases, :828). Name the fact that tells them apart (a staging field or a recovery-spec rule) so c9e2d5 (C135→C162→failed resolve --keep-current) doesn't regain the orphaned claim on Q, and add that case.
  - Numbering: the new Open question is 34, not 33 (33 is #211's); don't write "C187 to C199 are not used" — C187 onwards is #211's; fix the :853 cross-reference.
  - T5: add a parser case with a `search` review-record entry as fixture data, showing `a` reapproves the unchanged match and is refused (exit 5) once it is orphaned.
  Unchanged at this sign-off: the K4 create+`m` exit-5 ruling and the base (stacked on 956a92c / #209).
- Full previous attempt preserved in `iteration-v3/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 4 — carry-forward (from the previous attempt)
- Sign-off rationale: Re-plan WITHOUT a split. The size backstop does not apply: the patch is docs-only (one spec file, ~42 KB, 0 bytes of production code; review_file.py is still an 18-line stub), far under the 150K production-code limit. Keep the slice whole. Keep as verified (re-run at sign-off on 956a92c+patch, all green): precondition (112 Match=repaired only), (T) 3360 cells 0 uncovered/0 double, (R) 560 owned/448 changed/0 problems, (K) 9/9 pins (5/9 fail on BASE), 0 forbidden markers, 14/14 0005 anchors, open questions 34/35/36. The K4 create+`m` exit-5 ruling and the base (956a92c, stacked on #207/#209) stay unchanged. What the re-plan must settle in the brief, so Do stops rediscovering it every round: - D1 / I1: the scope of G1's "can no longer be located" clause (today: holds every `unverified` row across all accounts; 0005 §8.2 pauses per source account), and make C184 consistent with it (or state explicitly that an orphaned matched claim counts as edited, not unlocatable). - D3: C172's third variant (edit never releases a hard hold, so G1 refuses after both entries are edited) -- confirm or change, tied to question 36. - T5: add the C179 stale-confirm variant and the C172 three-row chain (Sep 1/5/9, `x` on Sep 1 rejects all three in one staging transaction) as named cases. - Fix the brief's E4 setup citation to 0005:2226-2229; drop or concretize the conditional README.md scope; make the binding checkers (T/R/K/anchors) part of the recorded evidence.
- Sign-off session carry-forward (captured live, before §9 flattened it):
  Re-plan WITHOUT a split. The size backstop does not apply: the patch is docs-only (one spec file, ~42 KB, 0 bytes of production code; review_file.py is still an 18-line stub), far under the 150K production-code limit. Keep the slice whole.
  Keep as verified (re-run at sign-off on 956a92c+patch, all green): precondition (112 Match=repaired only), (T) 3360 cells 0 uncovered/0 double, (R) 560 owned/448 changed/0 problems, (K) 9/9 pins (5/9 fail on BASE), 0 forbidden markers, 14/14 0005 anchors, open questions 34/35/36. The K4 create+`m` exit-5 ruling and the base (956a92c, stacked on #207/#209) stay unchanged.
  What the re-plan must settle in the brief, so Do stops rediscovering it every round:
  - D1 / I1: the scope of G1's "can no longer be located" clause (today: holds every `unverified` row across all accounts; 0005 §8.2 pauses per source account), and make C184 consistent with it (or state explicitly that an orphaned matched claim counts as edited, not unlocatable).
  - D3: C172's third variant (edit never releases a hard hold, so G1 refuses after both entries are edited) -- confirm or change, tied to question 36.
  - T5: add the C179 stale-confirm variant and the C172 three-row chain (Sep 1/5/9, `x` on Sep 1 rejects all three in one staging transaction) as named cases.
  - Fix the brief's E4 setup citation to 0005:2226-2229; drop or concretize the conditional README.md scope; make the binding checkers (T/R/K/anchors) part of the recorded evidence.
- Full previous attempt preserved in `iteration-v4/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).
