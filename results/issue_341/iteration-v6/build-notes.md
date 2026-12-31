# Build notes: issue_341, review-file-spec-open-rules (iteration 6)

`patch.diff` changes three documents and no code. There is no test file, as the brief says
("Test file: none"). Base: `359bf05`. `v1` has G1 "withdrawn" and `rec` has R6, so the brief's
stop condition does not apply.

- `v1` is `docs/design/specs/review-file/v1.md`, `rec` is
  `docs/design/specs/recovery/v1.md`, `ch5` is
  `docs/design/architecture/05-building-block-view.md`, `0005` is
  `docs/design/proposals/draft/0005-beancount-ledger.md`.
- "New" line numbers are those after the patch, all others those of the base.

## What this iteration changed

I started from `iteration-v5/patch.diff` and edited `v1` only, for the two defects. `ch5` and
`rec` are as in iteration 5. `ch5` already had the gate before the currency check (`ch5:2100`).

| Defect | Place (new `v1` lines) | Edit |
|---|---|---|
| 1. The FX-leg gate belongs to the parse | R4, step 5 (`:779-787`) | Three checks that need the ledger, in this order: the account column, the gate on the saved postings, the accounts a create books to. The seven steps keep their order |
| | "Stage 2 judges …" (`:799-805`), *Live checks* (`:909-913`) | All of L1 is made in step 5 |
| | L1 (`:924-927`) | The gate comes first, and the account checks do not judge a row it leaves out |
| | R13, step 5 (`:2291-2294`) and the paragraph after the list (`:2298-2303`) | The same order. The gate runs on a row marked `a`, as in `ch5:2090-2091` |
| | Question 65 (`:3570-3572`) | The sentence on the FX-leg gate is gone. The missing version gate stays |
| | C250 (`:2998`) | A fourth file: stale tuple, account typed over to a source account open for EUR and GBP. Exit 5 |
| | C255 (`:3003`), new | Current tuple, untouched EUR row, its destination's `open` changed to USD alone. The row is left out and reported, and the rest of the file is recorded |
| 2. C253's reason reached `pending` rows | C253 (`:3001`) | Still `no_chosen_match`. The reason now holds for an `unverified` create only |
| | Question 63 (`:3561-3566`) | Only the `unverified` create is behind (#38). The `pending` row is called right |

The code already does what defect 1 asks. `_gate` returns a changed result first
(`src/autobook/pipeline/review_parser.py:926-927`) and then refuses an excluded leg (`:929`).
The account check runs only where the gate left nothing out (`:973-977`). Two existing tests
show it: `tests/test_fx_gate.py:2003` (typed over to a two-currency source account, among
others: refused) and `:2341`, case `fx-leg` (the `open` changed to another currency alone: that
row is left, the other one recorded).

I also edited three places you did not name. Each follows from one of the defects:

- **R4, *The offer of an `unverified` create*** (`:1342-1345`), two sentences. R4 gives such a
  row the first of items 2 to 4 of *Offer* that applies, and by those C253 would get `full`. So
  the limited reason has to stand in the rule too, not only in the case. *Offer* is unchanged.
- **R13, *The message*** (`:2312`): the row line also stands for a posting the gate excludes.
  Until now "what R4 refuses in stage 2" covered that. C342 and the code give the row line.
- C255 is named in the decide table (`:881`) and in the ranges of *Conformance*
  (`:2350-2354`).

## Read these at sign-off

1. **`v1` and the code differ on a left-out row that was `approved`.** The decide table (new
   `:881`) and question 27 (new `:3224-3232`) make it `pending` with no approval. The code leaves
   it approved unless the file books other postings
   (`src/autobook/pipeline/decide.py:440-441`, `:450-455`), and `ch5:2100` says the same. The
   difference is in the base, and no question records it. I left it alone, since it is part of
   neither defect. C255 uses a `pending` row, where both agree. It needs a decision before #344.
2. **0005 §12 reads differently from your ruling on `pending` rows** (`0005:3106-3110`). It has
   rows with "destination currency unknown" that take `m` "only because of a candidate's own
   ground", and calls only a "possible FX leg" "a ground of the row itself". `v1` follows your
   ruling (`full`), and nothing in `v1` records the difference.
3. **`decide --check` still takes the writer lock** (step 2), so it exits 4 while another run
   holds it. 0005 §10.6 makes no exception for it. R4 does not say how far `--check` goes after
   step 4: 0005 §4.2 says it "parses only" (`0005:247`), while the code does everything but the
   write (`src/autobook/pipeline/decide.py:1017-1021`, `ch5:2033`). Unchanged since iteration 5.
4. **Criterion 4 says "as v1's choice".** The carry-forward of iteration 4 replaced that, and the
   text follows the carry-forward.

The three points you confirmed are untouched: the parse before the version gate, with the place
of the loading errors left open; C251 and question 52; question 66.

Choices of earlier iterations that the brief did not spell out, unchanged:

- R11 calls the booked account of an `unverified` create "the staged account" (new
  `v1:2111-2117`).
- `review-file` exits 1 "where it has no row to list" (new `v1:2259`, C333). The old "no row is
  pending" contradicted E4.
- Two example wordings in R12 now match the code. C329 and C330 lost the example hint.
- `v1`'s table of what it builds on names `rec` (new `v1:72`).
- Question 57, and the paragraph on it in question 58, still say "for a follow-up before #299".
  The brief leaves both to #342.

New numbers in the whole patch: cases C248 to C255, questions 62 to 66.

## Changes by criterion

| # | Base lines | What |
|---|---|---|
| 1 | `v1:902-921`, `:1452`, `:2828-2829`, `:3239-3246` | L4 (new `:933-976`), R5's sentence (new `:1560-1562`), C195, C196, question 52; new C251 |
| 2 | `v1:818`, after `:1254`, `:1996-1998` | R4, *The stored destination* (new `:1306-1361`); C248, C252 to C254, question 66. Pointers at `:101`, `:200`, `:471`, `:1554`, `:1582`, `:2045` |
| 3 | `v1:2092-2118`, `:3163-3164`, `:3210-3225` | The hint's form is free, the length hazard stays in R12 (new `:2224-2228`), questions 44 to 49 are withdrawn |
| 4 | `v1:758-774`, `:875-878`, `:887-893`, `:2150`, `:2168-2169`, `:2174-2178`, `:2187-2191`, `:3465-3477` | Seven steps (new `:764-805`), L1 and R13 to match; the *Left open* item is gone; C249 (#38), C250 (#46), C255 |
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

- **The limited reason in C253 alone.** The case would then contradict the rule it tests.
- **Naming the unknown currency in *Offer*.** You asked for no change there.
- **A separate case for the stale tuple.** C250 already has the stale review and a file with a
  closed account, so both checks inside the parse now stand side by side.

The alternatives for the stored destination are in `iteration-v4/build-notes.md`, *Ruled out*.

## Checks run

- `engine/nox.sh gate` on the final text: exit 0, 4676 tests passed, 15 deselected. All
  sessions passed: fmt, lint, types, test, licences, typos, docs. The diff had the same SHA-256
  before and after the run, and `patch.diff` has it too (`bb8d3850…`).
- `gitleaks stdin` over the three final files: no leaks. I ran it by hand with the installed
  8.21.2, while the commit hook pins 8.30.1. The hook itself did not run. The other hook only
  forbids file names that the patch does not touch.
- `git apply --check --cached` of `patch.diff` on the base: passes.
- A line-by-line comparison with iteration 5's text shows changes only in the places listed
  above.
- No case or question number occurs twice, every link is defined, and no new case number was in
  use in the base.

## Refuting the evidence

- **(a) Genuine red?** Only by search. These phrases are in the base once each and nowhere in
  the patched text: "L4 is revised with it", "must be answered before D3", "does not have the
  exception yet" (`v1`) and "text is to be revised" (`rec`). For this iteration, "And the FX-leg
  gate refuses a file inside the parse" and "with this result the gate excludes no posting" were
  in iteration 5's text once each and are gone. That shows removal, not that the new rules are
  right.
- **(b) Production path?** **No.** The patch changes no code, and no test was written for the new
  cases. The two tests named above run the production code in the situations of defect 1, but
  they pass with or without this patch.
- **(c) Fixture includes the fault?** There is no fixture. The case texts do hold the failing
  element: a stale tuple together with an excluded account (C250), a changed `open` that also
  bars the currency (C255), an unknown currency together with a match candidate (C253).

So C4-verify should report UNVERIFIABLE, as the brief expects, and the check is a human
reading: the first table above for this iteration, and the brief's checks (1) to (7) for the
whole. To repeat the search, join the lines first, since some phrases break across two:

```
git show 359bf05:docs/design/specs/review-file/v1.md | tr '\n' ' ' | tr -s ' ' | grep -oF "L4 is revised with it"
```

## Beyond the role's limits

- I read more than the brief: iteration 5's patch and notes, and the parts of 0005, `ch5`,
  `rec`, the code and the tests that the two defects touch.
- I made an empty folder, `.pdca-scratch`, in the worktree and left it there, since cleanup is
  not mine to do. It is not in the patch.
