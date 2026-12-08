# Advisory security review: ofx-parser-and-admission-core (#160)

**Attacker-reachable inputs this diff touches:** the OFX file's contents (threat model *Where untrusted input enters* item 1: `NAME`/`MEMO` counterparty text, and amounts, dates, FITIDs and identity fields that a converter can misparse), the FITID (item 3), and the driver-stated producer string and original checksum (item 2). The config and the ledger are trusted. The paperless, model-adapter, review-file and ledger-writer surfaces are not touched.

## Findings

None. Every changed line on an attacker-reachable path rejects whole, fails closed, or stores the input privately as the design says. I found nothing to rate on the threat model's scale.

## What I checked

- **Money (no float, exact cents).** `src/autobook/pipeline/statement_source.py:1140-1162`: `_cents` accepts only `[0-9]` digits with no exponent (`:189`). It builds `Decimal` from the string, scales it in a context that traps `Inexact`/`Rounded`, and returns `fraction`/`range`/`invalid` states instead of rounding. Admission rejects each of those states whole (`admission.py:477-497`). The balance check (`admission.py:683-686`) and `staged_sum` (`staging.py:290-305`) use integer arithmetic and sum in Python, so an int64 sum cannot overflow. I found no float anywhere on the path.
- **Whole-or-nothing admission.** `admission.py:211-224`: any `_Reject` records the reason and stages nothing. `Store.admit` (`staging.py:360-420`) is the only write that stages lines, and it runs inside the single `BEGIN IMMEDIATE` transaction (`staging.py:232-245`, `cli.py` `_admit`). An exception or Ctrl-C rolls the whole call back. A parsed record is dropped (`statement_source.py:1233`, `if record.closed`) only when the parse is `broken`: every `finish(closed=False)` path calls `error()` first (`:806`, `:964`). So no line can silently drop out of a statement that is otherwise admitted.
- **Misplaced or nested structure (records, amounts, FITIDs, balances, statements).** `_PLACE`/`_ONCE` (`statement_source.py:199-292`) refuse a repeated or misplaced reader-read element, a non-uppercase tag and an aggregate written as a leaf, so a nested `BANKTRANLIST` or a wrapped `STMTTRN`/`TRNAMT` cannot hide data from the reader.
- **Memo text forging structure.** Markup is matched on the raw body before entities are decoded (`:171-175`, `_decode` at `:494-502`). So `&lt;CORRECTACTION&gt;` in a memo stays text and cannot open an element, close a record or create a hold. `_decode` never produces U+0000 or a lone surrogate (`:295-296`, `:500`), and the body is decoded strictly or with `replace` (`:1070-1074`). So no memo value can make the SQLite bind raise a non-`sqlite3.Error` crash.
- **Resource exhaustion and crashes from a statement file.** I ran a synthetic bench (scratch script in cwd, `python3 -I`) against the target parser:
  - 200k-deep `<A>` and `<STMTRS>` nesting;
  - 50k sequential and nested statements and accounts;
  - 200k comments, unclosed comments, bare `<`, malformed tags and stray closing tags;
  - markers past the depth limit;
  - 200k entities;
  - 200k records.

  Every run is linear, at 0.0–1.7 s for 0.6–9.2 MB. The depth cap (`_MAX_DEPTH`, `:196`) bounds the stack, the `_MARKUP` regex has no backtracking blow-up, and `_scan` reads staging a bounded number of times per file (`admission.py:277-310`). Date and amount conversions catch their `ValueError`/`InvalidOperation` (`:1128-1131`, `:1155`).
- **FITID dedup and line keys.** On a source with `ids = "bank"`:
  - a missing or duplicate FITID rejects the whole statement (`admission.py:588-593`);
  - any key already staged rejects it, bank ID or `checksum:ordinal` alike, so the key namespaces cannot collide into an IntegrityError that would abort the whole call (`:596-619`).

  An overlapping covered day rejects too (D1).
- **Producer and original checksum.** The original checksum is validated to printable ASCII (`cli.py` `_CHECKSUM`), compared only for equality, and used only to reject (`admission.py:358-363`), as threat model item 2 requires. A non-UTF-8 producer string is a usage error that names its position, never its value.
- **Privacy.** Every rejection reason is a fixed constant (`admission.py:60-91`, `statement_source.py:120-125`). The `--json` report and stderr carry only position, checksum, status and reason. `ConfigError`/`StoreError` messages quote no values (`config.py:223-227`, `staging.py:176-196`). The raw memo, name and identity go only to staging, which the threat model allows (*From paperless, staging keeps only…* / *Staging is private*). The fixtures are synthetic: the bank IDs are `111000`-style, the issuer is `EXAMPLE CARD`, and the grep found no IBAN or BIC pattern in the new test files or the builder.
- **Staging privacy.** `open_store` creates the directory `0700` and the file `0600` with `O_EXCL`, and refuses a store whose mode has group/other bits or that another user owns (`staging.py:165-196`). `_check_private` follows symlinks and is check-then-use. That only matters to code already running as the user, which the threat model puts out of scope.
- **Boundary.** The new modules import neither `beancount`, `ofxstatement` nor `gnucash`. The ledger is reached only through `reader.read` and the `coa` contract. No subprocess is started.
- **Tests on the attacker-reachable cases.** `tests/test_ofx.py` and `tests/test_admission.py` exercise the hostile cases through `propose`:
  - malformed and closing-slash tags;
  - nesting past the depth limit;
  - declared charsets;
  - non-ASCII digits;
  - a mid-file invalid byte;
  - an unescaped marker in memo text;
  - colliding key namespaces.

  The C4-verify log shows 586 of 591 tests red before the fix and green after it. Not just the friendly path is covered.

## Notes (not findings)

- A converter that fails to escape `<` in a counterparty memo lets that counterparty's text (for example the synthetic `<MEMO>x <CORRECTACTION y>`) put a `cash_correction` hold on the source, and v1 has no path to clear it. The human already ruled that a malformed marker counts for the hold scan (brief, round 6 item 2). Escaping is the converter's duty under profile §4.6, and hold clearing is deferred under D3. I am not raising it again.
- The writer lock is not built yet (deferred to #38 under D4). Until it lands, a single SQLite `BEGIN IMMEDIATE` stands in for it, and `propose` writes only to staging. AGENTS.md records this as settled.

<!-- pdca:leaf-complete -->
