# Adversarial review — issue 29 / linkage-backtest-report (iteration 2)

**Verdict: I tried to refute the fix and could not.** I found no concrete failing input
in the production path. Two scope notes for the human are below. The red→green evidence
holds.

## Evidence (red→green)

- **Not re-run locally.** The sandbox's `python3` has no scikit-learn, so I judged the
  frozen `gate-logs/C4-verify.log` instead. This is a toolchain gap, not a refutation.
  The log shows 33 passed with the fix and 33 failed without it, with 0 setup or
  collection errors.
- **Every red is for the right reason.** I checked each failure:
  - The report tests fail on `AttributeError: … no attribute 'linkage'`, reached from
    the test body through `_report` (`tests/test_linkage.py:183`), not from a fixture.
  - The CLI tests fail on `SystemExit: 2` from argparse's "invalid choice". None of them
    accepts that as a pass: each asserts `return == 0/2` plus the command's own stderr
    text or `"report": "linkage"`.
  - `test_cli_a_missing_flag_is_argparses_refusal` passes `SystemExit(2)` on the
    reverted tree but fails on the `--paperless-url` stderr assertion
    (`gate-logs/C4-verify.log:1837`). That is exactly the falsifiability the brief asks
    for.
- **The tests exercise the production path, not a copy.**
  `test_the_residual_is_what_the_backtest_abstains_on`
  (`tests/test_linkage.py:274-284`) checks `abstained` against the real `trial.backtest`
  kNN strata.
- **The planted numbers catch each mutation I tried:**
  - *Same-month leakage into the residual association.* Moving the update at
    `src/autobook/pipeline/trial.py:597-602` above the split at `:583-595` changes
    `agrees`/`disagrees`. March's RADWERK row would tie `{ZOO…:1, RADWERK…:1}` and go to
    "agrees", and February's NEU rows would leave `no_earlier_pair`.
  - *An all-months split.* This flips the planted RADWERK/WECHSEL case
    (`tests/test_linkage.py:251-253`).
  - *Dropping `already_linked`.* `test_an_earlier_month_takes_the_bill_two_months_could`
    goes red.
  - *A sign flip on the lag.* The `-3` and `-2` keys catch it.

## Attempts on the fix

I attempted each of these and **could not refute** any of them:

- **Overflow from a huge window** (`--before-days 99999999999`). The matcher works on
  ordinals and clamps the range (`src/autobook/pipeline/bill_matcher.py:372-374`,
  `:487-492`). No `OverflowError` escapes `main`.
- **NaN or inf thresholds** reaching `json.dumps(allow_nan=False)` uncaught at
  `trial.py:793`. `KnnIndex.build` refuses them first (`classifier.py:327-334`, the
  chained comparisons are false for NaN), and that check runs before the token
  (`trial.py:461`, `:817`).
- **An empty token or a bad row aborting the run after credential use.** `BankRow`
  allows an empty token, and the corpus contract already enforces `amount_cents >= 1`
  (`contracts.py:119`). Both match `bill_matcher.py:165`/`:171`.
- **The URL, token or a value leaking through stderr.** `_refused` passes on only a
  `_FIELD`-shaped location whose root is in `_SETTINGS`/`_THRESHOLDS`
  (`trial.py:761-765`). The URL refusals are tested with a query, userinfo and a
  non-http scheme before the token (`tests/test_linkage.py:603-605`).
- **Input checks running after credential work** (carried forward from iteration 1).
  `check_base_url` and `_check_out` now run before `lookup_token`
  (`trial.py:827-829`). The unreachable test runs with the real URL check active
  (`tests/test_linkage.py:471-485`).
- **A truncated report** (carried forward). It is fixed by the temp-file-then-replace
  write (`trial.py:786-804`) and covered by the `RLIMIT_FSIZE` test.
- **Band edges.** `_agreement_bands` uses the same `bisect_right` rule as `_bands`
  (`trial.py:491` vs `:253`).
- **Privacy of the report.** The report carries only counts, versions, thresholds,
  window days, the currency, lag keys and `YYYY-MM` labels (`trial.py:604-652`). The
  test checks memos, tokens, accounts, amounts in both forms, ISO dates, document IDs,
  correspondent IDs and type names.

## Findings

- NEEDS-HUMAN [human] — **This PR changes two upstream modules, against the brief's
  "beyond what a defect … forces; must be named in build-notes" rule.** I can't see
  build-notes, so I can't confirm the builder named these changes.
  - `src/autobook/pipeline/bill_matcher.py:107-111,208-209,557-558` relaxes #28's
    `MatchConfig` contract: `credit_note_types` was a required non-empty tuple and may
    now be empty, with the second query skipped.
  - `src/autobook/pipeline/paperless.py:361-367` adds a new public API to #27,
    `check_base_url`, and adds it to `__all__`.

  Both are plausibly forced. The brief makes `--credit-note-type` optional, and the
  carry-forward T5 finding asked for URL checks before the token. Still, both widen
  #27's and #28's APIs in #29's PR. The new matcher behaviour is tested only indirectly,
  through `tests/test_linkage.py:313-320`; nothing in `tests/test_bill_matcher.py`
  covers an empty `credit_note_types`. A human should confirm that these upstream
  changes are acceptable in this PR.
- (Informational, not NEEDS-HUMAN.) **The `backtest` command's output file changes, not
  just `linkage`'s.** `main` now writes `backtest`'s report through `_write_report`
  (`trial.py:879-882`) instead of `Path.write_text`. Two things change:
  - The report is created by `tempfile.mkstemp`, so it is now mode `0600` instead of
    following the umask (usually `0644`).
  - A `--out` that is a symlink is now replaced instead of written through.

  The brief's criterion (5) holds: the report's keys and values are unchanged and
  `tests/test_backtest.py` is untouched. The change also arguably helps privacy and
  atomicity. Even so, it is a visible behaviour change to the command the brief puts
  out of scope, and the docs don't mention it.

<!-- pdca:leaf-complete -->
