# Build notes: review-file case audit (issue #343)

Base: `381c998` (`pdca-integrate: issue_342`). The patch adds three files under `tests/`.
Nothing under `src/` or `docs/` changes, and no case in v1 was corrected.

## For SUMMARY §6 (human decisions)

1. **NEEDS-HUMAN: four code defects** (20 parts listed `defect`, all "to file"). Drafts below.
2. **NEEDS-HUMAN: 157 parts in 81 cases are `untested`** under the size limit. One drafted issue below.
3. **NEEDS-HUMAN: the previous split (C352 to C357) has no issue.** Draft below.
4. #344 does not start while the list holds `untested` or `defect` (brief, criterion 6).
5. **Judgement to check:** 62 parts rest on the 60 new tests, because two tests each cover a
   second part (C180 and C206, under *Doubtful cases*). If the limit of 60 counts parts and not
   tests, move those two second parts to `untested`; the count is then 159.

## What changed

| File | Content |
|---|---|
| `tests/review_file_cases.py` | The list: every case of *Conformance* (`docs/design/specs/review-file/v1.md:2435`), its parts, and per part the tests or the reason |
| `tests/test_review_file_cases.py` | The comparison (`failures`, a function of v1's text, the list and the test names), the real comparison, and the permanent failure tests |
| `tests/test_review_file_examples.py` | 60 new behaviour tests |

## Counts

| | Brief (`b78e296`) | Now (`381c998`) |
|---|---|---|
| Cases | 232 | 260 |

| Parts | Number | Cases touched |
|---|---|---|
| All | 557 | 260 |
| Covered by existing tests | 253 | 153 |
| Covered by new tests | 62 (60 tests) | 44 |
| `unbuilt` | 65 (#127: 42, #38: 14, #46: 2, #41: 1, no issue: 6) | 55 |
| `defect` | 20 | 12 |
| `untested` | 157 | 81 |

## Why this shape

- The list is a Python module, not TOML or a table in docs: the comparison needs no parser for
  it, and ruff (F601) rejects a repeated case or label, which a dict would otherwise swallow.
- Test names are read with `ast`, not by importing or by asking pytest. A name must be a
  top-level `def test_*`. Parameters are not named: a name stands for the whole function.
- The comparison cannot check that `untested` obeys the limit, or that a named test really
  covers its part. The first is a one-time condition; the second is the audit, done by reading.
- New tests are in one new module and reuse the two existing worlds (`test_decide.World`,
  `test_review_candidates.Books`), so no existing test file changes.
- The 60 were chosen from parts where a wrong result would book, approve, release or withdraw:
  applied rows and E6 sequences (24), `unverified` rows (13), refusals by offer and record
  (10), others (13).

## Results

- `./engine/nox.sh gate`: all sessions pass (fmt, lint, types, test-3.14: 4853 passed and 15
  deselected, licences, typos, docs).
- The secret-guard hook's scanner (gitleaks) finds nothing in the three files.
- C4-verify is expected UNVERIFIABLE (exit 77): only tests change.
- Only the interpreter running nox (3.14) was tested; CI runs the rest of the matrix.

## Refuting the tests

**(a) Genuine red?** Yes.
- The comparison with the new test module emptied: red, 62 parts name a missing test.
- With `CASES` emptied: red, 260 cases "not in the list".
- The behaviour tests have no production fix to revert, since they test code as it is. In its
  place, `decide.py`, `review_parser.py` and `staging.py` were broken one point at a time and
  restored: 79 breakages (each refusal switched off, plus outcome changes) turned 55 of the 60
  tests red. The other five check accepted or unchanged outcomes and went red under a targeted
  breakage: C46 (gate change ignored, `review_parser.py:954`), C339 twice (`:533`), C127 pending
  (`decide.py:515`), C141 (a skipped row keeps its claim, `staging.py:1088`).
  This shows each test can fail, not that it fails for every way its part could break.

**(b) Production path?** Yes. The tests run `autobook decide`, `review-file` and `propose`
through `cli.main`. Where no command reaches a state (rows `applied` or `unverified`, a review
of an `approved` row), the status is set in staging by hand and the file is written by the
production renderer and recorded by the production store. No mock and no copy of the logic.

**(c) Fixture includes the fault?** Yes for the parts claimed: the copy, the edit, the deleted
entry, the closed account or the altered record is really in the ledger or the store. Where it
is not quite the case's own fixture, see below. Several citations of existing tests were
dropped to `untested` because the case's fault was not in their fixture.

## Doubtful cases and how each was judged

No case was corrected: in each contradiction found, the code falls short of v1's own
requirement (R4, G2, G4, R10/R11), so the case is not the thing that is wrong.

| Case, part | Judgement |
|---|---|
| C1 to C4 | `test_review_no_reject.py` uses these as labels of its own; none counts as evidence. |
| C7 | Split: the decoding to a create is tested; recording it needs a recorded `u` (#127). |
| C180, C199: `m` on an edited entry, "exit 5 under G2" | `defect`, not covered. `decide` does exit 5, but because of defect B, before G2 looks at the entry. A test would pass with G2 removed. If you read the case as its exit code only, these two parts would be `untested`. |
| C180: `a` after the edit of T | Covered by the C179 test: the same rows, edit and mark. |
| C206: F7 again on the applied row | Covered by the C14 retry test. That file has a typed `m` where F7 has a pre-marked one; both decode to the same match, and an applied row's repeat is not judged by G2. |
| C127: approved, saved as written | F4 is written while the row is `pending` and saved after the approval. The case says the lines are the same; `review-file` cannot list an approved row. |
| C132, C168 | On a real trade row with a booked entry. C168's `chosen` state is set by hand before the later review is rendered. |
| C228: the row of C6 | The case's row is a trade line. The test uses a row with a `search` match and `fx_ground`, which gives the offer `full` that lets `m` on P's and S's lines. |
| C51 | "Rule-excluded" is handed to the renderer as `out_of_scope`, which is what gives `no_create`. |
| C85, C92, C93 | The record is altered by hand: the case itself speaks of a nonconforming record. |
| C90, C96, C104, C106, C339, C351 | Same shape as the case's example, other accounts and amounts. |
| C141 | On `s` a `search` match stays on the row and only the claim goes. The case says "claim released", so this is as specified. |
| C238, C236, C230, C152, C223 | Parts that looked covered by a neighbouring test (another ground for the offer, another status, no edited entry) are `untested`. |
| C333, C347 and other existing citations | Cited for the outcome they assert; the label says no more than that. |

## Draft issues

### A. `review-file` marks `m` on an `unverified` row
R4 (`v1.md:1324`, open question 33 at `v1.md:3386`) says no candidate line of an `unverified`
row is marked. `src/autobook/pipeline/review_file.py:920-922` marks a `chosen` or `rebound`
match whatever the status. `tests/test_review_no_reject.py` already comments on it.
Parts: C44, C187, C188, C190, C199.
Reach: `review-file` lists `pending` rows only today, so it needs #38 to reach a user.

### B. `decide` refuses `m` on an `unverified` row's `chosen` match
G2 (`v1.md:1022-1031`) accepts a re-asserted match where the row is `approved` or
`unverified`. `_check_reasserted` (`src/autobook/pipeline/decide.py:832-836`, called at `:953`)
accepts `approved` only, so the reapproval of C45, C197 and C198 exits 5 with "the row no
longer holds the match the review showed". Parts: C45, C180, C189, C190, C197, C198, C199.
**With A, a renderer's file for such a row, saved as written, is refused as a whole** (run:
exit 5, that message). Fix both together, before #38 lists `unverified` rows.

### C. `s` keeps a lost `chosen` match on a `pending` row
The table (`v1.md:914`) and G4 clear a lost `chosen` match on a `pending` row on `s`; v1 calls
this its own choice, since 0005 speaks only of an `approved` row (`v1.md:3560`).
`src/autobook/pipeline/decide.py:767` clears it on `approved` rows only. The row ends `skipped`
with the lost entry still in `matched_entry`. Parts: C228 (two). Found by running it.

### D. A trade line shown as `(none)` takes a typed account
R10/R11 and C239 want exit 5. `src/autobook/pipeline/review_parser.py:538` knows a trade line
only by the clearing account staging holds. v1 open question 58 (`v1.md:3571`) records this,
and says every trade line shows `(none)` until #127. Part: C239 (one). Judged from the code
and v1, not run. It could be folded into #127.

### E. Previous split is not built (C352 to C357)
v1 specifies the previous split and says it is not built; no issue builds it. Title: *Build
the previous split of review-file v1*. Scope: the `previous_split` comment and posting lines
(R10), its offer and searches (R3), and the six cases.

### F. 157 parts of the review-file cases have no test
Title: *Test the review-file case parts left `untested`*. They are the `Untested()` entries of
`tests/review_file_cases.py`. Largest groups: C225 (14), C231 (9), C230 (8), C226, C228, C229,
C211 (5 each). Some can book or approve if wrong (C225, C230, C231 and C226 among them), so do
those first. Per case (parts):

C5 (1), C10 (2), C11 (1), C13 (1), C18 (1), C22 (1), C23 (1), C24 (2), C28 (1), C32 (1), C34 (1), C65 (1), C75 (1), C81 (1), C84 (1), C86 (1), C89 (1), C95 (1), C102 (1), C103 (1), C113 (1), C116 (1), C127 (1), C141 (1), C152 (4), C180 (3), C190 (1), C192 (1), C199 (3), C200 (2), C204 (1), C209 (2), C210 (4), C211 (5), C222 (1), C223 (2), C224 (4), C225 (14), C226 (5), C227 (1), C228 (5), C229 (5), C230 (8), C231 (9), C232 (2), C233 (3), C234 (1), C235 (3), C236 (1), C237 (2), C238 (2), C300 (1), C301 (1), C303 (1), C304 (1), C305 (1), C308 (1), C309 (1), C313 (1), C314 (1), C315 (1), C316 (1), C317 (1), C318 (1), C320 (1), C321 (1), C325 (1), C326 (3), C327 (1), C328 (2), C330 (1), C332 (1), C334 (1), C335 (2), C336 (1), C337 (1), C338 (1), C342 (2), C344 (3), C345 (1), C348 (1)

## Where the test for every part is

`path:line` of the test function in the patched tree.

**C1**
- two `m` on one entry, EUR and GBP: chosen matches: `tests/test_review_candidates.py:880`

**C2**
- two `m` on one entry in one currency: exit 5: `tests/test_decide.py:695`, `tests/test_review_candidates.py:1491`

**C3**
- `m` on the row line: exit 5: `tests/test_decide.py:641`

**C4**
- an unknown candidate ID: exit 5: `tests/test_decide.py:1099`

**C5**
- date edited: exit 5: `tests/test_review_candidates.py:1344`
- amount edited: exit 5: `tests/test_review_candidates.py:1344`
- account edited: exit 5: `tests/test_review_candidates.py:1344`
- currency edited: exit 5: `untested`

**C6**
- `a` on an automatic trade match: a `search` match: `tests/test_decide.py:1196`

**C7**
- `u` on the proposed line: decoded as a create: `tests/test_decide.py:1196`
- the create recorded, `matched_entry` cleared: `unbuilt` #127

**C8**
- `s` with `u` on the proposed line: exit 5: `tests/test_review_file_examples.py:824`

**C9**
- `-` written on the proposed match's line: `tests/test_review_file.py:631`
- `a` records a `search` match, not a create: `tests/test_decide.py:1196`

**C10**
- one line of kind `m` for an entry two searches find: `untested`
- `lines` holds it once, `shown` in both screens: `untested`

**C11**
- the amount column shows the movement in the row's currency: `untested`

**C13**
- F1 saved again: exit 3: `tests/test_decide.py:720`
- F6 written: offer `full`, `held_match` null, R's line: `untested`
- F6 saved with `?`: unchanged: `tests/test_decide.py:1020`
- F6 without the row: unchanged: `tests/test_decide.py:1020`
- F6 with `s`: unchanged: `tests/test_decide.py:1020`
- F6 with `a`: the create reapproved: `tests/test_decide.py:1020`
- F6 with `m` on R: exit 5: `tests/test_review_file_examples.py:601`

**C14**
- retry of the create: nothing changes: `tests/test_decide.py:1050`
- retry of the confirm and the match: nothing changes: `tests/test_review_file_examples.py:240`
- the create typed over: exit 5: `tests/test_review_file_examples.py:246`
- `s` on an applied row: exit 5: `tests/test_decide.py:1050`
- `m` on another entry: exit 5: `tests/test_review_file_examples.py:255`
- after P and Q are edited the first file is accepted: `tests/test_review_file_examples.py:262`

**C16**
- two identical entries: one line with the number 2: `tests/test_review_candidates.py:1314`

**C17**
- `m` on that line: exit 5: `tests/test_decide.py:1153`

**C18**
- offer `no_create_multi` and its comment: `tests/test_review_file.py:543`, `tests/test_review_file.py:631`
- one candidate line with the number 2: `tests/test_review_candidates.py:1314`
- `entries` holds two identities, each with `count` 1: `untested`

**C19**
- `m` on a line of two identities: exit 5: `tests/test_review_candidates.py:1314`

**C20**
- `m` on a destination-only line: exit 5: `tests/test_review_candidates.py:1054`

**C21**
- an approved create: `tests/test_review_candidates.py:1054`
- the entry is in `shown.exact` under the destination: `tests/test_review_candidates.py:1054`

**C22**
- `a` on a trade line without candidate: create over an empty `shown.exact`: `untested`

**C23**
- the same row at `?`: `approved` null: `untested`

**C24**
- row `?`, `m` on Q, `-` on R, `held_match` chosen: `tests/test_review_file.py:721`, `tests/test_review_file.py:543`
- the offer of that approved row is `full`: `untested`
- the pending row: both lines `-`, `held_match` null: `untested`

**C25**
- F7 saved as written keeps the match: `tests/test_review_candidates.py:2298`
- the approval moves to F7's record: `tests/test_review_candidates.py:2202`

**C26**
- the `m` cleared: withdrawn and released: `tests/test_decide.py:455`

**C27**
- the next review marks `m`, `held_match` chosen: `tests/test_review_file.py:721`

**C28**
- saved as written: a row keeps its match and takes the approval: `tests/test_review_candidates.py:2298`
- both rows of the conversion keep theirs: `untested`

**C32**
- written: one line, no `m`, the held form of `held_match`: `tests/test_review_file.py:543`, `tests/test_review_file.py:631`
- saved as written: accepted, the approval moves: `tests/test_review_candidates.py:2298`
- without the row: the same: `tests/test_review_candidates.py:2323`
- `u` on the line: exit 5: `untested`
- `apply` queues the row: `unbuilt` #38

**C33**
- a `search` match: no `m`, `held_match` search: `tests/test_review_file.py:721`
- an applied row: lines `-`, `held_match` null: `tests/test_review_file.py:721`

**C34**
- the first review with `m`: a chosen match: `tests/test_review_no_reject.py:305`, `tests/test_decide.py:946`
- G with `m` cleared and `u` on N: withdrawn, N judged: `unbuilt` #127
- G saved as written: exit 5: `tests/test_decide.py:1288`
- the first review's `m` again: chosen again: `untested`
- N stays covered after it: `unbuilt` #127
- H saved as written: approval and judgement unchanged: `unbuilt` #127
- H with `m` cleared: the match withdrawn: `tests/test_review_no_reject.py:305`, `tests/test_decide.py:455`
- H with `m` cleared: the judgement kept: `unbuilt` #127
- J with `u` cleared: the judgement ended: `unbuilt` #127

**C36**
- `u` recorded under `unrelated`, status unchanged: `unbuilt` #127

**C39**
- a second copy of the judged entry shares its line, `-`: `unbuilt` #127

**C44**
- U1 saved as written, creates: nothing recorded: `tests/test_decide.py:1020`, `tests/test_review_no_reject.py:362`
- U1 saved as written, rows with a `chosen` match: accepted: `defect` A

**C45**
- `m` on the chosen match of X: reapproval: `defect` B
- `a` on the create: reapproval: `tests/test_decide.py:1020`
- `m` on X and on M: both reapproved: `defect` B

**C46**
- `s` and a deleted row: nothing recorded: `tests/test_decide.py:1020`
- a changed gate result: the row left out and reported: `tests/test_review_file_examples.py:610`

**C48**
- V saved after `resolve --reject`: exit 3: `tests/test_decide.py:720`

**C49**
- never `a`, a no-create comment, the offers: `tests/test_review_file.py:543`

**C50**
- `a` on a `no_create` row: exit 5: `tests/test_review_no_reject.py:175`

**C51**
- `a` with a typed account on a rule-excluded row: exit 5: `tests/test_review_file_examples.py:880`

**C52**
- `a` with a typed account on an `out_of_scope` row: exit 5: `tests/test_review_file_examples.py:888`

**C53**
- a create over the empty set: `tests/test_review_file_examples.py:1093`

**C54**
- `m` on a `no_create` row: a chosen match: `tests/test_review_no_reject.py:305`

**C55**
- EUR and GBP rows both take one entry: `tests/test_review_candidates.py:880`

**C57**
- `s` on a `no_create` row: exit 5: `tests/test_review_no_reject.py:175`

**C59**
- `s` on a `no_create_multi` row: skipped: `tests/test_review_no_reject.py:218`

**C60**
- the offer is the record's, not the comment's: `tests/test_review_file_examples.py:896`

**C62**
- offer `full` for an ordinary multi-currency row: `tests/test_review_candidates.py:807`

**C63**
- the ID of an `m` line: `tests/test_review_candidates.py:429`
- the ID of an `e` line: `tests/test_review_candidates.py:1054`

**C64**
- `(split)` and every posting in order: `tests/test_review_candidates.py:1720`

**C65**
- an edited candidate description is not compared: `untested`

**C66**
- an edited posting-line amount: exit 5: `tests/test_decide.py:1099`

**C67**
- `a` with two `u`: exit 5: `tests/test_review_file_examples.py:832`

**C68**
- `a` with `u` on another entry only: exit 5: `tests/test_review_file_examples.py:839`

**C70**
- an `e` line in GBP, in `shown.settlement`: `unbuilt` #127

**C71**
- `m` on an `e` line: exit 5: `tests/test_review_candidates.py:1054`, `tests/test_review_candidates.py:1037`

**C72**
- `lines` holds the GBP movement: `unbuilt` #127

**C73**
- written: `(split)` amount, posting lines, null in `lines`: `tests/test_review_file.py:965`
- computed from the ledger for the settlement row: `unbuilt` #127

**C74**
- one record object, `approved` and `unrelated` null: `tests/test_review_file.py:543`

**C75**
- `shown.exact` present and empty: `tests/test_review_candidates.py:2399`
- `shown` has no `settlement` member: `untested`

**C76**
- `units` is a string, no float: `tests/test_review_file.py:965`, `tests/test_review_file.py:1010`

**C77**
- offer `no_create` and its comment: `tests/test_review_file.py:543`
- the fee entry in `shown.settlement`: `unbuilt` #127

**C78**
- `a` on that row: exit 5: `tests/test_review_no_reject.py:175`

**C79**
- `u` recorded, status unchanged: `unbuilt` #127

**C80**
- `s` with `u` on evidence: skipped, judged: `unbuilt` #127

**C81**
- an amount typed over `(split)`: exit 5: `untested`

**C82**
- the settlement entry's line and `shown`: `unbuilt` #127

**C83**
- `u` recorded under the settlement account: `unbuilt` #127

**C84**
- an `e` line, in `lines` and `shown.transfer`: `tests/test_review_candidates.py:1037`
- offer `no_chosen_match`: `untested`

**C85**
- a record holding an entry no line shows: exit 5: `tests/test_review_file_examples.py:929`

**C86**
- the evidence line holds `units` `0.1260`: `untested`

**C87**
- two candidate lines, offer `no_chosen_match`: `tests/test_review_candidates.py:783`

**C88**
- `m` where none is offered: exit 5: `tests/test_review_candidates.py:783`

**C89**
- one `e` line, its comment, amount and `shown.exact`: `tests/test_review_candidates.py:1244`
- offer `no_chosen_match` and the fields of `lines`: `untested`

**C90**
- `a`: a create bound under both destinations: `tests/test_review_file_examples.py:1056`
- that line's amount edited: exit 5: `tests/test_review_file_examples.py:1069`

**C91**
- an unsearched own account typed over: queued, edit kept: `tests/test_review_candidates.py:2169`

**C92**
- an occurrence no line shows: exit 5: `tests/test_review_file_examples.py:947`

**C93**
- counts that agree: a create: `tests/test_review_file_examples.py:951`

**C94**
- a candidate line twice: exit 5: `tests/test_review_candidates.py:1344`

**C95**
- a posting line twice: exit 5: `untested`

**C96**
- split accounts exchanged: queued, both edits kept: `tests/test_review_file_examples.py:1079`

**C97**
- offer `fx_confirmation`, `fx_offered`, no comment: `tests/test_review_file.py:543`, `tests/test_review_candidates.py:1676`

**C98**
- `m`: a chosen match: `tests/test_review_candidates.py:1979`

**C99**
- `u` recorded under `unrelated`: `unbuilt` #127

**C100**
- the next review: `no_chosen_match`, judgement kept: `unbuilt` #127

**C101**
- saved as written: accepted, the row stays queued: `tests/test_review_candidates.py:429`
- the judgement stays in force: `unbuilt` #127

**C102**
- `u` under `no_chosen_match`: exit 5: `untested`

**C103**
- what is written for a price-balanced entry: `untested`

**C104**
- `m` on a line not offered: exit 5: `tests/test_review_file_examples.py:1118`

**C105**
- `m` on the offered line: a chosen match: `tests/test_review_candidates.py:1979`

**C106**
- `a`: a create over all three entries: `tests/test_review_file_examples.py:1124`

**C107**
- offer `full`, `fx_offered` false: `tests/test_review_candidates.py:2126`
- `a` with the account unchanged aborts: `tests/test_review_file_examples.py:1138`

**C108**
- the judgement still covers P and F: `unbuilt` #127

**C109**
- F's `u` cleared: covers P only: `unbuilt` #127

**C110**
- `a` on a no-create row: exit 5: `tests/test_review_no_reject.py:175`

**C111**
- `a` with a kept `u`: exit 5: `tests/test_review_file_examples.py:845`

**C112**
- the `u` cleared: an approved create: `tests/test_review_candidates.py:1054`
- the judgement ends, `unrelated` null: `unbuilt` #127

**C113**
- what is written for the transfer into a multi-currency account: `untested`

**C114**
- `m` on that line: a chosen match: `tests/test_review_refusals.py:826`

**C115**
- `m` under `full` with `fx_offered` false: a chosen match: `tests/test_review_candidates.py:2126`

**C116**
- offers and `held_match` of F1's rows: `untested`

**C117**
- F1 saved as written: a confirm: `tests/test_review_candidates.py:429`
- `apply --from` reads the same confirm: `unbuilt` #38

**C119**
- `s`, then `m`: skipped, then a chosen match: `tests/test_review_file_examples.py:271`

**C120**
- Q claimed since: exit 5: `tests/test_review_candidates.py:1411`

**C122**
- `s` over the lost match: skipped, cleared: `tests/test_review_candidates.py:1629`, `tests/test_review_no_reject.py:340`
- `a` over it: exit 5: `tests/test_review_file_examples.py:282`
- `m` on R over it: exit 5: `tests/test_review_candidates.py:1532`
- `?` over it: pending, cleared: `tests/test_review_candidates.py:1532`

**C124**
- a copy of Q: the whole file refused: `tests/test_review_file_examples.py:290`
- P2 booked since: a confirm of P: `tests/test_review_file_examples.py:300`
- `apply` queues the row later: `unbuilt` #38

**C125**
- one row releases Q, another takes it: `tests/test_review_candidates.py:1491`

**C126**
- `a`, then `m` on Q: the create replaced: `tests/test_review_file_examples.py:311`
- `m` on Q again: seen again: `tests/test_review_candidates.py:2298`
- `m` on R: Q released: `tests/test_review_file_examples.py:323`
- `a`: a create, R released: `tests/test_decide.py:455`
- `?`: pending, no approval: `tests/test_decide.py:424`

**C127**
- written while pending: `?`, one `-` line with 2: `tests/test_review_candidates.py:515`
- pending, saved as written: unchanged: `tests/test_review_file_examples.py:334`
- pending, `a`: exit 5: `tests/test_review_candidates.py:2011`
- approved, saved as written: withdrawn, match kept: `tests/test_review_file_examples.py:343`
- approved, `a`: exit 5: `untested`

**C128**
- `s`, then `a`: a create, the match cleared: `tests/test_review_candidates.py:1646`

**C129**
- an own account typed over: queued, edit kept: `tests/test_review_refusals.py:815`
- an expense typed over: a create: `tests/test_review_refusals.py:800`
- over F1's held match: a create, not a confirm: `tests/test_decide.py:1233`

**C132**
- `m` on the confirmed match: chosen: `tests/test_review_file_examples.py:764`

**C134**
- `?` or no row: the confirm withdrawn, match kept: `tests/test_review_file_examples.py:359`
- after P is edited: the same, no new revision: `tests/test_review_file_examples.py:370`

**C136**
- a copy joins the held match: exit 5: `tests/test_review_candidates.py:2366`
- Autobook's entry edited: exit 5: `tests/test_review_candidates.py:1393`

**C141**
- `s` on b8d1c4, twice: released, then nothing: `tests/test_review_file_examples.py:391`
- `s` on c9e2d5: skipped: `tests/test_decide.py:838`
- that `s` again: nothing changes: `untested`
- `s` after C117: released: `tests/test_review_file_examples.py:403`

**C142**
- a closed account typed over: exit 5: `tests/test_decide.py:641`
- a closed clearing account: that row queued: `tests/test_decide.py:661`

**C143**
- F1 after the `s`: a confirm again: `tests/test_review_file_examples.py:416`
- C7's file with `u` cleared: a confirm: `unbuilt` #127

**C144**
- after C117, typed over: queued, match stays: `tests/test_review_file_examples.py:425`
- after the `s`: queued, match cleared: `tests/test_review_file_examples.py:439`

**C150**
- F4's `a` on the applied confirm: exit 5: `tests/test_review_file_examples.py:450`

**C151**
- C7's file again: nothing changes: `unbuilt` #127
- C6's file: exit 5: `tests/test_review_file_examples.py:463`

**C152**
- F1 without the two rows: unchanged: `tests/test_decide.py:1050`
- F1 with `?`: unchanged: `untested`
- F1 with `s`: exit 5: `tests/test_decide.py:1050`
- the later review: lines `-`, `held_match` null: `tests/test_review_file.py:721`
- the later review saved as written: unchanged: `untested`
- its `a`: exit 5: `untested`
- its `s`: exit 5: `tests/test_decide.py:1050`
- its `m` on Q': exit 5: `untested`
- the next `apply` returns the rows: `unbuilt` #38

**C168**
- `a` over a match the later review did not show: exit 5: `tests/test_review_file_examples.py:778`

**C174**
- an own account typed over, `a`, `s` or `?`: exit 5: `tests/test_review_file_examples.py:627`

**C175**
- an expense typed over, `?` or `a`: exit 5: `tests/test_review_no_reject.py:206`, `tests/test_decide.py:1038`
- with `s`: exit 5: `tests/test_review_file_examples.py:637`
- `m` on X with another row typed over: exit 5: `tests/test_review_file_examples.py:645`

**C177**
- `m` on another candidate: exit 5: `tests/test_review_file_examples.py:654`
- `a` over the match: exit 5: `tests/test_review_file_examples.py:661`
- `m` on a line the record does not name: exit 5: `tests/test_review_file_examples.py:668`

**C179**
- `m` on a `search` match: reapproved as chosen: `tests/test_review_file_examples.py:684`
- `a`: the confirm reapproved: `tests/test_review_file_examples.py:693`
- after T is edited: exit 5: `tests/test_review_file_examples.py:702`
- a stale confirm: exit 5: `tests/test_review_file_examples.py:710`

**C180**
- `m` on the edited X: exit 5 under G2: `defect` B (refused before G2)
- `m` on Y after the edit: exit 5: `untested`
- saved as written or with `s`: nothing recorded: `untested`
- `a` after the edit of X: exit 5: `untested`
- `a` after the edit of T: exit 5: `tests/test_review_file_examples.py:702`

**C187**
- U1 and U2: every candidate line `-`: `defect` A
- `held_match` of each row: `tests/test_review_file.py:721`
- U2 saved as written: nothing recorded: `defect` A
- U2 without the row: nothing recorded: `tests/test_decide.py:505`

**C188**
- U2 after the row is proposed again: exit 3: `tests/test_decide.py:720`
- U5 written: both lines `-`: `defect` A
- U5 `held_match` names M: `tests/test_review_file.py:721`
- U5 saved as written: nothing recorded: `defect` A
- U5 without the row: nothing recorded: `tests/test_decide.py:505`

**C189**
- `m` on M: reapproved: `defect` B
- `apply --from` records the same: `unbuilt` #38

**C190**
- with a copy: one line with 2, `-`, its comment: `tests/test_review_no_reject.py:362`
- with a copy, saved as written or without the row: `untested`
- `m` on that line: exit 5: `tests/test_review_no_reject.py:362`
- copy removed: both lines `-`: `defect` A
- copy removed, saved as written: nothing recorded: `defect` A
- copy removed, `m` on M: reapproved: `defect` B

**C191**
- judgements on an `unverified` row over later reviews: `unbuilt` #127

**C192**
- written with a copy: one line, `-`, `held_match` null: `untested`
- `u` on it and the reviews after: `unbuilt` #127

**C193**
- `u` on the row's own entry: exit 5: `unbuilt` #127

**C194**
- `u` beside an own entry, on D and on Z: `unbuilt` #127

**C195**
- `u` after the `autobook-id` is removed: `unbuilt` #127

**C196**
- `u` after the own entry is edited: `unbuilt` #127

**C197**
- `m` on M: a fresh reapproval: `defect` B

**C198**
- `a` on the chosen match: exit 5: `tests/test_review_file_examples.py:677`
- `a` with `m`: exit 5: `tests/test_decide.py:1099`
- `m`: approved again: `defect` B

**C199**
- `m` on the edited M: exit 5 under G2: `defect` B (refused before G2)
- the review written after the edit: `untested`
- it saved as written: nothing recorded: `untested`
- `m` on M': exit 5: `untested`
- Autobook's M: its line `-`, `held_match` chosen: `defect` A
- Autobook's M: `m` reapproves it: `defect` B

**C200**
- a second copy of Q: exit 5: `tests/test_review_candidates.py:2366`
- Q edited, saved as written: exit 5: `tests/test_review_candidates.py:2366`
- Q edited, without the row: exit 5: `untested`
- Q deleted, saved as written: exit 5: `tests/test_review_candidates.py:2366`
- Q deleted, without the row: exit 5: `untested`

**C204**
- written: offer `no_create`, one line, the held comment: `tests/test_review_file.py:631`, `tests/test_review_no_reject.py:305`
- `u` on another line under a held match: exit 5: `untested`
- copy removed, `m` cleared: withdrawn: `tests/test_review_no_reject.py:305`

**C205**
- F10 after R is chosen: exit 5: `tests/test_decide.py:1288`
- F10 without the row after R: exit 5: `tests/test_review_candidates.py:2336`
- after `s` or `?`: exit 5: `tests/test_decide.py:1288`

**C206**
- `m` moved to R, then F7: exit 5: `tests/test_decide.py:1288`
- F7 twice: accepted: `tests/test_review_candidates.py:2298`
- F7 again on the applied row: nothing changes: `tests/test_review_file_examples.py:240`
- `apply --from` books the match: `unbuilt` #38

**C209**
- written: one line with 2, the held form of `held_match`: `untested`
- saved as written: the match kept: `tests/test_review_candidates.py:2310`
- after a copy of A: exit 5: `untested`

**C210**
- written: offer `fx_confirmation`, `held_match` chosen: `untested`
- `m` on M: reapproved: `untested`
- `m` on N: exit 5: `untested`
- `m` on the new entry: exit 5: `untested`

**C211**
- with a copy: three `-` lines, `held_match` null: `untested`
- saved as written: nothing recorded: `untested`
- with `m` on M: exit 5: `untested`
- copy without the id: `held_match` chosen: `untested`
- then `m` on M: reapproved: `untested`

**C212**
- judgement over T and its copy: `unbuilt` #127

**C213**
- judgement kept while its entries are gone: `unbuilt` #127

**C214**
- judgement over T, its copy and a fee: `unbuilt` #127

**C221**
- pending, P edited, `a`: exit 5: `tests/test_review_candidates.py:1372`
- confirmed, P edited, saved again: exit 5: `tests/test_review_file_examples.py:472`
- pending, Q edited, `m`: exit 5: `tests/test_review_candidates.py:1372`
- chosen, Q edited, saved again: exit 5: `tests/test_review_candidates.py:2366`
- chosen, Q deleted, saved again: exit 5: `tests/test_review_candidates.py:2366`

**C222**
- written after the edit: Q' and R `-`, `held_match` null: `tests/test_review_file.py:958`
- saved as written or without the row: withdrawn: `tests/test_review_candidates.py:1532`
- `m` on Q': exit 5: `tests/test_review_candidates.py:1532`
- written after the deletion: R alone: `untested`

**C223**
- `m` recorded: a chosen match: `tests/test_decide.py:946`
- the later review: `m` pre-marked, `held_match` chosen: `tests/test_review_file.py:721`
- saved as written: approved again: `untested`
- `m` moved: exit 5: `untested`
- `s`, then saved as written: exit 5: `tests/test_decide.py:1288`

**C224**
- written: offer `fx_confirmation`, `m` pre-marked: `untested`
- saved as written: approved again: `untested`
- `m` on a line not offered: exit 5: `untested`
- `m` on the offered line, then as written: exit 5: `untested`

**C225**
- written: P' `-`, `?`, `no_chosen_match`, null: `tests/test_review_candidates.py:1568`
- pending, saved as written: unchanged: `untested`
- pending, `a`: exit 5: `tests/test_review_candidates.py:1584`
- pending, `m`: exit 5: `tests/test_review_candidates.py:783`
- after C117: the same lines and record: `untested`
- after C117, saved as written: withdrawn, match kept: `untested`
- after C117, `a`: exit 5: `untested`
- after C117, `m`: exit 5: `untested`
- an expense typed over: exit 5: `untested`
- an own account typed over: queued, match kept: `tests/test_review_candidates.py:1602`
- `s`, then `a`: skipped, then exit 3: `tests/test_review_candidates.py:1629`
- after `propose`: a confirm of P': `untested`
- P moved: offer `fx_confirmation`, `fx_offered`: `untested`
- P moved, saved as written: unchanged: `untested`
- P moved, `m`: exit 5: `tests/test_review_candidates.py:1551`
- P moved, `a`: exit 5: `untested`
- with a copy of P: two lines, `held_match` search: `untested`
- with a copy, `a`: a confirm of the copy: `untested`
- with a copy, `m` on the edited: chosen: `untested`
- P deleted: no line, saved as written unchanged: `untested`

**C226**
- written: A and A2 `-`, `held_match` null: `untested`
- saved as written: withdrawn: `untested`
- `m` on either line: exit 5: `untested`
- A2's date moved, saved as written: exit 5: `untested`
- with `m` cleared: withdrawn: `untested`

**C227**
- saved as written: withdrawn: `tests/test_review_candidates.py:1532`
- saved again, three ways: exit 3: `tests/test_review_candidates.py:1532`
- with an unknown row ID above: exit 5: `untested`
- without the row, `a` on d3f1a8: created: `tests/test_decide.py:738`
- `apply --from`, with and without a change: `unbuilt` #38
- the later review: `m` on Q' chosen: `tests/test_review_candidates.py:1551`

**C228**
- `s`, then `m`: skipped and cleared, then exit 3: `tests/test_review_candidates.py:1629`, `tests/test_review_no_reject.py:340`
- after `propose`: `m` on Q' chosen: `untested`
- `a` in the later review: exit 5: `tests/test_review_file_examples.py:540`
- with a copy of R, `a`: exit 5: `untested`
- typed over to an own account: queued, cleared: `tests/test_review_candidates.py:1602`
- then `m`: exit 3: `untested`
- pending: saved as written unchanged: `untested`
- pending: `m` exit 5: `untested`
- pending: `s` clears the match: `defect` C
- claim already gone: `s` clears the match: `defect` C
- C6: `m` on S, then `a`: exit 5: `tests/test_review_file_examples.py:480`

**C229**
- trade line: offer `full`, `held_match` null: `untested`
- `m` on P': exit 5: `untested`
- saved as written: unchanged: `untested`
- `s`: skipped, then `m` exit 3: `untested`
- C7's file after the edit: exit 5: `unbuilt` #127
- after `propose`: exit 3, then `m` chosen: `untested`

**C230**
- written: split line, `?`, comment, `fx_confirmation`: `tests/test_review_candidates.py:1676`, `tests/test_review_candidates.py:1852`
- `a` on both rows: both created: `tests/test_review_candidates.py:2000`
- the same without comments: `untested`
- saved as written: unchanged: `untested`
- `m` on G: chosen: `tests/test_review_candidates.py:1979`
- approved: the same lines and record: `untested`
- approved: `a` creates: `untested`
- approved, as written: the approval withdrawn: `tests/test_review_refusals.py:583`
- approved, as written: match and claim kept: `untested`
- approved: `m` chosen: `untested`
- applied: what is written: `untested`
- applied, `a`: exit 5: `untested`

**C231**
- written: the line, `fx_confirmation`, the comment: `tests/test_review_candidates.py:1676`, `tests/test_review_refusals.py:421`
- `a`: a create, the match released: `untested`
- own account proposed: offer `full`, `a` exit 5: `untested`
- an expense typed over there: queued: `untested`
- no account proposed: `(none)`, `a` exit 5: `untested`
- then an expense typed: created: `untested`
- then Sparbuch typed: queued: `untested`
- split proposed: written, `a` exit 5: `untested`
- split, the part typed over: queued: `untested`
- split, `(split)` typed over: exit 5: `untested`

**C232**
- written for the edited H': `untested`
- `a`, pending or approved: exit 5: `untested`

**C233**
- identical copy: one line, a create: `tests/test_review_candidates.py:2070`
- narration differs: two offered lines, a create: `untested`
- unedited copy: `a` exit 5: `tests/test_review_candidates.py:2038`
- other amounts, an `e` line: a create: `tests/test_review_candidates.py:2038`
- Sparbuch copy: `a` exit 5 (G5): `tests/test_review_refusals.py:689`
- copy outside the window: a create: `untested`
- copy without the id: a create: `untested`
- `m` on a line the copy shares: exit 5: `tests/test_review_candidates.py:1314`
- `m` on G, the copy elsewhere: exit 5: `tests/test_review_candidates.py:897`

**C234**
- the edit undone and confirmed: `a` creates: `tests/test_review_refusals.py:785`
- G deleted: exit 5: `untested`

**C235**
- written: no line, `held_match` null: `untested`
- `a`: exit 5: `tests/test_review_file_examples.py:1148`
- with J: one line, `fx_confirmation`, `a` exit 5: `untested`
- from `approved`: the same: `untested`

**C236**
- a confirm, then the old `a`: exit 5 under G5: `untested`
- with the version gate: exit 3: `unbuilt` #46

**C237**
- written: G offered, K not: `untested`
- `a`, pending or approved: a create: `untested`

**C238**
- written: the line offered: `tests/test_review_refusals.py:769`
- written: offer, comment, `held_match` null: `untested`
- `a` while still offered: a create: `tests/test_review_refusals.py:769`
- `a` once regular again: exit 5: `tests/test_review_candidates.py:2109`
- after a confirm from a new review: exit 5: `tests/test_review_refusals.py:583`
- the same where the directive names no currency: `untested`

**C239**
- written: offer `full` for a queued trade candidate: `unbuilt` #127
- `a`: a create over it: `unbuilt` #127
- `a` with `u`: exit 5: `unbuilt` #127
- trade line with a judged fee: written and decided: `unbuilt` #127
- `(none)`: written: `unbuilt` #127
- `(none)`, `a`: exit 5: `unbuilt` #127
- `(none)`, an account typed over it: exit 5: `defect` D
- `(none)`, `m` on T: chosen: `unbuilt` #127

**C240**
- `x` under each offer: exit 5: `tests/test_review_no_reject.py:124`, `tests/test_review_no_reject.py:154`

**C241**
- `x` on approved, skipped and applied: exit 5: `tests/test_review_no_reject.py:124`

**C242**
- `x` on unverified rows: exit 5: `tests/test_review_no_reject.py:124`

**C243**
- an edit on an unverified row: exit 5: `tests/test_review_no_reject.py:206`

**C244**
- a rejected row is in no review: `tests/test_review_no_reject.py:440`
- nor after the next `propose`: `tests/test_review_no_reject.py:440`

**C245**
- an earlier review's `?` withdraws the match: `tests/test_decide.py:455`

**C246**
- a rejected row's next reviews: `unbuilt` #38

**C247**
- a rejected multi-currency or held row's next reviews: `unbuilt` #38

**C248**
- a booked create proposed again: `unbuilt` #38

**C249**
- a batch journal at `decide`: `unbuilt` #38

**C250**
- the version gate's place in the order of checks: `unbuilt` #46

**C251**
- `u` in reviews older than the lost own entry: `unbuilt` #127

**C252**
- an unverified create without an entry: `unbuilt` #38

**C253**
- a booked destination that the gate holds: `unbuilt` #38

**C254**
- a booked destination that became a source: `unbuilt` #38

**C255**
- a new gate result: that row left out, the rest recorded: `tests/test_fx_gate.py:2341`

**C256**
- the first file: approved, skipped or split: `tests/test_fx_gate.py:2370`, `tests/test_fx_gate.py:2459`
- the second: nothing recorded where approved: `tests/test_fx_gate.py:2370`
- where skipped: it stays skipped: `tests/test_fx_gate.py:2492`
- where split differs: withdrawn: `tests/test_fx_gate.py:2459`

**C300**
- each framing fault: exit 5: `tests/test_decide.py:1460`
- the number of the line at fault: `untested`

**C301**
- a line and a file at the exact limits: `untested`

**C302**
- a long name is cut and read back: `tests/test_decide.py:1621`

**C303**
- a file over 4 MiB: exit 2: `tests/test_decide.py:1728`
- a rule ID too long for its comment: exit 2: `untested`

**C304**
- no line 1 or an unrecorded review: exit 3: `tests/test_decide.py:720`
- a malformed line 1 or an empty file: exit 3: `untested`

**C305**
- spaces after the ULID, or no line 2: `untested`

**C306**
- line 1, line 2 and a NULL `version_tuple`: `tests/test_review_file.py:1158`, `tests/test_review_file.py:190`

**C307**
- lines in reverse order: `tests/test_decide.py:391`

**C308**
- IDs lengthened to 7 characters: `tests/test_review_file.py:201`
- that file saved and decided: `untested`

**C309**
- malformed IDs: exit 5: `tests/test_decide.py:1460`
- unknown IDs: exit 5: `tests/test_decide.py:641`
- a longer ending: unknown: `untested`

**C310**
- a line twice or without its parent: exit 5: `tests/test_decide.py:641`

**C311**
- a row not in the review, or proposed again: exit 3: `tests/test_decide.py:720`

**C312**
- an omitted re-proposed row: `tests/test_decide.py:738`

**C313**
- E7 character by character, in any order: `tests/test_review_file.py:190`
- an empty name ends the line with `(none)`: `untested`

**C314**
- the order of candidate lines: `untested`

**C315**
- spacing, blank lines and comments do not matter: `untested`

**C316**
- a no-break space: exit 5: `tests/test_decide.py:1460`
- a space before `#`: exit 5: `untested`

**C317**
- malformed money or a trailing word: exit 5: `untested`

**C318**
- a split the user writes: `tests/test_decide.py:1496`
- malformed part amounts: exit 5: `untested`

**C319**
- a memo with an injected row stays one row: `tests/test_decide.py:1603`

**C320**
- a homoglyph account at `a`: exit 5: `tests/test_decide.py:1460`
- at `?`: exit 5: `tests/test_decide.py:641`
- at `s`: exit 5: `untested`

**C321**
- U+202E in the column and in `knn:`: `untested`

**C322**
- such a destination is never `a`: `tests/test_review_file.py:265`

**C323**
- a staged account left as shown: `tests/test_decide.py:906`

**C324**
- the split as proposed, then the user's: `tests/test_review_refusals.py:163`, `tests/test_review_refusals.py:184`

**C325**
- `(none)` at `?`: undecided: `untested`
- `(none)` at `a`: exit 5: `tests/test_decide.py:641`
- `(none)` on a part: exit 5: `tests/test_review_refusals.py:404`
- an account over `(split)`: exit 5: `tests/test_decide.py:641`

**C326**
- the comments above a rule's row: `untested`
- with a no-create offer: `untested`
- with an offered match: `untested`

**C327**
- both notes on one annotation line: `untested`

**C328**
- `knn:` keeps the order given: `untested`
- one account with score 1: `untested`

**C329**
- the document hint: `unbuilt` #41

**C330**
- comment lines are not read: `untested`

**C331**
- a line number and a fixed reason, nothing quoted: `tests/test_decide.py:1460`, `tests/test_decide.py:641`

**C332**
- which of two faults is reported: `untested`

**C333**
- no row to list: exit 1: `tests/test_review_file.py:1259`
- a row that cannot be shown: exit 2: `tests/test_review_file.py:1342`, `tests/test_review_file.py:1354`

**C334**
- a row line longer than 4096 bytes: `untested`

**C335**
- the source account at `a`: exit 5: `tests/test_decide.py:641`, `tests/test_decide.py:1557`
- typed at `?` or `s`: exit 5: `untested`
- a proposed source account: undecided, `a` exit 5: `untested`

**C336**
- wrong posting lines of a split: exit 5: `tests/test_decide.py:641`
- `(split)` without a posting line: exit 5: `untested`

**C337**
- standard output fails part-way: `untested`

**C338**
- an ID that also ends an unlisted row's: `untested`

**C339**
- one proposed part: accepted, as written or typed over: `tests/test_review_file_examples.py:1018`
- changed amounts need two parts: `tests/test_review_file_examples.py:1031`

**C340**
- left as written at `?` and `s`: accepted: `tests/test_review_refusals.py:308`
- amounts changed, or at `a`: exit 5: `tests/test_review_refusals.py:290`, `tests/test_review_refusals.py:308`

**C341**
- an account gone: exit 5, at `?` and `s` accepted: `tests/test_review_refusals.py:308`
- applied: the create seen again is a no-op: `tests/test_decide.py:1050`

**C342**
- a written split under `fx_confirmation`: exit 5: `tests/test_fx_gate.py:2263`
- under `no_create_multi`: exit 5: `untested`
- on a trade line: exit 5: `untested`
- with `m`: exit 5: `tests/test_decide.py:1099`
- with `a` beside a candidate: accepted: `tests/test_fx_gate.py:2281`
- on a queued FX leg: approved: `tests/test_fx_gate.py:2194`
- a search falls away: kept, not approved: `tests/test_fx_gate.py:2244`
- a part into two currencies: exit 5: `tests/test_fx_gate.py:2210`
- a part of unknown currency: not approved: `tests/test_fx_gate.py:2227`

**C344**
- saved as written: undecided: `untested`
- another account typed over at `a` or `?`: exit 5: `tests/test_decide.py:641`
- another account at `s`: exit 5: `untested`
- `(none)` typed over: exit 5: `untested`

**C345**
- a line that ends before its account: exit 5: `untested`

**C346**
- a source account that cannot book: rows queued: `tests/test_decide.py:1573`

**C347**
- a long split part is written whole and read: `tests/test_decide.py:1647`
- a candidate's long posting line: `tests/test_decide.py:1682`
- a long line without a description: `tests/test_decide.py:1707`

**C348**
- `.0` with another amount: exit 5: `tests/test_decide.py:641`
- `.0` with another account: exit 5: `tests/test_decide.py:641`
- `.0` with another currency: exit 5: `untested`

**C349**
- a part of zero: exit 5: `tests/test_decide.py:1557`

**C350**
- parts one cent off: exit 5: `tests/test_decide.py:1557`

**C351**
- a part closed or not of the currency: exit 5: `tests/test_review_file_examples.py:974`

**C352**
- what is written for a previous split: `unbuilt` no issue

**C353**
- parts that do not balance: exit 5: `unbuilt` no issue

**C354**
- the previous split edited or deleted: `unbuilt` no issue

**C355**
- the previous split accepted unchanged: `unbuilt` no issue

**C356**
- when no previous split is shown: `unbuilt` no issue

**C357**
- two parts to one account edited: `unbuilt` no issue

**C358**
- parts left as written keep their accounts: `tests/test_review_refusals.py:201`, `tests/test_review_refusals.py:267`

**C359**
- parts shown alike are read as text: `tests/test_review_refusals.py:228`
- alike and one account: accepted: `tests/test_review_refusals.py:243`

**C360**
- a placeholder name shows `(none)`: `tests/test_review_refusals.py:328`

**C361**
- the same on a part: `tests/test_review_refusals.py:344`

**C362**
- 9999 parts: written and accepted: `tests/test_review_refusals.py:487`
- 10000 parts: exit 2: `tests/test_review_refusals.py:497`

**C363**
- 10000 postings: written and accepted: `tests/test_review_refusals.py:512`
- 10001 postings: exit 2: `tests/test_review_refusals.py:522`

**C364**
- `a` with an expense typed over: exit 5: `tests/test_review_refusals.py:570`
- with an own account: kept, nothing created: `tests/test_review_refusals.py:815`

**C365**
- `a` after a confirm: exit 5: `tests/test_review_refusals.py:583`

**C366**
- `a` after `s`: exit 5: `tests/test_review_refusals.py:601`

**C367**
- a create is not recorded again: exit 5: `tests/test_review_refusals.py:612`

**C368**
- `a` after the match was given up: exit 5: `tests/test_review_refusals.py:625`

**C369**
- `a` that would only queue: exit 5: `tests/test_review_refusals.py:637`

**C370**
- `a` beside an entry not matched: exit 5: `tests/test_review_refusals.py:665`
- with H deleted: a create: `tests/test_review_refusals.py:679`

**C371**
- the comment where the column shows `(none)`: `tests/test_review_refusals.py:421`
- the comment on a split: `tests/test_review_refusals.py:437`
- the comment where the entry has a copy: `tests/test_review_refusals.py:454`

**C372**
- a review that shows the name itself: `tests/test_review_refusals.py:363`

**C373**
- a part under another number: exit 5: `tests/test_review_refusals.py:255`

**C374**
- a split written on a row named `(split)`: `tests/test_review_refusals.py:387`

**C375**
- nothing created: recorded: `tests/test_review_refusals.py:871`
- a new gate result: left out, then kept: `tests/test_review_refusals.py:890`
- an applied or unverified row: `tests/test_review_refusals.py:909`
- a search that cannot be answered: exit 2: `tests/test_review_refusals.py:922`
- `m` on H: chosen: `tests/test_review_refusals.py:826`
- `a` that confirms another entry: `tests/test_review_refusals.py:835`

**C376**
- each entry of a line counts for G5: `tests/test_review_refusals.py:708`
- G5 where G3 refuses too: `tests/test_review_refusals.py:727`
- G4 where G5 refuses too: `tests/test_review_refusals.py:754`
