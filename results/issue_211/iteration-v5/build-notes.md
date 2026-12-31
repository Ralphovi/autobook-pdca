# Build notes: issue 211, `unverified` rows in the review file

For the human at sign-off. "BASE" is `3e067b0`. `v1.md` is
`docs/design/specs/review-file/v1.md`, the only file changed (+235 −40, documentation only).

## What the patch does

BASE left it open, in three places, what `review-file` writes on the lines of an `unverified` row.
The spec now says it, in a new R4 rule, *Pre-marking an `unverified` row* (patched `v1.md:1055-1122`).
The row line is always `?`. The rest follows R4's three branches:

| How the row's lines show the matched entry | Marks | `held_match` | Saved unchanged | Saved without the row |
|---|---|---|---|---|
| One line, alone, and all four conditions hold | `m` on it, `-` elsewhere, and a comment that clearing the `m` records nothing | the line, `chosen` | `match`, Same `yes` | `omitted` |
| One line, alone, but a condition fails ("named, not marked") | `-` on every line, no comment | the line, `chosen` | `keep` | `omitted` |
| One line, shared with an identical entry | `-` on it | `null` | `keep` | `omitted` |
| No line, or several | `-` on any line that shows it | `null` | `keep` | `omitted` |

The four conditions for the `m`:

1. The row still has the revision at which its approval was recorded.
2. The entry still has the fingerprint that approval recorded.
3. The row has no settlement evidence.
4. No existing rule already bars a pre-mark.

In the table's second row, an `m` the user types on the named line is legal also under the offer
`no_chosen_match`. That is the fresh reapproval BASE could not reach.

The other changes:

- **G2** accepts a re-asserted match on a row that is `approved` or `unverified`.
- **L4** is a new live check: `u` on the row's own entry refuses the file.
- **R5** says that an unchanged save of a "named, not marked" row moves no judgement.
- **E4** gains the row `5e6f70` and the reviews U2 and U3. There are 13 new cases, C187 to C199.

No outcome in the decide table changed.

## Decisions to confirm

1. **Pre-marking `unverified` rows at all.** No rule of 0005 grants this `m`; the brief leaves it to
   you. Open question 33 records it.
   - The alternative is the "unmarked path only" version. It loses no data, because a row left out of
     the file keeps its match, claim and state (`0005:1763-1765`).
   - It would remove the 29 lines of R4 that hold the conditions, R12's list item and wording row,
     E4's 14 lines on U2, case C189, and the U2 parts of C46, C177, C187, C188, C190, C198 and C199.
     The brief routes that as `iterate-plan`.

2. **Condition 2 is not in the brief.** I added it.
   - An entry Autobook created keeps its `autobook-id` when the user edits it, and the edit gives the
     row no new revision. With the brief's three clauses alone, saving the file unchanged would
     approve the edited entry, which the user never approved.
   - `0005:1560-1563` binds a chosen match to the fingerprint the review showed, in `resolve` too.
   - The brief says "only where all of these hold", so a stricter rule fits it. BASE does pre-mark
     such an entry on an `approved` row; I left that alone.
   - To drop it: 4 lines in R4, the variant at the end of C199, and one sentence of question 33.

3. **`1c3e5a` is not marked in U2, although U1 approved it.** Its account is multi-currency.
   - BASE's question 12 reads 0005 §7's "no line is pre-marked" as being about `a`, so an `approved`
     row there does get its `m` (F7, C24). The brief lists that rule (`0005:1332-1333`) among the
     exclusions that must stay, so on `unverified` rows it bars the `m` as well.
   - The alternative would take one clause in R4, four lines in U2's block, a sentence each in E4 and
     question 33, and new outcomes for C187 and C189.

4. **An account with no settlement screen counts as "no evidence".** Otherwise `5e6f70` could never be
   marked. On a settlement account the matched entry is itself evidence (unless it is an S1 trade entry
   as Autobook wrote it), so rows there are in practice never pre-marked.

5. **A match that shares its line is not "held"** (resolution 3 allows extending the held match or
   stating the difference; I stated the difference).
   - A held match also decodes as `match` when the file leaves the row out. For an `unverified` row
     that would be a default that reapproves, over a candidate set with the copy in it.
   - It would also have changed stage 1, R12's held wording, G2's departure from §8.2 and question 31,
     all outside the brief's (C).

6. **`u` on the row's own entry refuses the whole file** rather than being ignored (resolution 4). L4
   covers the named line, the shared line, and the entry the row itself wrote.

7. **An unmarked row does not tell the user which line holds its match.** In U1, M and N look alike. A
   wrong `m` is refused, not recorded (C177), but the user has to remember the choice. The brief allows
   one new comment only, so I added none. I suggest a follow-up issue.

## Changed prose, with its BASE line

| BASE line | Patched line | Change |
|---|---|---|
| `:437` R2, *Indistinguishable candidates* | `:437-440` | sentence added: an `unverified` row's `chosen` match on a shared line takes neither `m` nor `u`, and `held_match` is `null` |
| `:564` R3, `held_match` | `:567` | "or, on an `unverified` row, names without marking it (R4)"; the `null` list gains an `unverified` row's `chosen` match on a shared line |
| `:729` R4, *Order of the checks* | `:732` | "the live checks L1 and L4" |
| `:839-841` R4, *Live check* | `:842-845` | heading and sentence in the plural; "or the row's live state"; L2 and L3 named as withdrawn and not reused |
| after `:851` | `:856-869` | new check **L4** (L1's text is unchanged) |
| `:935-941` G2, the re-assertion sentences | `:953-960` | "`approved` or `unverified`"; "pre-marked or named without marking it (R4)"; "typed again" is now "typed" |
| `:1031-1034` R4, end of *Pre-marking on a re-review* | `:1050-1053` | the deferral to this issue is replaced by "the next rule says when it pre-marks an `unverified` row" |
| before `:1036` | `:1055-1122` | new rule *Pre-marking an `unverified` row* |
| `:1064` R4, *A match held, not marked* | `:1152-1153` | sentence added: the match of an `unverified` row is never held |
| `:1101` R5, *Syntax* | `:1190-1191` | sentence added: `u` on an `unverified` row's own entry aborts (L4) |
| after `:1148` R5, *Keeping and replacing it* | `:1239-1242` | sentence added: where `review-file` writes `-` under an `unverified` row it does not pre-mark |
| `:1162-1164` | `:1256-1258` | "pre-marked, named without marking it, or holds": a `-` there ends no coverage |
| `:1168` | `:1262-1263` | "a review that does none of the three", with the `unverified` example |
| after `:1177` | `:1273-1278` | resolution 2: an unchanged save with no decision on the row records nothing; `m` and `x` keep the table's outcome |
| `:1602` R12, list | `:1703-1705` | new item 7; the old item 7 is now 8 |
| after `:1628` R12, wordings | `:1732` | new row, marked "not built yet" |
| `:1770-1771` *Conformance* | `:1874-1876` | "C170 to C199"; the cases of L4 and of the pre-mark are named |
| after `:1987` E4 | `:2093-2099` | the row `5e6f70` |
| `:2002-2004` E4, note on U1 | `:2114-2118` | names M and N, says why U1 marks nothing; the deferral is gone |
| after `:2011` E4, U1's block | `:2126-2128` | three `5e6f70` lines |
| after `:2018` E4 | `:2136-2163` | U2 and U3 |
| `:2020` E4 | `:2165-2166` | a case that saves U2 or U3 starts from the state in which that review is written |
| `:2192` C13 | `:2338` | only the parenthesis with the deferral removed |
| `:2220`, `:2221`, `:2320` C45, C46, C177 | `:2366`, `:2367`, `:2466` | the halves #210 left; the BASE text of each is kept |
| after `:2322` | `:2469-2481` | C187 to C199 |
| after `:2589` | `:2749-2768` | open question 33 |
| `:2657` | `:2836-2837` | the list's introduction names what questions 51 and 52 wait for |
| after `:2728` | `:2909-2923` | open questions 51 and 52 |
| after `:2787` | `:2983` | link `[s183]`, for 0005 §18.3 |
| `:2803` | removed | link `[i211]` |

Every section not in this table is byte-identical to BASE. That includes *Conventions*, R1, R6 to R11,
R13, G1, G3 and C220 to C226.

**Two of the brief's citations name the wrong BASE line. I followed the anchor:**

- The withdrawal of C145 is at `:1767-1769`, not `:1772-1773`.
- "C220's first file has no required outcome" is at `:1772-1773`, not `:1777-1778`.

## Decide-table rows touched

Only the *Cases* column changed.

| BASE line | Row (all Status `unverified`) | Cases added |
|---|---|---|
| `:820` | `keep`, `omitted`, not edited | C188, C189, C191, C192, C193, C194, C196, C199 |
| `:824` | `reject` | C192, C195 |
| `:827` | `chosen`, `match`, Same `yes` | C46, C189, C190, C192, C193, C197, C198, C199 |
| `:829` | `create`, `confirm`, Same `no` | C198 |

## New cases and what each covers

| Case | Covers |
|---|---|
| C187 | (S) pre-mark condition and E4's U2: U1 marks nothing (new revision), U2 marks M with the comment, `1c3e5a` stays unmarked; the `held_match` records |
| C188 | (S) U2's re-proposed variant left unmarked; an old U2 is refused with exit 3 |
| C189 | (S) G2 accepts an `unverified` row; `apply --from` books none of these rows (invariant) |
| C190 | (S) the typed reapproval after a re-proposal, then marked again |
| C191 | resolution 3, `chosen` on a shared line; resolution 2, "nothing recorded"; a judgement on another line beside it |
| C192 | resolution 2: an unchanged save moves no judgement, while a typed `m` and an `x` keep their outcomes |
| C193 | resolution 1 and (S) U2's evidence variant: a row not proposed again, with evidence, left unmarked |
| C194 | resolution 3, `search` on a shared line, through a second render and an unchanged save |
| C195 | resolution 5 (`x` alone is in the setup) and (S) `u` on the held line |
| C196 | resolution 4: `u` on the entry a create wrote |
| C197 | (S) the fresh reapproval: `m` typed on `5e6f70`'s named line, Same `yes` |
| C198 | (S) the illegal `a` on `5e6f70` against its legal typed `m` |
| C199 | R4's branch *Not shown as the match*, and condition 2 (decision 2 above) |
| C45, C46, C177 | (S) the halves #210 left |
| Question 52 | resolution 6: left open, with no case; G1's text is unchanged |

## Red to green

| Check | BASE | Patched |
|---|---|---|
| (P) deferrals to this issue | 4 | 0 |
| (D) new cases | 0 | 13 |
| `5e6f70` in the file | 0 lines | present, with a decoding for `m` on its named line (C197) |
| (T), (K), (R), (8), gate | pass | pass (green only) |

## Refuting my own evidence

- **(a) Genuine red?** Yes for (P) and (D): run on the BASE text, which is the file with the patch
  reverted, they print 4 and 0. The other checks pass on both sides and only show that nothing broke.
- **(b) Production path?** There is no production code in this patch. The checks read the shipped file
  itself, not a copy. **None of them can tell whether a rule says the right thing.** That rests on the
  review.
- **(c) Is the fault in the fixture?** The cases contain each failing element: the re-proposal (C188),
  the evidence (C193), the identical copy (C191, C194), the edited entry (C199) and the wrong `u`
  (C195, C196). They are written cases; nothing executes them yet.

**No test is shipped**, as the brief says (docs only, C4-verify UNVERIFIABLE). A test here could only
restate the document. To validate by hand, follow E4: U1 with `m` on M and X, then U2, then C188 and C193.

## Not in this patch

- **The code does not follow these rules yet.** `src/autobook/pipeline/review_file.py:373-374` treats
  `approved` and `unverified` rows alike, so it still writes the held form for a shared line, and it
  knows none of the four conditions or the new comment. `decide.py` has no L4. Today `decide` refuses
  every decision on a candidate line (`src/autobook/pipeline/decide.py:641-646`), so no user meets the
  difference yet. The brief makes this a separate implementation issue.
- Decision 7's follow-up: show the user which line holds an unmarked row's match.

## Commit readiness

- The repository has no Markdown formatter. Prose is wrapped at 79 columns like BASE;
  `git diff --check` is clean.
- `patch.diff` applies to BASE (`git apply --check --cached`) and holds `v1.md` only.
- The commit hook's own scan command, `gitleaks stdin --no-banner --redact --ignore-gitleaks-allow`,
  finds no leaks in the file. I ran it with the installed gitleaks 8.21.2; the hook pins 8.30.1.
- All fixtures are synthetic. No external dependency was missing.

## Check outputs

`$H` is the harness root, `$V` is `v1.md`, `$Z` is 0005. The gate and every check ran on the text in
`patch.diff` (blob `19fb664`).

### BASE (`3e067b0`)

```
(T) python3 -I $H/results/issue_199/check-decision-table.py BASE
32 rows, 3360 cells: 0 uncovered, 0 with more than one outcome
exit 0
(K) python3 -I $H/results/issue_203/check-pinned-cells.py --pins-from $H/results/issue_211/brief.md BASE
(all 11 pins "ok", the same lines as below)
11 pins, 0 failing
exit 0
(R) python3 -I $H/results/issue_199/check-table-ownership.py --diff BASE BASE --own Status=unverified
diff: 3360 cells, 560 owned (0 changed), 0 problems
exit 0
(8) python3 -I $H/results/issue_198/check-0005-anchors.py BASE $Z
14 fragments, 0 unresolved
exit 0
(P) deferral grep: 4
(P) #215's grep: 3
(P2) #215's awk: 0
(D) 0
```

### Patched

```
(T) python3 -I $H/results/issue_199/check-decision-table.py $V
32 rows, 3360 cells: 0 uncovered, 0 with more than one outcome
exit 0

(K) python3 -I $H/results/issue_203/check-pinned-cells.py --pins-from $H/results/issue_211/brief.md $V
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

(R) python3 -I $H/results/issue_199/check-table-ownership.py --diff BASE $V --own Status=unverified
diff: 3360 cells, 560 owned (0 changed), 0 problems
exit 0
(R) the same with --own Status=pending
diff: 3360 cells, 560 owned (0 changed), 0 problems
exit 0

(8) python3 -I $H/results/issue_198/check-0005-anchors.py $V $Z
15 fragments, 0 unresolved
exit 0

(P) deferral grep: 0
(P) #215's grep: 3
(P2) #215's awk: 0
(P) withdrawn case IDs that have a table row: 0
(D) 13
git diff --check: clean
```

### (6) `engine/nox.sh gate`, on the final text

```
================ 3196 passed, 15 deselected in 87.45s (0:01:27) ================
check_licences: 14 distributions, 3 by reviewed exception, 0 problems
nox > Session typos was successful.
lint_docs: OK (7 ADR(s) checked)
Ran 6 tests in 1.682s
OK
docs_links: 186 relative links in 44 Markdown files, 0 broken
adr_index: 7 ADRs, 0 problems
nox > Ran 8 sessions in 2 minutes:
nox > * gate: success
nox > * fmt: success
nox > * lint: success
nox > * types: success, took a second
nox > * test-3.14: success, took a minute
nox > * licences-3.14: success, took 6 seconds
nox > * typos: success
nox > * docs: success, took a second
gate exit 0
```
