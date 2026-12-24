# Issue 177: build notes

Base: worktree HEAD `587e0f6` (`pdca-integrate: issue_176`, on `272265e`). Line numbers
below are in the patched tree.

## What changed

The interim guard from the brief: the store records its owned file, and `propose` and
`decide` refuse another one with exit 2.

Production:

- `src/autobook/staging.py:104`: `SCHEMA_VERSION` is 5.
- `src/autobook/staging.py:272-277`: `_SCHEMA_5`, table `owned_file(id CHECK (id = 1),
  path BLOB)`. Additive, at most one row.
- `src/autobook/staging.py:296-304`: the version constant and the fixed refusal text (no
  path, no value).
- `src/autobook/staging.py:623-625`: `_upgrade`. Version 4 now has its own condition.
- `src/autobook/staging.py:680-697`: `Store.check_owned_file` (read only) and
  `Store.bind_owned_file` (check, then insert if unbound).
- `src/autobook/staging.py:1238-1243`: `_owned_entry`, the comparison rule of
  `book/reader.py:723`, as bytes.
- `src/autobook/staging.py:12-55`: module docstring.
- `src/autobook/cli.py:442`: `propose` binds as the first thing in its one transaction, so
  a ledger that does not load, or a gate refusal, rolls the binding back.
- `src/autobook/cli.py:535`, `:554`, `:569`: `decide` passes `config.owned` down and only
  checks.
- `src/autobook/config.py:140`: a NUL in `[ledger] main` or `owned` is now a
  `ConfigError`. See below.
- `src/autobook/config.py:11`: the comment said nothing uses `owned`.

Docs:

- `docs/design/architecture/05-building-block-view.md`: `decide` (:1444), schema block
  (:2110), *As built* (:2138), *Upgrade* (:2160), the new *One store per owned file* with
  the limits (:2172), exit code table (:2405), `propose` and its exit codes (:2420).
  Also "version 4" became "version 4 and later" at :1651 and :1816.
- `.oss-scanner/threat_model.md:51-80`.

Tests:

- `tests/test_store_binding.py` (new, 28 cases).
- Version pins moved from 4 to 5: `tests/test_admission.py:2647,2660,2662`,
  `tests/test_rule_staleness.py:303-304,1221`, `tests/test_rules_accept.py:2989,3049,3132`,
  `tests/test_staging.py:716-717,740-741,765,768,858,881`. Two test names and
  `assert_version_4` were renamed to `_5` with them.

## Two things to look at

1. **The NUL check in `config.py` is an addition the brief did not ask for.** TOML allows
   `owned = "a\u0000/x"`. Before this patch nothing used `owned`, so it was harmless. Now
   `os.path.realpath` would raise `ValueError` on it (confirmed on 3.14.4), which
   `_propose` does not catch, so the user would get a traceback. The check is one line. It
   also covers `main`, whose NUL used to fail later as a ledger load error; both are exit
   2. One test covers it.
2. **`pipeline/decide.py:587` still says "needs the staging store at version 4, which
   `autobook review-file` upgrades it to".** `review-file` now upgrades to 5. The
   requirement ("at least 4") still holds, and `tests/test_rule_staleness.py` pins the
   full text, which the brief did not list as changeable. Left as is.

I also added exit 3 to the documented `propose` exit codes. The code already returned it
(`cli.py`, `GateRefused`), and criterion (8) depends on it.

## Ruled out

- **A store per ledger (path derived from `owned`).** Out of scope in the brief. It would
  also leave the existing default store orphaned unless migrated.
- **Binding in `open_store`.** It upgrades and commits before the call judges anything, so
  a failing `propose` would still bind, against criterion (8).
- **Sharing one helper with `reader.owned_file_problems`.** `reader` is in the ledger
  package and imports `beancount`; `staging` must stay standard library only. Sharing
  would mean `reader` importing a private name from `staging` to save one expression
  (`os.path.join(os.path.realpath(owned.parent), owned.name)`).

## Refuting the test

**(a) Genuine red?** Yes. With the three production files reverted (`git apply -R` of
`git diff -- src`): 21 failed, 7 passed, and the failures show the reported defect,
`assert (0, 'file 1: skipped\n') == (2, '')`. Restored: 28 passed. With only `config.py`
reverted, the NUL case fails with `ValueError: lstat: embedded null character in path`,
so that line is needed.

The 7 that pass on both sides are guards: separate `XDG_DATA_HOME`, another `main` with
the same `owned`, a ledger that does not load, the version gate, and `decide` on version
2, 3 and 4 stores.

**(b) Production path?** Yes. Everything goes through `autobook.cli.main` with real
configurations, ledgers and a real SQLite store. Nothing is mocked. The test imports no
name the patch adds. Older stores are made by dropping what later versions added (the
same way the existing tests downgrade).

**(c) Fixture includes the fault?** Yes. Two ledger directories with different owned
files share one `XDG_DATA_HOME`, which is the reported situation. The non-UTF-8 case uses
a real directory with a `\xff` byte; the `..`-after-a-symlink case is built so that a
lexical collapse would give the wrong answer.

## Checks run

Through `nox -R` in the worktree:

- `test-3.14`: 3021 passed, 15 deselected (`live_paperless`). This was before the NUL test
  was added; `tests/test_store_binding.py` alone then gave 28 passed. Only that test file
  changed in between.
- `fmt`, `lint`, `types`, `typos`, `docs`: all pass, after the last edit.
- `gitleaks` over `patch.diff`: no leaks.

Not run: `licences` (no dependency changed), Python 3.11 to 3.13 (CI's matrix), and the
live-paperless tests (nothing they touch changed).
