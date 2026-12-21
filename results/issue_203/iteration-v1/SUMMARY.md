# Result — issue 203 / review-file-decide-table-decided-rows

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: On `main`, `docs/design/specs/review-file/v1.md` (#198, PR #201) leaves R4
  *Replacement and withdrawal* as a placeholder ("Specified in the next revision (#199)",
  `v1.md:639`). It also defers to #199 the reading of `a` (with or without `u` on the
  proposed match) when the same saved file is read again (`v1.md:357-360`; Open questions
  `:1300-1311`). Without these, #32 (renderer) and #194 (parser) cannot tell what a later
  `decide` does to an earlier decision.
  - **Goal:** specify R4 as the two-stage decision model with one decide table, as in the
    parent brief's *Design*, kept verbatim. Fully decide every cell whose Status is
    `pending`, `approved`, `skipped` or `rejected` and whose Match is not `repaired`.
    Cover every other cell with interim rows.
- Success criterion: In the patched tree:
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
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: 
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

Specify how a saved Autobook review replaces or withdraws decisions on pending, approved, skipped and rejected rows, with interim outcomes for the remaining rows.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Accept the combined R1/R3 decoding and R4 decision scope or reopen planning for the forced split — parser and renderer agreement depends on the proposal recorded with the file, and the rejected iterations are available here only through the brief's prior-art record. `docs/design/specs/review-file/v1.md:351`, `docs/design/specs/review-file/v1.md:644` |
| C2 Reproduction (red pre-fix) | PASS | Stashing the patch reproduced the specification gap on the bundled base: zero decide tables and eight #199 references, leaving ownership and pin checks without a table. `docs/design/specs/review-file/v1.md:642` |
| C3 Change | FAIL | Resolve the contradictory precedence so a file that fails both the version gate and the parse has one specified ordering or an explicitly open ordering. Step 0 puts the version gate before the stage 1 parse, while the open question leaves their order unsettled. `docs/design/specs/review-file/v1.md:650`, `docs/design/specs/review-file/v1.md:1575` |
| C4 Verification (red→green) | NEEDS-HUMAN | Confirm the binding harness checks before sign-off — independent enumeration and the local docs gate passed, while the exact checker scripts and outputs are absent from this leaf and the pytest oracle reports exit 77 for a docs-only patch. `docs/design/specs/review-file/v1.md:735`, `gate-logs/C4-verify.log:10` |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Reconcile R4 with the preserved R5 outcome — replaying a current evidence-only file with `?` after another current file approves a create can withdraw that approval under R4, while R5 says the same offer leaves the row rejected. `docs/design/specs/review-file/v1.md:740`, `docs/design/specs/review-file/v1.md:835`, `docs/design/specs/review-file/v1.md:1542` |
| T1 Structure | PASS | One table partitions all 3,360 combinations without gaps or overlaps, and every named case reference resolves once, giving the parser a unique structural lookup. `docs/design/specs/review-file/v1.md:735` |
| T2 Shape | PASS | The exact patch changes only the draft specification, matching the threat-model gate's no-security-path result. `docs/design/specs/review-file/v1.md:642`, `gate-logs/T2-threat-model.log:10` |
| T3 Runtime | N/A | This patch supplies a draft decision specification and synthetic cases. The collection gate found no dependency, test module or test environment changes. `docs/design/specs/review-file/v1.md:14`, `gate-logs/C4-testenv-collect.log:10` |
| T4 Contribution | N/A | Contribution artifacts are drafted after Check and the substantive audit runs at publish. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN [impl] | Correct C140 and its table row against §8.2 — the final branch accepts a different entry under an already-rebound row, which the source says must abort. `docs/design/specs/review-file/v1.md:757`, `docs/design/specs/review-file/v1.md:1390`, `docs/design/proposals/draft/0005-beancount-ledger.md:1473` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether the settled replay rules and the temporary refusal of applied-orphan repair provide a usable contract for #32 and #194 — the seven pins cover selected outcomes and #204 owns removal of the repair restriction. `docs/design/specs/review-file/v1.md:24`, `docs/design/specs/review-file/v1.md:733`, `docs/design/specs/review-file/v1.md:1566` |

### Reproduction and gate evidence

- I stashed the patch in the disposable target, ran an independent Python enumeration against the base, popped the stash, and reran it against the patched spec. It exited 1 on the base and 0 after restoration. The patched result was one decide table, 3,360 cells, 1,568 correctly marked interim cells, seven passing pins covering 33 combinations, all required case IDs present, and zero #199 references. All 12 proposal links resolved to section anchors. The restored diff matched `patch.diff` byte for byte and passed `git diff --check`. `docs/design/specs/review-file/v1.md:735`, `docs/design/specs/review-file/v1.md:1583`
- The local `nox -s docs` passed, including six docs-check tests and 177 relative links with zero broken. The local `nox -s gate` also passed typos and stopped its other affected sessions at dependency installation because the runner had no distributions for Ruff, mypy, pytest and hatchling. The frozen CI log records all eight sessions passing, including 2,141 passing tests. The collection log records an applicability skip and the pytest verification log records exit 77. The binding T, I, K and proposal-anchor scripts were absent, along with their output, so the independent run covers their observable table and link properties. `noxfile.py:127`, `gate-logs/C4-ci.log:95`, `gate-logs/C4-ci.log:126`, `gate-logs/C4-testenv-collect.log:10`, `gate-logs/C4-verify.log:10`
- I ran `git log --all -- docs/design/specs/review-file/v1.md` in the disposable target. It returned only its synthesized base commit. The brief records that the affected-path history and PR search found merged PR #201, and lists rejected #126 v1–v3 and #199 v1–v6. The rejected patches and parent brief are outside this leaf, so compare those iterations at sign-off where their decisions bear on scope or unpinned outcomes. The target's uncommitted diff matched the supplied patch. `brief.md:233`, `brief.md:247`

### Semantic traces

- **C3.** A handed-back file with a version mismatch and a parse error exposes the precedence conflict. The normative list places the exit-3 version gate in step 0 and the exit-5 parse in step 2. The open question explicitly leaves their relative order open. A parser author needs one statement of the ordering guaranteed by proposal 0005. `docs/design/specs/review-file/v1.md:650`, `docs/design/specs/review-file/v1.md:1575`, `docs/design/proposals/draft/0005-beancount-ledger.md:1640`
- **C5.** Take a row where a current `full` review permits create and the row qualifies to be shown for evidence after rejection. Save `x` on the first review and generate a second review with offer `evidence_only`. Save `a` with no candidate mark in the first review. R4 approves the create and clears the match. The second review remains current in the absence of a re-proposal. Saving it with `?` and candidate lines `-` now selects the R4 combination approved, no match, non-orphaned, other offer, keep, same no, edited no. The result is pending with no approval. R5 promises rejected for that offer and question 27 selects the table. The brief requires the table to preserve unamended R5 outcomes, so an open question cannot settle this as a table override. `docs/design/specs/review-file/v1.md:740`, `docs/design/specs/review-file/v1.md:744`, `docs/design/specs/review-file/v1.md:835`, `docs/design/specs/review-file/v1.md:1542`, `docs/design/proposals/draft/0005-beancount-ledger.md:1640`
- **T5.** After C135, R is the recorded rebound entry. Editing R orphans the current claim. C140 then chooses the edited Q shown in F3, a different candidate. The cell approved, rebound, orphaned, orphan offer, match, same no, edited no records a second rebind. Proposal 0005 gives the same-entry replay exception and then says a different candidate under a rebound row aborts. The case currently teaches the renderer and parser to accept the opposite outcome. `docs/design/specs/review-file/v1.md:1248`, `docs/design/specs/review-file/v1.md:757`, `docs/design/specs/review-file/v1.md:1385`, `docs/design/specs/review-file/v1.md:1390`, `docs/design/proposals/draft/0005-beancount-ledger.md:1473`

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue_203 (R4 decide table, review-file v1)

**Evidence re-run.** I ran the brief's own checkers, read-only, against the patched `v1.md` and against `main`'s copy (`git show HEAD:…`). (T) `check-decision-table.py`: 45 rows, 3360 cells, 0 uncovered, 0 with more than one outcome; exit 1 on main. (I) `check-table-ownership.py --interim`: 0 problems; exit 1 on main. (K) `check-pinned-cells.py`: 7 pins, 0 failing; exit 1 on main. (8) anchors: 12 fragments, 0 unresolved. (P) `grep -c "#199\|i199"` gives 8 on main and 0 when patched. I also checked the partition with my own enumeration of the seven axes, and it agrees. So the red→green is real. It is structural, though: T and I cannot catch a wrong outcome, and K pins only 33 of the 3360 cells. The brief admits this ("Left to judgement"). C4-verify is UNVERIFIABLE because the patch is docs only (`gate-logs/C4-verify.log`, exit 77); that is not a defect. The C4-ci log shows `docs: success`.

**What I tried to refute and could not:** the full partition; all 7 pins, checked by hand against table lines 743–777; A6 sits on the right paragraph (`v1.md:596-603`, R3 *A destination typed over*); the "pending + rebound is unreachable" claim (`v1.md:775`), traced through every transition in the table (typed-over rows clear the match at :748; `x` and `s` keep `rebound` but never make it `pending`); C121, C126, C133, C135–C140 and C147 walked cell by cell against the table; and C124, G2's two-resolutions abort (`v1.md:786-796`). No contradiction found in any of these.

**Findings:**

- NEEDS-HUMAN [impl] — `v1.md:653-658` against `v1.md:1580-1581`: the precedence list settles an order that the patch's own Open question says is not settled. Step 0 puts the version gate (exit 3) before step 2, the stage 1 parse (`v1.md:660`), and the list's rule "An exit at a step ends `decide`: no later step runs" makes that order normative. The new Open question then says "Nor does §10.3 say whether the version gate comes before or after the parse". 0005 orders it the other way for `apply`: it "only then parses the review file and records decisions. Before it records any decision it checks the version gate again" (`0005-beancount-ledger.md:1631-1634`). Failing case: a file with an `m` on a line ID the review never wrote (a parse error, exit 5) is handed to `decide` after a classifier-version bump. By step 0 the answer is exit 3. By the Open question it is undecided. A conformance test written from R4 would pin exit 3. This breaks the brief's (Pr) "Restate nothing. Where 0005 leaves an order open, add an Open question." Fix: take the version gate out of step 0's fixed sequence (or say that its place relative to steps 1–2 is open), so that the normative list and the Open question agree.

- NEEDS-HUMAN [human] — `v1.md:773` (interim `applied` + `create`/`confirm`/…: exit 5), case C14 at `v1.md:1280`, and the Open question at `v1.md:1566-1574`. The Open question lists what the interim rows "refuse what 0005 allows" as the applied-orphan repair, the no-op retry of an applied **rebind or choice**, and the `unverified` staging-only decisions. It leaves out the ordinary case. 0005 §10.3 step 2 (`0005:1706-1715`) treats `a` on an already-`applied` create or `search` row as normal: such rows are dropped or excluded and reported, "never booked again", and the rest of the file is processed. Under the patched table, line 773 turns the whole file into exit 5 (`v1.md:662-663`). Failing case: E6's F1 is decided and applied, so `b8d1c4` is `applied`. The user then re-saves F1 to decide the still-`pending` `c9e2d5` (`m` on Q), leaving `b8d1c4`'s pre-marked `a` as written. The file is current (`v1.md:1250`), and it aborts with exit 5. The same thing happens to a driver's blind retry of `apply --from F1` after a success it did not see, if `apply --from` runs this table. R4 only ever says "`decide`" (`v1.md:644-648`). The patch deleted R1's only sentence naming "`decide`, then `apply --from`" as the second read (patch hunk at `v1.md:352-361`), and R4 does not say whether `apply`'s recording runs stages 1–2. This touches the rubric's *Idempotency* and *Failure granularity* classes. The brief mandates exit 5 for these interim cells, so the human has to accept this knowingly. The minimum fix is to add this omission to the Open question and to state whether `apply --from` runs the table.

- NEEDS-HUMAN [impl] — `v1.md:786-796` (G2) applied to `confirm` (`v1.md:745`). G2 checks a `confirm` the way §8.2 checks a **chosen** match: the identity resolves to exactly one entry, it passes the predicate, it has the shown fingerprint, and it is unclaimed. A `confirm` records `match_source` `search`, and 0005 accepts a non-chosen match only when "exactly one candidate must remain, and it must be the row's `matched_entry`" (`0005:1735-1737`); "need not be the only candidate" is the chosen-match exemption (`0005:1744-1746`). Failing case: C141 leaves `b8d1c4` `skipped`, which releases P's claim. The user then books P2, also −23,40 EUR to `Ausgaben:Lebensmittel`, dated 2026-10-06, with a different narration and so a different identity. Then F1 is saved as written, which is C143's path. G2 passes: P resolves once, matches its fingerprint and is unclaimed. `decide` therefore records an approved `search` match picking P out of two candidates, which is the rubric's *Double-booking* class "a `match_existing` search … that picks between several candidates". `apply` step 3 would queue the row, so the ledger is not harmed, but `decide`'s recorded state contradicts 0005. Fix: G2 should also require, for a `confirm`, that the row's search still finds exactly that one candidate, or state explicitly that the one-candidate check is left to `apply`.

- NEEDS-HUMAN [human] — `v1.md:797-803` (G3) with C128 (`v1.md:1378`). G3 refuses C127's `a` on a `pending`/`search` row whose `held_match` is `null`, because the create "would clear a match the review did not show as the row's proposal". The same file saved first with `s` (or `x`) and then with `a` gets exactly that create (`v1.md:744`), with P and its identical copy both still in the ledger. So G3's guarantee can be bypassed in two saves of one file. The brief scopes G3 to `pending`/`approved` as v5 decision 6 ("R3 refuses no file"). The patch conforms to the brief, but the rubric's *Double-booking* class applies, so the human should confirm the bypass is intended rather than an accident of the scope.

- NEEDS-HUMAN [human] — `v1.md:755` / C130 (`v1.md:1380`) / Open question 26 (`v1.md:1537-1541`). The pinned "orphan has gone → exit 5" cell is illustrated on `c9e2d5`, a line of the multi-currency source `Aktiva:Bank:Waehrungskonto` (`v1.md:1221`). §8.2 explicitly exempts "a line of a multi-currency source account (§7)" from "an `m` under a row that is not orphaned aborts" (`0005:1458-1468`). Taken literally, 0005 would record C130's `m` on R as that row's chosen match. Open question 26 frames the exemptions as covering "some rows". In fact every row whose Match is `chosen` got there through one of those exempt paths (a trade screen, an FX confirmation, a multi-currency line, or a rebind), so the pin contradicts the literal text of 0005 for every non-rebind `chosen` row, not for an edge. The pin is the v6 sign-off's own decision (a), so this is not a builder defect. The human should read Open question 26 knowing how wide it is.

Not raised: DCO, licence and privacy (docs only; the fixtures are visibly synthetic, with made-up names and ULIDs); T4 is deferred to publish.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Advisory security review — review-file R4 decide table (docs only)

**Attacker-reachable inputs touched:** none in code. The patch changes only `docs/design/specs/review-file/v1.md`. It specifies how a future parser and `decide` handle item 5 of the threat model's *Where untrusted input enters* (*the review file as handed back*), so I reviewed it as a design for that surface. No code, test, fixture or dependency changes. The T2 gate log confirms this: "no security-relevant path touched".

**Rubric:** `$PDCA_TARGET/.oss-scanner/threat_model.md` (severity scale under *How we rate severity*), plus the review rubric in `AGENTS.md`.

## Findings

No finding. The spec's rules can't produce any outcome the threat model rates Critical, High or Medium. Here is what I checked against the patched text:

- **Memo text forging or shifting a decision (item 5).** Stage 1 decides whether `a` means a create or a confirm from the review record's `held_match`, which `review-file` writes once and never changes. It never reads that from the file's text or the row's live state (`v1.md:149`, `v1.md:539`, the decoded-decision table under R4). This makes the earlier ambiguity smaller: an old saved file used to be readable as a create where the user meant the match. Line IDs are still parsed by ID.
- **Entry written without approval, or different from what was approved (Critical).** Every table outcome that records `approved` carries the approval from the review record the file's header names. Withdrawals, `skip` and `reject` set it to `null` (`v1.md:692` ff.). A typed-over destination records no approval and only queues the row (R3). Any exit 5 records nothing from the whole file ("Nothing from the file is recorded unless every row passes steps 1 to 4"). That keeps the batch-level failure granularity the rubric asks for.
- **A matched row accepted when its entry no longer passes, resolves twice, or lost its fingerprint (High).** G2 (`v1.md:786`) re-checks every recorded `confirm` and `match`, including the "seen again" ones, under the writer lock. It checks one live resolution, the match predicate, the review fingerprint, and that no other row claims the entry for the same source account and currency. It looks at the file's choices together. C120 and C124 exercise the hostile cases: a claim taken in between, and an identical copy added.
- **Double booking through a create over a live match (High).** G3 (`v1.md:797`) refuses `a` on a `pending` or `approved` row that holds a `search` match when `held_match` is `null` (C127). The exemption for `skipped` and `rejected` rows (`v1.md:744`, C128) is v5 decision 6, which the brief settles, so I don't re-raise it. Any create is still bound by apply's re-check of the baseline the review showed (R3).
- **Write to an entry Autobook did not create, or a change to an `applied` row (Critical/High).** Every interim `applied` and `unverified` cell (`v1.md:770-773`) is either a no-op or exit 5, so it fails closed. A `repaired` row is unreachable. The applied-orphan repair gap is recorded as an Open question (`v1.md:1566`) and tracked in #204/#205, so it's settled as a deferral.
- **Orphaned claims.** For orphaned rows, stage 1 aborts `a`, `s` and `u` under the offer `orphan`. Stage 2 aborts every decision except `x`, or `m` from a review that showed the orphan. No withdrawal drops an orphaned `chosen` or `rebound` claim. A rebind writes nothing to the ledger, and `apply` validates it later.
- **Refusals.** The order of the step 0 checks (exit 3/4/5) is left as an Open question. Every one of them comes before any recording, so leaving the order open can't cause a write.
- **Privacy.** The new example E6 and cases C13, C14 and C116–C149 use only synthetic merchants (`MUSTERMARKT`, `ZETA MARKT`), made-up row IDs and fingerprints, and no IBAN, real memo, document or correspondent.
- **Tests.** The patch ships no executable test, which is expected for a spec revision (C4-verify: "patch ships no test"). The hostile review-file edits are already named as cases: a claim taken in between (C120), an identical entry added (C124), a reverted orphan (C130), a replayed rebind (C136–C140) and interim refusals (C13, C14). The parser (#194) and renderer (#32) work that implements them has to turn those cases into tests. That's outside this diff, so it's not a finding.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Accept the combined R1/R3 decoding and R4 decision scope or reopen planning for the forced split — parser and renderer agreement depends on the proposal recorded with the file, and the rejected iterations are available here only through the brief's prior-art record. `docs/design/specs/review-file/v1.md:351`, `docs/design/specs/review-file/v1.md:644`
- [ ] C4 Verification (red→green) — Confirm the binding harness checks before sign-off — independent enumeration and the local docs gate passed, while the exact checker scripts and outputs are absent from this leaf and the pytest oracle reports exit 77 for a docs-only patch. `docs/design/specs/review-file/v1.md:735`, `gate-logs/C4-verify.log:10`
- [ ] C5 Causal adequacy — Reconcile R4 with the preserved R5 outcome — replaying a current evidence-only file with `?` after another current file approves a create can withdraw that approval under R4, while R5 says the same offer leaves the row rejected. `docs/design/specs/review-file/v1.md:740`, `docs/design/specs/review-file/v1.md:835`, `docs/design/specs/review-file/v1.md:1542`
- [ ] T5 Judgment — Correct C140 and its table row against §8.2 — the final branch accepts a different entry under an already-rebound row, which the source says must abort. `docs/design/specs/review-file/v1.md:757`, `docs/design/specs/review-file/v1.md:1390`, `docs/design/proposals/draft/0005-beancount-ledger.md:1473`
- [ ] Validation — fitness-to-purpose — Decide whether the settled replay rules and the temporary refusal of applied-orphan repair provide a usable contract for #32 and #194 — the seven pins cover selected outcomes and #204 owns removal of the repair restriction. `docs/design/specs/review-file/v1.md:24`, `docs/design/specs/review-file/v1.md:733`, `docs/design/specs/review-file/v1.md:1566`
- [ ] `v1.md:653-658` against `v1.md:1580-1581`: the precedence list settles an order that the patch's own Open question says is not settled. Step 0 puts the version gate (exit 3) before step 2, the stage 1 parse (`v1.md:660`), and the list's rule "An exit at a step ends `decide`: no later step runs" makes that order normative. The new Open question then says "Nor does §10.3 say whether the version gate comes before or after the parse". 0005 orders it the other way for `apply`: it "only then parses the review file and records decisions. Before it records any decision it checks the version gate again" (`0005-beancount-ledger.md:1631-1634`). Failing case: a file with an `m` on a line ID the review never wrote (a parse error, exit 5) is handed to `decide` after a classifier-version bump. By step 0 the answer is exit 3. By the Open question it is undecided. A conformance test written from R4 would pin exit 3. This breaks the brief's (Pr) "Restate nothing. Where 0005 leaves an order open, add an Open question." Fix: take the version gate out of step 0's fixed sequence (or say that its place relative to steps 1–2 is open), so that the normative list and the Open question agree.
- [ ] `v1.md:773` (interim `applied` + `create`/`confirm`/…: exit 5), case C14 at `v1.md:1280`, and the Open question at `v1.md:1566-1574`. The Open question lists what the interim rows "refuse what 0005 allows" as the applied-orphan repair, the no-op retry of an applied **rebind or choice**, and the `unverified` staging-only decisions. It leaves out the ordinary case. 0005 §10.3 step 2 (`0005:1706-1715`) treats `a` on an already-`applied` create or `search` row as normal: such rows are dropped or excluded and reported, "never booked again", and the rest of the file is processed. Under the patched table, line 773 turns the whole file into exit 5 (`v1.md:662-663`). Failing case: E6's F1 is decided and applied, so `b8d1c4` is `applied`. The user then re-saves F1 to decide the still-`pending` `c9e2d5` (`m` on Q), leaving `b8d1c4`'s pre-marked `a` as written. The file is current (`v1.md:1250`), and it aborts with exit 5. The same thing happens to a driver's blind retry of `apply --from F1` after a success it did not see, if `apply --from` runs this table. R4 only ever says "`decide`" (`v1.md:644-648`). The patch deleted R1's only sentence naming "`decide`, then `apply --from`" as the second read (patch hunk at `v1.md:352-361`), and R4 does not say whether `apply`'s recording runs stages 1–2. This touches the rubric's *Idempotency* and *Failure granularity* classes. The brief mandates exit 5 for these interim cells, so the human has to accept this knowingly. The minimum fix is to add this omission to the Open question and to state whether `apply --from` runs the table.
- [ ] `v1.md:786-796` (G2) applied to `confirm` (`v1.md:745`). G2 checks a `confirm` the way §8.2 checks a **chosen** match: the identity resolves to exactly one entry, it passes the predicate, it has the shown fingerprint, and it is unclaimed. A `confirm` records `match_source` `search`, and 0005 accepts a non-chosen match only when "exactly one candidate must remain, and it must be the row's `matched_entry`" (`0005:1735-1737`); "need not be the only candidate" is the chosen-match exemption (`0005:1744-1746`). Failing case: C141 leaves `b8d1c4` `skipped`, which releases P's claim. The user then books P2, also −23,40 EUR to `Ausgaben:Lebensmittel`, dated 2026-10-06, with a different narration and so a different identity. Then F1 is saved as written, which is C143's path. G2 passes: P resolves once, matches its fingerprint and is unclaimed. `decide` therefore records an approved `search` match picking P out of two candidates, which is the rubric's *Double-booking* class "a `match_existing` search … that picks between several candidates". `apply` step 3 would queue the row, so the ledger is not harmed, but `decide`'s recorded state contradicts 0005. Fix: G2 should also require, for a `confirm`, that the row's search still finds exactly that one candidate, or state explicitly that the one-candidate check is left to `apply`.
- [ ] `v1.md:797-803` (G3) with C128 (`v1.md:1378`). G3 refuses C127's `a` on a `pending`/`search` row whose `held_match` is `null`, because the create "would clear a match the review did not show as the row's proposal". The same file saved first with `s` (or `x`) and then with `a` gets exactly that create (`v1.md:744`), with P and its identical copy both still in the ledger. So G3's guarantee can be bypassed in two saves of one file. The brief scopes G3 to `pending`/`approved` as v5 decision 6 ("R3 refuses no file"). The patch conforms to the brief, but the rubric's *Double-booking* class applies, so the human should confirm the bypass is intended rather than an accident of the scope.
- [ ] `v1.md:755` / C130 (`v1.md:1380`) / Open question 26 (`v1.md:1537-1541`). The pinned "orphan has gone → exit 5" cell is illustrated on `c9e2d5`, a line of the multi-currency source `Aktiva:Bank:Waehrungskonto` (`v1.md:1221`). §8.2 explicitly exempts "a line of a multi-currency source account (§7)" from "an `m` under a row that is not orphaned aborts" (`0005:1458-1468`). Taken literally, 0005 would record C130's `m` on R as that row's chosen match. Open question 26 frames the exemptions as covering "some rows". In fact every row whose Match is `chosen` got there through one of those exempt paths (a trade screen, an FX confirmation, a multi-currency line, or a rebind), so the pin contradicts the literal text of 0005 for every non-rebind `chosen` row, not for an edge. The pin is the v6 sign-off's own decision (a), so this is not a builder defect. The human should read Open question 26 knowing how wide it is.
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/specs/review-file/v1.md)
- [ ] **No tracker record to check the brief against.** This sandbox has only `brief.md`. There is no `notes.json`, no `sources/` and no `dependency-state.json`. So these brief claims cannot be checked against the thread: the problem statement, "#199 and #126 have no tracker comments" (Prior-art), and the ordering "#204 depends on this". The whole design comes from a "Binding input" that lives outside both the bundle and the target (`results/issue_199/brief.md` and its v5/v6 sign-off carry-forwards in autobook-pdca). Every **(S1)** item (K1, K2, (c), (d), A4, G2, G3, "v5 decision 3/6/9", "v6 sign-off (a)/(b)") is named by a label that is never defined in this brief. Do and the reviewers have to read that file to know what K1/K2/(c)/(d)/A4 mean. The brief should either restate those settled rules inline or attach the parent brief to the bundle.
- [ ] **The success criterion cannot catch the failure that sank the last three attempts.** The brief says "v4–v6 used this table shape, and their cell semantics were rejected at sign-off". The only deterministic red→green gates are (T) shape/partition/named cases, (I) interim ownership, and (P) a grep count. All three test **form**, not whether a cell is right. The brief admits this: "Left to judgement: whether each decided cell is *right* against 0005 … Only about a third of the cells are judged here." So a v7 that repeats the v6 semantics turns every gate green. **(O)** ("No sentence … states an outcome the table covers"; "agrees with every unamended #198 rule") is also a reviewer judgement over a 3 360-cell table, with no command behind it. The plan should name a falsifiable check for the settled cells it owns. For example, (T) could assert specific (state, decision) → outcome rows for every S1 item: G2 exit 5, G3 exit 5 on `pending`/`approved` with `Edited = no` and not exit 5 on `skipped`/`rejected`, the orphan-gone `chosen` → exit 5, and v5-d3 `approved`/`search` + `match` with `Same = yes` → `chosen`. Without that, Check cannot be falsified on the very point where earlier attempts failed.
- [ ] **(A) "Only these" amendments conflicts with (P) and (C).** (P) needs zero `#199|i199` hits and has the remaining deferrals point to #204's or #205's issue. That rewrites `v1.md:747` (R6, "**`unverified` rows.** Specified in the next revision (#199).") and `v1.md:1196` (Open question 12, "the next revision ([#199][i199]) takes it"). Neither line is in A5's list (`:41-42`, `:357-360`, `:639`, `:809-811`, `:1300-1311`). (C) also says "R6 … unchanged except by (A)". As written, Do has to break either (A)/(C) or (P). A5 should list `:747`, `:1196` and the `:1333` link definition.
- [ ] **The repointing targets are not resolvable.** (P) and the closing note say "point at #204's issue", "#205's issue", "replaced by link definitions for those issues", "closes its own issue", but no GitHub issue number is given for any of the three children. "#203/#204/#205" look like split/bundle ids, yet the brief also uses `#NNN` for real tracker issues (#198, #199, #201, #32, #194). For a Markdown link to point anywhere, it needs a real `https://github.com/Ralphovi/autobook/issues/N`. If those issues don't exist yet, Do will have to invent numbers or leave dangling links ((6) "Links stay links"). The brief should state the real issue numbers, or say how to resolve them.
- [ ] **The scope is several changes under one title.** Besides "specify R4", the plan also: changes the record shape (A1 `held_match`, a schema change to `reviews.baselines`, which `v1.md:1310-1311` explicitly said v1 would not change); rewrites R1's automatic-match paragraph and the `:338-342` abort bullets (A2); narrows R3's typed-over rule for four row classes (A6 "wide"); adds two file-level refusal rules (G2, G3); adds a normative precedence order; and writes 34+ cases plus interim C13/C14 and Open-question edits. "Difficulty: high" admits it reaches R1, R3, R4, *Conventions*, *Conformance* and *Open questions*. A1 + the R1 paragraph (the `held_match` record fix that closes Open question `:1300-1311`) is a separate fix that can be checked on its own, and could be split out to shrink the review surface. At minimum, the human should accept this breadth knowingly, given six rejected iterations.
- [ ] **The order in precedence step 0 is applied to `decide`, but 0005 states part of it only for `apply`.** The brief's step 0 is lstat/fstat/fstatfs, then the lock, then "the re-check of the file (exit 5), the live batch journal (exit 4) and the version gate (exit 3), in the order 0005 states". 0005 §12 `:2693` orders "Under the lock, **and for `apply` after any journal recovery** (§10.3)". §10.3 `:1679` says only that "`decide` takes the same lock, and refuses while a batch journal exists", and gives no order against the §12 re-check. So for `decide`, the relative order of the exit-5 re-check and the exit-4 journal refusal is not something 0005 states. Under the brief's own rule ("Where 0005 leaves an order open, add an Open question"), that should be an expected Open question, not presented as settled.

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
- Iteration delta (if iterating): Auto-iterate (round 1): rebuilding for the implementation-level findings — C4 Verification (red→green) — Confirm the binding harness checks before sign-off — independent enumeration and the local docs gate passed, while the exact checker scripts and outputs are absent from this leaf and the pytest oracle reports exit 77 for a docs-only patch. `docs/design/specs/review-file/v1.md:735`, `gate-logs/C4-verify.log:10`; C5 Causal adequacy — Reconcile R4 with the preserved R5 outcome — replaying a current evidence-only file with `?` after another current file approves a create can withdraw that approval under R4, while R5 says the same offer leaves the row rejected. `docs/design/specs/review-file/v1.md:740`, `docs/design/specs/review-file/v1.md:835`, `docs/design/specs/review-file/v1.md:1542`; T5 Judgment — Correct C140 and its table row against §8.2 — the final branch accepts a different entry under an already-rebound row, which the source says must abort. `docs/design/specs/review-file/v1.md:757`, `docs/design/specs/review-file/v1.md:1390`, `docs/design/proposals/draft/0005-beancount-ledger.md:1473`; `v1.md:653-658` against `v1.md:1580-1581`: the precedence list settles an order that the patch's own Open question says is not settled. Step 0 puts the version gate (exit 3) before step 2, the stage 1 parse (`v1.md:660`), and the list's rule "An exit at a step ends `decide`: no later step runs" makes that order normative. The new Open question then says "Nor does §10.3 say whether the version gate comes before or after the parse". 0005 orders it the other way for `apply`: it "only then parses the review file and records decisions. Before it records any decision it checks the version gate again" (`0005-beancount-ledger.md:1631-1634`). Failing case: a file with an `m` on a line ID the review never wrote (a parse error, exit 5) is handed to `decide` after a classifier-version bump. By step 0 the answer is exit 3. By the Open question it is undecided. A conformance test written from R4 would pin exit 3. This breaks the brief's (Pr) "Restate nothing. Where 0005 leaves an order open, add an Open question." Fix: take the version gate out of step 0's fixed sequence (or say that its place relative to steps 1–2 is open), so that the normative list and the Open question agree.; `v1.md:786-796` (G2) applied to `confirm` (`v1.md:745`). G2 checks a `confirm` the way §8.2 checks a **chosen** match: the identity resolves to exactly one entry, it passes the predicate, it has the shown fingerprint, and it is unclaimed. A `confirm` records `match_source` `search`, and 0005 accepts a non-chosen match only when "exactly one candidate must remain, and it must be the row's `matched_entry`" (`0005:1735-1737`); "need not be the only candidate" is the chosen-match exemption (`0005:1744-1746`). Failing case: C141 leaves `b8d1c4` `skipped`, which releases P's claim. The user then books P2, also −23,40 EUR to `Ausgaben:Lebensmittel`, dated 2026-10-06, with a different narration and so a different identity. Then F1 is saved as written, which is C143's path. G2 passes: P resolves once, matches its fingerprint and is unclaimed. `decide` therefore records an approved `search` match picking P out of two candidates, which is the rubric's *Double-booking* class "a `match_existing` search … that picks between several candidates". `apply` step 3 would queue the row, so the ledger is not harmed, but `decide`'s recorded state contradicts 0005. Fix: G2 should also require, for a `confirm`, that the row's search still finds exactly that one candidate, or state explicitly that the one-candidate check is left to `apply`.. Deferred, not addressed here: 10 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-10

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 6 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
