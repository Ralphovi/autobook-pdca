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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (204 of 209 failed), green with it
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

Review #160, which adds `autobook propose` to parse OFX and admit each statement whole into a private staging store without writing to the ledger.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines whole-file admission, fail-closed split boundaries, and a falsifiable batch-rollback test (`brief.md:63`, `brief.md:73`, `brief.md:126`). |
| C2 Reproduction (red pre-fix) | PASS | With the production patch stashed and tests retained, 204 of 209 failed at test time and five passed, with no setup or collection errors (`tests/test_admission.py:616`, `tests/test_ofx.py:52`, `gate-logs/C4-verify.log:28776`). |
| C3 Change | PASS | The change stays within parser, configuration, admission, and pending staging. `propose` reads chart-of-accounts data through the existing ledger boundary and does not book transactions (`src/autobook/cli.py:296`, `tests/test_admission.py:1398`). |
| C4 Verification (red→green) | PASS | After stash pop the same 209 tests passed against real Beancount and SQLite. Frozen CI ran 950 tests successfully and the container collected 970. Local loopback and Docker restrictions are host caveats, detailed below (`gate-logs/C4-verify.log:14`, `gate-logs/C4-ci.log:75`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Reject a malformed statement without silently dropping its records or correction hold, and require actual dated coverage before signing off a currency chain. Both invariants failed through `propose` (`src/autobook/pipeline/statement_source.py:353`, `src/autobook/pipeline/statement_source.py:572`, `src/autobook/pipeline/admission.py:412`, `src/autobook/pipeline/admission.py:619`). |
| T1 Structure | PASS | The bytes-only parser, admission rules, and transactional store are separate, so parse and admission tests can exercise their respective boundaries without writing to the ledger (`src/autobook/pipeline/statement_source.py:687`, `src/autobook/pipeline/admission.py:133`, `src/autobook/staging.py:231`). |
| T2 Shape | PASS | The affected admission surface is named in the threat model. The touch check was independently corroborated, and the patch secret scan found no leaks (`.oss-scanner/threat_model.md:78`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | The runtime checks confirmed that a store failure after the first write rolls back the call, while an ordinary refusal leaves admitted peers intact. Exact integer reconciliation handles a sum beyond 64 bits (`tests/test_admission.py:1257`, `tests/test_admission.py:1303`, `tests/test_admission.py:988`). |
| T4 Contribution | N/A | The contribution artifacts are absent by design at Check. The mandatory publish gate re-runs the substantive audit once they exist (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Add rejection tests for an issuer outside sign-on and a fractional-second cutoff. The first can stage a card against an unestablished issuer, and the second can certify a partial day as covered (`src/autobook/pipeline/statement_source.py:548`, `src/autobook/pipeline/statement_source.py:477`, `src/autobook/pipeline/admission.py:509`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm at sign-off that staging without booking is useful to the driver while overlap, earlier statements and periodless sources still fail closed and need a later handover under #161/#31 (`src/autobook/pipeline/admission.py:19`, `src/autobook/cli.py:299`). |

### Independently reproduced findings

- **Partial admission and missing hold.** A synthetic statement with one normal record and a correction record in a nested, misplaced `BANKTRANLIST` exited 0, staged only the normal record, and stored no hold. The parent-tag check accepts the inner record, but extraction visits only the direct list. Refuse the file whole and retain the intact correction in the hold scan (`src/autobook/pipeline/statement_source.py:353`, `src/autobook/pipeline/statement_source.py:572`, `src/autobook/pipeline/statement_source.py:664`).
- **False currency coverage.** With January and March USD balances and a February EUR statement, March correctly rejected when February had no USD balance. Adding an **undated** USD balance to February changed March to `admitted` with `balance_check=passed`. This is a false acceptance, not just the extra refusals the proposal's implementation note claims. A balance must have a usable date to supply coverage in its currency (`src/autobook/pipeline/admission.py:399`, `src/autobook/pipeline/admission.py:619`, `docs/design/proposals/draft/0005-beancount-ledger.md:516`, `docs/design/proposals/draft/0005-beancount-ledger.md:3698`).
- **Card issuer read from the wrong aggregate.** A card file with no sign-on issuer exited 7 and staged nothing. The same file with an `FI` inside `CCSTMTRS` exited 0 and staged a line to the configured card account. Only the sign-on `FI` establishes the issuer (`src/autobook/pipeline/statement_source.py:548`, `src/autobook/pipeline/admission.py:383`, `docs/design/proposals/draft/0005-beancount-ledger.md:382`).
- **Fractional intraday cutoff accepted.** `DTSTART=20260101000000.001` exited 0 and staged a line. The parser drops fractional seconds, so admission mistakes a cutoff after midnight for a whole-day start (`src/autobook/pipeline/statement_source.py:91`, `src/autobook/pipeline/statement_source.py:477`, `src/autobook/pipeline/admission.py:509`).

### Verification and prior art

The restored target matches `patch.diff`. Local `nox -s gate` passed format, lint, types, licences, spelling and docs. Its test session passed 850 tests. All other failures were in unchanged Paperless tests where the sandbox refused loopback sockets. Host collection found 965 tests and skipped the GnuCash module. Docker access was denied locally, so the 970-test container collection comes from the frozen container log, which shows collection only (`gate-logs/C4-ci.log:73`, `gate-logs/C4-ci.log:105`, `gate-logs/C4-testenv-collect.log:10`, `gate-logs/C4-testenv-collect.log:41`).

Queried merged history by all 15 affected paths at `80f10c1`, which still matched upstream `main`. The three former stubs have only skeleton history, `cli.py` has the earlier export change, and the new config and OFX test paths have no history. The upstream PR search found no closed-unmerged PRs. Of the three open PRs, only the planned #145 prerequisite touches an affected path, the threat model. [Main comparison](https://github.com/Ralphovi/autobook/compare/80f10c1...main), [parser history](https://api.github.com/repos/Ralphovi/autobook/commits?sha=80f10c1&path=src%2Fautobook%2Fpipeline%2Fstatement_source.py), [closed-unmerged search](https://github.com/Ralphovi/autobook/pulls?q=is%3Apr+is%3Aclosed+is%3Aunmerged), [prerequisite changed files](https://github.com/Ralphovi/autobook/pull/164/files).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — issue_160 (ofx-parser-and-admission-core), iteration 2

**Evidence re-run.** Green leg reproduced at `$PDCA_TARGET`: `tests/test_ofx.py tests/test_admission.py tests/test_skeleton.py` gave 209 passed. The system Python has no Beancount, so I used the instance venv's interpreter with `PYTHONPATH=src`. I could not re-run the red leg here, so I relied on `gate-logs/C4-verify.log`: 204 of 209 failed, with 0 setup or collection errors, and the 5 that passed are the skeleton tests. The tests go through the production path (`autobook.cli.main([...])`, plus the real `Store.admit` wrapped by the D4 seam at `tests/test_admission.py:1266-1274`). They don't run a copy of the code. I found nothing to refute in the evidence itself. The refutation is in the fix.

- NEEDS-HUMAN [impl] — **A record inside a nested `BANKTRANLIST` is silently dropped, and the statement is admitted (exit 0).** `src/autobook/pipeline/statement_source.py:353` only checks that a `STMTTRN`'s immediate parent is *some* `BANKTRANLIST`. The once-only check at `:355-360` runs per immediate aggregate. `_statement` reads only the statement's direct child `node.child("BANKTRANLIST")` (`:572`). So a second `BANKTRANLIST` placed one level down is neither refused nor read:
  - inside the first `BANKTRANLIST`;
  - inside a `STMTTRN`;
  - inside any unknown aggregate under `STMTRS`, e.g. `<XFOO><BANKTRANLIST>…`.
  
  Concrete case, reproduced end-to-end through `cli.main(["propose", …])` with a synthetic file and config: a bank statement whose `BANKTRANLIST` holds `F1 −1.00` plus a nested `<BANKTRANLIST><STMTTRN>…<TRNAMT>-500.00<FITID>F2…</STMTTRN></BANKTRANLIST>`. Result: exit 0, `statements` = `admitted / not_possible / no_predecessor`, `proposals` = `[('F1', -100)]`. The −500.00 line is gone. A statement is admitted partly, not whole. This breaks the invariant (brief "Invariant to restore", AGENTS.md "admitted whole or not at all"). It also breaks the module's own claim at `statement_source.py:17-21` ("never drops a record") and carry-forward item 3 ("second BANKTRANLIST … STMTTRN outside BANKTRANLIST must refuse"). The parametrised shapes at `tests/test_ofx.py:395-436` cover only sibling repeats and immediate-parent misplacement, so they pass while this shape gets through. The balance check would catch the gap only when a predecessor anchor exists. A first statement, or one without `LEDGERBAL`, has no check.
- NEEDS-HUMAN [impl] — **The same gap hides a correction record: no rejection and no `cash_correction` hold.** Put `<CORRECTFITID>F1</CORRECTFITID><CORRECTACTION>DELETE</CORRECTACTION>` in the nested record above. End-to-end the file is still admitted (exit 0), `F1` is staged, and `correction_holds` is empty. The parsed path takes its scan data from `ofx.scan(statement)` (`statement_source.py:637-644`), which only sees `statement.lines`, and `admission.py:207` and `:336` use only that path. The descendant-wide marker scan at `:664` runs only for a refused file. This defeats criterion 2's "cash correction or reversal record … also records a `cash_correction` hold".
- NEEDS-HUMAN [impl] — **A nested second statement is not counted as one.** `_readable` (`statement_source.py:602-611`) stops at the first `STMTRS`/`CCSTMTRS` and never walks into it. So `<STMTRS>…<XWRAP><STMTRS>…</STMTRS></XWRAP></STMTRS>` is not refused as "holds more than one statement", and `<STMTRS>…<INVSTMTRS>…</INVSTMTRS></STMTRS>` is not refused as an investment statement. In both, the outer statement parses as clean, and I confirmed `read_statements` returns it. The inner statement's lines and its `LEDGERBAL` (`_scan_node` at `:665-671` reads direct children only) never reach the `balance_conflict` scan. The same applies to a `LEDGERBAL` or account aggregate nested in an unknown aggregate under `STMTRS`: it is not treated as a second one (probed, parse accepted).
  - Suggested fix for all three bullets: refuse (`NOT_OFX`, or `MULTIPLE` for a nested statement) any structural aggregate whose parent is not its profile parent. That means `BANKTRANLIST`, `LEDGERBAL`, `BANKACCTFROM`/`CCACCTFROM` only directly under `STMTRS`/`CCSTMTRS`, and a statement aggregate never inside another statement. Add one parser test per nested shape, plus an admission test showing that the nested correction record rejects with a hold.
- **The `check-gates.json` claim that reaches too far** is the C4-verify row ("red without the fix, green with it"). It is accurate for what the tests assert. But a green suite here does not show carry-forward item 3 is met: item 3 asked for "never first-wins, never drops a record", and the tests check only the flat shapes. A reviewer reading 209-green as "every misshapen file is refused" was misled.
- I tried and could not refute:
  - exact cents with 30+ digits (`_cents` at `statement_source.py:480-502`: precision set from the digit count, `Inexact` and `Rounded` trapped);
  - the signed 64-bit bound and `staged_sum` overflow (summed in Python, `staging.py:301`);
  - the per-currency gap check (`admission.py:354-358`);
  - fail-closed `BALANCE_AFTER_PERIOD` (`:520-523`);
  - the open-date rule for lines and the balance (`:476-489`);
  - D4 rollback on a store error or a ledger-load error (`staging.py:231-244`, `cli.py:299-301`);
  - rechecking a rejected file on every handover (`admission.py:148-157`);
  - skipping an admitted file again leaving the tables unchanged.

<!-- pdca:leaf-complete -->

### Advisory — security-review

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

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C5 Causal adequacy — Reject a malformed statement without silently dropping its records or correction hold, and require actual dated coverage before signing off a currency chain. Both invariants failed through `propose` (`src/autobook/pipeline/statement_source.py:353`, `src/autobook/pipeline/statement_source.py:572`, `src/autobook/pipeline/admission.py:412`, `src/autobook/pipeline/admission.py:619`).
- [ ] T5 Judgment — Add rejection tests for an issuer outside sign-on and a fractional-second cutoff. The first can stage a card against an unestablished issuer, and the second can certify a partial day as covered (`src/autobook/pipeline/statement_source.py:548`, `src/autobook/pipeline/statement_source.py:477`, `src/autobook/pipeline/admission.py:509`).
- [ ] Validation — fitness-to-purpose — Confirm at sign-off that staging without booking is useful to the driver while overlap, earlier statements and periodless sources still fail closed and need a later handover under #161/#31 (`src/autobook/pipeline/admission.py:19`, `src/autobook/cli.py:299`).
- [ ] **A record inside a nested `BANKTRANLIST` is silently dropped, and the statement is admitted (exit 0).** `src/autobook/pipeline/statement_source.py:353` only checks that a `STMTTRN`'s immediate parent is *some* `BANKTRANLIST`. The once-only check at `:355-360` runs per immediate aggregate. `_statement` reads only the statement's direct child `node.child("BANKTRANLIST")` (`:572`). So a second `BANKTRANLIST` placed one level down is neither refused nor read:
- [ ] **The same gap hides a correction record: no rejection and no `cash_correction` hold.** Put `<CORRECTFITID>F1</CORRECTFITID><CORRECTACTION>DELETE</CORRECTACTION>` in the nested record above. End-to-end the file is still admitted (exit 0), `F1` is staged, and `correction_holds` is empty. The parsed path takes its scan data from `ofx.scan(statement)` (`statement_source.py:637-644`), which only sees `statement.lines`, and `admission.py:207` and `:336` use only that path. The descendant-wide marker scan at `:664` runs only for a refused file. This defeats criterion 2's "cash correction or reversal record … also records a `cash_correction` hold".
- [ ] **A nested second statement is not counted as one.** `_readable` (`statement_source.py:602-611`) stops at the first `STMTRS`/`CCSTMTRS` and never walks into it. So `<STMTRS>…<XWRAP><STMTRS>…</STMTRS></XWRAP></STMTRS>` is not refused as "holds more than one statement", and `<STMTRS>…<INVSTMTRS>…</INVSTMTRS></STMTRS>` is not refused as an investment statement. In both, the outer statement parses as clean, and I confirmed `read_statements` returns it. The inner statement's lines and its `LEDGERBAL` (`_scan_node` at `:665-671` reads direct children only) never reach the `balance_conflict` scan. The same applies to a `LEDGERBAL` or account aggregate nested in an unknown aggregate under `STMTRS`: it is not treated as a second one (probed, parse accepted).
- [ ] **High** (threat-model scale: "a statement is partly admitted", and "a cash statement's correction or reversal record is staged … instead of the whole statement being rejected"). `src/autobook/pipeline/statement_source.py:385-419` with `:347` and `:392-393`.
- [ ] **I could not check the thread: there is no `notes.json` and no `sources/` directory in the bundle.** My cwd holds only `brief.md`, `dependency-state.json` and `.claude/`. So I could not confirm the "Decisions taken at Plan (human, 2026-12-06), binding" (D1, D3, D4, D5, split boundary) against any tracker comment. The decisions are also numbered D1, D3, D4, D5, with **no D2**. Either a decision was dropped from the brief or the numbering is a leftover. The human should confirm which before sign-off, because Do treats every D-item as binding.
- [ ] **D1 is both in scope and out of scope.**
- [ ] **D3 lists "a memo-format change stays rejected (#31)" (line 13), but no rejection reason in criterion §2 covers it.** The §2 list (lines 37-50) has no memo-format reason. One of two things is true:
- [ ] **The prerequisite has not landed.** `dependency-state.json` gives `"145": {"declared": "Depends on", "exists": true, "state": "PLANNED"}`. The target is still `Ralphovi/autobook @ main`. The ordering note (line 120) says this bundle "Builds after #145 … both edit `.oss-scanner/threat_model.md`" and that the security review "is graded against the rewritten model". If Do starts on `main` before #145 merges, you get one of two outcomes:
- [ ] **D4's atomicity promise has no test.** D4 (line 17) and the invariant (line 72: "the single store transaction") rest on one `BEGIN IMMEDIATE` … one commit per call. No assertion in §1-§6 exercises it. For example: no test makes a call fail midway (an exception after the first file's admission, or a ledger-load error after the store opens) and then checks that every table is unchanged. As written, Do could commit per file and every listed test would still pass. Add one red→green case for this, or drop the transaction claim from the invariant's self-test.
- [ ] **The scope is not one logical fix.** It covers a parser, a new `config.py` schema, a new SQLite store, around 30 rejection reasons, a new CLI subcommand with a driver protocol (`--producer`, `--originals-from -`), and doc rewrites. The doc rewrites span 5 ch.5 sections (`:24-30`, `:151-205`, `:207-291`, `:1000-1096`, `:1239-1341`), 10 proposal anchors with new *Open questions* entries, AGENTS.md, the threat model and `test_skeleton.py`. That is already the post-split child 1 at difficulty "high". The doc rewrites are the clearest "same PR" add-on: reviewers have to check prose for ~10 deferred decisions as well as the code. Consider moving the 0005 *Open questions*/D3 recording into a follow-up doc bundle, or confirm explicitly at sign-off that this size is accepted.
- [ ] **The red leg depends on the exit-code numbering.** `cli.py:34-38` says the 3–7 numbering "is fixed when the first command that returns 3 to 7 lands". This brief introduces exit 7 for rejections and keeps ledger-load errors at 2 "provisional, like `export`, until #38" (line 91). The brief cites §4.3 for 7, which is fine. But the `cli.py:34-38` comment will become stale unless Do updates it. That small, needed edit isn't listed in scope, so Check could flag it either way. Name it in scope.
- [ ] size backstop — this slice is behaving oversized: patch is 206 KB (threshold 100 KB). Recommend answering `iterate-plan` at sign-off and authoring the split in the re-plan (`pdca split`), rather than `iterate-do`: a slice that is too big yields implementation-shaped findings every round, and splitting authors briefs, which is Plan's beat.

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
- Iteration delta (if iterating): Human overrides the size backstop (206 KB > 100 KB): this is already child 1 of the accepted #30 split and the size was confirmed at Plan; rebuild, do not re-split. Fix the fail-closed holes in the whole-or-nothing invariant, each with a red->green test through `propose`: 1. Refuse any structural aggregate not directly under its profile parent (BANKTRANLIST, LEDGERBAL, BANKACCTFROM/CCACCTFROM only directly under STMTRS/CCSTMTRS; a statement or INVSTMTRS never nested inside a statement). A nested BANKTRANLIST must not drop records; a nested correction record must reject with a `cash_correction` hold; a nested statement counts as "multiple statements". Hold scan must see nested records/LEDGERBAL. 2. Refuse tag names that are not all-uppercase / match a known name only case-insensitively (`<stmttrn>`, `<correctfitid>`, `<reversalfitid>`, `<ledgerbal>`); first statement with a lower-case record rejects exit 7. 3. An undated balance must not supply currency coverage for the chain (Jan/Mar USD + Feb EUR with undated USD must still reject March). 4. Card issuer only from the sign-on FI (SONRS), never an FI inside CCSTMTRS. 5. Fractional-second DTSTART/DTEND after midnight (e.g. 20260101000000.001) is an intraday cutoff and rejects.
- By / date: Eduard Ralph / 2026-12-06

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 7 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
