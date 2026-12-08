# Build notes — issue 161, balance-chain-full

Base: `d3eb5ff` (main plus #160's accepted patch). "base:" lines refer to it, "now:" lines to
the patched worktree. Nothing was committed or pushed.

## For you to decide at sign-off

1. **A refused run records no holds.** 0005 §9.3 says a `propose` refused with exit 3 still
   records the source holds it would raise. The brief says "nothing written to staging", and I
   built that (now: `cli.py:306-313`, `admission.py:241-252`; the transaction rolls back). So a
   cash correction handed over in a refused run is not held until it is handed over again. ch.5,
   0005 *Open questions* and the threat model say so and point to #46.
2. **A periodless currency change is not refused with exit 3.** §9.3 refuses that too, but the
   brief limits this child to the mode comparison. Removing child 1's blanket periodless
   rejection would then let a source reconfigured from EUR to USD start a second chain. I
   reject that file instead ("currency differs from the periodless chain's", exit 7, in
   `_periodless_link`). The exit-3 version would be about 5 lines in `_same_modes`:
   `if source.periodless and recorded_currencies != set(source.currencies): raise GateRefused(...)`
   plus a store query. Say if you want it here rather than in #46.
3. **A periodless source configured with two currencies** is rejected per file at admission.
   A configuration error (exit 2) would be about 3 lines in `config.py`, which the brief did not
   put in scope.
4. **Criterion 5 named too few child-1 cases.** `balance-after-period-end` (base:
   `test_admission.py:904-909`) pins the split boundary that criterion 1 ("a later as-of date")
   removes, so I removed it too. **The PR body must list all three:**
   - `balance-after-period-end`: removed (now admitted, `uncovered_day`).
   - `earlier-than-admitted` (base `:947-952`): removed (now admitted).
   - `periodless` (base `:953-957`): renamed `periodless-with-a-printed-period`, reason now
     "periodless statement dates not as the profile writes them".

   No other child-1 assertion changed. There was no child-1 "no retry" assertion.
5. **I edited 0005 *Open questions*** (base `:3694-3705`), which is outside the brief's doc list.
   Child 1 had written split-boundary text there too, and it would now be false.
6. **New reason strings that 0005 does not spell out:** the three periodless shape and currency
   ones, plus the one in item 2. 0005 gives the others verbatim.
7. **"Naming it"** (0005 §5, *Out of order*): the other statement's checksum is in the stderr
   report (`Outcome.detail`) and in the hold's `balance_checksums`. The stored reason stays fixed
   text, and the `--json` report does not carry the checksum. This follows child 1's "two
   producers" pattern.

## What changed and why

`src/autobook/pipeline/admission.py`
- Removed the split boundary: base `:79,84,88` (reasons), `:372-373` (periodless), `:382-384`
  (earlier), `:576-579` (balance after period end), `:460-474` (`_latest_covered`), `:627-692`
  (`_covered`, `_balance_check`).
- `_period` (now `:868`): the covered cutoff is `min(DTASOF, DTEND)`. Without the `min`, lines
  after the period end would get in; a test pins this.
- `_missing` (now `:939`): only a gap after the latest *earlier* covered day rejects.
- `_Part`, `_View`, `_check` (now `:504-670`): one representation for admitted statements and
  the newcomer, so the own check, the rechecks, the pair rule and the rejected-file scan sum
  lines the same way. Days are ordinals, so 9999-12-31 + 1 cannot overflow. Only statements
  carrying the currency give days or lines (0005:598-600). **That observed-only case is checked
  by reading only**, as the brief allows: under D1 no observing statement can have a line inside
  days another statement covers, so no test can distinguish it today.
- `_chain` (now `:956`): own check first (no hold), then all pairs, then rechecks. The pairs
  compare only neighbouring balances, since sums telescope. A recheck is one of those pairs, so
  it cannot fail after they pass (hence the `assert`). Comparing all pairs would be O(n²) and
  would record one hold per disagreeing combination.
- `_scan_covered` (now `:460`): runs for every rejected file, refused ones included (0005:708-715
  and the threat model's "every readable statement"). It compares only the nearest covered
  balance, and skips a date that already has an admitted balance (the same-date comparison owns
  it). Child 1's bounded-read test therefore passes unchanged. My first version limited this
  scan to files that parse; I dropped that as contrary to the design.
- `_periodless_shape`, `_periodless_link` (now `:1008-1058`).
- `_retry`, `_all_or_none`, `_attributed` (now `:255-319`).

`src/autobook/staging.py` (columns already existed; base `:377` hard-coded `periodless` 0 and
copied `period_start` into `coverage_start`)
- Writes both from the row; reads `periodless` and the check record.
- `staged_sum` (base `:290-305`) replaced by `staged_lines`.
- New: `periodless_modes`, `recheck`, `withdraw`.

`src/autobook/cli.py`: exit 3 (base `:51`, `:302-303`, `:578-579`).

Docs: ch.5 "As built" (base `:390-458`), threat model (base `:86-162`), 0005 as above.

## Alternatives ruled out

- **SAVEPOINT for the periodless first call** instead of `withdraw()`. A rollback would also
  drop holds that must stay (cash corrections, conflicts with earlier-admitted statements) and
  the other sources' decisions made in between, so every file would need judging again.
  `withdraw` is one method of four `DELETE`s.
- **`opening_balance` for `uncovered_day`**: left NULL, like `balance_anchor`. ch.5 says
  "NULL without one" of the previous statement, and across a gap there is none.

## Limits worth knowing

- Under D1 a retried file can never be admitted: whatever supplies its gap also overlaps it. So
  the retry only changes the recorded reason, and a second productive pass cannot be built in a
  test until #31.
- Each admission now loads the source's admitted rows and lines. That is linear per file, which
  is fine for personal-ledger sizes; I did not benchmark it.
- A file holding one cash statement and one investment statement is attributed by the cash one,
  because the scan reports no investment identity. It still blocks that source's first call.

## Refuting the test

**(a) Genuine red?** Yes. `engine/scripts/run-verify.sh`: `C4 PASS — red without the fix
(46 of 355 failed), green with it`. Running `tests/test_balance_chain.py` alone with the
production hunks reverted gave 45 failed, 5 passed. All failures were assertion failures, with
no import or attribute errors. The 5 that pass on the base are controls: the two permutations
already in order, the retry-terminates case, and the two "agrees, so no hold" cases.

**(b) Production path?** Yes. Every case goes through `autobook.cli.main(["propose", …])` with
the real parser, the ledger reader on a real `.beancount` file and the real SQLite store. Rows
are read back with plain `sqlite3`. No Autobook code is mocked. The "same transaction" claim is
checked by tracing the SQL actually run (one `BEGIN IMMEDIATE`, one `COMMIT`, with both the
insert and the update between them).

**(c) Fixture includes the fault?** Yes. The contradicting balances, the missing month, the
out-of-order arrival, the unattributable file and the changed setting are all in the files and
configuration handed over.

## Verification run

- `engine/nox.sh gate` on the worktree: fmt, lint, types, test-3.14 (1446 passed, 1 skipped for
  no gnucash, 15 deselected), licences, typos and docs all green. Only Python 3.14 was run; CI
  runs the matrix.
- The target's pre-commit secret guard over the staged files: passed, then unstaged.
- No external dependency was missing.
