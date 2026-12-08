# Adversarial review — #160 ofx-parser-and-admission-core (iteration 6)

**Verdict: I could not refute the fix.** I made a real attempt against the evidence, each of the six iteration-5 carry-forward items, and about thirty new edge inputs. Nothing produced a partial admission, a line staged from a rejected file, a lost hold, an uncaught error, or exit 2 where a per-file exit 7 was due. I raise no NEEDS-HUMAN item.

## The evidence
- **Red→green, adjudicated from the frozen gate logs (#403).** `gate-logs/C4-verify.log` shows green at 437/437. The red leg, with every non-`tests/` hunk reverted, fails 432 of 437 with 0 setup and 0 collection errors, so the failures are real assertions and not import or fixture errors. The 5 tests that pass in red are the pre-existing skeleton tests.
- **I re-ran the parser tests here:** `tests/test_ofx.py` passes 211/211 on the host Python 3.14, read-only, against `$PDCA_TARGET/src`.
- **I could not re-run `tests/test_admission.py` here:** Beancount is not installed in this sandbox and cannot be installed offline. This is a missing tool, not a sign the fix is broken (#236). The frozen C4 logs cover these tests, so I am not raising it as an item.
- **The tests exercise production code, not a copy.** The seam test at `tests/test_admission.py:2076-2107` patches the real `staging.Store.admit`. It imports `staging` inside the test body, asserts that the first file's row was written before the raise (`written == [2]`), and compares a snapshot of every table. A version that committed per file would fail it.
- **`nox -s gate` ran in full** (`gate-logs/C4-ci.log`). It skipped only `tests/book/test_testenv_book.py`, which needs `gnucash` and is outside this change. All changed modules also parse under the 3.11 grammar (`requires-python >=3.11`).

## Attacks on the fix (none landed)
- **Iteration-5 items 1–2, bad bytes and malformed markup** (`src/autobook/pipeline/statement_source.py:869-892`, `:660-669`):
  - An `\xff` or `\xc3` byte early in the body still yields the later record's `markers=True` and the closing balance.
  - Raw `<CORRECTACTION x>` in a MEMO, closed or unclosed, is refused as "does not parse as OFX" with the marker set.
  - The lower-case form `<correctaction x>` and a marker with no `>` (`<CORRECTFITID` at the end) are both refused with the marker set.
  - `<CORRECTACTION\n>`, with a line break before the `>`, is a valid tag. The statement parses with `has_marker`, so admission rejects it as a correction (`admission.py:341-342`).
- **Items 3–6, read in the code:**
  - An open directive with no currencies rejects (`admission.py:496`).
  - An empty `BALAMT` is excluded from stated, dated and carried currencies (`admission.py:400-427`, `statement_source.py:320-327`).
  - Every key, bank ID or `checksum:ordinal`, is looked up before the write (`admission.py:592-596`, `staging.py:274-284`). I found no input that reaches the `IntegrityError` path.
  - `--originals-from -` reads bytes only (`cli.py:244-250`).
- **Parser inputs** (`statement_source.py:139-259`): each of these was refused as NOT_OFX with the scan intact, or read correctly:
  - a marker inside an unknown wrapper or a `PAYEE` in the record;
  - `TRNAMT` inside a wrapper;
  - a processing instruction or CDATA;
  - an empty `TRNAMT`, which becomes "line without a date, an amount or a currency";
  - `+-10.00`;
  - an unknown entity, `&#0;`, `&#xD800;`, or a NUL byte in a MEMO, all kept verbatim;
  - a `BANKACCTTO` in the statement, which is not read;
  - a UTF-8 BOM and CRLF line ends, both accepted.

  A lower-case `CURDEF` (`eur`) is read as `eur` and then rejected because the ledger account does not declare it. That fails closed.
- **Admission chain** (`admission.py:320-385`, `:616-664`), run directly against a real `Store` with a hand-built `CoaContract`:
  - Files handed over out of order are judged in order, and the anchor is recorded.
  - A USD line inside an EUR statement is left out of the EUR sum, consistently with `staged_sum`.
  - A one-day gap with no movement rejects as "previous statement not admitted"; so does a statement ending on the 27th followed by March.
  - A closing balance before the period end acts as the cutoff, and the next statement starting the following day passes.
  - Two different files of one call with conflicting same-date closing balances: the first is admitted, and the second is rejected with a `balance_conflict` hold (0005 §5: "as if handed over in two calls").

## Informational, not a defect (no action asked)
- **A correction record whose own start tag is malformed raises no `cash_correction` hold.** Concrete case: `<STMTTRN x>…<CORRECTACTION>DELETE</CORRECTACTION>…</STMTTRN>`. The file is refused NOT_OFX and nothing is staged, but `Scanned.markers` is `False`. The broken start tag is skipped (`statement_source.py:660-669`), so the marker stands directly in `BANKTRANLIST`, where `self.stack[-1].record` is `None` (`:671-675`). This matches the module's own definition of an *intact* record (`:51-52`) and 0005's "every intact record", which the human told round 3 to follow. It does sit oddly beside the extra rule that a malformed *marker* tag still marks its record "so a marker cannot hide in markup that breaks the file" (`:663-665`). Per the rubric (*Definition of done*) this does not justify another round; if wanted, it belongs to #161 or #31's hold-scan work.
<!-- pdca:leaf-complete -->
