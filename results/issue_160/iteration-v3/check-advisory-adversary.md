# Adversarial review — issue_160 (iteration 3)

Grounded on `$PDCA_TARGET` (patch applied). I could not re-run pytest because `beancount` is not installed in this sandbox. The parser (`statement_source`), `staging`, `config` and `admission.admit_statements` are standard-library only, so I drove them directly with crafted bytes, using an `admit_statements` harness with a hand-built `CoaContract`. For the red→green leg I relied on the frozen `gate-logs/C4-verify.log`. It shows the red leg at 250 of 255 failed and the green leg at 255 passed, and I do not dispute it.

## Findings

- NEEDS-HUMAN [impl] — **A line or balance with a `CURRENCY` element but no readable `CURSYM` is silently given `CURDEF`, so the currency is assumed rather than read.** `src/autobook/pipeline/statement_source.py:582-588` (`_currency`) falls back to `default` whenever the `CURRENCY` child is a leaf, is self-closed, has no `CURSYM`, or has an empty `CURSYM`. `_line` (`:600`) and `_balance` (`:616`) both use it. Because `line.currency` is then non-empty, the `LINE_INCOMPLETE` guard in `src/autobook/pipeline/admission.py:450-456` never fires. Reproduced through `admission.admit_statements` with a source and an account that are EUR-only:
  - **Input:** `<STMTTRN>…<TRNAMT>-10.00</TRNAMT>…<CURRENCY><CURRATE>0.92</CURRATE></CURRENCY></STMTTRN>`.
  - **Result:** `status='admitted'`, and `proposals` holds `('2026-01-05', -1000, 'EUR')`.
  - **Same result:** `<CURRENCY>USD</CURRENCY>` written as a leaf, `<CURRENCY />`, and `<CURSYM></CURSYM>` are all admitted as EUR. A leaf `<CURRENCY>USD</CURRENCY>` inside `LEDGERBAL` makes the closing balance EUR.

  0005 `:760-761` says the line's own `CURRENCY` aggregate overrides `CURDEF`. An aggregate that is present but carries no symbol tells us the line is *not* in `CURDEF` and does not say what it is in. That fits the rubric's *Money* class ("a currency assumed rather than read") and *Admission* class ("a statement 'repaired' instead of rejected"). **Fix:** treat a present `CURRENCY` element without a non-empty `CURSYM` as no currency, so the line is rejected as "line without a date, an amount or a currency", or refuse the file as `NOT_OFX`. Add a red→green test through `propose` for each shape above.

- NEEDS-HUMAN [impl] — **`<LEDGERBAL>` written as a leaf with text (`<LEDGERBAL>junk</LEDGERBAL>`) is accepted as "no closing balance" instead of refused.**
  - **Where:** `statement_source.py:473-477` turns it into a leaf node. Since `LEDGERBAL` is in `_STRUCTURE` (`:151-156`), it is kept with `closed=True`. `_statement` (`:660-662`) then builds a `Balance` with `amount_state='missing'`.
  - **Probe result:** `read_statements` returns the statement with `ledger_balance=Balance(amount=None, amount_state='missing', asof=None, …)`, with no refusal and no misshapen flag.
  - **Effect:** the statement is admitted with `not_possible`/`no_closing_balance`, so the balance check is skipped for a statement that did carry a balance element.
  - **Why this is wrong:** 0005 §4.6 item 2 (`:342-345`) treats only an *empty* `BALAMT` as no balance. A structural aggregate that holds text is a parse failure. The same applies to `BANKACCTFROM`, `BANKTRANLIST` and `STMTTRN` written with text.
  - **Fix:** refuse an element in `_STRUCTURE` (other than the `<X />` forms the profile allows) when it carries text.

- NEEDS-HUMAN [human] — **The hold scan stops at the first syntax error, so intact correction records and closing balances after it are never scanned.**
  - **Where:** `_build` returns early on stray text (`statement_source.py:448-449`) and on a mismatched closing tag (`:453-454`). The tree, and so `_readable`/`_scanned`, holds only what came before.
  - **Cases** (each refused `NOT_OFX`, each reporting `markers=False` and `closings=0`, even though a later record is intact and carries `CORRECTFITID`/`CORRECTACTION` and an intact `LEDGERBAL` follows):
    - a stray `x` before the record;
    - a stray `</FOO>` before the record;
    - a stray `x` inside an *earlier* record;
    - an SGML comment before the record.
  - **Effect:** neither a `cash_correction` hold nor a `balance_conflict` hold is recorded.
  - **Spec text against it:** 0005 `:703-707` and `:790` ask for every intact record "of a statement that is itself incomplete" and "of a file rejected for another reason".
  - **Why this needs a decision:** the brief's criterion 1 names only "a multi-statement or truncated file", so this may be out of scope. A human should decide whether a mid-file syntax error counts as truncation (the current behaviour) or whether the scan must resynchronise. Mark it `[impl]` if the spec reading wins.

## Refutations attempted that did not land

- **Iteration-2 items 1–5.** All five held when I probed them:
  - an aggregate, record, marker or leaf nested out of its profile parent is flagged misshapen (`:388-401`, `_PLACE` `:168-197`);
  - lower- and mixed-case tags are refused but still scanned (`:404-411`);
  - an undated balance carries no currency (`admission.py:399-424`);
  - the issuer is read only from `OFX/SIGNONMSGSRSV1/SONRS/FI` (`:619-625`);
  - `000000.001` is intraday (`:547-548`, `admission.py:520-525`).
- **Exact cents and range.** `_cents` (`:551-573`) sets the context precision to the digit count plus 2 and traps `Inexact` and `Rounded`. `_AMOUNT` bounds the digit count and allows no exponent, so I could not get a rounded "whole" value. Out-of-range amounts are a per-file rejection, and `staged_sum` (`staging.py:286-301`) sums in Python, so a large total cannot overflow.
- **D4 single transaction.** The criterion-6 test (`tests/test_admission.py:1376-1407`) patches the production `Store.admit` so that it delegates to the original and then raises for the second file. It asserts that the first write happened (`written == [2]`) and that the snapshot is unchanged. This tests the real path, not a tautology. `Store.transaction` (`staging.py:231-244`) rolls back on any `BaseException`.
- **Date overflow.** I tried to get `_covered`'s `finish + _DAY` (`admission.py:588`) to overflow with a coverage ending 9999-12-31. Every route to it is cut off earlier by `OVERLAP` or `EARLIER`.

<!-- pdca:leaf-complete -->
