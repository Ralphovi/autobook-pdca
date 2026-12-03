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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (26 of 26 failed), green with it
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

Review of issue #26, which adds a read-only `autobook export` command for inspecting a Beancount ledger and supplying its corpus to the backtest.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm the brief's merged-history coverage for the affected paths — the CLI contract is testable and GitHub returned zero closed unmerged PRs, but the disposable target contains one base commit and cannot corroborate the upstream path-history search (`brief.md:37`, `pyproject.toml:35`, `src/autobook/cli.py:113`). |
| C2 Reproduction (red pre-fix) | PASS | With the production hunks stashed, all 26 tests ran and failed at the missing script declaration, reproducing the absent command without collection errors (`tests/ledger/test_export.py:64`, `gate-logs/C4-verify.log:14`). |
| C3 Change | NEEDS-HUMAN | Decide whether the all-or-nothing guarantee ends before writing to stdout — an installed run with a broken pipe exited 2 after emitting a complete `coa` and the start of `corpus`, and the patch documents this exception to the brief (`brief.md:19`, `src/autobook/cli.py:101`, `docs/design/architecture/05-building-block-view.md:1002`). |
| C4 Verification (red→green) | PASS | Independent rerun gave 26 failures before the fix and 26 passes after restoration. The host suite passed 491 tests, and the frozen Docker gate collected 503 tests (`gate-logs/C4-verify.log:927`, `gate-logs/C4-ci.log:65`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | NEEDS-HUMAN | Decide whether encoding at the first write can eliminate the stream-type probe — an in-process export left the caller's ASCII stream configured as UTF-8 and changed its error handler from `backslashreplace` to `strict` (`src/autobook/cli.py:99`, `tests/ledger/test_export.py:172`). |
| T1 Structure | PASS | The packaged command stays outside the ledger package and delegates ledger interpretation and contract serialization to their existing owners, preserving the import boundary (`pyproject.toml:36`, `src/autobook/cli.py:23`, `src/autobook/cli.py:77`). |
| T2 Shape | PASS | The normal export matches the reader's exact JSON text and the renamed-account contracts round-trip. The threat-model gate reported no security-relevant path touched (`tests/ledger/test_export.py:97`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | An independently installed wheel exposed `export --help`, emitted two valid UTF-8 documents without changing the ledger, and its single-document corpus produced a backtest report (`pyproject.toml:36`, `tests/ledger/test_export.py:142`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution gate deferred its substantive audit to the mandatory publish rerun (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Preserve the reader diagnostic without dumping stack frames and cover plugin callback failure — a synthetic callback raising `RuntimeError` exited 2 with empty stdout but put a traceback on stderr, a case the import-time exception tests miss (`src/autobook/cli.py:79`, `src/autobook/book/reader.py:699`, `tests/ledger/test_export.py:247`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether the installed command is fit for read-only inspection and the intended backtest workflow — help, UTF-8 JSON, and backtest ingestion worked on a two-month synthetic ledger in an isolated install (`docs/design/architecture/05-building-block-view.md:977`, `tests/ledger/test_export.py:142`). |

The independent checks passed for formatting, lint, type checking, spelling, licences, and documentation. Ruff 0.15.22 was available offline. The frozen nox gate records the pinned Ruff 0.14.2 passing both checks (`gate-logs/C4-ci.log:13`). Local Docker access was denied by the socket. The frozen gate records the book image build and collection (`gate-logs/C4-testenv-collect.log:10`). The target's patch was restored and matched the supplied diff.

The brief records path searches for the CLI and a pickaxe search for the script declaration. GitHub returned no closed unmerged PRs and identified the earlier backtest and reader work. [Backtest CLI #52](https://github.com/Ralphovi/autobook/pull/52), [reader #133](https://github.com/Ralphovi/autobook/pull/133), [reader follow-up #138](https://github.com/Ralphovi/autobook/pull/138).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 26 / autobook-export-command

**Verdict: I could not refute the fix.** I re-ran the red→green proof, ran five mutants of `cli.py` against the new tests, and ran the command as a real subprocess on edge cases. Nothing broke the brief's success criterion or its invariant. I found nothing that needs a human or a rebuild. Two minor points are recorded below, neither of them blocking.

## The evidence

- **Green leg.** I re-ran it at `$PDCA_TARGET` with the instance venv (beancount 3.2.3, Python 3.14), using `PYTHONPATH=src pytest tests/ledger/test_export.py`. All 26 passed, which matches `gate-logs/C4-verify.log`.
- **Red leg.** I adjudicated it from `gate-logs/C4-verify.log`. All 26 tests fail with `KeyError: 'scripts'` at `tests/ledger/test_export.py:64`. That is the in-test `[project.scripts]` lookup, so it is a genuine assertion-time red and not a collection error. The module imports only `autobook.contracts`, `autobook.book.reader` and `autobook.pipeline.trial` at top level, as the Falsifiability section requires.
- **Production path.** `tests/ledger/test_export.py:62-72` reads `autobook = "autobook.cli:main"` from `pyproject.toml` and calls it. I also ran `sys.exit(autobook.cli.main())` as a subprocess, which approximates the console-script wrapper with `argv=None`. Exit codes and streams matched the in-process results.
- **All 26 tests fail on one lookup.** That is a weak red on its own, so I tested whether the tests can tell a wrong implementation from a right one. Each mutant was killed:

  | Mutant | Change | Result |
  |---|---|---|
  | 1 | Dropped the unknown-source check (`src/autobook/cli.py:86`) | 4 failed |
  | 2 | Dropped the stdout redirect (`src/autobook/cli.py:76`) | 1 failed |
  | 3 | Dropped the UTF-8 `reconfigure` (`src/autobook/cli.py:100`) | 1 failed |
  | 4 | Narrowed `except (Exception, SystemExit)` to `except Exception` (`src/autobook/cli.py:81`) | 1 failed |
  | 5 | Replaced the reader's message with a fixed string (`src/autobook/cli.py:79-80`) | 6 failed |

  The tests are not tautological. They compare the exact text against `contracts.coa_to_json` / `corpus_to_json` of an independent `reader.read`, not only the parsed objects (`tests/ledger/test_export.py:98-101`).

## Attacks on the fix that failed

- **Failed writes** (`src/autobook/cli.py:96-109`). A closed pipe (`| true`), stdout closed at start (`>&-`) and `/dev/full` each exit 2, print one `error: cannot write to standard output: …` line, and show no "Exception ignored" or traceback at interpreter exit.
- **C locale.** With `LC_ALL=C`, "MÜNCHEN" still comes out as UTF-8 bytes.
- **Source accounts.** A repeated `--source-account` is de-duplicated and exits 0. An empty, root-only or wrong-root source account exits 2, with the argument checked against the ledger's open accounts (`src/autobook/cli.py:85-90`).
- **Order of output.** Both contracts are built before any write (`src/autobook/cli.py:78`, `:91-93`). `Reading.coa()` and `.corpus()` refuse under the same condition (`src/autobook/book/reader.py:185-193`), so no input can produce one contract and then fail on the other.
- **Import boundary.** `tests/test_import_boundary.py:47` uses `SRC.rglob("*.py")`, so it covers `src/autobook/cli.py`. The gate log shows lint, types, typos, docs and the test session all green.
- **Stale docs.** A grep of `docs/`, `README.md` and `src/` for "no module yet", "only the backtest exists" and similar claims finds nothing left over.

## Minor notes (not blocking, no NEEDS-HUMAN)

- **Plugin output only moves if it goes through `sys.stdout`** (`src/autobook/cli.py:76`). A plugin that writes to `sys.__stdout__` or straight to file descriptor 1 still reaches standard output, before the contract. I confirmed this with a synthetic plugin. Both the docstring and `docs/design/architecture/05-building-block-view.md:999` limit the promise to "through Python's `sys.stdout`", so the documentation is accurate. Closing this fully would need a file-descriptor-level redirect. That is a design choice, not a defect in this diff.
- **"One document per line" holds only when splitting on `\n`** (`docs/design/architecture/05-building-block-view.md:996`). `contracts.corpus_to_json` uses `ensure_ascii=False` (`src/autobook/contracts.py:351`), so a memo containing U+2028 is written unescaped. I confirmed it: `str.split("\n")` gives 2 documents and `str.splitlines()` gives 3. Splitting on newlines, or reading the file as a whole as `trial backtest` does, is unaffected. Fixing this would change `contracts.py`, which the brief rules out of scope.

## The reviewer's verdict

- `check-gates.json` reports `overall: pass` with C4-ci, C4-verify and C4-testenv-collect green. I found no claim there that the logs or my reruns contradict. Gate T4 is deferred to publish, and it says so.
- One gap remains, and the brief already assigns it to the human at sign-off: the installed `autobook` executable (`uv sync`, then `autobook export --help`). My subprocess run stands in for the wrapper but does not prove the installed script exists, so this report does not settle it.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory): issue 26 / autobook-export-command

**Attacker-reachable inputs touched:** none directly. The new command reads the user's own ledger (`--ledger`) and its command-line flags. The threat model lists both as trusted: "the user's existing booking history" and the user's own invocation. Ledger plugins are "code already running as the user", which is out of scope. The only untrusted content involved is memo and payee text that statements originally put into the ledger. That text reaches standard output as `corpus` rows, which is what the command is for. Threat-model entry 1 already covers it, and this diff does not widen it.

**Rubric note:** `.oss-scanner/threat_model.md` still describes the GnuCash design. I applied it together with AGENTS.md's Beancount-era rules, as its "Known gaps" section asks ("reviewed against the design … and AGENTS.md").

## What I checked (no finding)

- **Read-only, no ledger write.** `src/autobook/cli.py:182-205` reaches the ledger only through `reader.read` → `.coa()`/`.corpus()` → `contracts.*_to_json`. It opens no file for writing, starts no program and imports no `beancount`. The AGENTS.md boundary holds, and the `nox -s gate` row (C4-ci) passed, which includes `tests/test_import_boundary.py`. The rule "a refusal changes no ledger file" holds trivially.
- **All or nothing on stdout.** Both contracts are built (`cli.py:190`) before anything is written (`cli.py:205`). Every failure path (OSError/`FileNotFoundError`, `RefusedLedgerError`, `LedgerLoadError`, any other `Exception`, and `SystemExit` raised by a plugin) returns before `_write`. `reader.py:185-193` refuses to build either contract while the load has errors, so a load that silently drops entries cannot produce an incomplete `corpus` for the backtest. The tests cover the failure cases: load errors, a refused ledger, a plugin that raises or exits 0, a missing path or directory, and an unknown source account (`tests/ledger/test_export.py:458-527`).
- **Memo text and line framing.** Each document is one line. `json.dumps` escapes `\n`, `\r` and every other control character below 0x20, so a memo such as `"X\n{\"name\":\"coa\"…}"` cannot add a forged document line. The backtest reads the whole file (`src/autobook/pipeline/trial.py:445`), not line by line. A consumer that splits on `str.splitlines()` would also break on U+2028 or U+0085, which `ensure_ascii=False` leaves raw (`contracts.py:351`). The contract says "one document per line", the tests split on `"\n"`, and no consumer in this repo uses `splitlines`, so I'm not raising this.
- **Plugin stdout.** `cli.py:188` sends Python-level `sys.stdout` writes from plugins to stderr. Writes straight to fd 1 (`os.write(1, …)`, C code, subprocesses) bypass the redirect. That code is the user's own plugin code (out of scope), and ch.5 §5.5 in the diff documents the limit ("through Python's `sys.stdout`").
- **Personal data on stderr.** On failure, `cli.py:192` and `cli.py:196` echo exception text: the reader's `file:line: message` (`reader.py:699-702`) and `type: str(exc)` for any other failure. This can contain ledger paths, account names and plugin messages. It is interactive output to the user running the command, not a log. The brief chose this deliberately ("Scope › Failure"; ch.8 §8.5) and the docstring records it. At most this is threat-model **Low** ("non-personal information in error messages"), and only if a driver later stores stderr as a log. That would be the driver's decision, and the driver is a separate project. Not raised.
- **Money and floats.** No amount is handled in `cli.py`. Amounts pass through `contracts` unchanged. The fixture amounts are ledger text, and the test compares contract objects, so no float is involved.
- **Fixtures.** `tests/ledger/test_export.py:264-286` uses invented memos (`BEISPIELMARKT`, `BEISPIELKIOSK`) and renamed roots, with no IBAN and no real data. Test-written plugin modules live in `tmp_path` under unique names and are removed from `sys.modules`.
- **Exit codes and fail-safe.** Every failure is non-zero. Ledger-content failures use a provisional 2, as the brief decided, and they write nothing to stdout, so a driver cannot mistake a partial export for success. The one documented exception is a write error part-way through the output (full disk, closed pipe). That still exits non-zero (`cli.py:215-221`), and the two output-error cases have tests (`test_export.py:555-574`).
- **Credentials, network, model adapter.** The diff touches none of them.
- **Gate T2** (threat-model touch) reports "no security-relevant path touched". That matches my reading, so the threat model needs no update for this diff.

## Findings

No security finding: the diff touches no attacker-reachable input in the threat model's sense, and none of the properties under "What must hold" is weakened.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Confirm the brief's merged-history coverage for the affected paths — the CLI contract is testable and GitHub returned zero closed unmerged PRs, but the disposable target contains one base commit and cannot corroborate the upstream path-history search (`brief.md:37`, `pyproject.toml:35`, `src/autobook/cli.py:113`).
- [ ] C3 Change — Decide whether the all-or-nothing guarantee ends before writing to stdout — an installed run with a broken pipe exited 2 after emitting a complete `coa` and the start of `corpus`, and the patch documents this exception to the brief (`brief.md:19`, `src/autobook/cli.py:101`, `docs/design/architecture/05-building-block-view.md:1002`).
- [ ] C5 Causal adequacy — Decide whether encoding at the first write can eliminate the stream-type probe — an in-process export left the caller's ASCII stream configured as UTF-8 and changed its error handler from `backslashreplace` to `strict` (`src/autobook/cli.py:99`, `tests/ledger/test_export.py:172`).
- [ ] T5 Judgment — Preserve the reader diagnostic without dumping stack frames and cover plugin callback failure — a synthetic callback raising `RuntimeError` exited 2 with empty stdout but put a traceback on stderr, a case the import-time exception tests miss (`src/autobook/cli.py:79`, `src/autobook/book/reader.py:699`, `tests/ledger/test_export.py:247`).
- [ ] Validation — fitness-to-purpose — Decide whether the installed command is fit for read-only inspection and the intended backtest workflow — help, UTF-8 JSON, and backtest ingestion worked on a two-month synthetic ledger in an isolated install (`docs/design/architecture/05-building-block-view.md:977`, `tests/ledger/test_export.py:142`).
- [ ] **The exit-code mapping contradicts itself and puts exit 2 on a condition the design and the reader assign to exit 4.** Scope › Failure maps "`RefusedLedgerError` (including `EncryptedLedgerError`)" to exit **2** as a blanket rule. The next sentence says "The codes 3–7 are not claimed here, including 4 for 'a ledger file changed during the run'". On `main`, though, that exact condition *is* a `RefusedLedgerError`: `src/autobook/book/reader.py:265-267` (`# How often a load is retaken when the files change under it (proposal 0005, section 8: up to three times, then exit 4)`) and `reader.py:295-296` (`raise RefusedLedgerError(f"the files under {path} changed while it was loading, {_ATTEMPTS} times")`). Proposal 0005 §8 step 1 (sources/0005 l.1137) says "up to three times, then exit 4". §4.3 / ch.5 §5.5 (`05-building-block-view.md:965`) lists "a ledger file changed during the run" under **4**. The brief therefore ships `autobook export` returning 2 for a case the brief itself says it does not claim and the design pins to 4. The CLI cannot tell this refusal apart from the others: they share one exception class and differ only in message text. The planner needs to choose one of these and write it into the brief: (a) a distinct exception/attribute in `reader.py`, which conflicts with the out-of-scope line "any change to `reader.py` … semantics"; (b) an explicit, documented decision that `export` returns 2 for *all* refusals until the numbering slice; or (c) widening the claim. As written, Do will hit this contradiction. Check cannot judge either outcome as right, because the brief asserts both.
- [ ] **Load errors → exit 2 goes beyond the issue and stretches §4.3's meaning.** The thread asks only for "a non-zero exit" on load errors and refusals. It pins 2 only for usage errors: "Usage errors exit 2 (§4.3)". Its Done-when is "on a ledger with a load error, exits non-zero". The brief hard-codes **2** for `LedgerLoadError` and an unknown source account, and criterion (3) asserts "(2)". §4.3 (sources/0005 l.254) defines 2 as "Usage or configuration error". A ledger that fails to load is neither. The brief's own Difficulty line says "the CLI surface and exit-code semantics set the convention later commands follow". So this slice quietly fixes a code meaning that §4.3 says is "fixed when the first command that returns 3–7 lands". Either have the maintainer confirm 2 for ledger-content failures, or loosen criterion (3)/(4) to "non-zero, empty stdout" as the issue words it. Otherwise later slices have to break a tested contract.
- [ ] **Criterion (1)–(5) never exercises the actual console-script process.** The success criterion calls the function that `pyproject.toml` names, in-process, and treats a raised `SystemExit(2)` and a returned 2 as the same thing. Nothing checks that the installed `autobook` executable exists or that `autobook export …` exits with the code the function returns. That is the observable behaviour the issue asks for ("invoking the command"). This is acceptable as a deliberate trade-off (it keeps RED a genuine in-test failure, as Falsifiability argues). But the brief should say plainly that it does not verify the installed entry point, so a reviewer does not read criterion (1) as covering it.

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
- Iteration delta (if iterating): Auto-iterate (round 1): rebuilding for the implementation-level findings — T5 Judgment — Preserve the reader diagnostic without dumping stack frames and cover plugin callback failure — a synthetic callback raising `RuntimeError` exited 2 with empty stdout but put a traceback on stderr, a case the import-time exception tests miss (`src/autobook/cli.py:79`, `src/autobook/book/reader.py:699`, `tests/ledger/test_export.py:247`).. Deferred, not addressed here: 6 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-02

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 3 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
