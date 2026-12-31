# Adversarial review: propose-classifies-pending-rows

**Result: the fix is not refuted. There is one low-severity regression in an edge case, and one gap in the tests.**
I ran everything on scratch copies of `$PDCA_TARGET`, with a fresh environment (Python 3.13, beancount 3.x, scikit-learn 1.10). `$PDCA_TARGET` was not changed.

## Findings

- NEEDS-HUMAN [impl] — **Low (regression, edge case).** `src/autobook/cli.py:466`: `propose` with standard output closed (`>&-`) now fails if a ledger plugin writes to descriptor 1 itself.
  - Case: a ledger whose plugin calls `os.write(1, …)`, run as `autobook propose … FILE >&-`. The base exits 0 and admits the statement. The patched code exits 2 with "the ledger has 1 load error(s) … Bad file descriptor", and nothing is recorded.
  - Cause (confirmed): `staging.open_store()` moved inside `_stdout_kept()` (`src/autobook/cli.py:457`). On entry descriptor 1 is still closed, so nothing is set aside. Opening the store then leaves a read-only `/dev/null` at descriptor 1, and the plugin's write fails. On the base the store was opened first, so that descriptor was pointed at standard error.
  - Without such a plugin, `>&-` behaves as on the base. `export >&-` with the same plugin still exits 0.
  - Possible fix: when descriptor 1 is closed, point it at `os.devnull` for writing before the store is opened. Keep the store opened after `load_inputs`, which iteration 1 asked for. Case 13 covers only `2>&-`.

- NEEDS-HUMAN [impl] — **Low (weak tests; the shipped code is right in all three).** Three clauses of the brief can each be broken with the whole suite still passing (3598 passed, 16 skipped, for each change alone):
  - `src/autobook/pipeline/disposition.py:255`, hold 4 for a **kNN** proposal. I limited this branch to `method == "rule"`. Case: three `KAPPA SEND` lines corrected in review to `Assets:Pound` (GBP), then a new EUR `KAPPA SEND` line. It became `create` into the GBP account; the shipped code queues it with "account has another currency". `tests/test_propose_classify.py:831` uses rules only.
  - `src/autobook/pipeline/disposition.py:237`, "`confidence` is NULL for a rule". I dropped the `result.method == "knn"` condition. Case: `[knn]` set, and a rule decides `ALPHA BAKERY`, which kNN also knows. The rule's row then got `confidence = 1.0`. The assertion at `tests/test_propose_classify.py:348` runs without `[knn]`, so it cannot see this.
  - `src/autobook/pipeline/disposition.py:209`, `normaliser_version` after a changed profile. I kept the first stored version for good. The shipped code does update it (`1-4a4ac827dc25` to `1-61c8eb955251`, revision unchanged), but no test changes a profile.

## Attempted to refute; could not

- **Red→green evidence.** Reproduced: 157 passed with the fix, and 81 failed / 76 passed with `src/` reverted, the same as `gate-logs/C4-verify.log`. The tests go through `cli.main` and read staging with plain SQL, so they exercise the production path.
- **The holds, by mutation.** The tests catch each of these changes: the multi-currency hold skipping trade lines, "several" and "other" currency mixed up, a subset instead of an exact currency match, a removed source classified again, line currencies left out, and the corpus left out of the index.
- **The balance-currency filter** (`src/autobook/staging.py:862`), which iteration 2 left untested. Removing its `status = 'admitted'` still passes the tests. In the rejected statement I tried (EUR, with a USD balance), `balance_currency` was stored as NULL, so the filter made no difference there. I do not ask for a test.
- **Other surviving changes that need no test.**
  - Comparing `disposition` or `method` for a revision (`src/autobook/staging.py:1245`) is redundant today, because another compared column changes with it.
  - `not_auto` (`src/autobook/pipeline/disposition.py:201`) has no effect that staging holds, as the brief says.
  - The half-life in the digest (`src/autobook/pipeline/disposition.py:130`) is a constant.
- **Inputs meant to crash the batch.** Memos that are only digits or punctuation, a 300-character memo, a 0.00 line, corrections of such rows fed back into the index, and a ledger with no history under `[knn]` all exit 0.
- **Refusals.** An unreadable rules directory, a file in place of the configuration directory, a 401-digit `min_margin`, a date as a threshold, and `knn = 3` all exit 2 without quoting the value.
- **A removed source.** Its rows keep their proposal when a rule changes, repeated runs do not raise the revision, and the rows are decided again once the source is back.

The brief already puts one point to the human at sign-off: until the next child lands, a line already in the ledger and both sides of a transfer can get `create`. I do not file it again.

<!-- pdca:leaf-complete -->
