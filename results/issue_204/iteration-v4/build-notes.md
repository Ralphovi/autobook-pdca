# build-notes — #204, re-plan v4 (Do)

Withheld from the reviewer; for the human at sign-off.

## 0. Result at a glance

- **Artifacts:**
  - `patch.diff`: one file, `docs/design/specs/review-file/v1.md`, +390/−99, 787 diff
    lines.
  - **No target test.** The brief says "Test file: none in the target (docs only; C4-verify
    UNVERIFIABLE)". Its binding is the four harness checkers (§7).
- **Base:** the worktree HEAD `c1788b82e19ea6bd4b3f45387b93b6eb03cf1a4b` is
  `origin/pdca-integration/main-r746277a58d04`, the folded tree carrying #203
  (`results/issue_204/stack-base-tip`). `patch.diff` passes `git apply --check` against it.
- **Checkers and gates:**
  - (T) exit 0, 61 rows, 3360 cells.
  - (R) exit 0, 1120 owned, 1120 changed, 0 problems.
  - (K) exit 0, 19 pins, 0 failing.
  - (8) exit 0.
  - (P) grep prints `0`.
  - `nox -s docs` and `nox -s gate` pass, typos included. gitleaks finds no leaks.
- **Red → green:**
  - On BASE (R) exits 1 with 1120 problems, and (K) exits 1 with 9 failing pins.
  - On the v3 table (K) exits 1, on only the decision 2 `orphan` pin.
  - On this patch all of them exit 0 (§7).
- **Line numbers:**
  - `BASE :n` is `v1.md` at c1788b8.
  - `v4 :n` is the patched `v1.md` in `$PDCA_WORKTREE`.
  - `v3 :n` is the v3-patched tree.

## 1. Base and precondition (checked before any edit)

- **`$PDCA_VERIFY_BASE` is unset in the Do leaf.** The harness exports it only to the
  verifier gate (`src/pdca_harness/gates.py:562-570`), as `origin/<stack-base>`. I resolved
  it the same way: `results/issue_204/stack-base` reads
  `pdca-integration/main-r746277a58d04`, so BASE = `origin/pdca-integration/main-r746277a58d04`.
  `git rev-parse HEAD` and `git rev-parse origin/pdca-integration/main-r746277a58d04` both
  give `c1788b82e19ea6bd4b3f45387b93b6eb03cf1a4b`, which also matches `stack-base-tip`.
  0005 on this base equals 0005 on `main`.
- **The precondition passed**, so #203 is folded in and the build went ahead:

  ```
  $ python3 -I results/issue_199/check-table-ownership.py --interim BASE --own Status=unverified,applied --own Match=repaired
  interim: 3360 cells, 1568 deferred to later children, 0 problems
  EXIT 0
  ```

- **BASE file used by every checker:**
  - The file is `git show origin/pdca-integration/main-r746277a58d04:docs/design/specs/review-file/v1.md`
    (1732 lines).
  - It is kept as `$PDCA_WORKTREE/.pdca-scratch/BASE-v1.md`, an untracked scratch directory
    inside the worktree that is not in the patch. That directory also holds the v3-applied
    copy and checker outputs.
  - I did not delete it: cleanup is the harness's job. The gate (typos included) passed
    with it present.
- **A stray untracked file.** A shell command of mine also left
  `$PDCA_WORKTREE/results.tmp.diff` in the worktree root, a copy of the `git diff` output.
  It is not in `patch.diff`.
  - The harness's gate read resets the lane with `git reset --hard` plus `git clean -ffdxq`
    (`src/pdca_harness/worktree.py:260`).
  - The reviewer copy is `git archive HEAD` plus `patch.diff` (`leaves.py:2864-2884`).
  - So neither that file nor `.pdca-scratch/` reaches a gate read, the reviewer or a commit.

## 2. How the patch was built

- I applied `results/issue_204/iteration-v3/patch.diff` with `git apply`.
- I then changed exactly what *Changes from v3* lists (§3), plus the edits that follow
  from them (§5).
- Everything else in v3 is kept, including:
  - the K3 `applied` rows;
  - point 7 and the repair cases C150–C169;
  - pre-marking (C24–C31, C33);
  - the pause (C164–C167);
  - Open question 29.

## 3. *Changes from v3* → where each one is

1. **Decision 1, the held match.**
   - **R3:**
     - the `held_match` member row is widened with the held form (v4 :550);
     - a new paragraph, "A held match and a shown orphan", gives the exact form
       `{"line": null, "match_source": …, "entry": …, "count": …}` with a JSON example
       (v4 :597-631). It says no rule keyed on the `held_match` line applies, and that
       stage 1 takes the entry and count from the record alone.
   - **Stage 1** (A9):
     - the `keep`, `omitted`, `create` and `match` rows (v4 :727-731);
     - the paragraph "A held match" after K1 (v4 :740-748): `?` with no `m`, and omission,
       decode to `match` on the held entry; `u` on any line aborts; `a` on the row line is
       a `create`.
   - **Stage 2 intro:** "`omitted` unless its match is held" (v4 :753).
   - **G2** (A9): at most `count` entries, at `decide` only. It states the divergence from
     §8.2/§18.1, that apply still queues, and points to question 31 (v4 :906-915).
   - **The R4 rule** "A match held, not marked" (v4 :956-977):
     - `held_match` held, `?`, no `m` and no `u`, and the `#` comment above the row line,
       above any R1 comment;
     - the unchanged save and the omission meet the same-choice cells;
     - the reroute of a held row orphaned after the review is stated as intended.
   - **The pause comment** goes above the held comment too (v4 :985-988).
   - **R5:** `-` on every line of a held row (v4 :1051-1052).
   - **E6:** fixture F10 with its file (v4 :1495-1509).
   - **Cases:**
     - **C32 rewritten** (v4 :1554): what is written and recorded; as written, omitted, `x`
       and `u`;
     - **C200** (v4 :1687): a further copy, and the held row orphaned after the review;
     - **C201** (v4 :1688): `repaired` plus a copy of Q′;
     - **C204** (v4 :1691): the held-specific `u` abort under an offer that allows `u`.
   - **The v3 sentences on an R2 withdrawal are rewritten:**
     - v3 :870-873 is now v4 :942-946: "holds the match instead (below)", and the orphan
       case is separate;
     - v3 :1605-1612 is now Q12 (v4 :1748-1752): "R2 never makes a file saved unchanged
       withdraw a recorded match".
   - A grep of every "withdraw" in v4 finds no sentence left that says an unchanged save
     withdraws under R2.
2. **Decision 2.** v3 :803 is split by Offer:
   - `orphan` → no-op with a report (v4 :853);
   - `other` → exit 5 (v4 :854).

   C159 and C160 are rewritten (v4 :1676-1677). F9 saved as written is accepted, the orphan
   is kept, and with `m` on R under `d3f1a8` the rest of the file is processed. Q30 is
   updated to match (v4 :1913-1938).
3. **Decision 3.**
   - The member `orphaned_claim` is added (A1) in:
     - the JSON example (v4 :505);
     - the member table (v4 :551);
     - the held/shown-orphan paragraph;
     - the "MUST write … None of … changes afterwards" lists (v4 :633-636).
   - L3 is added (A10; v4 :881-892), and R4's order of the checks names it (v4 :714).
   - The owned `record` cells cite L3:
     - the repair (v4 :845);
     - the applied `reject` (v4 :846);
     - the re-rebind (v4 :861);
     - the `repaired` `reject` (v4 :862).
   - Cases C202 (on `applied`) and C203 (on `approved`/`repaired`) are added.
   - F8 and F9 now say which orphaned claim each review record names (v4 :1488-1493).
   - The Q30 sentence is rewritten: "A review of an earlier orphan that is still current
     cannot rebind, or reject, such a row … L3 refuses the file … (C202, C203)".
4. **Decision 4.** A8 is listed below (§4) as authorized.
5. **Decision 5.**
   - The BASE :775 clause "and an `applied` row is never booked again" is untouched: the
     `unverified` row's outcome text (v4 :835) is byte-identical to BASE :775.
   - Only its Status cell loses `applied` and its Cases cell loses `C14`. Those `applied`
     cells are owned and are now decided by v4 :839.
   - v3's explanation (v3 :1832-1838) is removed. Nothing else needed it.
6. **C5.**
   - The withdrawal row (v4 :852) restores the former claim "in the state the loaded ledger
     gives it under the writer lock: live where that entry resolves and passes again,
     orphaned otherwise (G2 counts both)".
   - C158 is extended (v4 :1675): Q is added back while Q′ stays eligible, then the repair's
     `m` is cleared, which leaves the claim on Q live. The missing-Q variants (orphaned) are
     kept.
   - Q30 says the state comes from the loaded ledger (the decide table; C158).
   - **There is no sentence on the pause clearing.** I had first added a clause to Q30 on
     the pause and #129 and removed it again. The existing pointer (v4 :794-797, the
     "One decision per row; the writer part, #129" sentence) is the only one.
7. **T5.** C34 is rewritten (v4 :1556) on E3's second file (`6d7e8f`, offer `no_create`, so
   `m` and `u` are legal on both lines, R6/R5):
   - G: the pre-marked `m` is cleared and `u` added, then G is saved as written;
   - H: as written, then the `m` is cleared, and the earlier coverage is kept;
   - J: an unmarked review, where clearing the `u` ends the coverage.

## 4. Amendments (A), each with its lines on BASE

- **A1 widened:**
  - the R3 JSON example `"held_match": null,` (BASE :498): `"orphaned_claim": null,` is
    added (v4 :505);
  - the member table `held_match` row (BASE :543 → v4 :550): it now covers `search`,
    `chosen` and `rebound`, plus the held form;
  - the new `orphaned_claim` row (after BASE :543 → v4 :551);
  - the new paragraph and second JSON example (inserted before BASE :588 → v4 :597-631);
  - "MUST write `offer`, `held_match`, … None of … changes afterwards" (BASE :588-590 → v4
    :633-636), which now names `orphaned_claim` in both lists.
  - **Two edits follow from A1 and were kept from v3:**
    - R1's create paragraph (BASE :359-360 → v4 :364-366) now reads "names in `held_match`
      with `search`". `held_match` can now name a pre-marked `m` line, and only the `search`
      line is the line of a create's `u`.
    - G3 (BASE :836 → v4 :927) reads "`held_match` is not `search`" instead of "is `null`",
      and adds C168 (BASE :839). Without this, a pre-marked row whose match became `search`
      again (C168) would escape G3: its `held_match` is `chosen`, not `null`. G3's meaning
      ("a match the review did not show as proposed") is unchanged.
- **A2's pre-mark part:**
  - *Conventions*' `fx_confirmation` item (BASE :133-137 → v4 :132-138) and the
    `no_chosen_match` item (BASE :141-142 → v4 :141-142). The second mirrors the same rule
    where *Conventions* defines that offer.
  - R1's "The kind describes the entry" (BASE :229-231 → v4 :229-231).
  - The *Fields* status-column note (BASE :242 → v4 :242).
  - R1's `m` offering and its abort list (BASE :325-336 → v4 :325-341).
  - R3's `fx_offered` paragraph (BASE :570-571 → v4 :578-580).
  - E6's reading of §7's "no line is pre-marked" as `a` (BASE :1272 → v4 :1428).
  - Q12's reading of the same (BASE :1500-1506 → v4 :1732-1762).
- **A3:** R5 *Keeping and replacing it* (BASE :905 → v4 :1049-1052):
  - under a pre-marked row: no `u`, and `-` on every other line;
  - under a held row: `-` on every line.

  The R4 rule says the same from `review-file`'s side (v4 :949, :961-962).
- **A7:** the *Scope* table row "Pre-marking" (BASE :53 → v4 :52) becomes "Pre-marking with
  `a` (the `m` written again on a recorded match is R4's)".
- **A8 (decision 4), authorized:**
  - C138's fixture (BASE :1448 → v4 :1655): the later review pre-marks R's `m`, and the user
    clears it before `a`, or before `s`. The outcome is unchanged: exit 5 each time. Q25
    (BASE :1596-1601), which cites C138, still holds: `a` on a pre-marked `rebound` row
    decodes `create` (stage 1) and meets the `rebound` exit 5 row (BASE :759).
  - R5's rule that a `-` under a review whose `held_match` is `chosen`/`rebound`, pre-marked
    or held, ends no coverage, even with the `m` cleared. It replaces BASE :917-920 (from
    "…marked `u` in this file.") → v4 :1065-1076.
- **A9:**
  - the stage 1 decoding table (BASE :679-683 → v4 :727-731);
  - the held paragraph after K1 (after BASE :690 → v4 :740-748);
  - the stage 2 intro (BASE :695 → v4 :753);
  - G2 (BASE :824 → v4 :906-915);
  - the new Open question 31 (after BASE :1649 → v4 :1939-1952). It cites §8.2 and §18.1
    by anchor only and is phrased as a follow-up against 0005.
- **A10:**
  - L3, after L2 (BASE :807-810 → v4 :881-892);
  - R4's order of the checks (BASE :666 → v4 :714), "L1, L2 and L3".
- **C14:** rewritten from the interim case (BASE :1340 → v4 :1536).
  - Each step meets a decided `applied` row:
    - the retries → v4 :839-840, no-op;
    - the typed-over create, where Same is `no` (v4 :769-771) → v4 :843, exit 5;
    - `x` and `s` → v4 :844, exit 5;
    - `m` on R → v4 :843, exit 5;
    - the first file again after P is edited → v4 :840, a no-op that also covers an
      orphaned claim.
  - The interim seeded-`repaired` part is dropped, because C152-C163 decide the repair
    from real states.

## 5. Other edits outside the owned rows, and why

- **(P):**
  - the *Scope* intro sentence (BASE :41-43 → v4 :41-43);
  - the Outcome-column note (BASE :726-727 → v4 :785-786);
  - the interim question in *Left open* (BASE :1682-1698 → v4 :1985-1990), which now lists
    only `unverified`;
  - the `[i204]` link definition (BASE :1731), deleted once nothing cites it.
- **Owned column text:** the Match column's definition of `repaired` (BASE :701-704 → v4
  :760-763). It now says "an `approved` `rebound` row …", and `human_correction` holds the
  former `matched_entry`, `match_source` and `applied_entry` (point 7).
- **Point 6 (as v3):**
  - the pause note "changes no outcome of `decide` and nothing stage 1 accepts" (BASE
    :736 → v4 :795-796), with the one existing sentence and pointer to #129;
  - the R4 rule "The pause in a review" (v4 :979-989);
  - E6/F3's "paused, in GBP as in EUR" and the pause comment line (BASE :1302 → v4
    :1458-1459, v4 :1467).
- **R4's intro** (BASE :655 → v4 :701-703) adds one sentence: R4 also says what
  `review-file` writes on a re-review and for a paused account. R4 is the rule this child
  owns.
- **Conformance intro** (BASE :1018-1021 → v4 :1174-1177): the case ranges are updated (C24
  to C33, C116 to C169, C200 to C204). The gaps C44–C48 and C170–C199 stay for #205.
  - C34 is filed under R5 and so is outside R4's ranges, as C24–C34 were in BASE's numbering.
  - C200–C204 use the range the brief reserves for #204. C205–C209 are unused.
- **Open question 26 (BASE :1607-1610, :1618-1620 → v4 :1863-1878): an accuracy edit
  forced by A1/A10.**
  - BASE says "The review record holds the offer `orphan`, not which claim the review
    showed orphaned". After A1 the record does hold it (`orphaned_claim`). Leaving the
    sentence would put a false statement next to R3's new member.
  - The edit changes two sentences:
    - "The offer `orphan` does not say which claim the review showed orphaned, and R4
      reads the record's `orphaned_claim` (R3) only in L3, for an `applied` or `repaired`
      row (question 30)";
    - "… would need R4 to read `orphaned_claim` for it too, as L3 does".
  - The question stays open: L3 does not reach the `pending`/`approved` `rebound` cell
    (BASE :762), as the brief requires. The edit replaces 7 BASE lines with 9. The
    alternative, leaving
    Q26 as it was, costs nothing in the diff but leaves the specification contradicting
    itself.
- **E6 fixtures** F7, F8, F9 (as v3; F9 now defined in the example rather than inside C160)
  and F10 (new) (v4 :1473-1509).

**R2 and R6 are untouched.** No hunk falls in BASE :398-477 or :953-998. All of BASE's
outcome cells outside (R) are unchanged, which (R) checks mechanically.

## 6. The 11-item checklist → case IDs

Each entry gives the case and the exit that case states.

1. **Held row saved unchanged:** **C32** (v4 :1554), "Saved as written … accepted …
   `c9e2d5` stays `approved` with its chosen match on Q and its claim … `apply` queues it
   while the copy exists ([§18.1])". Exit 0.
2. **Held row omitted:** **C32**, "and without the row: accepted each time" with the same
   outcome. Exit 0.
3. **Held row with `x`:** **C32**, "With `x`: accepted, `rejected`, no approval, Q
   released". Exit 0.
4. **Held row with `u` on Q's line:** **C32**, "With `u`: exit 5, at stage 1". Exit 5.
   - Under C32's offer `full`, R5 would also refuse that `u`. The rule specific to a held
     row is therefore bound by **C204** (v4 :1691). There the offer `no_create` allows `u`
     on the line, and the file still exits 5 at stage 1.
5. **Held row orphaned after the review, saved unchanged or omitted:** **C200** (v4 :1687).
   "Then exit 5 twice: the claim was orphaned after F10 was written …". The first variant,
   a further copy, is the G2 exit 5. Exit 5.
6. **`repaired` plus a copy of Q′, saved unchanged:** **C201** (v4 :1688). "accepted, the
   repair kept: `c9e2d5` stays `approved`, Match `repaired`, with its claim on Q′ … no
   claim on Q is restored". Exit 0.
7. **L3 on `applied`:** **C202** (v4 :1689).
   - F8 (stale) with `m` on R, and with `x`: "exit 5 twice (L3)".
   - The fresh review (C169's, written after the edit) with `m` on R: "the repair".
   - The fresh review with `x`: "`rejected`".

   The brief's checklist says "F9 (fresh)". On an `applied` row the fresh review is C169's:
   F9 is defined for the `approved`/`repaired` state.
8. **L3 on `approved`/`repaired`:** **C203** (v4 :1690). F8 `m` on R and `x` give "exit 5
   twice (L3)". F9 `m` on R gives the re-rebind, and F9 `x` gives `rejected`.
9. **C158** (v4 :1675). With Q restored while Q′ is eligible and the repair's `m` cleared,
   the case states "accepted … `applied` again … live in the last". In the missing-Q
   variants the claim is "orphaned again". Exit 0.
10. **C34** (v4 :1556). "H with its `m` cleared … the earlier judgement kept". For J, "the
    judgement ended". Exit 0.
11. **C160** (v4 :1677). "F9 saved as written: accepted, `c9e2d5` unchanged … F9 shows the
    orphan, which a row left at `?` keeps", and with `m` on R under `d3f1a8` "the rest of
    the file is processed". Exit 0.

## 7. Checker outputs (verbatim)

Every checker is run from the harness root.
- `V1` = `$PDCA_WORKTREE/docs/design/specs/review-file/v1.md`.
- `BASE` = `$PDCA_WORKTREE/.pdca-scratch/BASE-v1.md`, which is
  `origin/pdca-integration/main-r746277a58d04:docs/design/specs/review-file/v1.md`.

### Final tree: the four outputs and (P)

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
  … (24 more lines of the same form)
  … and 1095 more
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

- **Line count.** The brief reports "1,099 lines" for the (R) red run. This checker prints
  25 problem lines plus "… and 1095 more", which is 1120 problems in total. The count
  differs only in how the output is shortened.
- **Why the decision 2 `orphan` pin passes on BASE.** BASE's interim `repaired` keep row
  (BASE :791) starts "no-op — interim", and the pin checks only the kind prefix. (R) is
  what flags that row as interim.

### The v3 table

```
$ python3 -I results/issue_203/check-pinned-cells.py --pins-from results/issue_204/brief.md V3
FAIL `pin: Status=approved; Match=repaired; Orphaned=yes; Offer=orphan; Decision=keep,omitted; Edited=no => no-op`  (4 cells, 4 wrong)
        … -> line 803: "exit 5: the claim on the repair's entry is orphaned, and no withdrawal drops an orphaned c"
19 pins, 1 failing
EXIT 1
$ python3 -I results/issue_199/check-table-ownership.py --diff BASE V3 --own Status=applied --own Match=repaired
diff: 3360 cells, 1120 owned (1120 changed), 0 problems
EXIT 0
```

This matches the brief's dry run: only the decision 2 pin under the offer `orphan` fails on
v3. v4 splits that row (§3, item 2), and the pin turns green.

## 8. Gates and commit hooks

- **`nox -s docs`** through `./engine/nox.sh docs` exits 0:
  - `lint_docs: OK (7 ADR(s) checked)`;
  - the docs-check unittest: 6 tests OK;
  - `docs_links: 178 relative links in 44 Markdown files, 0 broken`;
  - `adr_index: 7 ADRs, 0 problems`.
- **`nox -s gate`** through `./engine/nox.sh gate` (`$PDCA_WORKTREE`) exits 0. Every
  session passes:
  - gate, fmt, lint, types;
  - test-3.14: 2141 passed, 1 skipped (`gnucash` not importable, as expected), 15
    deselected;
  - licences-3.14;
  - typos;
  - docs.
- **Commit hooks** (`.pre-commit-config.yaml`):
  - `forbid-machine-local-files` does not match `v1.md`.
  - gitleaks finds no leaks, run both ways the hooks run it, without staging:
    - `gitleaks stdin --no-banner --redact --ignore-gitleaks-allow < v1.md`, as the
      staged-blob hook does;
    - the same over `git diff`.
  - **The local gitleaks is 8.21.2, while the hook pins v8.30.1.** The new content adds
    only synthetic 64-hex identities under the keys `entry` and `orphaned_claim`, and
    synthetic ULIDs. They are of the same form as BASE's own example values.
- **Line length** is not linted for Markdown. Every new inline code span stays on one line:
  a scan for lines with an odd number of backticks found none.

## 9. Self-refutation (forced)

- **(a) Genuine red? Yes.**
  - With the patch reverted, the tree is BASE. There (R) exits 1 with 1120 owned cells
    still interim, and (K) exits 1 with 9 failing pins (§7).
  - On the v3 table, (K) still exits 1 on the decision 2 `orphan` pin, the cell this re-plan
    changes.
  - With the patch, both exit 0.
  - (T), (8) and (P) are green-only by the brief's own *Falsifiability*.
- **(b) Production path? Yes.**
  - The "production" artifact of a docs-only change is `v1.md` itself. The checkers parse
    the real patched file in `$PDCA_WORKTREE`, not a copy or excerpt.
  - The pins come from `brief.md` verbatim (`--pins-from`). I edited no pin and no script.
  - There is no runtime code path. C4-verify is UNVERIFIABLE, as the brief says.
- **(c) Fixture includes the fault? Yes.**
  - The red baseline is the real BASE file, every interim `applied`/`repaired` row
    included, taken from the folded branch by `git show`. Nothing was curated out.
  - The v3 red run uses the real v3-patched file, which contains the rejected row (v3 :803).
  - **One limit:** decision 1's decoding and comment, L3, the C5 restore and the C34 fixture
    have no axis. No checker can turn them red, so the brief leaves them to judgement. They
    are bound by the 11-item checklist in §6, against case text a reviewer can tick. The
    table cells they rely on are pinned, and all 19 pins pass.

## 10. Rubric self-review (docs-only change)

- **Money:** no arithmetic is added. Every fixture amount is a decimal string such as
  `-75,00 EUR`, and no float appears.
- **Ledger writes:**
  - Every new `record` outcome says nothing is written to the ledger, or that it stays
    byte-identical: the repair, `reject`, the withdrawal of a repair, and C153/C154/C161/
    C202/C203.
  - The withdrawal of a repair restores `applied` from `human_correction` and does not book
    the row again.
- **Admission and double-booking:**
  - An `applied` row is never booked again: K3's retries are no-ops, and every other
    decision exits 5 except the repair.
  - A9 relaxes G2 at `decide` only, and only up to the count the review showed.
  - Apply, the read-back, recovery and `resolve` keep 0005's exactly-one rule, so §18.1
    queues the held row at apply. This is stated in G2, in C32 and C201, and in Q31.
- **Idempotency:**
  - A held or pre-marked row saved unchanged decodes to the same choice seen again every
    time.
  - The `applied` retries are no-ops.
  - Decision 2's `orphan` no-op changes nothing.
- **Abstention erosion (the main design trade-off; human-confirmed):**
  - On a held row, `?` and omission now mean "keep the match", not withdraw it. That is
    decision 1, which the Plan session confirmed.
  - The `#` comment tells the user how to withdraw: `x`, or remove the copy and review
    again.
- **Failure granularity:** the following refuse the whole file (exit 5), as every stage 2
  failure in #203 does:
  - L3;
  - the decision 2 `other` cell;
  - the held row orphaned after the review.

  Each is the brief's settled decision, and each refuses only where the row's live state
  changed after the review.
- **Boundary:**
  - 0005, 0004 and the checker scripts are untouched.
  - 0005 is cited by section anchor only ((8) passes).
  - The 0005 divergence is raised as Open question 31, not edited.
- **Out-of-scope rows:**
  - #203's cells are unchanged ((R)).
  - The `unverified` clause is untouched (decision 5).
  - #203's `:762` stale-rebound cell is untouched. L3 does not reach it (Q26 stays open).
- **Documents, privacy, licence:** not applicable. All data is visibly synthetic:
  - `ZETA MARKT`;
  - the sequential ULIDs `01K0E5F6G7H8J9KMNPQRSTVWXY`, `AB-01K09C9E2D5M7N8P9QRSTVWXYZ` and
    `AB-01K09B8D1C4M7N8P9QRSTVWXYZ`;
  - invented 64-hex identities, each beginning with its line's 12 hex digits, as BASE's
    R3 example does;
  - dates in 2026.

## 11. Alternatives ruled out

- **A table axis or value for "held", or for "the orphan shown is current".**
  - The brief forbids it: "The table gains no axis and no axis value".
  - The cost is concrete. A two-valued axis doubles the cell space from 3360 to 6720. Every
    one of #203's frozen rows would then need a value in the new column, so (R) could no
    longer compare BASE and the patched table cell by cell, and (T)'s partition would
    change.
  - L3 is a live check instead, as A10 specifies.
- **Marking the held match with `m` on R2's shared line.** R2 aborts `m` on a line that
  stands for two entries (C17). This would need an R2 amendment, which (A) does not permit.
- **Decoding a held row's `?` as `keep` and adding a no-op cell.**
  - The `approved`/`chosen`/not orphaned/`keep` cell is #203's withdrawal (BASE :744), which
    is frozen.
  - No decoded decision can mean a literal no-op. The plan session confirmed decoding to
    `match` instead.
- **Leaving Q26 as it was.** It would contradict R3's new `orphaned_claim` member (§5). The
    fix replaces 7 BASE lines with 9.
- **A sentence on how the pause clears (C5).** I drafted one and removed it, because the
  brief excludes it (plan-review finding 6). The existing pointer to #129 stays.

## 12. For the human at sign-off

- **Open question 31: confirm A9's departure from 0005 §8.2 at `decide`.** This is
  plan-review finding 1, which the brief marks "The human should confirm this at sign-off".
  - `v1.md` states it in G2 (v4 :911-915), C32, C201 and question 31 (v4 :1939-1952).
  - A held row stays `approved` and is queued at apply while the copy exists.
- **A pre-existing exception to the brief's invariant, unchanged and out of scope.**
  - Q12 still says that an `approved` create or confirm whose row §12 does not pre-mark is
    written `?`, which §10.3 reads as a withdrawal (*confirm*).
  - So "a re-review of a decided row saved unchanged never withdraws" does not yet hold for
    `a` decisions on rows §12 does not pre-mark.
  - It was in v3 and in the parent design, and this brief's *Changes from v3* do not touch
    it. Closing it means a pre-marking rule for `a`, which is §12's (*Scope*).
- **`repaired` assumes apply leaves a queued row `approved`.** Q30 says so and marks it
  (*confirm*), and the writer part (#129) settles it. This is unchanged from v3.
- **No `NEEDS-HUMAN external dependency`.** python3, nox, typos and gitleaks were all
  present, and every criterion could be exercised.
