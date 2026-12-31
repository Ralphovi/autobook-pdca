# issue_319 — `propose` classifies the pending rows (iteration 3)

Base: `origin/main` at `57a9443`. Line numbers are those of the patched tree unless marked
*base*. The patch starts from iteration 2.

## What this iteration changed

**No production code changed.** The three carried-forward findings were gaps in the tests;
the review had judged the code right, and re-reading it I found nothing to correct. The
only other edit reflows an overlong line in `.oss-scanner/threat_model.md`.

| Finding | Answer in `tests/test_propose_classify.py` |
|---|---|
| No incoming line is classified (`disposition.py:181`) | `:362`: a +30.00 split line gets -1250 and -1750; a `sign = "out"` rule leaves a refund; kNN leaves money coming in that only outgoing history resembles. |
| Only admitted statements may add a currency (`staging.py:860`) | `:790`: a USD statement for the EUR account is rejected (exit 7) and recorded with USD; that account's own line, and a row booked into it, are still `create`. |
| `[knn]` limits (`config.py:195`, `:197`) | `:962` a negative distance, `:959` a boolean one; `:504` a run with `0.0`/`1.0` and `0`/`1`, which also shows that the gates decide as set. |
| `min_margin` in the version (`disposition.py:129`) | `:577` now changes each threshold by itself. |

The first finding was one case of a class: a fact of the row handed to the engine, where a
fixed value would have gone unnoticed. So I covered the others too: source (`:390`),
creditor ID (`:407`), date and currency (`:422`). `:950` adds a rules file that is a
dangling symlink, which must be refused and not read as "no rules".

## The patch as a whole

- `src/autobook/cli.py`: `_propose` (`:448`, base `:448`) enters `_stdout_kept`, imports
  the classifier, reads the inputs (`:465`), and only then opens the store (`:466`).
  `_admit` (`:490`, base `:469`) admits and classifies in one transaction. `_report`
  (`:522`) holds the old report text.
- `src/autobook/pipeline/disposition.py` (replaces the stub): `load_inputs` (`:90`),
  `_classifier_version` (`:123`), `disposition_rows` (`:138`; takes the rows as an argument
  for #279 and writes nothing), `_columns` (`:214`), `_hold` (`:241`).
- `src/autobook/config.py:121`, `:178` (base `:55`, `:132`): the `[knn]` table.
- `src/autobook/staging.py:387`, `:404`, `:829`, `:854`, `:1245`: `ProposalColumns`,
  `UnclassifiedProposal`, `open_proposals`, `held_currencies`, `classify_row`.
- `src/autobook/pipeline/rules.py:283`: `read()`, so the digest and the rules come from the
  same bytes. No engine change.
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
   does not load, another owned file). That is the base's behaviour, documented in ch.5.
5. **Side effect, a small fix.** On the base, with `2>&-`, SQLite took descriptor 2 before
   `_stdout_kept` copied it, so a ledger plugin writing to descriptor 1 made `propose` exit
   2. The new order removes that, so case 13 is red on the base; the brief called it a
   guard.

## Ruled out

- `open_as_is` plus `Store.upgrade()` inside the transaction, which would also cover point
  4: about 3 changed lines in `cli.py`, but it changes the documented upgrade behaviour and
  would still create an empty store for a refused input. The reordering is needed anyway.
- Dropping the `status` filter on the `balance_currency` query (1 line), which has no
  effect today. I kept it: it states the rule and holds if rejections ever record more.

## Refuting the test

- **(a) Genuine red?** Yes. `engine/scripts/run-verify.sh`: 157 passed with the fix; 81 of
  157 failed with the production hunks reverted, with no import or collection error.
- **(b) Production path?** Yes. Every case goes through `cli.main` (case 13 through a
  subprocess), with the real reader, engine, kNN index and SQLite store. No mocks.
- **(c) Fixture includes the fault?** Yes: a really rejected USD statement, incoming lines,
  a closed account, broken inputs, a version 4 store, a removed source, a stale review
  file, stderr really closed. The version 4 store is a current one with `owned_file`
  dropped and `user_version` set back, which is all version 5 adds. "Staged by an older
  propose", `applied`, `chosen` and `rebound` are set with SQL, as no command produces them.

I also broke the production code 20 ways, one at a time, and ran the verifier on each. 19
turn the suite red, among them every change the last review named. Two are known to
survive, and no input to `propose` can show either:

- The `status = 'admitted'` filter on `balance_currency` (`staging.py:862`): a rejected
  statement never has one, as `Store.reject` does not write the column
  (`staging.py:1101-1103`).
- From iteration 2, not run again: dropping the `method` comparison alone. `method` never
  changes without `rule_id` or `proposed_account` changing too.

`nox -s gate` (via `engine/nox.sh`): every session passes, 3601 tests, Python 3.14 only, as
the gate is defined. The target's gitleaks scan finds nothing in the 13 changed files. The
verifier ran with its `PDCA_DEPS_STAMP` override pointing at a copy of the stamp, because
the instance is read-only here.

## For the human, not changed

- Until the next child lands (#232), a line already in the ledger, and both sides of a
  transfer, can get `create`, and a row approved meanwhile stays approved. **State this in
  the PR body.** An open review also becomes stale for every row that gets a proposal, on
  purpose.
- kNN learns transfers the user approved in review (`decide.corrected_rows` does not leave
  them out; the `corpus` does).
