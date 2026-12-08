# Build notes — #160 ofx-parser-and-admission-core (iteration 6)

Base: `bc4cc46` (stack base `pdca-integration/main-ra9a0e7eafcd7`, the folded result of
#145). Worktree `autobook.pdca-wt-l0`. This iteration starts from iteration 5's patch
(`iteration-v5/patch.diff`, applied as is) and fixes the six attempt-5 findings of the
carry-forward, each with a red→green regression test through `propose` (and the parser
where the fix is the parser's). As the human ruled, it rebuilds the slice and does not
split it.

Everything from iterations 1–5 still holds unless noted here:
- the parser is a pure `read_statements(bytes)`, standard library only;
- `config.py`;
- `staging.py`, with one `BEGIN IMMEDIATE` per call;
- the D4 seam is `staging.Store.admit` (criterion 6: the test
  `test_a_failure_after_the_first_file_was_written_leaves_the_store_as_it_was`);
- the §5 call order;
- the interim fail-closed rejections the human accepted until #161 and #31.

Line numbers below are in the worktree with the patch applied (= `bc4cc46` + `patch.diff`).
Logs and probes named `build/…` are git-ignored scratch files in the worktree.

**Size.** `patch.diff` is 314.7 KB (314,694 bytes). The production part (`src/`) is
126.2 KB (v5: 120.8 KB), under the human's 150 KB production-code threshold. Tests are
148.3 KB and docs the rest (40.2 KB).

## Runner results (all through the project's own runners, on the final tree)

- `engine/scripts/run-verify.sh` (C4-verify, with `PDCA_BUNDLE` and `PDCA_WORKTREE` set;
  `build/verify6c.log`): **`PDCA-EVIDENCE: C4 PASS — red without the fix (432 of 437
  failed), green with it`**.
  - Green leg: 437 passed. Red leg: 432 failed. There were 0 collection errors and 0 setup
    errors on either leg.
  - The 5 that stay green are `tests/test_skeleton.py`'s: none of its tests fails on the
    red leg, and all 432 tests of `tests/test_admission.py` and `tests/test_ofx.py` do.
  - Afterwards the worktree was byte-identical to base + `patch.diff`, checked by
    re-diffing it and comparing with `cmp`.
- `./engine/nox.sh gate` passes, exit 0 (`build/gate6c.log`):
  - fmt (`ruff format --check`: "64 files already formatted"), lint (ruff) and types
    (mypy strict);
  - test-3.14: 1178 passed, 1 skipped (GnuCash);
  - licences, typos and docs.
- `./engine/nox.sh test-3.12 test-3.13` (`build/matrix6b.log`): 1178 passed, 1 skipped on
  each. Python 3.11 is not installed on this host.
- `engine/scripts/check-testenv-collect.sh`: PASS, 1198 tests collected in the test
  environment.
- `engine/scripts/check-threat-model-touch.sh`: the threat model is updated.
- **The target's commit hooks** (`.pre-commit-config.yaml`) are only the secret guard: one
  hook forbids machine-local files, and gitleaks runs on the diff and on the staged blobs.
  - No touched path matches the machine-local pattern.
  - gitleaks finds nothing in any of the 15 files, run as the staged-blob hook runs it
    (`gitleaks stdin --no-banner --redact --ignore-gitleaks-allow`).
  - The same command flags a planted random `ghp_` token (exit 1), so the check is not
    vacuous.
  - The local gitleaks is 8.21.2; the hook pins v8.30.1.

## The carry-forward, item by item

**Red against v5.** Iteration 5's production `src/` was snapshotted unchanged into
`build/v5/src`. The final test modules were then run through `./engine/nox.sh test-3.14`
with `PYTHONPATH` pointing there, in one run (`build/v5final.log`): **51 failed, 381
passed**.
- Every pre-existing test passes on v5.
- Every new test fails on v5, except the guards named below.
- Each "On v5" below is that run's own failure output.

| # | Finding | Fix | Red→green tests |
|---|---|---|---|
| 1 | A byte that is not UTF-8 ended the body, so the hold scan never saw what followed it | `_body` (`src/autobook/pipeline/statement_source.py:869-892`): a strict decode first, the normal path. On `UnicodeDecodeError`, the body is decoded again with `"replace"` (`:892`): each bad byte, or each cut sequence, becomes U+FFFD and the rest is read. The error is released before the second decode (`:890-891`), because it holds a copy of the body. `read_statements` still calls `parse.error()` for a body that was not all UTF-8 (`:1131-1132`, unchanged), so the file stays refused "does not parse as OFX". Docstrings: module `:44-50`, `_Parse.broken` `:559-561`. | `tests/test_admission.py:1124` (4 placements, `NOT_UTF8` `:1115`: a stray byte in a memo, one between records, a 3-byte character cut short, an encoded surrogate). JAN is admitted first, then a file whose bad byte precedes an intact `CORRECTACTION` record and a conflicting `LEDGERBAL` dated 31 January → exit 7, "does not parse as OFX", nothing staged, **both** holds (`balance_conflict` naming both checksums, and `cash_correction`). On v5: no hold at all.<br>Parser: `tests/test_ofx.py:927`, 5 byte shapes × 2 places → refused, marker and closing balance in the scan.<br>Memory shapes `tests/test_ofx.py:1162-1167`. |
| 2 | Tag-shaped text outside the tag grammar was read as leaf text: a `<CORRECTACTION x>` in a memo hid the correction, and malformed record tags behind an unclosed `NAME` hid a second record | New markup grammar `_MARKUP` (`statement_source.py:131-145`): a `<` followed by a letter, `/`, `!` or `?` is markup. Markup that is not `<NAME>`, `</NAME>`, `<NAME />` or `<!--` is **malformed**: text after the name, no `>` before the next `<`, or a `</`, `<!` or `<?` with no name. `run` (`:609-658`) treats malformed markup as a syntax error and reads past it (`_malformed`, `:660-669`): it ends a leaf's text but opens, ends and drops nothing. Only for the scan, a malformed **start** tag that names a correction marker marks the innermost record (`:668-669`, via `_mark` `:671-675`, now shared with `start` `:689-690`). An element of no profile followed by malformed markup is a leaf, never one that holds what follows (`:648`). Helpers: `_after_name` `:439-444`, `_is_malformed` `:447-449`. A `<` followed by anything else (a digit, a space, `=`) stays text. Docstring: `:10-14`, `:48-55`. | Through `propose`:<br>- `tests/test_admission.py:1167`: the human's exact case `<MEMO>synthetic one <CORRECTACTION x>DELETE</MEMO>`, plus an attribute, no `>`, and lower case → exit 7, "does not parse as OFX", nothing staged, a `cash_correction` hold with its identity. On v5 each was admitted (exit 0).<br>- `CASES` `:500` (6 shapes, `NO_TAGS` `:454`) → exit 7, nothing staged. On v5 each was admitted.<br>- `:506` `a-record-hidden-behind-an-unclosed-name` (`HIDDEN_RECORD` `:464`): the swallow case. On v5 it was admitted.<br>Parser:<br>- `tests/test_ofx.py:956`: 10 shapes refused, and the record and balance are still scanned;<br>- `:966`: the swallow case is refused;<br>- `:986`: markers in malformed markup mark the record;<br>- `:993`, `:1003`: the two reading rules (see *Decisions*);<br>- guard `:1016`: a `<` that begins no markup is kept byte for byte.<br>Memory shapes `:1153-1161`. |
| 3 | A source account whose `open` names no currency admitted statements (`account.currencies and …`) | `_ledger` (`src/autobook/pipeline/admission.py:485-497`): `if not account.currencies or not used <= set(account.currencies)` (`:496`) → "currency not declared by the ledger account". The docstring cites §5 and §10.3 step 3 (`:486-491`). | `CASES` `tests/test_admission.py:705` `account-declares-no-currency`: the new `Assets:Bare` (`:43`) opens with no currency, and its source configures EUR → exit 7, nothing staged. On v5 it was admitted.<br>The suite's own `LEDGER` had the same defect: `Assets:Checking` opened with no currency, which is why every JAN test passed on v5. It now declares `EUR,GBP` (`:42`). GBP keeps "currency not configured for the source" testable: the ledger declares GBP and the source does not configure it. |
| 4 | An empty `BALAMT` still counted as a stated balance's currency ("balances in more than one currency") | `_stated_currencies` (`admission.py:400-407`) leaves out a balance whose `amount_state` is `"missing"`. It feeds the one-currency rule (`_content`, `:456`) and `_used_currencies` (`:479`, the ledger and configuration checks). The intraday check on such a balance's `DTASOF` in `_period` is unchanged, as specified. | `tests/test_admission.py:1699` (`EMPTY_BALANCE_IN_ANOTHER_CURRENCY` `:1677`), on `Assets:Multi` (EUR, USD):<br>- an empty USD `LEDGERBAL` (self-closed, or empty text) with a EUR `AVAILBAL`;<br>- a EUR `LEDGERBAL` with an empty USD `AVAILBAL`;<br>- an empty `AVAILBAL` in GBP, which neither the ledger nor the source has.<br>Each is admitted with 2 lines and `balance_currency` EUR. On v5 each was rejected "balances in more than one currency".<br>The existing `intraday-balance-without-an-amount` case (`:772`) still rejects. |
| 5 | Bank IDs and synthesised `checksum:ordinal` keys share `PRIMARY KEY (source_account, line_key)`. After a switch to `ids = "synthesised"`, a staged FITID equal to `sha256(B):0` made B's insert raise `IntegrityError` → exit 2 for the whole call | One key function `_key` (`admission.py:667-672`), used by both the pre-check and the write (`_staged` `:675-689`). `_overlap` (`:573-596`, now given the checksum, `:358`) looks every key the statement would stage up in staging, a bank ID and a `(checksum, ordinal)` alike (`:592-596`). A hit rejects the file: "bank ID already staged" for a bank source, as before, and the new fixed reason `LINE_KEY_STAGED` = "line key already staged" (`:87`) for a synthesised one. | `tests/test_admission.py:1529`, the human's test verbatim. A Savings January is staged with the FITID `sha256(february):0`; the source is switched to `ids = "synthesised"`; then `propose february card` runs. Result: exit 7, february "rejected" with "line key already staged" (also on stderr), nothing staged for it, the card file admitted (1 proposal, 1 line), and the staged bank ID kept. On v5 the call exited 2 ("the staging store failed; nothing was recorded"), so the card was not admitted. |
| 6 | `--originals-from -` fell back to `stdin.read().encode("utf-8")` | `_originals` (`src/autobook/cli.py:237-250`) reads `sys.stdin.buffer` only (`:244-248`). It raises the usage error "--originals-from -: standard input cannot be read as bytes" (`:249-250`, exit 2, before the store is opened) when: `sys.stdin` is None (closed); it has no `buffer`; reading raises `OSError` or `ValueError` (closed stream); or `read()` returns no `bytes`. | `tests/test_admission.py:2062` (`STDIN_WITHOUT_BYTES` `:2052`):<br>- a text-only `StringIO` that holds a well-formed record;<br>- `sys.stdin` None;<br>- a closed stream.<br>Each gives exit 2 and the message, never the checksum, and no store. On v5 the first two exited 0 (admitted), and the third crashed with `ValueError: I/O operation on closed file`. |

**The guards that pass on v5:**
- `tests/test_ofx.py:1016`: a `<` that begins no markup is text;
- the 8 memory shapes, which v5 also kept within 8×.

**Two tests fail on v5 and also bind a rule of this fix:** `tests/test_ofx.py:993` and
`:1003` (see *Decisions*).

**Docs, same PR:**
- ch.5 statement source "As built":
  - markup that is no tag (`docs/design/architecture/05-building-block-view.md:218-222`);
  - a body that is not all UTF-8 is scanned through (`:226-228`);
  - the scan reads past malformed markup, and a marker's name in it still marks (`:234-239`).
- ch.5 admission "As built":
  - an empty balance counts for no currency rule (`:372-374`);
  - an `open` that names no currency declares none (`:381-383`);
  - "line key already staged" (`:395-398`).
- ch.5 `autobook propose`: standard input is bytes only (`:1449-1450`), and the usage error
  (`:1453-1455`).
- 0005 *Open questions*, milestone-3a bullet "Every balance a statement states…"
  (`docs/design/proposals/draft/0005-beancount-ledger.md:3706-3716`): an empty balance
  counts for none of the rules (`:3711-3713`).
  - No other 0005 change. Finding 3 is what §5 already says: "not one the ledger account's
    `open` directive declares" (`:476-478`).
  - Finding 5's collision is an as-built keying detail that 0005 does not settle. §11 keeps
    "bank ID, or (checksum, ordinal)" (`:2364`).
- Threat model, admission "As built" bullet (`.oss-scanner/threat_model.md:87-130`):
  - the line-key rejection (`:91-93`);
  - the currency declaration (`:97-98`);
  - malformed markup (`:102-105`);
  - empty balances (`:111-113`);
  - bytes that are not UTF-8 (`:113-116`);
  - the marker in malformed markup (`:117`);
  - stdin as bytes, untrusted-input item 2 (`:119-121`).

## Decisions, and the alternatives rejected (with their cost or the case they break)

- **Item 2: a malformed tag is read past, not as the tag it names.**
  - **The alternative** reads `<STMTTRN x>` as `<STMTTRN>` (and errors).
  - **It loses a hold that v5 raised.** Take `<MEMO>… <STMTTRN y> …</MEMO>` in a marked
    record. The alternative opens a nested record, the outer record's `</STMTTRN>` closes
    only that one, and the marked outer record never ends: no hold.
  - **It also turns an element into one that holds what follows:** read as a start tag,
    `<B x>` opens an element of no profile that takes the `BALAMT` after it.
  - Shown with the scratch variant `build/variant-named`: in `run`, 3 lines replace the 2
    that read past, and 1 more is changed. It fails exactly `tests/test_ofx.py:993` and
    `:1003`, and the other 430 pass (`build/variant-named.final.log`).
  - Reading past it keeps the structure exactly as v5 had it (where the markup was text). It
    only adds the syntax error, and the scan rule below.
- **Item 2: a malformed start tag that names a marker still marks its record.**
  - Without it, the human's own case (`<CORRECTACTION x>` in a memo) raises no hold.
  - The scratch variant `build/variant-nomark` drops the 2 lines `:668-669`. It fails exactly
    the 8 marker tests (`tests/test_ofx.py:986`, `tests/test_admission.py:1167`), and the
    other 424 pass.
  - A malformed **closing** tag marks nothing, like a well-formed one.
- **Item 2: an element of no profile followed by malformed markup is a leaf.**
  - Without this rule, `<XFOO><B x>` inside a `LEDGERBAL` would make `XFOO` an element that
    holds the `BALAMT` after it. The closing balance would then not be scanned, so it would
    raise no conflict hold.
  - The scratch variant `build/variant-noleaf` removes the 1 line `:648`. It fails only
    `tests/test_ofx.py:1003` (431 pass), which also fails on v5 and passes with the fix.
- **Item 2: `?` was added to the human's `/`, `!` and letter.** `<?` begins a processing
  instruction in SGML. The profile escapes every `<` in text, so no valid file has `<?`,
  and refusing it is fail-closed. Cost: one character in `_MARKUP`. A `<` followed by
  anything else is text, as the ruling says (guard `tests/test_ofx.py:1016`).
- **Item 2, residual:** a record whose **own** start tag is malformed (`<STMTTRN x>…`) is no
  intact record. Its correction marker therefore marks no record, as with a record in a
  comment: "a record that is itself well formed is intact". Reading it as a record is the
  rejected alternative above.
- **Item 1: `"replace"`, not `"surrogateescape"`.**
  - Lone surrogates would reach scanned identities and a hold's `ofx_identity`.
  - Binding one in `sqlite3` raises `UnicodeEncodeError` (checked: "surrogates not
    allowed"). That is no `sqlite3.Error`, so `propose`'s store handler
    (`src/autobook/cli.py:290`) would not catch it.
  - U+FFFD is a valid character, and a garbled identity simply matches no source.
- **Item 1: memory.** Measured on about 1 MB files with git-ignored probes, not tests:
  `build/memprobe6.py` times the parser, and `build/bodyprobe6.py`/`bodyprobe6b.py` time
  its steps.

  | Shape | v5 | With the fix |
  |---|---|---|
  | All bad bytes | 5.0× | 5.0× |
  | A bad byte at the end | 5.0× | 5.0× |
  | Non-ASCII text, then a bad byte at the end | 2.6× | 3.0× |
  | Every malformed-markup shape | 1.0× | 1.0× |

  - The 5.0× is CPython's failed strict decode on its own: over that body,
    `str(memoryview, "utf-8")` peaks at 5.0× before it raises. v5's `_body` made the same
    call.
  - The replacing decode after it peaks at 3.0×. It runs only once the error, which holds a
    copy of the body, is released (`:890-891`).
  - The suite's 8× bound now also covers these shapes (`tests/test_ofx.py:1153-1167`).
- **Item 5: a pre-check, not separate namespaces.**
  - Separate namespaces (a kind prefix on every key, or a `key_kind` column in the primary
    key) are about as small: the prefix is 2 lines in `_key`.
  - But the prefix would change what `line_key` holds, against §11 ("bank ID, or
    (checksum, ordinal)", 0005 `:2364`). #31's known-bank-ID checks look a bank ID up by
    its value.
  - A column would change §11's primary key, `statement_lines`, the `INSERT`s and
    `staged_keys`: about 15 lines.
  - Either way the human's test changes meaning: with no collision, february would be
    **admitted**, not "rejected exit 7 with a reason" as the carry-forward specifies.
  - The pre-check keeps §11's form and gives exactly that outcome. Its cost is one
    `SELECT` per line for synthesised sources too (`src/autobook/staging.py:274-284`).
- **Item 5: a new reason rather than "bank ID already staged".** The staged key is a bank
  ID, but the statement's own lines have none (its source is synthesised). That reason
  would send the user looking at FITIDs this statement does not use.
- **Item 6: not reading descriptor 0 directly** (`open(0, "rb", closefd=False)`). That
  would ignore a `sys.stdin` set by whoever calls `main()`, as the tests do. pytest also
  points descriptor 0 at `/dev/null`. `sys.stdin.buffer` is the bytes of whatever standard
  input is.
- **Item 3: the test ledger changed, not only the code.** `Assets:Checking` declared no
  currency, so every JAN test admitted through the very hole this item closes. With the fix
  and the old `LEDGER`, all of them would reject. The ledger now declares what its sources
  configure, as a real ledger must for apply (§10.3 step 3).

## Forced refutation — answered with evidence

- **(a) Genuine red? Yes.**
  - *Against the base* (C4-verify, production hunks reverted; `build/verify6c.log`): 432
    of 437 fail, with 0 collection and 0 setup errors. The 5 that pass are
    `test_skeleton.py`'s.
  - *Against v5*, the meaningful red for this iteration (`build/v5final.log`): 51 failed,
    381 passed in one run. Every new test fails for the reported reason, the guards
    excepted:
    - no hold, where a bad byte cut the body;
    - admitted (exit 0), where markup was read as text or the `open` declared nothing;
    - "balances in more than one currency";
    - exit 2 and the card not admitted (the `IntegrityError` path);
    - exit 0, or a `ValueError` crash, for standard input without bytes.
  - *Variants* (`build/variant-*.final.log`): `variant-named`, `variant-nomark` and
    `variant-noleaf` each go red on exactly the tests that bind their rule (above).
- **(b) Production path? Yes.**
  - Admission tests call `autobook.cli.main(["propose", …])` in process, with:
    - real files in `tmp_path`;
    - a real Beancount ledger loaded by the real reader;
    - a real `config.toml`;
    - the store read back with `sqlite3`, independently of `autobook.staging`.
  - The key-collision test edits the real configuration between calls. The stdin test
    replaces only `sys.stdin`, which is what `_originals` reads.
  - Parser tests call `read_statements`. There is no mock or stand-in.
- **(c) Fixture includes the fault? Yes.**
  - The files carry the real bad bytes (`\xff`, cut sequences, an encoded surrogate,
    an overlong form) before a real correction record and a real conflicting balance,
    with JAN admitted first as the anchor.
  - The memos carry the malformed markup itself, `<CORRECTACTION x>` included.
  - The ledger opens `Assets:Bare` with no currency.
  - The balances carry an empty `BALAMT` in another currency.
  - The staged FITID really equals `sha256(february):0`.
  - Standard input really offers no bytes.

## Residual gaps (for the human, none blocking)

- **A malformed record start tag** (`<STMTTRN x>`): the record is not intact, so a marker
  inside it marks no record (*Decisions*). A marker of the record **around** it still marks
  that record. Only a file broken this way can carry it, and the file is refused either way.
- **An unescaped `<` before a letter in a memo** (`Payment <Ref 12>`) now refuses the file.
  A converter of the profile escapes it (`&lt;`). A converter that does not would have its
  statements refused, never misread.
- **The residuals from iterations 4 and 5 still stand:**
  - Unicode white space around a value is trimmed;
  - a `<![CDATA[` section is read as markup after its `<!`, now itself a syntax error;
  - nesting beyond 40 levels is not read;
  - a marked `STMTTRN` inside `INVSTMTRS` gives a hold with no identity;
  - an empty marker element counts as a marker;
  - `<!-->` runs to the next `-->`;
  - in-place records of a file broken only at its end can exceed 8×.

## Self-review against the AGENTS.md rubric

- *Money*: untouched arithmetic; no float. An empty balance's currency is no longer counted
  because it has no amount, not because one was assumed. Every balance with an amount
  keeps every currency rule.
- *Admission*:
  - every new refusal rejects the whole file with a fixed reason, and stages nothing;
  - the decoding fix replaces bytes **for the scan only**: the file is still refused,
    never repaired;
  - a rejected file is judged again from the start (unchanged tests).
- *Failure granularity*:
  - finding 5 turns a call-wide exit 2 into one file's exit-7 rejection, and the other
    files proceed;
  - finding 6 is a call-level usage error before the store opens, which is right for
    call-level input.
- *Privacy*:
  - the new reason and the usage message are fixed text;
  - the stdin test checks that its checksum (`SECRETSUM1`) never reaches stderr;
  - all fixtures are invented (`Assets:Bare`, `ACCT-0011`, `999000`).
- *Boundary*: no new import. The parser is still standard library only; `cli.py` still
  reaches the ledger only through `reader`; nothing starts a program.
- *Ledger writes, Idempotency, Double-booking, Documents, Out-of-scope, Abstention*:
  untouched. `propose` still never writes the ledger.
- *Licence*: no new dependency.

## Housekeeping

- Scratch files are all in the worktree's git-ignored `build/`, and none is in the patch:
  - snapshots: `v5/src`, and `variant-named/src`, `variant-nomark/src`,
    `variant-noleaf/src`;
  - probes: `memprobe6.py`, `decodeprobe6.py`, `bodyprobe6.py`, `bodyprobe6b.py`;
  - logs: `gate6.log`, `gate6b.log`, `gate6c.log`, `matrix6.log`, `matrix6b.log`,
    `verify6.log`, `verify6c.log`, `collect6.log`, `v5final.log` and
    `variant-*.final.log`;
  - `patch.after-verify.diff`, the re-diff compared with `patch.diff`.
- One command carried a defensive `rm -rf build/variant-named` before the directory existed.
  It was a no-op inside the git-ignored `build/` and deleted nothing. No other cleanup was
  attempted.

## For publish

- **Milestone-3a questions.** The PR body must list them: the bullets under *Open
  questions*, "Milestone 3a: what v1 answers conservatively (D3 of #160)", in
  `docs/design/proposals/draft/0005-beancount-ledger.md:3670-3719`. The human files them as
  issues. This iteration changed one of them: a balance whose amount is empty counts for no
  currency rule.
- **New rejection reason.** "line key already staged" is new in this iteration. It
  belongs with the D1 rejections in the PR description.
- Nothing was pushed and no PR was opened.
