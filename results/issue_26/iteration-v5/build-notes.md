# Build notes — issue 26 / autobook-export-command (iteration 5)

Built on `main` @ `3c76fbe`, in `$PDCA_WORKTREE`. "main `:N`" means the pre-patch
tree. "patched `:N`" means the tree with `patch.diff` applied. `patch.diff` is the
whole change against `main` (five files).

This iteration starts from `iteration-v4/patch.diff`, applied unchanged. As the
round-4 sign-off asks, it fixes the three open items in `src/autobook/cli.py`, each
with a test that fails before the fix. The CLI surface, the round-3 fixes and the rest
of the design are kept. Changes from v4: `cli.py` +83/−70 (about 25 of those lines
are `_export`'s body indented one level under the new `with`), the test file
+147/−53, ch.5 +15/−10. Anything not listed below is as `iteration-v4/build-notes.md`
describes it.

## 1. Plugin output reached stdout after the JSON (§6 #5; settles #2)

**Cause.** v4 `_stdout_to_stderr` pointed descriptor 1 back at the real stdout when
the load ended. Anything written to descriptor 1 after that point landed after the
JSON, with exit 0. That covers a buffer a plugin keeps itself and that is written out
at exit or on GC, an `atexit` handler, and C stdio flushed at `exit()`. v4's
`fflush(NULL)` only covered C stdio, and only while the `ctypes` lookup worked.
Reproduced on v4 with the new tests: stdout was the corpus line, then `held in its
own buffer` (own writer) or `said at exit` (at-exit).

**Fix (the human's remedy).** `_stdout_kept()` (patched `src/autobook/cli.py:178-207`),
entered at the start of the export (patched `:97`):
- It flushes Python's pending stdout text (`:194`, kept from v4).
- It takes `os.dup(1)` and wraps it unbuffered (`:197`).
- It points descriptor 1 at standard error with `os.dup2(2, 1)` (`:202`) and never
  puts it back.
- The contracts are written to the saved copy: `_write(text, kept)` (`:227-254`) with
  `_write_all` (`:257-268`, v4's partial-write loop).
- When the export ends, `sys.__stdout__` is flushed (`:205`) and the copy is closed
  (`:206-207`).

From the load on, every way to descriptor 1 goes to stderr, whenever it is written.
`print()` during the load still goes through `contextlib.redirect_stdout(sys.stderr)`
(`:102`).

**One reconciliation the remedy needs: in-process callers.** The brief makes the
criterion tests call the entry point in-process and read stdout with `capsys`
(brief (5)). There `sys.stdout` is pytest's in-memory stream, not descriptor 1. Writing
to the saved descriptor would bypass it, and criterion (1) would fail.

So the destination is decided before the load, by `_on_descriptor_1(sys.stdout)`
(`:203`, `:210-216`):
- If `sys.stdout.fileno() == 1`, as in the installed console script, the contracts go
  to the saved copy.
- Otherwise the caller has pointed `sys.stdout` elsewhere (capsys, `redirect_stdout`,
  the write tests' custom streams). The contracts go there, exactly as in v4,
  including round-3 fix 4 (bytes under the text layer).

Descriptor 1 is redirected for good in both cases. This is a deterministic `fileno()`
check, not a capability probe: `None`, in-memory and closed streams all say "not
descriptor 1".

Deciding before the load has a side benefit. In the installed command, a plugin that
closes `sys.__stdout__` no longer stops the output: v4 exited 2, and now it exits 0
with the full JSON. The comment of `test_output_to_a_stream_a_plugin_closed_is_reported`
(patched `tests/ledger/test_export.py:794-795`) now says what that test covers: the
caller's own stream.

**The fflush probe is gone (settles §6 #2).** With descriptor 1 never put back, C's
stdio buffer reaches stderr whenever it is flushed. So `_flush_c_stdio`, `import
ctypes` and both call sites are removed (v4 `cli.py:17`, `:181`, `:195`, `:200-215`;
19 lines). Production code no longer touches libc.

My v4 start-of-run `fflush` only kept an *in-process caller's* own unflushed C output
on stdout. In the installed command nothing writes C stdio before `main`. Its test,
`test_what_was_printed_through_c_stdio_before_stays_on_standard_output` (v4
`test_export.py:338-356`, 19 lines), is removed with it.

Cost of keeping it instead: the same 19 lines plus the test, and a silent capability
probe that the human's remedy exists to retire. With it gone, such a caller's pending
C output goes to stderr, like everything written to descriptor 1 after the call. The
`_stdout_kept` docstring states this.

**The in-process side effect is stated, not hidden.** Descriptor 1 stays on stderr
after `main` returns, which the human asked for ("for the rest of the process"). The
`main` docstring (`:271-277`) and the `_stdout_kept` docstring (`:180-193`) say so,
along with who restores it. ch.5 says so too (patched `05-building-block-view.md:999-1001`).

In the test module, an autouse fixture `descriptor_1_restored` (patched
`tests/ledger/test_export.py:136-148`) restores descriptor 1 after each test. Pytest's
default fd capture already does this between phases, so the fixture only matters
under `-s` or `--capture=sys`. Without it, pytest's own report would go to stderr for
the rest of that session.

**Test.** `test_what_a_plugin_writes_out_as_the_process_ends_stays_off_standard_output`
(patched `test_export.py:344-400`) has three cases:
- `c-stdio`: v4's C-stdio subprocess test, folded in, so round-3 fix 1's test stays.
- `own-writer`: a module-level `out = open(1, 'w', closefd=False)` that writes in
  `run()`.
- `at-exit`: `atexit.register(os.write, 1, b'said at exit\n')` registered in `run()`.

Each runs as its own process with `--contract corpus`, stdout a pipe. The new helpers
`command`/`environment` (`:116-126`) build it the way the console script does.
Asserted: exit 0, stdout exactly the corpus line of the same ledger without the plugin
(`quiet_corpus`, `:129-133`, so the plugin never runs in the pytest process), and the
plugin's text on stderr.

## 2. No test pinned the `_TRACEBACK` anchor (§6 #6)

No code change: `_TRACEBACK` (patched `cli.py:50-55`) is v4's. Two cases were added to
`test_a_load_error_that_only_mentions_a_traceback_is_shown_whole` (patched
`test_export.py:641-646`, ids `:652-653`):
- `after-words-above-a-frame`: the adversary's message, verbatim,
  `memo: Traceback (most recent call last):\n  File "a", line 1, in b\nTail`. It pins
  the `^` half.
- `after-beancounts-words-on-a-later-line`: `memo\nError applying plugin "a":
  Traceback (most recent call last):\n  File "a", line 1, in b\nTail`. Removing only
  `\A` would let Beancount's prefix match on any line; the human's single case does
  not catch that, so this case pins the `\A` half.

The test asserts stderr is exactly the reader's message, whole (`:683`).

## 3. Ctrl-C printed a full traceback (§6 #3)

**Fix.** `main` (patched `cli.py:271-283`) wraps argument parsing and the export in
`try … except KeyboardInterrupt`. It writes `error: interrupted` to stderr and returns
`_EXIT_INTERRUPTED = 130` (`:38-40`). Argparse's `SystemExit` still passes through.

On the way out:
- `redirect_stdout` restores `sys.stdout`.
- The reader's `with _LOADING, decimal.localcontext(...)` releases its lock (main
  `src/autobook/book/reader.py:274`).
- `_stdout_kept` closes the copy.

Beancount catches only `Exception` around a plugin, so a `KeyboardInterrupt` gets
through to us (Beancount 3.2.3 `loader.py:691`, `:721`). I checked that `reader.py`
catches nothing broader (main `:281`, `:291`, `:373`, `:521`).

I write the message inline rather than widening `_fail`, so that `_fail` stays the
shape of `trial._fail` (main `src/autobook/pipeline/trial.py:411-413`).

The interrupt can also land while the output is being written. Then part of it can be
left behind, the same accepted exception as a failed write. ch.5 says so (patched
`05-building-block-view.md:1010-1012`). Exit code 130 is documented in ch.5's export
table (`:1021`), as AGENTS.md's docs-currency rule requires for a new exit code.

**Test.** `test_an_interrupted_load_prints_no_contract` (patched
`test_export.py:686-720`) sends a real SIGINT to the command running as its own
process:
1. The plugin touches a marker file, then sleeps.
2. The test polls for the marker (bounded at 60 s, and stopping early if the child
   exits), then sends `SIGINT`.
3. It asserts exit 130, empty stdout, and stderr exactly `error: interrupted\n`.

The child runs `CTRL_C_HANDLED` (`:49-52`) first, which installs
`signal.default_int_handler`. Python installs that handler at startup only if SIGINT
is not already ignored, and a runner that starts the suite as a background job
(non-interactive `&`) hands it down ignored. Without the line, the test would hang on
such a runner. A terminal's Ctrl-C reaches a foreground command, which has the
handler, so this is what the user's command has. The production path (signal →
`KeyboardInterrupt` → `main`'s handler) is real.

## Rejected alternatives (with cost)

- **Always writing to the saved descriptor (the remedy taken literally).** This is the
  `always-kept` mutation below. It fails 12 in-process tests, criterion (1)'s and (2)'s
  among them, because their `capsys` stream is not descriptor 1. Its cost is breaking
  the success criterion.
- **Restoring descriptor 1 from an `atexit` handler registered before the load.**
  Handlers run in reverse order of registration, so plugin handlers would still go to
  stderr. But Python flushes `sys.stdout`, finalises plugin modules (and the writers
  they keep), and libc flushes stdio all *after* `atexit` has run, so those would reach
  stdout. It is the v4 hole moved later. The human ruled this class out ("Restoring
  fd 1 after the load cannot fix this").
- **Blocking SIGINT during the write** (`signal.pthread_sigmask`, ~6 lines) so that an
  interrupt cannot cut the output. A Ctrl-C would then surface after a complete write,
  giving full output with exit 130, which is worse than partial output plus a clear
  error. The human accepted partial output on a failed write and said not to rework it.
- **Re-raising SIGINT with the default action** (the wait-and-cooperative-exit idiom:
  `signal.signal(SIGINT, SIG_DFL); os.kill(os.getpid(), SIGINT)`). The process would
  die "by signal", which some shells prefer. But it kills an in-process caller,
  including the test process, and the human asked for 130.
- **A separate in-process KeyboardInterrupt test** (a plugin doing `raise
  KeyboardInterrupt`). Before the fix, the exception escapes the test and pytest
  aborts the whole session instead of reporting a red. The real-signal subprocess test
  catches the same regression cleanly and matches the reviewer's reproduction.

## What a test cannot reach (stated, not claimed)

- **Late output to the caller's stream, in-process only.** A thread a plugin starts
  that calls `print()` after the load reaches the caller's `sys.stdout` when it is not
  descriptor 1 (a capsys stream). In the installed command `sys.stdout` is descriptor
  1, which goes to stderr. Fixing it in-process would mean keeping `sys.stdout`
  redirected after `main` returns.
- **A non-blocking stdout.** `O_NONBLOCK`, shared between `dup`s, makes a full pipe
  raise `BlockingIOError`, which is reported with exit 2 and may leave partial output.
  This is unchanged from v4 and falls under the accepted write-failure exception.
- **Python versions.** 3.11 is not installed here. CI's 3.11 leg runs the tests. The
  new code uses only `os.dup`, `os.dup2`, `open(fd, "wb", buffering=0)` and
  `KeyboardInterrupt`, all unchanged since 3.4. mypy (`python_version = "3.11"`,
  strict) passes on src and tests.
- **The installed executable** is out of the criterion, as the brief says. I also
  checked it myself (see Verification). For the human: `uv sync`, then
  `autobook export --help`.

## Verification

- **C4, `engine/scripts/run-verify.sh`** (the project's runner;
  `PDCA_BUNDLE`/`PDCA_WORKTREE` set) on the final `patch.diff`: **PASS — red without
  the fix (46 of 46 failed), green with it (46 passed)**. There were 0 import or
  collection errors on both legs. Every red is `KeyError: 'scripts'` inside the test:
  42 in-process, and 4 in the subprocess children, where it surfaces as the child's
  stderr in the assertion message.
- **`engine/nox.sh gate`** on the final tree: success for all eight sessions (fmt,
  lint, mypy strict on 50 files, test-3.14 with 511 passed / 1 skipped / 7 deselected,
  licences, typos, docs).
- **The target's commit hooks.** `pre-commit run --files <the 5 files>` passed:
  forbid-machine-local-files skipped (no match), gitleaks, and gitleaks on staged
  blobs. `gitleaks stdin` over `patch.diff` found no leaks. `git diff --cached --check`
  is clean. Ruff 0.14.2 (the gate's pin) leaves both Python files unchanged.
- **Clean apply.** `patch.diff` applies to a pristine `git archive 3c76fbe` (with git's
  repository discovery fenced off) and reproduces all five worktree files byte for
  byte. The worktree index equals `patch.diff`.
- **The installed console script**, `.nox/test-3-14/bin/autobook`, which pip generated
  from `[project.scripts]` (scratch scripts in `.scratch/installed*.sh`):
  - `export --help` exits 0.
  - With each of the own-writer, at-exit and C-stdio plugins, `--contract corpus >
    corpus.json` exits 0, the file is byte-identical to the plugin-free export, the
    plugin text is on stderr, and `python -m autobook.pipeline.trial backtest --corpus
    corpus.json …` exits 0.
  - SIGINT during the load: exit 130, 0 bytes on stdout, stderr `error: interrupted`.
  - A plugin that closes `sys.__stdout__`, or `os.close(1)`: exit 0, full JSON.
  - `PYTHONUNBUFFERED=1`: byte-identical output.
  - A 665 KB corpus through a pipe to a reader that waits 2 s: byte-identical.

## Refuting the test

**(a) Genuine red? Yes, at three levels.**
1. **C4's red leg** reverts every production hunk, and all 46 tests fail inside the
   tests, with no collection error.
2. **Against v4's `cli.py`** (this iteration's tests with v4's production code, run
   through `run-verify.sh`'s green leg), exactly three tests failed, each for its own
   reason. The other 43 passed. The two anchor cases pass on v4, because v4 has the
   anchor; mutations 3–5 below show they bind it.
   - `own-writer`: stdout was the JSON plus `held in its own buffer`.
   - `at-exit`: stdout was the JSON plus `said at exit`.
   - `interrupted`: returncode −2 and a `KeyboardInterrupt` traceback.
3. **Mutations of the final code**, one at a time, each through `run-verify.sh` with a
   scratch bundle (`.scratch/mutate.py`; the file was restored from the index after
   each). Every mutation was killed, by exactly the tests named:

   | Mutation | Tests that failed |
   |---|---|
   | put descriptor 1 back at the end (`dup2(kept, 1)`) | `c-stdio`, `own-writer`, `at-exit` |
   | no `except KeyboardInterrupt` | `interrupted` |
   | anchor removed (`\A` and `^`) | both new anchor cases |
   | `\A` only removed | `after-beancounts-words-on-a-later-line` |
   | `^` only removed | both new anchor cases |
   | contracts always through `sys.stdout` | `c-stdio`, `own-writer`, `at-exit` |
   | contracts always to the copy | 12 in-process tests, criterion (1) and (2) among them |
   | no `os.dup2(2, 1)` | the descriptor-1 test, `c-stdio`, `own-writer`, `at-exit` |
   | no flush of `sys.__stdout__` at the end | the descriptor-1 test |

**(b) Production path? Yes.**
- Every in-process test reads `[project.scripts]["autobook"]` from the real
  `pyproject.toml`, imports what it names and calls it.
- The subprocess tests do the same lookup in a child, as the console script does.
- What runs is real:
  - Beancount's loader and plugin runner
  - the reader, the contracts and `trial.main`
  - real descriptors: a pipe in the child, `capfd` in-process
  - real libc stdio, a real `atexit`, a real file object on descriptor 1
  - a real SIGINT delivered by the kernel
- The only stand-ins are the *caller's* output streams in the write tests (`_FullDisk`,
  `_Trickle`, in-memory wrappers), as in v4. They stand in for the caller's stdout, not
  for production code.

**(c) Fixture includes the fault? Yes.**
- The late-write plugins really write through their own buffered writer, through
  `atexit`, and through libc, into a real pipe.
- The interrupt test really signals the process while a plugin runs. It asserts that
  the marker exists, so the signal hit during the load and not before or after it.
- The anchor messages are first asserted to reach the reader's errors verbatim (patched
  `test_export.py:677`).

All ledgers, memos and plugin texts are invented: `BEISPIELMARKT`, renamed roots,
`main.beancount:7`.

## Changes (whole patch)

| File | Where | What |
|---|---|---|
| `src/autobook/cli.py` (new) | patched `:1-283` | `main(argv) -> int` and the one subcommand `export`. New in iteration 5: `:7-10`, `:38-40`, `:94-124` (the `with _stdout_kept()`), `:178-216`, `:227-268`, `:271-283`. Removed: `ctypes` and `_flush_c_stdio` |
| `tests/ledger/test_export.py` (new) | patched `:1-817` | 46 test cases. New or changed in iteration 5: `:1-8`, `:10-29`, `:49-52`, `:116-148`, `:344-400`, `:641-653`, `:686-720`, `:794-795`. Removed: the v4 C-stdio-before test. Copies are at the bundle root and under `tests/ledger/` |
| `pyproject.toml` | main `:34`, patched `:35-36` | `[project.scripts] autobook = "autobook.cli:main"` (unchanged from v4) |
| `docs/design/architecture/05-building-block-view.md` | main `:26`, `:37-39`, `:972-973` | package row; §5.5 `autobook export`. Iteration 5 rewrites Output (patched `:996-1012`: stdout kept, descriptor 1 left on stderr, Ctrl-C, partial output) and adds the 130 row (`:1021`) |
| `docs/design/architecture/09-build-order-and-roadmap.md` | main `:46` | step 2 status (unchanged from v4) |

Peers mirrored (as in v4):
- `trial._parser` / `_fail` / `main` (main `src/autobook/pipeline/trial.py:389`,
  `:411-413`, `:441`)
- `reader.read`, `.coa()`, `.corpus()` (main `src/autobook/book/reader.py:200`,
  `:185`, `:190`); `FileNotFoundError` at `:694-695`
- `coa_to_json` / `corpus_to_json` (main `src/autobook/contracts.py:403`, `:350`)
- fixtures: main `tests/ledger/test_reader.py:35-58`
- the in-process call: main `tests/test_backtest.py:111-125`

## Housekeeping

- Scratch files (logs, mutation driver, installed-command scripts, pristine trees) are
  in `$PDCA_WORKTREE/.scratch/`. The repository's `info/exclude` lists it, so it is not
  in the diff or the index. I left it for the harness. No `rm` was run.
- The worktree index holds the full patch, staged, and equals `patch.diff`.
- No external dependency was missing. Docker is needed only by `C4-testenv-collect`,
  as the brief records. Nothing was pushed, and no PR was opened.
- `deferred-findings.json` is empty (`{"items": []}`), and no deferred item was
  touched. Partial output on a failed write is unchanged, as ruled at the round-3
  sign-off.
