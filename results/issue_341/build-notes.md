# Build notes: issue_341, review-file-spec-open-rules (iteration 8)

`patch.diff` changes three documents and no code. There is no test file, as the brief says
("Test file: none"). Base: `359bf05`. `v1` has G1 "withdrawn" and `rec` has R6, so the brief's
stop condition does not apply.

- `v1` is `docs/design/specs/review-file/v1.md`, `rec` is
  `docs/design/specs/recovery/v1.md`, `ch5` is
  `docs/design/architecture/05-building-block-view.md`, `0005` is
  `docs/design/proposals/draft/0005-beancount-ledger.md`.
- `decide.py`, `review_file.py`, `review_parser.py` and `disposition.py` are in
  `src/autobook/pipeline/`; `staging.py` and `cli.py` in `src/autobook/`.
- "New" line numbers are those after the patch, all others those of the base.

## What this iteration changed

I started from `iteration-v7/patch.diff` and edited `v1` only. `rec` and `ch5` are as in
iteration 7.

| Your point | Place (base, then new) | Edit |
|---|---|---|
| The stage 1 table | `v1:784-785`, new `:826-827` | `a` with an account typed over is a `create`. `confirm` needs the accounts as written |
| A part of a proposed split | new paragraph *An account typed over*, new `v1:836-842` | It counts as typed over, because the code treats it so (`review_parser.py:623-632`, `:841`) |
| What stage 1 reads | `v1:776-778`, `:789-790`, new `:816-820`, `:831-834` | The sentence was no longer true. Stage 1 also reads, from staging, what the review showed of each row: the review record does not hold the accounts (`staging.py:228-235`), and the parser compares with the staged proposal (`review_parser.py:480`). The text after the table now says why a saved file still decodes the same way each time |
| The workaround | new `v1:789-791` (R4, step 5) and `:2316-2320` (R13, step 5) | Removed. The gate and the account checks judge the same rows as before. C250 is untouched |
| Sentences and rows that relied on the old decoding | R3 (new `v1:727-728`), *Edited* (new `:881-885`), decide table (new `:903`, `:904`, `:907`, `:915`) | They agree now |
| Conformance | C129, `v1:2803`, new `:2955` | Your F1 file is the third file of the case |

No edit was needed in these places:

- **L1 and G4** go by the table's `create` rows and by Edited `yes`.
- **G3** already leaves out every `a` with an account typed over.
- **R1, *An automatic trade match*** (new `v1:376-378`), still says without condition that `a`
  confirms. That stays right: only a trade line gets such a match, its account is fixed, and
  typing over it aborts the parse (R11, C344).

### Edits you did not name

- **Conventions**, *Stage 1 and stage 2* (new `v1:167-170`), made the same claim about what
  stage 1 reads.
- **R1** (new `v1:391-393`) and ***An offered match*** (new `v1:1452-1453`) said without
  condition that `a` confirms the match of an ordinary row.
- **A new table row** (new `v1:907`): `confirm` with Edited `yes` is unreachable. Without it, no
  row of the table would cover that combination.
- **`(none)` typed over the account, and a split the user writes,** count as typed over too. R11
  already reads both that way (new `v1:2128`, `:2130`), and so does the parser
  (`review_parser.py:480-487`, `:523`).
- **C129 is extended, not joined by a new case.** Three places already cite C129 for exactly this
  rule: `ch5` (new `:2074-2076`), `review_parser.py:834-836` and `tests/test_decide.py:1233-1236`.

## Read these at sign-off

1. **Three more outcomes follow from the corrected decoding.** You asked that no other outcome
   change, but these cannot be separated from it. The code already gives all three; I ran them.
   - **`a` with a split the user writes, on a row with a proposed match. This one needs your
     decision.** It is now an approved create of the split. Iteration 7's text read a `confirm`
     there, beside which R10 and R13 allow no such split. 0005 §12 allows the split only "On a
     row that is not a match" (`0005:3088`), and `v1`'s own rule for the previous split reads
     that as no match "of either source" (new `v1:2035-2036`). The parser accepts the split
     (`review_parser.py:523`, `:951-952`). If 0005 also means a match that is only proposed, R10
     needs a rule and the parser a check.
   - **An `applied` row that was booked as a confirmed match**, the same review saved again with
     an account typed over: was a no-op, is now exit 5 (new `v1:924`; `decide.py:396-403`,
     `:525-540`).
   - **`a` with `(none)` typed over the row's account**: was a confirm, is now a create without
     an account, so exit 5 (new `v1:2153-2155`).
2. **`apply-in` v1 disagrees with a ruling of iteration 6.** It says that a row the command left
   out for its gate result "is `pending`" (`docs/design/specs/apply-in/v1.md:508-511`). An
   approved one now stays approved. The brief rules out edits to `apply-in`, so this needs a
   follow-up.
3. **A docstring is wider than the rule**: the gate runs on "every row marked ``a`` that is not
   ``applied``" (`decide.py:62-63`). The code itself judges creates only. I left it, since the
   patch changes no code.
4. **`decide --check` still takes the writer lock** (step 2), so it exits 4 while another run
   holds it. 0005 §10.6 makes no exception for it (`0005:2530-2538`). R4 does not say how far
   `--check` goes after step 4: 0005 §4.2 says it "parses only" (`0005:247`), while the code does
   everything but the write (`decide.py:1017-1021`, `ch5:2033`). Unchanged since iteration 5.
5. **Criterion 4 says "as v1's choice".** The carry-forward of iteration 4 replaced that, and the
   text follows the carry-forward.

Choices of earlier iterations that the brief did not spell out, unchanged:

- R11 calls the booked account of an `unverified` create "the staged account" (new
  `v1:2135-2141`).
- `review-file` exits 1 "where it has no row to list" (new `v1:2283`, C333). The old "no row is
  pending" contradicted E4.
- Two example wordings in R12 now match the code. C329 and C330 lost the example hint.
- `v1`'s table of what it builds on names `rec` (new `v1:72`).
- Question 57, and the paragraph on it in question 58, still say "for a follow-up before #299".
  The brief leaves both to #342.

New numbers in the whole patch: cases C248 to C256, questions 62 to 67. This iteration added
none.

## Changes by criterion

| # | Base lines | What |
|---|---|---|
| 1 | `v1:902-921`, `:1452`, `:2828-2829`, `:3239-3246` | L4 (new `:955-998`), R5's sentence (new `:1583-1586`), C195, C196, question 52; new C251 |
| 2 | `v1:818`, after `:1254`, `:1996-1998` | R4, *The stored destination* (new `:1329-1384`); C248, C252 to C254, questions 66 and 67. Pointers at `:101`, `:200`, `:471`, `:1554`, `:1582`, `:2045` |
| 3 | `v1:2092-2118`, `:3163-3164`, `:3210-3225` | The hint's form is free, the length hazard stays in R12 (new `:2248-2252`), questions 44 to 49 are withdrawn |
| 4 | `v1:745-746`, `:758-774`, `:847-848`, `:875-878`, `:887-893`, `:987`, `:2150`, `:2168-2169`, `:2174-2178`, `:2187-2191`, `:3094-3098`, `:3465-3477`; `ch5:2090-2092` | Seven steps (new `:769-804`), L1, G3 and R13 to match, what a left-out row records; the *Left open* item is gone; C249 (#38), C250 (#46), C255, C256 |
| 5 | next tables | Build status, and questions 62 to 65 |
| 6 | `rec:2068-2074` | The note only; no rule changes |
| 7 | `ch5:1815-1818`, `:2017-2021`, `:2182-2183`, `:2198` | *FX-leg gate*, the question numbers, *What `decide` does not do yet* |
| 8 | | The gate passes (*Checks run*) |

The places of this iteration are in the first table above.

## Criterion 5: corrected sentences and the code

The sentences were corrected in earlier iterations. I looked up every code line below again.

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
| 63 | only `pending` rows are listed, and everything follows staging's proposal | `staging.py:1658`, `decide.py:385-393` | #38 |
| 63 | two comments look at no status | `review_file.py:752-780`, `:783-801` | #38 |
| 63 | an unknown currency would give an `unverified` create `full` | `review_file.py:1359`, `:500-507` | #38 |
| 64 | no writer lock, no refusal for a journal | `cli.py:671`, `:733` | #38 |
| 65 | no version gate; its marker stands before the parse | `decide.py:1005` | #46 |

## Ruled out

None of these was ruled out on cost.

- **Leaving `confirm` in the two table rows with Edited `yes`.** The outcomes would be the same,
  but the rows would name a decision that stage 1 no longer gives.
- **A new case number instead of C129.** The three places that cite C129 for this rule would then
  point at a case that does not show it.
- **An exception for `applied` rows** (item 1 above). The code has none, and R11 already says that
  any other create on such a row refuses the file (new `v1:2163-2168`).
- **Leaving out the split the user writes.** Without it the text would be silent on a proposed
  split of which only the amounts are changed. The parser reads that as a create.

## Checks run

- **`engine/nox.sh gate` on the final text: exit 0**, 4676 tests passed, 15 deselected. All
  sessions passed: fmt, lint, types, test, licences, typos, docs. No document changed after that
  run. The sandbox needed `pypi.org` and `files.pythonhosted.org` allowed for it.
- **A scratch check of the production code, not part of the patch: 16 tests passed.** It lies in
  the worktree as `.pdca-scratch/scratch_typed_over.py`, uses the real commands on a real ledger,
  and shows:
  - The new C129 file gives an approved create to the typed account, clears the match and
    releases its claim. With the accounts as written, the same row is confirmed.
  - An account of the user's own typed over queues the row and keeps its match.
  - A part of a proposed split typed over gives a create. The split as written is confirmed.
  - The three outcomes of item 1 above, and a reapproval of an `unverified` row.
  - A new proposal makes the older file exit 3, so the accounts it is compared with cannot change
    under it.
  - A multi-currency account typed over exits 5 by the gate, as C250 says.
  - **The defect itself:** with iteration 7's rule put into `_decoded`, the C129 file confirms the
    match and drops the typed account.

  To run it again: `engine/nox.sh test-3.14 -- -o pythonpath=. -p no:cacheprovider -v
  .pdca-scratch/scratch_typed_over.py`
- **The decide table is complete.** A script (`.pdca-scratch/check_table.py`) matched all 2880
  combinations of its columns with the rows, and each has exactly one. Against iteration 7 only
  `confirm` with Edited `yes` changed.
- **`gitleaks stdin`** over the three final files: no leaks. I ran it by hand with the installed
  8.21.2, while the commit hook pins 8.30.1. The hook itself did not run. The other hook only
  forbids file names that the patch does not touch.
- **`git apply --check --cached`** of `patch.diff` on the base passes, and `git diff --check` is
  clean.
- No case or question number occurs twice, and every link is defined. The list of cases is that of
  iteration 7.

## Refuting the evidence

- **(a) Genuine red?** Only by search, since the patch changes no code. Gone from iteration 7's
  text: "or comes with an account typed over" (twice), "the review record its header names, and
  nothing else", and the two table rows with `create`, `confirm` and Edited `yes`. Gone from the
  base: "L4 is revised with it", "must be answered before D3", "does not have the exception yet",
  and in `rec` "text is to be revised". That shows removal, not that the new rules are right.
- **(b) Production path?** **No** for the patch: nothing in it runs. The scratch check does run
  the production code, but it passes with or without the patch.
- **(c) Fixture includes the fault?** The patch has no fixture. C129's new file and the scratch
  check do hold the failing element: a row whose review record has `held_match` with `search`, and
  an account typed over.

So C4-verify should report UNVERIFIABLE, as the brief expects, and the check is a human
reading: the first table above for this iteration, and the brief's checks (1) to (7) for the
whole. To repeat a search, join the lines first, since some phrases break across two:

```
git show 359bf05:docs/design/specs/review-file/v1.md | tr '\n' ' ' | tr -s ' ' | grep -oF "L4 is revised with it"
```

## Beyond the role's limits

- I read more than the brief: iteration 7's patch and its notes, and the parts of 0005, `ch5`,
  `rec`, `apply-in`, the code, its git history and the tests that this rule touches. I did not
  read iteration 7's check reviews or its `SUMMARY.md`.
- Near the end I wanted to read the brief's carry-forward block once more, and the session's
  permission check denied that command. I had read the whole brief before, worked from that
  reading, and did not fetch the block another way.
- One temporary file of mine lies outside the worktree: `/tmp/claude-1000/after-apply.diff`. The
  folder `.pdca-scratch` stays in the worktree. Cleanup is not mine to do.
