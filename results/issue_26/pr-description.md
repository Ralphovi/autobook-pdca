## Summary
**User impact:** There is no `autobook` command yet. To get the chart of
accounts or the categorisation history (the `coa` and `corpus` contracts) out
of a Beancount ledger, for example to run the backtest on your own data, you
have to write Python against the reader by hand.

This PR adds the `autobook` command with its first subcommand,
`autobook export`. It reads the ledger without changing it and prints those
contracts. A failed run prints nothing to standard output and explains the
problem on standard error.

Reported in [#26](https://github.com/Ralphovi/autobook/issues/26).

## What to look at
- **The new command**: `src/autobook/cli.py`, registered as `autobook` in
  `pyproject.toml`. It reaches the ledger only through the existing reader and
  contracts and does not import `beancount`.
- **The documented behaviour**: the new `autobook export` subsection in ch.5
  §5.5 lists the flags, the output and the exit codes.
- **Try it:**
  ```sh
  uv sync
  autobook export --help
  autobook export --ledger main.beancount --source-account Aktiva:Girokonto
  autobook export --ledger main.beancount --source-account Aktiva:Girokonto \
      --contract corpus > corpus.json
  python -m autobook.pipeline.trial backtest --corpus corpus.json --out report \
      --max-distance 0.5 --min-margin 0.5 --normaliser-dir <dir>
  ```
  Try a broken ledger too, for example a `close` before its `open`. The command
  exits non-zero with empty standard output, and standard error lists the
  reader's `file:line: message` errors.

**Exit codes** (ch.5 §5.5): 0 on success; 2 for usage or configuration errors
(a missing flag, a `--ledger` that is not a file, a `--source-account` the
ledger does not open); **provisionally** 2 for load errors and refusals; 130 on
Ctrl-C. Proposal 0005 §4.3 gives some refusals code 4, but the reader raises
every refusal as the same exception, so this PR does not separate them. The
tests assert only "non-zero" for load errors and refusals, so the later change
that fixes the numbering can move them to 4 without breaking a test.

**Out of scope:** the `existing` contract (#35), every other subcommand,
moving the backtest under `autobook`, and the configuration file.

## Root cause
The reader (`autobook.book.reader.read`) already builds the `coa` and `corpus`
contracts, but nothing calls it from the command line. `pyproject.toml` had
no `[project.scripts]`, and ch.5 recorded that the `autobook` command "has no
module yet".

## Fix
- `pyproject.toml`: `[project.scripts] autobook = "autobook.cli:main"`.
- `src/autobook/cli.py` (new). `main(argv) -> int` has the same shape as
  `trial.main`. `export` calls `reader.read` once and builds every requested
  contract before it writes any. It writes each contract as the exact text from
  `coa_to_json` / `corpus_to_json`, one per line, default order `coa`, `corpus`.
- **Standard output is reserved for the contracts.** Loading a Beancount ledger
  runs its plugins, and a plugin can write to standard output. Before the load,
  the command keeps a copy of standard output for the contracts. It then points
  descriptor 1 and `sys.stdout` at standard error (or the null device if
  standard error is closed). Output from a plugin goes there whether it uses
  `sys.stdout`, the raw descriptor or C stdio, and whether it writes during the
  load or at process exit. Without this, `--contract corpus > corpus.json`
  could produce a file the backtest rejects.
- **Failures are reported without tracebacks.** Load errors are listed as the
  reader reports them. When Beancount embeds a Python traceback in a load error
  (a plugin that fails to import or crashes), the stack frames are removed and
  everything else is kept: each exception, chained causes, sub-exceptions of an
  exception group, and a syntax error's file and line. A plugin that exits or
  raises any other exception produces `cannot read the ledger: …` and exit 2.
  Ctrl-C, alone or inside an exception group, produces `error: interrupted` and
  exit 130.
- Docs: ch.5 package-layout table and §5.5 (`autobook export` flags, output,
  exit codes); ch.9 step 3 status.

## Verification
- **Claim:** `autobook export` prints exactly what the contracts serialise
  from one `reader.read` of the ledger, including accounts under renamed roots.
  - **Checked:** `src/autobook/cli.py:99-136` (`_export`) calls
    `reader.read` (`src/autobook/book/reader.py:200`), then `.coa()` /
    `.corpus()` (`reader.py:185-193`), then `coa_to_json` / `corpus_to_json`
    (`src/autobook/contracts.py:403`, `:350`).
  - **Test:** `tests/ledger/test_export.py:159`
    (`test_export_prints_the_readers_coa_and_corpus`, with and without `--json`)
    uses a ledger whose roots are renamed to `Aktiva`/`Ausgaben`.
- **Claim:** `--contract corpus` output is a valid backtest input.
  - **Checked:** `tests/ledger/test_export.py:179`, `:212`. The exported
    two-month corpus goes through `trial.main(["backtest", …])`, which returns 0.
- **Claim:** A failed run prints no contract, gives a reason on standard error
  with no traceback, and exits non-zero (2 for usage and configuration errors).
  - **Checked:** `cli.py:91-97` (`_fail`), `cli.py:351-363` (`main`).
  - **Tests:** load errors with `file:line` (`test_export.py:492`), refused
    ledger (`:505`), path that is not a file (`:897`), source account the
    ledger does not open (`:909`), missing or unknown arguments (`:930`),
    failing or exiting plugins (`:572`, `:664`, `:712`), syntax error keeps its
    location (`:769`), Ctrl-C as a real SIGINT to a subprocess (`:859`).
- **Claim:** Plugin output never reaches standard output alongside the
  contracts.
  - **Checked:** `cli.py:139-157` (`_sys_stdout_aside`), `cli.py:240-275`
    (`_stdout_kept`).
  - **Tests:** `test_export.py:292` (`print`), `:317` (raw descriptor and C
    stdio, subprocess), `:385` (at process exit), `:412` / `:448` (standard
    error closed).
- **Claim:** The command is the console script `pyproject.toml` declares.
  - **Checked:** `pyproject.toml:35-36`.
  - **Test:** each test reads `[project.scripts]["autobook"]` with `tomllib` and
    resolves it inside the test (`test_export.py:97-107`), so the test module
    loads on `main` without the fix.
- **Red → green:** with the production change reverted (the CLI module, the
  `pyproject.toml` entry and the docs), all 58 cases in
  `tests/ledger/test_export.py` fail. With the change applied, all pass.
  `nox -s gate` (format, lint, types, tests, typos, docs) passes, and the test
  environment collects every test module.
- **Not covered by the tests:** the *installed* `autobook` executable on
  `PATH`. The tests call the declared entry point in-process, plus subprocess
  runs through the same lookup. Check by hand with `uv sync` and
  `autobook export --help`.

## Known limitations / follow-ups
- **"One document per line" (security review, low):** memo text is written with
  `ensure_ascii=False`, so U+2028, U+2029 and U+0085 are not escaped. A line
  splitter that treats those as line breaks will split the default
  two-document output in the wrong place. Documents are always separated by
  `\n`. A follow-up should either say that in the docs or escape those code
  points.
- **Standard error closed and arguments missing:** argparse runs before
  standard output is set aside. So `autobook export` with its required flags
  missing and descriptor 2 closed writes its usage text to standard output. It
  still exits 2, which says the run failed.

Fixes #26
