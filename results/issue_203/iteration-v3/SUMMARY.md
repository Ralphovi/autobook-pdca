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

Specify how a saved review file replaces or withdraws decisions for pending, approved, skipped and rejected rows.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines the replay invariant, the rows this revision owns, and the precedence decisions it leaves open for the renderer and parser. `brief.md:11`, `brief.md:98`, `brief.md:183` |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, the base had zero decide tables and eight #199 references, leaving a replay without a defined outcome. `docs/design/specs/review-file/v1.md:642` |
| C3 Change | NEEDS-HUMAN | Confirm the scope of settling `held_match` with R4 and adopting G4’s evidence-only refusal — that policy can reject the whole file when another current review has decided one of its listed rows. `brief.md:264`, `docs/design/specs/review-file/v1.md:358`, `docs/design/specs/review-file/v1.md:825`, `docs/design/specs/review-file/v1.md:1582` |
| C4 Verification (red→green) | NEEDS-HUMAN | Confirm the binding harness checks at sign-off — independent red→green, docs lint and spelling ran, while the named checker scripts and outputs are absent from this leaf and the frozen pytest oracle exited 77. `brief.md:157`, `brief.md:224`, `gate-logs/C4-verify.log:10` |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Give live destination validation an explicit place under the lock — a syntactically valid create with a closed destination can reach the record outcome without a defined §12 check. `docs/design/specs/review-file/v1.md:623`, `docs/design/specs/review-file/v1.md:646`, `docs/design/specs/review-file/v1.md:659`, `docs/design/specs/review-file/v1.md:750`, `docs/design/proposals/draft/0005-beancount-ledger.md:2648` |
| T1 Structure | PASS | The patch touches one draft spec, uses the existing requirements and cases sections, and preserves all 97 existing case rows and the R2, R5 and R6 FX/no-create text. `docs/design/specs/review-file/v1.md:642`, `docs/design/specs/review-file/v1.md:1250`, `docs/design/specs/review-file/v1.md:1296` |
| T2 Shape | PASS | Independent enumeration covered all 3,360 cells exactly once, with 1,568 interim cells and all seven outcome pins satisfied. The threat-model gate found no security-relevant path touched. `docs/design/specs/review-file/v1.md:742`, `docs/design/specs/review-file/v1.md:778`, `gate-logs/T2-threat-model.log:10` |
| T3 Runtime | N/A | This revision specifies behavior in Markdown. The collection gate skipped because the patch changes no dependencies, test modules or test environment files. `docs/design/specs/review-file/v1.md:642`, `gate-logs/C4-testenv-collect.log:10` |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution audit runs at publish. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN [impl] | Preserve R5’s live-orphan refusal for interim `keep` — an otherwise legal `?` with `u` on an applied row orphaned since rendering has a table no-op and an R5 exit 5, while G4 excludes it. `docs/design/specs/review-file/v1.md:780`, `docs/design/specs/review-file/v1.md:831`, `docs/design/specs/review-file/v1.md:855`, `docs/design/specs/review-file/v1.md:1617` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether the unpinned outcomes give the renderer and parser the intended replay policy, and confirm the affected-path history against closed and rejected work before adopting it. The brief records the prior-art search, while the disposable target has only its snapshot commit. `brief.md:180`, `brief.md:247`, `docs/design/specs/review-file/v1.md:742` |

### Re-run evidence

- The target’s diff matched `patch.diff` before and after the stash cycle. The independent enumeration exited 1 on the base and 0 after restoration. It also checked the 36 expected new case IDs, all case references in the table, and 12 section anchors into proposal 0005.
- Local `nox -s docs typos` passed, with 177 relative links checked and zero broken. The local full gate reached the same successful docs and spelling sessions, but package installation prevented the other sessions from completing. The frozen full CI run completed all eight sessions and recorded 2,141 passing tests, one skip and 15 deselections. Its docs checks passed. `gate-logs/C4-ci.log:94`, `gate-logs/C4-ci.log:112`, `gate-logs/C4-ci.log:126`
- The frozen pytest verification log records the docs-only exit 77. The brief names the table, ownership, pin and section-anchor validators. Their scripts and exact run outputs were unavailable in the leaf, so the results above come from an independent check. `gate-logs/C4-verify.log:7`, `brief.md:16`, `brief.md:82`, `brief.md:157`

### Replay cases to reconcile

- **C5.** In E6’s F1, mark `c9e2d5` as `a` and type a closed expense account over the proposed expense account. With neither destination one of the user’s own accounts, R3 sees no change to the searches. Stage 1 has only the file and record, so it cannot tell whether the account is open in the ledger. The stage 2 create row records approval and points to G3, which only checks for a displaced search match. Proposal 0005 requires exit 5 and no decisions recorded for the closed account. Place that existing live check in the under-lock sequence and cover the case. `docs/design/specs/review-file/v1.md:623`, `docs/design/specs/review-file/v1.md:679`, `docs/design/specs/review-file/v1.md:750`, `docs/design/specs/review-file/v1.md:815`, `docs/design/specs/review-file/v1.md:1265`, `docs/design/proposals/draft/0005-beancount-ledger.md:2648`
- **T5.** Extend C108 to an applied match. Keep the current review that showed settlement evidence, apply the match from another current file, edit the matched entry to orphan the claim, then save the earlier `?` and `u` again. The saved offer still permits the marks at stage 1. R5 requires exit 5 for the live orphan, but the interim `keep` row and G4 exclusion leave that check without a place. Preserve R5’s refusal while keeping the interim disposition of the row decision. `docs/design/specs/review-file/v1.md:780`, `docs/design/specs/review-file/v1.md:831`, `docs/design/specs/review-file/v1.md:855`, `docs/design/specs/review-file/v1.md:1393`, `docs/design/specs/review-file/v1.md:1617`

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 203, R4 decide table (docs-only)

**Evidence re-run (the brief's red→green, harness scripts run read-only against `main`'s and the patched `v1.md`):**

| Check | `main` (`git show HEAD:…/v1.md`) | patched |
|---|---|---|
| (T) `check-decision-table.py` | exit 1, "found 0" | exit 0: 46 rows, 3360 cells, 0 uncovered, 0 with more than one outcome |
| (I) `check-table-ownership.py --interim …` | exit 1 | exit 0: 1568 interim cells, 0 problems |
| (K) `check-pinned-cells.py` | exit 1 | exit 0: 7 pins, 0 failing |
| (P) `grep -c "#199\|i199"` | 8 | 0; `#204` 3, `#205` 5 |
| (8) `check-0005-anchors.py` | – | 12 fragments, 0 unresolved |

- `gate-logs/C4-ci.log` shows `nox -s gate` green, `docs` included. C4-verify exits 77 (UNVERIFIABLE) because the patch is docs-only, which the brief expects.
- The deterministic proof holds. It is still only structural: the partition, the interim ownership and the 7 pinned cells. About two thirds of the cells are judged by nobody but the reviewer and the human.
- I tried to break the following and could not:
  - the 7 pins;
  - K1 (stage 1 aborts `a`/`s`/`u` under offer `orphan`);
  - G2 counting a restored rebind claim (C139);
  - G2 leaving the one-candidate check to `apply` (C124);
  - the iteration-1 version-gate fix (`v1.md:669-674` now leaves it open);
  - the `held_match` fix for ordinary matched rows (C116/C117).
- The findings below are what is left.

## Findings

- NEEDS-HUMAN [impl] — The patch leaves R5's "`u` … MUST abort: always on an orphaned row" (`docs/design/specs/review-file/v1.md:854-855`, unamended and citing R4) without enforcement for `applied` and `unverified` rows.
  - G4's second bullet covers only "a `pending` or `approved` row whose claim is orphaned at `decide`" (`v1.md:831-835`).
  - `v1.md:837-838` and the interim Open question (`v1.md:1606-1607`: "G4 does not reach these rows, so R5's refusal of `u` … is decided with them too") hand these rows to the interim rows. The interim `applied`/`unverified` `keep` rows (`v1.md:778`, `v1.md:780`) say `no-op`.
  - **Failing case:** a row with settlement evidence (offer `full`) is reviewed while `pending`. Another file confirms and applies it. The user then edits its matched entry P, which makes an applied orphan (§8.2). The first review is still current, and is saved with `?` on the row and `u` on a settlement-evidence line.
  - By R5 that is exit 5. By R4 it is an interim no-op, with R5's judgement recorded under `unrelated`. Two normative sentences give two outcomes.
  - This breaks the brief's (I): "Where an unamended #198 rule states an outcome for such a cell, the interim row carries that outcome and cites it".
  - Fix: extend G4's `u`-on-orphan bullet to every status, or have the interim rows carry R5's exit 5 for a listed row with `u` whose claim is orphaned.
- NEEDS-HUMAN [human] — The patch fixes an order that 0005 leaves open. Precedence step 1, the stale-review refusal (exit 3), comes before step 2, the parse (exit 5) (`v1.md:658-660`), and "no later step runs" makes that order normative.
  - 0005 does not order these two for `decide`. For `apply` it describes the "current review" refusal after "only then parses the review file" (`docs/design/proposals/draft/0005-beancount-ledger.md:1631-1645`).
  - This is the same textual ground on which the patch itself calls the version gate's place open (`v1.md:669-674`). One of the stale-review conditions, "a row that is not in that review at all" (`0005:1645`), cannot even be judged without reading the file's row IDs.
  - The new Open question (`v1.md:1610-1619`) lists the stale-review refusal only as something the version gate falls "among". It does not say that step 1 against step 2 is itself unfixed.
  - **Failing case:** a file listing a row whose revision changed (exit 3), plus an unknown status character on another line (exit 5). A conformance test from R4 pins exit 3; 0005 does not decide it.
  - The brief binds steps 1–5 to the parent brief but also says "Where 0005 leaves an order open, add an Open question". The human must pick which clause wins.
- NEEDS-HUMAN [human] — G4 is a third file-level rule that the brief does not list.
  - The brief's scope and (O) allow only "the file-level rules G2 and G3" as step-4 overrides. The patch adds G4 (`v1.md:663-664`, `v1.md:822-835`).
  - G4's first bullet, the evidence-only review of a row decided since, turns into exit 5 a file whose `?`/`x` 0005 does not refuse. That is a spec-level choice, and Open question 27 (`v1.md:1582-1585`) admits it.
  - G4 was added to answer earlier C5 findings, and it is defensible. But it widens the brief's enumerated rule set and the set of files `decide` refuses, so the human should accept it knowingly.
- NEEDS-HUMAN [human] — R4 changes what a 0005 staging column holds.
  - `v1.md:733-734` makes it normative that "`human_correction` keeps the former `matched_entry` and `match_source`". C139's expected outcome depends on it ("`match_source` `chosen` back from `human_correction`", `v1.md:1422`).
  - 0005 defines `human_correction` as one column holding "the old value" of `matched_entry` (`0005:1454`, schema `0005:2525`). Its `match_source` comment says that withdrawing a `chosen` match "restores no orphan" (`0005:2514`).
  - Open question 25 (`v1.md:1569-1576`) flags the choice "to confirm". Its first sentence also restates the outcome of table row `v1.md:755` (the typed-over `a` on a `skipped`/`rejected` row). That is a small breach of (O)'s "no added sentence states an outcome the table covers".
  - Widening a staging column's meaning belongs in 0005 and the architecture doc (AGENTS.md *Docs currency*), not only in a review-file spec. The human should decide whether to accept it here or route it to a 0005 amendment.
- No refutation of the deterministic evidence. Every claimed red→green reproduces, as shown above, and no gate failure is due to the environment.
<!-- pdca:leaf-complete -->

### Advisory — security-review

# Advisory security review — issue_203 (R4 decide table, docs-only)

Attacker-reachable inputs this diff touches: threat model *Where untrusted input enters* item 5, **the review file as handed back** (the user's marks are trusted intent; memo text echoed in it is counterparty-controlled), and item 4, **the ledger's other writers** (a hand-written entry edited, copied or reverted between `review-file` and `decide`). The change is spec text only (`docs/design/specs/review-file/v1.md`). No code, fixture data file or dependency changes, and none of the OFX, model, paperless or credential paths is touched.

## Findings

No finding. Here is what I checked against the threat model's severity scale and the rubric's *Ledger writes*, *Idempotency*, *Double-booking*, *Failure granularity* and *Privacy* classes:

- **Memo text forging or shifting a decision (item 5, Critical class "review file shows something other than what is written").** The new stage 1 decodes `a` as a create or a confirm from the review record's `held_match`, never from the file's text or the row's live state (`target/docs/design/specs/review-file/v1.md:539`, `:690`, `:695`). `held_match` is written once and is immutable (R3, "None of `offer`, `lines`, `shown` and `held_match` changes afterwards"). The row format is not touched, so a memo cannot reach a new parse surface. This also closes the #198 gap where a replayed file could be read as a create the user did not mean. No finding.
- **A matched entry taken without a live check (item 4, High classes "chosen match accepted although its entry no longer has the review fingerprint", "identity resolves to more than one entry", "claim in one currency stands in for another").** Every table outcome that writes or restores `matched_entry` is a confirm, a chosen match, a rebind, the same choice or rebind seen again, or a withdrawn rebind. G2 covers all of them (`v1.md:794`): one live resolution, the predicate, the shown fingerprint, and an unclaimed entry per source account **and currency**, with the file's releases and takes counted together. Cases C120, C124 (first variant), C139 and C140 cover an edit, a copy and a revert made after the review. The one-candidate condition of §10.3 step 3 is left to `apply`, which queues the row, so no booking passes on it. No finding.
- **Replay and idempotency.** A file decided again yields the same decoded decision (`v1.md:695`). `applied` and `unverified` rows refuse everything but `?`/omitted (exit 5, `v1.md:778-781`). That fails closed: no path re-opens an `applied` row to a second create. The cost is availability, which the new Open question records. A refusal records nothing (`v1.md:676`) and `decide` writes no ledger file. No finding.
- **Old-but-current files re-deciding a row after `x`/`s`** (for example `v1.md:751`: a `rejected` row and a later `a` from an earlier current review). This is the user's own saved decision and is disclosed as Open question 24. It is a known design choice ("a user who approves a wrong booking gets it"), not an attacker path. Not raised.
- **Privacy / fixtures (rubric *Privacy*, item 7 of the brief).** E6 and C116–C149 use synthetic payees (`MUSTERMARKT`, `ZETA MARKT`), synthetic accounts and illustrative IDs. They contain no IBAN, real memo, document or correspondent. No finding.
- **Test coverage of the attacker-reachable case.** For a docs-only patch the "test" is the Cases table. It covers the adversarial-timing paths (entry edited, copied or reverted after the review; claim taken by another row in between), not only the friendly path. `C4-verify` is UNVERIFIABLE by construction (docs-only). `C4-ci` passed (`gate-logs/C4-ci.log`, `docs: success`). `T2-threat-model` reports "no security-relevant path touched" (`gate-logs/T2-threat-model.log`), which agrees with this review.

No attacker-reachable input gains new capability from this diff. The new rules make the existing trust boundaries stricter: decode from the record, and check the live claim under the lock.
<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C3 Change — Confirm the scope of settling `held_match` with R4 and adopting G4’s evidence-only refusal — that policy can reject the whole file when another current review has decided one of its listed rows. `brief.md:264`, `docs/design/specs/review-file/v1.md:358`, `docs/design/specs/review-file/v1.md:825`, `docs/design/specs/review-file/v1.md:1582`
- [ ] C4 Verification (red→green) — Confirm the binding harness checks at sign-off — independent red→green, docs lint and spelling ran, while the named checker scripts and outputs are absent from this leaf and the frozen pytest oracle exited 77. `brief.md:157`, `brief.md:224`, `gate-logs/C4-verify.log:10`
- [ ] C5 Causal adequacy — Give live destination validation an explicit place under the lock — a syntactically valid create with a closed destination can reach the record outcome without a defined §12 check. `docs/design/specs/review-file/v1.md:623`, `docs/design/specs/review-file/v1.md:646`, `docs/design/specs/review-file/v1.md:659`, `docs/design/specs/review-file/v1.md:750`, `docs/design/proposals/draft/0005-beancount-ledger.md:2648`
- [ ] T5 Judgment — Preserve R5’s live-orphan refusal for interim `keep` — an otherwise legal `?` with `u` on an applied row orphaned since rendering has a table no-op and an R5 exit 5, while G4 excludes it. `docs/design/specs/review-file/v1.md:780`, `docs/design/specs/review-file/v1.md:831`, `docs/design/specs/review-file/v1.md:855`, `docs/design/specs/review-file/v1.md:1617`
- [ ] Validation — fitness-to-purpose — Decide whether the unpinned outcomes give the renderer and parser the intended replay policy, and confirm the affected-path history against closed and rejected work before adopting it. The brief records the prior-art search, while the disposable target has only its snapshot commit. `brief.md:180`, `brief.md:247`, `docs/design/specs/review-file/v1.md:742`
- [ ] The patch leaves R5's "`u` … MUST abort: always on an orphaned row" (`docs/design/specs/review-file/v1.md:854-855`, unamended and citing R4) without enforcement for `applied` and `unverified` rows.
- [ ] The patch fixes an order that 0005 leaves open. Precedence step 1, the stale-review refusal (exit 3), comes before step 2, the parse (exit 5) (`v1.md:658-660`), and "no later step runs" makes that order normative.
- [ ] G4 is a third file-level rule that the brief does not list.
- [ ] R4 changes what a 0005 staging column holds.
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/specs/review-file/v1.md)
- [ ] **No tracker record to check the brief against.** This sandbox has only `brief.md`. There is no `notes.json`, no `sources/` and no `dependency-state.json`. So these brief claims cannot be checked against the thread: the problem statement, "#199 and #126 have no tracker comments" (Prior-art), and the ordering "#204 depends on this". The whole design comes from a "Binding input" that lives outside both the bundle and the target (`results/issue_199/brief.md` and its v5/v6 sign-off carry-forwards in autobook-pdca). Every **(S1)** item (K1, K2, (c), (d), A4, G2, G3, "v5 decision 3/6/9", "v6 sign-off (a)/(b)") is named by a label that is never defined in this brief. Do and the reviewers have to read that file to know what K1/K2/(c)/(d)/A4 mean. The brief should either restate those settled rules inline or attach the parent brief to the bundle.
- [ ] **The success criterion cannot catch the failure that sank the last three attempts.** The brief says "v4–v6 used this table shape, and their cell semantics were rejected at sign-off". The only deterministic red→green gates are (T) shape/partition/named cases, (I) interim ownership, and (P) a grep count. All three test **form**, not whether a cell is right. The brief admits this: "Left to judgement: whether each decided cell is *right* against 0005 … Only about a third of the cells are judged here." So a v7 that repeats the v6 semantics turns every gate green. **(O)** ("No sentence … states an outcome the table covers"; "agrees with every unamended #198 rule") is also a reviewer judgement over a 3 360-cell table, with no command behind it. The plan should name a falsifiable check for the settled cells it owns. For example, (T) could assert specific (state, decision) → outcome rows for every S1 item: G2 exit 5, G3 exit 5 on `pending`/`approved` with `Edited = no` and not exit 5 on `skipped`/`rejected`, the orphan-gone `chosen` → exit 5, and v5-d3 `approved`/`search` + `match` with `Same = yes` → `chosen`. Without that, Check cannot be falsified on the very point where earlier attempts failed.
- [ ] **(A) "Only these" amendments conflicts with (P) and (C).** (P) needs zero `#199|i199` hits and has the remaining deferrals point to #204's or #205's issue. That rewrites `v1.md:747` (R6, "**`unverified` rows.** Specified in the next revision (#199).") and `v1.md:1196` (Open question 12, "the next revision ([#199][i199]) takes it"). Neither line is in A5's list (`:41-42`, `:357-360`, `:639`, `:809-811`, `:1300-1311`). (C) also says "R6 … unchanged except by (A)". As written, Do has to break either (A)/(C) or (P). A5 should list `:747`, `:1196` and the `:1333` link definition.
- [ ] **The repointing targets are not resolvable.** (P) and the closing note say "point at #204's issue", "#205's issue", "replaced by link definitions for those issues", "closes its own issue", but no GitHub issue number is given for any of the three children. "#203/#204/#205" look like split/bundle ids, yet the brief also uses `#NNN` for real tracker issues (#198, #199, #201, #32, #194). For a Markdown link to point anywhere, it needs a real `https://github.com/Ralphovi/autobook/issues/N`. If those issues don't exist yet, Do will have to invent numbers or leave dangling links ((6) "Links stay links"). The brief should state the real issue numbers, or say how to resolve them.
- [ ] **The scope is several changes under one title.** Besides "specify R4", the plan also: changes the record shape (A1 `held_match`, a schema change to `reviews.baselines`, which `v1.md:1310-1311` explicitly said v1 would not change); rewrites R1's automatic-match paragraph and the `:338-342` abort bullets (A2); narrows R3's typed-over rule for four row classes (A6 "wide"); adds two file-level refusal rules (G2, G3); adds a normative precedence order; and writes 34+ cases plus interim C13/C14 and Open-question edits. "Difficulty: high" admits it reaches R1, R3, R4, *Conventions*, *Conformance* and *Open questions*. A1 + the R1 paragraph (the `held_match` record fix that closes Open question `:1300-1311`) is a separate fix that can be checked on its own, and could be split out to shrink the review surface. At minimum, the human should accept this breadth knowingly, given six rejected iterations.
- [ ] **The order in precedence step 0 is applied to `decide`, but 0005 states part of it only for `apply`.** The brief's step 0 is lstat/fstat/fstatfs, then the lock, then "the re-check of the file (exit 5), the live batch journal (exit 4) and the version gate (exit 3), in the order 0005 states". 0005 §12 `:2693` orders "Under the lock, **and for `apply` after any journal recovery** (§10.3)". §10.3 `:1679` says only that "`decide` takes the same lock, and refuses while a batch journal exists", and gives no order against the §12 re-check. So for `decide`, the relative order of the exit-5 re-check and the exit-4 journal refusal is not something 0005 states. Under the brief's own rule ("Where 0005 leaves an order open, add an Open question"), that should be an expected Open question, not presented as settled.
- [ ] size backstop — this slice is behaving oversized: 2 round(s) already spent (threshold 2). Recommend answering `iterate-plan` at sign-off and authoring the split in the re-plan (`pdca split`), rather than `iterate-do`: a slice that is too big yields implementation-shaped findings every round, and splitting authors briefs, which is Plan's beat.
- [ ] C1 Spec — Accept the combined R1/R3 decoding and R4 decision scope or reopen planning for the forced split — parser and renderer agreement depends on the proposal recorded with the file, and the rejected iterations are available here only through the brief's prior-art record. `docs/design/specs/review-file/v1.md:351`, `docs/design/specs/review-file/v1.md:644`
- [ ] `v1.md:773` (interim `applied` + `create`/`confirm`/…: exit 5), case C14 at `v1.md:1280`, and the Open question at `v1.md:1566-1574`. The Open question lists what the interim rows "refuse what 0005 allows" as the applied-orphan repair, the no-op retry of an applied **rebind or choice**, and the `unverified` staging-only decisions. It leaves out the ordinary case. 0005 §10.3 step 2 (`0005:1706-1715`) treats `a` on an already-`applied` create or `search` row as normal: such rows are dropped or excluded and reported, "never booked again", and the rest of the file is processed. Under the patched table, line 773 turns the whole file into exit 5 (`v1.md:662-663`). Failing case: E6's F1 is decided and applied, so `b8d1c4` is `applied`. The user then re-saves F1 to decide the still-`pending` `c9e2d5` (`m` on Q), leaving `b8d1c4`'s pre-marked `a` as written. The file is current (`v1.md:1250`), and it aborts with exit 5. The same thing happens to a driver's blind retry of `apply --from F1` after a success it did not see, if `apply --from` runs this table. R4 only ever says "`decide`" (`v1.md:644-648`). The patch deleted R1's only sentence naming "`decide`, then `apply --from`" as the second read (patch hunk at `v1.md:352-361`), and R4 does not say whether `apply`'s recording runs stages 1–2. This touches the rubric's *Idempotency* and *Failure granularity* classes. The brief mandates exit 5 for these interim cells, so the human has to accept this knowingly. The minimum fix is to add this omission to the Open question and to state whether `apply --from` runs the table.
- [ ] `v1.md:797-803` (G3) with C128 (`v1.md:1378`). G3 refuses C127's `a` on a `pending`/`search` row whose `held_match` is `null`, because the create "would clear a match the review did not show as the row's proposal". The same file saved first with `s` (or `x`) and then with `a` gets exactly that create (`v1.md:744`), with P and its identical copy both still in the ledger. So G3's guarantee can be bypassed in two saves of one file. The brief scopes G3 to `pending`/`approved` as v5 decision 6 ("R3 refuses no file"). The patch conforms to the brief, but the rubric's *Double-booking* class applies, so the human should confirm the bypass is intended rather than an accident of the scope.
- [ ] `v1.md:755` / C130 (`v1.md:1380`) / Open question 26 (`v1.md:1537-1541`). The pinned "orphan has gone → exit 5" cell is illustrated on `c9e2d5`, a line of the multi-currency source `Aktiva:Bank:Waehrungskonto` (`v1.md:1221`). §8.2 explicitly exempts "a line of a multi-currency source account (§7)" from "an `m` under a row that is not orphaned aborts" (`0005:1458-1468`). Taken literally, 0005 would record C130's `m` on R as that row's chosen match. Open question 26 frames the exemptions as covering "some rows". In fact every row whose Match is `chosen` got there through one of those exempt paths (a trade screen, an FX confirmation, a multi-currency line, or a rebind), so the pin contradicts the literal text of 0005 for every non-rebind `chosen` row, not for an edge. The pin is the v6 sign-off's own decision (a), so this is not a builder defect. The human should read Open question 26 knowing how wide it is.
- [ ] C1 Spec — Accept the planned breadth or split it again — ordinary-match decoding, replay semantics and claim reassignment together define what #32 and #194 must implement. `docs/design/specs/review-file/v1.md:351`, `docs/design/specs/review-file/v1.md:642`, `brief.md:264`
- [ ] C3 Change — Confirm G4’s file-wide refusal is in scope — replaying a current evidence-only file after an intervening decision can prevent unrelated rows in that file from being recorded. `docs/design/specs/review-file/v1.md:815`, `docs/design/specs/review-file/v1.md:1416`, `brief.md:195`
- [ ] T5 Judgment — Confirm closed and rejected prior art for the affected file — the brief records the merged path history and identifies rejected revisions, while the supplied single-commit copy and bundle leave the closed-work path check unverified. `docs/design/specs/review-file/v1.md:642`, `brief.md:247`
- [ ] `v1.md:815-820` (G4) is a third file-level rule. The brief's scope names only "the file-level rules G2 and G3", and (O) allows overrides only by step-4 file-level rules.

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
- Iteration delta (if iterating): Slice is too big (size backstop tripped: 2 rounds, ~47 KB single-file patch, depth-2 split of #199) and its gates test table shape only, so cell-semantics findings recur every round. Re-plan should: - Split the held_match / R1 decoding record fix out as its own slice. - Make the success criterion falsifiable on owned cells: pin specific (state, decision) -> outcome rows for every settled (S1) item, not just partition/ownership. - Restate inherited labels (K1, K2, (c), (d), A4, G2, G3, v5/v6 decisions) inline in the brief instead of pointing at results/issue_199/brief.md. - Decide up front whether G4 (file-wide evidence-only refusal) and the human_correction column change belong here or in a 0005 amendment; decide the step-1 vs step-2 precedence order (or make it an Open question). - Fix the brief's internal conflicts: (A) amendment list must include v1.md:747, :1196, :1333 for (P); give real tracker issue numbers for #204/#205 link targets. - Address reviewer contradictions: closed-destination live check under the lock; R5 u-on-orphan refusal for applied/unverified interim rows; re-saved `a` on an already-applied row aborting the whole file vs 0005 skip; G3 bypass via two saves.
- By / date: Eduard Ralph / 2026-12-10

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 6 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
