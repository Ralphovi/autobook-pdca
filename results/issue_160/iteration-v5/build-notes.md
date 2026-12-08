# Build notes — #160 ofx-parser-and-admission-core (iteration 5)

Base: `bc4cc46` (stack base `pdca-integration/main-ra9a0e7eafcd7`, the folded result of
#145). Worktree `autobook.pdca-wt-l0`. This iteration starts from iteration 4's patch
(`iteration-v4/patch.diff`, applied as is) and fixes the four attempt-4 findings of the
carry-forward. As the human ruled, it rebuilds the slice and does not split it.

Everything from iterations 1–4 still holds unless noted here: the parser is a pure
`read_statements(bytes)` using the standard library only; `config.py`; `staging.py` with
one `BEGIN IMMEDIATE` per call; the D4 seam is `staging.Store.admit` (criterion 6, the test
`test_a_failure_after_the_first_file_was_written_leaves_the_store_as_it_was`); the §5 call
order; and the fail-closed interim rejections the human accepted until #161 and #31.

Line numbers below are in the worktree with the patch applied (= `bc4cc46` + `patch.diff`).

**Size.** `patch.diff` is 291 KB. The production part (`src/`) is about 121 KB (v4: about
117 KB), under the human's 150 KB production-code threshold. Tests and docs make up the rest.

## Runner results (all through the project's own runners)

- `engine/scripts/run-verify.sh` (C4-verify, with `PDCA_BUNDLE` and `PDCA_WORKTREE` set):
  **`PDCA-EVIDENCE: C4 PASS — red without the fix (372 of 377 failed), green with it`**.
  - 0 collection errors on both legs.
  - The 5 tests that stay green are `tests/test_skeleton.py`'s.
  - Afterwards the worktree was byte-identical to base + `patch.diff` (re-diffed and
    compared).
- `./engine/nox.sh gate` passes:
  - fmt, lint (ruff) and types (mypy strict);
  - test-3.14: 1118 passed, 1 skipped (GnuCash);
  - licences, typos and docs.
- `./engine/nox.sh test-3.12 test-3.13`: 1118 passed, 1 skipped on each. Python 3.11 is not
  installed on this host.
- `engine/scripts/check-testenv-collect.sh`: PASS, 1138 tests collected in the test
  environment.
- `engine/scripts/check-threat-model-touch.sh`: the threat model is updated.
- `./engine/nox.sh fmt -- --fix` over the final tree: 64 files left unchanged. The patch is
  what the target's formatter and linters accept.

## The carry-forward, item by item

| # | Finding | Fix | Red→green tests (through `propose`, plus the parser) |
|---|---|---|---|
| 1 | A file refused for its **header** got no hold scan | `_header` (`src/autobook/pipeline/statement_source.py:833-857`) no longer raises. It returns the reason (`NOT_OFX` for a stray or non-ASCII row, `:841`, `:845`; `OFX2`/`HEADER`, `:856`). `_body` (`:809-831`) passes the reason on with the body (`:825`). `read_statements` parses and scans the body as for any file (`:1066`), then raises `Refused(header, scanned)` (`:1073-1074`). So the header's reason still wins over any reason from the body, and `admission._judge` (`admission.py:209`) records the holds unchanged. A file that opens with an XML declaration is still refused at once, with no scan (`:820-821`): see the decisions below. | `tests/test_admission.py:1069` `OTHER_HEADERS`: `VERSION:103`, the `DATA` row missing, a stray row, and `OFXHEADER:200` as a key:value row. Each is run through two tests:<br>- `:1090`: a `CORRECTFITID`+`CORRECTACTION` record → exit 7, the header's reason on stderr and in the row, nothing staged, one `cash_correction` hold with its identity;<br>- `:1107`: JAN admitted, then a file with a conflicting `LEDGERBAL` → one `balance_conflict` hold naming both checksums.<br>Parser: `tests/test_ofx.py:395`, 7 header shapes (adds `OFXHEADER:101`, no header, a non-ASCII row), each with the marker and the closing balance in its scan. Memory: 2 new `JUNK_FILES` shapes (`tests/test_ofx.py:993`, `:997`) bound the new body parse after a refused header. Both measure 1.0×, the same as a good header in front of the same junk. |
| 2 | `propose --json`: a ledger plugin's writes to descriptor 1 corrupted standard output | `_admit` (`src/autobook/cli.py:289-321`) runs under `_stdout_kept()` (`:298`), as `export` does (`:182`): the ledger load, the transaction, the stderr lines and the report. The report (JSON or text) is built whole (`:312-316`) and written with `_write(report, stdout)` (`:320`): to the copy of descriptor 1 taken before the load, or to `sys.stdout` where that is not descriptor 1. Docstrings: `:8-12`, `_stdout_kept` `:443-458`. | `tests/test_admission.py:1551` (json, text): in-process, captured at the descriptors (`capfd`, fixture `:278`). A real Beancount plugin (`NOISY_PLUGIN`, `:1537`) writes to fd 1 and `sys.__stdout__` at import and while loading, and prints. Stdout must be exactly one JSON document (or exactly `file 1: admitted\n`), and every plugin text must be on stderr.<br>`:1601`: the **installed entry point in a process of its own**, stdout a pipe → exactly one JSON document, plugin text on stderr, JAN admitted. This is the test that binds writing to the kept copy: see (a) below.<br>`:263`: autouse `descriptor_1_restored`, as `tests/ledger/test_export.py:141`. The command now leaves descriptor 1 on stderr in the test process, as `export` does. |
| 3 | Non-ASCII digits were read as numbers | `_DATE` and `_AMOUNT` use `[0-9]`, never `\d` (`statement_source.py:132-138`). `\d` in a str pattern matches any Unicode digit, and `int()` and `Decimal()` then read it. | `tests/test_admission.py` `CASES`:<br>- `:536`: TRNAMT and DTPOSTED in fullwidth and Arabic-Indic digits → "line without a date, an amount or a currency";<br>- `:544`: one Arabic-Indic digit in an amount, same reason;<br>- `:549`: `BALAMT` in Arabic-Indic → "does not parse as OFX", the existing mapping of an invalid balance;<br>- `:554`: `DTSTART` in fullwidth → "period missing".<br>All are exit 7 with nothing staged. On v4 each was admitted (exit 0). Parser: `tests/test_ofx.py:294`, 2 digit sets × amount, one digit, date, one digit, `DTSTART`, `BALAMT`, `DTASOF`. |
| 4 | A `BALLIST` entry of `BALTYPE` `PERCENT`/`NUMBER` was read as money and rejected the statement | `_money` (`statement_source.py:943-947`, `_NOT_MONEY` `:242`) is applied in `_statement` (`:997`). An entry of type `PERCENT` or `NUMBER` is not read at all, so no consumer sees it: not the cents rule, not the one-currency rule, not the carried currencies. Any other type, or none, is read as money, as before. | `tests/test_admission.py:1495` (no currency / USD): JAN with a `PERCENT 2.125` and a `NUMBER 1.125` entry → admitted, 2 lines staged, `balance_currency` EUR; FEB then chains onto it. On v4 it was "amount not in whole cents" / "balances in more than one currency". Guard `:588` `sub-cent-balance-list-entry`: a `DOLLAR` entry of 10.005 still rejects. Parser: `tests/test_ofx.py:216`, with `PERCENT`, `NUMBER`, `DOLLAR`, no type and `OTHER`. |

**Docs, same PR:**
- ch.5 statement source "As built":
  - ASCII digits (`docs/design/architecture/05-building-block-view.md:200-202`);
  - `BALLIST` money entries (`:203-206`);
  - a refused header is still scanned (`:224-227`).
- ch.5 `autobook propose`: standard output is kept for the report, and what happens when the
  report cannot be written (`:1443-1447`).
- 0005 *Open questions*, milestone-3a bullet "Every balance a statement states…" now
  names the money entries and `BALTYPE` (`docs/design/proposals/draft/0005-beancount-ledger.md:3706-3713`).
- Threat model, admission "As built" bullet (`.oss-scanner/threat_model.md:100-110`): ASCII
  digits, `BALLIST` rates and counts, and the scan behind a refused header.
- Not in the threat model: the stdout fix. Ledger plugins are trusted there (item 4,
  `.oss-scanner/threat_model.md:409-413`; *Trusted*, `:442-443`). What a plugin writes is the user's configuration at work, so this is a contract
  and robustness fix, not a security one.

## Decisions, and the alternatives rejected (with their cost)

- **Item 1: XML (OFX 2.x) bodies stay unscanned.** Scanning them too would take about 3
  changed lines: drop the early `raise Refused(OFX2)` at `statement_source.py:820-821` and
  return the reason instead. Not done:
  - the human ruled it optional ("need not be scanned");
  - this SGML reader does not interpret XML. It would read tags inside a `<![CDATA[…]]>`
    section, which in XML are text, as records. A correction marker there would raise a
    `cash_correction` hold, and a hold has no clearing path in v1.

  A key:value header that names `OFXHEADER:200` is not an XML declaration. Its body is read
  like any other SGML body and scanned (`tests/test_admission.py:1069`, id `ofxheader-200`).
- **Item 1: the header's reason wins.** The body's own reason (several statements, does not
  parse) is not reported for a header-refused file. That is unchanged from v4, and the scan
  data is the same either way. Cost of the alternative (body reason first): 2 lines. It was
  rejected because every existing header test and the documented reason order would change
  for nothing.
- **Item 2: wrap the whole `_admit`, not only the load.** The narrowest reading ("load the
  ledger under `_stdout_kept`") wraps only `_read_ledger`, 3 lines. It is wrong in the
  installed command:
  - `_stdout_kept` leaves descriptor 1 on stderr for the rest of the process, and closes
    its kept copy on exit;
  - so a report written afterwards to `sys.stdout` goes to stderr.

  A scratch variant (`build/variant-say`: report through `_say(report, sys.stdout)`) passes
  both in-process `capfd` tests but fails the subprocess test `:1601` (stdout empty). That is
  why that test exists.
- **Item 2: exit code when the report cannot be written.** The admission's own code (0 or
  7) is kept, and `_write` says why on stderr. The rejected alternative is `export`'s `2`
  (return `_write`'s result; 1 line). 0005 §4.3 defines exit 2 as "Written: nothing", but
  `propose` has already committed its decisions by then. 0 or 7 tells the driver truthfully
  what is in staging. Documented at ch.5 `:1443-1447`.
- **Item 3: `[0-9]`, not `re.ASCII`.** They are equivalent here. `[0-9]` is explicit and
  matches the existing `_ENTITY` pattern (`statement_source.py:128`).
- **Item 3, considered and not done: stripping only ASCII white space around values.**
  `_Node.text` uses `str.strip()`, which also drops Unicode spaces around a value (U+00A0,
  U+3000). That would be about 4 changed lines (`_Node.text`, `_value`, the `CURDEF` read in
  `leaf`). Not done:
  - it changes every field, not just numbers;
  - in one direction it is *less* fail-closed: a `FITID` of only U+00A0 would turn from
    "bank ID missing" into a present bank ID.

  With `[0-9]`, no non-ASCII character is ever read as part of a number. Listed as a
  residual below.
- **Item 4: exclude at parse time, not in admission.** Marking non-money entries and
  filtering them in admission would cost about 10 lines across four consumers
  (`_stated_currencies`, `_dated_currencies`, `_used_currencies`, `_content`), and every
  future consumer would have to remember the filter. One filter in `_statement` covers them
  all.
- **Item 4: an absent or unknown `BALTYPE` is money.** That keeps the stricter rules. The
  OFX enumeration is `DOLLAR`/`PERCENT`/`NUMBER`. Refusing an unknown type as "does not
  parse" would add a refusal rule 0005 does not have. A lower-case `percent` is therefore
  money, and a sub-cent value rejects (fail-closed).

## Forced refutation — answered with evidence

- **(a) Genuine red? Yes.**
  - *Against the base* (C4-verify, production hunks reverted): 372 of 377 bundle tests fail,
    with 0 collection errors.
  - *Against v4*, the meaningful red for this iteration: the final test modules were run
    through `./engine/nox.sh test-3.14` with `PYTHONPATH` set to v4's production source,
    snapshotted unchanged into the git-ignored `build/v4/src`. **30 failed, 342 passed.**
    - Every pre-existing test passes on v4.
    - Every carry-forward test above fails on v4, for the reported reason:
      - an empty `correction_holds` table and an empty scan;
      - plugin text ahead of the JSON (3 lines; 5 in the subprocess);
      - the PERCENT entry rejected;
      - the Unicode digits admitted.
  - *The 3 new tests that pass on v4 are guards*:
    - `sub-cent-balance-list-entry`: a scratch variant that reads no `BALLIST` entry
      (`build/variant-nobal`, `_money` always False) fails it, with 10 failures in all
      (the parser test `:216` included);
    - the two memory shapes: v4 never parsed the body behind a refused header (0.0×). They
      bound v5's new parse at 1.0×.
  - *The subprocess test binds the kept-descriptor path*: `build/variant-say` fails it (see
    *Decisions*).
- **(b) Production path? Yes.**
  - Admission tests call `autobook.cli.main(["propose", …])` in process. One test runs the
    installed `autobook` entry point from `pyproject.toml`'s `[project.scripts]` as a child
    process, as `tests/ledger/test_export.py` does (`:41`, `:393`).
  - They use real files in `tmp_path`, a real Beancount ledger with a real plugin loaded by
    the real reader, and a real `config.toml`. The store is read back with `sqlite3`.
  - Parser tests call `read_statements` and `scan`. There is no mock or stand-in.
- **(c) Fixture includes the fault? Yes.**
  - Each refused header has a body that holds the marked record or the conflicting
    `LEDGERBAL`, with JAN admitted first so the conflict has a real anchor.
  - The plugin really writes to descriptor 1 and `sys.__stdout__` at import and during the
    load.
  - The files carry fullwidth and Arabic-Indic digits in `TRNAMT`, `DTPOSTED`, `BALAMT`,
    `DTSTART` and `DTASOF`.
  - The `BALLIST` holds `PERCENT 2.125` and `NUMBER 1.125` entries, also in a currency the
    source does not configure.

## Residual gaps (for the human, none blocking)

- **Unicode white space around a value** (U+00A0, U+3000, …) is still trimmed as layout
  (`_Node.text`, `str.strip()`). No digit is misread, and the trade-off is above. If the
  human wants only ASCII layout trimmed, it is a 4-line change. One part of it needs a ruling:
  is a value made only of such spaces absent, or present?
- **A `<![CDATA[` section** in an SGML body is read as stray text and then markup. That is
  unchanged, outside the profile, and the file is refused either way.
- **The residuals from iteration 4 still stand:**
  - nesting beyond 40 levels is not read;
  - a marked `STMTTRN` inside `INVSTMTRS` gives a hold with no identity;
  - an empty marker element counts as a marker;
  - `<!-->` runs to the next `-->`;
  - in-place records of a file broken only at its end can exceed 8× (they are the parse
    result).

## Self-review against the AGENTS.md rubric

- *Money*:
  - no float anywhere;
  - amounts are read from ASCII digits only, through `Decimal` with Inexact and Rounded
    trapped;
  - a rate or count entry is not money, so it is no longer forced through the cents rule;
  - every money balance keeps it (guard `:588`).
- *Admission*:
  - the new header path rejects the whole file with a fixed reason and stages nothing;
  - nothing is repaired: a Unicode digit is refused, not read;
  - a rejected file is still judged again (unchanged tests).
- *Failure granularity*: every new refusal is one file's. The stdout fix changes no exit
  code of a call whose report is written.
- *Privacy*:
  - reasons and stderr stay value-free;
  - the plugin and BAL fixtures are invented (`RATE`, "synthetic rate", fixed phrases);
  - there are no bank or plugin names.
- *Boundary*:
  - no new import in the production code;
  - `cli.py` still reaches the ledger only through `reader`;
  - the parser is still standard library only;
  - nothing starts a program (the subprocess is the test's own).
- *Ledger writes, Idempotency, Double-booking, Documents, Out-of-scope, Abstention*:
  untouched. `propose` still never writes the ledger.
- *Licence*: no new dependency.

## Housekeeping

- Scratch files are all in the worktree's git-ignored `build/`: `v4/src`, `variant-say/src`,
  `variant-nobal/src`, `memprobe5.py`, `gate.log` and `matrix.log`. None is in the patch.
- I mistakenly wrote one draft diff to `/tmp/claude-patch-160.diff` (outside the roots I
  was given). It is identical in kind to an early `patch.diff` and holds no data beyond the
  patch. I left it for the harness to reclaim rather than delete it.

## For publish

The PR body must list the **milestone-3a questions**: the bullets under *Open questions*,
"Milestone 3a: what v1 answers conservatively (D3 of #160)", in
`docs/design/proposals/draft/0005-beancount-ledger.md:3670-3716`. The human files them as
issues. This iteration changed one of them: a `BALLIST` entry of `BALTYPE` `PERCENT` or
`NUMBER` is no balance. Nothing was pushed and no PR was opened.
