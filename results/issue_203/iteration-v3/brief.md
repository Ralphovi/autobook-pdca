# docs(review-file): decide table and decisions over time for pending, approved, skipped and rejected rows

- **Slug:** review-file-decide-table-decided-rows
- **Kind:** enhancement (design proposal content), documentation only
- **Defect:** On `main`, `docs/design/specs/review-file/v1.md` (#198, PR #201) leaves R4
  *Replacement and withdrawal* as a placeholder ("Specified in the next revision (#199)",
  `v1.md:639`). It also defers to #199 the reading of `a` (with or without `u` on the
  proposed match) when the same saved file is read again (`v1.md:357-360`; Open questions
  `:1300-1311`). Without these, #32 (renderer) and #194 (parser) cannot tell what a later
  `decide` does to an earlier decision.
  - **Goal:** specify R4 as the two-stage decision model with one decide table, as in the
    parent brief's *Design*, kept verbatim. Fully decide every cell whose Status is
    `pending`, `approved`, `skipped` or `rejected` and whose Match is not `repaired`.
    Cover every other cell with interim rows.
- **Success criterion:** In the patched tree:
  - **(T)** From the autobook-pdca harness root,
    `python3 -I results/issue_199/check-decision-table.py <target>/docs/design/specs/review-file/v1.md`
    exits 0: one table, 3 360 cells, a full partition, every named case present.
  - **(I) Interim rows.**
    `python3 -I results/issue_199/check-table-ownership.py --interim <target>/docs/design/specs/review-file/v1.md --own Status=unverified,applied --own Match=repaired`
    exits 0.
    - Every cell with Status `unverified` or `applied`, or with Match `repaired`, has an
      `interim` outcome.
    - No other cell does.
    - Interim outcomes: `keep`/`omitted` → `no-op — interim …`; any other Decision →
      `exit 5 — interim …`; Match `repaired` → `unreachable — interim …`.
    - Interim rows for `unverified` name case **C13**; those for `applied` name **C14**.
    - Where an unamended #198 rule states an outcome for such a cell (for example R5
      `v1.md:718-719`), the interim row carries that outcome and cites it.
    - One new Open question lists the interim cells and the issue that will decide them,
      including the §8.2 applied-orphan repair gap.
  - **(S1) Settled cells owned here.** Each is a table row, a stage 1 entry or a file-level
    rule, and each has a case. They follow the parent brief's *Settled decisions* as amended
    by the v5/v6 sign-offs.
    - **Stage 1 / `held_match`.**
      - `held_match` `search` is recorded for **every** `match_existing`/`search` match,
        trade or not. Otherwise every saved review listing an ordinary matched row decodes
        its pre-marked `a` as a create and aborts.
      - R1's automatic-match paragraph says so (v6 sign-off (b)).
    - **K1:** on a record whose offer is `orphan`, stage 1 aborts `a`, `s` and `u` (exit 5).
      A row orphaned only at `decide` is (c)'s.
    - **K2:** a `match` or `confirm` on a row whose claim was released (`rejected`,
      `skipped`, or a recorded create over the automatic match) re-checks the claim under
      the lock, together with the file's other choices (G2). It is recorded if the claim is
      free and the entry still passes, else exit 5.
    - **(c)**, `approved` rows only: an `approved` row with Match `chosen` or `rebound`
      whose claim is orphaned at `decide`, under a record whose offer is not `orphan` (the
      entry was edited after the review was written):
      - `match` with `Same = yes` → exit 5 (§8.2 requires the fingerprint the review
        showed; R1 `v1.md:338-340` already aborts it);
      - `reject` → record `rejected`, claim released (§8.2's `x`);
      - `keep`/`omitted` → `no-op` (§8.2: "The claim is **not** dropped");
      - `match` on another candidate, `create`, `confirm` or `skip` → exit 5 (a rebind
        needs a review that showed the orphan).
    - **(d):** every abort that needs the row's live state is stage 2's (`decide`), with
      exit 5 in both stages. **A4** is the one *Conventions* sentence that says so: stage 1
      judges by the file and its record only; rules that need live row state are
      `decide`'s, under the writer lock (R4).
    - **(b) for `approved` rows:** the same rebind seen again is that row's approval, and
      `human_correction` and the pause are untouched.
    - **(b) for `approved` rows** is the parent brief's settled decision (b): a replay of
      the original orphan file after an `approved` rebind, where the row is now `rebound`,
      not orphaned, and the file's `match` is on the rebound entry (`Same = yes`).
    - **G2:** K2's claim re-check runs over the file's choices together, and needs
      exactly one live resolution at `decide`, per §8.2 and §18.1. An identical entry
      added after the review was written makes the file exit 5, with nothing recorded. Add
      a case (v6 C5).
    - **G3 (v5 decision 6):**
      - `a` with `held_match` `null` on a row holding a live `search` match → exit 5, never
        a create that clears the match;
      - limited to `pending`/`approved` with `Edited = no`;
      - a `skipped`/`rejected` row and a typed-over create are not exit 5 (R3 "refuses no
        file");
      - one case each (v6 sign-off (b)).
    - **A `chosen` match whose orphan has gone** (the edit was reverted, so `Orphaned = no`
      under `Offer = orphan`) → exit 5 ("the review's orphan no longer exists; take a new
      review"), per §8.2's "an `m` under a row that is not orphaned aborts". If 0005 does
      not decide a sub-case, it becomes an Open question (v6 sign-off (a)). Add a case.
    - **v5 decision 3:** `approved`/`search` + `match` with `Same = yes` → the `chosen`
      outcome.
    - **v5 decision 9 (first part):** a replay after the claim became orphaned is refused.
  - **(K) Pinned cells.** The settled cells above that are table cells are pinned. From the
    harness root,
    `python3 -I results/issue_203/check-pinned-cells.py --pins-from results/issue_203/brief.md <target>/docs/design/specs/review-file/v1.md`
    exits 0. Every cell a pin names must be covered by a row whose Outcome starts with the
    pinned kind. An axis a pin leaves out means every value. The pins are:
    - v5 decision 3: `pin: Status=approved; Match=search; Orphaned=no; Offer=other; Decision=match; Same=yes; Edited=no => record`
    - v5 decision 9: `pin: Status=approved; Match=search; Orphaned=yes; Offer=other; Decision=confirm,match; Same=yes; Edited=no => exit 5`
    - (c) `match`: `pin: Status=approved; Match=chosen,rebound; Orphaned=yes; Offer=other; Decision=match; Edited=no => exit 5`
    - (c) other decisions: `pin: Status=approved; Match=chosen,rebound; Orphaned=yes; Offer=other; Decision=create,confirm,skip; Edited=no => exit 5`
    - (c) `reject`: `pin: Status=approved; Match=chosen,rebound; Orphaned=yes; Offer=other; Decision=reject; Edited=no => record`
    - (c) withdrawal: `pin: Status=approved; Match=chosen,rebound; Orphaned=yes; Offer=other; Decision=keep,omitted; Edited=no => no-op`
    - the orphan has gone: `pin: Status=approved; Match=chosen; Orphaned=no; Offer=orphan; Decision=match; Edited=no => exit 5`
    - K1, K2, G2 and G3 are stage 1 or file-level rules, not cells, so no pin covers them.
      Each needs a case in the *Cases* table whose expected result is the exit code stated
      above. `build-notes.md` lists, for each S1 item, the table line or rule and the case
      that carries it.
  - **(Pr) Precedence**, stated once in R4, normatively.
    - **Step 0** points to 0005's own order: 0005 §12's checks of the handed-back file
      **before** the writer lock (`lstat`, `fstat`, `fstatfs` → exit 5), then the lock,
      then what §12 and §10.3 do under it. That is the re-check of the file (exit 5), the
      live batch journal (exit 4) and the version gate (exit 3), in the order 0005 states.
    - 0005 fixes that order under the lock **for `apply` only**: §12 runs the re-check
      "under the lock, and for `apply` after any journal recovery" (`0005:2693`). For
      `decide`, §10.3 says only that it "takes the same lock, and refuses while a batch
      journal exists" (`0005:1679`). It does not place that refusal against the §12
      re-check or the version gate. So R4 states `decide`'s order only where 0005 does,
      and an **Open question** on `decide`'s order of the re-check (exit 5), the journal
      refusal (exit 4) and the version gate (exit 3) is expected. It is not a choice to
      present as settled.
    - Restate nothing. Where 0005 leaves an order open, add an Open question.
    - Steps 1–5 follow the parent brief's *Precedence*.
  - **(O)** No sentence this patch adds or amends states an outcome the table covers. The
    table agrees with every unamended #198 rule and cites it. The only overrides allowed
    are the file-level rules of precedence step 4.
  - **(A) Amendments.** Only these, each listed in `build-notes.md` with its `v1.md` line
    on `main`:
    - **A1:** `held_match` = `null` | `{"line", "match_source": "search"}` only.
    - **A2:** only the automatic-match paragraph, and the row-state abort bullets
      (`:338-342`) turned into one pointer to stage 2. The pre-mark `m` legality is
      #204's.
    - **A4.**
    - **A5:** every line on `main` that names #199. These are the eight lines
      `grep -n "#199\|i199"` prints, and A5 owns each one:
      - `:41-42` (*Scope*): the R4 half is settled here. The R6-`unverified` half points
        at #205.
      - `:357-360` (R1's automatic trade match): replaced by A2.
      - `:639` (R4 body): replaced by R4.
      - `:747` (R6-`unverified`): the deferral now points at #205.
      - `:809-811` (*Conformance*): R4's cases are now here. The R6-`unverified` cases and
        E4 point at #205.
      - `:1196` (Open question 12, re-review pre-marking): the deferral now points at
        #204.
      - `:1300-1311` (Open question "the proposed automatic trade match is not in the
        review record"): closed by A1 and the R1 paragraph.
      - `:1333`: the `[i199]` link definition is removed (see (P)).
      - No other line names #199, so (A), (C) and (P) agree.
    - **A6, wide (v5 decision 5):** R3's typed-over-destination rule (`:614-617`) is
      exempt for `unverified` and `applied` rows, and for `pending`/`approved` rows with a
      rebind or an orphaned claim. For those rows R4 decides. For the rest, the table agrees
      with R3 and cites it.
  - **(P)**
    - `grep -c "#199\|i199" docs/design/specs/review-file/v1.md` prints `0`. On `main` it
      prints 8.
    - The deferrals that remain point at #204 (Open question 12, pre-marking) or #205
      (`:41-42`'s R6 half; `:747`, R6-`unverified`; the `:810` *Conformance* sentence,
      E4), per A5's map.
    - #204 and #205 are real tracker issues, open on Ralphovi/autobook (checked
      2026-12-13). The `[i199]` link definition goes, and is replaced by
      `[i204]: https://github.com/Ralphovi/autobook/issues/204` and
      `[i205]: https://github.com/Ralphovi/autobook/issues/205`, in the file's
      existing link-definition style.
    - `grep -c "#204\|i204"` and `grep -c "#205\|i205"` are each positive, and no other
      issue number is introduced for a deferral.
  - **(6)** `nox -s gate` passes, including `nox -s docs`. Links stay links.
  - **(7)** Every fixture is visibly synthetic.
  - **(8)**
    `python3 -I results/issue_198/check-0005-anchors.py <target>/docs/design/specs/review-file/v1.md <target>/docs/design/proposals/draft/0005-beancount-ledger.md`
    exits 0. 0005 is cited by section anchor only.
  - **(C)**
    - R1, R2, R3, R5, R6-FX/no-create, *Conventions* and C1–C115 are unchanged except by
      (A).
    - No R4 text restates the row format, split lines, the header or the stale-review
      refusal.
- **Falsifiability:** C4-verify cannot give red→green. The patch is `docs/*` only, so the
  harness's `engine/scripts/run-verify.sh` (autobook-pdca, not the target) reports
  UNVERIFIABLE into §6.
  - **Deterministic red → green, on `main`:**
    - (T) exits 1 ("found 0");
    - (I) exits 1 ("expected exactly one decide table, found 0");
    - (P) prints 8;
    - (K) exits 1 ("expected exactly one decide table, found 0").
    - All four must turn green.
  - **(K) can catch the failure that sank v6.** Dry-run on 2026-12-13 against the
    rejected v6 table (`results/issue_199/iteration-v6/patch.diff` applied to `main`'s
    `v1.md`): six pins pass and the orphan-has-gone pin fails, because v6 records a
    `chosen` match whose orphan has gone (v6 table lines 774 and 776). That is exactly the
    v6 sign-off's finding (a). The pins test the settled items only, not every cell.
  - **Green-only:** (8) and `nox -s docs`.
  - **Left to judgement:** whether each decided cell the pins do not name is *right*
    against 0005. The human judges this at sign-off, with the reviewers' help. Only about a
    third of the cells are judged here.
- **Invariant to restore:** For every listed row, the file and its review record decode to
  exactly one decision without reading live row state. Every (row state under the writer
  lock, decoded decision) pair has exactly one outcome, and one stated precedence order
  decides between checks that could both apply. Sources: 0005 §12, §8.2 and §10.3. This is
  a property of R1, R3, R4 and R5 together, not of one subsection.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Ordering note:**
  - First of three serial children of #199. #204 depends on this.
  - Closing: closes its own issue; `Refs #199`, `Refs #126`.
- **Surfaces:** data
- **Difficulty:** high. One file, but the change reaches R1, R3, R4, *Conventions*,
  *Conformance* and *Open questions*.
- **Scope:**
  - **In scope:** `docs/design/specs/review-file/v1.md` only:
    - R4: the stage 1 mapping, the precedence order with step 0, the decide table (decided
      rows and interim rows) and the file-level rules G2 and G3;
    - amendments A1, A2 (part), A4, A5 and A6 (wide);
    - cases C116–C149, plus C13 and C14;
    - Open questions: close the "proposed automatic trade match" one, and add the
      interim-cells question and any precedence-order question;
    - a row edit in `docs/design/specs/README.md`, only if the status text changes.
  - **Out of scope:**
    - deciding any `unverified`, `applied` or `repaired` cell;
    - pre-marking, `held_match` `chosen`/`rebound`, the pause comment (#204);
    - G1, E4, R6-`unverified` (#205);
    - the writer part (#129);
    - framing and encoding (#32, #194, #196);
    - any edit to 0005, 0004 or either checker script;
    - code or tests in the target;
    - editing tracker issues.
- **Repro instruction:** `git -C <target> show origin/main:docs/design/specs/review-file/v1.md > v1.md`.
  On that file:
  - `check-decision-table.py v1.md` exits 1 ("found 0");
  - `check-table-ownership.py --interim v1.md --own Status=unverified,applied --own Match=repaired`
    exits 1;
  - `grep -c "#199\|i199" v1.md` prints 8;
  - `check-pinned-cells.py --pins-from results/issue_203/brief.md v1.md` exits 1.
- **External dependencies:** none. The base toolchain suffices: python3 and nox, and both
  checkers are stdlib-only.
- **Test file:** none in the target. This is a docs-only patch, and C4-verify is
  UNVERIFIABLE.
  - The binding deterministic checks are the bundle scripts
    `results/issue_199/check-decision-table.py` (T),
    `results/issue_199/check-table-ownership.py` (I) and
    `results/issue_203/check-pinned-cells.py` (K; stdlib-only, it reads the axes from
    `check-decision-table.py` and the pins from this brief).
  - All three live in the autobook-pdca harness and are never copied into the target.
  - Do runs them on the patched tree and pastes their output into `build-notes.md`. Do
    never edits a pin or the scripts. If a pin is wrong against 0005, Do says so in
    `build-notes.md` and leaves it failing for the human.
- **Binding input (parent design):** the parent brief `results/issue_199/brief.md` (autobook-pdca harness), sections *Two stages*, *Precedence*, *Table format*, *Settled decisions*, *File-level rules*, *Permitted amendments*, as amended by its v5/v6 sign-off carry-forwards at the end. Where this brief and the parent differ, **this brief wins** (it carries the v6 sign-off's corrections and the split's ownership). The v6 table (`results/issue_199/iteration-v6/patch.diff`) is input to re-check cell by cell against 0005, never to paste. Case numbering across the split: #203 C116–C149 plus interim C13/C14; #204 C150–C169, C24–C34, rewrites C14; #205 C170 onwards, C44–C48, rewrites C13. After every child `grep -c "#199\|i199"` on `v1.md` is 0: a remaining deferral points at the sibling issue that owns it.
- **Citations expected:**
  - In the spec: section anchors only.
  - In `build-notes.md`: `path:line` on `main`, where `v1.md` and 0005 are byte-identical
    to the old base `2fc4ad5`. 0005 lines are in
    `docs/design/proposals/draft/0005-beancount-ledger.md`:
    - §8.2: orphan and pause `:1420-1427`; rebind, chosen match, same rebind seen again
      `:1441-1479`; `x` and `?` on an orphan `:1480-1484`;
    - §10.3: `decide` semantics and implicit withdrawal `:1640-1676`;
    - §12: handed-back-file checks `:2671-2700`;
    - §18.1: *One decision per row* `:3354-3362`;
    - staging schema: `:2495-2524`.
  - **Peer pattern:** #198's R1 *Offer* list (`v1.md:101-145`) and its *Cases* table
    (`:1047` ff.).
- **Prior-art check (triage cycles):**
  - On 2026-12-12, `gh pr list --state all --search review-file` and
    `git log --all -- docs/design/specs/review-file/v1.md` show only #201 (#198, merged,
    `aa45ca3`).
  - #199 and #203 have no tracker comments. #126 has one, the automated triage comment
    (labels only). The #203 issue body is this brief as `split --accept` filed it.
    Checked with `gh issue view` on 2026-12-13.
  - Rejected work: #126 v1–v3 and #199 v1–v6 (`results/issue_199/iteration-v*`). v4–v6
    used this table shape, and their cell semantics were rejected at sign-off (see the
    parent brief's carry-forwards).
- **Disposition hint:** new-feature

Plan-review response (revision pass, 2026-12-13, on `plan-advisory-plan-reviewer.md`):
- (1) Tracker record and undefined labels: addressed. The bundle has no `notes.json` because there is no thread. #199 and #203 have no comments, and #126 has only the automated triage comment (checked with `gh issue view`; *Prior-art* corrected). K1, K2, (b), (c), (d)/A4 and G2 are now defined inline in (S1). G3 and the v5/v6 decisions were already spelled out. The parent brief stays the binding input for the table format and precedence steps 1–5, which this brief cites by section.
- (2) Success criterion blind to cell semantics: addressed with the new (K). Seven pins on the settled cells, checked by `results/issue_203/check-pinned-cells.py`, a new stdlib harness script that reads the pins from this brief. It is red on `main` and, dry-run against the rejected v6 table, it fails exactly on the v6 sign-off's finding (a). The file-level rules (K1, K2, G2, G3) are not cells. They need cases with stated exit codes and a traceability list in `build-notes.md`. The other cells stay with the human's judgement, as the brief says.
- (3) (A) vs (P)/(C): fixed. A5 now maps all eight `#199` lines on `main` (including `:747`, `:1196` and the `:1333` link definition) to their outcome.
- (4) Repointing targets: fixed. #204 and #205 are real open issues on Ralphovi/autobook, now given with their URLs as `[i204]`/`[i205]`.
- (5) Scope breadth: the brief stands. This bundle is already depth 2 (`split-lineage.json`), and `split --accept` refuses a third split without `--force`, which is the human's call alone. The `held_match`/R1 fix is the v6 sign-off's item (b). It is the stage 1 decoding the table's `confirm`/`create` cells rest on, so splitting it out would leave this child's `search` cells undecidable. NEEDS-HUMAN at sign-off: the human accepts this breadth knowingly or asks for a forced split.
- (6) Step 0 for `decide`: fixed. (Pr) now says 0005 orders the re-check after journal recovery for `apply` only (`0005:2693`), and states nothing for `decide` beyond `0005:1679`. An Open question on `decide`'s order is expected, not a settled order.

## Iteration 1 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 1): rebuilding for the implementation-level findings — C4 Verification (red→green) — Confirm the binding harness checks before sign-off — independent enumeration and the local docs gate passed, while the exact checker scripts and outputs are absent from this leaf and the pytest oracle reports exit 77 for a docs-only patch. `docs/design/specs/review-file/v1.md:735`, `gate-logs/C4-verify.log:10`; C5 Causal adequacy — Reconcile R4 with the preserved R5 outcome — replaying a current evidence-only file with `?` after another current file approves a create can withdraw that approval under R4, while R5 says the same offer leaves the row rejected. `docs/design/specs/review-file/v1.md:740`, `docs/design/specs/review-file/v1.md:835`, `docs/design/specs/review-file/v1.md:1542`; T5 Judgment — Correct C140 and its table row against §8.2 — the final branch accepts a different entry under an already-rebound row, which the source says must abort. `docs/design/specs/review-file/v1.md:757`, `docs/design/specs/review-file/v1.md:1390`, `docs/design/proposals/draft/0005-beancount-ledger.md:1473`; `v1.md:653-658` against `v1.md:1580-1581`: the precedence list settles an order that the patch's own Open question says is not settled. Step 0 puts the version gate (exit 3) before step 2, the stage 1 parse (`v1.md:660`), and the list's rule "An exit at a step ends `decide`: no later step runs" makes that order normative. The new Open question then says "Nor does §10.3 say whether the version gate comes before or after the parse". 0005 orders it the other way for `apply`: it "only then parses the review file and records decisions. Before it records any decision it checks the version gate again" (`0005-beancount-ledger.md:1631-1634`). Failing case: a file with an `m` on a line ID the review never wrote (a parse error, exit 5) is handed to `decide` after a classifier-version bump. By step 0 the answer is exit 3. By the Open question it is undecided. A conformance test written from R4 would pin exit 3. This breaks the brief's (Pr) "Restate nothing. Where 0005 leaves an order open, add an Open question." Fix: take the version gate out of step 0's fixed sequence (or say that its place relative to steps 1–2 is open), so that the normative list and the Open question agree.; `v1.md:786-796` (G2) applied to `confirm` (`v1.md:745`). G2 checks a `confirm` the way §8.2 checks a **chosen** match: the identity resolves to exactly one entry, it passes the predicate, it has the shown fingerprint, and it is unclaimed. A `confirm` records `match_source` `search`, and 0005 accepts a non-chosen match only when "exactly one candidate must remain, and it must be the row's `matched_entry`" (`0005:1735-1737`); "need not be the only candidate" is the chosen-match exemption (`0005:1744-1746`). Failing case: C141 leaves `b8d1c4` `skipped`, which releases P's claim. The user then books P2, also −23,40 EUR to `Ausgaben:Lebensmittel`, dated 2026-10-06, with a different narration and so a different identity. Then F1 is saved as written, which is C143's path. G2 passes: P resolves once, matches its fingerprint and is unclaimed. `decide` therefore records an approved `search` match picking P out of two candidates, which is the rubric's *Double-booking* class "a `match_existing` search … that picks between several candidates". `apply` step 3 would queue the row, so the ledger is not harmed, but `decide`'s recorded state contradicts 0005. Fix: G2 should also require, for a `confirm`, that the row's search still finds exactly that one candidate, or state explicitly that the one-candidate check is left to `apply`.. Deferred, not addressed here: 10 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v1/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 2 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 2): rebuilding for the implementation-level findings — C4 Verification (red→green) — Confirm the binding harness checks before sign-off — independent red→green, docs lint and anchor checks passed, while the named table, ownership, pin and anchor scripts and their outputs were absent from the review bundle. `brief.md:15`, `brief.md:157`, `gate-logs/C4-verify.log:10`; C5 Causal adequacy — Make the live-orphan check cover evidence judgements — a saved `?` with `u` on settlement evidence can reach R5 after its claim becomes orphaned, where R5 and §8.2 require exit 5. `docs/design/specs/review-file/v1.md:687`, `docs/design/specs/review-file/v1.md:744`, `docs/design/specs/review-file/v1.md:836`, `docs/design/proposals/draft/0005-beancount-ledger.md:1442`; `v1.md:799-803` (G2, the new "only candidate" clause for a `confirm`) and `v1.md:1391` (C124, second variant) contradict the brief's K2. They also hit the rubric's *Failure granularity* class: "a per-row problem that halts the batch".; G4 (`v1.md:815-818`) contradicts the interim statement at `v1.md:1585-1587`: "of these, only `?` and leaving the row out are accepted". It also overrides the interim `applied` `keep` row (`v1.md:779`, `no-op — interim`).; **High-class design gap, contained by apply's own check (no ledger harm as specified)**: the withdrawal of a rebind restores a claim without G2. `docs/design/specs/review-file/v1.md:746` (approved / `rebound` / not orphaned / `keep`,`omitted` → "record the withdrawal") together with `:728` ("A `rebound` match gives way to the `matched_entry` … that `human_correction` keeps, which restores the orphaned claim"). G2 (`:793-806`) checks only rows "on which the table records a `confirm` or a `match`". Its file-level accounting covers only "a claim the file releases is free, and one it takes is taken". A claim *restored* by a withdrawal is neither checked nor counted as taken. **Input:** the user's saved file. No attacker is needed, only a natural sequence of edits.. Deferred, not addressed here: 10 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v2/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 3 — carry-forward (from the previous attempt)
- Sign-off rationale: Slice is too big (size backstop tripped: 2 rounds, ~47 KB single-file patch, depth-2 split of #199) and its gates test table shape only, so cell-semantics findings recur every round. Re-plan should: - Split the held_match / R1 decoding record fix out as its own slice. - Make the success criterion falsifiable on owned cells: pin specific (state, decision) -> outcome rows for every settled (S1) item, not just partition/ownership. - Restate inherited labels (K1, K2, (c), (d), A4, G2, G3, v5/v6 decisions) inline in the brief instead of pointing at results/issue_199/brief.md. - Decide up front whether G4 (file-wide evidence-only refusal) and the human_correction column change belong here or in a 0005 amendment; decide the step-1 vs step-2 precedence order (or make it an Open question). - Fix the brief's internal conflicts: (A) amendment list must include v1.md:747, :1196, :1333 for (P); give real tracker issue numbers for #204/#205 link targets. - Address reviewer contradictions: closed-destination live check under the lock; R5 u-on-orphan refusal for applied/unverified interim rows; re-saved `a` on an already-applied row aborting the whole file vs 0005 skip; G3 bypass via two saves.
- Sign-off session carry-forward (captured live, before §9 flattened it):
  Slice is too big (size backstop tripped: 2 rounds, ~47 KB single-file patch, depth-2 split of #199) and its gates test table shape only, so cell-semantics findings recur every round.
  Re-plan should:
  - Split the held_match / R1 decoding record fix out as its own slice.
  - Make the success criterion falsifiable on owned cells: pin specific (state, decision) -> outcome rows for every settled (S1) item, not just partition/ownership.
  - Restate inherited labels (K1, K2, (c), (d), A4, G2, G3, v5/v6 decisions) inline in the brief instead of pointing at results/issue_199/brief.md.
  - Decide up front whether G4 (file-wide evidence-only refusal) and the human_correction column change belong here or in a 0005 amendment; decide the step-1 vs step-2 precedence order (or make it an Open question).
  - Fix the brief's internal conflicts: (A) amendment list must include v1.md:747, :1196, :1333 for (P); give real tracker issue numbers for #204/#205 link targets.
  - Address reviewer contradictions: closed-destination live check under the lock; R5 u-on-orphan refusal for applied/unverified interim rows; re-saved `a` on an already-applied row aborting the whole file vs 0005 skip; G3 bypass via two saves.
- Full previous attempt preserved in `iteration-v3/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).
