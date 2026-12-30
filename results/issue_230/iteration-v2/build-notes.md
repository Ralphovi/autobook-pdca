# Build notes: issue 230 / written-split-on-possible-fx-leg

The issue is settled **the other way round from its title** (maintainer's ruling in the
brief): a split the user writes on a row the FX-leg gate only *queued* stays allowed. The
patch changes documents and guard tests only, nothing under `src/`.

Line numbers are those of the patched tree. "Base" is worktree HEAD `18e9f26`, which holds
#128: `tests/test_fx_gate.py` exists and `decide` runs the gate on the saved postings
(`src/autobook/pipeline/review_parser.py`, `_decision` calling `_gate`).

## What changed

| Where | Change | Source |
|---|---|---|
| `0005:3045` | "FX-gated row" defined after the example in §12: `out_of_scope`, or `m` only on a candidate's own ground. The candidate's ground wins. The reason is given in one sentence; what follows is left to §7. | base `0005:1237-1243`, `:1269`, `:1295-1297`; form as §8.2 `:1557-1569` |
| `v1.md:1592` | R10: the rule replaces "is open". It is a paragraph after the list, since it qualifies the whole list. | 0005 §12 |
| `v1.md:689` | R3: no `shown` means `a` as usual, "unless L1 queues the row for the account typed over". | base `0005:1237-1243` |
| `v1.md:846`, `:852` | L1: a third result that refuses no file, and how it is recorded. | same |
| `v1.md:793` | R4, column *Edited*: `yes` also where L1 queues the row for an account typed over. | same |
| `v1.md:2558` | C342 is normative for the queued row, with the four outcomes. | 0005 §7 |
| `v1.md:2731` | Question 27: its sentence now covers only the L1 results with nothing typed over. | follows from L1 |
| `v1.md:2848`, `:2914` | Question 50 withdrawn, and out of the introduction. | 0005 §12 |
| ch. 5 `:1830`, `:1894` | 50 is gone from the list; the split bullet names the queued row. | v1 R10 |
| `tests/test_fx_gate.py:2099-2231` | Guard tests a to e, and one more (below). Helpers at `:203-289`. | |

## The two findings carried forward from round 1

1. **"the parser MUST accept such a split" was false with `match_held`.** The parser refuses
   every `a` on such a row, whatever the account (`review_parser.py`, `if row.match_held`;
   ch. 5, the gate table). R10 now states this as an exception, says that it bars the `a`
   and not the split, and marks it "as built", with links to ch. 5 and #299. MUST accept is
   also limited to "where the conditions above hold". One test more than the brief lists
   holds the exception: `test_a_split_on_a_row_that_waits_for_its_entry_is_refused` (`a`
   refused; the same split at `?` accepted). #299 may have to change it.
2. **L1's third result went to the wrong recording rule.** L1 sent all its results to the
   table's `create` rows, whose L1 clause says "no saved destination" and clears the match.
   For "destination currency unknown" from an edit, 0005 §7 keeps the edit, and `decide`
   does that (outcome `typed_over`: `human_correction` kept, a `search` match kept). L1 now
   sends only the first two results to the rows with Edited `no`, and the third to those
   with Edited `yes`.

**For the sign-off: this goes past the brief's "one clause each".** The brief allows one
clause in R3 and one in L1. To say finding 2 without a contradiction inside `v1.md`, three
more places needed a few words: "three results" above L1, the definition of *Edited*, and
question 27. Without them *Edited* would still say `no` for a row without `shown`. None of
them adds an outcome beyond C342's.

## Evidence

- `nox -s gate`: success. 4168 tests passed, 15 deselected; fmt, lint, types, licences,
  typos and docs passed. `docs_links`: 231 relative links, 0 broken. I checked the new
  anchor by hand: ch. 5 has one heading `### Review file` (`:1738`).
- `grep -rn "question 50" docs/`: no line. On the base it found C342 and R10.
- The first gate run in the sandbox failed because PyPI was blocked (`hatchling`). The runs
  reported here had `pypi.org` and `files.pythonhosted.org` allowed.
- **Not run:** the target's pre-commit hooks (gitleaks and the machine-local-files check).
  They are activated per clone, and I made no commit.

### Mutations

The guard tests are green without the document change, as the brief expects, so C4-verify
should report UNVERIFIABLE (77). That they can fail is shown by changing
`src/autobook/pipeline/review_parser.py`, one change at a time, and running

    nox -R -s test-3.14 -- tests/test_fx_gate.py -q -k "<the seven new tests>"

The file was restored after the runs; `git diff --stat -- src` is empty.

| Change | Failed | Passed |
|---|---|---|
| `_WRITABLE = ()` | a, b, c, d, `match_held` | e (both) |
| `if postings:` before `_gate` made `if False:` | b, c | 5 |
| `searches_changed` forced to `False` | d | 6 |
| `no_create`, `fx_confirmation` added to `_WRITABLE` | e (both) | 5 |
| `if row.match_held:` made `if False:` | the `match_held` test | 6 |

### The three questions

- **(a) Genuine red?** Not by reverting the patch: it changes no behaviour, so the tests
  stay green then. They do go red when the behaviour they guard is taken away, as the table
  shows. The document half is red on the base by reading.
- **(b) Production path?** Yes. b, c and the `match_held` test run `propose`, `review-file`
  and `decide` through `cli.main`. a and e save through `decide` a file the production
  renderer wrote. d calls the production parser on facts from `decide.load_facts` and the
  real ledger reader, because `decide` records no file with a candidate line until #299.
- **(c) Fixture includes the fault?** Yes. In a to d and the `match_held` test, staging is
  first asserted to hold the row as `queue`, "possible FX leg", with the leg on M ("two
  currencies"). M's `open` allows EUR and GBP, so only the gate can refuse a part there;
  b checks for the gate's own reason.

## Points to know

- **Test e does not start from "possible FX leg".** The brief says every test asserts that
  first, but e is about rows that are *not* that: one `out_of_scope`, one queued with
  "destination currency unknown". It asserts those states instead.
- **b names a line:** the row's line, not the part's. C342 says "at the line of `KHPV4Y`".
- `test_a_split_the_user_writes_is_gated_too` (#128) has the outcomes of b and c for a row
  the gate had *not* queued. b and c are kept because the queued row is what this issue is
  about: there the review already showed a gate result for M.
- In C342's second outcome the row has a candidate. As built, `propose` would set
  `match_held` for a single candidate and `decide` would refuse the `a`. C342 is a renderer
  fixture, and d holds that outcome at the parser. R10 names the exception.
- `write_split` now replaces posting lines the row showed, because `propose` stores the
  account of an `out_of_scope` row as a split. Rows without such lines are unaffected.

## Ruled out

- **A refusal in the parser**, as the title asks: against the ruling.
- **Changing the comment on `_WRITABLE`** ("not FX-gated"): `src/` is out of scope, and the
  comment is right under the new definition.
- **A new case ID:** the ranges are reserved (#292, #293, #294, #303).

## Open for the human (from the brief)

- The ruling is not on the tracker. #230 needs a comment that the pull request can link.
- From #299 on, such a split takes two reviews. #317 has to cover splits as well.
- The commit and the pull request say in their first lines that the issue is settled the
  other way round from its title, and why.
