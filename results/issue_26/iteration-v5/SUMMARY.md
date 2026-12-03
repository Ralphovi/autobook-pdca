# Result — issue 26 / autobook-export-command

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: The command for the reader's contracts is missing (a gap in functionality, not a regression). On `main`, `autobook.book.reader.read(main, source_accounts)` (`src/autobook/book/reader.py:200`) builds the `coa` (version 2) and `corpus` contracts from a Beancount ledger. Nothing on the command line reaches it. `pyproject.toml` declares no `[project.scripts]`, so no `autobook` command exists. There is no `autobook` CLI module: ch.5 says "The `autobook` command (section 5.5) has no module yet" and "only the backtest exists today". So step 2 (corpus, kNN, backtest) can only get a corpus from a real ledger by writing Python by hand. Proposal 0005 §4.2 and ch.5 §5.5 specify `autobook export`: "Print the reader's contracts (`coa`, `corpus`, `existing`), for inspection and for the trial", read-only.
- Success criterion: A new test module, `tests/ledger/test_export.py`, invokes the `autobook` command through the console-script entry point that `pyproject.toml` declares. It reads `[project.scripts]["autobook"]` with `tomllib`, resolves `module:function` with `importlib` **inside the test functions**, and calls the function with an argv list. The ledgers are synthetic, built in `tmp_path`, and use renamed root accounts (`option "name_assets" "Aktiva"` … `"Ausgaben"`, as `tests/ledger/test_reader.py:35-41`). The tests assert all of the following:
  **(1)** `autobook export --ledger <main> --source-account Aktiva:Girokonto` exits 0. Its standard output parses back through `autobook.contracts` (`coa_from_json` / `corpus_from_json`) to objects **equal to** `reader.read(main, (("Aktiva","Girokonto"),)).coa()` / `.corpus()`. The corpus must have at least one row, and the coa must include an account under a renamed root. The same holds with `--json` added.
  **(2)** `--contract corpus` prints exactly one `corpus` document. Written to a file, that output is accepted by `autobook.pipeline.trial.main(["backtest", "--corpus", <file>, "--out", <report>, "--max-distance", "0.5", "--min-margin", "0.5", "--normaliser-dir", <empty dir>])`, which returns 0.
  **(3)** A ledger with a load error (e.g. `2019-12-31 close Ausgaben:Lebensmittel` before its `open`, as `tests/ledger/test_reader.py:100-108`) exits **non-zero**. The test asserts `!= 0` only, not a specific code (see Scope › Failure). **Standard output is empty**, and standard error carries the reader's error (its `file:line` location).
  **(4)** A ledger the reader refuses (an included file that sets `insert_pythonpath`, as `tests/ledger/test_reader.py:177-186`) exits **non-zero** (asserted `!= 0` only), with empty standard output and a message on standard error. A `--ledger` path that does not exist (the reader raises `FileNotFoundError`, `reader.py:694-695`) exits **2**, with empty standard output and a message on standard error. Neither case raises a traceback.
  **(5)** A `--source-account` the ledger does not open exits 2 with empty standard output. Omitting `--ledger` or `--source-account` also exits 2. Here "exits 2" means the entry function returns 2 or raises `SystemExit(2)`, which is the code a console script exits with either way. The test accepts both and reads standard output and standard error with `capsys`. The two-month fixture in (2) matters: I checked on `main` that a two-row corpus read by `reader.read` from such a ledger round-trips through the contracts and that `trial.main backtest` returns 0 on it.
  With the production change reverted, every one of these tests fails; with it applied, all pass.
  **Not covered by this criterion:** the *installed* `autobook` executable. The tests resolve the function that `[project.scripts]` names and call it in-process. The gate runs with `PYTHONPATH=$WT/src` and does not reinstall the package, so it never creates the console script. Nothing here checks that an `autobook` binary exists on `PATH`, or that `autobook export …` as a subprocess exits with the function's code. That is a deliberate trade-off: it keeps RED a genuine in-test failure (see Falsifiability). The entry-point *declaration* is checked, since the test reads it from `pyproject.toml`. The installed executable is left to the human at sign-off (`uv sync`, then `autobook export --help`).
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: Add the `autobook` command, with exactly one subcommand, `autobook export`.
  **The command.** It is a console script declared in `pyproject.toml` `[project.scripts]` as `autobook = "<module>:<function>"`. The function takes `argv: Sequence[str] | None = None` and returns the exit code as an `int`, the shape of `trial.main` (`src/autobook/pipeline/trial.py:441`). It lives in a new module outside `src/autobook/book/` (proposal 0005 §3: one CLI for the whole program). That module must not import `beancount`: `tests/test_import_boundary.py` checks it. It reaches the ledger only through `autobook.book.reader` and `autobook.contracts`.
  **Inputs.** Proposal 0005 §4.5's configuration file does not exist yet, so the inputs are command-line flags, not configuration keys. `--ledger PATH` is the main ledger file (§4.5: "names the main ledger file"). `--source-account ACCOUNT` is repeatable and at least one is required; each value is a ledger account name as the ledger writes it (e.g. `Aktiva:Girokonto`), passed to `reader.read` as its component tuple (§4.5: per source "the ledger account"). No other inputs exist, and no configuration file is read or created.
  **Output.** Each contract is printed as the exact text `autobook.contracts.coa_to_json` / `corpus_to_json` return, one document per line. The default is `coa` then `corpus`. `--contract {coa,corpus}` selects one contract, so `--contract corpus > corpus.json` is directly a `trial backtest --corpus` input. Nothing else goes to standard output. `--json` is accepted (§4.2: every command accepts it). The output is already JSON, so the flag changes nothing.
  **Failure.** Every failure writes nothing to standard output and reports on standard error, with no traceback. There are two groups.
  *Usage or configuration errors* exit **2** (§4.3: "Usage or configuration error"; the issue: "Usage errors exit 2"). The tests pin this code. The group covers: argparse usage (including a missing `--ledger` or `--source-account`), a `--ledger` path that is missing or not a file (`FileNotFoundError` from `reader.py:694-695`), and a `--source-account` that is not an account the ledger opens (i.e. absent from the `coa`).
  *Ledger-content failures* exit **non-zero, with the code provisional**. They are `LedgerLoadError` and every `RefusedLedgerError` (including `EncryptedLedgerError`). The issue asks only for "a non-zero exit" here. §4.3 gives no code for a ledger that fails to load. It gives 4 to some refusals ("a ledger file changed during the run", `reader.py:295-297`; an include outside the snapshot or an absolute include, proposal 0005 §8), but `reader.py` raises all of these as one class, distinguished only by message text. **Decision for this slice:** `export` returns **2** for every ledger-content failure. This is a provisional code, not a claim on §4.3's meaning. The tests assert only `!= 0` for this group, so the slice that fixes the numbering (§4.3: "fixed when the first command that returns 3–7 lands") can move refusals to 4 without breaking a tested contract. Do must not parse refusal messages to choose a code. Do must not add an exception subclass to `reader.py` (out of scope). The codes 3–7 are not claimed here. On load errors, standard error carries the reader's own diagnostics (`file:line: message`). The issue asks for this, and the reader docstring says they "are for the user, and a caller decides where they go". This is interactive output to the user, like `review-file` on stdout, not a log (ch.8 §8.5). Every contract is built before any is written.
  **Docs currency (AGENTS.md, same PR).** Update `docs/design/architecture/05-building-block-view.md`: add a package-layout row for the new module, drop "has no module yet" and "only the backtest exists today", and document `export`'s flags and output in §5.5. Also document its exit codes there: 0 on success, 2 for usage or configuration errors, and 2 *provisionally* for load errors and refusals. Say plainly that the reader does not yet separate the refusals §4.3 assigns to 4, so they move to 4 when the numbering is fixed. Also update `docs/design/architecture/09-build-order-and-roadmap.md`, step 2's status: the reader and `autobook export` are built.
  / out of scope: the `existing` contract (#35, `export` gains it there), every other command (`init`, `propose`, …), moving `python -m autobook.pipeline.trial` under `autobook trial`, the configuration file (§4.5) and any config key, a `python -m autobook` entry (optional, not required), exit codes 3–7, any change to `reader.py` or `contracts.py` semantics, and any real ledger, memo, IBAN or name in a fixture.

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: likely-fix
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (46 of 46 failed), green with it
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — no security-relevant path touched
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Issue #26 adds a read-only `autobook export` command that emits the ledger reader’s `coa` and `corpus` JSON for inspection and backtesting.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm prior-art coverage for all five changed paths — the brief records CLI path and packaging searches, while the supplied one-commit snapshot cannot establish the test or documentation history (`brief.md:37`). |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed and its export tests retained, all 46 ran and failed at the missing console-script declaration (`tests/ledger/test_export.py:95`, `gate-logs/C4-verify.log:2401`). |
| C3 Change | PASS | The registered command covers the scoped read-only export and documents its two contracts and provisional ledger-failure status (`pyproject.toml:35`, `src/autobook/cli.py:67`, `docs/design/architecture/05-building-block-view.md:1014`). |
| C4 Verification (red→green) | PASS | Restoring the patch took the export suite from 46 failures to 46 passes and local `nox -s gate` passed with 511 tests. The frozen Docker run collected 523 tests (`gate-logs/C4-verify.log:2402`, `gate-logs/C4-ci.log:66`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Keep stdout isolated when stderr starts closed — the installed command exits 0 with a plugin notice before the corpus, which backtest rejects (`src/autobook/cli.py:197`, `src/autobook/cli.py:202`, `src/autobook/pipeline/trial.py:453`). |
| T1 Structure | PASS | The CLI reuses the reader and typed contract serializers, leaving ledger parsing and money semantics inside the tested ledger boundary (`src/autobook/cli.py:27`, `tests/test_import_boundary.py:46`). |
| T2 Shape | PASS | The read-only CLI uses the established reader trust boundary and adds no dependency, ledger write, or data destination. The frozen path scanner reported no security-relevant path touched (`src/autobook/cli.py:103`, `pyproject.toml:33`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | One ledger read supplies both documents, and the installed command’s single-corpus output fed backtest successfully with ordinary descriptors (`src/autobook/cli.py:103`, `tests/ledger/test_export.py:208`). |
| T4 Contribution | N/A | The PR description and commit message are drafted after Check. The contribution gate defers their substantive audit to publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Preserve literal multiline diagnostics that quote a traceback — a plugin-returned error lost its example header and file line, leaving the operator with altered troubleshooting instructions (`src/autobook/cli.py:50`, `src/autobook/cli.py:147`, `tests/ledger/test_export.py:635`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether the line-oriented output, diagnostics, and provisional exit statuses fit the intended operator and driver workflows — the installed command’s help and synthetic export-to-backtest worked, and the two reproduced cases qualify that result (`docs/design/architecture/05-building-block-view.md:977`, `docs/design/architecture/05-building-block-view.md:1014`). |

### Reproduced cases

- Ran the installed `autobook export --ledger <synthetic-ledger> --source-account Aktiva:Girokonto --contract corpus` with a callback that writes `plugin notice\n` to descriptor 1 using `os.write`. With stderr open, stdout matched the quiet ledger’s corpus byte for byte and the notice went to stderr. With `2>&-`, stdout began with the notice and export still exited 0. `trial backtest` rejected the resulting corpus with exit 2. When descriptor 2 is free, the call that saves stdout can allocate descriptor 2 itself, so `dup2(2, 1)` then leaves descriptor 1 on the original output sink (`src/autobook/cli.py:197`, `src/autobook/cli.py:202`).
- Used the existing synthetic plugin error pattern with a diagnostic containing `Expected log excerpt from the plugin manual:`, then a standalone `Traceback (most recent call last):`, a quoted `File "example.py", line 1, in example` frame, and the rest of the diagnostic. Export exited 2 with empty stdout and retained the outer `main.beancount:7` location. It removed the quoted header and file line and joined the prefix to the following text. The existing diagnostic test checks a standalone header without a following frame and a header with a frame after other text on the same line (`tests/ledger/test_export.py:638`, `src/autobook/book/reader.py:699`, `src/autobook/cli.py:147`).

### Evidence limits

- The independent reruns and installed smoke test used Python 3.14 and cached wheels. The Docker socket was inaccessible in this sandbox. The frozen log records the book image build step and successful collection, which is the Docker check this brief requires (`gate-logs/C4-testenv-collect.log:10`, `gate-logs/C4-testenv-collect.log:41`). The threat-model wrapper is instance-scoped, so the review used its captured result and inspected the changed paths (`gate-logs/T2-threat-model.log:2`, `gate-logs/T2-threat-model.log:10`).
- Queried local history by all five changed paths and got only the synthetic base commit. GitHub returned no closed, unmerged PRs, and the remote path-history endpoints were inaccessible. The brief records path checks for the CLI and an entry-point history search for packaging. Complete merged history by affected path remains unconfirmed (`brief.md:37`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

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

### Advisory — security-review

# Security review (advisory) — issue 26, `autobook export`

Attacker-reachable inputs this diff touches: **none that are new.** The command reads the user's own ledger, which the threat model counts as trusted ("the user's existing booking history"). It calls `reader.read` and prints the contracts. It also takes command-line flags from the user, whom the model trusts. Ledger plugins are code already running as the user, which the model puts out of scope. Memo text in the ledger was first written by a counterparty, so I followed it to the two places this diff sends it: standard output (the contracts) and standard error (load errors).

**No findings.** Here is what I checked:

- **Writes and approval.** `src/autobook/cli.py:215-245` writes nothing except the contract text. It goes to standard output, or to the saved copy of descriptor 1. The command does not open any ledger or staging file for writing and does not create a configuration file. Every failure path returns through `_fail` (`cli.py:210-212`) before `_write`, so nothing is printed on a failure. This matches the brief's invariant and AGENTS.md's "a refusal changes no ledger file". The patch does not touch the write path, the review file, `match_existing` or undo.
- **Counterparty text on standard output.** The contracts are serialised by `contracts.corpus_to_json` / `coa_to_json` (`src/autobook/contracts.py:351`, `:404`), which call `json.dumps`. With `ensure_ascii=False`, `json.dumps` still escapes `\n`, `"` and control characters. A memo such as `"X\n{\"name\":\"corpus\"…"` therefore cannot add a second JSON line or a fake row. The stream also stays at one document per line, which `trial backtest --corpus` depends on.
- **A plugin forging or adding to the corpus stream.** `_stdout_kept` (`cli.py:299-328`) points descriptor 1 at stderr for the rest of the process and writes the contracts to an `os.dup` copy. Since Python 3.4 that copy cannot be inherited, so a subprocess a plugin starts does not get it. Plugin code in the same process could still reach the copy, but that is code running as the user, which the model puts out of scope. The tests cover the accidental cases: `print`, writes to descriptor 1 and exit-time writes (`tests/ledger/test_export.py`, in the patch at lines 698-822). Without this, a misbehaving plugin could corrupt the corpus that feeds the kNN backtest.
- **Money.** The CLI never reads or converts an amount. Amounts go from the reader into the contracts unchanged, so the patch adds no float to any money path.
- **Privacy.** No model backend, network, log file or pack is involved. Load errors go to standard error as `file:line: message` (`src/autobook/book/reader.py:699-702`). They can contain ledger paths and account names. The brief settles that this is output to the user who ran the command, not a log (ch.8 §8.5), and `trial._fail` already sets that precedent. Under the model this is Low at most ("non-personal information in error messages"), so I am not raising it. Stack frames are removed (`cli.py:253-296`), so the command does not print a crash report. The test fixtures are synthetic: `BEISPIELMARKT`, `BEISPIELKIOSK`, renamed roots, and no IBANs.
- **Boundary.** `cli.py` imports only `autobook.book.reader` and `autobook.contracts`, with no `beancount`, and starts no other program. The import-boundary test runs in the C4-ci gate, which passed.
- **Crash or hang from input.** Exceptions from the load, including `SystemExit` from a plugin, are caught at `cli.py:228-234`, and Ctrl-C at `cli.py:402-404`. `_write_all` (`cli.py:378-389`) raises on a stream that would block instead of spinning. Resource use is proportional to the ledger, and the command loads it once.
- **Tests.** C4-verify shows all 46 tests failing without the fix and passing with it. The tests cover the unfriendly cases: a load error, a refused ledger, plugin output on stdout, on descriptor 1 and at exit, and frames removed from a traceback. That is more than the friendly path.

Context, not a finding about this patch: `threat_model.md` still describes the earlier GnuCash design, and the T2 gate correctly reported no security-relevant path touched. This diff does not need to change it.
<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Confirm prior-art coverage for all five changed paths — the brief records CLI path and packaging searches, while the supplied one-commit snapshot cannot establish the test or documentation history (`brief.md:37`).
- [ ] C5 Causal adequacy — Keep stdout isolated when stderr starts closed — the installed command exits 0 with a plugin notice before the corpus, which backtest rejects (`src/autobook/cli.py:197`, `src/autobook/cli.py:202`, `src/autobook/pipeline/trial.py:453`).
- [ ] T5 Judgment — Preserve literal multiline diagnostics that quote a traceback — a plugin-returned error lost its example header and file line, leaving the operator with altered troubleshooting instructions (`src/autobook/cli.py:50`, `src/autobook/cli.py:147`, `tests/ledger/test_export.py:635`).
- [ ] Validation — fitness-to-purpose — Decide whether the line-oriented output, diagnostics, and provisional exit statuses fit the intended operator and driver workflows — the installed command’s help and synthetic export-to-backtest worked, and the two reproduced cases qualify that result (`docs/design/architecture/05-building-block-view.md:977`, `docs/design/architecture/05-building-block-view.md:1014`).
- [ ] **With standard error closed, plugin output reaches standard output and the run still exits 0.** The cause is `src/autobook/cli.py:197` and `:202`.
- [ ] **An `OSError` from a plugin is reported as if it were about the ledger path, with no context.** The cause is `src/autobook/cli.py:107`.
- [ ] **The exit-code mapping contradicts itself and puts exit 2 on a condition the design and the reader assign to exit 4.** Scope › Failure maps "`RefusedLedgerError` (including `EncryptedLedgerError`)" to exit **2** as a blanket rule. The next sentence says "The codes 3–7 are not claimed here, including 4 for 'a ledger file changed during the run'". On `main`, though, that exact condition *is* a `RefusedLedgerError`: `src/autobook/book/reader.py:265-267` (`# How often a load is retaken when the files change under it (proposal 0005, section 8: up to three times, then exit 4)`) and `reader.py:295-296` (`raise RefusedLedgerError(f"the files under {path} changed while it was loading, {_ATTEMPTS} times")`). Proposal 0005 §8 step 1 (sources/0005 l.1137) says "up to three times, then exit 4". §4.3 / ch.5 §5.5 (`05-building-block-view.md:965`) lists "a ledger file changed during the run" under **4**. The brief therefore ships `autobook export` returning 2 for a case the brief itself says it does not claim and the design pins to 4. The CLI cannot tell this refusal apart from the others: they share one exception class and differ only in message text. The planner needs to choose one of these and write it into the brief: (a) a distinct exception/attribute in `reader.py`, which conflicts with the out-of-scope line "any change to `reader.py` … semantics"; (b) an explicit, documented decision that `export` returns 2 for *all* refusals until the numbering slice; or (c) widening the claim. As written, Do will hit this contradiction. Check cannot judge either outcome as right, because the brief asserts both.
- [ ] **Load errors → exit 2 goes beyond the issue and stretches §4.3's meaning.** The thread asks only for "a non-zero exit" on load errors and refusals. It pins 2 only for usage errors: "Usage errors exit 2 (§4.3)". Its Done-when is "on a ledger with a load error, exits non-zero". The brief hard-codes **2** for `LedgerLoadError` and an unknown source account, and criterion (3) asserts "(2)". §4.3 (sources/0005 l.254) defines 2 as "Usage or configuration error". A ledger that fails to load is neither. The brief's own Difficulty line says "the CLI surface and exit-code semantics set the convention later commands follow". So this slice quietly fixes a code meaning that §4.3 says is "fixed when the first command that returns 3–7 lands". Either have the maintainer confirm 2 for ledger-content failures, or loosen criterion (3)/(4) to "non-zero, empty stdout" as the issue words it. Otherwise later slices have to break a tested contract.
- [ ] **Criterion (1)–(5) never exercises the actual console-script process.** The success criterion calls the function that `pyproject.toml` names, in-process, and treats a raised `SystemExit(2)` and a returned 2 as the same thing. Nothing checks that the installed `autobook` executable exists or that `autobook export …` exits with the code the function returns. That is the observable behaviour the issue asks for ("invoking the command"). This is acceptable as a deliberate trade-off (it keeps RED a genuine in-test failure, as Falsifiability argues). But the brief should say plainly that it does not verify the installed entry point, so a reviewer does not read criterion (1) as covering it.
- [ ] size backstop — this slice is behaving oversized: 4 round(s) already spent (threshold 2). Recommend answering `iterate-plan` at sign-off and authoring the split in the re-plan (`pdca split`), rather than `iterate-do`: a slice that is too big yields implementation-shaped findings every round, and splitting authors briefs, which is Plan's beat.

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass (stub oracles).
- Unproven / needs manual run: anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: iterated-to-Do
- Iteration delta (if iterating): Human rejected at sign-off (round 5): fix the two open implementation issues in src/autobook/cli.py, each with a test that fails before the fix. Keep the rest of the design, the CLI surface and the round-3/4 fixes as they are. 1. Closed stderr leaks plugin output into the contracts (§6 C5 / adversary #1). In _stdout_kept, when descriptor 2 is closed at start (`2>&-`, cron, supervisors), os.dup(1) returns 2, so os.dup2(2, 1) points descriptor 1 back at the real stdout: plugin output lands before the JSON, exit 0, and trial backtest rejects the corpus. Take the saved copy at descriptor 3 or higher (fcntl.fcntl(1, fcntl.F_DUPFD_CLOEXEC, 3)), and if descriptor 2 is not open, point descriptor 1 at os.devnull instead of at stderr. Add a subprocess test that runs the command with stderr closed and a plugin that os.write(1, ...)s, and checks that stdout holds only the JSON. 2. A plugin's OSError is misreported as a ledger-path error (§6 adversary #2). The bare `except OSError` around reader.read also catches OSErrors a plugin raises (e.g. open('/nonexistent/thing')), printing only `error: [Errno 2] ...` with no context. Keep the bare-path report only for the reader's own missing/not-a-file --ledger case (FileNotFoundError from the path check, reader.py:694-695); route every other OSError through the `cannot read the ledger:` branch. Exit code stays 2. Add a test with a plugin that raises OSError on import and asserts the `cannot read the ledger` prefix. Unchanged: the T5 traceback-stripping rule (a quoted header followed by a File "...", line N frame at the start of a line is stripped) is the human's own round-3/4 rule and stays as is. Not a re-plan: the slice is one command; the size backstop's iterate-plan does not apply.
- By / date: Eduard Ralph / 2026-12-02

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 3 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
