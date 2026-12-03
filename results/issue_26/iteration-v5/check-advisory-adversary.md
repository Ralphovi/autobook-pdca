# Adversarial review: issue 26, `autobook export` (iteration 5)

**Evidence re-run.** I ran `tests/ledger/test_export.py` against the patched tree at `$PDCA_TARGET`, using the gate's own venv (Python 3.14.4, Beancount 3.2.3) with `PYTHONPATH=target/src`. All 46 passed, which matches `gate-logs/C4-verify.log:12`.

The red leg in that log is genuine:
- Every one of the 46 fails inside the test. The cause is `KeyError: 'scripts'` from the `[project.scripts]` lookup (`tests/ledger/test_export.py:95`, `:44`), not a collection error.
- The test module imports only modules that exist on `main` at module level (`:27-29`).
- The production path is exercised: the in-process tests resolve `autobook.cli:main` from `pyproject.toml`. The installed command writes to a copy of descriptor 1; the subprocess tests reach that path (`:381-400`, `:686-720`), and the `capsys` tests do not.

## Findings

- NEEDS-HUMAN [impl] — **With standard error closed, plugin output reaches standard output and the run still exits 0.** The cause is `src/autobook/cli.py:197` and `:202`.
  - Run it as `autobook export --ledger main.beancount --source-account Aktiva:Girokonto --contract corpus 2>&-`, on a ledger whose plugin calls `os.write(1, b'NOISE\n')`.
  - Descriptor 2 is free, so `os.dup(1)` returns 2. That makes `kept` descriptor 2, a copy of real stdout. `os.dup2(2, 1)` then points descriptor 1 back at real stdout.
  - Reproduced: standard output was `NOISE\n{"contract": "corpus", …}` with rc=0. A `trial backtest --corpus` would reject that file.
  - This breaks the brief's invariant ("exactly what `autobook.contracts` serialises … or else nothing at all"). It also breaks the claims in the module docstring (`cli.py:7-10`, `:182-186`) and ch.5 §5.5 ("Whatever else is written to standard output … goes to standard error").
  - Possible fixes: take the copy at descriptor 3 or higher (`fcntl.F_DUPFD_CLOEXEC`, 3), or check that descriptor 2 is open before relying on it. Point descriptor 1 at `/dev/null` when it isn't.
  - Narrow trigger: cron, or a supervisor started with closed descriptors. No test covers it.
- NEEDS-HUMAN [impl] — **An `OSError` from a plugin is reported as if it were about the ledger path, with no context.** The cause is `src/autobook/cli.py:107`.
  - A plugin whose import runs `open('/nonexistent/thing')` produces only `error: [Errno 2] No such file or directory: '/nonexistent/thing'` (rc=2, reproduced).
  - The message has no "cannot read the ledger" prefix and doesn't name the plugin. A user reads it as a wrong `--ledger` or include path.
  - The bare `except OSError` around `reader.read` is meant for the reader's `FileNotFoundError` (`reader.py:695`). It also catches anything a plugin raises at import time. Beancount only turns `ImportError` into a load error.
  - Possible fix: catch `FileNotFoundError` from `_absolute` only, and send other `OSError`s through the `cannot read the ledger:` branch at `cli.py:109-113`.
  - The exit code (2) doesn't change, so this is a diagnostics fix only. Low severity.

## Considered and not raised

- **Calling `main` twice in one process.** I ran `main([...])` twice in one process, writing to a real descriptor 1, without restoring it. The second run's contract went to **stderr**, stdout stayed empty, and both runs exited 0. This follows from the round-4 sign-off instruction to "leave descriptor 1 pointing at stderr for the rest of the process". It is documented at `cli.py:191-192` and `:275-276`, so it is settled and I don't raise it. A future in-process dispatcher, for example a driver, inherits this.
- **The traceback stripper (`cli.py:50-55`, `:132-175`).** I tried several inputs. None broke it in a way the human's round-3 and round-4 rules don't already accept, so I don't raise them.
  - Chained exceptions, nested exception groups with `|` margins, and Beancount's extra `\n  ` indent are handled.
  - A `SyntaxError` location at frame depth is kept.
  - A message that quotes a whole header followed by a `File "…", line N, in …` frame at the start of a line is still stripped. That is the human's own rule ("match the header only at the start of a line"), and the text looks exactly like a real traceback.
- **Partial output from a failed or interrupted write (`cli.py:227-254`).** A broken pipe, a full disk, a non-blocking pipe (`BlockingIOError`, `:267`) or Ctrl-C during the write can leave partial output. The human accepted this case at round 3, and it is documented.
- **Rubric surfaces.**
  - Boundary: `cli.py` imports only `autobook.book.reader` and `autobook.contracts`, not `beancount`.
  - No ledger writes.
  - No money arithmetic.
  - No new dependency.
  - Fixtures are synthetic.

I tried to break the red→green evidence, the success-criterion paths (1)–(5) and the Ctrl-C and exit-time output paths, and could not. The only concrete break is the closed-stderr case above.

<!-- pdca:leaf-complete -->
