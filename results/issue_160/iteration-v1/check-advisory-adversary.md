# Adversarial review: issue_160 (OFX parser and admission core)

I tried to refute the red→green evidence, the D4 single-transaction claim, and the "admitted whole or rejected with a recorded reason" invariant. The evidence holds. The fix has three concrete holes. I reproduced each one by calling the production `autobook.cli.main([...])` through the bundle's own `World` fixture, using the instance venv with `PYTHONPATH=$PDCA_TARGET/src`. The probe tests are in `probe/test_probe.py` in this sandbox.

## Findings

- NEEDS-HUMAN [impl] — **One file with an oversized amount crashes the whole call. Nothing is recorded and the other files are not admitted.** `src/autobook/pipeline/statement_source.py:80` accepts up to 30 integer digits. `_cents` (`:357-363`) returns them as an unbounded Python `int`. The amount then reaches `INSERT INTO proposals` at `src/autobook/staging.py:392-408`, and SQLite raises `OverflowError: Python int too large to convert to SQLite INTEGER`. `_propose` catches only `ConfigError`/`StoreError`/`_Refused`/`sqlite3.Error` (`src/autobook/cli.py:276-284`), and `main` catches only interrupts (`cli.py:558-561`). So the traceback escapes and the process exits 1, which is not a §4.3 code.
  - **Failing case:** `propose good.ofx huge.ofx`. Here `good.ofx` is a valid January statement, and `huge.ofx` is a Savings (`ids = "bank"`) statement with `TRNAMT -999999999999999999999.00` and no `LEDGERBAL`.
  - **Result:** `OverflowError` is raised and `SELECT checksum, status FROM statements` returns `[]`. The valid file is not admitted, and the bad file gets no `rejected` row and no reason.
  - **Rubric classes hit:** *Failure granularity* (a per-file problem halts the call) and *Admission* (a rejection without a recorded reason).
  - The patch's own comment at `statement_source.py:81-82` says "a per-file problem must not halt the call".
  - The same risk exists in `staged_sum` (`staging.py:291-298`): SQLite's `sum()` raises "integer overflow". That one is caught, but it gives exit 2 and the whole call fails anyway.
  - **Fix:** bound the cents to the signed 64-bit range in the parser or in `_content`, and reject outside it with a fixed reason.
  - D4's rollback did hold: the store was left untouched.

- NEEDS-HUMAN [impl] — **The parser silently rounds a sub-cent amount once it has more than 28 significant digits.** `src/autobook/pipeline/statement_source.py:358` computes `Decimal(text) * 100` in the default context, which has 28-digit precision, so the product is rounded before the `to_integral_value()` test at `:361`.
  - **Failing case:** a line with `TRNAMT -1.00000000000000000000000000001`.
  - **Result:** the file is **admitted** (exit 0) with `proposals.amount = -100`. It should be rejected with "amount not in whole cents".
  - This contradicts the module docstring ("the parser never rounds", `:11-12`), 0005 §4.6 rule 4, and the *Money* rubric (rounding that does not preserve the exact-sum property).
  - `tests/test_ofx.py:165-178` has no value longer than 28 digits, so the test passes while the bug is present.
  - **Fix:** test the exponent of the exact `Decimal` (`Decimal(text).as_tuple().exponent >= -2` once trailing zeros are normalised), or scale inside a `localcontext` with enough precision and the `Inexact` trap set. Add a 30-digit case to the parametrisation.

- NEEDS-HUMAN [human] — **A statement for days before its ledger account was opened is admitted, and once admitted it is skipped on its checksum for good.** `_open` (`src/autobook/pipeline/admission.py:434-444`) compares `account.open` only with the earliest *line* date. It never compares it with `DTSTART`, `DTEND` or the closing balance's date.
  - **Failing case 1:** `Assets:Late` is opened `2026-02-01` in the test ledger. A January 2026 statement for it with no lines and `LEDGERBAL 100.00` is admitted (exit 0, `status = admitted`, `period_start = 2026-01-01`).
  - **Failing case 2:** the same account with period `2026-01-15..2026-02-15` and one line on `02-10` is also admitted.
  - In both cases the closing balance is dated on days the ledger says the account did not exist. It then becomes the source's chain anchor (`_balance_check`, `admission.py:554-566`), and D1 blocks any later correct statement for those days.
  - The ch.5 text (`docs/design/architecture/05-building-block-view.md:331`) and 0005 §5 (`docs/design/proposals/draft/0005-beancount-ledger.md`, about line 746: "an account not yet opened in the ledger … is admitted once that is fixed") expect this to be rejected and judged again.
  - Tagged `[human]` because "open" is not defined for a statement as a whole. Someone has to decide whether the open date must cover the period start, the closing-balance date, or only the lines. The code change is small once that is decided.

## Attempted and could not refute

- **The red→green evidence is genuine.** `gate-logs/C4-verify.log` shows 160 of 165 failing in the red leg, through argparse's `invalid choice: 'propose'` and `AttributeError` on the stubs. These are test failures, not collection or setup errors: every Autobook import is inside a test body (`tests/test_admission.py:10-11`, `:181`). The 5 tests that pass in the red leg are the skeleton/IMPLEMENTED tests.
- **Criterion 6 goes through production code.** It patches the real `Store.admit` (`tests/test_admission.py:1103-1111`); it does not use a copy. The seam only raises `sqlite3.OperationalError`, but my overflow probe shows `Store.transaction` (`staging.py:238-243`) also rolls back on non-SQLite exceptions.
- **I found no bypass** in:
  - the copy and two-producer merging (`admission.py:230-236`);
  - hold idempotency on a second handover (`INSERT OR IGNORE`, `staging.py:424-429`);
  - D1 overlap and bank-ID checks (`admission.py:496-512`);
  - the anchor and gap arithmetic in `_balance_check` (`admission.py:532-577`).
- I did not file a lower-value point: `BALLIST`/`BAL` `VALUE` is read as money whatever `BALTYPE` says, so a percentage `BAL` rejects with "amount not in whole cents" (reproduced). ofxstatement does not write `BALLIST`, which puts it outside the 0005 §4.6 profile.
<!-- pdca:leaf-complete -->
