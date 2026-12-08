# Adversarial review — ofx-parser-and-admission-core (round 8)

Scope: the four round-7 carry-forward fixes (brief.md:208-215), checked against the target source at `$PDCA_TARGET`. The parser is standard-library only, so I ran `autobook.pipeline.statement_source.read_statements` directly against `tests/fixtures/synthetic/ofx_builder.py` files. Beancount is not installed in this sandbox, so I could not run `propose` end to end. That does not weaken the finding below: `_judge` → `_scan` (admission.py:212-213, :291-307) builds holds only from `Refused.scanned`, and `scanned` is the thing I observed directly.

Evidence: `gate-logs/C4-verify.log` shows the green leg passed 552 of 552 and the red leg failed 547 of 552 with no collection or setup errors. The red leg reverts the three modules to stubs, so the red→green evidence is genuine. I do not dispute the gates.

## Findings

- NEEDS-HUMAN [impl] — **Holds are still lost past the depth limit when the wrappers are elements the scan reads** (carry-forward #1, brief.md:211). `open` refuses to open a level once every open level has `scans` set (`src/autobook/pipeline/statement_source.py:796-799`, `_let_go` :833-843, `scans` :556-560). From then on, whatever the hidden element holds is read as part of the innermost open element:
  - a `<STMTTRN>` that was not opened gets no `_Mark` of its own;
  - `_mark` (:711-715) finds `record is None` under a `LEDGERBAL`/`BANKACCTFROM` wrapper and marks nothing;
  - a `<LEDGERBAL>` that was not opened is never `collect`ed (:822-823), and its `BALAMT`/`DTASOF` leaves are dropped in the `STMTTRN` they land in.

  I wrapped the 2nd `STMTTRN`, or the `LEDGERBAL`, of the suite's own case (test_admission.py:1319-1328) in N wrappers:

  | wrapped / wrapper | N = 30 (below limit) | N = 45 (past limit) |
  |---|---|---|
  | correction record in 45 `<LEDGERBAL>` | `markers=True` | **`markers=False`** → no `cash_correction` hold |
  | correction record in 45 `<BANKACCTFROM>` | `markers=True` | **`markers=False`** |
  | closing `LEDGERBAL` (100.00 on Jan 31, conflicts with JAN's 985.00) in 45 `<STMTTRN>` | closing read | **`closings=()`** → no `balance_conflict` hold |
  | closing `LEDGERBAL` in 45 `<BANKACCTFROM>` | closing read | **`closings=()`** |
  | whole `STMTRS` in 45 `<STMTTRN>` | identity + closing read | **identity `None`, closing lost** |

  The file is still refused (`does not parse as OFX`, nothing staged). But these are the same holds the human required to "survive the nesting limit", and below the limit the same file raises them. That contradicts two claims in the module docstring:
  - statement_source.py:55 ("wherever in the statement they are nested (past the depth limit too)");
  - statement_source.py:69-71 ("wrappers of any depth hide no record or closing balance").

  The new test matrix (test_admission.py:1284-1293) only wraps an element in elements the scan does not read, or in its own kind ("records in records", "closing balances in closing balances"). It never tries the cross-kind case, which is the one branch where `_let_go` returns False. To fix it:
  - an element that cannot be opened past the limit still has to start its own record mark or closing-balance collection, or a scanning level that can no longer be intact has to be let go (an outer `LEDGERBAL` with a record opened inside it, for example);
  - the matrix needs cross-kind rows: record in `LEDGERBAL`, record in `BANKACCTFROM`, `LEDGERBAL` in `STMTTRN`, `STMTRS` in `STMTTRN`.

## Attempted refutations that did not land

- **Carry-forward #2, unclosed NAME/MEMO** (`_value`, statement_source.py:775-782). I compared closed and unclosed forms of `Shop\r\n\t` and `m\r\n  `, an entity-bearing NAME (`A &amp; B&#xA0;`), a NAME that is only whitespace, and an unclosed NAME followed by `</STMTTRN>`. Closed and unclosed staged identical text every time. A comment inside a NAME is refused `does not parse as OFX`. One consequence: in typical unclosed SGML, every NAME and MEMO now carries the trailing layout line break. That follows from the human's ruling at brief.md:212, so I do not raise it.
- **Carry-forward #3, declared encoding** (`_header`, statement_source.py:960-998). Every case below fails closed:

  | Header | Result |
  |---|---|
  | `ENCODING:USASCII` + `CHARSET:1252` | `unsupported character set` |
  | `ENCODING:utf-8` (lower case) | `unsupported character set` |
  | `encoding:UTF-8` plus `ENCODING:UTF-8` (repeated, either case) | `unsupported character set` |
  | a padded ` CHARSET :1252` after `CHARSET:NONE` | `unsupported character set` |
  | `ENCODING:USASCII` + `CHARSET:NONE` with a UTF-8 `é` | `does not parse as OFX` (the byte is decoded as U+FFFD and sets `broken`) |
  | `UTF-8` / `NONE` | accepted |

  Every refusal still carries a scan (`len(scanned)==1`). I found no silent UTF-8 decode of a file that declares another charset.
- **Carry-forward #4, scan cost** (admission.py:277-310, staging.py:257-267). `admitted_identities()` is read once. `store.admitted(source)` is read once per distinct source, and each hold is written once per distinct key. With many distinct identities that match no source, `_sources_of` stays in memory and runs no query. The trace test (test_admission.py:1363-1397) compares the statement count for 4 and 400 statements, which is a real bound. I found no per-statement staging query.
- **Verdict claims in check-gates.json.** C4-verify's "red without the fix (547 of 552 failed), green with it" matches the log (lines 19 and 61330). I found no tautological or mocked-away assertion in the new depth-limit or trace tests. The weakness is coverage (above), not a test that passes for the wrong reason.

<!-- pdca:leaf-complete -->
