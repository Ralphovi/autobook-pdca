# issue_319 — `propose` classifies the pending rows

Base: `origin/main` at `57a9443`. Line numbers are those of the patched tree.

## What changed

| Where | What |
|---|---|
| `src/autobook/pipeline/disposition.py:89` | `load_inputs`: rules file and normaliser profiles, read before the ledger. |
| `disposition.py:122` | `classifier_version`: `1-<12 hex>` over the rules bytes' hash, the thresholds and the half-life. |
| `disposition.py:137` | `disposition_rows`: index (`:162`), `stale_from` (`:157`), `rules.classify` (`:200`), holds (`:202`, `:240`). Takes the rows as an argument (#279) and writes nothing. |
| `disposition.py:213` | Engine result to staging columns. |
| `src/autobook/cli.py:484-491` | Lazy import inside `_stdout_kept`, inputs loaded before the transaction. |
| `cli.py:498-512` | Keeps `corpus`, classifies and writes in the admission's transaction. |
| `src/autobook/config.py:121`, `:134`, `:178` | `[knn]` table. |
| `src/autobook/staging.py:387`, `:404` | `ProposalColumns`, `UnclassifiedProposal`. |
| `staging.py:829`, `:854`, `:1245` | `open_proposals`, `held_currencies`, `classify_row` (one `UPDATE` that raises `revision` from the old values). |
| `src/autobook/pipeline/rules.py:283` | `read()`: the checked bytes, so the digest and the rules come from one read. `load()` uses it. No engine change. |
| `src/autobook/pipeline/rule_staleness.py:19` | Docstring. |
| docs ch.5, ch.8, ch.9, threat model | As the brief lists. |
| `tests/test_propose_classify.py` (new), `tests/test_skeleton.py:29`, `tests/test_staging.py:865`, `:897` | Tests. |

## Judgement calls to check at sign-off

1. **A removed source keeps its stored proposal** (`disposition.py:175`). The ledger is
   read for the configured sources only, so classifying again would drop a kNN
   proposal (its history is not in the corpus). That contradicts case 10, "keep the
   proposal". The cost: while the source is unconfigured, a changed rule does not
   change that row's stored proposal. It is queued anyway, and is decided afresh once
   the source is configured again. A removed source's row with *no* proposal is
   classified normally and then held. Mutation-checked: without this branch the kNN
   test goes red.
2. **`tests/test_staging.py` is changed**, which the brief does not list. Two tests
   pinned "`propose` writes no classification":
   - version 1 upgrade: `revision` is now `[1]*3`, not `[0]*3` (the first proposal
     raises it, as case 6 requires);
   - out-of-scope queue: the test now sets `disposition = NULL` itself, so it still
     guards the `IS NOT` in `pending_queue`.
3. `correlator._MULTI_CURRENCY_SOURCE` is imported although it is private. The brief
   asks for that exact text and forbids editing `correlator.py`. A copy of the string
   could drift.

## Ruled out

- Reading the rules file twice (`rules.load`, then bytes for the digest): the two
  reads can differ. A digest field on `Rules` would change the engine's type.
- Comparing old and new columns in Python before writing: a second read and a branch.
  The single `UPDATE` does it from the pre-update row.
- Skipping the write for unchanged rows: not needed, the values are identical and
  `ts` is not touched.

## Refuting the test

- **(a) Genuine red?** Yes. `engine/scripts/run-verify.sh` on this patch: green leg
  109 passed; with the production hunks reverted, 33 of 109 fail; no import or
  collection error.
- **(b) Production path?** Yes. Every case goes through `cli.main` (case 13 through a
  subprocess), with the real reader, engine, kNN index and SQLite store. Nothing is
  mocked. `staging.load_splits` is used to read `proposed_splits`, as case 1 words it.
- **(c) Fixture includes the fault?** Yes. Real two-currency sources, a removed
  source, a GBP-only source whose `open` names no currency, broken and public rules
  files, a bad profile, bad `[knn]` tables with an unloadable ledger behind them, and
  stderr really closed (`2>&-`).
  - Two extra mutations: moving the `disposition` import to the top of `cli.py` turns
    case 13 red (descriptor 1 ends up on `libffi`); removing the removed-source branch
    turns the kNN case red.
  - Cases 5 and 6 simulate "an older propose" by setting the columns to NULL with
    SQL. Case 7 sets `applied`, `chosen` and `rebound` with SQL, as no command can
    produce them yet.

`nox -s gate` (via `engine/nox.sh`): 3553 passed; fmt, lint, types, licences, typos
and docs passed. Only Python 3.14 ran, as the gate is defined. After that run, only
two docs files were re-wrapped or reworded; docs lint, links, typos, ruff and mypy
were run again.

To run the verifier from the builder sandbox (the instance venv is read-only) I set its
own `PDCA_DEPS_STAMP` override to a copy of the stamp in `$TMPDIR`. Dependencies did
not change, so nothing was installed.

## Found, not fixed (pre-existing, same on the base)

With `2>&-`, a ledger plugin that writes to descriptor 1 makes `propose` exit 2.
`staging.open_store` runs before `_stdout_kept`, SQLite fills the free descriptor 2
with a **read-only** `/dev/null`, and `_descriptor_1_aside` then dups that onto
descriptor 1, so the write fails with `EBADF`. I checked `57a9443` with a probe: it
has the same descriptor flags. Case 13 as worded (complete report, nothing else) holds.
This may be worth an issue.

## For the PR body (brief, *Impact & compatibility*)

Until the next child lands, a line already in the ledger, and both sides of a transfer,
can get `create`. All rows are still `?` and nothing writes to a ledger before #38, but
a row approved meanwhile stays approved. An open review becomes stale for every row that
gets a proposal, on purpose.
