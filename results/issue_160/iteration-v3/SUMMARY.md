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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (250 of 255 failed), green with it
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

Review #160, which adds `autobook propose` to parse OFX and admit each statement whole into private staging without writing the ledger.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | Proposal 0005 distinguishes an absent balance from a dated closing balance and specifies a deterministic order, so the gap and overlap decisions are testable. `docs/design/proposals/draft/0005-beancount-ledger.md:338`, `docs/design/proposals/draft/0005-beancount-ledger.md:700`. |
| C2 Reproduction (red pre-fix) | PASS | With the same tests and the production change absent, 250 of 255 failed in test bodies, including `propose` being unavailable. `tests/test_admission.py:190`, `gate-logs/C4-verify.log:32675`. |
| C3 Change | PASS | The patch stays within parsing, configuration, and staging. A real ledger read precedes staging in the same SQLite transaction, with booking and #38's writer lock still deferred. `src/autobook/cli.py:296`, `AGENTS.md:211`. |
| C4 Verification (red→green) | PASS | Independent run reproduced 250 failures before the fix and 255 passes after it. The frozen logs additionally show the full nox gate and Docker test collection passed. This verifies the submitted tests, not the omissions below. `gate-logs/C4-verify.log:32675`, `gate-logs/C4-ci.log:105`, `gate-logs/C4-testenv-collect.log:41`. |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Fix balance presence and validation before relying on admission. A date on an empty balance can make a missing currency month pass reconciliation or decide the wrong overlap winner, and a stated sub-cent available balance is silently ignored. `src/autobook/pipeline/admission.py:399`, `src/autobook/pipeline/statement_source.py:307`, `src/autobook/pipeline/statement_source.py:652`. |
| T1 Structure | PASS | The parser has no ledger or staging dependency, and a decision is stored only after the admission checks return. The write seam lets a test verify whole-call rollback. `src/autobook/pipeline/statement_source.py:3`, `src/autobook/pipeline/admission.py:206`, `tests/test_admission.py:1376`. |
| T2 Shape | PASS | The threat model covers the data boundary, value-free statement refusals, private staging and the interim lock. I confirmed the update by path independently of the touch gate. `.oss-scanner/threat_model.md:78`, `.oss-scanner/threat_model.md:100`, `gate-logs/T2-threat-model.log:10`. |
| T3 Runtime | FAIL | The lazy body scan helps, but a synthetic flat malformed file with a long header still peaked at 32.2× input size before refusal, over the suite's 8× junk budget. This matters because a single file can consume the memory needed for its valid peers. `src/autobook/pipeline/statement_source.py:511`, `tests/test_ofx.py:670`. |
| T4 Contribution | N/A | The contribution artifacts are absent by design at Check. The contribution audit reruns at publish. `gate-logs/T4-contribution.log:10`. |
| T5 Judgment | NEEDS-HUMAN [impl] | Add regressions that distinguish an empty dated balance from a real one for coverage and call order, and include malformed headers in the memory check. The current cases can stay green while the wrong file stages or a missing month goes undetected. `tests/test_admission.py:1026`, `tests/test_admission.py:1135`, `tests/test_ofx.py:659`. |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm the interim workflow is usable once the findings are fixed. Until #161 and #31, some legitimate handovers are refused and must be submitted again, so the operator needs to retain those files. `src/autobook/pipeline/admission.py:16`. |

### Independent findings

- **An empty balance can certify a month the currency never covered.** With January and March USD closing balances and a February EUR statement, March was rejected as `previous statement not admitted` in the control. Adding only a date to February's empty USD `BALAMT` made all three files admit and March record `balance_check = passed`. Separately, a Jan 1 date on an empty balance made a period ending Jan 31 win over an overlapping period ending Jan 15, which should be judged first. The profile says an empty `BALAMT` dates nothing. `docs/design/proposals/draft/0005-beancount-ledger.md:342`, `src/autobook/pipeline/admission.py:357`, `src/autobook/pipeline/admission.py:399`, `src/autobook/pipeline/admission.py:181`, `src/autobook/pipeline/statement_source.py:307`.
- **A stated available balance bypasses the cents rule.** Adding a same-currency `AVAILBAL` with `BALAMT` of `10.005` to the synthetic January file returned exit 0 and admitted it. The parser accepts that aggregate structurally, but admission sees only `LEDGERBAL` and `BALLIST`. The test should require exit 7 and no staged lines without treating an available balance as a closing anchor. `docs/design/proposals/draft/0005-beancount-ledger.md:469`, `src/autobook/pipeline/statement_source.py:144`, `src/autobook/pipeline/statement_source.py:652`, `src/autobook/pipeline/admission.py:459`.
- **The junk-memory test misses the header.** In independent `tracemalloc` runs, flat malformed body junk peaked at 2.0× input, out-of-place empty record structures at 10.7×, and a roughly 100 KB file with a long header and no statements at 32.2×. All were refused. The existing fixtures start after the header and do not cover the header allocations or retained out-of-place structures. `src/autobook/pipeline/statement_source.py:461`, `src/autobook/pipeline/statement_source.py:511`, `tests/test_ofx.py:659`.

### Verification and prior art

I used the supplied target for the patched leg and its base plus the unchanged submitted tests for the pre-fix leg. The target matched the patch. I reran Ruff format and lint, spelling, the documentation checks, and 52 licence-checker tests successfully. The sandbox denied sockets in the broader Paperless suite and access to Docker, so the full nox result and image collection are taken from the frozen logs. Those show 996 tests passed in the full gate and 1,016 collected in the image. Beancount was exercised directly in the focused rerun and the new probes. `gate-logs/C4-ci.log:75`, `gate-logs/C4-ci.log:86`, `gate-logs/C4-testenv-collect.log:41`.

I checked merged history on `main` by all 15 affected paths. Admission, the parser and staging trace to skeleton commit `23ce73f` only. Config, the OFX builder and the two new suites had no path history. The repository returned zero closed unmerged PRs. The closed not-planned OFX issue found was about Paperless as the statement source, not a prior implementation of this handoff. [Admission path history](https://github.com/Ralphovi/autobook/commits/main/src/autobook/pipeline/admission.py), [parser path history](https://github.com/Ralphovi/autobook/commits/main/src/autobook/pipeline/statement_source.py), [staging path history](https://github.com/Ralphovi/autobook/commits/main/src/autobook/staging.py), [closed unmerged PR search](https://github.com/Ralphovi/autobook/pulls?q=is%3Apr+is%3Aclosed+is%3Aunmerged), [issue #34](https://github.com/Ralphovi/autobook/issues/34).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — issue_160 (iteration 3)

Grounded on `$PDCA_TARGET` (patch applied). I could not re-run pytest because `beancount` is not installed in this sandbox. The parser (`statement_source`), `staging`, `config` and `admission.admit_statements` are standard-library only, so I drove them directly with crafted bytes, using an `admit_statements` harness with a hand-built `CoaContract`. For the red→green leg I relied on the frozen `gate-logs/C4-verify.log`. It shows the red leg at 250 of 255 failed and the green leg at 255 passed, and I do not dispute it.

## Findings

- NEEDS-HUMAN [impl] — **A line or balance with a `CURRENCY` element but no readable `CURSYM` is silently given `CURDEF`, so the currency is assumed rather than read.** `src/autobook/pipeline/statement_source.py:582-588` (`_currency`) falls back to `default` whenever the `CURRENCY` child is a leaf, is self-closed, has no `CURSYM`, or has an empty `CURSYM`. `_line` (`:600`) and `_balance` (`:616`) both use it. Because `line.currency` is then non-empty, the `LINE_INCOMPLETE` guard in `src/autobook/pipeline/admission.py:450-456` never fires. Reproduced through `admission.admit_statements` with a source and an account that are EUR-only:
  - **Input:** `<STMTTRN>…<TRNAMT>-10.00</TRNAMT>…<CURRENCY><CURRATE>0.92</CURRATE></CURRENCY></STMTTRN>`.
  - **Result:** `status='admitted'`, and `proposals` holds `('2026-01-05', -1000, 'EUR')`.
  - **Same result:** `<CURRENCY>USD</CURRENCY>` written as a leaf, `<CURRENCY />`, and `<CURSYM></CURSYM>` are all admitted as EUR. A leaf `<CURRENCY>USD</CURRENCY>` inside `LEDGERBAL` makes the closing balance EUR.

  0005 `:760-761` says the line's own `CURRENCY` aggregate overrides `CURDEF`. An aggregate that is present but carries no symbol tells us the line is *not* in `CURDEF` and does not say what it is in. That fits the rubric's *Money* class ("a currency assumed rather than read") and *Admission* class ("a statement 'repaired' instead of rejected"). **Fix:** treat a present `CURRENCY` element without a non-empty `CURSYM` as no currency, so the line is rejected as "line without a date, an amount or a currency", or refuse the file as `NOT_OFX`. Add a red→green test through `propose` for each shape above.

- NEEDS-HUMAN [impl] — **`<LEDGERBAL>` written as a leaf with text (`<LEDGERBAL>junk</LEDGERBAL>`) is accepted as "no closing balance" instead of refused.**
  - **Where:** `statement_source.py:473-477` turns it into a leaf node. Since `LEDGERBAL` is in `_STRUCTURE` (`:151-156`), it is kept with `closed=True`. `_statement` (`:660-662`) then builds a `Balance` with `amount_state='missing'`.
  - **Probe result:** `read_statements` returns the statement with `ledger_balance=Balance(amount=None, amount_state='missing', asof=None, …)`, with no refusal and no misshapen flag.
  - **Effect:** the statement is admitted with `not_possible`/`no_closing_balance`, so the balance check is skipped for a statement that did carry a balance element.
  - **Why this is wrong:** 0005 §4.6 item 2 (`:342-345`) treats only an *empty* `BALAMT` as no balance. A structural aggregate that holds text is a parse failure. The same applies to `BANKACCTFROM`, `BANKTRANLIST` and `STMTTRN` written with text.
  - **Fix:** refuse an element in `_STRUCTURE` (other than the `<X />` forms the profile allows) when it carries text.

- NEEDS-HUMAN [human] — **The hold scan stops at the first syntax error, so intact correction records and closing balances after it are never scanned.**
  - **Where:** `_build` returns early on stray text (`statement_source.py:448-449`) and on a mismatched closing tag (`:453-454`). The tree, and so `_readable`/`_scanned`, holds only what came before.
  - **Cases** (each refused `NOT_OFX`, each reporting `markers=False` and `closings=0`, even though a later record is intact and carries `CORRECTFITID`/`CORRECTACTION` and an intact `LEDGERBAL` follows):
    - a stray `x` before the record;
    - a stray `</FOO>` before the record;
    - a stray `x` inside an *earlier* record;
    - an SGML comment before the record.
  - **Effect:** neither a `cash_correction` hold nor a `balance_conflict` hold is recorded.
  - **Spec text against it:** 0005 `:703-707` and `:790` ask for every intact record "of a statement that is itself incomplete" and "of a file rejected for another reason".
  - **Why this needs a decision:** the brief's criterion 1 names only "a multi-statement or truncated file", so this may be out of scope. A human should decide whether a mid-file syntax error counts as truncation (the current behaviour) or whether the scan must resynchronise. Mark it `[impl]` if the spec reading wins.

## Refutations attempted that did not land

- **Iteration-2 items 1–5.** All five held when I probed them:
  - an aggregate, record, marker or leaf nested out of its profile parent is flagged misshapen (`:388-401`, `_PLACE` `:168-197`);
  - lower- and mixed-case tags are refused but still scanned (`:404-411`);
  - an undated balance carries no currency (`admission.py:399-424`);
  - the issuer is read only from `OFX/SIGNONMSGSRSV1/SONRS/FI` (`:619-625`);
  - `000000.001` is intraday (`:547-548`, `admission.py:520-525`).
- **Exact cents and range.** `_cents` (`:551-573`) sets the context precision to the digit count plus 2 and traps `Inexact` and `Rounded`. `_AMOUNT` bounds the digit count and allows no exponent, so I could not get a rounded "whole" value. Out-of-range amounts are a per-file rejection, and `staged_sum` (`staging.py:286-301`) sums in Python, so a large total cannot overflow.
- **D4 single transaction.** The criterion-6 test (`tests/test_admission.py:1376-1407`) patches the production `Store.admit` so that it delegates to the original and then raises for the second file. It asserts that the first write happened (`written == [2]`) and that the snapshot is unchanged. This tests the real path, not a tautology. `Store.transaction` (`staging.py:231-244`) rolls back on any `BaseException`.
- **Date overflow.** I tried to get `_covered`'s `finish + _DAY` (`admission.py:588`) to overflow with a coverage ending 9999-12-31. Every route to it is cut off earlier by `OVERLAP` or `EARLIER`.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory): #160 OFX parser and admission core

**Untrusted inputs this diff touches:** OFX file contents (threat model *Where untrusted input enters*, item 1: counterparty memo and name text, plus anything a converter misparses), the producer string and original checksum (item 2, from the driver), and the FITID (item 3). The ledger comes in only through the existing `reader.read` (item 4). That path is now shared through `_read_ledger` and works the same way.

**Verdict: no finding.** I rated against `.oss-scanner/threat_model.md` (*How we rate severity*) and the AGENTS.md rubric. I looked for each class below and found nothing.

## What I checked

- **Partial admission and staging from a rejected file (High class).** `src/autobook/pipeline/admission.py:206-219` stages through one `store.admit` call, and only after `_statement` returns. Every reason raises `_Reject` before that call, and a rejection writes only `statements` (`staging.py:326-354`). The whole call runs inside one `BEGIN IMMEDIATE` (`staging.py:231-244`, `cli.py` `_admit`), which rolls back on any exception, a ledger-load failure included. Only an admitted checksum is skipped (`admission.py:149-152`). A rejected file is parsed and judged again.
- **Parser misreads that change an amount, date, FITID or line set** (item 1, "a misparse can change an amount"). `statement_source.py:388-401` (`_Open.add`) and `:404-411` (`_upper`) refuse a repeated once-only element, an element out of its profile place and a non-upper-case tag. They never pick the first value. A nested statement counts as a second one (`:681-706`, `:795`). Whole cents are decided on the exact Decimal, with Inexact and Rounded trapped and no float anywhere (`:551-573`). An amount outside signed 64 bits is a per-file "range" state and never raises (`:571`). `staged_sum` adds in Python ints (`staging.py:286-301`). A memo that holds unescaped tag text (for example `x</MEMO><TRNAMT>-1`) makes a misplaced or repeated `TRNAMT`, so the file is refused. A memo carrying `</STMTTRN><STMTTRN>…` to forge a whole record is the converter's escaping duty. That is the known gap *A wrong but self-consistent OFX file*, and the balance chain catches it where a balance is stated.
- **Crash or hang reachable from a statement file.** I ran 60,000 synthetic mutation cases (inserted tags, bad UTF-8, `&#0;` and `&#xD800;`, NUL bytes, truncation, duplicated spans) of builder-made bank and card files through `read_statements`, `scan` and `Identity.text`. Results: 0 uncaught exceptions; 53,910 refused "does not parse as OFX", 2,617 refused for the header, 93 refused as multiple statements, 3,380 parsed. Nesting is capped at `_MAX_DEPTH = 40` (`statement_source.py:105`, `:480`), so the recursive `walk` (`:703`) is bounded.
- **Resource use out of proportion to the input** (carry-forward item 6). I measured peak memory with `tracemalloc` on synthetic files of 1.2 to 4.2 MB. Flat junk, 200k repeated `CURRENCY` aggregates in one record, unclosed junk leaves and 100k-deep nesting all peak at about 2.0× the file size and are refused. 200k empty records peak at about 17× and 200k `BAL` entries at about 20×. Both are legitimate shapes whose kept nodes are the parsed result. The tag and entity regexes (`:91-99`) have no nested quantifiers.
- **Holds** (High: "a rejected statement's correction marker or conflicting closing balance raises no hold"). `_judge` scans before any rejection (`admission.py:207-208`). The scan comes from `Refused.scanned` for a refused file, which covers nested, lower-case and truncated records (`statement_source.py:745-773`).
- **Identity and source binding** (items 2 and 3). A card's issuer comes only from `OFX/SIGNONMSGSRSV1/SONRS/FI` (`statement_source.py:619-625`). An `FI` anywhere else is misplaced (`_PLACE` `:171`). The producer and original values are stored as given and used only to reject (`admission.py:235-241`, `:330-335`), never to admit or skip. Bank-ID keys are scoped per source. A FITID shaped like a synthesised key (`<sha256>:<n>`) is caught by `staged_keys` (`admission.py:569-572`) before the `PRIMARY KEY (source_account, line_key)` insert, so it cannot raise `IntegrityError`.
- **Privacy: memo, name, ACCTID, BANKID, amount or path in standard error, a stored reason or `--json`.** Reasons are module constants (`admission.py:58-88`, `statement_source.py:69-73`). `detail` holds positions only (`admission.py:244-248`). `--json` emits position, checksum, status and reason (`cli.py` `_describe`). File, config and store errors show only `strerror` or key and section names (`cli.py` `_propose`; `config.py:122-127`, `:223-227`; `staging.py:175-195`). Usage errors name record positions, never the checksum (`cli.py` `_originals`). `test_nothing_private_reaches_standard_error_or_a_stored_reason` (`tests/test_admission.py:1434-1459`) covers the hostile cases, not just the friendly path: bad amount, line after the period, missing ID and date, correction record, two statements, truncation. Ledger-load errors still quote the reader's words with paths, unchanged from `export`. That is the user's own ledger, not statement data.
- **Store privacy** (High: "staging … readable by others"). The directory is created 0700 and the file is created with `O_EXCL` at 0600 (`staging.py:167-172`). Owner and mode are checked on both before connecting (`:189-195`). SQLite's rollback journal takes the database file's mode. A wider mode, another owner, or another schema version is refused, and tests are parametrised over group and other mode bits (`tests/test_admission.py:1486-1510`).
- **Boundary and licence.** Nothing new imports `beancount`, `ofxstatement` or `gnucash`. The parser, config and staging use only the standard library. ULIDs use `secrets`, so no new dependency. No program is started.
- **Fixtures.** The builder (`tests/fixtures/synthetic/ofx_builder.py`) imports only the standard library, and every identity, memo and amount in it is invented.

## Notes (not findings)

- I could not run `autobook propose` end to end here because `beancount` is not installed in this sandbox. I exercised the parser directly. The CLI and admission behaviour rely on the frozen gate evidence: `C4-ci` green (`gate-logs/C4-ci.log`, 996 passed), and `C4-verify` red without the fix and green with it (250 of 255 red, `gate-logs/C4-verify.log`). No finding above depends on a run I could not do.
- The fail-closed interim rejections (overlap, earlier than admitted, periodless, closing balance after period end, no in-call retry) were accepted by the human at the iteration-1 sign-off (item 9). I do not raise them again.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C5 Causal adequacy — Fix balance presence and validation before relying on admission. A date on an empty balance can make a missing currency month pass reconciliation or decide the wrong overlap winner, and a stated sub-cent available balance is silently ignored. `src/autobook/pipeline/admission.py:399`, `src/autobook/pipeline/statement_source.py:307`, `src/autobook/pipeline/statement_source.py:652`.
- [ ] T5 Judgment — Add regressions that distinguish an empty dated balance from a real one for coverage and call order, and include malformed headers in the memory check. The current cases can stay green while the wrong file stages or a missing month goes undetected. `tests/test_admission.py:1026`, `tests/test_admission.py:1135`, `tests/test_ofx.py:659`.
- [ ] Validation — fitness-to-purpose — Confirm the interim workflow is usable once the findings are fixed. Until #161 and #31, some legitimate handovers are refused and must be submitted again, so the operator needs to retain those files. `src/autobook/pipeline/admission.py:16`.
- [ ] **A line or balance with a `CURRENCY` element but no readable `CURSYM` is silently given `CURDEF`, so the currency is assumed rather than read.** `src/autobook/pipeline/statement_source.py:582-588` (`_currency`) falls back to `default` whenever the `CURRENCY` child is a leaf, is self-closed, has no `CURSYM`, or has an empty `CURSYM`. `_line` (`:600`) and `_balance` (`:616`) both use it. Because `line.currency` is then non-empty, the `LINE_INCOMPLETE` guard in `src/autobook/pipeline/admission.py:450-456` never fires. Reproduced through `admission.admit_statements` with a source and an account that are EUR-only:
- [ ] **`<LEDGERBAL>` written as a leaf with text (`<LEDGERBAL>junk</LEDGERBAL>`) is accepted as "no closing balance" instead of refused.**
- [ ] **The hold scan stops at the first syntax error, so intact correction records and closing balances after it are never scanned.**
- [ ] **I could not check the thread: there is no `notes.json` and no `sources/` directory in the bundle.** My cwd holds only `brief.md`, `dependency-state.json` and `.claude/`. So I could not confirm the "Decisions taken at Plan (human, 2026-12-06), binding" (D1, D3, D4, D5, split boundary) against any tracker comment. The decisions are also numbered D1, D3, D4, D5, with **no D2**. Either a decision was dropped from the brief or the numbering is a leftover. The human should confirm which before sign-off, because Do treats every D-item as binding.
- [ ] **D1 is both in scope and out of scope.**
- [ ] **D3 lists "a memo-format change stays rejected (#31)" (line 13), but no rejection reason in criterion §2 covers it.** The §2 list (lines 37-50) has no memo-format reason. One of two things is true:
- [ ] **The prerequisite has not landed.** `dependency-state.json` gives `"145": {"declared": "Depends on", "exists": true, "state": "PLANNED"}`. The target is still `Ralphovi/autobook @ main`. The ordering note (line 120) says this bundle "Builds after #145 … both edit `.oss-scanner/threat_model.md`" and that the security review "is graded against the rewritten model". If Do starts on `main` before #145 merges, you get one of two outcomes:
- [ ] **D4's atomicity promise has no test.** D4 (line 17) and the invariant (line 72: "the single store transaction") rest on one `BEGIN IMMEDIATE` … one commit per call. No assertion in §1-§6 exercises it. For example: no test makes a call fail midway (an exception after the first file's admission, or a ledger-load error after the store opens) and then checks that every table is unchanged. As written, Do could commit per file and every listed test would still pass. Add one red→green case for this, or drop the transaction claim from the invariant's self-test.
- [ ] **The scope is not one logical fix.** It covers a parser, a new `config.py` schema, a new SQLite store, around 30 rejection reasons, a new CLI subcommand with a driver protocol (`--producer`, `--originals-from -`), and doc rewrites. The doc rewrites span 5 ch.5 sections (`:24-30`, `:151-205`, `:207-291`, `:1000-1096`, `:1239-1341`), 10 proposal anchors with new *Open questions* entries, AGENTS.md, the threat model and `test_skeleton.py`. That is already the post-split child 1 at difficulty "high". The doc rewrites are the clearest "same PR" add-on: reviewers have to check prose for ~10 deferred decisions as well as the code. Consider moving the 0005 *Open questions*/D3 recording into a follow-up doc bundle, or confirm explicitly at sign-off that this size is accepted.
- [ ] **The red leg depends on the exit-code numbering.** `cli.py:34-38` says the 3–7 numbering "is fixed when the first command that returns 3 to 7 lands". This brief introduces exit 7 for rejections and keeps ledger-load errors at 2 "provisional, like `export`, until #38" (line 91). The brief cites §4.3 for 7, which is fine. But the `cli.py:34-38` comment will become stale unless Do updates it. That small, needed edit isn't listed in scope, so Check could flag it either way. Name it in scope.
- [ ] size backstop — this slice is behaving oversized: patch is 226 KB (threshold 100 KB); 2 round(s) already spent (threshold 2). Recommend answering `iterate-plan` at sign-off and authoring the split in the re-plan (`pdca split`), rather than `iterate-do`: a slice that is too big yields implementation-shaped findings every round, and splitting authors briefs, which is Plan's beat.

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
- Iteration delta (if iterating): Human chose iterate-do again over the size backstop's iterate-plan (231 KB, 2 rounds spent): rebuild this slice, do not re-split. Close the remaining fail-closed holes in the whole-or-nothing invariant, each with a red->green test through `propose`: 1. An empty `BALAMT` dates nothing: a balance with a `DTASOF` but empty/absent `BALAMT` must not supply currency coverage for the gap check nor affect call order / overlap winner (Jan/Mar USD + Feb EUR with dated-empty USD must still reject March; a dated-empty Jan 1 balance must not reorder a period ending Jan 31 ahead of one ending Jan 15). (admission.py:399, :181, statement_source.py:307) 2. Apply the whole-cents rule to every stated balance, incl. `AVAILBAL`: `BALAMT` 10.005 in an `AVAILBAL` must reject (exit 7, nothing staged) — without treating AVAILBAL as a closing anchor. (statement_source.py:652, admission.py:459) 3. A present `CURRENCY` element without a non-empty `CURSYM` — leaf with text, self-closed, missing or empty `CURSYM` — must not fall back to `CURDEF`: treat as no currency ("line without a date, an amount or a currency") or refuse as NOT_OFX; same inside `LEDGERBAL`/balances. (statement_source.py:582-588) 4. A structural aggregate (`LEDGERBAL`, `BANKACCTFROM`, `BANKTRANLIST`, `STMTTRN`, …) written as a leaf carrying text must refuse "does not parse as OFX", not become "no closing balance". (statement_source.py:473-477, :660-662) 5. Memory: bound header allocations and retained out-of-place structures so a malformed file with a long header stays within the suite's 8x junk budget (observed 32.2x); extend the memory test to include header junk. (statement_source.py:461, :511, tests/test_ofx.py:659) 6. Hold scan must resynchronise past a mid-file syntax error (human ruling: follow 0005, not the narrower brief wording). 0005:653-656 and :731-733 require every intact record of a file rejected for any reason to be scanned, and :665-668 says a file that "does not parse" still runs its hold scan; a record that is itself well-formed after a stray error is intact. So after stray text, a mismatched closing tag, or an SGML comment (statement_source.py:448-454, `_build` early return), keep scanning: every later intact record's CORRECTFITID/CORRECTACTION/REVERSALFITID and every readable LEDGERBAL must still reach `_scanned`. File stays refused NOT_OFX, nothing staged. Add red->green tests through `propose` for the adversary's four cases (stray `x` before the record; stray `</FOO>` before it; stray `x` inside an earlier record; a comment before it), each asserting the `cash_correction` hold, plus one asserting a `balance_conflict` hold from a LEDGERBAL after the error.
- By / date: Eduard Ralph / 2026-12-06

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 7 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
