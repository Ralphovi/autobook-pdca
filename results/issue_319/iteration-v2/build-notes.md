# issue_319 — `propose` classifies the pending rows (iteration 2)

Base: `origin/main` at `57a9443`. Line numbers are those of the patched tree. The patch
starts from iteration 1 and addresses each carried-forward finding.

## What this iteration changed

| Finding | Answer |
|---|---|
| A refused rules file or profile still upgraded an older store (C5) | `src/autobook/cli.py:463-466`: configuration, then rules and profiles, then `open_store`. The cause was the order: `open_store` commits the upgrade as it opens. A refused input now never opens the store, so an older one stays byte-identical and a missing one is not made. |
| Changed split, rule ID not tested | `test_a_review_of_a_changed_row_cannot_approve_it`: account, split, rule ID and queue reason, each the only changed column, each through `decide` with exit 3. |
| Declared and balance currencies not tested | `test_each_currency_an_admitted_statement_holds_counts`: USD only declared, only in the balance, or only on a line. |
| Three holds not tested | `test_a_removed_source_with_two_currencies_is_told_as_removed`, `test_a_posting_into_a_source_known_only_from_staging_is_queued`. |
| `confidence` and `as_of` not tested | `test_the_confidence_is_the_vote_share_as_of_the_line_s_own_date`. |
| False claim about `confidence` | Corrected in `.oss-scanner/threat_model.md` (*Classification*) and `Store.classify_row` (`src/autobook/staging.py:1245`). |

`_propose` (`cli.py:448`) now enters `_stdout_kept` before it opens the store, because the
heavy import must come after that and the inputs before the store. `_admit` (`:490`) keeps
the transaction; the report moved to `_report` (`:522`) with its text unchanged.

**Side effect, a small fix.** On the base, with `2>&-`, SQLite filled descriptor 2 with a
read-only `/dev/null` before `_stdout_kept` copied it to descriptor 1, so a ledger plugin
that writes to descriptor 1 made `propose` exit 2. The new order removes that. Case 13's
plugin now writes there, so that test is red on the base; the brief called it a guard.

## The rest of the patch

- `src/autobook/pipeline/disposition.py`: `load_inputs` (`:90`), `_classifier_version`
  (`:123`), `disposition_rows` (`:138`, takes the rows as an argument for #279, writes
  nothing), `_columns` (`:214`), `_hold` (`:241`).
- `src/autobook/config.py:121`, `:178`: the `[knn]` table.
- `src/autobook/staging.py:387`, `:404`, `:829`, `:854`, `:1245`: `ProposalColumns`,
  `UnclassifiedProposal`, `open_proposals`, `held_currencies`, `classify_row`.
- `src/autobook/pipeline/rules.py:283`: `read()`, so the digest and the rules come from
  the same bytes. No engine change.
- Docs: ch.5, ch.8, ch.9, the threat model, docstrings.

## Judgement calls to check at sign-off

1. **A removed source keeps its stored proposal** (`disposition_rows`). The ledger is read
   for the configured sources only, so classifying again would drop a kNN proposal, which
   case 10 forbids. The cost: a changed rule does not reach that row until the source is
   configured again. It is queued meanwhile.
2. **`tests/test_staging.py` is changed**, which the brief does not list. Two tests pinned
   "`propose` writes no classification": the version 1 upgrade now expects `revision` 1,
   and the out-of-scope test sets `disposition = NULL` itself.
3. `correlator._MULTI_CURRENCY_SOURCE` is imported although private: the brief wants that
   exact text and forbids editing `correlator.py`.
4. An older store can still be upgraded by a `propose` that fails **later** (the ledger
   does not load, another owned file). That is the base's behaviour, documented in ch.5
   *Upgrade*. I did not change it.

## Ruled out

- `open_as_is` plus `Store.upgrade()` inside the transaction, which would also cover point
  4. It is about 3 changed lines in `cli.py`, but it changes the documented upgrade
  behaviour of `propose` (ch.5 *Upgrade*), and it would still create an empty store file
  for a refused input. The reordering is needed either way.
- Comparing old and new columns in Python before writing: one `UPDATE` does it from the
  row as it was.

## Refuting the test

- **(a) Genuine red?** Yes. `engine/scripts/run-verify.sh`: 140 passed with the fix, 64 of
  140 failed with the production hunks reverted, no import or collection error.
- **(b) Production path?** Yes. Every case goes through `cli.main` (case 13 through a
  subprocess), with the real reader, engine, kNN index and SQLite store. No mocks.
- **(c) Fixture includes the fault?** Yes: a version 4 store, broken inputs, real
  two-currency sources, a removed source, a stale review file, stderr really closed. The
  version 4 store is a current one with `owned_file` dropped and `user_version` set back,
  which is all version 5 adds. "Staged by an older propose", `applied`, `chosen` and
  `rebound` are set with SQL, as no command produces them.

I broke the production code 16 ways, one at a time. 15 turn the new module red: the old
store order, each currency arm, hold order and scope, `margin` for `share`, two fixed
`as_of` dates, and the comparisons of account, split, reason and rule ID. **One
survives:** dropping the `method` comparison alone. No input can show it, since `method`
never changes without `rule_id` or `proposed_account` changing too.

`nox -s gate` (via `engine/nox.sh`): all sessions pass, 3584 tests, Python 3.14 only, as
the gate is defined. The verifier ran with its own `PDCA_DEPS_STAMP` override pointing at
a copy of the stamp, because the instance is read-only here. Nothing was installed.

## Deferred to the human, not changed

- Approving before #232 lands: a line already in the ledger, and both sides of a transfer,
  can get `create`, and an approved row stays approved. **State this in the PR body.** An
  open review also becomes stale for every row that gets a proposal, on purpose.
- The security review also notes that kNN learns transfers the user approved
  (`decide.corrected_rows` does not leave them out, the `corpus` does).
