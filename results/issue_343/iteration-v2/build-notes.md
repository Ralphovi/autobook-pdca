# Build notes: review-file case audit (issue #343), iteration 2

Base: `381c998` (`pdca-integrate: issue_342`). The patch adds three files under `tests/` and
strengthens assertions in `tests/test_review_refusals.py`. Nothing under `src/` or `docs/`
changes, and no case in v1 was corrected.

## For SUMMARY §6 (human decisions)

1. **NEEDS-HUMAN: four code defects** (20 parts listed `defect`, all "to file"). Drafts A to D.
2. **NEEDS-HUMAN: 191 parts in 113 cases are `untested`** under the limit of 60. Draft F.
   Some could book, approve or release something if they went wrong; they are named there.
3. **NEEDS-HUMAN: the previous split (C352 to C357) has no issue.** Draft E.
4. #344 does not start while the list holds `untested` or `defect` (brief, criterion 6).
5. **The limit costs coverage.** 25 tests that iteration 1 wrote, and that passed, are not in
   this patch, because I read "at most 60 parts get new tests" strictly (listed below, *What
   made room*). If you raise the limit, they can be taken from `iteration-v1/patch.diff`.
6. C4-verify reports UNVERIFIABLE (exit 77), as the brief expects: only tests change.

## What changed

| File | Content |
|---|---|
| `tests/review_file_cases.py` | The list: every case of *Conformance* (`docs/design/specs/review-file/v1.md:2435`), its parts, and per part the tests or the reason |
| `tests/test_review_file_cases.py` | The comparison (`failures`, a function of v1's text, the list and the test names), the real comparison, and the permanent failure tests |
| `tests/test_review_file_examples.py` | 47 behaviour tests |
| `tests/test_review_refusals.py` | No new test. C360 and C361 now assert `pending` and the reason of the refusal; the G5 refusals now assert the whole message, so nothing can be quoted (C331) |

## Counts

| | Brief (`b78e296`) | Now (`381c998`) |
|---|---|---|
| Cases | 232 | 260 |

| Parts | Number | Cases touched |
|---|---|---|
| All | 608 | 260 |
| Covered by existing tests alone | 258 | 152 |
| Covered by a new test | 60 (47 tests; C243 also has an existing one) | 36 |
| `unbuilt` | 79 (#127: 42, #38: 14, #46: 2, #41: 1, no issue: 20) | 56 |
| `defect` | 20 | 12 |
| `untested` | 191 | 113 |

The number of parts rose from 557 because parts that hid several outcomes were split.

## How the carry-forward was answered

After iteration 1 the reviewer found wrong citations by sampling, so I read **every** cited
test against its part again, not only the ones named.

| Finding | Answer |
|---|---|
| Citations to functions pytest does not collect | The names now come from `pytest --collect-only` in another process, as the gate selects them (`collected_names`). A helper with `__test__ = False`, a fixture and a nested function are no names: `test_only_what_pytest_collects_is_a_test`. |
| A blank label is accepted | It fails: `test_a_part_without_a_label_fails`. |
| `Unbuilt` accepts any issue number | Only #38, #41, #46 and #127; "no issue" only for the previous split. Tested. |
| C222: three wrong citations | Three new tests on a review written after the edit: lines, offer, `held_match`; withdrawal as written and without the row; `m` on Q'. |
| C225 "written" | New test, pending and approved: line mark, row status, offer, `held_match`, as written, `a`. Expense typed over: existing test `test_a_create_over_a_lost_match_is_refused`. |
| C187 and C188 without the row; also C46 | New test on `unverified` rows that hold a `chosen` or a `search` match. |
| C187 `held_match` | Split: `chosen` is covered; `search` and the create are `untested`. |
| C200 and C221 "Q edited" | New tests that edit Q. "Q deleted, without the row" too. |
| C341 applied, account gone | `untested` in a part of its own: a wrong result refuses a file and books nothing. |
| C96 passes if both edits are discarded | It asserts the saved accounts with their amounts. |
| C331 | Six parts. C353 is under the previous split. The rest that has no test is `untested`. |
| C336, C242, C322 | Split; the files without a test are `untested`. |
| C77, C97 | Renderer evidence cited; "the command finds the fee entry" is `unbuilt` (#127). |
| C356, C360, C361 | Split into their outcomes; so are C352 to C355, C357 and C372. |

The full reading found more than the review did. Corrected the same way: C24, C25, C26, C34,
C44, C45, C13 (`a`), C49, C53, C75, C84, C98, C101, C104, C105, C107, C122, C126 to C129, C136,
C152, C175, C190, C205, C206, C223, C227, C228, C230, C231, C233, C235, C237, C318, C320, C324
and C342. The most telling: C205 and C206 cited a test whose later decision was not a later
choice; C122 and C228 never checked that `s` clears the match.

## What made room for the new tests

The limit counts parts here, the strictest reading: a part counts if any test of the new
module is named for it. Iteration 1 had 62 such parts. Dropped, with their parts now `untested`
(C104 is covered by an existing test instead):

- Refusals of `u` marks, which `decide` refuses today anyway (#127): C8, C67, C68, C111.
- A record or offer that no command writes, or the same code as a test that stayed: C52 (as
  C51), C60, C85, C92, C93, C177 (`m` on an unnamed line), C198 (`a`, as C177).
- A wrong result would only refuse a file or keep a row back: C14 (after edits), C53, C90 (two),
  C106, C119, C124 (P2 booked), C134 (after the edit), C143, C144 (after `s`), C339 (two).
- Next lowest after these: C175 (`s`), C228 (the row of C6).
- C128 had no new test in iteration 1. Its existing citation tests a variant (P deleted, another
  account typed), so it is `untested` now.

The room went to wrong release, approval and withdrawal: C13, C44, C45, C46, C122, C187, C188,
C200, C205, C206, C221, C222, C225 and C228.

## Why this shape

- The list is a Python module: the comparison needs no parser for it, and ruff (F601) rejects a
  repeated case or label, which a dict would swallow.
- pytest collects the names, not `ast`. Collecting the whole suite takes about 1.5 s. Importing
  the modules and reading `__test__` would copy pytest's rules.
- The comparison cannot check that `untested` keeps to the limit, or that a named test really
  covers its part. The first is a one-time condition; the second is the audit, done by reading.
- C331 may name "no issue" though it is not a case of the previous split, because it asks for the
  refusals of all cases, C353 among them.

## Results

- `./engine/nox.sh gate`: all sessions pass (fmt, lint, types, test-3.14: 4855 passed and 15
  deselected, licences, typos, docs).
- gitleaks finds nothing in the patch. The patch applies to `381c998`.
- Only Python 3.14 was run here; CI runs the rest.

## Refuting the tests

**(a) Genuine red?** Yes.
- The comparison: a dropped case, a misspelt test name, a cited helper and a cited fixture each
  turned the real comparison red. Switching off each check of `failures` turned its own
  permanent test red (7 of 7).
- The behaviour tests check code as it is, so there is no fix to revert. In its place I broke
  `decide.py`, `review_parser.py` and `review_file.py` at 28 points, one at a time, and restored
  them. Each of the 47 tests went red under at least one. These include three of the reviewer's
  surviving mutations: a lost `chosen` match that pre-marks the first line (C222), a lost
  `search` match that names the edited line (C225), and an omitted `unverified` row that is
  withdrawn (C187). I did not run the one on C341, because that part is `untested`.
  This shows that each test can fail, not that it fails for every way its part could break.
- One of my first breakages (`?` on a `pending` row treated as a withdrawal) turned nothing red,
  because it changes nothing for a `search` match. I replaced it with one that changes the row.

**(b) Production path?** Yes. The tests run `autobook decide`, `review-file` and `propose`
through `cli.main`. Where no command reaches a state (rows `applied` or `unverified`, a review
of an `approved` row), the status is set in staging by hand, and the production renderer and
store write and record the file. No mock and no copy of the logic.

**(c) Fixture includes the fault?** Yes for the parts claimed: the edit, the copy, the deletion or
the closed account is really in the ledger. The exceptions are in the next table.

## Doubtful cases and how each was judged

No case was corrected. In each contradiction found, the code falls short of v1's own requirement
(R4, G2, G4, R10/R11), so the case is not the thing that is wrong.

| Case, part | Judgement |
|---|---|
| C1 to C4 | `test_review_no_reject.py` uses these as its own labels; none counts as evidence. |
| C7, C9 | The mark and the decoding are tested; what rests on a recorded `u` is not. |
| C44, C46, C187, C188 | The tests set every candidate line to `-`, as v1 writes it, because the renderer marks a `chosen` match `m` (defect A). So "saved as written" on a `chosen` match stays `defect`; "without the row" does not depend on that mark. |
| C180, C199: `m` on an edited entry, "exit 5 under G2" | `defect`. `decide` does exit 5, but because of defect B, before G2 looks at the entry. |
| C180: `a` after the edit of T | Covered by the C179 test: the same rows, edit and mark. |
| C200, C205 | The state of F10 is set by hand, and only the renderer writes F10. In C205 the later choice of R and the `?` are set in staging too. |
| C206: F7 again on the applied row | Covered by the C14 retry test. That file has a typed `m` where F7 has a pre-marked one; both decode to the same match. |
| C127: approved, saved as written | F4 is written while the row is `pending` and saved after the approval. |
| C132, C168 | On a real trade row with a booked entry. C168's `chosen` state is set by hand. |
| C141 | On `s` a `search` match stays on the row and only the claim goes, as the case says. |
| C175: `m` with an account typed over | Tried on a `chosen` and a `search` match, since an `m` on the `chosen` one is refused by defect B anyway; the test asserts the reason of the edit. |
| C231 | Covered parts use an entry the user edited, where the case changes the configuration. What the configuration change itself does is `untested`. |
| C96, C107, C235, C351 | Same shape as the case's example, other accounts and amounts. |

## Draft issues

### A. `review-file` marks `m` on an `unverified` row
R4 (`v1.md:1324`, open question 33 at `v1.md:3386`) says no candidate line of an `unverified`
row is marked. `src/autobook/pipeline/review_file.py:920-922` marks a `chosen` or `rebound` match
whatever the status. Parts: C44, C187, C188, C190, C199. `review-file` lists `pending` rows only
today, so it takes #38 for a user to see it.

### B. `decide` refuses `m` on an `unverified` row's `chosen` match
G2 (`v1.md:1022-1031`) accepts a re-asserted match where the row is `approved` or `unverified`.
`_check_reasserted` (`src/autobook/pipeline/decide.py:826`, called at `:954`) accepts `approved`
only, so the reapproval exits 5 with "the row no longer holds the match the review showed".
Parts: C45, C180, C189, C190, C197, C198, C199. With A, a renderer's file for such a row, saved
as written, is refused as a whole. Fix both together, before #38 lists `unverified` rows.

### C. `s` keeps a lost `chosen` match on a `pending` row
The table (`v1.md:914`) and G4 clear a lost `chosen` match on a `pending` row on `s`; v1 calls this
its own choice (`v1.md:3560`). `src/autobook/pipeline/decide.py:767` clears it on `approved` rows
only. The row ends `skipped` with the lost entry still in `matched_entry`. Parts: C228 (two).
Found in iteration 1 by running it.

### D. A trade line shown as `(none)` takes a typed account
R10/R11 and C239 want exit 5. `src/autobook/pipeline/review_parser.py:538` knows a trade line only
by the clearing account staging holds. v1's open question 58 (`v1.md:3571`) records this, and
says every trade line shows `(none)` until #127. Part: C239 (one). Judged from the code and v1,
not run. It could be folded into #127.

### E. The previous split is not built (C352 to C357)
v1 specifies it and says it is not built; no issue builds it. Title: *Build the previous split of
review-file v1*. Scope: the `previous_split` comment and posting lines (R10), its offer and
searches (R3), and the six cases, with C353's refusal under C331.

### F. 191 parts of the review-file cases have no test
Title: *Test the review-file case parts left `untested`*. They are the `Untested()` entries of
`tests/review_file_cases.py`. Do first those that could book, approve or release something if
wrong: C225 (the copy, and P moved), C230 (approved and applied), C152 (the later review), C226,
C228, C229, C231, C210 and C211. For 25 of the parts, tests exist in `iteration-v1/patch.diff`.
Per case (parts):

C5 (1), C8 (1), C9 (1), C10 (2), C11 (1), C13 (1), C14 (1), C18 (1), C22 (1), C23 (1), C24 (2),
C25 (1), C28 (1), C32 (1), C34 (1), C52 (1), C53 (1), C60 (1), C65 (1), C67 (1), C68 (1), C75
(2), C81 (1), C84 (1), C85 (1), C86 (1), C89 (1), C90 (2), C92 (1), C93 (1), C95 (1), C102 (1),
C103 (1), C106 (1), C107 (1), C111 (1), C113 (1), C116 (1), C119 (1), C124 (1), C127 (1), C128
(1), C134 (1), C141 (1), C143 (1), C144 (1), C152 (4), C175 (1), C177 (1), C180 (3), C187 (1),
C190 (2), C192 (1), C198 (1), C199 (3), C204 (1), C205 (1), C206 (1), C209 (2), C210 (4), C211
(5), C222 (1), C223 (3), C224 (4), C225 (9), C226 (5), C227 (3), C228 (6), C229 (5), C230 (9),
C231 (4), C232 (2), C233 (3), C234 (1), C235 (2), C236 (1), C237 (1), C238 (2), C242 (2), C300
(1), C301 (1), C303 (1), C304 (1), C305 (1), C308 (1), C309 (1), C313 (1), C314 (1), C315 (1),
C316 (1), C317 (1), C318 (1), C320 (2), C321 (1), C322 (1), C325 (1), C326 (3), C327 (1), C328
(2), C330 (1), C331 (1), C332 (1), C334 (1), C335 (2), C336 (4), C337 (1), C338 (1), C339 (2),
C341 (1), C342 (3), C344 (3), C345 (1), C348 (1)

## Where the test for every part is

`path:line` of each test function in the patched tree.

| Case | Part | Test or reason |
|---|---|---|
| C1 | two `m` on one entry, EUR and GBP: chosen matches | `tests/test_review_candidates.py:880` |
| C2 | two `m` on one entry in one currency: exit 5 | `tests/test_decide.py:695`; `tests/test_review_candidates.py:1491` |
| C3 | `m` on the row line: exit 5 | `tests/test_decide.py:641` |
| C4 | an unknown candidate ID: exit 5 | `tests/test_decide.py:1099` |
| C5 | date edited: exit 5 | `tests/test_review_candidates.py:1344` |
| C5 | amount edited: exit 5 | `tests/test_review_candidates.py:1344` |
| C5 | account edited: exit 5 | `tests/test_review_candidates.py:1344` |
| C5 | currency edited: exit 5 | untested |
| C6 | `a` on an automatic trade match: a `search` match | `tests/test_decide.py:1196`; `tests/test_review_candidates.py:429` |
| C7 | `u` on the proposed line: decoded as a create | `tests/test_decide.py:1196` |
| C7 | the create recorded, `matched_entry` cleared | unbuilt, #127 |
| C8 | `s` with `u` on the proposed line: exit 5 | untested |
| C9 | `-` written on the proposed match's line | `tests/test_review_file.py:631` |
| C9 | `a` records a `search` match, not a create | untested |
| C10 | one line of kind `m` for an entry two searches find | untested |
| C10 | `lines` holds it once, `shown` in both screens | untested |
| C11 | the amount column shows the movement in the row's currency | untested |
| C13 | F1 saved again: exit 3 | `tests/test_decide.py:720` |
| C13 | F6 written: offer `full`, `held_match` null, R's line | untested |
| C13 | F6 saved with `?`: unchanged | `tests/test_decide.py:1020` |
| C13 | F6 without the row: unchanged | `tests/test_decide.py:1020` |
| C13 | F6 with `s`: unchanged | `tests/test_decide.py:1020` |
| C13 | F6 with `a`: the create reapproved | `tests/test_review_file_examples.py:628` |
| C13 | F6 with `m` on R: exit 5 | `tests/test_review_file_examples.py:641` |
| C14 | retry of the create: nothing changes | `tests/test_decide.py:1050` |
| C14 | retry of the confirm and the match: nothing changes | `tests/test_review_file_examples.py:258` |
| C14 | the create typed over: exit 5 | `tests/test_review_file_examples.py:264` |
| C14 | `s` on an applied row: exit 5 | `tests/test_decide.py:1050` |
| C14 | `m` on another entry: exit 5 | `tests/test_review_file_examples.py:273` |
| C14 | after P and Q are edited the first file is accepted | untested |
| C16 | two identical entries: one line with the number 2 | `tests/test_review_candidates.py:1314` |
| C17 | `m` on that line: exit 5 | `tests/test_decide.py:1153` |
| C18 | offer `no_create_multi` and its comment | `tests/test_review_file.py:543`; `tests/test_review_file.py:631` |
| C18 | one candidate line with the number 2 | `tests/test_review_candidates.py:1314` |
| C18 | `entries` holds two identities, each with `count` 1 | untested |
| C19 | `m` on a line of two identities: exit 5 | `tests/test_review_candidates.py:1314` |
| C20 | `m` on a destination-only line: exit 5 | `tests/test_review_candidates.py:1054` |
| C21 | an approved create | `tests/test_review_candidates.py:1054` |
| C21 | the entry is in `shown.exact` under the destination | `tests/test_review_candidates.py:1054` |
| C22 | `a` on a trade line without candidate: create over an empty `shown.exact` | untested |
| C23 | the same row at `?`: `approved` null | untested |
| C24 | row `?`, `m` on Q, `-` on R | `tests/test_review_file.py:631` |
| C24 | `held_match` chosen | `tests/test_review_file.py:721`; `tests/test_review_file.py:543` |
| C24 | the offer of that approved row is `full` | untested |
| C24 | the pending row: both lines `-`, `held_match` null | untested |
| C25 | F7 saved as written keeps the match | `tests/test_review_candidates.py:2298` |
| C25 | the approval moves to F7's record | untested |
| C26 | the `m` cleared: withdrawn and released | `tests/test_review_no_reject.py:305` |
| C27 | the next review marks `m`, `held_match` chosen | `tests/test_review_file.py:721` |
| C28 | saved as written: a row keeps its match and takes the approval | `tests/test_review_candidates.py:2298` |
| C28 | both rows of the conversion keep theirs | untested |
| C32 | written: one line, no `m`, the held form of `held_match` | `tests/test_review_file.py:543`; `tests/test_review_file.py:631` |
| C32 | saved as written: accepted, the approval moves | `tests/test_review_candidates.py:2298` |
| C32 | without the row: the same | `tests/test_review_candidates.py:2323` |
| C32 | `u` on the line: exit 5 | untested |
| C32 | `apply` queues the row | unbuilt, #38 |
| C33 | a `search` match: no `m`, `held_match` search | `tests/test_review_file.py:721` |
| C33 | an applied row: lines `-`, `held_match` null | `tests/test_review_file.py:721` |
| C34 | the first review with `m`: a chosen match | `tests/test_review_no_reject.py:305`; `tests/test_decide.py:946` |
| C34 | G with `m` cleared and `u` on N: withdrawn, N judged | unbuilt, #127 |
| C34 | G saved as written: exit 5 | `tests/test_decide.py:1288` |
| C34 | the first review's `m` again: chosen again | untested |
| C34 | N stays covered after it | unbuilt, #127 |
| C34 | H saved as written: approval and judgement unchanged | unbuilt, #127 |
| C34 | H with `m` cleared: the match withdrawn | `tests/test_review_no_reject.py:305` |
| C34 | H with `m` cleared: the judgement kept | unbuilt, #127 |
| C34 | J with `u` cleared: the judgement ended | unbuilt, #127 |
| C36 | `u` recorded under `unrelated`, status unchanged | unbuilt, #127 |
| C39 | a second copy of the judged entry shares its line, `-` | unbuilt, #127 |
| C44 | U1 saved as written, creates: nothing recorded | `tests/test_decide.py:1020`; `tests/test_review_no_reject.py:362` |
| C44 | U1 saved as written, the `search` match: nothing recorded | `tests/test_review_file_examples.py:610` |
| C44 | U1 saved as written, rows with a `chosen` match: accepted | defect, to file: `review-file` marks `m` on the `chosen` match of an `unverified` row, where R4 writes no `m` under such a row. |
| C45 | `m` on the chosen match of X: reapproval | defect, to file: `decide` refuses an `m` on an `unverified` row's `chosen` match as no longer held, although G2 accepts it on an `unverified` row. |
| C45 | `a` on the create: reapproval | `tests/test_review_file_examples.py:628` |
| C45 | `m` on X and on M: both reapproved | defect, to file: `decide` refuses an `m` on an `unverified` row's `chosen` match as no longer held, although G2 accepts it on an `unverified` row. |
| C46 | `s` on a create: nothing recorded | `tests/test_decide.py:1020` |
| C46 | a row with a chosen match deleted: nothing recorded | `tests/test_review_file_examples.py:618` |
| C46 | a changed gate result: the row left out and reported | `tests/test_review_file_examples.py:650` |
| C48 | V saved after `resolve --reject`: exit 3 | `tests/test_decide.py:720` |
| C49 | never `a`, a no-create comment, the offers | `tests/test_review_file.py:543`; `tests/test_review_file.py:631` |
| C50 | `a` on a `no_create` row: exit 5 | `tests/test_review_no_reject.py:175` |
| C51 | `a` with a typed account on a rule-excluded row: exit 5 | `tests/test_review_file_examples.py:817` |
| C52 | `a` with a typed account on an `out_of_scope` row: exit 5 | untested |
| C53 | a create over the empty set | untested |
| C54 | `m` on a `no_create` row: a chosen match | `tests/test_review_no_reject.py:305` |
| C55 | EUR and GBP rows both take one entry | `tests/test_review_candidates.py:880` |
| C57 | `s` on a `no_create` row: exit 5 | `tests/test_review_no_reject.py:175` |
| C59 | `s` on a `no_create_multi` row: skipped | `tests/test_review_no_reject.py:218` |
| C60 | the offer is the record's, not the comment's | untested |
| C62 | offer `full` for an ordinary multi-currency row | `tests/test_review_candidates.py:807` |
| C63 | the ID of an `m` line | `tests/test_review_candidates.py:429` |
| C63 | the ID of an `e` line | `tests/test_review_candidates.py:1054` |
| C64 | `(split)` and every posting in order | `tests/test_review_candidates.py:1720` |
| C65 | an edited candidate description is not compared | untested |
| C66 | an edited posting-line amount: exit 5 | `tests/test_decide.py:1099` |
| C67 | `a` with two `u`: exit 5 | untested |
| C68 | `a` with `u` on another entry only: exit 5 | untested |
| C70 | an `e` line in GBP, in `shown.settlement` | unbuilt, #127 |
| C71 | `m` on an `e` line: exit 5 | `tests/test_review_candidates.py:1054`; `tests/test_review_candidates.py:1037` |
| C72 | `lines` holds the GBP movement | unbuilt, #127 |
| C73 | written: `(split)` amount, posting lines, null in `lines` | `tests/test_review_file.py:965` |
| C73 | computed from the ledger for the settlement row | unbuilt, #127 |
| C74 | one record object, `approved` and `unrelated` null | `tests/test_review_file.py:543` |
| C75 | `shown.exact` present and empty | untested |
| C75 | `shown` has no `settlement` member | untested |
| C76 | `units` is a string, no float | `tests/test_review_file.py:965`; `tests/test_review_file.py:1010` |
| C77 | offer `no_create` and its comment | `tests/test_review_file.py:543`; `tests/test_review_file.py:631` |
| C77 | the fee entry in `shown.settlement`, as the renderer is handed it | `tests/test_review_file.py:788` |
| C77 | the command finds the fee entry | unbuilt, #127 |
| C78 | `a` on that row: exit 5 | `tests/test_review_no_reject.py:175` |
| C79 | `u` recorded, status unchanged | unbuilt, #127 |
| C80 | `s` with `u` on evidence: skipped, judged | unbuilt, #127 |
| C81 | an amount typed over `(split)`: exit 5 | untested |
| C82 | the settlement entry's line and `shown` | unbuilt, #127 |
| C83 | `u` recorded under the settlement account | unbuilt, #127 |
| C84 | an `e` line, in `lines` and `shown.transfer` | `tests/test_review_candidates.py:1037`; `tests/test_review_candidates.py:1175` |
| C84 | offer `no_chosen_match` | untested |
| C85 | a record holding an entry no line shows: exit 5 | untested |
| C86 | the evidence line holds `units` `0.1260` | untested |
| C87 | two candidate lines, offer `no_chosen_match` | `tests/test_review_candidates.py:783` |
| C88 | `m` where none is offered: exit 5 | `tests/test_review_candidates.py:783` |
| C89 | one `e` line, its comment, amount and `shown.exact` | `tests/test_review_candidates.py:1244` |
| C89 | offer `no_chosen_match` and the fields of `lines` | untested |
| C90 | `a`: a create bound under both destinations | untested |
| C90 | that line's amount edited: exit 5 | untested |
| C91 | an unsearched own account typed over: queued, edit kept | `tests/test_review_candidates.py:2169` |
| C92 | an occurrence no line shows: exit 5 | untested |
| C93 | counts that agree: a create | untested |
| C94 | a candidate line twice: exit 5 | `tests/test_review_candidates.py:1344` |
| C95 | a posting line twice: exit 5 | untested |
| C96 | split accounts exchanged: queued, both edits kept | `tests/test_review_file_examples.py:867` |
| C97 | one `m` line, `(split)`, both posting lines, no comment | `tests/test_review_file.py:631` |
| C97 | offer `fx_confirmation`, `fx_offered` true | `tests/test_review_file.py:543` |
| C98 | `m`: a chosen match | `tests/test_review_candidates.py:696` |
| C99 | `u` recorded under `unrelated` | unbuilt, #127 |
| C100 | the next review: `no_chosen_match`, judgement kept | unbuilt, #127 |
| C101 | saved as written: accepted, the row stays queued | `tests/test_review_candidates.py:429`; `tests/test_review_refusals.py:875` |
| C101 | the judgement stays in force | unbuilt, #127 |
| C102 | `u` under `no_chosen_match`: exit 5 | untested |
| C103 | what is written for a price-balanced entry | untested |
| C104 | `m` on a line not offered: exit 5 | `tests/test_review_candidates.py:696` |
| C105 | `m` on the offered line: a chosen match | `tests/test_review_candidates.py:696` |
| C106 | `a`: a create over all three entries | untested |
| C107 | offer `full` | `tests/test_review_candidates.py:2126` |
| C107 | `fx_offered` false | untested |
| C107 | `a` with the account unchanged aborts | `tests/test_review_file_examples.py:889` |
| C108 | the judgement still covers P and F | unbuilt, #127 |
| C109 | F's `u` cleared: covers P only | unbuilt, #127 |
| C110 | `a` on a no-create row: exit 5 | `tests/test_review_no_reject.py:175` |
| C111 | `a` with a kept `u`: exit 5 | untested |
| C112 | the `u` cleared: an approved create | `tests/test_review_candidates.py:1054` |
| C112 | the judgement ends, `unrelated` null | unbuilt, #127 |
| C113 | what is written for the transfer into a multi-currency account | untested |
| C114 | `m` on that line: a chosen match | `tests/test_review_refusals.py:830` |
| C115 | `m` under `full` with `fx_offered` false: a chosen match | `tests/test_review_candidates.py:2126` |
| C116 | offers and `held_match` of F1's rows | untested |
| C117 | F1 saved as written: a confirm | `tests/test_review_candidates.py:429` |
| C117 | `apply --from` reads the same confirm | unbuilt, #38 |
| C119 | `s`, then `m`: skipped, then a chosen match | untested |
| C120 | Q claimed since: exit 5 | `tests/test_review_candidates.py:1411` |
| C122 | `s` over the lost match: skipped, cleared | `tests/test_review_file_examples.py:288` |
| C122 | `a` over it: exit 5 | `tests/test_review_file_examples.py:280` |
| C122 | `m` on R over it: exit 5 | `tests/test_review_candidates.py:1532` |
| C122 | `?` over it: pending, cleared | `tests/test_review_candidates.py:1532` |
| C124 | a copy of Q: the whole file refused | `tests/test_review_file_examples.py:299` |
| C124 | P2 booked since: a confirm of P | untested |
| C124 | `apply` queues the row later | unbuilt, #38 |
| C125 | one row releases Q, another takes it | `tests/test_review_candidates.py:1491` |
| C126 | `a`, then `m` on Q: the create replaced | `tests/test_review_file_examples.py:309` |
| C126 | `m` on Q again: seen again | `tests/test_review_candidates.py:2298` |
| C126 | `m` on R: Q released | `tests/test_review_file_examples.py:321` |
| C126 | `a`: a create, R released | `tests/test_decide.py:455` |
| C126 | `?`: pending, no approval | `tests/test_decide.py:424`; `tests/test_review_candidates.py:2202` |
| C127 | written while pending: `?`, one `-` line with 2 | `tests/test_review_candidates.py:515`; `tests/test_review_candidates.py:1314` |
| C127 | pending, saved as written: unchanged | `tests/test_review_file_examples.py:332` |
| C127 | pending, `a`: exit 5 | `tests/test_review_candidates.py:2011` |
| C127 | approved, saved as written: withdrawn, match kept | `tests/test_review_file_examples.py:341` |
| C127 | approved, `a`: exit 5 | untested |
| C128 | `s`, then `a`: a create, the match cleared | untested |
| C129 | F4, an own account typed over: queued, edit kept | `tests/test_review_candidates.py:515`; `tests/test_review_refusals.py:819` |
| C129 | F4, an expense typed over: a create | `tests/test_review_candidates.py:2011` |
| C129 | F1, an expense typed over: a create, not a confirm | `tests/test_decide.py:1233`; `tests/test_review_refusals.py:804` |
| C132 | `m` on the confirmed match: chosen | `tests/test_review_file_examples.py:782` |
| C134 | `?` or no row: the confirm withdrawn, match kept | `tests/test_review_file_examples.py:357` |
| C134 | after P is edited: the same, no new revision | untested |
| C136 | a copy joins the held match: exit 5 | `tests/test_review_candidates.py:2366` |
| C136 | Autobook's entry edited: exit 5 | `tests/test_review_candidates.py:1393`; `tests/test_review_candidates.py:2346` |
| C141 | `s` on b8d1c4, twice: released, then nothing | `tests/test_review_file_examples.py:368` |
| C141 | `s` on c9e2d5: skipped | `tests/test_decide.py:838` |
| C141 | that `s` again: nothing changes | untested |
| C141 | `s` after C117: released | `tests/test_review_file_examples.py:380` |
| C142 | a closed account typed over: exit 5 | `tests/test_decide.py:641` |
| C142 | a closed clearing account: that row queued | `tests/test_decide.py:661` |
| C143 | F1 after the `s`: a confirm again | untested |
| C143 | C7's file with `u` cleared: a confirm | unbuilt, #127 |
| C144 | after C117, typed over: queued, match stays | `tests/test_review_file_examples.py:393` |
| C144 | after the `s`: queued, match cleared | untested |
| C150 | F4's `a` on the applied confirm: exit 5 | `tests/test_review_file_examples.py:407` |
| C151 | C7's file again: nothing changes | unbuilt, #127 |
| C151 | C6's file: exit 5 | `tests/test_review_file_examples.py:420` |
| C152 | F1 without the rows, a create applied: unchanged | `tests/test_decide.py:1050` |
| C152 | F1 with `?`: unchanged | untested |
| C152 | F1 with `s`, a create applied: exit 5 | `tests/test_decide.py:1050` |
| C152 | the later review: lines `-`, `held_match` null | `tests/test_review_file.py:721` |
| C152 | the later review saved as written: unchanged | untested |
| C152 | its `a`: exit 5 | untested |
| C152 | its `s`, a create applied: exit 5 | `tests/test_decide.py:1050` |
| C152 | its `m` on Q': exit 5 | untested |
| C152 | the next `apply` returns the rows | unbuilt, #38 |
| C168 | `a` over a match the later review did not show: exit 5 | `tests/test_review_file_examples.py:796` |
| C174 | an own account typed over, `a`, `s` or `?`: exit 5 | `tests/test_review_file_examples.py:667` |
| C175 | an expense typed over, `?` or `a`: exit 5 | `tests/test_review_no_reject.py:206`; `tests/test_decide.py:1038` |
| C175 | with `s`: exit 5 | untested |
| C175 | `m` on X with an account typed over X's row: exit 5 | `tests/test_review_file_examples.py:678` |
| C177 | `m` on another candidate: exit 5 | `tests/test_review_file_examples.py:688` |
| C177 | `a` over the match: exit 5 | `tests/test_review_file_examples.py:695` |
| C177 | `m` on a line the record does not name: exit 5 | untested |
| C179 | `m` on a `search` match: reapproved as chosen | `tests/test_review_file_examples.py:702` |
| C179 | `a`: the confirm reapproved | `tests/test_review_file_examples.py:711` |
| C179 | after T is edited: exit 5 | `tests/test_review_file_examples.py:720` |
| C179 | a stale confirm: exit 5 | `tests/test_review_file_examples.py:728` |
| C180 | `m` on the edited X: exit 5 under G2 | defect, to file: `decide` refuses every `m` on an `unverified` row's `chosen` match before G2 looks at the entry, so G2's refusal of an edited one is never made. |
| C180 | `m` on Y after the edit: exit 5 | untested |
| C180 | saved as written or with `s`: nothing recorded | untested |
| C180 | `a` after the edit of X: exit 5 | untested |
| C180 | `a` after the edit of T: exit 5 | `tests/test_review_file_examples.py:720` |
| C187 | U1 and U2: every candidate line `-` | defect, to file: `review-file` marks `m` on the `chosen` match of an `unverified` row, where R4 writes no `m` under such a row. |
| C187 | `held_match` of a `chosen` match | `tests/test_review_file.py:721` |
| C187 | `held_match` of a `search` match, and null for a create | untested |
| C187 | U2 saved as written: nothing recorded | defect, to file: `review-file` marks `m` on the `chosen` match of an `unverified` row, where R4 writes no `m` under such a row. |
| C187 | U2 without the row: nothing recorded | `tests/test_review_file_examples.py:618` |
| C188 | U2 after the row is proposed again: exit 3 | `tests/test_decide.py:720` |
| C188 | U5 written: both lines `-` | defect, to file: `review-file` marks `m` on the `chosen` match of an `unverified` row, where R4 writes no `m` under such a row. |
| C188 | U5 `held_match` names M | `tests/test_review_file.py:721` |
| C188 | U5 saved as written: nothing recorded | defect, to file: `review-file` marks `m` on the `chosen` match of an `unverified` row, where R4 writes no `m` under such a row. |
| C188 | U5 without the row: nothing recorded | `tests/test_review_file_examples.py:618` |
| C189 | `m` on M: reapproved | defect, to file: `decide` refuses an `m` on an `unverified` row's `chosen` match as no longer held, although G2 accepts it on an `unverified` row. |
| C189 | `apply --from` records the same | unbuilt, #38 |
| C190 | with a copy: one line, `-`, its comment | `tests/test_review_no_reject.py:362` |
| C190 | with a copy: the number 2, `held_match` null | untested |
| C190 | with a copy, saved as written or without the row | untested |
| C190 | `m` on that line: exit 5 | `tests/test_review_no_reject.py:362` |
| C190 | copy removed: both lines `-` | defect, to file: `review-file` marks `m` on the `chosen` match of an `unverified` row, where R4 writes no `m` under such a row. |
| C190 | copy removed, saved as written: nothing recorded | defect, to file: `review-file` marks `m` on the `chosen` match of an `unverified` row, where R4 writes no `m` under such a row. |
| C190 | copy removed, `m` on M: reapproved | defect, to file: `decide` refuses an `m` on an `unverified` row's `chosen` match as no longer held, although G2 accepts it on an `unverified` row. |
| C191 | judgements on an `unverified` row over later reviews | unbuilt, #127 |
| C192 | written with a copy: one line, `-`, `held_match` null | untested |
| C192 | `u` on it and the reviews after | unbuilt, #127 |
| C193 | `u` on the row's own entry: exit 5 | unbuilt, #127 |
| C194 | `u` beside an own entry, on D and on Z | unbuilt, #127 |
| C195 | `u` after the `autobook-id` is removed | unbuilt, #127 |
| C196 | `u` after the own entry is edited | unbuilt, #127 |
| C197 | `m` on M: a fresh reapproval | defect, to file: `decide` refuses an `m` on an `unverified` row's `chosen` match as no longer held, although G2 accepts it on an `unverified` row. |
| C198 | `a` on the chosen match: exit 5 | untested |
| C198 | `a` with `m`: exit 5 | `tests/test_decide.py:1099` |
| C198 | `m`: approved again | defect, to file: `decide` refuses an `m` on an `unverified` row's `chosen` match as no longer held, although G2 accepts it on an `unverified` row. |
| C199 | `m` on the edited M: exit 5 under G2 | defect, to file: `decide` refuses every `m` on an `unverified` row's `chosen` match before G2 looks at the entry, so G2's refusal of an edited one is never made. |
| C199 | the review written after the edit | untested |
| C199 | it saved as written: nothing recorded | untested |
| C199 | `m` on M': exit 5 | untested |
| C199 | Autobook's M: its line `-`, `held_match` chosen | defect, to file: `review-file` marks `m` on the `chosen` match of an `unverified` row, where R4 writes no `m` under such a row. |
| C199 | Autobook's M: `m` reapproves it | defect, to file: `decide` refuses an `m` on an `unverified` row's `chosen` match as no longer held, although G2 accepts it on an `unverified` row. |
| C200 | a second copy of Q: exit 5 | `tests/test_review_candidates.py:2366` |
| C200 | Q edited, saved as written: exit 5 | `tests/test_review_file_examples.py:439` |
| C200 | Q edited, without the row: exit 5 | `tests/test_review_file_examples.py:439` |
| C200 | Q deleted, saved as written: exit 5 | `tests/test_review_candidates.py:2366` |
| C200 | Q deleted, without the row: exit 5 | `tests/test_review_file_examples.py:439` |
| C204 | written: offer `no_create`, one line, the held comment | `tests/test_review_file.py:631`; `tests/test_review_no_reject.py:305` |
| C204 | `u` on another line under a held match: exit 5 | untested |
| C204 | copy removed, `m` cleared: withdrawn | `tests/test_review_no_reject.py:305` |
| C205 | F10 with `m` on R: chosen, Q released | untested |
| C205 | after R, F10 saved as written: exit 5 | `tests/test_review_file_examples.py:454` |
| C205 | after R, F10 without the row: exit 5 | `tests/test_review_file_examples.py:454` |
| C205 | after `s`, F10 without the row: exit 5 | `tests/test_review_candidates.py:2336` |
| C205 | after `?`, F10 without the row: exit 5 | `tests/test_review_file_examples.py:454` |
| C206 | `m` moved to R, then F7 as written: exit 5 | `tests/test_review_file_examples.py:467` |
| C206 | F7 saved as written: accepted | `tests/test_review_candidates.py:2298` |
| C206 | F7 saved as written again: accepted | untested |
| C206 | F7 again on the applied row: nothing changes | `tests/test_review_file_examples.py:258` |
| C206 | `apply --from` books the match | unbuilt, #38 |
| C209 | written: one line with 2, the held form of `held_match` | untested |
| C209 | saved as written: the match kept | `tests/test_review_candidates.py:2310` |
| C209 | after a copy of A: exit 5 | untested |
| C210 | written: offer `fx_confirmation`, `held_match` chosen | untested |
| C210 | `m` on M: reapproved | untested |
| C210 | `m` on N: exit 5 | untested |
| C210 | `m` on the new entry: exit 5 | untested |
| C211 | with a copy: three `-` lines, `held_match` null | untested |
| C211 | saved as written: nothing recorded | untested |
| C211 | with `m` on M: exit 5 | untested |
| C211 | copy without the id: `held_match` chosen | untested |
| C211 | then `m` on M: reapproved | untested |
| C212 | judgement over T and its copy | unbuilt, #127 |
| C213 | judgement kept while its entries are gone | unbuilt, #127 |
| C214 | judgement over T, its copy and a fee | unbuilt, #127 |
| C221 | pending, P edited, `a`: exit 5 | `tests/test_review_candidates.py:1372` |
| C221 | confirmed, P edited, saved again: exit 5 | `tests/test_review_file_examples.py:429` |
| C221 | pending, Q edited, `m`: exit 5 | `tests/test_review_candidates.py:1372` |
| C221 | chosen, Q edited, saved again: exit 5 | `tests/test_review_file_examples.py:478` |
| C221 | chosen, Q deleted, saved again: exit 5 | `tests/test_review_candidates.py:2366` |
| C222 | written after the edit: Q' and R `-`, `?`, `full`, null | `tests/test_review_file_examples.py:494` |
| C222 | saved as written or without the row: withdrawn | `tests/test_review_file_examples.py:506` |
| C222 | `m` on Q': exit 5 | `tests/test_review_file_examples.py:515` |
| C222 | written after the deletion: R alone | untested |
| C223 | `m` recorded: a chosen match | `tests/test_decide.py:946` |
| C223 | the later review: `m` pre-marked, `held_match` chosen | `tests/test_review_file.py:721` |
| C223 | saved as written: approved again | untested |
| C223 | `m` moved: exit 5 | untested |
| C223 | `s`: skipped, the claim released | untested |
| C223 | after the `s`, saved as written: exit 5 | `tests/test_decide.py:1288` |
| C224 | written: offer `fx_confirmation`, `m` pre-marked | untested |
| C224 | saved as written: approved again | untested |
| C224 | `m` on a line not offered: exit 5 | untested |
| C224 | `m` on the offered line, then as written: exit 5 | untested |
| C225 | written, pending or approved: P' `-`, `?`, the offer, null | `tests/test_review_file_examples.py:538` |
| C225 | pending, saved as written: unchanged | `tests/test_review_file_examples.py:538` |
| C225 | approved, saved as written: withdrawn, match kept | `tests/test_review_file_examples.py:538` |
| C225 | `a`, pending or approved: exit 5 | `tests/test_review_file_examples.py:538` |
| C225 | pending, `m`: exit 5 | `tests/test_review_candidates.py:783` |
| C225 | approved, `m`: exit 5 | untested |
| C225 | an expense typed over: exit 5 | `tests/test_review_candidates.py:1584` |
| C225 | an own account typed over: queued, match kept | `tests/test_review_candidates.py:1602` |
| C225 | `s`, then `a`: skipped, then exit 3 | `tests/test_review_candidates.py:1629` |
| C225 | after `propose`: a confirm of P' | untested |
| C225 | P moved: offer `fx_confirmation`, `fx_offered` | untested |
| C225 | P moved, saved as written: unchanged | untested |
| C225 | P moved, `m`: exit 5 | `tests/test_review_candidates.py:1551` |
| C225 | P moved, `a`: exit 5 | untested |
| C225 | with a copy of P: two lines, `held_match` search | untested |
| C225 | with a copy, `a`: a confirm of the copy | untested |
| C225 | with a copy, `m` on the edited: chosen | untested |
| C225 | P deleted: no line | `tests/test_review_candidates.py:1568` |
| C225 | P deleted, saved as written: unchanged | untested |
| C226 | written: A and A2 `-`, `held_match` null | untested |
| C226 | saved as written: withdrawn | untested |
| C226 | `m` on either line: exit 5 | untested |
| C226 | A2's date moved, saved as written: exit 5 | untested |
| C226 | with `m` cleared: withdrawn | untested |
| C227 | saved as written: withdrawn | `tests/test_review_candidates.py:1532` |
| C227 | saved again as written: exit 3 | `tests/test_review_candidates.py:1532` |
| C227 | saved again with `a` on d3f1a8 or `m` on Q': exit 3 | untested |
| C227 | with an unknown row ID above: exit 5 | untested |
| C227 | without the row, `a` on d3f1a8: created | `tests/test_decide.py:738` |
| C227 | `apply --from`, with and without a change | unbuilt, #38 |
| C227 | the later review: `m` on Q' chosen | untested |
| C228 | `s`, then `m`: skipped and cleared, then exit 3 | `tests/test_review_file_examples.py:527` |
| C228 | after `propose`: `m` on Q' chosen | untested |
| C228 | `a` in the later review: exit 5 | `tests/test_review_file_examples.py:521` |
| C228 | with a copy of R, `a`: exit 5 | untested |
| C228 | typed over to an own account: queued, cleared | `tests/test_review_candidates.py:1602` |
| C228 | then `m`: exit 3 | untested |
| C228 | pending: saved as written unchanged | untested |
| C228 | pending: `m` exit 5 | untested |
| C228 | pending: `s` clears the match | defect, to file: `s` on a `pending` row whose `chosen` match is lost leaves the match on the row, where G4 has it cleared. |
| C228 | claim already gone: `s` clears the match | defect, to file: `s` on a `pending` row whose `chosen` match is lost leaves the match on the row, where G4 has it cleared. |
| C228 | C6: `m` on S, then `a`: exit 5 | untested |
| C229 | trade line: offer `full`, `held_match` null | untested |
| C229 | `m` on P': exit 5 | untested |
| C229 | saved as written: unchanged | untested |
| C229 | `s`: skipped, then `m` exit 3 | untested |
| C229 | C7's file after the edit: exit 5 | unbuilt, #127 |
| C229 | after `propose`: exit 3, then `m` chosen | untested |
| C230 | written: split line, `?`, comment, `fx_confirmation` | `tests/test_review_candidates.py:1676`; `tests/test_review_candidates.py:1852` |
| C230 | `a` on the matched row: created | `tests/test_review_candidates.py:2000` |
| C230 | `a` on the second row in that file: created | untested |
| C230 | the same without comments | untested |
| C230 | saved as written: unchanged | untested |
| C230 | `m` on G: chosen | `tests/test_review_candidates.py:1979` |
| C230 | approved: the same lines and record | untested |
| C230 | approved: `a` creates | untested |
| C230 | approved, as written: the approval withdrawn | `tests/test_review_refusals.py:587` |
| C230 | approved, as written: match and claim kept | untested |
| C230 | approved: `m` chosen | untested |
| C230 | applied: what is written | untested |
| C230 | applied, `a`: exit 5 | untested |
| C231 | written, once the account has a second currency | untested |
| C231 | then `a`: a create, the match released | untested |
| C231 | own account proposed, `a`: exit 5 | `tests/test_review_candidates.py:1852` |
| C231 | own account proposed, an expense typed over: queued | `tests/test_review_candidates.py:1852` |
| C231 | no account proposed: `(none)` and the comment | `tests/test_review_candidates.py:1676`; `tests/test_review_refusals.py:424` |
| C231 | no account proposed, `a`: exit 5 | `tests/test_review_candidates.py:1852` |
| C231 | no account proposed, an expense typed: created | `tests/test_review_candidates.py:1991`; `tests/test_review_refusals.py:424` |
| C231 | no account proposed, Sparbuch typed: queued | untested |
| C231 | the offer `full` under an account or a split proposed | untested |
| C231 | split proposed, `a`: exit 5 | `tests/test_review_candidates.py:1852` |
| C231 | split proposed, the part typed over: queued | `tests/test_review_candidates.py:1852` |
| C231 | split proposed, `(split)` typed over: exit 5 | `tests/test_decide.py:641` |
| C232 | written for the edited H' | untested |
| C232 | `a`, pending or approved: exit 5 | untested |
| C233 | copy without the id: one line, a create | `tests/test_review_candidates.py:2070` |
| C233 | narration differs: two offered lines, a create | untested |
| C233 | unedited copy: `a` exit 5 | `tests/test_review_candidates.py:2038` |
| C233 | other amounts, an `e` line: a create | `tests/test_review_candidates.py:2038` |
| C233 | Sparbuch copy: `a` exit 5 (G5) | `tests/test_review_refusals.py:693` |
| C233 | copy outside the window: a create | untested |
| C233 | identical copy with the id: one line, a create | untested |
| C233 | `m` on a line the copy shares: exit 5 | `tests/test_review_candidates.py:1314` |
| C233 | `m` on G, the copy elsewhere: exit 5 | `tests/test_review_candidates.py:897`; `tests/test_review_candidates.py:1933` |
| C234 | the edit undone and confirmed: `a` creates | `tests/test_review_refusals.py:789` |
| C234 | G deleted: exit 5 | untested |
| C235 | written: no line, `held_match` null | `tests/test_review_candidates.py:1004` |
| C235 | `a`: exit 5 | `tests/test_review_file_examples.py:899` |
| C235 | with J: one line, `fx_confirmation`, `a` exit 5 | untested |
| C235 | from `approved`: the same | untested |
| C236 | a confirm, then the old `a`: exit 5 under G5 | untested |
| C236 | with the version gate: exit 3 | unbuilt, #46 |
| C237 | written: G's line named for `m`, not K's | `tests/test_review_candidates.py:1948` |
| C237 | pending, `a`: a create | `tests/test_review_candidates.py:1948` |
| C237 | approved, `a`: a create | untested |
| C238 | written: the line offered | `tests/test_review_refusals.py:773` |
| C238 | written: offer, comment, `held_match` null | untested |
| C238 | `a` while still offered: a create | `tests/test_review_refusals.py:773` |
| C238 | `a` once regular again: exit 5 | `tests/test_review_candidates.py:2109` |
| C238 | after a confirm from a new review: exit 5 | `tests/test_review_refusals.py:587` |
| C238 | the same where the directive names no currency | untested |
| C239 | written: offer `full` for a queued trade candidate | unbuilt, #127 |
| C239 | `a`: a create over it | unbuilt, #127 |
| C239 | `a` with `u`: exit 5 | unbuilt, #127 |
| C239 | trade line with a judged fee: written and decided | unbuilt, #127 |
| C239 | `(none)`: written | unbuilt, #127 |
| C239 | `(none)`, `a`: exit 5 | unbuilt, #127 |
| C239 | `(none)`, an account typed over it: exit 5 | defect, to file: On a trade line shown with `(none)`, `decide` takes an account typed over it, where a trade line's account is fixed. |
| C239 | `(none)`, `m` on T: chosen | unbuilt, #127 |
| C240 | `x` under each offer: exit 5 | `tests/test_review_no_reject.py:124`; `tests/test_review_no_reject.py:154` |
| C241 | `x` on approved, skipped and applied: exit 5 | `tests/test_review_no_reject.py:124` |
| C242 | `x` on a create: exit 5 | `tests/test_review_no_reject.py:124` |
| C242 | `x` on a row with a chosen match: exit 5 | untested |
| C242 | `x` with an account typed over: exit 5 | untested |
| C243 | an edit on an unverified row: exit 5 | `tests/test_review_no_reject.py:206`; `tests/test_review_file_examples.py:667` |
| C244 | a rejected row is in no review | `tests/test_review_no_reject.py:440` |
| C244 | nor after the next `propose` | `tests/test_review_no_reject.py:440` |
| C245 | an earlier review's `?` withdraws the match | `tests/test_decide.py:455` |
| C246 | a rejected row's next reviews | unbuilt, #38 |
| C247 | a rejected multi-currency or held row's next reviews | unbuilt, #38 |
| C248 | a booked create proposed again | unbuilt, #38 |
| C249 | a batch journal at `decide` | unbuilt, #38 |
| C250 | the version gate's place in the order of checks | unbuilt, #46 |
| C251 | `u` in reviews older than the lost own entry | unbuilt, #127 |
| C252 | an unverified create without an entry | unbuilt, #38 |
| C253 | a booked destination that the gate holds | unbuilt, #38 |
| C254 | a booked destination that became a source | unbuilt, #38 |
| C255 | a new gate result: that row left out, the rest recorded | `tests/test_fx_gate.py:2341` |
| C256 | the first file: approved, skipped or split | `tests/test_fx_gate.py:2370`; `tests/test_fx_gate.py:2459` |
| C256 | the second: nothing recorded where approved | `tests/test_fx_gate.py:2370` |
| C256 | where skipped: it stays skipped | `tests/test_fx_gate.py:2492` |
| C256 | where split differs: withdrawn | `tests/test_fx_gate.py:2459` |
| C300 | each framing fault: exit 5 | `tests/test_decide.py:1460` |
| C300 | the number of the line at fault | untested |
| C301 | a line and a file at the exact limits | untested |
| C302 | a long name is cut and read back | `tests/test_decide.py:1621` |
| C303 | a file over 4 MiB: exit 2 | `tests/test_decide.py:1728` |
| C303 | a rule ID too long for its comment: exit 2 | untested |
| C304 | no line 1 or an unrecorded review: exit 3 | `tests/test_decide.py:720` |
| C304 | a malformed line 1 or an empty file: exit 3 | untested |
| C305 | spaces after the ULID, or no line 2 | untested |
| C306 | line 1, line 2 and a NULL `version_tuple` | `tests/test_review_file.py:1158`; `tests/test_review_file.py:190` |
| C307 | lines in reverse order | `tests/test_decide.py:391` |
| C308 | IDs lengthened to 7 characters | `tests/test_review_file.py:201` |
| C308 | that file saved and decided | untested |
| C309 | malformed IDs: exit 5 | `tests/test_decide.py:1460` |
| C309 | unknown IDs: exit 5 | `tests/test_decide.py:641` |
| C309 | a longer ending: unknown | untested |
| C310 | a line twice or without its parent: exit 5 | `tests/test_decide.py:641` |
| C311 | a row not in the review, or proposed again: exit 3 | `tests/test_decide.py:720` |
| C312 | an omitted re-proposed row | `tests/test_decide.py:738` |
| C313 | E7 character by character, in any order | `tests/test_review_file.py:190` |
| C313 | an empty name ends the line with `(none)` | untested |
| C314 | the order of candidate lines | untested |
| C315 | spacing, blank lines and comments do not matter | untested |
| C316 | a no-break space: exit 5 | `tests/test_decide.py:1460` |
| C316 | a space before `#`: exit 5 | untested |
| C317 | malformed money or a trailing word: exit 5 | untested |
| C318 | a split the user writes | `tests/test_decide.py:1496` |
| C318 | a part as `30,0` or in USD: exit 5 | `tests/test_decide.py:1557` |
| C318 | a part as `030,00`, `+30,00` or `30.00`: exit 5 | untested |
| C319 | a memo with an injected row stays one row | `tests/test_decide.py:1603` |
| C320 | a homoglyph account at `a`: exit 5 | `tests/test_decide.py:1460` |
| C320 | at `?`: exit 5 | untested |
| C320 | at `s`: exit 5 | untested |
| C321 | U+202E in the column and in `knn:` | untested |
| C322 | a destination with U+202E is never `a` | untested |
| C322 | nor one named `(none)` or `(split)` | `tests/test_review_file.py:265` |
| C323 | a staged account left as shown | `tests/test_decide.py:906` |
| C324 | saved as proposed: the staged accounts | `tests/test_decide.py:906` |
| C324 | the amounts changed: still the staged accounts | `tests/test_review_refusals.py:163`; `tests/test_review_refusals.py:184` |
| C325 | `(none)` at `?`: undecided | untested |
| C325 | `(none)` at `a`: exit 5 | `tests/test_decide.py:641` |
| C325 | `(none)` on a part: exit 5 | `tests/test_review_refusals.py:407` |
| C325 | an account over `(split)`: exit 5 | `tests/test_decide.py:641` |
| C326 | the comments above a rule's row | untested |
| C326 | with a no-create offer | untested |
| C326 | with an offered match | untested |
| C327 | both notes on one annotation line | untested |
| C328 | `knn:` keeps the order given | untested |
| C328 | one account with score 1 | untested |
| C329 | the document hint | unbuilt, #41 |
| C330 | comment lines are not read | untested |
| C331 | a file that breaks a rule of form: line and fixed reason | `tests/test_decide.py:1460`; `tests/test_decide.py:641`; `tests/test_decide.py:1557` |
| C331 | a file of no current review: nothing quoted | `tests/test_decide.py:720` |
| C331 | C360, C361 and C372: nothing quoted | `tests/test_review_refusals.py:329`; `tests/test_review_refusals.py:346`; `tests/test_review_refusals.py:366` |
| C331 | C364 to C370 and C376 under G5: the whole text is fixed | `tests/test_review_refusals.py:574`; `tests/test_review_refusals.py:587`; `tests/test_review_refusals.py:605`; `tests/test_review_refusals.py:616`; `tests/test_review_refusals.py:629`; `tests/test_review_refusals.py:641`; `tests/test_review_refusals.py:669`; `tests/test_review_refusals.py:712` |
| C331 | C353: line and fixed reason | unbuilt, no issue |
| C331 | the refusals of the other cases that have no test here | untested |
| C332 | which of two faults is reported | untested |
| C333 | no row to list: exit 1 | `tests/test_review_file.py:1259` |
| C333 | a row that cannot be shown: exit 2 | `tests/test_review_file.py:1342`; `tests/test_review_file.py:1354` |
| C334 | a row line longer than 4096 bytes | untested |
| C335 | the source account at `a`: exit 5 | `tests/test_decide.py:641`; `tests/test_decide.py:1557` |
| C335 | typed at `?` or `s`: exit 5 | untested |
| C335 | a proposed source account: undecided, `a` exit 5 | untested |
| C336 | a `.0` line added to a plain row: exit 5 | `tests/test_decide.py:641` |
| C336 | the user's split, the account left on the row line: exit 5 | untested |
| C336 | `(split)` without a posting line: exit 5 | untested |
| C336 | the user's split without `.0`: exit 5 | untested |
| C336 | the user's split without `.2`: exit 5 | untested |
| C336 | `.2` as `.3`: exit 5 | `tests/test_decide.py:1557` |
| C337 | standard output fails part-way | untested |
| C338 | an ID that also ends an unlisted row's | untested |
| C339 | one proposed part: accepted, as written or typed over | untested |
| C339 | changed amounts need two parts | untested |
| C340 | left as written at `?` and `s`: accepted | `tests/test_review_refusals.py:308` |
| C340 | amounts changed, or at `a`: exit 5 | `tests/test_review_refusals.py:290`; `tests/test_review_refusals.py:308` |
| C341 | an account gone: exit 5, at `?` and `s` accepted | `tests/test_review_refusals.py:308`; `tests/test_review_refusals.py:329` |
| C341 | applied, the account gone: the create seen again is a no-op | untested |
| C342 | a written split under `fx_confirmation`: exit 5 | `tests/test_fx_gate.py:2263` |
| C342 | under `no_create_multi`: exit 5 | untested |
| C342 | on a trade line: exit 5 | untested |
| C342 | with `m`: exit 5 | untested |
| C342 | with `a` beside a candidate: accepted | `tests/test_fx_gate.py:2281` |
| C342 | on a queued FX leg: approved | `tests/test_fx_gate.py:2194` |
| C342 | a search falls away: kept, not approved | `tests/test_fx_gate.py:2244` |
| C342 | a part into two currencies: exit 5 | `tests/test_fx_gate.py:2210` |
| C342 | a part of unknown currency: not approved | `tests/test_fx_gate.py:2227` |
| C344 | saved as written: undecided | untested |
| C344 | another account typed over at `a` or `?`: exit 5 | `tests/test_decide.py:641` |
| C344 | another account at `s`: exit 5 | untested |
| C344 | `(none)` typed over: exit 5 | untested |
| C345 | a line that ends before its account: exit 5 | untested |
| C346 | a source account that cannot book: rows queued | `tests/test_decide.py:1573` |
| C347 | a long split part is written whole and read | `tests/test_decide.py:1647` |
| C347 | a candidate's long posting line | `tests/test_decide.py:1682` |
| C347 | a long line without a description | `tests/test_decide.py:1707` |
| C348 | `.0` with another amount: exit 5 | `tests/test_decide.py:641` |
| C348 | `.0` with another account: exit 5 | `tests/test_decide.py:641` |
| C348 | `.0` with another currency: exit 5 | untested |
| C349 | a part of zero: exit 5 | `tests/test_decide.py:1557` |
| C350 | parts one cent off: exit 5 | `tests/test_decide.py:1557` |
| C351 | a part closed or not of the currency: exit 5 | `tests/test_review_file_examples.py:846` |
| C352 | a previous split that balances: what is written | unbuilt, no issue |
| C352 | one that does not: the same | unbuilt, no issue |
| C353 | saved as written: exit 5 | unbuilt, no issue |
| C353 | with `a`: exit 5 | unbuilt, no issue |
| C353 | with `s`: exit 5 | unbuilt, no issue |
| C354 | `.1` corrected, `a`: created | unbuilt, no issue |
| C354 | `.2` corrected, `a`: queued, then created | unbuilt, no issue |
| C354 | the row deleted: undecided | unbuilt, no issue |
| C355 | `a`: a create of the split as proposed | unbuilt, no issue |
| C355 | saved as written: undecided | unbuilt, no issue |
| C356 | nothing else proposed: not shown | unbuilt, no issue |
| C356 | beside two entries: not shown | unbuilt, no issue |
| C356 | an account closed: not shown | unbuilt, no issue |
| C356 | over a lost `search` match: not shown | unbuilt, no issue |
| C356 | two postings in the source account: not shown | unbuilt, no issue |
| C356 | each saved as written: undecided | unbuilt, no issue |
| C356 | in a later review of the approved row: withdrawn | unbuilt, no issue |
| C357 | amounts whose sum is the same, `a`: created | unbuilt, no issue |
| C357 | another sum, `a`: queued, edit kept | unbuilt, no issue |
| C358 | parts left as written keep their accounts | `tests/test_review_refusals.py:201`; `tests/test_review_refusals.py:267` |
| C359 | parts shown alike are read as text | `tests/test_review_refusals.py:228` |
| C359 | alike and one account: accepted | `tests/test_review_refusals.py:243` |
| C360 | written: the column holds `(none)` | `tests/test_review_refusals.py:329` |
| C360 | saved unchanged: undecided | `tests/test_review_refusals.py:329` |
| C360 | `a`: exit 5, no such account | `tests/test_review_refusals.py:329` |
| C360 | an account typed over: an approved create | `tests/test_review_refusals.py:329` |
| C361 | written: the part's column holds `(none)` | `tests/test_review_refusals.py:346` |
| C361 | saved unchanged: undecided | `tests/test_review_refusals.py:346` |
| C361 | `a`: exit 5, no such account | `tests/test_review_refusals.py:346` |
| C361 | an account typed over: an approved create | `tests/test_review_refusals.py:346` |
| C362 | 9999 parts: written and accepted | `tests/test_review_refusals.py:490` |
| C362 | 10000 parts: exit 2 | `tests/test_review_refusals.py:500` |
| C363 | 10000 postings: written and accepted | `tests/test_review_refusals.py:515` |
| C363 | 10001 postings: exit 2 | `tests/test_review_refusals.py:525` |
| C364 | `a` with an expense typed over: exit 5 | `tests/test_review_refusals.py:574` |
| C364 | with an own account: kept, nothing created | `tests/test_review_refusals.py:819` |
| C365 | `a` after a confirm: exit 5 | `tests/test_review_refusals.py:587` |
| C366 | `a` after `s`: exit 5 | `tests/test_review_refusals.py:605` |
| C367 | a create is not recorded again: exit 5 | `tests/test_review_refusals.py:616` |
| C368 | `a` after the match was given up: exit 5 | `tests/test_review_refusals.py:629` |
| C369 | `a` that would only queue: exit 5 | `tests/test_review_refusals.py:641` |
| C370 | `a` beside an entry not matched: exit 5 | `tests/test_review_refusals.py:669` |
| C370 | with H deleted: a create | `tests/test_review_refusals.py:683` |
| C371 | the comment where the column shows `(none)` | `tests/test_review_refusals.py:424` |
| C371 | the comment on a split | `tests/test_review_refusals.py:440` |
| C371 | the comment where the entry has a copy | `tests/test_review_refusals.py:457` |
| C372 | saved unchanged: undecided | `tests/test_review_refusals.py:366` |
| C372 | `a`: exit 5, no such account | `tests/test_review_refusals.py:366` |
| C372 | an account typed over: an approved create | `tests/test_review_refusals.py:366` |
| C373 | a part under another number: exit 5 | `tests/test_review_refusals.py:255` |
| C374 | a split written on a row named `(split)` | `tests/test_review_refusals.py:390` |
| C375 | nothing created: recorded | `tests/test_review_refusals.py:875` |
| C375 | a new gate result: left out, then kept | `tests/test_review_refusals.py:894` |
| C375 | an applied or unverified row | `tests/test_review_refusals.py:913` |
| C375 | a search that cannot be answered: exit 2 | `tests/test_review_refusals.py:926` |
| C375 | `m` on H: chosen | `tests/test_review_refusals.py:830` |
| C375 | `a` that confirms another entry | `tests/test_review_refusals.py:839` |
| C376 | each entry of a line counts for G5 | `tests/test_review_refusals.py:712` |
| C376 | G5 where G3 refuses too | `tests/test_review_refusals.py:731` |
| C376 | G4 where G5 refuses too | `tests/test_review_refusals.py:758` |
