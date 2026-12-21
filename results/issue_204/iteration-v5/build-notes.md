# build-notes — #204, re-plan v4, Do iteration 5 (after the iteration 4 carry-forward)

Withheld from the reviewer; for the human at sign-off.

## 0. Result at a glance

- **Artifacts:**
  - `patch.diff`: one file, `docs/design/specs/review-file/v1.md`, +408/−99, 805 diff lines.
  - **No target test.** The brief says "Test file: none in the target (docs only; C4-verify
    UNVERIFIABLE)". Its binding is the four harness checkers (§7).
- **Base:** the worktree HEAD `c1788b82e19ea6bd4b3f45387b93b6eb03cf1a4b` is
  `origin/pdca-integration/main-r746277a58d04`, the folded tree that carries #203
  (`results/issue_204/stack-base`, `stack-base-tip`). `patch.diff` applies with
  `git apply --check` to that base's `v1.md`, and the result is byte-identical to the
  worktree file.
- **What this iteration does:** it rebuilds on the v4 patch and fixes the two `[impl]`
  findings of the iteration 4 carry-forward (§2). Everything else in v4 is kept.
  - v4 → v5 in `v1.md`: +51/−33 lines.
  - The two fixes touch these places:
    - stage 1's held paragraph;
    - G2;
    - R4's *A match held, not marked*;
    - E6's F10 comment line;
    - C32 and C204, and the new case C205;
    - the *Conformance* range;
    - question 31.
- **Checkers and gates:** (T) exit 0, (R) exit 0, (K) exit 0 with 19 of 19 pins, (8) exit 0,
  and (P) prints `0`. `nox -s gate` exits 0, typos and docs included. The pinned gitleaks
  (v8.30.1) finds no leaks.
- **Red → green:**
  - On BASE, (R) exits 1 with 1120 problems and (K) exits 1 with 9 failing pins.
  - On the v3 table, (K) exits 1 on the decision 2 `orphan` pin only.
  - On this patch all of them exit 0.
  - The two carry-forward fixes have no axis, so no checker can turn them red (§9).
- **Line numbers:**
  - `BASE :n` is `v1.md` at c1788b8.
  - `v5 :n` is the patched `v1.md` in `$PDCA_WORKTREE`, the tree `patch.diff` produces.
  - `v4 :n` is the previous attempt's tree (`iteration-v4/patch.diff`).

## 1. Base and precondition (checked before any edit)

- **`$PDCA_VERIFY_BASE` is unset in the Do leaf.** I resolved it as v4 did and as the
  harness does for the verifier gate, as `origin/<stack-base>`:
  - `results/issue_204/stack-base` reads `pdca-integration/main-r746277a58d04`;
  - `git rev-parse HEAD`, `git rev-parse origin/pdca-integration/main-r746277a58d04` and
    `stack-base-tip` all give `c1788b82e19ea6bd4b3f45387b93b6eb03cf1a4b`.
- **The worktree was clean at that commit**, and its `v1.md` is byte-identical to BASE
  (`cmp`).
- **The precondition passed** before any edit, so #203 is folded in:

  ```
  $ python3 -I results/issue_199/check-table-ownership.py --interim BASE --own Status=unverified,applied --own Match=repaired
  interim: 3360 cells, 1568 deferred to later children, 0 problems
  EXIT 0
  ```

- **Scratch files:**
  - `$PDCA_WORKTREE/.pdca-scratch/` holds `BASE-v1.md` (`git show` of the base), `V4-v1.md`,
    a v3-applied copy, a line-mapping helper, the checker outputs and the gate logs.
  - The directory is untracked and not in `patch.diff`. The gate (typos included) passed
    with it present.
  - The harness's lane reset (`git reset --hard` plus `git clean -ffdxq`) reclaims it. I
    did not delete it, because cleanup is the harness's job.

## 2. The iteration 4 carry-forward: what changed and why

The rationale names two `[impl]` findings. I applied `iteration-v4/patch.diff` (it passes
`git apply --check` on the base), then fixed both. I re-submitted no rejected approach
unchanged.

### 2.1 C5: an old held review could silently reverse a newer choice

**The defect, traced through v4's text.** Each step names the cell it meets:

| Step (from the state in which F10 is written: `c9e2d5` `approved`, `chosen` Q, Q has an identical copy) | v4 | v5 |
|---|---|---|
| F10 with `m` on R | stage 1 `match` R; `approved`/`chosen`/`no`/`other`/`match`/Same `no` → v4 :813 record the chosen match on R, Q released | the same (v5 :815) |
| F10 saved as written (row line `?`, no `m`) | stage 1 held decode → `match` Q (v4 :740-748); Same `no` → v4 :813 **records Q again**; G2 accepts 2 entries (v4 :907) | G2: the row no longer holds the held match → **exit 5** (v5 :908-915) |
| F10 without `c9e2d5` | same as the row above (held omission → `match` Q) | **exit 5** (G2) |
| *(deferred adversary item, same root)* F1 with `x` on `c9e2d5` → `rejected`; then F10 without the row | `rejected`/`chosen`/`match` → v4 :813 re-approves Q and retakes the claim | **exit 5** (G2) |
| *(same)* F1 with `?` → withdrawal (`pending`, `none`); then F10 without the row | `pending`/`none`/`match` → v4 :813 re-approves Q | **exit 5** (G2) |

- **Root cause.** Stage 1 cannot see live state, so a held row's `?` or omission always
  decodes `match` on the held entry. The table's `match` cells for rows whose match is not
  `rebound` record a chosen match whatever Same is (#203's v5 :815). So a held decode that
  is no longer "the same choice seen again" became a new choice the user never marked.
- **The fix (A9, G2, v5 :908-915).** Where the outcome records a `match` decoded from a held
  match, G2 accepts it only where the row is `approved` and still holds the match the review
  held: `matched_entry` the held entry, with the held `match_source` (`rebound` for a
  `repaired` row, the staging value). Otherwise the file exits 5. A held match keeps a
  recorded match and never chooses one.
  - **Why this restores the invariant.** The brief's *Invariant to restore* says a re-review
    saved unchanged "never withdraws or changes what was decided … It may only refuse, and
    only where the row's live state has changed since the review".
    - v4 changed what was decided, from R back to Q.
    - v5 refuses instead, and only in that situation. A held record is written only for an
      `approved` row with that match (v5 :946-952, :964-970). So a row that no longer holds
      it has, by construction, changed since the review.
  - **Why G2 and not a new rule.** The brief's (A) list is closed. A9 is "amendments to
    #203's stage 1 decoding table **and G2**", and v4's G2 held clause (the `count`
    relaxation) already lives there.
    - G2 is a precedence step 4 file-level rule. The parent brief (*Precedence*, step 4) and
      this brief's (O) allow exactly such a rule to "turn the file into exit 5".
    - A new live check (an "L4") would be an amendment (A) does not list. A table change is
      impossible: the cells are #203's and frozen ((R) would flag them), and the brief
      forbids a new axis or value.
  - **Scope.** The condition reaches only outcomes that record a `match`, which is G2's own
    scope (v5 :898). An `applied` row that a held review meets after apply is a K3 retry: a
    no-op (v5 :842) that records nothing, so G2 does not judge it. The stage 1 pointer says
    "where the table records that `match`" (v5 :746) for the same reason.
  - **No pin or cell moves.** (T), (R) and (K) are unchanged (§7). #203's frozen pin
    `Status=approved; Match=chosen; Orphaned=no; Offer=other; Decision=match; Edited=no => record`
    still holds, because the table still says `record`, and G2 overrides by refusing, as
    step 4 allows.
- **Where the change is:**
  - stage 1's held paragraph, a pointer to G2 and C205 (v5 :745-747);
  - G2, the condition (v5 :908-915); the `count` relaxation that follows is v4's text,
    unchanged (v5 :915-923);
  - R4's *A match held, not marked*, its last sentence (v5 :989-993);
  - the new case **C205** (v5 :1707): F10 with `m` on R and then F10 as written or without
    the row, and F1 with `x` or `?` and then F10 without the row, each exit 5 (G2);
  - *Conformance*: "C200 to C205" (v5 :1189-1190);
  - question 31: "G2 accepts it only while the row is `approved` with that match … (C205)"
    (v5 :1956-1958). This narrows the departure from 0005 §8.2 the human is asked to
    confirm: it is now keeping only.
- **Why a new case and not an extended C32.** C32 (v5 :1569) already carries four inputs,
  all from the state in which F10 is written. The defect needs a different sequence, a
  decision recorded first and F10 after it. C205 is in the C200–C209 range the brief
  reserves for #204.

### 2.2 T5: C204's `no_create` held row was told to enter `x`, which R6 aborts

- **The defect.** v4's R4 rule (v4 :969-972) made every held comment say "`x` on the row, or
  removing the copy and taking a new review, withdraws it". C204's row has the offer
  `no_create`, under which R6 aborts `x` (v5 :1143-1145). v4's comment also said `x`
  "withdraws". It does not: `x` rejects the row (C32: `rejected`, no approval), and a §10.3
  withdrawal returns the row to `pending`.
- **The fix (v5 :971-977).** The comment says that the match is kept and why it is not
  marked. It also says how the user ends it:
  - removing the copy and taking a new review, which marks the match, so that clearing its
    `m` withdraws it;
  - and, only where the row's offer allows `x` (every held offer but `no_create`, R6), `x` on
    the row, which rejects the row and releases the match.

  A held row's offer is never `orphan` (an orphaned row gets `held_match` `null`, v5
  :952-954) and never `evidence_only` (that is a `rejected` row). So `no_create` is the
  only held offer without `x`.
- **Other places:**
  - **F10's comment line** (v5 :1519, offer `full`) now reads "x rejects the row; to
    withdraw the match, remove the copy and review again".
  - **C32** (v5 :1569) says its comment names the removal of the copy and `x`.
  - **C204** (v5 :1706), the reviewer's ask, now covers the instruction:
    - the comment names no `x` and sits above the no-create comment (R1);
    - with `x`: exit 5 at stage 1 (R6);
    - after the copy is removed, the next review (`no_create`) pre-marks the match, and with
      its `m` cleared the file is accepted and the match withdrawn (`pending`, no approval,
      the match cleared and released). That last step is the decide table's withdrawal
      cell, v5 :806.

### 2.3 Deferred findings this resolves as a side effect (for the human to confirm)

These are in `deferred-findings.json`, marked "not build work". I did not set out to change
them, but they share a root with the two `[impl]` fixes:

- **"Omitting a held row brings back a decision that another file has since reversed."**
  - C205's F1 `x` and `?` variants now exit 5 through the same G2 condition.
  - The adversary wrote that the builder "cannot narrow this without making the decoding
    depend on live state or adding an axis". G2, a stage 2 file-level rule that A9 permits,
    narrows it without either. Decoding stays live-state-free, and stage 1 is unchanged.
  - The human chose between "accept the revival" and "limit held `omitted`→`match` to a row
    that is still `approved` with that match". This implements the second, as a refusal
    (the only override step 4 allows).
- **"The held-match comment says `x` 'withdraws' the match, but `x` rejects the row."**
  - The new comment text says `x` rejects the row and releases the match, and it names the
    removal of the copy as the way to withdraw.
  - Whether the comment should also name `s` is left open, since the adversary called that
    a product decision. I added no `s`.

## 3. *Changes from v3*: where each one is (kept from v4, v5 lines)

1. **Decision 1, the held match.**
   - R3: the `held_match` member row is widened with the held form (v5 :550). The paragraph
     "A held match and a shown orphan" gives the exact form and a JSON example (v5 :597-631).
   - Stage 1 (A9):
     - the `keep`, `omitted`, `create` and `match` rows (v5 :727-731);
     - the held paragraph after K1 (v5 :740-750), now with the G2 pointer (§2.1).
   - Stage 2 intro: "`omitted` unless its match is held" (v5 :755).
   - G2 (A9): the `count` relaxation at `decide` only, plus, new in v5, the keep-only
     condition (v5 :908-923). It also states the divergence from §8.2 and §18.1, that apply
     still queues, and points to question 31.
   - The R4 rule "A match held, not marked" (v5 :964-993):
     - `held_match` held; `?`, no `m` and no `u`;
     - the `#` comment, offer-accurate in v5;
     - the unchanged save and the omission meet the same-choice cells;
     - the reroute of a row orphaned after the review is intended;
     - new in v5: a held match never chooses again (C205).
   - The pause comment goes above the held comment too (v5 :1000-1003).
   - R5: `-` on every line of a held row (v5 :1066-1067).
   - E6: F10 and its file (v5 :1510-1524).
   - Cases:
     - C32 rewritten (v5 :1569);
     - C200, a further copy, and the held row orphaned after the review (v5 :1702);
     - C201, `repaired` plus a copy of Q′ (v5 :1703);
     - C204 (v5 :1706);
     - C205 (v5 :1707).
   - The v3 sentences on an R2 withdrawal are rewritten:
     - v3 :870-873 is now v5 :950-954, "holds the match instead (below)";
     - v3 :1605-1612 is now question 12 (v5 :1764-1769): "R2 never makes a file saved
       unchanged withdraw a recorded match".
2. **Decision 2.** v3 :803 is split by Offer:
   - `orphan` → no-op with a report (v5 :855);
   - `other` → exit 5 (v5 :856).

   C159 and C160 are rewritten (v5 :1691-1692), and question 30 matches (v5 :1929-1954).
3. **Decision 3.**
   - `orphaned_claim` is added in four places:
     - the JSON example (v5 :505);
     - the member table (v5 :551);
     - the held and shown-orphan paragraph (v5 :597-631);
     - the "MUST write … None of … changes afterwards" lists (v5 :633-636).
   - L3 is added (A10; v5 :883-894), and the order of the checks names it (v5 :714).
   - The owned `record` cells cite L3: v5 :847, :848, :863 and :864.
   - Cases: C202 (v5 :1704) and C203 (v5 :1705). F8 and F9 say which orphaned claim each
     record names (v5 :1503-1508).
   - Question 30's sentence is rewritten: "A review of an earlier orphan that is still
     current cannot rebind, or reject, such a row" (v5 :1948-1952).
4. **Decision 4.** A8 is listed in §4 as authorized.
5. **Decision 5.**
   - BASE :775's clause "and an `applied` row is never booked again" is untouched: v5 :837's
     outcome text is byte-identical to BASE :775's. Only its Status cell loses `applied`
     and its Cases cell loses C14, because those `applied` cells are owned (v5 :841).
   - v3's explanation (v3 :1832-1838) stays removed.
6. **C5, the restored claim's state.**
   - The withdrawal row (v5 :854) restores the claim "in the state the loaded ledger gives it
     under the writer lock".
   - C158 is extended (v5 :1690): Q is added back while Q′ stays eligible, and the repair's
     `m` is then cleared. The claim on Q is live. The missing-Q variants are kept.
   - No sentence covers the pause clearing. The existing pointer stays (v5 :796-799).
7. **T5, C34.**
   - C34 (v5 :1571) uses E3's `6d7e8f` under `no_create`, with separate lines for `m` and
     `u`.
   - The case shows that clearing the pre-marked `m` keeps the coverage (H).
   - It also shows that an unmarked review with an eligible line ends it (J).

## 4. Amendments (A), each with its lines on BASE and on v5

- **A1 widened:**
  - the R3 JSON example: `"orphaned_claim": null` is added after BASE :498 (v5 :505);
  - the member table `held_match` row (BASE :543 → v5 :550) and the new `orphaned_claim` row
    (v5 :551);
  - the held and shown-orphan paragraph with its second JSON example, inserted before BASE
    :588 (v5 :597-631);
  - "MUST write `offer`, `held_match`, … None of … changes afterwards" (BASE :588-590 → v5
    :633-636).
  - **Two edits follow from A1 and are kept from v3:**
    - R1's create paragraph reads "names in `held_match` with `search`" (BASE :359-360 → v5
      :364-366);
    - G3 reads "`held_match` is not `search`" in place of "is `null`" (BASE :836 → v5
      :935), with C168 added. G3's meaning is unchanged.
- **A2's pre-mark part:**
  - *Conventions*' `fx_confirmation` item (BASE :133-137 → v5 :132-140) and the
    `no_chosen_match` item (v5 :141-142);
  - R1's "The kind describes the entry" (v5 :229-231);
  - the *Fields* status column (BASE :242 → v5 :242);
  - R1's `m` paragraph and its abort list (BASE :325-336 → v5 :315-349);
  - R3's `fx_offered` paragraph (BASE :570-571 → v5 :571-580);
  - E6's reading of §7's "no line is pre-marked" (BASE :1272 → v5 :1443);
  - question 12 (BASE :1500-1506 → v5 :1748-1778).
- **A3:**
  - R5 *Keeping and replacing it* (BASE :902-905 → v5 :1064-1067): no `u` under a
    pre-marked row and `-` on every other line, and `-` on every line under a held row;
  - R4 says the same from `review-file`'s side (v5 :957, :969-970).
- **A7:** the *Scope* row "Pre-marking" (BASE :53 → v5 :52).
- **A8 (decision 4), authorized:**
  - C138's fixture (BASE :1448 → v5 :1670): the later review pre-marks R's `m`, which the
    user clears. It is still exit 5.
  - R5's rule that a `-` under a review whose `held_match` is `chosen`/`rebound`, pre-marked
    or held, ends no coverage (BASE :917-920 → v5 :1080-1091).
- **A9:**
  - the stage 1 table (BASE :679-683 → v5 :727-731);
  - the held paragraph after K1 (after BASE :690 → v5 :740-750);
  - the stage 2 intro (BASE :692-695 → v5 :755);
  - G2's held clause (inserted at BASE :824 → v5 :908-923). **v5 widens it with the
    keep-only condition (§2.1).** It stays a G2 amendment for a held match, inside A9;
  - question 31 (new, after the last BASE question → v5 :1955-1970).
- **A10:** L3 (after BASE :807-810 → v5 :883-894), and the order of the checks (v5 :714).
- **C14:** rewritten from the interim case (BASE :1340 → v5 :1551).

## 5. Other edits outside the owned rows (kept from v4)

- **(P):**
  - the *Scope* intro (BASE :41-43 → v5 :41-43);
  - the Outcome note (v5 :787-788);
  - the interim question in *Left open* (BASE :1682-1698 → v5 :2003-2008), now
    `unverified` only;
  - the `[i204]` link definition (BASE :1731), deleted.
- **The Match column's `repaired` definition** (BASE :701-704 → v5 :762-765).
- **Point 6:**
  - the pause note (v5 :796-799);
  - the R4 rule (v5 :994-1003);
  - E6/F3 (v5 :1473-1474, :1482).
- **R4's intro sentence** (v5 :701-703).
- **The *Conformance* intro** (BASE :1018-1021 → v5 :1189-1192). R4's cases are now C13, C14,
  C24–C33, C116–C169 and C200–C205. C44–C48 and C170–C199 stay #205's.
- **Question 26:** the accuracy edit forced by A1/A10 (v5 :1874-1894), as explained in v4's
  notes.
- **E6 fixtures** F7–F10 (v5 :1488-1524).

R2 and R6 are untouched. All of BASE's outcome cells outside (R) are unchanged, and (R)
checks that mechanically.

## 6. The checklist → case IDs

Each item names the case and the exit that case states. Items 1–11 are the brief's.
Items 12–13 are this iteration's carry-forward.

1. **Held row saved unchanged:** **C32** (v5 :1569). Accepted, `approved` with Q and its
   claim, and "`apply` queues it while the copy exists". Exit 0.
2. **Held row omitted:** **C32**, "and without the row: accepted each time", with the same
   outcome. Exit 0.
3. **Held row with `x`:** **C32**: accepted, `rejected`, no approval, Q released. Exit 0.
4. **Held row with `u` on Q's line:** **C32**: exit 5, at stage 1. **C204** (v5 :1706) binds
   the held-specific rule under an offer, `no_create`, that otherwise allows that `u`.
   Exit 5.
5. **Held row orphaned after the review, saved unchanged or omitted:** **C200** (v5 :1702),
   exit 5 twice.
6. **`repaired` plus a copy of Q′, saved unchanged:** **C201** (v5 :1703). Accepted, still
   `repaired`, no claim on Q restored. Exit 0.
7. **L3 on `applied`:** **C202** (v5 :1704).
   - F8 with `m` on R, and with `x`: exit 5 twice (L3).
   - The fresh review (C169's) with `m` on R: the repair. With `x`: `rejected`.
   - On an `applied` row the fresh review is C169's, because F9 is defined for the
     `approved`/`repaired` state.
8. **L3 on `approved`/`repaired`:** **C203** (v5 :1705).
   - F8 with `m` on R, and with `x`: exit 5 twice.
   - F9 with `m` on R: the repair rebound again. With `x`: `rejected`.
9. **C158** (v5 :1690). With Q restored and the `m` cleared: accepted, `applied`, the claim on
   Q live. In the missing-Q variants: orphaned. Exit 0.
10. **C34** (v5 :1571). H with its `m` cleared keeps the earlier judgement, and J ends it.
    Exit 0.
11. **F9 saved as written:** **C160** (v5 :1692). Accepted, the orphan kept, and with `m` on R
    under `d3f1a8` the rest of the file is processed. Exit 0.
12. **Carry-forward C5, a held review never chooses again:** **C205** (v5 :1707).
    - F10 with `m` on R is recorded; F10 then saved as written or without the row: exit 5
      twice (G2).
    - F1 with `x`, or with `?`, is recorded; F10 then without the row: exit 5 (G2).
13. **Carry-forward T5, the comment matches the offer:**
    - **C204** (v5 :1706) under `no_create`: the comment names no `x`; `x` exits 5 at
      stage 1; the copy removed and the new review's `m` cleared → accepted, withdrawn,
      `pending`.
    - **C32** (offer `full`): the comment names `x`.

## 7. Checker outputs (verbatim)

All of them run from the harness root.

- `V1` = `$PDCA_WORKTREE/docs/design/specs/review-file/v1.md`.
- `BASE` = `$PDCA_WORKTREE/.pdca-scratch/BASE-v1.md`, which is
  `git show origin/pdca-integration/main-r746277a58d04:docs/design/specs/review-file/v1.md`.

### Final tree: the four checkers and (P)

```
$ python3 -I results/issue_199/check-decision-table.py V1
61 rows, 3360 cells: 0 uncovered, 0 with more than one outcome
EXIT 0

$ python3 -I results/issue_199/check-table-ownership.py --diff BASE V1 --own Status=applied --own Match=repaired
diff: 3360 cells, 1120 owned (1120 changed), 0 problems
EXIT 0

$ python3 -I results/issue_203/check-pinned-cells.py --pins-from results/issue_204/brief.md V1
ok   `pin: Status=applied; Match=none; Offer=other; Decision=create; Same=yes; Edited=no => no-op`  (2 cells, 0 wrong)
ok   `pin: Status=applied; Match=search; Offer=other; Decision=confirm; Same=yes; Edited=no => no-op`  (2 cells, 0 wrong)
ok   `pin: Status=applied; Match=search,chosen,rebound; Offer=other; Decision=match; Same=yes; Edited=no => no-op`  (6 cells, 0 wrong)
ok   `pin: Status=applied; Match=search,chosen,rebound; Offer=orphan; Decision=match; Same=yes; Edited=no => no-op`  (6 cells, 0 wrong)
ok   `pin: Status=applied; Match=none,search,chosen,rebound; Decision=keep,omitted; Edited=no => no-op`  (64 cells, 0 wrong)
ok   `pin: Status=applied; Match=search; Orphaned=no; Offer=other; Decision=create; Same=no; Edited=no => exit 5`  (1 cells, 0 wrong)
ok   `pin: Status=applied; Match=search,chosen,rebound; Offer=other; Decision=reject; Edited=no => exit 5`  (12 cells, 0 wrong)
ok   `pin: Status=applied; Match=search,chosen,rebound; Orphaned=no; Offer=other; Decision=confirm,match; Same=no; Edited=no => exit 5`  (6 cells, 0 wrong)
ok   `pin: Status=applied; Match=search,chosen,rebound; Orphaned=yes; Offer=orphan; Decision=match; Same=no; Edited=no => record`  (3 cells, 0 wrong)
ok   `pin: Status=applied; Match=search,chosen,rebound; Orphaned=yes; Offer=orphan; Decision=reject; Edited=no => record`  (6 cells, 0 wrong)
ok   `pin: Status=approved; Match=repaired; Orphaned=no; Decision=keep,omitted; Edited=no => record`  (8 cells, 0 wrong)
ok   `pin: Status=approved; Match=repaired; Orphaned=yes; Offer=orphan; Decision=keep,omitted; Edited=no => no-op`  (4 cells, 0 wrong)
ok   `pin: Status=approved; Match=repaired; Orphaned=yes; Offer=other; Decision=keep,omitted; Edited=no => exit 5`  (4 cells, 0 wrong)
ok   `pin: Status=approved; Match=repaired; Orphaned=no; Decision=match; Same=yes; Edited=no => record`  (2 cells, 0 wrong)
ok   `pin: Status=approved; Match=chosen; Orphaned=no; Offer=other; Decision=match; Edited=no => record`  (2 cells, 0 wrong)
ok   `pin: Status=approved; Match=rebound; Orphaned=no; Decision=match; Same=yes; Edited=no => record`  (2 cells, 0 wrong)
ok   `pin: Status=approved; Match=chosen,rebound; Orphaned=yes; Offer=other; Decision=match => exit 5`  (8 cells, 0 wrong)
ok   `pin: Status=approved; Match=repaired; Orphaned=yes; Offer=other; Decision=match => exit 5`  (4 cells, 0 wrong)
ok   `pin: Status=pending,skipped,rejected,unverified,applied; Match=repaired => unreachable`  (560 cells, 0 wrong)
19 pins, 0 failing
EXIT 0

$ python3 -I results/issue_198/check-0005-anchors.py V1 $PDCA_WORKTREE/docs/design/proposals/draft/0005-beancount-ledger.md
13 fragments, 0 unresolved
EXIT 0

$ grep -c "#199\|i199\|#204\|i204" docs/design/specs/review-file/v1.md     # in $PDCA_WORKTREE
0
```

`grep -c` returns status 1 when nothing matches. The criterion is that it prints `0`.

### Red: BASE (the patch reverted)

```
$ python3 -I results/issue_199/check-decision-table.py BASE
51 rows, 3360 cells: 0 uncovered, 0 with more than one outcome
EXIT 0                       # (T) is green-only, as the brief says

$ python3 -I results/issue_199/check-table-ownership.py --diff BASE BASE --own Status=applied --own Match=repaired
diff: 3360 cells, 1120 owned (0 changed), 1120 problems
  owned cell still interim (line 790): Status=pending, Match=repaired, Orphaned=yes, Offer=orphan, Decision=keep, Same=yes, Edited=yes
  … (more of the same form) … and 1095 more
EXIT 1

$ python3 -I results/issue_203/check-pinned-cells.py --pins-from results/issue_204/brief.md BASE
FAIL `pin: Status=applied; Match=none; Offer=other; Decision=create; Same=yes; Edited=no => no-op`  (2 cells, 1 wrong)
FAIL `pin: Status=applied; Match=search; Offer=other; Decision=confirm; Same=yes; Edited=no => no-op`  (2 cells, 1 wrong)
FAIL `pin: Status=applied; Match=search,chosen,rebound; Offer=other; Decision=match; Same=yes; Edited=no => no-op`  (6 cells, 3 wrong)
FAIL `pin: Status=applied; Match=search,chosen,rebound; Offer=orphan; Decision=match; Same=yes; Edited=no => no-op`  (6 cells, 3 wrong)
FAIL `pin: Status=applied; Match=search,chosen,rebound; Orphaned=yes; Offer=orphan; Decision=match; Same=no; Edited=no => record`  (3 cells, 3 wrong)
FAIL `pin: Status=applied; Match=search,chosen,rebound; Orphaned=yes; Offer=orphan; Decision=reject; Edited=no => record`  (6 cells, 6 wrong)
FAIL `pin: Status=approved; Match=repaired; Orphaned=no; Decision=keep,omitted; Edited=no => record`  (8 cells, 8 wrong)
FAIL `pin: Status=approved; Match=repaired; Orphaned=yes; Offer=other; Decision=keep,omitted; Edited=no => exit 5`  (4 cells, 4 wrong)
FAIL `pin: Status=approved; Match=repaired; Orphaned=no; Decision=match; Same=yes; Edited=no => record`  (2 cells, 2 wrong)
19 pins, 9 failing
EXIT 1
```

The decision 2 `orphan` pin passes on BASE only because BASE's interim row (BASE :791)
starts "no-op — interim", and the pin checks the kind prefix. (R) flags that row as interim.

### The v3 table, and the v4 table

```
$ python3 -I results/issue_203/check-pinned-cells.py --pins-from results/issue_204/brief.md V3
FAIL `pin: Status=approved; Match=repaired; Orphaned=yes; Offer=orphan; Decision=keep,omitted; Edited=no => no-op`  (4 cells, 4 wrong)
        … -> line 803: "exit 5: the claim on the repair's entry is orphaned, and no withdrawal drops an orphaned c"
19 pins, 1 failing
EXIT 1
$ python3 -I results/issue_199/check-table-ownership.py --diff BASE V3 --own Status=applied --own Match=repaired
diff: 3360 cells, 1120 owned (1120 changed), 0 problems
EXIT 0

$ python3 -I results/issue_203/check-pinned-cells.py --pins-from results/issue_204/brief.md V4
19 pins, 0 failing
$ python3 -I results/issue_199/check-table-ownership.py --diff BASE V4 --own Status=applied --own Match=repaired
diff: 3360 cells, 1120 owned (1120 changed), 0 problems
EXIT 0
```

The v4 table is already green on every checker. This iteration's two fixes are outside the
table: one is a file-level rule (G2), the other a `review-file` comment rule and cases. So
no checker distinguishes v4 from v5 (§9).

## 8. Gates and commit hooks

- **`./engine/nox.sh docs`** (the harness's gate runner, `pdca.toml` `[gates] runner`) exits 0:
  - `lint_docs: OK (7 ADR(s) checked)`;
  - the docs-check unittest: 6 tests OK;
  - `docs_links: 178 relative links in 44 Markdown files, 0 broken`;
  - `adr_index: 7 ADRs, 0 problems`.
- **`./engine/nox.sh gate`** (`nox -s gate` in `$PDCA_WORKTREE`) exits 0 on the final text.
  Every session passes: gate, fmt, lint, types, test-3.14 (2141 passed, 1 skipped,
  15 deselected), licences-3.14, typos and docs.
- **Commit hooks** (`.pre-commit-config.yaml`):
  - `forbid-machine-local-files`: its regex matches no changed path (the only one is
    `docs/design/specs/review-file/v1.md`).
  - **gitleaks at the hook's exact pin** (`83d9cd68…`, v8.30.1): the binary that pre-commit
    built for that rev is cached at `~/.cache/pre-commit/repohamnhskc`. I ran it both ways
    the hooks do, without staging:
    - `gitleaks stdin --no-banner --redact --ignore-gitleaks-allow < v1.md`, as the
      staged-blobs hook does: "no leaks found";
    - the same over `git diff`: "no leaks found".
- **Markdown:** line length is not linted. Every inline code span I added stays on one line.
  The one quoted 0005 phrase I re-wrapped, "resolve to exactly one entry" in question 31,
  is kept on one line.

## 9. Self-refutation (forced)

- **(a) Genuine red? Yes for the binding criterion. No mechanical red for the two
  carry-forward fixes, and that is stated, not faked.**
  - With the patch reverted, the tree is BASE: (R) exits 1 with 1120 owned cells interim,
    and (K) exits 1 with 9 failing pins (§7). With the patch, both exit 0.
  - On the v3 table, (K) still exits 1 on the decision 2 `orphan` pin.
  - The C5 and T5 fixes:
    - Reverting just them (the v4 text) leaves every checker green (§7), because neither
      lives in a table cell.
    - The brief's *Falsifiability* puts decision 1's decoding and comment "left to
      judgement, because no axis carries them". The brief forbids editing a pin or a script,
      so I added none.
    - Their evidence is the case text (C205, C204, C32) and the v4/v5 walk-through in §2.1,
      which names the cell or rule each step meets and can be checked by reading.
- **(b) Production path? Yes.** The "production" artifact of a docs-only change is `v1.md`.
  The checkers parse the real patched file in `$PDCA_WORKTREE`, and the pins come from
  `brief.md` verbatim. There is no runtime path, so C4-verify is UNVERIFIABLE, as the brief
  says.
- **(c) Fixture includes the fault? Yes.**
  - The red baseline is the real BASE file from the folded branch, every interim
    `applied`/`repaired` row included.
  - The v3 red run uses the real v3 file with the rejected row (v3 :803).
  - C205's fixture is the exact failing sequence the reviewer gave, and the adversary's
    omission sequence. Both start from F10 with its identical copy, the fault's
    precondition, and nothing is curated out.

## 10. Rubric self-review (docs-only change)

- **Money:** no arithmetic is added, and every fixture amount is a decimal string. No float
  appears.
- **Ledger writes:**
  - C205's refusals record nothing ("Exit 5 always means that nothing from the file is
    recorded").
  - C204's withdrawal writes nothing to the ledger; it is the §10.3 withdrawal of a
    provisional approval.
- **Idempotency:** a held review saved unchanged twice keeps the row as it is both times.
  Once the row has moved on, every save of that review is refused the same way, so a stale
  held review can no longer flip the row between R and Q.
- **Double-booking and claims:** G2's relaxation can no longer take a claim. It only keeps
  one the row already holds, so a held review cannot retake a claim another file released
  (C205's `x` variant).
- **Abstention erosion:** the fix narrows decision 1. A `?` on a held row means "keep", never
  "choose", so nothing the user did not mark becomes a new decision.
- **Failure granularity, a trade-off I flag:**
  - C205's refusal is file-wide. One stale held row refuses the file, as every stage 2
    refusal in #203's design does (C121, C133, C200).
  - A per-row no-op is impossible within the brief:
    - the table cells are #203's and frozen ((R));
    - no decoded decision can express a no-op (the Plan-session record);
    - precedence step 4 allows a file-level rule only "exit 5" or G1's group extension.
  - The user's way out within the same file is an explicit mark:
    - `m` on R again, the same choice seen again (v5 :815);
    - or `x` on a `rejected` row, a no-op (v5 :832).
  - Otherwise the user takes a new review, which shows the row as it is.
- **Boundary:** 0005, 0004 and the checker scripts are untouched, and 0005 is cited by anchor
  only ((8) passes).
- **Documents, privacy, licence:** not applicable. All the new data is E6's and E3's existing
  synthetic fixtures.

## 11. Alternatives ruled out (with costs)

- **Fixing C5 in the table** (making an `approved`/`chosen` `match` with Same `no` a no-op or
  exit 5).
  - Those cells are #203's (v5 :815). (R) would report 24 frozen cells changed: 4 statuses
    (`pending`, `approved`, `skipped`, `rejected`) × 3 Match values (`none`, `search`,
    `chosen`) × 2 Edited values, with Same `no`.
  - It would also change the meaning of an explicit `m` on another candidate, which must
    keep recording (C119, C126).
- **Decoding the held `?` from live state** (stage 1 reading the row's match). This breaks
  stage 1's definition, "reads the file and the review record … and nothing else"
  (v5 :721-723), and the brief's "Stage 1 takes the held entry … from this record alone".
- **A new live check "L4"** instead of G2. It would say the same thing: an 8-line bullet, as
  the G2 sentence is (v5 :908-915), plus a fourth name in the order of the checks
  (v5 :714). But it sits outside (A)'s closed list, while A9 explicitly covers "G2". So G2
  costs no more and stays inside the authorized amendment.
- **Requiring only Same `yes`** instead of "`approved` with the held entry and
  `match_source`". Same is `yes` for a `rejected` row that still records Q (a `match` on its
  `matched_entry`), so the adversary's `x`-then-omit revival would pass. The condition must
  name `approved`.
- **Naming `s` in the held comment** as a further way out. That is a product decision (the
  adversary's own words), so I did not make it.

## 12. For the human at sign-off

- **Confirm the G2 narrowing (§2.1).** A held match now keeps and never chooses. With question
  31 (A9's `decide`-only departure from 0005 §8.2, which the brief already flags for
  confirmation), this is the whole of decision 1's G2 rule (v5 :908-923, :1955-1970).
- **It also settles two `deferred-findings.json` items** (§2.3): the omission revival, by
  refusal, and the `x` "withdraws" wording. If you would rather have kept the revival, the
  C5 `[impl]` finding is the same root, so the two can't be separated.
- **The refusal is whole-file** (§10, *Failure granularity*). This is the only override
  precedence step 4 allows, and it matches #203's handling of stale reviews.
- **Unchanged from v4, still open:**
  - question 12's pre-existing exception for an `approved` create or confirm that §12 does
    not pre-mark;
  - `repaired` assumes apply leaves a queued row `approved`, for #129 to settle;
  - the other deferred findings.
- **No `NEEDS-HUMAN external dependency`.** python3, nox, typos and gitleaks (the pinned
  build) were all present, and every criterion could be exercised.
