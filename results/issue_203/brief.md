# docs(review-file): decide table and decisions over time for pending, approved, skipped and rejected rows

- **Slug:** review-file-decide-table-decided-rows
- **Kind:** enhancement (design proposal content), documentation only
- **Defect:** On `main`, `docs/design/specs/review-file/v1.md` (#198, PR #201) leaves R4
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
- **Success criterion:** In the patched tree:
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
- **Falsifiability:** C4-verify cannot give red→green. The patch is `docs/*` only, so the
  harness's `engine/scripts/run-verify.sh` (autobook-pdca, not the target) reports
  UNVERIFIABLE into §6.
  - **Deterministic red → green, on `main`** (`v1.md` on `origin/main` is byte-identical
    to `results/issue_203/repro-main-v1.md` and to the old base `2fc4ad5`; checked
    2026-12-13):
    - (T) exits 1 ("found 0");
    - (I) exits 1 ("expected exactly one decide table, found 0");
    - (K) exits 1 ("expected exactly one decide table, found 0");
    - (P) prints 8.
    - All four must turn green.
  - **(K) is red against the rejected v3 table too:** v3's interim `applied` retry rows
    are `exit 5 — interim` (patched v3 `v1.md:781`), and its orphan-has-gone row is exit 5 (`:762`). So the
    three interim-retry pins and the decision-7 pin fail on
    `results/issue_203/iteration-v3/patch.diff`. A build that repeats v3's choices on these
    points cannot pass.
  - **Green-only:** (8) and `nox -s docs`.
  - **Left to judgement:** whether each decided cell the pins do not name is *right*
    against 0005, and whether (L), G2 and G3 have their cases. The human judges this at
    sign-off, with the reviewers' help.
  - **Where the human reads the harness output:** the reviewer leaf has no access to the
    harness scripts (v1–v3 C4 NEEDS-HUMAN). Do pastes the output of (T), (I), (K), (P) and
    (8) into `build-notes.md`. The human re-runs them from the harness root at sign-off, as
    `results/issue_203/harness-checks.log` records for v3.
- **Invariant to restore:** For every listed row, the file and its review record decode to
  exactly one decision without reading live row state. Every (row state under the writer
  lock, decoded decision) pair has exactly one outcome, and that outcome is the one 0005
  states wherever 0005 states one. Every check that could refuse the file has a stated
  place; where 0005 fixes no order between two checks, the spec fixes none either.
  Sources: 0005 §12, §8.2 and §10.3. This is a property of R1, R3, R4 and R5 together, not
  of one subsection.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Ordering note:**
  - First of three serial children of #199. #204 and #205 depend on this. No scheduling
    field is set here: this child has no prerequisite.
  - **No further split (human decision 1, 2026-12-13):** "a split should not be
    considered on account of code size, as long as it's under 150K production code". The
    ~47 KB docs patch is well under that. The `held_match`/R1 fix stays here as the stage
    1 decoding the table's `confirm`/`create` cells rest on. A size-backstop item at Check
    is cleared on this decision.
  - **Heads-up for #204:** #204's (K) K3 retry pins name every Orphaned value, but on an
    orphaned `applied` row a `match` on the edited entry fails R1's chosen-match conditions
    (`v1.md:338-340`, exit 5). This brief pins only Orphaned `no`. #204's re-check should
    look at that pin; it is not this child's to change.
  - Closing: closes its own issue; `Refs #199`, `Refs #126`.
- **Surfaces:** data
- **Difficulty:** high. One file, but the change reaches R1, R3, R4, R5, *Conventions*,
  *Conformance* and *Open questions*.
- **Scope:**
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
- **Repro instruction:** `git -C <target> show origin/main:docs/design/specs/review-file/v1.md > v1.md`.
  On that file, from the harness root:
  - `check-decision-table.py v1.md` exits 1 ("found 0");
  - `check-table-ownership.py --interim v1.md --own Status=unverified,applied --own Match=repaired`
    exits 1;
  - `grep -c "#199\|i199" v1.md` prints 8;
  - `check-pinned-cells.py --pins-from results/issue_203/brief.md v1.md` exits 1.
- **External dependencies:** none
- **Test file:** none in the target. This is a docs-only patch, and C4-verify is
  UNVERIFIABLE.
  - The binding deterministic checks are the harness scripts
    `results/issue_199/check-decision-table.py` (T),
    `results/issue_199/check-table-ownership.py` (I) and
    `results/issue_203/check-pinned-cells.py` (K; stdlib-only, it reads the axes from
    `check-decision-table.py` and every backticked pin span in this brief).
  - All three live in the autobook-pdca harness and are never copied into the target.
    They need only python3 and nox, which the base toolchain supplies.
  - Do runs them on the patched tree and pastes their output into `build-notes.md`. Do
    never edits a pin or a script. If a pin is wrong against 0005, Do says so in
    `build-notes.md` and leaves it failing for the human.
- **Design (binding; restated from the parent so Do needs no other file):**
  - **Stage 1, the parse (#194).** It reads the file and the review record its header
    names, and nothing else. For each listed row it gives exactly one **decoded decision**,
    or exit 5:
    - `keep`: the row line is `?` and there is no `m` on any candidate line (R5 `u`
      judgements may ride along; they are R5's);
    - `omitted`: the file does not list the row;
    - `create`: `a` where the record's `held_match` is `null`, or `a` plus the one `u` on
      the line `held_match` names (R1's create over the automatic match);
    - `confirm`: `a` on a row whose `held_match` is `search`, without that `u`. The entry
      is the one `held_match` names, never the row's live `matched_entry`;
    - `match`: `m` on one candidate line. The entry is the line's;
    - `skip` / `reject`: `s` / `x`.

    So a saved file means the same every time it is read.
  - **Stage 2, `decide` under the writer lock.** Every rule that needs the row's live
    state is here: its status, whether its claim is orphaned now, whether it is `applied`,
    and whether its stored destination differs. Both stages exit 5 and record nothing.
  - **Table format (pinned; the checker parses exactly this):**
    - one markdown table in R4 whose header row is exactly
      `| Status | Match | Orphaned | Offer | Decision | Same | Edited | Outcome | Cases |`;
    - each axis cell holds `any`, one value, or values separated by commas (backticks
      allowed);
    - Status: `pending`, `approved`, `skipped`, `rejected`, `unverified`, `applied`;
    - Match (`match_source`, `none` where `matched_entry` is `NULL`): `none`, `search`,
      `chosen`, `rebound`, `repaired`. `repaired` is a `rebound` row whose rebind was an
      applied-orphan repair `apply` has not validated yet (`applied_entry` `NULL`,
      `human_correction` holding the former `applied_entry`); it is `unreachable` on any
      status but `approved`;
    - Orphaned (the claim is orphaned under the lock, §8.2): `yes`, `no`;
    - Offer (the file's review record for the row): `orphan`, `other`;
    - Decision: `keep`, `omitted`, `create`, `confirm`, `match`, `skip`, `reject`;
    - Same (the decoded decision equals the row's recorded one): `yes`, `no`. `yes` means
      a `create` with the stored destination on a row recorded as a create, a `confirm` of
      the row's `search` match, a `match` on the row's `matched_entry`, `skip` on a
      `skipped` row, or `reject` on a `rejected` row. It is always `no` on `pending`, and
      `any` for `keep`/`omitted`;
    - Edited (the file types over the row's account or a split's destination posting, R3):
      `yes`, `no`;
    - Outcome starts with exactly one of `record …` (naming what changes: status,
      `matched_entry`, `match_source`, `human_correction`, `applied_entry`, the record's
      `approved`, the claim, the revision), `no-op`, `exit 5`, `unreachable — <reason>`.
      Exit 3 never appears;
    - Cases: one or more `C<n>`, each a row of *Cases*; optional only for `unreachable`;
    - the pause is not an axis: it never changes a stage 2 outcome, and R4 says so in one
      sentence (apply queues what it bars; a pointer to #129);
    - rows may be in any order (a partition, not a first match). Prefer fewer, wider rows.
  - **Inputs to re-check, never to paste:** the rejected tables of #199 v4–v6
    (`results/issue_199/iteration-v*/patch.diff`) and #203 v1–v3
    (`results/issue_203/iteration-v*/patch.diff`). Their shape is right; several of their
    cells, and G4, were rejected. Case numbering across the split: #203 C116–C149 plus
    interim C13/C14; #204 C150–C169 and C24–C34, and it rewrites C14; #205 C170 onwards and
    C44–C48, and it rewrites C13.
- **Citations expected:**
  - In the spec: section anchors only.
  - In `build-notes.md`: `path:line` on `main`, where `v1.md` and 0005 are byte-identical
    to the old base `2fc4ad5` (checked 2026-12-13: no `docs/design/` change between them).
    0005 lines are in `docs/design/proposals/draft/0005-beancount-ledger.md`:
    - §8.2: orphan and pause `:1420-1427`; rebind, chosen match and its exemptions, same
      choice/rebind seen again `:1441-1479`; `x` and `?` on an orphan `:1480-1484`;
    - §10.3: `apply`'s order and the current-review refusal `:1631-1648`; batch and
      implicit withdrawal `:1649-1679`; step 2 filter `:1706-1715`; step 3 re-search of
      matches and creates `:1735-1750`;
    - §12: strict parser and open-account check `:2644-2655`; handed-back-file checks
      `:2670-2700`;
    - §18.1: *One decision per row* `:3354-3362`;
    - staging schema: `:2495-2530`.
  - **Peer pattern:** #198's R1 *Offer* list (`v1.md:101-145`) and its *Cases* table
    (`:1047` ff.).
- **Prior-art check (triage cycles):**
  - On 2026-12-13, `git -C <target> log origin/main -- docs/design/specs/review-file/v1.md`
    shows only `aa45ca3` (#198, PR #201, merged). `gh pr list --state all --search
    review-file` (2026-12-12) shows no other PR on the path.
  - #203 has no tracker comments (checked 2026-12-13). Its body is the brief as `split
    --accept` filed it. #199 has none; #126 has only the automated triage comment.
  - Rejected work: #126 v1–v3, #199 v1–v6, #203 v1–v3 (`results/issue_*/iteration-v*`).
    #203 v3 was returned to Plan at sign-off; this brief answers that sign-off's delta
    (below).
- **Disposition hint:** new-feature

## Human decisions (Plan session, 2026-12-13)

These answer the #203 v3 sign-off's re-plan delta. The numbers are the ones the fields above
cite.

1. **No split.** The size backstop does not justify one: a slice under 150K of production
   code is not split for size. The `held_match`/R1 fix stays.
2. **No G4.** An evidence-only file replayed after another file decided the row is decided
   per row, by §10.3's implicit withdrawal (A8).
3. **`human_correction` is not widened.** The spec states only what 0005 says it holds.
4. **Precedence:** where 0005 fixes no order (`decide`'s journal, re-check, version gate,
   current-review refusal and parse), R4 fixes none, and an Open question names it.
5. **An `applied` row's retry** (`Same = yes`, not orphaned) is `no-op — interim`, following
   0005 §10.3 step 2 and §8.2. It is not exit 5.
6. **The G3 two-save path is intended.** It is documented with a case and a pointer to
   apply's re-search.
7. **A `chosen` match whose orphan has gone follows §8.2 literally** (record; G2 still
   checks the entry). This reverses the v6 sign-off's decision (a).

How the rest of the v3 delta is answered: the pins were already in v3 and are kept, and
the stage 2 pins are added. The labels are restated inline (*Design*, S1). A5 maps all
eight `#199` lines. The link targets are #204 and #205. The closed-destination check and
R5's `u`-on-orphan refusal are (L).

## Iteration 4 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 3): rebuilding for the implementation-level findings — C4 Verification (red→green) — Confirm the four named harness validators at sign-off. The bundle lacks their scripts and logs. Independent checks found a complete 3,360-cell partition, all 11 pins passing, and 12 valid proposal anchors. The frozen pytest verification log records exit 77 for a docs-only patch (`docs/design/specs/review-file/v1.md:730`, `gate-logs/C4-verify.log:10`).; C5 Causal adequacy — Make the live fingerprint and unique-resolution checks explicit on an already-held rebind. A replay can record a new approval without taking a new claim, leaving G2’s stated trigger too narrow for the check 0005 requires at `decide` (`docs/design/specs/review-file/v1.md:746`, `docs/design/specs/review-file/v1.md:801`, `docs/design/proposals/draft/0005-beancount-ledger.md:1469`).; T5 Judgment — Give C13 a genuinely current review of an unverified row and add a same-create retry to C14. C13 currently reuses a stale revision on listed rows, and C14 exercises only confirm and match retries (`docs/design/specs/review-file/v1.md:1315`, `docs/design/specs/review-file/v1.md:1316`, `docs/design/proposals/draft/0005-beancount-ledger.md:2229`).; The table row at `docs/design/specs/review-file/v1.md:737` contradicts its own cited case C142 (`v1.md:1428`). The row is `pending`/`approved`, `none`/`search`/`chosen`, Orphaned `no`, Offer `other`, `create`, Edited `no`, and its outcome is "record the create: `approved` … the approval". It lists C142 as a case that shows this. C142's second variant (C22's trade-line `a`, with the clearing account closed after the review and the fixed destination left untouched) expects "accepted, and that row is queued, **not approved**". That follows 0005 §18.1 (`0005:3104-3107`, "that row alone is queued") and §7 (`0005:1194-1197`, a changed gate result "is left out and reported").. Deferred, not addressed here: 2 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v4/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 5 — carry-forward (from the previous attempt)
- Sign-off rationale: Narrow rebuild. Keep the patch as it is (all validators green: T, I, K, anchors, #199=0) and fix only these: 1. Security finding (v1.md:740, C123/C140): approved row, chosen/rebound match, Orphaned=yes, keep/omitted currently becomes "no-op, stays approved". 0005 §10.3 (withdrawn row returns to pending, a chosen match is cleared) conflicts with §8.2 (an orphaned claim is not dropped). The cell is pinned in the brief, so keep its outcome. Add an Open question naming the §10.3/§8.2 conflict for this cell, and the consequence: if the orphan later clears, `apply` can book the withdrawn match, and only `autobook undo` reverses it. Name the alternative (`pending`, no approval, the match and its orphaned claim kept) as the candidate 0005 amendment. In the row text and C123, state that `decide` reports that `?` did not clear the match. 2. Rebound-row wording (v1.md:751, "pending/approved, search/chosen/rebound, Orphaned yes, orphan, match, Same no → record the rebind"): reconcile with 0005 §8.2 :1479 ("a different candidate under a rebound row aborts"). Either restrict the cell so Match=rebound exits 5, or state in the row and an Open question why a re-orphaned rebind is exempt, citing 0005. 3. T5: add a C129 variant where the destination is typed over to another open expense account without changing a search. Make G3's text and that case agree that a typed-over `a` (Edited=yes) is not refused. Do not reopen anything settled by the 2026-12-13 Plan decisions 1–7 (no split, no G4, applied retry no-op, G3 two-save path, orphan-gone chosen match).
- Sign-off session carry-forward (captured live, before §9 flattened it):
  Narrow rebuild. Keep the patch as it is (all validators green: T, I, K, anchors, #199=0) and fix only these:
  1. Security finding (v1.md:740, C123/C140): approved row, chosen/rebound match, Orphaned=yes, keep/omitted currently becomes "no-op, stays approved". 0005 §10.3 (withdrawn row returns to pending, a chosen match is cleared) conflicts with §8.2 (an orphaned claim is not dropped). The cell is pinned in the brief, so keep its outcome. Add an Open question naming the §10.3/§8.2 conflict for this cell, and the consequence: if the orphan later clears, `apply` can book the withdrawn match, and only `autobook undo` reverses it. Name the alternative (`pending`, no approval, the match and its orphaned claim kept) as the candidate 0005 amendment. In the row text and C123, state that `decide` reports that `?` did not clear the match.
  2. Rebound-row wording (v1.md:751, "pending/approved, search/chosen/rebound, Orphaned yes, orphan, match, Same no → record the rebind"): reconcile with 0005 §8.2 :1479 ("a different candidate under a rebound row aborts"). Either restrict the cell so Match=rebound exits 5, or state in the row and an Open question why a re-orphaned rebind is exempt, citing 0005.
  3. T5: add a C129 variant where the destination is typed over to another open expense account without changing a search. Make G3's text and that case agree that a typed-over `a` (Edited=yes) is not refused.
  Do not reopen anything settled by the 2026-12-13 Plan decisions 1–7 (no split, no G4, applied retry no-op, G3 two-save path, orphan-gone chosen match).
- Full previous attempt preserved in `iteration-v5/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 6 — carry-forward (from the previous attempt)
- Sign-off rationale: Narrow rebuild. Keep the patch as it is (T, I, K, anchors all green, #199=0, #204=17, #205=8; verified at sign-off) and fix only these: 1. C129 / G3 (v5 sign-off item 3 not done as asked): a destination typed over to another open expense account must NOT be refused. Make G3 exempt any `a` whose destination the file types over (whether or not a search changes), or redefine Edited so such an edit is `yes`. Then make G3's text, the Edited definition, R3's citation and C129's second variant agree: accepted, not exit 5. 2. Row ~755 (pending/approved, rebound, Orphaned yes, Offer orphan, match, Same no -> record the rebind): the review record cannot tell which orphan the review showed, so a review that showed orphan Q could rebind a row whose current orphan is R'. Restrict that cell so Match=rebound exits 5 (follows 0005 §8.2:1479 literally). Keep search/chosen as they are. Update C140's last variant and Open question 26 to match. 3. Open question 28: correct the consequence sentence. Per 0005 §10.3 (:1648-1663), `apply` books only rows the applied file marks, so a lingering approval alone is not booked. State the real consequence (the row stays `approved` and is reported; a later `m` books it either way), and keep the candidate 0005 amendment. 4. R4 stage 2 wording: say explicitly that stage 2 judges every row the review lists, including rows the file omits (`omitted`), so no implementer can iterate only the returned lines. Do not reopen the 2026-12-13 Plan decisions 1-7 or anything else that is settled.
- Sign-off session carry-forward (captured live, before §9 flattened it):
  Narrow rebuild. Keep the patch as it is (T, I, K, anchors all green, #199=0, #204=17, #205=8; verified at sign-off) and fix only these:
  1. C129 / G3 (v5 sign-off item 3 not done as asked): a destination typed over to another open expense account must NOT be refused. Make G3 exempt any `a` whose destination the file types over (whether or not a search changes), or redefine Edited so such an edit is `yes`. Then make G3's text, the Edited definition, R3's citation and C129's second variant agree: accepted, not exit 5.
  2. Row ~755 (pending/approved, rebound, Orphaned yes, Offer orphan, match, Same no -> record the rebind): the review record cannot tell which orphan the review showed, so a review that showed orphan Q could rebind a row whose current orphan is R'. Restrict that cell so Match=rebound exits 5 (follows 0005 §8.2:1479 literally). Keep search/chosen as they are. Update C140's last variant and Open question 26 to match.
  3. Open question 28: correct the consequence sentence. Per 0005 §10.3 (:1648-1663), `apply` books only rows the applied file marks, so a lingering approval alone is not booked. State the real consequence (the row stays `approved` and is reported; a later `m` books it either way), and keep the candidate 0005 amendment.
  4. R4 stage 2 wording: say explicitly that stage 2 judges every row the review lists, including rows the file omits (`omitted`), so no implementer can iterate only the returned lines.
  Do not reopen the 2026-12-13 Plan decisions 1-7 or anything else that is settled.
- Full previous attempt preserved in `iteration-v6/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).
