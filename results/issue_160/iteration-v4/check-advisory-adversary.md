# Adversarial review — #160 ofx-parser-and-admission-core (iteration 4)

Scope: `patch.diff`, `brief.md`, `check-gates.json` and `gate-logs/`, grounded on `$PDCA_TARGET`. Beancount is not installed in this sandbox, so I could not re-run `tests/test_admission.py`. That does not count against the fix: I relied on `gate-logs/C4-verify.log` (green 344/344, red 339/344). The parser is stdlib-only, so I ran `read_statements` directly on crafted OFX files (scripts in `probe/`).

## Findings

- NEEDS-HUMAN [impl] — **A file refused for its header gets no hold scan.** See `src/autobook/pipeline/statement_source.py:806-812` and `:842-843`. `_body` raises `Refused(OFX2)` or `Refused(HEADER)` before `_Parse` runs, so `scanned` is `()` and `admission._scan` (`admission.py:209-210`) records nothing.
  - Failing case: take a well-formed body with a record holding `<CORRECTFITID>F0</CORRECTFITID>` and a conflicting `LEDGERBAL`. Give it the header `OFXHEADER:100 / DATA:OFXSGML / VERSION:103`, or an `<?xml …?><?OFX OFXHEADER="200"?>` prolog.
  - Result: refused "unsupported OFX header" / "OFX 2.x is not supported" with an empty scan, so no `cash_correction` or `balance_conflict` hold is recorded.
  - The same body parsed with `_Parse(body).run()` yields `Scanned(markers=True, closings=(EodBalance(1000, 2026-01-31, 'EUR'),))`. The body is readable.
  - Why this matters: 0005:702-707 says "Every rejection … still scans **every** readable statement of the file", and :790 says "in every intact record of a file rejected for another reason". The iteration-3 ruling (brief.md:156, "follow 0005, not the narrower brief wording") applies the same way here.
  - Fix: scan the body after a header refusal and attach the scan to the `Refused`. Add a red→green test through `propose` for each header reason, asserting the hold.
  - If the human reads "readable statement" as excluding a file with a non-1.0.2 header, re-tag this as [human].

- NEEDS-HUMAN [impl] — **A ledger plugin's output can corrupt `propose --json` on standard output.** See `src/autobook/cli.py:300` and `:308`. `_admit` loads the ledger through `_read_ledger`, which only moves `sys.stdout` aside (`cli.py:333`). It does not use `_stdout_kept` (`cli.py:182`), which `export` uses to stop exactly this.
  - Failing case: a ledger whose plugin calls `print("x", file=sys.__stdout__)` or `os.write(1, b"x\n")` when it is imported.
  - Result: `autobook propose --json f.ofx` writes `x` to standard output ahead of the JSON list. The driver's parse fails, even though the store committed.
  - The documentation says standard output carries "with `--json` one document" (`docs/design/architecture/05-building-block-view.md:1433-1435`). The "is the ledger never written / nothing private on stderr" tests do not cover descriptor 1.
  - Fix: wrap the propose load in `_stdout_kept`, as `export` does. Add a test with a plugin that writes to `sys.__stdout__`.

- NEEDS-HUMAN [impl] — **Non-ASCII digits are accepted in amounts and dates.** `_AMOUNT` and `_DATE` use `\d`, which in a `str` pattern matches any Unicode decimal digit (`statement_source.py:129-132`).
  - Failing case: `<TRNAMT>-١.00` (Arabic-Indic one) or `-１.00` (fullwidth one) is admitted as -100 cents. `<DTPOSTED>2026010٥` is read as 2026-01-05.
  - The value is unambiguous, so no wrong amount is staged. Still, the parser accepts text no OFX 1.0.2 converter emits; per the rubric, a statement should be rejected rather than "repaired".
  - Fix: use `[0-9]` or `re.ASCII`, and add one parser case. This is a low-priority conformance nit.

- NEEDS-HUMAN [human] — **A non-money `BALLIST` entry rejects the whole statement.** `_statement` reads every `BAL` `VALUE` as a money balance in `CURDEF`, whatever its `BALTYPE` (`statement_source.py:973`, `admission.py:460-463`).
  - Failing case: an otherwise valid statement with `<BAL><NAME>Rate</NAME><DESC>Interest rate</DESC><BALTYPE>PERCENT</BALTYPE><VALUE>2.125</VALUE></BAL>` parses that entry as `amount_state='fraction'`. It is rejected "amount not in whole cents", and the rejection recurs on every handover.
  - This fails closed and ofxstatement does not write `BALLIST`. But it is not one of the interim rejections the human accepted (brief.md:126 item 9), and 0005 does not mention `BALTYPE`.
  - A human should decide: either `PERCENT`/`NUMBER` entries are not balances, or this rejection is accepted and documented.

- **Note on the evidence, not a refutation.** C4's red leg reverts every non-test hunk to the stubs (brief.md:68). So "339 of 344 failed" shows only that the suite needs the modules to exist. It does not show that the six iteration-3 regression tests would have gone red against iteration 3's parser. For example, `test_the_scan_reads_on_past_a_syntax_error[*]` (`tests/test_ofx.py:793`) and the header-junk rows of `test_a_large_junk_file_is_refused_in_memory_proportional_to_its_size` (`tests/test_ofx.py:926`) fail in the red leg only because of `NotImplementedError`/argparse. The `iteration-v3/` code is not in this sandbox, so I could not check this. A reviewer counting C4 PASS as proof of the carry-forward fixes is over-reading the gate.

## Refutation attempts that failed

The following held when I tried to refute them on the parser directly:
- **Hidden or dropped records:**
  - a record wrapped in an unknown element inside `BANKTRANLIST`;
  - a nested `STMTTRN`;
  - a second `DTSTART`;
  - a `CURRENCY` directly in `STMTRS`;
  - a marker inside `PAYEE`.

  All are refused as "does not parse as OFX", and the hold scan still sees the marker and the closing balance.
- **Markers written as unreadable tags:** a marker tag with a vertical tab or an attribute is refused without a hold. The record is not well formed, so this is defensible.
- **Unread elements:** `ORIGCURRENCY` is never read, and `PAYEE/NAME` is ignored.
- **Admission rules:**
  - `_open` uses the `open`/`close` dates correctly, given Beancount's same-day sort order.
  - The gap, overlap and earlier rules stay fail-closed per currency.
  - `_scan` cannot raise a false conflict from a row without a closing balance, because `closing_balance_date` is `None` there.
  - `staged_sum` cannot overflow (it sums in Python).
  - The single `BEGIN IMMEDIATE` transaction rolls back on any exception, and the report is printed after the commit.

I found nothing that admits a wrong statement or stages a line from a rejected one.
<!-- pdca:leaf-complete -->
