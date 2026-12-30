# Build notes: issue_341, review-file-spec-open-rules (iteration 7)

`patch.diff` changes three documents and no code. There is no test file, as the brief says
("Test file: none"). Base: `359bf05`. `v1` has G1 "withdrawn" and `rec` has R6, so the brief's
stop condition does not apply.

- `v1` is `docs/design/specs/review-file/v1.md`, `rec` is
  `docs/design/specs/recovery/v1.md`, `ch5` is
  `docs/design/architecture/05-building-block-view.md`, `0005` is
  `docs/design/proposals/draft/0005-beancount-ledger.md`.
- "New" line numbers are those after the patch, all others those of the base.

## What this iteration changed

I started from `iteration-v6/patch.diff` and changed only the places below. `rec` is as in
iteration 6.

| Defect | Place (new lines) | Edit |
|---|---|---|
| 1. The gate runs on creates only | R13, step 5 (`v1:2297-2302`) | The gate on the saved postings, and then the checks of the accounts, judge a row not `applied` whose `a` is decoded `create` or comes with an account typed over. The reapproval of an `unverified` create is named. An `a` that only confirms is judged by neither |
| | R4, step 5 (`v1:785-790`) | The same limit |
| | `ch5:2092-2096` | The same limit |
| 2. The offer `full` reached no-create rows | R4 (`v1:1350-1351`) and C253 (`v1:3009`) | "unless it is a no-create row (*Offer*, item 1)". *Offer* is unchanged |
| 3. A row left out for a changed gate result | Decide table (`v1:884`, `:885`) | "Queues" and "leaves out" are now separate. Queued: as before. Left out: nothing is recorded, but an approval of other postings than the file saves is withdrawn. G4's sentence stays |
| | L1 (`v1:931-934`), question 27 (`v1:3237-3244`) | The same |
| | C256 (`v1:3012`), new | Your three rows: approved with the same postings, `skipped`, approved with other postings. It is in the ranges of *Conformance* (`v1:2359-2361`) |
| 4. 0005 §12 reads differently | Question 67 (`v1:3427-3431`), new | Two sentences. `v1`'s reading is called confirmed |

The points A to E that you confirmed are untouched, and so is C255. In C253 only the sentence
on `pending` rows changed.

### Edits you did not name

Without each of these, one of the four edits would contradict another passage.

- **"or comes with an account typed over" (defect 1).** You asked for a limit to an `a` decoded
  `create`, as `review_parser.py:968` does. Those are two different sets. Stage 1 decodes an
  `a` on a proposed `search` match as `confirm` also where the user types another account over
  it (new `v1:821`), while the code calls that a create (`review_parser.py:841`). With stage
  1's word alone, C250's fourth file (new `v1:3006`) would no longer exit 5, and R3 (new
  `v1:720-721`) and L1 (new `v1:918-920`) would contradict R13. The limit now covers exactly
  the code's set.
- **"approved as a create" (defect 3, new `v1:884`).** A row approved as a match holds no
  approved postings, so the code leaves it approved with its match (`decide.py:450-455`).
- **R4's introduction (new `v1:749-753`).** It said that what R1 to R3 have an `a` record holds
  unless a check "refuses the file or queues the row". It now adds "or leaves it out".
- **G3 (new `v1:1042-1044`).** It does not reach a row that L1 leaves out. G3 refuses because a
  create would clear a match, and here the match stays. The code decides the left-out row first
  (`decide.py:439-441`, G3 at `:494-497`).

## Read these at sign-off

1. **`v1` and the code still differ on an account typed over a proposed match.** Take a row
   whose `held_match` is `search`, with `a` and an expense account typed over. That edit changes
   no search, so by stage 1 (new `v1:821`) and the table (new `v1:888`) `decide` confirms the
   match and drops the typed account. The code creates to the typed account
   (`review_parser.py:841`; I ran it), and `ch5:2072-2074` says so too. `ch5` cites C129, but
   the row there has `held_match` `null`. The difference is in the base, is none of your four
   points, and no question records it. It needs a decision before #344.
2. **`apply-in` v1 now disagrees with defect 3.** It says that a row the command left out for
   its gate result "is `pending`" (`docs/design/specs/apply-in/v1.md:508-511`). An approved one
   now stays approved. The brief rules out edits to `apply-in`, so this needs a follow-up.
3. **A docstring still has the wider wording of defect 1**: "every row marked ``a`` that is not
   ``applied``" (`src/autobook/pipeline/decide.py:62-63`). It is code, so I left it.
4. **`decide --check` still takes the writer lock** (step 2), so it exits 4 while another run
   holds it. 0005 §10.6 makes no exception for it. R4 does not say how far `--check` goes after
   step 4: 0005 §4.2 says it "parses only" (`0005:247`), while the code does everything but the
   write (`decide.py:1017-1021`, `ch5:2033`). Unchanged since iteration 5.
5. **Criterion 4 says "as v1's choice".** The carry-forward of iteration 4 replaced that, and the
   text follows the carry-forward.

Choices of earlier iterations that the brief did not spell out, unchanged:

- R11 calls the booked account of an `unverified` create "the staged account" (new
  `v1:2116-2122`).
- `review-file` exits 1 "where it has no row to list" (new `v1:2264`, C333). The old "no row is
  pending" contradicted E4.
- Two example wordings in R12 now match the code. C329 and C330 lost the example hint.
- `v1`'s table of what it builds on names `rec` (new `v1:72`).
- Question 57, and the paragraph on it in question 58, still say "for a follow-up before #299".
  The brief leaves both to #342.

New numbers in the whole patch: cases C248 to C256, questions 62 to 67.

## Changes by criterion

| # | Base lines | What |
|---|---|---|
| 1 | `v1:902-921`, `:1452`, `:2828-2829`, `:3239-3246` | L4 (new `:937-981`), R5's sentence (new `:1565-1567`), C195, C196, question 52; new C251 |
| 2 | `v1:818`, after `:1254`, `:1996-1998` | R4, *The stored destination* (new `:1311-1366`); C248, C252 to C254, questions 66 and 67. Pointers at `:101`, `:200`, `:471`, `:1554`, `:1582`, `:2045` |
| 3 | `v1:2092-2118`, `:3163-3164`, `:3210-3225` | The hint's form is free, the length hazard stays in R12 (new `:2229-2233`), questions 44 to 49 are withdrawn |
| 4 | `v1:745-746`, `:758-774`, `:847-848`, `:875-878`, `:887-893`, `:987`, `:2150`, `:2168-2169`, `:2174-2178`, `:2187-2191`, `:3094-3098`, `:3465-3477`; `ch5:2090-2092` | Seven steps (new `:765-801`), L1, G3 and R13 to match, what a left-out row records; the *Left open* item is gone; C249 (#38), C250 (#46), C255, C256 |
| 5 | next tables | Build status, and questions 62 to 65 |
| 6 | `rec:2068-2074` | The note only; no rule changes |
| 7 | `ch5:1815-1818`, `:2017-2021`, `:2182-2183`, `:2198` | *FX-leg gate*, the question numbers, *What `decide` does not do yet* |
| 8 | | The gate passes (*Checks run*) |

## Criterion 5: corrected sentences and the code

`decide.py`, `review_file.py`, `review_parser.py` and `disposition.py` are in
`src/autobook/pipeline/`; `staging.py` and `cli.py` in `src/autobook/`. The sentences were
corrected in earlier iterations. I looked up every code line below again.

| `v1` (base) | Said | Code |
|---|---|---|
| 1084-1085 | `decide` lacks G3's exception | `decide.py:311`, used at `:495`, `:889` |
| 1853 | "no review shows that entry yet" | `review_file.py:1321`, `:742` |
| 2064-2065 | the method and the queue reason only | `review_file.py:632`, `:843` |
| 2080 | the offered match "is not written yet" | `review_file.py:124`, `:632`, `:685` |
| 2251-2254 | no candidate line, no FX gate result | `review_file.py:1321`, `:1141`, `:843`, called at `:1417` |
| question 41 | no comment but two | as above. Still behind: `staging.py:1658` lists `pending` rows that are not `out_of_scope` |
| question 43 | "reads no chart of accounts" | `review_file.py:1293` reads it; `:864`, the account column, does not |
| question 58 | exception, comment and ledger read missing | `decide.py:311`, `review_file.py:632`, `:1321` |

R10's limit on `match_held` (iteration 5) rests on this: staging holds the mark
(`decide.py:177`), `a` is refused for it (`review_parser.py:969-970`), the entries are looked up
when the review is written (`review_file.py:1336`), and the next `propose` sets the mark anew
(`staging.py:951-963`, `:1500`).

The sentence the brief calls still true, that `propose` stores no account on a matched row, is
at `disposition.py:503-511`.

The new notes:

| Question | Difference | Code | Built by |
|---|---|---|---|
| 62 | `decide` refuses every `u` | `decide.py:1011-1016` | #127 |
| 63 | only `pending` rows are listed, and everything follows staging's proposal | `staging.py:1658`, `decide.py:385-396` | #38 |
| 63 | two comments look at no status | `review_file.py:752-780`, `:783-801` | #38 |
| 63 | an unknown currency would give an `unverified` create `full` | `review_file.py:1359`, `:500-507` | #38 |
| 64 | no writer lock, no refusal for a journal | `cli.py:671`, `:733` | #38 |
| 65 | no version gate; its marker stands before the parse | `decide.py:1005` | #46 |

## Ruled out

None of these was ruled out on cost.

- **The literal limit "decoded `create`".** It contradicts C250; see *Edits you did not name*.
- **Closing the difference of item 1 above in `v1`.** You asked for no rule beyond the four.
- **A case for defect 1.** You asked for cases on defect 3 only. No case shows that the gate
  leaves a plain confirm alone; the scratch check below does.

## Checks run

- **`engine/nox.sh gate` on the final text: exit 0**, 4676 tests passed, 15 deselected. All
  sessions passed: fmt, lint, types, test, licences, typos, docs. A first run had failed in
  types, test and licences, because the sandbox kept pip from PyPI. I ran it again with
  `pypi.org` and `files.pythonhosted.org` allowed. `patch.diff` has the SHA-256 that the diff
  had before that run (`8f752d19…`).
- **A scratch check of the production code, not part of the patch: 7 tests passed.** It lies in
  the worktree as `.pdca-scratch/test_scratch_issue_341.py`. I ran it with
  `engine/nox.sh test-3.14 -- -o pythonpath=. .pdca-scratch/test_scratch_issue_341.py`. It shows:
  - C256's three rows end as the case says. The review holds its searches, which the review in
    the existing test for the withdrawn approval does not (`tests/test_fx_gate.py:2459`).
  - A plain confirm is accepted although the gate would exclude the row's proposed account.
    With such an account typed over, the file exits 5.
  - G3 refuses a create while the gate's result is unchanged. Once it changes, the same file
    leaves the row out and exits 0.
  - An expense account typed over a proposed match gives a create (item 1 above).
- **`gitleaks stdin`** over the three final files: no leaks. I ran it by hand with the installed
  8.21.2, while the commit hook pins 8.30.1. The hook itself did not run. The other hook only
  forbids file names that the patch does not touch.
- **`git apply --check --cached`** of `patch.diff` on the base: passes.
- The difference from iteration 6's text is only in the places listed above. No case or question
  number occurs twice, and every link is defined.

## Refuting the evidence

- **(a) Genuine red?** Only by search, since the patch changes no code. Gone from iteration 6's
  text: "queues the row or leaves it out, the same but" (twice), "queues or leaves out, other
  than", "on a row marked `a` that is not already", and in `ch5` "every row marked `a` that is
  not `applied`". Gone from the base: "L4 is revised with it", "must be answered before D3",
  "does not have the exception yet", and in `rec` "text is to be revised". That shows removal,
  not that the new rules are right.
- **(b) Production path?** **No** for the patch: nothing in it runs. The scratch check does run
  the production code, but it passes with or without the patch.
- **(c) Fixture includes the fault?** The patch has no fixture. C256 and the scratch check do
  hold the failing element: an approval that exists when the `open` changes, once with the
  postings the second file saves and once with others.

So C4-verify should report UNVERIFIABLE, as the brief expects, and the check is a human
reading: the first table above for this iteration, and the brief's checks (1) to (7) for the
whole. To repeat a search, join the lines first, since some phrases break across two:

```
git show 359bf05:docs/design/specs/review-file/v1.md | tr '\n' ' ' | tr -s ' ' | grep -oF "L4 is revised with it"
```

## Beyond the role's limits

- I read more than the brief: iteration 6's patch, its notes and the opening part of its
  `SUMMARY.md`, and the parts of 0005, `ch5`, `rec`, `apply-in`, the code and the tests that the
  four defects touch.
- Near the end I wanted to read the brief's carry-forward block once more, and the session's
  permission check denied that command. I had read the whole brief before, worked from that
  reading, and did not fetch the block another way.
- The folder `.pdca-scratch` stays in the worktree, since cleanup is not mine to do.
