# Advisory security review: #160 ofx-parser-and-admission-core

**Attacker-reachable inputs this diff touches:** OFX file contents (threat model "Where untrusted input enters" item 1: memo and name text written by counterparties, plus converter output that may be misparsed), the producer string and original checksum (item 2), and the FITID (item 3). All three reach `statement_source.read_statements`, `admission.admit_statements` and the staging store through `autobook propose`.

## Findings

- NEEDS-HUMAN [impl] — **High** (threat-model scale: "a statement is partly admitted", and "a cash statement's correction or reversal record is staged … instead of the whole statement being rejected"). `src/autobook/pipeline/statement_source.py:385-419` with `:347` and `:392-393`.
  - **The input:** the element names in the OFX file. The converter or driver controls them; a nonconforming converter is an accident the model counts.
  - **The problem:** names are matched case-sensitively against the uppercase tables (`_ONCE`, `_STRUCTURE`, `_LEAVES`). An element whose name differs only in case is taken for an unknown aggregate. Its children are not kept, and on close it is popped (`:392-393`). The file is not marked misshapen, so the parser drops it without a refusal instead of rejecting the file.
  - **Reproduced** with the patch applied, using synthetic bytes:
    - A statement with one uppercase record `<STMTTRN>…<TRNAMT>-1.00…</STMTTRN>`, then `<stmttrn><TRNTYPE>DEBIT<DTPOSTED>20260106<TRNAMT>-5.00<FITID>b</stmttrn>`, and `LEDGERBAL -6.00`, parses with **1 line and no refusal**. `<StmtTrn>` behaves the same way.
    - As a source's first statement, its balance check is `not_possible/no_predecessor`, so it is admitted with the second line silently missing. A statement without a `LEDGERBAL` behaves the same way.
    - A record carrying `<correctfitid>a<correctaction>REPLACE` parses with `has_marker == False`. The correction record is staged as an ordinary line, and no `cash_correction` hold is recorded.
  - **Fix:** in `_build`, refuse ("does not parse as OFX", with the scan) any tag name that is not all uppercase, or that matches a known name only case-insensitively. Add parser tests for `<stmttrn>`, `<correctfitid>`, `<reversalfitid>` and `<ledgerbal>`, plus one admission test that a first statement with a lower-case record is rejected (exit 7). `tests/test_ofx.py` has no tag-case case today.

## Checked, no finding

- **Money:**
  - `_cents` (`statement_source.py:480-502`) accepts only a bounded digit regex and scales an exact `Decimal` in a context sized to its digits, with `Inexact` and `Rounded` trapped. Values outside signed 64-bit range become the per-file reason "amount out of range".
  - No float appears anywhere.
  - `staged_sum` (`staging.py:286-301`) sums in Python, so an overflow cannot end the call.
- **Whole-or-nothing:**
  - `Store.admit` (`staging.py:356-416`) writes the statement row and every line in one call, and only after `_statement` returns.
  - Every reason raises `_Reject` before `admit`.
  - The call runs in one `BEGIN IMMEDIATE` transaction, rolled back on any `BaseException` (`staging.py:231-244`, `cli.py` `_admit`).
  - An admitted file is skipped on its checksum and a rejected one is judged again (`admission.py:148-157`).
- **Bank IDs:** a missing or duplicate FITID rejects the statement (`admission.py:537-542`), and a FITID already staged rejects it (`:558-561`). Synthesised keys are `checksum:ordinal`. I found no primary-key collision that could make the store raise in the middle of a call.
- **Structure attacks from memo text:**
  - An unescaped uppercase `<STMTTRN>` inside a record, or a record outside `BANKTRANLIST`, marks the file misshapen and refuses it (`:353-354`).
  - A repeated once-only element is refused (`:355-360`).
  - Depth is capped at 40 (`:416`), so the recursive `descendants` and `walk` stay bounded.
  - Entity decoding excludes NUL and surrogates (`:320-328`).
- **Hold scan:**
  - It runs before any other reason (`admission.py:207-208`).
  - A file cut off, even inside a character, is decoded up to the first bad byte (`:457-460`).
  - Records outside a statement are scanned too (`:679-680`).
- **Privacy:**
  - Reasons are fixed constants.
  - Standard error names only argument and record positions (`cli.py` `_handover`, `_originals`, `_admit`).
  - Config errors never quote a value (`config.py:223-227`).
  - OS errors show only `strerror`.
  - The `--json` output carries position, checksum, status and reason only.
  - Raw memo and name go only to the private store, which has a `0700` directory and a `0600` file, checks the owner and refuses wider modes (`staging.py:158-195`).
- **Driver inputs:**
  - The original checksum is limited to 1–128 printable ASCII characters (`cli.py` `_CHECKSUM`).
  - It is used only to reject a file (`admission.py:330-335`).
  - Paths are compared as raw bytes.
  - Copies with disagreeing producers or originals are rejected whole.
- **Resource use:** the body is tokenised lazily. All FILE arguments are read whole into memory, the size the driver chose. That is proportionate, and the driver is semi-trusted, so I raise no finding.
- **Gates:** C4-ci, C4-verify (red 204 of 209 failed, then green) and C4-testenv-collect pass. T2 confirms the threat model was updated with the code.

<!-- pdca:leaf-complete -->
