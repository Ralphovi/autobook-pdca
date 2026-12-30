# issue_299: candidate lines and chosen match (build notes)

Base: `62a292a`. `path:line` below refers to the tree with `patch.diff` applied. Nothing is
committed or pushed.

## What changed and why

**Reading the entries**
- `src/autobook/pipeline/correlator.py:717-836`: `ledger_request` (moved from
  `disposition._request`), `searchable`, `search_of`, `whole_search`, `found_entries`,
  `free_entries`, `resolved_entries` and `find_shown`. They use the predicates
  `match_existing` and `screen_creates` already use, so what is shown, what `decide` judges
  and what `propose` searched cannot drift apart.
- `find_shown` (`:836`) searches every listed row: claim-blind `exact` in the source
  account and each own destination account, and `transfer` from the screen.

**The review file**
- `src/autobook/pipeline/review_file.py:1034` `_lines`: one line per review fingerprint,
  `m` only where the source's exact search found it.
- `:1146` `_with_entries`: candidates, screens (empty ones included), multi-currency,
  `fx_ground`.
- `:554` `_offered_match`, `:1110` `_confirming`: the specification's offered-match
  comment (R4) and what `a` would do.
- `:900` `Books`: the chart, `existing` and the configured sources.

**Decide**
- `src/autobook/pipeline/decide.py:240` `_Ledger`: asks the ledger only about rows that
  hold or take a match.
- `:347` `_check_entry` and `:876` `_check_matched`: G2.
- `:307` `_lost` and `:839` `_check_lost`, plus the revision bump at `:928-929`: G4.
- `:317` `_only_offered`, applied at `:508`: G3's exception.
- `:135-160`, `:901` `_plan`, `:1016` `decide`: which outcomes set or end an approval.
  `u` is refused at `:1040`.
- The approval itself comes from the review record the parser read, never from a new
  search. That is the brief's invariant.
- "No entry matched twice": staging claims (`_check_claims`, `:772`) and then
  `_Ledger.free` over the claims as they will be after the whole file.

**Plumbing**
- `src/autobook/cli.py:240` `review-file --config`; `:630` `_reviewed`; `:667`
  `_decide_handed` passes `existing` on.
- `src/autobook/staging.py:1392` `record_approvals`; `:461` `match_source` on
  `PendingProposal`.
- `src/autobook/pipeline/review_parser.py`: the searches a typed account "changes" no
  longer count the source account or a zero-net leg (`_Chart.searches`, `:440`). Without
  this, typing an account could never compare equal to what was shown.
- `src/autobook/pipeline/fx_gate.py:139,147`: `held_movement`, `only_offered`.
- Documents: ch.5, ch.6, ch.9 (one sentence), `.oss-scanner/threat_model.md`, docstrings.
  The specification and 0005 are untouched.

## Please judge these at sign-off

1. **The interim "already in the ledger" comment is not fully gone.** The brief says the
   candidate line replaces it. I kept it where the row has a match that **no `m` line
   holds** (`review_file.py:1184`), for example when the entry was edited after `propose`.
   There is no line to replace it there. G3 does not reach a typed-over account, so without
   the comment nothing warns that typing an expense and `a` books the payment twice.
   Removing it would be a few lines less. I rejected that on safety, not cost.
2. **I changed the held-row comment from #128** (`review_file.py:608` `_may_be`). It said
   "mark it s, or leave it at ?" on rows where `m` now confirms the entry. Where `m` is
   offered on a one-entry line it now says so. The brief did not name this. The cost is
   about 20 source lines plus the constant and five negated assertions in
   `tests/test_fx_gate.py`. Leaving the text would cost nothing but would steer the user
   away from the feature.
3. **Own-account edits now take another `propose`** (criterion 10, the specification's
   "A destination typed over"). Because every review now records what it searched, `a` with
   an unsearched asset or liability account typed over keeps the edit and approves nothing.
   This is the largest behaviour change for existing flows.
4. **`review-file` loads the ledger inside the `BEGIN IMMEDIATE` transaction**, as
   `propose` does. A slow ledger holds the store lock for that long.
5. **One entry amount the file cannot write out fails the whole review** (exit 2, naming
   the row). Leaving the entry out would bind an approval to less than the ledger holds.
6. **A very large number of candidates** counts towards the existing 4 MiB file limit and
   would end in `ReviewTooLargeError`. I did not test this.

## Changes to existing tests

- **`--config` and a ledger.** Tests that run `review-file` with pending rows now get a
  config and ledger of their world.
- **Interim comment.** Assertions on it now assert the candidate line
  (`test_propose_correlate.py`, `test_propose_again.py`).
- **`before_searches`** (`test_propose_classify.py:260`) empties a review's `baselines`, to
  model a review written before this change. Gate and typed-over tests that need an
  own-account edit approved at once use it. They test `decide` rules that the new "not
  searched" outcome would otherwise hide. This is the change I would look at most closely.
- **`test_propose_typed_over.py`.** The helper `searched()`, which faked this record with
  SQL, is gone because real reviews write it. The `approved_at_once` case now expects
  `pending`: the old second booking no longer happens.
- **`test_decide.py`.** The chosen-match case books a real entry, so the match resolves.
  A saved-as-written file with candidate lines is now accepted, and `u` is still refused.

## Ruled out

- **`decide` searching again to build the approved set.** It would bind entries the user
  never saw, which breaks the invariant.
- **`propose` storing what it found, for `review-file` to show.** This needs a staging
  schema migration and goes stale with the ledger. The brief's design has `review-file`
  load the ledger.

## Refuting the test

**(a) Genuine red?** Yes. I reverted every tracked change (source, docs, other tests),
leaving only `tests/test_review_candidates.py`: **51 failed, 3 passed**. With the patch
restored (sha256 of the diff identical): **54 passed**. The three that pass on base are the
intended guards: a row with nothing found is written as before, and the two empty-queue
cases.

**(b) Production path?** Yes. The cases go through `autobook.cli.main` (`propose`,
`review-file`, `decide`, `decide --check`), with the real Beancount loader on a ledger in
`tmp_path` and the real SQLite store. Nothing of Autobook is mocked. The exceptions, where
a state cannot be reached through the commands:

- SQL sets `proposed_account` for the G3 cases.
- SQL gives a second row the claim on an entry ("claimed since").
- Criterion 12 sets an approved, chosen match by SQL and renders that row with the
  production `write_review_file`, since `review-file` lists no approved row. `decide` then
  reads that file as usual.
- Criterion 13 calls the renderer directly for its comparison.
- The fixture symlinks the default config so that `review-file` runs without `--config`,
  which base does not have. The flag itself is exercised by the adapted existing tests.

**(c) Fixture includes the fault?** Yes. The faulty elements are real ledger entries:
- a second candidate, identical copies, an entry another row claims, a bookmarked entry;
- an entry found only in the destination, one at a different amount;
- entries edited, deleted or copied **after** the review was written;
- an `autobook-id` entry edited into two currencies;
- a ledger that no longer loads, and a missing config.

## Checks run (nox, in the worktree)

| Session | Result |
|---|---|
| `test-3.14`, full suite | 4497 passed, 15 deselected (`live_paperless`, not run) |
| `fmt`, `lint`, `types`, `typos` | clean |
| `docs` | clean |
| `licences-3.14` | 0 problems |

The full suite ran before one last edit, which added a missing `Sequence` import to
`tests/test_fx_gate.py`. After it I reran `fmt`, `lint`, `types`, `typos`, that module and
the new module. I did not run the other interpreters (3.11 to 3.13).

## Known gaps (not built here)

- `out_of_scope` rows are not listed, although the specification shows one for `m`.
- `u` (R5) is refused (#127). The trade-line wording of the offered-match comment cannot be
  reached until then.
- Apply's second search is not built (#38): a create is accepted even if the shown entries
  were edited or deleted since.
- No version gate (#46).
- `decide.record` (typed decisions, no caller in `src/`) has no ledger, so it applies
  neither G4, G3's exception nor the ledger half of G2.
- The specification's open question 57 gaps around G3 remain.
