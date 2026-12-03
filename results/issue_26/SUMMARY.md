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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (58 of 58 failed), green with it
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

Review issue #26, which adds a read-only `autobook export` command for the Beancount reader’s chart of accounts and corpus.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines exact JSON output, backtest compatibility and failure behavior, with usage errors fixed at 2 and ledger-content errors provisionally at 2 (`brief.md:10`, `brief.md:24`). |
| C2 Reproduction (red pre-fix) | PASS | With the production patch stashed and the export test retained, all 58 cases ran and failed. The pre-fix metadata lacks the declaration resolved by the test (`tests/ledger/test_export.py:97`, `gate-logs/C4-verify.log:3380`). |
| C3 Change | PASS | The patch delivers the scoped console entry point and updates the architecture and roadmap users consult for the available contracts and exit codes (`pyproject.toml:35`, `docs/design/architecture/05-building-block-view.md:977`, `docs/design/architecture/09-build-order-and-roadmap.md:46`). |
| C4 Verification (red→green) | PASS | Independent replay went from 58 failed to 58 passed and the host suite passed 523 tests. Frozen Docker evidence records 535 tests collected in the book image (`tests/ledger/test_export.py:158`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Keep usage errors out of the contract stream when stderr is closed. The installed `autobook export` with both required flags omitted and fd 2 closed exited 2 but wrote 127 bytes of usage text to stdout because parsing precedes stream isolation (`src/autobook/cli.py:359`, `tests/ledger/test_export.py:407`, `tests/ledger/test_export.py:918`). |
| T1 Structure | PASS | The entry point delegates ledger interpretation to the reader and output formatting to the canonical contract serializers, so there is one source for each contract (`src/autobook/cli.py:108`, `src/autobook/cli.py:133`). |
| T2 Shape | PASS | The command stays inside the existing ledger trust boundary and adds neither a write path nor a runtime dependency. The import-boundary tests passed and the frozen threat-model gate reported no matching changed paths (`src/autobook/cli.py:29`, `docs/design/architecture/14-threat-model.md:53`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | The rerun covered the latest carry-forward cases. Plugin writes through Python stdout during a load with fd 2 closed preserved the requested JSON, and grouped plugin exits and interrupts took the same exit paths as their ungrouped counterparts (`tests/ledger/test_export.py:412`, `tests/ledger/test_export.py:712`, `tests/ledger/test_export.py:859`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution gate deferred its substantive audit to the mandatory publish rerun (`check-gates.json:104`, `gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm prior-art coverage by affected file path so relevant rejected work informs sign-off. The brief records path history for the CLI and metadata and keyword searches for closed PRs. The supplied Git copy has one synthetic base commit and no remote, so the five affected paths could only be checked against that base (`brief.md:37`, `patch.diff:1`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether exporting only `coa` and `corpus` meets the operator’s workflow for this slice. The installed command’s help and synthetic renamed-root export worked, and backtest accepted the exported corpus (`pyproject.toml:35`, `tests/ledger/test_export.py:212`, `docs/design/architecture/05-building-block-view.md:996`). |

### Evidence

- Reproduced C5 on Python 3.14.4 using the installed package and `autobook export 2>&- > usage.out`. Exit status was 2 and `usage.out` began with `usage: autobook export`. The current closed-stderr usage case supplies a source account that fails validation after parsing. The argparse-error tests run with stderr open (`tests/ledger/test_export.py:407`, `tests/ledger/test_export.py:918`).
- Reran format, lint, type, host test, licence, spelling, and documentation checks. The host suite had 523 passes, one skip and seven deselections. The licence scan reported zero problems. The local Docker socket denied access. The frozen Docker run built the book image and completed collection (`gate-logs/C4-ci.log:96`, `gate-logs/C4-testenv-collect.log:10`, `gate-logs/C4-testenv-collect.log:41`).
- Built and installed the package in the review sandbox. The installed `autobook export --help` succeeded and `--contract corpus` produced a file that the backtest accepted. The disposable target was restored and checked against `patch.diff` after the replay.

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — issue 26 / autobook-export-command (iteration 7)

Scope: this round's two fixes, the closed-stderr `sys.stdout` redirect and `BaseExceptionGroup` holding `SystemExit` or `KeyboardInterrupt`, plus a fresh check of the red→green evidence. Every probe ran against `$PDCA_TARGET` with the instance venv (Python 3.14, Beancount 3.2.3), from scratch copies in this sandbox.

**Verdict: I tried to refute the fix in the ways listed below and could not. There are no NEEDS-HUMAN findings.**

## Evidence: tried to refute it, could not

- **Green re-run.** `tests/ledger/test_export.py` gives 58 passed. That matches `gate-logs/C4-verify.log`.
- **The gate's red leg is weaker than it looks.** The gate's red comes from reverting the whole patch to `main`. With no `[project.scripts]` on `main`, every test fails, so that red alone does not show that this round's tests catch this round's defects. I closed the gap with mutants of `src/autobook/cli.py`. Each mutant turned the targeted tests red and left the rest green:
  - **M1:** `_sys_stdout_aside` always uses `redirect_stdout(sys.stderr)`, which is the round-6 behaviour (`cli.py:148-150`). It fails `test_with_standard_error_closed_…[exported]` (`tests/ledger/test_export.py:412`) and `test_with_no_sys_stderr_…` (`:448`).
  - **M2:** `_interrupted` with no group branch (`cli.py:167-168`). It fails both `…exit_or_interrupt_in_a_group…[*-interrupt]` cases (`:712`) and `test_an_interrupted_load_prints_no_contract[in-a-group]` (`:859`).
  - **M3:** `main` catches only `KeyboardInterrupt` (`cli.py:361`). The same 3 tests fail.
  - **M4:** the os.devnull stream is never closed (`cli.py:153-157`). It fails `:448`, through the `stream.closed` assertion.
  - **M5:** `except (Exception, SystemExit)` in place of `except BaseException` (`cli.py:114`). It fails both `…in_a_group…[*-exit]` cases and `…ends_the_load…[cancelled-on-import]`.
- **The tests use the production path, not a copy of it.**
  - Every test finds the entry point through `[project.scripts]` (`test_export.py:97-107`).
  - The plugins go through Beancount's real loader. None of them is a monkeypatched `reader.read`.
  - The closed-stderr case really closes descriptor 2 before `exec`, in a child process (`:56`, `:434-445`).
  - The Ctrl-C case sends a real SIGINT to a child process (`:874-893`).
- **The group test is not a tautology.** It compares the grouped exit code with the ungrouped one (`:727`), checks that the alone code is non-zero (`:728`), and checks the message text and that no frame is shown (`:729`, `assert_reported`).

## The fix: tried to break it, could not

- **Frames leaking or the real error being lost** (`_without_frames`, `cli.py:193-236`). I fuzzed it with:
  - chained causes and context;
  - nested `ExceptionGroup`s holding an OSError;
  - `BaseExceptionGroup([SystemExit(3), ValueError])`;
  - a 1100-deep recursion, which prints `[Previous line repeated]`;
  - a `RecursionError`;
  - a `SyntaxError` from `compile` and one from an import;
  - a note whose text looks like a frame.

  No stack frame survived, and the last exception line was always kept. The one frame-like line in the output was the note's own text, which should be kept. The pure function gives the same results under CPython 3.12 and 3.13.
- **Grouped exit and interrupt.**
  - `BaseExceptionGroup` holding `SystemExit` returns 2, like `SystemExit` on its own.
  - A group holding `KeyboardInterrupt`, nested or not, returns 130 with only `error: interrupted`.
  - With stderr closed, both return the same code and print nothing (`_fail` swallows the write, `cli.py:94`).
- **Closed stderr: a plugin that writes to `sys.stdout` / `print`.** It returns 0 and standard output holds only the corpus (checked with a real `2>&-`).
- **Not a refutation, noted for completeness: closed stderr and a plugin that writes to `sys.stderr`** (`cli.py:139-157`). A plugin that calls `sys.stderr.write(...)` exits 2 with no output and no message when started with `2>&-`, and exits 0 with stderr open; I reproduced both. This does not come from the patch. Python sets `sys.stderr` to None, and plain `beancount.loader.load_file` on the same ledger with `2>&-` also returns the `Error applying plugin` load error. So `export` faithfully reports a ledger that does not load in that environment. Extending `_sys_stdout_aside` to `redirect_stderr` would be scope creep, not a defect fix. I'm not raising it.

## Claims in check-gates.json

- **`C4-ci` "pass" covers Python 3.14 only** (`gate-logs/C4-ci.log:32`, `test-3.14`). The tests depend on CPython's traceback layout: the expected strings in `test_export.py:702-704` and `:743-763`. I confirmed that `_without_frames` gives identical output on 3.12, 3.13 and 3.14, but 3.11 (the floor in `requires-python`) was not run by the gate or by me. The CI `test-matrix`, a required check, covers it. This is a coverage note, not a refutation, and I'm not tagging it.
- **`C4-verify` "58 of 58 failed" is true but not discriminating** (see the evidence section). The mutants above give the discriminating evidence, so the gate's PASS stands.

I attempted to refute the evidence, the round-6 fixes (closed stderr with `sys.stdout`, `BaseExceptionGroup` with exit or interrupt), frame stripping and exit-code parity; could not.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Advisory security review — issue 26 / `autobook export`

**Attacker-reachable inputs this diff touches:** only counterparty text (memo/payee/narration, threat model "Where untrusted input enters" #1) that already sits in the user's **booked history**. `autobook export` reads that history through `reader.read` and echoes it into the `corpus` JSON on stdout, and into load-error text on stderr. Everything else the command reads is trusted under the threat model: the ledger file and its chart of accounts (the user's own labelling and live CoA), the `--ledger` / `--source-account` flags, and the ledger's `plugin` code. Plugin code is "code already running as the user", which is out of scope. The command writes nothing to the ledger, staging, paperless or any model backend.

## Findings

- **Low (advisory, no NEEDS-HUMAN)** — `src/autobook/cli.py:135` (with `src/autobook/contracts.py:351` / `:404`, `ensure_ascii=False`). **Input:** a counterparty memo in booked history. **Who controls it:** anyone who pays or bills the user. **Problem:** the patch documents the output as "one document per line" (`cli.py:72`, ch.5 §5.5 in the diff). `json.dumps(..., ensure_ascii=False)` escapes `\n` but leaves U+2028, U+2029 and U+0085 as they are. A driver that splits the default two-document output with Python `str.splitlines()`, or with a JS line reader that treats U+2028 as a line break, gets broken JSON fragments. **Synthetic repro:** narration `"BEISPIELMARKT X"`. `python3 -c 'import json;print(len(json.dumps({"m":"A B"},ensure_ascii=False).splitlines()))'` prints `2`. **Impact:** the consumer fails loudly. No row is misattributed, because each fragment is invalid JSON. `trial backtest` reads the whole file (`trial.py:445`), so the in-tree consumer is unaffected. The fix is a one-word docs clarification ("separated by `\n`") or escaping those code points. I did not tag this NEEDS-HUMAN: it fails loudly, and it belongs to the driver's parsing contract, which is a separate project.

## Checked, no finding

- **Read-only / ledger writes.** `_export` (`cli.py:99-135`) calls only `reader.read`, `.coa()`, `.corpus()` and the `contracts` serialisers. It does not open the ledger for writing, takes no writer lock, and touches no staging. Under the threat model there is nothing to write twice or without approval.
- **Boundary.** `cli.py` imports no `beancount`, `ofxstatement` or `gnucash`, and starts no program. The CLOEXEC copy of fd 1 at `cli.py:263` keeps the saved descriptor out of any program a plugin starts.
- **Contract integrity on stdout.** All contracts are built before any is written (`cli.py:133-135`). Plugin output on `sys.stdout`, fd 1, C stdio or atexit goes to stderr or `/dev/null`. On a load error, a refusal or an unknown source account, stdout stays empty. The partial write on a broken pipe or full disk is the human's documented exception.
- **Money.** The CLI does no arithmetic. Amounts pass from the reader to `contracts` unchanged, with no float on the path.
- **Privacy / logs.** Load errors are `file:line: message` (`reader.py:699-702`). A plugin traceback is shown without its stack frames (`cli.py:193`). Both go to stderr as interactive output to the user who ran the command. The brief scopes this as user output, not a log (ch.8 §8.5), so it is settled. No memo, IBAN or credential reaches a model backend, pack or fixture.
- **Memo text forging a traceback in stderr.** `_TRACEBACK` matches only at the start of a line and only when a `File "` frame follows. At worst, a crafted message hides part of a stderr diagnostic. It cannot change stdout or the exit code. The stripping rule is the human's own (rounds 3–5), so it is settled.
- **Fixtures.** `tests/ledger/test_export.py` uses synthetic data only: renamed roots, `BEISPIELMARKT`, `BEISPIELKIOSK`, and no IBANs. That matches the "no real transaction in a fixture" rule.
- **Tests on the hostile path.** The tests cover a plugin writing to stdout through every channel, closed stderr, a load error that only mentions a traceback, and refusals (gate-logs/C4-verify.log: 58 red → green). No test feeds a U+2028 memo, which only matters for the Low finding above.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] C5 Causal adequacy — Keep usage errors out of the contract stream when stderr is closed. The installed `autobook export` with both required flags omitted and fd 2 closed exited 2 but wrote 127 bytes of usage text to stdout because parsing precedes stream isolation (`src/autobook/cli.py:359`, `tests/ledger/test_export.py:407`, `tests/ledger/test_export.py:918`).
- [x] T5 Judgment — Confirm prior-art coverage by affected file path so relevant rejected work informs sign-off. The brief records path history for the CLI and metadata and keyword searches for closed PRs. The supplied Git copy has one synthetic base commit and no remote, so the five affected paths could only be checked against that base (`brief.md:37`, `patch.diff:1`).
- [x] Validation — fitness-to-purpose — Decide whether exporting only `coa` and `corpus` meets the operator’s workflow for this slice. The installed command’s help and synthetic renamed-root export worked, and backtest accepted the exported corpus (`pyproject.toml:35`, `tests/ledger/test_export.py:212`, `docs/design/architecture/05-building-block-view.md:996`).
- [x] **The exit-code mapping contradicts itself and puts exit 2 on a condition the design and the reader assign to exit 4.** Scope › Failure maps "`RefusedLedgerError` (including `EncryptedLedgerError`)" to exit **2** as a blanket rule. The next sentence says "The codes 3–7 are not claimed here, including 4 for 'a ledger file changed during the run'". On `main`, though, that exact condition *is* a `RefusedLedgerError`: `src/autobook/book/reader.py:265-267` (`# How often a load is retaken when the files change under it (proposal 0005, section 8: up to three times, then exit 4)`) and `reader.py:295-296` (`raise RefusedLedgerError(f"the files under {path} changed while it was loading, {_ATTEMPTS} times")`). Proposal 0005 §8 step 1 (sources/0005 l.1137) says "up to three times, then exit 4". §4.3 / ch.5 §5.5 (`05-building-block-view.md:965`) lists "a ledger file changed during the run" under **4**. The brief therefore ships `autobook export` returning 2 for a case the brief itself says it does not claim and the design pins to 4. The CLI cannot tell this refusal apart from the others: they share one exception class and differ only in message text. The planner needs to choose one of these and write it into the brief: (a) a distinct exception/attribute in `reader.py`, which conflicts with the out-of-scope line "any change to `reader.py` … semantics"; (b) an explicit, documented decision that `export` returns 2 for *all* refusals until the numbering slice; or (c) widening the claim. As written, Do will hit this contradiction. Check cannot judge either outcome as right, because the brief asserts both.
- [x] **Load errors → exit 2 goes beyond the issue and stretches §4.3's meaning.** The thread asks only for "a non-zero exit" on load errors and refusals. It pins 2 only for usage errors: "Usage errors exit 2 (§4.3)". Its Done-when is "on a ledger with a load error, exits non-zero". The brief hard-codes **2** for `LedgerLoadError` and an unknown source account, and criterion (3) asserts "(2)". §4.3 (sources/0005 l.254) defines 2 as "Usage or configuration error". A ledger that fails to load is neither. The brief's own Difficulty line says "the CLI surface and exit-code semantics set the convention later commands follow". So this slice quietly fixes a code meaning that §4.3 says is "fixed when the first command that returns 3–7 lands". Either have the maintainer confirm 2 for ledger-content failures, or loosen criterion (3)/(4) to "non-zero, empty stdout" as the issue words it. Otherwise later slices have to break a tested contract.
- [x] **Criterion (1)–(5) never exercises the actual console-script process.** The success criterion calls the function that `pyproject.toml` names, in-process, and treats a raised `SystemExit(2)` and a returned 2 as the same thing. Nothing checks that the installed `autobook` executable exists or that `autobook export …` exits with the code the function returns. That is the observable behaviour the issue asks for ("invoking the command"). This is acceptable as a deliberate trade-off (it keeps RED a genuine in-test failure, as Falsifiability argues). But the brief should say plainly that it does not verify the installed entry point, so a reviewer does not read criterion (1) as covering it.
- [x] size backstop — this slice is behaving oversized: 6 round(s) already spent (threshold 2). Recommend answering `iterate-plan` at sign-off and authoring the split in the re-plan (`pdca split`), rather than `iterate-do`: a slice that is too big yields implementation-shaped findings every round, and splitting authors briefs, which is Plan's beat.

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass (stub oracles).
- Unproven / needs manual run: anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: merged-wider
- Iteration delta (if iterating):
- By / date: Eduard Ralph / 2026-12-02

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 3 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
- Follow-up (issue_26 security review, Low): `autobook export` documents "one document per line", but `ensure_ascii=False` leaves U+2028/U+2029/U+0085 unescaped in memo text, so naive line splitters break the default two-document output — clarify "separated by `\n`" in the docs or escape those code points (`src/autobook/cli.py:135`, `src/autobook/contracts.py:351`/`:404`).
