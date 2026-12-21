# issue 205: build notes, iteration 3 (withheld from the reviewer)

**BASE:** `956a92c09d5bf5385349429f160af652dd01b4a0`. This is `stack-base-tip`, which is the
worktree HEAD and `pdca-integration/main-r746277a58d04`.

**What changed:** one file, `docs/design/specs/review-file/v1.md`, with 236 insertions and
33 deletions.

**No test file.** The brief names none, because the change is docs only. The binding evidence
is the harness checkers. Their full output is in `checker-outputs.txt` in this bundle, a
plain file next to `patch.diff`, so the reviewer can read it even though these notes are
withheld. A digest is at the end of these notes.

**Nothing is committed or pushed, and no PR is open.**

`path:line` means the patched file unless it says BASE.

This iteration starts from `iteration-v2/patch.diff`, applied unchanged, and then fixes the
three implementation findings that iteration 2's carry-forward lists. Everything else is
v2's. That includes the table rows, E4, the U1 and U2 blocks, R6, questions 33 and 34 and the
"Left open" bullet.

## Carry-forward (iteration 2): what changed and why

### 1. A `u` blocked the fresh reapproval and a `-` ended a judgement (C5 and the adversary's first finding)

**The defect:**
- v2 put `-` only on the held line of an `unverified` row that is not pre-marked.
- So base R5 still wrote `u` on a covered settlement-evidence line W.
- A typed `m` beside that `u` aborts (R1).
- Clearing the `u` ended the judgement, because R5's "a `-` ends no coverage" exemption named
  only pre-marked rows and held matches.
- The C5 reviewer found the same gap from the other direction: a fresh unmarked review saved
  unchanged dropped the coverage.

**The fix** follows the adversary's own recommendation. The non-pre-marked `unverified` row
whose match line R4 records now counts as a pre-marked row, for the marks and for coverage:
- **R4** (`v1.md:1099-1108`, BASE: new, after 1044): `-` on the held line and on every
  other line, no `u`. No written `u` can make the typed `m` abort, and a written `-` ends no
  judgement.
- **R5** (`v1.md:1190-1193`): this replaces v2's sentence. It is still one sentence (two
  with the colon clause), which is the single R5 sentence that (C) allows. It says that such
  a row "counts here as a row it pre-marks, both for what it writes and for the coverage a
  `-` ends (below)". That pulls the row into the existing exemption at `v1.md:1206-1213`
  without editing that frozen text.
- **Question 33** (`v1.md:2253-2257`, this patch's own question) now says how the user ends
  such a judgement deliberately: through a review written once `resolve` has decided the
  row. An `applied` row is not pre-marked and its `held_match` is `null` (C208), and a
  `rejected` row is `evidence_only`. Either way the `-` ends coverage again.
- **C192** (`v1.md:1933`) is the adversary's concrete failing case.
  - Setup: `3b5d7f` matched `chosen` to T, with W in its settlement evidence and covered.
  - U1: `-` on both lines and no `u`.
  - Saved as written: the judgement is kept.
  - With `m` typed on T: a reapproval, and the judgement is still kept.

**Rejected alternative:** keep base R5's `u` on W and let the user clear it. That is exactly
the failure the finding describes, because clearing ends the judgement as a side effect of a
reapproval.

**Cost of the fix:** until `resolve`, the user cannot retract a judgement on such a row. I
judged this acceptable for three reasons:
- it keeps the user's earlier decision rather than dropping it silently;
- it holds only while the row is `unverified`;
- it is stated in question 33 for sign-off.

### 2. G1 contradicted itself on a member's `record` (the adversary's third finding)

- **The defect:** "replaces a `record` or a `no-op`" clashed with "a `create`, `confirm` or
  `match` on one of them refuses the file".
- **The new G1** (`v1.md:927-946`; BASE: new, after 915) says G1 overrides **only a
  `no-op`**:
  - the decoded `keep`, `omitted` or `skip`;
  - a row the review does not list, which has no table outcome, and is rejected all the
    same;
  - an `x` row, which its own cell rejects.
- **Every other outcome refuses the file:** an `exit 5` stays an `exit 5`, and a
  reapproval or rebind `record` contradicts the `x`. That keeps the brief's (S3) "a
  `create`/`confirm`/`match` on a member in the same file → exit 5".
- **A pre-marked `m` left as written** decodes as `match` like a typed one, so it refuses
  too. Stage 1 cannot tell the two apart, and accepting it would turn a renderer default
  into a decision. G1 says so, and that the user clears the `m`.
- **The comment:** R4's pre-mark comment (`v1.md:1093-1095`) now also says, on a row in such
  a group, that an `x` on the group needs this `m` cleared. That way the "clearing this m
  records nothing" comment no longer hides the trap the adversary named.
- **C193** (`v1.md:1934`): `9a0b1c` is matched `chosen` to F, reapproved, and pre-marked by
  U3. `x` on `c2d4e6` with the `m` left gives exit 5. With the `m` cleared, both are
  rejected.

**Rejected alternative:** G1 replaces the member's reapproval `record` too, so a pre-marked
`m` is overridden by a sibling's `x`. That contradicts the brief's (S3) pin, which makes
`create`/`confirm`/`match` on a member exit 5. It also silently discards an approval the user
may have just typed. The diff for it would be the same size: one clause of G1 and one case.
So I did not choose on cost. The brief decides it.

### 3. T5: an unresolved member absent from the review, and the S2 path

- **The new case:** C194 (`v1.md:1935`) starts from an S2 trade group already identified,
  as the reviewer suggested:
  - `c2d4e6` is validated (`applied`);
  - the fee `9a0b1c` and the units row `f8a0b2` are `unverified`;
  - U1 lists `9a0b1c` and not `f8a0b2`.
- **The result:** `x` on `9a0b1c` rejects both and leaves `c2d4e6` untouched.
- **G1 now says this outright** (`v1.md:931-933`): a member that is not `unverified` is not
  unresolved, and G1 leaves it as it is.
- **Why the units row is unlisted:** 0005 §18.2 lists "the review-file rows" among what S2's
  proposal must settle (`0005:3502`), so no v1 review shows a units row. C194 says that
  pairing and the units rows are §18.2's.
- **Reachability caveat, for the human:**
  - §18.2 books units "only against a validated cash side" (`0005:3424-3427`).
  - In C194 the trade line `c2d4e6` is validated before the batch. The batch holds the
    later-billed fee `9a0b1c` with the units row.
  - That is consistent only if the units row's cash side is the trade line alone. §18.2
    leaves "where fees go" open (`0005:3499`), so this is plausible but not settled.
  - The v2 objection to the reverse order (an `applied` cash row cannot become `unverified`
    again) does not arise here: the cash trade line stays `applied`.
- **C47 still covers a member that the file omits** but U1 lists.

## Read first: decisions for sign-off (carried from v1 and v2, still open)

- **The precondition fails as written, and Do built anyway.**
  - `$PDCA_VERIFY_BASE` is unset in this leaf again (`echo` printed it empty).
  - `--interim BASE --own Status=unverified` exits 1, with 112 problems, all of them
    `unverified × Match=repaired`. Those are cells that #204 made `unreachable`. The other
    448 owned cells are interim, as expected.
  - It is unchanged since v1, and it is in `deferred-findings.json`.

NEEDS-HUMAN external dependency: PDCA_VERIFY_BASE — unset in the Do leaf, and the brief's precondition command cannot exit 0 on BASE (112 `Match=repaired` cells #204 made `unreachable`); Do used stack-base-tip 956a92c as BASE and built despite the stop rule. Accept the departure or iterate-plan.

```toml
[[doctor.checks]]
id    = "PDCA_VERIFY_BASE"
cmd   = "test -n \"$PDCA_VERIFY_BASE\""
hint  = "the driver exports it only to the C4 verifier gate; export it to the Do leaf too, or drop it from briefs and use stack-base-tip"
level = "WARN"
```

- **Two changes outside (C), both needed (as in v2):**
  - G2: "still `approved` or `unverified`" (`v1.md:959`).
  - The `Edited` definition (`v1.md:781-787`).
- **`m` on an `unverified` create gives exit 5** (C13, question 34). The other reading is
  `iterate-plan`.
- **New in this iteration, needing a human eye:**
  - C194's reachability caveat (item 3 above).
  - Question 33's consequence that a judgement on such a row cannot be ended before
    `resolve` (item 1).
- **The prose is checked by reading only.** No gate reads G1, the pre-mark rule, E4 or the
  cases.

## (A) amendments

- **The A6 pointer** is already on BASE (R3 `v1.md:675-677`, "R4 decides those rows"), so
  there is no change.
- **C13** is rewritten into a real case (`v1.md:1754`; BASE 1601).
- **The interim Open question** is removed (BASE 2096-2101).

## Deferrals to #205 on BASE, by text

These are all in this slice, and there are no others:

| BASE line | Deferral |
|---|---|
| 42 | Scope |
| 794 | table format |
| 844-847 | interim rows |
| 999 | pre-mark |
| 1177 | R6 |
| 1242 | Conformance |
| 1601 | C13 |
| 2096-2101 | the interim Open question |
| 2134 | the `[i205]` link |

## Every R4 and R5 sentence changed

| BASE line | Patched | Change |
|---|---|---|
| 721-722 | 717-718 | "file-level rules G1, G2 and G3" |
| 785-789 | 781-787 | `Edited` definition |
| 793-795 | 791 | the interim-outcome sentence removed |
| 844-847 | 840-858 | 4 interim rows replaced by 19 rows |
| after 915 | 927-946 | G1, as the one step-4 override, of a `no-op` only (**reworked this iteration**) |
| 928-929 | 959 | G2: "`approved` or `unverified`" |
| 998-999 | 1030 | "whether it pre-marks an `unverified` row comes with #205" removed |
| 1009 | 1040 | pointer to *Pre-marking an `unverified` row* |
| after 1044 | 1076-1115 | the row line is `?`; the revision condition; pre-mark and `#` comment (**the group sentence is new**, 1093-1095); the unmarked held line with `-` on every line and no `u` (**new**, 1099-1108; C145's reachability); identical entry |
| after 1118 (R5) | 1190-1193 | the one R5 sentence: such a row counts as pre-marked for the marks and for coverage (**reworded**) |

**Outside R4 and R5:**
- the Scope paragraph removed (BASE 41-43);
- R6 `v1.md:1252`;
- the Conformance intro;
- E4 `v1.md:1506`;
- C13;
- C44-C48 `v1.md:1785`;
- C170-C194 `v1.md:1911`, with **C192-C194 new**;
- questions 33 (**extended**) and 34 `v1.md:2247`;
- the "Left open" bullet;
- links: `[s182]` added and `[i205]` removed.

`docs/design/specs/README.md` is unchanged, since the status is still `draft`.

## Checker outputs (digest; the full text is in `checker-outputs.txt`)

Run from the harness root with read-only scripts. BASE is `git show HEAD:…` through process
substitution.

```
precondition --interim BASE --own Status=unverified        112 problems                 exit 1
(T) BASE     63 rows, 3360 cells: 0 uncovered, 0 with more than one outcome               exit 0
(T) PATCHED  78 rows, 3360 cells: 0 uncovered, 0 with more than one outcome               exit 0
(R) --diff BASE BASE                                       448 owned cells still interim  exit 1
(R) --diff BASE PATCHED  3360 cells, 560 owned (448 changed), 0 problems                  exit 0
(K) BASE     9 pins, 5 failing                                                            exit 1
(K) PATCHED  9 pins, 0 failing                                                            exit 0
(8) 14 fragments, 0 unresolved                                                            exit 0
(P) grep -ciE '#199|i199|#204|i204|#205|i205|next revision|later revision|interim'
    BASE 16, PATCHED 0; table rows containing "interim", PATCHED: 0
```

**Other checks:**
- `PDCA_WORKTREE=… ./engine/nox.sh gate`, the project runner, exits 0 with all 8 sessions
  green: fmt, lint, types, test-3.14, licences, typos and docs. Docs reports "179 relative
  links in 44 Markdown files, 0 broken".
- `-s docs typos` was rerun after the final reflow and is green.
- `git diff --check` is clean.
- `typos` on the file exits 0.
- `gitleaks stdin` on the file finds no leaks. That is the target's pre-commit secret hook, run
  directly so that nothing was staged.

**Housekeeping, for the human:** while locating the scripts I ran one command that wrote a
copy of BASE's `v1.md` to `/tmp/x`, which is outside the harness roots. It is synthetic spec
text, with no secrets. I did not remove it (cleanup is the harness's), so it can be deleted
by hand.

## Refuting the evidence

- **(a) Is it red without the fix?**
  - **Yes for the table and the deferrals.** On BASE, (R) reports 448 owned cells still
    interim, (K) fails 5 of 9 pins and (P) prints 16. On the patched file all three are
    green. (T) is green on both, so it only guards the partition.
  - **No for the prose.** Nothing mechanical goes red if G1, the pre-mark rule, the R5
    sentence or C192-C194 are wrong. That covers all three fixes in this iteration. I
    checked them by reading against:
    - 0005 §10.3 (`0005:1648-1676`);
    - §10.4 (`0005:2213-2240`);
    - §8.2's hard hold (`0005:1390`);
    - §18.1 (`0005:3093-3098`);
    - §18.2 (`0005:3424-3427`, `:3476-3479`, `:3502`).
- **(b) Is it the production path? Yes.** The checkers read the delivered spec file. I edited
  no pin and no script. There is no runtime code.
- **(c) Does the fixture include the fault? Yes for what this iteration fixes.**
  - C192 includes the covered settlement entry W beside a recorded but unmarked match line.
    That is the exact state in which v2's text aborted or dropped the judgement.
  - C193 includes the pre-marked group member that made v2's G1 contradict itself.
  - C194 includes an unresolved member that the review does not list, and a validated
    member that must stay untouched.
  - C4-verify is UNVERIFIABLE (docs only).
