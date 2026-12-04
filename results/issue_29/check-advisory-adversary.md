# Adversarial review: issue 29, linkage-backtest-report (round 3)

**Verdict: I could not refute the core fix.** The linkage report, the month batching, the history-only residual split, the privacy guarantee and the command's refusals all held. Two side effects of the atomic report write are real. One of them is a scope decision for the human (raised to §6).

## The evidence

- I re-ran the tests on the patched tree with the instance venv: `tests/test_linkage.py` and `tests/test_backtest.py` gave **59 passed**. `gate-logs/C4-verify.log` shows the red side: **38 of 38 failed** with the production hunks reverted, with 0 setup errors and 0 collection errors. Every new name is reached through `trial.` inside a test body.
- The tests exercise the production code, not a copy of it:
  - `tests/test_linkage.py:213` compares the **whole** report as a literal dict.
  - `tests/test_linkage.py:289` cross-checks `abstained` against the real `trial.backtest`.
  - The CLI tests patch the module attributes `paperless.lookup_token` and `paperless.PaperlessClient`, which `src/autobook/pipeline/trial.py:874-878` calls through.
- I checked by hand that the tests catch three wrong implementations:
  - Updating `associations` before the residual is judged in the same month would turn the two same-month NEU rows from `no_earlier_pair` into `disagrees`.
  - Splitting on all months would move RADWERK's March row from `disagrees` to `agrees` (the comment at `tests/test_linkage.py:258`).
  - Passing `already_linked=()` per month would break `tests/test_linkage.py:301-307`.
  The exact-dict assertion catches all three.

## Attempts that failed (no defect found)

- **Non-finite thresholds and huge windows:**
  - `--max-distance inf`, `--max-distance nan` and `--min-margin nan` are refused before the token is read, with exit 2 (`trial.py:856-870`).
  - `--before-days 10**12` and `--after-days 10**12` do not overflow, because `bill_matcher.py:487-492` and `:375-378` work on ordinals. The run completes with exit 0.
- **A missing report bill:** `pairs[position] = bills[match.doc_id]` (`trial.py:576`) cannot raise `KeyError`. `doc_id` is always `invoice.document_ids[0]`, the representative (`bill_matcher.py:425`), and the only invoices left out of `batch.bills` are consumed ones, which are never candidates (`bill_matcher.py:390`).
- **Bands and privacy:**
  - The band edges agree with the backtest's `bisect_right` (`trial.py:492` vs `:254`).
  - The currency is the only caller string the report repeats, and it is held to `[A-Z]{3}` (`trial.py:107`, `:451`).
  - The location of a paperless refusal is filtered through `_SETTINGS` (`trial.py:727-738`, `_refused` at `:751`), so a URL or token never reaches stderr.

## Findings

- NEEDS-HUMAN [human] — **`backtest`'s command line changed, not just `linkage`'s.**
  - `main` now sends every subcommand through `_ReportFile` (`src/autobook/pipeline/trial.py:890-897`, `_ReportFile` `:780-818`, `:933`). The base used `args.out.write_text`.
  - Three cases that worked on the base now behave differently (all checked):
    1. `backtest --out /dev/null` (or `/dev/stdout`) now **returns 2**, with "cannot write the report: PermissionError", because `mkstemp` cannot create a file in `/dev`.
    2. An existing report that is writable, in a directory that is not, now **returns 2**. The base overwrote it.
    3. A symlinked `--out` is now **replaced by a regular file**, and the symlink's target is left stale. The base wrote through the link.
  - The report's mode is also now forced to `0600`. The base gave whatever the umask gave.
  - The report's keys and values are unchanged, so criterion (5) holds as worded. But the brief says "Backtest untouched" and lists "any change to `trial.backtest`'s report" as out of scope. ch.6 (`06-runtime-view.md`, the added lines at `:441-443`) documents the move but not these new refusals.
  - The human should decide whether to accept atomic writes as an improvement to `backtest`, or have the builder limit `_ReportFile` to `linkage`.
- **Low, advisory, not raised to §6: a killed run leaves a file beside `--out`.**
  - `_check_out` reserves the temporary file **before** the token is read and keeps it open for the whole paperless read (`trial.py:821-848`, the reserve at `:844`, the lookup at `:874`).
  - `discard` runs only from a `finally` (`trial.py:896-897`). SIGTERM, which is how a driver timeout usually stops a process, skips it.
  - Checked: SIGTERM during `reader.bills` left a zero-byte `.report-XXXX.tmp` (mode 0600) in `--out`'s directory, with exit 143. That conflicts with "writes nothing on any failure".
  - Possible fix: create and unlink the file during the check, and create it again at write time. A write that then fails is already handled.
- **Scope note, not raised to §6: the patch edits two upstream modules.**
  - #27's `paperless.py` gains a public `check_base_url` (`src/autobook/pipeline/paperless.py:361-367`).
  - #28's `bill_matcher.py` now accepts an empty `credit_note_types` (`src/autobook/pipeline/bill_matcher.py:107-112`, `:208-209`, `:557-558`).
  - Both look forced: the brief makes `--credit-note-type` optional, and round 1's T5 finding required the URL check before the token lookup. Neither has a direct test in its own module (`tests/test_bill_matcher.py`, `tests/test_paperless.py`); the only coverage is through `tests/test_linkage.py:323-330` and the CLI.
  - The brief requires such changes to be named in `build-notes.md`, which I was not given. I could not confirm that they are.

## Housekeeping

My probes ran with `python -I`, and `-I` ignores `PYTHONDONTWRITEBYTECODE`. They therefore left git-ignored `__pycache__/` directories in the sandbox's `target/` copy. Nothing tracked changed.

<!-- pdca:leaf-complete -->
