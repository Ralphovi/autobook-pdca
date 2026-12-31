# Build notes: issue 230 / written-split-on-possible-fx-leg

The issue is settled **the other way round from its title** (maintainer's ruling in the
brief): a split the user writes on a row the FX-leg gate only *queued* stays allowed. The
patch changes three documents and one test file, and nothing under `src/`.

Line numbers are those of the patched tree unless marked "base". The base is `18e9f26`,
which holds #128: `tests/test_fx_gate.py` exists, and `decide` runs the gate on the saved
postings (`src/autobook/pipeline/review_parser.py:962-965`).

## For you to decide at sign-off

1. **Are the mutations enough evidence?** C4-verify will exit 77 again, as the brief
   expects: there is no production change to revert. The mutation table below stands in.
2. **The ruling is not on the tracker.** #230 needs a comment that the pull request can link.
3. **#317 has to cover splits.** From #299 on, such a split takes two reviews. #317 is to
   make the second one propose it, but its text speaks only of a typed account.
4. **The patch goes past the brief's "one clause each" in `v1.md`.** Without that, the
   specification contradicts itself or the code. The extra places are "three results"
   (`v1.md:846`), *Edited* (`:793`), G3 (`:1018`), question 27 (`:2734`) and R10's note on
   `match_held` (`:1601`). Chapter 5 also has a new note (`:1941`). None of them adds an
   outcome beyond C342's.

## This round (4): the findings of round 3

1. **The overlap sentence in 0005 was too wide.** It called a "destination currency
   unknown" row FX-gated as soon as a candidate had a ground of its own. That holds only
   where this is the row's *only* ground for `m`: with another one the offer is `full`, and
   the parser accepts the split. The sentence now says so (`0005:3051-3054`), and a new
   test holds it (`tests/test_fx_gate.py:2260`).
2. **R10 described its exception wrongly.** It said `decide` refuses `a` wherever an entry
   may be the row's line. The code goes by the flag `match_held` alone, and a row queued as
   an "ambiguous match" does not have it. R10 now names the flag (`v1.md:1601-1605`). The
   new test at `:2282` books two entries.
   - The reviewer's wording, "exactly one entry", would be wrong as well. Two lines that
     each fit two entries are both held (#128's
     `test_a_held_row_that_fits_two_entries_in_the_end_still_waits`).
3. **A gap in today's code was not documented.** `review-file` shows no candidates before
   #299, so it offers `no_chosen_match` on every row. A row that 0005 now calls FX-gated
   only for its candidates can therefore still take a split, if it has several of them.
   With one, `match_held` refuses the `a`. Chapter 5 says so (`:1941-1945`).
4. **Question 27** (the minor remark) uses the reviewer's wording, "other than for an
   account typed over".

One word differs from the brief: 0005 says "the **proposed account** may be wrong", not "the
guess". A deciding rule can also lead to "destination currency unknown", and §7 does not
call that a guess.

## What changed

| Where | Change | Source |
|---|---|---|
| `0005:3045-3056` | "FX-gated row" defined after §12's example | §8.2 (base `:1552-1569`), §7 (below) |
| `v1.md:1593-1599` | R10: the rule replaces "is open" (base `:1579-1581`) | 0005 §12 |
| `v1.md:1601-1605` | R10: `match_held`, as built | `review_parser.py:959`, `disposition.py:527-533` |
| `v1.md:689` | R3: one clause for a row without `shown` | base `0005:1237-1241` |
| `v1.md:846`, `:852-862` | L1: a third result that refuses no file, and how it is recorded | same |
| `v1.md:793`, `:1018` | *Edited* and G3 follow L1 | same |
| `v1.md:2561` | C342 is normative for the queued row | below |
| `v1.md:2734`, `:2851`, `:2917` | question 27; question 50 withdrawn and out of the introduction | 0005 §12 |
| ch. 5 `:1830`, `:1894`, `:1941` | 50 off the list; the split bullet; the gap before #299 | v1 R10, `review_file.py:779-822` |
| `tests/test_fx_gate.py:2105-2294` | the guard tests; helpers at `:203-294` | |

C342's four outcomes and what stands behind each (0005 on the base):

| The saved split | Outcome | Source |
|---|---|---|
| two expense parts, nothing shown | approved create | a wrong guess "stays in review for the user to correct" (`:1295-1296`); the gate holds neither part |
| the same, a candidate shown | kept, not approved | R3 (`v1.md:672-692`) |
| one part to `Waehrungskonto` | exit 5 | "An account the user typed over that the gate would put out of scope aborts the parse" (`:1269-1270`) |
| one part to an account without a currency | kept, not approved | "queues the row with the edit preserved" (`:1237-1241`) |

## Evidence

- **`nox -s gate` passes** on the final patch: 4174 tests passed, 15 deselected; fmt, lint,
  types, licences, typos and docs passed; 231 relative links, 0 broken. `pypi.org` and
  `files.pythonhosted.org` were allowed for it.
- **The documents are red on the base.** `grep -c "question 50"` on `v1.md` gives 2 on the
  base and 0 now. "An FX-gated row is" occurs 0 times in 0005 on the base and once now.
- `git diff --check` is clean, and `patch.diff` applies to the base.
- **Commit hooks:** I made no commit, so they did not run. I ran the scanner's command
  (`gitleaks stdin`) on the four files: no leaks. That was gitleaks 8.21.2; the hook pins
  8.30.1. No file matches the machine-local-files check.

### Mutations

The guard tests pass without the document change, as the brief expects. To show that they
can fail, I changed `src/` one place at a time and ran

    nox -R -s test-3.14 -- tests/test_fx_gate.py -q --tb=no -rf -p no:cacheprovider \
      -k "gate_queued_is_approved or two_currencies_refuses_the_file \
          or possible_fx_leg_approves_nothing or shown_candidate_is_kept \
          or takes_no_split_of_the_users or another_ground_for_a_match \
          or waits_for_its_entry_is_refused or fits_several_entries_is_approved"

Unchanged: `13 passed, 263 deselected`. Each file was put back after its run; `git diff --stat -- src` is
empty. The letters a to e are the brief's. **f** is the row with another ground for `m`,
**g** the row with several entries, **h** the row with `match_held`.

| | Change | Output | Failed |
|---|---|---|---|
| 1 | `review_parser.py:93`: `_WRITABLE = ()` | 11 failed, 2 passed | all but e |
| 2 | `:962`: `if postings:` → `if False:` (gate skipped) | 3 failed, 10 passed | b (2), c |
| 3 | `:950`: `searches_changed` forced to false | 1 failed, 12 passed | d |
| 4 | `:93`: `"no_create", "fx_confirmation"` added | 2 failed, 11 passed | e (2) |
| 5 | `:959`: `if row.match_held:` → `if False:` | 1 failed, 12 passed | h |
| 6 | `_decision`: a written split refused where the recorded gate result is "destination currency unknown" | 5 failed, 8 passed | a, b and g on that row; f (2) |
| 7 | `review_file.py:366`, `_offer`: `fx_confirmation` for `fx_ground` with an `fx_offered` candidate | 1 failed, 12 passed | d |
| 8 | the same place: `fx_confirmation` for an `fx_offered` candidate, also beside another ground | 2 failed, 11 passed | f (2) |
| 9 | `decide.py:111`: `held` also true for the reason "ambiguous match" | 2 failed, 11 passed | g (2) |

Mutation 8 is the gap of finding 1. Without this round's tests it survives all 599 tests of
`test_fx_gate.py`, `test_decide.py`, `test_review_file.py` and `test_propose_classify.py`.
Mutation 9 was caught there by one older test only, on a row the gate does not hold.

### The three questions

- **(a) Genuine red?** Not by reverting the patch: it changes no behaviour, so the tests
  stay green then. Each test does go red when the behaviour it guards is taken away (table).
- **(b) Production path?** Yes. b, c, g and h run `propose`, `review-file` and `decide`
  through `cli.main`. a and e save through `decide` a file the production renderer wrote. d
  and f stop at the production parser, on facts from `decide.load_facts` and the real ledger
  reader, because `decide` records no file with a candidate line before #299
  (`decide.py:715`).
  - Limit: in a, d, e and f the test supplies the candidate and the row's grounds, since
    `review-file` cannot yet. So they do not show that `review-file` sets them.
- **(c) Fixture includes the fault?** Yes. Every test first asserts the disposition, the
  reason and, on queued rows, the leg or offer that staging or the review really holds. M's
  `open` allows EUR and GBP, so only the gate can refuse a part there, and b checks for the
  gate's own reason.

## Points to know

- **b names a line:** the row's line, not the part's. C342 says "at the line of `KHPV4Y`".
- **An older test overlaps.** #128's `test_a_split_the_user_writes_is_gated_too` (`:2090`)
  has the outcomes of b and c for a row the gate had *not* queued. I kept b and c, because
  here the review has already shown a gate result.
- **Not every test starts from "possible FX leg"**, as the brief asks. a, b and g also run on
  a "destination currency unknown" row (round 2), and e and f are about such rows.
- **g has to change with #299.** Its split is approved today because no review shows the
  entries. Once one does, R3 leaves the row pending.
- **Chapter 5's new note has no test.** A guard would pin a gap that #299 closes. I checked it
  with a probe on rows proposed to an expense account and to one without a currency: with
  two entries into M, the split was approved; with one, exit 5.
- **The brief's open question 2 is partly out of date.** Since #128 built `match_held`,
  `decide` refuses a create beside one dropped match. It still holds for several candidates.
- `write_split` now replaces posting lines the row already showed, because `propose` stores
  the account of an `out_of_scope` row as a split. Other rows are unaffected.

## Ruled out

- **A refusal in the parser**, as the title asks: against the ruling.
- **Leaving `match_held` out of R10**: then "MUST accept" is false for such a row, which was
  a finding of round 1.
- **Changing the comment on `_WRITABLE`** (`review_parser.py:91`): `src/` is out of scope, and
  "not FX-gated" is right under the new definition.
- **A new case ID**: the ranges are reserved (#292, #293, #294, #303).

## Seen on the way, not changed (out of scope)

- `v1.md:1722`, `:1903` and question 41 still say that `review-file` writes no `FX gate:`
  comment. It does since #128 (`tests/test_fx_gate.py:423`).
- R4's table (`v1.md:813`) makes a row that L1 leaves out `pending`, without its approval. As
  built, an approved row stays approved (ch. 5 `:1910`, `decide.py:247-248`).
- Round 3's notes warned that lane 1's gate log in the shared `$TMPDIR` may hold output of
  this bundle. I kept this round's logs in the worktree; the warning still stands for that
  older log.

## For the commit and the pull request

Both say in their first lines that the issue is settled the other way round from its title,
and why.
