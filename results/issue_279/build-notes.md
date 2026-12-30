# issue 279: build notes (iteration 2)

Built on the worktree at `f048dea` (base plus the integrated #318, #319, #320, #128 and
#317). `path:line` is post-patch unless it says otherwise.

**Do-first check:** the base's `propose` does propose a `pending` row again with the `saved`
account of its `human_correction` (`_edited` in `src/autobook/pipeline/disposition.py`;
`tests/test_propose_typed_over.py` tests it and passes).

## What this round changes

Round 1 was sent back because `.oss-scanner/threat_model.md` no longer described the code.
Its production code was not faulted, so the code is unchanged; two docstring paragraphs in
`cli.py` were only rewrapped. I read `iteration-v1/`, which the carry-forward points to.

- **Threat model, three places** (the reviewers named the first two):
  - `:57-66`, the staging store's inventory of writers: `propose` also raises `revision`,
    trims `human_correction` and makes `skipped` rows `pending`.
  - `:615-634`, *Classification*: a new item on the return of skipped rows, with two limits
    (stale reviews; nothing records that a row was skipped). *What `propose` then writes*
    now lists the match and the `revision` among the decision columns.
  - `:686`, the search and pairing item: "no `chosen` or `rebound` row is written" is true
    only of `pending` rows, because the return clears the match of a skipped one.
- **Chapter 5**, the same inventory in two places (`:1541-1547`, *Staging store* `:2709`):
  it did not separate the step from the return, and left out the match and `revision`.
- **Tests** (`tests/test_propose_again.py`):
  - The tests about claims now also assert that the row returned. In round 1 the adversary
    found four cases that stayed green without the fix; now none in the module does.
  - New: `test_without_the_returned_row_its_old_review_still_decides_the_others`. See the
    next section.

### One round-1 finding is narrower than reported

The adversary wrote that after `propose` "the user then has no review file in which to
withdraw or correct" a row approved in the same review as a skipped one. That is not quite
so. `decide` refuses the file only while it holds the line of the returned row
(`src/autobook/pipeline/review_parser.py:366`, and `:1017-1018`). With that line deleted,
the same file is accepted and can withdraw the approval. The new test shows both. Whether
that is good enough for users is still the human's question (#38 or an issue of its own).

## The change

- `src/autobook/staging.py:1401`, new `Store.return_skipped`. Every `skipped` row becomes
  `pending`, gets `revision + 1`, and loses `matched_entry` and `match_source`. Where the
  record holds `saved` and `kept_edit`, `kept_edit` is removed.
- `src/autobook/cli.py:548`: one call, inside `_admit`'s transaction, before
  `open_proposals()`. Search, classification, pairing, screen and #317's edit handling then
  apply with no change to the code of `disposition.py` (only its docstring).
- Docs: ch.5 *Disposition* (`:1541`, `:1549`, `:1713`), *Staging store* (`:2714`),
  *`autobook propose`* (`:3008`); ch.9 order 7; docstrings of `staging.py` and `cli.py`. No
  change to proposal 0005 or the review-file specification.

### Why the match is cleared, not only left to the search

A `search` match would be dropped and searched again anyway. A `chosen` or `rebound` match
would not: `open_proposals()` leaves those rows out, so the row would come back frozen on
its old match and claiming it. The brief says a stale match is replaced. Those sources are
hard to reach on a skipped row today (no `m` candidates before #299).

### Ruled out

- **One SQL `UPDATE` with `json_remove`.** It fails on a record that is not JSON (existing
  tests seed `"{"`). Guarding it needs `json_valid` plus a second definition of "has a kept
  edit" in SQL beside `load_saved`. The loop is 13 lines and uses the one that exists.
- **Searching skipped rows while they stay `skipped`.** Four readers would have to know
  about them (`open_proposals`, `claims`, the pairing's `ids_with_status`, `pending_queue`),
  and the status would still have to be written.
- **Doing it inside `disposition_rows`.** Its caller has already read the rows by then, and
  that function writes only `transfers_pending`.

## Three existing tests changed: please check these

They asserted that `propose` leaves a `skipped` row alone, which this issue reverses.

1. `tests/test_propose_classify.py:945`: the skipped row is asserted to return; the others
   are still unchanged.
2. `tests/test_propose_correlate.py:178`: the invariant "decided rows are left as they were"
   no longer counts `skipped` rows. The `skipped` case (`:584`, `:606`) now expects the
   returned, earlier line to take the entry and the second line to be `create` (case 4).
3. `tests/test_propose_typed_over.py:731`, case `None`: the B-side row was skipped to keep
   it out of the way. It now returns and is queued, so X's reason gains "; counterpart not
   bookable", as it would beside a pending B row in that state.

## To know at sign-off

- NEEDS-HUMAN (brief, INTEGRATION §4): this changes which rows `match_existing` searches and
  which claims exist. It is a hard rule.
- NEEDS-HUMAN (brief, open question 2): may a returned row be pre-marked later? Nothing
  records that it was skipped. Today every row is `?`. The threat model now says so.
- Accepted gap (brief, open question 3): an account typed over a matched row and marked `a`
  still approves a create for a line already in the ledger, until #299.
- A skipped **trade line** used to count in `_taken` as a line nothing else books (`_rank`
  in `disposition.py`). Returned, it is a pending trade line and does not, "like every
  pending row". The `"skipped"` in `_rank`, and "skipped" in ch.5's matching sentence, can no
  longer be reached through `propose`. I left both, to stay out of a function that #127 and
  #233 may touch.

## Refuting the test

- **(a) Genuine red?** Yes. `engine/scripts/run-verify.sh` on the final patch: 511 passed
  with the fix; with the production hunks reverted, 32 failed and 479 passed. All 29 tests
  of the new module are among the 32; the other three are the changed cases above.
- **(b) Production path?** Yes. `propose`, `review-file` and `decide` run through
  `autobook.cli.main`, on synthetic OFX files and a real Beancount ledger under `tmp_path`.
  Nothing is mocked. SQL seeds only states no command writes (`applied`, `unverified`,
  `chosen`, `rebound`, a skipped `out_of_scope` row), empties `transfers_pending` in one
  test, and reads staging back.
- **(c) Fixture includes the fault?** Yes. Each test leaves a real `skipped` row through
  `decide`, and where an entry is meant to be found it is in the ledger file before the
  second `propose`.

## Checks

- `./engine/nox.sh gate` on the final tree: all eight sessions succeeded (4425 passed, 15
  deselected on Python 3.14), none skipped.
- `check-threat-model-touch.sh` now reports the threat model as updated.
- `gitleaks` on `patch.diff` (the repo's commit hook is the secret guard): no leaks.
- `run-verify.sh` ran with `PDCA_BUNDLE` set to the Do output directory, and with its own
  `PDCA_DEPS_STAMP` setting pointing at a copy of the dependency stamp in `$TMPDIR`, because
  the instance `.venv` is read-only here. The patch changes no dependency.
- Not run here: `C4-testenv-collect`, which needs Docker. The new test module imports only
  the standard library, pytest and other test modules.
- Nothing was committed, pushed or opened.
