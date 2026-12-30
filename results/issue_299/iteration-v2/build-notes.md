# issue_299: candidate lines and chosen match (build notes, iteration 2)

Base: `62a292a`. `path:line` refers to the tree with `patch.diff` applied. Nothing is committed
or pushed.

**Input.** I read `iteration-v1/`: its `patch.diff`, `build-notes.md` and `check-*.md`. The
carry-forward cites lines that exist only there and cuts several findings short. No finding
rejected the approach, so this patch is that one with the defects fixed. I did not build from
`deferred-findings.json`.

**First checks of the brief:** the base's `propose` writes `matched_entry` and proposes a row
again from its `human_correction`; `v1.md` holds C227 and C230.

## The carry-forward, point by point

| Finding | What changed | Test (`tests/test_review_candidates.py`) |
|---|---|---|
| A saved review that omits a held-match row lost its approval (C32) | `_omitted` returned the match without its approval, and `_plan` wrote null. It now carries the approval (`review_parser.py:1002-1016`) | `:1153`; `:1168` guards the pre-marked row, which is withdrawn |
| `decide` refused a legal `m` or confirming `a` because of an unrelated duplicate | `correlator.taken` (`:818`), used at `decide.py:892`, judges only the entry being taken | `:733` (M), `:749` (A), `:1140` |
| Criterion 8 only partly tested | the code was right | `:854` (create over a lost match), `:873` (`s` and `x`, `search` and `chosen`) |
| Two parts of G2's ledger check untested | the code was right | `:704` ("no longer fits the line"), `:719` (claimed by hash, has gained an ID since) |
| Three rules of what is shown untested | the code was right | `:564` (split, summed per account), `:546` (validated claim), `:925` (copy outside the window) |
| "already in the ledger" said of a lost match | a lost match has its own comment, to run `autobook propose` (`review_file.py:134`, `:1234`) | `:838`; `:476` keeps the old one for an entry that is there |
| An entry booked after `propose` got no warning | new comment (`review_file.py:140`, `:644`); the help text says when `a` confirms and when it creates (`cli.py:140`) | `:326`, `:351`, and the M cases `:407`, `:594` |

From the other two reports:

- **Threat model** (T2 FAIL): the review record keeps no narration, and the checks of claims
  and entries against the ledger are no longer listed as unbuilt.
- **An entry the file cannot show** is now named as the cause (`review_file.py:1254`), test
  `:1244`. It still ends the whole review: leaving it out would bind an approval to less than
  the ledger holds.

## Choices in the fixes

- **A claim by content hash.** G2 asks that no other row claims the entry. A claim holds the
  entry's identity, or the hash it had before it gained an `autobook-id`. So a hash claim is on
  this entry only if no entry still has that hash as its identity. Refusing on any equal hash is
  one condition shorter, but it refuses a held match standing beside a like entry that is another
  row's, with a false reason (test `:1140`).
- **When the new comment appears.** On a row without a match, with an `m` line whose entry no
  other row claims, unless the queue reason or the `match_held` comment tells of the entry.
  `correlator.tells_of_entry` (`:745`) decides that from the fixed reason texts. For this, four
  constants moved from `disposition.py` to `correlator.py`, texts unchanged, because importing
  `disposition` would pull numpy into `review-file`.
- **Refusing the `a` instead of warning.** Not done: criterion 2 and 0005 §8.2 want a create
  over shown entries to be accepted.

## Please judge these at sign-off

1. **The interim "already in the ledger" comment stays in one case:** the matched entry is in
   the ledger and no `m` line shows it (the bookmark accounts for it, or it no longer fits). The
   brief says the candidate line replaces the comment; here there is no line. Without it nothing
   warns that an expense typed over and `a` books twice.
2. **No comment where another row claims every matching entry.** The row then looks like any
   proposal with an entry under it. That is the second payment of the brief's open question 4,
   and "may be this line" would be wrong there.
3. **The held-row comment of #128 changed** (`review_file.py:634`): it names `m` where `m`
   confirms the entry. The brief did not ask for this.
4. **Own-account edits take another `propose`** (criterion 10), since every review now records
   what it searched. This is the largest change for existing flows.
5. **`review-file` loads the ledger inside `BEGIN IMMEDIATE`**, as `propose` does, so a slow
   ledger holds the store lock.
6. **Very many candidates** count towards the 4 MiB limit, and the review is then refused. The
   security review measured this at about 250 equal lines beside 250 equal entries.

## Changes to existing tests

As in iteration 1, none added:

- Tests that run `review-file` with pending rows get a configuration and a ledger.
- Assertions on the interim comment now assert the candidate line.
- **`before_searches`** (`test_propose_classify.py`) empties a review's `baselines`, to model a
  review written before this change. Gate and typed-over tests that need an own-account edit
  approved at once use it, so they no longer cover the reviews written today. Look at this most
  closely.
- `test_propose_typed_over.py`: `searched()`, which faked the record with SQL, is gone, and
  `approved_at_once` now expects `pending`.

## Ruled out

- **`decide` searching again to build the approved set**: it would bind entries nobody saw.
- **`propose` staging the candidates**: stale after any edit of the ledger (C222, C225).

## Refuting the test

**(a) Genuine red?** Yes. With every tracked change reverted and only the new module kept:
**73 failed, 5 passed**. With the patch restored (same sha256): **78 passed**. The five that pass
on the base are guards: criterion 13, the two empty-queue cases, the kept "already in the
ledger" comment, and the pre-marked row left out.

Each new rule was also reverted alone. All 16 mutants fail the module: the seven that survived
in iteration 1, plus nine for the fixes and the new comments.

**(b) Production path?** Yes: `autobook.cli.main` with the real Beancount loader and the real
SQLite store, nothing of Autobook mocked. SQL sets what no command writes:

- `proposed_account` for G3 (the brief asks for it);
- another row's later claim, and an `applied` row with its hash;
- criterion 12's approved row, whose review the production renderer writes, since `review-file`
  lists no approved row.

Criterion 13 calls the renderer for its comparison. The fixture links the default configuration
path, because the base has no `--config` on `review-file`; adapted existing tests pass the flag.

**(c) Fixture includes the fault?** Yes. The ledger holds the second candidates, copies, claimed
and bookmarked entries, and entries are edited, deleted, copied, given an ID or bookmarked
**after** the review was written.

## Checks run

`nox -s gate` on the final tree: `fmt`, `lint`, `types`, `test-3.14` (4521 passed, 15
`live_paperless` deselected), `licences`, `typos` and `docs` all passed. `gitleaks`, the target's
commit hook, finds nothing in the patch or the touched files. Python 3.11 to 3.13 were not run.

## Known gaps (not built here)

- `out_of_scope` rows are not listed; `u` is refused (#127).
- The second search before writing (#38) and the version gate (#46).
- `decide.record` (typed decisions, no caller in `src/`) has no ledger, so it applies neither G4,
  G3's exception nor the ledger half of G2.
