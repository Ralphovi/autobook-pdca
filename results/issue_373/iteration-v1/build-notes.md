# Build notes — issue 373 / match-needs-a-usable-source-account

Base of the diff: the worktree's HEAD `8bb0bca`, which is `main` plus the integration
commits for 289, 355, 361, 364 and 370. It is not `7d10819`, so the brief's line numbers
have moved. Line numbers below are in the patched tree.

## Change

- `src/autobook/pipeline/disposition.py:481-489`: `_run_search` builds `matchable`, the rows
  for which `_hold` (`:1789`) returns None, and hands it to `_search`.
- `disposition.py:975`: `_search` matches only those rows. Before, it matched every row of a
  configured source. The others go through the existing "searched by itself, matched with
  nothing" loop (`:1008`), which is the peer the brief names (unconfigured source). So they
  never claim an entry, also during the search (case 3).
- `disposition.py:173`: `CLASSIFIER_VERSION` 5 -> 6. It is already 5 on this base because of
  an integrated bundle, while the brief read 4 on `7d10819`. Published straight onto `main`
  without that bundle, this hunk would conflict.
- Docstrings: `disposition.py:24-26`, `:228-233`, `:936-938`.
- `src/autobook/pipeline/review_file.py:162`: one code comment that lists what the next
  `propose` does not match. No output text changes.
- `docs/design/architecture/05-building-block-view.md`: *Correlator* (`:937-940`), *The
  order* step 1 (`:1638-1642`), *Holds* (`:1705-1708`), *A kept edit* (`:1750-1756`, the
  reason table row and the "do not decide" bullet below it).
- `tests/test_propose_classify.py:1232-1343`: the new tests.

## Why this shape

- One predicate, `_hold`, now decides both "held" and "not matched", so the two cannot drift.
  It covers the three source-account holds. The unconfigured one was already excluded. A
  multi-currency source was already never matched (`match_existing` queues it), and its
  reason text is the same from the hold as from the search, so nothing changes for it.
- Rejected: clearing the stored match in `_results` for a held row. The claim is made during
  the search, so the later line of case 3 would still be refused the entry.
- Rejected: passing `coa` into `correlator.match_existing`. Admission calls that function too,
  and the check at admission is out of scope.
- `claims_before` (admission) runs the same `_run_search`, so it now also treats such an older
  row as claiming nothing. That agrees with `propose`.

## Refuting the test

Run with `engine/scripts/run-verify.sh`, `PDCA_BUNDLE` set to the Do output directory and
`PDCA_DEPS_STAMP` set to a copy in `$TMPDIR` (the instance venv is read-only to me).

- (a) Genuine red? Yes. With the production hunks reverted, 5 of 159 fail: case 1, case 2,
  case 3, case 6 and case 7. With the patch, 159 pass. Case 4 is a guard and passes both
  ways. Case 5 is the last assertion of the case 1 and 2 test.
- (b) Production path? Yes. Every step is `autobook.cli.main` (`propose`, `review-file`,
  `decide`) against a real Beancount load and a real staging store.
- (c) Fault in the fixture? Yes. The ledger really closes the account, drops the currency
  from its `open`, or opens it later, and holds the fitting entry. It must load, or
  `world.proposed` fails on the exit code.

## Gate

`nox -s gate` on the final tree: success (fmt, lint, types, 5083 tests passed and 15
deselected, licences, typos, docs). I ran it through `engine/nox.sh` with `PDCA_WORKTREE`
unset and `AUTOBOOK_REPO` pointing at the worktree. With `PDCA_WORKTREE` set, the wrapper
marks untracked files intent-to-add, which here would include the sandbox's placeholder
files (`.mcp.json`, `.claude/*`). The repo's pre-commit hooks are a secret and
machine-local-file guard only; I did not run them.

One test detail: a typed account marked `?` is not saved. The case 6 test marks the row `s`,
which saves the edit, and the next `propose` returns the row to pending with it.

## For sign-off (read from the code, not run)

- **Review comment in a corner.** A held row can still carry `match_held` (the one fitting
  entry moves several currencies, or the gate would hold it). `review_file.py:1194-1195`
  picks the "a is refused" comment only where the row has FX legs or its reason starts with
  "the source account is not configured". A row held as not open therefore gets the
  `_booked_beside` comment (`:787`), which says that creating books the entry again, while
  `decide` refuses the `a` (`review_parser.py:997`). The gate-held case did this before the
  patch. The several-currencies case is new: its reason used to name the entry. Nothing can
  be booked twice. Fixing it is about the review's comments, which the brief puts out of
  scope; it may be worth an issue.
- **Admission's own pass** (`admission.py:1505`) still lets a staged row of such an account
  take an entry while it computes the opening balance. The brief puts the check at admission
  out of scope.
- **Out of scope by the brief:** a held row without a proposal can still show the pairing's
  reason instead of the hold's.
