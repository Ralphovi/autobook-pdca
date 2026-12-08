# Build notes — #160 ofx-parser-and-admission-core (iteration 8)

Base: `bc4cc46` (stack base `pdca-integration/main-ra9a0e7eafcd7`, the folded result of
#145). Worktree `autobook.pdca-wt-l0`. This iteration starts from iteration 7's patch
(`iteration-v7/patch.diff`, applied as is) and fixes the four attempt-7 findings of the
carry-forward. Each has a red→green regression test through `propose`, and through the
parser where the fix is the parser's.

Everything from iterations 1–7 still holds unless noted here:
- the parser is a pure `read_statements(bytes)`, standard library only;
- `config.py`;
- `staging.py`, with one `BEGIN IMMEDIATE` per call;
- the D4 seam is `staging.Store.admit`;
- the §5 call order;
- the closing-slash rule and the `--producer` usage error from iteration 7;
- the interim fail-closed rejections, which the human accepted until #161 and #31.

Line numbers below are in the worktree with the patch applied (= `bc4cc46` + `patch.diff`).
Logs, snapshots and variants named `build/…` are git-ignored scratch files in the worktree.

**Size.** `patch.diff` is 360.4 KB (360,426 bytes):
- production (`src/`): 134.3 KB (v7: 129.1 KB), under the human's 150 KB threshold;
- tests: 174.8 KB;
- docs and the rest: 51.3 KB.

The change from v7 is 9 files, +568 −139 lines. Its `src/` part is 25.8 KB of diff text
(statement source +117 −63, admission +44 −21, staging +9 −6). I measured this with a
throwaway index (`build/v7delta8.index`) holding `bc4cc46` + `iteration-v7/patch.diff`.

## Runner results (all through the project's own runners, on the final tree)

- **C4-verify.** `engine/scripts/run-verify.sh`, with `PDCA_BUNDLE` and `PDCA_WORKTREE`
  set (`build/verify8.log`): **`PDCA-EVIDENCE: C4 PASS — red without the fix (547 of 552
  failed), green with it`**.
  - Green leg: 552 passed. Red leg: 547 failed, with 0 setup errors and 0
    import/collection errors.
  - The 5 that stay green on the red leg are `tests/test_skeleton.py`'s structural checks,
    the same 5 as in iterations 6 and 7.
  - Afterwards the worktree was byte-identical to base + `patch.diff`. I re-diffed it
    (`build/patch-after-verify8.diff`) and compared with `cmp`. The patch also applies
    cleanly to `bc4cc46` in a throwaway index (`build/check8.index`).
- **The gate.** `./engine/nox.sh gate` passes, exit 0 (`build/gate-v8b.log`):
  - fmt: "64 files already formatted";
  - lint: "All checks passed!";
  - types: mypy strict, "no issues found in 63 source files";
  - test-3.14: 1293 passed, 1 skipped (no `gnucash`, as before), 15 deselected;
  - licences, typos and docs.
  - The first run (`build/gate-v8.log`) failed twice in the new tests, and both are
    fixed:
    - mypy `no-any-return` in the trace helper: annotated, `tests/test_admission.py:1352`;
    - typos read the synthetic name "CAF\xc9…" as a typo of "CALF": renamed
      `SYNTHETIC \xc9 SHOP`.
- **Other Python versions.** `./engine/nox.sh test-3.12` and `test-3.13`
  (`build/test-3.1{2,3}.8.log`): 1293 passed, 1 skipped on each.
- **Bundle checks.** `engine/scripts/check-testenv-collect.sh`: PASS, 1313 tests
  collected. `engine/scripts/check-threat-model-touch.sh`: security-relevant paths are
  touched, and the threat model is updated.
- **The target's commit hooks** (`.pre-commit-config.yaml`): the machine-local-file guard
  and gitleaks.
  - No touched path matches the machine-local pattern.
  - gitleaks finds nothing, run the way the staged-blob hook runs it
    (`gitleaks stdin --no-banner --redact --ignore-gitleaks-allow`). That covers each of
    the 15 files, `patch.diff`, and the bundle's three test copies.
  - A random `ghp_` token piped in on stdin makes the same command exit 1, so the check is
    not vacuous. The token was never written to a file. (Local gitleaks 8.21.2; the hook
    pins v8.30.1.)
  - `ruff format` (the project's, `.nox/fmt/bin/ruff`) was run over the six touched
    Python files. It reformatted one test line.

## The carry-forward, item by item

**Red against v7.** Iteration 7's production `src/` was snapshotted unchanged into
`build/v7/src`. Only `statement_source.py`, `admission.py` and `staging.py` differ from
the final tree. The final test modules were run through `./engine/nox.sh test-3.14` with
`PYTHONPATH` pointing at the snapshot: **40 failed, 507 passed**.
- Every new test and new case fails on v7, except the guards named below.
- Every pre-existing test passes on v7, except two pre-existing cases of
  `tests/test_ofx.py:127` whose ending is a line break (`[a-line-break]`,
  `[a-line-break-and-spaces]`). The builder no longer writes the layout newline that
  v7's rule removed, so v7 now drops the value's own line break. That is the finding
  itself, and the carry-forward asked for the builder change.
- The `On v7` entries below quote that run's failure output.

| # | Finding | Fix | Red→green tests |
|---|---|---|---|
| 1 | Past the nesting limit, the parser stopped opening elements. So a correction record or a closing balance wrapped more than 40 levels deep was not seen by the hold scan: no `cash_correction` / `balance_conflict` hold. | `open` (`src/autobook/pipeline/statement_source.py:784-831`): at the limit (`:796`) it still calls `error()`, so the file is broken (exit 7, nothing staged). Then, instead of returning False, it calls the new `_let_go` (`:833-843`). That drops the **outermost** open element the scan does not read, so the new one can open, and the stack never grows past `_MAX_DEPTH` (`:178`, comment `:175-177`). Which elements the scan reads is the new `_Open.scans` (`:555-560`): a cash statement (`owns`), a record (`STMTTRN`), or what it collects (account aggregate, closing balance, its `CURRENCY`, the sign-on's `FI`). Those are never dropped. An element that is let go of is as if never opened: its own closing tag ends nothing (a stray tag, the file is already broken). Only when every open level is one the scan reads (e.g. 40 nested records) does it fall back to v7's not opening (`:798-799`). The depth limit still bounds parsing: at most 40 levels open, and each closing tag is matched in at most 40 steps. Module docstring `:55`, `:58`, `:66-71`. | **Parser.** `tests/test_ofx.py:601` (`PAST_THE_DEPTH_LIMIT` `:587-597`, `_deep` `:574`, `DEEP = 45` `:562`, `HELD` `:565`). 9 placements: the marked record, the closing balance and the statement, each wrapped in 45 elements of no profile, in profile aggregates the scan does not read (`BANKTRANLIST`, `BANKACCTTO`, `STMTTRNRS`), or in elements it does read; also the message set in 45 wrappers. Each is refused `NOT_OFX`, and the scan holds `ACCT-0001` with its marker and its closing balance (10000, 31 January). On v7: 7 failed (all but the records-in-records and balances-in-balances guards).<br>**Admission.** `tests/test_admission.py:1312` (`WRAPPED_PAST_THE_DEPTH_LIMIT` `:1284-1293`, `_deep` `:1296`). JAN is admitted first. The file holds a `CORRECTACTION` record and a closing balance of 100.00 dated 31 January, which conflicts with JAN's 985.00. It is wrapped 45 deep in 8 ways. Result: exit 7, "file 1: rejected: does not parse as OFX" (stderr and `statements.reason`), nothing staged, and **both** holds: `balance_conflict` naming both checksums, and `cash_correction` with its identity. On v7, 6 of the 8 failed for the finding: `[] == [('balance_co…` where the statement was wrapped (both holds lost), and one of the two holds missing where the record or the balance was. |
| 2 | An unclosed `NAME`/`MEMO` lost a real trailing line break and indent when the next tag followed at once (`<NAME>SHOP\r\n\t<MEMO>`). v7's `_LAYOUT` rule took them for the file's layout. | Nothing is trimmed any more. An unclosed leaf's text is all of it up to the next markup: `_value` (`statement_source.py:775-782`) returns `_decode(body[start:end])`. `_LAYOUT` and the `unclosed` flag are gone; `run` calls `self.leaf(name, cursor, end)` (`:683-687`). So the same bytes read the same closed or unclosed. Values (dates, amounts, IDs, `CURDEF`) still go through `_Node.text`, which strips, as before; only `NAME` and `MEMO` are read verbatim. The test builder now writes an unclosed leaf as the closed one minus its end tag, with the next tag right after its text (`tests/fixtures/synthetic/ofx_builder.py:68-75`, module docstring `:9-11`), as the finding asked for `tests/test_ofx.py:95-120`. Docs below. | **Parser.**<br>- `tests/test_ofx.py:95`: the builder-made unclosed form is asserted to hold `\xc2\xa0<MEMO>  first line`, i.e. no layout newline to lean on.<br>- `:127`, with `OWN_WHITE_SPACE` `:109-122` gaining LF, CR, CR LF + tab, CR LF + two spaces and two CR LFs. Each case is asserted to be in the file as `<NAME>…<MEMO>…</STMTTRN>`, and closed and unclosed read identically and exactly.<br>- `:137`: a hand-written, indented OFX 1.x record with CR LF line ends keeps `"SYNTHETIC SHOP \r\n\t\t"` and `"synthetic memo\u00a0\r\n"`, the same as its closed variant.<br>On v7: the 7 line-break cases of `:127` and `:137` failed. `:95` stays green on v7, because its values carry no line break.<br>**Admission.** `tests/test_admission.py:1667`: name `"SYNTHETIC SHOP\r\n\t"` and memo `"  synthetic memo\r\nsecond line \u00a0\r\n  "`, closed in one file and unclosed in another. The unclosed file is asserted to hold `<NAME>{name}<MEMO>{memo}</STMTTRN>`. `proposals.name` and `raw_memo` of both are exactly these, read back with `sqlite3`. On v7: `{'name': 'SY…d line \xa0'}`, i.e. the CR LF and indent were lost. |
| 3 | The header's `ENCODING`/`CHARSET` were ignored: a file declaring `CHARSET:1252` was decoded as UTF-8 and admitted. | `_header` (`statement_source.py:960-998`) reads the declaring rows (`_DECLARING`, `_ENCODINGS`, `_CHARSETS`, `:287-292`). The key may be in any case; the value must match exactly once stripped. It accepts only `ENCODING` `UTF-8` or `USASCII` and `CHARSET` `NONE`, either row left out (UTF-8). Anything else, or either row given twice, gives the new fixed reason `CHARSET = "unsupported character set"` (`:105`, returned `:997`). It returns the codec too. `_body` (`:932-957`) decodes the body in it: `USASCII` as strict ASCII, so a byte above 127 becomes U+FFFD and refuses the file `NOT_OFX` while the scan reads on. A refused header's body is read as UTF-8 for the scan, so the hold scan still runs. Precedence is unchanged: a stray or non-ASCII row (`NOT_OFX`) first, then the required rows (`HEADER`/`OFX2`), then the character set. Module docstring `:13-15`, `:46-51`; `read_statements` docstring `:1200-1202`. | **Parser.**<br>- `tests/test_ofx.py:462` (`OTHER_CHARACTER_SETS` `:440-458`): `USASCII`+`1252`, `USASCII`+`ISO-8859-1`, `UTF-8`+`1252`, no `ENCODING`+`1252`, `UNICODE`, `utf-8` in lower case, an empty `ENCODING`, `charset:1252` with a lower-case key, `CHARSET` twice, `ENCODING` twice. All are refused `CHARSET`. On v7: 10 × "DID NOT RAISE Refused".<br>- `:477`: UTF-8 declared, left out, or both left out reads `SYNTHETIC \xc9 SHOP` (guards).<br>- `:485`: `USASCII` with `NONE` or no `CHARSET` reads ASCII. A byte above 127 there is `NOT_OFX`, with the marker and closing balance still scanned. On v7: 2 failed.<br>- `:524`: the scan behind a charset-refused header. On v7: failed.<br>**Admission.**<br>- `CASES` `tests/test_admission.py:519-536`: `another-character-set` (`USASCII`/`1252`, a valid UTF-8 non-ASCII name) → "unsupported character set"; `a-byte-above-127-in-an-ascii-file` → "does not parse as OFX". Each goes through `:1000`: exit 7, stderr names the position and reason, the row is `rejected`, nothing staged. On v7: 2 × `assert 0 == 7`, i.e. admitted, exactly the finding.<br>- `OTHER_HEADERS` `:1446` feeds `:1451` (`cash_correction` hold) and `:1468` (`balance_conflict` hold) behind a `1252` header. On v7: the reason was the hold's ("cash correction or reversal record" / "conflicting closing balance"), not the charset's. |
| 4 | `_scan` read staging once per scanned statement (`sources_of_identity` and `admitted(source)` each time) and wrote a hold per statement, all while the call holds the store. | `_scan` (`src/autobook/pipeline/admission.py:277-310`) collects holds in an ordered dict keyed `(kind, identity, other)`. It reads staging at most: `store.admitted_identities()` **once** (`:299`, the first time a statement has closing balances); `store.admitted(source)` **once per distinct source** (`:303`), indexed by `(closing day, currency)` with the new `_by_closing` (`:324-333`); and each distinct hold is written **once** (`:308-309`). `_sources_of` (`:313-321`) takes the identities map instead of the store. `staging.Store.sources_of_identity` became `admitted_identities` (`src/autobook/staging.py:257-267`): one `SELECT DISTINCT ofx_identity, source_account … WHERE status = 'admitted'`. The comparison is the same as v7's: `EodBalance.day` and `.currency` are never None, so leaving rows with a None closing date or currency out of the index changes nothing. | `tests/test_admission.py:1363`, with `_traced` `:1346-1360`, which counts every SQL statement through `sqlite3`'s trace callback on the store's own connection. JAN and FEB are admitted. Files of 4 and of 400 statements, each statement with a `CORRECTACTION` record and a conflicting closing balance on 31 January, give: exit 7, "holds more than one statement", nothing staged, and exactly one `balance_conflict` (both checksums) and one `cash_correction` hold per file. The call runs **as many SQL statements for 400 statements as for 4** (assert `len(many) == len(few) < 400`). Measured: 10 and 10. The 10 are `PRAGMA`, the schema check, `BEGIN IMMEDIATE`, the lookup of the file's checksum (`staging.py:109`), `admitted_identities`, `admitted(source)`, 2 hold inserts, the rejection record, and `COMMIT`. On v7: `assert 1606 == 22`. |

**The guards that pass on v7** (and with the fix):
- Depth limit, records wrapped in records and balances wrapped in balances (parser
  `[the-marked-record-in-records]`, `[the-closing-balance-in-closing-balances]`;
  admission `[the-correction-record-in-records]`,
  `[the-closing-balance-in-closing-balances]`). Every level is one the scan reads, so
  the fallback, v7's not opening, still finds them. They pin that fallback.
- The memory shapes (`tests/test_ofx.py:1404-1414`): `nesting-without-end`,
  `records-`, `statements-` and `balances-nested-without-end`, and
  `marked-records-past-the-depth-limit`, 1 MB each. All stay under the suite's 8× bound
  with eviction.
- `tests/test_ofx.py:95` (see finding 2), and `:477` (UTF-8 declared or left out is
  still read).

**Docs, same PR:**
- ch.5 statement source "As built" (`docs/design/architecture/05-building-block-view.md`):
  - the new reason (`:191-192`);
  - `NAME`/`MEMO` nothing trimmed, the same bytes read the same closed or unclosed
    (`:193-197`);
  - "all in its encoding or not" (`:232`);
  - past the nesting limit too, and the `ENCODING`/`CHARSET` rule (`:235-248`);
  - no more than 40 levels kept open, and eviction (`:255-259`).
- ch.5 admission "As built": the scan's bounded staging reads (`:381-384`), and "another
  character set" in the file-level list (`:390-392`).
- 0005 §4.6 rule 1 (`docs/design/proposals/draft/0005-beancount-ledger.md:331-345`): the
  character-set rule (UTF-8, or USASCII with NONE; anything else rejected as unsupported;
  a byte above 127 in an ASCII file does not parse), and that an unclosed `NAME`/`MEMO` is
  everything up to the next tag, a line break and an indent included. The carry-forward
  named this place for the rule.
- Threat model admission entry (`.oss-scanner/threat_model.md:115-120`, `:128-134`,
  `:141-145`): the charset refusal, nesting as a syntax error with eviction, and the
  bounded scan reads.

## Decisions, and the alternatives rejected (with their cost or the case they break)

- **Finding 1: let go of the outermost level the scan does not read, not just the
  outermost level.**
  - The simpler sliding window always drops `stack[1]`. That is 2 lines instead of 6
    (`build/variant-evictany8/src`).
  - Against the final tests (`build/variant-evictany8.log`) it fails 12 and passes 535.
    It loses every record and closing balance wrapped **inside** the statement, because
    the statement itself is evicted before them:
    - parser: 6 (`[the-marked-record-in-*]` ×3, `[the-closing-balance-in-*]` ×3);
    - admission: the 6 matching hold cases.
  - Keeping the scan-read levels costs one property (`scans`, 6 lines with its
    decorator and docstring, `statement_source.py:555-560`) and a ≤40-step scan per
    open past the limit.
- **Finding 1: why not an unbounded stack** (keep opening past 40 and only mark the error).
  - The carry-forward requires "the depth limit still bounds parsing".
  - An unbounded stack grows with the file: `test_a_hostile_nesting_is_refused_not_crashed_on`
    (`tests/test_ofx.py:556`) opens 50,000 levels. Each closing tag's search would be
    O(depth), so a file of n opens followed by n mismatched closes is O(n²).
  - Eviction keeps both the stack and that search at ≤40.
  - Measured with `--durations` (under `tracemalloc`) on the worst 1 MB junk shape
    (`nesting-without-end`): 1.38 s against v7's 0.95 s. The 50,000-level test takes
    0.09 s against 0.05 s. Memory stays under the 8× bound.
- **Finding 2: strip nothing.**
  - The finding's own cases are `<NAME>SHOP\r\n\t<MEMO>` and `<MEMO>…\r\n  <next tag>`:
    a real line break plus indent followed at once by the next tag. Those are exactly the
    bytes v7's `_LAYOUT` (`(?:\r\n?|\n)[ \t]*\Z`) treated as layout. No rule that strips
    anything before the next tag can keep them and still read the same bytes the same
    closed and unclosed.
  - The narrowest such rule, one final line break without indent (`(?:\r\n?|\n)\Z`,
    `build/variant-onebreak8/src`, a one-line change of v7), still fails 5 of the final
    tests (`build/variant-onebreak8.log`): `[a-line-break]`, `[a-line-feed]`,
    `[a-carriage-return]`, `[two-line-breaks]`, and `:137`.
  - So the parser keeps everything, as 0005 §4.6 rule 1 says ("verbatim: normalisation is
    Autobook's").
  - The cost moves to a file that **is** laid out with a line break between unclosed
    leaves (`<NAME>SHOP\n<MEMO>…`). Its `NAME` now ends in that line break (*Residual
    gaps*). ofxstatement writes closed tags, so the profile's own converter is unaffected.
- **Finding 3: refuse, never transcode; keys in any case, values exact.**
  - Decoding `CHARSET:1252` as cp1252 would widen the profile (0005 §4.6 names UTF-8). The
    carry-forward asks for a refusal with a fixed reason, so it is out of scope here.
  - Keys are matched case-insensitively so that `charset:1252` cannot slip past as an
    unknown row. The `lower-key` case binds this: matched case-sensitively, it is read as
    UTF-8 and the test fails.
  - Values stay exact. `ENCODING:utf-8` is refused as "another spelling", the
    conservative reading of "refuse any other declared ENCODING". Widening it later is one
    `.upper()` on the value in `_header` (`statement_source.py:992`), plus moving one test
    parameter from `:446` to `:477` (*For publish*).
  - A repeated row is refused rather than taking the last one: the parser never picks one
    of two values, the same rule as for repeated elements.
  - `ENCODING:UTF-8` with a `CHARSET` other than `NONE` (`utf8-1252`, `:443`) is refused
    too. The finding says "refuse any other declared ENCODING/CHARSET", and a file
    that declares UTF-8 and a code page at once leaves the parser to guess which is
    true. Accepting it would be a one-condition change in `_header` (`:996`).
- **Finding 4: one read per call of `_judge`, not a cache across files.**
  - The carry-forward allows "once per `_judge` (or per call)".
  - Per `_judge` needs no invalidation. Files of one call are judged in order against
    staging as the files before left it, so a cache across files would have to be
    updated on every admission. Sketch of what that adds:
    - a cache object built in `admit_statements` before its judging loop
      (`admission.py:162-163`, ~3 lines);
    - a parameter on `_judge` and `_scan` and their two call sites (`:163`, `:213`; 4
      lines);
    - after each `Store.admit`, the new `(identity, source)` pair and the new row put
      into the cache (~6 lines; `Store.admit` returns no `StatementRow` today, so one
      more read or a hand-built row);
    - a test that a file judged after an admission in the same call sees it (~20 test
      lines).
    The staleness hazard of that update is the risk it adds, and the per-file cost is
    already bounded without it.
  - The per-file cost is already independent of the number of statements (10 SQL
    statements for 4 or 400).
- **Finding 4: why not memoise `sources_of_identity` per identity.**
  - For K distinct identities it is still K reads, one per identity, and
    `admitted(source)` would still need its own memo. `admitted_identities` is one
    read of the distinct `(identity, source)` pairs.
  - `admitted(source)` per source, rather than one read of all admitted statements, keeps
    the read to the sources the file actually touches.

## Forced refutation — answered with evidence

- **(a) Genuine red? Yes.**
  - *Against base* (C4-verify, production hunks reverted; `build/verify8.log`): 547 of 552
    fail, with 0 collection and 0 setup errors. The 5 that pass are `test_skeleton.py`'s
    structural checks.
  - *Against v7*, the meaningful red for this iteration: 40 failed, 507 passed, every new
    test failing except the guards listed above, each for the finding's own reason:
    - depth: holds or scanned facts missing;
    - NAME/MEMO: the CR LF and indent lost;
    - charset: "DID NOT RAISE" and `assert 0 == 7`, i.e. admitted;
    - bounded reads: `1606 == 22`.
  - *Rejected variants*: evict-any goes red on 12 depth tests, one-break on 5 NAME/MEMO
    tests.
- **(b) Production path? Yes.**
  - Admission tests call `autobook.cli.main(["propose", …])` in process, with real files
    in `tmp_path`, a real Beancount ledger read by the real reader, a real `config.toml`,
    and the store read back with `sqlite3`, independently of `autobook.staging`.
  - The query-count test wraps `sqlite3.connect` only to attach a trace callback to the
    store's real connection. Every statement still runs against the real file. The wrapper
    is removed before the store is read back.
  - Parser tests call `read_statements`. Nothing is mocked or stood in for.
- **(c) Fixture includes the fault? Yes.**
  - The depth files carry 45 real wrapper levels (more than the 40 the parser keeps), around
    the actual correction record, closing balance and statement. JAN is admitted as the
    conflict's anchor.
  - The NAME/MEMO files carry the real CR LF + tab and CR LF + two spaces immediately
    before the next tag, asserted in the bytes.
  - The charset files declare `CHARSET:1252` (and the other spellings) over a body holding
    real non-ASCII UTF-8 bytes (`\xc3\x89`).
  - The query-count files hold 400 real statements, each with a marker and a conflicting
    balance.

## Residual gaps (for the human, none blocking)

- **An unclosed leaf laid out on its own line now keeps that line break.** In
  `<NAME>SHOP\n<MEMO>…` the name is `"SHOP\n"`, a value written the same way closed. The
  finding's cases make this unavoidable (*Decisions*). Normalisation (Autobook's, 0005
  §4.6 rule 1) is where such white space is folded. Staging stores the text as read.
- **The all-scan-levels fallback.** Where every open level is one the scan reads (more
  than 40 nested records or balances), the extra level is not opened, as in v7. What it
  holds is read as the innermost open element's. The guards above show that holds are
  still raised in those shapes. Shapes beyond the tested ones (scan-read and other
  levels interleaved past 40) are not tested. By construction, though, a level the scan
  reads is never let go of while one it does not read is open.
- **Hold writes scale with distinct holds.** A file of N statements of N **distinct**
  identities, each with a marker, writes N `cash_correction` holds. Each is a distinct
  hold the design requires. Reads stay bounded by the distinct sources.
- **Iteration 7's residuals still stand**, except two that this iteration resolves:
  "nesting beyond 40 levels is not read" (the scan now reads past it), and "a value
  ending in a bare CR, written unclosed with LF line ends, loses that CR" (now kept,
  since nothing is trimmed). The rest:
  - `</STMTTRN x>` is read past;
  - Unicode white space around a value read through `text()` is trimmed;
  - a malformed record start tag makes no intact record;
  - an unescaped `<` before a letter refuses the file;
  - `<![CDATA[` is read as markup;
  - a marked `STMTTRN` inside `INVSTMTRS` gives a hold with no identity;
  - an empty marker element counts;
  - `<!-->` runs to the next `-->`;
  - in-place records of a file broken only at its end can exceed 8×.

## Self-review against the AGENTS.md rubric

- *Money*: no arithmetic touched; balances are compared as integer cents, as before.
- *Ledger writes*: none. `propose` never writes the ledger.
- *Admission*:
  - the charset and depth refusals reject the whole file with a fixed reason and stage
    nothing;
  - the hold scan loses nothing past the depth limit or behind a refused header.
- *Idempotency*: line keys are unchanged (bank ID or `(checksum, ordinal)`, never the
  name or memo). Keeping `NAME`/`MEMO` exact changes no key and no checksum, and a hold
  raised twice is still one (`hold_id`).
- *Double-booking, Documents, Out-of-scope rows, Abstention erosion*: untouched.
- *Boundary*:
  - no new import, and the parser is standard library only (`codecs` names `utf-8` and
    `ascii` are built in);
  - admission reaches staging only through `Store`.
- *Failure granularity*: each new refusal is one file's rejection (exit 7). The other
  files of the call proceed.
- *Privacy*:
  - "unsupported character set" is fixed text, and never names the declared value;
  - the trace helper's SQL is held in memory only and asserted by count;
  - all fixtures are invented (`SYNTHETIC \xc9 SHOP`, `ACCT-0001`, `A-7`/`A-9`, XWRAP);
  - the patch has no IBAN-shaped string and no institution name (grep checked).
- *Licence*: no new dependency.
- *Deferrals*: the interim rejections stand as accepted until #161/#31. Nothing new is
  deferred.

## Housekeeping

- Scratch files are all in the worktree's git-ignored `build/`, and none is in the patch:
  - snapshots and variants: `v7/src`, `variant-evictany8/src`, `variant-onebreak8/src`;
  - logs: `gate-v8.log`, `gate-v8b.log`, `test-3.1{2,3}.8.log`, `collect8.log`,
    `tmtouch8.log`, `verify8.log`, `variant-evictany8.log`, `variant-onebreak8.log`;
  - diffs: `patch-v8.diff` (= bundle `patch.diff`), `patch-after-verify8.diff` and
    `patch-final8.diff` (both `cmp`-identical to it);
  - throwaway indexes `check8.index` and `v7delta8.index`, used through `GIT_INDEX_FILE`
    only;
  - `gl8.err`, an empty gitleaks stderr capture;
  - probes from earlier in this iteration, `probes/probe8.py` and
    `probes/edit_unclosed_test.py`.
- The worktree's own index was used only for `git add -N` of the four new files while
  diffing, then reset. Its content is unchanged.
- A one-off `print` used to read the 10/10 query counts was removed before the gate ran.
- Nothing was deleted, and no `git stash` was used.

## For publish

- **New refusal reason:** "unsupported character set" (exit 7, one file). It is recorded
  in 0005 §4.6 rule 1 and ch.5.
- **Behaviour changes:**
  - An unclosed `NAME`/`MEMO` keeps everything up to the next tag, a line break and
    indent before it included.
  - A body declared `USASCII` is read as ASCII (a byte above 127 refuses the file).
  - Nesting past 40 levels still refuses the file, but no longer hides records or closing
    balances from the hold scan.
- **API:** `staging.Store.sources_of_identity` is replaced by `admitted_identities`. Its
  only caller was `admission._sources_of`.
- **Questions for the human:** should `ENCODING:utf-8` (lower case), or `ENCODING:UTF-8`
  with a `CHARSET` other than `NONE`, be accepted? Both are refused today, the
  conservative reading of the finding. Accepting either is a one-line change
  (*Decisions*).
- **Milestone-3a questions.** The PR body must list them (0005 "Milestone 3a: what v1
  answers conservatively (D3 of #160)"), unchanged this iteration. The human files them as
  issues.
- **Still new since iteration 7:** the closing-slash refusal and the `--producer … is not
  UTF-8` usage error. **Since iteration 6:** "line key already staged".
- Nothing was pushed and no PR was opened.
