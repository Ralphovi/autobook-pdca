# build-notes.md: issue_211

This is the builder's rationale for the human at sign-off. It is withheld from the reviewer.

- **BASE:** `3e494e1` (`pdca-integrate: issue_32`, on top of `f0adabc`, `issue_210`). `$PDCA_VERIFY_BASE`
  is unset, so BASE is the bundle's `stack-base-tip`.
- **Change:** one file, `docs/design/specs/review-file/v1.md`, +179 / −22. `patch.diff` is the
  worktree's `git diff HEAD`.
- **Test:** none in the target (docs only; C4-verify UNVERIFIABLE, as the brief says).
- **Line references:** "BASE N" is `v1.md` at `3e494e1`. `0005:N` is the proposal at the same commit.

## 1. For the human: read this first

1. **#32's writer, already on this stack, does not conform to the new rules.**
   - `src/autobook/pipeline/review_file.py:354-362` (`_held_match`) and `:548-560` (`_row_lines`)
     write `m` on **every** `unverified` `chosen`/`rebound` row whose claim is not orphaned.
   - It does not check for a re-proposal, settlement evidence or a multi-currency source.
   - `tests/test_review_file.py:726-727` asserts that behaviour, and the gate passes it.
   - So C187 (the `1c3e5a` half), C188 and C193 would fail against that code. It is the saved
     default the brief's invariant forbids.
   - It can also write `u` on an unmarked line (`:561-568`), where R5 now says `-`.
   - Code is out of scope here. This needs a #32 fix or a new issue **before** that writer
     ships. The brief's follow-up only re-points #32's dependency, which assumes #32 is
     unbuilt.
2. **`1c3e5a` (X) is not pre-marked in U2.**
   - The brief's exclusions include a multi-currency source account (`0005:1252-1253`), and
     `1c3e5a` is on one. U1 still types `m` on X's line, as the brief says, but U2 pre-marks
     only M.
   - This differs from #204: an `approved` chosen match on that same kind of account **is**
     pre-marked (F7, C24). Open question 33 says so.
3. **No matched `unverified` row on a settlement account is ever pre-marked.**
   - Its own match is in its settlement evidence set, so the set is never empty
     (`0005:3229-3230`, taken literally).
   - #204's `approved` pre-mark has no evidence clause, which looks like a gap against the
     same sentence. I did not touch it (out of scope).
4. **A `u` on a `search` row's shared line is accepted (C194).**
   - This follows from resolution 3 ("decided by R1/R5 as on any row"): the user can record the
     row's own `search` match as unrelated when an identical copy shares its line.
   - The case asserts this openly. If you disagree, it is an `iterate-plan`.
5. **The brief's "C145" is #199's numbering.** BASE C145 is a different case (L2 on C108's row).
   I left it alone, and the fresh-reapproval case is C197.

## 2. Design choices

- **Recording the line without marking it.** R4 says R1, R3 and G2 "read that line as the
  pre-marked one". R3's `held_match` row and R1's `m` rules say "pre-marks", and both are frozen
  under (C). Rewording them would change R1's two sentences and R3's cell; this is one sentence
  inside the new R4 text.
- **G2 says "`approved`, or, for one decoded from `m`, `unverified`".** This is narrower in
  letter than the brief's "`approved` or `unverified`". R4 stage 1, *A held match*, says G2
  accepts a held match "only on an `approved` row", and that sentence is not in the change list.
  A held match is never recorded for an `unverified` row, so behaviour is the same.
- **Resolution 2's sentence** reads "changes no `u` mark, the unchanged save included", where the
  resolution says "an unchanged save".
  - It also covers a cleared or typed `m`, so "clearing the `m` records nothing" and C192's
    "still covers Z" hold.
  - As the resolution words it ("whose match line `held_match` names"), it includes `search`
    rows.
  - No case expects a judgement move.
- **The row's own entry** is identified by `autobook-id` = the row's proposal ID. Resolution 4
  names `applied_entry`, but that is set only after validation (`0005:1368`), so it is NULL on an
  `unverified` row. Residual: if an edit removes the `autobook-id`, the entry is no longer
  recognised and `u` on it is legal. That footprint belongs to the recovery specification.
- **`5e6f70` is added to E4's batch and U1**, not to a variant. "U1 with `m` typed on M's line"
  needs it there. I checked each #210 E4 case against the extra row (C44 to C48, C170 to C186):
  no outcome changes. Its account, `Aktiva:Bank:Girokonto`, is outside C184's G1 footprint.
- **Not carried from v4:**
  - the comment text "an `x` on this group needs this `m` cleared" (not asked for; G1 already
    refuses the contradiction);
  - v4's C193 (a trade group under v4's G1, which #210 narrowed) and C194 (transitive S2
    membership, resolution 6). Both numbers are reused.
- **Residual, unchanged by the brief's three clauses:** a saved pre-marked `m` binds the new
  review's `shown` sets. So new exact or transfer candidates since the last approval do not stop
  the pre-mark; only settlement evidence does. #204 behaves the same way.

## 3. Changed sentences, with BASE lines (C)

| BASE line | Change |
|---|---|
| 1010-1011 | G2's re-assertion sentence: adds `unverified` |
| 1080-1081 | Removes "whether it pre-marks an `unverified` row comes with [#211]" |
| after 1126 | New R4 *Pre-marking an `unverified` row*: condition, the one exclusion sentence, comment, unmarked path, shared line, `u` aborts |
| 1153 | R5 *Syntax*: one sentence pointing at those aborts |
| after 1200 | R5: what `review-file` writes under such a row (`-`, no `u`, no coverage ended) |
| after 1229 | R5: resolution 2's sentence |
| 1327-1328 | *Conformance* case index: adds C170 to C199 and C210 (an index, not listed in (C)) |
| after 1531 | E4: the `5e6f70` bullet |
| 1544-1548 | E4: the U1 paragraph; removes the #211 sentence and states `held_match` |
| after 1555 | U1 block: the three `5e6f70` lines |
| after 1562 | U2 paragraph and block |
| 1564-1565 | "Each case of E4 starts from…": adds U2 |
| 1740 | C13: removes the #211 parenthetical only |
| after 1913 | C187 to C199 |
| after 1923 | C210 |
| after 2227 | Open question 33 |
| after 2296 | Two *Left open* items: own entry outside the settlement screen; S2 through an `applied` row |
| 2360 | Removes `[i211]` |

**Decide-table *Cases* column only** (BASE and patched line numbers are the same):

| Line | Row (`unverified`) | Added |
|---|---|---|
| 845 | `keep`, `omitted` | C189, C191, C192, C193, C194, C196, C199 |
| 847 | `skip` | C199 |
| 850 | `reject` | C195, C196 |
| 853 | `chosen`/`rebound` `match`, Same `yes` | C190, C192, C193, C197 |
| 855 | `create`/`confirm`, Same `no` | C194 |
| 857 | orphaned after the review | C210 |

## 4. Binding checks

Precondition on BASE, before any edit:

- (T) exit 0.
- (K) `9 pins, 0 failing`.
- `--diff BASE BASE --own Status=unverified`: `560 owned (0 changed), 0 problems`, exit 0. The
  `pending` run gives the same.
- `grep -c '#211'` = 3.

Patched, final text:

```
--- T
76 rows, 3360 cells: 0 uncovered, 0 with more than one outcome
exit=0
--- K
ok   `pin: Status=unverified; Match=none,search,chosen,rebound; Edited=yes; Decision=reject => record`  (32 cells, 0 wrong)
ok   `pin: Status=unverified; Match=none,search,chosen,rebound; Offer=other; Edited=yes; Decision=create,confirm,match,skip,keep => exit 5`  (80 cells, 0 wrong)
ok   `pin: Status=unverified; Match=none,search,chosen,rebound; Offer=other; Edited=no; Decision=skip,keep,omitted => no-op`  (48 cells, 0 wrong)
ok   `pin: Status=unverified; Match=none,search,chosen,rebound; Edited=no; Decision=reject => record`  (32 cells, 0 wrong)
ok   `pin: Status=unverified; Match=search,chosen,rebound; Orphaned=yes; Offer=other; Decision=confirm,match; Edited=no => exit 5`  (12 cells, 0 wrong)
ok   `pin: Status=unverified; Match=search,chosen,rebound; Orphaned=no; Offer=other; Decision=confirm,match; Same=no; Edited=no => exit 5`  (6 cells, 0 wrong)
ok   `pin: Status=unverified; Match=search,chosen,rebound; Orphaned=no; Offer=other; Decision=confirm,match; Same=yes; Edited=no => record`  (6 cells, 0 wrong)
ok   `pin: Status=unverified; Match=none; Orphaned=no; Offer=other; Decision=match; Same=no; Edited=no => exit 5`  (1 cells, 0 wrong)
ok   `pin: Status=unverified; Match=none; Orphaned=no; Offer=other; Decision=create; Same=yes; Edited=no => record`  (1 cells, 0 wrong)
9 pins, 0 failing
exit=0
--- R unverified
diff: 3360 cells, 560 owned (0 changed), 0 problems
exit=0
--- R pending
diff: 3360 cells, 560 owned (0 changed), 0 problems
exit=0
--- P on BASE
4
--- P patched
0
--- 8
14 fragments, 0 unresolved
exit=0
```

- **(6)** `./engine/nox.sh gate` on the worktree, after the last edit: all 8 sessions succeeded;
  2221 passed, 1 skipped, 15 deselected; `docs_links: 179 relative links in 44 Markdown files,
  0 broken`; typos clean. The log is `.nox/pdca-gate-211.log` in the worktree.
- **Commit hooks:** the target's hooks are secret guards only. `gitleaks stdin` over the patched
  file: no leaks. No formatter applies to Markdown.
- **(7)** Every new fixture uses synthetic names and amounts.
- A one-off script check: 210 case rows, no duplicate IDs, and no cited case ID that is
  undefined.

## 5. Refuting my own evidence (forced)

- **(a) Genuine red? Only for (P).**
  - With the patch reverted, (P) prints 4; patched, it prints 0.
  - (T), (K), (R), (8) and the gate are green on BASE as well. They show nothing was broken, not
    that the new rules are right.
  - **No mechanical check binds the semantic content.** A human has to judge it.
- **(b) Production path? Only the document.**
  - The checkers parse the patched `v1.md` itself.
  - No `decide` exists yet, and no check runs the new cases against #32's writer, which does not
    conform (§1.1).
- **(c) Fixture includes the fault? Yes, on paper.**
  - The cases include the re-proposed row (C188), settlement evidence (C193), both shared-line
    kinds (C191, C194), the row's own entry (C196) and the claim orphaned after U2 (C210).
  - None of them is executed.

No external dependency was missing: `nox` and `autobook-checkout` were both present. I made no
commit, push or PR.
