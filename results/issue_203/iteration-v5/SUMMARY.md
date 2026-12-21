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

Specify how a saved Autobook review file confirms, replaces, or withdraws decisions over time, including interim treatment for applied, unverified, and repaired rows.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm prior art for the affected file before sign-off. The brief records merged PR #201, an all-state PR search, and rejected rounds. The disposable checkout contains one synthetic base commit and no remote, and the rejected diffs are absent from the bundle (`brief.md:389`). |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, the independent check exited 1 because the base contained zero decide tables. The base also had eight lines referring to #199 (`patch.diff:105`). |
| C3 Change | NEEDS-HUMAN | Decide whether to specify exit 5 for `a` or `s` on a live rebind now. The patch treats replacement like withdrawal and refuses the whole file, while 0005 specifies restoration of the orphaned claim for withdrawal. The brief directs unresolved outcomes to Open questions (`docs/design/specs/review-file/v1.md:753`, `docs/design/specs/review-file/v1.md:1585`, `docs/design/proposals/draft/0005-beancount-ledger.md:1664`, `brief.md:11`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Run the named decision-table, ownership, pin, and anchor validators at sign-off. Their scripts and logs are absent from the bundle. Independent document checks turned green after restoring the patch, and the frozen pytest verifier exited 77 for the docs-only change (`brief.md:300`, `gate-logs/C4-verify.log:10`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Make stage 2 evaluate omitted provisional approvals. Its listed-row rule leaves the `omitted` outcomes without a caller, so dropping a row can leave its earlier approval and claim in staging (`docs/design/specs/review-file/v1.md:664`, `docs/design/specs/review-file/v1.md:691`, `docs/design/specs/review-file/v1.md:738`, `docs/design/proposals/draft/0005-beancount-ledger.md:1664`). |
| T1 Structure | PASS | The patch changes one draft spec and puts the immutable decode and locked ledger checks in separate stages, giving the renderer and parser distinct responsibilities (`docs/design/specs/review-file/v1.md:649`, `docs/design/specs/review-file/v1.md:672`, `docs/design/specs/review-file/v1.md:787`). |
| T2 Shape | PASS | The 50 rows cover all 3,360 cells exactly once, interim markers match ownership, all cited case IDs resolve, and all 11 pins pass the independent check. The frozen threat-model scan reports no relevant path touched (`docs/design/specs/review-file/v1.md:734`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | The patch changes a draft specification. Runtime behavior belongs to the downstream conformance implementations (`docs/design/specs/review-file/v1.md:1001`). |
| T4 Contribution | N/A | Contribution artifacts are drafted after Check. The gate deferred its substantive audit to the required publish rerun (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Add a C129 variant that switches between open expense accounts without changing a search and align G3 with that result. C129 changes the search, so it misses the typed-over create that falls into G3’s `Edited = no` refusal despite the brief’s exemption (`docs/design/specs/review-file/v1.md:631`, `docs/design/specs/review-file/v1.md:713`, `docs/design/specs/review-file/v1.md:826`, `docs/design/specs/review-file/v1.md:1428`, `brief.md:89`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm that the interim behavior gives the renderer and parser a usable contract before #204 and #205 land, including whether the brief’s fallback list should explicitly preserve 0005’s no-op for a permitted `s` on an unverified row (`docs/design/specs/review-file/v1.md:769`, `docs/design/specs/review-file/v1.md:1636`, `docs/design/proposals/draft/0005-beancount-ledger.md:1648`, `brief.md:25`). |

The independent checker found one decide table after restoring the patch, zero #199 lines, and 13 valid proposal section anchors. The rejected v3 table was unavailable for replay. Local `nox -s gate` completed spelling and docs checks, including six docs-check tests and 178 relative links. The other sessions could not install dependencies in this sandbox. The frozen full gate records 2,141 passing tests and successful docs checks, and testenv collection found no changed files to check (`gate-logs/C4-ci.log:96`, `gate-logs/C4-ci.log:112`, `gate-logs/C4-testenv-collect.log:10`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — issue_203 (review-file v1 R4 decide table)

Scope: `patch.diff` (docs only, `docs/design/specs/review-file/v1.md`), judged against the brief and 0005 at `$PDCA_TARGET`. Line numbers are for the patched tree.

## Attacks on the evidence (could not refute)

- `docs/design/specs/review-file/v1.md:734` — **Red→green, checked independently.** C4-verify returned exit 77, which is expected for a docs-only patch (`gate-logs/C4-verify.log:10`). I could not run the harness's three checker scripts. Instead I wrote my own stdlib parser, and it gives the same results:
  - **On `main`** (`git show HEAD:…/v1.md`): 0 decide tables, and `grep -c "#199\|i199"` prints 8. That is red.
  - **On the patched tree:** exactly 1 table, and every one of the 3,360 cells is covered exactly once (no overlaps). All 11 backticked `pin:` spans in `brief.md` hold. The interim rule holds both ways: every cell with Status `unverified`/`applied` or Match `repaired` has an Outcome containing "interim", and no other cell does. The `#199` count is 0. All 13 `[sNN]` anchors resolve to 0005 headings, including the new `#93-version-gate` and `#104-idempotency`. No link reference is left undefined or unused. That is green.
  - **Caveat:** this is a second implementation, not the harness's own scripts. So it supports the brief's (T), (I), (K), (P) and (8), but it does not replace the human's re-run from the harness root, which the brief already requires.
  - `nox -s gate` is green, including `docs` (`gate-logs/C4-ci.log`, last lines).
- **The fixes asked for at iteration 4 hold:**
  - **C142 contradiction:** row `v1.md:741` now has the "Where L1 queues the row … `pending`, with no approval" clause that C142's second variant expects (`v1.md:1441`).
  - **G2 on a rebind the row already holds:** G2 now checks a held rebind seen again like a new one (`v1.md:807-816`, row `v1.md:750`, C136).
  - **C13:** it now uses a review that is current for the row, F6 (`v1.md:1328`). The old F1 is refused with exit 3, which matches 0005 `:2229` (resolve increments the revision).
  - **C14:** it now includes the retry of the same create (`v1.md:1329`).
- **Two-save bypass of C138:** I tried to show that `x` followed by `a` or `s` on a rebound row escapes the C138 refusal (rows `v1.md:742`, `:760`). I could not make it hold up as a defect. 0005 §8.2 `:1480` releases the claim on `x`, and the §10.3 withdrawal (`:1664-1673`) applies only to `approved` rows. So a `rejected` rebound row has no orphan left to restore, and recording the create or the skip is consistent.
- **G3 over-refusing:** G3 can exit 5 on a create that a newer review really did show. Example: the row is re-reviewed while it holds no match, and then an older file confirms the search match again (C143) before the newer file is saved. That fails safe (exit 5, nothing recorded) and cannot cause a wrong booking, so I am not raising it.

## Findings

- NEEDS-HUMAN [human] — `docs/design/specs/review-file/v1.md:741-742` and Open question 27 (`v1.md:1596-1603`): **"left out" is recorded as a state change.** 0005 §7 says a changed gate result "leaves the row out, reported, until a new review shows it" (`0005-beancount-ledger.md:1155-1157`, `:1194-1196`). §18.1 says a trade row whose untouched clearing account has closed is just "queued" (`:3103-3107`). In both cases the patch's table records the row's create anyway, only as `pending`: the `matched_entry` is cleared and its claim released.
  - **Concrete case:** a C6/C7-style trade row with an automatic match P is saved with `a` plus `u` on P's line, and its fixed clearing account has closed since the review. 0005 says only that this row is queued. The patch also releases P's claim and leaves a create the user never got accepted as the row's recorded state. Until the next review, P is unclaimed for that source account.
  - **Why it needs a human:** the brief says that where 0005 is silent, the spec should say so in an Open question instead of choosing. Here the spec chooses and lists the choice as "to confirm". The other reading, record nothing for a left-out or queued row, is just as possible and is closer to "left out".
- NEEDS-HUMAN [human] — `docs/design/specs/review-file/v1.md:1653-1661` together with rows `v1.md:747` and `:751`: **the outcome of one user sequence is undetermined.** The `match_source` a withdrawn rebind leaves is open. The table is a partition for every state, but the outcome of this sequence depends on a staging value no document fixes:
  - **Sequence:** after C135, the user reverts the edit of Q. F1 is saved with `?` on `c9e2d5`, which withdraws the rebind and restores Q (C139). Then F1 is saved with `m` on `c9e2d5.m2c8f4a6e1b97` (Q).
  - **If the writer leaves `rebound`:** the row is `pending`/`rebound`/Orphaned `no`/`match`/Same `no`, so it exits 5 (`v1.md:751`).
  - **If it writes `chosen` or `search`:** the chosen match is recorded (`v1.md:747`).
  - **Status:** the Open question discloses this, and it follows from human decision 3 (`human_correction` is not widened). It is not a build defect. It does mean the invariant "every (row state, decoded decision) pair has exactly one outcome" holds per cell but not across this sequence until 0005 or #129 settles it. The human should confirm that leaving it open is acceptable before #32/#194 build against R4.

I found no implementation-level (`[impl]`) defect. I tried to refute the partition, the pins, the interim ownership, the #199/#204/#205 bookkeeping, the anchors, the iteration-4 fixes, the C138 bypass and the scope of G2 and G3, and could not.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review: review-file R4 decide table (docs-only)

**Attacker-reachable inputs this diff touches:** the review file as handed back (threat model, *Where untrusted input enters* item 5: the user's edits are trusted, but memo text is echoed in the file). The patch only changes the spec (`docs/design/specs/review-file/v1.md`) that tells #32 and #194 how that file is decoded and decided. No code, dependency, fixture or threat-model surface changes. Gate T2 (`gate-logs/T2-threat-model.log`) agrees: no security-relevant path is touched.

## Findings

- NEEDS-HUMAN [impl] — **Severity: below High; no scale item names it exactly (staging only, no ledger write).** `docs/design/specs/review-file/v1.md:740`, with cases C123 (`:1422`) and C140 (`:1439`). **Input:** the saved review file, controlled by the (trusted) user. **What goes wrong:** an `approved` row whose `chosen` or `rebound` claim is orphaned stays `approved` with its approval when the file has `?` on the row or leaves it out. 0005 §10.3 (`docs/design/proposals/draft/0005-beancount-ledger.md:1663-1667`) says such a row "is not booked, and returns to `pending`", and that an `m`-derived match "is cleared". §8.2 says the orphaned claim "is not dropped". These two statements conflict for this cell. The spec resolves the conflict by keeping the approval, which is the one choice that ignores the user's withdrawal. Unlike points 24 to 27, it is not raised in *Open questions*, which goes against the brief's rule: "where 0005 is silent [or conflicts], say so in an Open question instead of choosing". **What it allows:** the approval the user tried to withdraw is still on record. If the orphan clears later (for example, the user reverts the edit of Q), the next `apply` validates the chosen match. The row is then marked `applied` against Q although the user saved `?`. Nothing is written to the ledger, but the bank line counts as booked by an entry the user withdrew, and only `autobook undo` reverses it. **Reproducer (synthetic, E6):** F1 with `m` on `c9e2d5.m2c8f4a6e1b97` (Q), recorded. The user edits Q. F1 with `?` on `c9e2d5`, accepted (C123: `approved` stays). The user reverts the edit. `apply` marks `c9e2d5` applied, matched to Q. **Fix the builder can make:** at minimum, add an Open question that names the §10.3/§8.2 conflict and this choice. Better, follow the shape of `:739` (the `search` case): `pending`, no approval, the match and its orphaned claim kept. This honours "not booked / returns to `pending`" and "the claim is not dropped". `decide` should also report that the `?` did not clear the match.

## Checked, no finding

- **Memo text forging or shifting a decision.** Stage 1 (`v1.md:672-690`) decodes `confirm` and `create` from `held_match`, a line ID fixed in the review record when the review is written (`v1.md:358-366`, R3 member table). It never uses row text or the live `matched_entry`. Row structure still comes from the parser by ID. A saved file decodes the same way on every read (`decide`, then `apply --from`). This closes the earlier ambiguity, in which `a` could be read as a create the user did not mean.
- **Booking without approval or with a different approval.** Every `record` outcome that approves comes from an explicit `a` or `m` decoded at stage 1. `keep` and `omitted` never approve (apart from the finding above, which keeps an existing approval). Cells that 0005 leaves undecided (`unverified`, `applied`, `repaired`) refuse with interim `exit 5` or are no-ops, which is the safe direction.
- **Double booking or retries.** A retry on an `applied` row (same create, confirm or match, `v1.md` table rows for `applied` with Same `yes`) is a no-op. Any other decision on an applied row is refused (`exit 5`). A destination typed over makes Same `no`, so that case is refused too (C14). G2 re-checks identity, fingerprint, uniqueness and per-account claims for every match or confirm, the kept ones included (C120, C124, C136, C139). G3 refuses a create over a `search` match the review did not show as proposed (C127). The sequence `s` then `a` (C128, `v1.md:1427`) creates over candidates the review did show. This is the user's own decision, bound to `shown`, and `apply` checks it again in §10.3 step 3, so it is not a G3 bypass.
- **Orphaned claims.** K1 and L2 keep `a`, `s` and `u` off orphaned rows. Withdrawing a rebind restores the orphaned claim, and G2 counts it.
- **Privacy and fixtures.** E6 and C116–C149 use only synthetic names and amounts (MUSTERMARKT, Zeta Markt). There are no IBANs, real memos or document content.
- **Test coverage.** This is a documentation change. The conformance cases are the tests that #32 and #194 will run. The gate C4-verify is `unverifiable` ("patch ships no test"), as expected for a spec change, so it is not a finding.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Confirm prior art for the affected file before sign-off. The brief records merged PR #201, an all-state PR search, and rejected rounds. The disposable checkout contains one synthetic base commit and no remote, and the rejected diffs are absent from the bundle (`brief.md:389`).
- [ ] C3 Change — Decide whether to specify exit 5 for `a` or `s` on a live rebind now. The patch treats replacement like withdrawal and refuses the whole file, while 0005 specifies restoration of the orphaned claim for withdrawal. The brief directs unresolved outcomes to Open questions (`docs/design/specs/review-file/v1.md:753`, `docs/design/specs/review-file/v1.md:1585`, `docs/design/proposals/draft/0005-beancount-ledger.md:1664`, `brief.md:11`).
- [ ] C4 Verification (red→green) — Run the named decision-table, ownership, pin, and anchor validators at sign-off. Their scripts and logs are absent from the bundle. Independent document checks turned green after restoring the patch, and the frozen pytest verifier exited 77 for the docs-only change (`brief.md:300`, `gate-logs/C4-verify.log:10`).
- [ ] C5 Causal adequacy — Make stage 2 evaluate omitted provisional approvals. Its listed-row rule leaves the `omitted` outcomes without a caller, so dropping a row can leave its earlier approval and claim in staging (`docs/design/specs/review-file/v1.md:664`, `docs/design/specs/review-file/v1.md:691`, `docs/design/specs/review-file/v1.md:738`, `docs/design/proposals/draft/0005-beancount-ledger.md:1664`).
- [ ] T5 Judgment — Add a C129 variant that switches between open expense accounts without changing a search and align G3 with that result. C129 changes the search, so it misses the typed-over create that falls into G3’s `Edited = no` refusal despite the brief’s exemption (`docs/design/specs/review-file/v1.md:631`, `docs/design/specs/review-file/v1.md:713`, `docs/design/specs/review-file/v1.md:826`, `docs/design/specs/review-file/v1.md:1428`, `brief.md:89`).
- [ ] Validation — fitness-to-purpose — Confirm that the interim behavior gives the renderer and parser a usable contract before #204 and #205 land, including whether the brief’s fallback list should explicitly preserve 0005’s no-op for a permitted `s` on an unverified row (`docs/design/specs/review-file/v1.md:769`, `docs/design/specs/review-file/v1.md:1636`, `docs/design/proposals/draft/0005-beancount-ledger.md:1648`, `brief.md:25`).
- [ ] `docs/design/specs/review-file/v1.md:741-742` and Open question 27 (`v1.md:1596-1603`): **"left out" is recorded as a state change.** 0005 §7 says a changed gate result "leaves the row out, reported, until a new review shows it" (`0005-beancount-ledger.md:1155-1157`, `:1194-1196`). §18.1 says a trade row whose untouched clearing account has closed is just "queued" (`:3103-3107`). In both cases the patch's table records the row's create anyway, only as `pending`: the `matched_entry` is cleared and its claim released.
- [ ] `docs/design/specs/review-file/v1.md:1653-1661` together with rows `v1.md:747` and `:751`: **the outcome of one user sequence is undetermined.** The `match_source` a withdrawn rebind leaves is open. The table is a partition for every state, but the outcome of this sequence depends on a staging value no document fixes:
- [ ] **Severity: below High; no scale item names it exactly (staging only, no ledger write).** `docs/design/specs/review-file/v1.md:740`, with cases C123 (`:1422`) and C140 (`:1439`). **Input:** the saved review file, controlled by the (trusted) user. **What goes wrong:** an `approved` row whose `chosen` or `rebound` claim is orphaned stays `approved` with its approval when the file has `?` on the row or leaves it out. 0005 §10.3 (`docs/design/proposals/draft/0005-beancount-ledger.md:1663-1667`) says such a row "is not booked, and returns to `pending`", and that an `m`-derived match "is cleared". §8.2 says the orphaned claim "is not dropped". These two statements conflict for this cell. The spec resolves the conflict by keeping the approval, which is the one choice that ignores the user's withdrawal. Unlike points 24 to 27, it is not raised in *Open questions*, which goes against the brief's rule: "where 0005 is silent [or conflicts], say so in an Open question instead of choosing". **What it allows:** the approval the user tried to withdraw is still on record. If the orphan clears later (for example, the user reverts the edit of Q), the next `apply` validates the chosen match. The row is then marked `applied` against Q although the user saved `?`. Nothing is written to the ledger, but the bank line counts as booked by an entry the user withdrew, and only `autobook undo` reverses it. **Reproducer (synthetic, E6):** F1 with `m` on `c9e2d5.m2c8f4a6e1b97` (Q), recorded. The user edits Q. F1 with `?` on `c9e2d5`, accepted (C123: `approved` stays). The user reverts the edit. `apply` marks `c9e2d5` applied, matched to Q. **Fix the builder can make:** at minimum, add an Open question that names the §10.3/§8.2 conflict and this choice. Better, follow the shape of `:739` (the `search` case): `pending`, no approval, the match and its orphaned claim kept. This honours "not booked / returns to `pending`" and "the claim is not dropped". `decide` should also report that the `?` did not clear the match.
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/specs/review-file/v1.md)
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
- Iteration delta (if iterating): Narrow rebuild. Keep the patch as it is (all validators green: T, I, K, anchors, #199=0) and fix only these: 1. Security finding (v1.md:740, C123/C140): approved row, chosen/rebound match, Orphaned=yes, keep/omitted currently becomes "no-op, stays approved". 0005 §10.3 (withdrawn row returns to pending, a chosen match is cleared) conflicts with §8.2 (an orphaned claim is not dropped). The cell is pinned in the brief, so keep its outcome. Add an Open question naming the §10.3/§8.2 conflict for this cell, and the consequence: if the orphan later clears, `apply` can book the withdrawn match, and only `autobook undo` reverses it. Name the alternative (`pending`, no approval, the match and its orphaned claim kept) as the candidate 0005 amendment. In the row text and C123, state that `decide` reports that `?` did not clear the match. 2. Rebound-row wording (v1.md:751, "pending/approved, search/chosen/rebound, Orphaned yes, orphan, match, Same no → record the rebind"): reconcile with 0005 §8.2 :1479 ("a different candidate under a rebound row aborts"). Either restrict the cell so Match=rebound exits 5, or state in the row and an Open question why a re-orphaned rebind is exempt, citing 0005. 3. T5: add a C129 variant where the destination is typed over to another open expense account without changing a search. Make G3's text and that case agree that a typed-over `a` (Edited=yes) is not refused. Do not reopen anything settled by the 2026-12-13 Plan decisions 1–7 (no split, no G4, applied retry no-op, G3 two-save path, orphan-gone chosen match).
- By / date: Eduard Ralph / 2026-12-13

## 10. Act candidates (hints for the next Act review)
- (empty is the common case)
