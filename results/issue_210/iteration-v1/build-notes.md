# Build notes: issue 210 (R4 `unverified` cells, G1, E4)

Target: `docs/design/specs/review-file/v1.md` only, against `956a92c` (stack-base-tip;
`$PDCA_VERIFY_BASE` was not set). `patch.diff` is a plain diff on that commit.

## Precondition

`check-table-ownership.py --interim BASE --own Status=unverified` exits 1 with 112
problems. The script prints only 25 of them, so I recounted all 3360 cells with its own
`cell_outcomes`: every one of the 112 is `Status=unverified, Match=repaired` (#204's
`unreachable` row), and all 448 other `unverified` cells are interim. That is the exact
set the human ruled is not a stop, so Do proceeded.

## What the change does

- Replaces the 4 interim rows (`v1.md:844-847` on BASE) with 18 `unverified` rows
  (patched `v1.md:842-859`). `repaired` stays covered by #204's `unreachable` row.
- Adds G1 (patched `:928`), R6's `unverified` paragraph, E4 (`:1456`), cases C44-C48 and
  C170-C186, rewrites C13, adds Open question 33 (`:2161`) and the `[s182]`, `[i211]`
  links.

## (S3) item to case

| Item | Cases |
|---|---|
| Reapproval, Same=yes, not orphaned | C45 (create, confirm, chosen match), C179, C13 |
| Orphaned, offer `other`, confirm/match | C180 |
| `reject` then G1 | C47, C170-C172, C13, C173 |
| `skip` no-op | C46, C13 |
| `keep`/`omitted` no-op | C44, C46, C13 |
| Create with `m`, exit 5 | C13; Open question 33 |
| `match`/`confirm` Same=no | C177, C185 |
| Orphan rebind, stays `unverified` | C181 (then C182-C186) |
| (e) Edited=yes | C171, C174, C175, C176 |
| G1 F1 / F2 | C47 / C48 |
| C141 analogue | C171 |

The brief's F1/F2 are C47's file and the second review `V` of C48. I did not call them
F1/F2 in the spec: E6 already uses F1 to F10, and C13 (also a case of R4) uses F1.

## (A) amendments

1. A6's pointer: BASE `v1.md:679` **already reads** "This rule does not apply to an
   `unverified` or `applied` row, ... R4 decides those rows." No edit; R3 is untouched.
2. C13 rewritten as a real case (BASE `:1601`).
3. The interim Open question is removed (BASE `:2096-2101`).
4. "and an `applied` row is never booked again" is dropped with the old keep/omitted row
   (BASE `:844`).

## (C) every changed sentence, with its BASE line

| BASE line | Change |
|---|---|
| `:41-43` | deferral paragraph in *Scope* deleted |
| `:721-724` | precedence paragraph names G1, and one added sentence on G1's override |
| `:787-790` | *Edited* definition widened for `unverified` |
| `:793-795` | "interim" sentence deleted (*Table format* note) |
| `:844-847` | interim table rows replaced |
| after `:915` | G1 added before G2 (G2 and G3 text unchanged) |
| `:999` | deferral re-pointed from #205 to #211 |
| `:1177-1178` | R6 `unverified` paragraph written |
| `:1241-1243` | *Conformance* case ranges |
| after `:1427` | E4 added |
| `:1601` | C13 |
| after `:1631`, `:1752` | C44-C48, C170-C186 |
| after `:2063` | Open question 33 |
| `:2096-2101` | interim Open question deleted |
| `:2124`, `:2134-2135` | `[s182]` added, `[i205]` removed, `[i211]` added |

`docs/design/specs/README.md` is byte-identical to BASE. R1, R2, R3, R5, *Conventions*,
G2, G3, every other case and every table row outside `unverified` are unchanged.

## (P) references to #211 (patched lines)

- `:1024` R4's pre-mark deferral (BASE `:999`)
- `:1486` E4's note on the block
- `:1676` C13's parenthetical
- `:2237` link definition

The BASE deferrals to #205 found by text matched the brief's list. There was no other one.

## Choices beyond what the brief pins (please check these at sign-off)

These are judgement cells. No checker proves them.

1. **Create with Same=no and no typed edit: exit 5** (BASE has no rule; K4 pins only
   match/confirm). Reason: 0005 §10.4 leaves "which destination then governs" to the
   recovery spec, so v1 reapproves only what the row holds. Consequence: if a review ever
   shows an `unverified` create a destination other than the stored one, typing the old
   one back is also an edit (exit 5), and only `x` remains. #211 (what the row line shows)
   or the recovery spec should keep the shown destination equal to the stored one.
2. **L1 on a reapproval:** a row L1 queues or leaves out records nothing (C46 variant).
   BASE's L1 text says the table's create rows must say what such a row records.
3. **`m` on the row's own match under offer `orphan`, orphan since gone: `no-op`**
   (parent decision (b)). I used the same outcome for `search`/`chosen`, where the cell is
   close to unreachable, rather than argue unreachability.
4. **Own orphaned entry re-marked (Same=yes, orphaned): exit 5 for `search`/`chosen` too**,
   as BASE's `approved` row does. v4 called `search`/`chosen` unreachable there.
5. **G1 also reaches a group member its review does not list.** The brief says "every
   unresolved row ... an omitted one included". Leaving out an unlisted one would break
   "never one alone". No case: I found no clean way to reach it in S1.
6. **"Unresolved" is defined as still `unverified`**, so a `pending` row that shares
   candidates with a member (e.g. `c9e2d5` beside `d3f1a8` in C13) is not swept in.
7. **E4's group** is two same-amount creates that hold each other, not v4's trade line plus
   fee line. Whether an S1 trade line and its fee line count as "a trade with its
   settlement rows" is arguable; mutual holds are plainly in 0005 §10.4. This also keeps
   the settlement-screen self-entry question (#211's) out of E4. `5e6f70` (v4) is dropped:
   its `m` needs `held_match`, which is #211's.
8. **E4 states no `held_match`** (as the brief says). C45's confirm and C178/C179 rely on
   R1's existing rule that every `search` match standing alone on a line is recorded.

Note for #211: G2's re-assertion text still says `approved` only. E4's U1 pre-marks
nothing, so C45's typed `m` is not a re-assertion. A #211 rule that records `held_match`
for an unmarked `unverified` row must widen G2 with it, or C45 flips to exit 5.

R3's last sentences ("An edit between two accounts that are not the user's own ... `a` is
recorded as usual") sit inside the rule that R3 says does not apply to `unverified` rows,
so the widened *Edited* definition does not contradict it. R3 is frozen by (C).

## Ruled out

- Pasting v4's hunks: they carry #211's G1 sentences about pre-marked `m`, C193/C194 and
  the G2 widening.
- Citing Open question 33 from the keep/omitted row: the brief says that row cites §10.3
  only.
- An S2 group case: out of scope (#211, finding 6).

## Refuting the evidence

There is no test file: the change is prose, and C4-verify is UNVERIFIABLE, as the brief
says.

- **(a) Genuine red?** Yes for what the checkers cover. With BASE's file in place of the
  patched one: (R) exits 1 with 448 problems, (K) fails 5 of 9 pins, and the (P) grep is
  16. Patched: 0, 0 and 0. Output below.
- **(b) Production path?** Yes in that the checkers parse the real spec file, not a copy
  of the table. They prove partition, ownership and nine cells only. G1, E4, the other
  owned cells and every case outcome are **checked by review only**.
- **(c) Fixture includes the fault?** E4 contains the group (`0b1c2d`, `2d4f6a`) that G1
  must reject together, and C47, C48, C170-C172 exercise it. Nothing executes these cases
  until #194 implements them. There is no S2 group fixture, by scope.

## Gates

`nox -s gate` passed on the final file (fmt, lint, types, tests 2141 passed / 1 skipped
(no gnucash), licences, typos, docs incl. 0 broken links). `pre-commit run --files` on the
changed file passed. Nothing was committed or pushed.

`base-v1.md` and `precondition-check.txt` in this bundle are my scratch copies (BASE's spec,
and the precondition output).

## Checker outputs

```
$ check-table-ownership.py --interim BASE --own Status=unverified  (precondition, on BASE 956a92c)
interim: 3360 cells, 560 deferred to later children, 112 problems
  owned-by-a-later-child cell is not interim (line 860): Status=unverified, Match=repaired, Orphaned=yes, Offer=orphan, Decision=keep, Same=yes, Edited=yes
  owned-by-a-later-child cell is not interim (line 860): Status=unverified, Match=repaired, Orphaned=yes, Offer=orphan, Decision=keep, Same=yes, Edited=no
  owned-by-a-later-child cell is not interim (line 860): Status=unverified, Match=repaired, Orphaned=yes, Offer=orphan, Decision=keep, Same=no, Edited=yes
  owned-by-a-later-child cell is not interim (line 860): Status=unverified, Match=repaired, Orphaned=yes, Offer=orphan, Decision=keep, Same=no, Edited=no
  owned-by-a-later-child cell is not interim (line 860): Status=unverified, Match=repaired, Orphaned=yes, Offer=orphan, Decision=omitted, Same=yes, Edited=yes
  owned-by-a-later-child cell is not interim (line 860): Status=unverified, Match=repaired, Orphaned=yes, Offer=orphan, Decision=omitted, Same=yes, Edited=no
  owned-by-a-later-child cell is not interim (line 860): Status=unverified, Match=repaired, Orphaned=yes, Offer=orphan, Decision=omitted, Same=no, Edited=yes
  owned-by-a-later-child cell is not interim (line 860): Status=unverified, Match=repaired, Orphaned=yes, Offer=orphan, Decision=omitted, Same=no, Edited=no
  owned-by-a-later-child cell is not interim (line 860): Status=unverified, Match=repaired, Orphaned=yes, Offer=orphan, Decision=create, Same=yes, Edited=yes
  owned-by-a-later-child cell is not interim (line 860): Status=unverified, Match=repaired, Orphaned=yes, Offer=orphan, Decision=create, Same=yes, Edited=no
  owned-by-a-later-child cell is not interim (line 860): Status=unverified, Match=repaired, Orphaned=yes, Offer=orphan, Decision=create, Same=no, Edited=yes
  owned-by-a-later-child cell is not interim (line 860): Status=unverified, Match=repaired, Orphaned=yes, Offer=orphan, Decision=create, Same=no, Edited=no
  owned-by-a-later-child cell is not interim (line 860): Status=unverified, Match=repaired, Orphaned=yes, Offer=orphan, Decision=confirm, Same=yes, Edited=yes
  owned-by-a-later-child cell is not interim (line 860): Status=unverified, Match=repaired, Orphaned=yes, Offer=orphan, Decision=confirm, Same=yes, Edited=no
  owned-by-a-later-child cell is not interim (line 860): Status=unverified, Match=repaired, Orphaned=yes, Offer=orphan, Decision=confirm, Same=no, Edited=yes
  owned-by-a-later-child cell is not interim (line 860): Status=unverified, Match=repaired, Orphaned=yes, Offer=orphan, Decision=confirm, Same=no, Edited=no
  owned-by-a-later-child cell is not interim (line 860): Status=unverified, Match=repaired, Orphaned=yes, Offer=orphan, Decision=match, Same=yes, Edited=yes
  owned-by-a-later-child cell is not interim (line 860): Status=unverified, Match=repaired, Orphaned=yes, Offer=orphan, Decision=match, Same=yes, Edited=no
  owned-by-a-later-child cell is not interim (line 860): Status=unverified, Match=repaired, Orphaned=yes, Offer=orphan, Decision=match, Same=no, Edited=yes
  owned-by-a-later-child cell is not interim (line 860): Status=unverified, Match=repaired, Orphaned=yes, Offer=orphan, Decision=match, Same=no, Edited=no
  owned-by-a-later-child cell is not interim (line 860): Status=unverified, Match=repaired, Orphaned=yes, Offer=orphan, Decision=skip, Same=yes, Edited=yes
  owned-by-a-later-child cell is not interim (line 860): Status=unverified, Match=repaired, Orphaned=yes, Offer=orphan, Decision=skip, Same=yes, Edited=no
  owned-by-a-later-child cell is not interim (line 860): Status=unverified, Match=repaired, Orphaned=yes, Offer=orphan, Decision=skip, Same=no, Edited=yes
  owned-by-a-later-child cell is not interim (line 860): Status=unverified, Match=repaired, Orphaned=yes, Offer=orphan, Decision=skip, Same=no, Edited=no
  owned-by-a-later-child cell is not interim (line 860): Status=unverified, Match=repaired, Orphaned=yes, Offer=orphan, Decision=reject, Same=yes, Edited=yes
  … and 87 more

$ python3 -I results/issue_199/check-decision-table.py /home/eddie/development/autobook/autobook.pdca-wt-l0/docs/design/specs/review-file/v1.md
77 rows, 3360 cells: 0 uncovered, 0 with more than one outcome
exit 0

$ python3 -I results/issue_199/check-table-ownership.py --diff /home/eddie/development/autobook/autobook-pdca/results/issue_210/base-v1.md /home/eddie/development/autobook/autobook.pdca-wt-l0/docs/design/specs/review-file/v1.md --own Status=unverified
diff: 3360 cells, 560 owned (448 changed), 0 problems
exit 0

$ python3 -I results/issue_203/check-pinned-cells.py --pins-from results/issue_205/brief.md /home/eddie/development/autobook/autobook.pdca-wt-l0/docs/design/specs/review-file/v1.md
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
exit 0

$ python3 -I results/issue_198/check-0005-anchors.py /home/eddie/development/autobook/autobook.pdca-wt-l0/docs/design/specs/review-file/v1.md /home/eddie/development/autobook/autobook.pdca-wt-l0/docs/design/proposals/draft/0005-beancount-ledger.md
14 fragments, 0 unresolved
exit 0

$ python3 -I results/issue_199/check-table-ownership.py --diff /home/eddie/development/autobook/autobook-pdca/results/issue_210/base-v1.md /home/eddie/development/autobook/autobook-pdca/results/issue_210/base-v1.md --own Status=unverified
diff: 3360 cells, 560 owned (0 changed), 448 problems
  owned cell still interim (line 844): Status=unverified, Match=none, Orphaned=yes, Offer=orphan, Decision=keep, Same=yes, Edited=yes
  owned cell still interim (line 844): Status=unverified, Match=none, Orphaned=yes, Offer=orphan, Decision=keep, Same=yes, Edited=no
  owned cell still interim (line 844): Status=unverified, Match=none, Orphaned=yes, Offer=orphan, Decision=keep, Same=no, Edited=yes
  owned cell still interim (line 844): Status=unverified, Match=none, Orphaned=yes, Offer=orphan, Decision=keep, Same=no, Edited=no
  owned cell still interim (line 844): Status=unverified, Match=none, Orphaned=yes, Offer=orphan, Decision=omitted, Same=yes, Edited=yes
  owned cell still interim (line 844): Status=unverified, Match=none, Orphaned=yes, Offer=orphan, Decision=omitted, Same=yes, Edited=no
  owned cell still interim (line 844): Status=unverified, Match=none, Orphaned=yes, Offer=orphan, Decision=omitted, Same=no, Edited=yes
  owned cell still interim (line 844): Status=unverified, Match=none, Orphaned=yes, Offer=orphan, Decision=omitted, Same=no, Edited=no
  owned cell still interim (line 847): Status=unverified, Match=none, Orphaned=yes, Offer=orphan, Decision=create, Same=yes, Edited=yes
  owned cell still interim (line 847): Status=unverified, Match=none, Orphaned=yes, Offer=orphan, Decision=create, Same=yes, Edited=no
  owned cell still interim (line 847): Status=unverified, Match=none, Orphaned=yes, Offer=orphan, Decision=create, Same=no, Edited=yes
  owned cell still interim (line 847): Status=unverified, Match=none, Orphaned=yes, Offer=orphan, Decision=create, Same=no, Edited=no
  owned cell still interim (line 847): Status=unverified, Match=none, Orphaned=yes, Offer=orphan, Decision=confirm, Same=yes, Edited=yes
  owned cell still interim (line 847): Status=unverified, Match=none, Orphaned=yes, Offer=orphan, Decision=confirm, Same=yes, Edited=no
  owned cell still interim (line 847): Status=unverified, Match=none, Orphaned=yes, Offer=orphan, Decision=confirm, Same=no, Edited=yes
  owned cell still interim (line 847): Status=unverified, Match=none, Orphaned=yes, Offer=orphan, Decision=confirm, Same=no, Edited=no
  owned cell still interim (line 847): Status=unverified, Match=none, Orphaned=yes, Offer=orphan, Decision=match, Same=yes, Edited=yes
  owned cell still interim (line 847): Status=unverified, Match=none, Orphaned=yes, Offer=orphan, Decision=match, Same=yes, Edited=no
  owned cell still interim (line 847): Status=unverified, Match=none, Orphaned=yes, Offer=orphan, Decision=match, Same=no, Edited=yes
  owned cell still interim (line 847): Status=unverified, Match=none, Orphaned=yes, Offer=orphan, Decision=match, Same=no, Edited=no
  owned cell still interim (line 846): Status=unverified, Match=none, Orphaned=yes, Offer=orphan, Decision=skip, Same=yes, Edited=yes
  owned cell still interim (line 846): Status=unverified, Match=none, Orphaned=yes, Offer=orphan, Decision=skip, Same=yes, Edited=no
  owned cell still interim (line 846): Status=unverified, Match=none, Orphaned=yes, Offer=orphan, Decision=skip, Same=no, Edited=yes
  owned cell still interim (line 846): Status=unverified, Match=none, Orphaned=yes, Offer=orphan, Decision=skip, Same=no, Edited=no
  owned cell still interim (line 847): Status=unverified, Match=none, Orphaned=yes, Offer=orphan, Decision=reject, Same=yes, Edited=yes
  … and 423 more
exit 1

$ python3 -I results/issue_203/check-pinned-cells.py --pins-from results/issue_205/brief.md /home/eddie/development/autobook/autobook-pdca/results/issue_210/base-v1.md
FAIL `pin: Status=unverified; Match=none,search,chosen,rebound; Edited=yes; Decision=reject => record`  (32 cells, 32 wrong)
        {'Status': 'unverified', 'Match': 'chosen', 'Orphaned': 'no', 'Offer': 'orphan', 'Decision': 'reject', 'Same': 'no', 'Edited': 'yes'} -> line 847: "exit 5 — interim: R6's part on unverified rows decides these ([#205][i205])"
        {'Status': 'unverified', 'Match': 'chosen', 'Orphaned': 'no', 'Offer': 'orphan', 'Decision': 'reject', 'Same': 'yes', 'Edited': 'yes'} -> line 847: "exit 5 — interim: R6's part on unverified rows decides these ([#205][i205])"
        {'Status': 'unverified', 'Match': 'chosen', 'Orphaned': 'no', 'Offer': 'other', 'Decision': 'reject', 'Same': 'no', 'Edited': 'yes'} -> line 847: "exit 5 — interim: R6's part on unverified rows decides these ([#205][i205])"
        {'Status': 'unverified', 'Match': 'chosen', 'Orphaned': 'no', 'Offer': 'other', 'Decision': 'reject', 'Same': 'yes', 'Edited': 'yes'} -> line 847: "exit 5 — interim: R6's part on unverified rows decides these ([#205][i205])"
        {'Status': 'unverified', 'Match': 'chosen', 'Orphaned': 'yes', 'Offer': 'orphan', 'Decision': 'reject', 'Same': 'no', 'Edited': 'yes'} -> line 847: "exit 5 — interim: R6's part on unverified rows decides these ([#205][i205])"
FAIL `pin: Status=unverified; Match=none,search,chosen,rebound; Offer=other; Edited=yes; Decision=create,confirm,match,skip,keep => exit 5`  (80 cells, 32 wrong)
        {'Status': 'unverified', 'Match': 'chosen', 'Orphaned': 'no', 'Offer': 'other', 'Decision': 'keep', 'Same': 'no', 'Edited': 'yes'} -> line 844: 'no-op — interim: an unverified row the file omits keeps its match, its claim and its state'
        {'Status': 'unverified', 'Match': 'chosen', 'Orphaned': 'no', 'Offer': 'other', 'Decision': 'keep', 'Same': 'yes', 'Edited': 'yes'} -> line 844: 'no-op — interim: an unverified row the file omits keeps its match, its claim and its state'
        {'Status': 'unverified', 'Match': 'chosen', 'Orphaned': 'no', 'Offer': 'other', 'Decision': 'skip', 'Same': 'no', 'Edited': 'yes'} -> line 845: 'no-op — interim: s on an unverified row keeps its state and claim ([§10.3][s103])'
        {'Status': 'unverified', 'Match': 'chosen', 'Orphaned': 'no', 'Offer': 'other', 'Decision': 'skip', 'Same': 'yes', 'Edited': 'yes'} -> line 845: 'no-op — interim: s on an unverified row keeps its state and claim ([§10.3][s103])'
        {'Status': 'unverified', 'Match': 'chosen', 'Orphaned': 'yes', 'Offer': 'other', 'Decision': 'keep', 'Same': 'no', 'Edited': 'yes'} -> line 844: 'no-op — interim: an unverified row the file omits keeps its match, its claim and its state'
ok   `pin: Status=unverified; Match=none,search,chosen,rebound; Offer=other; Edited=no; Decision=skip,keep,omitted => no-op`  (48 cells, 0 wrong)
FAIL `pin: Status=unverified; Match=none,search,chosen,rebound; Edited=no; Decision=reject => record`  (32 cells, 32 wrong)
        {'Status': 'unverified', 'Match': 'chosen', 'Orphaned': 'no', 'Offer': 'orphan', 'Decision': 'reject', 'Same': 'no', 'Edited': 'no'} -> line 847: "exit 5 — interim: R6's part on unverified rows decides these ([#205][i205])"
        {'Status': 'unverified', 'Match': 'chosen', 'Orphaned': 'no', 'Offer': 'orphan', 'Decision': 'reject', 'Same': 'yes', 'Edited': 'no'} -> line 847: "exit 5 — interim: R6's part on unverified rows decides these ([#205][i205])"
        {'Status': 'unverified', 'Match': 'chosen', 'Orphaned': 'no', 'Offer': 'other', 'Decision': 'reject', 'Same': 'no', 'Edited': 'no'} -> line 847: "exit 5 — interim: R6's part on unverified rows decides these ([#205][i205])"
        {'Status': 'unverified', 'Match': 'chosen', 'Orphaned': 'no', 'Offer': 'other', 'Decision': 'reject', 'Same': 'yes', 'Edited': 'no'} -> line 847: "exit 5 — interim: R6's part on unverified rows decides these ([#205][i205])"
        {'Status': 'unverified', 'Match': 'chosen', 'Orphaned': 'yes', 'Offer': 'orphan', 'Decision': 'reject', 'Same': 'no', 'Edited': 'no'} -> line 847: "exit 5 — interim: R6's part on unverified rows decides these ([#205][i205])"
ok   `pin: Status=unverified; Match=search,chosen,rebound; Orphaned=yes; Offer=other; Decision=confirm,match; Edited=no => exit 5`  (12 cells, 0 wrong)
ok   `pin: Status=unverified; Match=search,chosen,rebound; Orphaned=no; Offer=other; Decision=confirm,match; Same=no; Edited=no => exit 5`  (6 cells, 0 wrong)
FAIL `pin: Status=unverified; Match=search,chosen,rebound; Orphaned=no; Offer=other; Decision=confirm,match; Same=yes; Edited=no => record`  (6 cells, 6 wrong)
        {'Status': 'unverified', 'Match': 'chosen', 'Orphaned': 'no', 'Offer': 'other', 'Decision': 'confirm', 'Same': 'yes', 'Edited': 'no'} -> line 847: "exit 5 — interim: R6's part on unverified rows decides these ([#205][i205])"
        {'Status': 'unverified', 'Match': 'chosen', 'Orphaned': 'no', 'Offer': 'other', 'Decision': 'match', 'Same': 'yes', 'Edited': 'no'} -> line 847: "exit 5 — interim: R6's part on unverified rows decides these ([#205][i205])"
        {'Status': 'unverified', 'Match': 'rebound', 'Orphaned': 'no', 'Offer': 'other', 'Decision': 'confirm', 'Same': 'yes', 'Edited': 'no'} -> line 847: "exit 5 — interim: R6's part on unverified rows decides these ([#205][i205])"
        {'Status': 'unverified', 'Match': 'rebound', 'Orphaned': 'no', 'Offer': 'other', 'Decision': 'match', 'Same': 'yes', 'Edited': 'no'} -> line 847: "exit 5 — interim: R6's part on unverified rows decides these ([#205][i205])"
        {'Status': 'unverified', 'Match': 'search', 'Orphaned': 'no', 'Offer': 'other', 'Decision': 'confirm', 'Same': 'yes', 'Edited': 'no'} -> line 847: "exit 5 — interim: R6's part on unverified rows decides these ([#205][i205])"
ok   `pin: Status=unverified; Match=none; Orphaned=no; Offer=other; Decision=match; Same=no; Edited=no => exit 5`  (1 cells, 0 wrong)
FAIL `pin: Status=unverified; Match=none; Orphaned=no; Offer=other; Decision=create; Same=yes; Edited=no => record`  (1 cells, 1 wrong)
        {'Status': 'unverified', 'Match': 'none', 'Orphaned': 'no', 'Offer': 'other', 'Decision': 'create', 'Same': 'yes', 'Edited': 'no'} -> line 847: "exit 5 — interim: R6's part on unverified rows decides these ([#205][i205])"
9 pins, 5 failing
exit 1

$ (P) grep, patched
0
$ (P) grep, BASE
16
$ interim on table rows
0
$ #211 references
1024:#211
1024:[i211]
1486:#211
1486:[i211]
1676:#211
1676:[i211]
2237:[i211]
```
