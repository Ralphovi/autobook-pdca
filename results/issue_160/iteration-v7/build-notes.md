# Build notes — #160 ofx-parser-and-admission-core (iteration 7)

Base: `bc4cc46` (stack base `pdca-integration/main-ra9a0e7eafcd7`, the folded result of
#145). Worktree `autobook.pdca-wt-l0`. This iteration starts from iteration 6's patch
(`iteration-v6/patch.diff`, applied as is) and fixes the four attempt-6 findings of the
carry-forward. Each code finding has a red→green regression test through `propose`, and
through the parser where the fix is the parser's. As the human ruled, the slice is rebuilt,
not split.

Everything from iterations 1–6 still holds unless noted here:
- the parser is a pure `read_statements(bytes)`, standard library only;
- `config.py`;
- `staging.py`, with one `BEGIN IMMEDIATE` per call;
- the D4 seam is `staging.Store.admit` (criterion 6: the test
  `test_a_failure_after_the_first_file_was_written_leaves_the_store_as_it_was`);
- the §5 call order;
- the interim fail-closed rejections and no in-call retry, which the human accepted until
  #161 and #31.

Line numbers below are in the worktree with the patch applied (= `bc4cc46` + `patch.diff`).
Logs, snapshots and probes named `build/…` are git-ignored scratch files in the worktree.

**Size.** `patch.diff` is 336.1 KB (336,069 bytes). The production part (`src/`) is
129.1 KB (v6: 126.2 KB), under the human's 150 KB production-code threshold. Tests are
159.7 KB, and docs and the rest 47.3 KB. The change from v6 is 8 files, +384 −76 lines;
its `src/` part is 13.7 KB of diff text.

## Runner results (all through the project's own runners, on the final tree)

- `engine/scripts/run-verify.sh` (C4-verify, with `PDCA_BUNDLE` and `PDCA_WORKTREE` set;
  `build/verify7c.log`): **`PDCA-EVIDENCE: C4 PASS — red without the fix (498 of 503
  failed), green with it`**.
  - Green leg: 503 passed. Red leg: 498 failed. Neither leg had a collection or setup error.
  - The 5 tests that stay green on the red leg are all in `tests/test_skeleton.py` and are
    structural (`build/base7/src` reproduction):
    - `test_package_has_one_module_per_building_block[autobook.book]` and
      `[autobook.pipeline]`;
    - `test_staging_is_a_top_level_block_not_part_of_the_pipeline`;
    - `test_every_block_has_one_entry_point_that_is_not_implemented`;
    - `test_building_blocks_and_contracts_do_not_import_gnucash`.
  - All 498 tests of `tests/test_admission.py` (250) and `tests/test_ofx.py` (248) fail on
    the red leg.
  - Afterwards the worktree was byte-identical to base + `patch.diff`. I checked this by
    re-diffing the worktree (`build/patch-final7.diff`) and comparing the result with `cmp`.
    The patch also applies cleanly to `bc4cc46` in a throwaway index.
- `./engine/nox.sh gate` passes, exit 0 (`build/gate7c.log`):
  - fmt (`ruff format --check`: "64 files already formatted");
  - lint (ruff: "All checks passed!");
  - types (mypy strict: "no issues found in 63 source files");
  - test-3.14: 1244 passed, 1 skipped (`tests/book/test_testenv_book.py:20`: no
    `gnucash`, as before), 15 deselected (`applier` and `live_paperless` markers);
  - licences, typos and docs.
- `./engine/nox.sh test-3.12` and `test-3.13` (`build/test-3.1{2,3}.7b.log`): 1244 passed, 1
  skipped on each.
- `engine/scripts/check-testenv-collect.sh`: PASS, 1264 tests collected.
- `engine/scripts/check-threat-model-touch.sh`: security-relevant paths are touched, and the
  threat model is updated.
- **The target's commit hooks** (`.pre-commit-config.yaml`) are only the secret guard. One
  hook forbids machine-local files; gitleaks runs on the diff and on the staged blobs.
  - No touched path matches the machine-local pattern.
  - gitleaks finds nothing, run the way the staged-blob hook runs it
    (`gitleaks stdin --no-banner --redact --ignore-gitleaks-allow`). That covers each of
    the 15 files, `patch.diff`, and the bundle's test copy.
  - The same command flags a random `ghp_` token piped in on stdin (exit 1), so the check
    is not vacuous. The token was never written to a file.
  - The local gitleaks is 8.21.2; the hook pins v8.30.1.

## The carry-forward, item by item

**Red against v6.** Iteration 6's production `src/` was snapshotted unchanged into
`build/v6/src`. The final test modules were then run through `./engine/nox.sh test-3.14`
with `PYTHONPATH` pointing there, so the venv imports `autobook.*` from the snapshot (I
checked `__file__` first). One run (`build/v6final7.log`) gave **60 failed, 434 passed**.
That was before the 4 `MALFORMED_ENDS` guards were added; run on their own against v6,
those 4 pass.
- Every pre-existing test passes on v6, except `tests/test_ofx.py:95`, the test the
  carry-forward said to fix.
- Every new test fails on v6, except the guards named below.
- Each "On v6" below quotes that run's own failure output.

| # | Finding | Fix | Red→green tests |
|---|---|---|---|
| 1 | A closing tag written with the `/` of an empty element (`</NAME/>`, `</STMTTRN/>`) was read as a well-formed closing tag, so the file was admitted (C5) | `_closing_slash` (`src/autobook/pipeline/statement_source.py:673-679`) calls `self.error()` (`:585-587`) when the tag after a closing name holds the `/` (`after[1]`). Every closing tag reaches it: one standing alone in `run` (`:642`), and one that ends a closed leaf (`:651`, `:654`, binding `ending`). `error()` marks the file broken, so it does not parse as OFX (exit 7), and the scan reads on. The tag is still read as the closing tag it names (`close`, `:808-825`). `finish` (`:835-840`) then sees the record or balance it ends as ended, so a correction record ending `</STMTTRN/>` is still intact and still raises its hold (*Decisions*). `_after_name` (`:449-455`) is unchanged except for its docstring. Docs: module `:15-17`, `:54-55`; the `_MARKUP` comment `:134-143` (changed `:136-139`). | **Parser.** `tests/test_ofx.py:1081`, 25 cases (`SLASHED_ENDS` `:1071-1077`):<br>- 21 elements of every level, from leaves to `</OFX/>` (`SLASHED_TAGS` `:1064-1068`);<br>- the end of an earlier record, and of the marked record;<br>- `</NAME />`, and `</STMTTRN\n/>`.<br>Each is refused `NOT_OFX`, and the scan still holds the statement `ACCT-0001` with its marker and its closing balance (10000, 31 January). On v6: 25 × "DID NOT RAISE Refused".<br>**Admission.** `CASES` `tests/test_admission.py:531-545`: 16 `closing-tag-with-a-slash-<tag>` (`SLASHED_TAGS` `:482-485`), plus `</MEMO />`. Each goes through `test_each_rejection_rejects_the_whole_statement_and_stages_nothing` (`:975`): exit 7, stderr names the position and reason, the row is `rejected` with the reason, and no `proposals` or `statement_lines` row. On v6: 17 × `assert 0 == 7`, i.e. admitted, exactly the finding.<br>**Hold-scan resync.** `tests/test_admission.py:1220`, 5 placements (`SLASHED_IN_A_HELD_FILE` `:1208-1214`): an earlier record's `NAME` and its end, the correction record's end, `</BANKTRANLIST/>` and `</LEDGERBAL/>`. JAN is admitted first. The file holds a `CORRECTACTION` record and a closing balance of 100.00 dated 31 January, which conflicts with JAN's 985.00. Result: exit 7, "does not parse as OFX" (stderr and `statements.reason`), nothing staged, and **both** holds: `balance_conflict` naming both checksums, and `cash_correction` with its identity. On v6: exit 7, but "cash correction or reversal record", because v6 read the file as well formed. |
| 2 | An unclosed `NAME`/`MEMO` lost its trailing white space (`text.rstrip()`), a final NBSP included, so a memo read differently closed and unclosed (T5) | `_value` (`statement_source.py:757-766`) no longer strips. It leaves out only the file's layout at the end of an unclosed leaf: the new `_LAYOUT` (`:152-154`) `(?:\r\n?\|\n)[ \t]*\Z`, exactly one line break (CR LF, LF or CR) and the indent after it, searched in `body[start:end]` (`:764-765`). A closed leaf was never trimmed and still is not. Values (dates, amounts, IDs, `CURDEF`) still go through `_Node.text` (`:436-443`, docstring updated), which treats whitespace-only as empty and strips both ends, as the finding allows. The scan's `CURDEF` strips too (`:752`). Only `NAME` and `MEMO` read the raw value (`_verbatim`, `:1021-1023`), and admission stores them as they are (`src/autobook/pipeline/admission.py:687-688`). Module docstring `:10-12`. | **Parser.**<br>- `tests/test_ofx.py:95`, the test the carry-forward named, now asserts the exact text in both forms: a 300-character memo with spaces at both ends, and a name ending in NBSP. On v6: `AssertionError: closed=False`.<br>- `:121` (`OWN_WHITE_SPACE` `:108-117`): a space, spaces, NBSP, a tab, mixed, CR LF, LF plus spaces, and U+3000, each at both ends of a memo and the end of a name. Both forms read identically and exactly. On v6: 8 × the unclosed form lost the ending.<br>- `:129`: a hand-written, indented OFX 1.x record with CR LF line ends. Only the line break and indent before the next tag are lost: name `"SYNTHETIC SHOP "`, memo `"synthetic memo "`. A blank line before the next tag is the value's (`"… \r\n"`). On v6: the NBSP and the space were lost.<br>**Admission.** `tests/test_admission.py:1521`: a closed Checking January and an unclosed Savings file, the latter checked to contain `\xc2\xa0\n</STMTTRN>`. The name is `"SYNTHETIC SHOP\t "` and the memo `"  synthetic memo\r\nsecond line  "`. `proposals.name` and `raw_memo` are both exactly that, read back with `sqlite3`. On v6: the unclosed file's `"\t "` and `" \xa0"` were lost. |
| 3 | A `--producer` value that is not UTF-8 (a lone surrogate from `os.fsdecode`) raised `UnicodeEncodeError` at the store write: a traceback and exit 1 | `_handover` (`src/autobook/cli.py:229-230`) raises the §4.2 usage error `"--producer {n} is not UTF-8"`. It names the position, never the value. It runs after the two existing `--producer` checks, through the new `_utf8` (`:241-248`, `str.encode("utf-8")` in a `try`). Docstring `:212-214`. `_propose` calls `_handover` before configuration and store are opened (`:289-297`), so the call exits 2 with nothing opened or recorded. | `tests/test_admission.py:1961`. Through `cli.main`, argv carries `os.fsdecode(b"SECRET-PLUGIN \xff 2")`, i.e. `\udcff`, exactly what CPython makes of a non-UTF-8 argument. Result: exit 2, `error: --producer 2 is not UTF-8`, no `SECRET` and no `Traceback` on stderr, and no store. Then a non-ASCII but valid producer (`"plugin é 2"`) exits 0 and is stored as given.<br>`USAGE_ERRORS` `:2112-2120` (`producer-not-utf8`), checked by `:2185`: exit 2, the message, no `SECRET`, no store.<br>On v6, both: `UnicodeEncodeError: 'utf-8' codec can't encode character '\udcff' … surrogates not allowed` at `staging.py:367`. |
| 4 | The threat model still called the staging store "designed only / a stub" and listed `statement_source` and `admission` as stubs | `.oss-scanner/threat_model.md:50-64`:<br>- The staging store is built in part (#160): schema version 1, the four §11 tables with only the columns admission writes, a `pending` proposal with an `AB-` ULID.<br>- It is private: 0700/0600, and a store with wider permissions, another owner or another schema version is refused. One `BEGIN IMMEDIATE` per call.<br>- PostgreSQL, and what apply, undo, the journal and the review file need, are designed only.<br>- The normaliser, the parser and admission are built. The five remaining stubs are named.<br>Each claim checked against `src/autobook/staging.py:11-21`, `:159-220`. The admission "As built" text (`:110-133`) gains this iteration's three rules: the closing slash (`:113-114`), `NAME`/`MEMO` exact (`:115-117`), and the producer usage error (`:132-133`). The Known-gaps sentence about the stale `staging.py` docstring is removed (`:753-754`), because that docstring is now fixed (`src/autobook/staging.py:6-9`). | Docs only. `check-threat-model-touch.sh` passes. |

**The guards that pass on v6** (and with the fix):
- `tests/test_ofx.py:1095`: `</NAME >` and `</STMTTRN\r\n>` are still closing tags of the
  grammar. White space before the `>` is allowed; only the `/` is refused.
- The 2 new memory shapes, `tests/test_ofx.py:1250-1253`: `closing-tags-with-a-slash` and
  `marked-records-ended-with-a-slash` stay within the suite's 8× bound.
- `MALFORMED_ENDS` (`tests/test_admission.py:488-493`, cases `:546-554`): a real element's
  own closing tag written malformed, through `propose`. The four are `</MEMO x>`,
  `</STMTTRN x>`, `</BANKTRANLIST` and `</LEDGERBAL` with no `>`; each gives exit 7 and
  nothing staged.
  - They answer the finding's "or any other malformed closing tag" explicitly. v6 already
    refused these: `_after_name` returns None and `_malformed` calls `error()`, as for
    `NO_TAGS` `:464-471` in a memo. Only the `/` form was admitted.

**Docs, same PR:**
- ch.5 statement source "As built":
  - `NAME`/`MEMO` trim no white space, only an unclosed leaf's layout
    (`docs/design/architecture/05-building-block-view.md:194-197`);
  - only a start tag has an empty form (`:226-227`);
  - a record ending `</STMTTRN/>` is intact for the scan (`:242`).
- ch.5 `autobook propose` usage errors: the producer that is not UTF-8, and "never the
  checksum or the producer string" (`:1459-1463`).
- 0005 §4.2 (`docs/design/proposals/draft/0005-beancount-ledger.md:234`): the same usage
  error is added to §4.2's list, with "never the checksum or the producer string". The
  human called it "a §4.2 usage error", and §4.2 lists its usage errors one by one, so the
  normative list gains it.
- `src/autobook/staging.py:6-9`: the docstring said "the book process's read-back records
  `applied` and undo reads the GUID list", a sentence from the GnuCash design. It now
  says the ledger package's writer records what it applied and what undo may remove
  (0005 §10, designed only).

## Decisions, and the alternatives rejected (with their cost or the case they break)

- **Finding 1: a syntax error that is still read as the closing tag, not markup that is
  read past.**
  - **The alternative** makes `</NAME/>` malformed markup like `</NAME x>`: `_after_name`
    returns None for a closing tag that holds the `/`, and the tag is read past. That is 2
    lines (`build/variant-readpast7/src`: 1 line of `_after_name` becomes 2).
  - **It loses holds.** Against the final tests (`build/variant-readpast7.log`) it fails
    exactly 5 tests and passes 493:
    - parser `[ledgerbal]`: the closing balance is no longer scanned (`[] == [(10000, …)]`);
    - parser `[the-marked-record]` and `[a-line-break-before-the-slash]`: the marked
      record is no longer intact (`markers False`);
    - through `propose`, `[the-correction-records-end]`: no `cash_correction` hold;
    - through `propose`, `[the-closing-balances-end]`: no `balance_conflict` hold.
  - Read past, the element it was meant to end stays open. So the record is not intact
    ("its own opening and closing tags read"), and a `LEDGERBAL` left open swallows what
    follows.
  - The chosen form keeps the scan exactly as v6 had it, where the tag was read as a
    closing tag; the file is now refused. This is the smallest change that restores the
    invariant: a malformed file is never admitted, and the hold scan loses nothing.
- **Finding 1: why `</STMTTRN x>` is still read past while `</STMTTRN/>` closes.**
  - A `/` before the `>` is the empty-element form the grammar already parses
    (`_AFTER_NAME`, `:150`); only its place is wrong. Text after the name (`</B x>`) is
    no form of the grammar.
  - Iteration 6 made such markup a syntax error that is read past (accepted at that
    sign-off), so that tag-like text in an unclosed `NAME` cannot end a record early
    (`HIDDEN_RECORD`, `tests/test_admission.py:474-479`).
  - Closing at every malformed closing tag would reopen that accepted rule: `_malformed`
    would close for closing tags, about 4 lines. It is beyond this finding, which asks
    only that such a tag refuse the file.
  - Both forms refuse the file; the guards above show it for the malformed ones.
- **Finding 2: exactly one line break and its indent are layout.**
  - **Strip nothing** (an unclosed value runs to the next tag, everything kept): the
    builder, like a converter, ends an unclosed leaf with a line break before the next tag
    (the test asserts `\xc2\xa0\n</STMTTRN>`). Every unclosed memo would gain a `"\n"`, and
    closed and unclosed would differ again. It fails `tests/test_ofx.py:95`, `:121` (all
    8) and `:129`, and `tests/test_admission.py:1521`.
  - **v6's `rstrip()`** is the finding: it removes the value's own trailing NBSP, spaces,
    tabs and line breaks.
  - **Strip every trailing line break and indent** (`[\r\n]+[ \t]*\Z`) loses a memo's own
    final line break. It fails `tests/test_ofx.py:121[a-line-break]`,
    `[a-line-break-and-spaces]` and the blank-line assertion `:140-141`.
  - `_LAYOUT` is linear. At each line break it tries at most that line's indent, and
    then `\Z`, which with `endpos` matches only at the next markup. It allocates nothing
    beyond v6, which made one more copy for `rstrip()`.
- **Finding 3: the check in `_handover`, with the other §4.2 checks.**
  - The alternative of catching `UnicodeEncodeError` at the store write would fire inside
    the open `BEGIN IMMEDIATE` transaction, after configuration and ledger were read. It
    would need a mapping to exit 2 and could not name the position without threading it
    through admission.
  - Escaping the value (`surrogateescape`, `replace`) would store a producer that is not
    the one passed. The human ruled it a usage error.
  - **Why only `--producer`:**
    - `FILE` paths stay bytes (`os.fsencode`, `cli.py:216`, `:224`) and are never stored;
      only the file's bytes are read (`:235`).
    - Original checksums must be 1 to 128 printable ASCII characters (`_CHECKSUM` `:202`,
      checked `:274`).
    - The configuration is TOML (`tomllib` decodes it strictly as UTF-8).
    - OFX text decodes bad bytes to U+FFFD, and a numeric reference to a surrogate is
      left as written (`statement_source.py:271`, `:469`).
    - So `--producer` was the one text that could carry a lone surrogate into SQLite.
- **0005 §4.2 changed, not only ch.5.** §4.2 is where `propose`'s usage errors are
  specified, and it lists each one. A usage error built but not listed there would make
  the as-built differ from the normative design.

## Forced refutation — answered with evidence

- **(a) Genuine red? Yes.**
  - *Against base* (C4-verify, production hunks reverted; `build/verify7c.log`): 498 of
    503 fail, with 0 collection and 0 setup errors. Every test of the two named modules
    fails, and the 5 that pass are `test_skeleton.py`'s structural checks (listed above).
  - *Against v6*, the meaningful red for this iteration (`build/v6final7.log`): 60 failed,
    434 passed in one run. Every new test except the guards fails, each for the reported
    reason:
    - 25 × "DID NOT RAISE Refused" and 17 × `assert 0 == 7` (admitted) for the slash;
    - 5 × the wrong reason in the held file ("cash correction or reversal record");
    - 11 × white space lost from an unclosed `NAME`/`MEMO` (8 + 1 + 1 parser, 1 staged);
    - 2 × the `UnicodeEncodeError` traceback for the producer.
  - *The rejected variant* (`build/variant-readpast7.log`) goes red on exactly the 5 tests
    that bind the hold-scan half of finding 1.
- **(b) Production path? Yes.**
  - Admission tests call `autobook.cli.main(["propose", …])` in process
    (`tests/test_admission.py:219`), with:
    - real files in `tmp_path`;
    - a real Beancount ledger loaded by the real reader;
    - a real `config.toml`;
    - the store read back with `sqlite3`, independently of `autobook.staging`.
  - The producer test passes the lone surrogate as the argv element itself, which is what
    `sys.argv` holds for a non-UTF-8 argument. It reaches the real `_handover`.
  - Parser tests call `read_statements`. Nothing is mocked or stood in for.
- **(c) Fixture includes the fault? Yes.**
  - The files carry the real `</TAG/>` bytes: in a leaf, in a record's end (the
    correction record's own included), and in the conflicting closing balance's end.
  - JAN is admitted first, as the anchor of the conflict.
  - The names and memos carry the real trailing white space (NBSP, tab, CR LF,
    U+3000). The unclosed file is checked to hold the leaf unclosed
    (`\xc2\xa0\n</STMTTRN>`).
  - The producer argv carries the real `\udcff`.

## Residual gaps (for the human, none blocking)

- **A value ending in a bare CR, written unclosed with LF line ends, loses that CR.** CR
  + LF reads as one CR LF line break. With no closing tag, nothing in the file says the CR
  is the value's. Written closed, or with CR LF line ends (`\r\r\n`), it is kept.
- **`</STMTTRN x>` (text after a closing name) is read past, unlike `</STMTTRN/>`.** The
  record it was meant to end is not intact, so a marker in it raises no hold. Later
  records are still scanned, and the file is refused either way (*Decisions*).
- **The residuals from iterations 4–6 still stand:**
  - Unicode white space around a value read through `text()` (a `FITID` included) is
    trimmed;
  - a malformed record start tag (`<STMTTRN x>`) makes no intact record;
  - an unescaped `<` before a letter in a memo refuses the file;
  - a `<![CDATA[` section is read as markup after its `<!`;
  - nesting beyond 40 levels is not read;
  - a marked `STMTTRN` inside `INVSTMTRS` gives a hold with no identity;
  - an empty marker element counts as a marker;
  - `<!-->` runs to the next `-->`;
  - in-place records of a file broken only at its end can exceed 8×.

## Self-review against the AGENTS.md rubric

- *Money*: no arithmetic touched; no float.
- *Ledger writes*: none. `propose` still never writes the ledger.
- *Admission*:
  - the slash rejects the whole file with the existing fixed reason and stages nothing;
  - the hold scan loses nothing (the variant shows what it would lose);
  - a rejected file is judged again from the start (unchanged tests).
- *Idempotency*: line keys are the bank ID or `(checksum, ordinal)`, never the name or
  memo, so keeping `NAME`/`MEMO` exact changes no key and no checksum.
- *Double-booking, Documents, Out-of-scope rows, Abstention erosion*: untouched.
- *Boundary*: no new import. The parser is still standard library only, and `cli.py`
  still reaches the ledger only through `reader`.
- *Failure granularity*:
  - the producer error is call-level, like every §4.2 usage error: exit 2 before
    anything is opened;
  - the slash is one file's rejection (exit 7), and the other files of the call proceed
    (unchanged per-file tests).
- *Privacy*:
  - the usage message names the position only, and both tests assert that the value
    (`SECRET…`) never reaches stderr;
  - the reason is fixed text;
  - all fixtures are invented (`SYNTHETIC SHOP`, `ACCT-0001`, `A-7`/`A-9`).
- *Licence*: no new dependency.

## Housekeeping

- Scratch files are all in the worktree's git-ignored `build/`, and none is in the patch:
  - snapshots: `v6/src`, `base7/src`, `variant-readpast7/src`;
  - logs: `v6final7.log`, `verify7.log`, `verify7b.log`, `verify7c.log`, `gate7.log`,
    `gate7b.log`, `gate7c.log`, `test-3.1{2,3}.7.log`, `test-3.1{2,3}.7b.log`,
    `collect7.log`, `collect7b.log`, `tmtouch7.log`, `variant-readpast7.log`;
  - diffs: `v6-to-v7.diff`, `patch-after-verify7.diff`, `patch-final7.diff`;
  - throwaway indexes `check7.index`, `check7b.index`, `check7c.index` and
    `v6delta.index`, used through `GIT_INDEX_FILE` only;
  - `gl.685732.txt`, an empty gitleaks stderr capture.
- The worktree's own index was used only for `git add -N` of the four new files while
  diffing, then reset (`git reset -q -- <those files>`). Its content is unchanged.
- Nothing was deleted, and no `git stash` was used.

## For publish

- **Milestone-3a questions.** The PR body must list them: the bullets under *Open
  questions*, "Milestone 3a: what v1 answers conservatively (D3 of #160)",
  `docs/design/proposals/draft/0005-beancount-ledger.md:3670-3719` (unchanged this
  iteration). The human files them as issues.
- **New usage error:** "--producer N is not UTF-8". It is listed in 0005 §4.2 (`:234`)
  and in ch.5 (`:1459-1463`).
- **Behaviour change:** a closing tag written with the `/` of an empty element now
  refuses the file ("does not parse as OFX"; no new reason text). `NAME`/`MEMO` of an
  unclosed leaf keep their own trailing white space.
- **Still new since iteration 6:** "line key already staged", with the D1 rejections.
- Nothing was pushed and no PR was opened.
