# issue 279: build notes

Built on the worktree at `f048dea` (base plus the integrated #318, #319, #320, #128 and
#317). `path:line` below is post-patch unless it says otherwise.

**Do-first check:** the base's `propose` does propose a `pending` row again with the `saved`
account of its `human_correction` (`_edited`, `src/autobook/pipeline/disposition.py:680`;
`tests/test_propose_typed_over.py` passes on the base).

## The change

- `src/autobook/staging.py:1401-1424`, new `Store.return_skipped`. Every `skipped` row
  becomes `pending`, gets `revision + 1`, and loses `matched_entry` and `match_source`.
  Where the record holds `saved` and `kept_edit`, `kept_edit` is removed.
- `src/autobook/cli.py:550`: one call, inside `_admit`'s transaction, before
  `open_proposals()`. Search, classification, pairing, screen and #317's edit handling then
  apply with no change to `disposition.py`'s code (only its docstring, `:7-9`).
- Docs: `cli.py:5-8` and `:534-536`, `staging.py:25-28`, ch.5 *Disposition* (`:1541`,
  `:1545-1558`, `:1711-1712`), *Staging store* (`:2709-2715`), *`autobook propose`*
  (`:3007`), ch.9 order 7 (`:49`). No change to proposal 0005 or the review-file spec.

### Why the match is cleared, not only left to the search

A `search` match would be dropped and searched again anyway. A `chosen` or `rebound` match
would not: `open_proposals()` leaves those rows out, so such a row would come back frozen on
its old match and claiming it. The brief says a stale match is replaced. Those sources are
hard to reach on a skipped row today (no `m` candidates before #299). If a user's chosen
match ever is on a skipped row, it is dropped and has to be chosen again.

### Ruled out

- **One SQL `UPDATE` with `json_remove`.** It fails on a record that is not JSON (the
  existing tests seed `"{"`). Guarding it needs `json_valid` plus a second definition of
  "has a kept edit" in SQL beside `load_saved`. The loop is 10 lines and uses the one that
  exists.
- **Searching skipped rows while they stay `skipped`.** `open_proposals`, `claims`, the
  pairing's `ids_with_status("pending", "approved")` and `review-file` would each need to
  know about them, and the status would still have to be written.
- **Doing it inside `disposition_rows`.** That function writes only `transfers_pending`, and
  its caller has already read the rows by then.

## Three existing tests changed: please check these

They asserted that `propose` leaves a `skipped` row alone, which this issue reverses.

1. `tests/test_propose_classify.py:945-953`: the skipped row is now asserted to return; the
   others are still unchanged.
2. `tests/test_propose_correlate.py:178-183`: the world's invariant "decided rows are left as
   they were" no longer counts `skipped` rows. Its `skipped` case (`:584`, `:606-610`) now
   expects the returned, earlier line to take the entry and the second line to be `create`
   (brief, case 4).
3. `tests/test_propose_typed_over.py:709-731`, case `None`: the B-side row was skipped to
   keep it out of the way. It now returns and is queued, so X's reason gains
   "; counterpart not bookable". That is what a pending B row in that state gives.

## Behaviour to know at sign-off

- A skipped **trade line** used to count, in `_taken`, as a line nothing else books
  (`_rank`, `disposition.py:1066`). Returned, it is a pending trade line and does not. This
  follows "like every pending row". The `"skipped"` in `_rank` is now unreachable through
  `propose`. I left it, and ch.5's matching sentence in *FX-leg gate*, to keep the diff out
  of a function #127 and #233 may touch.
- NEEDS-HUMAN (brief, INTEGRATION §4): this changes which rows `match_existing` searches and
  which claims exist. It is a hard rule.
- NEEDS-HUMAN (brief, open question 2): may a returned row be pre-marked later? Nothing
  records that it was skipped. Today every row is `?`.
- Known and accepted gap (brief, open question 3): an account typed over a matched row and
  marked `a` still approves a create for a line already in the ledger, until #299.

## Refuting the test

- **(a) Genuine red?** Yes. `engine/scripts/run-verify.sh` gave: green 510 passed; with the
  production hunks reverted, 27 failed and 483 passed. Of the new module, every test failed
  except `..._the_earlier_takes_the_entry[later]`, a guard: there the pending row is the
  earlier one and takes the entry on the base too.
- **(b) Production path?** Yes. `propose`, `review-file` and `decide` run through
  `autobook.cli.main`, on synthetic OFX files and a real Beancount ledger under `tmp_path`.
  Nothing is mocked. SQL seeds only states no command writes (`applied`, `unverified`,
  `chosen`, `rebound`, skipped `out_of_scope`) and reads staging back.
- **(c) Fixture includes the fault?** Yes. Each test leaves a real `skipped` row (through
  `decide`, and asserts the status), and where an entry is meant to be found it is in the
  ledger file before the second `propose`.

## Checks

- `./engine/nox.sh gate` on the worktree: all sessions green (4424 passed, 15 deselected).
- `gitleaks` on `patch.diff` (the repo's one commit hook is the secret guard): no leaks.
  `ruff format` and `ruff check` are clean.
- `run-verify.sh` was run with `PDCA_BUNDLE` set to the Do output directory. It first exited
  77 because it could not write its lock file into the read-only instance `.venv`. I reran it
  with its own `PDCA_DEPS_STAMP` setting pointing at a copy of the stamp in `$TMPDIR`. The
  patch changes no dependency, so nothing was installed.
- Nothing was committed, pushed or opened.
