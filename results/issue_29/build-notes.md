# Build notes: issue 29, linkage-backtest-report (iteration 3)

Base: the wave-folded tip `c8fc332` (`pdca-integrate: issue_28`), which carries #27 and #28.
Line numbers are in the patched tree unless marked "base" or "v2" (iteration 2's patched tree).

**Start condition: met.** Every pinned API is on the base (unchanged from iteration 2).

## Iteration 3: what the carry-forward asked for, and what changed

I started from iteration 2's patch (`iteration-v2/patch.diff`, applied unchanged) and fixed
the one implementation finding. The deferred findings are for the human and are not touched.

### T5: a deterministically unusable `--out` reached the credential work

- **The finding.** With a file name one byte over `NAME_MAX` in a writable directory,
  `linkage` called `lookup_token` and built the client before returning 2.
- **Cause.** v2's `_check_out` (v2 `trial.py:779-783`) *predicted* writability from three
  probes of the directory (`is_dir`, `out.is_dir`, `os.access`). None of them looks at
  `--out`'s own name. The name is first resolved by `os.replace` at write time, after
  paperless was read. Any check that guesses about the write, instead of doing part of
  it, leaves cases like this one.
- **Fix: do the deterministic parts of the write before the token, rather than guess.**
  - **The name is resolved by the kernel.** `_check_out` (`trial.py:821-846`) calls
    `out.lstat()`, which resolves the exact name that `os.replace` later targets. It does
    not follow the last component, just as `rename` does not. Any error but `ENOENT` is a
    refusal: `ENAMETOOLONG` (this finding), `ELOOP`, `ENOTDIR` (a file used as a
    directory), or `EACCES` on a directory on the way. `ENOENT` means nothing is there
    yet, or the directory is missing. The next step tells which.
  - **The directory is shown to take the file by making it.** The report's new file is
    made with `mkstemp` at this point (`_ReportFile.reserve`, `trial.py:793-800`) and kept
    open for the write. `main` removes it however the run ends (`trial.py:890-897`,
    `_ReportFile.discard` at `:812-818`). This replaces v2's `os.access` guess, so ACLs,
    read-only mounts, a missing directory and permissions are all answered by the kernel.
  - **The two `rename` refusals that `lstat` cannot see are checked from its result**
    (`trial.py:836-841`):
    - an existing directory at `--out` (`EISDIR`);
    - a sticky directory, such as `/tmp`, holding a file at `--out` that neither the user
      nor the directory's owner owns (`EPERM`). Root is exempt, as `CAP_FOWNER` is.
      This rule copies the kernel's own (`may_delete`). The test proves the check, not
      the kernel's agreement with it (see refutation (b)).
  - **What is left cannot be known before the run.** The disk filling up or a quota is
    still handled by the write path, which leaves `--out` as it was (iteration 2's C5 fix).
  - I know of one rare deterministic case that is not covered: an immutable (`chattr +i`)
    `--out`, or one with the append-only attribute. Detecting either needs the
    `FS_IOC_GETFLAGS` ioctl. That case still fails safely after the run, with exit 2,
    "cannot write the report: PermissionError" and no change to `--out`.
- **Structure.** v2's `_write_report` function becomes `_ReportFile` (`trial.py:780-818`),
  with `reserve`, `write` and `discard`.
  - `main` (`:890-897`) makes one per run and wraps the old body, now `_run` (`:900`), in a
    `try/finally` that calls `discard`. That is the only way the early file is cleaned up
    on every path: a paperless error, a refusal, or an exception.
  - `backtest` does not call `_check_out`. Its file is reserved only at write time
    (`write` calls `reserve`), so `backtest`'s behaviour and messages are exactly v2's.
  - `# noqa: PLR0911` moved from `main` to `_run` with the returns.
- **Rejected: keep v2's prediction and add a `PC_NAME_MAX`/`PC_PATH_MAX` length check.**
  - That would be about three lines, against about 45 lines net here.
  - It is a third guess beside the other two. It would miss `ENOTDIR` under a symlink, or
    `EACCES` on a directory part way down, and the next probe would find the next gap.
  - `lstat` plus making the file asks the kernel the actual questions.
- **Message.** One fixed text for every case, never quoting the path (`trial.py:925-929`):
  `cannot write the report there (a directory, or a name or directory that cannot be used)`.
- **Docs.**
  - ch.6 §6.6 (`06-runtime-view.md:466-475`) says what is checked and that the new file is
    made then and removed however the run ends.
  - The threat model's *Linkage backtest* entry (`.oss-scanner/threat_model.md:82-85`)
    says the same.

### Tests (`tests/test_linkage.py`)

- `test_cli_refuses_a_report_path_it_cannot_write_before_it_reads_the_token`
  (`:645-688`) is parametrised over six cases. `_forbid` makes the lookup and the client
  fail the test if either is called. The six cases:
  - a missing directory;
  - a directory;
  - a file used as a directory (`corpus.json/report.json`);
  - a symlink loop (`schleife/report.json`);
  - **a name one byte over `PC_NAME_MAX`**, which is the reviewer's reproduction
    (`_too_long`, `:642`);
  - a `0500` directory, skipped as root, because root can write anywhere.

  Each case asserts exit 2, the exact message, and that no file was left anywhere. That
  last check includes the reserved file in the locked and empty directories.
- `test_cli_refuses_to_replace_another_users_report_in_a_sticky_directory` (`:691-711`):
  - It makes a real `1777` directory with a real earlier report.
  - It patches `os.geteuid` to a user who owns neither the file nor the directory.
    Non-root tests cannot create a file owned by another user.
  - It asserts exit 2, the message, that the earlier report is byte-identical, and that
    no new file was left.
- `import os` was added (`:19`).
- The existing `test_cli_unreachable_paperless_writes_nothing` (`:503`) now also proves
  that the file reserved before the token is removed when paperless fails afterwards. It
  asserts that the directory holds nothing new. `test_cli_a_failed_write_leaves_the_earlier_report`
  (`:446`) still proves the C5 behaviour on the reserved-file path.

### Refuting the test (iteration 3)

- **(a) Genuine red?** Yes, at two granularities.
  - **Whole patch.** `engine/scripts/run-verify.sh`, with `PDCA_BUNDLE` and `PDCA_WORKTREE`
    set, reported `PDCA-EVIDENCE: C4 PASS — red without the fix (38 of 38 failed), green
    with it` (ran 38, failed 38, 0 setup errors, 0 collection errors). Afterwards the
    worktree was byte-identical to `patch.diff` (checked with `cmp`).
  - **This iteration's fix alone.** I restored v2's `trial.py`, keeping the new tests, and
    ran `./engine/nox.sh -s test-3.14 -- tests/test_linkage.py`. Result: 7 failed and
    31 passed.
    - The overlong-name case and the sticky-directory case fail with `Failed: the token
      was looked up, or the client built, for a refused input`. That is the finding
      itself, red for the right reason.
    - The other four path cases fail only on the new message text. v2 already refused
      them before the token.
    - I then re-applied the fix.
- **(b) Production path?** Yes.
  - The tests call `trial.main`, which runs the real `_check_out`, `_ReportFile`, real
    `lstat` and real `mkstemp` against real paths.
  - Only the two credential seams are patched, both to fail the test if they are called.
  - One honest limit: the sticky test patches `os.geteuid`. It proves that `trial`'s rule
    refuses that case before the token. It cannot prove that the kernel would refuse the
    `rename`, because that needs a second real user.
- **(c) Fixture includes the fault?** Yes. Each case is the real bad path on a real file
  system: a real `NAME_MAX+1` name, a real symlink loop, a real `0500` directory, and a
  real sticky directory holding a real earlier report.

### Checks run (iteration 3)

- `./engine/nox.sh gate` (fmt, lint, types, test-3.14, licences-3.14, typos, docs): all
  successful, 746 passed and 1 skipped (`gnucash`).
- `engine/scripts/run-verify.sh`: C4 PASS, 38 of 38.
- `engine/scripts/check-threat-model-touch.sh`: evidence, exit 0.
- `gitleaks stdin --ignore-gitleaks-allow` over every changed file, the repo's pre-commit
  secret guard: no leaks. `git diff --check`: clean.
- **Not run by me:**
  - `C4-testenv-collect`, which needs Docker (Check's gate);
  - the other interpreters;
  - anything against a live paperless or a real `secret-tool`.

### Line numbers that moved from iteration 2

In `trial.py`:

- `_UnwritableReportError`, `:776`;
- `_ReportFile`, `:780-818`;
- `_check_out`, `:821-846`;
- `_run_linkage`, `:849`, with `check_base_url` at `:872`, `_check_out` at `:873` and
  `lookup_token` at `:874`;
- `main`, `:890`;
- `_run`, `:900`.

The test line numbers after `:635` moved too. Everything above `trial.py:775` is unchanged
from iteration 2.

## Iteration 2 (carried, unchanged except where iteration 3 says so)

> Line numbers in this and the following carried sections are iteration 2's (v2)
> tree. Iteration 3 replaced v2's `_check_out` and `_write_report`, as described above.

I started from iteration 1's patch (`iteration-v1/patch.diff`, applied unchanged) and fixed
the three implementation findings. The six deferred findings are for the human and are not
touched here. One of them is the blank-token-as-agreement question.

### C5: a failed write must leave `--out` as it was

- **Cause.** `main` wrote the report with `args.out.write_text(...)` (base `trial.py:466`).
  That call truncates `--out` before the first byte is written. Any failure part way (a full
  disk, `RLIMIT_FSIZE`, a quota) left a truncated file where a valid report had been.
- **Fix: remove the cause.** `_write_report` (`trial.py:786-805`) writes to
  `tempfile.mkstemp(dir=out.parent)`, then flushes and fsyncs, then calls `os.replace` over
  `--out`. On any exception it unlinks the temporary file and re-raises. `main` calls it at
  `trial.py:880`; the `OSError` message is unchanged.
- **This also covers `backtest`, deliberately.** Both commands write through the same block
  in `main` (base `:463-468`), and `backtest` had the same defect. Keeping two write paths
  would have meant a second branch in `main` just to keep the bug in one of them. The
  backtest's report keys and values do not change, and `tests/test_backtest.py` passes
  unmodified.
- **Two side effects, both visible at sign-off:**
  - The report's file mode is now `0600` (mkstemp's), where before it was the umask's
    (usually `0644`). The report is counts only, so either mode is acceptable. Restoring the
    umask mode would mean reading the umask with `os.umask(0)` and resetting it, which is not
    thread-safe.
  - A symlink at `--out` is replaced by the file, not written through.
  - ch.6 §6.6 says this (`06-runtime-view.md:441-443`).
- **Test.** `test_cli_a_failed_write_leaves_the_earlier_report` (`tests/test_linkage.py:445`)
  makes a real write fail. It seeds `--out` with a valid earlier report of about 250 bytes,
  ignores `SIGXFSZ`, sets `RLIMIT_FSIZE` to 64 bytes for the duration of `trial.main` only,
  and restores both in a `finally`. It asserts exit 2, the message, that `--out` is
  byte-identical, and that no temporary file is left. This is the reviewer's own
  reproduction, as a test. I chose a kernel limit over a monkeypatch because it does not
  depend on which call the implementation uses to write. It is Linux/Unix only, and so is
  the project.

### T5: every local input is checked before credential work

- **A URL with a query (or credentials, or a non-http scheme) reached `lookup_token`.**
  `lookup_token` validated it internally, but the brief's rule is that `trial` makes no
  lookup call before a refusal (criterion 4).
  - **Fix.** `_run_linkage` calls `paperless.check_base_url` (`trial.py:827`) before the
    lookup (`:829`).
- **A missing `--out` directory reached both the lookup and the client.**
  - **Fix.** `_check_out` (`trial.py:779-783`, called at `:828`) refuses when `--out` is a
    directory, or when its directory is missing or not writable. It raises
    `_UnwritableReportError` (`:775`). `main` (`:872-876`) turns that into a fixed message
    that never quotes the path, with exit 2.
  - This check only runs ahead of the token. `_write_report` still handles every real
    failure, so a race between the check and the write cannot truncate the report.
- **The unreachable test went around the real URL check.** It used a URL with a query
  (`tests/test_linkage.py:471` in iteration 1), which only passed because `lookup_token` was
  patched.
  - **Fix.** It now passes the valid `URL` (with the private path `/geheimpfad`) through the
    real `check_base_url` (`tests/test_linkage.py:502-526`). The injected error text still
    carries that path, a `?schluessel=geheimwert` query and the token, and the test asserts
    that no `geheim` substring reaches stderr.
  - For the `query` case it also asserts that the lookup and the client were really called.
  - It asserts that no file at all is left in the directory, not just that `report.json` is
    absent.
- **New refusal cases, all with `_forbid` (lookup and client fail the test if called):**
  - three URLs for the real check: a query, credentials, and `ftp://`
    (`tests/test_linkage.py:601-603`). Each expects exactly
    `the paperless settings were refused (PaperlessConfigurationError)`, with no location,
    so no URL part can appear.
  - two report paths: a missing directory, and `--out` that is a directory
    (`tests/test_linkage.py:636`).

#### A named change to #27's module (the brief requires naming it)

`src/autobook/pipeline/paperless.py:361-367` adds `check_base_url(base_url)`, a public
one-liner over the existing private `_base_url`. It is also added to `__all__` at `:63`.
ch.5 gains one sentence about it (`05-building-block-view.md:549-551`).

- **Why it is forced.** #27's only URL check is the private `_base_url`
  (base `paperless.py:336`), and it runs only inside `lookup_token` (base `:370`) and the
  client constructor (base `:417`). The brief forbids reaching either of those before a
  refusal.
- **Alternatives I rejected:**
  - `trial` calling `paperless._base_url`: cross-module private access, needing a
    `# noqa: SLF001`.
  - copying the about 20 lines of `_base_url` into `trial`: two definitions that can
    drift, for a security check.
- **No behaviour change.** The client and lookup paths are unchanged, and
  `tests/test_paperless.py` passes unmodified.

### T2: the threat model describes the new caller

`.oss-scanner/threat_model.md`:

- `:32-33` and `:62-63`: the client and the matcher are no longer "nothing calls it yet".
  Their one caller is the linkage backtest, which writes no link.
- `:76-89`, a new *Linkage backtest* component entry. It says:
  - it is read-only through the client (`GET` only), and writes only `--out`;
  - it checks every input, the URL and the report directory included, before the token;
  - its messages never quote a value, the token or the URL;
  - the report is counts only, and is replaced whole or not at all.
- `:264-266`, *Known gaps*: the matcher's blind spots can now skew D2's counts, the numbers
  proposal 0002 is decided on, as the security review suggested. They stay High once #41
  writes links.

The T2 gate now reports `PDCA-EVIDENCE: security-relevant paths touched and the threat
model updated` (run locally with `engine/scripts/check-threat-model-touch.sh`).

## Carried over from iteration 1 (unchanged in substance; line numbers refreshed)

### One change to #28's module (named, as the brief asks)

`src/autobook/pipeline/bill_matcher.py`: `credit_note_types` may now be empty.

- **Why.** The brief's CLI is "`--bill-type` and `--credit-note-type` (each repeatable, at
  least one bill type)". On the base, `MatchConfig` refuses an empty `credit_note_types`
  (`_type_names`, base `:109`). So a paperless with no credit-note type could not run D2.
- **What.**
  - `_type_names` takes `non_empty=` (`bill_matcher.py:107-112`), and `bill_types` stays
    required (`:208`).
  - `read_and_match_bills` skips the second query for an empty list, because the reader
    refuses an empty type list.
  - Docstrings and ch.5 *Bill matcher* are updated.
  - `tests/test_bill_matcher.py` passes unchanged.
- **Please decide at sign-off.** This relaxes something #28 did on purpose. The alternative
  needs no upstream edit: require at least one `--credit-note-type`. Reverting costs about
  six code lines, plus `test_no_credit_note_type_is_a_valid_setting` and
  `test_cli_needs_no_credit_note_type`.

### `src/autobook/pipeline/trial.py`

- Docstring `:1-41`, imports `:46-77`, `__all__` `:79`, `LINKAGE_REPORT_VERSION` `:92`.
- **Month loop refactor.** `_by_month` (`:191`) and `_history` (`:204`) come out of
  `backtest` (base `:300-318`), so both reports share one definition of a test month and of
  history. In iteration 1, `backtest`'s JSON was byte-identical before and after the change on
  7 corpora × 2 threshold pairs. `tests/test_backtest.py` passes unmodified.
- `_linkage_config` (`:434`) holds every parameter check, so the CLI can refuse before it
  touches a credential.
- `_dominant`, `_residual_split` and `_agreement_bands` (`:465-495`): one dominant-token rule
  serves both the residual split and the association block.
- `linkage` (`:497-652`) makes one pass over the months.
  - Each month is matched, then its kNN abstentions are split against the associations as
    they stand.
  - Only after that do the month's own pairs join the associations (`:602`). That ordering
    keeps the split free of the future.
- CLI pieces:
  - the subparser, `:682-710`;
  - `_SETTINGS` and `_PAPERLESS_KINDS`, `:726-748`;
  - `_number`, `:768`;
  - the new checks and the writer, `:775-805`;
  - `_run_linkage`, `:807`;
  - `main`, `:845`.

### Choices the brief did not settle

- **One extra whole-range read** supplies the skip counts and the duplicates. Adding up the
  monthly reads would count a document twice, because neighbouring months' ranges overlap.
  - Cost on the real run: each bill's `/metadata/` is fetched about two to three times.
  - I did not add a cache.
- **No `type=` on `linkage`'s numeric flags.** Argparse's refusal would quote the value, and
  the brief wants every refusal except a missing flag in the command's own code.
- **`--currency` must be `[A-Z]{3}`.** It is the one caller string the report repeats.
- **`lag_days` keys are strings**, so the returned dict equals its JSON round trip.
- **`skipped` lists all five reasons**, zeros included.
- **`conflicts` is not reported.** Criterion (1) does not list it. Adding it is a one-line
  change.
- **Failure messages omit the HTTP status of a refused request**, because messages never
  echo values. If 401 and 403 are hard to tell apart on the real run, relax this first.
- **`# noqa: PLR0911` on `main`**: there is one return per kind of refusal.

### Before reading the real numbers

- **Blank tokens count like any other token** (the deferred adversary finding). `agrees` can
  overstate slightly.
- **The residual is kNN abstentions only** (`residual_basis`), not 0001's cascade.
- **Months are read one after another**, so an edit in paperless during a run can show in
  some figures and not others.

## Refuting the test

- **(a) Genuine red?** Yes, at two granularities.
  - **Whole patch.** `engine/scripts/run-verify.sh`, run locally on this bundle with
    `PDCA_BUNDLE` and `PDCA_WORKTREE` set, reported: `C4 PASS — red without the fix (33 of 33
    failed), green with it` (ran 33, failed 33, 0 setup errors, 0 collection errors).
    Afterwards the worktree was byte-identical to `patch.diff`.
  - **This iteration's three fixes alone.** I restored the in-place `write_text` and removed
    the `check_base_url` and `_check_out` calls, keeping everything else. `nox -s test-3.14`
    on `tests/test_linkage.py` gave 6 failed, 27 passed:
    - the failed-write test, red because `--out` held the first 64 bytes of the new report
      instead of the earlier one;
    - the three URL refusals, red because the forbidden lookup was called;
    - the two report-path refusals.
    - I then restored the fixes.
- **(b) Production path?** Yes.
  - The tests call `trial.linkage` and `trial.main`. Through them they reach the real
    normaliser, `index_rows`, `KnnIndex`, `read_and_match_bills`, `paperless.check_base_url`,
    `_check_out` and `_write_report`.
  - Paperless is #27's `FakePaperless`. Only the two credential/network seams are patched,
    `paperless.lookup_token` and `paperless.PaperlessClient`, as the brief directs.
  - The write failure is a real kernel `EFBIG`, not a mock.
- **(c) Fixture includes the fault?** Yes.
  - The failed write has a real earlier report on disk and a real size limit.
  - The URL cases are real bad URLs, through #27's real validator.
  - The report-path cases are a real missing directory and a real directory.
  - The unreachable error is injected at three points (lookup, constructor, first query),
    with text that holds the token, the URL path and a query.
  - Iteration 1's invariant mutants still apply to the unchanged linkage logic: an all-months
    split, the split including the row's own month, no `already_linked`, duplicates summed
    per month, the first-seen tie-break, and a kNN history with the future. Each turned at
    least one test red.

## Checks run

- `./engine/nox.sh gate` (fmt, lint, types, test-3.14, licences-3.14, typos, docs): all
  successful, 741 passed and 1 skipped (`gnucash`).
- `ruff format` was applied to `tests/test_linkage.py`.
- `gitleaks stdin --ignore-gitleaks-allow` over every changed file, the repo's pre-commit
  secret guard without staging: no leaks.
- `git diff --check`: clean.
- `engine/scripts/check-threat-model-touch.sh`: evidence, exit 0.
- **Not run by me:**
  - `C4-testenv-collect`, which needs Docker (Check's gate);
  - the other interpreters;
  - anything against a live paperless or a real `secret-tool`.

## Left for the human (outside this slice)

The D0 checks and the real run:

```sh
autobook export …   # the corpus
python -m autobook.pipeline.trial linkage --corpus corpus.json --out linkage.json \
    --max-distance <x> --min-margin <y> --currency EUR \
    --before-days <n> --after-days <n> --paperless-url <url> \
    --bill-type <name> [--credit-note-type <name>] --total-field <name>
```

## Scratch file in the bundle

`iter3-trial-fix.diff` is the diff of this iteration's `trial.py` change on top of v2. I
used it to revert and re-apply the fix for the targeted red run in refutation (a). It is
not part of the contribution. The harness reclaims the bundle, so I did not delete it.
