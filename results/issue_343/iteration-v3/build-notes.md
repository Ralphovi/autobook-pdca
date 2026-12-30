# Build notes: issue 343, iteration 3

Withheld from the reviewer. Base `381c998`. No file under `src/` or `docs/` is changed: this
is a list, its comparison, tests, and stricter asserts in three existing test files.

## For the human (§6)

1. **NEEDS-HUMAN: six contradictions between the code and v1**, drafts A to F below. They cover
   32 parts, listed `defect`. None is filed. The one that could book wrongly is E: `decide`
   takes an account typed over a trade line's `(none)`. F is new in this iteration.
2. **The previous split (C352 to C357, and C353 inside C331) has no issue.** Draft G.
3. **226 parts are `untested`** because of the limit of 60. Draft H. With the 32 `defect` parts
   they keep #344 waiting: 258 parts.
4. **Does the limit of 60 apply as I read it?** I count parts of cases that a *new* test covers.
   To stay at 60 I dropped working tests of iteration 2 (see *What changed*).
5. C4-verify cannot go red then green: this slice changes no production code, so its exit 77 is
   expected. The mutation runs below are the evidence in its place.

## What changed since iteration 2, by finding

| Finding | Answer |
|---|---|
| The exemptions enforce no floor | `BUILT_BY` binds each issue to the cases that need it, and `OPEN_PARTS = 258` fixes the number of `untested` and `defect` parts, both ways. Attack run on the real list: all `Untested` fails; all `Unbuilt("#127")` gives 568 failures; `Unbuilt("#127")` for C222, `Unbuilt("#41")` for C1 and `Untested()` for C1 each fail. Three permanent tests hold this |
| C117 | New test: the renderer itself writes the `a`, the file is saved unedited, and the two `?` rows are compared column by column |
| C331 | C360, C361 and C372 compare the whole message. `World.refused` and `Books.refused` now compare the ledger's bytes too, so every refusal test that uses them does |
| C48 | New test: status `rejected`, new revision, the other row left out, exit 3. `resolve --reject` itself is under #38 |
| C315 | Five parts |
| `untested` parts the code contradicts | C180, C190, C191, C199, C210, C211 and C212 now have `defect` parts |
| C341 | Split. The plain row's parts at `a`, `?` and `s` are `untested`; the wrong citations are gone |
| Wrong `unbuilt #127` | C70, C72, C82, C143 and C239 moved to tests or `untested`. The reachable halves of C34, C100, C191, C194, C195, C196 and C212 are split out |
| C335 | Split by who wrote the part and by status; the Equity part is named |
| Two approval guards without a test | Both now have one: C85 and C92 (`_check_shown`), C322 (`may_premark` and U+202E) |

Found while re-reading citations: C13 and C188 cited an `exit 3` test on a `pending` row, where
the cases have an `unverified` one. Both are now `untested`. C190 and C212 claimed a test of the
number 2 that the cited test does not make; that is split out.

To make room, these parts of iteration 2 went back to `untested` and their tests are gone: C14
(the retry of confirm and match; `m` on another entry), C44 (the `search` match), C127 (pending,
saved as written), C132, C151 (C6's file), C175 (`m` with a typed account), C206 (F7 on the
applied row), C222 (what is written). Five assert that nothing changes or what a file shows,
three are refusals under a rule that another test still covers, and C132 only turns a `search`
match on an entry into a `chosen` one on the same entry. The new tests cover
C48, C85, C92, C117 (two parts), C239 (three) and C322.

## Design

- **The list is Python** (`tests/review_file_cases.py`), so ruff refuses a duplicate case.
- **The numbers come from pytest's own collection** in a subprocess, not from a search of the
  text: a nested or deselected function is no test.
- **`OPEN_PARTS` is exact, not a maximum.** With a maximum, tests written later would leave room
  for as many to vanish. The cost is one changed number per change of the list.
- **`BUILT_BY` binds cases, not parts.** It does not stop someone from calling a reachable part
  of C7 `unbuilt #127`. Binding parts would repeat 76 labels in a second file. The rest is left
  to whoever reads the diff.
- The comparison never judges whether a named test *covers* its part.

## Limits

- `untested` is no evidence that the code is right. I ran most of these parts by hand in this
  iteration (throw-away probes over the same `Books` and `World` fixtures) and moved those that
  contradicted v1 to `defect`. I kept no record part by part. Not run: C239 with the row
  approved before the edits, and C195 and C196 with their variants of changed files.
- `applied`, `unverified` and `rejected` rows, and reviews of `approved` ones, are set by hand
  in the store, since no command reaches them. The file is still the renderer's and `decide` is
  the real command.
- C239's tests hand the renderer its row, with the judged fee's mark set by hand. The ledger
  holds the matched entry, and `decide` searches it.
- C85 and C92 change the review record by hand, as those cases ask.
- I could not read iteration 2's `build-notes.md` while writing this (permission denied), so the
  drafts are written anew and may differ in wording from the earlier ones.

## Doubtful cases, and how I judged them

No case of v1 was corrected: `0005` does not settle any contradiction against its case.

- **C180 and C199, `m` on an edited match.** The case says exit 5 under G2 and the code gives
  exit 5, for another reason (`decide.py:953`, `:826`). I kept `defect`: the refusal does not
  depend on the edit, so a test would pass for the wrong reason until draft B is fixed.
- **C239, the comment over `(none)`.** `_confirming` (`review_file.py:1337`) never looks at
  `trade_match`, so the row counts as creatable. v1's question 41 says that the command hands
  the renderer no trade line yet, so no user sees it today. Still `defect` and not `unbuilt`:
  the renderer takes such a row now.
- **C239, an account typed over `(none)`.** v1's question 58 already records it as built. The
  case still asks for exit 5, so `defect`.
- **C190 and C212 with a copy.** The comment is right and tested. `held_match` is not: it holds
  the held form (`review_file.py`, `_held_match`), so `decide` refuses the unedited file.
- **C22, C70, C72, C82, C100, C194 to C196.** Listed by what the renderer does with a row handed
  to it. What the command must find itself stays with #127.
- **C331.** One part per group of refusals; the last, for cases without a test, is `untested`.

## Refute your own test

**(a) Genuine red? Yes.** This slice has no fix to revert, so I broke the production code
instead: 33 edits in `decide.py`, `review_parser.py` and `review_file.py`, one at a time, each
with a run of `test_review_file_examples.py` and then restored. All 46 tests went red at least
once. 31 edits turned something red. Two did not: ignoring a changed gate result in
`_Table.outcome` alone, and recording a second `s` again (the row already holds those values).
An edit that makes the refusal quote the account turns C360, C361 and C372 red, which
iteration 2's asserts did not notice. `git diff src` is empty afterwards. The comparison's five
failures and the two new ones each have a permanent test.

**(b) Production path? Yes.** The example tests run `autobook decide` through `cli.main`, on a
file from `write_review_file` or `autobook review-file`. Nothing is mocked.

**(c) Fixture includes the fault? Yes.** The entry is really edited, copied or deleted in the
ledger that `decide` loads; the rejected row has its new revision; the record really holds an
entry that no line shows.

## What I ran

- `engine/nox.sh gate`: green, 4863 passed. It covers fmt, lint, types, test-3.14, licences,
  typos and docs.
- The 33 broken variants above, through `engine/nox.sh test-3.14`.
- `gitleaks dir` on the six files: no leaks. `git apply --check` of `patch.diff` on `381c998`.
- Python 3.11 to 3.13 were not run.

## Draft issues (not filed)

**A. `review-file` marks `m` under an `unverified` row.** R4 writes no `m` there; the renderer
marks the `chosen` match of any row that has one (`review_file.py:922`). Together with B, the
unedited file exits 5. Cases C44, C180, C187, C188, C190, C191, C199, C210.

**B. `decide` cannot reapprove an `unverified` row's `chosen` match.** `_check_reasserted`
(`decide.py:826`) accepts only `approved`; G2 also names `unverified`. No mark reapproves such a
row. Cases C45, C180, C189, C190, C191, C197, C198, C199, C210, C211.

**C. An `unverified` match with a copy is recorded in the held form.** R3 wants `null`.
`_held_match` treats `unverified` like `approved`, so `decide` exits 5 on the file as written
and without the row. Cases C190, C212.

**D. `s` on a `pending` row leaves a lost `chosen` match on it.** G4 wants it cleared.
`_changes` (`decide.py:767`) clears it for `approved` only. Case C228.

**E. `decide` takes an account typed over a trade line's `(none)`.** The account is fixed (R11).
The parser knows a trade line only by its staged clearing account (`review_parser.py:539`,
`:605`). With `a`, the row is booked to the typed account. Case C239; must be fixed before #127
gives rows a trade line.

**F. The comment on a trade line shown with `(none)` asks for an account.** R4: it must say that
the row cannot be created as shown. `_confirming` (`review_file.py:1337`) ignores
`trade_match`. Case C239.

**G. Build the previous split.** v1 specifies it (C352 to C357) and calls it not built; no issue
covers it. Done when the parts marked "no issue" in `tests/review_file_cases.py` have tests.

**H. Write the tests that the limit of #343 left over.** 226 parts are `Untested()` in
`tests/review_file_cases.py`. Replace each with a test and lower `OPEN_PARTS`. First those that
approve or release: C119, C128, C143, C205, C223 to C230, C233, C238. #344 waits for this and
for A to F.

## Every part and its test

260 cases, 650 parts: 316 tested (60 by new tests), 226 `untested`, 32 `defect`, 38 `#127`, 15 `#38`, 2 `#46`, 1 `#41`, 20 `no issue`.
Paths are under `tests/`.

| Case | Part | Covered by |
|---|---|---|
| C1 | two `m` on one entry, EUR and GBP: chosen matches | `test_review_candidates.py:881` |
| C2 | two `m` on one entry in one currency: exit 5 | `test_decide.py:697`, `test_review_candidates.py:1492` |
| C3 | `m` on the row line: exit 5 | `test_decide.py:643` |
| C4 | an unknown candidate ID: exit 5 | `test_decide.py:1101` |
| C5 | date edited: exit 5 | `test_review_candidates.py:1345` |
| C5 | amount edited: exit 5 | `test_review_candidates.py:1345` |
| C5 | account edited: exit 5 | `test_review_candidates.py:1345` |
| C5 | currency edited: exit 5 | untested |
| C6 | `a` on an automatic trade match: a `search` match | `test_decide.py:1198`, `test_review_candidates.py:430` |
| C7 | `u` on the proposed line: decoded as a create | `test_decide.py:1198` |
| C7 | the create recorded, `matched_entry` cleared | unbuilt, #127 |
| C8 | `s` with `u` on the proposed line: exit 5 | untested |
| C9 | `-` written on the proposed match's line | `test_review_file.py:631` |
| C9 | `a` records a `search` match, not a create | untested |
| C10 | one line of kind `m` for an entry two searches find | untested |
| C10 | `lines` holds it once, `shown` in both screens | untested |
| C11 | the amount column shows the movement in the row's currency | untested |
| C13 | F1 saved again: exit 3 | untested |
| C13 | F6 written: offer `full`, `held_match` null, R's line | untested |
| C13 | F6 saved with `?`: unchanged | `test_decide.py:1022` |
| C13 | F6 without the row: unchanged | `test_decide.py:1022` |
| C13 | F6 with `s`: unchanged | `test_decide.py:1022` |
| C13 | F6 with `a`: the create reapproved | `test_review_file_examples.py:616` |
| C13 | F6 with `m` on R: exit 5 | `test_review_file_examples.py:629` |
| C14 | retry of the create: nothing changes | `test_decide.py:1052` |
| C14 | retry of the confirm and the match: nothing changes | untested |
| C14 | the create typed over: exit 5 | `test_review_file_examples.py:281` |
| C14 | `s` on an applied row: exit 5 | `test_decide.py:1052` |
| C14 | `m` on another entry: exit 5 | untested |
| C14 | after P and Q are edited the first file is accepted | untested |
| C16 | two identical entries: one line with the number 2 | `test_review_candidates.py:1315` |
| C17 | `m` on that line: exit 5 | `test_decide.py:1155` |
| C18 | offer `no_create_multi` and its comment | `test_review_file.py:543`, `test_review_file.py:631` |
| C18 | one candidate line with the number 2 | `test_review_candidates.py:1315` |
| C18 | `entries` holds two identities, each with `count` 1 | untested |
| C19 | `m` on a line of two identities: exit 5 | `test_review_candidates.py:1315` |
| C20 | `m` on a destination-only line: exit 5 | `test_review_candidates.py:1055` |
| C21 | an approved create | `test_review_candidates.py:1055` |
| C21 | the entry is in `shown.exact` under the destination | `test_review_candidates.py:1055` |
| C22 | `a` on a trade line without candidate: create over an empty `shown.exact` | untested |
| C23 | the same row at `?`: `approved` null | untested |
| C24 | row `?`, `m` on Q, `-` on R | `test_review_file.py:631` |
| C24 | `held_match` chosen | `test_review_file.py:721`, `test_review_file.py:543` |
| C24 | the offer of that approved row is `full` | untested |
| C24 | the pending row: both lines `-`, `held_match` null | untested |
| C25 | F7 saved as written keeps the match | `test_review_candidates.py:2299` |
| C25 | the approval moves to F7's record | untested |
| C26 | the `m` cleared: withdrawn and released | `test_review_no_reject.py:305` |
| C27 | the next review marks `m`, `held_match` chosen | `test_review_file.py:721` |
| C28 | saved as written: a row keeps its match and takes the approval | `test_review_candidates.py:2299` |
| C28 | both rows of the conversion keep theirs | untested |
| C32 | written: one line, no `m`, the held form of `held_match` | `test_review_file.py:543`, `test_review_file.py:631` |
| C32 | saved as written: accepted, the approval moves | `test_review_candidates.py:2299` |
| C32 | without the row: the same | `test_review_candidates.py:2324` |
| C32 | `u` on the line: exit 5 | untested |
| C32 | `apply` queues the row | unbuilt, #38 |
| C33 | a `search` match: no `m`, `held_match` search | `test_review_file.py:721` |
| C33 | an applied row: lines `-`, `held_match` null | `test_review_file.py:721` |
| C34 | the first review with `m`: a chosen match | `test_review_no_reject.py:305`, `test_decide.py:948` |
| C34 | G with `m` cleared and `u` on N: withdrawn, N judged | unbuilt, #127 |
| C34 | G saved as written: exit 5 | `test_decide.py:1290` |
| C34 | the first review's `m` again: chosen again | untested |
| C34 | N stays covered after it | unbuilt, #127 |
| C34 | H saved as written: the approval unchanged | untested |
| C34 | H saved as written: the judgement unchanged | unbuilt, #127 |
| C34 | H with `m` cleared: the match withdrawn | `test_review_no_reject.py:305` |
| C34 | H with `m` cleared: the judgement kept | unbuilt, #127 |
| C34 | J with `u` cleared: the judgement ended | unbuilt, #127 |
| C36 | `u` recorded under `unrelated`, status unchanged | unbuilt, #127 |
| C39 | a second copy of the judged entry shares its line, `-` | unbuilt, #127 |
| C44 | U1 saved as written, creates: nothing recorded | `test_decide.py:1022`, `test_review_no_reject.py:362` |
| C44 | U1 saved as written, the `search` match: nothing recorded | untested |
| C44 | U1 saved as written, rows with a `chosen` match: accepted | defect: `review-file` marks `m` on the `chosen` match of an `unverified` row, where R4 writes no `m` under such a row. |
| C45 | `m` on the chosen match of X: reapproval | defect: `decide` refuses an `m` on an `unverified` row's `chosen` match as no longer held, although G2 accepts it on an `unverified` row. |
| C45 | `a` on the create: reapproval | `test_review_file_examples.py:616` |
| C45 | `m` on X and on M: both reapproved | defect: `decide` refuses an `m` on an `unverified` row's `chosen` match as no longer held, although G2 accepts it on an `unverified` row. |
| C46 | `s` on a create: nothing recorded | `test_decide.py:1022` |
| C46 | a row with a chosen match deleted: nothing recorded | `test_review_file_examples.py:592` |
| C46 | a changed gate result: the row left out and reported | `test_review_file_examples.py:638` |
| C48 | V saved after the row was rejected: exit 3 | `test_review_file_examples.py:601` |
| C48 | `resolve --reject` records the rejection | unbuilt, #38 |
| C49 | never `a`, a no-create comment, the offers | `test_review_file.py:543`, `test_review_file.py:631` |
| C50 | `a` on a `no_create` row: exit 5 | `test_review_no_reject.py:175` |
| C51 | `a` with a typed account on a rule-excluded row: exit 5 | `test_review_file_examples.py:786` |
| C52 | `a` with a typed account on an `out_of_scope` row: exit 5 | untested |
| C53 | a create over the empty set | untested |
| C54 | `m` on a `no_create` row: a chosen match | `test_review_no_reject.py:305` |
| C55 | EUR and GBP rows both take one entry | `test_review_candidates.py:881` |
| C57 | `s` on a `no_create` row: exit 5 | `test_review_no_reject.py:175` |
| C59 | `s` on a `no_create_multi` row: skipped | `test_review_no_reject.py:218` |
| C60 | the offer is the record's, not the comment's | untested |
| C62 | offer `full` for an ordinary multi-currency row | `test_review_candidates.py:808` |
| C63 | the ID of an `m` line | `test_review_candidates.py:430` |
| C63 | the ID of an `e` line | `test_review_candidates.py:1055` |
| C64 | `(split)` and every posting in order | `test_review_candidates.py:1721` |
| C65 | an edited candidate description is not compared | untested |
| C66 | an edited posting-line amount: exit 5 | `test_decide.py:1101` |
| C67 | `a` with two `u`: exit 5 | untested |
| C68 | `a` with `u` on another entry only: exit 5 | untested |
| C70 | an `e` line in GBP, in `shown.settlement` | untested |
| C71 | `m` on an `e` line: exit 5 | `test_review_candidates.py:1055`, `test_review_candidates.py:1038` |
| C72 | `lines` holds the GBP movement | untested |
| C73 | written: `(split)` amount, posting lines, null in `lines` | `test_review_file.py:965` |
| C73 | computed from the ledger for the settlement row | unbuilt, #127 |
| C74 | one record object, `approved` and `unrelated` null | `test_review_file.py:543` |
| C75 | `shown.exact` present and empty | untested |
| C75 | `shown` has no `settlement` member | untested |
| C76 | `units` is a string, no float | `test_review_file.py:965`, `test_review_file.py:1010` |
| C77 | offer `no_create` and its comment | `test_review_file.py:543`, `test_review_file.py:631` |
| C77 | the fee entry in `shown.settlement`, as the renderer is handed it | `test_review_file.py:788` |
| C77 | the command finds the fee entry | unbuilt, #127 |
| C78 | `a` on that row: exit 5 | `test_review_no_reject.py:175` |
| C79 | `u` recorded, status unchanged | unbuilt, #127 |
| C80 | `s` with `u` on evidence: skipped, judged | unbuilt, #127 |
| C81 | an amount typed over `(split)`: exit 5 | untested |
| C82 | written: one `e` line, its three postings, no comment | untested |
| C82 | offer `full`, the entry in `shown.settlement` and `shown.exact` | untested |
| C82 | the command finds it on the settlement screen | unbuilt, #127 |
| C83 | `u` recorded under the settlement account | unbuilt, #127 |
| C84 | an `e` line, in `lines` and `shown.transfer` | `test_review_candidates.py:1038`, `test_review_candidates.py:1176` |
| C84 | offer `no_chosen_match` | untested |
| C85 | a record holding an entry no line shows: exit 5 | `test_review_file_examples.py:833` |
| C86 | the evidence line holds `units` `0.1260` | untested |
| C87 | two candidate lines, offer `no_chosen_match` | `test_review_candidates.py:784` |
| C88 | `m` where none is offered: exit 5 | `test_review_candidates.py:784` |
| C89 | one `e` line, its comment, amount and `shown.exact` | `test_review_candidates.py:1245` |
| C89 | offer `no_chosen_match` and the fields of `lines` | untested |
| C90 | `a`: a create bound under both destinations | untested |
| C90 | that line's amount edited: exit 5 | untested |
| C91 | an unsearched own account typed over: queued, edit kept | `test_review_candidates.py:2170` |
| C92 | an occurrence no line shows: exit 5 | `test_review_file_examples.py:846` |
| C93 | counts that agree: a create | untested |
| C94 | a candidate line twice: exit 5 | `test_review_candidates.py:1345` |
| C95 | a posting line twice: exit 5 | untested |
| C96 | split accounts exchanged: queued, both edits kept | `test_review_file_examples.py:988` |
| C97 | one `m` line, `(split)`, both posting lines, no comment | `test_review_file.py:631` |
| C97 | offer `fx_confirmation`, `fx_offered` true | `test_review_file.py:543` |
| C98 | `m`: a chosen match | `test_review_candidates.py:697` |
| C99 | `u` recorded under `unrelated` | unbuilt, #127 |
| C100 | the next review: `no_chosen_match`, both lines `-` | untested |
| C100 | the judgement kept, unchanged | unbuilt, #127 |
| C101 | saved as written: accepted, the row stays queued | `test_review_candidates.py:430`, `test_review_refusals.py:882` |
| C101 | the judgement stays in force | unbuilt, #127 |
| C102 | `u` under `no_chosen_match`: exit 5 | untested |
| C103 | what is written for a price-balanced entry | untested |
| C104 | `m` on a line not offered: exit 5 | `test_review_candidates.py:697` |
| C105 | `m` on the offered line: a chosen match | `test_review_candidates.py:697` |
| C106 | `a`: a create over all three entries | untested |
| C107 | offer `full` | `test_review_candidates.py:2127` |
| C107 | `fx_offered` false | untested |
| C107 | `a` with the account unchanged aborts | `test_review_file_examples.py:1010` |
| C108 | the judgement still covers P and F | unbuilt, #127 |
| C109 | F's `u` cleared: covers P only | unbuilt, #127 |
| C110 | `a` on a no-create row: exit 5 | `test_review_no_reject.py:175` |
| C111 | `a` with a kept `u`: exit 5 | untested |
| C112 | the `u` cleared: an approved create | `test_review_candidates.py:1055` |
| C112 | the judgement ends, `unrelated` null | unbuilt, #127 |
| C113 | what is written for the transfer into a multi-currency account | untested |
| C114 | `m` on that line: a chosen match | `test_review_refusals.py:837` |
| C115 | `m` under `full` with `fx_offered` false: a chosen match | `test_review_candidates.py:2127` |
| C116 | offers and `held_match` of F1's rows | untested |
| C117 | F1 saved as written: a confirm of the row it marks | `test_review_file_examples.py:259` |
| C117 | the two other rows stay `pending` | `test_review_file_examples.py:259` |
| C117 | `apply --from` reads the same confirm | unbuilt, #38 |
| C119 | `s`, then `m`: skipped, then a chosen match | untested |
| C120 | Q claimed since: exit 5 | `test_review_candidates.py:1412` |
| C122 | `s` over the lost match: skipped, cleared | `test_review_file_examples.py:298` |
| C122 | `a` over it: exit 5 | `test_review_file_examples.py:290` |
| C122 | `m` on R over it: exit 5 | `test_review_candidates.py:1533` |
| C122 | `?` over it: pending, cleared | `test_review_candidates.py:1533` |
| C124 | a copy of Q: the whole file refused | `test_review_file_examples.py:309` |
| C124 | P2 booked since: a confirm of P | untested |
| C124 | `apply` queues the row later | unbuilt, #38 |
| C125 | one row releases Q, another takes it | `test_review_candidates.py:1492` |
| C126 | `a`, then `m` on Q: the create replaced | `test_review_file_examples.py:319` |
| C126 | `m` on Q again: seen again | `test_review_candidates.py:2299` |
| C126 | `m` on R: Q released | `test_review_file_examples.py:331` |
| C126 | `a`: a create, R released | `test_decide.py:457` |
| C126 | `?`: pending, no approval | `test_decide.py:426`, `test_review_candidates.py:2203` |
| C127 | written while pending: `?`, one `-` line with 2 | `test_review_candidates.py:516`, `test_review_candidates.py:1315` |
| C127 | pending, saved as written: unchanged | untested |
| C127 | pending, `a`: exit 5 | `test_review_candidates.py:2012` |
| C127 | approved, saved as written: withdrawn, match kept | `test_review_file_examples.py:342` |
| C127 | approved, `a`: exit 5 | untested |
| C128 | `s`, then `a`: a create, the match cleared | untested |
| C129 | F4, an own account typed over: queued, edit kept | `test_review_candidates.py:516`, `test_review_refusals.py:826` |
| C129 | F4, an expense typed over: a create | `test_review_candidates.py:2012` |
| C129 | F1, an expense typed over: a create, not a confirm | `test_decide.py:1235`, `test_review_refusals.py:811` |
| C132 | `m` on the confirmed match: chosen | untested |
| C134 | `?` or no row: the confirm withdrawn, match kept | `test_review_file_examples.py:358` |
| C134 | after P is edited: the same, no new revision | untested |
| C136 | a copy joins the held match: exit 5 | `test_review_candidates.py:2367` |
| C136 | Autobook's entry edited: exit 5 | `test_review_candidates.py:1394`, `test_review_candidates.py:2347` |
| C141 | `s` on b8d1c4, twice: released, then nothing | `test_review_file_examples.py:369` |
| C141 | `s` on c9e2d5: skipped | `test_decide.py:840` |
| C141 | that `s` again: nothing changes | untested |
| C141 | `s` after C117: released | `test_review_file_examples.py:381` |
| C142 | a closed account typed over: exit 5 | `test_decide.py:643` |
| C142 | a closed clearing account: that row queued | `test_decide.py:663` |
| C143 | F1 after the `s`: a confirm again | untested |
| C143 | C7's file with `u` cleared: a confirm | untested |
| C144 | after C117, typed over: queued, match stays | `test_review_file_examples.py:394` |
| C144 | after the `s`: queued, match cleared | untested |
| C150 | F4's `a` on the applied confirm: exit 5 | `test_review_file_examples.py:408` |
| C151 | C7's file again: nothing changes | unbuilt, #127 |
| C151 | C6's file: exit 5 | untested |
| C152 | F1 without the rows, a create applied: unchanged | `test_decide.py:1052` |
| C152 | F1 with `?`: unchanged | untested |
| C152 | F1 with `s`, a create applied: exit 5 | `test_decide.py:1052` |
| C152 | the later review: lines `-`, `held_match` null | `test_review_file.py:721` |
| C152 | the later review saved as written: unchanged | untested |
| C152 | its `a`: exit 5 | untested |
| C152 | its `s`, a create applied: exit 5 | `test_decide.py:1052` |
| C152 | its `m` on Q': exit 5 | untested |
| C152 | the next `apply` returns the rows | unbuilt, #38 |
| C168 | `a` over a match the later review did not show: exit 5 | `test_review_file_examples.py:765` |
| C174 | an own account typed over, `a`, `s` or `?`: exit 5 | `test_review_file_examples.py:655` |
| C175 | an expense typed over, `?` or `a`: exit 5 | `test_review_no_reject.py:206`, `test_decide.py:1040` |
| C175 | with `s`: exit 5 | untested |
| C175 | `m` on X with an account typed over X's row: exit 5 | untested |
| C177 | `m` on another candidate: exit 5 | `test_review_file_examples.py:665` |
| C177 | `a` over the match: exit 5 | `test_review_file_examples.py:672` |
| C177 | `m` on a line the record does not name: exit 5 | untested |
| C179 | `m` on a `search` match: reapproved as chosen | `test_review_file_examples.py:679` |
| C179 | `a`: the confirm reapproved | `test_review_file_examples.py:688` |
| C179 | after T is edited: exit 5 | `test_review_file_examples.py:697` |
| C179 | a stale confirm: exit 5 | `test_review_file_examples.py:705` |
| C180 | `m` on the edited X: exit 5 under G2 | defect: `decide` refuses every `m` on an `unverified` row's `chosen` match before G2 looks at the entry, so G2's refusal of an edited one is never made. |
| C180 | `m` on Y after the edit: exit 5 | untested |
| C180 | saved as written or with `s`: nothing recorded | defect: `review-file` marks `m` on the `chosen` match of an `unverified` row, where R4 writes no `m` under such a row. |
| C180 | `a` after the edit of X: exit 5 | untested |
| C180 | `a` after the edit of T: exit 5 | `test_review_file_examples.py:697` |
| C187 | U1 and U2: every candidate line `-` | defect: `review-file` marks `m` on the `chosen` match of an `unverified` row, where R4 writes no `m` under such a row. |
| C187 | `held_match` of a `chosen` match | `test_review_file.py:721` |
| C187 | `held_match` of a `search` match, and null for a create | untested |
| C187 | U2 saved as written: nothing recorded | defect: `review-file` marks `m` on the `chosen` match of an `unverified` row, where R4 writes no `m` under such a row. |
| C187 | U2 without the row: nothing recorded | `test_review_file_examples.py:592` |
| C188 | U2 after the row is proposed again: exit 3 | untested |
| C188 | U5 written: both lines `-` | defect: `review-file` marks `m` on the `chosen` match of an `unverified` row, where R4 writes no `m` under such a row. |
| C188 | U5 `held_match` names M | `test_review_file.py:721` |
| C188 | U5 saved as written: nothing recorded | defect: `review-file` marks `m` on the `chosen` match of an `unverified` row, where R4 writes no `m` under such a row. |
| C188 | U5 without the row: nothing recorded | `test_review_file_examples.py:592` |
| C189 | `m` on M: reapproved | defect: `decide` refuses an `m` on an `unverified` row's `chosen` match as no longer held, although G2 accepts it on an `unverified` row. |
| C189 | `apply --from` records the same | unbuilt, #38 |
| C190 | with a copy: its line `-`, the comment naming `resolve --reject` | `test_review_no_reject.py:362` |
| C190 | with a copy: the number 2, and N's line `-` | untested |
| C190 | with a copy: `held_match` null | defect: For an `unverified` row whose `chosen` match has a copy, `review-file` records the held form in `held_match`, where R3 has `null`, so `decide` refuses the file as written. |
| C190 | with a copy, saved as written or without the row | defect: For an `unverified` row whose `chosen` match has a copy, `review-file` records the held form in `held_match`, where R3 has `null`, so `decide` refuses the file as written. |
| C190 | `m` on that line: exit 5 | `test_review_no_reject.py:362` |
| C190 | copy removed: both lines `-` | defect: `review-file` marks `m` on the `chosen` match of an `unverified` row, where R4 writes no `m` under such a row. |
| C190 | copy removed: `held_match` names M's line | untested |
| C190 | copy removed, saved as written: nothing recorded | defect: `review-file` marks `m` on the `chosen` match of an `unverified` row, where R4 writes no `m` under such a row. |
| C190 | copy removed, `m` on M: reapproved | defect: `decide` refuses an `m` on an `unverified` row's `chosen` match as no longer held, although G2 accepts it on an `unverified` row. |
| C191 | `u` on Z's line: a judgement | unbuilt, #127 |
| C191 | the review after it: `-` on F's line | defect: `review-file` marks `m` on the `chosen` match of an `unverified` row, where R4 writes no `m` under such a row. |
| C191 | the review after it: `-` on the judged Z's line | untested |
| C191 | it saved as written or with `s`: accepted | defect: `review-file` marks `m` on the `chosen` match of an `unverified` row, where R4 writes no `m` under such a row. |
| C191 | with `m` on F's line: a reapproval | defect: `decide` refuses an `m` on an `unverified` row's `chosen` match as no longer held, although G2 accepts it on an `unverified` row. |
| C191 | the judgement still covers Z after each | unbuilt, #127 |
| C192 | written with a copy: one line, `-`, `held_match` null | untested |
| C192 | `u` on it and the reviews after | unbuilt, #127 |
| C193 | `u` on the row's own entry: exit 5 | unbuilt, #127 |
| C194 | written: both lines `-`, kind `e`, `full`, `held_match` null | untested |
| C194 | `u` on the own entry's line: exit 5 | unbuilt, #127 |
| C194 | `u` on Z's line: a judgement | unbuilt, #127 |
| C195 | the review after the `autobook-id` is removed: both lines `-` | untested |
| C195 | `u` on D's line, and on Z's: exit 5, or a judgement | unbuilt, #127 |
| C195 | the judgement recorded before, over the later reviews | unbuilt, #127 |
| C196 | the review after the edit: F' and Z `-`, `full`, `held_match` null | untested |
| C196 | `u` on either line, before or after: exit 5 | unbuilt, #127 |
| C197 | `m` on M: a fresh reapproval | defect: `decide` refuses an `m` on an `unverified` row's `chosen` match as no longer held, although G2 accepts it on an `unverified` row. |
| C198 | `a` on the chosen match: exit 5 | untested |
| C198 | `a` with `m`: exit 5 | `test_decide.py:1101` |
| C198 | `m`: approved again | defect: `decide` refuses an `m` on an `unverified` row's `chosen` match as no longer held, although G2 accepts it on an `unverified` row. |
| C199 | `m` on the edited M: exit 5 under G2 | defect: `decide` refuses every `m` on an `unverified` row's `chosen` match before G2 looks at the entry, so G2's refusal of an edited one is never made. |
| C199 | the review written after the edit | untested |
| C199 | it saved as written: nothing recorded | untested |
| C199 | `m` on M': exit 5 | untested |
| C199 | Autobook's M: its line `-`, `held_match` chosen | defect: `review-file` marks `m` on the `chosen` match of an `unverified` row, where R4 writes no `m` under such a row. |
| C199 | Autobook's M: `m` reapproves it | defect: `decide` refuses an `m` on an `unverified` row's `chosen` match as no longer held, although G2 accepts it on an `unverified` row. |
| C200 | a second copy of Q: exit 5 | `test_review_candidates.py:2367` |
| C200 | Q edited, saved as written: exit 5 | `test_review_file_examples.py:431` |
| C200 | Q edited, without the row: exit 5 | `test_review_file_examples.py:431` |
| C200 | Q deleted, saved as written: exit 5 | `test_review_candidates.py:2367` |
| C200 | Q deleted, without the row: exit 5 | `test_review_file_examples.py:431` |
| C204 | written: offer `no_create`, one line, the held comment | `test_review_file.py:631`, `test_review_no_reject.py:305` |
| C204 | `u` on another line under a held match: exit 5 | untested |
| C204 | copy removed, `m` cleared: withdrawn | `test_review_no_reject.py:305` |
| C205 | F10 with `m` on R: chosen, Q released | untested |
| C205 | after R, F10 saved as written: exit 5 | `test_review_file_examples.py:446` |
| C205 | after R, F10 without the row: exit 5 | `test_review_file_examples.py:446` |
| C205 | after `s`, F10 without the row: exit 5 | `test_review_candidates.py:2337` |
| C205 | after `?`, F10 without the row: exit 5 | `test_review_file_examples.py:446` |
| C206 | `m` moved to R, then F7 as written: exit 5 | `test_review_file_examples.py:459` |
| C206 | F7 saved as written: accepted | `test_review_candidates.py:2299` |
| C206 | F7 saved as written again: accepted | untested |
| C206 | F7 again on the applied row: nothing changes | untested |
| C206 | `apply --from` books the match | unbuilt, #38 |
| C209 | written: one line with 2, the held form of `held_match` | untested |
| C209 | saved as written: the match kept | `test_review_candidates.py:2311` |
| C209 | after a copy of A: exit 5 | untested |
| C210 | written: offer `fx_confirmation`, `held_match` chosen | untested |
| C210 | written: all three lines `-` | defect: `review-file` marks `m` on the `chosen` match of an `unverified` row, where R4 writes no `m` under such a row. |
| C210 | `m` on M: reapproved | defect: `decide` refuses an `m` on an `unverified` row's `chosen` match as no longer held, although G2 accepts it on an `unverified` row. |
| C210 | `m` on N: exit 5 | untested |
| C210 | `m` on the new entry: exit 5 | untested |
| C211 | with a copy: three `-` lines, `held_match` null | untested |
| C211 | saved as written: nothing recorded | untested |
| C211 | with `m` on M: exit 5 | untested |
| C211 | copy without the id: `held_match` chosen | untested |
| C211 | then `m` on M: reapproved | defect: `decide` refuses an `m` on an `unverified` row's `chosen` match as no longer held, although G2 accepts it on an `unverified` row. |
| C212 | `m` on T: a reapproval that ends no judgement | unbuilt, #127 |
| C212 | C192's last file, as written and with its `u` cleared | unbuilt, #127 |
| C212 | the copy back: one line `-`, the comment naming `resolve --reject` | `test_review_no_reject.py:362` |
| C212 | the copy back: the number 2 | untested |
| C212 | the copy back: `held_match` null | defect: For an `unverified` row whose `chosen` match has a copy, `review-file` records the held form in `held_match`, where R3 has `null`, so `decide` refuses the file as written. |
| C212 | the copy back, saved as written: nothing recorded | defect: For an `unverified` row whose `chosen` match has a copy, `review-file` records the held form in `held_match`, where R3 has `null`, so `decide` refuses the file as written. |
| C212 | the judgement covers both entries, `u` on the line: exit 5 | unbuilt, #127 |
| C213 | judgement kept while its entries are gone | unbuilt, #127 |
| C214 | judgement over T, its copy and a fee | unbuilt, #127 |
| C221 | pending, P edited, `a`: exit 5 | `test_review_candidates.py:1373` |
| C221 | confirmed, P edited, saved again: exit 5 | `test_review_file_examples.py:421` |
| C221 | pending, Q edited, `m`: exit 5 | `test_review_candidates.py:1373` |
| C221 | chosen, Q edited, saved again: exit 5 | `test_review_file_examples.py:470` |
| C221 | chosen, Q deleted, saved again: exit 5 | `test_review_candidates.py:2367` |
| C222 | written after the edit: Q' and R `-`, `?`, `full`, null | untested |
| C222 | saved as written or without the row: withdrawn | `test_review_file_examples.py:487` |
| C222 | `m` on Q': exit 5 | `test_review_file_examples.py:496` |
| C222 | written after the deletion: R alone | untested |
| C223 | `m` recorded: a chosen match | `test_decide.py:948` |
| C223 | the later review: `m` pre-marked, `held_match` chosen | `test_review_file.py:721` |
| C223 | saved as written: approved again | untested |
| C223 | `m` moved: exit 5 | untested |
| C223 | `s`: skipped, the claim released | untested |
| C223 | after the `s`, saved as written: exit 5 | `test_decide.py:1290` |
| C224 | written: offer `fx_confirmation`, `m` pre-marked | untested |
| C224 | saved as written: approved again | untested |
| C224 | `m` on a line not offered: exit 5 | untested |
| C224 | `m` on the offered line, then as written: exit 5 | untested |
| C225 | written, pending or approved: P' `-`, `?`, the offer, null | `test_review_file_examples.py:519` |
| C225 | pending, saved as written: unchanged | `test_review_file_examples.py:519` |
| C225 | approved, saved as written: withdrawn, match kept | `test_review_file_examples.py:519` |
| C225 | `a`, pending or approved: exit 5 | `test_review_file_examples.py:519` |
| C225 | pending, `m`: exit 5 | `test_review_candidates.py:784` |
| C225 | approved, `m`: exit 5 | untested |
| C225 | an expense typed over: exit 5 | `test_review_candidates.py:1585` |
| C225 | an own account typed over: queued, match kept | `test_review_candidates.py:1603` |
| C225 | `s`, then `a`: skipped, then exit 3 | `test_review_candidates.py:1630` |
| C225 | after `propose`: a confirm of P' | untested |
| C225 | P moved: offer `fx_confirmation`, `fx_offered` | untested |
| C225 | P moved, saved as written: unchanged | untested |
| C225 | P moved, `m`: exit 5 | `test_review_candidates.py:1552` |
| C225 | P moved, `a`: exit 5 | untested |
| C225 | with a copy of P: two lines, `held_match` search | untested |
| C225 | with a copy, `a`: a confirm of the copy | untested |
| C225 | with a copy, `m` on the edited: chosen | untested |
| C225 | P deleted: no line | `test_review_candidates.py:1569` |
| C225 | P deleted, saved as written: unchanged | untested |
| C226 | written: A and A2 `-`, `held_match` null | untested |
| C226 | saved as written: withdrawn | untested |
| C226 | `m` on either line: exit 5 | untested |
| C226 | A2's date moved, saved as written: exit 5 | untested |
| C226 | with `m` cleared: withdrawn | untested |
| C227 | saved as written: withdrawn | `test_review_candidates.py:1533` |
| C227 | saved again as written: exit 3 | `test_review_candidates.py:1533` |
| C227 | saved again with `a` on d3f1a8 or `m` on Q': exit 3 | untested |
| C227 | with an unknown row ID above: exit 5 | untested |
| C227 | without the row, `a` on d3f1a8: created | `test_decide.py:740` |
| C227 | `apply --from`, with and without a change | unbuilt, #38 |
| C227 | the later review: `m` on Q' chosen | untested |
| C228 | `s`, then `m`: skipped and cleared, then exit 3 | `test_review_file_examples.py:508` |
| C228 | after `propose`: `m` on Q' chosen | untested |
| C228 | `a` in the later review: exit 5 | `test_review_file_examples.py:502` |
| C228 | with a copy of R, `a`: exit 5 | untested |
| C228 | typed over to an own account: queued, cleared | `test_review_candidates.py:1603` |
| C228 | then `m`: exit 3 | untested |
| C228 | pending: saved as written unchanged | untested |
| C228 | pending: `m` exit 5 | untested |
| C228 | pending: `s` clears the match | defect: `s` on a `pending` row whose `chosen` match is lost leaves the match on the row, where G4 has it cleared. |
| C228 | claim already gone: `s` clears the match | defect: `s` on a `pending` row whose `chosen` match is lost leaves the match on the row, where G4 has it cleared. |
| C228 | C6: `m` on S, then `a`: exit 5 | untested |
| C229 | trade line: offer `full`, `held_match` null | untested |
| C229 | `m` on P': exit 5 | untested |
| C229 | saved as written: unchanged | untested |
| C229 | `s`: skipped, then `m` exit 3 | untested |
| C229 | C7's file after the edit: exit 5 | unbuilt, #127 |
| C229 | after `propose`: exit 3, then `m` chosen | untested |
| C230 | written: split line, `?`, comment, `fx_confirmation` | `test_review_candidates.py:1677`, `test_review_candidates.py:1853` |
| C230 | `a` on the matched row: created | `test_review_candidates.py:2001` |
| C230 | `a` on the second row in that file: created | untested |
| C230 | the same without comments | untested |
| C230 | saved as written: unchanged | untested |
| C230 | `m` on G: chosen | `test_review_candidates.py:1980` |
| C230 | approved: the same lines and record | untested |
| C230 | approved: `a` creates | untested |
| C230 | approved, as written: the approval withdrawn | `test_review_refusals.py:594` |
| C230 | approved, as written: match and claim kept | untested |
| C230 | approved: `m` chosen | untested |
| C230 | applied: what is written | untested |
| C230 | applied, `a`: exit 5 | untested |
| C231 | written, once the account has a second currency | untested |
| C231 | then `a`: a create, the match released | untested |
| C231 | own account proposed, `a`: exit 5 | `test_review_candidates.py:1853` |
| C231 | own account proposed, an expense typed over: queued | `test_review_candidates.py:1853` |
| C231 | no account proposed: `(none)` and the comment | `test_review_candidates.py:1677`, `test_review_refusals.py:431` |
| C231 | no account proposed, `a`: exit 5 | `test_review_candidates.py:1853` |
| C231 | no account proposed, an expense typed: created | `test_review_candidates.py:1992`, `test_review_refusals.py:431` |
| C231 | no account proposed, Sparbuch typed: queued | untested |
| C231 | the offer `full` under an account or a split proposed | untested |
| C231 | split proposed, `a`: exit 5 | `test_review_candidates.py:1853` |
| C231 | split proposed, the part typed over: queued | `test_review_candidates.py:1853` |
| C231 | split proposed, `(split)` typed over: exit 5 | `test_decide.py:643` |
| C232 | written for the edited H' | untested |
| C232 | `a`, pending or approved: exit 5 | untested |
| C233 | copy without the id: one line, a create | `test_review_candidates.py:2071` |
| C233 | narration differs: two offered lines, a create | untested |
| C233 | unedited copy: `a` exit 5 | `test_review_candidates.py:2039` |
| C233 | other amounts, an `e` line: a create | `test_review_candidates.py:2039` |
| C233 | Sparbuch copy: `a` exit 5 (G5) | `test_review_refusals.py:700` |
| C233 | copy outside the window: a create | untested |
| C233 | identical copy with the id: one line, a create | untested |
| C233 | `m` on a line the copy shares: exit 5 | `test_review_candidates.py:1315` |
| C233 | `m` on G, the copy elsewhere: exit 5 | `test_review_candidates.py:898`, `test_review_candidates.py:1934` |
| C234 | the edit undone and confirmed: `a` creates | `test_review_refusals.py:796` |
| C234 | G deleted: exit 5 | untested |
| C235 | written: no line, `held_match` null | `test_review_candidates.py:1005` |
| C235 | `a`: exit 5 | `test_review_file_examples.py:1020` |
| C235 | with J: one line, `fx_confirmation`, `a` exit 5 | untested |
| C235 | from `approved`: the same | untested |
| C236 | a confirm, then the old `a`: exit 5 under G5 | untested |
| C236 | with the version gate: exit 3 | unbuilt, #46 |
| C237 | written: G's line named for `m`, not K's | `test_review_candidates.py:1949` |
| C237 | pending, `a`: a create | `test_review_candidates.py:1949` |
| C237 | approved, `a`: a create | untested |
| C238 | written: the line offered | `test_review_refusals.py:780` |
| C238 | written: offer, comment, `held_match` null | untested |
| C238 | `a` while still offered: a create | `test_review_refusals.py:780` |
| C238 | `a` once regular again: exit 5 | `test_review_candidates.py:2110` |
| C238 | after a confirm from a new review: exit 5 | `test_review_refusals.py:594` |
| C238 | the same where the directive names no currency | untested |
| C239 | written: offer `full`, the comment, `held_match` null | untested |
| C239 | `a`: a create over it, the match released | `test_review_file_examples.py:905` |
| C239 | `a` with `u`: exit 5 | untested |
| C239 | approved before the edits: the same | untested |
| C239 | trade line: written | untested |
| C239 | trade line, `u` left: exit 5 at `a` and `m` | untested |
| C239 | trade line, `u` cleared, `a`: a create over T | `test_review_file_examples.py:905` |
| C239 | trade line, `u` cleared, `m`: a chosen match on T | `test_review_file_examples.py:923` |
| C239 | trade line: a judgement in force writes the `u` and ends | unbuilt, #127 |
| C239 | `(none)`: written, but for the comment | untested |
| C239 | `(none)`: the comment does not ask for an account | defect: Above a trade line shown with `(none)`, `review-file` says that `a` needs an account, where R4 has it say that the row cannot be created as shown. |
| C239 | `(none)`, `a`: exit 5 | untested |
| C239 | `(none)`, an account typed over it: exit 5 | defect: On a trade line shown with `(none)`, `decide` takes an account typed over it, where a trade line's account is fixed. |
| C239 | `(none)`, `m` on T: chosen | untested |
| C240 | `x` under each offer: exit 5 | `test_review_no_reject.py:124`, `test_review_no_reject.py:154` |
| C241 | `x` on approved, skipped and applied: exit 5 | `test_review_no_reject.py:124` |
| C242 | `x` on a create: exit 5 | `test_review_no_reject.py:124` |
| C242 | `x` on a row with a chosen match: exit 5 | untested |
| C242 | `x` with an account typed over: exit 5 | untested |
| C243 | an edit on an unverified row: exit 5 | `test_review_no_reject.py:206`, `test_review_file_examples.py:655` |
| C244 | a rejected row is in no review | `test_review_no_reject.py:440` |
| C244 | nor after the next `propose` | `test_review_no_reject.py:440` |
| C245 | an earlier review's `?` withdraws the match | `test_decide.py:457` |
| C246 | a rejected row's next reviews | unbuilt, #38 |
| C247 | a rejected multi-currency or held row's next reviews | unbuilt, #38 |
| C248 | a booked create proposed again | unbuilt, #38 |
| C249 | a batch journal at `decide` | unbuilt, #38 |
| C250 | the version gate's place in the order of checks | unbuilt, #46 |
| C251 | `u` in reviews older than the lost own entry | unbuilt, #127 |
| C252 | an unverified create without an entry | unbuilt, #38 |
| C253 | a booked destination that the gate holds | unbuilt, #38 |
| C254 | a booked destination that became a source | unbuilt, #38 |
| C255 | a new gate result: that row left out, the rest recorded | `test_fx_gate.py:2341` |
| C256 | the first file: approved, skipped or split | `test_fx_gate.py:2370`, `test_fx_gate.py:2459` |
| C256 | the second: nothing recorded where approved | `test_fx_gate.py:2370` |
| C256 | where skipped: it stays skipped | `test_fx_gate.py:2492` |
| C256 | where split differs: withdrawn | `test_fx_gate.py:2459` |
| C300 | each framing fault: exit 5 | `test_decide.py:1462` |
| C300 | the number of the line at fault | untested |
| C301 | a line and a file at the exact limits | untested |
| C302 | a long name is cut and read back | `test_decide.py:1623` |
| C303 | a file over 4 MiB: exit 2 | `test_decide.py:1730` |
| C303 | a rule ID too long for its comment: exit 2 | untested |
| C304 | no line 1 or an unrecorded review: exit 3 | `test_decide.py:722` |
| C304 | a malformed line 1 or an empty file: exit 3 | untested |
| C305 | spaces after the ULID, or no line 2 | untested |
| C306 | line 1, line 2 and a NULL `version_tuple` | `test_review_file.py:1158`, `test_review_file.py:190` |
| C307 | lines in reverse order | `test_decide.py:393` |
| C308 | IDs lengthened to 7 characters | `test_review_file.py:201` |
| C308 | that file saved and decided | untested |
| C309 | malformed IDs: exit 5 | `test_decide.py:1462` |
| C309 | unknown IDs: exit 5 | `test_decide.py:643` |
| C309 | a longer ending: unknown | untested |
| C310 | a line twice or without its parent: exit 5 | `test_decide.py:643` |
| C311 | a row not in the review, or proposed again: exit 3 | `test_decide.py:722` |
| C312 | an omitted re-proposed row | `test_decide.py:740` |
| C313 | E7 character by character, in any order | `test_review_file.py:190` |
| C313 | an empty name ends the line with `(none)` | untested |
| C314 | the order of candidate lines | untested |
| C315 | every run of spaces pulled together to one | untested |
| C315 | four spaces between number and currency | untested |
| C315 | spaces at the start and the end of a line | untested |
| C315 | a blank line, a line of spaces and a `# note` added | untested |
| C315 | without any description | untested |
| C316 | a no-break space: exit 5 | `test_decide.py:1462` |
| C316 | a space before `#`: exit 5 | untested |
| C317 | malformed money or a trailing word: exit 5 | untested |
| C318 | a split the user writes | `test_decide.py:1498` |
| C318 | a part as `30,0` or in USD: exit 5 | `test_decide.py:1559` |
| C318 | a part as `030,00`, `+30,00` or `30.00`: exit 5 | untested |
| C319 | a memo with an injected row stays one row | `test_decide.py:1605` |
| C320 | a homoglyph account at `a`: exit 5 | `test_decide.py:1462` |
| C320 | at `?`: exit 5 | untested |
| C320 | at `s`: exit 5 | untested |
| C321 | U+202E in the column and in `knn:` | untested |
| C322 | a destination with U+202E is never `a` | `test_review_file_examples.py:943` |
| C322 | nor one named `(none)` or `(split)` | `test_review_file.py:265` |
| C323 | a staged account left as shown | `test_decide.py:908` |
| C324 | saved as proposed: the staged accounts | `test_decide.py:908` |
| C324 | the amounts changed: still the staged accounts | `test_review_refusals.py:163`, `test_review_refusals.py:184` |
| C325 | `(none)` at `?`: undecided | untested |
| C325 | `(none)` at `a`: exit 5 | `test_decide.py:643` |
| C325 | `(none)` on a part: exit 5 | `test_review_refusals.py:414` |
| C325 | an account over `(split)`: exit 5 | `test_decide.py:643` |
| C326 | the comments above a rule's row | untested |
| C326 | with a no-create offer | untested |
| C326 | with an offered match | untested |
| C327 | both notes on one annotation line | untested |
| C328 | `knn:` keeps the order given | untested |
| C328 | one account with score 1 | untested |
| C329 | the document hint | unbuilt, #41 |
| C330 | comment lines are not read | untested |
| C331 | a file that breaks a rule of form: line and fixed reason | `test_decide.py:1462`, `test_decide.py:643`, `test_decide.py:1559` |
| C331 | a file of no current review: nothing quoted | `test_decide.py:722` |
| C331 | C360, C361 and C372: the whole text is fixed | `test_review_refusals.py:336`, `test_review_refusals.py:353`, `test_review_refusals.py:373` |
| C331 | C364 to C370 and C376 under G5: the whole text is fixed | `test_review_refusals.py:581`, `test_review_refusals.py:594`, `test_review_refusals.py:612`, `test_review_refusals.py:623`, `test_review_refusals.py:636`, `test_review_refusals.py:648`, `test_review_refusals.py:676`, `test_review_refusals.py:719` |
| C331 | C353: line and fixed reason | unbuilt, no issue |
| C331 | the refusals of the other cases that have no test here | untested |
| C332 | which of two faults is reported | untested |
| C333 | no row to list: exit 1 | `test_review_file.py:1259` |
| C333 | a row that cannot be shown: exit 2 | `test_review_file.py:1342`, `test_review_file.py:1354` |
| C334 | a row line longer than 4096 bytes | untested |
| C335 | typed over the account of a row, at `a`: exit 5 | `test_decide.py:643` |
| C335 | typed over a row or a proposed part, at `?` or `s`: exit 5 | untested |
| C335 | typed over a proposed part, at `a`: exit 5 | untested |
| C335 | a written part to the source account, at `a`: exit 5 | `test_decide.py:1559` |
| C335 | a written part to the source account, at `?` or `s`: exit 5 | untested |
| C335 | a written part to an Equity account, at `a`: exit 5 | `test_decide.py:1559` |
| C335 | a written part to an Equity account, at `?` or `s`: exit 5 | untested |
| C335 | a proposed source account: undecided, `a` exit 5 | untested |
| C336 | a `.0` line added to a plain row: exit 5 | `test_decide.py:643` |
| C336 | the user's split, the account left on the row line: exit 5 | untested |
| C336 | `(split)` without a posting line: exit 5 | untested |
| C336 | the user's split without `.0`: exit 5 | untested |
| C336 | the user's split without `.2`: exit 5 | untested |
| C336 | `.2` as `.3`: exit 5 | `test_decide.py:1559` |
| C337 | standard output fails part-way | untested |
| C338 | an ID that also ends an unlisted row's | untested |
| C339 | one proposed part: accepted, as written or typed over | untested |
| C339 | changed amounts need two parts | untested |
| C340 | left as written at `?` and `s`: accepted | `test_review_refusals.py:308` |
| C340 | amounts changed, or at `a`: exit 5 | `test_review_refusals.py:290`, `test_review_refusals.py:308` |
| C341 | a plain row whose account is gone, as written: exit 5 | untested |
| C341 | the same row at `?`: accepted | untested |
| C341 | the same row at `s`: accepted | untested |
| C341 | applied, the account gone: the create seen again is a no-op | untested |
| C342 | a written split under `fx_confirmation`: exit 5 | `test_fx_gate.py:2263` |
| C342 | under `no_create_multi`: exit 5 | untested |
| C342 | on a trade line: exit 5 | untested |
| C342 | with `m`: exit 5 | untested |
| C342 | with `a` beside a candidate: accepted | `test_fx_gate.py:2281` |
| C342 | on a queued FX leg: approved | `test_fx_gate.py:2194` |
| C342 | a search falls away: kept, not approved | `test_fx_gate.py:2244` |
| C342 | a part into two currencies: exit 5 | `test_fx_gate.py:2210` |
| C342 | a part of unknown currency: not approved | `test_fx_gate.py:2227` |
| C344 | saved as written: undecided | untested |
| C344 | another account typed over at `a` or `?`: exit 5 | `test_decide.py:643` |
| C344 | another account at `s`: exit 5 | untested |
| C344 | `(none)` typed over: exit 5 | untested |
| C345 | a line that ends before its account: exit 5 | untested |
| C346 | a source account that cannot book: rows queued | `test_decide.py:1575` |
| C347 | a long split part is written whole and read | `test_decide.py:1649` |
| C347 | a candidate's long posting line | `test_decide.py:1684` |
| C347 | a long line without a description | `test_decide.py:1709` |
| C348 | `.0` with another amount: exit 5 | `test_decide.py:643` |
| C348 | `.0` with another account: exit 5 | `test_decide.py:643` |
| C348 | `.0` with another currency: exit 5 | untested |
| C349 | a part of zero: exit 5 | `test_decide.py:1559` |
| C350 | parts one cent off: exit 5 | `test_decide.py:1559` |
| C351 | a part closed or not of the currency: exit 5 | `test_review_file_examples.py:967` |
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
| C358 | parts left as written keep their accounts | `test_review_refusals.py:201`, `test_review_refusals.py:267` |
| C359 | parts shown alike are read as text | `test_review_refusals.py:228` |
| C359 | alike and one account: accepted | `test_review_refusals.py:243` |
| C360 | written: the column holds `(none)` | `test_review_refusals.py:336` |
| C360 | saved unchanged: undecided | `test_review_refusals.py:336` |
| C360 | `a`: exit 5, no such account | `test_review_refusals.py:336` |
| C360 | an account typed over: an approved create | `test_review_refusals.py:336` |
| C361 | written: the part's column holds `(none)` | `test_review_refusals.py:353` |
| C361 | saved unchanged: undecided | `test_review_refusals.py:353` |
| C361 | `a`: exit 5, no such account | `test_review_refusals.py:353` |
| C361 | an account typed over: an approved create | `test_review_refusals.py:353` |
| C362 | 9999 parts: written and accepted | `test_review_refusals.py:497` |
| C362 | 10000 parts: exit 2 | `test_review_refusals.py:507` |
| C363 | 10000 postings: written and accepted | `test_review_refusals.py:522` |
| C363 | 10001 postings: exit 2 | `test_review_refusals.py:532` |
| C364 | `a` with an expense typed over: exit 5 | `test_review_refusals.py:581` |
| C364 | with an own account: kept, nothing created | `test_review_refusals.py:826` |
| C365 | `a` after a confirm: exit 5 | `test_review_refusals.py:594` |
| C366 | `a` after `s`: exit 5 | `test_review_refusals.py:612` |
| C367 | a create is not recorded again: exit 5 | `test_review_refusals.py:623` |
| C368 | `a` after the match was given up: exit 5 | `test_review_refusals.py:636` |
| C369 | `a` that would only queue: exit 5 | `test_review_refusals.py:648` |
| C370 | `a` beside an entry not matched: exit 5 | `test_review_refusals.py:676` |
| C370 | with H deleted: a create | `test_review_refusals.py:690` |
| C371 | the comment where the column shows `(none)` | `test_review_refusals.py:431` |
| C371 | the comment on a split | `test_review_refusals.py:447` |
| C371 | the comment where the entry has a copy | `test_review_refusals.py:464` |
| C372 | saved unchanged: undecided | `test_review_refusals.py:373` |
| C372 | `a`: exit 5, no such account | `test_review_refusals.py:373` |
| C372 | an account typed over: an approved create | `test_review_refusals.py:373` |
| C373 | a part under another number: exit 5 | `test_review_refusals.py:255` |
| C374 | a split written on a row named `(split)` | `test_review_refusals.py:397` |
| C375 | nothing created: recorded | `test_review_refusals.py:882` |
| C375 | a new gate result: left out, then kept | `test_review_refusals.py:901` |
| C375 | an applied or unverified row | `test_review_refusals.py:920` |
| C375 | a search that cannot be answered: exit 2 | `test_review_refusals.py:933` |
| C375 | `m` on H: chosen | `test_review_refusals.py:837` |
| C375 | `a` that confirms another entry | `test_review_refusals.py:846` |
| C376 | each entry of a line counts for G5 | `test_review_refusals.py:719` |
| C376 | G5 where G3 refuses too | `test_review_refusals.py:738` |
| C376 | G4 where G5 refuses too | `test_review_refusals.py:765` |
