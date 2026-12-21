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
    line is **#211's**. This child re-points the existing deferral of it to #211 and does
    not settle it.
  - **Re-plan after v4 (this brief).** v4 met every mechanical check (below). The human sent
    it back to Plan, not to a split, to settle three readings Do kept rediscovering: G1's
    reach through an entry that can no longer be located (D1), C172's both-edited variant
    (D3), and the two T5 cases. They are settled under **(G1-R)**, **(D3)** and **(T5)**
    below. Do changes nothing else in v4's result.
- **Success criterion:** In the patched tree (BASE plus this patch):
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
- **Falsifiability:**
  - **Red on BASE**, re-run at Plan 2026-12-14:
    - (R) `--diff BASE BASE --own Status=unverified` exits 1 with "owned cell still
      interim" (448 problems, `results/issue_210/checker-outputs.txt` from the v4 sign-off);
    - (K) fails five of nine pins;
    - the (P) grep is positive.
  - **Green on v4's result** (`results/issue_210/checker-outputs.txt`):
    - (T): 3360 cells, 0 uncovered, 0 double;
    - (R): 560 owned, 448 changed, 0 problems;
    - (K): 9/9;
    - (8): anchors 14/14.
    - This re-plan must keep all four green.
  - **Green-only:** (T), (8) and `nox -s docs`.
  - **Left to judgement:** the owned cells the pins do not name, G1 (including (G1-R) and
    (D3)), E4, the two (T5) variants, (5) and (7), against 0005 §8.2, §10.3, §10.4, §18.1
    and §18.2.
    - This is most of the outcome-bearing content. (R) only proves that no owned cell is
      still interim and that nothing outside (R) moved, and (K) proves nine cells.
    - (G1-R) is falsifiable by reading: C184 must stay `rejected`, and "C184, with a
      second row" must be exit 5. A G1 whose unlocatable reach is too wide (v4's "every
      `unverified` row") fails the first. A G1 that drops the one-way refusal, and so
      rejects `1c3e5a` alone despite the held create, fails the second. The variant
      tests the refusal ((G1-P)), not whether the create is a group member. C184's
      exit 0 is judged under question 36's reading of the footprint, as its expected
      column says.
  - **Harness limits:**
    - C4-verify is UNVERIFIABLE (docs only; no test ships in the target).
    - (T)/(R)/(K)/(8) are harness scripts, not `[[gates.checks]]` rows. The reviewer's
      sandbox receives only `patch.diff`, `brief.md`, `check-gates.json` and `gate-logs/`,
      so it cannot re-run them.
    - Their record is (E)'s `checker-outputs.txt`, re-run deterministically by the human
      at sign-off. A missing re-run in the reviewer's sandbox is this known limit, not a
      C4 failure.
- **Invariant to restore:** Every decision on an `unverified` row is staging-only and is
  never part of the write batch. An `x` rejects its group's unresolved rows together,
  never one alone, and where G1 cannot tell the group, the file is refused rather than
  guessed. Every cell outside `unverified` keeps its outcome.
- **Repo + branch target:** Ralphovi/autobook @ main (built on `stack-base-tip` 956a92c,
  which folds #203's and #204's accepted patches).
  - `956a92c` resolves in `../autobook` on `pdca-integration/main-r746277a58d04`
    (re-checked 2026-12-14). `main` (`d67b8f3`) does not have R4 yet, so Do never builds
    on `main`.
  - The PR targets `main` and is stacked the way #209 is. It carries #207's and #209's
    commits under this child's own, and its body says they merge first: #207, then #209,
    then this one. It never merges ahead of them.
- **Reproduction:** On #204's accepted tree:
  - `python3 -I results/issue_199/check-table-ownership.py --diff v1.md v1.md --own Status=unverified`
    exits 1 (owned cells still interim);
  - R6-`unverified` and E4 are deferrals to #205.
- **Scope (one logical fix) / out of scope:**
  - **In scope** (`v1.md` only):
    - the `Status=unverified` table rows;
    - the *Edited* definition;
    - G1 (with (G1-R)) and the precedence sentence;
    - R6's `unverified` paragraph;
    - E4 (U1), naming X's and Y's other posting account;
    - A6's pointer;
    - C13, C44–C48 and C170–C186, with the variants (G1-R), (D3) and (T5) named inside
      C172, C179 and C184;
    - (G1-P)'s one sentence in G1 and question 36;
    - Open questions 34, 35 and 36;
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
    - **The staging-lifetime principle** the human stated at this re-plan is a follow-up
      against 0005, not part of #210. The principle: once a statement's review is complete
      and written, the ledger is the source of truth, and nothing relies on staging rows
      afterwards. 0005 today relies on `applied` rows for:
      - re-import dedup;
      - claims;
      - the Q19 report;
      - undo;
      - the corrections fed to the classifier;
      - orphaned claims on `applied` rows.

      #210 neither applies nor contradicts the principle. Every rule it adds concerns
      `unverified` rows, which are not complete. G1 never considers a row that is not
      `unverified`.
- **External dependencies:** `nox`, `autobook-checkout`
- **Test file:** none in the target (docs only; C4-verify UNVERIFIABLE). The binding
  checks are in the harness:
  - `results/issue_199/check-decision-table.py` (T);
  - `results/issue_199/check-table-ownership.py --diff` (R);
  - `results/issue_203/check-pinned-cells.py --pins-from results/issue_205/brief.md` (K);
  - `results/issue_198/check-0005-anchors.py` (8).
  - Do records all of them under (E). Do never edits a pin or a script.
- **Input material:**
  - **Starting point:** `results/issue_210/iteration-v4/patch.diff`, v4's result. It
    passed the precondition, (T), (R), (K), (8), (P) and `nox -s gate`. Do starts from it
    and changes only what this re-plan settles: (G1-R) (G1's unlocatable clause, the
    edited/unlocatable split, E4's other-posting account, C184 and its variant), (D3)
    (question 36's wording only, if C172's both-edited outcome already reads as above),
    (T5) (the two variants, with C172 chain's candidate lines), (G1-P) (one shared sentence in G1 and question 36), C184's expected-column note on question 36, and the `:844` clause's BASE line in `build-notes.md`. Do re-checks against 0005 whatever it carries over.
  - Also `results/issue_210/iteration-v4/check-review.md` and
    `check-advisory-adversary.md` (the findings this re-plan answers) and
    `results/issue_205/checker-outputs.txt`.
  - The rulings this brief treats as settled come from:
    - #205's tracker body (`results/issue_205/notes.json`, the v5 decisions);
    - the human's sign-off rulings at #205's v3 (`results/issue_205/iteration-v3/SUMMARY.md:331`:
      the K4 exit 5, the widened *Edited* definition, the 112 `repaired` cells);
    - #205's split proposal (`results/issue_205/split-proposal.md`, child-1's table and
      #211's finding 6);
    - #210's v4 sign-off (`results/issue_210/iteration-v4/SUMMARY.md` §9) and this
      re-plan (D1 → (G1-R) as reach A′; D3 → confirm; T5 → named variants inside rows;
      evidence → (E)).
- **Citations expected:** 0005 at BASE `956a92c`:
  - §8.2:
    - the match search "within ±5 days" `:1361-1365`, also a create's candidate
      screen (C172, chain);
    - "Ambiguous or absent → queue. Never guess." `:1370` (G1's refusal);
    - the evidence claim filter `:1383-1388`, and its use by a create's screen
      `:1764-1769`;
    - hard hold `:1390-1398`;
    - claims per source account `:1400-1416`;
    - orphaned claim and the per-account pause `:1420-1424`, `:1489-1490`;
  - §10.3 `:1640-1676`, with the S2 group text at `:1654-1656`;
  - §10.4:
    - the check inputs that staging keeps `:2219-2221`;
    - rows become `unverified` when `resolve --keep-current`'s checks fail
      `:2226-2227`;
    - "resolved together, never one alone" `:2234-2237`. Earlier briefs cited
      `:2237-2240`, which is the undo text;
    - the recovery specification's open items `:2248-2255`;
  - §18.1 `:3093-3098`;
  - §18.2 `:3402` (S2 groups).
  - The peer for G1's structure is v4's G1 (v4 `v1.md:927-965`). Mirror it, and change only
    the clause (G1-R) names.
- **Prior-art check:** searched by path `docs/design/specs/review-file/v1.md`, 2026-12-14:
  - merged history: `main` has `aa45ca3` (#201) only. The integration branch adds
    `70b4881` (#203 → PR #207, open) and `f6ea027` (#204 → PR #209, open);
  - closed PRs touching the path: #201 (merged). None was closed unmerged;
  - closed issues: #198 (completed, the spec draft).
  - No rejected work conflicts with this slice.
- **Surfaces:** data
- **Difficulty:** high. One file, but it reaches R4, R6, *Conformance* (E4 and three case
  rows) and *Open questions*. A reviewer must hold G1's whole reach in view.
- **Disposition hint:** new-feature
- **Depends on:** 203, 204
- **Conflicts with:**
- **Ordering note:** Wave 1 of #205's split. Builds on #203's and #204's accepted results
  (their PRs #207/#209 are open, folded at `956a92c`); #211 depends on this. Closing:
  closes #210; `Refs #205`, `Refs #199`, `Refs #126`. Act candidate (not this brief's): a
  bundle-scoped `[[gates.checks]]` row that runs (T)/(R)/(K)/(8), so the reviewer sees
  them.

Plan-review response (plan-advisory-plan-reviewer.md, revision pass #301), one line per finding:
- Finding 1 (C184 depends on an open footprint): revised. Option (a) is taken, in line with the human's re-plan ruling (D1 → reach A′). C184's expected column says its exit 0 rests on question 36's reading, and the recovery specification can revise it. If the human prefers option (b), they rule at sign-off.
- Finding 2 (one-way hold treated as group membership): revised. The variant's exit 5 is now the one-way refusal (v4 `v1.md:946`), not group membership, anchored on `0005:1390-1398`, `:1370` and `:2234-2235`. The falsifiability wording now names what each case catches.
- Finding 3 (D3 and G1-R state no common principle): revised. (G1-P) adds the one-sentence principle that G1 and question 36 state.
- Finding 4 (T5 "needs no change"): revised. The case-range sentence needs no change relative to v4's result. The BASE `:1241-1243` text and v4's `:1295` rewrite are both named.
- Finding 5 (wrong line for the dropped clause): revised. `:775` region → BASE `:844`, verified by grep on `956a92c`.
- Finding 6 (C172 chain candidate lines and window): revised. The candidate lines under each row are listed (marked `-`, per BASE `:1239-1240`). The ±5-day create screen is cited from 0005 (`:1361-1365`, `:1383-1388`, `:1764-1769`).

## Iteration 5 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 3): rebuilding for the implementation-level findings — C4 Verification (red→green) — Confirm the prescribed checker results at sign-off, especially the nine issue #205 pins. The checker scripts and `checker-outputs.txt` were absent from the review bundle, so the independent red→green covers table ownership and retired references and the frozen nox gate covers repository checks. `brief.md:269`, `brief.md:305`, `gate-logs/C4-ci.log:125`.; **Nothing the spec names records the posting accounts of Y, so C184's exit 0 lacks a source.**; **U1 drops candidate lines that both the *Conformance* rule and the C172 chain variant require.**. Deferred, not addressed here: 8 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v5/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).
