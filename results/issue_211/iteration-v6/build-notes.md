# Build notes: issue 211, `unverified` rows in the review file

For the human at sign-off. "BASE" is `3e067b0` (`origin/main`). `v1.md` is
`docs/design/specs/review-file/v1.md`, the only file changed (+283 −42, documentation only).
`0005` is `docs/design/proposals/draft/0005-beancount-ledger.md`.

**State.** The last round's three findings on the text are fixed. All of the brief's checks and the
full gate pass on the text in `patch.diff` (blob `f7812c2`). Two things need you: the decisions
below, and the C4 finding, which Do cannot close.

## The last round's findings

**1. "A saved default can approve a candidate set the user never approved": fixed.**

- `review-file` now writes the `m` only where the review shows exactly what the approval is bound to:
  the same `shown` and the same FX-gate results as the record that holds the approval
  (R4, `v1.md:1078-1087`). Of the candidates, the last attempt
  compared only the matched one, by its fingerprint.
- New case C210 is the adversary's example: the user books a further entry after the approval, and the
  next review writes no `m`. It also covers another candidate that was edited, deleted or copied.
- This also answers two deferred items: the reviewer's C5 question and the security review's Medium
  finding.
- Ruled out: comparing only the exact-match candidates. `0005:3648-3654` binds an approval to four
  screens, so the same gap would have stayed open in the other three.

**2. "C196 requires a row's own write to be its own settlement evidence": fixed.**

- C196 now uses an entry the user has edited since (−5,90 instead of −4,90 EUR). `0005:3716-3718`
  counts such an entry "like any entry".
- No case lists an own entry that is still as written. Question 51 leaves open whether a review shows
  one, now for every screen. L4 refuses `u` on it "where … the review lists that entry".
- Ruled out: declaring that an `unverified` row's write is not "verified". 0005 does not say so.

**3. "The settlement-evidence case does not test the rule": fixed.**

- R4 now says that the row's own match counts: "a row is not marked even where its own match, written
  by hand, is the only entry in its window" (`v1.md:1088-1095`). U3 and C193 show exactly that, with
  no second entry.
- The case has a new row, `9a0b1c`. The adversary suggested `3b5d7f` without Z, but `3b5d7f` is a trade
  line, and 0005 never pre-marks one with a candidate (`0005:3516-3517`, `:3541`). A renderer with no
  evidence rule at all would have passed a case on it.

**4. C4, the (T), (K), (R) and (8) runs "have no scripts or captured output in the bundle": open. Expect
it again.**

- The reviewer is given `patch.diff`, `brief.md` and the gate logs (`src/pdca_harness/leaves.py:75`).
  These notes are withheld from it, and no gate runs the brief's checkers.
- The Act log has already sent this gap upstream: eduralph/pdca-harness#1241
  (`process/act-log.md:278-282`).
- You can close it here. Every output is at the end of this file, with the commands to repeat the runs.
  The bundle's `checkers/` directory holds byte-identical copies of the four scripts.

## What the patch does

BASE left open, in three places, what `review-file` writes on the lines of an `unverified` row. A new
R4 rule, *Pre-marking an `unverified` row* (`v1.md:1057-1133`), now says it. The row line is always `?`.
The rest follows R4's three branches:

| How the lines show the matched entry | Marks | `held_match` | Saved unchanged | Saved without the row |
|---|---|---|---|---|
| One line, alone, and all four conditions hold | `m` on it, `-` elsewhere, and a comment that clearing the `m` records nothing | the line, `chosen` | `match`, Same `yes` | `omitted` |
| One line, alone, but a condition fails ("named, not marked") | `-` on every line, no comment | the line, `chosen` | `keep` | `omitted` |
| One line, shared with an identical entry | `-` on it | `null` | `keep` | `omitted` |
| No line, or several | `-` on any line that shows it | `null` | `keep` | `omitted` |

The four conditions for the `m`:

1. The row still has the revision at which its approval was recorded.
2. The review shows exactly what that approval is bound to.
3. The row has no settlement evidence, its own match included.
4. No existing rule already bars a pre-mark.

In the table's second row, an `m` the user types on the named line is legal even under the offer
`no_chosen_match`. That is the fresh reapproval BASE could not reach (C197).

The other changes:

- **G2** accepts a re-asserted match on a row that is `approved` or `unverified`.
- **L4** is a new live check: `u` on the row's own entry refuses the file.
- **R5** says that an unchanged save of a "named, not marked" row moves no judgement.
- **E4** gains the row `5e6f70` and the reviews U2, U3 and U4. There are 14 new cases.

No outcome in the decide table changed.

## Decisions to confirm

1. **Pre-marking `unverified` rows at all.** No rule of 0005 grants this `m`; the brief leaves it to
   you. Question 33 gives both sides.
   - For it: the file shows which match stands approved.
   - Against it: a row loses nothing without it (`0005:1763-1765`). It reaches only single-currency
     accounts that are not settlement accounts. Where an `x` on another row takes this row along, the
     user must clear the `m` first (G1, C170).
   - Dropping it ("unmarked path only", which the brief routes as `iterate-plan`) removes about 80
     lines: `v1.md:1073-1108`, `:1715-1716`, `:1744`, `:2148-2161` and most of question 33. C189 and
     C210 go, and parts of C46, C177, C187, C188, C190, C198 and C199.

2. **Condition 2 is stricter than the brief's three clauses.** The carry-forward asks for it, and the
   brief's "only where all of these hold" allows it. Dropping it removes `v1.md:1078-1087` (10 lines),
   C210, the end of C199 and parts of question 33, and brings finding 1 back.

3. **A row whose account has no settlement screen counts as having no evidence** (the reviewer's C3
   question). The brief says "the settlement screen, run for this review, holds no entry". Read
   strictly, that would mark almost nothing: on a settlement account the matched entry is itself
   evidence, and other accounts have no such screen. U2 could then mark no row. The sentence is at
   `v1.md:1093-1094`.

4. **`1c3e5a` is not marked in U2, although U1 approved it**, because its account is multi-currency.
   BASE's question 12 reads 0005 §7's "no line is pre-marked" as being about `a`, so an `approved` row
   there does get its `m`. The brief lists that rule (`0005:1332-1333`) among those that must keep
   barring the mark here. Question 33 states the difference.

5. **A match that shares its line is not "held"**, unlike on an `approved` row. Resolution 3 allows
   either. A held match also decodes as `match` when the file leaves the row out, so it would reapprove
   by default, over a set with the copy in it. Holding it would also change stage 1, R12's held
   wording, and question 31, which the brief's (C) does not allow.

6. **`u` on the row's own entry refuses the whole file** instead of being ignored (resolution 4, L4). It
   does so for a `chosen` match, not for a `search` match (resolution 3, C194).

7. **An unmarked row does not show which line holds its match.** In U1, M and N look alike. A wrong `m`
   is refused, not recorded (C177), but the user has to remember the choice. The brief allows one new
   comment only, so I suggest a follow-up issue.

8. **Prior art (T5).** The reviewer sees only a synthetic base commit. Here
   `git log --all -- docs/design/specs/review-file/v1.md` shows 11 commits: `49081fb`, `5d95874`,
   `6f60862`, `ad9e808`, `9dfc6fc`, `3e494e1`, `30d7df8`, `d7d05f5`, `f6ea027`, `70b4881` and
   `aa45ca3`. None is a revert. I did not search closed pull requests.

## Changed prose, with its BASE line

| BASE line | Patched line | Change |
|---|---|---|
| `:437` R2, *Indistinguishable candidates* | `:437-440` | sentence added: an `unverified` row's `chosen` match on a shared line takes neither `m` nor `u`, and `held_match` is `null` |
| `:564` R3, `held_match` | `:567` | "or, on an `unverified` row, names without marking it"; the `null` list gains an `unverified` row's `chosen` match on a shared line |
| `:729` R4, *Order of the checks* | `:732` | "the live checks L1 and L4" |
| `:839-841` R4, *Live check* | `:842-845` | plural; "or the row's live state"; L2 and L3 named as withdrawn and not reused |
| after `:851` | `:856-871` | new check **L4** (L1's text is unchanged) |
| `:935-941` G2, the re-assertion sentences | `:955-962` | "`approved` or `unverified`"; "pre-marked or named without marking it (R4)"; "typed again" is now "typed" |
| `:1031-1034` R4, end of *Pre-marking on a re-review* | `:1052-1055` | the deferral to this issue is replaced by "the next rule says when it pre-marks an `unverified` row" |
| before `:1036` | `:1057-1133` | new rule *Pre-marking an `unverified` row* |
| `:1064` R4, *A match held, not marked* | `:1163-1164` | sentence added: the match of an `unverified` row is never held |
| `:1101` R5, *Syntax* | `:1201-1202` | sentence added: `u` on an `unverified` row's own entry aborts (L4) |
| after `:1148` R5, *Keeping and replacing it* | `:1250-1253` | sentence added: where `review-file` writes `-` under an `unverified` row it does not pre-mark |
| `:1162-1164` | `:1267-1269` | "pre-marked, named without marking it, or holds": a `-` there ends no coverage |
| `:1168` | `:1273-1274` | "a review that does none of the three", with the `unverified` example |
| after `:1177` | `:1284-1290` | resolution 2: an unchanged save with no decision on the row records nothing; with an `m`, `s` or `x` the judgement is recorded as on any other row |
| `:1602` R12, list | `:1715-1717` | new item 7; the old item 7 is now 8 |
| after `:1628` R12, wordings | `:1744` | new row, marked "not built yet" |
| `:1770-1771` *Conformance* | `:1886-1888` | "C170 to C199, C210"; the cases of L4 and of the pre-mark are named |
| after `:1987` E4 | `:2105-2111` | the row `5e6f70` |
| `:2002-2004` E4, note on U1 | `:2126-2130` | names M and N, says why U1 marks nothing; the deferral is gone |
| after `:2011` E4, U1's block | `:2138-2140` | three `5e6f70` lines |
| after `:2018` E4 | `:2148-2188` | U2, U3 and U4 |
| `:2020-2021` E4 | `:2190-2192` | a case that saves U2, U3 or U4 starts from the state in which that review is written |
| `:2192` C13 | `:2363` | only the parenthesis with the deferral removed |
| `:2220`, `:2221`, `:2320` C45, C46, C177 | `:2391`, `:2392`, `:2491` | the halves #210 left; the BASE text of each is kept |
| after `:2322` | `:2494-2506` | C187 to C199 |
| after `:2327` | `:2512` | C210 |
| after `:2589` | `:2775-2812` | open question 33 |
| `:2657` | `:2880-2881` | the list's introduction names what questions 51 and 52 wait for |
| after `:2728` | `:2953-2969` | open questions 51 and 52 |
| after `:2787` | `:3029` | link `[s183]`, for 0005 §18.3 |
| `:2803` | removed | link `[i211]` |

Everything else is byte-identical to BASE, including *Conventions*, R1, R6 to R11, R13, G1, G3, L1 and
C220 to C226.

**Two of the brief's citations name the wrong BASE line. I followed the anchor:**

- The withdrawal of C145 is at `:1767-1769`, not `:1772-1773`.
- "C220's first file has no required outcome" is at `:1772-1773`, not `:1777-1778`.

## Decide-table rows touched

Only the *Cases* column changed.

| BASE line | Row (all Status `unverified`) | Cases added |
|---|---|---|
| `:820` | `keep`, `omitted`, not edited | C188, C189, C191, C192, C193, C194, C196, C199, C210 |
| `:822` | `skip`, not edited | C192 |
| `:824` | `reject` | C192, C195 |
| `:827` | `chosen`, `match`, Same `yes` | C46, C189, C190, C192, C193, C197, C198, C199, C210 |
| `:829` | `create`, `confirm`, Same `no` | C198 |

## New cases and what each covers

| Case | Covers |
|---|---|
| C187 | (S) pre-mark condition and E4's U2: U1 marks nothing (new revision), U2 marks M with the comment, `1c3e5a` stays unmarked; the `held_match` records |
| C188 | (S) U2's re-proposed variant left unmarked; an old U2 is refused with exit 3 |
| C189 | (S) G2 accepts an `unverified` row; `apply --from` books none of these rows (invariant) |
| C190 | (S) the typed reapproval after a re-proposal, then marked again |
| C191 | resolution 3, `chosen` on a shared line; resolution 2, "nothing recorded"; `u` on that line refused (L4) |
| C192 | resolution 2: an unchanged save moves no judgement, while a typed `m`, an `s` and an `x` do |
| C193 | resolution 1 and (S) U2's evidence variant: a row not proposed again, whose own match is its only evidence, left unmarked |
| C194 | resolution 3, `search` on a shared line, through a second render and an unchanged save |
| C195 | resolution 5 (`x` alone is in the setup) and (S) `u` on the held line |
| C196 | resolution 4: `u` on the entry a create wrote |
| C197 | (S) the fresh reapproval: `m` typed on `5e6f70`'s named line, Same `yes` |
| C198 | (S) the illegal `a` on `5e6f70` against its legal typed `m` |
| C199 | R4's branch *Not shown as the match*; condition 2 for a matched entry Autobook created and the user edited |
| C210 | condition 2: another candidate was added, edited, deleted or copied since the approval |
| C45, C46, C177 | (S) the halves #210 left |
| Question 52 | resolution 6: left open, with no case; G1's text is unchanged |

## Red to green

| Check | BASE | Patched |
|---|---|---|
| (P) deferrals to this issue | 4 | 0 |
| (D) new cases | 0 | 14 |
| `5e6f70` in the file | 0 lines | present, with a decoding for `m` on its named line (C197) |
| (T), (K), (R), (8), gate | pass | pass (green only) |

## Refuting my own evidence

- **(a) Genuine red? Yes, for (P) and (D).** On BASE, which is the file with the patch reverted, they
  print 4 and 0. The other checks pass on both sides, so they only show that nothing broke.
- **(b) Production path? Yes, as far as there is one.** The patch has no production code. The checks
  read the shipped file itself, not a copy. **None of them can tell whether a rule says the right
  thing.** That rests on the review and on you.
- **(c) Is the fault in the fixture? Yes.** The cases contain each failing element: the re-proposal
  (C188), the evidence (C193), the later booking (C210), the identical copy (C191, C194), the edited
  entry (C196, C199) and the wrong `u` (C195, C196).

**An extra check, to see whether the cases bind the rules.** Finding 3 was a case that passed without its
rule. So I modelled the rules in a throwaway Python script (495 lines, not shipped) and ran the 14 new
cases against it. As written, all 14 pass. I then broke one clause at a time, 16 in all, and each time at
least one case failed. The last attempt's own condition fails C210. The model is my own reading of the
spec, so it shows that the cases tell the rules apart, not that the rules are right. Its output is below.

**No test is shipped**, as the brief says (docs only, C4-verify UNVERIFIABLE). A test here could only
restate the document. To validate by hand, follow E4 in this order:

1. U1 with `m` typed on M's and X's lines records both reapprovals (C45, C197).
2. U2 then marks M, with the comment, and not X (C187).
3. Book N2 by hand: the next review writes no `m` (C210).
4. Or repeat the line with a changed memo: no `m`, and the old U2 is refused with exit 3 (C188).
5. U3: a row whose own match is its only evidence gets no `m` (C193).

## Not in this patch

- **The code does not follow these rules yet**, and the brief makes that a separate issue.
  `src/autobook/pipeline/review_file.py:374` treats `approved` and `unverified` rows alike, and knows
  neither the conditions nor the comment. `decide` has no L4. No user meets the difference today, since
  `decide` still refuses every decision on a candidate line (`src/autobook/pipeline/decide.py:641-646`).
- **BASE has finding 1's gap on `approved` rows too.** Their `m` goes by the entry's identity alone
  (`v1.md:984-1003` on BASE), so an unchanged save there also approves a changed candidate set. The brief
  freezes that rule. I suggest a follow-up issue, together with decision 7's.

## Commit readiness

- The repository has no Markdown formatter. Prose is wrapped at 79 columns like BASE.
- `patch.diff` holds `v1.md` only. Applied to BASE, it gives the blob the gate ran on.
- The commit hook's own scan command finds no leaks in the file (exit 0). I ran it with the installed
  gitleaks 8.21.2; the hook pins 8.30.1.
- All fixtures are synthetic. No external dependency was missing.
- My scratch files (the model, the check scripts) are in the worktree's git-ignored `.nox/`. They are not
  in the patch.

## Check outputs

To repeat the runs from the Autobook checkout with the patch applied:

```
H=<harness root>; V=docs/design/specs/review-file/v1.md
Z=docs/design/proposals/draft/0005-beancount-ledger.md
python3 -I $H/results/issue_199/check-decision-table.py $V
python3 -I $H/results/issue_203/check-pinned-cells.py --pins-from $H/results/issue_211/brief.md $V
python3 -I $H/results/issue_199/check-table-ownership.py --diff <(git show 3e067b0:$V) $V --own Status=unverified
python3 -I $H/results/issue_199/check-table-ownership.py --diff <(git show 3e067b0:$V) $V --own Status=pending
python3 -I $H/results/issue_198/check-0005-anchors.py $V $Z
```

(P), (P2) and (D) are the commands in the brief.

### The brief's checks, on BASE and on the patched file

```
== BASE 3e067b0 (blob 7f8dca9)

(T) check-decision-table.py
32 rows, 3360 cells: 0 uncovered, 0 with more than one outcome
exit 0

(K) check-pinned-cells.py --pins-from results/issue_211/brief.md
ok   `pin: Status=unverified; Match=none,search,chosen; Orphaned=no; Offer=other; Edited=yes; Decision=reject => record`  (6 cells, 0 wrong)
ok   `pin: Status=unverified; Match=none,search,chosen; Orphaned=no; Offer=other; Edited=yes; Decision=create,confirm,match,skip,keep => exit 5`  (30 cells, 0 wrong)
ok   `pin: Status=unverified; Match=none,search,chosen; Orphaned=no; Offer=other; Edited=no; Decision=skip,keep,omitted => no-op`  (18 cells, 0 wrong)
ok   `pin: Status=unverified; Match=none,search,chosen; Orphaned=no; Offer=other; Edited=no; Decision=reject => record`  (6 cells, 0 wrong)
ok   `pin: Status=unverified; Match=search,chosen; Orphaned=no; Offer=other; Decision=confirm,match; Same=no; Edited=no => exit 5`  (4 cells, 0 wrong)
ok   `pin: Status=unverified; Match=search,chosen; Orphaned=no; Offer=other; Decision=confirm,match; Same=yes; Edited=no => record`  (4 cells, 0 wrong)
ok   `pin: Status=unverified; Match=none; Orphaned=no; Offer=other; Decision=match; Same=no; Edited=no => exit 5`  (1 cells, 0 wrong)
ok   `pin: Status=unverified; Match=none; Orphaned=no; Offer=other; Decision=create; Same=yes; Edited=no => record`  (1 cells, 0 wrong)
ok   `pin: Match=rebound,repaired => unreachable`  (1344 cells, 0 wrong)
ok   `pin: Orphaned=yes => unreachable`  (1680 cells, 0 wrong)
ok   `pin: Offer=orphan => unreachable`  (1680 cells, 0 wrong)
11 pins, 0 failing
exit 0

(R) check-table-ownership.py --diff BASE <this file> --own Status=unverified
diff: 3360 cells, 560 owned (0 changed), 0 problems
exit 0

(R) check-table-ownership.py --diff BASE <this file> --own Status=pending
diff: 3360 cells, 560 owned (0 changed), 0 problems
exit 0

(8) check-0005-anchors.py
14 fragments, 0 unresolved
exit 0

(P) deferral grep:        4
(P) #215's command:       3
(P2) #215's awk command:  0
(D) new cases:            0
5e6f70, lines:            0

== Patched (blob f7812c2)

(T) check-decision-table.py
32 rows, 3360 cells: 0 uncovered, 0 with more than one outcome
exit 0

(K) check-pinned-cells.py --pins-from results/issue_211/brief.md
ok   `pin: Status=unverified; Match=none,search,chosen; Orphaned=no; Offer=other; Edited=yes; Decision=reject => record`  (6 cells, 0 wrong)
ok   `pin: Status=unverified; Match=none,search,chosen; Orphaned=no; Offer=other; Edited=yes; Decision=create,confirm,match,skip,keep => exit 5`  (30 cells, 0 wrong)
ok   `pin: Status=unverified; Match=none,search,chosen; Orphaned=no; Offer=other; Edited=no; Decision=skip,keep,omitted => no-op`  (18 cells, 0 wrong)
ok   `pin: Status=unverified; Match=none,search,chosen; Orphaned=no; Offer=other; Edited=no; Decision=reject => record`  (6 cells, 0 wrong)
ok   `pin: Status=unverified; Match=search,chosen; Orphaned=no; Offer=other; Decision=confirm,match; Same=no; Edited=no => exit 5`  (4 cells, 0 wrong)
ok   `pin: Status=unverified; Match=search,chosen; Orphaned=no; Offer=other; Decision=confirm,match; Same=yes; Edited=no => record`  (4 cells, 0 wrong)
ok   `pin: Status=unverified; Match=none; Orphaned=no; Offer=other; Decision=match; Same=no; Edited=no => exit 5`  (1 cells, 0 wrong)
ok   `pin: Status=unverified; Match=none; Orphaned=no; Offer=other; Decision=create; Same=yes; Edited=no => record`  (1 cells, 0 wrong)
ok   `pin: Match=rebound,repaired => unreachable`  (1344 cells, 0 wrong)
ok   `pin: Orphaned=yes => unreachable`  (1680 cells, 0 wrong)
ok   `pin: Offer=orphan => unreachable`  (1680 cells, 0 wrong)
11 pins, 0 failing
exit 0

(R) check-table-ownership.py --diff BASE <this file> --own Status=unverified
diff: 3360 cells, 560 owned (0 changed), 0 problems
exit 0

(R) check-table-ownership.py --diff BASE <this file> --own Status=pending
diff: 3360 cells, 560 owned (0 changed), 0 problems
exit 0

(8) check-0005-anchors.py
15 fragments, 0 unresolved
exit 0

(P) deferral grep:        0
(P) #215's command:       3
(P2) #215's awk command:  0
(D) new cases:            14
5e6f70, lines:            21
```

### Structure of the patched file against BASE (my own script)

```
withdrawn IDs: 50; with a table row: none
new case rows: C187, C188, C189, C190, C191, C192, C193, C194, C195, C196, C197, C198, C199, C210
case rows on BASE that are gone: none
duplicate case rows: none; ascending: True
case IDs cited without a row: none
links used but not defined: none; defined but not used: none
sections that differ from BASE: ### R2. Indistinguishable and destination-only candidates; ### R3. The approved candidate set; ### R4. Replacement and withdrawal; ### R5. The evidence-only "unrelated" decision; ### R12. Annotation lines; ## Conformance; ### E4. `unverified` rows; ### Cases; ## Open questions
headings added or removed: none
L1 identical to BASE: True
G1 identical to BASE: True
G3 identical to BASE: True
BASE case rows whose text changed: C13, C45, C46, C177
open questions added: 33, 51, 52; changed: none
added prose lines over 79 columns: 0
```

### The model: which cases fail when one clause is broken

"red" lists the failing cases. The first line is the spec as written.

```
rules as written -> red: none

pre-mark although the row was proposed again               -> red: C188
last attempt's condition: the match's fingerprint only     -> red: C210
no condition on the candidates at all                      -> red: C199, C210
no settlement-evidence condition                           -> red: C193, C195
own match left out of its own evidence                     -> red: C193, C195
0005's never-pre-mark rules ignored                        -> red: C187, C188, C189, C199, C210
no `unverified` row ever pre-marked                        -> red: C187, C189, C190, C199, C210
`held_match` null where the match is not marked            -> red: C187, C188, C189, C190, C191, C192, C193, C197, C198, C199, C210
shared line held, as on an `approved` row                  -> red: C191
G2 accepts only `approved`                                 -> red: C187, C189, C190, C191, C192, C193, C197, C198, C199, C210
no L4 for the row's match                                  -> red: C191, C195
no L4 for the row's own write                              -> red: C196
L4 extended to a `search` match                            -> red: C194
R5: an unchanged save moves the judgement                  -> red: C192
R5: `-` ends coverage on a named row                       -> red: C192
R5: `u` written beside a named line                        -> red: C192
```

### The gate: `engine/nox.sh gate`, result lines

Check's own run writes the full log to `gate-logs/C4-ci.log`.

```
start 05:06:23 v1.md blob f7812c292362cd01ecd52fd567920b6456f414d4
nox > Session gate was successful.
84 files already formatted
nox > Session fmt was successful.
All checks passed!
nox > Session lint was successful.
Success: no issues found in 83 source files
nox > Session types was successful in a second.
================ 3196 passed, 15 deselected in 93.22s (0:01:33) ================
nox > Session test-3.14 was successful in 2 minutes.
check_licences: 14 distributions, 3 by reviewed exception, 0 problems
nox > Session licences-3.14 was successful in 6 seconds.
nox > Session typos was successful.
lint_docs: OK (7 ADR(s) checked)
docs_links: 186 relative links in 44 Markdown files, 0 broken
adr_index: 7 ADRs, 0 problems
nox > Session docs was successful in a second.
nox > Ran 8 sessions in 2 minutes:
nox > * gate: success
nox > * fmt: success
nox > * lint: success
nox > * types: success, took a second
nox > * test-3.14: success, took 2 minutes
nox > * licences-3.14: success, took 6 seconds
nox > * typos: success
nox > * docs: success, took a second
gate exit 0
end 05:08:09 v1.md blob f7812c292362cd01ecd52fd567920b6456f414d4
```
