# Build notes: issue 343, iteration 5

Withheld from the reviewer. Base `381c998`. Nothing under `src/` or `docs/` is changed. The patch
is iteration 4's with the two findings of the sign-off fixed: a list of the cases, its
comparison, new tests, and stricter asserts or fuller rows in six existing test files.
`v1` is `docs/design/specs/review-file/v1.md`, `0005` is
`docs/design/proposals/draft/0005-beancount-ledger.md`, `05` is
`docs/design/architecture/05-building-block-view.md`. Line numbers in `tests/` are those after
this patch.

## For the human (§6)

1. **NEEDS-HUMAN: file seven contradictions between the code and v1**, drafts A to F and I. They
   cover 42 parts, listed `defect`. The one that could book wrongly is E: `decide` takes an
   account typed over a trade line's `(none)`. The seven are iteration 4's. The number of a filed
   issue goes into the defect's constant in `tests/review_file_cases.py`, in one place.
2. **NEEDS-HUMAN: the previous split has no issue** (C352 to C357, and C353 inside C331).
   Draft G.
3. **NEEDS-HUMAN: file one issue for the 335 `untested` parts**, left over by the limit of 60.
   Draft H. With the 42 `defect` parts they keep #344 waiting: 377 parts.
4. **NEEDS-HUMAN: a difference from v1 that the list does not hold.** v1's E2 and E5 have a line
   of a multi-currency account that a rule decides and the FX-leg gate holds back. There it is a
   no-create row with the offer `no_create_multi`. `propose` queues every line of such an account
   instead (`05:1763`), so `review-file` shows it with the offer `full` and an `FX gate:` comment.
   `a` as written exits 5, as C110 asks. But with an expense account typed over it, `a` is accepted and
   the edit kept, and after the next `propose` an `a` approves a create, where C52 asks for exit 5.
   I found this while correcting C54. I left it out of the list, because v1's question 41 has it
   on record that the command lists no `out_of_scope` row. If you see a contradiction in it, file
   draft J and give C18, C49, C52, C209 and C226 one `defect` part each.
5. **How I counted to 60:** a part counts if it names a test, or a parameter of a test, that this
   change adds. That is exactly 60, so no other `untested` part could get a test of its own.
   *Not counted:* 51 older tests that this change makes stricter where they stand. 183 parts in
   90 cases name one of them. Whoever counts these too is over the limit.
6. C4-verify cannot go red and then green, since no production code changes. Its exit 77 is
   expected. The broken variants under *Refute your own test* stand in for it.

## What changed since iteration 4, by finding

### T5, the three claims you named

| Case | Now |
|---|---|
| C54 | The row is rule-excluded: a rule decides it, and the FX-leg gate holds that rule's posting. The test asserts the two comments that say so. `m` gives `approved` and a `chosen` match, and `approved_account` stays empty. `test_review_no_reject.py:381` |
| C87 | The kinds are asserted, `["m", "m"]`. `test_review_candidates.py:786` |
| C115, C107 | The test asserts `fx_offered` as `[False]` beside the offer `full`, and that the row is queued as "possible FX leg". So C107's flag is covered too, no longer `untested`. `test_review_candidates.py:2161` |

### T5, the other covered parts

I read every covered part against v1 and its cited test three times: the reviewer's sample, then
case by case, then test by test. These did not hold. In each the test was corrected, unless the
table says something else.

**Another kind of row, or a row in another state**

| Case | The cited test had | It has now |
|---|---|---|
| C34, C204 | a row set to `out_of_scope` and nothing else | a rule-excluded row. The same test now also reads the order of the comments, the number 2, the held form of the match, and that no approval is left |
| C50, C57, C59, C78, C110 | the same | a rule-excluded row; the first test asks an FX-held one too, each with a candidate and settlement evidence. `test_review_no_reject.py:208`, `test_review_no_reject.py:157` |
| C18, C49, C77, C209 | the two kinds mixed up: the FX-held row named a rule, and the rule-excluded ones showed no gate result | one of each kind as v1 defines it, and one held back until its build step. `test_review_file.py:690` |
| C51, C226 | `out_of_scope` handed to the renderer | a rule's row, with the gate's own result. The comments are asserted. `test_review_file_examples.py:1115`, `test_review_file_examples.py:729` |
| C94 | an ordinary row | an FX-held row. `test_review_no_reject.py:208` |
| C6 | the confirm recorded on a row that is no trade match | the trade match's own confirm. `test_decide.py:1276` |
| C13, C14 | rows without a candidate | the cases' rows, in tests that iteration 4 had added. `test_review_file_examples.py:806`, `test_review_file_examples.py:338` |
| C17 | a line of a multi-currency account | a trade line as well. `test_decide.py:1221` |
| C21, C91 | a plain transfer, where the case's row gets `full` from settlement evidence | the same. **Split**: the plain transfer is covered, the other half is `untested` |
| C24, C27, C32 | lines of a single-currency account | lines of a multi-currency account with the offer `full`, `MC24QR` and `MC32QQ`. `test_review_file.py:584` |
| C240 | under `full`, a row with a possible FX leg | a line of a multi-currency account |
| C73 | an entry in GBP and in a commodity, under a single-currency row | R1's own example, GBP and USD, on a multi-currency settlement account. `test_review_file.py:1060` |
| C33, C187 | the marks on lines of a single-currency account only | both kinds of account. `test_review_file.py:811` |
| C26 | a no-create row | a line of a multi-currency account, also with no approval left. `test_review_candidates.py:2342` |
| C46, C48 | rows of E4 without the entries beside them. In C48 the row left out was a match | E4's rows; the row left out is the create |
| C63 | IDs on lines of a single-currency account | also under a multi-currency row and on an evidence line |
| C136 | the offer `no_create` | `no_create_multi`. `test_review_no_reject.py:440` |
| C142 | a closed account on an ordinary row | also on a line of a multi-currency account with candidates |
| C179, C180 | a `search` match on a multi-currency line, a state that never arises | E4's trade line. `test_review_file_examples.py:1031` and the three beside it |
| C212 | the comment under a row that is no trade line | under a trade line. `test_review_no_reject.py:469` |
| C245 | one review, on a single-currency account | another review from before the match, on a multi-currency account. `test_review_candidates.py:1504` |
| C307 | the column line kept its place when the lines were reversed | every line after the first is reversed |
| C323, C324 | U+200B on both rows | U+202E on the row, U+200B on the part, as in the cases |
| C335 | the wrong part of the written split was the first | it is the second, and is refused at its own line |

**An outcome in the label that the test did not assert**

| Case | What was missing |
|---|---|
| C44, C46 | that nothing is recorded was read from the row alone; the review record is read too. `test_decide.py:1082` |
| C76 | that no number of the whole record is a float; only one posting was read. `test_review_file.py:1060` |
| C74 | the two screens in the trade line's record. `test_review_file.py:584` |
| C93 | that nothing of the record changes but the approval. `test_review_candidates.py:1047` |
| C122, C235 | which reason refuses the `a`, and the rest of the record. `test_review_candidates.py:1551`, `test_review_candidates.py:1008` |
| C230 | three of the four posting lines, and the comment's first half. `test_review_candidates.py:1698`, `test_review_candidates.py:2030` |
| C302 | 9000 characters each; two of the three names were shorter. `test_decide.py:1764` |
| C324 | the accounts and amounts of all parts, not of the first alone. `test_decide.py:974` |
| C364, C367 | which entry is confirmed; that the earlier create stays. `test_review_refusals.py:587`, `test_review_refusals.py:630` |
| C371, C372 | the account that the create goes to, and that it is no confirm. `test_review_refusals.py:451`, `test_review_refusals.py:374` |

**Labels.** C99 said "FX-held"; its row is rule-excluded, as v1 has it. C17, C59, C78, C94 and C110
name the kind of row now, C21 and C91 the state, and C233 says which comment is missing.

**`OPEN_PARTS` is 377, not 382.** Seven `untested` parts are covered by a stricter test now: C24 and
C32 (the offer), C26, C204 and C245 (no approval left), C107 (the flag), C226 (the comment). C21
and C91 add one each. There are 834 parts, not 831: those two, and C204's offer, which stood in one
part with a mark that is still `untested`.

**The limit of 60.** C93, C122 and C235 rest on older tests now, and their three new tests are
gone. Their places went to C13, C14 and C226.

### C5, a contradiction relabelled unseen

`CONTRADICTED` (`tests/test_review_file_cases.py:231`) names each part that is a `defect`, under the
defect itself. The comparison (`failures`, `:384`) holds the list and this record together both
ways: a recorded defect that the list calls anything else fails, and so does a defect that is not
recorded. The sentence and the issue are part of what is compared.

With C191's part changed to `Untested()` the audit now says: "C191, the review after it: `-` on F's
line: on record as Defect(…), but not so in the list". With iteration 4's comparison the same
change passed all 26 tests.

Permanent tests, on small invented input:

| Attack | Test |
|---|---|
| a defect becomes `untested`, the number of open parts unchanged | `test_review_file_cases.py:611` |
| a defect and an `untested` part change places | `test_review_file_cases.py:620` |
| another sentence, another issue | `test_review_file_cases.py:635` |
| the part is called tested, or has another label | `test_review_file_cases.py:643` |

One more runs the first attack on the real list, on all 42 parts at once:
`test_review_file_cases.py:453`.

## Counts on this base

| | |
|---|---|
| Cases in *Conformance* | 260 (the brief counts 232, on `b78e296`) |
| Case IDs that some test named before this change | 24, four of them the own labels C1 to C4 of `tests/test_review_no_reject.py` |
| Parts in the list | 834: 343 with tests, 335 `untested`, 114 `unbuilt`, 42 `defect` |
| `unbuilt` by issue | #127 52, #38 33, no issue 22, #46 5, #41 2 |
| Parts that rest on a test or parameter added here | 60: 57 on the 52 tests of `tests/test_review_file_examples.py`, two of C309 and one of C348 on new parameters |
| Tests that the list names | 183, 52 of them new |

Both `tests/test_review_candidates.py` and `tests/test_review_no_reject.py` exist on this base.

## Design

- **The list is Python** (`tests/review_file_cases.py`), so ruff refuses a case listed twice.
- **The names come from pytest's own collection**, in a subprocess, not from a search of the
  text: a nested or deselected function is no test.
- **`CONTRADICTED` repeats the 42 labels of the `defect` parts (84 lines).** I weighed two
  cheaper ways:
  - *One number for the defects beside one for the `untested` parts* (3 lines: the constant, the
    parameter, the comparison). It catches C191. It does not catch a defect that changes places
    with an `untested` part, nor another sentence.
  - *A number of parts for each defect* (8 numbers, about 12 lines). A defect can still change
    places with an `untested` part.
- **`WAITING` does the same for the 114 `unbuilt` parts (178 lines)**, as in iteration 4. The
  cheaper ways weighed there were a quote from v1 in each reason, a word that the label must
  hold, and a count for each case and issue. Each lets an `unbuilt` stand on a part that is built.
- **`OPEN_PARTS` is exact, not a maximum.** With a maximum, tests written later would leave room
  for as many to vanish. The cost is one number per change of the list.

## Limits

- The comparison never judges whether a named test *covers* its part. Exchanging the names of two
  existing tests passes. So does exchanging a tested part with an `untested` one, since that keeps
  the number. Only reading finds that.
- The list and the record name a defect by the same constant, so filling in its issue is one
  change. Its sentence can be reworded there too, and a reviewer sees that in the diff. Making the
  constant itself `Untested()` fails.
- **No command shows a no-create row yet** (v1's question 41, `v1.md:3421`; `05:1901`). The tests
  of `no_create` and `no_create_multi` hand the row to the renderer, or set its disposition by
  hand; `decide` is the real command. What the gate says of the row comes from the real gate, but
  for the renderer's own rows in `tests/test_review_file.py`, where it is written out.
- `applied`, `unverified` and `rejected` rows, and reviews of `approved` ones, are set by hand in
  the store: no command reaches them. The file is still the renderer's, and `decide` is the real
  command.
- C187's earlier approval is written into the review record by hand, since the `m` that would
  record it is refused (draft B).
- The rows of C67, C68, C179, C180 and C239 are handed to the renderer. The ledger holds the
  matched entry, and `decide` searches it.
- An exit 5 always means that nothing was recorded; `World.refused` and `Books.refused` compare
  staging and the ledger's bytes. The labels do not repeat it.
- C228 asks for the same outcomes "where the claim was gone" before the review. Staging derives
  the claim from the row, so that state cannot be told from the one before it. One of its two
  parts is `defect` (draft D), the other `untested`.
- C246 and C247, a row back after `resolve --reject`: under #38, as the brief says. A status set
  by hand does not reach the outcome: `propose` leaves such a row `rejected`.
- Beancount groups the postings of a loaded entry by currency. "In the entry's order"
  (`v1.md:320`) is therefore the *loaded* entry's order. I read that as no contradiction.

## Doubtful cases, and how I judged them

No case of v1 was corrected: `0005` settles no contradiction against its case.

- **C18, C49, C52, C209, C226**, the rows of a multi-currency account: see §6, item 4. Listed by
  what the renderer and `decide` do with a no-create row, which is what v1 says.
- **C21, C91.** The outcome is the same whatever gives the row its offer, and the cited tests show
  it for a transfer. The cases name a row with settlement evidence. So the second half is on
  record as `untested`. A throw-away probe found the code right there too.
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

- **The code broken.** 48 variants, one edit each, in `review_file.py` (19), `decide.py` (17) and
  `review_parser.py` (12). Each breaks an outcome that a test changed in this round has to assert,
  50 cases in all, and each was run against those tests. **All 48 turned one of them red. Against
  iteration 4's tests 26 of the 48 went unnoticed**, among them the one for C107 and C115 and one
  of those for C54. C87's was noticed before as well, by another assert.
  C302 and C367 have no variant of their own. By reading, the old test was as strict there, and
  the change only brings it to the case's own words.
- **The parts that did not change** rest on iteration 4's run: 454 variants, with at least one for
  each of its 335 covered parts. I did not repeat it.
- **The comparison broken**, each time run on its own module (33 tests):

  | Change | Result |
  |---|---|
  | C191's part relabelled `Untested()`, with iteration 4's comparison | 26 passed: unseen |
  | the same with this one | 2 failed |
  | the constant `PRE_MARK` made `Untested()`, so 13 parts at once | 2 failed |
  | without the check that a recorded reason is still in the list | 10 failed |
  | without the check that a reason in the list is recorded | 12 failed |
- **The five failures of the brief** each have a permanent test on small invented input:
  `test_review_file_cases.py:532`,
  `test_review_file_cases.py:536`,
  `test_review_file_cases.py:542`, `test_review_file_cases.py:546` and
  `test_review_file_cases.py:575`.

**(b) Production path? Yes.** The tests run `cli.main(["decide", …])` with and without
`--check`, `cli.main(["review-file", …])`, `cli.main(["propose", …])` and, for a row the
command does not list, the same `write_review_file` that the command calls. A few call the parser
on the renderer's file. No test that this change adds or alters replaces production code. `pytest`
itself collects the test names.

**(c) Fixture includes the fault? Yes.** For this round that means the case's own kind of row: the
gate itself is asked for the result that makes a row rule-excluded or FX-held (`_held_back`,
`tests/test_decide.py:378`), and the comments that the renderer writes for it are asserted. Each
refusal is asked of the state that has to be refused: the entry edited, deleted or copied in the
ledger file, the claim of another row in staging, the changed `open` directive. The reason of the
refusal is compared as well, so a file refused for something else does not pass. The one exception
I found is C175's `a`, an older test that reads the exit code alone
(`test_decide.py:1103`). Where a status is set by hand,
*Limits* says so.

## What I ran

Everything went through the project's runner (`engine/nox.sh`), on the code as it is at the base
and on Python 3.14 unless the table says otherwise.

| Run | Result |
|---|---|
| The whole gate, `nox -s gate` | successful: formatter, linter, types, 4886 tests (15 deselected), licences, typos, docs |
| The eight changed test modules on Python 3.11, 3.12 and 3.13 | 921 passed on each |
| 48 broken variants of the code, against this patch's tests | 48 noticed |
| The same 48 against iteration 4's tests | 22 noticed, 26 not |
| Attacks on the comparison | see *Refute your own test* |
| Probes of the two parts split off, C21's and C91's | the code does what the cases say |
| Probes for §6, item 4, through `propose`, `review-file` and `decide` | `a` as written exits 5; `s` skips; an expense typed over with `a` exits 0 and the edit is kept; after the next `propose`, `a` approves a create there |

The gate ran on the final files. The other runs were before my last edit, which changed two
docstrings and nothing else.

**Iteration 4's, not repeated:** its 454 variants; its probes, throw-away tests that found no
contradiction in the `untested` parts and showed that each `defect` fails as the list says. The
code is the same.

## Draft issues (not filed)

**A. `review-file` marks `m` under an `unverified` row.** R4 writes no `m` there. The renderer
marks the `chosen` match of any row that has one (`review_file.py:922`). Together with B the
unedited file exits 5. Cases C44, C180, C187, C188, C190, C191, C199, C210. When it is fixed,
C191's judged line beside the match must stay `-`: today the `m` is what keeps the `u` away
(`:936`). `tests/test_review_file.py:803` and `:804` assert the wrong `m` and change with it.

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

**H. Write the tests that the limit of #343 left over.** 335 parts in 144 cases are
`Untested()` in `tests/review_file_cases.py`. Replace each with a test and lower `OPEN_PARTS`.
First those that approve, release or withdraw: C9, C21, C22, C34, C53, C59, C90, C106, C112, C114,
C124, C129, C136, C143, C151, C199, C206, C209 to C213, C223 to C239, C342, C358, C359 and C375.
#344 waits for this and for A to F and I. Two checks of R1 have neither a case nor a test, so add
both here: another account typed on a candidate's posting line, and such a line deleted
(`review_parser.py:714`, `:706`).

**I. `review-file` shows a stale FX-leg gate result.** `_from_staging` (`review_file.py:1150`)
takes the result `propose` stored. `_confirming` (`:1344`) and `decide`
(`review_parser.py:944`) compute it anew. After the configuration or an `open` directive
changed, and before the next `propose`, the review has the offer `fx_confirmation` instead of
`full` and no `FX gate:` line, and an `a` is left out with exit 0 instead of refused. Nothing is
booked wrongly. Case C231, for an own account proposed and for a split with one.

**J. `propose` makes no line of a multi-currency account a no-create row.** Only if you decide item 4
of §6 that way. 0005 (§7, `0005:1343`) and v1 (R6, E2, E5) give such a line the disposition
`out_of_scope` where a deciding rule's posting is held back, and bar the create. `_hold`
(`disposition.py:1522`) queues every line of such an account first. So `review-file` writes the
offer `full` and an `FX gate:` comment, not `no_create_multi` and the no-create comment. `a` on the
account as proposed is refused. An expense account typed over it is kept, and `a` approves it after
the next `propose`. Cases C18, C49, C52, C209, C226. `tests/test_fx_gate.py:3096` asserts today's
behaviour, so it changes with the code; the other way out is to change v1.

## Every part, and what covers it

"(new)" marks a test that this change adds, "(new parameter)" one that it adds a parameter to for
that part. These are the 60.

| Case | Part | Covered by |
|---|---|---|
| C1 | the EUR and the GBP row: `approved`, each a `chosen` match on it | `test_review_candidates.py:884` |
| C2 | two `m` on one entry in one account and currency: exit 5 | `test_decide.py:758`, `test_review_candidates.py:1504` |
| C3 | `m` on a row line: exit 5 | `test_decide.py:703` |
| C3 | the same beside candidate lines left `-` | `untested` |
| C4 | an unknown line added, every known one kept: exit 5 | `untested` |
| C5 | the date edited: exit 5 | `test_review_candidates.py:1357` |
| C5 | the amount edited: exit 5 | `test_review_candidates.py:1357` |
| C5 | the account edited: exit 5 | `test_review_candidates.py:1357` |
| C5 | the currency edited: exit 5 | `untested` |
| C6 | `a` on an automatic trade match: read as a confirm of it | `test_decide.py:1276` |
| C6 | it is recorded with `match_source` `search` | `test_decide.py:1276` |
| C7 | `u` on the proposed line: read as a create | `test_decide.py:1276` |
| C7 | the create recorded, `matched_entry` cleared | `unbuilt`, #127 |
| C8 | `s` with `u` on the proposed match's line: exit 5 | `untested` |
| C9 | `-` on the proposed match's line, though a judgement covers it | `test_review_file.py:690` |
| C9 | `a` on that row: a `search` match, no create | `untested` |
| C10 | one line of kind `m` for an entry both searches find | `untested` |
| C10 | `lines` holds it once, `shown` in both screens | `untested` |
| C11 | the amount column holds the movement in the row's currency | `untested` |
| C13 | F1 again: exit 3 | `untested` |
| C13 | F6 written: offer `full`, `held_match` null, R's line | `untested` |
| C13 | F6 with `?` or `s`, or without the row: unchanged | `test_review_file_examples.py:806` (new) |
| C13 | F6 with `a`: the create approved again, still `unverified` | `test_review_file_examples.py:806` (new) |
| C13 | F6 with `m` on R: exit 5 | `test_review_file_examples.py:822` (new) |
| C14 | the file of the create again: nothing changes | `test_review_file_examples.py:338` (new) |
| C14 | the file of the two matches, also after the edits: nothing changes | `test_review_file_examples.py:338` (new) |
| C14 | an account typed over, `s`, `m` on R: exit 5 | `test_review_file_examples.py:350` (new) |
| C16 | two identical entries: one line, with the number 2 | `test_review_candidates.py:1327` |
| C17 | `m` on that line of a trade line: exit 5 | `test_decide.py:1221` |
| C18 | the offer `no_create_multi` | `test_review_file.py:584`, `test_review_no_reject.py:208` |
| C18 | the no-create comment directly above the row | `test_review_file.py:690`, `test_review_no_reject.py:208` |
| C18 | one candidate line with the number 2 | `test_review_file.py:690`, `test_review_candidates.py:1327` |
| C18 | its `entries`: two identities of one fingerprint, `count` 1 each | `untested` |
| C19 | `m` on a line of two identities: exit 5 | `test_review_candidates.py:1327` |
| C19 | the same where the offer is `no_create_multi` | `untested` |
| C20 | `m` on that line, where the offer `full` allows `m`: exit 5 | `untested` |
| C21 | `a` beside an entry found only in the destination: an approved create | `test_review_candidates.py:1067` |
| C21 | that entry is in `shown.exact` under the destination | `test_review_candidates.py:1067` |
| C21 | the same where settlement evidence gives the row the offer `full` | `untested` |
| C22 | `a` on a trade line without a candidate: `approved` | `test_decide.py:713` |
| C22 | the approval: a create over an empty `shown.exact` | `untested` |
| C23 | the same row at `?`: `approved` is null | `untested` |
| C24 | the row `?`, `m` on the matched line, `-` on the other | `test_review_file.py:690` |
| C24 | `held_match` names that line with `chosen` | `test_review_file.py:811`, `test_review_file.py:584` |
| C24 | the offer of that row is `full` | `test_review_file.py:584` |
| C24 | the `pending` row: both lines `-`, `held_match` null | `untested` |
| C25 | the row keeps its match, approved in F7's record | `test_review_candidates.py:2342` |
| C25 | the approval in F1's record is null then | `untested` |
| C26 | the `m` cleared: `pending`, the match cleared | `test_review_candidates.py:2342` |
| C26 | no approval is left | `test_review_candidates.py:2342` |
| C27 | the EUR row: `?`, `m` on the line, `held_match` `chosen` | `test_review_file.py:690`, `test_review_file.py:584` |
| C27 | the GBP row: the same | `untested` |
| C28 | a row keeps its match, approved in the new record | `test_review_candidates.py:2342` |
| C28 | the two rows of the conversion in one file | `untested` |
| C32 | written: one line with the number 2, `-`, the row `?` | `test_review_file.py:690` |
| C32 | the comment names the removal of the copy | `test_review_file.py:690` |
| C32 | `held_match` holds the entry with `count` 2 and no line | `test_review_file.py:584` |
| C32 | the offer is `full` | `test_review_file.py:584` |
| C32 | as written: the match kept, approved in F10's record | `test_review_candidates.py:2342` |
| C32 | without the row: the same | `test_review_candidates.py:2371` |
| C32 | with `u` on the line: exit 5 | `untested` |
| C32 | `apply` queues the row while the copy exists | `unbuilt`, #38 |
| C33 | a `search` match: its line `-`, `held_match` names it | `test_review_file.py:811` |
| C33 | an `applied` row: its line `-`, `held_match` null | `test_review_file.py:811` |
| C34 | the first review with `m`: `approved`, a `chosen` match | `test_review_no_reject.py:381` |
| C34 | G pre-marks that `m` | `test_review_no_reject.py:381` |
| C34 | G has the offer `no_create` again, and `-` on the other two lines | `untested` |
| C34 | G without the `m`, `u` on N: withdrawn, N judged | `unbuilt`, #127 |
| C34 | G as written then: exit 5 | `test_review_no_reject.py:381` |
| C34 | the first review's `m` again: a `chosen` match again | `untested` |
| C34 | N is still judged after it | `unbuilt`, #127 |
| C34 | H written: that `m` again, `-` on N's line although it is judged | `untested` |
| C34 | H as written: the approval unchanged | `untested` |
| C34 | H as written: the judgement unchanged | `unbuilt`, #127 |
| C34 | H with its `m` cleared: the match withdrawn | `test_review_no_reject.py:381` |
| C34 | H with its `m` cleared: the judgement kept | `unbuilt`, #127 |
| C34 | J written: no `m`, and `u` on N's line | `untested` |
| C34 | J with that `u` cleared: the judgement ended | `unbuilt`, #127 |
| C36 | `u` on an FX-held row: recorded, the status unchanged | `unbuilt`, #127 |
| C39 | a second copy of the judged entry: one line, `-` | `unbuilt`, #127 |
| C44 | as written, a create: nothing recorded | `test_decide.py:1082` |
| C44 | as written, a `search` match: nothing recorded | `untested` |
| C44 | as written, a `chosen` match: nothing recorded | `defect`, draft A |
| C45 | `m` on X: the `chosen` match approved again | `defect`, draft B |
| C45 | `a` on the create: approved again in U1's record | `test_review_file_examples.py:806` (new) |
| C45 | `m` on X and on M: both approved again | `defect`, draft B |
| C46 | `s` on the create: nothing recorded | `test_decide.py:1082` |
| C46 | the row of a match deleted: it keeps the match | `test_review_file_examples.py:829` (new) |
| C46 | `a` once the gate's result is another: left out and reported | `test_review_file_examples.py:840` (new) |
| C48 | `a` on the row rejected since: exit 3 | `test_review_file_examples.py:856` (new) |
| C48 | `resolve --reject` records the rejection | `unbuilt`, #38 |
| C49 | never `a` | `test_review_file.py:690`, `test_review_file.py:268` |
| C49 | a no-create comment above each | `test_review_file.py:690` |
| C49 | the offers `no_create` and `no_create_multi` | `test_review_file.py:584`, `test_review_no_reject.py:208` |
| C50 | `a` on an FX-held row: exit 5 | `test_review_no_reject.py:208` |
| C51 | `a` with an account typed over, rule-excluded: exit 5 | `test_review_file_examples.py:1115` (new) |
| C52 | `a` with an account typed over, `out_of_scope`: exit 5 | `untested` |
| C53 | `a`, no candidate: a create over an empty set | `untested` |
| C54 | `m` on a rule-excluded row: `approved`, a `chosen` match, nothing created | `test_review_no_reject.py:381` |
| C55 | the EUR and the GBP row, one entry: both recorded | `test_review_candidates.py:884` |
| C57 | `s` on a rule-excluded row: exit 5 | `test_review_no_reject.py:157`, `test_review_no_reject.py:208` |
| C59 | `s` on a rule-excluded row of a multi-currency source: accepted | `test_review_no_reject.py:157` |
| C59 | the row is `skipped`, nothing created | `untested` |
| C60 | the comment deleted, `s`: exit 5 all the same | `untested` |
| C62 | the offer `full` | `untested` |
| C63 | the ID of a line of kind `m` | `test_review_candidates.py:432`, `test_review_file.py:690` |
| C63 | the ID of a line of kind `e` | `test_review_candidates.py:1067`, `test_review_file.py:690` |
| C64 | `(split)`, then every posting in its order | `test_review_candidates.py:1748`, `test_review_file.py:690` |
| C65 | an edited description of a candidate: not compared | `untested` |
| C66 | the amount of a posting line edited: exit 5 | `test_decide.py:1164` |
| C67 | `a` with `u` on the match and on another entry: exit 5 | `test_review_file_examples.py:1059` (new) |
| C68 | `a` with `u` on the other entry only: exit 5 | `test_review_file_examples.py:1059` (new) |
| C70 | a line of kind `e` with its amount in GBP | `untested` |
| C70 | the entry is in `shown.settlement` | `untested` |
| C70 | the command finds it on the settlement screen | `unbuilt`, #127 |
| C71 | `m` on that line, where the offer `full` allows `m`: exit 5 | `untested` |
| C72 | `lines` holds `GBP` and the GBP movement | `untested` |
| C73 | `(split)` as amount and account, `.0` and `.1`, null in `lines` | `test_review_file.py:1060` |
| C73 | `postings` in `lines` holds every posting | `untested` |
| C73 | the command finds it on the settlement screen | `unbuilt`, #127 |
| C74 | one object: `offer`, `lines`, `shown`; `approved`, `unrelated` null | `test_review_file.py:584` |
| C75 | `shown.exact` is there and empty | `untested` |
| C75 | `shown` has no `settlement` | `untested` |
| C76 | `units` is the string `0.125` | `test_review_file.py:1060` |
| C76 | no amount in the record is a float | `test_review_file.py:1060`, `test_review_file.py:1119` |
| C77 | the offer `no_create`, not `full` | `test_review_file.py:584` |
| C77 | the no-create comment above it | `test_review_file.py:690` |
| C77 | its fee entry in `shown.settlement` | `untested` |
| C77 | the command finds that entry on the settlement screen | `unbuilt`, #127 |
| C78 | `a` on that rule-excluded row: exit 5 | `test_review_no_reject.py:208` |
| C79 | `u` on the fee: recorded, the status unchanged | `unbuilt`, #127 |
| C80 | `s` with `u` on the evidence: `skipped`, and recorded | `unbuilt`, #127 |
| C81 | an amount typed over `(split)`: exit 5 | `untested` |
| C82 | one line of kind `e`, no destination comment | `untested` |
| C82 | its amount, `(split)` and the three posting lines | `untested` |
| C82 | the offer `full` | `untested` |
| C82 | the entry in `shown.settlement` and in `shown.exact` | `untested` |
| C82 | the command finds it on the settlement screen | `unbuilt`, #127 |
| C83 | `u` recorded under the settlement account, the status unchanged | `unbuilt`, #127 |
| C84 | a line of kind `e` with the entry's own amount | `test_review_candidates.py:1047` |
| C84 | its account column | `untested` |
| C84 | the offer `no_chosen_match` | `untested` |
| C84 | `lines` holds the entry | `test_review_candidates.py:1188` |
| C84 | `shown.transfer` holds it under the source account | `test_review_candidates.py:1047` |
| C85 | a record holds an entry that no line shows, `a`: exit 5 | `test_review_file_examples.py:1161` (new) |
| C86 | an evidence line holds the exact sum as `units` | `untested` |
| C87 | two candidate lines of kind `m` | `test_review_candidates.py:786` |
| C87 | the offer `no_chosen_match` | `test_review_candidates.py:786` |
| C88 | `m` on one of them: exit 5 | `test_review_candidates.py:786` |
| C89 | one line of kind `e`, its comment names both accounts | `test_review_candidates.py:1257` |
| C89 | its amount: the movement in the first of them | `test_review_candidates.py:1257` |
| C89 | `(split)` and the three posting lines | `untested` |
| C89 | the offer `no_chosen_match` | `untested` |
| C89 | `lines` holds it once: its amount, `account` null, its postings | `untested` |
| C89 | `shown.exact` holds it under both, and an empty source | `test_review_candidates.py:1257` |
| C90 | `a`: a create bound to it under both accounts | `untested` |
| C90 | the amount of its line edited: exit 5 | `untested` |
| C91 | an own account not searched typed over: the edit kept, no approval | `test_review_candidates.py:2207` |
| C91 | the same where settlement evidence gives the row the offer `full` | `untested` |
| C92 | a record holds one occurrence more than the line, `a`: exit 5 | `test_review_file_examples.py:1172` (new) |
| C93 | the two agree, `a`: a create bound to that `shown` | `test_review_candidates.py:1047` |
| C94 | a candidate line of an FX-held row twice, once at `u`: exit 5 | `test_review_no_reject.py:208` |
| C95 | a posting line of a candidate twice: exit 5 | `untested` |
| C96 | the accounts of two parts exchanged: both edits kept, no approval | `test_review_file_examples.py:1335` (new) |
| C97 | one line of kind `m`, `(split)`, both posting lines | `test_review_file.py:690` |
| C97 | no no-create comment | `test_review_file.py:690` |
| C97 | the offer `fx_confirmation`, `fx_offered` true | `test_review_file.py:584` |
| C98 | `m`: `approved`, a `chosen` match | `test_review_candidates.py:699` |
| C99 | `u` on a rule-excluded row: recorded, the status unchanged | `unbuilt`, #127 |
| C100 | the next review: the offer `no_chosen_match`, both lines `-` | `untested` |
| C100 | the judgement stays in its record, null in the new one | `unbuilt`, #127 |
| C101 | as written: accepted, the row still `pending` | `untested` |
| C101 | the judgement stays in force | `unbuilt`, #127 |
| C102 | `u` where the offer allows none: exit 5 | `untested` |
| C102 | the judgement is unchanged | `unbuilt`, #127 |
| C103 | three lines of kind `m` | `untested` |
| C103 | the new line: its amount in EUR and `(split)` | `test_review_candidates.py:1748` |
| C103 | its two posting lines, a price being no movement | `test_review_candidates.py:1748` |
| C103 | `postings` holds just those two | `test_review_candidates.py:1748` |
| C103 | the offer `fx_confirmation`, `fx_offered` on that line alone | `untested` |
| C104 | `m` on a line that is not offered: exit 5 | `test_review_candidates.py:699` |
| C105 | `m` on the offered line: `approved`, a `chosen` match | `test_review_candidates.py:699` |
| C106 | `a`: an approved create, all three entries in its `shown.exact` | `untested` |
| C107 | the offer `full` | `test_review_candidates.py:2161` |
| C107 | `fx_offered` false | `test_review_candidates.py:2161` |
| C107 | `a`, the account unchanged: exit 5 | `test_review_file_examples.py:1357` (new) |
| C108 | as `review-file` wrote it: P's line `-`, F's `u`, the row line `?` | `untested` |
| C108 | as written: the judgement covers P and F, in this record alone | `unbuilt`, #127 |
| C109 | F's `u` cleared: it covers P only | `unbuilt`, #127 |
| C110 | `a` on a rule-excluded row of a multi-currency source: exit 5 | `test_review_no_reject.py:208` |
| C111 | `a` with a `u` that the review wrote: exit 5 | `untested` |
| C112 | that `u` cleared: an approved create | `untested` |
| C112 | the judgement ends: `unrelated` null in both records | `unbuilt`, #127 |
| C113 | three lines of kind `m` | `untested` |
| C113 | the new line: one account, no posting lines | `untested` |
| C113 | the offer `fx_confirmation` | `untested` |
| C113 | `fx_offered` on that line alone, its `postings` null | `untested` |
| C114 | `m` on that line: `approved`, a `chosen` match | `untested` |
| C115 | `m` under `full`, `fx_offered` false: a `chosen` match | `test_review_candidates.py:2161` |
| C116 | `b8d1c4`: `no_chosen_match`, `held_match` names P with `search` | `untested` |
| C116 | the two rows of the other account: `full`, null | `untested` |
| C117 | as written: the marked row a confirm, the others `pending` | `test_review_file_examples.py:305` (new) |
| C117 | `apply --from` reads the same confirm | `unbuilt`, #38 |
| C119 | `s`, then `m` on Q: `skipped`, no approval, then a `chosen` match | `test_review_file_examples.py:394` (new) |
| C120 | `m` on Q after the `s`, claimed by another row since: exit 5 | `untested` |
| C122 | `s`: `skipped`, no approval, the match cleared, a new revision | `test_review_file_examples.py:408` (new) |
| C122 | `a`: exit 5 | `test_review_candidates.py:1551` |
| C122 | `m` on R: exit 5 | `test_review_candidates.py:1551` |
| C122 | `?`: `pending`, no approval, the match cleared, a new revision | `test_review_candidates.py:1551` |
| C124 | a copy of Q: exit 5, the confirm not recorded either | `test_review_file_examples.py:419` (new) |
| C124 | P2 booked since: a confirm of P | `untested` |
| C124 | `apply` then queues that row | `unbuilt`, #38 |
| C125 | `?` on one row: `pending`, no approval, Q released | `test_review_candidates.py:1504` |
| C125 | `m` on the other: `approved`, a `chosen` match on Q | `test_review_candidates.py:1504` |
| C126 | `a`, `m` on Q, again, `m` on R, `a`, `?`: each replaces the last | `test_review_file_examples.py:429` (new) |
| C127 | `pending`, written: the row line `?` | `test_review_file.py:822` |
| C127 | `pending`, written: one line with the number 2, marked `-` | `untested` |
| C127 | `pending`, written: `held_match` null | `test_review_candidates.py:2045` |
| C127 | `pending`, as written: unchanged | `untested` |
| C127 | `pending`, `a`: exit 5 | `test_review_candidates.py:2045` |
| C127 | `approved`: the same, null; `a`: exit 5; as written `pending`, no approval, the match kept | `test_review_file_examples.py:458` (new) |
| C128 | `s`, then `a`: `skipped`, then a create, the match cleared | `test_review_file_examples.py:474` (new) |
| C129 | F4, an own account typed over: `--check` says the edit is kept | `test_review_candidates.py:518` |
| C129 | F4 so recorded: `pending`, the edit and the match kept | `untested` |
| C129 | F4, an expense typed over: a create, its approval, the match cleared | `test_review_candidates.py:2045` |
| C129 | F1, an expense typed over: a create, its approval, no confirm | `test_decide.py:1323`, `test_review_refusals.py:822` |
| C132 | `m` on the confirmed match: `chosen`, with the approval | `test_review_file_examples.py:1077` (new) |
| C134 | `?`, no row, `?` after P's edit: `pending`, no approval, the match kept, no new revision | `test_review_file_examples.py:489` (new) |
| C136 | `m` on Q: a `chosen` match | `test_decide.py:1008` |
| C136 | that file again once Q has a copy: exit 5 | `untested` |
| C136 | `m` on Autobook's entry: `matched_entry` is its `autobook-id` | `test_review_no_reject.py:440` |
| C136 | that file again once that entry was edited: exit 5 | `untested` |
| C141 | `s` on either row or the confirm: released, no approval; again: nothing changes | `test_review_file_examples.py:509` (new) |
| C142 | a closed account typed over: exit 5 | `test_decide.py:703`, `test_decide.py:1164` |
| C142 | a closed clearing account: that row queued, no approval, the rest recorded | `test_decide.py:721` |
| C143 | F1 after the `s`: a confirm, its claim taken again | `test_review_file_examples.py:527` (new) |
| C143 | C7's file with its `u` cleared: the same | `untested` |
| C144 | an own account over it: `pending`, no approval, edit and match kept; after `s`: the edit alone | `test_review_file_examples.py:541` (new) |
| C150 | F4's `a` over the applied confirm: exit 5 | `test_review_file_examples.py:556` (new) |
| C151 | C7's file again: nothing changes | `unbuilt`, #127 |
| C151 | C6's file over the applied create: exit 5 | `untested` |
| C152 | F1 with `?` or no rows: both stay `applied`; with `s`: exit 5 | `test_review_file_examples.py:358` (new) |
| C152 | a later review: `?`, `-` on lines with new IDs, both offers, null; as written nothing, else exit 5 | `test_review_file_examples.py:372` (new) |
| C152 | the next `apply` returns both rows to `pending` | `unbuilt`, #38 |
| C168 | C6's file again: a confirm; then the later review's `a`: exit 5 | `test_review_file_examples.py:1090` (new) |
| C174 | an own account typed over, `a`, `s` or `?`: exit 5 | `untested` |
| C175 | an expense typed over, `?`: exit 5 | `test_review_no_reject.py:253` |
| C175 | the same with `s`: exit 5 | `untested` |
| C175 | the same with `a`: exit 5 | `test_decide.py:1103` |
| C175 | `m` on X with an expense typed over its row: exit 5 | `untested` |
| C177 | `m` on Y, `a`, and `m` on N under `no_chosen_match`: exit 5 | `test_review_file_examples.py:879` (new) |
| C179 | `m` on T: a reapproval, now a `chosen` match | `test_review_file_examples.py:1023` (new) |
| C179 | `a`: the confirm approved again; once T is edited: exit 5 | `test_review_file_examples.py:1031` (new), `test_review_file_examples.py:1039` (new) |
| C179 | W1's `a` after U1's `m`: exit 5 | `test_review_file_examples.py:1049` (new) |
| C180 | X edited, `m` on X: exit 5 under G2 | `defect`, draft B |
| C180 | X edited, `m` on Y: exit 5 | `untested` |
| C180 | X edited, as written: nothing recorded | `defect`, draft A |
| C180 | X edited, `s`: nothing recorded | `defect`, draft A |
| C180 | X edited, `a`: exit 5 | `untested` |
| C180 | T edited, `a` on its row: exit 5 | `test_review_file_examples.py:1039` (new) |
| C187 | U1 and U2 written: every row line `?` | `untested` |
| C187 | U1 and U2 written: every candidate line `-` | `defect`, draft A |
| C187 | `held_match` of a `chosen` match: its line, `chosen` | `test_review_file.py:811` |
| C187 | `held_match` of a `search` match, and null for a create | `untested` |
| C187 | U2 as written: nothing recorded | `defect`, draft A |
| C187 | U2 without the rows or with v1's marks: nothing recorded, U1 keeps both approvals | `test_review_file_examples.py:908` (new) |
| C188 | U2: exit 3; U5 without the row: nothing recorded, no approval | `test_review_file_examples.py:926` (new) |
| C188 | U5 written: the row line `?` | `untested` |
| C188 | U5 written: both candidate lines `-` | `defect`, draft A |
| C188 | U5's `held_match`: M's line, `chosen` | `test_review_file.py:811` |
| C188 | U5 as written: nothing recorded | `defect`, draft A |
| C189 | `m` on M: a reapproval, in U5's record | `defect`, draft B |
| C189 | `apply --from` records the same and writes no entry for it | `unbuilt`, #38 |
| C190 | with the copy: one line for both, `-` | `test_review_no_reject.py:469` |
| C190 | with the copy: the comment names `autobook resolve --reject` | `test_review_no_reject.py:469` |
| C190 | with the copy: the number 2, N's line `-`, the row line `?` | `untested` |
| C190 | with the copy: `held_match` null | `defect`, draft C |
| C190 | with the copy, as written and without the row: nothing recorded | `defect`, draft C |
| C190 | with the copy, `m` on their line: exit 5 | `test_review_no_reject.py:469` |
| C190 | the copy removed: no such comment | `test_review_no_reject.py:469` |
| C190 | the copy removed: both lines `-` | `defect`, draft A |
| C190 | the copy removed: `held_match` names M's line, `chosen` | `test_review_file.py:811` |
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
| C200 | a second copy of Q, F10 as written: exit 5 | `test_review_candidates.py:2414` |
| C200 | Q edited or deleted, F10 as written or without the row: exit 5 | `test_review_file_examples.py:582` (new) |
| C204 | written: the entry and its copy on one line, the number 2, `-` | `test_review_no_reject.py:381` |
| C204 | the comment of a held match, above the no-create comment | `test_review_no_reject.py:381` |
| C204 | `held_match` in the held form, with `chosen` | `test_review_no_reject.py:381` |
| C204 | the offer `no_create` | `test_review_no_reject.py:381` |
| C204 | `-` on the other line | `untested` |
| C204 | `u` on another line: exit 5 | `untested` |
| C204 | the copy removed: the later review marks the `m` | `test_review_no_reject.py:381` |
| C204 | that `m` cleared: `pending`, the match cleared | `test_review_no_reject.py:381` |
| C204 | no approval is left | `test_review_no_reject.py:381` |
| C205 | Q released by `m` on R, then F10 or no row; by `s` or `?`, then no row: exit 5 | `test_review_file_examples.py:596` (new) |
| C205 | a review written then shows the row as it is | `untested` |
| C206 | the `m` moved to R: a `chosen` match; then F7 as written: exit 5 | `test_review_file_examples.py:614` (new) |
| C206 | F7 as written: the approval, the match on Q unchanged | `test_review_candidates.py:2342` |
| C206 | F7 as written once more: the same | `untested` |
| C206 | `apply --from` F7 books the match | `unbuilt`, #38 |
| C206 | F7 as written on the `applied` row: nothing changes | `untested` |
| C209 | A and B on one line, the number 2, `-`; the row line `?` | `untested` |
| C209 | its `entries`: two identities, `count` 1 each | `untested` |
| C209 | the offer `no_create_multi` | `untested` |
| C209 | the comment of a held match, above the no-create comment | `test_review_file.py:690` |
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
| C212 | the copy back: the comment names `autobook resolve --reject` | `test_review_no_reject.py:469` |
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
| C221 | `pending`, P edited, F1 as written: exit 5 | `test_review_candidates.py:1385` |
| C221 | `pending`, Q edited, `m` on Q: exit 5 | `test_review_candidates.py:1385` |
| C221 | recorded, then P or Q edited or Q deleted, the file again: exit 5 | `test_review_file_examples.py:633` (new) |
| C222 | `?`, both `-`, `full`, null; as written or left out: withdrawn, a new revision | `test_review_file_examples.py:658` (new) |
| C222 | the line of Q' has an ID of its own | `untested` |
| C222 | `m` on Q': exit 5 | `test_review_file_examples.py:669` (new) |
| C222 | Q deleted: the line of R alone, `-`, the rest the same | `untested` |
| C223 | `m` on a row queued for a trade candidate: a `chosen` match | `untested` |
| C223 | the later review: `no_chosen_match`, `?`, `m` and `-` | `test_review_file.py:584`, `test_review_file.py:690` |
| C223 | its `held_match` names the marked line, `chosen` | `test_review_file.py:584` |
| C223 | as written: the approval moves to that review's record | `untested` |
| C223 | the `m` moved: exit 5 | `untested` |
| C223 | the `m` cleared, `s`: `skipped`, the match cleared | `test_review_no_reject.py:440` |
| C223 | no approval is left; then as written: exit 5 | `untested` |
| C224 | three candidate lines, `fx_confirmation`, one of them offered | `untested` |
| C224 | `m` on the line not offered, which `held_match` names, `chosen` | `untested` |
| C224 | as written: the approval moves to that review's record | `untested` |
| C224 | the `m` on the line neither marked nor offered: exit 5 | `untested` |
| C224 | the `m` on the offered line: a `chosen` match on it | `untested` |
| C224 | then as written: exit 5 | `untested` |
| C225 | P edited: `?`, `-`, `no_chosen_match`, null; as written `pending`, no approval, the match kept | `test_review_file_examples.py:702` (new) |
| C225 | P edited: `a` as shown or with an expense typed, `m`: exit 5 | `test_review_file_examples.py:719` (new) |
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
| C225 | P deleted: no candidate line | `test_review_candidates.py:1590` |
| C225 | P deleted: the row line `?`; as written: the row unchanged | `untested` |
| C226 | two of one ID: `?`, `-`, `no_create_multi`, null; `m` exit 5; as written cleared | `test_review_file_examples.py:729` (new) |
| C226 | the no-create comment directly above the row | `test_review_file_examples.py:729` (new) |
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
| C228 | `s`: `skipped`, the match released; then `m` on Q': exit 3 | `test_review_file_examples.py:681` (new) |
| C228 | after `propose`, `m` on Q': a `chosen` match with the approval | `untested` |
| C228 | `a`, the account as shown: exit 5 | `test_review_file_examples.py:675` (new) |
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
| C230 | the row line `?`, G's line `-`; `fx_confirmation`, null | `test_review_file.py:842` |
| C230 | `fx_offered` true, and G's four posting lines | `test_review_candidates.py:1698` |
| C230 | the comment: `m` on G's line confirms it, `a` books again | `test_review_candidates.py:2030` |
| C230 | G in `shown.exact` | `test_review_candidates.py:2030` |
| C230 | G in `shown.transfer` | `untested` |
| C230 | `a`: an approved create bound to that `shown`, the match cleared | `test_review_candidates.py:2030` |
| C230 | the create of `Q7M9KD` is recorded too | `untested` |
| C230 | the same marks without the comment lines: the same | `untested` |
| C230 | as written: the row unchanged | `untested` |
| C230 | `m` on G: a `chosen` match with the approval | `test_review_candidates.py:2009` |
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
| C233 | a copy as before the edit: one line not offered; `a`: exit 5 | `test_review_candidates.py:2073` |
| C233 | a copy of another amount: a line `e`; `a`: a create | `test_review_candidates.py:2073` |
| C233 | a copy to C238's account, no longer only offered; `a`: exit 5 | `test_review_refusals.py:709` |
| C233 | a copy outside the window: one line; `a`: a create | `untested` |
| C233 | a copy without the ID: one line of two; `a`: a create | `test_review_candidates.py:2105` |
| C233 | what `shown.exact` and `shown.transfer` hold of each | `untested` |
| C233 | `m` on G, its line shared: exit 5 | `untested` |
| C233 | `m` on G, a copy outside the window: exit 5 | `test_review_candidates.py:1961` |
| C233 | `m` on G beside the second to the fifth copy: exit 5 | `untested` |
| C233 | the comment says to remove the copy: amount, window, no ID | `test_review_candidates.py:2073`, `test_review_candidates.py:1961`, `test_review_candidates.py:2105` |
| C233 | the comment beside the first, the second and the fifth copy | `untested` |
| C233 | beside the copy as before the edit: no comment of an offered match | `test_review_candidates.py:2073` |
| C233 | `held_match` null and `fx_confirmation` each time | `untested` |
| C234 | the edit undone and confirmed, C230's `a`: a create, the match cleared | `test_review_refusals.py:807` |
| C234 | that create is bound to G as it was when edited | `untested` |
| C234 | `apply` then queues the row and books nothing | `unbuilt`, #38 |
| C234 | G deleted, C230's `a`: exit 5 | `test_review_file_examples.py:758` (new) |
| C235 | no candidate line, no comment of an offer, null | `test_review_candidates.py:1008` |
| C235 | `shown.exact` and `shown.transfer` there and empty | `untested` |
| C235 | `?`, `no_chosen_match`; `a`: exit 5 | `test_review_candidates.py:1008` |
| C235 | with J: `?`, J's line alone, offered, in `shown.exact`; no comment; offer, null | `untested` |
| C235 | with J, `a`: exit 5 | `untested` |
| C235 | `approved` before: the same, and the row stays `approved` | `untested` |
| C236 | the new review's `a`: a confirm of H | `untested` |
| C236 | C231's `a` after it: exit 5, the confirm stays | `untested` |
| C236 | the same with the version gate: exit 3 | `unbuilt`, #46 |
| C237 | `?`; two lines `-`, G's offered and K's not; `fx_confirmation`, null | `untested` |
| C237 | the comment names G's line and not K's | `test_review_candidates.py:1976` |
| C237 | G and K in `shown.exact`, G alone in `shown.transfer` | `untested` |
| C237 | `a`: an approved create bound to that `shown`, the match cleared | `test_review_candidates.py:1976` |
| C237 | `approved` before the edit: the same | `untested` |
| C238 | `?`; one line, `-`, the own account in its column, no posting lines | `untested` |
| C238 | `fx_offered` true | `test_review_refusals.py:789` |
| C238 | `fx_confirmation`, null, the comment, H in `shown.exact` | `untested` |
| C238 | `a` while it names both: a create bound to `shown`, the match cleared | `test_review_refusals.py:789` |
| C238 | `a` once it names EUR alone: exit 5 | `test_review_candidates.py:2144` |
| C238 | a new review's `a`, then the first's: exit 5, the confirm stays | `test_review_refusals.py:600` |
| C238 | all of it where the directive names no currency | `untested` |
| C239 | `?`; one line, `-`, `(split)`, G's six posting lines; the comment | `untested` |
| C239 | `full`, `fx_offered`, null, G in both screens of `shown` | `untested` |
| C239 | `a`, queued or on a trade line, no `u`: a create, the claim gone | `test_review_file_examples.py:1233` (new) |
| C239 | `a` with `u` on G: exit 5 | `untested` |
| C239 | `approved` before the edits: `a` a create, with `u` exit 5 | `untested` |
| C239 | the trade line: `?`, T's line `-`, Z's `u`, the offer and the record | `untested` |
| C239 | the trade line: the comment says to clear the `u` first | `untested` |
| C239 | the trade line, `a` or `m` beside the `u` as written: exit 5 | `untested` |
| C239 | the trade line, the `u` cleared, `m` on T: a `chosen` match | `test_review_file_examples.py:1250` (new) |
| C239 | a judgement in force writes that `u` and ends when it is cleared | `unbuilt`, #127 |
| C239 | `(none)`: `?`, T's line, the offer `full`, null | `untested` |
| C239 | `(none)`: the comment does not say that `a` needs an account | `defect`, draft F |
| C239 | `(none)`, `a`: exit 5 | `untested` |
| C239 | `(none)`, `a` with an account typed over it: exit 5 | `defect`, draft E |
| C239 | `(none)`, `m` on T: a `chosen` match | `untested` |
| C240 | under each of the five offers, no match held: exit 5, one fixed text | `test_review_no_reject.py:157`, `test_review_no_reject.py:187` |
| C240 | on `b8d1c4` and on `Q7M2XB`, which hold a `search` match: exit 5 | `untested` |
| C241 | `x` on an `approved`, `skipped` or `applied` create: exit 5 | `test_review_no_reject.py:157` |
| C241 | `x` on a row that was so left with its match: exit 5 | `untested` |
| C242 | `x` on an `unverified` create: exit 5 | `test_review_no_reject.py:157` |
| C242 | `x` on an `unverified` `chosen` match: exit 5 | `untested` |
| C242 | `x` on either with the create's account typed over: exit 5 | `untested` |
| C243 | an own account typed over an `unverified` row, `?`: exit 5 | `untested` |
| C244 | no row line, no candidate line, nothing in the record | `test_review_no_reject.py:547` |
| C244 | the same after the next `propose`; the row stays `rejected` | `test_review_no_reject.py:547` |
| C245 | `m` on Q: `approved`, a `chosen` match | `test_decide.py:1008` |
| C245 | then an earlier review's `?`: `pending`, the match cleared | `test_review_candidates.py:1504` |
| C245 | no approval is left in either review | `test_review_candidates.py:1504` |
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
| C300 | a byte order mark, or CRLF: exit 5 at line 1 | `test_decide.py:1564` |
| C300 | a tab, or bytes that are not UTF-8: exit 5 at their line | `test_decide.py:1564` |
| C300 | a NUL or U+202E in a description: exit 5 at its line | `untested` |
| C300 | no final LF: exit 5 at the last line | `test_decide.py:1564` |
| C300 | a comment line of 8193 bytes: exit 5 at it | `test_decide.py:1564` |
| C300 | a file far over 4,194,304 bytes: exit 5 at the line that crosses it | `test_decide.py:1564` |
| C300 | a file one byte over it: the same | `untested` |
| C301 | a comment line of exactly 8192 bytes: the same decisions | `untested` |
| C301 | a file of exactly 4,194,304 bytes: the same decisions | `untested` |
| C302 | the line at most 4096 bytes, `…` after a whole character | `test_decide.py:1764` |
| C302 | as written: accepted | `test_decide.py:1764` |
| C303 | a file over 4 MiB: exit 2, nothing written or recorded | `test_decide.py:1873` |
| C303 | a rule ID too long for its comment line: the same | `untested` |
| C304 | without line 1, or an unrecorded review: exit 3 | `test_decide.py:783` |
| C304 | a ULID in lower case, two spaces before it, a word after it: exit 3 | `untested` |
| C304 | an empty file: exit 3 | `untested` |
| C305 | three spaces after the ULID: the same decisions | `untested` |
| C305 | without line 2: the same decisions | `untested` |
| C306 | line 1 is `# autobook-review ` and the review's ID, no proposal ID | `test_review_file.py:1267` |
| C306 | line 2 names the columns | `test_review_file.py:190` |
| C306 | `version_tuple` is `NULL` | `test_review_file.py:1267` |
| C307 | the lines in reverse order: the same decisions | `test_decide.py:420` |
| C308 | the IDs are lengthened until they tell the rows apart | `test_review_file.py:201` |
| C308 | that file as written: the five rows decided as E7's | `untested` |
| C309 | `khpv4y`, `HPV4Y`, `.01`, `.10000`, a line `.m12`: malformed, exit 5 | `test_decide.py:1564` (new parameter) |
| C309 | `8KHPV4Y`, a longer ending of the row's own ID: unknown, exit 5 | `test_decide.py:1564` (new parameter) |
| C309 | `ZZZZZZ`: unknown, exit 5 | `test_decide.py:703` |
| C310 | a row line twice: exit 5 at the second | `test_decide.py:703` |
| C310 | a posting line twice: exit 5 at the second | `test_decide.py:703` |
| C310 | the postings without their row line: exit 5 at `.0` | `test_decide.py:703` |
| C311 | a row that the review does not list: exit 3 | `test_decide.py:783` |
| C311 | a row proposed again since: exit 3 | `test_decide.py:783` |
| C312 | the row proposed again, left out: not decided | `test_decide.py:806` |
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
| C316 | a no-break space after a row ID: exit 5, a malformed ID | `test_decide.py:1564` |
| C316 | a space before `# note`: exit 5, a malformed ID | `untested` |
| C317 | `-42.90`, `+42,90`, `42,90`, `-42,9`, `-42,900` on a row: exit 5 | `untested` |
| C317 | its currency as `eur`: exit 5 | `untested` |
| C317 | `-1.189,00` on the split row: exit 5 | `untested` |
| C317 | a word after a part's account: exit 5 | `untested` |
| C318 | a split the user writes: a create of it | `test_decide.py:1608` |
| C318 | a part with one decimal, or in USD: exit 5 at it | `test_decide.py:1697` |
| C318 | a part as `030,00`, `+30,00` or `30.00`: exit 5 at it | `untested` |
| C319 | one row on one line, U+FFFD in place of the line break | `test_review_file.py:1392` |
| C319 | as written: one row, and none that the memo names | `test_decide.py:1746` |
| C320 | a Greek letter in the account, at `a`: exit 5, no such account | `test_decide.py:1564` |
| C320 | a Cyrillic one, at `a`: exit 5 | `untested` |
| C320 | either at `?` or `s`: exit 5 | `untested` |
| C321 | U+FFFD in place of both characters in the account column | `untested` |
| C321 | the same in the `knn:` comment | `untested` |
| C321 | the name keeps its two spaces | `untested` |
| C322 | a destination with U+202E, every gate passed: `?` | `test_review_file_examples.py:1270` (new) |
| C322 | one named `(none)` or `(split)`, every gate passed: `?` | `test_review_file.py:268` |
| C323 | the account left as shown: a create to the staged one, no correction | `test_decide.py:974` |
| C324 | `a`, the split as proposed: to the staged accounts | `test_decide.py:974` |
| C324 | `a`, only the amounts changed: still to the staged accounts | `test_review_refusals.py:165`, `test_review_refusals.py:186` |
| C324 | also where the ledger has an account spelled as it is shown | `test_review_refusals.py:165` |
| C325 | `(none)` over a row's account, at `?`: undecided | `untested` |
| C325 | `(none)` over a row's account, at `a`: exit 5 | `test_decide.py:703` |
| C325 | `(none)` over the account of a part: exit 5 | `test_review_refusals.py:418` |
| C325 | an account over `(split)`: exit 5 | `test_decide.py:703` |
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
| C331 | C300, C309, C316 and C320, as `ABUSES` has them: line and reason | `test_decide.py:1564` |
| C331 | C309, C310, C325, C335, C336 and C344, as `ABORTS` has them | `test_decide.py:703` |
| C331 | C318, C335, C336, C348 to C350, on a split the user writes | `test_decide.py:1697` |
| C331 | C304, without line 1 or an unrecorded review, and C311 | `test_decide.py:783` |
| C331 | C360, C361 and C372 | `test_review_refusals.py:337`, `test_review_refusals.py:354`, `test_review_refusals.py:374` |
| C331 | C364 to C370, and C376 where it is G5 | `test_review_refusals.py:587`, `test_review_refusals.py:600`, `test_review_refusals.py:619`, `test_review_refusals.py:630`, `test_review_refusals.py:644`, `test_review_refusals.py:657`, `test_review_refusals.py:685`, `test_review_refusals.py:728`, `test_review_refusals.py:747`, `test_review_refusals.py:774` |
| C331 | C353 | `unbuilt`, no issue |
| C331 | C317, C332, C338 to C342, C345, C351, C359, C373, C376 where it is G4 | `untested` |
| C331 | each other refused file of those cases that is `untested` there | `untested` |
| C332 | no line 1, and a tab in the last line: exit 5, the tab | `untested` |
| C332 | a tab, and a line of 8193 bytes after it: exit 5, the long line | `untested` |
| C332 | an unknown ID above a row proposed again: exit 5, the unknown ID | `untested` |
| C332 | a row proposed again above an unknown ID: exit 3, that row | `untested` |
| C332 | an unknown account above a line that is there twice: the second line | `untested` |
| C332 | an unknown account below another date: exit 5, the date | `untested` |
| C333 | no row to list: exit 1, nothing written or recorded | `test_review_file.py:1368` |
| C333 | a row it cannot show: exit 2, the proposal ID and nothing else | `test_review_file.py:1463` |
| C333 | a proposal ID that is not a valid one is not named | `test_review_file.py:1451` |
| C334 | a line over 4096 bytes: its columns whole, `…` as the description | `untested` |
| C334 | as written: accepted | `untested` |
| C335 | the source account typed over a row's, at `a`: exit 5 at it | `test_decide.py:703` |
| C335 | the source account typed over a row's, at `?` or `s`: exit 5 | `untested` |
| C335 | the source account typed over a proposed part's, at each: exit 5 | `untested` |
| C335 | a written part to the source account, at `a`: exit 5 at it | `test_decide.py:1697` |
| C335 | a written part to the source account, at `?` or `s`: exit 5 | `untested` |
| C335 | a written part to an Equity account, at `a`: exit 5 at it | `test_decide.py:1697` |
| C335 | a written part to an Equity account, at `?` or `s`: exit 5 | `untested` |
| C335 | a row proposed to its source account is shown `?` | `test_review_file.py:268` |
| C335 | that row as written: undecided; with `a`: exit 5 | `untested` |
| C336 | a line `.0` added to a plain row: exit 5 at it | `test_decide.py:703` |
| C336 | a written split, the account left on the row line: exit 5 | `untested` |
| C336 | `(split)` with no posting line: exit 5 | `untested` |
| C336 | a written split without `.0`: exit 5 | `untested` |
| C336 | a written split without `.2`, so of one part: exit 5 at the row | `test_decide.py:1697` |
| C336 | a written split with `.2` as `.3`: exit 5 at it | `test_decide.py:1697` |
| C337 | standard output fails part-way: exit 2, nothing of the row named | `untested` |
| C337 | the review is recorded all the same | `untested` |
| C337 | what was written is the first part of the file | `untested` |
| C338 | `8KHPV4Y`, which ends an unlisted row's ID too: exit 3 | `untested` |
| C338 | E7 as written beside that row: accepted, `KHPV4Y` is the listed one | `untested` |
| C339 | written `a`; as written and to another account: the proposed split; `42,91 EUR`: exit 5 at the row line; as two parts: the split the user wrote | `test_review_file_examples.py:1315` (new) |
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
| C344 | another account typed over, at `a` or `?`: exit 5 at it | `test_decide.py:703` |
| C344 | another account typed over, at `s`: exit 5 | `untested` |
| C344 | `(none)` typed over, at each: exit 5 | `untested` |
| C345 | a line that ends before its account: exit 5 | `untested` |
| C345 | only the account deleted: exit 5, the ledger has no such account | `untested` |
| C346 | the source account closed: every `a` queued, no approval | `test_decide.py:1714` |
| C346 | its `open` names no currency: the same | `test_decide.py:1714` |
| C347 | the posting line of a part: the whole account, no `…` | `test_decide.py:1792` |
| C347 | that file as written, and with `a`: accepted, then `approved` | `test_decide.py:1792` |
| C347 | a row line without a name ends with the account | `test_decide.py:1852` |
| C347 | a candidate's posting line: written the same, read as undecided | `test_decide.py:1827` |
| C347 | that file recorded: accepted, the row undecided | `untested` |
| C347 | a candidate line without a narration ends with the account | `test_decide.py:1852` |
| C348 | `-42,91 EUR` on `.0`: exit 5 at it | `test_decide.py:1697` |
| C348 | `-42,90 USD`, or another account, on `.0`: exit 5 at it | `test_decide.py:1697` (new parameter) |
| C349 | a part of `0,00 EUR`: exit 5 at it | `test_decide.py:1697` |
| C350 | the parts one cent off: exit 5 at the row line | `test_decide.py:1697` |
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
| C362 | 9999 parts: written, and accepted with `a` | `test_review_refusals.py:503` |
| C362 | 10,000 parts: exit 2, the proposal ID and nothing else | `test_review_refusals.py:513` |
| C363 | 10,000 postings: written, and accepted as written and with `a` | `test_review_refusals.py:528` |
| C363 | 10,001 postings: exit 2, the proposal ID and nothing else | `test_review_refusals.py:538` |
| C364 | `a` with an expense typed over: exit 5, take a new review | `test_review_refusals.py:587` |
| C364 | that review: H not offered, and `a` a confirm of it | `test_review_refusals.py:587` |
| C364 | that review's `held_match` names H with `search` | `untested` |
| C364 | `a`, an own account typed over: no approval, the edit and the match kept | `test_review_refusals.py:838` |
| C365 | `a` after a confirm, with `m` or `a`: exit 5, the confirm stays | `test_review_refusals.py:600` |
| C365 | as the message says: the approval withdrawn, the row listed again, H not offered | `test_review_refusals.py:600` |
| C366 | `a` after `s`: exit 5, run `autobook propose` first | `test_review_refusals.py:619` |
| C366 | after it a new review lists the row | `test_review_refusals.py:619` |
| C367 | the create recorded while H was only offered stays | `test_review_refusals.py:630` |
| C367 | the same file again: exit 5, as for an `approved` row | `test_review_refusals.py:630` |
| C368 | `m`, given up again, then `a`: exit 5 | `test_review_refusals.py:644` |
| C369 | `a` where L1 would only queue the row: exit 5 | `test_review_refusals.py:657` |
| C370 | `decide --check` accepts the `a` while H is only offered | `test_review_refusals.py:685` |
| C370 | that `a` once H is a regular match: exit 5 | `test_review_refusals.py:685` |
| C370 | `a` from a new review: accepted | `test_review_refusals.py:685` |
| C370 | H deleted: an approved create | `test_review_refusals.py:699` |
| C371 | the row's column holds `(none)`, and `a` needs an account | `test_review_refusals.py:435` |
| C371 | on a split: an account on `.1`, another account on `.2` | `test_review_refusals.py:451` |
| C371 | beside a match that has a copy: an account too | `test_review_refusals.py:470` |
| C371 | with those accounts typed over, `a`: an approved create | `test_review_refusals.py:435`, `test_review_refusals.py:451` |
| C372 | as written: undecided | `test_review_refusals.py:374` |
| C372 | `a`: exit 5, no such account | `test_review_refusals.py:374` |
| C372 | `a` with an account typed over: an approved create | `test_review_refusals.py:374` |
| C373 | `.1` deleted and the rest renumbered, at each: exit 5 at `.1` | `test_review_refusals.py:257` |
| C374 | the user's split on a row named `(split)`: an approved create | `test_review_refusals.py:401` |
| C374 | the same from a review that shows the name itself | `untested` |
| C375 | left out, `?`, `s`, an own account typed over: nothing created | `test_review_refusals.py:896` |
| C375 | a part whose gate result is new: left out, or its edit kept | `test_review_refusals.py:916` |
| C375 | an `applied` or `unverified` row: accepted, the row as it was | `test_review_refusals.py:936` |
| C375 | the `unverified` one is approved again in that review's record | `untested` |
| C375 | `a` over a ledger that cannot be searched: exit 2 | `test_review_refusals.py:949` |
| C375 | `m` on H: a `chosen` match on H | `test_review_refusals.py:851` |
| C375 | `a` on a row matched to another entry: a confirm of that one | `test_review_refusals.py:860` |
| C376 | H and its copy on one line, either deleted: exit 5 under G5 | `test_review_refusals.py:728` |
| C376 | C233's third copy: G3 alone, then G5 | `test_review_refusals.py:747` |
| C376 | matched to another entry, an account typed over: G5 | `test_review_refusals.py:774` |
| C376 | that other entry deleted: G4 | `test_review_refusals.py:774` |
