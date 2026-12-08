# Adversarial review: #160 ofx-parser-and-admission-core (iteration 5)

**Evidence, re-run.** I ran the green leg on `$PDCA_TARGET` with the instance venv (Python 3.14, Beancount 3.2.3): `tests/test_ofx.py` and `tests/test_admission.py` gave 372 passed. In the red leg of `gate-logs/C4-verify.log`, 372 of 377 tests fail, with no setup or collection errors. The 5 that pass are the first 5 tests run, which are `tests/test_skeleton.py` tests, so they are not the bundle's own tests. The tests drive the real `autobook.cli.main(["propose", …])` path and read the store back through their own SQLite connection, so they do not test a copy of production. The tests for the four iteration-4 fixes check what they claim:
- header refusal: `tests/test_admission.py:1069-1110`, which also checks both holds;
- the plugin writing to descriptor 1 or `sys.__stdout__`: `:1540-1640`;
- fullwidth and Arabic-Indic digits: `:445-447`, `tests/test_ofx.py:284`;
- PERCENT/NUMBER `BAL` entries admitted and then chained: `:1495-1520`.

## Findings

- NEEDS-HUMAN [impl] — **Text shaped like a tag but outside the tag grammar is read silently as leaf text.** This hides correction markers, and even whole records, from the parser and from the hold scan. The cause is `src/autobook/pipeline/statement_source.py:126`: `_TAG` only matches `<NAME>`, `</NAME>` and `<NAME />` with nothing but whitespace after the name. Any other `<…>` is not a tag, so it becomes part of the leaf value that runs to the next real tag (`:606-610`, and the closed-leaf branch at `:598-605`). It only counts as a syntax error when it falls between leaves (`:583-584`). The parser is inconsistent here: `<MEMO>A <B> C</MEMO>` is refused ("does not parse as OFX"), but `<MEMO>A <B x> C</MEMO>` is admitted. Both cases below are reproduced:
  1. **Through `propose`.** I took the suite's own `JAN` file and changed `<MEMO>synthetic one</MEMO>` to `<MEMO>synthetic one <CORRECTACTION x>DELETE</MEMO>`. Result: exit **0**, `file 1: admitted`, both lines staged, **no `cash_correction` hold**, and the stored `raw_memo` holds the tag text. The check at `admission.py:338` never fires.
  2. **Parser only.** A record with an unclosed `<NAME>` (OFX 1.x SGML style), followed by `</STMTTRN x>`, `<STMTTRN x>`, `<TRNTYPE x>DEBIT`, `<DTPOSTED x>20260106`, `<TRNAMT x>-500.00`, `<FITID x>2`, then the real `</STMTTRN>`. `read_statements` returns **one** line, and its `NAME` swallows the second record. A lenient reader would see two records. On a source's first statement (`no_predecessor`), nothing downstream catches the missing −500.00.

  A converter that follows the profile never emits this, because ofxstatement escapes `<` as `&lt;` (0005 §4.6 rule 1: "closed tags and XML escapes"). So refusing it costs no valid file. Admitting it reads a statement that breaks the profile instead of refusing it. It also goes against the parser's own stated rule that it "never drops a record" (`:31`).

  **Fix:** treat a `<` followed by `/`, `!` or a letter that is not a complete `_TAG` match as a syntax error (`self.error()`). This keeps the scan's resync behaviour. Add red→green tests for both cases through `propose`, asserting exit 7, nothing staged and the `cash_correction` hold.

## Refutations tried that did not hold

None of these needs action:
- **Iteration-4 item 1 (header refusal still scans).** `_body` returns the header's reason and still parses the body (`statement_source.py:809-830`). `read_statements` then raises with `scanned` (`:1072-1074`), and `_judge` records the holds from it (`admission.py:209-210`). Variants tried, each refused with its reason and still scanned:
  - a stray header row;
  - `OFXHEADER:200` in front of an SGML body;
  - no header at all;
  - `<?xml` after header rows.
- **Iteration-4 item 2 (stdout).** `_admit` loads the ledger under `_stdout_kept` (`cli.py:298-303`), which moves descriptor 1 aside (`:442-477`).
- **Iteration-4 item 3 (digits).** `_DATE`, `_AMOUNT` and `_ENTITY` use `[0-9]` (`statement_source.py:129-138`). There is no `\d` or `isdigit` in the touched modules. A numeric entity that decodes to a fullwidth digit is still refused.
- **Iteration-4 item 4 (BALLIST).** `_money` (`:943-947`) skips PERCENT/NUMBER entries. A `BALTYPE` nested out of place or in lower case falls back to money, so the statement is rejected (fail-closed). `BAL` and `VALUE` out of place are refused (`_PLACE`, `:236-237`).
- **Amounts.** I tried `-.5`, `10.`, 101-digit values, 30-digit fractions and out-of-range values. Each gives whole cents exactly or a fixed rejection. `staged_sum` adds the amounts in Python (`staging.py:301`).
- **Hold missed inside one call.** A rejected file B that sorts before file A, and whose balance conflicts with A, gets no `balance_conflict` hold when A is admitted later in the same call. This matches 0005:740-744 ("as if each were handed over in its own call in that order"), and B gets the hold on its next handover. Not a defect.
- **A line in another currency** (CURDEF EUR, a `CURRENCY` of USD, both declared) is left out of the EUR reconciliation (`admission.py:639`) but the statement still records `passed`. This matches 0005 (one balance currency per v1 statement; overlap per currency is #31's). Not a defect in this diff.
- **Store and transaction.** One `BEGIN IMMEDIATE` per call, with a rollback on any exception (`staging.py:232-244`). The ledger is loaded inside it (`cli.py:302-304`). I found no commit on any other path.

I could not refute anything else. There is no `[human]` finding.
<!-- pdca:leaf-complete -->
