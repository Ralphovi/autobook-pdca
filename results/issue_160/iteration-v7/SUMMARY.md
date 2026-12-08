# Result — issue 160 / ofx-parser-and-admission-core

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: 
- Success criterion: New modules `tests/test_ofx.py` and `tests/test_admission.py` pass with the patch applied and fail with the production change reverted. They use only synthetic OFX bytes from a standard-library-only builder under `tests/fixtures/synthetic/`, a synthetic Beancount ledger and `config.toml` in `tmp_path`, and `XDG_DATA_HOME` set to `tmp_path`. No real memo, IBAN, bank code or institution name appears. They assert:
  1. **Parser (§4.6).**
     - It reads a bank statement (`STMTRS`/`BANKACCTFROM`: `BANKID`, `BRANCHID` where present, `ACCTID`, `ACCTTYPE`) and a card statement (`CCSTMTRS`/`CCACCTFROM`, with the issuer from the sign-on `ORG`/`FID`).
     - For each it returns `CURDEF`, `DTSTART`/`DTEND` and `LEDGERBAL` (`BALAMT` in integer cents, `DTASOF`).
     - Per line it returns `FITID`, the date of `DTPOSTED` (time and zone ignored, `DTUSER` unread), `TRNAMT` in integer cents, and `NAME` and `MEMO` byte for byte (line breaks kept, XML escapes decoded, no length limit). The effective currency is `CURRENCY` over `CURDEF`, never `ORIGCURRENCY`. It also reports the presence of `CORRECTFITID`, `CORRECTACTION` and `REVERSALFITID`.
     - It accepts unclosed leaf elements, treats `<BALAMT />` as absent, and accepts a statement without lines.
     - It refuses OFX 2.x (unsupported), a header other than `OFXHEADER:100`/`DATA:OFXSGML`/`VERSION:102`, unparsable input, two statements in a file, and `INVSTMTRS` (not before S2).
     - For a multi-statement or truncated file it still yields every intact record's correction markers and every readable statement's identity and end-of-day closing balance, for the hold scan.
  2. **Each rejection rejects the whole statement and stages nothing.** One parametrised case per reason. Each asserts:
     - exit **7**;
     - the standard-error report names the argument position and the reason;
     - `statements.status = rejected` with the reason;
     - no `proposals` or `statement_lines` row for that file.
     The reasons are:
     - parse failure; OFX 2.x; multiple statements; investment statement;
     - a line without date, amount or currency; an amount not in whole cents (line or balance); balances in more than one currency;
     - identity unconfigured, or matching several sources (a card's issuer missing or ambiguous);
     - a statement, line or balance currency not on the account's `open` directive, or not among the source's configured currencies;
     - the ledger account not open;
     - "period missing", "period ends before it starts", "intraday cutoff not supported";
     - a line after `DTEND` or after the closing balance's date, or before `DTSTART`; a closing balance dated before the period;
     - a cash correction or reversal record, which also records a `cash_correction` hold. The hold is recorded as well when a multi-statement or truncated file is rejected for that reason first.
     - "bank ID missing" and "duplicate bank ID in the statement" (bank-supplied sources);
     - D1's two reasons, and the split boundary's two reasons;
     - "already admitted from the same original statement" (#158); "one file, two producers"; "one file, two originals";
     - "previous statement not admitted" (an uncovered day directly before this statement's first covered day, after the latest day admitted statements cover, also with no movement in it);
     - "lines do not reconcile with the previous statement's closing balance";
     - "conflicting closing balance" (same as-of date, different amount), which also records a `balance_conflict` hold. That holds even when the file is rejected for another reason first.
  3. **Chain basics.**
     - Three consecutive statements are admitted, with `balance_check = passed` and `balance_anchor` set to the previous statement's checksum; the first records `not_possible`/`no_predecessor`.
     - A statement without lines continues the chain.
     - `no_closing_balance` and `undated_balance` are recorded where §5 *Recording the check* says.
  4. **Idempotency.**
     - Handing over an admitted file again leaves every table's content identical, with exit 0.
     - A file rejected for an unconfigured account is admitted once the configuration names it.
     - In one call, a planted balance mismatch rejects one file (exit 7) while another file is admitted with its lines staged.
  5. **Driver contract (§4.2, #158).**
     - `--producer FILE STRING` is stored in `statements.producer`.
     - `--originals-from -` reads NUL-ended `checksum<TAB>path` records from standard input. Paths are compared as raw bytes with the `FILE` arguments, and the value is stored in `statements.original_checksum`.
     - Each §4.2 usage error exits **2**, naming the record's position and never the checksum.
  6. **One store transaction per call (D4).** A call with two files, the second of which fails after the first file's admission has been written to the store (the test makes a seam in admission or staging raise, inside the test body, for the second file only; Do names the seam in build-notes), leaves every store table's content identical to before the call, and no `statements` row for either file. A ledger-load error after the store is opened likewise leaves the store unchanged. Committing per file fails this case.
  7. **Privacy and the store.**
     - No standard-error text and no stored reason holds a memo, name, `ACCTID`, `BANKID`, amount or path.
     - The store directory is `0700` and the file `0600`.
     - A store with another schema version, or with group or other permissions, is refused with exit 2.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: 

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: likely-fix
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (498 of 503 failed), green with it
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — security-relevant paths touched and the threat model updated: AGENTS.md src/autobook/config.py src/autobook/pipeline/adm
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review #160, which adds `autobook propose` to parse OFX 1.0.2 and admit each statement whole into a private staging store without writing the ledger.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines a falsifiable first slice with whole-file rejection, one transaction per call, and explicit boundaries for #31, #38 and #161 (`brief.md:19`, `brief.md:23`, `brief.md:63`, `brief.md:101`). |
| C2 Reproduction (red pre-fix) | PASS | Against the disposable target's base source, the admission stub raised `NotImplementedError` and `propose` was rejected as an unknown command with exit 2 (`review-reproduction.log:1`). |
| C3 Change | NEEDS-HUMAN | Confirm the path-by-path prior-art search covered merged and closed/rejected work before carrying forward the no-duplicate conclusion — the brief records the result, but the one-commit target has no remote or historical refs to substantiate it (`brief.md:119`). |
| C4 Verification (red→green) | PASS | With real Beancount, the same 503 bundle tests yielded 498 failures on base source and 503 passes with the patch. Frozen CI reports 1,244 passes and the test environment reports 1,264 collected (`review-red.log:14680`, `review-green.log:8`, `gate-logs/C4-ci.log:78`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Preserve correction and balance-conflict holds when nesting exceeds the parser limit — `propose` rejected both synthetic files with nothing staged but lost both holds, leaving later processing without the required warning (`src/autobook/pipeline/statement_source.py:768`, `review-observations.log:4`, `review-observations.log:7`). |
| T1 Structure | PASS | The ledger reader, admission decision, and SQLite commit have distinct ownership, so transaction rollback does not depend on parser code or a ledger write (`src/autobook/cli.py:319`, `src/autobook/pipeline/admission.py:211`, `src/autobook/staging.py:232`). |
| T2 Shape | PASS | The threat model now identifies the store and admission as shipped, and the changed security-sensitive paths match the frozen touch check. Its hold-scan guarantee still needs the C5 correction (`.oss-scanner/threat_model.md:50`, `.oss-scanner/threat_model.md:124`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | The change introduces no package dependency, and SQLite reconciliation uses exact integer totals even when the sum exceeds a stored amount's range (`src/autobook/staging.py:287`, `tests/test_admission.py:1685`, `gate-logs/C4-ci.log:89`). |
| T4 Contribution | N/A | The contribution artifacts are absent by design at Check. The substantive artifact audit reruns at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Preserve actual trailing line breaks and indentation in unclosed `NAME` and `MEMO` values, and test without the fixture's extra newline — otherwise equivalent inputs stage different raw text for normalisation (`src/autobook/pipeline/statement_source.py:757`, `tests/test_ofx.py:120`, `review-observations.log:1`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm the previously agreed interim intake policy still fits sign-off — overlap, out-of-order and periodless files are rejected and must be handed over again, with no automatic retry until the follow-on work (`brief.md:7`, `brief.md:19`, `docs/design/architecture/05-building-block-view.md:397`). |

**Reproduced findings**

- C5. With a single wrapper, an intact correction record and, separately, a readable closing balance that disagreed with a previously admitted same-day balance produced `cash_correction` and `balance_conflict` holds. At 45 wrappers the same inputs still exited 7 and staged nothing, but neither recorded its hold. The depth limit should still bound parsing. The hold scan needs to recover the intact facts without admitting the file (`src/autobook/pipeline/statement_source.py:768`, `docs/design/proposals/draft/0005-beancount-ledger.md:700`, `review-observations.log:4`).
- T5. Both files exited 0. Closed leaves kept a terminal CRLF followed by a tab in `NAME` and a CRLF followed by two spaces in `MEMO`. Placing the next tag immediately after those same bytes in unclosed leaves dropped both suffixes. The existing comparison supplies an extra layout newline, so it misses this case (`src/autobook/pipeline/statement_source.py:764`, `tests/test_ofx.py:95`, `review-observations.log:1`).

**Verification scope.** The reverse patch check matched the supplied target. I used its exported base source and the patched tests for red, then the applied target for green. Pinned Ruff, production mypy, docs checks, spelling and licence unit tests passed locally. The sandbox denied unrelated Paperless loopback sockets and Docker, and lacked Fava for the full CI/type rerun. The frozen logs show the full CI outcome and container collection, not container test execution (`review-full.log:20`, `gate-logs/C4-ci.log:108`, `gate-logs/C4-testenv-collect.log:41`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — issue_160 (ofx-parser-and-admission-core), round 7

Scope: the iteration-6 carry-forward (malformed closing tags, NAME/MEMO kept exactly, `--producer` not UTF-8, threat model), plus a fresh attempt at the whole-or-nothing invariant. All `path:line` references are to `$PDCA_TARGET`, which has the patch applied. `beancount` and `pytest` are not installed here, so I could not run `propose` end to end. Instead I ran `autobook.pipeline.statement_source` directly with `python3 -I`, since it uses only the standard library, together with the bundle's own `ofx_builder`. I judged the CLI and store paths by reading the code. The frozen `gate-logs/` cover the gated legs.

## Refutation attempts (none succeeded)

- **Malformed closing tags (C5, carry-forward 1)**, `src/autobook/pipeline/statement_source.py:641-644`, `:648-657`, `:673-679`. I tried 28 mutations of a well-formed file:
  - `</MEMO/>`, `</STMTTRN />`, `</MEMO/\n>`, `</OFX/>`, `</BANKTRANLIST/>`, `</LEDGERBAL/>`;
  - `</MEMO x>`, `</ MEMO>`, `</>`, a doubled `</MEMO>`, `</FOO>` with nothing open;
  - `<NAME>…</FITID>`, `<FOO>x</FOO/>` (an element of no profile, through the leaf-pair lookahead), `<FOO>\n<BAR>y</BAR>\n</FOO/>`;
  - `</MEMO\x00>`, `</MEMO >`, `</MEMO\x0c>`, `<MEMO\x0b>`, `<MEMO/>text`, `<![CDATA[…]]>`.

  Every one is refused with "does not parse as OFX", and the scan still keeps the closing balance. `</MEMO \n>` is the only variant accepted, and it is valid SGML. `<`, when followed by `>`, a digit, a space or `=`, stays text. That matches the profile rule the brief carried forward (iteration 5, item 2). Could not refute.
- **NAME/MEMO kept exactly (T5, carry-forward 2)**, `statement_source.py:757-766` (`_value`, `_LAYOUT` at `:155`), `:1021-1023`.
  - I compared closed and unclosed reads for 15 endings: space, NBSP, tab, leading space, CR LF inside the value, `"abc  \n"`, U+2028, U+3000, FF, VT, U+0085, NBSP only, and spaces only. All read the same.
  - An unclosed leaf loses exactly one line break and its `[ \t]` indent. An NBSP indent is kept (`x \n ` stays as written).
  - Nothing downstream trims. The only `.strip()` in `admission.py` or `staging.py` is on schema SQL (`staging.py:208`), and `staging.py:408-409` stores `line.name` and `line.memo` as read.

  The remaining difference: `<MEMO>abc\n  <NAME>` reads `abc`, while `<MEMO>abc\n  </MEMO>` reads `abc\n  `. That is SGML's own ambiguity, not a defect. The `test_ofx.py:95-105` test now asserts exact equality in both forms. Could not refute.
- **`--producer` not UTF-8 (carry-forward 3)**, `src/autobook/cli.py:221-245`. `_utf8` catches lone surrogates from `os.fsdecode` before anything is stored. The error says `--producer N is not UTF-8` (position only) and exits 2 through `_propose` (`cli.py:287-291`), so there is no traceback. The check comes after the names-no-FILE and repeat checks, and those messages also name only positions. A valid non-ASCII producer is still stored (`tests/test_admission.py:1977-1984`). Could not refute.
- **Threat model (carry-forward 4)**, `.oss-scanner/threat_model.md:47-64`. "Designed only / stub" for the store, `statement_source` and `admission` is replaced with what is built. The text matches the code: 0700/0600, refusal of another owner (`staging.py:184-190`) and of another schema version, and one `BEGIN IMMEDIATE` (`staging.py:217-230`). Could not refute.
- **Structural fuzzing of the whole-or-nothing invariant**, `statement_source.py:620-671`. 16,000 random insertions of 1 to 3 snippets (records, closing tags, correction markers, balance and list aggregates, `CURRENCY`/`CURSYM`, unknown elements, comments, stray text), at tag boundaries, in closed and unclosed files.
  - No accepted file ever had fewer parsed lines than `<STMTTRN>` start tags, lost a correction marker, or dropped its one `LEDGERBAL`.
  - A second run (6,000 mutants, 843 accepted) changed line data only where text went into a value: a `TRNAMT`/`DTPOSTED` that no longer parses, which `_content` rejects at `admission.py:460-466`, or a NAME/MEMO/FITID whose text was edited. No record was dropped or merged.
- **D4 single transaction**, `cli.py:305-314` and `staging.py:217-230`. The ledger load, a plugin's `SystemExit`, `KeyboardInterrupt` and `sqlite3.Error` all happen inside `store.transaction()` and roll back. The report goes out only after the commit. I found no path that commits per file.
- **Red→green evidence**, `gate-logs/C4-verify.log:10-18`, `:57766-57768`. Green: 503 passed. Red: 498 of 503 failed. The 5 tests that pass in the red leg are the last 5 in run order, which suggests `tests/test_skeleton.py`; I did not confirm their names, because the log shows only failure names. There are no setup or collection errors, so the inside-the-function-body imports hold.

  This is not a refutation, only a limit of the evidence: the red leg reverts all production code to the stubs. It shows the suite fails against the stubs, not that each iteration-6 regression test would fail against the iteration-6 code. My direct parser probes above fill that gap for carry-forward items 1 and 2. Items 3 and 4 I checked by reading the code (`cli.py:221-245`; `threat_model.md:47-64`), not by running them.

## Verdict

I tried to refute the four iteration-6 fixes and the whole-or-nothing invariant, by mutation, fuzzing and code reading, and could not. I raise no NEEDS-HUMAN item. My verdict on the end-to-end `propose` paths is based on reading the code, because `beancount` is not installed here. That is only a toolchain limit, the gated C4 legs ran them green, and it is not a doubt about the fix.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Advisory security review — ofx-parser-and-admission-core (#160)

**Attacker-reachable inputs this diff touches:** OFX file contents (threat model, *Where untrusted input enters* item 1: header rows, markup, NAME/MEMO, amounts, dates, balances, account identity, correction markers), the FITID (item 3), and the driver's producer string and original checksums on `--producer` / `--originals-from -` (item 2). The configuration (`config.py`) and the ledger's `coa` are trusted inputs. This diff writes only to the staging store. No ledger writer, review file or model adapter is built yet.

## Findings

- NEEDS-HUMAN [human] — **Low** · `src/autobook/pipeline/statement_source.py:278` (`_REQUIRED`), `:921-945` (`_header`), `:915-918` (`_body`). **Input:** the OFX header. The driver or converter controls it, and so does the counterparty, because NAME/MEMO bytes are its text. **What goes wrong:** the header check reads only `OFXHEADER`, `DATA` and `VERSION`. A file whose header says `ENCODING:USASCII` / `CHARSET:1252` is still accepted, and its body is decoded as UTF-8. If the bytes are not valid UTF-8, the file is refused, so it fails closed. If they happen to be valid UTF-8, the file is admitted with NAME and MEMO (and any non-ASCII FITID) silently decoded differently from what the file says. That breaks "the memo must arrive unmodified" (item 1) for text Autobook itself decoded wrongly. Amounts and dates are ASCII-only, so they are not affected. **Shown by** (synthetic, run against the patched tree): a header of `OFXHEADER:100 / DATA:OFXSGML / VERSION:102 / ENCODING:USASCII / CHARSET:1252` and `<NAME>CAF\xc3\xa9 SYNTH</NAME>` is admitted with name `'CAFé SYNTH'`, but the declared cp1252 meaning is `'CAFÃ© SYNTH'`. No test covers a declared non-UTF-8 charset (`tests/test_ofx.py` has no `CHARSET`/`ENCODING` case). §4.6 rule 1 does not say which `ENCODING`/`CHARSET` values the profile accepts. Someone has to decide that: refuse anything but `ENCODING:UTF-8` (and `USASCII` with `CHARSET:NONE`), or decode by the declared charset. The parser should not keep ignoring the declaration.

- NEEDS-HUMAN [impl] — **Low** (resource use out of proportion, while the staging write lock is held) · `src/autobook/pipeline/admission.py:289-290` (`_scan`). **Input:** OFX file contents (the driver hands over the file, and a hostile or broken converter controls how many statements it holds). **What goes wrong:** the hold scan calls `store.admitted(source)` once for every distinct scanned statement. Each call is an SQL query that rebuilds every admitted `StatementRow` of the source. So one refused file of K statements costs K × A row builds, where A is the source's admitted history, and all of it runs inside the call's `BEGIN IMMEDIATE` (`cli.py` `_admit`). Meanwhile any other `propose` is refused after the 5 s busy timeout. **Shown by** (synthetic, patched tree): a 4 MB file of 20,000 `STMTRS` aggregates for one configured identity, each with a distinct `LEDGERBAL` dated on an admitted closing day. Against 60 admitted statements it takes 3.2 s; against 240 (20 years of monthly statements) it takes 10.8 s. Time grows linearly with history for the same file. It ends correctly: the file is rejected and the hold is recorded once. **Fix:** read each source's admitted rows once per `_judge` (or once per call, then update after each admission) and reuse them across scanned items. Add a test that a many-statement file's scan does not query staging once per statement.

## What I checked and found no finding

- **Money:** amounts are parsed only through `_AMOUNT` (ASCII digits, at most 100 digits each) → `Decimal(str)`. Whole cents are decided in a context wide enough to hold every digit, with `Inexact`/`Rounded` trapped. No float, the range is limited to SQLite int64, and `staged_sum` adds in Python with no overflow. There is no path from file text to a float.
- **Admitted whole or not at all:** `_judge` raises `_Reject` before `store.admit` for every reason. `store.admit` writes the statement row and all its lines in one go, inside the call's single transaction. An unexpected `sqlite3.Error` rolls back the whole call (exit 2, "nothing was recorded"). A rejection never stages a line, and rejections are re-judged on the next handover. Only an `admitted` row is skipped on its checksum (`admission.py:152-155`).
- **Double staging:** D1 overlap (any shared covered day per source), plus the `staged_keys` look-up across both key kinds, run before insert. The `proposals` primary key `(source_account, line_key)` is the backstop. Bank-ID missing and duplicate checks are in place. Copies of one file in a call share one decision.
- **Correction markers and holds:** a marker inside malformed markup still marks its record (`_malformed`). A refused, truncated or multi-statement file is still scanned. Holds are recorded before the rejection.
- **Parser DoS:** markup, layout, entity and date regexes are linear. Nesting is capped at 40 with no recursion. An unended comment is found once. Entities are limited to 7 decimal / 6 hex digits, and surrogates and NUL are left undecoded. Memory stays proportional to the file (only one statement is kept as a tree).
- **Privacy / leakage:** stderr and `--json` carry only positions, fixed reasons and the OFX checksum. Usage errors name positions, never a checksum, producer, path or value. `OSError` messages use `strerror` only. Config errors never quote values. Staging is 0700/0600, the owner is checked, and the schema version is checked. The raw memo, name and identity stay in private staging (by design, proposal 0005 §11). No model adapter or network is touched.
- **Boundary:** `statement_source`, `admission`, `staging` and `config` import only the standard library and `autobook` modules. The ledger is reached via `reader` and the `coa` contract, and no program is started.
- **Tests:** `tests/test_ofx.py` / `tests/test_admission.py` cover the hostile cases: hidden markers, malformed tags, non-UTF-8 bytes, truncation, out-of-range and fractional amounts, Unicode digits, large junk files. All gates are green (`C4-ci`, `C4-verify` red pre-fix 498/503 → green, `C4-testenv-collect`). T2 shows the threat model was updated alongside the code.

Both reproducers were run against the patched tree with synthetic data only.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C3 Change — Confirm the path-by-path prior-art search covered merged and closed/rejected work before carrying forward the no-duplicate conclusion — the brief records the result, but the one-commit target has no remote or historical refs to substantiate it (`brief.md:119`).
- [ ] C5 Causal adequacy — Preserve correction and balance-conflict holds when nesting exceeds the parser limit — `propose` rejected both synthetic files with nothing staged but lost both holds, leaving later processing without the required warning (`src/autobook/pipeline/statement_source.py:768`, `review-observations.log:4`, `review-observations.log:7`).
- [ ] T5 Judgment — Preserve actual trailing line breaks and indentation in unclosed `NAME` and `MEMO` values, and test without the fixture's extra newline — otherwise equivalent inputs stage different raw text for normalisation (`src/autobook/pipeline/statement_source.py:757`, `tests/test_ofx.py:120`, `review-observations.log:1`).
- [ ] Validation — fitness-to-purpose — Confirm the previously agreed interim intake policy still fits sign-off — overlap, out-of-order and periodless files are rejected and must be handed over again, with no automatic retry until the follow-on work (`brief.md:7`, `brief.md:19`, `docs/design/architecture/05-building-block-view.md:397`).
- [ ] **Low** · `src/autobook/pipeline/statement_source.py:278` (`_REQUIRED`), `:921-945` (`_header`), `:915-918` (`_body`). **Input:** the OFX header. The driver or converter controls it, and so does the counterparty, because NAME/MEMO bytes are its text. **What goes wrong:** the header check reads only `OFXHEADER`, `DATA` and `VERSION`. A file whose header says `ENCODING:USASCII` / `CHARSET:1252` is still accepted, and its body is decoded as UTF-8. If the bytes are not valid UTF-8, the file is refused, so it fails closed. If they happen to be valid UTF-8, the file is admitted with NAME and MEMO (and any non-ASCII FITID) silently decoded differently from what the file says. That breaks "the memo must arrive unmodified" (item 1) for text Autobook itself decoded wrongly. Amounts and dates are ASCII-only, so they are not affected. **Shown by** (synthetic, run against the patched tree): a header of `OFXHEADER:100 / DATA:OFXSGML / VERSION:102 / ENCODING:USASCII / CHARSET:1252` and `<NAME>CAF\xc3\xa9 SYNTH</NAME>` is admitted with name `'CAFé SYNTH'`, but the declared cp1252 meaning is `'CAFÃ© SYNTH'`. No test covers a declared non-UTF-8 charset (`tests/test_ofx.py` has no `CHARSET`/`ENCODING` case). §4.6 rule 1 does not say which `ENCODING`/`CHARSET` values the profile accepts. Someone has to decide that: refuse anything but `ENCODING:UTF-8` (and `USASCII` with `CHARSET:NONE`), or decode by the declared charset. The parser should not keep ignoring the declaration.
- [ ] **Low** (resource use out of proportion, while the staging write lock is held) · `src/autobook/pipeline/admission.py:289-290` (`_scan`). **Input:** OFX file contents (the driver hands over the file, and a hostile or broken converter controls how many statements it holds). **What goes wrong:** the hold scan calls `store.admitted(source)` once for every distinct scanned statement. Each call is an SQL query that rebuilds every admitted `StatementRow` of the source. So one refused file of K statements costs K × A row builds, where A is the source's admitted history, and all of it runs inside the call's `BEGIN IMMEDIATE` (`cli.py` `_admit`). Meanwhile any other `propose` is refused after the 5 s busy timeout. **Shown by** (synthetic, patched tree): a 4 MB file of 20,000 `STMTRS` aggregates for one configured identity, each with a distinct `LEDGERBAL` dated on an admitted closing day. Against 60 admitted statements it takes 3.2 s; against 240 (20 years of monthly statements) it takes 10.8 s. Time grows linearly with history for the same file. It ends correctly: the file is rejected and the hold is recorded once. **Fix:** read each source's admitted rows once per `_judge` (or once per call, then update after each admission) and reuse them across scanned items. Add a test that a many-statement file's scan does not query staging once per statement.
- [ ] **I could not check the thread: there is no `notes.json` and no `sources/` directory in the bundle.** My cwd holds only `brief.md`, `dependency-state.json` and `.claude/`. So I could not confirm the "Decisions taken at Plan (human, 2026-12-06), binding" (D1, D3, D4, D5, split boundary) against any tracker comment. The decisions are also numbered D1, D3, D4, D5, with **no D2**. Either a decision was dropped from the brief or the numbering is a leftover. The human should confirm which before sign-off, because Do treats every D-item as binding.
- [ ] **D1 is both in scope and out of scope.**
- [ ] **D3 lists "a memo-format change stays rejected (#31)" (line 13), but no rejection reason in criterion §2 covers it.** The §2 list (lines 37-50) has no memo-format reason. One of two things is true:
- [ ] **The prerequisite has not landed.** `dependency-state.json` gives `"145": {"declared": "Depends on", "exists": true, "state": "PLANNED"}`. The target is still `Ralphovi/autobook @ main`. The ordering note (line 120) says this bundle "Builds after #145 … both edit `.oss-scanner/threat_model.md`" and that the security review "is graded against the rewritten model". If Do starts on `main` before #145 merges, you get one of two outcomes:
- [ ] **D4's atomicity promise has no test.** D4 (line 17) and the invariant (line 72: "the single store transaction") rest on one `BEGIN IMMEDIATE` … one commit per call. No assertion in §1-§6 exercises it. For example: no test makes a call fail midway (an exception after the first file's admission, or a ledger-load error after the store opens) and then checks that every table is unchanged. As written, Do could commit per file and every listed test would still pass. Add one red→green case for this, or drop the transaction claim from the invariant's self-test.
- [ ] **The scope is not one logical fix.** It covers a parser, a new `config.py` schema, a new SQLite store, around 30 rejection reasons, a new CLI subcommand with a driver protocol (`--producer`, `--originals-from -`), and doc rewrites. The doc rewrites span 5 ch.5 sections (`:24-30`, `:151-205`, `:207-291`, `:1000-1096`, `:1239-1341`), 10 proposal anchors with new *Open questions* entries, AGENTS.md, the threat model and `test_skeleton.py`. That is already the post-split child 1 at difficulty "high". The doc rewrites are the clearest "same PR" add-on: reviewers have to check prose for ~10 deferred decisions as well as the code. Consider moving the 0005 *Open questions*/D3 recording into a follow-up doc bundle, or confirm explicitly at sign-off that this size is accepted.
- [ ] **The red leg depends on the exit-code numbering.** `cli.py:34-38` says the 3–7 numbering "is fixed when the first command that returns 3 to 7 lands". This brief introduces exit 7 for rejections and keeps ledger-load errors at 2 "provisional, like `export`, until #38" (line 91). The brief cites §4.3 for 7, which is fine. But the `cli.py:34-38` comment will become stale unless Do updates it. That small, needed edit isn't listed in scope, so Check could flag it either way. Name it in scope.
- [ ] size backstop — this slice is behaving oversized: patch is 328 KB (threshold 100 KB); 6 round(s) already spent (threshold 2). Recommend answering `iterate-plan` at sign-off and authoring the split in the re-plan (`pdca split`), rather than `iterate-do`: a slice that is too big yields implementation-shaped findings every round, and splitting authors briefs, which is Plan's beat.

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass (stub oracles).
- Unproven / needs manual run: anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: iterated-to-Do
- Iteration delta (if iterating): Human chose iterate-do (round 8): rebuild this slice, do not re-split; the size backstop does not apply (production src/ diff ~129 KB, under the human's 150 KB production-code threshold; tests and docs don't count). Fix these four attempt-7 findings, each with a red->green regression test through `propose`: 1. Holds survive the nesting limit (C5): when nesting exceeds the parser's depth limit (statement_source.py:768), the file stays rejected (exit 7, nothing staged) and the depth limit still bounds parsing, but the hold scan must still recover intact facts: an intact correction record records a `cash_correction` hold and a readable closing balance that conflicts with an admitted same-day balance records a `balance_conflict` hold. Test: 45 wrappers around each case -> exit 7, hold recorded. 2. Unclosed NAME/MEMO keep their text exactly (T5): an unclosed leaf must not drop a real trailing line break plus indentation (e.g. CRLF+tab in NAME, CRLF+two spaces in MEMO) when the next tag follows immediately after those bytes (statement_source.py:757-766 `_value`/`_LAYOUT`). Closed and unclosed forms of the same bytes must stage the same text. Fix the test (tests/test_ofx.py:95-120) so it does not rely on the fixture's extra layout newline. 3. Declared encoding is not ignored (security, Low): the header check (statement_source.py:278 `_REQUIRED`, `_header` :921-945, `_body` :915-918) must not silently decode as UTF-8 a file whose header declares another charset. Fail closed: accept only `ENCODING:UTF-8`, or `ENCODING:USASCII` with `CHARSET:NONE` (or no ENCODING/CHARSET); refuse any other declared ENCODING/CHARSET with a fixed reason (exit 7, nothing staged), keeping the hold scan as for other header refusals. Record the rule in §4.6 rule 1 / ch.5. Test: `ENCODING:USASCII`/`CHARSET:1252` with valid-UTF-8 non-ASCII NAME -> rejected. 4. Hold-scan cost (security, Low): `_scan` (admission.py:289-290) must not call `store.admitted(source)` once per scanned statement. Read each source's admitted rows once per `_judge` (or once per call, updated after each admission) and reuse them. Test that a many-statement file's scan queries staging a bounded number of times, not once per statement. Previously decided and unchanged: Validation / fitness-to-purpose (interim fail-closed rejections accepted until #161/#31), the Plan-advisory items answered by the brief revision (brief.md:121), and the C3 prior-art confirmation.
- By / date: Eduard Ralph / 2026-12-06

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 7 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
