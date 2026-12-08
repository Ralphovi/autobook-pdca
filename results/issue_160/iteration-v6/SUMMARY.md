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
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took 2 seconds
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (432 of 437 failed), green with it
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

Review #160 adds `autobook propose` to parse OFX 1.0.2 bank and card statements, admit each whole or reject it with a recorded reason, and stage accepted lines without writing the ledger.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | Proposal 0005 defines the OFX profile and whole-file refusal, and the agreed split gives gaps, late arrivals, and periodless sources explicit interim outcomes (`docs/design/proposals/draft/0005-beancount-ledger.md:323–349`, `:426–428`, `:3684–3713`). |
| C2 Reproduction (red pre-fix) | PASS | Stashing only `src/` retained the new tests and produced 432 failures and 5 passes with no collection or setup errors. The pre-fix tree cannot admit a statement (`tests/test_admission.py:926`, `gate-logs/C4-verify.log:51030–51031`). |
| C3 Change | PASS | The patch delivers the agreed admission slice through the existing read-only ledger boundary and leaves later booking rules out of scope (`src/autobook/cli.py:296–311`, `src/autobook/pipeline/admission.py:320–385`). |
| C4 Verification (red→green) | PASS | Restoring the patch gave 437 passes with real Beancount, matching the frozen red and green legs. The frozen CI passed 1,178 tests and the container collected 1,198 (`gate-logs/C4-verify.log:18–20`, `:51030–51032`, `gate-logs/C4-ci.log:78`, `gate-logs/C4-testenv-collect.log:41–42`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Reject invalid closing tags instead of staging their transactions — a synthetic closing tag carrying the self-closing suffix returned exit 0 and wrote one proposal, contrary to whole-file refusal (`src/autobook/pipeline/statement_source.py:439–444`, `:624–643`, `docs/design/architecture/05-building-block-view.md:214–222`). |
| T1 Structure | PASS | Parsing and staging remain separate from the ledger reader, so admission can be tested independently and does not create another path to ledger writes (`src/autobook/pipeline/statement_source.py:1118`, `src/autobook/cli.py:305–311`, `src/autobook/staging.py:231–244`). |
| T2 Shape | PASS | The scoped threat-model touch was verified, and its admission section names refusal, holds, and the interim boundaries. Its claim about invalid markup still depends on fixing C5 (`.oss-scanner/threat_model.md:84–119`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | Executed tests show that a failure after the first write rolls back the call, while an ordinary statement refusal leaves valid peer decisions intact (`tests/test_admission.py:2077–2132`, `src/autobook/staging.py:231–244`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check by design, and the substantive contribution audit runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Preserve actual field text and strengthen the byte-for-byte regression — the same synthetic memo kept its final nonbreaking space when closed but lost it when unclosed, and the current test expects that trimming (`src/autobook/pipeline/statement_source.py:736–740`, `tests/test_ofx.py:95–105`, `docs/design/proposals/draft/0005-beancount-ledger.md:331–336`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm after the two parser defects are fixed that the agreed interim rejections and no in-call retry are acceptable for driver handover — statements requiring #161 or #31 remain unstaged and must be handed over again (`docs/design/architecture/05-building-block-view.md:391–405`). |

**Independent verification.** The disposable target matched the patch, and reverse-apply and whitespace checks passed after restoration. Formatting, lint, type checks, spelling, docs, and runtime licence checks passed locally. The broad local test rerun hit the sandbox's socket restriction in unchanged Paperless tests. With that file excluded, 1,019 tests passed, with one optional GnuCash skip and 15 deselections. Host collection found 1,193 tests. Docker access was denied locally, so the container verdict relies on the frozen image-build and collection log. These are reviewer-host limits, not unmet dependencies for the admission bundle.

**Prior art.** Checked main history by each changed path. The parser, admission, and store paths trace back to the package skeleton, the CLI path contains the earlier `export` work, and the config and new OFX test paths have no main history. The repo-wide closed-unmerged search returned zero. The related closed items cover design or the separately declined Paperless statement source, not a prior implementation of this slice. [Package skeleton](https://github.com/Ralphovi/autobook/commit/23ce73fbd9550c23d0dcfa3cf5873cf46f5ef11a) · [Closed-unmerged search](https://api.github.com/search/issues?q=repo%3ARalphovi%2Fautobook+is%3Apr+is%3Aclosed+is%3Aunmerged) · [Declined Paperless scope](https://github.com/Ralphovi/autobook/issues/34).

**Causal smell test.** The binary-stdin check is a usage check at a boundary where stdin can be absent or text-only, not a fallback for a capability guaranteed on that path (`src/autobook/cli.py:237–250`). No eager-load workaround was found.

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — #160 ofx-parser-and-admission-core (iteration 6)

**Verdict: I could not refute the fix.** I made a real attempt against the evidence, each of the six iteration-5 carry-forward items, and about thirty new edge inputs. Nothing produced a partial admission, a line staged from a rejected file, a lost hold, an uncaught error, or exit 2 where a per-file exit 7 was due. I raise no NEEDS-HUMAN item.

## The evidence
- **Red→green, adjudicated from the frozen gate logs (#403).** `gate-logs/C4-verify.log` shows green at 437/437. The red leg, with every non-`tests/` hunk reverted, fails 432 of 437 with 0 setup and 0 collection errors, so the failures are real assertions and not import or fixture errors. The 5 tests that pass in red are the pre-existing skeleton tests.
- **I re-ran the parser tests here:** `tests/test_ofx.py` passes 211/211 on the host Python 3.14, read-only, against `$PDCA_TARGET/src`.
- **I could not re-run `tests/test_admission.py` here:** Beancount is not installed in this sandbox and cannot be installed offline. This is a missing tool, not a sign the fix is broken (#236). The frozen C4 logs cover these tests, so I am not raising it as an item.
- **The tests exercise production code, not a copy.** The seam test at `tests/test_admission.py:2076-2107` patches the real `staging.Store.admit`. It imports `staging` inside the test body, asserts that the first file's row was written before the raise (`written == [2]`), and compares a snapshot of every table. A version that committed per file would fail it.
- **`nox -s gate` ran in full** (`gate-logs/C4-ci.log`). It skipped only `tests/book/test_testenv_book.py`, which needs `gnucash` and is outside this change. All changed modules also parse under the 3.11 grammar (`requires-python >=3.11`).

## Attacks on the fix (none landed)
- **Iteration-5 items 1–2, bad bytes and malformed markup** (`src/autobook/pipeline/statement_source.py:869-892`, `:660-669`):
  - An `\xff` or `\xc3` byte early in the body still yields the later record's `markers=True` and the closing balance.
  - Raw `<CORRECTACTION x>` in a MEMO, closed or unclosed, is refused as "does not parse as OFX" with the marker set.
  - The lower-case form `<correctaction x>` and a marker with no `>` (`<CORRECTFITID` at the end) are both refused with the marker set.
  - `<CORRECTACTION\n>`, with a line break before the `>`, is a valid tag. The statement parses with `has_marker`, so admission rejects it as a correction (`admission.py:341-342`).
- **Items 3–6, read in the code:**
  - An open directive with no currencies rejects (`admission.py:496`).
  - An empty `BALAMT` is excluded from stated, dated and carried currencies (`admission.py:400-427`, `statement_source.py:320-327`).
  - Every key, bank ID or `checksum:ordinal`, is looked up before the write (`admission.py:592-596`, `staging.py:274-284`). I found no input that reaches the `IntegrityError` path.
  - `--originals-from -` reads bytes only (`cli.py:244-250`).
- **Parser inputs** (`statement_source.py:139-259`): each of these was refused as NOT_OFX with the scan intact, or read correctly:
  - a marker inside an unknown wrapper or a `PAYEE` in the record;
  - `TRNAMT` inside a wrapper;
  - a processing instruction or CDATA;
  - an empty `TRNAMT`, which becomes "line without a date, an amount or a currency";
  - `+-10.00`;
  - an unknown entity, `&#0;`, `&#xD800;`, or a NUL byte in a MEMO, all kept verbatim;
  - a `BANKACCTTO` in the statement, which is not read;
  - a UTF-8 BOM and CRLF line ends, both accepted.

  A lower-case `CURDEF` (`eur`) is read as `eur` and then rejected because the ledger account does not declare it. That fails closed.
- **Admission chain** (`admission.py:320-385`, `:616-664`), run directly against a real `Store` with a hand-built `CoaContract`:
  - Files handed over out of order are judged in order, and the anchor is recorded.
  - A USD line inside an EUR statement is left out of the EUR sum, consistently with `staged_sum`.
  - A one-day gap with no movement rejects as "previous statement not admitted"; so does a statement ending on the 27th followed by March.
  - A closing balance before the period end acts as the cutoff, and the next statement starting the following day passes.
  - Two different files of one call with conflicting same-date closing balances: the first is admitted, and the second is rejected with a `balance_conflict` hold (0005 §5: "as if handed over in two calls").

## Informational, not a defect (no action asked)
- **A correction record whose own start tag is malformed raises no `cash_correction` hold.** Concrete case: `<STMTTRN x>…<CORRECTACTION>DELETE</CORRECTACTION>…</STMTTRN>`. The file is refused NOT_OFX and nothing is staged, but `Scanned.markers` is `False`. The broken start tag is skipped (`statement_source.py:660-669`), so the marker stands directly in `BANKTRANLIST`, where `self.stack[-1].record` is `None` (`:671-675`). This matches the module's own definition of an *intact* record (`:51-52`) and 0005's "every intact record", which the human told round 3 to follow. It does sit oddly beside the extra rule that a malformed *marker* tag still marks its record "so a marker cannot hide in markup that breaks the file" (`:663-665`). Per the rubric (*Definition of done*) this does not justify another round; if wanted, it belongs to #161 or #31's hold-scan work.
<!-- pdca:leaf-complete -->

### Advisory — security-review

# Advisory security review — #160 ofx-parser-and-admission-core

**Attacker-reachable inputs this diff touches:** OFX file bytes (threat model "Where untrusted input enters" item 1: memo, name and FITID text written by a counterparty, and whatever a converter produces), the FITID (item 3), and the driver's `--producer` strings and `--originals-from -` records (item 2). The configuration, the ledger and its plugins are trusted (items 4 and "Trusted").

Rated against `.oss-scanner/threat_model.md` as patched. No High or Critical finding.

## Findings

- NEEDS-HUMAN [impl] — **Low** (the threat model's "non-personal information in error messages" tier; no booking or privacy harm). At `src/autobook/cli.py:221-227` the driver-controlled `--producer` value goes into `admission.Handed` unchecked. It is then bound to `statements.producer` at `src/autobook/staging.py:340-353` (reject) or `:367-393` (admit). When the driver passes a producer argument that is not valid UTF-8, argparse gives a `str` with a lone surrogate (`os.fsdecode(b"conv \xff 1")`). SQLite then raises `UnicodeEncodeError`, which is not a `sqlite3.Error`. It gets past the `except` clauses at `cli.py:286-291` and past `main` (`:569-577`), so `propose` dies with a Python traceback and exit **1**. That is not a 0005 §4.3 code: it is not 2 (usage) and not 7 (rejected). The transaction rolls back, so nothing is mis-staged. But a valid peer file in the same call is not admitted either, and the driver gets an exit code it has no meaning for. **Reproduced** in my sandbox by driving `admission.admit_statements` under `store.transaction()` with a valid January file (`producer=None`) and a valid February file whose producer is `os.fsdecode(b"conv \xff 1")`. Result: `UnicodeEncodeError`, `isinstance(e, sqlite3.Error)` is False, and `statements` holds 0 rows. The patch's producer test (`tests/test_admission.py:1835`) covers only a UTF-8 string. Fix: in `_handover`, treat a producer string that does not encode as UTF-8 as a §4.2 usage error that names its position and never its value, e.g. `--producer N is not UTF-8` (exit 2). Add a red→green test through `cli.main` using that argv.
- NEEDS-HUMAN [impl] — **Low** (the threat-model document is now wrong, not the code). The patch rewrites the admission bullet (`.oss-scanner/threat_model.md:78-130`) but leaves two older lines in place that contradict it. `:50-53` still says "The **staging store** is designed only: `src/autobook/staging.py` is a stub", and `:55-56` still lists `statement_source` and `admission` among the `pipeline/` stubs. The file's own rule (`:15-18`) is that it describes the code on `main`. This file is the rubric security review is graded against, so a later reviewer would treat the store's privacy and single-transaction properties as unbuilt design. Fix: update those two bullets to say what is built, as the brief's docs scope requires.

## Checked, no finding

- **Parser robustness (OFX bytes → crash or hang).** I mutated three synthetic seed files about 392,000 times over 40 s. Mutations included inserted or deleted markup, comments, `<!x>`, `<NAME x>`, bad UTF-8, cut multi-byte sequences, 20-digit amounts with a sub-cent fraction, and dates of 0001-01-01 and 9999-12-31. `read_statements` and `scan` raised nothing but `Refused`. Markup scanning is linear: one tag of lookahead, the comment end is found once, nesting is capped at 40 (`statement_source.py:163`), amounts are capped at 100+100 digits (`:157`), and the `Decimal` precision is bounded by those digits (`:955`).
- **Admission date arithmetic.** The only `± one day` operations on stored dates are `admission.py:362`, `:612`, `:655` and `:656`. An overflow at 9999-12-31 or 0001-01-01 is unreachable: the EARLIER and OVERLAP rejections (`:358-361`) fire first, and `_balance_check` returns before it subtracts unless an anchor dated before `start` exists.
- **Whole-or-nothing and no partial staging.** Every rejection is a `_Reject` raised before the single `store.admit` call (`admission.py:219-223`). Line-key collisions of either kind are pre-checked at `:592-596`, so the `IntegrityError` path from round 5 is gone. A bank ID repeated in a statement is caught at `:569`.
- **Privacy of reasons and stderr.** Every reason is a module constant (`admission.py:60-91`, `statement_source.py:91-95`). The stderr line (`cli.py:313-317`) and `_detail` (`admission.py:249-253`) carry positions only. `ConfigError` and `StoreError` texts never quote a value (`config.py:223-227`, `staging.py:175-180`). In `--originals-from`, the checksum is validated as ASCII (`cli.py:260`) and never echoed.
- **`--originals-from -` paths.** Standard input is read as bytes only and the paths are compared as raw bytes (`cli.py:244-250`, `:265`). The original checksum is used only for the `SAME_ORIGINAL` rejection (`admission.py:335-340`), never to admit or skip a file.
- **Store privacy.** The directory is created 0700 and the file `O_EXCL` 0600. Both are checked for owner and `& 0o077` before `connect` (`staging.py:166-173`, `:189-195`). The schema version is checked (`:216-219`). The single `BEGIN IMMEDIATE` is held across the ledger load and every admission (`cli.py:309-311`), and is rolled back on any exception (`staging.py:240-243`).
- **No money through float.** `_cents` uses an exact `Decimal` from the string, with `Inexact`/`Rounded` trapped (`statement_source.py:944-966`). It enforces the int64 range. `staged_sum` adds in Python (`staging.py:294-301`).
- **Boundary.** No `beancount`, `ofxstatement` or `gnucash` import in the touched `src/` modules, and no subprocess. The ledger is read only through `reader.read`, under `_stdout_kept` (`cli.py:305-311`).
- **Gates.** `check-gates.json` is overall `pass`. C4-ci, C4-verify (432 of 437 tests red without the fix) and C4-testenv-collect pass, and T2 confirms the threat model was touched.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C5 Causal adequacy — Reject invalid closing tags instead of staging their transactions — a synthetic closing tag carrying the self-closing suffix returned exit 0 and wrote one proposal, contrary to whole-file refusal (`src/autobook/pipeline/statement_source.py:439–444`, `:624–643`, `docs/design/architecture/05-building-block-view.md:214–222`).
- [ ] T5 Judgment — Preserve actual field text and strengthen the byte-for-byte regression — the same synthetic memo kept its final nonbreaking space when closed but lost it when unclosed, and the current test expects that trimming (`src/autobook/pipeline/statement_source.py:736–740`, `tests/test_ofx.py:95–105`, `docs/design/proposals/draft/0005-beancount-ledger.md:331–336`).
- [ ] Validation — fitness-to-purpose — Confirm after the two parser defects are fixed that the agreed interim rejections and no in-call retry are acceptable for driver handover — statements requiring #161 or #31 remain unstaged and must be handed over again (`docs/design/architecture/05-building-block-view.md:391–405`).
- [ ] **Low** (the threat model's "non-personal information in error messages" tier; no booking or privacy harm). At `src/autobook/cli.py:221-227` the driver-controlled `--producer` value goes into `admission.Handed` unchecked. It is then bound to `statements.producer` at `src/autobook/staging.py:340-353` (reject) or `:367-393` (admit). When the driver passes a producer argument that is not valid UTF-8, argparse gives a `str` with a lone surrogate (`os.fsdecode(b"conv \xff 1")`). SQLite then raises `UnicodeEncodeError`, which is not a `sqlite3.Error`. It gets past the `except` clauses at `cli.py:286-291` and past `main` (`:569-577`), so `propose` dies with a Python traceback and exit **1**. That is not a 0005 §4.3 code: it is not 2 (usage) and not 7 (rejected). The transaction rolls back, so nothing is mis-staged. But a valid peer file in the same call is not admitted either, and the driver gets an exit code it has no meaning for. **Reproduced** in my sandbox by driving `admission.admit_statements` under `store.transaction()` with a valid January file (`producer=None`) and a valid February file whose producer is `os.fsdecode(b"conv \xff 1")`. Result: `UnicodeEncodeError`, `isinstance(e, sqlite3.Error)` is False, and `statements` holds 0 rows. The patch's producer test (`tests/test_admission.py:1835`) covers only a UTF-8 string. Fix: in `_handover`, treat a producer string that does not encode as UTF-8 as a §4.2 usage error that names its position and never its value, e.g. `--producer N is not UTF-8` (exit 2). Add a red→green test through `cli.main` using that argv.
- [ ] **Low** (the threat-model document is now wrong, not the code). The patch rewrites the admission bullet (`.oss-scanner/threat_model.md:78-130`) but leaves two older lines in place that contradict it. `:50-53` still says "The **staging store** is designed only: `src/autobook/staging.py` is a stub", and `:55-56` still lists `statement_source` and `admission` among the `pipeline/` stubs. The file's own rule (`:15-18`) is that it describes the code on `main`. This file is the rubric security review is graded against, so a later reviewer would treat the store's privacy and single-transaction properties as unbuilt design. Fix: update those two bullets to say what is built, as the brief's docs scope requires.
- [ ] **I could not check the thread: there is no `notes.json` and no `sources/` directory in the bundle.** My cwd holds only `brief.md`, `dependency-state.json` and `.claude/`. So I could not confirm the "Decisions taken at Plan (human, 2026-12-06), binding" (D1, D3, D4, D5, split boundary) against any tracker comment. The decisions are also numbered D1, D3, D4, D5, with **no D2**. Either a decision was dropped from the brief or the numbering is a leftover. The human should confirm which before sign-off, because Do treats every D-item as binding.
- [ ] **D1 is both in scope and out of scope.**
- [ ] **D3 lists "a memo-format change stays rejected (#31)" (line 13), but no rejection reason in criterion §2 covers it.** The §2 list (lines 37-50) has no memo-format reason. One of two things is true:
- [ ] **The prerequisite has not landed.** `dependency-state.json` gives `"145": {"declared": "Depends on", "exists": true, "state": "PLANNED"}`. The target is still `Ralphovi/autobook @ main`. The ordering note (line 120) says this bundle "Builds after #145 … both edit `.oss-scanner/threat_model.md`" and that the security review "is graded against the rewritten model". If Do starts on `main` before #145 merges, you get one of two outcomes:
- [ ] **D4's atomicity promise has no test.** D4 (line 17) and the invariant (line 72: "the single store transaction") rest on one `BEGIN IMMEDIATE` … one commit per call. No assertion in §1-§6 exercises it. For example: no test makes a call fail midway (an exception after the first file's admission, or a ledger-load error after the store opens) and then checks that every table is unchanged. As written, Do could commit per file and every listed test would still pass. Add one red→green case for this, or drop the transaction claim from the invariant's self-test.
- [ ] **The scope is not one logical fix.** It covers a parser, a new `config.py` schema, a new SQLite store, around 30 rejection reasons, a new CLI subcommand with a driver protocol (`--producer`, `--originals-from -`), and doc rewrites. The doc rewrites span 5 ch.5 sections (`:24-30`, `:151-205`, `:207-291`, `:1000-1096`, `:1239-1341`), 10 proposal anchors with new *Open questions* entries, AGENTS.md, the threat model and `test_skeleton.py`. That is already the post-split child 1 at difficulty "high". The doc rewrites are the clearest "same PR" add-on: reviewers have to check prose for ~10 deferred decisions as well as the code. Consider moving the 0005 *Open questions*/D3 recording into a follow-up doc bundle, or confirm explicitly at sign-off that this size is accepted.
- [ ] **The red leg depends on the exit-code numbering.** `cli.py:34-38` says the 3–7 numbering "is fixed when the first command that returns 3 to 7 lands". This brief introduces exit 7 for rejections and keeps ledger-load errors at 2 "provisional, like `export`, until #38" (line 91). The brief cites §4.3 for 7, which is fine. But the `cli.py:34-38` comment will become stale unless Do updates it. That small, needed edit isn't listed in scope, so Check could flag it either way. Name it in scope.
- [ ] size backstop — this slice is behaving oversized: patch is 307 KB (threshold 100 KB); 5 round(s) already spent (threshold 2). Recommend answering `iterate-plan` at sign-off and authoring the split in the re-plan (`pdca split`), rather than `iterate-do`: a slice that is too big yields implementation-shaped findings every round, and splitting authors briefs, which is Plan's beat.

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
- Iteration delta (if iterating): Human chose iterate-do (round 7): rebuild this slice, do not re-split; the size backstop does not apply (as in rounds 2–6, the production-code threshold is the human's 150 KB of src/ diff). Fix these four attempt-6 findings, each with a red->green regression test through `propose` where it is code: 1. Invalid closing tags reject the whole file (C5): a closing tag carrying the self-closing suffix (e.g. `</NAME/>`, `</STMTTRN/>`) or any other malformed closing tag is a syntax error, "does not parse as OFX", exit 7, nothing staged. Keep the hold scan's resync after it. Today such a file returns exit 0 and writes a proposal (statement_source.py close/_after_name handling, ~:439-444, :624-643; ch.5 05-building-block-view.md:214-222). 2. NAME/MEMO byte for byte (T5): keep a leaf's text exactly. Do not strip trailing whitespace, including a final non-breaking space, for an unclosed leaf any more than for a closed one. The same memo must read identically closed and unclosed (statement_source.py `_value`/`text`, ~:736-740). Fix the test that expects the trimming (tests/test_ofx.py:95-105) so it asserts the exact text in both forms (0005:331-336). Emptiness checks for required fields may still treat whitespace-only as empty, but the stored text must not be trimmed. 3. `--producer` value that is not valid UTF-8 (a lone surrogate from os.fsdecode, e.g. b"conv \xff 1"): in `_handover` (cli.py:221-227) treat it as a §4.2 usage error, exit 2, naming its position and never its value (e.g. "--producer N is not UTF-8"). No UnicodeEncodeError traceback or exit 1. Test through `cli.main` with that argv. 4. Threat model: update `.oss-scanner/threat_model.md:50-53` (staging store "designed only / stub") and `:55-56` (statement_source and admission listed as pipeline stubs) to describe what is now built, consistent with the rewritten admission section (:78-130). Previously decided and unchanged: Validation / fitness-to-purpose (the interim fail-closed rejections and no in-call retry are accepted until #161/#31), and the Plan-advisory items answered by the brief revision (brief.md:121).
- By / date: Eduard Ralph / 2026-12-06

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 7 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
