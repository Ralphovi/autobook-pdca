# Build notes — issue 26 / autobook-export-command

Built on `main` @ `3c76fbe`, in `$PDCA_WORKTREE`. `path:line` "on main" is the
pre-patch tree; "patched" is the tree with `patch.diff` applied.

## Changes

| File | Where | What |
|---|---|---|
| `src/autobook/cli.py` (new) | patched `:1-119` | `main(argv) -> int` and the one subcommand `export` |
| `pyproject.toml` | main `:34`, patched `:35-36` | `[project.scripts] autobook = "autobook.cli:main"` |
| `docs/design/architecture/05-building-block-view.md` | main `:26` (new row, patched `:27`), main `:37-39` (patched `:38-40`), main `:972-973` (patched `:973-1017`) | package-layout row; drops "has no module yet" and "only the backtest exists"; `### autobook export` with flags, output and exit codes |
| `docs/design/architecture/09-build-order-and-roadmap.md` | main `:46` | step 2 status: reader and `autobook export` built |
| `tests/ledger/test_export.py` (new) | patched `:1-337` | 26 tests (copy also in the bundle root) |

Peers mirrored: `trial._parser` / `_fail` / `main`
(`src/autobook/pipeline/trial.py:389`, `:411`, `:441`); `reader.read`, `.coa()`,
`.corpus()` (`src/autobook/book/reader.py:200`, `:185`, `:190`);
`coa_to_json` / `corpus_to_json` (`src/autobook/contracts.py:403`, `:350`);
fixtures `tests/ledger/test_reader.py:35-58`; CLI call `tests/test_backtest.py:111`.

## How the invariant is held (patched `cli.py`)

- One `reader.read`; both contract objects are taken before anything is written
  (`:76-78`), and the output is one `write` call (`:93`).
- Known failures (`OSError` incl. `FileNotFoundError`, `RefusedLedgerError`,
  `LedgerLoadError`) report the reader's own words (`:79-80`).
- Unknown source account: checked against the `coa` after the load errors, for
  every `--contract` choice (`:85-90`).

## Beyond what the brief spelled out (please weigh at sign-off)

Each follows from "the contracts or nothing, a reason on stderr, no traceback".

1. **Plugin prints go to stderr** (`:76`). The load runs the ledger's plugins
   in-process; a `print` there would otherwise land in `corpus.json`.
2. **Catch-all, including `SystemExit`** (`:81-84`). Beancount lets two things
   through: a plugin that raises at import (traceback), and a plugin that calls
   `sys.exit(0)` (exit 0 with no output, which a driver reads as success).
   Cost of the catch-all: a genuine Autobook bug in the load shows only its type
   and message, not a traceback.
3. **UTF-8 output whatever the locale** (`:98-100`). The contracts use
   `ensure_ascii=False`, and `trial` reads the corpus as UTF-8
   (`trial.py:445`). A Latin-1 or ASCII stdout would give a bad file or a
   traceback.
4. **Write failures** (`:103-109`): full disk, broken pipe, closed stdout. Found
   by running real processes: `>&-` printed an `AttributeError` traceback in my
   first version. `/dev/full` and a closed pipe give one `error:` line and exit 2.
   The stream is closed after a failure, which matters only to an in-process
   caller.

## Rejected

- **fd-level redirect** (`os.dup2` of fd 1 onto fd 2 around the load) instead of
  `redirect_stdout`. It would also catch a plugin writing to fd 1 or
  `sys.__stdout__`, or a child process of a plugin. Cost: roughly ten lines in
  place of two:
  `saved = os.dup(1); os.dup2(2, 1); try: ... finally: sys.__stdout__.flush(); os.dup2(saved, 1); os.close(saved)`,
  plus a guard for a closed fd 1, plus `capfd` tests. Not done; the docs say
  "through Python's `sys.stdout`", so they claim no more than the code does.
  **This is the one hole in the invariant I know of.** Say if you want it closed.
- **Exit 4 for some refusals / parsing messages / new exception subclass**: ruled
  out by the brief.

## Known limits, not changed

- Ctrl-C still shows Python's `KeyboardInterrupt` traceback (as `trial` does).
- A write that fails part-way can leave a partial document; documented in ch.5.
- Ch.6 §6.6 still says "Export the corpus with `autobook export`". That is true,
  but `--contract corpus` is what makes the output a backtest input. The brief
  named only ch.5 and ch.9, so I left it.
- argparse still accepts abbreviated long options (`--source`), as `trial` does.
  If later commands should refuse them, `allow_abbrev=False` is the setting.

## Verification

- `nox -s gate`: success (fmt, lint, mypy strict, 491 passed / 1 skipped — the
  GnuCash-era module — licences, typos, docs). Python 3.14 only; CI runs 3.11-3.14.
- `engine/scripts/run-verify.sh`: **C4 PASS — 26 of 26 fail without the fix, all
  pass with it.**
- `engine/scripts/check-testenv-collect.sh`: PASS (Docker was available; 503
  tests collected).
- `gitleaks` over the touched files: no leaks. `git diff --check`: clean.
- Installed executable: the gate's editable install created
  `.nox/test-3-14/bin/autobook`. `export --help` (exit 0), a `coa` export of
  `tests/fixtures/synthetic/ledger.beancount`, a missing ledger (exit 2) and an
  unknown account (exit 2) behaved as expected. The brief still leaves this to
  you: `uv sync`, then `autobook export --help`.

## Refuting the test

**(a) Genuine red?** Yes. `run-verify.sh` reverted the production hunks: 26/26
failed, no collection error. All of them fail at the same spot
(`KeyError: 'scripts'`), which proves only that the command was missing. So I
also removed single guards from `cli.py`, one at a time:

| Mutation | Result |
|---|---|
| no stdout redirect | 1 failed |
| no catch-all | 2 failed |
| no unknown-account check | 4 failed |
| no UTF-8 reconfigure | 1 failed |
| no write guard | 2 failed |
| only the first source account passed on | 1 failed |
| something written before the contracts are built | 17 failed |

The tree was restored afterwards and matches `patch.diff`.

**(b) Production path?** Yes. The tests read `[project.scripts]["autobook"]` from
the real `pyproject.toml`, import that module and call that function. The reader,
Beancount, the contracts and `trial.main` are all real. The stand-ins are only
the faulty *output streams* (`_FullDisk`, `None`, an ASCII wrapper). Not covered:
the installed executable as a subprocess (see above).

**(c) Fixture includes the fault?** Yes. Real ledgers on disk with the actual
fault: a close before the open, an included file with `insert_pythonpath`, a
plugin that raises at import, one that calls `sys.exit(0)`, one that prints, a
missing path and a directory, and unknown accounts *beside* a valid one. The
success fixtures have renamed roots, two months and a non-ASCII memo. All
invented.

## Housekeeping

- The worktree index has intent-to-add entries for the two new files (needed for
  `git diff`).
- I created an empty `tests/` directory in this bundle by mistake. Harmless; I
  did not remove it.
- No external dependency was missing. Nothing pushed, no PR.
