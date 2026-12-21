# Build notes: issue 204 (applied rows, orphan repair, pre-marking on re-review)

One file changed: `docs/design/specs/review-file/v1.md` (+194 / -79). `patch.diff` is taken
against `c1788b8` ("pdca-integrate: issue_203"). Unless marked "patched", `v1.md:NNN` lines
below are on that base.

## Read first: items for sign-off

1. **The `$PDCA_VERIFY_BASE` precondition could not hold as written.** The brief says Do
   stops if the variable is unset. It is unset in every Do shell: the driver exports it only
   to the verifier gate (`autobook-pdca/src/pdca_harness/gates.py:535-570`), and the Do leaf
   gets `PDCA_WORKTREE` alone (`leaves.py:2504-2516`). I did not stop. I used the value the
   driver would have exported, `origin/` + `results/issue_204/stack-base` =
   `origin/pdca-integration/main-r746277a58d04` = `c1788b8` = the worktree HEAD. #203's (I)
   exits 0 on it (`3360 cells, 1568 deferred, 0 problems`). That is neither the HEAD nor the
   `main` fallback the brief forbids, but it is a departure from the letter. **#205's brief
   carries the same precondition** (`results/issue_205/brief.md:20`) and needs fixing.

2. **The invariant is only partly restored.** "A re-review of a decided row, saved unchanged,
   never withdraws" now holds for `chosen`/`rebound` matches. It does not hold for:
   - an `approved` create or confirm whose row 0005 §12 does not pre-mark `a` (for example a
     queued automatic trade match the user confirmed). `review-file` writes `?`, which is
     `keep`, which withdraws.
   - a match no line shows alone (C32). (S2) requires no pre-mark there.
   (S2) limits pre-marking to `m` and says `search` matches are not pre-marked, and A7 leaves
   `a` to §12, so I did not add an `a` rule. It would be about one paragraph plus two cases
   in the *Pre-marking* paragraph, and it contradicts both of those lines. Open question 12
   states the gap with "(*confirm*)".

3. **Two edits outside the exhaustive (A) list, both forced by A1's widening:**
   - **C138** (`v1.md:1448`). It said "a later review of `c9e2d5` (offer `full`, `held_match`
     `null`)" after C135. With point 5 that review pre-marks R and records `rebound`, so the
     premise is impossible. New premise: the pre-marked `m` cleared, then `a` (or `s`). The
     outcome is unchanged. (C) says only C14 changes.
   - **G3** (`v1.md:836`): "`held_match` is `null`" is now "is not `search`". Without it, an
     older review holding a `chosen` `held_match` decodes a bare `a` as a create and clears a
     later `search` confirm that the review never showed. That is the double-booking G3
     exists to stop. C168 is the case.

4. **A `?` or omission on an orphaned repaired row refuses the whole file** (pin, v5
   decision 7). §8.2 `:1483` says leaving such a row at `?` keeps the orphan. It does, but
   the file's other decisions are lost too. Every other orphaned row is accepted at `?`. I
   followed the pin; open question 30 records it.

5. **Pinned "rebind" on an applied `rebound` row vs #203's open question 26.** The pin records
   a new rebind. OQ 26 reads "a different candidate under a rebound row aborts" for *every*
   rebound row. I do not think the pin is wrong (§18.1 `:3355` "except §8.2's orphan
   repair"), and OQ 30 states the exception. The cost: the offer `orphan` does not record
   which orphan a review showed, so a still-current review of an earlier orphan can rebind
   **or reject** a newly orphaned applied row. OQ 30 says so with "(*confirm*)".

6. **`Same = yes` with `Edited = yes` on an applied row is a no-op** (K3 taken literally; no
   pin covers it). A typed-over account on an applied *matched* row is silently ignored.
   Nothing bookable is lost, since a matched entry is never written. The alternative is
   exit 5 (two more table rows).

7. **Observed, not changed (#203's cells, outside (R)).** After the repair's `x` (C154) the
   row is `rejected`. An older current review can still say `a` on it and create
   (`rejected` + `create` row). `apply`'s re-screen is what stops a second booking there.

8. **The `repaired` definition assumes `apply` keeps a queued repair `approved`.** If #129
   sets it to `pending`, the row reads as plain `rebound` and the way back to `applied` is
   gone. Stated in OQ 30.

9. **Numbering.** The brief's "Open question 24/25" are the parent's v6 numbers. #203 already
   used 24 to 28 on this base, so the new ones are **29** (applied rows not pre-marked) and
   **30** (withdrawing a repair).

10. The `unverified` keep/omitted row keeps its old text, which also mentions `applied` rows.
    (R) requires that text unchanged for `unverified` cells; #205 rewrites it.

## Why this shape

- I kept #203's table and replaced only the owned rows. The 14 applied/repaired rows, plus
  the `applied` half of the shared `keep`/`omitted` row, became 23 rows (patched
  `v1.md:789-811`). The table went from 51 to 60 rows and still partitions all 3 360 cells.
- `repaired` rows are separate from the #203 rebound rows. Adding `repaired` to their Match
  lists would also have made `pending`/`skipped`/`rejected` repaired cells reachable, which
  the pin forbids.
- **The `repaired` definition now says `approved`** (patched `v1.md:710`). Without that, a
  repaired row that was rejected still matched the column definition, so "every non-approved
  `repaired` cell is unreachable" was false.
- **Stage 1 `create`** (`v1.md:681`) had to change. It decoded `a` as create only for
  `held_match` `null`, and confirm only for `search`, so `a` with `chosen`/`rebound` decoded
  to nothing.
- The v6 table was input only. I did not paste from it.
- Rejected: putting the pause comment's apply-side sentence in the new paragraph. #203's
  sentence with the #129 pointer already exists (`v1.md:736`); I extended it to cover stage 1.

## (A) Amendments, lines on the base tree

| Id | Base lines | Change |
|---|---|---|
| A1 | `:359-361` | R1: the proposed match is the line `held_match` names **with `search`** |
| A1 | `:543` | R3 member table: `search`, `chosen` or `rebound` |
| A1 | `:681` | stage 1 `create` decoding (see above) |
| A1 | `:836` | G3 (item 3) |
| A2 | `:136-137`, `:142` | Conventions: `fx_confirmation` item, and the `no_chosen_match` item, which said "except `m`" and would have contradicted R1 |
| A2 | `:230-231` | R1 *Identity*: what decides `m` |
| A2 | `:242` | *Fields* status column |
| A2 | `:325-337` | R1 `m` legality and the two abort bullets |
| A2 | `:570-572` | R3 `fx_offered` paragraph |
| A3 | `:905`, `:917-918` | R5: no `u` under a pre-marked row, `-` elsewhere, a `-` ends no coverage |
| A7 | `:53` | *Scope*, pre-marking row |
| C14 | `:1340` | rewritten as a real case |
| extra | `:1448` | C138 (item 3) |

Other in-scope edits:
- **R4:** intro `:655`; Match column `:701-704`; "interim" `:726`; pause paragraph `:736`;
  table `:775-792`; G3 also cites C168 `:839`; two new paragraphs after `:846` (patched
  `:866`, `:880`).
- **(P):** `:42-44`, `:1018-1021`, `:1731`.
- **E6:** the pause comment in F3 `:1309`, which the new rule requires; new F7 and F8 after
  `:1314`.
- **Cases:** C24-C34 after `:1349`; C150-C169 after `:1459`.
- **Open questions:** 12 rewritten `:1500-1506`; 29 and 30 after `:1649`; interim bullet
  `:1683-1698`.

A script comparison of case rows, base against patched: changed `C14`, `C138`; added C24-C34
and C150-C169 (31). Table rows outside (R): no outcome changed, by (R).

## Checker output (patched tree, from the harness root)

`(T) python3 -I results/issue_199/check-decision-table.py <v1.md>`

```
60 rows, 3360 cells: 0 uncovered, 0 with more than one outcome
exit 0
```

`(R) python3 -I results/issue_199/check-table-ownership.py --diff BASE <v1.md> --own Status=applied --own Match=repaired`

```
diff: 3360 cells, 1120 owned (1120 changed), 0 problems
exit 0
```

`(K) python3 -I results/issue_203/check-pinned-cells.py --pins-from results/issue_204/brief.md <v1.md>`

```
ok   `pin: Status=applied; Match=none; Offer=other; Decision=create; Same=yes; Edited=no => no-op`  (2 cells, 0 wrong)
ok   `pin: Status=applied; Match=search; Offer=other; Decision=confirm; Same=yes; Edited=no => no-op`  (2 cells, 0 wrong)
ok   `pin: Status=applied; Match=search,chosen,rebound; Offer=other; Decision=match; Same=yes; Edited=no => no-op`  (6 cells, 0 wrong)
ok   `pin: Status=applied; Match=none,search,chosen,rebound; Decision=keep,omitted; Edited=no => no-op`  (64 cells, 0 wrong)
ok   `pin: Status=applied; Match=search; Orphaned=no; Offer=other; Decision=create; Same=no; Edited=no => exit 5`  (1 cells, 0 wrong)
ok   `pin: Status=applied; Match=search,chosen,rebound; Offer=other; Decision=reject; Edited=no => exit 5`  (12 cells, 0 wrong)
ok   `pin: Status=applied; Match=search,chosen,rebound; Orphaned=no; Offer=other; Decision=confirm,match; Same=no; Edited=no => exit 5`  (6 cells, 0 wrong)
ok   `pin: Status=applied; Match=search,chosen,rebound; Orphaned=yes; Offer=orphan; Decision=match; Same=no; Edited=no => record`  (3 cells, 0 wrong)
ok   `pin: Status=applied; Match=search,chosen,rebound; Orphaned=yes; Offer=orphan; Decision=reject; Edited=no => record`  (6 cells, 0 wrong)
ok   `pin: Status=approved; Match=repaired; Orphaned=yes; Decision=keep,omitted; Edited=no => exit 5`  (8 cells, 0 wrong)
ok   `pin: Status=approved; Match=repaired; Orphaned=no; Decision=keep,omitted; Edited=no => record`  (8 cells, 0 wrong)
ok   `pin: Status=pending,skipped,rejected,unverified,applied; Match=repaired => unreachable`  (560 cells, 0 wrong)
12 pins, 0 failing
exit 0
```

No pin or script was edited.

Also:
- (8) `13 fragments, 0 unresolved`, exit 0.
- (P) `grep -c` prints `0`.
- `nox -s gate` succeeds (fmt, lint, types, test-3.14, licences, typos, docs).
- `gitleaks` on the patched file finds no leaks; `typos` is clean.
- (7): every new example uses the existing synthetic names and IDs.

## Refuting the test

There is no target test (docs only). The binding checks are the three harness scripts.

**(a) Genuine red?** Yes, for (R) and (K), run on the base `v1.md`, which is the tree with
the fix reverted:

```
(R) BASE/BASE: diff: 3360 cells, 1120 owned (0 changed), 1120 problems   exit 1
(K) BASE: 12 pins, 7 failing                                             exit 1
    FAIL K3 retry create / confirm / match, point-7 rebind, point-7 reject,
         v5-7 orphaned, v5-7 not orphaned
```

(T) is green on base too (51 rows), as the brief says: it guards the partition and is not a
red leg.

**(b) Production path?** The scripts parse the patched `v1.md` itself, which is the
deliverable. No copy or stand-in is used.

**(c) Fixture includes the fault?** The pins enumerate the orphaned, repaired and applied
cells across both Offer values; none is curated out. The limit: the scripts check partition,
ownership and the *kind* of pinned outcomes. They cannot check that an outcome is right, that
a case's setup is reachable, or that the prose agrees with the table. I walked C14 and
C150-C169 against the table rows by hand. Cell semantics the pins do not name are
judgement, for review. C4-verify stays UNVERIFIABLE.
