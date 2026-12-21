# Result — issue 203 / review-file-decide-table-decided-rows

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: On `main`, `docs/design/specs/review-file/v1.md` (#198, PR #201) leaves R4
  *Replacement and withdrawal* as a placeholder ("Specified in the next revision (#199)",
  `v1.md:639`). It also defers to #199 the reading of `a` (with or without `u` on the
  proposed match) when the same saved file is read again (`v1.md:357-360`; Open questions
  `:1300-1311`). Without these, #32 (renderer) and #194 (parser) cannot tell what a later
  `decide` does to an earlier decision.
  - **Goal:** specify R4 as the two-stage decision model with one decide table (design
    below, restated here in full). Fully decide every cell whose Status is `pending`,
    `approved`, `skipped` or `rejected` and whose Match is not `repaired`. Cover every
    other cell with interim rows. Where 0005 states an outcome, the spec follows it; where
    0005 is silent, the spec says so in an Open question instead of choosing.
- Success criterion: In the patched tree:
  - **(T)** From the autobook-pdca harness root,
    `python3 -I results/issue_199/check-decision-table.py <target>/docs/design/specs/review-file/v1.md`
    exits 0: one table, 3 360 cells, a full partition, every named case present.
  - **(I) Interim rows.**
    `python3 -I results/issue_199/check-table-ownership.py --interim <target>/docs/design/specs/review-file/v1.md --own Status=unverified,applied --own Match=repaired`
    exits 0.
    - Every cell with Status `unverified` or `applied`, or with Match `repaired`, has an
      Outcome containing the word `interim`. No other cell does.
    - **An interim row carries the outcome 0005 or an unamended #198 rule already states
      for its cells, and cites it.** Only where neither states one does it fall back to
      `exit 5 — interim …`. Concretely:
      - `keep`/`omitted` → `no-op — interim …` (0005 §10.3: an omitted `unverified` row
        keeps its state; an `applied` row is never re-booked);
      - an `applied` row's retry, Orphaned `no`, `Same = yes` (a `create` with the stored
        destination, a `confirm` of its `search` match, a `match` on its `matched_entry`)
        → `no-op — interim …`. 0005 §10.3 step 2 drops such a row and processes the rest
        of the file (`0005:1706-1715`); §8.2 calls a rebind or choice seen again on an
        applied row "a no-op and the rest of the file is processed" (`0005:1476-1478`).
        Human decision 5 below.
      - Match `repaired` on a status other than `approved` → `unreachable — interim …`;
      - every other interim cell → `exit 5 — interim …`.
    - Interim rows for `unverified` name case **C13**; those for `applied` name **C14**.
    - One new Open question lists the interim cells, what each interim `exit 5` refuses
      that 0005 allows, and the issue that will decide them ([#204][i204] for `applied`
      and `repaired`, including §8.2's applied-orphan repair; [#205][i205] for
      `unverified`).
  - **(S1) Settled items owned here.** Each is a table row, a stage 1 entry, a stage 2
    check or a file-level rule, and each has a case.
    - **Stage 1 / `held_match`.** `held_match` `search` is recorded for **every**
      `match_existing`/`search` match, trade or not. Otherwise every saved review listing an
      ordinary matched row decodes its pre-marked `a` as a create and aborts. R1's
      automatic-match paragraph (`v1.md:349-360`) says so.
    - **K1:** on a record whose offer is `orphan`, stage 1 aborts `a`, `s` and `u`
      (exit 5). A row orphaned only at `decide` is (c)'s.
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
    - **(b) for `approved` rows:** a replay of the original orphan file after an
      `approved` rebind, where the row is now `rebound` and not orphaned and the file's
      `match` is on the rebound entry (`Same = yes`), is that row's approval (§8.2, "the
      same rebind seen again"). `matched_entry`, `match_source`, `human_correction` and
      the pause are untouched.
    - **Withdrawal follows 0005 §10.3** (`0005:1664-1676`): an `approved` row the file
      lists without `a`/`m` (`keep`) or omits returns to `pending`. A match an earlier
      `decide` recorded from an `m` is cleared. A withdrawn rebind restores the orphaned
      claim from `human_correction` (`0005:1671-1674`). A withdrawn `chosen` match restores
      no orphan (`0005:2513-2514`). The table says this and **nothing more** about what
      `human_correction` holds (human decision 3).
    - **An evidence-only file replayed after another current file decided the row** (the
      iteration-1 C5 case): it is decided per row by the table, which applies §10.3's
      implicit withdrawal to an `approved` row. There is no file-wide refusal (no "G4")
      (human decision 2). Amendment A8 makes R5's *Evidence-only rows* paragraph agree.
    - **G2:** K2's claim re-check runs over the file's choices together, and needs
      exactly one live resolution at `decide`, per §8.2 and §18.1. An identical entry
      added after the review was written makes the file exit 5, with nothing recorded. The
      claims this file releases, takes **or restores** (a withdrawn rebind) all count. The
      one-candidate condition of §10.3 step 3 for a `confirm` is left to `apply`, and R4
      says so in one sentence (`0005:1735-1737`). Add a case.
    - **G3 (v5 decision 6):**
      - `a` with `held_match` `null` on a row holding a live `search` match → exit 5, never
        a create that clears the match;
      - limited to `pending`/`approved` with `Edited = no`;
      - a `skipped`/`rejected` row and a typed-over create are not exit 5 (R3 "refuses no
        file");
      - one case each.
      - **The two-save path is intended** (human decision 6): the same file saved first
        with `s` (or `x`), then with `a`, records the create on the now-`skipped` row. One
        case shows it, and R4 points (one sentence, no restatement) to §10.3 step 3, where
        `apply` searches every created row again and queues it if the entry the user booked
        is a candidate (`0005:1746-1750`).
    - **A `chosen` match whose orphan has gone** (the edit was reverted, so `Orphaned = no`
      under `Offer = orphan`) follows §8.2 literally (human decision 7). Every `chosen`
      match exists under one of §8.2's exemptions (`0005:1458-1468`), and there the user's
      choice of a candidate is that row's match decision. So a `match` → record: the same
      choice seen again is that row's approval, and another candidate becomes the row's new
      `chosen` match. G2's live checks still apply, so a line whose entry no longer has the
      shown fingerprint exits 5 through G2, not through the cell. This replaces the v6
      sign-off's decision (a) (exit 5). Add a case, illustrated on a row whose `chosen`
      match came from an exemption the case names.
    - **v5 decision 3:** `approved`/`search` + `match` with `Same = yes` → record.
    - **v5 decision 9 (first part):** a replay after the claim became orphaned is refused.
  - **(L) Stage 2 live checks that are not cells.** R4 gives each of these a place under
    the lock. Each exits 5 with nothing recorded, and each has a case:
    - **0005 §12's open-account check** on a created row marked `a` (`0005:2648-2652`; a
      trade row's untouched fixed clearing destination only queues that row, §18.1) and
      R3's "the checks §7 and §12 make on an account typed over still abort the parse"
      (`v1.md:618-619`). These need the loaded ledger, so under (d) they are stage 2.
      Reviewer case: E6's F1 with `a` on `c9e2d5` and a closed expense account typed over
      the proposed one → exit 5.
    - **R5's refusal of `u` on an orphaned row** (`v1.md:652-653`, "always on an orphaned
      row"), judged on the claim's live state, for **every** status, including the
      interim `applied` and `unverified` rows. Reviewer case: a C108-style `?` with `u` on
      settlement evidence, saved again after the row was applied and its matched entry
      edited → exit 5.
  - **(K) Pinned cells.** The settled items above that are table cells are pinned. From
    the harness root,
    `python3 -I results/issue_203/check-pinned-cells.py --pins-from results/issue_203/brief.md <target>/docs/design/specs/review-file/v1.md`
    exits 0. Every cell a pin names must be covered by a row whose Outcome starts with the
    pinned kind. An axis a pin leaves out means every value. The pins are:
    - v5 decision 3: `pin: Status=approved; Match=search; Orphaned=no; Offer=other; Decision=match; Same=yes; Edited=no => record`
    - v5 decision 9: `pin: Status=approved; Match=search; Orphaned=yes; Offer=other; Decision=confirm,match; Same=yes; Edited=no => exit 5`
    - (c) `match`: `pin: Status=approved; Match=chosen,rebound; Orphaned=yes; Offer=other; Decision=match; Edited=no => exit 5`
    - (c) other decisions: `pin: Status=approved; Match=chosen,rebound; Orphaned=yes; Offer=other; Decision=create,confirm,skip; Edited=no => exit 5`
    - (c) `reject`: `pin: Status=approved; Match=chosen,rebound; Orphaned=yes; Offer=other; Decision=reject; Edited=no => record`
    - (c) withdrawal: `pin: Status=approved; Match=chosen,rebound; Orphaned=yes; Offer=other; Decision=keep,omitted; Edited=no => no-op`
    - the orphan has gone (decision 7): `pin: Status=approved; Match=chosen; Orphaned=no; Offer=orphan; Decision=match; Edited=no => record`
    - implicit withdrawal (decision 2): `pin: Status=approved; Match=none,search,chosen,rebound; Orphaned=no; Offer=other; Decision=keep,omitted; Edited=no => record`
    - interim `applied` retry, create (decision 5): `pin: Status=applied; Match=none; Orphaned=no; Offer=other; Decision=create; Same=yes; Edited=no => no-op`
    - interim `applied` retry, confirm (decision 5): `pin: Status=applied; Match=search; Orphaned=no; Offer=other; Decision=confirm; Same=yes; Edited=no => no-op`
    - interim `applied` retry, match (decision 5): `pin: Status=applied; Match=search,chosen,rebound; Orphaned=no; Offer=other; Decision=match; Same=yes; Edited=no => no-op`
    - K1, K2, G2, G3 and (L) are stage 1, stage 2 or file-level rules, not cells, so no
      pin covers them. Each needs a case in the *Cases* table whose expected result is the
      exit code stated above. `build-notes.md` lists, for each S1 and L item, the table
      line or rule and the case that carries it.
  - **(Pr) Precedence**, stated once in R4, normatively **only where 0005 fixes the
    order** (human decision 4).
    - **Before the lock:** 0005 §12's checks of the handed-back file (`lstat`, `fstat`,
      `fstatfs` → exit 5) come first, then the writer lock (`0005:2672-2692`). A pointer
      only.
    - **Under the lock, before anything is recorded:** the §12 re-check of the file
      (exit 5), the live batch journal (exit 4), the version gate (exit 3), the
      current-review refusal (exit 3) and the stage 1 parse (exit 5). For `decide`, 0005
      fixes no order among these: §12 orders its re-check "for `apply` after any journal
      recovery" (`0005:2693`), §10.3 says only that `decide` "takes the same lock, and
      refuses while a batch journal exists" (`0005:1679`), and the "row that is not in that
      review at all" refusal cannot be judged without the file's row IDs (`0005:1645`). R4
      states that any of them ends `decide` with nothing recorded, and fixes **no** order
      among them. One **Open question** names the unfixed order (journal vs re-check,
      version gate and current-review refusal vs parse), and cites `0005:1631-1634` for
      what `apply` does.
    - **Then stage 2:** the table per row, the (L) live checks and the file-level rules G2
      and G3. Every one of these exits 5 with nothing recorded, so their order does not
      change the outcome, and R4 says so instead of ordering them.
    - **Then** one staging transaction records the whole file. Apply-side consequences
      (the pause queues; the writer part, #129) never change an outcome above.
    - R4 says in one sentence that `apply --from` records a file's decisions through the
      same two stages (`0005:1631`). This replaces R1's "`decide`, then `apply --from`"
      sentence that A2 removes.
    - Restate nothing.
  - **(O)** No sentence this patch adds or amends states an outcome the table covers. The
    table agrees with every unamended #198 rule and with 0005, and cites them. The only
    things that turn a table outcome into exit 5 are G2, G3 and the (L) checks. There is no
    other file-level rule.
  - **(A) Amendments.** Only these, each listed in `build-notes.md` with its `v1.md` line
    on `main`:
    - **A1:** `held_match` = `null` | `{"line", "match_source": "search"}` only, added to
      R3's record (JSON example, member table, and the "None of `offer`, `lines`, `shown`
      … changes afterwards" sentence).
    - **A2:** only the automatic-match paragraph (`:349-360`), and the row-state abort
      bullets (`:338-342`) turned into one pointer to stage 2. The pre-mark `m` legality is
      #204's.
    - **A4:** the *Conventions* sentence of (d).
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
    - **A6, wide (v5 decision 5):** R3's typed-over-destination rule (`:614-617`) is
      exempt for `unverified` and `applied` rows, and for `pending`/`approved` rows with a
      rebind or an orphaned claim. For those rows R4 decides. For the rest, the table agrees
      with R3 and cites it.
    - **A8 (human decision 2):** R5 *Evidence-only rows* (`:668-670`, "both leave the row
      `rejected`"). It is limited to a row that is still `rejected` at `decide`. On a row
      another file has decided since the review was written, R4 decides, as the paragraph
      already says for rows listed with `full` (`:675-677`).
  - **(P)**
    - `grep -c "#199\|i199" docs/design/specs/review-file/v1.md` prints `0`. On `main` it
      prints 8.
    - The deferrals that remain point at #204 (Open question 12, pre-marking; the interim
      `applied`/`repaired` cells) or #205 (`:41-42`'s R6 half; `:747`, R6-`unverified`;
      the `:810` *Conformance* sentence, E4; the interim `unverified` cells), per A5's map.
    - The `[i199]` link definition goes, and is replaced by
      `[i204]: https://github.com/Ralphovi/autobook/issues/204` and
      `[i205]: https://github.com/Ralphovi/autobook/issues/205`, in the file's existing
      link-definition style. Both issues are open (checked 2026-12-13).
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
    - R4: the stage 1 mapping, the precedence statement of (Pr), the decide table (decided
      rows and interim rows), the (L) stage 2 checks, and the file-level rules G2 and G3;
    - amendments A1, A2 (part), A4, A5, A6 (wide) and A8;
    - cases C116–C149, plus C13 and C14. If more facts need cases than these ids hold,
      one case may carry variants (as C124 did in v3); no id outside these ranges;
    - Open questions: close the "proposed automatic trade match" one; add the
      interim-cells question and the precedence-order question; record any 0005 silence
      found while deciding a cell;
    - a row edit in `docs/design/specs/README.md`, only if the status text changes.
  - **Out of scope:**
    - deciding any `unverified`, `applied` or `repaired` cell beyond the interim outcome
      (I) states;
    - any file-level refusal other than G2 and G3, including the v3 "G4";
    - any change to what a 0005 staging column holds (`human_correction` keeps the old
      `matched_entry` only, `0005:1453-1454`). A need for more becomes an Open question
      pointing at a 0005 amendment;
    - pre-marking, `held_match` `chosen`/`rebound`, the pause comment (#204);
    - G1, E4, R6-`unverified` (#205);
    - the writer part (#129);
    - framing and encoding (#32, #194, #196);
    - any edit to 0005, 0004 or any checker script;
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

Review #203 defines how a saved Autobook review file confirms, replaces, or withdraws an earlier decision, with interim outcomes for rows owned by #204 and #205.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm prior-art coverage for the affected spec path. The brief records merged PR #201, an all-state PR search and rejected #126/#199/#203 attempts. The disposable checkout has one synthetic commit and no `origin/main` or closed-work evidence to verify that record (`brief.md:389`, `docs/design/specs/review-file/v1.md:649`). |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, the spec had zero decide tables and eight #199 references. The independent partition, ownership and pin checks stopped at the missing table (`patch.diff:103`). |
| C3 Change | PASS | The patch stays in the review-file spec and covers the two-stage contract needed by #32 and #194. The next slices retain ownership of the interim states and the writer contract stays with #129 (`docs/design/specs/review-file/v1.md:59`, `docs/design/specs/review-file/v1.md:649`, `docs/design/specs/review-file/v1.md:1668`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Confirm the four named harness validators at sign-off. Independent checks found a complete 3,360-cell partition, correct interim ownership, all 11 pins passing, 13 valid proposal anchors and zero #199 references. The named scripts and their output are absent from this bundle (`brief.md:17`, `brief.md:220`, `docs/design/specs/review-file/v1.md:734`, `gate-logs/C4-verify.log:10`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Explicitly include rows removed from the returned file in the stage 2 iteration. R4 assigns `omitted` an outcome, but its stage 2 entry point only names rows the review lists. A parser handing off only returned rows would leave a provisional approval in place, contrary to §10.3 and C134 (`docs/design/specs/review-file/v1.md:664`, `docs/design/specs/review-file/v1.md:679`, `docs/design/specs/review-file/v1.md:691`, `docs/design/specs/review-file/v1.md:1436`, `docs/design/proposals/draft/0005-beancount-ledger.md:1664`). |
| T1 Structure | PASS | The immutable review evidence, locked decision contract and case catalog each have an identifiable home. All 36 required case IDs are present and every table case reference resolves (`docs/design/specs/review-file/v1.md:540`, `docs/design/specs/review-file/v1.md:672`, `docs/design/specs/review-file/v1.md:1007`). |
| T2 Shape | PASS | The patch touches only the specification and its fixtures are declared synthetic. The frozen threat-model scanner reports that no configured security-relevant path was touched (`docs/design/specs/review-file/v1.md:1007`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | This slice specifies future parser and renderer behavior. It ships no executable change, runtime dependency, or test-environment change (`docs/design/specs/review-file/v1.md:649`, `gate-logs/C4-testenv-collect.log:10`). |
| T4 Contribution | N/A | The contribution audit was deferred by design because `pr-description.md` is drafted after Check. The substantive audit runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Make C129's open-expense-account variant exercise the requested typed-over exception. The spec sets Edited to `no` whenever searches are unchanged, so the new variant expects G3 to refuse the very edit the carry-forward asks it to accept (`docs/design/specs/review-file/v1.md:713`, `docs/design/specs/review-file/v1.md:826`, `docs/design/specs/review-file/v1.md:1431`, `brief.md:435`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether to retain provisional approval when the user leaves an orphaned chosen or rebound match at `?` or omits it, and whether to allow a fresh rebind when a rebound entry is orphaned again. The first can leave an approval available after the orphan clears and the second controls whether the user can repair the claim with `m`. Both turn on how to resolve proposal 0005's wording (`docs/design/specs/review-file/v1.md:1594`, `docs/design/specs/review-file/v1.md:1619`, `docs/design/proposals/draft/0005-beancount-ledger.md:1473`, `docs/design/proposals/draft/0005-beancount-ledger.md:1664`). |

## Verification evidence

- The target matched the supplied patch byte for byte after `git stash pop`, and `git diff --check` passed. The independent check expanded all seven axes and found zero missing or overlapping cells. It checked the interim markers and status case IDs, all 11 pins from the brief, all 36 required case IDs, and all 13 proposal anchor links. The original harness checkers for the table, ownership, pins and anchors were outside the bundle (`brief.md:17`, `brief.md:220`, `docs/design/specs/review-file/v1.md:734`, `docs/design/specs/review-file/v1.md:1695`).
- Local `nox -s docs` passed, including six docs-check tests and 178 relative links. The local full gate passed spelling and docs, and stopped in package installation for the other sessions. The frozen CI log records successful formatting, lint, types, tests, licences, spelling and docs, with 2,141 tests passed, one skipped and 15 deselected. The local dependency availability is a host caveat (`gate-logs/C4-ci.log:94`, `gate-logs/C4-ci.log:126`).
- Frozen C4 pytest red→green verification is inapplicable to this docs-only change and exited 77. Test-environment collection was a no-op because the patch changes no dependencies, tests or testenv files (`gate-logs/C4-verify.log:7`, `gate-logs/C4-testenv-collect.log:10`).
- The C134 trace starts from the approved `search` match in C117. Removing `b8d1c4` from F1 produces no returned row line. The `approved/search/omitted` table entry requires `pending` with no approval, while iterating only returned rows would skip that entry entirely (`docs/design/specs/review-file/v1.md:691`, `docs/design/specs/review-file/v1.md:738`, `docs/design/specs/review-file/v1.md:1419`, `docs/design/specs/review-file/v1.md:1436`).
- C129 changes `Ausgaben:Lebensmittel` to open `Ausgaben:Haushalt`, leaving the configured searches unchanged. As written, R4 routes that `a` into G3 and exits 5. The separate search-changing variant already covers R3's queue-and-re-review behavior (`docs/design/specs/review-file/v1.md:1269`, `docs/design/specs/review-file/v1.md:713`, `docs/design/specs/review-file/v1.md:826`, `docs/design/specs/review-file/v1.md:1431`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — #203 iteration 6 (R4 decide table, `docs/design/specs/review-file/v1.md`)

What I tried to refute, and how it came out:

- **Red→green evidence (attempted; could not refute).** C4-verify is `unverifiable` (exit 77, docs-only patch, `gate-logs/C4-verify.log:10`), and the harness checkers (T/I/K/8) are not in this bundle. That is a missing toolchain, not a refutation. I re-checked the evidence with my own stdlib parser instead. Base `HEAD:v1.md` has no decide table (the parser finds no header row) and `grep -c "#199\|i199"` prints 8. On the patched tree, the table at `v1.md:734-785` has 50 rows covering all 3,360 cells, each exactly once. All 11 brief pins hold, `#199` prints 0, `#204`/`#205` print 17/8, and every `[sNN]` anchor resolves to a 0005 heading. `nox -s gate` is green, docs included (`gate-logs/C4-ci.log`). Whether each cell the pins do not name is *right* is still a sign-off judgement.
- NEEDS-HUMAN [human] — **Open question 28's stated consequence doesn't follow from 0005** (`v1.md:1628-1631`, the iteration-5 item 1 text). It says that because row `v1.md:740` keeps an orphaned `chosen`/`rebound` row `approved`, "if the orphan later clears … `apply` can book the match the user withdrew, and only `autobook undo` reverses that". But 0005 §10.3 (`0005-beancount-ledger.md:1648-1663`) makes the batch exactly the rows marked `a`, or chosen/rebound matches marked `m`, in the file being applied. A row an earlier `decide` left `approved` that this file omits or no longer marks "is not booked".
  - Concrete case: C123's state, then the user reverts Q's edit, then `apply --from` F1 saved with `?` on `c9e2d5`. Row 740 is now off the table (Orphaned `no`), and §10.3 does not book `c9e2d5` from this file.
  - The only way it gets booked is a file that marks `m` on Q again. That file books it under row 747 whether the row is `approved` or was withdrawn to `pending`, so the lingering approval changes no apply outcome.
  - The sentence was dictated in the sign-off carry-forward, so the human should confirm or correct it. As written it overstates the risk, and that may skew the choice of the 0005 amendment it proposes.
- NEEDS-HUMAN [human] — **Row 755 accepts a rebind from a review that showed a *different* orphan** (`v1.md:755`, C140's last variant at `v1.md:1442`; Open question 26 at `v1.md:1594-1610`). Offer only records `orphan`/`other`, so the table cannot tell which orphaned claim the review showed.
  - Case: after C135 the row is rebound to R, with `human_correction` = Q. The user edits R into R'. Then F3, written while *Q* was the orphan, is saved with `m` on Q'.
  - That cell (`approved`, `rebound`, Orphaned `yes`, Offer `orphan`, `match`, Same `no`) records a rebind to Q' and lifts the account's pause. The user resolved R's orphan without any review ever showing R', the entry the edit produced.
  - (c) refuses exactly this situation under Offer `other` ("a rebind needs a review that showed the orphan", rows 754 and 756). Open question 26 justifies re-rebinding a re-orphaned rebound row, but it doesn't name this gap. A fix would need the record to keep the orphaned identity (an R3 change outside A1), or an explicit statement that any `orphan` review suffices. That is a scope decision, not a wording fix.
- **G3 / C129 variant (iteration-5 item 3; attempted, could not refute the consistency).** G3 (`v1.md:826-837`), R3 (`v1.md:631-632`, "An edit between two accounts that are not the user's own changes no search, and `a` is recorded as usual"), the Edited column (`v1.md:713-715`) and C129 (`v1.md:1431`) agree: Edited `yes` is not refused, and a typed-over expense account is Edited `no`, so the file exits 5 under G3.
  - One thing to confirm at sign-off (no tag): the brief's G3 bullet says "a typed-over create [is] not exit 5" (`brief.md:93`), and the sign-off asked for "a variant … typed over to another open expense account". The builder made that variant **exit 5**. That reading is defensible and the safer one, but the human should confirm it is the intended reading and not the opposite.
- **Other attacks that did not land:**
  - The L1 queue clause in row 741 against C142 (the iteration-4 contradiction) is fixed at `v1.md:741` and `v1.md:1444`.
  - G2's "same choice seen again is checked like a new one" (`v1.md:812-817`) covers the iteration-4 C5 gap. C136 exercises it for a held rebind and for an `autobook-id`-named chosen match.
  - Row 740 (`v1.md:740`) and its pinned `no-op` are consistent with C123 and C140, and the report sentence is present in both.
  - The pins at `brief.md:130-140` all evaluate green against the table.
  - The rubric's money, ledger-write, boundary, privacy and licence classes are not touched: docs only, and the fixtures are visibly synthetic (`Mustermarkt`, `Zeta Markt`, all-synthetic IDs).
<!-- pdca:leaf-complete -->

### Advisory — security-review

# Advisory security review — review-file R4 decide table (#199)

**Attacker-reachable inputs this diff touches: none.** The patch changes only `docs/design/specs/review-file/v1.md`, a design spec. No parser, `decide`, `apply`, staging or ledger code changes, so no statement file, review-file edit, memo or paperless response reaches new code. Gate T2 agrees ("no security-relevant path touched", `gate-logs/T2-threat-model.log`). The threat model (`.oss-scanner/threat_model.md`) lists the pipeline's `review_file` as a stub and apply, decide, journal and review-file behaviour as "designed only". So this patch cannot introduce a runtime finding, and the threat model does not need an update.

The spec does fix how the future parser and `decide` will treat a file the user edits. That file is a "Where untrusted input enters" surface: a user mistake or a stale saved file can do harm with no attacker. So I read the new rules for the classes the rubric names under *Ledger writes*, *Idempotency* and *Double-booking*. None of them is weakened:

- **Re-reading a saved file is deterministic.** `v1.md:359` and `v1.md:543`: a confirm's entry comes from `held_match`, which is frozen in the review record and is never changed afterwards. It does not come from the live `matched_entry`. So a re-saved or replayed file cannot be steered onto a different entry by a later state change. K1 (`v1.md:685`) aborts `a`, `s` and `u` under an `orphan` offer at stage 1.
- **A retry on an applied row books nothing twice.** `v1.md:772` and the rows after it: when the same decision is seen again on an `applied` row, the outcome is a no-op. Any other decision on that row exits 5 and points to `autobook undo` (`v1.md:775`). No cell lets an `applied` row be created again. C14 covers the retry and the changed-decision variants.
- **A create cannot slip over an existing entry.** G3 (`v1.md:826`) refuses a create over a `search` match that the review did not show as proposed (C127). G2 re-checks every match or confirm against the loaded ledger under the writer lock. It refuses identical copies, edited entries and a second claim in the same source account and currency (C120, C124, C136). A claim that `x`, `s` or a create released is taken again only through G2 (K2).
- **No row is approved without a decision.** `keep`/`omitted` never moves a row to `approved`. The one place a `?` leaves a row `approved` is `v1.md:740`: a `chosen` or `rebound` match whose claim is orphaned. That row stays `approved` with its earlier approval, `decide` reports it, and `apply` queues it because matching in that account is paused. It is a match, so no new posting is written. The spec states the conflict with 0005 §10.3 as an Open question (`v1.md:1622`, cases C123 and C140), so it is not a finding here.
- **Privacy and fixtures:** example E6 and cases C116–C149 use synthetic names and accounts only (Mustermarkt, Zeta Markt, `Aktiva:Bank:*`). They contain no IBAN, no real memo and no document content. No money in the spec is a float: amounts are `amount_cents` or display text.

**Test coverage:** this is a spec, so there is no unit test. C4-verify is `unverifiable` because no test ships. The conformance cases do cover the hostile or mistaken path, not only the friendly one: stale files (C121, C133), files replayed after apply (C14), identical copies (C124, C136) and orphaned claims (C118, C140, C145, C148). When #32 and #194 are built, they must turn these cases into tests. That belongs to their scope, not this diff.

No findings.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Confirm prior-art coverage for the affected spec path. The brief records merged PR #201, an all-state PR search and rejected #126/#199/#203 attempts. The disposable checkout has one synthetic commit and no `origin/main` or closed-work evidence to verify that record (`brief.md:389`, `docs/design/specs/review-file/v1.md:649`).
- [ ] C4 Verification (red→green) — Confirm the four named harness validators at sign-off. Independent checks found a complete 3,360-cell partition, correct interim ownership, all 11 pins passing, 13 valid proposal anchors and zero #199 references. The named scripts and their output are absent from this bundle (`brief.md:17`, `brief.md:220`, `docs/design/specs/review-file/v1.md:734`, `gate-logs/C4-verify.log:10`).
- [ ] C5 Causal adequacy — Explicitly include rows removed from the returned file in the stage 2 iteration. R4 assigns `omitted` an outcome, but its stage 2 entry point only names rows the review lists. A parser handing off only returned rows would leave a provisional approval in place, contrary to §10.3 and C134 (`docs/design/specs/review-file/v1.md:664`, `docs/design/specs/review-file/v1.md:679`, `docs/design/specs/review-file/v1.md:691`, `docs/design/specs/review-file/v1.md:1436`, `docs/design/proposals/draft/0005-beancount-ledger.md:1664`).
- [ ] T5 Judgment — Make C129's open-expense-account variant exercise the requested typed-over exception. The spec sets Edited to `no` whenever searches are unchanged, so the new variant expects G3 to refuse the very edit the carry-forward asks it to accept (`docs/design/specs/review-file/v1.md:713`, `docs/design/specs/review-file/v1.md:826`, `docs/design/specs/review-file/v1.md:1431`, `brief.md:435`).
- [ ] Validation — fitness-to-purpose — Decide whether to retain provisional approval when the user leaves an orphaned chosen or rebound match at `?` or omits it, and whether to allow a fresh rebind when a rebound entry is orphaned again. The first can leave an approval available after the orphan clears and the second controls whether the user can repair the claim with `m`. Both turn on how to resolve proposal 0005's wording (`docs/design/specs/review-file/v1.md:1594`, `docs/design/specs/review-file/v1.md:1619`, `docs/design/proposals/draft/0005-beancount-ledger.md:1473`, `docs/design/proposals/draft/0005-beancount-ledger.md:1664`).
- [ ] **Open question 28's stated consequence doesn't follow from 0005** (`v1.md:1628-1631`, the iteration-5 item 1 text). It says that because row `v1.md:740` keeps an orphaned `chosen`/`rebound` row `approved`, "if the orphan later clears … `apply` can book the match the user withdrew, and only `autobook undo` reverses that". But 0005 §10.3 (`0005-beancount-ledger.md:1648-1663`) makes the batch exactly the rows marked `a`, or chosen/rebound matches marked `m`, in the file being applied. A row an earlier `decide` left `approved` that this file omits or no longer marks "is not booked".
- [ ] **Row 755 accepts a rebind from a review that showed a *different* orphan** (`v1.md:755`, C140's last variant at `v1.md:1442`; Open question 26 at `v1.md:1594-1610`). Offer only records `orphan`/`other`, so the table cannot tell which orphaned claim the review showed.
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/specs/review-file/v1.md)
- [ ] size backstop — this slice is behaving oversized: 2 round(s) already spent (threshold 2). Recommend answering `iterate-plan` at sign-off and authoring the split in the re-plan (`pdca split`), rather than `iterate-do`: a slice that is too big yields implementation-shaped findings every round, and splitting authors briefs, which is Plan's beat.
- [ ] C1 Spec — Accept the combined R1/R3 decoding and R4 decision scope or reopen planning for the forced split — parser and renderer agreement depends on the proposal recorded with the file, and the rejected iterations are available here only through the brief's prior-art record. `docs/design/specs/review-file/v1.md:351`, `docs/design/specs/review-file/v1.md:644`
- [ ] `v1.md:773` (interim `applied` + `create`/`confirm`/…: exit 5), case C14 at `v1.md:1280`, and the Open question at `v1.md:1566-1574`. The Open question lists what the interim rows "refuse what 0005 allows" as the applied-orphan repair, the no-op retry of an applied **rebind or choice**, and the `unverified` staging-only decisions. It leaves out the ordinary case. 0005 §10.3 step 2 (`0005:1706-1715`) treats `a` on an already-`applied` create or `search` row as normal: such rows are dropped or excluded and reported, "never booked again", and the rest of the file is processed. Under the patched table, line 773 turns the whole file into exit 5 (`v1.md:662-663`). Failing case: E6's F1 is decided and applied, so `b8d1c4` is `applied`. The user then re-saves F1 to decide the still-`pending` `c9e2d5` (`m` on Q), leaving `b8d1c4`'s pre-marked `a` as written. The file is current (`v1.md:1250`), and it aborts with exit 5. The same thing happens to a driver's blind retry of `apply --from F1` after a success it did not see, if `apply --from` runs this table. R4 only ever says "`decide`" (`v1.md:644-648`). The patch deleted R1's only sentence naming "`decide`, then `apply --from`" as the second read (patch hunk at `v1.md:352-361`), and R4 does not say whether `apply`'s recording runs stages 1–2. This touches the rubric's *Idempotency* and *Failure granularity* classes. The brief mandates exit 5 for these interim cells, so the human has to accept this knowingly. The minimum fix is to add this omission to the Open question and to state whether `apply --from` runs the table.
- [ ] `v1.md:797-803` (G3) with C128 (`v1.md:1378`). G3 refuses C127's `a` on a `pending`/`search` row whose `held_match` is `null`, because the create "would clear a match the review did not show as the row's proposal". The same file saved first with `s` (or `x`) and then with `a` gets exactly that create (`v1.md:744`), with P and its identical copy both still in the ledger. So G3's guarantee can be bypassed in two saves of one file. The brief scopes G3 to `pending`/`approved` as v5 decision 6 ("R3 refuses no file"). The patch conforms to the brief, but the rubric's *Double-booking* class applies, so the human should confirm the bypass is intended rather than an accident of the scope.
- [ ] `v1.md:755` / C130 (`v1.md:1380`) / Open question 26 (`v1.md:1537-1541`). The pinned "orphan has gone → exit 5" cell is illustrated on `c9e2d5`, a line of the multi-currency source `Aktiva:Bank:Waehrungskonto` (`v1.md:1221`). §8.2 explicitly exempts "a line of a multi-currency source account (§7)" from "an `m` under a row that is not orphaned aborts" (`0005:1458-1468`). Taken literally, 0005 would record C130's `m` on R as that row's chosen match. Open question 26 frames the exemptions as covering "some rows". In fact every row whose Match is `chosen` got there through one of those exempt paths (a trade screen, an FX confirmation, a multi-currency line, or a rebind), so the pin contradicts the literal text of 0005 for every non-rebind `chosen` row, not for an edge. The pin is the v6 sign-off's own decision (a), so this is not a builder defect. The human should read Open question 26 knowing how wide it is.
- [ ] **No tracker record to check the brief against.** This sandbox has only `brief.md`. There is no `notes.json`, no `sources/` and no `dependency-state.json`. So these brief claims cannot be checked against the thread: the problem statement, "#199 and #126 have no tracker comments" (Prior-art), and the ordering "#204 depends on this". The whole design comes from a "Binding input" that lives outside both the bundle and the target (`results/issue_199/brief.md` and its v5/v6 sign-off carry-forwards in autobook-pdca). Every **(S1)** item (K1, K2, (c), (d), A4, G2, G3, "v5 decision 3/6/9", "v6 sign-off (a)/(b)") is named by a label that is never defined in this brief. Do and the reviewers have to read that file to know what K1/K2/(c)/(d)/A4 mean. The brief should either restate those settled rules inline or attach the parent brief to the bundle.
- [ ] **The success criterion cannot catch the failure that sank the last three attempts.** The brief says "v4–v6 used this table shape, and their cell semantics were rejected at sign-off". The only deterministic red→green gates are (T) shape/partition/named cases, (I) interim ownership, and (P) a grep count. All three test **form**, not whether a cell is right. The brief admits this: "Left to judgement: whether each decided cell is *right* against 0005 … Only about a third of the cells are judged here." So a v7 that repeats the v6 semantics turns every gate green. **(O)** ("No sentence … states an outcome the table covers"; "agrees with every unamended #198 rule") is also a reviewer judgement over a 3 360-cell table, with no command behind it. The plan should name a falsifiable check for the settled cells it owns. For example, (T) could assert specific (state, decision) → outcome rows for every S1 item: G2 exit 5, G3 exit 5 on `pending`/`approved` with `Edited = no` and not exit 5 on `skipped`/`rejected`, the orphan-gone `chosen` → exit 5, and v5-d3 `approved`/`search` + `match` with `Same = yes` → `chosen`. Without that, Check cannot be falsified on the very point where earlier attempts failed.
- [ ] **(A) "Only these" amendments conflicts with (P) and (C).** (P) needs zero `#199|i199` hits and has the remaining deferrals point to #204's or #205's issue. That rewrites `v1.md:747` (R6, "**`unverified` rows.** Specified in the next revision (#199).") and `v1.md:1196` (Open question 12, "the next revision ([#199][i199]) takes it"). Neither line is in A5's list (`:41-42`, `:357-360`, `:639`, `:809-811`, `:1300-1311`). (C) also says "R6 … unchanged except by (A)". As written, Do has to break either (A)/(C) or (P). A5 should list `:747`, `:1196` and the `:1333` link definition.
- [ ] **The repointing targets are not resolvable.** (P) and the closing note say "point at #204's issue", "#205's issue", "replaced by link definitions for those issues", "closes its own issue", but no GitHub issue number is given for any of the three children. "#203/#204/#205" look like split/bundle ids, yet the brief also uses `#NNN` for real tracker issues (#198, #199, #201, #32, #194). For a Markdown link to point anywhere, it needs a real `https://github.com/Ralphovi/autobook/issues/N`. If those issues don't exist yet, Do will have to invent numbers or leave dangling links ((6) "Links stay links"). The brief should state the real issue numbers, or say how to resolve them.
- [ ] **The scope is several changes under one title.** Besides "specify R4", the plan also: changes the record shape (A1 `held_match`, a schema change to `reviews.baselines`, which `v1.md:1310-1311` explicitly said v1 would not change); rewrites R1's automatic-match paragraph and the `:338-342` abort bullets (A2); narrows R3's typed-over rule for four row classes (A6 "wide"); adds two file-level refusal rules (G2, G3); adds a normative precedence order; and writes 34+ cases plus interim C13/C14 and Open-question edits. "Difficulty: high" admits it reaches R1, R3, R4, *Conventions*, *Conformance* and *Open questions*. A1 + the R1 paragraph (the `held_match` record fix that closes Open question `:1300-1311`) is a separate fix that can be checked on its own, and could be split out to shrink the review surface. At minimum, the human should accept this breadth knowingly, given six rejected iterations.
- [ ] **The order in precedence step 0 is applied to `decide`, but 0005 states part of it only for `apply`.** The brief's step 0 is lstat/fstat/fstatfs, then the lock, then "the re-check of the file (exit 5), the live batch journal (exit 4) and the version gate (exit 3), in the order 0005 states". 0005 §12 `:2693` orders "Under the lock, **and for `apply` after any journal recovery** (§10.3)". §10.3 `:1679` says only that "`decide` takes the same lock, and refuses while a batch journal exists", and gives no order against the §12 re-check. So for `decide`, the relative order of the exit-5 re-check and the exit-4 journal refusal is not something 0005 states. Under the brief's own rule ("Where 0005 leaves an order open, add an Open question"), that should be an expected Open question, not presented as settled.
- [ ] C1 Spec — Accept the planned breadth or split it again — ordinary-match decoding, replay semantics and claim reassignment together define what #32 and #194 must implement. `docs/design/specs/review-file/v1.md:351`, `docs/design/specs/review-file/v1.md:642`, `brief.md:264`
- [ ] C3 Change — Confirm G4’s file-wide refusal is in scope — replaying a current evidence-only file after an intervening decision can prevent unrelated rows in that file from being recorded. `docs/design/specs/review-file/v1.md:815`, `docs/design/specs/review-file/v1.md:1416`, `brief.md:195`
- [ ] T5 Judgment — Confirm closed and rejected prior art for the affected file — the brief records the merged path history and identifies rejected revisions, while the supplied single-commit copy and bundle leave the closed-work path check unverified. `docs/design/specs/review-file/v1.md:642`, `brief.md:247`
- [ ] `v1.md:815-820` (G4) is a third file-level rule. The brief's scope names only "the file-level rules G2 and G3", and (O) allows overrides only by step-4 file-level rules.
- [ ] C1 Spec — Confirm prior art for the changed spec path before sign-off. The brief records the merged #198 change, the all-state PR search and the rejected iterations, but the disposable target has only a synthetic base commit and the bundle carries no prior-art output to corroborate those searches (`brief.md:389`, `docs/design/specs/review-file/v1.md:646`).
- [ ] The table row at `v1.md:751` (`pending`/`approved`, Match includes `rebound`, Orphaned `yes`, Offer `orphan`, `match`, Same `no` → "record the rebind") goes against 0005's wording. 0005 §8.2 says, with no condition, "A different candidate under a rebound row aborts the parse" (`0005:1479`).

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
- Iteration delta (if iterating): Narrow rebuild. Keep the patch as it is (T, I, K, anchors all green, #199=0, #204=17, #205=8; verified at sign-off) and fix only these: 1. C129 / G3 (v5 sign-off item 3 not done as asked): a destination typed over to another open expense account must NOT be refused. Make G3 exempt any `a` whose destination the file types over (whether or not a search changes), or redefine Edited so such an edit is `yes`. Then make G3's text, the Edited definition, R3's citation and C129's second variant agree: accepted, not exit 5. 2. Row ~755 (pending/approved, rebound, Orphaned yes, Offer orphan, match, Same no -> record the rebind): the review record cannot tell which orphan the review showed, so a review that showed orphan Q could rebind a row whose current orphan is R'. Restrict that cell so Match=rebound exits 5 (follows 0005 §8.2:1479 literally). Keep search/chosen as they are. Update C140's last variant and Open question 26 to match. 3. Open question 28: correct the consequence sentence. Per 0005 §10.3 (:1648-1663), `apply` books only rows the applied file marks, so a lingering approval alone is not booked. State the real consequence (the row stays `approved` and is reported; a later `m` books it either way), and keep the candidate 0005 amendment. 4. R4 stage 2 wording: say explicitly that stage 2 judges every row the review lists, including rows the file omits (`omitted`), so no implementer can iterate only the returned lines. Do not reopen the 2026-12-13 Plan decisions 1-7 or anything else that is settled.
- By / date: Eduard Ralph / 2026-12-13

## 10. Act candidates (hints for the next Act review)
- (empty is the common case)
