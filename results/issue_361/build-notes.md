# Build notes — issue 361 / rules-read-under-the-staging-lock

## Base

Built in `$PDCA_WORKTREE` at `b997eff` (`pdca-integration/main-…-b361`: `main` `7d10819`
plus 289 and 355). All line numbers below are on that tree with the patch applied.

**`patch.diff` does not apply to plain `main`.** I checked with a temporary index. The one
conflict is the module docstring hunk of `pipeline/disposition.py`, whose context lines
come from 355. The other five files apply cleanly. If this is published before 355 lands,
that paragraph needs a hand merge.

## The change

`propose` still reads the rules file before it opens the store. It now reads it a second
time, first in the staging transaction, and only that read decides.

- `src/autobook/pipeline/disposition.py:302-312`: new `reload_rules(inputs, knn)`. It
  replaces `rules` and `classifier_version` and keeps the profiles.
- `src/autobook/pipeline/disposition.py:315-323`: new `_load_rules(knn)`, one read that
  yields the rules and the digest of the same bytes. `load_inputs` uses it (`:290`, `:299`),
  so the two reads cannot drift apart in how they refuse a file.
- `src/autobook/pipeline/disposition.py:10-13`, `:166`: module docstring and `__all__`.
- `src/autobook/cli.py:560-564`: the call, before `bind_owned_file` and `_read_ledger`.
  `inputs` is rebound before the `claims_before` and `passed_over` partials capture it, so
  admission's opening comparison uses the locked read too.
- `src/autobook/cli.py:517`: `disposition.InputError` joins the handler around `_admit`.
  The transaction has rolled back by then, and the exit code is 2.
- `src/autobook/cli.py:503-504`: comment.
- `CLASSIFIER_VERSION` is unchanged.

Documents:
- `docs/design/architecture/05-building-block-view.md:1663-1675` (new bullet), `:3217-3220`
  (command description), `:3265-3268` (exit codes).
- `docs/design/architecture/14-threat-model.md:81`.
- `.oss-scanner/threat_model.md:674-682`.

Each states what stays open: the full-disk gap, a block left in the file (a kill, or a
take-back that was not made), an editor's save, and the profiles.

## Ruled out

- **Call `load_inputs` again inside the transaction.** This is the smallest diff: one line
  instead of the two helpers (about 20 added lines). It also re-reads the profiles, which
  the brief's *Decided at Plan* excludes, and builds the normaliser twice.
- **Drop the early read.** A refused rules file would then make or upgrade the store
  (case 4).
- **Take the lock before the first read.** `open_store` has to run first, with the same
  result for case 4.
- **Refuse when the two reads differ.** The Plan decided to reload.

Cost of the chosen fix: the rules file is read and parsed twice per `propose`, the second
time while the lock is held.

## Test

`tests/test_propose_classify.py:1436-1518`, 10 cases. The helper at `:1439` wraps
`staging.Store.transaction` and changes the rules file after `BEGIN IMMEDIATE`, before the
body runs.

- `:1471`, a rule lost and a rule gained (cases 1 and 2). It also asserts that a second run
  on the unchanged file leaves the whole row equal, `classifier_version` included.
- `:1496`, four ways the file is refused (malformed, mode 0644, dangling link, path out of
  reach), each with a ledger that loads and one that does not (cases 3 and 5). The store
  snapshot equals an empty store's, and the message equals the one the next run gives at
  its early read.
- Case 4 has no new test. The existing
  `test_a_faulty_input_does_not_upgrade_an_older_store` (`:1409`) and
  `test_a_faulty_input_makes_no_store` (`:1428`) cover it and pass on both legs.
- The digest's kNN part stays bound by the existing
  `test_a_changed_threshold_changes_the_classifier_version_only` (`:735`).

### Refuting it

- **(a) Genuine red?** Yes. With the production hunks reverted by `run-verify.sh`: 10
  failed, 143 passed. With the fix: 153 passed.
- **(b) Production path?** Yes. The tests call `autobook.cli.main(["propose", …])`. The only
  wrapper is around `Store.transaction`, and it calls the real one.
- **(c) Fixture includes the fault?** Yes. The real file changes on disk in the window,
  under a real `BEGIN IMMEDIATE`, and each test asserts the change ran. There is no second
  process, as the brief allows.

## What was run

- `nox -s gate` in the worktree: success. 4991 passed, 15 deselected; fmt, lint, types,
  licences, typos and docs all passed.
- C4 (`engine/scripts/run-verify.sh`, with `PDCA_BUNDLE` set to my output directory): PASS.
  As is, it stops before any test in my sandbox, because `sync_deps.py` writes a lock file
  into the instance `.venv`, which is read-only to me. I set `PDCA_DEPS_STAMP` to a copy of
  the stamp in `$TMPDIR`, and `PDCA_PIP=false` so nothing could be installed.
- Not run: `C4-testenv-collect` (Docker). The test module gains only standard-library
  imports (`contextlib`, `collections.abc.Callable`).
- Not run: the target's secret-guard pre-commit hook (gitleaks). The patch holds no
  credential or real data.
