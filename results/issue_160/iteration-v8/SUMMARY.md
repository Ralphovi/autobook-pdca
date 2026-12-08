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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (547 of 552 failed), green with it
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

Review of #160, which adds OFX 1.0.2 parsing and whole-statement admission to Autobook’s `propose` command without writing to the ledger.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines observable rejection, replay, and rollback outcomes and separates this increment from the later overlap and periodless work (`brief.md:19`, `brief.md:23`, `brief.md:63`). |
| C2 Reproduction (red pre-fix) | PASS | The base admission entry point raised `NotImplementedError`, all 284 parser tests failed against base production code, and the frozen CLI test rejected `propose` as an unknown command (`tests/test_ofx.py:25`, `gate-logs/C4-verify.log:113`). |
| C3 Change | NEEDS-HUMAN | Decide whether to rely on the prior-art check already accepted at Plan or refresh it before publish — checking all 15 affected paths locally reached only the single snapshot commit, and upstream merged history and closed/rejected PRs were inaccessible (`brief.md:119`, `brief.md:215`). |
| C4 Verification (red→green) | PASS | The independent parser run went from 284 failed to 284 passed, plus 19 passing import-boundary tests. Frozen logs show 547 of 552 failing red, all 552 passing green, all eight CI sessions passing, and 1,313 tests collected in the test environment (`gate-logs/C4-verify.log:19`, `gate-logs/C4-verify.log:61330`, `gate-logs/C4-ci.log:109`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Fix hold recovery when the depth stack fills with elements the scan reads — synthetic files still reject and stage nothing, but an intact correction record or a readable conflicting balance can lose its required hold (`src/autobook/pipeline/statement_source.py:796`, `src/autobook/pipeline/statement_source.py:839`, `docs/design/proposals/draft/0005-beancount-ledger.md:711`). |
| T1 Structure | PASS | The parser and admission core run on bytes and ledger contracts without loading Beancount, while the CLI owns the call-wide transaction and loads the ledger through its reader (`src/autobook/pipeline/statement_source.py:1197`, `src/autobook/pipeline/admission.py:136`, `src/autobook/cli.py:323`). |
| T2 Shape | PASS | The threat model names the new parser, staging privacy, and transaction boundaries. The local changed-path check and frozen touch gate agree that it was updated. Its depth-recovery guarantee is subject to C5 (`.oss-scanner/threat_model.md:50`, `.oss-scanner/threat_model.md:127`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | A direct run of admission with real SQLite restored all four tables after a forced exception, admitted a valid peer alongside a reconciliation rejection, and left all tables unchanged when replaying the admitted file (`src/autobook/staging.py:233`, `src/autobook/pipeline/admission.py:152`, `src/autobook/pipeline/admission.py:683`). |
| T4 Contribution | N/A | The contribution artifacts are intentionally drafted after Check. The gate deferred the audit and reruns it at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Extend the depth regression to wrap a correction record in closing-balance elements and a closing balance in transaction elements — the existing cases pass without showing that both holds survive when every stack frame is needed by the scan (`tests/test_admission.py:1284`, `tests/test_admission.py:1337`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm the previously accepted fail-closed workflow remains usable until #161 and #31 — operators must re-hand over refused files after the coverage or ordering issue is resolved, and this slice does not retry within a call (`brief.md:7`, `brief.md:19`, `brief.md:215`). |

**Independent hold check.** I admitted a synthetic baseline with a €985 closing balance, then passed a same-day €100 closing balance and a correction record through the patched admission core and real SQLite. With 45 profile-free wrappers around either object, the rejected file recorded both holds and staged zero lines. With 45 `LEDGERBAL` wrappers around the intact correction record, it staged zero lines and recorded only `balance_conflict`. With 45 `STMTTRN` wrappers around the intact closing balance, it staged zero lines and recorded only `cash_correction`. At the depth limit, the parser cannot free a frame if all retained frames are used by the scan. It then skips the inner opening tag, so that element is not recovered under its own type (`src/autobook/pipeline/statement_source.py:784`, `src/autobook/pipeline/statement_source.py:833`, `src/autobook/pipeline/admission.py:291`).

**Verification scope.** The patch reverse-check matched the supplied worktree. I ran the red tests against production source extracted from its base commit while retaining the patched tests, leaving the worktree unchanged. Docs validators, `typos`, and the import-boundary tests passed locally. This sandbox lacked Beancount, scikit-learn, and Docker daemon access, so the full CLI suite and container collection are supported by the frozen gate logs. The locally available Ruff version differed from the project pin, so the frozen CI log is the evidence for the pinned formatting and lint checks (`gate-logs/C4-ci.log:13`, `gate-logs/C4-ci.log:19`, `gate-logs/C4-ci.log:79`, `gate-logs/C4-testenv-collect.log:41`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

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

### Advisory — security-review

# Advisory security review — issue_160 (OFX parser, admission core, staging, `autobook propose`)

**Inputs this diff touches that the threat model treats as untrusted:** OFX file contents (item 1: memo, name, FITID, amounts, dates, currencies, balances, account identity, markup), the producer string and the original checksum (item 2), and the FITID as a line identity (item 3). The ledger is only *read*, through the existing reader (item 4, unchanged). Trusted inputs that are also touched: the user's config file (`$XDG_CONFIG_HOME`) and the staging store location.

## Findings

No finding at any severity on the threat model's scale. Below is what I checked and why each item holds.

- **Statement lines and amounts come only from the OFX file, as exact money.** `src/autobook/pipeline/statement_source.py:1023-1045` (`_cents`) accepts ASCII digits only (`:171`). It builds a `Decimal` from the string and decides whole cents in a context sized to the value, with `Inexact`/`Rounded` trapped. No float is used, and amounts outside signed 64-bit range are flagged. `src/autobook/pipeline/admission.py:477-497` rejects the whole statement for a missing, invalid, fractional or out-of-range amount. `src/autobook/staging.py:290-305` sums in Python, not with SQLite `sum()`. The fixture builder (`tests/fixtures/synthetic/ofx_builder.py`) has no floats; its decimal literals are strings. No finding.
- **A statement is admitted whole or rejected whole, with no line-level fixes.**
  - `admission.py:211-224` stages a statement by one `store.admit` call, inside the call's single `BEGIN IMMEDIATE` transaction (`staging.py:232-245`, `src/autobook/cli.py:323`).
  - Every rejection reason (`admission.py:60-91`) is fixed text, and no rejected file stages a line.
  - Correction or reversal markers reject the whole statement (`:364-365`). On a bank-ID source, a missing or duplicate FITID rejects it (`:588-593`), and so does a FITID already staged (`:615-619`).
  - Those three checks fail closed, as D1 decided. Repeated once-only elements, out-of-place elements and mixed-case tags refuse the file instead of letting the first value win (`statement_source.py:562-577`).
- **Hidden lines and hostile markup.** A record is staged only if it is closed (`statement_source.py:1113-1117`), and a file with any unclosed element is `broken` and refused (`:742-750`, `:1217`). So no record is silently dropped from an admitted statement. Markup that is not a valid tag inside `NAME`/`MEMO` is a syntax error, never text (`:700-709`). A correction marker hidden in such markup still raises a hold. Entity decoding (`:476-484`) excludes NUL and surrogates and decodes only once.
- **Crash or hang reachable from a statement file.**
  - Nesting is capped at 40 levels (`:178`, `:784-843`), so a deep file grows neither the stack nor the cost of a closing tag.
  - Comment, header and markup scanning is linear: an unterminated `<!--` jumps to EOF (`:717-723`), and the regexes at `:153-171` have no nested quantifiers.
  - I ran a 40-second mutation fuzz of `read_statements` and `scan` from a synthetic base statement, inserting markup, entities, invalid UTF-8, deep wrappers, NULs and huge digit runs. It made 389,275 inputs; 7,921 parsed, and **none raised anything but `Refused`**.
  - The date arithmetic in admission (`admission.py:385`, `:635`, `:678-684`) cannot overflow at `date.max`/`date.min`, because the EARLIER and overlap checks reject those cases first.
- **The same file or row booked twice.**
  - A file is skipped on its checksum only if it was **admitted** (`admission.py:152-155`); a rejected file is judged again.
  - Copies of one file in one call are grouped by checksum and judged once (`:144-147`).
  - The original checksum is used only to reject (`:358-363`), never to admit or skip, which matches threat-model item 2.
  - A changed copy of an admitted statement shares covered days with it and is rejected for overlap (`:611-614`). A FITID that collides with a synthesised `checksum:ordinal` key gives a per-file rejection, not an `IntegrityError` that would abort the call (`:615-619`).
- **Privacy, logs and output.**
  - Raw memos, names, the account identity and the producer go only to staging. Staging must be private (dir 0700, file 0600, same owner; `staging.py:165-196`).
  - Standard error carries only the file's position and a fixed reason (`cli.py:331`). The JSON report carries position, checksum, status and reason (`cli.py:333`).
  - Config errors never quote a value (`src/autobook/config.py:223-227`). Usage errors name positions, never paths or values (`cli.py:202-290`).
  - Nothing reaches a model backend, because the adapter is still a stub.
- **Ledger and boundary.** `propose` only reads the ledger, through the existing `reader` (`cli.py:146-176`). It writes no ledger file, starts no program, and imports neither `beancount` nor `ofxstatement` outside the ledger package. The new modules use only the standard library.
- **Writer lock.** Not built: `propose` relies on SQLite `BEGIN IMMEDIATE` instead. This is the settled D4 deferral to #38, recorded in `AGENTS.md`, so it is not raised here.
- **Tests cover the hostile cases, not only the normal path.** `tests/test_ofx.py` and `tests/test_admission.py` cover:
  - hostile nesting and the depth limit;
  - truncated and invalid-UTF-8 files, still scanned for holds;
  - markers hidden in invalid markup and in comments;
  - repeated or out-of-place elements;
  - non-ASCII digits, 30+ digit amounts and out-of-range amounts;
  - FITID and synthesised-key collisions;
  - copies of one file with disagreeing producers or originals;
  - nothing private on stderr or in stored reasons (`test_admission.py:2438`);
  - store permissions;
  - rollback of the whole call (`:2380`, `:2414`).
- **Gate evidence.** C4-ci passed. Its only skip is the known GnuCash-era leftover `tests/book/test_testenv_book.py` (`gnucash` not importable), which is a documented known gap. C4-verify was red without the fix (547 of 552 failed) and green with it.

**Note for future work, not a finding against this diff.** `NAME`/`MEMO` are staged verbatim with numeric references decoded (`statement_source.py:476-484`, `:775-782`). By design, this lets a counterparty put newlines, ANSI escapes or bidi-override characters (for example a memo `x&#10;AB-... a Expenses:Y`) into staging. Nothing renders them today. The review-file writer and parser (designed only, threat-model item 5) must take row structure from the parser and escape or neutralise these characters when they print memo text. That belongs to the review-file work, not this patch.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C3 Change — Decide whether to rely on the prior-art check already accepted at Plan or refresh it before publish — checking all 15 affected paths locally reached only the single snapshot commit, and upstream merged history and closed/rejected PRs were inaccessible (`brief.md:119`, `brief.md:215`).
- [ ] C5 Causal adequacy — Fix hold recovery when the depth stack fills with elements the scan reads — synthetic files still reject and stage nothing, but an intact correction record or a readable conflicting balance can lose its required hold (`src/autobook/pipeline/statement_source.py:796`, `src/autobook/pipeline/statement_source.py:839`, `docs/design/proposals/draft/0005-beancount-ledger.md:711`).
- [ ] T5 Judgment — Extend the depth regression to wrap a correction record in closing-balance elements and a closing balance in transaction elements — the existing cases pass without showing that both holds survive when every stack frame is needed by the scan (`tests/test_admission.py:1284`, `tests/test_admission.py:1337`).
- [ ] Validation — fitness-to-purpose — Confirm the previously accepted fail-closed workflow remains usable until #161 and #31 — operators must re-hand over refused files after the coverage or ordering issue is resolved, and this slice does not retry within a call (`brief.md:7`, `brief.md:19`, `brief.md:215`).
- [ ] **Holds are still lost past the depth limit when the wrappers are elements the scan reads** (carry-forward #1, brief.md:211). `open` refuses to open a level once every open level has `scans` set (`src/autobook/pipeline/statement_source.py:796-799`, `_let_go` :833-843, `scans` :556-560). From then on, whatever the hidden element holds is read as part of the innermost open element:
- [ ] **I could not check the thread: there is no `notes.json` and no `sources/` directory in the bundle.** My cwd holds only `brief.md`, `dependency-state.json` and `.claude/`. So I could not confirm the "Decisions taken at Plan (human, 2026-12-06), binding" (D1, D3, D4, D5, split boundary) against any tracker comment. The decisions are also numbered D1, D3, D4, D5, with **no D2**. Either a decision was dropped from the brief or the numbering is a leftover. The human should confirm which before sign-off, because Do treats every D-item as binding.
- [ ] **D1 is both in scope and out of scope.**
- [ ] **D3 lists "a memo-format change stays rejected (#31)" (line 13), but no rejection reason in criterion §2 covers it.** The §2 list (lines 37-50) has no memo-format reason. One of two things is true:
- [ ] **The prerequisite has not landed.** `dependency-state.json` gives `"145": {"declared": "Depends on", "exists": true, "state": "PLANNED"}`. The target is still `Ralphovi/autobook @ main`. The ordering note (line 120) says this bundle "Builds after #145 … both edit `.oss-scanner/threat_model.md`" and that the security review "is graded against the rewritten model". If Do starts on `main` before #145 merges, you get one of two outcomes:
- [ ] **D4's atomicity promise has no test.** D4 (line 17) and the invariant (line 72: "the single store transaction") rest on one `BEGIN IMMEDIATE` … one commit per call. No assertion in §1-§6 exercises it. For example: no test makes a call fail midway (an exception after the first file's admission, or a ledger-load error after the store opens) and then checks that every table is unchanged. As written, Do could commit per file and every listed test would still pass. Add one red→green case for this, or drop the transaction claim from the invariant's self-test.
- [ ] **The scope is not one logical fix.** It covers a parser, a new `config.py` schema, a new SQLite store, around 30 rejection reasons, a new CLI subcommand with a driver protocol (`--producer`, `--originals-from -`), and doc rewrites. The doc rewrites span 5 ch.5 sections (`:24-30`, `:151-205`, `:207-291`, `:1000-1096`, `:1239-1341`), 10 proposal anchors with new *Open questions* entries, AGENTS.md, the threat model and `test_skeleton.py`. That is already the post-split child 1 at difficulty "high". The doc rewrites are the clearest "same PR" add-on: reviewers have to check prose for ~10 deferred decisions as well as the code. Consider moving the 0005 *Open questions*/D3 recording into a follow-up doc bundle, or confirm explicitly at sign-off that this size is accepted.
- [ ] **The red leg depends on the exit-code numbering.** `cli.py:34-38` says the 3–7 numbering "is fixed when the first command that returns 3 to 7 lands". This brief introduces exit 7 for rejections and keeps ledger-load errors at 2 "provisional, like `export`, until #38" (line 91). The brief cites §4.3 for 7, which is fine. But the `cli.py:34-38` comment will become stale unless Do updates it. That small, needed edit isn't listed in scope, so Check could flag it either way. Name it in scope.
- [ ] size backstop — this slice is behaving oversized: patch is 352 KB (threshold 100 KB); 7 round(s) already spent (threshold 2). Recommend answering `iterate-plan` at sign-off and authoring the split in the re-plan (`pdca split`), rather than `iterate-do`: a slice that is too big yields implementation-shaped findings every round, and splitting authors briefs, which is Plan's beat.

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
- Iteration delta (if iterating): Human chose iterate-do (round 9): rebuild this slice, do not re-split; the size backstop does not apply (production src/ diff ~134 KB, under the human's 150 KB production-code threshold; tests and docs don't count). Fix this one attempt-8 finding (C5 / T5 / adversary), with red->green regression tests through `propose`: 1. Holds survive the nesting limit when the wrappers are elements the scan reads (cross-kind). Past the depth limit, `open` refuses a new level once every open level has `scans` set (statement_source.py:796-799, `_let_go` :833-843), so an unopened `STMTTRN` gets no record mark and an unopened `LEDGERBAL` is never collected. Then a correction record wrapped in 45 `LEDGERBAL` or 45 `BANKACCTFROM` loses its `cash_correction` hold, and a conflicting closing `LEDGERBAL` wrapped in 45 `STMTTRN` or 45 `BANKACCTFROM` (or a whole `STMTRS` in 45 `STMTTRN`) loses its `balance_conflict` hold and identity. Fix so an element that cannot be opened past the limit still starts its own record mark / closing-balance collection (or let go of a scanning level that can no longer be intact), keeping the depth bound on parsing; the file stays rejected (exit 7, nothing staged). Make the module docstring claims (statement_source.py:55, :69-71) true. Extend the depth matrix (tests/test_admission.py:1284-1293) with cross-kind rows: record in `LEDGERBAL`, record in `BANKACCTFROM`, `LEDGERBAL` in `STMTTRN`, `LEDGERBAL` in `BANKACCTFROM`, `STMTRS` in `STMTTRN` — each at 45 wrappers -> exit 7, the hold recorded. Previously decided and unchanged: C3 prior-art confirmation; Validation / fitness-to-purpose (interim fail-closed rejections, no in-call retry, accepted until #161/#31); the Plan-advisory items answered by the brief revision (brief.md:121); the slice size. The attempt-7 fixes (unclosed NAME/MEMO text, declared encoding, hold-scan cost) were verified by the adversary — keep them.
- By / date: Eduard Ralph / 2026-12-06

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 7 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
