# Adversarial review: propose-classifies-pending-rows

**Result:** I could not refute the shipped code. One hold is under-tested: a wrong version of it passes the whole suite.

## Finding

- NEEDS-HUMAN [impl] — **Low (weak test; the shipped code is right).** `src/autobook/pipeline/disposition.py:258`: hold 4 must compare the target source's currencies with **the line's** currency. With `{row.currency}` replaced by the constant `{"EUR"}`, the whole suite still passes (3659 passed, 15 skipped). The tests of this hold (`tests/test_propose_classify.py:1087` and the kNN, two-source and staging-only cases around it) only book EUR lines. Concrete case, probed: `Assets:Pound` is opened with GBP and configured GBP, and `Assets:Savings` is configured EUR with an `open` that names no currency. A rule books a GBP line of `Assets:Pound` into `Assets:Savings`. The shipped code gives `queue`, "account has another currency"; the changed code gives `create`, so a GBP amount is proposed into a EUR account. The reverse also goes unnoticed: with `Assets:Savings` configured GBP, the shipped code gives `create` and the changed code queues the row. Add both cases.

## Evidence re-run

- I ran the proof in my own environment (Python 3.14, dependencies from PyPI). On the base (`src/` at HEAD, the patch's tests), 140 of the 215 tests in the three changed test modules fail, the same count as `gate-logs/C4-verify.log`. With the fix the full suite gives 3659 passed, 15 skipped (all shown are live paperless tests).
- The red is for the right reason. The failures I sampled are missing classifications (`None == 'grocer'`), inputs that are not refused (`0 == 2`), and the unknown `[knn]` key the brief predicted. None is an import or collection error. The tests go through `cli.main` or a subprocess and read staging with plain SQL.

## Attempted and not refuted

- **34 single mutations**, run against the classification, staging and admission tests. 29 are caught. They cover sign, split postings, hold order, vote share, version digest, transaction scope, rejected statements, the `chosen`/`rebound` filter, `not_auto`, and the import order for `2>&-`. Of the 5 that survive, one is the finding above. The other four are not defects:
  - Dropping the admitted-only filter for `balance_currency` (`src/autobook/staging.py:861`), which round 2 left untested, changes nothing reachable: `_record_rejection` (`src/autobook/pipeline/admission.py:469`) never records a balance currency for a rejected statement.
  - The order in which rows are read (`src/autobook/staging.py:829`) does not affect any result.
  - A missing rules file and one holding only `version = 1` could share a digest; both mean no rules.
  - For a removed source, whether a queued row with no proposal is classified again (`src/autobook/pipeline/disposition.py:176`) is not specified by the brief.
- **Edge inputs:** empty, blank and digits-only memos, a history with only a blank narration, a split whose fixed part equals or exceeds the amount, and a line of 0.00 are all queued without an error.
- **Configuration changes:** a removed source whose proposed account was also renamed in the ledger stays `queue` and keeps its proposal, as the brief asks. An approved row is unchanged when its rule's target changes later.
- **Stale reviews:** `decide` on a review of a row that was proposed again exits 3 and records nothing.
- **Size:** with 20,000 history entries and thresholds set, a repeat `propose` took about 1 second.
- **`export` with standard output closed** (`src/autobook/cli.py:862`, shared code): same exit code and message as the base for `>&-`, `>&- 2>&-` and `<&- >&-`.

## Note, no action asked

- `decide` accepts a plain `a` on a held row (exit 0): a EUR line proposed into the GBP source `Assets:Pound` became `approved` with that account, still with `disposition = queue`. The review does show the reason above the row. This follows from the brief ("keep the proposal"). The writer (#38) must therefore check the currencies again and not rely on the approval.

<!-- pdca:leaf-complete -->
