# Build notes: issue 230 / written-split-on-possible-fx-leg

The issue is settled **the other way round from its title** (maintainer's ruling in the
brief): a split the user writes on a row the FX-leg gate only *queued* stays allowed. The
patch changes documents and guard tests only, nothing under `src/`.

Line numbers are those of the patched tree unless marked "base". Base is worktree HEAD
`18e9f26`, which holds #128: `tests/test_fx_gate.py` exists and `decide` runs the gate on
the saved postings (`src/autobook/pipeline/review_parser.py`, `_decision` calling `_gate`).

## This round (3): the findings of round 2

The patch is round 2's plus the following.

1. **G3 contradicted the new meaning of *Edited*** (`v1.md:1017-1020`). G3 said Edited is
   `no` for a typed-over `a` that changes no search. It now says `yes` "where the edit
   changes them or L1 queues the row for it", as `v1.md:793` does. This is what `decide`
   does: `unshown_currency` gives the outcome `typed_over` (`src/autobook/pipeline/decide.py:299`),
   which keeps a `search` match of a `pending` row. I then searched `v1.md`, ch. 5 and
   ch. 6 for the other places that speak of typed-over accounts, unchanged searches or
   L1's results, and found no further contradiction.
2. **No test accepted a split on a "destination currency unknown" row.** Tests a and b now
   run on both kinds of queued row (`tests/test_fx_gate.py:2148`, `:2164`).
3. **Nothing held 'A "possible FX leg" never becomes one that way'** (`0005:3053`). The
   candidate in test d is now `fx_offered`, and the test asserts that the recorded offer is
   `full` (`tests/test_fx_gate.py:2198`).
4. **C4-verify exits 77.** Nothing to build: the brief forbids a production hunk, so there
   is nothing to revert. The mutations below are the evidence. Whether they are enough is
   the human's call at sign-off.

## What changed

| Where | Change | Source |
|---|---|---|
| `0005:3045` | "FX-gated row" defined after the example in §12: `out_of_scope`, or `m` only on a candidate's own ground. The candidate's ground wins. The reason is given in one sentence; what follows is left to §7. | base `0005:1237-1243`, `:1269`, `:1295-1297`; form as §8.2 `:1557-1569` |
| `v1.md:1593` | R10: the rule replaces "is open". It is a paragraph after the list, since it qualifies the whole list. | 0005 §12 |
| `v1.md:689` | R3: no `shown` means `a` as usual, "unless L1 queues the row for the account typed over". | base `0005:1237-1243` |
| `v1.md:846`, `:852` | L1: a third result that refuses no file, and how it is recorded. | same |
| `v1.md:793`, `:1018` | *Edited* (R4) and G3: `yes` also where L1 queues the row for an account typed over. | same |
| `v1.md:2559` | C342 is normative for the queued row, with the four outcomes. | 0005 §7 |
| `v1.md:2728` | Question 27 now covers only the L1 results with nothing typed over. | follows from L1 |
| `v1.md:2849`, `:2915` | Question 50 withdrawn, and out of the introduction. | 0005 §12 |
| ch. 5 `:1830`, `:1894` | 50 is gone from the list; the split bullet names the queued row. | v1 R10 |
| `tests/test_fx_gate.py:2108-2270` | Guard tests a to e, and one for `match_held`. Helpers at `:203-300`. | |

**For the sign-off: this goes past the brief's "one clause each".** The brief allows one
clause in R3 and one in L1. For `v1.md` not to contradict itself, four more places needed a
few words: "three results" above L1, *Edited*, G3 and question 27. None of them adds an
outcome beyond C342's.

Kept from round 1: R10 names the exception for `match_held` ("as built", #299), because
the parser refuses every `a` on such a row; and L1's third result is recorded as R3's *A
destination typed over*, not as a create.

## Evidence

- `nox -s gate`: success (exit 0) on the final patch: 4170 tests passed, 15 deselected; fmt,
  lint, types, licences, typos and docs passed. `docs_links`: 231 relative links, 0 broken.
  `git diff --check` is clean.
- That is the second gate run. I logged the first to `$TMPDIR/gate.log`, and `$TMPDIR` is
  shared between lanes: the log held output of lane 1 (`autobook.pdca-wt-l1`) mixed with
  mine, so I dropped it as evidence. **If lane 1 kept its gate log at that path, that log is
  damaged too**, and its run should be read from its own terminal output or repeated.
- `grep -rn "question 50" docs/`: no line. On the base it found C342 and R10.
- The nox runs had `pypi.org` and `files.pythonhosted.org` allowed in the sandbox.
- **Not run:** the target's pre-commit hooks (gitleaks and the machine-local-files check).
  They are activated per clone, and I made no commit.

### Mutations

The guard tests are green without the document change, as the brief expects. That they can
fail is shown by changing `src/`, one change at a time, and running

    nox -R -s test-3.14 -- tests/test_fx_gate.py -q -k "<the guard tests>"

There are nine cases. Each file was restored after its run; `git diff --stat -- src` is empty.

| Change | Failed | Passed |
|---|---|---|
| `_WRITABLE = ()` | a (2), b (2), c, d, `match_held` | 2 |
| `if postings:` before `_gate` made `if False:` | b (2), c | 6 |
| `searches_changed` forced to `False` | d | 8 |
| `no_create`, `fx_confirmation` added to `_WRITABLE` | e (2) | 7 |
| `if row.match_held:` made `if False:` | the `match_held` test | 8 |
| a written split refused where the recorded gate result is "destination currency unknown" | a and b, case `unknown` | 7 |
| `_offer` returns `fx_confirmation` for `fx_ground` with an `fx_offered` candidate | d | 8 |

The last two are the adversary's mutations that survived round 2.

### The three questions

- **(a) Genuine red?** Not by reverting the patch: it changes no behaviour, so the tests
  stay green then. They go red when the behaviour they guard is taken away, as the table
  shows. The document half is red on the base by reading.
- **(b) Production path?** Yes. b, c and the `match_held` test run `propose`, `review-file`
  and `decide` through `cli.main`. a and e save through `decide` a file the production
  renderer wrote. d calls the production parser on facts from `decide.load_facts` and the
  real ledger reader, because `decide` records no file with a candidate line until #299.
  In a, d and e the test supplies `fx_ground`, `fx_offered` and the candidates, so these
  tests do not show that `review-file` sets them.
- **(c) Fixture includes the fault?** Yes. Staging is first asserted to hold the row as
  `queue` with its reason and leg. M's `open` allows EUR and GBP, so only the gate can
  refuse a part there; b checks for the gate's own reason.

## Points to know

- **Not every test starts from "possible FX leg", as the brief says.** a and b also run on
  a "destination currency unknown" row (finding 2), and e is about rows that are not a
  possible FX leg. Each asserts the state it starts from.
- **b names a line:** the row's line, not the part's. C342 says "at the line of `KHPV4Y`".
- `test_a_split_the_user_writes_is_gated_too` (#128) has the outcomes of b and c for a row
  the gate had *not* queued. b and c are kept because the queued row is what this issue is
  about: there the review already showed a gate result.
- In C342's second outcome the row has a candidate. As built, `propose` would set
  `match_held` for a single candidate and `decide` would refuse the `a`. C342 is a renderer
  fixture, and d holds that outcome at the parser. R10 names the exception.
- `write_split` now replaces posting lines the row showed, because `propose` stores the
  account of an `out_of_scope` row as a split. Rows without such lines are unaffected.

## Ruled out

- **A refusal in the parser**, as the title asks: against the ruling.
- **Changing the comment on `_WRITABLE`** ("not FX-gated"): `src/` is out of scope, and the
  comment is right under the new definition.
- **A new case ID**, also for G3's clause: the ranges are reserved (#292, #293, #294, #303).

## Open for the human (from the brief)

- The ruling is not on the tracker. #230 needs a comment that the pull request can link.
- From #299 on, such a split takes two reviews. #317 has to cover splits as well.
- The commit and the pull request say in their first lines that the issue is settled the
  other way round from its title, and why.
