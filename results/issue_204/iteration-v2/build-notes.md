# Build notes: issue 204 (applied rows, orphan repair, pre-marking on re-review), iteration 2

One file changed: `docs/design/specs/review-file/v1.md` (+202 / -78). `patch.diff` is taken
against `c1788b8` ("pdca-integrate: issue_203"). Unless marked "patched", `v1.md:NNN` lines
below are on that base.

This iteration starts from the iteration-1 patch (`iteration-v1/patch.diff`), which applies
cleanly to `c1788b8`. It then adds the changes for the carry-forward's four implementation
findings. The rejected approach was not re-submitted unchanged: three findings are fixed, and
one is declined because fixing it breaks the binding gate (R), with the evidence below.

## Iteration 2: the carry-forward findings

| # | Finding | What I did | Patched lines |
|---|---|---|---|
| 1 | Question 12 says a match without its `m` "is withdrawn too". For an orphaned `approved` `chosen`/`rebound` row, the table (#203's row `:756`) keeps the match and claim instead. | Question 12: "is withdrawn too, **except where its claim is orphaned**: `review-file` writes no `m` for such a match, and question 28 keeps its claim, which no withdrawal drops (C123, C140)". *Pre-marking on a re-review*: a row written without `m` is decoded `keep` when saved unchanged. Where that is because its claim is orphaned, the table's rows for an orphaned claim decide it, and they drop no claim (questions 28 and 30; C123, C160). Both are pointers. Neither restates a table outcome, per (O). | `:1607-1613`, `:878-882` |
| 2 | No case shows F9, the review written *after* the edit of Q′, saved as written. | C160 now says that F9 writes no `m` (R4, *Pre-marking*). Its first step is "F9 saved as written" → exit 5, as in C159. The table row for `approved`/`repaired`/orphaned/`keep` now cites C160, and so does question 30. | `:1549`, `:803`, `:1775` |
| 3 | R5's "a `-` ends no coverage" under a pre-marked record has no case. It also has an unstated effect: it depends on the record, so with the `m` cleared a `-` still ends nothing. | The effect is now stated (`:967-970`): it holds whether or not the file still carries the pre-marked `m`, because `review-file` wrote that `-` regardless of the judgement. The user ends such coverage through a review that does not pre-mark the row. **New case C34** (R5) on E3's `6d7e8f` (offer `no_create`, so `m` and `u` are both legal on its kind-`m` lines; R6). Steps: chosen match; pre-marked review G saved with the `m` cleared and `u` on the other line (withdrawal plus judgement); G saved as written (match again, judgement unchanged); a later review H saved as written, then H with the `m` cleared (withdrawn, judgement still unchanged). | `:967-970`, `:1428` |
| 4 | The `unverified` keep/omitted row (`:785`) still says "and an `applied` row is never booked again". | **Declined, deliberately.** That row's cells are `Status=unverified`, outside (R)'s ownership. (R) compares the full normalised Outcome text of every non-owned cell (`results/issue_199/check-table-ownership.py:41-42`, `:120-122`). I probed the edit on a copy: (R) exits 1 with `128 problems` ("cell outside this child changed … was: …, and an applied row is never booked again … now: …"). Dropping the clause is #205's job, since #205 rewrites every `unverified` row. The clause is redundant but still true. | — |

Case numbering: the brief limits this child's new cases to C150–C169 and C24–C34, and both
ranges were full. To make room for the R5 case, I merged the old C33 and C34 into C33. Both
were this child's new "what `review-file` does not pre-mark" cases: a `search` match, and an
`applied` row. Question 29 now cites C33. The R4 case list in *Conformance* now reads "C24 to
C33" (`:1071`), because C34 is an R5 case. No BASE case was renumbered.

## Read first: items for sign-off (carried from iteration 1, still open)

1. **The `$PDCA_VERIFY_BASE` precondition could not hold as written.** The variable is
   unset in the Do shell again this iteration (`echo $PDCA_VERIFY_BASE` prints nothing). The
   driver exports it only to the verifier gate. I did not stop. I used the value the driver
   would export, `results/issue_204/stack-base` → `pdca-integration/main-r746277a58d04` =
   `c1788b8` = the worktree HEAD. #203's (I) on it:
   `interim: 3360 cells, 1568 deferred to later children, 0 problems`, exit 0. This is not
   the `HEAD`/`main` fallback the brief forbids, but it departs from the letter of the
   brief. #205's brief carries the same precondition.
2. **The invariant is only partly restored.** "Saved unchanged, never withdraws" holds for
   `chosen`/`rebound` matches. It does not hold for an `approved` create/confirm that §12
   does not pre-mark `a` on (question 12, "(*confirm*)"), or for a match that no line shows
   alone (C32). (S2) requires no pre-mark in the C32 case.
3. **Two edits outside the exhaustive (A) list, both forced by A1's widening:** C138
   (`:1448`: its premise was impossible once the review pre-marks R), and G3 (`:836`:
   "`held_match` is `null`" → "is not `search`"; C168).
4. **A `?` or omission on an orphaned repaired row refuses the whole file** (pin, v5
   decision 7). The adversary flags this as *Failure granularity* against §8.2 `:1483`.
   C160's first step now shows the most common route into it: a fresh review saved
   untouched. This is a human decision (deferred-findings), not build work.
5. **Pinned "rebind" on an applied or repaired orphan vs question 26's refusal** for other
   rebound rows. A stale `orphan` review can rebind or reject a newly orphaned row
   (question 30). This is also deferred to the human.
6. `Same = yes` with `Edited = yes` on an applied row is a no-op (K3 taken literally).
7. After the repair's `x` (C154), an older current review can still `a` the `rejected` row;
   `apply`'s re-screen stops a second booking. This is #203's cell, outside (R).
8. The `repaired` definition assumes `apply` keeps a queued repair `approved` (#129).
9. Open questions are numbered **29** and **30**, not 24 and 25: #203 had already used 24–28.

## (A) Amendments, lines on the base tree

| Id | Base lines | Change |
|---|---|---|
| A1 | `:359-361` | R1: the proposed match is the line `held_match` names **with `search`** |
| A1 | `:543` | R3 member table: `search`, `chosen` or `rebound` |
| A1 | `:681` | stage 1 `create` decoding |
| A1 | `:836` | G3 (item 3) |
| A2 | `:136-137`, `:142` | Conventions: `fx_confirmation` and `no_chosen_match` items |
| A2 | `:230-231` | R1 *Identity* |
| A2 | `:242` | *Fields* status column |
| A2 | `:325-337` | R1 `m` legality and the two abort bullets |
| A2 | `:570-572` | R3 `fx_offered` paragraph |
| A3 | `:905`, `:917-918` | R5: no `u` under a pre-marked row, `-` elsewhere, a `-` ends no coverage (now with the stated effect and C34) |
| A7 | `:53` | *Scope*, pre-marking row |
| C14 | `:1340` | rewritten as a real case |
| extra | `:1448` | C138 (item 3) |

Other in-scope edits: R4 intro, Match column, the "interim" note, the pause paragraph, the
table (`:775-792` → patched `:789-811`), the *Pre-marking on a re-review* and *The pause
in a review* paragraphs (patched `:866-891`), E6's F7/F8, cases C24–C34 and C150–C169,
question 12 rewritten, questions 29 and 30, and the interim bullet.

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
- `nox -s gate`: all 8 sessions succeed (gate, fmt, lint, types, test-3.14, licences-3.14,
  typos, docs). `docs_links: 178 relative links in 44 Markdown files, 0 broken`.
- Target commit hook (`.pre-commit-config.yaml`: forbid-machine-local-files, gitleaks):
  only `v1.md` changes, and `gitleaks stdin` on it reports `no leaks found`.
- (7): the new C34 uses E3's existing synthetic rows (`6d7e8f`, Mustermarkt, Zeta Markt);
  C160 uses E6's.
- Working copies for the base and the finding-4 probe sit in `$PDCA_WORKTREE/.pdca-tmp/`,
  which is untracked and not in the patch.

## Refuting the test

There is no target test (docs only; C4-verify UNVERIFIABLE by the brief). The binding
checks are the three harness scripts.

**(a) Genuine red?** Yes. Run on the base `v1.md` (the fix reverted):

```
(R) BASE/BASE: diff: 3360 cells, 1120 owned (0 changed), 1120 problems   exit 1
(K) BASE:      12 pins, 7 failing                                        exit 1
```

(T) is green on the base too: it guards the partition and is not a red leg.

**(b) Production path?** The scripts parse the patched `v1.md` itself, which is the
deliverable. No copy or stand-in is involved. (The finding-4 probe was a copy, used only to
show that (R) would fail. It is not evidence for the patch.)

**(c) Fixture includes the fault?** Yes. The pins cover the orphaned, repaired and applied
cells under both Offer values. The limit stays: the scripts check partition, ownership and
the outcome *kind* of pinned cells. They cannot check prose against the table, or that a
case's setup is reachable. By hand, I walked C34 step by step against rows `:754`
(withdrawal) and `:763` (chosen match on a `pending` row) and R5's replacement rule. I
walked C160's first step against `:803` and the pre-marking rule's "no `m` where the claim
is orphaned".
