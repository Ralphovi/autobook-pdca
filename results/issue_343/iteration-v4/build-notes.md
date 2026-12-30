# Build notes: issue 343, iteration 4

Withheld from the reviewer. Base `381c998`. Nothing under `src/` or `docs/` is changed: this is
a list, its comparison, new tests, and stricter asserts or fuller rows in six existing test
files.
`v1` is `docs/design/specs/review-file/v1.md`, `0005` is
`docs/design/proposals/draft/0005-beancount-ledger.md`.

## For the human (§6)

1. **NEEDS-HUMAN: file seven contradictions between the code and v1**, drafts A to F and I. They
   cover 42 parts, listed `defect`. The one that could book wrongly is E: `decide` takes an
   account typed over a trade line's `(none)`. I is new in this iteration.
2. **NEEDS-HUMAN: the previous split has no issue** (C352 to C357, and C353 inside C331).
   Draft G.
3. **NEEDS-HUMAN: file one issue for the 340 `untested` parts**, left over by the limit of
   60. Draft H. I ran each of them by hand against the unchanged code; none contradicts v1
   (*What I ran*). With the 42 `defect` parts they keep #344 waiting: 382 parts.
4. **How I counted to 60:** a part counts if it names a test, or a parameter of a test, that this
   change adds. That is exactly 60. To stay there I took out two working tests of iteration 3
   (C174 with C243, and C351).
   *Not counted:* older tests that this change made stricter where they stand, by an assert, a
   row, or the line and the whole message. 140 parts name one of 44 such
   tests. I measured which of them needed it: for 33 parts in 29 cases, a broken
   variant of the code got past the old form of the test and is caught by the new one. Whoever
   counts these too arrives at 93 parts, which is over the limit.
5. C4-verify cannot go red and then green, since no production code changes. Its exit 77 is
   expected. The broken variants under *Refute your own test* stand in for it.

## Counts on this base

| | |
|---|---|
| Cases in *Conformance* | 260 (the brief counts 232, on `b78e296`) |
| Case IDs that some test named before this change | 24, four of them the own labels C1 to C4 of `tests/test_review_no_reject.py` |
| Parts in the list | 831: 335 with tests, 340 `untested`, 114 `unbuilt`, 42 `defect` |
| `unbuilt` by issue | #127 52, #38 33, no issue 22, #46 5, #41 2 |
| Parts that rest on a test or parameter added here | 60 |

Both `tests/test_review_candidates.py` and `tests/test_review_no_reject.py` exist on this base.

## What changed since iteration 3, by finding

| Finding | Answer |
|---|---|
| C5: an `unbuilt` has to fit the *part* (C117's confirm passed under #38) | `WAITING` in `tests/test_review_file_cases.py` names each part that may be `unbuilt`, by issue and case. It holds both ways: any other part that says `unbuilt` fails, and so does a named part that no longer does. `test_no_part_that_is_covered_otherwise_can_be_called_unbuilt` runs the attack on every other part of the real list, once for each issue |
| C225 cited another refusal | Two tests of its own, for `pending` and `approved`: `test_c225_…`. What they do not reach is `untested` |
| C187 had no earlier approval to keep | `test_c187_a_later_review_leaves_the_approval_in_the_earlier_one` |
| C331: the fixed reason could change | `test_decide.py` compares the whole message, line and reason, in all four tables of refusals (`ABORT_REASONS`, `ABUSES`, `WRITTEN_ABORTS`, `CHANGED_LINES`) and for exit 3; `test_review_refusals.py` does so for C360, C361 and C372 |
| C152 and C14: no test of an `applied` row that holds a *match* | `test_c152_…` (two) and `test_c14_…` (two), on an applied confirm and an applied `chosen` match |
| C309: `khpv4y` and `HPV4Y` | Two parameters of the abuse cases, and `8KHPV4Y`, `.10000` as well |
| C348: `.0` of a split *the user writes* | Parameters for another currency and another account there |
| Outcomes missing from the list (C225, C226, C332, C338, C339 and others) | Every case read again, part by part, against v1. 650 parts became 831. Then a word check: each status, offer, field and exit code that a case's outcome names and none of its labels does, read by eye |

**What my own audit changed.** A test is now named only if it drives the same status, the same
match, the same offer where that matters, the same mark and the same change, and asserts every
outcome in the label. Where it did not, the part became `untested`, or was split. Four things
came out of it that no finding named:

- C231 is a contradiction, not `untested` (draft I).
- C213 and C214 hid one behind `unbuilt #127`. The files C213 saves as written carry no `u`,
  and `decide` refuses them for draft C's reason. In C214 the review leaves out the fee's `u`.
- Halves of C34, C192, C195, C212, C213 and C214 need no recorded judgement. They left #127.
- C67 and C68 had no test at all, though they decide whether a line is booked twice.

## Design

- **The list is Python** (`tests/review_file_cases.py`), so ruff refuses a case listed twice.
- **The names come from pytest's own collection**, in a subprocess, not from a search of the
  text: a nested or deselected function is no test.
- **`WAITING` repeats the 114 labels of the `unbuilt` parts (178 lines).** I
  weighed three cheaper ways to bind the reason to the part:
  - *A quote from v1 in each reason* (one more field, 114 quotes): C117's case text
    itself holds "`apply --from`", so the confirm could quote it and pass. That is the finding.
  - *A word that the label must hold*, such as `u` for #127 (about 10 lines): C67, C68 and
    C239's "`a` with `u`" would pass under #127, and they are built.
  - *A count for each case and issue* (about 45 lines): two parts of one case can be swapped.
- **`OPEN_PARTS` is exact, not a maximum.** With a maximum, tests written later would leave
  room for as many to vanish. The cost is one number per change of the list.
- The comparison never judges whether a named test *covers* its part. Exchanging the names of
  two existing tests passes, and so does taking a tested part out of a case that has others.
  Only reading finds that.

## Limits

- `applied`, `unverified` and `rejected` rows, and reviews of `approved` ones, are set by hand
  in the store: no command reaches them. The file is still the renderer's, and `decide` is the
  real command.
- C187's earlier approval is written into the review record by hand, since the `m` that would
  record it is refused (draft B).
- The rows of C67, C68 and C239 are handed to the renderer. The ledger holds the matched entry,
  and `decide` searches it.
- An exit 5 always means that nothing was recorded; `World.refused` and `Books.refused`
  compare staging and the ledger's bytes. The labels do not repeat it. Nor do they repeat
  "nothing created" beside a match: `decide` never writes to the ledger.
- C228 asks for the same outcomes "where the claim was gone" before the review. Staging derives
  the claim from the row, so that state cannot be told from the one before it. One of its two
  parts is `defect` (draft D), the other `untested`.
- C6's confirm is covered on a row without a trade match
  (`test_the_matched_entry_stands_under_its_row_and_a_confirms_it`); `test_c132_…` and
  `test_c168_…` assert the same for a trade match.
- C246 and C247, a row back after `resolve --reject`: under #38, as the brief says. A status set
  by hand does not reach the outcome: `propose` leaves such a row `rejected` (probed for both).
- Beancount groups the postings of a loaded entry by currency. "In the entry's order"
  (`v1.md:320`) is therefore the *loaded* entry's order. I read that as no contradiction.

## Doubtful cases, and how I judged them

No case of v1 was corrected: `0005` settles no contradiction against its case.

- **C231.** 0005 has the gate run again at `decide` and `apply` and says that only a review that
  showed the reason can approve the row (`0005:1232` ff.). It does not say which result a review
  written *before* the next `propose` shows. v1's *Conventions* (*Offer*, item 3) say the same
  as the case: the gate as it would hold back the postings proposed. So the case stands, and the
  code is on record as `defect`. The state is reached today only with the account or split set by
  hand on a matched row, since `propose` stores none there (question 58).
- **C180 and C199, `m` on an edited match.** The case says exit 5 under G2. The code gives exit 5
  for another reason (`decide.py:953`, `:826`). Kept as `defect`: the refusal does not depend on
  the edit, so a test would pass for the wrong reason until draft B is fixed.
- **C239, the comment over `(none)`.** `_confirming` (`review_file.py:1337`) never looks at
  `trade_match`. Question 41 says the command hands the renderer no trade line yet, so no user
  sees it. Still `defect`: the renderer takes such a row now.
- **C239, an account typed over `(none)`.** Question 58 records it as built. The case still asks
  for exit 5, so `defect`.
- **C190, C212, C213, C214 with a copy.** The comment is right and tested. `held_match` is not:
  it has the held form, so `decide` refuses the unedited file and no line gets its `u`.
- **C22, C70, C72, C73, C77, C82, C100, C194 to C196.** Listed by what the renderer does with a
  row handed to it. What the command has to find itself stays with #127.
- **C34, C108, C192, C195, C212 to C214.** The same for a judgement: what the renderer writes on
  a line it is told is judged is `untested`; that the judgement is recorded, found in force or
  ended is #127.
- **C331.** One part for each table of refusals. The refusals of cases that are `untested`
  themselves are `untested` here too.
- **C246, first part.** The row stays `rejected`: `untested`, since no `resolve` is needed for it.

## Refute your own test

**(a) Genuine red? Yes.** There is no fix to revert, since no production code changes. Without
this change `tests/test_review_file_cases.py` cannot even import its list. What stands in for
the revert:

- **The code broken.** 454 variants, one edit each, in `review_parser.py` (184),
  `decide.py` (139), `review_file.py` (127), `staging.py` (3) and `cli.py` (1).
  Each ran against the review test modules: 158 of them against 617 tests, the other
  296 against 891, `tests/test_fx_gate.py` among them. 441 turned tests red.
  **Each of the 335 covered parts has at least one variant that breaks its own outcome, and
  that variant turned a test red which the part names** (489 such pairs in all, no exception).
  Many variants are limited: they break the code only in the state of one case, as the review of
  iteration 3 did.
- **The 13 that no test noticed**, each looked at:
  - *A second check refuses the same file*, so nothing changes: U175b, U200b, U221c, U318b. For
    each of them a further variant takes both checks away, and that one does turn tests red.
  - *The state does not arise:* D21. A `skipped` row holds a `chosen` match only through draft D.
  - *Only `untested` parts are touched:* P38 (C239), P46 (C32, C204), P58 (C341), R36 (C34),
    U256 (C256).
  - *Neither a case nor a test:* P33 and P34, two checks of R1 (draft H), and S48: no case of v1
    says that a review leaves `skipped` rows out.
- **The list broken**, over the real v1, the real list and the real test names: each of the 260
  cases taken out of the list, or out of v1; a case added to v1; each of the 190 named tests
  renamed; each case emptied; each tested part called `untested`, `defect`, `unbuilt` by each
  issue, another word or nothing. The comparison named every one.
- **The five failures of the brief** each have a permanent test on small invented input,
  `tests/test_review_file_cases.py:370, 374, 380, 384, 413`.

**(b) Production path? Yes.** The tests run `cli.main(["decide", …])` with and without
`--check`, `cli.main(["review-file", …])`, `cli.main(["propose", …])` and, for a row the
command does not list, the same `write_review_file` that the command calls. No new test replaces
or patches production code. `pytest` itself collects the test names.

**(c) Fixture includes the fault? Yes.** Each refusal is asked of the state that has to be
refused: the entry edited, deleted or copied in the ledger file, the claim of another row in
staging, the changed `open` directive, a review record that holds more than the file shows. The
reason of the refusal is compared, so a file refused for something else does not pass. Where a
status is set by hand, *Limits* says so.

## What I ran

Everything went through the project's runner (`engine/nox.sh`), on the code as it is at the base
and on Python 3.14 unless the table says otherwise.

| Run | Result |
|---|---|
| The whole gate, `nox -s gate` | successful: formatter, linter, types, 4882 tests (15 deselected), licences, typos, docs |
| The eight review test modules on Python 3.11, 3.12, 3.13 and 3.14 | 917 passed on each |
| Broken variants of the code | see *Refute your own test* |
| Attacks on the real list | 9 passed |
| Probes of the `untested` parts, against the unchanged code | 442 passed. Three more combinations are skipped, since the case does not ask for them |
| Probes of the `defect` parts, each a strict expected failure | 46, and each fails as the list says. C198's `m` is the same file as C197's |

**The probes** are throw-away tests under `.nox/`, not in the patch: one or more for each of the
145 cases that have an `untested` part. I then compared them with the list label by
label. So "`untested`" here means that no permanent test exists, not that nobody looked.

**Checking the cited tests.** Each of the 335 covered parts was checked in five ways: read
case by case; read again test by test; compared, twice, with a trace of the status, match,
offer, marks and outcome that the cited test really drives; compared for the stored facts its
label names (approval, match, saved account, kept edit, status) with what the test reads; and
attacked with at least one broken variant of the code aimed at that part. Each pass found
something the one before had missed:

| Case | What was wrong |
|---|---|
| C4 | It listed a file that the case does not have |
| C209 | The cited test has another row claim the like entry; in the case nobody does |
| C240 | It hid that `x` on a row with a `search` match has no test |
| C256 | The cited test edits the split at the other account, and its review record does not hold the row, so it shows no approval. That the rest of the second file is recorded had no test. Both are `untested` parts now |
| C107 | My test had booked the entry after `propose`; now it asks both before and after |
| C187 | Only the file without the rows was tested, not the one with v1's marks |
| C342 | The cited test gives the row a search on record, which holds the row back by itself. The unknown currency was not what it proved. That part is `untested` now |
| C340, C342, C347, C358, C359 | The cited tests only parse the file. The labels say so now, and what is recorded is an `untested` part of its own |
| C308 | The test asserted only that the IDs differ, so IDs two characters too long passed. It has a pair now that needs exactly one more character, and compares the IDs |
| C66 | The conversion line in the case is marked `m`. The test edited the amount under a line marked `-`. It has both now |
| C94 | The two copies of the line carry different marks in the case, and carried the same one in the test |
| C50, C57, C78, C110 | The no-create rows of the test showed no candidate line. They show one, and settlement evidence, now |
| C91 | The case types one of the user's own accounts over another one. The cited tests typed one over an expense, or over nothing. A row of the case's kind stands in the test now |
| C49, C77 | The one row in the test that a rule excludes has FX legs too, which bring the comment by themselves. A row without them stands beside it now |
| C127 | The cited test's row shows no account, so it could never be written `a`. The part names the test of a row with every gate passed, and that test has the copy on the line now |
| C325 | The split row of E7 is marked `a`. The test asked only at `?`; it asks at both now |
| C122, C129, C142, C230, C237, C238, C255, C346, C364, C365 | v1 defines "the approval" and "no approval" by the review record (`v1.md:897`). Either the label left it out, or it named it and the test read only the row. The tests read the record now |
| C364, C375 | That the edit is kept was read from the message alone. It is read from the row now |
| C73 | That the line's account is `null` in the record was not read. It is now |
| C152, C204 | A detail of the outcome was in no label: that an edited entry's line has an ID of its own, and the mark on the other line |

## Draft issues (not filed)

**A. `review-file` marks `m` under an `unverified` row.** R4 writes no `m` there. The renderer
marks the `chosen` match of any row that has one (`review_file.py:922`). Together with B the
unedited file exits 5. Cases C44, C180, C187, C188, C190, C191, C199, C210. When it is fixed,
C191's judged line beside the match must stay `-`: today the `m` is what keeps the `u` away
(`:936`). `tests/test_review_file.py:732` and `:733` (lines after this patch) assert the wrong
`m` and change with it.

**B. `decide` cannot reapprove an `unverified` row's `chosen` match.** `_check_reasserted`
(`decide.py:826`) accepts only `approved`; G2 also names `unverified`. No mark reapproves such a
row. Cases C45, C180, C189, C190, C191, C197, C198, C199, C210, C211.

**C. An `unverified` match with a copy is recorded in the held form.** R3 wants `null`.
`_held_match` treats `unverified` like `approved` (`review_file.py:524`). So `decide` exits 5 on
the file as written and without the row, also after the entries were deleted or edited, and no
line under the row gets the `u` of a judgement in force (`:937`). Cases C190, C212, C213, C214.

**D. `s` on a `pending` row leaves a lost `chosen` match on it.** G4 wants it cleared.
`_changes` (`decide.py:767`) clears it for `approved` only. Case C228.

**E. `decide` takes an account typed over a trade line's `(none)`.** The account is fixed (R11).
The parser knows a trade line only by its staged clearing account (`review_parser.py:538`,
`:604`). With `a`, the row is booked to the typed account. Case C239. Must be fixed before #127
gives rows a trade line.

**F. The comment on a trade line shown with `(none)` asks for an account.** R4: it must say that
the row cannot be created as shown. `_confirming` (`review_file.py:1337`) ignores `trade_match`.
Case C239.

**G. Build the previous split.** v1 specifies it (C352 to C357) and calls it not built; no issue
covers it. Done when the parts marked "no issue" in `tests/review_file_cases.py` have tests.

**H. Write the tests that the limit of #343 left over.** 340 parts in 145
cases are `Untested()` in `tests/review_file_cases.py`. Replace each with a test and lower
`OPEN_PARTS`. First those that approve, release or withdraw: C34, C106, C113, C114, C136, C143,
C151, C204, C209 to C213 and C223 to C239, C342. #344 waits for this and for A to F and I.
Two checks of R1 have neither a case nor a test, so add both here: another account typed on a
candidate's posting line, and such a line deleted (`review_parser.py:714`, `:706`).

**I. `review-file` shows a stale FX-leg gate result.** `_from_staging` (`review_file.py:1150`)
takes the result `propose` stored. `_confirming` (`:1344`) and `decide`
(`review_parser.py:944`) compute it anew. After the configuration or an `open` directive
changed, and before the next `propose`, the review has the offer `fx_confirmation` instead of
`full` and no `FX gate:` line, and an `a` is left out with exit 0 instead of refused. Nothing is
booked wrongly. Case C231, for an own account proposed and for a split with one.

## Every part, and what covers it

| Case | Part | Covered by |
|---|---|---|
| C1 | the EUR and the GBP row: `approved`, each a `chosen` match on it | `test_review_candidates.py:883` |
| C2 | two `m` on one entry in one account and currency: exit 5 | `test_decide.py:731`, `test_review_candidates.py:1494` |
| C3 | `m` on a row line: exit 5 | `test_decide.py:676` |
| C3 | the same beside candidate lines left `-` | `untested` |
| C4 | an unknown line added, every known one kept: exit 5 | `untested` |
| C5 | the date edited: exit 5 | `test_review_candidates.py:1347` |
| C5 | the amount edited: exit 5 | `test_review_candidates.py:1347` |
| C5 | the account edited: exit 5 | `test_review_candidates.py:1347` |
| C5 | the currency edited: exit 5 | `untested` |
| C6 | `a` on an automatic trade match: read as a confirm of it | `test_decide.py:1239` |
| C6 | a confirm is recorded with `match_source` `search` | `test_review_candidates.py:432` |
| C7 | `u` on the proposed line: read as a create | `test_decide.py:1239` |
| C7 | the create recorded, `matched_entry` cleared | `unbuilt`, #127 |
| C8 | `s` with `u` on the proposed match's line: exit 5 | `untested` |
| C9 | `-` on the proposed match's line, though a judgement covers it | `test_review_file.py:644` |
| C9 | `a` on that row: a `search` match, no create | `untested` |
| C10 | one line of kind `m` for an entry both searches find | `untested` |
| C10 | `lines` holds it once, `shown` in both screens | `untested` |
| C11 | the amount column holds the movement in the row's currency | `untested` |
| C13 | F1 again: exit 3 | `untested` |
| C13 | F6 written: offer `full`, `held_match` null, R's line | `untested` |
| C13 | F6 with `?` or `s`, or without the row: unchanged | `test_decide.py:1061` |
| C13 | F6 with `a`: the create approved again, still `unverified` | `test_review_file_examples.py:806` (new) |
| C13 | F6 with `m` on R: exit 5 | `test_review_file_examples.py:822` (new) |
| C14 | the file of the create again: nothing changes | `test_decide.py:1091` |
| C14 | the file of the two matches, also after the edits: nothing changes | `test_review_file_examples.py:331` (new) |
| C14 | an account typed over, `s`, `m` on R: exit 5 | `test_review_file_examples.py:343` (new) |
| C16 | two identical entries: one line, with the number 2 | `test_review_candidates.py:1317` |
| C17 | `m` on that line: exit 5 | `test_decide.py:1196`, `test_review_candidates.py:1317` |
| C18 | the offer `no_create_multi` | `test_review_file.py:555`, `test_review_no_reject.py:184` |
| C18 | the no-create comment directly above the row | `test_review_file.py:644` |
| C18 | one candidate line with the number 2 | `test_review_file.py:644`, `test_review_candidates.py:1317` |
| C18 | its `entries`: two identities of one fingerprint, `count` 1 each | `untested` |
| C19 | `m` on a line of two identities: exit 5 | `test_review_candidates.py:1317` |
| C19 | the same where the offer is `no_create_multi` | `untested` |
| C20 | `m` on that line, where the offer `full` allows `m`: exit 5 | `untested` |
| C21 | `a`: an approved create | `test_review_candidates.py:1057` |
| C21 | the entry is in `shown.exact` under the destination | `test_review_candidates.py:1057` |
| C22 | `a` on a trade line without a candidate: `approved` | `test_decide.py:686` |
| C22 | the approval: a create over an empty `shown.exact` | `untested` |
| C23 | the same row at `?`: `approved` is null | `untested` |
| C24 | the row `?`, `m` on the matched line, `-` on the other | `test_review_file.py:644` |
| C24 | `held_match` names that line with `chosen` | `test_review_file.py:740`, `test_review_file.py:555` |
| C24 | the offer of that row is `full` | `untested` |
| C24 | the `pending` row: both lines `-`, `held_match` null | `untested` |
| C25 | the row keeps its match, approved in F7's record | `test_review_candidates.py:2314` |
| C25 | the approval in F1's record is null then | `untested` |
| C26 | the `m` cleared: `pending`, the match cleared | `test_review_no_reject.py:314` |
| C26 | no approval is left | `untested` |
| C27 | the EUR row: `?`, `m` on the line, `held_match` `chosen` | `test_review_file.py:644`, `test_review_file.py:555` |
| C27 | the GBP row: the same | `untested` |
| C28 | a row keeps its match, approved in the new record | `test_review_candidates.py:2314` |
| C28 | the two rows of the conversion in one file | `untested` |
| C32 | written: one line with the number 2, `-`, the row `?` | `test_review_file.py:644` |
| C32 | the comment names the removal of the copy | `test_review_file.py:644`, `test_review_no_reject.py:410` |
| C32 | `held_match` holds the entry with `count` 2 and no line | `test_review_file.py:555` |
| C32 | the offer is `full` | `untested` |
| C32 | as written: the match kept, approved in F10's record | `test_review_candidates.py:2314` |
| C32 | without the row: the same | `test_review_candidates.py:2339` |
| C32 | with `u` on the line: exit 5 | `untested` |
| C32 | `apply` queues the row while the copy exists | `unbuilt`, #38 |
| C33 | a `search` match: its line `-`, `held_match` names it | `test_review_file.py:740` |
| C33 | an `applied` row: its line `-`, `held_match` null | `test_review_file.py:740` |
| C34 | the first review with `m`: `approved`, a `chosen` match | `test_review_no_reject.py:314` |
| C34 | G pre-marks that `m` | `test_review_no_reject.py:314` |
| C34 | G has the offer `no_create` again, and `-` on the other two lines | `untested` |
| C34 | G without the `m`, `u` on N: withdrawn, N judged | `unbuilt`, #127 |
| C34 | G as written then: exit 5 | `test_decide.py:1331` |
| C34 | the first review's `m` again: a `chosen` match again | `untested` |
| C34 | N is still judged after it | `unbuilt`, #127 |
| C34 | H written: that `m` again, `-` on N's line although it is judged | `untested` |
| C34 | H as written: the approval unchanged | `untested` |
| C34 | H as written: the judgement unchanged | `unbuilt`, #127 |
| C34 | H with its `m` cleared: the match withdrawn | `test_review_no_reject.py:314` |
| C34 | H with its `m` cleared: the judgement kept | `unbuilt`, #127 |
| C34 | J written: no `m`, and `u` on N's line | `untested` |
| C34 | J with that `u` cleared: the judgement ended | `unbuilt`, #127 |
| C36 | `u` on an FX-held row: recorded, the status unchanged | `unbuilt`, #127 |
| C39 | a second copy of the judged entry: one line, `-` | `unbuilt`, #127 |
| C44 | as written, a create: nothing recorded | `test_decide.py:1061` |
| C44 | as written, a `search` match: nothing recorded | `untested` |
| C44 | as written, a `chosen` match: nothing recorded | `defect`, draft A |
| C45 | `m` on X: the `chosen` match approved again | `defect`, draft B |
| C45 | `a` on the create: approved again in U1's record | `test_review_file_examples.py:806` (new) |
| C45 | `m` on X and on M: both approved again | `defect`, draft B |
| C46 | `s` on the create: nothing recorded | `test_decide.py:1061` |
| C46 | the row of a match deleted: it keeps the match | `test_review_file_examples.py:829` (new) |
| C46 | `a` once the gate's result is another: left out and reported | `test_review_file_examples.py:840` (new) |
| C48 | `a` on the row rejected since: exit 3 | `test_review_file_examples.py:856` (new) |
| C48 | `resolve --reject` records the rejection | `unbuilt`, #38 |
| C49 | never `a` | `test_review_file.py:644`, `test_review_file.py:268` |
| C49 | a no-create comment above each | `test_review_file.py:644` |
| C49 | the offers `no_create` and `no_create_multi` | `test_review_file.py:555`, `test_review_no_reject.py:184` |
| C50 | `a` on an FX-held row: exit 5 | `test_review_no_reject.py:184` |
| C51 | `a` with an account typed over, rule-excluded: exit 5 | `test_review_file_examples.py:1082` (new) |
| C52 | `a` with an account typed over, `out_of_scope`: exit 5 | `untested` |
| C53 | `a`, no candidate: a create over an empty set | `untested` |
| C54 | `m` on a rule-excluded row: `approved`, a `chosen` match | `test_review_no_reject.py:314` |
| C55 | the EUR and the GBP row, one entry: both recorded | `test_review_candidates.py:883` |
| C57 | `s` on a rule-excluded row: exit 5 | `test_review_no_reject.py:133`, `test_review_no_reject.py:184` |
| C59 | `s` on an `out_of_scope` row: accepted | `test_review_no_reject.py:133` |
| C59 | the row is `skipped`, nothing created | `untested` |
| C60 | the comment deleted, `s`: exit 5 all the same | `untested` |
| C62 | the offer `full` | `untested` |
| C63 | the ID of a line of kind `m` | `test_review_candidates.py:432` |
| C63 | the ID of a line of kind `e` | `test_review_candidates.py:1057` |
| C64 | `(split)`, then every posting in its order | `test_review_candidates.py:1724`, `test_review_file.py:644` |
| C65 | an edited description of a candidate: not compared | `untested` |
| C66 | the amount of a posting line edited: exit 5 | `test_decide.py:1140` |
| C67 | `a` with `u` on the match and on another entry: exit 5 | `test_review_file_examples.py:1029` (new) |
| C68 | `a` with `u` on the other entry only: exit 5 | `test_review_file_examples.py:1029` (new) |
| C70 | a line of kind `e` with its amount in GBP | `untested` |
| C70 | the entry is in `shown.settlement` | `untested` |
| C70 | the command finds it on the settlement screen | `unbuilt`, #127 |
| C71 | `m` on that line, where the offer `full` allows `m`: exit 5 | `untested` |
| C72 | `lines` holds `GBP` and the GBP movement | `untested` |
| C73 | `(split)` as amount and account, `.0` and `.1`, null in `lines` | `test_review_file.py:988` |
| C73 | `postings` in `lines` holds every posting | `untested` |
| C73 | the command finds it on the settlement screen | `unbuilt`, #127 |
| C74 | one object: `offer`, `lines`, `shown`; `approved`, `unrelated` null | `test_review_file.py:555` |
| C75 | `shown.exact` is there and empty | `untested` |
| C75 | `shown` has no `settlement` | `untested` |
| C76 | `units` is the string `0.125` | `test_review_file.py:988` |
| C76 | no amount in the record is a float | `test_review_file.py:988`, `test_review_file.py:1032` |
| C77 | the offer `no_create`, not `full` | `test_review_file.py:555` |
| C77 | the no-create comment above it | `test_review_file.py:644` |
| C77 | its fee entry in `shown.settlement` | `untested` |
| C77 | the command finds that entry on the settlement screen | `unbuilt`, #127 |
| C78 | `a` on that row: exit 5 | `test_review_no_reject.py:184` |
| C79 | `u` on the fee: recorded, the status unchanged | `unbuilt`, #127 |
| C80 | `s` with `u` on the evidence: `skipped`, and recorded | `unbuilt`, #127 |
| C81 | an amount typed over `(split)`: exit 5 | `untested` |
| C82 | one line of kind `e`, no destination comment | `untested` |
| C82 | its amount, `(split)` and the three posting lines | `untested` |
| C82 | the offer `full` | `untested` |
| C82 | the entry in `shown.settlement` and in `shown.exact` | `untested` |
| C82 | the command finds it on the settlement screen | `unbuilt`, #127 |
| C83 | `u` recorded under the settlement account, the status unchanged | `unbuilt`, #127 |
| C84 | a line of kind `e` with the entry's own amount | `test_review_candidates.py:1040` |
| C84 | its account column | `untested` |
| C84 | the offer `no_chosen_match` | `untested` |
| C84 | `lines` holds the entry | `test_review_candidates.py:1178` |
| C84 | `shown.transfer` holds it under the source account | `test_review_candidates.py:1040` |
| C85 | a record holds an entry that no line shows, `a`: exit 5 | `test_review_file_examples.py:1132` (new) |
| C86 | an evidence line holds the exact sum as `units` | `untested` |
| C87 | two candidate lines of kind `m` | `test_review_candidates.py:786` |
| C87 | the offer `no_chosen_match` | `test_review_candidates.py:786` |
| C88 | `m` on one of them: exit 5 | `test_review_candidates.py:786` |
| C89 | one line of kind `e`, its comment names both accounts | `test_review_candidates.py:1247` |
| C89 | its amount: the movement in the first of them | `test_review_candidates.py:1247` |
| C89 | `(split)` and the three posting lines | `untested` |
| C89 | the offer `no_chosen_match` | `untested` |
| C89 | `lines` holds it once: its amount, `account` null, its postings | `untested` |
| C89 | `shown.exact` holds it under both, and an empty source | `test_review_candidates.py:1247` |
| C90 | `a`: a create bound to it under both accounts | `untested` |
| C90 | the amount of its line edited: exit 5 | `untested` |
| C91 | an own account not searched typed over: the edit kept, no approval | `test_review_candidates.py:2179`, `test_decide.py:1140` |
| C92 | a record holds one occurrence more than the line, `a`: exit 5 | `test_review_file_examples.py:1143` (new) |
| C93 | the two agree, `a`: a create bound to that `shown` | `test_review_file_examples.py:1149` (new) |
| C94 | a candidate line twice: exit 5 | `test_review_candidates.py:1347` |
| C95 | a posting line of a candidate twice: exit 5 | `untested` |
| C96 | the accounts of two parts exchanged: both edits kept, no approval | `test_review_file_examples.py:1317` (new) |
| C97 | one line of kind `m`, `(split)`, both posting lines | `test_review_file.py:644` |
| C97 | no no-create comment | `test_review_file.py:644` |
| C97 | the offer `fx_confirmation`, `fx_offered` true | `test_review_file.py:555` |
| C98 | `m`: `approved`, a `chosen` match | `test_review_candidates.py:699` |
| C99 | `u` on the FX-held row: recorded, the status unchanged | `unbuilt`, #127 |
| C100 | the next review: the offer `no_chosen_match`, both lines `-` | `untested` |
| C100 | the judgement stays in its record, null in the new one | `unbuilt`, #127 |
| C101 | as written: accepted, the row still `pending` | `untested` |
| C101 | the judgement stays in force | `unbuilt`, #127 |
| C102 | `u` where the offer allows none: exit 5 | `untested` |
| C102 | the judgement is unchanged | `unbuilt`, #127 |
| C103 | three lines of kind `m` | `untested` |
| C103 | the new line: its amount in EUR and `(split)` | `test_review_candidates.py:1724` |
| C103 | its two posting lines, a price being no movement | `test_review_candidates.py:1724` |
| C103 | `postings` holds just those two | `test_review_candidates.py:1724` |
| C103 | the offer `fx_confirmation`, `fx_offered` on that line alone | `untested` |
| C104 | `m` on a line that is not offered: exit 5 | `test_review_candidates.py:699` |
| C105 | `m` on the offered line: `approved`, a `chosen` match | `test_review_candidates.py:699` |
| C106 | `a`: an approved create, all three entries in its `shown.exact` | `untested` |
| C107 | the offer `full` | `test_review_candidates.py:2136` |
| C107 | `fx_offered` false | `untested` |
| C107 | `a`, the account unchanged: exit 5 | `test_review_file_examples.py:1339` (new) |
| C108 | as `review-file` wrote it: P's line `-`, F's `u`, the row line `?` | `untested` |
| C108 | as written: the judgement covers P and F, in this record alone | `unbuilt`, #127 |
| C109 | F's `u` cleared: it covers P only | `unbuilt`, #127 |
| C110 | `a` on an `out_of_scope` row: exit 5 | `test_review_no_reject.py:184` |
| C111 | `a` with a `u` that the review wrote: exit 5 | `untested` |
| C112 | that `u` cleared: an approved create | `untested` |
| C112 | the judgement ends: `unrelated` null in both records | `unbuilt`, #127 |
| C113 | three lines of kind `m` | `untested` |
| C113 | the new line: one account, no posting lines | `untested` |
| C113 | the offer `fx_confirmation` | `untested` |
| C113 | `fx_offered` on that line alone, its `postings` null | `untested` |
| C114 | `m` on that line: `approved`, a `chosen` match | `untested` |
| C115 | `m` under `full`, `fx_offered` false: a `chosen` match | `test_review_candidates.py:2136` |
| C116 | `b8d1c4`: `no_chosen_match`, `held_match` names P with `search` | `untested` |
| C116 | the two rows of the other account: `full`, null | `untested` |
| C117 | as written: the marked row a confirm, the others `pending` | `test_review_file_examples.py:298` (new) |
| C117 | `apply --from` reads the same confirm | `unbuilt`, #38 |
| C119 | `s`, then `m` on Q: `skipped`, no approval, then a `chosen` match | `test_review_file_examples.py:387` (new) |
| C120 | `m` on Q after the `s`, claimed by another row since: exit 5 | `untested` |
| C122 | `s`: `skipped`, no approval, the match cleared, a new revision | `test_review_file_examples.py:409` (new) |
| C122 | `a`: exit 5 | `test_review_file_examples.py:401` (new) |
| C122 | `m` on R: exit 5 | `test_review_candidates.py:1535` |
| C122 | `?`: `pending`, no approval, the match cleared, a new revision | `test_review_candidates.py:1535` |
| C124 | a copy of Q: exit 5, the confirm not recorded either | `test_review_file_examples.py:420` (new) |
| C124 | P2 booked since: a confirm of P | `untested` |
| C124 | `apply` then queues that row | `unbuilt`, #38 |
| C125 | `?` on one row: `pending`, no approval, Q released | `test_review_candidates.py:1494` |
| C125 | `m` on the other: `approved`, a `chosen` match on Q | `test_review_candidates.py:1494` |
| C126 | `a`, `m` on Q, again, `m` on R, `a`, `?`: each replaces the last | `test_review_file_examples.py:430` (new) |
| C127 | `pending`, written: the row line `?` | `test_review_file.py:750` |
| C127 | `pending`, written: one line with the number 2, marked `-` | `untested` |
| C127 | `pending`, written: `held_match` null | `test_review_candidates.py:2020` |
| C127 | `pending`, as written: unchanged | `untested` |
| C127 | `pending`, `a`: exit 5 | `test_review_candidates.py:2020` |
| C127 | `approved`: the same, null; `a`: exit 5; as written `pending`, no approval, the match kept | `test_review_file_examples.py:459` (new) |
| C128 | `s`, then `a`: `skipped`, then a create, the match cleared | `test_review_file_examples.py:475` (new) |
| C129 | F4, an own account typed over: `--check` says the edit is kept | `test_review_candidates.py:518` |
| C129 | F4 so recorded: `pending`, the edit and the match kept | `untested` |
| C129 | F4, an expense typed over: a create, its approval, the match cleared | `test_review_candidates.py:2020` |
| C129 | F1, an expense typed over: a create, its approval, no confirm | `test_decide.py:1276`, `test_review_refusals.py:816` |
| C132 | `m` on the confirmed match: `chosen`, with the approval | `test_review_file_examples.py:1047` (new) |
| C134 | `?`, no row, `?` after P's edit: `pending`, no approval, the match kept, no new revision | `test_review_file_examples.py:490` (new) |
| C136 | `m` on Q: a `chosen` match | `test_decide.py:987` |
| C136 | that file again once Q has a copy: exit 5 | `untested` |
| C136 | `m` on Autobook's entry: `matched_entry` is its `autobook-id` | `test_review_no_reject.py:314`, `test_review_candidates.py:1985` |
| C136 | that file again once that entry was edited: exit 5 | `untested` |
| C141 | `s` on either row or the confirm: released, no approval; again: nothing changes | `test_review_file_examples.py:510` (new) |
| C142 | a closed account typed over: exit 5 | `test_decide.py:676` |
| C142 | a closed clearing account: that row queued, no approval, the rest recorded | `test_decide.py:694` |
| C143 | F1 after the `s`: a confirm, its claim taken again | `test_review_file_examples.py:528` (new) |
| C143 | C7's file with its `u` cleared: the same | `untested` |
| C144 | an own account over it: `pending`, no approval, edit and match kept; after `s`: the edit alone | `test_review_file_examples.py:542` (new) |
| C150 | F4's `a` over the applied confirm: exit 5 | `test_review_file_examples.py:557` (new) |
| C151 | C7's file again: nothing changes | `unbuilt`, #127 |
| C151 | C6's file over the applied create: exit 5 | `untested` |
| C152 | F1 with `?` or no rows: both stay `applied`; with `s`: exit 5 | `test_review_file_examples.py:351` (new) |
| C152 | a later review: `?`, `-` on lines with new IDs, both offers, null; as written nothing, else exit 5 | `test_review_file_examples.py:365` (new) |
| C152 | the next `apply` returns both rows to `pending` | `unbuilt`, #38 |
| C168 | C6's file again: a confirm; then the later review's `a`: exit 5 | `test_review_file_examples.py:1060` (new) |
| C174 | an own account typed over, `a`, `s` or `?`: exit 5 | `untested` |
| C175 | an expense typed over, `?`: exit 5 | `test_review_no_reject.py:215` |
| C175 | the same with `s`: exit 5 | `untested` |
| C175 | the same with `a`: exit 5 | `test_decide.py:1079` |
| C175 | `m` on X with an expense typed over its row: exit 5 | `untested` |
| C177 | `m` on Y, `a`, and `m` on N under `no_chosen_match`: exit 5 | `test_review_file_examples.py:879` (new) |
| C179 | `m` on T: a reapproval, now a `chosen` match | `test_review_file_examples.py:892` (new) |
| C179 | `a`: the confirm approved again; once T is edited: exit 5 | `test_review_file_examples.py:901`, `test_review_file_examples.py:910` (new) |
| C179 | W1's `a` after U1's `m`: exit 5 | `test_review_file_examples.py:919` (new) |
| C180 | X edited, `m` on X: exit 5 under G2 | `defect`, draft B |
| C180 | X edited, `m` on Y: exit 5 | `untested` |
| C180 | X edited, as written: nothing recorded | `defect`, draft A |
| C180 | X edited, `s`: nothing recorded | `defect`, draft A |
| C180 | X edited, `a`: exit 5 | `untested` |
| C180 | T edited, `a` on its row: exit 5 | `test_review_file_examples.py:910` (new) |
| C187 | U1 and U2 written: every row line `?` | `untested` |
| C187 | U1 and U2 written: every candidate line `-` | `defect`, draft A |
| C187 | `held_match` of a `chosen` match: its line, `chosen` | `test_review_file.py:740` |
| C187 | `held_match` of a `search` match, and null for a create | `untested` |
| C187 | U2 as written: nothing recorded | `defect`, draft A |
| C187 | U2 without the rows or with v1's marks: nothing recorded, U1 keeps both approvals | `test_review_file_examples.py:944` (new) |
| C188 | U2: exit 3; U5 without the row: nothing recorded, no approval | `test_review_file_examples.py:960` (new) |
| C188 | U5 written: the row line `?` | `untested` |
| C188 | U5 written: both candidate lines `-` | `defect`, draft A |
| C188 | U5's `held_match`: M's line, `chosen` | `test_review_file.py:740` |
| C188 | U5 as written: nothing recorded | `defect`, draft A |
| C189 | `m` on M: a reapproval, in U5's record | `defect`, draft B |
| C189 | `apply --from` records the same and writes no entry for it | `unbuilt`, #38 |
| C190 | with the copy: one line for both, `-` | `test_review_no_reject.py:371` |
| C190 | with the copy: the comment names `autobook resolve --reject` | `test_review_no_reject.py:371` |
| C190 | with the copy: the number 2, N's line `-`, the row line `?` | `untested` |
| C190 | with the copy: `held_match` null | `defect`, draft C |
| C190 | with the copy, as written and without the row: nothing recorded | `defect`, draft C |
| C190 | with the copy, `m` on their line: exit 5 | `test_review_no_reject.py:371` |
| C190 | the copy removed: no such comment | `test_review_no_reject.py:371` |
| C190 | the copy removed: both lines `-` | `defect`, draft A |
| C190 | the copy removed: `held_match` names M's line, `chosen` | `test_review_file.py:740` |
| C190 | the copy removed, as written: nothing recorded | `defect`, draft A |
| C190 | the copy removed, `m` on M: a reapproval | `defect`, draft B |
| C191 | `u` on Z: a judgement, the row still `unverified` | `unbuilt`, #127 |
| C191 | the review after it: `-` on F's line | `defect`, draft A |
| C191 | the review after it: `-` on Z's line, though it is judged | `untested` |
| C191 | it as written, or with `s`: nothing recorded | `defect`, draft A |
| C191 | it with `m` on F: a reapproval | `defect`, draft B |
| C191 | after each of the three the judgement covers Z | `unbuilt`, #127 |
| C192 | one line with the number 2, `-`; the row line `?` | `untested` |
| C192 | the offer `full`, `held_match` null | `untested` |
| C192 | `u` on that line: a judgement of T and its copy | `unbuilt`, #127 |
| C192 | the next review: `?`, `u` on that line, `held_match` null | `untested` |
| C192 | that one as written: the judgement unchanged | `unbuilt`, #127 |
| C193 | `u` on F, the row's own entry, with `?` or `s`: exit 5 | `unbuilt`, #127 |
| C194 | both lines `-` and of kind `e` | `untested` |
| C194 | the offer `full`, `held_match` null, both in `shown.settlement` | `untested` |
| C194 | the command finds both on the settlement screen | `unbuilt`, #127 |
| C194 | `u` on D, the row's own entry: exit 5 | `unbuilt`, #127 |
| C194 | `u` on Z: a judgement, the row still `unverified` | `unbuilt`, #127 |
| C195 | the review after D has lost its `autobook-id`: both lines `-` | `untested` |
| C195 | `u` on D there, `hand.bean` changed or not: exit 5 | `unbuilt`, #127 |
| C195 | `u` on Z there: a judgement, or exit 5 where that file changed | `unbuilt`, #127 |
| C195 | `u` on Z before; U6 and U7 written: `-` on D, `u` on Z | `untested` |
| C195 | U6 as written: the judgement moves to its record | `unbuilt`, #127 |
| C195 | U7 with the `u` cleared: the judgement ends | `unbuilt`, #127 |
| C195 | U6 again: judged again, or exit 5 where that file changed | `unbuilt`, #127 |
| C195 | the review after that: `u` or `-` on Z accordingly | `unbuilt`, #127 |
| C196 | F edited, U3 with `u` on Z: exit 5, in both variants | `unbuilt`, #127 |
| C196 | the review then: a line for F' and one for Z, both `-` | `untested` |
| C196 | the row line `?`, the offer `full`, `held_match` null | `untested` |
| C196 | that review with `u` on F' or on Z: exit 5, in both variants | `unbuilt`, #127 |
| C197 | `m` on M: a fresh reapproval, in U1's record | `defect`, draft B |
| C198 | `a`, both candidate lines `-`: exit 5 | `untested` |
| C198 | `a` with `m` on M: exit 5 | `untested` |
| C198 | `m` on M: a reapproval | `defect`, draft B |
| C199 | M edited, `m` on M in U1: exit 5 under G2 | `defect`, draft B |
| C199 | the review then: M' under a new ID and N, both `-`; `?`; `held_match` null | `untested` |
| C199 | it as written: nothing recorded, the match and its claim kept | `untested` |
| C199 | it with `m` on M': exit 5 | `untested` |
| C199 | M is Autobook's, the review then: its line `-` | `defect`, draft A |
| C199 | M is Autobook's: `held_match` names that line, `chosen` | `untested` |
| C199 | M is Autobook's, `m` on it: a reapproval | `defect`, draft B |
| C200 | a second copy of Q, F10 as written: exit 5 | `test_review_candidates.py:2382` |
| C200 | Q edited or deleted, F10 as written or without the row: exit 5 | `test_review_file_examples.py:583` (new) |
| C204 | written: the entry and its copy on one line, the number 2, `-` | `test_review_file.py:644`, `test_review_no_reject.py:314` |
| C204 | the comment of a held match, above the no-create comment | `test_review_file.py:644`, `test_review_no_reject.py:314` |
| C204 | `held_match` in the held form, with `chosen` | `test_review_file.py:555` |
| C204 | the offer `no_create`, and `-` on the other line | `untested` |
| C204 | `u` on another line: exit 5 | `untested` |
| C204 | the copy removed: the later review marks the `m` | `test_review_no_reject.py:314` |
| C204 | that `m` cleared: `pending`, the match cleared | `test_review_no_reject.py:314` |
| C204 | no approval is left | `untested` |
| C205 | Q released by `m` on R, then F10 or no row; by `s` or `?`, then no row: exit 5 | `test_review_file_examples.py:597` (new) |
| C205 | a review written then shows the row as it is | `untested` |
| C206 | the `m` moved to R: a `chosen` match; then F7 as written: exit 5 | `test_review_file_examples.py:615` (new) |
| C206 | F7 as written: the approval, the match on Q unchanged | `test_review_candidates.py:2314` |
| C206 | F7 as written once more: the same | `untested` |
| C206 | `apply --from` F7 books the match | `unbuilt`, #38 |
| C206 | F7 as written on the `applied` row: nothing changes | `untested` |
| C209 | A and B on one line, the number 2, `-`; the row line `?` | `untested` |
| C209 | its `entries`: two identities, `count` 1 each | `untested` |
| C209 | the offer `no_create_multi` | `untested` |
| C209 | the comment of a held match, above the no-create comment | `test_review_file.py:644` |
| C209 | `held_match` in the held form, with A's `count` 1 | `untested` |
| C209 | as written: A kept, the approval in that review's record | `untested` |
| C209 | A copied with its ID, as written again: exit 5 | `untested` |
| C210 | written: all three candidate lines `-` | `defect`, draft A |
| C210 | the offer `fx_confirmation`, `fx_offered` on the new line alone | `untested` |
| C210 | `held_match` names M's line, `chosen` | `untested` |
| C210 | `m` on M: a reapproval | `defect`, draft B |
| C210 | `m` on N: exit 5 | `untested` |
| C210 | `m` on the new entry: exit 5 | `untested` |
| C211 | written: three candidate lines, all `-`; the row line `?` | `untested` |
| C211 | `held_match` null | `untested` |
| C211 | as written: nothing recorded | `untested` |
| C211 | `m` on M: exit 5 | `untested` |
| C211 | the ID off the copy: `held_match` names M's line, `chosen` | `untested` |
| C211 | the ID off the copy, `m` on M: a reapproval | `defect`, draft B |
| C212 | the copy gone: `held_match` names T's line with `search` | `untested` |
| C212 | the copy gone, `m` on T: a reapproval, now a `chosen` match | `untested` |
| C212 | C192's file as written: exit 5 | `unbuilt`, #127 |
| C212 | C192's file with its `u` cleared: accepted, the row as it was | `untested` |
| C212 | the copy back: one line for both, the number 2, `-` though judged | `untested` |
| C212 | the copy back: the comment names `autobook resolve --reject` | `test_review_no_reject.py:371` |
| C212 | the copy back: `held_match` null | `defect`, draft C |
| C212 | the copy back, as written: nothing recorded | `defect`, draft C |
| C212 | after each accepted file the judgement still covers both | `unbuilt`, #127 |
| C212 | the copy back, `u` on their line: exit 5 | `unbuilt`, #127 |
| C213 | T and its copy deleted, as written: accepted, the row as it was | `defect`, draft C |
| C213 | both edited alike, as written: accepted, the row as it was | `defect`, draft C |
| C213 | the `autobook-id` off both, as written: accepted, the row as it was | `defect`, draft C |
| C213 | both deleted, C192's file, its `u` cleared: the row as it was | `untested` |
| C213 | after each of the four the judgement is unchanged | `unbuilt`, #127 |
| C213 | both put back, the review then: one line, `-` | `untested` |
| C213 | T put back alone, the row rejected and proposed: `?`, `u` on the line | `unbuilt`, #127 |
| C214 | `u` on the fee: the judgement covers T, its copy and the fee | `unbuilt`, #127 |
| C214 | the next review: `-` on the line of T and its copy | `untested` |
| C214 | the next review: `u` on the fee's line | `defect`, draft C |
| C214 | both deleted, as written: the judgement still covers all three | `unbuilt`, #127 |
| C214 | both deleted, the fee's `u` cleared: accepted, the row as it was | `defect`, draft C |
| C214 | both deleted, the fee's `u` cleared: it covers T and its copy | `unbuilt`, #127 |
| C221 | `pending`, P edited, F1 as written: exit 5 | `test_review_candidates.py:1375` |
| C221 | `pending`, Q edited, `m` on Q: exit 5 | `test_review_candidates.py:1375` |
| C221 | recorded, then P or Q edited or Q deleted, the file again: exit 5 | `test_review_file_examples.py:634` (new) |
| C222 | `?`, both `-`, `full`, null; as written or left out: withdrawn, a new revision | `test_review_file_examples.py:659` (new) |
| C222 | the line of Q' has an ID of its own | `untested` |
| C222 | `m` on Q': exit 5 | `test_review_file_examples.py:670` (new) |
| C222 | Q deleted: the line of R alone, `-`, the rest the same | `untested` |
| C223 | `m` on a row queued for a trade candidate: a `chosen` match | `untested` |
| C223 | the later review: `no_chosen_match`, `?`, `m` and `-` | `test_review_file.py:555`, `test_review_file.py:644` |
| C223 | its `held_match` names the marked line, `chosen` | `test_review_file.py:555` |
| C223 | as written: the approval moves to that review's record | `untested` |
| C223 | the `m` moved: exit 5 | `untested` |
| C223 | the `m` cleared, `s`: `skipped`, the match cleared | `test_review_no_reject.py:349` |
| C223 | no approval is left; then as written: exit 5 | `untested` |
| C224 | three candidate lines, `fx_confirmation`, one of them offered | `untested` |
| C224 | `m` on the line not offered, which `held_match` names, `chosen` | `untested` |
| C224 | as written: the approval moves to that review's record | `untested` |
| C224 | the `m` on the line neither marked nor offered: exit 5 | `untested` |
| C224 | the `m` on the offered line: a `chosen` match on it | `untested` |
| C224 | then as written: exit 5 | `untested` |
| C225 | P edited: `?`, `-`, `no_chosen_match`, null; as written `pending`, no approval, the match kept | `test_review_file_examples.py:703` (new) |
| C225 | P edited: `a` as shown or with an expense typed, `m`: exit 5 | `test_review_file_examples.py:720` (new) |
| C225 | the line of P' has an ID of its own | `untested` |
| C225 | an own account typed over: the edit, the match and its claim kept | `untested` |
| C225 | `s`: `skipped`, the claim released; then `a`: exit 3 | `untested` |
| C225 | after `propose`: `held_match` names P', and `a` confirms it | `untested` |
| C225 | P moved to a multi-currency account: `?`, `-`, an ID, offered, the offer, null | `untested` |
| C225 | P moved, as written: the row unchanged | `untested` |
| C225 | P moved, `m`, or `a`: exit 5 | `untested` |
| C225 | P moved, with a copy: two lines, P's offered; `fx_confirmation`; the copy's held | `untested` |
| C225 | P moved, with a copy, `a`: a confirm of the copy | `untested` |
| C225 | P moved, with a copy, `m` on it: a `chosen` match on P as moved | `untested` |
| C225 | P deleted: no candidate line | `test_review_candidates.py:1572` |
| C225 | P deleted: the row line `?`; as written: the row unchanged | `untested` |
| C226 | two of one ID: `?`, `-`, `no_create_multi`, null; `m` exit 5; as written cleared | `test_review_file_examples.py:730` (new) |
| C226 | the no-create comment directly above the row | `untested` |
| C226 | the copy outside the window: A's line alone, `m`, held `chosen`, the rest the same | `untested` |
| C226 | the copy outside the window, as written: exit 5 | `untested` |
| C226 | the copy outside the window, the `m` cleared: withdrawn | `untested` |
| C227 | C222's file recorded, then as written once more: exit 3 | `untested` |
| C227 | then with `a` on another row too, or `m` on Q': exit 3 | `untested` |
| C227 | then with an unknown row ID above that row's line: exit 5 | `untested` |
| C227 | without the row, `a` on another: a create, the row not decided | `untested` |
| C227 | `apply --from` while a file changes: recorded, then exit 4 | `unbuilt`, #38 |
| C227 | the same command again: exit 3; without the row: booked | `unbuilt`, #38 |
| C227 | `apply --from` with no change: booked; again: exit 3 | `unbuilt`, #38 |
| C227 | a later review, `m` on Q': a `chosen` match with the approval | `untested` |
| C228 | `s`: `skipped`, the match released; then `m` on Q': exit 3 | `test_review_file_examples.py:682` (new) |
| C228 | after `propose`, `m` on Q': a `chosen` match with the approval | `untested` |
| C228 | `a`, the account as shown: exit 5 | `test_review_file_examples.py:676` (new) |
| C228 | the same where R has a copy: exit 5 | `untested` |
| C228 | C223's row, an own account typed over: the edit kept, no match | `untested` |
| C228 | then `m` on the edited entry: exit 3 | `untested` |
| C228 | `pending` with a lost `chosen` match: written as C222's | `untested` |
| C228 | `pending`, as written: the row unchanged, its match kept | `untested` |
| C228 | `pending`, `m` on Q': exit 5 | `untested` |
| C228 | `pending`, `s`: `skipped`, the match cleared | `defect`, draft D |
| C228 | `pending`, then the `m`: exit 3 | `untested` |
| C228 | `pending`, after `propose`, `m` on Q': a `chosen` match | `untested` |
| C228 | the claim gone before the review, `s`: the match cleared too | `defect`, draft D |
| C228 | the claim gone before the review, then the `m`: exit 3 | `untested` |
| C228 | C6's row, `m` on S, S edited, then `a`: exit 5 | `untested` |
| C229 | the offer `full`, the row line `?`, `held_match` null | `untested` |
| C229 | `m` on P': exit 5, also after the file as written | `untested` |
| C229 | as written: the row unchanged, its `search` match kept | `untested` |
| C229 | `s`: `skipped`, the claim released, a new revision | `untested` |
| C229 | then the `m`: exit 3 | `untested` |
| C229 | C7's file after the edit, its account open or closed: exit 5 | `unbuilt`, #127 |
| C229 | after `propose`, that `m` once more: exit 3 | `untested` |
| C229 | a review written then: the offer `full`, `m` a `chosen` match | `untested` |
| C230 | the row line `?`, G's line `-`; `fx_confirmation`, null | `test_review_file.py:770` |
| C230 | `fx_offered` true, and G's four posting lines | `test_review_candidates.py:1680` |
| C230 | the comment: `m` on G's line confirms it, `a` books again | `test_review_candidates.py:2006` |
| C230 | G in `shown.exact` | `test_review_candidates.py:2006` |
| C230 | G in `shown.transfer` | `untested` |
| C230 | `a`: an approved create bound to that `shown`, the match cleared | `test_review_candidates.py:2006` |
| C230 | the create of `Q7M9KD` is recorded too | `untested` |
| C230 | the same marks without the comment lines: the same | `untested` |
| C230 | as written: the row unchanged | `untested` |
| C230 | `m` on G: a `chosen` match with the approval | `test_review_candidates.py:1985` |
| C230 | confirmed before the edit: the same lines, comment and record | `untested` |
| C230 | confirmed before, `a`: the same create | `untested` |
| C230 | confirmed before, as written: `pending`, the match kept | `untested` |
| C230 | confirmed before, `m`: the same `chosen` match | `untested` |
| C230 | applied before the edit: the row line `?`, no such comment | `untested` |
| C230 | applied before, `a`: exit 5 | `untested` |
| C231 | `?`; one line, `-`, the own account in its column, no posting lines | `untested` |
| C231 | `fx_confirmation`, `fx_offered`, null, H in `shown.exact`; the comment | `untested` |
| C231 | `a`: an approved create, the match cleared | `untested` |
| C231 | proposed to the own account: `?`, `full`, null, the gate's result | `defect`, draft I |
| C231 | proposed to the own account: the comment | `untested` |
| C231 | proposed to the own account, `a`: exit 5 | `defect`, draft I |
| C231 | proposed to the own account, an expense typed over: the edit kept | `untested` |
| C231 | no account proposed: `?`, `(none)`, `fx_confirmation`, null | `untested` |
| C231 | no account proposed: the comment | `untested` |
| C231 | no account proposed, `a`: exit 5 | `untested` |
| C231 | no account proposed, an expense typed: an approved create | `untested` |
| C231 | no account proposed, an own account typed: the edit kept | `untested` |
| C231 | a split proposed: `?`, `(split)`, `full`, null, the gate's result | `defect`, draft I |
| C231 | a split proposed: the comment names the part | `untested` |
| C231 | a split proposed, `a`: exit 5 | `defect`, draft I |
| C231 | a split proposed, an expense typed on that part: the edit kept | `untested` |
| C231 | an expense typed over `(split)`: exit 5 | `untested` |
| C231 | each edit kept: `pending`, the `search` match and its claim kept | `untested` |
| C232 | the line of H': its own ID, `(split)`, `fx_offered` | `untested` |
| C232 | `fx_confirmation`, `held_match` null, no comment of an offer | `untested` |
| C232 | `a`, the row `pending` or `approved` before the edit: exit 5 | `untested` |
| C233 | an identical copy: one line with the number 2; `a`: a create | `untested` |
| C233 | a copy with another narration: two offered lines; `a`: a create | `untested` |
| C233 | a copy as before the edit: one line not offered; `a`: exit 5 | `test_review_candidates.py:2048` |
| C233 | a copy of another amount: a line `e`; `a`: a create | `test_review_candidates.py:2048` |
| C233 | a copy to C238's account, no longer only offered; `a`: exit 5 | `test_review_refusals.py:703` |
| C233 | a copy outside the window: one line; `a`: a create | `untested` |
| C233 | a copy without the ID: one line of two; `a`: a create | `test_review_candidates.py:2080` |
| C233 | what `shown.exact` and `shown.transfer` hold of each | `untested` |
| C233 | `m` on G, its line shared: exit 5 | `untested` |
| C233 | `m` on G, a copy outside the window: exit 5 | `test_review_candidates.py:1937` |
| C233 | `m` on G beside the second to the fifth copy: exit 5 | `untested` |
| C233 | the comment says to remove the copy: amount, window, no ID | `test_review_candidates.py:2048`, `test_review_candidates.py:1937`, `test_review_candidates.py:2080` |
| C233 | the comment beside the first, the second and the fifth copy | `untested` |
| C233 | beside the copy as before the edit: no such comment | `test_review_candidates.py:2048` |
| C233 | `held_match` null and `fx_confirmation` each time | `untested` |
| C234 | the edit undone and confirmed, C230's `a`: a create, the match cleared | `test_review_refusals.py:801` |
| C234 | that create is bound to G as it was when edited | `untested` |
| C234 | `apply` then queues the row and books nothing | `unbuilt`, #38 |
| C234 | G deleted, C230's `a`: exit 5 | `test_review_file_examples.py:751` (new) |
| C235 | no candidate line, no comment of an offer, null | `test_review_candidates.py:1007` |
| C235 | `shown.exact` and `shown.transfer` there and empty | `untested` |
| C235 | `?`, `no_chosen_match`; `a`: exit 5 | `test_review_file_examples.py:1354` (new) |
| C235 | with J: `?`, J's line alone, offered, in `shown.exact`; no comment; offer, null | `untested` |
| C235 | with J, `a`: exit 5 | `untested` |
| C235 | `approved` before: the same, and the row stays `approved` | `untested` |
| C236 | the new review's `a`: a confirm of H | `untested` |
| C236 | C231's `a` after it: exit 5, the confirm stays | `untested` |
| C236 | the same with the version gate: exit 3 | `unbuilt`, #46 |
| C237 | `?`; two lines `-`, G's offered and K's not; `fx_confirmation`, null | `untested` |
| C237 | the comment names G's line and not K's | `test_review_candidates.py:1952` |
| C237 | G and K in `shown.exact`, G alone in `shown.transfer` | `untested` |
| C237 | `a`: an approved create bound to that `shown`, the match cleared | `test_review_candidates.py:1952` |
| C237 | `approved` before the edit: the same | `untested` |
| C238 | `?`; one line, `-`, the own account in its column, no posting lines | `untested` |
| C238 | `fx_offered` true | `test_review_refusals.py:783` |
| C238 | `fx_confirmation`, null, the comment, H in `shown.exact` | `untested` |
| C238 | `a` while it names both: a create bound to `shown`, the match cleared | `test_review_refusals.py:783` |
| C238 | `a` once it names EUR alone: exit 5 | `test_review_candidates.py:2119` |
| C238 | a new review's `a`, then the first's: exit 5, the confirm stays | `test_review_refusals.py:595` |
| C238 | all of it where the directive names no currency | `untested` |
| C239 | `?`; one line, `-`, `(split)`, G's six posting lines; the comment | `untested` |
| C239 | `full`, `fx_offered`, null, G in both screens of `shown` | `untested` |
| C239 | `a`, queued or on a trade line, no `u`: a create, the claim gone | `test_review_file_examples.py:1215` (new) |
| C239 | `a` with `u` on G: exit 5 | `untested` |
| C239 | `approved` before the edits: `a` a create, with `u` exit 5 | `untested` |
| C239 | the trade line: `?`, T's line `-`, Z's `u`, the offer and the record | `untested` |
| C239 | the trade line: the comment says to clear the `u` first | `untested` |
| C239 | the trade line, `a` or `m` beside the `u` as written: exit 5 | `untested` |
| C239 | the trade line, the `u` cleared, `m` on T: a `chosen` match | `test_review_file_examples.py:1232` (new) |
| C239 | a judgement in force writes that `u` and ends when it is cleared | `unbuilt`, #127 |
| C239 | `(none)`: `?`, T's line, the offer `full`, null | `untested` |
| C239 | `(none)`: the comment does not say that `a` needs an account | `defect`, draft F |
| C239 | `(none)`, `a`: exit 5 | `untested` |
| C239 | `(none)`, `a` with an account typed over it: exit 5 | `defect`, draft E |
| C239 | `(none)`, `m` on T: a `chosen` match | `untested` |
| C240 | under each of the five offers, no match held: exit 5, one fixed text | `test_review_no_reject.py:133`, `test_review_no_reject.py:163` |
| C240 | on `b8d1c4` and on `Q7M2XB`, which hold a `search` match: exit 5 | `untested` |
| C241 | `x` on an `approved`, `skipped` or `applied` create: exit 5 | `test_review_no_reject.py:133` |
| C241 | `x` on a row that was so left with its match: exit 5 | `untested` |
| C242 | `x` on an `unverified` create: exit 5 | `test_review_no_reject.py:133` |
| C242 | `x` on an `unverified` `chosen` match: exit 5 | `untested` |
| C242 | `x` on either with the create's account typed over: exit 5 | `untested` |
| C243 | an own account typed over an `unverified` row, `?`: exit 5 | `untested` |
| C244 | no row line, no candidate line, nothing in the record | `test_review_no_reject.py:449` |
| C244 | the same after the next `propose`; the row stays `rejected` | `test_review_no_reject.py:449` |
| C245 | `m` on Q: `approved`, a `chosen` match | `test_decide.py:987` |
| C245 | then an earlier review's `?`: `pending`, the match cleared | `test_decide.py:457` |
| C245 | no approval is left in either review | `untested` |
| C246 | `rejected`, no candidate, the next `propose`: no row line | `untested` |
| C246 | K booked, the next `propose`: the row back, a new revision, K's line `-` | `unbuilt`, #38 |
| C246 | its offer `no_chosen_match`, `held_match` K's line with `search` | `unbuilt`, #38 |
| C247 | the row back `?`, a new revision, X's line alone, `-`; `full`, null | `unbuilt`, #38 |
| C247 | as written: nothing recorded | `unbuilt`, #38 |
| C247 | `m` on X: a `chosen` match | `unbuilt`, #38 |
| C247 | `2c3d4e` back: its entry offered under `no_create` | `unbuilt`, #38 |
| C248 | `?`, the booked destination, no comment, `no_chosen_match`, `[]` | `unbuilt`, #38 |
| C248 | no line for V, and nothing of its account in `shown` | `unbuilt`, #38 |
| C248 | `a` as written: a reapproval | `unbuilt`, #38 |
| C248 | the new account typed over, `a`: exit 5 | `unbuilt`, #38 |
| C249 | F1 changed between the checks, a journal there: exit 4 | `unbuilt`, #38 |
| C249 | the same with `--check`: exit 5 | `unbuilt`, #38 |
| C250 | a row line twice under another version: exit 5 | `unbuilt`, #46 |
| C250 | F1 as written under another version: exit 3 | `unbuilt`, #46 |
| C250 | C142's file under another version: exit 5 | `unbuilt`, #46 |
| C250 | the multi-currency account typed over: exit 5 | `unbuilt`, #46 |
| C251 | D has lost its `autobook-id`, U4 with `u` on D: exit 5 | `unbuilt`, #127 |
| C251 | Z edited too, U4 with `u` on Z: exit 5 | `unbuilt`, #127 |
| C251 | F edited, U3 with `u` on F: exit 5 | `unbuilt`, #127 |
| C252 | listed, `?`, with the booked destination, no comment and no line | `unbuilt`, #38 |
| C252 | `no_chosen_match`, `[]`, its source in `shown.exact`, empty | `unbuilt`, #38 |
| C252 | `a`: a reapproval | `unbuilt`, #38 |
| C253 | `?` with the booked destination, one `FX gate:` comment, recorded too | `unbuilt`, #38 |
| C253 | both lines `-`, V's an `e` with its comment; in `shown`; `no_chosen_match` | `unbuilt`, #38 |
| C253 | `a`: a reapproval | `unbuilt`, #38 |
| C254 | `?` with the booked destination, one `FX gate:` comment, recorded too; `full` | `unbuilt`, #38 |
| C254 | `a`: exit 5 | `unbuilt`, #38 |
| C254 | `s` or `?`: nothing recorded | `unbuilt`, #38 |
| C254 | without a candidate: listed all the same, `no_chosen_match` | `unbuilt`, #38 |
| C255 | `a` on a row whose gate result is another: left out, reported | `test_fx_gate.py:2341` |
| C255 | that row stays `pending`, no approval | `test_fx_gate.py:2341` |
| C255 | the rest of the file is recorded | `test_fx_gate.py:2341` |
| C256 | the same `a` before: it stays `approved`, as it was, and is reported | `test_fx_gate.py:2372` |
| C256 | `s` before: it stays `skipped`, and is reported | `test_fx_gate.py:2494` |
| C256 | a split edited at the account that changes: approved, then `pending`, reported | `test_fx_gate.py:2461` |
| C256 | edited at the other account, as in the case: the same, and no approval is left | `untested` |
| C256 | each time, the rest of the second file is recorded | `untested` |
| C300 | a byte order mark, or CRLF: exit 5 at line 1 | `test_decide.py:1517` |
| C300 | a tab, or bytes that are not UTF-8: exit 5 at their line | `test_decide.py:1517` |
| C300 | a NUL or U+202E in a description: exit 5 at its line | `untested` |
| C300 | no final LF: exit 5 at the last line | `test_decide.py:1517` |
| C300 | a comment line of 8193 bytes: exit 5 at it | `test_decide.py:1517` |
| C300 | a file far over 4,194,304 bytes: exit 5 at the line that crosses it | `test_decide.py:1517` |
| C300 | a file one byte over it: the same | `untested` |
| C301 | a comment line of exactly 8192 bytes: the same decisions | `untested` |
| C301 | a file of exactly 4,194,304 bytes: the same decisions | `untested` |
| C302 | the line at most 4096 bytes, `…` after a whole character | `test_decide.py:1717` |
| C302 | as written: accepted | `test_decide.py:1717` |
| C303 | a file over 4 MiB: exit 2, nothing written or recorded | `test_decide.py:1826` |
| C303 | a rule ID too long for its comment line: the same | `untested` |
| C304 | without line 1, or an unrecorded review: exit 3 | `test_decide.py:756` |
| C304 | a ULID in lower case, two spaces before it, a word after it: exit 3 | `untested` |
| C304 | an empty file: exit 3 | `untested` |
| C305 | three spaces after the ULID: the same decisions | `untested` |
| C305 | without line 2: the same decisions | `untested` |
| C306 | line 1 is `# autobook-review ` and the review's ID, no proposal ID | `test_review_file.py:1180` |
| C306 | line 2 names the columns | `test_review_file.py:190` |
| C306 | `version_tuple` is `NULL` | `test_review_file.py:1180` |
| C307 | the lines in reverse order: the same decisions | `test_decide.py:393` |
| C308 | the IDs are lengthened until they tell the rows apart | `test_review_file.py:201` |
| C308 | that file as written: the five rows decided as E7's | `untested` |
| C309 | `khpv4y`, `HPV4Y`, `.01`, `.10000`, a line `.m12`: malformed, exit 5 | `test_decide.py:1517` (new) |
| C309 | `8KHPV4Y`, a longer ending of the row's own ID: unknown, exit 5 | `test_decide.py:1517` (new) |
| C309 | `ZZZZZZ`: unknown, exit 5 | `test_decide.py:676` |
| C310 | a row line twice: exit 5 at the second | `test_decide.py:676` |
| C310 | a posting line twice: exit 5 at the second | `test_decide.py:676` |
| C310 | the postings without their row line: exit 5 at `.0` | `test_decide.py:676` |
| C311 | a row that the review does not list: exit 3 | `test_decide.py:756` |
| C311 | a row proposed again since: exit 3 | `test_decide.py:756` |
| C312 | the row proposed again, left out: not decided | `test_decide.py:779` |
| C312 | the other rows are decided | `untested` |
| C313 | a file character by character, its rows handed over in any order | `test_review_file.py:190` |
| C313 | rows of one date stand by proposal ID | `untested` |
| C313 | an empty name: the line ends with `(none)` | `untested` |
| C314 | by date, then the line of kind `e` before that of kind `m` | `untested` |
| C314 | the posting lines of each directly below it | `untested` |
| C315 | every run of spaces pulled together to one: the same decisions | `untested` |
| C315 | four spaces between each number and its currency: the same | `untested` |
| C315 | spaces at the start and the end of a line: the same | `untested` |
| C315 | a blank line, a line of spaces and a line `# note`: the same | `untested` |
| C315 | without any description: the same | `untested` |
| C316 | a no-break space after a row ID: exit 5, a malformed ID | `test_decide.py:1517` |
| C316 | a space before `# note`: exit 5, a malformed ID | `untested` |
| C317 | `-42.90`, `+42,90`, `42,90`, `-42,9`, `-42,900` on a row: exit 5 | `untested` |
| C317 | its currency as `eur`: exit 5 | `untested` |
| C317 | `-1.189,00` on the split row: exit 5 | `untested` |
| C317 | a word after a part's account: exit 5 | `untested` |
| C318 | a split the user writes: a create of it | `test_decide.py:1561` |
| C318 | a part with one decimal, or in USD: exit 5 at it | `test_decide.py:1650` |
| C318 | a part as `030,00`, `+30,00` or `30.00`: exit 5 at it | `untested` |
| C319 | one row on one line, U+FFFD in place of the line break | `test_review_file.py:1305` |
| C319 | as written: one row, and none that the memo names | `test_decide.py:1699` |
| C320 | a Greek letter in the account, at `a`: exit 5, no such account | `test_decide.py:1517` |
| C320 | a Cyrillic one, at `a`: exit 5 | `untested` |
| C320 | either at `?` or `s`: exit 5 | `untested` |
| C321 | U+FFFD in place of both characters in the account column | `untested` |
| C321 | the same in the `knn:` comment | `untested` |
| C321 | the name keeps its two spaces | `untested` |
| C322 | a destination with U+202E, every gate passed: `?` | `test_review_file_examples.py:1252` (new) |
| C322 | one named `(none)` or `(split)`, every gate passed: `?` | `test_review_file.py:268` |
| C323 | the account left as shown: a create to the staged one, no correction | `test_decide.py:947` |
| C324 | `a`, the split as proposed: to the staged accounts | `test_decide.py:947` |
| C324 | `a`, only the amounts changed: still to the staged accounts | `test_review_refusals.py:165`, `test_review_refusals.py:186` |
| C324 | also where the ledger has an account spelled as it is shown | `test_review_refusals.py:165` |
| C325 | `(none)` over a row's account, at `?`: undecided | `untested` |
| C325 | `(none)` over a row's account, at `a`: exit 5 | `test_decide.py:676` |
| C325 | `(none)` over the account of a part: exit 5 | `test_review_refusals.py:415` |
| C325 | an account over `(split)`: exit 5 | `test_decide.py:676` |
| C326 | `rule`, `queued:` and `FX gate:`, directly above the row | `untested` |
| C326 | with a no-create offer: `rule`, `queued:`, the no-create comment | `untested` |
| C326 | with an offered match: those three, then its comment | `untested` |
| C327 | one annotation line with both notes, the number first | `untested` |
| C328 | the two accounts in the order given | `untested` |
| C328 | one account with the score 1: `1.00` | `untested` |
| C329 | the hint below the method and above the queue reason | `unbuilt`, #41 |
| C329 | no document content in the file, staging, the logs or an error | `unbuilt`, #41 |
| C330 | no comment line but line 1: the same decisions | `untested` |
| C330 | a line `#   doc 4711` added, then changed: the same decisions | `untested` |
| C331 | C300, C309, C316 and C320, as `ABUSES` has them: line and reason | `test_decide.py:1517` |
| C331 | C309, C310, C325, C335, C336 and C344, as `ABORTS` has them | `test_decide.py:676` |
| C331 | C318, C335, C336, C348 to C350, on a split the user writes | `test_decide.py:1650` |
| C331 | C304, without line 1 or an unrecorded review, and C311 | `test_decide.py:756` |
| C331 | C360, C361 and C372 | `test_review_refusals.py:337`, `test_review_refusals.py:354`, `test_review_refusals.py:374` |
| C331 | C364 to C370, and C376 where it is G5 | `test_review_refusals.py:582`, `test_review_refusals.py:595`, `test_review_refusals.py:614`, `test_review_refusals.py:625`, `test_review_refusals.py:638`, `test_review_refusals.py:651`, `test_review_refusals.py:679`, `test_review_refusals.py:722`, `test_review_refusals.py:741`, `test_review_refusals.py:768` |
| C331 | C353 | `unbuilt`, no issue |
| C331 | C317, C332, C338 to C342, C345, C351, C359, C373, C376 where it is G4 | `untested` |
| C331 | each other refused file of those cases that is `untested` there | `untested` |
| C332 | no line 1, and a tab in the last line: exit 5, the tab | `untested` |
| C332 | a tab, and a line of 8193 bytes after it: exit 5, the long line | `untested` |
| C332 | an unknown ID above a row proposed again: exit 5, the unknown ID | `untested` |
| C332 | a row proposed again above an unknown ID: exit 3, that row | `untested` |
| C332 | an unknown account above a line that is there twice: the second line | `untested` |
| C332 | an unknown account below another date: exit 5, the date | `untested` |
| C333 | no row to list: exit 1, nothing written or recorded | `test_review_file.py:1281` |
| C333 | a row it cannot show: exit 2, the proposal ID and nothing else | `test_review_file.py:1376` |
| C333 | a proposal ID that is not a valid one is not named | `test_review_file.py:1364` |
| C334 | a line over 4096 bytes: its columns whole, `…` as the description | `untested` |
| C334 | as written: accepted | `untested` |
| C335 | the source account typed over a row's, at `a`: exit 5 at it | `test_decide.py:676` |
| C335 | the source account typed over a row's, at `?` or `s`: exit 5 | `untested` |
| C335 | the source account typed over a proposed part's, at each: exit 5 | `untested` |
| C335 | a written part to the source account, at `a`: exit 5 at it | `test_decide.py:1650` |
| C335 | a written part to the source account, at `?` or `s`: exit 5 | `untested` |
| C335 | a written part to an Equity account, at `a`: exit 5 at it | `test_decide.py:1650` |
| C335 | a written part to an Equity account, at `?` or `s`: exit 5 | `untested` |
| C335 | a row proposed to its source account is shown `?` | `test_review_file.py:268` |
| C335 | that row as written: undecided; with `a`: exit 5 | `untested` |
| C336 | a line `.0` added to a plain row: exit 5 at it | `test_decide.py:676` |
| C336 | a written split, the account left on the row line: exit 5 | `untested` |
| C336 | `(split)` with no posting line: exit 5 | `untested` |
| C336 | a written split without `.0`: exit 5 | `untested` |
| C336 | a written split without `.2`, so of one part: exit 5 at the row | `test_decide.py:1650` |
| C336 | a written split with `.2` as `.3`: exit 5 at it | `test_decide.py:1650` |
| C337 | standard output fails part-way: exit 2, nothing of the row named | `untested` |
| C337 | the review is recorded all the same | `untested` |
| C337 | what was written is the first part of the file | `untested` |
| C338 | `8KHPV4Y`, which ends an unlisted row's ID too: exit 3 | `untested` |
| C338 | E7 as written beside that row: accepted, `KHPV4Y` is the listed one | `untested` |
| C339 | written `a`; as written and to another account: the proposed split; `42,91 EUR`: exit 5 at the row line; as two parts: the split the user wrote | `test_review_file_examples.py:1297` (new) |
| C340 | as written, at `?` and `s`: the parser takes it | `test_review_refusals.py:310` |
| C340 | those files recorded: undecided, and `skipped` | `untested` |
| C340 | as written, at `a`: exit 5, at the row line or at `.1` | `test_review_refusals.py:310` |
| C340 | the amounts changed, at each, an Equity account too: exit 5 at `.1` | `test_review_refusals.py:292` |
| C341 | as written, the row's account gone: exit 5 at it | `untested` |
| C341 | `?` on that row: accepted | `untested` |
| C341 | `s` on that row: accepted | `untested` |
| C341 | the row applied before, as written: nothing changes | `untested` |
| C342 | the offer `fx_confirmation`: exit 5 | `test_fx_gate.py:2263` |
| C342 | the offer `no_create_multi`, at `?`: exit 5 | `untested` |
| C342 | a recognised trade line: exit 5 | `untested` |
| C342 | `m` on the candidate line: exit 5 | `untested` |
| C342 | the offer `full`, `a` and `-`: read as a create of the split | `test_fx_gate.py:2281` |
| C342 | that create recorded: `approved`, the split as written | `untested` |
| C342 | a possible FX leg, no search on record: an approved create | `test_fx_gate.py:2194` |
| C342 | beside a candidate and a `shown`: read as not to be approved | `test_fx_gate.py:2244` |
| C342 | that file recorded: `pending`, the edit kept | `untested` |
| C342 | a part to the account of two currencies: exit 5 at the row line | `test_fx_gate.py:2210` |
| C342 | a part of unknown currency: `pending`, the edit kept, the rest recorded | `untested` |
| C344 | as written: accepted, undecided | `untested` |
| C344 | another account typed over, at `a` or `?`: exit 5 at it | `test_decide.py:676` |
| C344 | another account typed over, at `s`: exit 5 | `untested` |
| C344 | `(none)` typed over, at each: exit 5 | `untested` |
| C345 | a line that ends before its account: exit 5 | `untested` |
| C345 | only the account deleted: exit 5, the ledger has no such account | `untested` |
| C346 | the source account closed: every `a` queued, no approval | `test_decide.py:1667` |
| C346 | its `open` names no currency: the same | `test_decide.py:1667` |
| C347 | the posting line of a part: the whole account, no `…` | `test_decide.py:1745` |
| C347 | that file as written, and with `a`: accepted, then `approved` | `test_decide.py:1745` |
| C347 | a row line without a name ends with the account | `test_decide.py:1805` |
| C347 | a candidate's posting line: written the same, read as undecided | `test_decide.py:1780` |
| C347 | that file recorded: accepted, the row undecided | `untested` |
| C347 | a candidate line without a narration ends with the account | `test_decide.py:1805` |
| C348 | `-42,91 EUR` on `.0`: exit 5 at it | `test_decide.py:1650` |
| C348 | `-42,90 USD`, or another account, on `.0`: exit 5 at it | `test_decide.py:1650` (new) |
| C349 | a part of `0,00 EUR`: exit 5 at it | `test_decide.py:1650` |
| C350 | the parts one cent off: exit 5 at the row line | `test_decide.py:1650` |
| C351 | the account of a part closed: exit 5 at the row line | `untested` |
| C351 | the account of a part open for USD alone: exit 5 at the row line | `untested` |
| C352 | `no_chosen_match`, no candidate line, both accounts in `shown` | `unbuilt`, no issue |
| C352 | the two comments, `?` and `(split)`, the earlier parts unchanged | `unbuilt`, no issue |
| C352 | parts that do not sum to the row's amount: the same | `unbuilt`, no issue |
| C353 | as written: exit 5 at the row line | `unbuilt`, no issue |
| C353 | with `a`: exit 5 at the row line | `unbuilt`, no issue |
| C353 | with `s`: exit 5 at the row line | `unbuilt`, no issue |
| C354 | `.1` corrected, `a`: an approved create | `unbuilt`, no issue |
| C354 | `.2` corrected, `a`: `pending`, the edit kept | `unbuilt`, no issue |
| C354 | then `a` in the next review: an approved create | `unbuilt`, no issue |
| C354 | the row and its posting lines deleted: undecided | `unbuilt`, no issue |
| C355 | `a`: an approved create of the split as proposed | `unbuilt`, no issue |
| C355 | as written: undecided | `unbuilt`, no issue |
| C356 | beside two entries: not shown, each on a line, `-` | `unbuilt`, no issue |
| C356 | an account of it closed: not shown | `unbuilt`, no issue |
| C356 | over a lost `search` match: not shown | `unbuilt`, no issue |
| C356 | two postings in the source account by now: not shown | `unbuilt`, no issue |
| C356 | each of the four as written: undecided, the match kept | `unbuilt`, no issue |
| C356 | in a later review of the approved row: not shown | `unbuilt`, no issue |
| C356 | that one as written: the approval withdrawn | `unbuilt`, no issue |
| C357 | three amounts typed over, one sum: an approved create | `unbuilt`, no issue |
| C357 | two, so that the sum changes: `pending`, the edit kept | `unbuilt`, no issue |
| C358 | a part added: `.1` and `.2` read as staged, `.3` as typed | `test_review_refusals.py:203` |
| C358 | an account typed over `.1`: read as typed | `test_review_refusals.py:269` |
| C358 | both files recorded: `approved`, with those accounts | `untested` |
| C359 | two parts shown alike, one deleted or only amounts changed: exit 5 | `test_review_refusals.py:230` |
| C359 | two parts to one such account: both read as the staged account | `test_review_refusals.py:245` |
| C359 | that file recorded: `approved`, with that account twice | `untested` |
| C360 | the account column holds `(none)` | `test_review_refusals.py:337` |
| C360 | as written: undecided | `test_review_refusals.py:337` |
| C360 | `a`: exit 5, no such account | `test_review_refusals.py:337` |
| C360 | `a` with an account typed over: an approved create | `test_review_refusals.py:337` |
| C361 | the part's account column holds `(none)` | `test_review_refusals.py:354` |
| C361 | as written: undecided | `test_review_refusals.py:354` |
| C361 | `a`: exit 5, no such account | `test_review_refusals.py:354` |
| C361 | `a` with an account typed over that part: an approved create | `test_review_refusals.py:354` |
| C362 | 9999 parts: written, and accepted with `a` | `test_review_refusals.py:498` |
| C362 | 10,000 parts: exit 2, the proposal ID and nothing else | `test_review_refusals.py:508` |
| C363 | 10,000 postings: written, and accepted as written and with `a` | `test_review_refusals.py:523` |
| C363 | 10,001 postings: exit 2, the proposal ID and nothing else | `test_review_refusals.py:533` |
| C364 | `a` with an expense typed over: exit 5, take a new review | `test_review_refusals.py:582` |
| C364 | that review: H not offered, and `a` a confirm of it | `test_review_refusals.py:582` |
| C364 | that review's `held_match` names H with `search` | `untested` |
| C364 | `a`, an own account typed over: no approval, the edit and the match kept | `test_review_refusals.py:832` |
| C365 | `a` after a confirm, with `m` or `a`: exit 5, the confirm stays | `test_review_refusals.py:595` |
| C365 | as the message says: the approval withdrawn, the row listed again, H not offered | `test_review_refusals.py:595` |
| C366 | `a` after `s`: exit 5, run `autobook propose` first | `test_review_refusals.py:614` |
| C366 | after it a new review lists the row | `test_review_refusals.py:614` |
| C367 | the create recorded while H was only offered stays | `test_review_refusals.py:625` |
| C367 | the same file again: exit 5, as for an `approved` row | `test_review_refusals.py:625` |
| C368 | `m`, given up again, then `a`: exit 5 | `test_review_refusals.py:638` |
| C369 | `a` where L1 would only queue the row: exit 5 | `test_review_refusals.py:651` |
| C370 | `decide --check` accepts the `a` while H is only offered | `test_review_refusals.py:679` |
| C370 | that `a` once H is a regular match: exit 5 | `test_review_refusals.py:679` |
| C370 | `a` from a new review: accepted | `test_review_refusals.py:679` |
| C370 | H deleted: an approved create | `test_review_refusals.py:693` |
| C371 | the row's column holds `(none)`, and `a` needs an account | `test_review_refusals.py:432` |
| C371 | on a split: an account on `.1`, another account on `.2` | `test_review_refusals.py:448` |
| C371 | beside a match that has a copy: an account too | `test_review_refusals.py:465` |
| C371 | with those accounts typed over, `a`: an approved create | `test_review_refusals.py:432`, `test_review_refusals.py:448` |
| C372 | as written: undecided | `test_review_refusals.py:374` |
| C372 | `a`: exit 5, no such account | `test_review_refusals.py:374` |
| C372 | `a` with an account typed over: an approved create | `test_review_refusals.py:374` |
| C373 | `.1` deleted and the rest renumbered, at each: exit 5 at `.1` | `test_review_refusals.py:257` |
| C374 | the user's split on a row named `(split)`: an approved create | `test_review_refusals.py:398` |
| C374 | the same from a review that shows the name itself | `untested` |
| C375 | left out, `?`, `s`, an own account typed over: nothing created | `test_review_refusals.py:890` |
| C375 | a part whose gate result is new: left out, or its edit kept | `test_review_refusals.py:910` |
| C375 | an `applied` or `unverified` row: accepted, the row as it was | `test_review_refusals.py:930` |
| C375 | the `unverified` one is approved again in that review's record | `untested` |
| C375 | `a` over a ledger that cannot be searched: exit 2 | `test_review_refusals.py:943` |
| C375 | `m` on H: a `chosen` match on H | `test_review_refusals.py:845` |
| C375 | `a` on a row matched to another entry: a confirm of that one | `test_review_refusals.py:854` |
| C376 | H and its copy on one line, either deleted: exit 5 under G5 | `test_review_refusals.py:722` |
| C376 | C233's third copy: G3 alone, then G5 | `test_review_refusals.py:741` |
| C376 | matched to another entry, an account typed over: G5 | `test_review_refusals.py:768` |
| C376 | that other entry deleted: G4 | `test_review_refusals.py:768` |
