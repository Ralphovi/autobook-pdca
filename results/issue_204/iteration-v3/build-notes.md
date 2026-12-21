# Build notes: issue 204 (applied rows, orphan repair, pre-marking on re-review), iteration 3

One file changed: `docs/design/specs/review-file/v1.md` (+219 / -80). `patch.diff` is taken
against `c1788b8` ("pdca-integrate: issue_203") = `results/issue_204/stack-base`
(`pdca-integration/main-r746277a58d04`). Unless marked "patched", `v1.md:NNN` lines below
are on that base.

This iteration starts from the iteration-2 patch (`iteration-v2/patch.diff`), which applies
cleanly to `c1788b8`. It then adds the changes for the round-2 carry-forward. Every
iteration-1 and iteration-2 change is kept. Their notes are in `iteration-v2/build-notes.md`.
Their patched line numbers have moved by at most +15 lines, because of the insertions listed
below.

## Iteration 3: the round-2 carry-forward findings

| # | Finding | What I did | Patched lines |
|---|---|---|---|
| 1a | T5: C167 has only EUR rows, so a pause comment limited to EUR would pass it. | **C167** gains a variant of F3 that also lists `f6b4d8`, a new synthetic GBP line of `Aktiva:Bank:Waehrungskonto` (−20,00 GBP, 2026-10-09, `Ausgaben:Freizeit`, no match candidate). Expected: a pause comment above `f6b4d8` too, because `c9e2d5`'s orphaned claim is in EUR but the pause covers the whole account (0005 §8.2 `0005-beancount-ledger.md:1423`, "matching is paused for that whole source account"). `f6b4d8` appears nowhere else in v1.md or 0005. | `:1560` |
| 1b | T5: remove the carried-over `applied` clause from the split `unverified` keep/omitted cell (`:785`). | **Not removed from the cell. Explained in the text instead.** This is the same constraint as in iteration 2: (R) compares the full normalised Outcome of every cell outside (R)'s ownership (`results/issue_199/check-table-ownership.py:41-42`, `:120-122`, `norm(c[7])`), so dropping the clause turns (R) red (iteration-2 probe: `128 problems`). The brief makes (R) binding and puts `unverified` cells out of scope (#205's). To give #205's interim rule the clear basis the finding asks for, the *interim cells* Open-questions bullet now says: the clause was written for one row over `unverified` and `applied` rows; it is kept word for word so that no `unverified` cell changes before #205; it is no basis for the `unverified` cell; and R4's own `applied` rows decide the `applied` cells. **For the human:** if the clause must leave the cell in this PR, (R) has to be waived for those 128 cells. That is a sign-off decision, not a build one. | `:1832-1838` |
| 2 | E6 (`:1323-1324`) and 0005 §7 (`0005-beancount-ledger.md:1252-1253`) say no line of a multi-currency source is pre-marked, but F7/C24 pre-marks `m` on `c9e2d5`. | E6 now reads "matched automatically or pre-marked **`a`** ([§7])". **Question 12** now says that §7's "no line is pre-marked" is read as pre-marking `a`, as §12's pre-marking is (*Scope*, `:52`). Writing again the `m` of a match the user chose or rebound is not pre-marking in §7's sense, so the `m` is written on such an account too (F7, C24). 0005 is not edited (out of scope). | `:1327`, `:1607-1612` |
| 3 | Pause granularity: R4's rule says "each listed row of that account", but E6 (`:1302`) says the pause is "in EUR". | I followed 0005 §8.2 `:1423` ("that whole source account"). *The pause in a review* now says: "The pause covers the whole source account ([§8.2]): on a multi-currency source, every currency its statements carry, not only the currency of the claim that causes it". The comment goes above each listed row of that account "in any currency". **E6** (base `:1302`, #198 example prose, not under (C)) now reads "paused, in GBP as in EUR, since [§8.2] pauses the whole source account". C167's GBP variant (1a) pins this. | `:884-893`, `:1357-1358` |

(O): none of the added sentences states a decide-table outcome. The pause comment is
`review-file` output, and question 12 / the interim bullet give reasons, not outcomes.
(C): no R1/R2/R3/R5/R6/*Conventions* text and no BASE case except C14 is touched beyond the
iteration-2 set. E6 is example prose, which (C) does not list. C167 is this child's own case.

## Read first: items for sign-off (carried forward, still open)

1. **The `$PDCA_VERIFY_BASE` precondition cannot hold as written.** The variable is unset in
   the Do shell again (`echo $PDCA_VERIFY_BASE` prints nothing). I did not stop. I used the
   value the driver would export: `results/issue_204/stack-base` →
   `pdca-integration/main-r746277a58d04` = `c1788b82e19ea6bd4b3f45387b93b6eb03cf1a4b`, which
   is the worktree HEAD. #203's (I) on its `v1.md`:
   `interim: 3360 cells, 1568 deferred to later children, 0 problems`, exit 0. This is not
   the `HEAD`/`main` fallback the brief forbids, but it departs from the letter of the brief.
2. **Finding 1b is declined in the cell itself** (see the table). The human decides between
   the binding gate and the finding.
3. **The invariant is only partly restored.** "Saved unchanged, never withdraws" holds for
   `chosen`/`rebound` matches. It does not hold for an `approved` create/confirm that §12
   does not pre-mark `a` on (question 12), or for a match that no line shows alone (C32).
4. **Two edits outside the exhaustive (A) list, both forced by A1's widening:** C138 (its
   premise became impossible) and G3 (`:836`: "`held_match` is `null`" → "is not `search`";
   C168).
5. **A `?` or omission on an orphaned repaired row refuses the whole file** (pin, v5
   decision 7). This is *Failure granularity* against §8.2 `:1483`. It is in
   deferred-findings and is the human's call.
6. **Pinned "rebind" on an applied or repaired orphan vs question 26's refusal** for other
   rebound rows. Deferred to the human.
7. `Same = yes` with `Edited = yes` on an applied row is a no-op (K3 taken literally).
8. The `repaired` definition assumes `apply` keeps a queued repair `approved` (#129).
9. The new Open questions are numbered **29** and **30**, not 24 and 25, because #203 had
   already used 24–28.
10. **Question 12's reading of §7 is an interpretation of 0005.** If the maintainer reads
    §7's "no line is pre-marked" as covering `m` too, F7/C24 and the pre-marking rule have to
    exclude multi-currency sources, and §8.2's "the candidate line stays" would then not hold
    there. I chose the reading that keeps §8.2 whole and matches *Scope*'s existing row.

## (A) Amendments, lines on the base tree

| Id | Base lines | Change |
|---|---|---|
| A1 | `:359-361` | R1: the proposed match is the line `held_match` names **with `search`** |
| A1 | `:543` | R3 member table: `search`, `chosen` or `rebound` |
| A1 | `:681` | stage 1 `create` decoding |
| A1 | `:836` | G3 (item 4 above) |
| A2 | `:136-137`, `:142` | Conventions: `fx_confirmation` and `no_chosen_match` items |
| A2 | `:230-231` | R1 *Identity* |
| A2 | `:242` | *Fields* status column |
| A2 | `:325-337` | R1 `m` legality and the two abort bullets |
| A2 | `:570-572` | R3 `fx_offered` paragraph |
| A3 | `:905`, `:917-918` | R5: no `u` under a pre-marked row, `-` elsewhere, a `-` ends no coverage (C34) |
| A7 | `:53` | *Scope*, pre-marking row |
| C14 | `:1340` | rewritten as a real case |
| extra | `:1448` | C138 (item 4 above) |

Other in-scope edits: R4 intro, Match column, the "interim" note, the pause paragraph (now
with its granularity), the table (`:775-792` → patched `:789-811`), *Pre-marking on a
re-review*, *The pause in a review*, E6 (F7/F8, the `a` qualifier, the pause in every
currency), cases C24–C34 and C150–C169, question 12 rewritten (now with the §7 reading),
questions 29 and 30, and the interim bullet (now with the note about the `unverified` cell).

## Checker output (final patched tree, from the harness root)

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
- (8) `check-0005-anchors.py`: `13 fragments, 0 unresolved`, exit 0.
- (P) `grep -c "#199\|i199\|#204\|i204"` prints `0`.
- `PDCA_WORKTREE=… ./engine/nox.sh gate`: all 8 sessions succeed (gate, fmt, lint, types,
  test-3.14, licences-3.14, typos, docs). `docs_links: 178 relative links in 44 Markdown
  files, 0 broken`.
- Target commit hook (`.pre-commit-config.yaml`: forbid-machine-local-files, gitleaks): only
  `v1.md` changes, and `gitleaks stdin` on it reports `no leaks found`. `typos` on the file
  exits 0.
- (7): the new `f6b4d8` is a synthetic GBP line on E6's synthetic account. It uses no real
  merchant and no real amount.
- The base copy sits in `$PDCA_WORKTREE/.pdca-tmp/`, which is untracked and not in the patch.

## Refuting the test

There is no target test (docs only; the brief marks C4-verify UNVERIFIABLE). The binding
checks are the three harness scripts.

**(a) Genuine red?** Yes. Run on the base `v1.md` (the fix reverted):

```
(R) BASE/BASE: diff: 3360 cells, 1120 owned (0 changed), 1120 problems   exit 1
(K) BASE:      12 pins, 7 failing                                        exit 1
```

(T) is green on the base too. It guards the partition and is not a red leg. The
iteration-3 changes are prose and case changes, so no script can make them go red. The
scripts do not read prose, so the iteration-3 changes have no mechanical red leg. I checked
them by hand: C167's variant against the patched pause rule ("in any currency"), and E6's
"in GBP as in EUR" against 0005 §8.2 `:1423`.

**(b) Production path?** Yes. The scripts parse the patched `v1.md` itself, which is the
deliverable. No copy or stand-in is involved.

**(c) Fixture includes the fault?** Yes. The pins cover the orphaned, repaired and applied
cells under both Offer values. C167 now includes a row in a second currency, which is the
case an EUR-only comment would get wrong. The limit remains: the scripts check partition,
ownership and the outcome *kind* of pinned cells. They cannot check prose against the
table, or whether a case's setup is reachable.
