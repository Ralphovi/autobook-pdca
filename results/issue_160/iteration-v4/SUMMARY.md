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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (339 of 344 failed), green with it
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

# Advisory review — NOT COMPLETED

The reviewer did not produce a verdict table (reviewer leaf failed: Command '['systemd-run', '--user', '--scope', '--quiet', '--collect', '--property', 'MemoryMax=16G', '--property', 'MemorySwapMax=0', '--property', 'ManagedOOMMemoryPressure=kill', '--', 'codex', 'exec', '--sandbox', 'workspace-write', '--skip-git-repo-check', '-c', 'model_reasoning_effort=high', '--json']' returned non-zero exit status 1.).

<!-- pdca:leaf-status human-empty -->

Failure class: **substantive — needs a human.** The leaf ran but did not yield a usable verdict; do not assume an infra blip. See `check-review.error.log` in this bundle for the captured error.

- NEEDS-HUMAN — re-run the Check reviewer; this bundle has no advisory review and must not be accepted until one exists.

### Advisory — adversary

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

### Advisory — security-review

# Security review (advisory) — issue_160, ofx-parser-and-admission-core

**Attacker-reachable inputs this diff touches:** OFX file contents (threat model, untrusted input 1: memo, name, amounts, dates, account IDs and element structure, written by the converter and counterparties), the producer string and the original checksum (input 2: `--producer`, `--originals-from -` on standard input), and the FITID (input 3). The configuration and the ledger are trusted (threat model *Trusted*).

## Findings

- NEEDS-HUMAN [impl] — **High** (threat-model scale: "a rejected statement's correction marker or conflicting closing balance raises no hold, whatever reason it was rejected for"). `src/autobook/pipeline/statement_source.py:806-812` and `:820-843`, reached from `src/autobook/pipeline/admission.py:209`. **Input:** the OFX header rows, which the converter or driver controls. A converter update that writes another header version is an *Accident*-class cause. **What goes wrong:** `_body` calls `_header` before the body is parsed. Any header refusal raises `Refused(HEADER)`, or `Refused(NOT_OFX)` for a stray header row, with `scanned=()`. The body is never scanned, so a fully readable SGML body that holds a `CORRECTFITID`/`CORRECTACTION` record, or a `LEDGERBAL` that conflicts with an admitted statement's, is rejected with **no `cash_correction` or `balance_conflict` hold**. 0005 §5 (*Cash-statement corrections are rejected*) requires the marker check "in every intact record of a file rejected for another reason". The iteration-3 human ruling extended the scan to files that "do not parse", and the patch's own threat-model bullet promises the same (`.oss-scanner/threat_model.md:104-106`, "broken by a syntax error … still has its intact records and balances scanned"). A header refusal is the one parse-level refusal left out. **Reproducer (synthetic, run against the patched tree):** take the builder's bank statement with one `<STMTTRN>` that carries `<CORRECTFITID>F0<CORRECTACTION>DELETE` and a `<LEDGERBAL>`. Under the `VERSION:102` header, `read_statements` parses it and `scan()` reports `markers=True` with 1 closing. With the header changed to `VERSION:103` or `VERSION:151`, or with `DATA:OFXSGML` dropped, it is `refused: unsupported OFX header | scanned: ()`. With an extra header row `X`, it is `refused: does not parse as OFX | scanned: ()`. Through `propose`, the file is rejected (exit 7) and `correction_holds` stays empty. **Gap in the tests:** `tests/test_admission.py:416` covers the `VERSION:103` rejection only with a marker-free `jan()`, so it asserts the reason but no hold. **Fix direction:** for a refused SGML header (not an XML/OFX 2.x one), still run the body parse for the scan, then refuse with the header reason. Add one red→green test through `propose` that asserts the `cash_correction` hold and one that asserts the `balance_conflict` hold. Whether an OFX 2.x (XML) body must also be scanned is a profile question, not this finding: the parser cannot read XML, so "readable" plausibly excludes it.

## Checked, no finding

- **Memo, name and IDs to standard error, `--json` or stored reasons.** Every reason is a constant (`admission.py:58-88`, `statement_source.py:80-84`). The stderr line is `file N: rejected: <reason> (<positions>)` (`cli.py`, `_admit`), and `--json` carries only position, checksum, status and reason. `_Usage` texts name record positions and never the checksum or the path. Config errors never quote a value (`config.py:223-227`). `tests/test_admission.py:1658` plants marker values in memo, name, ACCTID, BANKID, amount and path and asserts that none appears. Ledger-load errors still print the reader's own words, as `export` already does; that is the user's trusted ledger and is not new exposure.
- **Money.** No float anywhere in the diff, the builder included (amounts are strings). `_cents` (`statement_source.py:868-890`) rejects exponents by regex, decides whole cents at exact precision with `Inexact`/`Rounded` trapped, and range-checks against the signed 64-bit limits. `staged_sum` sums in Python (`staging.py:286-301`).
- **Whole-or-nothing and staging writes.** One `BEGIN IMMEDIATE`/`COMMIT` per call, with rollback on any exception (`staging.py:231-244`). A statement row and its lines are written together in `Store.admit` only after `_statement` returns. Every rejection path is a `_Reject` and stages nothing. An unclosed record never reaches `_statement` silently: `close()` (`statement_source.py:713-730`) flags a skipped open aggregate as a syntax error.
- **Structural forgery (repeated, nested or case-folded elements).** `_ONCE`/`_PLACE`/`upper()` refuse a second `TRNAMT`/`BANKTRANLIST`/`LEDGERBAL`, a record outside `BANKTRANLIST`, `<stmttrn>`, and a `CURRENCY` without `CURSYM`. The card issuer comes only from the sign-on path (`_SIGNON`, `:698-701`).
- **Resource use from a statement file.** I ran synthetic pathological bodies (about 0.4–2.7 MB each): 200k unclosed `<A`, nesting at the 40-deep cap, 20k distinct statements, 40k account aggregates, 40k `LEDGERBAL`s in one statement, and 200k mismatched closing tags. Each finished in ≤1.2 s with peak memory ≤5.7× the input for refused files. A valid file with 40k lines peaked at about 12×, which is proportional because it is kept as a tree. Nothing was quadratic, and depth is capped at 40, so there is no recursion (`statement_source.py:138`).
- **Duplicate booking via FITID.** For a bank-ID source, a missing or repeated FITID in a statement rejects it (`admission.py:551-556`), and an FITID already staged, including one from earlier in the same call, rejects it (`:572-575`). Synthesised keys are `checksum:ordinal` (`:650`).
- **Producer and original checksum.** Used only for equality: a reject on same source + `CURDEF` + a different OFX checksum (`staging.py:265-272`), and "one file, two producers/originals". An admitted file is skipped on its own SHA-256 before either is read (`admission.py:148-152`). Paths are compared as raw bytes (`cli.py`, `_handover`/`_originals`).
- **Store privacy.** Directory 0700, file created `O_EXCL` 0600, owner and mode checked, schema version checked (`staging.py:158-219`), with tests at `tests/test_admission.py:1686-1732`. One residual, not raised: the checks use `stat()` on the path rather than the opened descriptor, which matters only if `XDG_DATA_HOME` points into a directory other users can write. That is a user misconfiguration (Low).
- **Boundary.** No `beancount`, `ofxstatement` or `gnucash` import and no subprocess in the new modules. The ledger is reached only through `reader.read` → `coa`.
- **Fixtures.** The builder and tests use synthetic placeholder IDs and memos only. No IBAN-shaped or real data was found.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] leaf produced no usable verdict (needs a human) — re-run the Check reviewer; this bundle has no advisory review and must not be accepted until one exists.
- [ ] **A file refused for its header gets no hold scan.** See `src/autobook/pipeline/statement_source.py:806-812` and `:842-843`. `_body` raises `Refused(OFX2)` or `Refused(HEADER)` before `_Parse` runs, so `scanned` is `()` and `admission._scan` (`admission.py:209-210`) records nothing.
- [ ] **A ledger plugin's output can corrupt `propose --json` on standard output.** See `src/autobook/cli.py:300` and `:308`. `_admit` loads the ledger through `_read_ledger`, which only moves `sys.stdout` aside (`cli.py:333`). It does not use `_stdout_kept` (`cli.py:182`), which `export` uses to stop exactly this.
- [ ] **Non-ASCII digits are accepted in amounts and dates.** `_AMOUNT` and `_DATE` use `\d`, which in a `str` pattern matches any Unicode decimal digit (`statement_source.py:129-132`).
- [ ] **A non-money `BALLIST` entry rejects the whole statement.** `_statement` reads every `BAL` `VALUE` as a money balance in `CURDEF`, whatever its `BALTYPE` (`statement_source.py:973`, `admission.py:460-463`).
- [ ] **High** (threat-model scale: "a rejected statement's correction marker or conflicting closing balance raises no hold, whatever reason it was rejected for"). `src/autobook/pipeline/statement_source.py:806-812` and `:820-843`, reached from `src/autobook/pipeline/admission.py:209`. **Input:** the OFX header rows, which the converter or driver controls. A converter update that writes another header version is an *Accident*-class cause. **What goes wrong:** `_body` calls `_header` before the body is parsed. Any header refusal raises `Refused(HEADER)`, or `Refused(NOT_OFX)` for a stray header row, with `scanned=()`. The body is never scanned, so a fully readable SGML body that holds a `CORRECTFITID`/`CORRECTACTION` record, or a `LEDGERBAL` that conflicts with an admitted statement's, is rejected with **no `cash_correction` or `balance_conflict` hold**. 0005 §5 (*Cash-statement corrections are rejected*) requires the marker check "in every intact record of a file rejected for another reason". The iteration-3 human ruling extended the scan to files that "do not parse", and the patch's own threat-model bullet promises the same (`.oss-scanner/threat_model.md:104-106`, "broken by a syntax error … still has its intact records and balances scanned"). A header refusal is the one parse-level refusal left out. **Reproducer (synthetic, run against the patched tree):** take the builder's bank statement with one `<STMTTRN>` that carries `<CORRECTFITID>F0<CORRECTACTION>DELETE` and a `<LEDGERBAL>`. Under the `VERSION:102` header, `read_statements` parses it and `scan()` reports `markers=True` with 1 closing. With the header changed to `VERSION:103` or `VERSION:151`, or with `DATA:OFXSGML` dropped, it is `refused: unsupported OFX header | scanned: ()`. With an extra header row `X`, it is `refused: does not parse as OFX | scanned: ()`. Through `propose`, the file is rejected (exit 7) and `correction_holds` stays empty. **Gap in the tests:** `tests/test_admission.py:416` covers the `VERSION:103` rejection only with a marker-free `jan()`, so it asserts the reason but no hold. **Fix direction:** for a refused SGML header (not an XML/OFX 2.x one), still run the body parse for the scan, then refuse with the header reason. Add one red→green test through `propose` that asserts the `cash_correction` hold and one that asserts the `balance_conflict` hold. Whether an OFX 2.x (XML) body must also be scanned is a profile question, not this finding: the parser cannot read XML, so "readable" plausibly excludes it.
- [x] **I could not check the thread: there is no `notes.json` and no `sources/` directory in the bundle.** My cwd holds only `brief.md`, `dependency-state.json` and `.claude/`. So I could not confirm the "Decisions taken at Plan (human, 2026-12-06), binding" (D1, D3, D4, D5, split boundary) against any tracker comment. The decisions are also numbered D1, D3, D4, D5, with **no D2**. Either a decision was dropped from the brief or the numbering is a leftover. The human should confirm which before sign-off, because Do treats every D-item as binding.
- [x] **D1 is both in scope and out of scope.**
- [x] **D3 lists "a memo-format change stays rejected (#31)" (line 13), but no rejection reason in criterion §2 covers it.** The §2 list (lines 37-50) has no memo-format reason. One of two things is true:
- [x] **The prerequisite has not landed.** `dependency-state.json` gives `"145": {"declared": "Depends on", "exists": true, "state": "PLANNED"}`. The target is still `Ralphovi/autobook @ main`. The ordering note (line 120) says this bundle "Builds after #145 … both edit `.oss-scanner/threat_model.md`" and that the security review "is graded against the rewritten model". If Do starts on `main` before #145 merges, you get one of two outcomes:
- [x] **D4's atomicity promise has no test.** D4 (line 17) and the invariant (line 72: "the single store transaction") rest on one `BEGIN IMMEDIATE` … one commit per call. No assertion in §1-§6 exercises it. For example: no test makes a call fail midway (an exception after the first file's admission, or a ledger-load error after the store opens) and then checks that every table is unchanged. As written, Do could commit per file and every listed test would still pass. Add one red→green case for this, or drop the transaction claim from the invariant's self-test.
- [x] **The scope is not one logical fix.** It covers a parser, a new `config.py` schema, a new SQLite store, around 30 rejection reasons, a new CLI subcommand with a driver protocol (`--producer`, `--originals-from -`), and doc rewrites. The doc rewrites span 5 ch.5 sections (`:24-30`, `:151-205`, `:207-291`, `:1000-1096`, `:1239-1341`), 10 proposal anchors with new *Open questions* entries, AGENTS.md, the threat model and `test_skeleton.py`. That is already the post-split child 1 at difficulty "high". The doc rewrites are the clearest "same PR" add-on: reviewers have to check prose for ~10 deferred decisions as well as the code. Consider moving the 0005 *Open questions*/D3 recording into a follow-up doc bundle, or confirm explicitly at sign-off that this size is accepted.
- [x] **The red leg depends on the exit-code numbering.** `cli.py:34-38` says the 3–7 numbering "is fixed when the first command that returns 3 to 7 lands". This brief introduces exit 7 for rejections and keeps ledger-load errors at 2 "provisional, like `export`, until #38" (line 91). The brief cites §4.3 for 7, which is fine. But the `cli.py:34-38` comment will become stale unless Do updates it. That small, needed edit isn't listed in scope, so Check could flag it either way. Name it in scope.
- [x] size backstop — this slice is behaving oversized: patch is 264 KB (threshold 100 KB); 3 round(s) already spent (threshold 2). Recommend answering `iterate-plan` at sign-off and authoring the split in the re-plan (`pdca split`), rather than `iterate-do`: a slice that is too big yields implementation-shaped findings every round, and splitting authors briefs, which is Plan's beat.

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
- Iteration delta (if iterating): Human chose iterate-do. The size backstop does not apply: production code (src/) is ~117 KB of diff, under the human's 150 KB production-code threshold; tests and docs don't count. Rebuild this slice, do not re-split. Fix the attempt-4 findings, each with a red->green test through `propose`: 1. Header refusal must still run the hold scan. When an SGML file is refused for its header (VERSION other than 102, DATA:OFXSGML missing, a stray header row -> NOT_OFX), still parse the body for the scan, then refuse with the header reason. statement_source.py:806-812, :820-843; admission.py:209. Tests: a VERSION:103 file with a CORRECTFITID/CORRECTACTION record must record a `cash_correction` hold; one with a conflicting LEDGERBAL must record a `balance_conflict` hold. An OFX 2.x (XML) body need not be scanned, because the parser cannot read it. 2. `propose --json` stdout: load the ledger in `_admit` under `_stdout_kept` (cli.py:182), as `export` does (cli.py:300, :308, :333). Test: a ledger plugin that writes to sys.__stdout__ / fd 1 on import must leave stdout as exactly one JSON document. 3. ASCII digits only: `_AMOUNT`/`_DATE` (statement_source.py:129-132) must use [0-9] or re.ASCII. Add a parser case where Arabic-Indic or fullwidth digits in TRNAMT/DTPOSTED are refused. 4. BALLIST: a BAL whose BALTYPE is not money (PERCENT, NUMBER) is not a balance. It must not be cents-checked and must not reject the statement (statement_source.py:973, admission.py:460-463). Money-type BALs keep the whole-cents rule. Test: a valid statement with a PERCENT 2.125 BAL is admitted.
- By / date: Eduard Ralph / 2026-12-06

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 7 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
